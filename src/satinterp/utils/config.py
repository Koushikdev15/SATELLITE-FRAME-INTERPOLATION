from __future__ import annotations

from typing import Any
from pathlib import Path
import yaml

from satinterp.utils.paths import resolve_path


def load_config(config_path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file safely, resolving paths relative to project root."""
    resolved_path = resolve_path(config_path)
    if not resolved_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {resolved_path}")

    with open(resolved_path, "r", encoding="utf-8") as f:
        try:
            config = yaml.safe_load(f)
            if not isinstance(config, dict):
                raise ValueError(f"Configuration file {resolved_path} must define a YAML dictionary.")
            return config
        except yaml.YAMLError as exc:
            raise ValueError(f"Failed to parse YAML configuration at {resolved_path}: {exc}") from exc


def get_config_value(config: dict[str, Any], key_path: str, default: Any = None) -> Any:
    """Retrieve a nested dictionary value using dot notation (e.g., 'earth_engine.collection_id')."""
    keys = key_path.split(".")
    curr = config
    for k in keys:
        if not isinstance(curr, dict) or k not in curr:
            return default
        curr = curr[k]
    return curr
