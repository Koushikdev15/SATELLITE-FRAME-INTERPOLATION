from __future__ import annotations

import pandas as pd
from datetime import datetime, timedelta, timezone
from satinterp.data.sequences import generate_temporal_triples


def test_generate_temporal_triples_sliding_window():
    """Verify that N consecutive valid observations (10 min cadence) produce N - 2 valid triples."""
    n_frames = 10
    base_time = datetime(2024, 8, 1, 0, 0, 0, tzinfo=timezone.utc)
    records = []
    for i in range(n_frames):
        dt = base_time + timedelta(minutes=10 * i)
        records.append({
            "timestamp_utc": dt.isoformat(),
            "processed_path": f"path_{i}.npy",
            "status": "SUCCESS",
            "is_valid": True
        })
    df = pd.DataFrame(records)
    triples_df = generate_temporal_triples(df, expected_interval_seconds=600.0, tolerance_seconds=90.0)
    
    assert len(triples_df) == n_frames - 2
    assert triples_df["is_valid"].all()


def test_generate_temporal_triples_with_gap():
    """Verify that missing intervals reject the triple."""
    records = [
        {"timestamp_utc": "2024-08-01T00:00:00", "processed_path": "p0.npy", "status": "SUCCESS"},
        {"timestamp_utc": "2024-08-01T00:10:00", "processed_path": "p1.npy", "status": "SUCCESS"},
        {"timestamp_utc": "2024-08-01T00:40:00", "processed_path": "p2.npy", "status": "SUCCESS"},  # 30 min gap!
    ]
    df = pd.DataFrame(records)
    triples_df = generate_temporal_triples(df, expected_interval_seconds=600.0, tolerance_seconds=90.0)
    assert len(triples_df) == 1
    assert triples_df.iloc[0]["is_valid"] == False
