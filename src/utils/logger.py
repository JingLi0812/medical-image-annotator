"""Logging configuration for Medical Image Annotator."""

import logging
import logging.handlers
from pathlib import Path
from src.config import config


def setup_logging(log_level: str = None) -> logging.Logger:
    """Configure logging for the application."""
    
    if log_level is None:
        log_level = config.LOG_LEVEL
    
    # Ensure logs directory exists
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger("medical_annotator")
    logger.setLevel(getattr(logging, log_level))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Create formatters
    formatter = logging.Formatter(config.LOG_FORMAT)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation
    log_file = config.LOGS_DIR / "medical_annotator.log"
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(getattr(logging, log_level))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


# Initialize global logger
logger = setup_logging()
