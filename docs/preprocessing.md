# SatInterpNet — Scientific Preprocessing Protocol

## 1. Preprocessing Pipeline (`scripts/preprocess_dataset.py`)
1. **Nodata Masking:** Native GeoTIFF nodata values (`rasterio.open().nodata`) are masked out.
2. **Non-Finite Replacement:** Missing `NaN` or `Inf` pixels inside valid frames are safely imputed using the median of finite valid pixels.
3. **Spatial Resizing:** Raw clipped rasters are resized to exactly `256 x 256` pixels using bilinear resampling (`Image.Resampling.BILINEAR`).
4. **Percentile Normalization:**
   $$\text{Normalized}(x) = \text{clip}\left(\frac{x - p_1}{p_{99} - p_1}, 0.0, 1.0\right)$$
   Where $p_1$ and $p_{99}$ represent the 1st and 99th percentiles of the valid raster intensities.
5. **Array Persistence:** Saved to disk as float32 NumPy arrays (`.npy`) in `datasets/processed/goes16/cmi_c13/`.

## 2. Quality Control & Statistics Scope
- **Minimum Valid Fraction:** Frames with less than `80%` (`0.80`) valid finite pixels are rejected or quarantined (`scripts/validate_raw_dataset.py`).
- **Statistics Scope (`training_only`):** While per-image percentile normalization is used for the prototype 1-day check, full research model training computes global normalization statistics exclusively over training split observations (`train.csv`).
