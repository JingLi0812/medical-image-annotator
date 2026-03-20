"""Metadata management for medical images."""

from typing import Dict, Any, Optional
from pathlib import Path
from src.utils.logger import logger


class MetadataManager:
    """Manage and extract medical image metadata."""
    
    # Standard DICOM modalities
    MODALITIES = {
        'CT': 'Computed Tomography',
        'MR': 'Magnetic Resonance',
        'PT': 'Positron Emission Tomography',
        'US': 'Ultrasound',
        'XC': 'X-Ray',
    }
    
    # Common anatomical regions
    ANATOMICAL_REGIONS = {
        'lung': 'Thorax',
        'liver': 'Abdomen',
        'kidney': 'Abdomen',
        'brain': 'Head',
        'heart': 'Thorax',
        'spine': 'Spine',
        'bone': 'Musculoskeletal',
    }
    
    def __init__(self):
        """Initialize MetadataManager."""
        self.metadata_cache: Dict[str, Dict[str, Any]] = {}
    
    def extract_basic_info(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract basic information from image metadata.
        
        Args:
            metadata: Raw metadata dictionary
            
        Returns:
            Structured metadata dictionary
        """
        basic_info = {
            'patient_id': metadata.get('patient_id', 'Unknown'),
            'patient_name': metadata.get('patient_name', 'Unknown'),
            'modality': metadata.get('modality', 'Unknown'),
            'study_date': metadata.get('study_date', 'Unknown'),
            'study_time': metadata.get('study_time', 'Unknown'),
            'series_description': metadata.get('series_description', 'Unknown'),
        }
        return basic_info
    
    def get_modality_name(self, modality_code: str) -> str:
        """
        Get full modality name from code.
        
        Args:
            modality_code: DICOM modality code (e.g., 'CT', 'MR')
            
        Returns:
            Full modality name
        """
        return self.MODALITIES.get(modality_code.upper(), modality_code)
    
    def add_custom_metadata(self, image_id: str, key: str, value: Any) -> None:
        """
        Add custom metadata entry.
        
        Args:
            image_id: Image identifier
            key: Metadata key
            value: Metadata value
        """
        if image_id not in self.metadata_cache:
            self.metadata_cache[image_id] = {}
        
        self.metadata_cache[image_id][key] = value
        logger.debug(f"Added metadata: {image_id}.{key} = {value}")
    
    def get_metadata(self, image_id: str) -> Dict[str, Any]:
        """
        Get cached metadata for image.
        
        Args:
            image_id: Image identifier
            
        Returns:
            Metadata dictionary
        """
        return self.metadata_cache.get(image_id, {})
    
    def get_recommended_windowing(self, anatomical_region: str) -> Optional[Dict[str, int]]:
        """
        Get recommended windowing parameters for anatomical region.
        
        Args:
            anatomical_region: Anatomical region name
            
        Returns:
            Dict with 'level' and 'width' keys, or None
        """
        windowing_presets = {
            'lung': {'level': -400, 'width': 1500},
            'bone': {'level': 400, 'width': 2000},
            'soft_tissue': {'level': 40, 'width': 400},
            'abdomen': {'level': 40, 'width': 350},
            'brain': {'level': 40, 'width': 80},
            'liver': {'level': 80, 'width': 150},
            'mediastinum': {'level': 50, 'width': 350},
        }
        
        region_lower = anatomical_region.lower()
        return windowing_presets.get(region_lower)
    
    @staticmethod
    def is_pet_ct_study(metadata: Dict[str, Any]) -> bool:
        """
        Check if study is PET/CT.
        
        Args:
            metadata: Metadata dictionary
            
        Returns:
            True if both PET and CT modalities detected
        """
        modality = str(metadata.get('modality', '')).upper()
        return 'PT' in modality and 'CT' in modality
    
    @staticmethod
    def sanitize_patient_name(patient_name: str) -> str:
        """
        Sanitize patient name for display.
        
        Args:
            patient_name: Original patient name
            
        Returns:
            Sanitized patient name
        """
        # Remove special characters
        sanitized = ''.join(c for c in patient_name if c.isalnum() or c.isspace())
        return sanitized.strip()
    
    def validate_image_metadata(self, metadata: Dict[str, Any]) -> bool:
        """
        Validate that metadata contains required fields.
        
        Args:
            metadata: Metadata dictionary
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ['patient_id', 'modality']
        for field in required_fields:
            if field not in metadata or metadata[field] == 'Unknown':
                logger.warning(f"Missing required field: {field}")
                return False
        return True
