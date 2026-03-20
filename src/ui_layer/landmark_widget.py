"""Landmark points widget UI."""

from typing import List, Dict
import numpy as np
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QTableWidget, QTableWidgetItem)
from PyQt5.QtCore import Qt, pyqtSignal, pyqtSlot

from ..models.annotation import Point


class LandmarkWidget(QWidget):
    """Widget for landmark point annotations."""
    
    annotation_created = pyqtSignal(list)
    point_added = pyqtSignal(object)
    point_removed = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.landmark_sets = {
            "Spine": ["L1", "L2", "L3", "L4", "L5", "S1"],
            "Lung": ["Hilum", "Apex", "Base", "Mediastinum"],
            "Cardiac": ["LV", "RV", "RA", "LA"],
            "Brain": ["AC", "PC", "Midline"]
        }
        
        self.points: List[Point] = []
        self.current_landmark_set = "Spine"
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout(self)
        
        # Landmark set selection
        set_layout = QHBoxLayout()
        set_layout.addWidget(QLabel("Landmark Set:"))
        self.set_combo = QComboBox()
        self.set_combo.addItems(list(self.landmark_sets.keys()) + ["Custom"])
        self.set_combo.currentTextChanged.connect(self._on_set_changed)
        set_layout.addWidget(self.set_combo)
        layout.addLayout(set_layout)
        
        # Points table
        self.points_table = QTableWidget(0, 4)
        self.points_table.setHorizontalHeaderLabels(["Label", "X", "Y", "Z"])
        layout.addWidget(QLabel("Points:"))
        layout.addWidget(self.points_table)
        
        # Clear button
        self.clear_btn = QPushButton("Clear All Points")
        self.clear_btn.clicked.connect(self._on_clear)
        layout.addWidget(self.clear_btn)
        
        # Distance table
        self.distance_table = QTableWidget(0, 3)
        self.distance_table.setHorizontalHeaderLabels(["Point 1", "Point 2", "Distance"])
        layout.addWidget(QLabel("Inter-point Distances:"))
        layout.addWidget(self.distance_table)
    
    @pyqtSlot(str)
    def _on_set_changed(self, set_name: str):
        """Handle landmark set change."""
        self.current_landmark_set = set_name
        self._clear_points()
    
    @pyqtSlot()
    def _on_clear(self):
        """Clear all points."""
        self._clear_points()
    
    def _clear_points(self):
        """Clear points and tables."""
        self.points.clear()
        self.points_table.setRowCount(0)
        self.distance_table.setRowCount(0)
    
    def _update_tables(self):
        """Update points and distance tables."""
        self.points_table.setRowCount(len(self.points))
        for i, point in enumerate(self.points):
            self.points_table.setItem(i, 0, QTableWidgetItem(point.label))
            self.points_table.setItem(i, 1, QTableWidgetItem(f"{point.x:.1f}"))
            self.points_table.setItem(i, 2, QTableWidgetItem(f"{point.y:.1f}"))
            self.points_table.setItem(i, 3, QTableWidgetItem(str(point.z)))
        
        # Update distances
        if len(self.points) > 1:
            distances = []
            for i in range(len(self.points)):
                for j in range(i + 1, len(self.points)):
                    dist = self.points[i].distance_to(self.points[j])
                    distances.append((self.points[i].label, self.points[j].label, dist))
            
            self.distance_table.setRowCount(len(distances))
            for i, (p1, p2, d) in enumerate(distances):
                self.distance_table.setItem(i, 0, QTableWidgetItem(p1))
                self.distance_table.setItem(i, 1, QTableWidgetItem(p2))
                self.distance_table.setItem(i, 2, QTableWidgetItem(f"{d:.2f}"))
    
    def add_point(self, x: float, y: float, z: int = 0, label: str = ""):
        """Add a point."""
        if not label:
            label = f"P{len(self.points) + 1}"
        
        point = Point(x=x, y=y, z=z, label=label)
        self.points.append(point)
        self._update_tables()
        self.point_added.emit(point)
    
    def remove_point(self, index: int):
        """Remove point by index."""
        if 0 <= index < len(self.points):
            self.points.pop(index)
            self._update_tables()
            self.point_removed.emit(index)
    
    def get_points(self) -> List[Point]:
        """Get all points."""
        return self.points.copy()
