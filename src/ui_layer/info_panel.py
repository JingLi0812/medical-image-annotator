"""Real-time image information display panel."""

import numpy as np
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel


class InfoPanel(QWidget):
    """Display real-time image statistics and information."""
    
    def __init__(self, parent=None):
        """Initialize info panel."""
        super().__init__(parent)
        self.image_data: np.ndarray = None
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # Title
        title = QLabel("<b>📊 Image Information</b>")
        title.setStyleSheet("color: #00D9FF; font-size: 12px;")
        layout.addWidget(title)
        
        # Info labels
        self.shape_label = QLabel("Shape: -")
        self.dtype_label = QLabel("Data Type: -")
        self.min_label = QLabel("Min Value: -")
        self.max_label = QLabel("Max Value: -")
        self.mean_label = QLabel("Mean Value: -")
        self.std_label = QLabel("Std Dev: -")
        self.size_label = QLabel("Size: -")
        
        for label in [self.shape_label, self.dtype_label, self.min_label, 
                     self.max_label, self.mean_label, self.std_label, self.size_label]:
            label.setStyleSheet("color: #E8E8E8; font-size: 11px;")
            layout.addWidget(label)
        
        layout.addStretch()
    
    def update_info(self, image: np.ndarray) -> None:
        """Update panel with image statistics."""
        self.image_data = image
        
        self.shape_label.setText(f"<b>Shape:</b> {image.shape}")
        self.dtype_label.setText(f"<b>Data Type:</b> {image.dtype}")
        self.min_label.setText(f"<b>Min Value:</b> {image.min():.1f}")
        self.max_label.setText(f"<b>Max Value:</b> {image.max():.1f}")
        self.mean_label.setText(f"<b>Mean Value:</b> {image.mean():.1f}")
        self.std_label.setText(f"<b>Std Dev:</b> {image.std():.1f}")
        
        # Size in MB
        size_mb = image.nbytes / (1024 * 1024)
        self.size_label.setText(f"<b>Memory Size:</b> {size_mb:.2f} MB")
