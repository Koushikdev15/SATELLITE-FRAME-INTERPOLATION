from __future__ import annotations

import logging
import sys
from pathlib import Path

from satinterp.utils.paths import resolve_path, ensure_directories


def get_logger(name: str = "SatInterpNet", log_file: str | Path | None = None, level: int = logging.INFO) -> logging.Logger:
    """Get a configured structured logger with console and optional file handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Prevent duplicating handlers when called multiple times
    if not logger.handlers:
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S UTC"
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # File handler if specified
        if log_file:
            resolved_log_path = resolve_path(log_file)
            ensure_directories(resolved_log_path)
            file_handler = logging.FileHandler(resolved_log_path, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger
