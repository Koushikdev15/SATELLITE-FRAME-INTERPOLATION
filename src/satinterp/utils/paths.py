from __future__ import annotations

import os
from pathlib import Path


def get_project_root() -> Path:
    """Return the absolute path to the repository root directory (SAT-RESEARCH)."""
    # Auto-discover the root directory by walking up from this file until we find pyproject.toml or configs/
    current = Path(__file__).resolve().parent
    while current != current.parent:
        if (current / "pyproject.toml").exists() or (current / "configs").exists() or (current / "requirements.txt").exists():
            return current
        current = current.parent
    return Path(__file__).resolve().parent.parent.parent.parent


def resolve_path(relative_or_absolute_path: str | Path) -> Path:
    """Resolve a path relative to the project root directory."""
    path = Path(relative_or_absolute_path)
    if path.is_absolute():
        return path
    return (get_project_root() / path).resolve()


def ensure_directories(*paths: str | Path) -> None:
    """Ensure that the given directories (or parent directories of files) exist."""
    for p in paths:
        path_obj = resolve_path(p)
        if path_obj.suffix:
            # Looks like a file path, ensure parent directory exists
            path_obj.parent.mkdir(parents=True, exist_ok=True)
        else:
            path_obj.mkdir(parents=True, exist_ok=True)
