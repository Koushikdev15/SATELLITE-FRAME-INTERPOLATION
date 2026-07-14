from __future__ import annotations

import sys
import argparse
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.logging import get_logger
from satinterp.gee.client import initialize_earth_engine
from satinterp.gee.task_manager import monitor_and_update_tasks

logger = get_logger("SatInterpNet.CheckGEETasks")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Earth Engine task statuses.")
    parser.add_argument("--tasks-file", default="datasets/metadata/export_tasks.json", help="Path to JSON file tracking tasks.")
    args = parser.parse_args()

    try:
        initialize_earth_engine()
        summary = monitor_and_update_tasks(args.tasks_file)

        print("\n--- GEE Export Task Summary ---")
        for state, cnt in summary.items():
            print(f"  {state:10s}: {cnt}")

        return 0
    except Exception as exc:
        logger.error(f"Task check failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
