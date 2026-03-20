"""Utility helper functions."""

import os
from pathlib import Path
from typing import Union, List
import numpy as np


def get_file_size_mb(filepath: Union[str, Path]) -> float:
    """Get file size in megabytes."""
    return os.path.getsize(filepath) / (1024 * 1024)


def ensure_dir_exists(dirpath: Union[str, Path]) -> Path:
    """Ensure directory exists, create if not."""
    dirpath = Path(dirpath)
    dirpath.mkdir(parents=True, exist_ok=True)
    return dirpath


def get_supported_files(dirpath: Union[str, Path], extensions: List[str]) -> List[Path]:
    """Get all files with supported extensions in directory."""
    dirpath = Path(dirpath)
    files = []
    for ext in extensions:
        files.extend(dirpath.glob(f"*.{ext}"))
    return sorted(files)


def normalize_image(image: np.ndarray, target_min: float = 0, target_max: float = 1) -> np.ndarray:
    """Normalize image to target range."""
    img_min = image.min()
    img_max = image.max()
    
    if img_min == img_max:
        return np.ones_like(image) * (target_min + target_max) / 2
    
    normalized = (image - img_min) / (img_max - img_min)
    return normalized * (target_max - target_min) + target_min


def apply_windowing(image: np.ndarray, level: int, width: int) -> np.ndarray:
    """Apply windowing (LUT lookup table) to image."""
    img_min = level - width / 2
    img_max = level + width / 2
    
    windowed = np.clip(image, img_min, img_max)
    windowed = (windowed - img_min) / (img_max - img_min)
    
    return windowed


def calculate_dice_score(mask1: np.ndarray, mask2: np.ndarray) -> float:
    """Calculate Dice score between two binary masks."""
    intersection = np.sum(mask1 * mask2)
    sum_masks = np.sum(mask1) + np.sum(mask2)
    
    if sum_masks == 0:
        return 1.0 if np.array_equal(mask1, mask2) else 0.0
    
    return 2.0 * intersection / sum_masks


def calculate_iou(mask1: np.ndarray, mask2: np.ndarray) -> float:
    """Calculate Intersection over Union (IoU) between two binary masks."""
    intersection = np.sum(mask1 * mask2)
    union = np.sum((mask1 + mask2) > 0)
    
    if union == 0:
        return 1.0 if np.array_equal(mask1, mask2) else 0.0
    
    return intersection / union
