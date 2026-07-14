from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import ee

from satinterp.utils.paths import resolve_path, ensure_directories
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.GEE.TaskManager")


def load_export_tasks(tasks_json_path: str | Path = "datasets/metadata/export_tasks.json") -> list[dict[str, Any]]:
    """Load the export tasks record from JSON."""
    resolved = resolve_path(tasks_json_path)
    if not resolved.exists():
        return []
    with open(resolved, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_export_tasks(tasks: list[dict[str, Any]], tasks_json_path: str | Path = "datasets/metadata/export_tasks.json") -> None:
    """Save the export tasks list back to JSON."""
    resolved = resolve_path(tasks_json_path)
    ensure_directories(resolved)
    with open(resolved, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


def check_task_status(task_id: str) -> str:
    """Query Earth Engine for the state of a specific task ID."""
    if task_id == "DRY_RUN_TASK_ID":
        return "DRY_RUN"
    try:
        tasks = ee.batch.Task.list()
        for t in tasks:
            if str(t.id) == str(task_id):
                state = getattr(t.state, "value", str(t.state))
                return state.upper()
        return "UNKNOWN"
    except Exception as exc:
        logger.warning(f"Failed to query task state for {task_id}: {exc}")
        return "ERROR"


def monitor_and_update_tasks(tasks_json_path: str | Path = "datasets/metadata/export_tasks.json") -> dict[str, int]:
    """Check states of all recorded tasks, update JSON record, and return summary count."""
    tasks = load_export_tasks(tasks_json_path)
    if not tasks:
        logger.info("No export tasks recorded in export_tasks.json.")
        return {"TOTAL": 0, "READY": 0, "RUNNING": 0, "COMPLETED": 0, "FAILED": 0, "CANCELLED": 0, "DRY_RUN": 0}

    summary = {"TOTAL": len(tasks), "READY": 0, "RUNNING": 0, "COMPLETED": 0, "FAILED": 0, "CANCELLED": 0, "DRY_RUN": 0, "OTHER": 0}

    for task_rec in tasks:
        tid = task_rec.get("task_id")
        old_state = task_rec.get("task_state", "UNKNOWN")
        if old_state in ["COMPLETED", "FAILED", "CANCELLED", "DRY_RUN"]:
            state = old_state
        else:
            state = check_task_status(tid) if tid else "UNKNOWN"
            task_rec["task_state"] = state

        if state in summary:
            summary[state] += 1
        else:
            summary["OTHER"] += 1

        if state == "FAILED":
            logger.error(f"Task {tid} ({task_rec.get('filename')}) FAILED.")
        elif state == "COMPLETED" and old_state != "COMPLETED":
            logger.info(f"Task {tid} ({task_rec.get('filename')}) is now COMPLETED.")

    save_export_tasks(tasks, tasks_json_path)
    return summary
