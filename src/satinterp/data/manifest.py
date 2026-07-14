from __future__ import annotations

from pathlib import Path
from typing import Any
import pandas as pd

from satinterp.utils.paths import resolve_path, ensure_directories
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.Data.Manifest")


def load_manifest_csv(csv_path: str | Path) -> pd.DataFrame:
    """Load a CSV manifest into a pandas DataFrame."""
    resolved = resolve_path(csv_path)
    if not resolved.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(resolved, encoding="utf-8")
    except Exception as exc:
        logger.warning(f"Failed to read CSV manifest at {resolved}: {exc}")
        return pd.DataFrame()


def save_manifest_csv(df: pd.DataFrame, csv_path: str | Path, index: bool = False) -> None:
    """Save a pandas DataFrame to CSV, ensuring directories exist."""
    resolved = resolve_path(csv_path)
    ensure_directories(resolved)
    df.to_csv(resolved, index=index, encoding="utf-8")
    logger.info(f"Saved manifest to {resolved} ({len(df)} records).")


def append_record_to_csv(record: dict[str, Any], csv_path: str | Path, columns: list[str]) -> None:
    """Append a single dictionary record to a CSV file, creating header if needed."""
    resolved = resolve_path(csv_path)
    ensure_directories(resolved)
    
    file_exists = resolved.exists() and resolved.stat().st_size > 0
    df_new = pd.DataFrame([[record.get(col) for col in columns]], columns=columns)
    df_new.to_csv(resolved, mode="a", header=not file_exists, index=False, encoding="utf-8")
