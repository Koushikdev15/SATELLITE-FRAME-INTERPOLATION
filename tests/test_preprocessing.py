from __future__ import annotations

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from satinterp.data.preprocessing import preprocess_geotiff_to_npy
from satinterp.utils.config import load_config


@pytest.fixture
def raw_tif(tmp_path):
    file_path = tmp_path / "goes16_cmi_c13_20240801_000000.tif"
    data = np.linspace(100.0, 300.0, 100 * 100).reshape(1, 100, 100).astype(np.float32)
    data[0, 0, 0] = -9999.0  # Nodata
    transform = from_origin(-90.0, 30.0, 0.02, 0.02)
    
    with rasterio.open(
        file_path, "w",
        driver="GTiff",
        height=100, width=100,
        count=1, dtype=data.dtype,
        crs="EPSG:4326", transform=transform,
        nodata=-9999.0
    ) as dst:
        dst.write(data)
        
    return file_path


def test_preprocess_geotiff_to_npy(raw_tif, tmp_path):
    config = load_config("configs/preprocessing.yaml")
    out_npy = tmp_path / "processed_20240801_000000.npy"
    
    rec = preprocess_geotiff_to_npy(raw_tif, out_npy, config)
    assert rec["status"] == "SUCCESS"
    assert out_npy.exists()
    
    arr = np.load(out_npy)
    assert arr.shape == (256, 256)
    assert arr.dtype == np.float32
    assert np.isfinite(arr).all()
    assert np.min(arr) >= float(config["normalization"]["output_min"])
    assert np.max(arr) <= float(config["normalization"]["output_max"])
