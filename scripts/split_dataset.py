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
from satinterp.data.splitting import split_dataset_chronologically

logger = get_logger("SatInterpNet.SplitDataset")


def main() -> int:
    parser = argparse.ArgumentParser(description="Perform chronological date-based dataset split into train, validation, and test CSVs.")
    parser.add_argument("--diagnostic", action="store_true", help="Use one_day_diagnostic split boundaries.")
    args = parser.parse_args()

    try:
        split_config = load_config("configs/dataset_split.yaml")
        seq_manifest_path = resolve_path("datasets/metadata/sequence_manifest.csv")
        if not seq_manifest_path.exists():
            logger.warning(f"Sequence manifest not found at {seq_manifest_path}. Run sequence creation first.")
            return 0

        df_seq = pd.read_csv(seq_manifest_path)
        logger.info(f"Splitting {len(df_seq)} candidate sequence records...")

        train_df, val_df, test_df, audit = split_dataset_chronologically(df_seq, split_config, use_diagnostic_split=args.diagnostic)

        meta_dir = resolve_path("datasets/metadata")
        meta_dir.mkdir(parents=True, exist_ok=True)

        train_df.to_csv(meta_dir / "train.csv", index=False, encoding="utf-8")
        val_df.to_csv(meta_dir / "validation.csv", index=False, encoding="utf-8")
        test_df.to_csv(meta_dir / "test.csv", index=False, encoding="utf-8")

        print("\n--- Chronological Split & Leakage Audit ---")
        print(f"Train Sequences:      {len(train_df)}")
        print(f"Validation Sequences: {len(val_df)}")
        print(f"Test Sequences:       {len(test_df)}")
        print(f"Leakage Free:         {audit['is_leakage_free']}")

        if not audit["is_leakage_free"]:
            logger.error(f"Data leakage detected across splits: {audit['leakage_details']}")
            return 1

        return 0
    except Exception as exc:
        logger.error(f"Dataset splitting failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
