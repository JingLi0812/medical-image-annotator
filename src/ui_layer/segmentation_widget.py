"""Segmentation widget UI."""

from typing import Dict, Optional, Tuple
import numpy as np
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QSpinBox, QSlider, QListWidget,
                             QListWidgetItem, QColorDialog)
from PyQt5.QtCore import Qt, pyqtSignal, pyqtSlot
from PyQt5.QtGui import QColor

from .drawing_tools import FreehandTool, RectangleTool, CircleTool, PolygonTool, MagicWandTool


class SegmentationWidget(QWidget):
    """Widget for segmentation annotations."""
    
    annotation_created = pyqtSignal(np.ndarray, str)
    tool_changed = pyqtSignal(str)
    layer_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layers: Dict[str, Dict] = {}
        self.current_layer: Optional[str] = None
        self.current_tool = None
        self.brush_size = 5
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout(self)
        
        # Tool selection
        tool_layout = QHBoxLayout()
        tool_layout.addWidget(QLabel("Tool:"))
        self.tool_combo = QComboBox()
        self.tool_combo.addItems(["Freehand", "Rectangle", "Circle", "Polygon", "Magic Wand"])
        self.tool_combo.currentTextChanged.connect(self._on_tool_changed)
        tool_layout.addWidget(self.tool_combo)
        layout.addLayout(tool_layout)
        
        # Brush size
        brush_layout = QHBoxLayout()
        brush_layout.addWidget(QLabel("Brush Size:"))
        self.brush_spin = QSpinBox()
        self.brush_spin.setRange(1, 50)
        self.brush_spin.setValue(5)
        self.brush_spin.valueChanged.connect(self._on_brush_changed)
        brush_layout.addWidget(self.brush_spin)
        layout.addLayout(brush_layout)
        
        # Layer controls
        layer_layout = QHBoxLayout()
        layer_layout.addWidget(QLabel("Layer Name:"))
        self.layer_name_combo = QComboBox()
        layer_layout.addWidget(self.layer_name_combo)
        self.create_layer_btn = QPushButton("Create Layer")
        self.create_layer_btn.clicked.connect(self._on_create_layer)
        layer_layout.addWidget(self.create_layer_btn)
        layout.addLayout(layer_layout)
        
        # Layer list
        self.layer_list = QListWidget()
        self.layer_list.itemClicked.connect(self._on_layer_selected)
        layout.addWidget(self.layer_list)
        
        # Opacity control
        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("Opacity:"))
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(70)
        opacity_layout.addWidget(self.opacity_slider)
        layout.addLayout(opacity_layout)
        
        # Delete layer button
        self.delete_btn = QPushButton("Delete Layer")
        self.delete_btn.clicked.connect(self._on_delete_layer)
        layout.addWidget(self.delete_btn)
        
        self._on_tool_changed("Freehand")
    
    @pyqtSlot(str)
    def _on_tool_changed(self, tool_name: str):
        """Handle tool change."""
        if tool_name == "Freehand":
            self.current_tool = FreehandTool(self.brush_size)
        elif tool_name == "Rectangle":
            self.current_tool = RectangleTool()
        elif tool_name == "Circle":
            self.current_tool = CircleTool()
        elif tool_name == "Polygon":
            self.current_tool = PolygonTool()
        else:  # Magic Wand
            self.current_tool = MagicWandTool()
        
        self.tool_changed.emit(tool_name)
    
    @pyqtSlot(int)
    def _on_brush_changed(self, size: int):
        """Handle brush size change."""
        self.brush_size = size
        if isinstance(self.current_tool, FreehandTool):
            self.current_tool.brush_size = size
    
    @pyqtSlot()
    def _on_create_layer(self):
        """Create new segmentation layer."""
        layer_name = f"Layer {len(self.layers) + 1}"
        self.layers[layer_name] = {
            "mask": np.zeros((256, 256), dtype=np.uint8),
            "color": QColor(np.random.randint(0, 256), 
                          np.random.randint(0, 256), 
                          np.random.randint(0, 256)),
            "visible": True,
            "opacity": 0.7
        }
        item = QListWidgetItem(layer_name)
        self.layer_list.addItem(item)
        self.current_layer = layer_name
    
    @pyqtSlot()
    def _on_layer_selected(self, item: QListWidgetItem):
        """Handle layer selection."""
        self.current_layer = item.text()
        self.layer_changed.emit(self.current_layer)
    
    @pyqtSlot()
    def _on_delete_layer(self):
        """Delete selected layer."""
        if self.current_layer and self.current_layer in self.layers:
            del self.layers[self.current_layer]
            self.layer_list.clear()
            for name in self.layers:
                self.layer_list.addItem(name)
            self.current_layer = None
    
    def add_layer(self, name: str, mask: np.ndarray):
        """Add layer programmatically."""
        self.layers[name] = {
            "mask": mask.copy(),
            "color": QColor(255, 100, 100),
            "visible": True,
            "opacity": 0.7
        }
        item = QListWidgetItem(name)
        self.layer_list.addItem(item)
    
    def get_all_layers(self) -> Dict:
        """Get all layers."""
        return self.layers
    
    def export_combined_mask(self) -> Optional[np.ndarray]:
        """Export combined mask from all layers."""
        if not self.layers:
            return None
        
        combined = np.zeros((256, 256), dtype=np.uint8)
        for layer_data in self.layers.values():
            combined = np.maximum(combined, layer_data["mask"])
        
        return combined
