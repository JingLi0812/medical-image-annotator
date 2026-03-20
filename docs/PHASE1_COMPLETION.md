# Phase 1: What We Built

**Finished**: March 20, 2026  
**Status**: Project foundation is ready

## What got done

### Project structure
We set up a clean folder layout with three main layers:

```
medical-image-annotator/
├── src/
│   ├── data_layer/           # Handles file loading and storage
│   ├── processing_layer/     # Image processing functions
│   ├── ui_layer/             # The user interface code
│   ├── models/               # Data structures
│   ├── utils/                # Helpers and logging
│   └── config.py             # Configuration settings
├── tests/                    # Test files
├── data/                     # Sample medical images
├── docs/                     # Documentation you're reading
└── requirements.txt          # Python dependencies
```

### Virtual environment
Created an isolated Python 3.11 environment with 30+ packages installed. Everything's set up and ready to go.

### Core libraries installed

We have all the main tools we need:

- **PyQt5** - Desktop interface
- **napari** - Image viewing
- **SimpleITK** - Medical image operations
- **pydicom** - DICOM file reading
- **nibabel** - NIfTI format support
- **PyTorch** - Deep learning framework
- **SQLAlchemy** - Database support
- **OpenCV, NumPy, SciPy** - General image/math tools
- Plus several others for medical AI work

### Data layer (file handling)

**image_loader.py**
- Opens DICOM series (automatically sorts slices)
- Loads single DICOM files
- Reads NIfTI files (.nii, .nii.gz)
- Handles MetaImage format (MHD/MHA)
- Auto-detects file format

**annotation_store.py**
- Saves different annotation types (segmentation, landmarks, classifications)
- Stores masks as NIfTI files
- Saves metadata as JSON
- Tracks who made the annotation and when

**metadata_manager.py**
- Extracts DICOM metadata (patient info, study details)
- Suggests window settings based on image type (lung, bone, etc.)
- Identifies body regions automatically
- Handles multi-modality imaging (PET/CT, etc.)

### Processing layer (image operations)

**image_processor.py**
- Basic image operations (resize, crop, rotate)
- Calculates statistics
- Adjusts intensity levels
- Filters (Gaussian, etc.)
- Finds connected objects in images
- Extracts regions of interest

**windowing_control.py**
- Adjusts window level and width (changes what you see)
- Built-in presets for different anatomy
- Calculates optimal settings automatically
- Creates lookup tables for display

### UI foundation

**main_window.py**
- Main application window with menus
- Toolbar with common actions
- Status bar for feedback
- Docked panels for tools and info
- Keyboard shortcuts

**viewport_widget.py**
- Shows the medical image using napari
- Lets you interact with the image
- Displays segmentation layers
- Shows landmarks

### Utilities

**config.py**
- Manages app settings
- Defines window presets
- Stores file paths

**logger.py**
- Logs what happens (errors, info, etc.)
- Saves to file for debugging

**helpers.py**
- Common utility functions
- Math for window calculations
- Dice and IoU calculations for validation

## What we verified

Ran through the whole setup and confirmed:
- All imports work
- Configuration loads fine
- Logging system is active
- Modules initialize correctly
- Ready to start building features

## By the numbers

- **35+ files** created
- **2,500+ lines** of code
- **13 modules** total
- **~150MB** total size (including venv)

## How to start it

**Windows:**
```bash
run.bat
```

**macOS/Linux:**
```bash
chmod +x run.sh
./run.sh
```

**Or run directly:**
```bash
python main.py
```

## What's next

### Phase 2 (next up)
- Better DICOM loading
- 4-view display (show multiple slices at once)
- Improved slice navigation

### Phase 3
- Complete window adjustment controls
- Multi-window layouts
- Advanced image tools

### Phase 4
- Segmentation drawing tools
- Classification interface
- Landmark editing
- Undo/Redo system

### Phase 5
- MONAI model integration
- AI predictions in the UI
- Model fine-tuning support

## Important notes

- The project handles Chinese file paths correctly on Windows
- Virtual environment is in `venv/` folder
- Logs are automatically created in `logs/` folder
- Sample data is in `data/` for testing
- All verification checks passed

## Ready?

The foundation is solid. Time to start building the actual features!

