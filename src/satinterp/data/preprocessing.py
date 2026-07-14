from __future__ import annotations

from pathlib import Path
from typing import Any
import numpy as np
import rasterio
from rasterio.enums import Resampling
from PIL import Image

from satinterp.utils.paths import resolve_path, ensure_directories
from satinterp.utils.timestamps import parse_utc_timestamp
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.Data.Preprocessing")


def preprocess_geotiff_to_npy(raw_path: str | Path, processed_path: str | Path, config: dict[str, Any], force_overwrite: bool = False) -> dict[str, Any]:
    """Read a validated GeoTIFF, apply nodata masking, replace non-finite values, resize to 256x256, normalize via percentiles, and save float32 .npy."""
    resolved_raw = resolve_path(raw_path)
    resolved_processed = resolve_path(processed_path)

    record = {
        "raw_path": str(resolved_raw),
        "processed_path": str(resolved_processed),
        "timestamp_utc": "",
        "original_height": 0,
        "original_width": 0,
        "processed_height": config["spatial"]["output_height"],
        "processed_width": config["spatial"]["output_width"],
        "valid_fraction": 0.0,
        "normalization_method": config["normalization"]["method"],
        "normalization_min": 0.0,
        "normalization_max": 1.0,
        "processed_min": 0.0,
        "processed_max": 1.0,
        "processed_mean": 0.0,
        "processed_std": 0.0,
        "status": "FAILED",
        "error_message": ""
    }

    if not resolved_raw.exists():
        record["error_message"] = f"Raw file not found: {resolved_raw}"
        return record

    if resolved_processed.exists() and not force_overwrite:
        try:
            arr = np.load(resolved_processed)
            if arr.shape == (config["spatial"]["output_height"], config["spatial"]["output_width"]) and np.isfinite(arr).all():
                record["status"] = "SKIPPED_EXISTING"
                record["processed_min"] = float(np.min(arr))
                record["processed_max"] = float(np.max(arr))
                record["processed_mean"] = float(np.mean(arr))
                record["processed_std"] = float(np.std(arr))
                return record
        except Exception:
            pass

    try:
        parts = resolved_raw.stem.split("_")
        if len(parts) >= 5:
            ts_str = f"{parts[-2]}_{parts[-1]}"
            dt = parse_utc_timestamp(ts_str)
            record["timestamp_utc"] = dt.isoformat()
    except Exception:
        pass

    try:
        with rasterio.open(resolved_raw) as src:
            record["original_height"] = src.height
            record["original_width"] = src.width
            band_idx = int(config["input"].get("band", 1))
            data = src.read(band_idx).astype(np.float32)
            nodata = src.nodata

        # Apply nodata & finite masks
        valid_mask = np.isfinite(data)
        if nodata is not None and not np.isnan(nodata):
            valid_mask &= (data != nodata)

        finite_count = np.sum(valid_mask)
        total_pixels = data.size
        valid_fraction = float(finite_count) / float(total_pixels) if total_pixels > 0 else 0.0
        record["valid_fraction"] = valid_fraction

        if finite_count == 0:
            record["error_message"] = "Cannot preprocess image with 0 valid pixels."
            return record

        # Replace non-finite values safely with the median of valid pixels
        if not valid_mask.all():
            median_val = float(np.median(data[valid_mask]))
            data[~valid_mask] = median_val

        # Resize to 256x256 using bilinear interpolation via PIL / NumPy
        out_h = int(config["spatial"]["output_height"])
        out_w = int(config["spatial"]["output_width"])
        
        if (data.shape[0], data.shape[1]) != (out_h, out_w):
            img_pil = Image.fromarray(data)
            resized_pil = img_pil.resize((out_w, out_h), resample=Image.Resampling.BILINEAR)
            data_resized = np.array(resized_pil, dtype=np.float32)
        else:
            data_resized = data

        # Percentile Normalization
        low_pct = float(config["normalization"]["lower_percentile"])
        high_pct = float(config["normalization"]["upper_percentile"])
        p_low = float(np.percentile(data_resized, low_pct))
        p_high = float(np.percentile(data_resized, high_pct))

        record["normalization_min"] = p_low
        record["normalization_max"] = p_high

        if p_high > p_low:
            norm_arr = (data_resized - p_low) / (p_high - p_low)
        else:
            norm_arr = np.zeros_like(data_resized, dtype=np.float32)

        out_min = float(config["normalization"]["output_min"])
        out_max = float(config["normalization"]["output_max"])
        norm_arr = np.clip(norm_arr * (out_max - out_min) + out_min, out_min, out_max).astype(np.float32)

        ensure_directories(resolved_processed)
        np.save(resolved_processed, norm_arr)

        record["processed_min"] = float(np.min(norm_arr))
        record["processed_max"] = float(np.max(norm_arr))
        record["processed_mean"] = float(np.mean(norm_arr))
        record["processed_std"] = float(np.std(norm_arr))
        record["status"] = "SUCCESS"

    except Exception as exc:
        record["status"] = "FAILED"
        record["error_message"] = f"Preprocessing error: {exc}"

    return record
