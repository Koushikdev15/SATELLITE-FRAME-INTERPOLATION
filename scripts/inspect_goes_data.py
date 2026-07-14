from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime, timezone

import ee

from utils.gee_client import initialize_gee


COLLECTION_ID = "NOAA/GOES/16/MCMIPF"
BAND = "CMI_C13"

START_DATE = "2024-08-01T00:00:00"
END_DATE = "2024-08-02T00:00:00"


def format_timestamp(timestamp_ms: int) -> str:
    timestamp = datetime.fromtimestamp(
        timestamp_ms / 1000,
        tz=timezone.utc,
    )
    return timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")


def main() -> None:
    initialize_gee()

    collection = (
        ee.ImageCollection(COLLECTION_ID)
        .filterDate(START_DATE, END_DATE)
        .select(BAND)
        .sort("system:time_start")
    )

    count = collection.size().getInfo()

    print(f"Collection: {COLLECTION_ID}")
    print(f"Band: {BAND}")
    print(f"Start: {START_DATE}")
    print(f"End: {END_DATE}")
    print(f"Images found: {count}")

    if count == 0:
        print("No images were found.")
        return

    images = collection.toList(min(count, 10))

    print("\nFirst observations:")

    for index in range(min(count, 10)):
        image = ee.Image(images.get(index))

        image_id = image.id().getInfo()
        timestamp_ms = image.get("system:time_start").getInfo()

        print(
            f"{index + 1:02d}. "
            f"{format_timestamp(timestamp_ms)} | "
            f"{image_id}"
        )


if __name__ == "__main__":
    main()