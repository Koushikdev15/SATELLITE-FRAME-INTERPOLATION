from __future__ import annotations

from typing import Any
from datetime import datetime
import pandas as pd

from satinterp.utils.timestamps import parse_utc_timestamp, compute_interval_seconds, is_valid_interval
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.Data.Sequences")


def generate_temporal_triples(manifest_df: pd.DataFrame, expected_interval_seconds: float = 600.0, tolerance_seconds: float = 90.0) -> pd.DataFrame:
    """Generate chronological t0 -> t1 -> t2 temporal sequences where t1 is midpoint between t0 and t2.
    
    Ensures:
    - No missing frames across intervals
    - No duplicate timestamps
    - Exact 10-minute cadence within tolerance for both t0->t1 and t1->t2
    - Maximum sliding triples for N consecutive valid frames is exactly N - 2
    """
    if manifest_df.empty:
        return pd.DataFrame()

    # Filter only valid processed/raw records
    df = manifest_df.copy()
    if "status" in df.columns:
        df = df[df["status"].isin(["SUCCESS", "SKIPPED_EXISTING"])]
    elif "is_valid" in df.columns:
        df = df[df["is_valid"] == True]

    if df.empty or len(df) < 3:
        logger.warning("Not enough valid frames to create temporal triples.")
        return pd.DataFrame()

    # Parse and sort chronologically
    df["dt_obj"] = df["timestamp_utc"].apply(parse_utc_timestamp)
    df = df.sort_values("dt_obj").drop_duplicates("timestamp_utc").reset_index(drop=True)

    triples = []
    n_frames = len(df)

    for i in range(n_frames - 2):
        row_t0 = df.iloc[i]
        row_t1 = df.iloc[i + 1]
        row_t2 = df.iloc[i + 2]

        dt0 = row_t0["dt_obj"]
        dt1 = row_t1["dt_obj"]
        dt2 = row_t2["dt_obj"]

        delta_01 = compute_interval_seconds(dt0, dt1)
        delta_12 = compute_interval_seconds(dt1, dt2)

        is_valid = (
            abs(delta_01 - expected_interval_seconds) <= tolerance_seconds and
            abs(delta_12 - expected_interval_seconds) <= tolerance_seconds
        )

        reason = "" if is_valid else f"Cadence mismatch: t0-t1={delta_01}s, t1-t2={delta_12}s"
        seq_id = f"seq_{row_t0.get('dt_obj').strftime('%Y%m%d_%H%M%S')}_{row_t2.get('dt_obj').strftime('%Y%m%d_%H%M%S')}"

        path_t0 = row_t0.get("processed_path", row_t0.get("file_path", ""))
        path_t1 = row_t1.get("processed_path", row_t1.get("file_path", ""))
        path_t2 = row_t2.get("processed_path", row_t2.get("file_path", ""))

        triples.append({
            "sequence_id": seq_id,
            "t0_path": path_t0,
            "t1_path": path_t1,
            "t2_path": path_t2,
            "t0_timestamp_utc": row_t0["timestamp_utc"],
            "t1_timestamp_utc": row_t1["timestamp_utc"],
            "t2_timestamp_utc": row_t2["timestamp_utc"],
            "delta_t0_t1_seconds": delta_01,
            "delta_t1_t2_seconds": delta_12,
            "interpolation_ratio": 0.5,
            "band": row_t0.get("band", "CMI_C13"),
            "region": row_t0.get("region", "gulf_of_mexico"),
            "is_valid": is_valid,
            "rejection_reason": reason
        })

    result_df = pd.DataFrame(triples)
    valid_count = result_df["is_valid"].sum() if not result_df.empty else 0
    logger.info(f"Generated {len(result_df)} candidate triples ({valid_count} accepted valid sequences).")
    return result_df
