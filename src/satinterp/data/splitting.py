from __future__ import annotations

from typing import Any
from datetime import datetime
import pandas as pd

from satinterp.utils.timestamps import parse_utc_timestamp
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.Data.Splitting")


def split_dataset_chronologically(sequence_manifest_df: pd.DataFrame, split_config: dict[str, Any], use_diagnostic_split: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Assign sequences chronologically into train, validation, and test sets based on target timestamp t1.
    
    Performs strict leakage checks across all splits to ensure no source frame (t0, t1, or t2) is shared across split boundaries.
    """
    if sequence_manifest_df.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), {"is_leakage_free": True}

    df = sequence_manifest_df[sequence_manifest_df["is_valid"] == True].copy()
    if df.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), {"is_leakage_free": True}

    df["t1_dt"] = df["t1_timestamp_utc"].apply(parse_utc_timestamp)

    cfg = split_config.get("one_day_diagnostic" if use_diagnostic_split else "final_one_month", {})
    if not cfg:
        cfg = split_config.get("final_one_month", {})

    def in_range(dt: datetime, rng: dict[str, str]) -> bool:
        start_dt = parse_utc_timestamp(rng["start"])
        end_dt = parse_utc_timestamp(rng["end"])
        return start_dt <= dt <= end_dt

    train_df = df[df["t1_dt"].apply(lambda d: in_range(d, cfg["train"]))].drop(columns=["t1_dt"]).copy()
    val_df = df[df["t1_dt"].apply(lambda d: in_range(d, cfg["validation"]))].drop(columns=["t1_dt"]).copy()
    test_df = df[df["t1_dt"].apply(lambda d: in_range(d, cfg["test"]))].drop(columns=["t1_dt"]).copy()

    leakage_audit = check_dataset_leakage(train_df, val_df, test_df)

    logger.info(f"Chronological split counts: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")
    if not leakage_audit["is_leakage_free"]:
        logger.warning(f"Data leakage detected! Shared frames: {leakage_audit['leakage_details']}")
    else:
        logger.info("Leakage check passed: No source frame occurs across split boundaries.")

    return train_df, val_df, test_df, leakage_audit


def check_dataset_leakage(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame) -> dict[str, Any]:
    """Verify that no source file path (t0, t1, t2) exists in more than one split."""
    def get_paths(df: pd.DataFrame) -> set[str]:
        if df.empty:
            return set()
        paths = set(df["t0_path"]).union(set(df["t1_path"])).union(set(df["t2_path"]))
        return {p for p in paths if p}

    train_paths = get_paths(train_df)
    val_paths = get_paths(val_df)
    test_paths = get_paths(test_df)

    overlap_tv = train_paths.intersection(val_paths)
    overlap_tt = train_paths.intersection(test_paths)
    overlap_vt = val_paths.intersection(test_paths)

    is_free = len(overlap_tv) == 0 and len(overlap_tt) == 0 and len(overlap_vt) == 0

    return {
        "is_leakage_free": is_free,
        "train_val_overlap_count": len(overlap_tv),
        "train_test_overlap_count": len(overlap_tt),
        "val_test_overlap_count": len(overlap_vt),
        "leakage_details": {
            "train_val_shared": list(overlap_tv)[:5],
            "train_test_shared": list(overlap_tt)[:5],
            "val_test_shared": list(overlap_vt)[:5]
        }
    }
