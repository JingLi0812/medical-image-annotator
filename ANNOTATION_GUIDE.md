# Medical Image Annotation Guide - Phase 4

Complete guide to using the medical image annotation tools.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Loading Images](#loading-images)
3. [Segmentation Annotation](#segmentation-annotation)
4. [Classification Labels](#classification-labels)
5. [Landmark Points](#landmark-points)
6. [Undo/Redo](#undoredo)
7. [Saving and Export](#saving-and-export)
8. [Keyboard Shortcuts](#keyboard-shortcuts)

## Getting Started

### Launching the Application

```powershell
cd medical-image-annotator
python launch.py
```

## Loading Images

### Supported Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| DICOM | `.dcm` | Medical imaging standard |
| NIfTI | `.nii`, `.nii.gz` | Research and neuroimaging |
| Images | `.png`, `.jpg` | Standard image formats |

## Segmentation Annotation

### Drawing Tools

- **Freehand**: Free-form drawing
- **Rectangle**: Rectangular regions
- **Circle**: Circular regions
- **Polygon**: Complex shapes
- **Magic Wand**: Similar intensity regions

## Classification Labels

### Features

- Predefined categories (Anatomical, Pathology, Severity, Quality)
- Multi-label support
- Confidence scoring (0-100%)

## Landmark Points

### Landmark Sets

- **Spine**: L1-L5, S1
- **Lung**: Hilum, Apex, Base
- **Cardiac**: LV, RV, RA, LA
- **Brain**: AC, PC, Midline
- **Custom**: User-defined

## Undo/Redo

- **Undo**: Ctrl+Z
- **Redo**: Ctrl+Y
- **History**: View recent 100 actions

## Saving and Export

- **Save**: Ctrl+S (to database)
- **Export NIfTI**: File > Export Segmentation

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl+Z | Undo |
| Ctrl+Y | Redo |
| Ctrl+S | Save |
| Ctrl+1 | Segmentation mode |
| Ctrl+2 | Classification mode |
| Ctrl+3 | Landmark mode |

---

**Phase 4.0** - March 2026
