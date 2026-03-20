# Medical Image Annotator

A desktop tool for viewing and annotating medical images. Works with DICOM, NIfTI, and other common medical image formats.

## What's in here?

This is a PyQt5 application that:
- Loads and displays medical images (DICOM series, NIfTI files, etc.)
- Adjusts window levels and other viewing parameters
- Lets you draw and save annotations (segmentation masks, landmarks, classifications)
- Integrates with deep learning models for automated help with annotations

## Getting started quickly

### Prerequisites
- Python 3.11 or newer
- Windows, macOS, or Linux

### Installation

1. Clone/download this project
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate it:
   - Windows: `venv\Scripts\activate.bat`
   - macOS/Linux: `source venv/bin/activate`

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the app

Easiest way:
```bash
python main.py
```

Or use the scripts:
- Windows: `run.bat`
- macOS/Linux: `./run.sh`

## Project layout

```
src/
├── data_layer/          # Loading and storing medical images
├── processing_layer/    # Image operations (filtering, windowing, etc.)
├── ui_layer/           # The main interface
├── utils/              # Helper functions and logging
└── config.py           # Settings and constants

tests/                  # Test files
data/                   # Sample medical images for testing
docs/                   # Documentation
```

## Features

**Viewing**
- Open DICOM series and single files
- Load NIfTI, MetaImage, and other formats
- Automatic format detection
- Multi-slice viewing

**Window Adjustments**
- Standard presets (lung, bone, brain, etc.)
- Manual level/width adjustment
- Real-time preview

**Annotations**
- Draw segmentation masks
- Add landmarks
- Tag classifications
- Save annotations as NIfTI or JSON

**AI Integration**
- PyTorch and MONAI support
- Run pre-trained models
- Get AI assistance for annotations

## Need help?

Check out the docs folder:
- `PHASE1_COMPLETION.md` - What's been built so far
- `POWERSHELL_GUIDE.md` - Windows PowerShell tips

Run the verification script to check if things are installed correctly:
```bash
cd .\medical-image-annotator
python launch.py
```

## Development

The code is organized following a clean architecture pattern - data layer handles file loading, processing layer does the math, UI layer is the interface. They're mostly independent so you can test/modify pieces separately.

## Tech stack

- **PyQt5** - Desktop interface
- **napari** - Image display viewer
- **SimpleITK** - Medical image processing
- **pydicom** - DICOM file handling
- **nibabel** - NIfTI file support
- **PyTorch & MONAI** - Deep learning features

That's it - happy annotating! 🏥
