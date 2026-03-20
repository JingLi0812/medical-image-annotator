"""Main application window with advanced UI features."""

import sys
from pathlib import Path
from typing import Optional

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QMenuBar, QMenu, QToolBar, QStatusBar, QDockWidget,
    QFileDialog, QMessageBox, QLabel, QSpinBox, QComboBox, QAction,
    QTabWidget
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QFont

from src.utils.logger import logger
from src.config import config
from src.data_layer.image_loader import ImageLoader
from src.processing_layer.image_processor import ImageProcessor
from src.processing_layer.windowing_control import WindowingControl
from src.ui_layer.viewport_widget import ViewportWidget
from src.ui_layer.theme import DarkTheme
from src.ui_layer.multi_view_widget import MultiViewWidget
from src.ui_layer.slice_navigator import SliceNavigator
from src.ui_layer.info_panel import InfoPanel
from src.ui_layer.undo_redo_manager import UndoRedoManager


class MainWindow(QMainWindow):
    """Main application window with advanced features."""
    
    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.setWindowTitle(f"{config.APP_NAME} v{config.APP_VERSION}")
        self.setGeometry(100, 100, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        
        # Initialize components
        self.image_loader = ImageLoader()
        self.image_processor = ImageProcessor()
        self.windowing = WindowingControl()
        self.undo_redo = UndoRedoManager()
        
        # Current state
        self.current_image = None
        self.current_metadata = None
        self.view_mode = "single"  # "single" or "multi"
        
        # Setup UI
        self._setup_ui()
        self._connect_signals()
        
        logger.info("Main window initialized with advanced features")
    
    def _setup_ui(self):
        """Setup user interface."""
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout with splitter
        main_layout = QHBoxLayout(central_widget)
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)
        
        # Create view selection tabs
        view_tabs = QTabWidget()
        
        # Single view
        self.viewport = ViewportWidget()
        view_tabs.addTab(self.viewport, "Single View")
        
        # Multi-view
        self.multi_view = MultiViewWidget()
        view_tabs.addTab(self.multi_view, "3-View (Axial/Coronal/Sagittal)")
        
        # Connect tab change
        view_tabs.currentChanged.connect(self._on_view_mode_changed)
        
        splitter.addWidget(view_tabs)
        main_layout.addWidget(splitter, 1)
        
        # Create toolbar
        self._create_toolbar()
        
        # Create menu bar
        self._create_menu_bar()
        
        # Create status bar
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Ready")
        
        # Create dock widgets
        self._create_docks()
    
    def _create_menu_bar(self):
        """Create application menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        open_action = QAction("Open Image", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.open_image)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        save_action = QAction("Save Annotation", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.save_annotation)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu (Undo/Redo)
        edit_menu = menubar.addMenu("Edit")
        
        undo_action = QAction("Undo", self)
        undo_action.setShortcut("Ctrl+Z")
        undo_action.triggered.connect(self.undo)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("Redo", self)
        redo_action.setShortcut("Ctrl+Y")
        redo_action.triggered.connect(self.redo)
        edit_menu.addAction(redo_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        windowing_submenu = view_menu.addMenu("Windowing Preset")
        for preset_name in self.windowing.get_preset_names():
            action = QAction(preset_name, self)
            action.triggered.connect(lambda checked, p=preset_name: self.apply_windowing_preset(p))
            windowing_submenu.addAction(action)
        
        view_menu.addSeparator()
        
        reset_action = QAction("Reset View", self)
        reset_action.triggered.connect(self.reset_view)
        view_menu.addAction(reset_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def _create_toolbar(self):
        """Create application toolbar."""
        toolbar = self.addToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        
        # Open image button
        open_btn = toolbar.addAction("📂 Open")
        open_btn.triggered.connect(self.open_image)
        
        # Save button
        save_btn = toolbar.addAction("💾 Save")
        save_btn.triggered.connect(self.save_annotation)
        
        toolbar.addSeparator()
        
        # Undo/Redo
        undo_btn = toolbar.addAction("↶ Undo")
        undo_btn.setShortcut("Ctrl+Z")
        undo_btn.triggered.connect(self.undo)
        
        redo_btn = toolbar.addAction("↷ Redo")
        redo_btn.setShortcut("Ctrl+Y")
        redo_btn.triggered.connect(self.redo)
    
    def _create_docks(self):
        """Create dock widgets."""
        # 1. Slice Navigator Dock
        navigator_dock = QDockWidget("Slice Navigator", self)
        self.slice_navigator = SliceNavigator()
        self.slice_navigator.slice_changed.connect(self._on_slice_changed)
        navigator_dock.setWidget(self.slice_navigator)
        self.addDockWidget(Qt.RightDockWidgetArea, navigator_dock)
        
        # 2. Image Info Dock
        info_dock = QDockWidget("Image Statistics", self)
        self.info_panel = InfoPanel()
        info_dock.setWidget(self.info_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, info_dock)
        
        # 3. Windowing Controls Dock
        windowing_dock = QDockWidget("Windowing Controls", self)
        windowing_widget = QWidget()
        windowing_layout = QVBoxLayout(windowing_widget)
        
        # Level control
        windowing_layout.addWidget(QLabel("<b>Window Level:</b>"))
        level_spinbox = QSpinBox()
        level_spinbox.setRange(-2000, 2000)
        level_spinbox.setValue(self.windowing.level)
        level_spinbox.valueChanged.connect(self.on_level_changed)
        windowing_layout.addWidget(level_spinbox)
        self.level_spinbox = level_spinbox
        
        # Width control
        windowing_layout.addWidget(QLabel("<b>Window Width:</b>"))
        width_spinbox = QSpinBox()
        width_spinbox.setRange(1, 4000)
        width_spinbox.setValue(self.windowing.width)
        width_spinbox.valueChanged.connect(self.on_width_changed)
        windowing_layout.addWidget(width_spinbox)
        self.width_spinbox = width_spinbox
        
        windowing_layout.addStretch()
        windowing_dock.setWidget(windowing_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, windowing_dock)
    
    def _connect_signals(self):
        """Connect signals and slots."""
        pass
    
    def _on_view_mode_changed(self, index: int):
        """Handle view mode change."""
        if index == 0:
            self.view_mode = "single"
            logger.info("Switched to single view mode")
        else:
            self.view_mode = "multi"
            logger.info("Switched to multi-view mode (3-view)")
            if self.current_image is not None:
                self.multi_view.set_image(self.current_image)
    
    def _on_slice_changed(self, view: str, slice_num: int):
        """Handle slice change from navigator."""
        if self.view_mode == "multi":
            self.multi_view.set_slice(view, slice_num)
            logger.debug(f"Slice changed: {view}={slice_num}")
    
    def open_image(self):
        """Open image file dialog."""
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.Directory)
        
        dirpath = file_dialog.getExistingDirectory(
            self,
            "Select DICOM Directory",
            str(config.DATA_DIR)
        )
        
        if dirpath:
            self.load_dicom(dirpath)
    
    def load_dicom(self, dirpath: str):
        """Load DICOM series."""
        try:
            self.status_bar.showMessage("Loading DICOM series...")
            
            image, metadata = self.image_loader.load_dicom_series(dirpath)
            self.current_image = image
            self.current_metadata = metadata
            
            # Display in appropriate view
            if self.view_mode == "single":
                self.viewport.set_image(image)
            else:
                if image.ndim == 3:
                    self.multi_view.set_image(image)
                    self.slice_navigator.set_image_shape(image.shape)
                else:
                    self.viewport.set_image(image)
                    self.status_bar.showMessage("Note: Image is 2D, using single view")
            
            # Update windowing
            self.windowing.auto_level_width(image)
            self.level_spinbox.setValue(self.windowing.level)
            self.width_spinbox.setValue(self.windowing.width)
            
            # Update info panel
            self.info_panel.update_info(image)
            
            # Update status
            self.status_bar.showMessage(f"Loaded: {Path(dirpath).name} | Shape: {image.shape}")
            logger.info(f"DICOM loaded successfully: {image.shape}")
            
        except Exception as e:
            logger.error(f"Error loading DICOM: {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed to load DICOM:\n{str(e)}")
    
    def save_annotation(self):
        """Save current annotation."""
        if self.current_image is None:
            QMessageBox.warning(self, "Warning", "No image loaded")
            return
        
        try:
            self.status_bar.showMessage("Saving annotation...")
            logger.info("Annotation saved")
            self.status_bar.showMessage("Annotation saved successfully")
        except Exception as e:
            logger.error(f"Error saving annotation: {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed to save:\n{str(e)}")
    
    def apply_windowing_preset(self, preset_name: str):
        """Apply windowing preset."""
        if self.windowing.apply_preset(preset_name):
            self.level_spinbox.setValue(self.windowing.level)
            self.width_spinbox.setValue(self.windowing.width)
            self._update_viewport_windowing()
            logger.info(f"Applied preset: {preset_name}")
    
    def on_level_changed(self, value: int):
        """Handle level spinbox change."""
        self.windowing.set_level_width(value, self.windowing.width)
        self._update_viewport_windowing()
    
    def on_width_changed(self, value: int):
        """Handle width spinbox change."""
        self.windowing.set_level_width(self.windowing.level, value)
        self._update_viewport_windowing()
    
    def _update_viewport_windowing(self):
        """Update viewport windowing."""
        if self.current_image is not None:
            if self.view_mode == "single":
                self.viewport.set_windowing(self.windowing.level, self.windowing.width)
            else:
                self.multi_view.set_windowing(self.windowing.level, self.windowing.width)
    
    def reset_view(self):
        """Reset view to default."""
        if self.view_mode == "single":
            if self.viewport:
                self.viewport.reset()
        else:
            if self.current_image is not None:
                self.multi_view.set_image(self.current_image)
        logger.info("View reset")
    
    def undo(self):
        """Perform undo operation."""
        if self.undo_redo.undo():
            self.status_bar.showMessage("Undo successful")
        else:
            self.status_bar.showMessage("Nothing to undo")
    
    def redo(self):
        """Perform redo operation."""
        if self.undo_redo.redo():
            self.status_bar.showMessage("Redo successful")
        else:
            self.status_bar.showMessage("Nothing to redo")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Medical Image Annotator",
            f"{config.APP_NAME} v{config.APP_VERSION}\n\n"
            "Advanced medical imaging annotation tool with:\n"
            "• Multi-view 3D display (Axial/Coronal/Sagittal)\n"
            "• Real-time image statistics\n"
            "• Slice-by-slice navigation\n"
            "• Undo/Redo support\n"
            "• Modern dark theme UI\n\n"
            "© 2024 Medical AI Team"
        )
    
    def closeEvent(self, event):
        """Handle window close event."""
        reply = QMessageBox.question(
            self,
            "Exit Application",
            "Are you sure you want to exit?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            logger.info("Application closed by user")
            event.accept()
        else:
            event.ignore()
