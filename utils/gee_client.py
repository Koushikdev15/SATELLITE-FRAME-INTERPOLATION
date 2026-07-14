import os

import ee
from dotenv import load_dotenv


# Locate the .env file at the project root regardless of where the script is run
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(dotenv_path=dotenv_path, override=True)


def initialize_gee():
    project_id = os.getenv("GEE_PROJECT_ID")

    if not project_id:
        raise ValueError(
            "GEE_PROJECT_ID is missing from the .env file."
        )

    try:
        ee.Initialize(project=project_id)

        print("Google Earth Engine connected successfully.")
        print(f"Project ID: {project_id}")

    except Exception as error:
        error_str = str(error)
        if any(keyword in error_str for keyword in ["not found or deleted", "USER_PROJECT_DENIED", "400", "not enabled", "permission"]):
            print(f"\n[ERROR] Earth Engine failed to initialize with Project ID: '{project_id}'")
            print("Reason: The Google Cloud project was not found, or the Earth Engine API is not enabled on this project.")
            print("\nHow to fix:")
            print(f"1. Go to Google Cloud Console: https://console.cloud.google.com/home/dashboard?project={project_id}")
            print(f"2. Ensure the Project ID '{project_id}' is correct and you have access to it.")
            print("3. Go to APIs & Services -> Library -> Search for 'Earth Engine API' -> Click ENABLE.")
            print("4. If this is a new project, make sure it is registered for Earth Engine use at https://code.earthengine.google.com/register")
            raise error
        else:
            print("Earth Engine authentication required or token expired. Launching authentication flow...")
            ee.Authenticate()
            ee.Initialize(project=project_id)
            print("Google Earth Engine connected successfully.")
            print(f"Project ID: {project_id}")

    return ee