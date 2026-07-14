from __future__ import annotations

from typing import Any
from datetime import datetime, timezone
import ee

from satinterp.utils.timestamps import parse_utc_timestamp, format_utc_iso, compute_interval_seconds
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.GEE.Collection")


def get_goes_collection(config: dict[str, Any]) -> ee.ImageCollection:
    """Query and filter the GOES ImageCollection according to config specification."""
    collection_id = config["earth_engine"]["collection_id"]
    band = config["earth_engine"]["band"]
    start_date = config["date_range"]["start"]
    end_date = config["date_range"]["end"]

    collection = (
        ee.ImageCollection(collection_id)
        .filterDate(start_date, end_date)
        .select(band)
        .sort("system:time_start")
    )
    return collection


def get_study_region_geometry(config: dict[str, Any]) -> ee.Geometry.Rectangle:
    """Create an Earth Engine Rectangle geometry from configured bounding box coordinates."""
    region = config["region"]
    return ee.Geometry.Rectangle(
        [region["west"], region["south"], region["east"], region["north"]],
        proj="EPSG:4326",
        geodesic=False
    )


def inspect_collection_metadata(collection: ee.ImageCollection, config: dict[str, Any]) -> dict[str, Any]:
    """Inspect the queried collection, checking exact count, timestamps, intervals, and gaps."""
    count = collection.size().getInfo()
    logger.info(f"Collection inspection found {count} total observations.")

    if count == 0:
        return {"total_observations": 0, "images": []}

    # Fetch metadata of up to 500 images
    images_list = collection.toList(min(count, 500))
    n_inspect = min(count, 500)
    
    first_img = ee.Image(images_list.get(0))
    available_bands = first_img.bandNames().getInfo()
    projection_info = first_img.projection().getInfo()
    nominal_scale = first_img.projection().nominalScale().getInfo()

    image_records = []
    timestamps = []
    gaps_detected = []
    expected_interval = config["validation"]["expected_interval_minutes"] * 60.0
    tolerance = config["validation"]["interval_tolerance_seconds"]

    for i in range(n_inspect):
        img = ee.Image(images_list.get(i))
        img_id = img.id().getInfo()
        time_ms = img.get("system:time_start").getInfo()
        dt = datetime.fromtimestamp(time_ms / 1000.0, tz=timezone.utc)
        iso_str = format_utc_iso(dt)

        interval = None
        if i > 0:
            interval = (dt - timestamps[-1]).total_seconds()
            if abs(interval - expected_interval) > tolerance:
                gaps_detected.append({
                    "from_image": image_records[-1]["image_id"],
                    "to_image": img_id,
                    "interval_seconds": interval,
                    "expected_seconds": expected_interval
                })

        timestamps.append(dt)
        image_records.append({
            "index": i + 1,
            "image_id": img_id,
            "timestamp_utc": iso_str,
            "interval_seconds_from_previous": interval
        })

    report = {
        "satellite": config["satellite"]["name"],
        "collection_id": config["earth_engine"]["collection_id"],
        "band": config["earth_engine"]["band"],
        "start_date": config["date_range"]["start"],
        "end_date": config["date_range"]["end"],
        "total_observations": count,
        "available_bands": available_bands,
        "projection_crs": projection_info.get("crs"),
        "nominal_scale_meters": nominal_scale,
        "first_10_images": image_records[:10],
        "gaps_detected": gaps_detected,
        "is_verified_cadence": len(gaps_detected) == 0 and count > 0
    }
    return report
