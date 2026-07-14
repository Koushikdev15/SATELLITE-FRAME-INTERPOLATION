from __future__ import annotations

import pandas as pd
from satinterp.data.splitting import split_dataset_chronologically, check_dataset_leakage


def test_split_and_leakage_audit():
    records = [
        {"sequence_id": "s1", "t0_path": "p0.npy", "t1_path": "p1.npy", "t2_path": "p2.npy", "t1_timestamp_utc": "2024-08-01T02:00:00", "is_valid": True},
        {"sequence_id": "s2", "t0_path": "p3.npy", "t1_path": "p4.npy", "t2_path": "p5.npy", "t1_timestamp_utc": "2024-08-01T17:00:00", "is_valid": True},
        {"sequence_id": "s3", "t0_path": "p6.npy", "t1_path": "p7.npy", "t2_path": "p8.npy", "t1_timestamp_utc": "2024-08-01T21:00:00", "is_valid": True},
    ]
    df = pd.DataFrame(records)
    split_config = {
        "one_day_diagnostic": {
            "train": {"start": "2024-08-01T00:00:00", "end": "2024-08-01T15:59:59"},
            "validation": {"start": "2024-08-01T16:00:00", "end": "2024-08-01T19:59:59"},
            "test": {"start": "2024-08-01T20:00:00", "end": "2024-08-01T23:59:59"}
        }
    }
    train_df, val_df, test_df, audit = split_dataset_chronologically(df, split_config, use_diagnostic_split=True)
    assert len(train_df) == 1
    assert len(val_df) == 1
    assert len(test_df) == 1
    assert audit["is_leakage_free"] is True


def test_leakage_detection_when_shared():
    tdf = pd.DataFrame([{"t0_path": "shared.npy", "t1_path": "a.npy", "t2_path": "b.npy"}])
    vdf = pd.DataFrame([{"t0_path": "shared.npy", "t1_path": "c.npy", "t2_path": "d.npy"}])
    tsdf = pd.DataFrame()
    audit = check_dataset_leakage(tdf, vdf, tsdf)
    assert audit["is_leakage_free"] is False
    assert audit["train_val_overlap_count"] == 1
