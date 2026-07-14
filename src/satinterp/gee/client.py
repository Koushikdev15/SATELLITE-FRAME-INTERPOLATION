from __future__ import annotations

import os
from pathlib import Path
import ee
from dotenv import load_dotenv

from satinterp.utils.paths import get_project_root
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.GEE.Client")

# Ensure .env is loaded from project root with override=True
_dotenv_path = get_project_root() / ".env"
if _dotenv_path.exists():
    load_dotenv(dotenv_path=_dotenv_path, override=True)
else:
    load_dotenv(override=True)


class EarthEngineInitializationError(Exception):
    """Custom exception raised when Earth Engine fails to initialize or authenticate."""


def initialize_earth_engine(project_id: str | None = None) -> None:
    """Initialize Google Earth Engine safely using the configured Project ID.
    
    If no argument is supplied, loads the project ID from GEE_PROJECT_ID environment variable.
    Never repeatedly triggers authentication prompts during automated testing.
    """
    if project_id is None:
        project_id = os.getenv("GEE_PROJECT_ID")

    if not project_id:
        raise EarthEngineInitializationError(
            "GEE_PROJECT_ID is not provided and missing from the .env file."
        )

    try:
        ee.Initialize(project=project_id)
        logger.info(f"Google Earth Engine initialized successfully with Project ID: '{project_id}'")
    except Exception as error:
        error_str = str(error)
        if any(keyword in error_str for keyword in ["not found or deleted", "USER_PROJECT_DENIED", "400", "not enabled", "permission"]):
            err_msg = (
                f"\n[ERROR] Earth Engine failed to initialize with Project ID: '{project_id}'\n"
                "Reason: The Google Cloud project was not found, or the Earth Engine API is not enabled on this project.\n"
                "How to fix:\n"
                f"1. Go to Google Cloud Console: https://console.cloud.google.com/home/dashboard?project={project_id}\n"
                f"2. Ensure the Project ID '{project_id}' is correct and you have access to it.\n"
                "3. Go to APIs & Services -> Library -> Search for 'Earth Engine API' -> Click ENABLE.\n"
                "4. If this is a new project, make sure it is registered for Earth Engine use at https://code.earthengine.google.com/register"
            )
            logger.error(err_msg)
            raise EarthEngineInitializationError(err_msg) from error
        else:
            # Check if running under automated test environment where auth prompts would hang
            if os.getenv("PYTEST_CURRENT_TEST") or not os.isatty(0):
                err_msg = f"Earth Engine authentication required or token expired: {error}"
                logger.error(err_msg)
                raise EarthEngineInitializationError(err_msg) from error
            
            logger.warning("Earth Engine authentication required or token expired. Launching authentication flow...")
            try:
                ee.Authenticate()
                ee.Initialize(project=project_id)
                logger.info(f"Google Earth Engine initialized successfully with Project ID: '{project_id}'")
            except Exception as auth_error:
                raise EarthEngineInitializationError(f"Authentication / Initialization failed: {auth_error}") from auth_error
