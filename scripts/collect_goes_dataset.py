from __future__ import annotations

import sys
import argparse
from pathlib import Path
from datetime import datetime, timezone
import ee

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.config import load_config
from satinterp.utils.logging import get_logger
from satinterp.gee.client import initialize_earth_engine
from satinterp.gee.collection import get_goes_collection, inspect_collection_metadata
from satinterp.gee.exporter import export_image_to_drive
from satinterp.gee.task_manager import load_export_tasks, save_export_tasks, check_task_status
from satinterp.data.manifest import append_record_to_csv, load_manifest_csv

logger = get_logger("SatInterpNet.CollectGOESDataset")


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect GOES-16 dataset via Google Earth Engine.")
    parser.add_argument("--mode", required=True, choices=["inspect", "one-image", "one-hour", "one-day"], help="Collection mode.")
    parser.add_argument("--allow-large-export", action="store_true", help="Allow exports larger than 1 day.")
    parser.add_argument("--dry-run", action="store_true", help="Inspect without submitting tasks.")
    args = parser.parse_args()

    try:
        config = load_config("configs/data_collection.yaml")
        initialize_earth_engine()

        collection = get_goes_collection(config)
        count = collection.size().getInfo()
        logger.info(f"Collection mode '{args.mode}' queried {count} total frames.")

        if count == 0:
            logger.error("No observations available in configured date range.")
            return 1

        if args.mode == "inspect":
            report = inspect_collection_metadata(collection, config)
            print(f"Inspection Complete: {report['total_observations']} images found.")
            return 0

        n_export = 1 if args.mode == "one-image" else (6 if args.mode == "one-hour" else count)
        if n_export > 144 and not args.allow-large-export:
            logger.warning(f"Large export requested ({n_export} frames). Capping at 144 frames (1 day) unless --allow-large-export is passed.")
            n_export = min(n_export, 144)

        images_list = collection.toList(n_export)
        tasks_record = load_export_tasks()
        existing_task_ids = {t["image_id"]: t["task_state"] for t in tasks_record}

        manifest_cols = [
            "record_id", "satellite", "instrument", "collection_id", "band",
            "image_id", "timestamp_utc", "expected_previous_timestamp", "expected_next_timestamp",
            "interval_from_previous_seconds", "region_name", "west", "south", "east", "north",
            "scale_meters", "output_filename", "export_task_id", "export_state", "local_file_path",
            "created_at_utc", "updated_at_utc"
        ]

        active_tasks = sum(1 for t in tasks_record if t.get("task_state") in ["READY", "RUNNING", "SUBMITTED"])
        max_active = int(config["export"].get("max_active_tasks", 3))

        submitted_cnt = 0
        for i in range(n_export):
            img = ee.Image(images_list.get(i))
            img_id = img.id().getInfo()

            if img_id in existing_task_ids and existing_task_ids[img_id] not in ["FAILED", "CANCELLED"]:
                logger.info(f"Skipping already submitted/completed frame {i+1}/{n_export}: {img_id}")
                continue

            if not args.dry-run and active_tasks >= max_active:
                logger.warning(f"Reached max active task limit ({max_active}). Stopping submission batch. Run script again later to resume!")
                break

            task_info = export_image_to_drive(img, config, dry_run=args.dry_run)
            tasks_record.append(task_info)
            save_export_tasks(tasks_record)

            if not args.dry_run:
                active_tasks += 1

            record = {
                "record_id": f"rec_{img_id.replace('/', '_')}",
                "satellite": config["satellite"]["name"],
                "instrument": config["satellite"]["instrument"],
                "collection_id": config["earth_engine"]["collection_id"],
                "band": config["earth_engine"]["band"],
                "image_id": img_id,
                "timestamp_utc": task_info["timestamp_utc"],
                "region_name": config["region"]["name"],
                "west": config["region"]["west"],
                "south": config["region"]["south"],
                "east": config["region"]["east"],
                "north": config["region"]["north"],
                "scale_meters": config["export"]["scale_meters"],
                "output_filename": task_info["filename"],
                "export_task_id": task_info["task_id"],
                "export_state": task_info["task_state"],
                "local_file_path": f"datasets/raw/goes16/cmi_c13/{task_info['filename']}",
                "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "updated_at_utc": datetime.now(timezone.utc).isoformat()
            }
            append_record_to_csv(record, "datasets/metadata/collection_manifest.csv", manifest_cols)
            submitted_cnt += 1

        logger.info(f"Collection mode '{args.mode}' complete: submitted {submitted_cnt} new exports.")
        return 0
    except Exception as exc:
        logger.error(f"Collection failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
