from __future__ import annotations

import sys
import os
from pathlib import Path

# Add project root and src/ to path so standalone scripts find satinterp package easily
_root = Path(__file__).resolve().parent.parent
_src = _root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.gee.client import initialize_earth_engine, EarthEngineInitializationError
import ee


def initialize_gee():
    """Backward compatibility wrapper for existing scripts and tests."""
    initialize_earth_engine()
    return ee