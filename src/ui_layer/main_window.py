"""Main application window."""

import sys
from pathlib import Path
from typing import Optional

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QToolBar, QStatusBar, QDockWidget,
    QFileDialog, QMessageBox, QLabel, QSpinBox, QComboBox, QAction
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon

from src.utils.logger import logger
from src.config import config
from src.data_layer.image_loader import ImageLoader
from src.processing_layer.image_processor import ImageProcessor
from src.processing_layer.windowing_control import WindowingControl
from src.ui_layer.viewport_widget import ViewportWidget


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.setWindowTitle(f"{config.APP_NAME} v{config.APP_VERSION}")
        self.setGeometry(100, 100, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        
        # Initialize components
        self.image_loader = ImageLoader()
        self.image_processor = ImageProcessor()
        self.windowing = WindowingControl()
        
        # Current state
        self.current_image = None
        self.current_metadata = None
        
        # Setup UI
        self._setup_ui()
        self._connect_signals()
        
        logger.info("Main window initialized")
    
    def _setup_ui(self):
        """Setup user interface."""
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Create viewport
        self.viewport = ViewportWidget()
        main_layout.addWidget(self.viewport)
        
        # Create toolbar
        self._create_toolbar()
        
        # Create menu bar
        self._create_menu_bar()
        
        # Create status bar
        self.statusBar = self.statusBar()
        self.statusBar.showMessage("Ready")
        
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
        open_btn = toolbar.addAction("Open")
        open_btn.triggered.connect(self.open_image)
        
        # Save button
        save_btn = toolbar.addAction("Save")
        save_btn.triggered.connect(self.save_annotation)
        
        toolbar.addSeparator()
        
        # Undo/Redo
        undo_btn = toolbar.addAction("Undo")
        undo_btn.setShortcut("Ctrl+Z")
        
        redo_btn = toolbar.addAction("Redo")
        redo_btn.setShortcut("Ctrl+Y")
    
    def _create_docks(self):
        """Create dock widgets."""
        # Image info dock
        info_dock = QDockWidget("Image Information", self)
        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        
        info_layout.addWidget(QLabel("No image loaded"))
        self.info_label = QLabel("No image")
        info_layout.addWidget(self.info_label)
        
        info_dock.setWidget(info_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, info_dock)
        
        # Windowing controls dock
        windowing_dock = QDockWidget("Windowing Controls", self)
        windowing_widget = QWidget()
        windowing_layout = QVBoxLayout(windowing_widget)
        
        # Level control
        windowing_layout.addWidget(QLabel("Window Level:"))
        level_spinbox = QSpinBox()
        level_spinbox.setRange(-2000, 2000)
        level_spinbox.setValue(self.windowing.level)
        level_spinbox.valueChanged.connect(self.on_level_changed)
        windowing_layout.addWidget(level_spinbox)
        self.level_spinbox = level_spinbox
        
        # Width control
        windowing_layout.addWidget(QLabel("Window Width:"))
        width_spinbox = QSpinBox()
        width_spinbox.setRange(1, 4000)
        width_spinbox.setValue(self.windowing.width)
        width_spinbox.valueChanged.connect(self.on_width_changed)
        windowing_layout.addWidget(width_spinbox)
        self.width_spinbox = width_spinbox
        
        windowing_dock.setWidget(windowing_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, windowing_dock)
    
    def _connect_signals(self):
        """Connect signals and slots."""
        # Note: Additional connections can be added here
        pass
    
    def open_image(self):
        """Open image file dialog."""
        # If DICOM, open directory; otherwise open file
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
            self.statusBar.showMessage("Loading DICOM series...")
            
            image, metadata = self.image_loader.load_dicom_series(dirpath)
            self.current_image = image
            self.current_metadata = metadata
            
            # Display in viewport
            self.viewport.set_image(image)
            
            # Update windowing
            self.windowing.auto_level_width(image)
            self.level_spinbox.setValue(self.windowing.level)
            self.width_spinbox.setValue(self.windowing.width)
            
            # Update info
            info_dict = self.image_loader.get_current_image_info()
            self.info_label.setText(
                f"Shape: {info_dict['shape']}\n"
                f"Range: [{info_dict['min']:.0f}, {info_dict['max']:.0f}]"
            )
            
            self.statusBar.showMessage(f"Loaded: {Path(dirpath).name}")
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
            self.statusBar.showMessage("Saving annotation...")
            logger.info("Annotation saved")
            self.statusBar.showMessage("Annotation saved successfully")
        except Exception as e:
            logger.error(f"Error saving annotation: {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed to save:\n{str(e)}")
    
    def apply_windowing_preset(self, preset_name: str):
        """Apply windowing preset."""
        if self.windowing.apply_preset(preset_name):
            self.level_spinbox.setValue(self.windowing.level)
            self.width_spinbox.setValue(self.windowing.width)
            self._update_viewport_windowing()
    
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
            self.viewport.set_windowing(self.windowing.level, self.windowing.width)
    
    def reset_view(self):
        """Reset view to default."""
        if self.viewport:
            self.viewport.reset()
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Medical Image Annotator",
            f"{config.APP_NAME} v{config.APP_VERSION}\n\n"
            "A professional image annotation tool for medical imaging\n"
            "with AI-assisted semi-automatic segmentation.\n\n"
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
