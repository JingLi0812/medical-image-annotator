#!/usr/bin/env python
"""
Simple launcher for Medical Image Annotator that handles PyQt5 initialization issues.
"""

import sys
import os
from pathlib import Path

# Get the virtual environment path
venv_path = Path(sys.executable).parent.parent

# Set PyQt5 platform plugin path to the correct location
pyqt5_plugins = venv_path / "Lib" / "site-packages" / "PyQt5" / "Qt5" / "plugins"
if pyqt5_plugins.exists():
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(pyqt5_plugins)
    print(f"[OK] Qt plugins path set: {pyqt5_plugins}")
else:
    print(f"[ERROR] Qt plugins not found at: {pyqt5_plugins}")
    sys.exit(1)

# Print diagnostics
print(f"Python: {sys.executable}")
print(f"Version: {sys.version.split()[0]}")

# Try to import and run
try:
    from src.utils.logger import logger
    logger.info("Starting Medical Image Annotator with launcher script...")
    
    from src.ui_layer.main_window import MainWindow
    from src.ui_layer.theme import DarkTheme
    from PyQt5.QtWidgets import QApplication
    
    print("[OK] All imports successful")
    
    app = QApplication(sys.argv)
    
    # Apply modern dark theme
    DarkTheme.apply_theme(app)
    print("[OK] Dark theme applied")
    
    window = MainWindow()
    window.show()
    
    logger.info("Application launched successfully")
    print("[OK] Application UI initialized")
    
    sys.exit(app.exec_())
    
except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
