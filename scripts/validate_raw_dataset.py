from __future__ import annotations

import sys
import argparse
from pathlib import Path
import pandas as pd

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.paths import resolve_path
from satinterp.utils.logging import get_logger
from satinterp.data.validation import validate_raw_file, quarantine_invalid_file

logger = get_logger("SatInterpNet.ValidateRawDataset")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate raw GeoTIFF dataset.")
    parser.add_argument("--quarantine-invalid", action="store_true", help="Move invalid files to quarantine directory.")
    args = parser.parse_args()

    try:
        raw_dir = resolve_path("datasets/raw/goes16/cmi_c13")
        if not raw_dir.exists():
            logger.warning(f"Raw directory {raw_dir} does not exist yet. Run collector first.")
            return 0

        tif_files = list(raw_dir.glob("*.tif"))
        logger.info(f"Validating {len(tif_files)} GeoTIFF files in {raw_dir}...")

        if not tif_files:
            logger.info("No GeoTIFF files found to validate.")
            return 0

        records = []
        valid_cnt = 0
        for tif in tif_files:
            rec = validate_raw_file(tif)
            records.append(rec)
            if rec["is_valid"]:
                valid_cnt += 1
            elif args.quarantine_invalid:
                quarantine_invalid_file(tif)

        df = pd.DataFrame(records)
        out_path = resolve_path("datasets/metadata/validation_report.csv")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_path, index=False, encoding="utf-8")

        logger.info(f"Validation summary: {valid_cnt}/{len(tif_files)} valid files. Report saved to {out_path}")
        return 0
    except Exception as exc:
        logger.error(f"Validation failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
