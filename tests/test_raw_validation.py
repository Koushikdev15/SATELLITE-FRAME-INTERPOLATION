from __future__ import annotations

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from satinterp.data.validation import validate_raw_file, compute_file_sha256


@pytest.fixture
def synthetic_geotiff(tmp_path):
    file_path = tmp_path / "goes16_cmi_c13_20240801_000000.tif"
    data = np.random.uniform(200.0, 300.0, size=(1, 64, 64)).astype(np.float32)
    transform = from_origin(-90.0, 30.0, 0.02, 0.02)
    
    with rasterio.open(
        file_path, "w",
        driver="GTiff",
        height=64, width=64,
        count=1, dtype=data.dtype,
        crs="EPSG:4326", transform=transform,
        nodata=-9999.0
    ) as dst:
        dst.write(data)
        
    return file_path


def test_compute_file_sha256(synthetic_geotiff):
    hash_val = compute_file_sha256(synthetic_geotiff)
    assert len(hash_val) == 64
    assert isinstance(hash_val, str)


def test_validate_raw_file_valid(synthetic_geotiff):
    rec = validate_raw_file(synthetic_geotiff)
    assert rec["is_readable"] is True
    assert rec["is_valid"] is True
    assert rec["finite_pixel_fraction"] == 1.0
    assert rec["width"] == 64
    assert rec["height"] == 64


def test_validate_raw_file_missing(tmp_path):
    rec = validate_raw_file(tmp_path / "non_existent.tif")
    assert rec["is_readable"] is False
    assert rec["is_valid"] is False
