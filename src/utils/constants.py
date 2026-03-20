"""Constants and default values for Medical Image Annotator."""

# Annotation Types
ANNOTATION_TYPE_SEGMENTATION = "segmentation"
ANNOTATION_TYPE_CLASSIFICATION = "classification"
ANNOTATION_TYPE_LANDMARK = "landmark"

ANNOTATION_TYPES = [
    ANNOTATION_TYPE_SEGMENTATION,
    ANNOTATION_TYPE_CLASSIFICATION,
    ANNOTATION_TYPE_LANDMARK,
]

# Windowing Presets (Hounsfield Units for CT)
WINDOWING_PRESETS = {
    "lung": {"level": -400, "width": 1500, "name": "Lung"},
    "bone": {"level": 400, "width": 2000, "name": "Bone"},
    "soft_tissue": {"level": 40, "width": 400, "name": "Soft Tissue"},
    "abdomen": {"level": 40, "width": 350, "name": "Abdomen"},
    "brain": {"level": 40, "width": 80, "name": "Brain"},
    "liver": {"level": 80, "width": 150, "name": "Liver"},
    "custom": {"level": 0, "width": 400, "name": "Custom"},
}

# View Orientations
VIEW_AXIAL = "axial"
VIEW_SAGITTAL = "sagittal"
VIEW_CORONAL = "coronal"

VIEWS = [VIEW_AXIAL, VIEW_SAGITTAL, VIEW_CORONAL]

# File Formats
FORMAT_DICOM = "dcm"
FORMAT_NIFTI = "nii"
FORMAT_NIFTI_GZ = "nii.gz"
FORMAT_MHD = "mhd"
FORMAT_JSON = "json"

# Status
STATUS_NOT_STARTED = "not_started"
STATUS_IN_PROGRESS = "in_progress"
STATUS_COMPLETED = "completed"
STATUS_REVIEWED = "reviewed"
STATUS_REJECTED = "rejected"

STATES = [
    STATUS_NOT_STARTED,
    STATUS_IN_PROGRESS,
    STATUS_COMPLETED,
    STATUS_REVIEWED,
    STATUS_REJECTED,
]

# Image Statistics
MIN_VOLUME_SIZE = 100  # Minimum voxels for valid annotation
MAX_IMAGE_SIZE_MB = 500  # Maximum image file size in MB

# AI Model
DEFAULT_MODEL_NAME = "default_segmentation_model"
CONFIDENCE_THRESHOLD = 0.5

# UI Constants
DEFAULT_BRUSH_SIZE = 5
DEFAULT_ALPHA = 0.5
COLOR_PALETTE = [
    (255, 0, 0),      # Red
    (0, 255, 0),      # Green
    (0, 0, 255),      # Blue
    (255, 255, 0),    # Yellow
    (255, 0, 255),    # Magenta
    (0, 255, 255),    # Cyan
]

# Hotkeys
HOTKEY_UNDO = "Ctrl+Z"
HOTKEY_REDO = "Ctrl+Y"
HOTKEY_DELETE = "Delete"
HOTKEY_SAVE = "Ctrl+S"
HOTKEY_LOAD = "Ctrl+O"

# Database
DB_BATCH_SIZE = 100
