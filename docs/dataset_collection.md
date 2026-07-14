# SatInterpNet — Dataset Collection Specifications

## 1. Google Earth Engine Configuration
- **Project ID:** `satellite-project-502405`
- **Collection ID:** `NOAA/GOES/16/MCMIPF`
- **Band:** `CMI_C13` (10.3 µm Clean Longwave Infrared)
- **Cadence:** ~10 minutes

## 2. Study Region (Gulf of Mexico)
- **Bounding Box Coordinates:** `[-90.0°W, 24.0°S, -84.0°E, 30.0°N]`
- **CRS:** `EPSG:4326`
- **Export Resolution:** `2000` meters/pixel

## 3. Collection Modes (`scripts/collect_goes_dataset.py`)
- `--mode inspect`: Queries collection and prints observation manifest without exporting.
- `--mode one-image`: Exports the first valid image as a GeoTIFF benchmark.
- `--mode one-hour`: Exports 6 observations (1 hour).
- `--mode one-day`: Exports up to 144 observations (1 day).

> [!NOTE]
> Large multi-month exports are restricted unless `--allow-large-export` is passed explicitly to prevent accidental storage quota exhaustion.
