"""Test if application can initialize without GUI"""
import sys
import os
from pathlib import Path

# Set Qt plugin path
venv_path = Path(sys.executable).parent.parent
pyqt5_plugins = venv_path / "Lib" / "site-packages" / "PyQt5" / "Qt5" / "plugins"
os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(pyqt5_plugins)

print("=" * 60)
print("Medical Image Annotator - Initialization Test")
print("=" * 60)

# Test 1: Import PyQt5
try:
    from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget
    print("✓ PyQt5 imported successfully")
except Exception as e:
    print(f"✗ Failed to import PyQt5: {e}")
    sys.exit(1)

# Test 2: Import application modules
try:
    from src.utils.logger import logger
    from src.config import config
    print("✓ Application modules imported successfully")
except Exception as e:
    print(f"✗ Failed to import application modules: {e}")
    sys.exit(1)

# Test 3: Try to create QApplication
try:
    print("\nAttempting to initialize Qt application...")
    app = QApplication.instance() or QApplication(sys.argv)
    print("✓ QApplication initialized successfully")
    print(f"  Platform: {app.platformName()}")
except Exception as e:
    print(f"✗ Failed to initialize QApplication: {e}")
    sys.exit(1)

# Test 4: Try to create main window
try:
    from src.ui_layer.main_window import MainWindow
    window = MainWindow()
    print("✓ MainWindow created successfully")
    print(f"  Window title: {window.windowTitle()}")
    print(f"  Window size: {window.width()}x{window.height()}")
except Exception as e:
    print(f"✗ Failed to create MainWindow: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ All tests passed! Application is ready.")
print("=" * 60)

# Show window
window.show()
print("\nApplication window should now be visible.")
print("Close the window to exit.")

# Run application
sys.exit(app.exec_())
