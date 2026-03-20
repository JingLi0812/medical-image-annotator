"""Viewport widget for image display using napari or matplotlib."""

import numpy as np
from typing import Optional

try:
    import napari
    NAPARI_AVAILABLE = True
except (ImportError, Exception):
    NAPARI_AVAILABLE = False

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt

from src.utils.logger import logger


class ViewportWidget(QWidget):
    """Widget for displaying medical images using napari."""
    
    def __init__(self, parent=None):
        """
        Initialize ViewportWidget.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.image_data: Optional[np.ndarray] = None
        self.viewer: Optional[napari.Viewer] = None
        self.napari_available = NAPARI_AVAILABLE
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if self.napari_available:
            try:
                # Create napari viewer with safer initialization
                self.viewer = napari.Viewer(show=False)
                # Note: napari viewer embedding in PyQt5 requires special handling
                # For now, we'll use native napari window
                logger.info("napari viewer initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing napari viewer: {str(e)}")
                logger.error("Falling back to matplotlib viewer")
                self._create_matplotlib_ui(layout)
                self.napari_available = False
        else:
            self._create_matplotlib_ui(layout)
    
    def _create_fallback_ui(self, layout):
        """Create fallback UI if napari unavailable."""
        label = QLabel("napari not available\nPlease install: pip install napari")
        layout.addWidget(label)
        logger.warning("Using fallback UI - napari not available")
    
    def _create_matplotlib_ui(self, layout):
        """Create matplotlib-based viewer as fallback."""
        try:
            from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
            from matplotlib.figure import Figure
            
            self.figure = Figure(figsize=(5, 4), dpi=100)
            self.ax = self.figure.add_subplot(111)
            self.canvas = FigureCanvas(self.figure)
            layout.addWidget(self.canvas)
            logger.info("Using matplotlib viewer as display backend")
        except Exception as e:
            logger.error(f"Error creating matplotlib UI: {e}")
            label = QLabel("Unable to initialize image viewer\nError: " + str(e)[:100])
            layout.addWidget(label)
    
    def set_image(self, image: np.ndarray) -> None:
        """
        Set image to display.
        
        Args:
            image: Image array to display
        """
        self.image_data = image
        
        if self.viewer is not None:
            try:
                # Clear existing layers
                self.viewer.layers.clear()
                
                # Add image layer
                self.viewer.add_image(
                    image,
                    name="Image",
                    colormap="gray",
                    translate=(0, 0, 0),
                )
                
                logger.info(f"Image loaded in napari viewer: shape={image.shape}")
            except Exception as e:
                logger.error(f"Error displaying image in napari: {str(e)}")
        elif hasattr(self, 'canvas'):
            # Use matplotlib viewer
            try:
                # Handle 3D images by showing middle slice
                if image.ndim == 3:
                    display_image = image[image.shape[0] // 2, :, :]
                else:
                    display_image = image
                
                self.ax.clear()
                self.ax.imshow(display_image, cmap='gray')
                self.ax.axis('off')
                self.canvas.draw()
                logger.info(f"Image loaded in matplotlib viewer: shape={image.shape}")
            except Exception as e:
                logger.error(f"Error displaying image in matplotlib: {str(e)}")
    
    def set_windowing(self, level: int, width: int) -> None:
        """
        Set windowing parameters.
        
        Args:
            level: Window level (center)
            width: Window width
        """
        if self.viewer is None or len(self.viewer.layers) == 0:
            return
        
        try:
            # Calculate display range from level and width
            display_min = level - width / 2
            display_max = level + width / 2
            
            # Update image layer
            image_layer = self.viewer.layers[0]
            image_layer.contrast_limits = (display_min, display_max)
            
            logger.debug(f"Windowing updated: level={level}, width={width}")
        except Exception as e:
            logger.error(f"Error setting windowing: {str(e)}")
    
    def add_segmentation_layer(self, mask: np.ndarray, name: str = "Segmentation") -> None:
        """
        Add segmentation layer to viewer.
        
        Args:
            mask: Segmentation mask
            name: Layer name
        """
        if self.viewer is None:
            logger.warning("Cannot add layer - viewer not available")
            return
        
        try:
            self.viewer.add_labels(
                mask,
                name=name,
                opacity=0.5,
            )
            logger.info(f"Segmentation layer added: {name}")
        except Exception as e:
            logger.error(f"Error adding segmentation layer: {str(e)}")
    
    def add_points_layer(self, points: np.ndarray, name: str = "Points") -> None:
        """
        Add points layer to viewer.
        
        Args:
            points: Points array (N x 3 or N x 2)
            name: Layer name
        """
        if self.viewer is None:
            logger.warning("Cannot add layer - viewer not available")
            return
        
        try:
            self.viewer.add_points(
                points,
                name=name,
                size=10,
                edge_width=2,
                face_color="red",
                edge_color="white",
            )
            logger.info(f"Points layer added: {name}")
        except Exception as e:
            logger.error(f"Error adding points layer: {str(e)}")
    
    def reset(self) -> None:
        """Reset view to fit image."""
        if self.viewer is not None:
            try:
                self.viewer.reset_view()
                logger.info("View reset")
            except Exception as e:
                logger.error(f"Error resetting view: {str(e)}")
    
    def keyPressEvent(self, event):
        """Handle keyboard events."""
        # Pass events to napari viewer if available
        if not event.isAutoRepeat():
            if event.key() == Qt.Key_Delete:
                logger.debug("Delete key pressed")
            
        super().keyPressEvent(event)
