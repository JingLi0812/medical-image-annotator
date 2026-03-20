"""Windowing and display control for medical images."""

from typing import Union, Tuple
import numpy as np
from src.utils.logger import logger
from src.utils.constants import WINDOWING_PRESETS


class WindowingControl:
    """Control windowing (LUT) for medical image display."""
    
    def __init__(self, default_level: int = 0, default_width: int = 400):
        """
        Initialize WindowingControl.
        
        Args:
            default_level: Default window level (center)
            default_width: Default window width
        """
        self.level = default_level
        self.width = default_width
        self.presets = WINDOWING_PRESETS.copy()
    
    def apply_windowing(self, image: np.ndarray) -> np.ndarray:
        """
        Apply windowing to image.
        
        Args:
            image: Input image
            
        Returns:
            Windowed image (0-255 range)
        """
        try:
            # Calculate window bounds
            window_min = self.level - self.width / 2
            window_max = self.level + self.width / 2
            
            # Apply windowing
            windowed = np.clip(image, window_min, window_max)
            
            # Normalize to 0-255
            if window_max > window_min:
                windowed = (windowed - window_min) / (window_max - window_min) * 255
            else:
                windowed = np.zeros_like(windowed)
            
            return windowed.astype(np.uint8)
            
        except Exception as e:
            logger.error(f"Error applying windowing: {str(e)}")
            raise
    
    def set_level_width(self, level: int, width: int) -> None:
        """
        Set window level and width.
        
        Args:
            level: Window level (center)
            width: Window width
        """
        self.level = level
        self.width = max(1, width)  # Width must be at least 1
        logger.debug(f"Windowing set to level={level}, width={width}")
    
    def get_level_width(self) -> Tuple[int, int]:
        """
        Get current window level and width.
        
        Returns:
            Tuple of (level, width)
        """
        return self.level, self.width
    
    def adjust_level(self, delta: int) -> None:
        """
        Adjust window level by delta.
        
        Args:
            delta: Change in level
        """
        self.level += delta
        logger.debug(f"Level adjusted to {self.level}")
    
    def adjust_width(self, delta: int) -> None:
        """
        Adjust window width by delta.
        
        Args:
            delta: Change in width
        """
        self.width = max(1, self.width + delta)
        logger.debug(f"Width adjusted to {self.width}")
    
    def apply_preset(self, preset_name: str) -> bool:
        """
        Apply windowing preset.
        
        Args:
            preset_name: Name of preset (e.g., 'lung', 'bone')
            
        Returns:
            True if preset applied successfully
        """
        if preset_name in self.presets:
            preset = self.presets[preset_name]
            self.level = preset['level']
            self.width = preset['width']
            logger.info(f"Windowing preset '{preset_name}' applied")
            return True
        else:
            logger.warning(f"Unknown preset: {preset_name}")
            return False
    
    def get_preset_names(self) -> list:
        """
        Get list of available preset names.
        
        Returns:
            List of preset names
        """
        return list(self.presets.keys())
    
    def get_lut_lookup_table(self, size: int = 256) -> np.ndarray:
        """
        Generate lookup table (LUT) for windowing.
        
        Args:
            size: Size of LUT
            
        Returns:
            LUT as numpy array
        """
        lut = np.zeros(size, dtype=np.uint8)
        
        window_min = self.level - self.width / 2
        window_max = self.level + self.width / 2
        
        for i in range(size):
            if i < window_min:
                lut[i] = 0
            elif i > window_max:
                lut[i] = 255
            else:
                lut[i] = int((i - window_min) / (window_max - window_min) * 255)
        
        return lut
    
    def auto_level_width(self, image: np.ndarray) -> None:
        """
        Automatically set level and width based on image statistics.
        
        Args:
            image: Input image
        """
        try:
            img_min = np.min(image)
            img_max = np.max(image)
            
            self.level = int((img_min + img_max) / 2)
            self.width = int(img_max - img_min)
            
            logger.info(f"Auto windowing: level={self.level}, width={self.width}")
        except Exception as e:
            logger.error(f"Error in auto windowing: {str(e)}")
