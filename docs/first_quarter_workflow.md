# SatInterpNet — First-Quarter Technical Workflow Guide

This document explains the comprehensive data lifecycle implemented in the First Quarter of SatInterpNet (`Phases A through V`).

## Workflow Steps

1. **Environment Initialization:** Load YAML configurations (`configs/`) and initialize Google Earth Engine (`satinterp.gee.client.initialize_earth_engine`).
2. **Collection Inspection:** Query `NOAA/GOES/16/MCMIPF` (`CMI_C13` band) over the target date range and inspect exact observation counts (`144` images / day), timestamps, and time gaps (`scripts/inspect_goes_data.py`).
3. **GeoTIFF Export & Task Monitoring:** Submit clipping and export tasks to Google Drive (`scripts/collect_goes_dataset.py`, `scripts/check_gee_tasks.py`).
4. **Raw Validation & Quarantine:** Audit every downloaded GeoTIFF for readability, valid-pixel fraction ($\ge 0.80$), constant values, and SHA-256 duplicates (`scripts/validate_raw_dataset.py --quarantine-invalid`).
5. **Scientific Preprocessing:** Mask nodata values, replace non-finite pixels, resize to `256x256` (`bilinear`), normalize values to `[0.0, 1.0]` via 1st–99th percentiles, and output float32 `.npy` arrays (`scripts/preprocess_dataset.py`).
6. **Temporal Triple Generation:** Slide a 3-frame window across chronological valid observations (`t0`, `t1`, `t2`), ensuring exactly `N - 2` triples for `N` valid frames (`scripts/create_temporal_sequences.py`).
7. **Chronological Splitting & Leakage Audit:** Split triples chronologically by `t1` timestamp into `train.csv`, `validation.csv`, and `test.csv` while running strict set-intersection checks to ensure no source frame crosses split boundaries (`scripts/split_dataset.py`).
8. **PyTorch Data Pipeline Verification:** Instantiate `SatelliteInterpolationDataset` & `DataLoader`, check batch tensor shapes (`[B, 1, 256, 256]`), verify `tau = 0.5`, and save sample visualizations (`scripts/verify_dataset_pipeline.py`).
