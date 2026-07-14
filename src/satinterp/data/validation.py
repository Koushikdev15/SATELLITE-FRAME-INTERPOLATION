from __future__ import annotations

import os
import shutil
import hashlib
from pathlib import Path
from typing import Any
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import rasterio

from satinterp.utils.paths import resolve_path, ensure_directories
from satinterp.utils.timestamps import parse_utc_timestamp
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.Data.Validation")


def compute_file_sha256(file_path: str | Path) -> str:
    """Compute SHA-256 checksum of a file for exact duplicate detection."""
    resolved = resolve_path(file_path)
    if not resolved.exists():
        return ""
    hasher = hashlib.sha256()
    with open(resolved, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def validate_raw_file(file_path: str | Path, expected_interval_seconds: float = 600.0, interval_tolerance_seconds: float = 90.0, minimum_valid_fraction: float = 0.80) -> dict[str, Any]:
    """Validate a raw GeoTIFF file for readability, dimensions, bands, CRS, nodata, statistics, constant/empty state, and checksum."""
    resolved = resolve_path(file_path)
    record = {
        "filename": resolved.name,
        "file_path": str(resolved),
        "timestamp_utc": "",
        "is_readable": False,
        "width": 0,
        "height": 0,
        "band_count": 0,
        "crs": "",
        "nodata_value": None,
        "finite_pixel_fraction": 0.0,
        "minimum": None,
        "maximum": None,
        "mean": None,
        "standard_deviation": None,
        "is_constant": False,
        "is_empty": False,
        "checksum": "",
        "is_duplicate": False,
        "is_valid": False,
        "error_message": ""
    }

    if not resolved.exists():
        record["error_message"] = "File does not exist."
        return record

    record["checksum"] = compute_file_sha256(resolved)

    # Attempt timestamp parsing from filename e.g. goes16_cmi_c13_20240801_000000.tif
    try:
        parts = resolved.stem.split("_")
        if len(parts) >= 5:
            ts_str = f"{parts[-2]}_{parts[-1]}"
            dt = parse_utc_timestamp(ts_str)
            record["timestamp_utc"] = dt.isoformat()
    except Exception:
        pass

    try:
        with rasterio.open(resolved) as src:
            record["is_readable"] = True
            record["width"] = src.width
            record["height"] = src.height
            record["band_count"] = src.count
            record["crs"] = str(src.crs) if src.crs else "UNKNOWN"
            record["nodata_value"] = src.nodata

            if src.count == 0 or src.width == 0 or src.height == 0:
                record["is_empty"] = True
                record["error_message"] = "Raster has zero width, height, or bands."
                return record

            data = src.read(1).astype(np.float64)

            # Check nodata or NaN/Inf
            valid_mask = np.isfinite(data)
            if src.nodata is not None and not np.isnan(src.nodata):
                valid_mask &= (data != src.nodata)

            finite_count = np.sum(valid_mask)
            total_pixels = data.size
            finite_fraction = float(finite_count) / float(total_pixels) if total_pixels > 0 else 0.0
            record["finite_pixel_fraction"] = finite_fraction

            if finite_count == 0:
                record["is_empty"] = True
                record["error_message"] = "All pixels are nodata or non-finite."
                return record

            valid_pixels = data[valid_mask]
            min_val = float(np.min(valid_pixels))
            max_val = float(np.max(valid_pixels))
            mean_val = float(np.mean(valid_pixels))
            std_val = float(np.std(valid_pixels))

            record["minimum"] = min_val
            record["maximum"] = max_val
            record["mean"] = mean_val
            record["standard_deviation"] = std_val

            if min_val == max_val or std_val == 0.0:
                record["is_constant"] = True
                record["error_message"] = "Raster contains constant values across all valid pixels."
                return record

            if finite_fraction < minimum_valid_fraction:
                record["error_message"] = f"Valid pixel fraction ({finite_fraction:.2f}) below threshold ({minimum_valid_fraction:.2f})."
                return record

            record["is_valid"] = True
    except Exception as exc:
        record["is_readable"] = False
        record["error_message"] = f"Rasterio read error: {exc}"

    return record


def quarantine_invalid_file(file_path: str | Path, quarantine_dir: str | Path = "datasets/raw/quarantine") -> Path:
    """Move an invalid GeoTIFF to quarantine directory to prevent corrupting pipelines."""
    resolved = resolve_path(file_path)
    if not resolved.exists():
        return resolved
    q_dir = resolve_path(quarantine_dir)
    ensure_directories(q_dir)
    dest = q_dir / resolved.name
    logger.warning(f"Quarantining invalid file: '{resolved.name}' -> '{dest}'")
    shutil.move(str(resolved), str(dest))
    return dest
