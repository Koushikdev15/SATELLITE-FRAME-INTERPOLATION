from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import matplotlib.pyplot as plt

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from satinterp.utils.paths import resolve_path, ensure_directories
from satinterp.utils.logging import get_logger
from satinterp.data.dataset import create_dataloaders, SatelliteInterpolationDataset

logger = get_logger("SatInterpNet.VerifyDatasetPipeline")


def main() -> int:
    try:
        train_csv = resolve_path("datasets/metadata/train.csv")
        val_csv = resolve_path("datasets/metadata/validation.csv")
        test_csv = resolve_path("datasets/metadata/test.csv")

        logger.info("Initializing DataLoaders for verification...")
        loaders = create_dataloaders(train_csv, val_csv, test_csv, batch_size=4, num_workers=0)

        print("\n--- PyTorch Data Pipeline Verification ---")
        for split_name, loader in loaders.items():
            print(f"\n[{split_name.upper()} DataLoader]: {len(loader.dataset)} samples across {len(loader)} batches")
            if len(loader.dataset) == 0:
                continue

            batch = next(iter(loader))
            t0 = batch["image_t0"]
            t2 = batch["image_t2"]
            t1 = batch["target_t1"]
            tau = batch["tau"]
            seq_ids = batch["sequence_id"]

            print(f"  image_t0 shape:  {list(t0.shape)} | dtype: {t0.dtype} | min: {t0.min().item():.3f} | max: {t0.max().item():.3f}")
            print(f"  image_t2 shape:  {list(t2.shape)} | dtype: {t2.dtype} | min: {t2.min().item():.3f} | max: {t2.max().item():.3f}")
            print(f"  target_t1 shape: {list(t1.shape)} | dtype: {t1.dtype} | min: {t1.min().item():.3f} | max: {t1.max().item():.3f}")
            print(f"  tau shape:       {list(tau.shape)} | values: {tau.squeeze().tolist()}")
            print(f"  sequence IDs:    {seq_ids}")

            if torch.isnan(t0).any() or torch.isinf(t0).any() or torch.isnan(t1).any() or torch.isinf(t1).any():
                logger.error("NaN or Inf detected in tensor batch!")
                return 1

            if not torch.allclose(tau, torch.tensor(0.5)):
                logger.warning(f"Expected tau to be 0.5, found: {tau.squeeze().tolist()}")

            # Save sample batch visualization
            sample_dir = resolve_path("datasets/samples")
            ensure_directories(sample_dir)
            fig, axes = plt.subplots(1, 3, figsize=(12, 4))
            axes[0].imshow(t0[0, 0].numpy(), cmap="gray")
            axes[0].set_title("Input t0")
            axes[1].imshow(t1[0, 0].numpy(), cmap="gray")
            axes[1].set_title("Target t1 (Ground Truth)")
            axes[2].imshow(t2[0, 0].numpy(), cmap="gray")
            axes[2].set_title("Input t2")
            for ax in axes:
                ax.axis("off")
            plt.tight_layout()
            out_img = sample_dir / f"pipeline_sample_{split_name}.png"
            plt.savefig(out_img, dpi=150)
            plt.close(fig)
            logger.info(f"Saved visualization to {out_img}")

        logger.info("PyTorch data pipeline verification passed successfully!")
        return 0
    except Exception as exc:
        logger.error(f"Pipeline verification failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
