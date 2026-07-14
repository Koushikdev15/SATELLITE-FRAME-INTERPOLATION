from __future__ import annotations

import random
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader

from satinterp.utils.paths import resolve_path
from satinterp.utils.reproducibility import set_random_seeds
from satinterp.utils.logging import get_logger

logger = get_logger("SatInterpNet.Data.PyTorchDataset")


class SatelliteInterpolationDataset(Dataset):
    """PyTorch Dataset returning temporal triples (t0, t2 -> t1) for spatio-temporal interpolation.
    
    Each sample dictionary returns:
    {
        "image_t0": Tensor[1, H, W],
        "image_t2": Tensor[1, H, W],
        "target_t1": Tensor[1, H, W],
        "tau": Tensor[1],
        "sequence_id": str,
        "timestamps": {"t0": str, "t1": str, "t2": str}
    }
    
    Performs synchronized spatial transformations across all three frames to preserve physical geometry.
    """

    def __init__(self, manifest_path: str | Path | pd.DataFrame, transform: Any = None, return_metadata: bool = False, validate_on_load: bool = True):
        super().__init__()
        if isinstance(manifest_path, pd.DataFrame):
            self.df = manifest_path.reset_index(drop=True)
        else:
            resolved = resolve_path(manifest_path)
            if not resolved.exists():
                raise FileNotFoundError(f"Dataset manifest not found: {resolved}")
            self.df = pd.read_csv(resolved).reset_index(drop=True)

        # Ensure only valid triples are used
        if "is_valid" in self.df.columns:
            self.df = self.df[self.df["is_valid"] == True].reset_index(drop=True)

        self.transform = transform
        self.return_metadata = return_metadata
        self.validate_on_load = validate_on_load

    def __len__(self) -> int:
        return len(self.df)

    def _load_npy(self, path_str: str) -> np.ndarray:
        resolved = resolve_path(path_str)
        if not resolved.exists():
            raise FileNotFoundError(f"Processed array not found: {resolved}")
        arr = np.load(resolved)
        if arr.ndim == 2:
            arr = arr[np.newaxis, :, :]  # [1, H, W]
        return arr.astype(np.float32)

    def __getitem__(self, idx: int) -> dict[str, Any]:
        row = self.df.iloc[idx]
        
        arr_t0 = self._load_npy(row["t0_path"])
        arr_t1 = self._load_npy(row["t1_path"])
        arr_t2 = self._load_npy(row["t2_path"])

        if self.validate_on_load:
            if arr_t0.shape != arr_t1.shape or arr_t1.shape != arr_t2.shape:
                raise ValueError(f"Shape mismatch in sequence {row['sequence_id']}: {arr_t0.shape} vs {arr_t1.shape} vs {arr_t2.shape}")
            if not (np.isfinite(arr_t0).all() and np.isfinite(arr_t1).all() and np.isfinite(arr_t2).all()):
                raise ValueError(f"Non-finite values detected in sequence {row['sequence_id']}")

        # Synchronized spatial transformations (Random horizontal/vertical flip & 90-degree rotations)
        if self.transform:
            # Check if self.transform is a string flag like 'default_spatial' or custom callable
            if self.transform == "default_spatial" or getattr(self.transform, "is_synchronized", False):
                if random.random() > 0.5:
                    arr_t0 = np.flip(arr_t0, axis=2).copy()
                    arr_t1 = np.flip(arr_t1, axis=2).copy()
                    arr_t2 = np.flip(arr_t2, axis=2).copy()
                if random.random() > 0.5:
                    arr_t0 = np.flip(arr_t0, axis=1).copy()
                    arr_t1 = np.flip(arr_t1, axis=1).copy()
                    arr_t2 = np.flip(arr_t2, axis=1).copy()
                k_rot = random.randint(0, 3)
                if k_rot > 0:
                    arr_t0 = np.rot90(arr_t0, k=k_rot, axes=(1, 2)).copy()
                    arr_t1 = np.rot90(arr_t1, k=k_rot, axes=(1, 2)).copy()
                    arr_t2 = np.rot90(arr_t2, k=k_rot, axes=(1, 2)).copy()

        tensor_t0 = torch.from_numpy(arr_t0)
        tensor_t1 = torch.from_numpy(arr_t1)
        tensor_t2 = torch.from_numpy(arr_t2)
        tau = torch.tensor([float(row.get("interpolation_ratio", 0.5))], dtype=torch.float32)

        sample = {
            "image_t0": tensor_t0,
            "image_t2": tensor_t2,
            "target_t1": tensor_t1,
            "tau": tau,
            "sequence_id": str(row["sequence_id"])
        }

        if self.return_metadata:
            sample["timestamps"] = {
                "t0": str(row["t0_timestamp_utc"]),
                "t1": str(row["t1_timestamp_utc"]),
                "t2": str(row["t2_timestamp_utc"])
            }

        return sample


def _seed_worker(worker_id: int) -> None:
    worker_seed = torch.initial_seed() % 2**32
    np.random.seed(worker_seed)
    random.seed(worker_seed)


def create_dataloaders(
    train_manifest: str | Path | pd.DataFrame,
    val_manifest: str | Path | pd.DataFrame,
    test_manifest: str | Path | pd.DataFrame,
    batch_size: int = 8,
    num_workers: int = 0,
    pin_memory: bool = True,
    shuffle_train: bool = True,
    drop_last_train: bool = True,
    persistent_workers: bool = False,
    random_seed: int = 42,
    transform_train: Any = "default_spatial"
) -> dict[str, DataLoader]:
    """Factory function creating deterministic PyTorch DataLoaders for train, validation, and test splits."""
    set_random_seeds(random_seed)
    generator = torch.Generator()
    generator.manual_seed(random_seed)

    train_ds = SatelliteInterpolationDataset(train_manifest, transform=transform_train, return_metadata=True)
    val_ds = SatelliteInterpolationDataset(val_manifest, transform=None, return_metadata=True)
    test_ds = SatelliteInterpolationDataset(test_manifest, transform=None, return_metadata=True)

    pw_train = persistent_workers if num_workers > 0 else False
    pw_eval = persistent_workers if num_workers > 0 else False

    loaders = {
        "train": DataLoader(
            train_ds, batch_size=batch_size, shuffle=shuffle_train, num_workers=num_workers,
            pin_memory=pin_memory, drop_last=drop_last_train, worker_init_fn=_seed_worker,
            generator=generator, persistent_workers=pw_train
        ),
        "validation": DataLoader(
            val_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers,
            pin_memory=pin_memory, drop_last=False, worker_init_fn=_seed_worker,
            persistent_workers=pw_eval
        ),
        "test": DataLoader(
            test_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers,
            pin_memory=pin_memory, drop_last=False, worker_init_fn=_seed_worker,
            persistent_workers=pw_eval
        )
    }
    return loaders
