"""Drawing tools for creating annotations."""

from abc import ABC, abstractmethod
from typing import List, Tuple
import numpy as np
from scipy import ndimage
from skimage.draw import line, polygon


class DrawingTool(ABC):
    """Base class for drawing tools."""
    
    @abstractmethod
    def generate_mask(self, canvas_shape: Tuple[int, int], points: List[Tuple[float, float]]) -> np.ndarray:
        """Generate mask from points."""
        pass


class FreehandTool(DrawingTool):
    """Freehand drawing tool."""
    
    def __init__(self, brush_size: int = 5):
        """Initialize with brush size."""
        self.brush_size = brush_size
    
    def generate_mask(self, canvas_shape: Tuple[int, int], points: List[Tuple[float, float]]) -> np.ndarray:
        """Generate freehand mask by connecting points."""
        mask = np.zeros(canvas_shape, dtype=np.uint8)
        
        if len(points) < 2:
            return mask
        
        radius = self.brush_size // 2
        for i in range(len(points) - 1):
            x1, y1 = int(points[i][0]), int(points[i][1])
            x2, y2 = int(points[i + 1][0]), int(points[i + 1][1])
            
            # Bresenham line algorithm
            rr, cc = line(y1, x1, y2, x2)
            
            # Draw circle at each point along line
            for r, c in zip(rr, cc):
                y_min = max(0, r - radius)
                y_max = min(canvas_shape[0], r + radius + 1)
                x_min = max(0, c - radius)
                x_max = min(canvas_shape[1], c + radius + 1)
                mask[y_min:y_max, x_min:x_max] = 1
        
        return mask


class RectangleTool(DrawingTool):
    """Rectangle drawing tool."""
    
    def generate_mask(self, canvas_shape: Tuple[int, int], points: List[Tuple[float, float]]) -> np.ndarray:
        """Generate rectangular mask."""
        mask = np.zeros(canvas_shape, dtype=np.uint8)
        
        if len(points) < 2:
            return mask
        
        x1, y1 = int(points[0][0]), int(points[0][1])
        x2, y2 = int(points[1][0]), int(points[1][1])
        
        x_min, x_max = min(x1, x2), max(x1, x2)
        y_min, y_max = min(y1, y2), max(y1, y2)
        
        mask[y_min:y_max+1, x_min:x_max+1] = 1
        
        return mask


class CircleTool(DrawingTool):
    """Circle drawing tool."""
    
    def generate_mask(self, canvas_shape: Tuple[int, int], points: List[Tuple[float, float]]) -> np.ndarray:
        """Generate circular mask."""
        mask = np.zeros(canvas_shape, dtype=np.uint8)
        
        if len(points) < 2:
            return mask
        
        cx, cy = int(points[0][0]), int(points[0][1])
        ex, ey = int(points[1][0]), int(points[1][1])
        
        radius = int(np.sqrt((cx - ex)**2 + (cy - ey)**2))
        
        if radius == 0:
            return mask
        
        yy, xx = np.ogrid[:canvas_shape[0], :canvas_shape[1]]
        dist = np.sqrt((xx - cx)**2 + (yy - cy)**2)
        mask[dist <= radius] = 1
        
        return mask


class PolygonTool(DrawingTool):
    """Polygon drawing tool."""
    
    def generate_mask(self, canvas_shape: Tuple[int, int], points: List[Tuple[float, float]]) -> np.ndarray:
        """Generate polygon mask."""
        mask = np.zeros(canvas_shape, dtype=np.uint8)
        
        if len(points) < 3:
            return mask
        
        coords = np.array([(int(p[1]), int(p[0])) for p in points])
        rr, cc = polygon(coords[:, 0], coords[:, 1], canvas_shape)
        mask[rr, cc] = 1
        
        return mask


class MagicWandTool(DrawingTool):
    """Magic wand (flood fill) tool."""
    
    def __init__(self, threshold: int = 50):
        """Initialize with threshold."""
        self.threshold = threshold
    
    def generate_mask(self, image: np.ndarray, points: List[Tuple[float, float]]) -> np.ndarray:
        """Generate mask by flood fill from starting point."""
        if len(points) == 0 or len(image.shape) < 2:
            return np.zeros(image.shape[:2], dtype=np.uint8)
        
        seed = (int(points[0][1]), int(points[0][0]))
        seed_value = image[seed]
        
        mask = np.abs(image.astype(float) - float(seed_value)) <= self.threshold
        
        return mask.astype(np.uint8)
