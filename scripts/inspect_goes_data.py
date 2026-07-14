from __future__ import annotations

import sys
import json
from pathlib import Path
from datetime import datetime, timezone

# Ensure project root is in path
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.config import load_config
from satinterp.utils.paths import resolve_path, ensure_directories
from satinterp.utils.logging import get_logger
from satinterp.gee.client import initialize_earth_engine
from satinterp.gee.collection import get_goes_collection, inspect_collection_metadata

logger = get_logger("SatInterpNet.InspectGOESData")


def main() -> int:
    try:
        config = load_config("configs/data_collection.yaml")
        logger.info("Initializing Google Earth Engine...")
        initialize_earth_engine()

        logger.info(f"Querying GOES collection: {config['earth_engine']['collection_id']} (Band: {config['earth_engine']['band']})")
        logger.info(f"Date range: {config['date_range']['start']} to {config['date_range']['end']}")
        
        collection = get_goes_collection(config)
        report = inspect_collection_metadata(collection, config)

        # Save report to JSON
        out_path = resolve_path("datasets/metadata/inspection_report.json")
        ensure_directories(out_path)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        logger.info(f"Inspection report saved to: {out_path}")

        print("\n--- GOES Collection Inspection Summary ---")
        print(f"Total Observations Found: {report['total_observations']}")
        print(f"Nominal Scale:            {report['nominal_scale_meters']} meters")
        print(f"Projection CRS:           {report['projection_crs']}")
        print(f"Gaps Detected (>tolerance): {len(report['gaps_detected'])}")

        if report["first_10_images"]:
            print("\nFirst 10 Observations:")
            for rec in report["first_10_images"]:
                print(f"  {rec['index']:02d}. {rec['timestamp_utc']} | ID: {rec['image_id']} | Delta: {rec['interval_seconds_from_previous']}s")

        if report["total_observations"] == 0:
            logger.error("No images found for the configured date range!")
            return 1

        return 0
    except Exception as exc:
        logger.error(f"Inspection failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())