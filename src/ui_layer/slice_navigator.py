"""Slice navigation controls for browsing through medical images."""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QSlider, QSpinBox, QPushButton
)
from PyQt5.QtCore import Qt, pyqtSignal


class SliceNavigator(QWidget):
    """Navigation widget for browsing image slices."""
    
    slice_changed = pyqtSignal(str, int)
    
    def __init__(self, parent=None):
        """Initialize slice navigator."""
        super().__init__(parent)
        self.max_slices = {"axial": 0, "coronal": 0, "sagittal": 0}
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        
        # Axial controls
        layout.addWidget(QLabel("<b>Axial (Z-axis)</b>"))
        axial_layout = self._create_slider_control("axial")
        layout.addLayout(axial_layout)
        
        # Coronal controls
        layout.addWidget(QLabel("<b>Coronal (Y-axis)</b>"))
        coronal_layout = self._create_slider_control("coronal")
        layout.addLayout(coronal_layout)
        
        # Sagittal controls
        layout.addWidget(QLabel("<b>Sagittal (X-axis)</b>"))
        sagittal_layout = self._create_slider_control("sagittal")
        layout.addLayout(sagittal_layout)
        
        layout.addStretch()
    
    def _create_slider_control(self, view_name: str) -> QHBoxLayout:
        """Create slider and spinbox controls for a view."""
        layout = QHBoxLayout()
        
        # Spinbox
        spinbox = QSpinBox()
        spinbox.setMinimum(0)
        spinbox.setMaximum(0)
        spinbox.valueChanged.connect(
            lambda v: self.slice_changed.emit(view_name, v)
        )
        setattr(self, f"{view_name}_spinbox", spinbox)
        
        # Slider
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(0)
        slider.setMaximum(0)
        slider.valueChanged.connect(spinbox.setValue)
        spinbox.valueChanged.connect(slider.setValue)
        setattr(self, f"{view_name}_slider", slider)
        
        # Previous/Next buttons
        prev_btn = QPushButton("◀")
        prev_btn.setMaximumWidth(40)
        prev_btn.clicked.connect(lambda: spinbox.setValue(spinbox.value() - 1))
        
        next_btn = QPushButton("▶")
        next_btn.setMaximumWidth(40)
        next_btn.clicked.connect(lambda: spinbox.setValue(spinbox.value() + 1))
        
        layout.addWidget(prev_btn)
        layout.addWidget(slider)
        layout.addWidget(next_btn)
        layout.addWidget(QLabel("Slice:"), 0)
        layout.addWidget(spinbox, 0)
        
        return layout
    
    def set_image_shape(self, shape: tuple) -> None:
        """Set image shape and update slider ranges."""
        d, h, w = shape
        self.max_slices = {"axial": d, "coronal": h, "sagittal": w}
        
        for view, max_val in self.max_slices.items():
            slider = getattr(self, f"{view}_slider")
            spinbox = getattr(self, f"{view}_spinbox")
            slider.setMaximum(max_val - 1)
            spinbox.setMaximum(max_val - 1)
            slider.setValue(max_val // 2)
