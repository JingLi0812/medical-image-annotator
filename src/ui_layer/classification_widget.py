"""Classification widget UI."""

from typing import Dict, List
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QSpinBox, QListWidget, 
                             QListWidgetItem)
from PyQt5.QtCore import Qt, pyqtSignal, pyqtSlot


class ClassificationWidget(QWidget):
    """Widget for classification annotations."""
    
    classification_created = pyqtSignal(dict)
    label_added = pyqtSignal(str, str)
    label_removed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.predefined_categories = {
            "Anatomical": ["Chest", "Abdomen", "Head", "Spine", "Extremity"],
            "Pathology": ["Normal", "Pneumonia", "Tumor", "Fracture", "Inflammation"],
            "Severity": ["Mild", "Moderate", "Severe", "Critical"],
            "Quality": ["Good", "Fair", "Poor"]
        }
        
        self.labels: Dict[str, float] = {}
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout(self)
        
        # Category selection
        cat_layout = QHBoxLayout()
        cat_layout.addWidget(QLabel("Category:"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(list(self.predefined_categories.keys()))
        self.category_combo.currentTextChanged.connect(self._on_category_changed)
        cat_layout.addWidget(self.category_combo)
        layout.addLayout(cat_layout)
        
        # Value selection
        val_layout = QHBoxLayout()
        val_layout.addWidget(QLabel("Value:"))
        self.value_combo = QComboBox()
        self._update_values()
        val_layout.addWidget(self.value_combo)
        layout.addLayout(val_layout)
        
        # Confidence
        conf_layout = QHBoxLayout()
        conf_layout.addWidget(QLabel("Confidence:"))
        self.confidence_spin = QSpinBox()
        self.confidence_spin.setRange(0, 100)
        self.confidence_spin.setValue(100)
        conf_layout.addWidget(self.confidence_spin)
        layout.addLayout(conf_layout)
        
        # Add button
        self.add_btn = QPushButton("Add Label")
        self.add_btn.clicked.connect(self._on_add_label)
        layout.addWidget(self.add_btn)
        
        # Labels list
        self.labels_list = QListWidget()
        self.labels_list.itemClicked.connect(self._on_label_selected)
        layout.addWidget(self.labels_list)
        
        # Remove button
        self.remove_btn = QPushButton("Remove Label")
        self.remove_btn.clicked.connect(self._on_remove_label)
        layout.addWidget(self.remove_btn)
    
    @pyqtSlot(str)
    def _on_category_changed(self, category: str):
        """Handle category change."""
        self._update_values()
    
    def _update_values(self):
        """Update value combo based on selected category."""
        category = self.category_combo.currentText()
        self.value_combo.clear()
        self.value_combo.addItems(self.predefined_categories[category])
    
    @pyqtSlot()
    def _on_add_label(self):
        """Add new label."""
        category = self.category_combo.currentText()
        value = self.value_combo.currentText()
        confidence = self.confidence_spin.value()
        
        key = f"{category}: {value}"
        self.labels[key] = confidence
        
        item = QListWidgetItem(f"{key} ({confidence}%)")
        self.labels_list.addItem(item)
        
        self.label_added.emit(key, str(confidence))
        self.classification_created.emit(self.labels)
    
    @pyqtSlot()
    def _on_label_selected(self, item: QListWidgetItem):
        """Handle label selection."""
        self.selected_label = item.text()
    
    @pyqtSlot()
    def _on_remove_label(self):
        """Remove selected label."""
        if hasattr(self, 'selected_label'):
            key = self.selected_label.rsplit('(', 1)[0].strip()
            if key in self.labels:
                del self.labels[key]
                self.label_removed.emit(key)
            
            self.labels_list.clear()
            for label_key, conf in self.labels.items():
                item = QListWidgetItem(f"{label_key} ({conf}%)")
                self.labels_list.addItem(item)
    
    def get_labels(self) -> Dict[str, float]:
        """Get all current labels."""
        return self.labels.copy()
