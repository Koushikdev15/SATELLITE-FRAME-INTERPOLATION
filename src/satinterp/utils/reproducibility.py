from __future__ import annotations

import random
import os
import numpy as np
import torch


def set_random_seeds(seed: int = 42) -> None:
    """Set random seed across Python, NumPy, and PyTorch for exact reproducibility."""
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
