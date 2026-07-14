from __future__ import annotations

import os
import pytest
from satinterp.gee.client import initialize_earth_engine, EarthEngineInitializationError


def test_gee_initialization_missing_project(monkeypatch):
    monkeypatch.delenv("GEE_PROJECT_ID", raising=False)
    with pytest.raises(EarthEngineInitializationError, match="GEE_PROJECT_ID is not provided"):
        initialize_earth_engine(project_id="")


@pytest.mark.integration
def test_gee_initialization_integration():
    """Verify live Earth Engine initialization using GEE_PROJECT_ID."""
    initialize_earth_engine()
    import ee
    size = ee.ImageCollection("NOAA/GOES/16/MCMIPF").limit(5).size().getInfo()
    assert size == 5
