from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import torch
from satinterp.data.dataset import SatelliteInterpolationDataset, create_dataloaders


@pytest.fixture
def synthetic_manifest(tmp_path):
    p0 = tmp_path / "img_t0.npy"
    p1 = tmp_path / "img_t1.npy"
    p2 = tmp_path / "img_t2.npy"
    
    np.save(p0, np.ones((256, 256), dtype=np.float32) * 0.2)
    np.save(p1, np.ones((256, 256), dtype=np.float32) * 0.5)
    np.save(p2, np.ones((256, 256), dtype=np.float32) * 0.8)
    
    records = [{
        "sequence_id": "seq_test",
        "t0_path": str(p0),
        "t1_path": str(p1),
        "t2_path": str(p2),
        "t0_timestamp_utc": "2024-08-01T00:00:00",
        "t1_timestamp_utc": "2024-08-01T00:10:00",
        "t2_timestamp_utc": "2024-08-01T00:20:00",
        "interpolation_ratio": 0.5,
        "is_valid": True
    }]
    return pd.DataFrame(records)


def test_pytorch_dataset_getitem(synthetic_manifest):
    ds = SatelliteInterpolationDataset(synthetic_manifest, return_metadata=True)
    assert len(ds) == 1
    sample = ds[0]
    
    assert sample["image_t0"].shape == (1, 256, 256)
    assert sample["target_t1"].shape == (1, 256, 256)
    assert sample["image_t2"].shape == (1, 256, 256)
    assert sample["tau"].item() == 0.5
    assert sample["sequence_id"] == "seq_test"
    assert sample["timestamps"]["t1"] == "2024-08-01T00:10:00"


def test_create_dataloaders(synthetic_manifest):
    loaders = create_dataloaders(synthetic_manifest, synthetic_manifest, synthetic_manifest, batch_size=1, num_workers=0)
    for split_name in ["train", "validation", "test"]:
        assert split_name in loaders
        batch = next(iter(loaders[split_name]))
        assert batch["image_t0"].shape == (1, 1, 256, 256)
