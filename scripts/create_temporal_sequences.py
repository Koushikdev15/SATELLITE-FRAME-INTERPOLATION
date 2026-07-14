from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.config import load_config
from satinterp.utils.paths import resolve_path
from satinterp.utils.logging import get_logger
from satinterp.data.sequences import generate_temporal_triples

logger = get_logger("SatInterpNet.CreateTemporalSequences")


def main() -> int:
    try:
        config = load_config("configs/data_collection.yaml")
        manifest_path = resolve_path("datasets/metadata/preprocessing_manifest.csv")
        if not manifest_path.exists() or manifest_path.stat().st_size == 0:
            # Fallback to collection manifest or validation report
            manifest_path = resolve_path("datasets/metadata/validation_report.csv")
            if not manifest_path.exists():
                logger.warning(f"No manifest found at {manifest_path} to create sequences from.")
                return 0

        df_in = pd.read_csv(manifest_path)
        logger.info(f"Creating temporal triples from {len(df_in)} manifest records...")

        expected_sec = float(config["validation"].get("expected_interval_minutes", 10)) * 60.0
        tolerance_sec = float(config["validation"].get("interval_tolerance_seconds", 90))

        triples_df = generate_temporal_triples(df_in, expected_interval_seconds=expected_sec, tolerance_seconds=tolerance_sec)
        
        out_path = resolve_path("datasets/metadata/sequence_manifest.csv")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        triples_df.to_csv(out_path, index=False, encoding="utf-8")

        valid_cnt = triples_df["is_valid"].sum() if not triples_df.empty else 0
        logger.info(f"Generated {valid_cnt} valid triples (total {len(triples_df)} candidates). Saved to {out_path}")
        return 0
    except Exception as exc:
        logger.error(f"Sequence creation failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
