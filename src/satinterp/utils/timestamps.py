from __future__ import annotations

from datetime import datetime, timezone


def parse_utc_timestamp(timestamp_str: str) -> datetime:
    """Parse an ISO format string or GOES filename timestamp into a timezone-aware UTC datetime."""
    # Handle standard ISO strings (e.g. 2024-08-01T00:00:00 or 2024-08-01 00:00:00 UTC)
    s = timestamp_str.replace(" UTC", "").replace("Z", "")
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        # Try compact format e.g. 20240801_000000
        try:
            dt = datetime.strptime(s, "%Y%m%d_%H%M%S")
            return dt.replace(tzinfo=timezone.utc)
        except ValueError as exc:
            raise ValueError(f"Could not parse timestamp string: {timestamp_str}") from exc


def format_utc_iso(dt: datetime) -> str:
    """Format a datetime as standard UTC ISO format: YYYY-MM-DDTHH:MM:SS."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    dt_utc = dt.astimezone(timezone.utc)
    return dt_utc.strftime("%Y-%m-%dT%H:%M:%S")


def format_compact_timestamp(dt: datetime) -> str:
    """Format a datetime as compact string suitable for filenames: YYYYMMDD_HHMMSS."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    dt_utc = dt.astimezone(timezone.utc)
    return dt_utc.strftime("%Y%m%d_%H%M%S")


def compute_interval_seconds(dt1: datetime | str, dt2: datetime | str) -> float:
    """Compute the time difference in seconds between dt2 and dt1 (dt2 - dt1)."""
    if isinstance(dt1, str):
        dt1 = parse_utc_timestamp(dt1)
    if isinstance(dt2, str):
        dt2 = parse_utc_timestamp(dt2)
    return (dt2 - dt1).total_seconds()


def is_valid_interval(dt1: datetime | str, dt2: datetime | str, expected_seconds: float = 600.0, tolerance_seconds: float = 90.0) -> bool:
    """Check whether the interval between dt1 and dt2 matches the expected cadence within tolerance."""
    delta = abs(compute_interval_seconds(dt1, dt2) - expected_seconds)
    return delta <= tolerance_seconds
