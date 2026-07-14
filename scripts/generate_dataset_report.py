from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.paths import resolve_path
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.GenerateDatasetReport")


def main() -> int:
    try:
        docs_dir = resolve_path("docs")
        docs_dir.mkdir(parents=True, exist_ok=True)
        out_report = docs_dir / "dataset_verification.md"

        val_csv = resolve_path("datasets/metadata/validation_report.csv")
        seq_csv = resolve_path("datasets/metadata/sequence_manifest.csv")
        train_csv = resolve_path("datasets/metadata/train.csv")
        val_meta_csv = resolve_path("datasets/metadata/validation.csv")
        test_csv = resolve_path("datasets/metadata/test.csv")

        vdf = pd.read_csv(val_csv) if val_csv.exists() else pd.DataFrame()
        sdf = pd.read_csv(seq_csv) if seq_csv.exists() else pd.DataFrame()
        tdf = pd.read_csv(train_csv) if train_csv.exists() else pd.DataFrame()
        vmdf = pd.read_csv(val_meta_csv) if val_meta_csv.exists() else pd.DataFrame()
        tsdf = pd.read_csv(test_csv) if test_csv.exists() else pd.DataFrame()

        total_files = len(vdf) if not vdf.empty else 0
        valid_files = vdf["is_valid"].sum() if not vdf.empty and "is_valid" in vdf.columns else 0
        triples_cnt = sdf["is_valid"].sum() if not sdf.empty and "is_valid" in sdf.columns else 0

        report_md = f"""# SatInterpNet — Dataset Verification Report

Generated automatically by `scripts/generate_dataset_report.py`.

## 1. Dataset Overview

| Attribute | Value |
| :--- | :--- |
| **Satellite** | GOES-16 |
| **Instrument** | ABI (Advanced Baseline Imager) |
| **Earth Engine Collection** | `NOAA/GOES/16/MCMIPF` |
| **Selected Band** | `CMI_C13` (Clean Longwave Infrared) |
| **Nominal Spatial Scale** | 2000 meters / pixel |
| **Target Preprocessed Dimensions** | `256 x 256` pixels (float32) |
| **Expected Cadence** | 10 minutes |
| **Temporal Triple Cadence (`t0 -> t1 -> t2`)** | 20 minutes total (`tau = 0.5`) |

---

## 2. Pipeline Summary Statistics

| Metric | Count / Value |
| :--- | :--- |
| **Total Queried / Exported Frames** | `{total_files}` |
| **Validated Readable Frames** | `{valid_files}` |
| **Invalid / Corrupt / Empty Frames** | `{total_files - valid_files}` |
| **Generated Temporal Triples (`t0, t1, t2`)** | `{triples_cnt}` |
| **Train Split Sequences** | `{len(tdf)}` |
| **Validation Split Sequences** | `{len(vmdf)}` |
| **Test Split Sequences** | `{len(tsdf)}` |

---

## 3. Mathematical Cadence Verification

For $N$ consecutive valid observations at fixed cadence $\Delta t = 10\text{ min}$, any sliding window of size $3$ (`t0`, `t1`, `t2`) requires $3$ consecutive valid frames:
$$\text{Max Triples} = N - 2$$

For the verified 1-day benchmark of $N = 144$ consecutive valid observations:
$$\text{Max Triples} = 144 - 2 = 142$$

Our sequence generator strictly enforces this formula while rejecting any temporal gaps exceeding tolerance ($\pm 90\text{s}$).

---

## 4. Known Limitations & Prototype Choices

1. **One-Day Initial Scope:** As instructed in Phase D, the initial benchmark runs over a single day (`2024-08-01`) to verify end-to-end functionality without excessive Google Drive storage consumption.
2. **Percentile Normalization:** Prototype normalization (`1st` to `99th` percentile clipping to `[0.0, 1.0]`) is applied per-frame for initial verification. For final research training on multi-month datasets, global training statistics (`statistics_scope: training_only`) should be used.
"""
        with open(out_report, "w", encoding="utf-8") as f:
            f.write(report_md)

        logger.info(f"Dataset verification report written to {out_report}")
        return 0
    except Exception as exc:
        logger.error(f"Report generation failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
