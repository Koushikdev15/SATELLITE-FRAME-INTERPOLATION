from __future__ import annotations

import sys
import argparse
from pathlib import Path

# Ensure project root is in path
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.config import load_config
from satinterp.utils.logging import get_logger
from satinterp.gee.client import initialize_earth_engine
from satinterp.gee.collection import get_goes_collection
from satinterp.gee.exporter import export_image_to_drive
from satinterp.gee.task_manager import load_export_tasks, save_export_tasks

logger = get_logger("SatInterpNet.ExportOneGOESImage")


def main() -> int:
    parser = argparse.ArgumentParser(description="Export a single GOES image to Google Drive.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Simulate export without submitting Earth Engine task.")
    group.add_argument("--submit", action="store_true", help="Submit the export task to Earth Engine.")
    args = parser.parse_args()

    try:
        config = load_config("configs/data_collection.yaml")
        initialize_earth_engine()

        collection = get_goes_collection(config)
        count = collection.size().getInfo()
        if count == 0:
            logger.error("No images found in configured date range to export.")
            return 1

        first_img = ee.Image(collection.first())
        task_info = export_image_to_drive(first_img, config, dry_run=args.dry_run)

        # Record task metadata if submitted or dry-run
        tasks = load_export_tasks()
        # Avoid duplicates by image_id
        if not any(t.get("image_id") == task_info["image_id"] and t.get("task_state") != "FAILED" for t in tasks):
            tasks.append(task_info)
            save_export_tasks(tasks)

        print("\n--- Single Image Export Status ---")
        print(f"Image ID:    {task_info['image_id']}")
        print(f"Timestamp:   {task_info['timestamp_utc']}")
        print(f"Filename:    {task_info['filename']}")
        print(f"Task ID:     {task_info['task_id']}")
        print(f"Task State:  {task_info['task_state']}")
        print(f"Drive Folder:{task_info['drive_folder']}")

        return 0
    except Exception as exc:
        logger.error(f"Single image export failed: {exc}")
        return 1


if __name__ == "__main__":
    import ee
    sys.exit(main())
