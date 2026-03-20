"""Configuration management for Medical Image Annotator."""

import os
from pathlib import Path
from typing import Dict, Any
import yaml


class Config:
    """Application configuration settings."""
    
    # Application
    APP_NAME: str = "Medical Image Annotator"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    MODELS_DIR: Path = BASE_DIR / "models"
    LOGS_DIR: Path = BASE_DIR / "logs"
    
    # Medical Image Processing
    SUPPORTED_FORMATS: list = ["dcm", "nii", "nii.gz", "mhd", "raw", "mha"]
    DEFAULT_WINDOWING: Dict[str, Dict[str, int]] = {
        "lung": {"level": -400, "width": 1500},
        "bone": {"level": 400, "width": 2000},
        "soft_tissue": {"level": 40, "width": 400},
        "abdomen": {"level": 40, "width": 350},
        "brain": {"level": 40, "width": 80},
    }
    
    # AI Model Settings
    USE_GPU: bool = True
    MODEL_DEVICE: str = "cuda" if USE_GPU else "cpu"
    BATCH_SIZE: int = 1
    NUM_WORKERS: int = 4
    
    # UI Settings
    WINDOW_WIDTH: int = 1200
    WINDOW_HEIGHT: int = 800
    DEFAULT_THEME: str = "dark"
    
    # Database
    DATABASE_URL: str = "sqlite:///./annotations.db"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def load_config(config_path: Path = None) -> Config:
    """Load configuration from file or use defaults."""
    return Config()


# Create global config instance
config = Config()

# Create directories if they don't exist
config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
config.DATA_DIR.mkdir(parents=True, exist_ok=True)
config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
