from __future__ import annotations

from typing import Any
from datetime import datetime, timezone
import ee

from satinterp.gee.collection import get_study_region_geometry
from satinterp.utils.timestamps import parse_utc_timestamp, format_compact_timestamp
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.GEE.Exporter")


def export_image_to_drive(image: ee.Image, config: dict[str, Any], custom_filename: str | None = None, folder_name: str | None = None, dry_run: bool = False) -> dict[str, Any]:
    """Clip and export a single Earth Engine image as a GeoTIFF to Google Drive."""
    region_geom = get_study_region_geometry(config)
    clipped_image = image.clip(region_geom)

    img_id = image.id().getInfo()
    time_ms = image.get("system:time_start").getInfo()
    dt = datetime.fromtimestamp(time_ms / 1000.0, tz=timezone.utc)
    
    if not custom_filename:
        compact_ts = format_compact_timestamp(dt)
        custom_filename = f"goes16_cmi_c13_{compact_ts}.tif"

    if not folder_name:
        folder_name = config["export"]["drive_folder"]

    scale = config["export"]["scale_meters"]
    crs = config["export"]["crs"]
    max_pixels = int(config["export"].get("max_pixels", 10000000000000))

    if dry_run:
        logger.info(f"[DRY-RUN] Would submit export for Image ID: {img_id}")
        logger.info(f"[DRY-RUN] Filename: {custom_filename} -> Google Drive Folder: '{folder_name}' (Scale: {scale}m, CRS: {crs})")
        return {
            "image_id": img_id,
            "timestamp_utc": dt.isoformat(),
            "filename": custom_filename,
            "drive_folder": folder_name,
            "task_id": "DRY_RUN_TASK_ID",
            "task_state": "DRY_RUN",
            "submitted_at": datetime.now(timezone.utc).isoformat()
        }

    task_desc = custom_filename.replace(".tif", "")
    task = ee.batch.Export.image.toDrive(
        image=clipped_image,
        description=task_desc,
        folder=folder_name,
        fileNamePrefix=task_desc,
        region=region_geom,
        scale=scale,
        crs=crs,
        maxPixels=max_pixels,
        fileFormat="GeoTIFF"
    )
    task.start()
    task_id = task.id
    logger.info(f"Export task submitted successfully: Task ID {task_id} -> '{custom_filename}'")

    return {
        "image_id": img_id,
        "timestamp_utc": dt.isoformat(),
        "filename": custom_filename,
        "drive_folder": folder_name,
        "task_id": str(task_id),
        "task_state": "SUBMITTED",
        "submitted_at": datetime.now(timezone.utc).isoformat()
    }
