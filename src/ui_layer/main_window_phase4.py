"""Enhanced main window integrating annotation tools."""

import os
import sys
from pathlib import Path
from typing import Optional
import numpy as np
from datetime import datetime

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QDockWidget, QMenuBar, QToolBar, QFileDialog, QMessageBox,
    QLabel, QStatusBar, QProgressBar, QComboBox, QSpinBox,
    QApplication
)
from PyQt5.QtCore import Qt, QSize, QThread, pyqtSignal, pyqtSlot
from PyQt5.QtGui import QIcon, QKeySequence, QAction

from ..data_layer.image_loader import load_image
from ..data_layer.annotation_store import AnnotationStore
from ..models.annotation import (
    SegmentationAnnotation, ClassificationAnnotation, LandmarkAnnotation
)
from .multi_view_widget import MultiViewWidget
from .slice_navigator import SliceNavigator
from .info_panel import InfoPanel
from .theme import apply_dark_theme
from .undo_redo_manager_phase4 import UndoRedoManager, OperationType
from .segmentation_widget import SegmentationWidget
from .classification_widget import ClassificationWidget
from .landmark_widget import LandmarkWidget


class ImageLoaderThread(QThread):
    """Background thread for loading image files."""
    progress = pyqtSignal(int)
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path

    def run(self):
        try:
            self.progress.emit(25)
            image_data = load_image(self.file_path)
            self.progress.emit(100)
            self.finished.emit(image_data)
        except Exception as e:
            self.error.emit(f"Failed to load: {str(e)}")


class MedicalImageAnnotator(QMainWindow):
    """Main application window for medical image annotation."""

    image_loaded = pyqtSignal(object)
    annotation_mode_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Medical Image Annotator - Phase 4")
        self.setGeometry(100, 100, 1600, 900)

        # Core data
        self.image_data: Optional[np.ndarray] = None
        self.current_file_path: Optional[str] = None
        self.current_slice: int = 0
        self.annotation_mode: str = "segmentation"

        # Managers
        self.undo_redo_manager = UndoRedoManager(max_stack_size=100, parent=self)
        self.annotation_store = AnnotationStore(db_path="annotations.db")

        # Threading
        self.image_loader_thread: Optional[ImageLoaderThread] = None

        # Initialize UI
        self._setup_ui()
        self._setup_menus()
        self._setup_toolbars()
        self._setup_dock_widgets()
        self._setup_connections()
        self._apply_theme()

        # Status bar
        self.status_bar = self.statusBar()
        self.file_label = QLabel("No file loaded")
        self.status_bar.addWidget(self.file_label)

    def _setup_ui(self) -> None:
        """Setup central widget and main layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)

        splitter = QSplitter(Qt.Horizontal)

        # Left side: Image display
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)

        self.multi_view_widget = MultiViewWidget()
        left_layout.addWidget(self.multi_view_widget)

        self.slice_navigator = SliceNavigator()
        left_layout.addWidget(self.slice_navigator)

        splitter.addWidget(left_widget)
        splitter.setSizes([1000, 200])

        # Right side: Image info
        self.info_panel = InfoPanel()
        splitter.addWidget(self.info_panel)

        main_layout.addWidget(splitter)
        self.multi_view_widget.setFocus()

    def _setup_menus(self) -> None:
        """Setup application menus."""
        menu_bar = self.menuBar()

        # File menu
        file_menu = menu_bar.addMenu("File")

        open_dicom = QAction("Open DICOM Series", self)
        open_dicom.setShortcut(QKeySequence.Open)
        open_dicom.triggered.connect(self._open_dicom_series)
        file_menu.addAction(open_dicom)

        open_nifti = QAction("Open NIfTI File", self)
        open_nifti.triggered.connect(self._open_nifti_file)
        file_menu.addAction(open_nifti)

        open_image = QAction("Open Image File", self)
        open_image.triggered.connect(self._open_image_file)
        file_menu.addAction(open_image)

        file_menu.addSeparator()

        save_annotations = QAction("Save Annotations", self)
        save_annotations.setShortcut(QKeySequence.Save)
        save_annotations.triggered.connect(self._save_annotations)
        file_menu.addAction(save_annotations)

        export_segmentation = QAction("Export Segmentation as NIfTI", self)
        export_segmentation.triggered.connect(self._export_segmentation)
        file_menu.addAction(export_segmentation)

        file_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = menu_bar.addMenu("Edit")

        undo_action = QAction("Undo", self)
        undo_action.setShortcut(QKeySequence.Undo)
        undo_action.triggered.connect(self.undo_redo_manager.undo)
        undo_action.setEnabled(False)
        edit_menu.addAction(undo_action)
        self.undo_action = undo_action

        redo_action = QAction("Redo", self)
        redo_action.setShortcut(QKeySequence.Redo)
        redo_action.triggered.connect(self.undo_redo_manager.redo)
        redo_action.setEnabled(False)
        edit_menu.addAction(redo_action)
        self.redo_action = redo_action

        # Annotation menu
        annotation_menu = menu_bar.addMenu("Annotation")

        seg_mode = QAction("Segmentation Mode", self)
        seg_mode.setShortcut(Qt.CTRL + Qt.Key_1)
        seg_mode.triggered.connect(lambda: self._set_annotation_mode("segmentation"))
        annotation_menu.addAction(seg_mode)

        class_mode = QAction("Classification Mode", self)
        class_mode.setShortcut(Qt.CTRL + Qt.Key_2)
        class_mode.triggered.connect(lambda: self._set_annotation_mode("classification"))
        annotation_menu.addAction(class_mode)

        landmark_mode = QAction("Landmark Mode", self)
        landmark_mode.setShortcut(Qt.CTRL + Qt.Key_3)
        landmark_mode.triggered.connect(lambda: self._set_annotation_mode("landmark"))
        annotation_menu.addAction(landmark_mode)

    def _setup_toolbars(self) -> None:
        """Setup application toolbars."""
        image_toolbar = self.addToolBar("Image Controls")
        image_toolbar.setObjectName("ImageControlsToolbar")

        zoom_label = QLabel("Zoom:")
        image_toolbar.addWidget(zoom_label)

        zoom_combo = QComboBox()
        zoom_combo.addItems(["25%", "50%", "75%", "100%", "150%", "200%", "Fit"])
        zoom_combo.setCurrentText("100%")
        image_toolbar.addWidget(zoom_combo)

        image_toolbar.addSeparator()

        wl_label = QLabel("Window:")
        image_toolbar.addWidget(wl_label)

        window_spin = QSpinBox()
        window_spin.setRange(1, 4000)
        window_spin.setValue(400)
        image_toolbar.addWidget(window_spin)
        self.window_spin = window_spin

        level_label = QLabel("Level:")
        image_toolbar.addWidget(level_label)

        level_spin = QSpinBox()
        level_spin.setRange(-2000, 2000)
        level_spin.setValue(0)
        image_toolbar.addWidget(level_spin)
        self.level_spin = level_spin

    def _setup_dock_widgets(self) -> None:
        """Setup dock widgets for annotation tools."""
        self.segmentation_widget = SegmentationWidget()
        seg_dock = QDockWidget("Segmentation Tools")
        seg_dock.setWidget(self.segmentation_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, seg_dock)

        self.classification_widget = ClassificationWidget()
        class_dock = QDockWidget("Classification Labels")
        class_dock.setWidget(self.classification_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, class_dock)

        self.landmark_widget = LandmarkWidget()
        landmark_dock = QDockWidget("Landmark Points")
        landmark_dock.setWidget(self.landmark_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, landmark_dock)

        class_dock.setVisible(False)
        landmark_dock.setVisible(False)

    def _setup_connections(self) -> None:
        """Setup signal connections."""
        self.undo_redo_manager.undo_available.connect(self.undo_action.setEnabled)
        self.undo_redo_manager.redo_available.connect(self.redo_action.setEnabled)
        self.segmentation_widget.annotation_created.connect(self._on_segmentation_created)
        self.classification_widget.classification_created.connect(self._on_classification_created)
        self.landmark_widget.annotation_created.connect(self._on_landmark_created)

    def _apply_theme(self) -> None:
        """Apply dark theme to application."""
        apply_dark_theme(self)

    @pyqtSlot()
    def _open_dicom_series(self) -> None:
        """Open DICOM series from directory."""
        dir_path = QFileDialog.getExistingDirectory(self, "Select DICOM Series Directory")
        if dir_path:
            self._load_image(dir_path, "dicom")

    @pyqtSlot()
    def _open_nifti_file(self) -> None:
        """Open NIfTI file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open NIfTI File", "", "NIfTI Files (*.nii *.nii.gz);;All Files (*)"
        )
        if file_path:
            self._load_image(file_path, "nifti")

    @pyqtSlot()
    def _open_image_file(self) -> None:
        """Open generic image file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Image File", "",
            "Image Files (*.png *.jpg *.tif *.tiff);;All Files (*)"
        )
        if file_path:
            self._load_image(file_path, "image")

    def _load_image(self, path: str, image_type: str) -> None:
        """Load image in background thread."""
        self.image_loader_thread = ImageLoaderThread(path)
        self.image_loader_thread.finished.connect(self._on_image_loaded)
        self.image_loader_thread.error.connect(self._on_image_load_error)
        self.image_loader_thread.start()
        self.current_file_path = path
        self.file_label.setText(f"Loading: {Path(path).name}")

    @pyqtSlot(object)
    def _on_image_loaded(self, image_data: np.ndarray) -> None:
        """Handle successfully loaded image."""
        self.image_data = image_data
        self.current_slice = 0
        self.multi_view_widget.set_image(image_data)
        self.undo_redo_manager.clear_history()
        self.file_label.setText(f"Loaded: {Path(self.current_file_path).name}")

    @pyqtSlot(str)
    def _on_image_load_error(self, error_msg: str) -> None:
        """Handle image load error."""
        QMessageBox.critical(self, "Image Load Error", error_msg)
        self.file_label.setText("Error loading image")

    @pyqtSlot()
    def _save_annotations(self) -> None:
        """Save current annotations to database."""
        if self.image_data is None:
            QMessageBox.warning(self, "No Image", "Please load an image first")
            return

        try:
            if self.annotation_mode == "segmentation":
                for layer_name, layer_data in self.segmentation_widget.get_all_layers().items():
                    seg_annotation = SegmentationAnnotation(
                        slice_index=self.current_slice,
                        mask=layer_data["mask"],
                        label=layer_name
                    )
                    self.annotation_store.save_segmentation(self.current_file_path, seg_annotation)

            QMessageBox.information(self, "Success", "Annotations saved successfully")
        except Exception as e:
            QMessageBox.critical(self, "Save Error", f"Failed to save: {str(e)}")

    @pyqtSlot()
    def _export_segmentation(self) -> None:
        """Export segmentation as NIfTI file."""
        if self.image_data is None:
            QMessageBox.warning(self, "No Image", "Please load an image first")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Segmentation", "", "NIfTI Files (*.nii.gz);;All Files (*)"
        )

        if file_path:
            try:
                seg_mask = self.segmentation_widget.export_combined_mask()
                if seg_mask is None:
                    QMessageBox.warning(self, "No Segmentation", "No segmentation to export")
                    return

                self.annotation_store.export_nifti(seg_mask, file_path, affine=np.eye(4))
                QMessageBox.information(self, "Success", f"Exported to {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export: {str(e)}")

    @pyqtSlot(str)
    def _set_annotation_mode(self, mode: str) -> None:
        """Switch between annotation modes."""
        self.annotation_mode = mode
        self.annotation_mode_changed.emit(mode)
        self.status_bar.showMessage(f"Mode: {mode.capitalize()}")

    def _on_segmentation_created(self, mask: np.ndarray, label: str) -> None:
        """Handle new segmentation annotation."""
        self.undo_redo_manager.add_action(
            operation_type=OperationType.SEGMENTATION_STROKE,
            description=f"Create segmentation: {label}",
            undo_data={"layer": label},
            redo_data={"layer": label, "mask": mask}
        )

    def _on_classification_created(self, labels: dict) -> None:
        """Handle new classification annotation."""
        self.undo_redo_manager.add_action(
            operation_type=OperationType.CLASSIFICATION_LABEL,
            description="Classification labels created",
            undo_data={},
            redo_data={"labels": labels}
        )

    def _on_landmark_created(self, points: list) -> None:
        """Handle new landmark annotation."""
        self.undo_redo_manager.add_action(
            operation_type=OperationType.LANDMARK_POINT,
            description="Landmark points created",
            undo_data={},
            redo_data={"points": points}
        )

    def closeEvent(self, event):
        """Handle window close event."""
        reply = QMessageBox.question(
            self, "Confirm Exit",
            "Save annotations before closing?",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
        )

        if reply == QMessageBox.Yes:
            self._save_annotations()
            event.accept()
        elif reply == QMessageBox.No:
            event.accept()
        else:
            event.ignore()


def main():
    """Launch the application."""
    app = QApplication(sys.argv)
    window = MedicalImageAnnotator()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
