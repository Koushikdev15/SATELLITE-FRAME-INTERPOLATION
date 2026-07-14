from __future__ import annotations

from datetime import datetime, timezone
import pytest
from satinterp.utils.timestamps import (
    parse_utc_timestamp,
    format_utc_iso,
    format_compact_timestamp,
    compute_interval_seconds,
    is_valid_interval
)


def test_parse_utc_timestamp_iso():
    dt = parse_utc_timestamp("2024-08-01T00:10:00")
    assert dt.year == 2024
    assert dt.minute == 10
    assert dt.tzinfo == timezone.utc


def test_parse_utc_timestamp_compact():
    dt = parse_utc_timestamp("20240801_002000")
    assert dt.year == 2024
    assert dt.minute == 20
    assert dt.tzinfo == timezone.utc


def test_compute_interval_seconds():
    delta = compute_interval_seconds("2024-08-01T00:00:00", "2024-08-01T00:10:00")
    assert delta == 600.0


def test_is_valid_interval():
    assert is_valid_interval("2024-08-01T00:00:00", "2024-08-01T00:10:20", expected_seconds=600.0, tolerance_seconds=90.0)
    assert not is_valid_interval("2024-08-01T00:00:00", "2024-08-01T00:20:00", expected_seconds=600.0, tolerance_seconds=90.0)
