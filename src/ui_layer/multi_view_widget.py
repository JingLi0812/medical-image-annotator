"""Multi-view widget for displaying medical images in 3 orthogonal views."""

import numpy as np
from typing import Optional
from PyQt5.QtWidgets import QWidget, QGridLayout, QLabel
from PyQt5.QtCore import Qt, pyqtSignal
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from src.utils.logger import logger


class MultiViewWidget(QWidget):
    """Display medical images in 3 orthogonal views (Axial, Coronal, Sagittal)."""
    
    slice_changed = pyqtSignal(str, int)
    
    def __init__(self, parent=None):
        """Initialize multi-view widget."""
        super().__init__(parent)
        self.image_data: Optional[np.ndarray] = None
        self.current_slices = {"axial": 0, "coronal": 0, "sagittal": 0}
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI with 3 subplots."""
        layout = QGridLayout(self)
        layout.setSpacing(2)
        
        # Axial view (Z-axis)
        self.fig_axial = Figure(figsize=(3, 3), dpi=100)
        self.ax_axial = self.fig_axial.add_subplot(111)
        self.canvas_axial = FigureCanvas(self.fig_axial)
        self.label_axial = QLabel("Axial (Z-axis)")
        layout.addWidget(self.label_axial, 0, 0)
        layout.addWidget(self.canvas_axial, 1, 0)
        
        # Coronal view (Y-axis)
        self.fig_coronal = Figure(figsize=(3, 3), dpi=100)
        self.ax_coronal = self.fig_coronal.add_subplot(111)
        self.canvas_coronal = FigureCanvas(self.fig_coronal)
        self.label_coronal = QLabel("Coronal (Y-axis)")
        layout.addWidget(self.label_coronal, 0, 1)
        layout.addWidget(self.canvas_coronal, 1, 1)
        
        # Sagittal view (X-axis)
        self.fig_sagittal = Figure(figsize=(3, 3), dpi=100)
        self.ax_sagittal = self.fig_sagittal.add_subplot(111)
        self.canvas_sagittal = FigureCanvas(self.fig_sagittal)
        self.label_sagittal = QLabel("Sagittal (X-axis)")
        layout.addWidget(self.label_sagittal, 2, 0)
        layout.addWidget(self.canvas_sagittal, 3, 0)
        
        # Info area
        self.info_label = QLabel("No image loaded")
        self.info_label.setStyleSheet("background-color: #2D2D44; color: #E8E8E8; padding: 10px; border-radius: 4px;")
        layout.addWidget(self.info_label, 2, 1, 2, 1)
        
        # Style all axes
        for ax in [self.ax_axial, self.ax_coronal, self.ax_sagittal]:
            ax.set_facecolor("#1E1E2E")
            ax.axis('off')
    
    def set_image(self, image: np.ndarray) -> None:
        """Set image data and update all views."""
        if image.ndim != 3:
            logger.error(f"Multi-view expects 3D image, got {image.ndim}D")
            return
        
        self.image_data = image
        d, h, w = image.shape
        
        # Initialize slices to middle
        self.current_slices = {
            "axial": d // 2,
            "coronal": h // 2,
            "sagittal": w // 2
        }
        
        # Update display
        self._update_all_views()
        
        # Update info
        self.info_label.setText(
            f"<b>Image: {d}x{h}x{w}</b><br>"
            f"Min: {image.min():.0f} | Max: {image.max():.0f}"
        )
        
        logger.info(f"Multi-view image loaded: {image.shape}")
    
    def _update_all_views(self) -> None:
        """Update all three views."""
        if self.image_data is None:
            return
        
        d, h, w = self.image_data.shape
        
        # Axial view (Z-axis)
        axial_slice = self.image_data[self.current_slices["axial"], :, :]
        self.ax_axial.clear()
        self.ax_axial.imshow(axial_slice, cmap='gray')
        self.ax_axial.set_title(f"Z={self.current_slices['axial']}/{d-1}", color="#00D9FF", fontsize=10)
        self.ax_axial.axis('off')
        self.fig_axial.canvas.draw()
        
        # Coronal view (Y-axis)
        coronal_slice = self.image_data[:, self.current_slices["coronal"], :]
        self.ax_coronal.clear()
        self.ax_coronal.imshow(coronal_slice, cmap='gray')
        self.ax_coronal.set_title(f"Y={self.current_slices['coronal']}/{h-1}", color="#00D9FF", fontsize=10)
        self.ax_coronal.axis('off')
        self.fig_coronal.canvas.draw()
        
        # Sagittal view (X-axis)
        sagittal_slice = self.image_data[:, :, self.current_slices["sagittal"]]
        self.ax_sagittal.clear()
        self.ax_sagittal.imshow(sagittal_slice, cmap='gray')
        self.ax_sagittal.set_title(f"X={self.current_slices['sagittal']}/{w-1}", color="#00D9FF", fontsize=10)
        self.ax_sagittal.axis('off')
        self.fig_sagittal.canvas.draw()
    
    def set_slice(self, view: str, slice_num: int) -> None:
        """Set specific slice for a view."""
        if view not in self.current_slices:
            logger.warning(f"Unknown view: {view}")
            return
        
        self.current_slices[view] = slice_num
        self._update_all_views()
    
    def set_windowing(self, level: int, width: int) -> None:
        """Apply windowing (will be implemented for multi-view)."""
        logger.debug(f"Windowing level={level}, width={width}")
