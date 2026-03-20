"""
Main entry point for Medical Image Annotator application.
"""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.logger import logger
from src.config import config


def main():
    """Main application entry point."""
    try:
        logger.info(f"Starting {config.APP_NAME} v{config.APP_VERSION}")
        logger.info(f"Configuration: DEBUG={config.DEBUG}")
        
        # Import here to avoid import errors if dependencies are missing
        from src.ui_layer.main_window import MainWindow
        from PyQt5.QtWidgets import QApplication
        
        # Create application
        app = QApplication(sys.argv)
        
        # Create main window
        window = MainWindow()
        window.show()
        
        logger.info("Application started successfully")
        
        # Run application
        sys.exit(app.exec_())
        
    except ImportError as e:
        logger.error(f"Import error - missing dependencies: {str(e)}")
        logger.info("Please install dependencies: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
