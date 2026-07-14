from __future__ import annotations

import sys
import argparse
from pathlib import Path
import pandas as pd

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.config import load_config
from satinterp.utils.paths import resolve_path
from satinterp.utils.logging import get_logger
from satinterp.data.preprocessing import preprocess_geotiff_to_npy

logger = get_logger("SatInterpNet.PreprocessDataset")


def main() -> int:
    parser = argparse.ArgumentParser(description="Preprocess validated GeoTIFF images into 256x256 float32 .npy arrays.")
    parser.add_argument("--force", action="store_true", help="Force overwrite existing processed .npy files.")
    args = parser.parse_args()

    try:
        config = load_config("configs/preprocessing.yaml")
        raw_dir = resolve_path("datasets/raw/goes16/cmi_c13")
        proc_dir = resolve_path("datasets/processed/goes16/cmi_c13")
        proc_dir.mkdir(parents=True, exist_ok=True)

        # Check validation report if available, else process all readable tifs in raw_dir
        val_report = resolve_path("datasets/metadata/validation_report.csv")
        if val_report.exists():
            vdf = pd.read_csv(val_report)
            valid_files = [raw_dir / f for f in vdf[vdf["is_valid"] == True]["filename"]]
        else:
            valid_files = list(raw_dir.glob("*.tif"))

        logger.info(f"Preprocessing {len(valid_files)} valid GeoTIFF files...")
        if not valid_files:
            logger.info("No valid GeoTIFF files found to preprocess.")
            return 0

        records = []
        success_cnt = 0
        for tif in valid_files:
            npy_name = tif.stem + ".npy"
            proc_path = proc_dir / npy_name
            rec = preprocess_geotiff_to_npy(tif, proc_path, config, force_overwrite=args.force)
            records.append(rec)
            if rec["status"] in ["SUCCESS", "SKIPPED_EXISTING"]:
                success_cnt += 1

        df = pd.DataFrame(records)
        out_path = resolve_path("datasets/metadata/preprocessing_manifest.csv")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_path, index=False, encoding="utf-8")

        logger.info(f"Preprocessing summary: {success_cnt}/{len(valid_files)} files processed successfully. Manifest saved to {out_path}")
        return 0
    except Exception as exc:
        logger.error(f"Preprocessing failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
