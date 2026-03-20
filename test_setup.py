"""
Test script to verify project setup and dependencies.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all core dependencies can be imported."""
    print("Testing imports...")
    
    imports_to_test = [
        ("PyQt5", "PyQt5.QtWidgets"),
        ("napari", "napari"),
        ("SimpleITK", "SimpleITK"),
        ("numpy", "numpy"),
        ("scipy", "scipy"),
        ("pydicom", "pydicom"),
        ("nibabel", "nibabel"),
        ("torch", "torch"),
        ("cv2", "cv2"),
        ("PIL", "PIL"),
    ]
    
    failed = []
    for name, module in imports_to_test:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError as e:
            print(f"  ✗ {name}: {str(e)}")
            failed.append(name)
    
    return len(failed) == 0, failed


def test_config():
    """Test configuration loading."""
    print("\nTesting configuration...")
    
    try:
        from src.config import config
        print(f"  ✓ Config loaded")
        print(f"    - App: {config.APP_NAME}")
        print(f"    - Data dir: {config.DATA_DIR}")
        print(f"    - Logs dir: {config.LOGS_DIR}")
        return True
    except Exception as e:
        print(f"  ✗ Config error: {str(e)}")
        return False


def test_logger():
    """Test logger setup."""
    print("\nTesting logger...")
    
    try:
        from src.utils.logger import logger
        logger.info("Test log message")
        print(f"  ✓ Logger working")
        return True
    except Exception as e:
        print(f"  ✗ Logger error: {str(e)}")
        return False


def test_data_layer():
    """Test data layer modules."""
    print("\nTesting data layer...")
    
    try:
        from src.data_layer.image_loader import ImageLoader
        from src.data_layer.annotation_store import AnnotationStore
        from src.data_layer.metadata_manager import MetadataManager
        
        loader = ImageLoader()
        store = AnnotationStore()
        manager = MetadataManager()
        
        print(f"  ✓ ImageLoader initialized")
        print(f"  ✓ AnnotationStore initialized")
        print(f"  ✓ MetadataManager initialized")
        return True
    except Exception as e:
        print(f"  ✗ Data layer error: {str(e)}")
        return False


def test_processing_layer():
    """Test processing layer modules."""
    print("\nTesting processing layer...")
    
    try:
        from src.processing_layer.image_processor import ImageProcessor
        from src.processing_layer.windowing_control import WindowingControl
        
        processor = ImageProcessor()
        windowing = WindowingControl()
        
        print(f"  ✓ ImageProcessor initialized")
        print(f"  ✓ WindowingControl initialized")
        return True
    except Exception as e:
        print(f"  ✗ Processing layer error: {str(e)}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Medical Image Annotator - Setup Verification")
    print("=" * 60)
    
    results = {
        "Imports": test_imports()[0],
        "Config": test_config(),
        "Logger": test_logger(),
        "Data Layer": test_data_layer(),
        "Processing Layer": test_processing_layer(),
    }
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("✓ All tests passed! Project is ready to use.")
        print("\nTo run the application:")
        print("  Windows: run.bat")
        print("  Linux/Mac: ./run.sh")
        print("  Or: python main.py")
        return 0
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
