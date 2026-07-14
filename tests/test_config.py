from __future__ import annotations

import pytest
from pathlib import Path
from satinterp.utils.config import load_config, get_config_value
from satinterp.utils.paths import resolve_path, get_project_root


def test_get_project_root():
    root = get_project_root()
    assert root.exists()
    assert (root / "configs").exists() or (root / "requirements.txt").exists()


def test_resolve_path():
    p = resolve_path("configs/project.yaml")
    assert p.is_absolute()
    assert p.exists()


def test_load_config_valid():
    cfg = load_config("configs/project.yaml")
    assert isinstance(cfg, dict)
    assert cfg["project"]["name"] == "SatInterpNet"


def test_get_config_value():
    cfg = load_config("configs/data_collection.yaml")
    val = get_config_value(cfg, "earth_engine.collection_id")
    assert val == "NOAA/GOES/16/MCMIPF"
    missing = get_config_value(cfg, "non.existent.key", default=999)
    assert missing == 999


def test_load_config_missing():
    with pytest.raises(FileNotFoundError):
        load_config("configs/non_existent_file.yaml")
