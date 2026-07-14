import sys
import os

# Ensure the project root directory is in the Python path when running inside scripts/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.gee_client import initialize_gee


ee = initialize_gee()

collection = ee.ImageCollection(
    "NOAA/GOES/16/MCMIPF"
)

print(
    "GOES collection size:",
    collection.size().getInfo(),
)

print("GEE connection test passed.")