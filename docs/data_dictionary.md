# SatInterpNet — Data Dictionary & Manifest Schemas

This dictionary documents the exact columns inside each CSV tracking manifest in `datasets/metadata/`.

## 1. `collection_manifest.csv`
- `record_id`: Unique identifier formatted as `rec_<image_id>`.
- `satellite`: Satellite name (`GOES-16`).
- `instrument`: Instrument name (`ABI`).
- `collection_id`: Earth Engine collection (`NOAA/GOES/16/MCMIPF`).
- `band`: Selected band (`CMI_C13`).
- `image_id`: Original Earth Engine Image ID.
- `timestamp_utc`: ISO-8601 UTC observation time.
- `region_name`: Study region (`gulf_of_mexico`).
- `west`, `south`, `east`, `north`: Bounding coordinates.
- `scale_meters`: Export resolution (`2000`).
- `output_filename`: Local target GeoTIFF filename.
- `export_task_id`: Earth Engine batch export Task ID.
- `export_state`: Current Task State (`READY`, `RUNNING`, `COMPLETED`, `FAILED`).
- `local_file_path`: Relative path in `datasets/raw/goes16/cmi_c13/`.
- `created_at_utc`, `updated_at_utc`: Timestamps.

---

## 2. `validation_report.csv`
- `filename`: GeoTIFF basename.
- `timestamp_utc`: Extracted UTC timestamp.
- `is_readable`: Boolean (`True`/`False`).
- `width`, `height`, `band_count`: Raster dimensions.
- `crs`: Projection coordinate reference system.
- `nodata_value`: Native nodata fill value.
- `finite_pixel_fraction`: Ratio of valid finite pixels to total pixels.
- `minimum`, `maximum`, `mean`, `standard_deviation`: Valid pixel statistics.
- `is_constant`, `is_empty`: Anomaly indicators.
- `checksum`: SHA-256 digest string for duplicate checking.
- `is_duplicate`: Boolean indicating exact duplicate.
- `is_valid`: Final pass/fail boolean (`True` if $\ge 80\%$ valid fraction & non-constant).
- `error_message`: Readable rationale if invalid.

---

## 3. `preprocessing_manifest.csv`
- `raw_path`, `processed_path`: Source `.tif` and target `.npy` paths.
- `timestamp_utc`: Observation timestamp.
- `original_height`, `original_width`: Raw GeoTIFF dimensions.
- `processed_height`, `processed_width`: Output dimensions (`256 x 256`).
- `valid_fraction`: Ratio of valid pixels prior to replacement.
- `normalization_method`: Method applied (`percentile`).
- `normalization_min`, `normalization_max`: Computed percentile thresholds ($p_1, p_{99}$).
- `processed_min`, `processed_max`, `processed_mean`, `processed_std`: Final float32 statistics.
- `status`: Result status (`SUCCESS`, `SKIPPED_EXISTING`, `FAILED`).
- `error_message`: Rationale if failed.

---

## 4. `sequence_manifest.csv` (`train.csv`, `validation.csv`, `test.csv`)
- `sequence_id`: Unique triple ID `seq_<t0_compact>_<t2_compact>`.
- `t0_path`, `t1_path`, `t2_path`: Paths to float32 `.npy` arrays.
- `t0_timestamp_utc`, `t1_timestamp_utc`, `t2_timestamp_utc`: ISO-8601 timestamps.
- `delta_t0_t1_seconds`, `delta_t1_t2_seconds`: Exact interval differences (target: `600s`).
- `interpolation_ratio`: Temporal ratio $\tau = \frac{t_1 - t_0}{t_2 - t_0}$ (target: `0.5`).
- `band`, `region`: Metadata context.
- `is_valid`: Boolean indicating valid cadence.
- `rejection_reason`: Explanation if interval tolerance exceeded.
