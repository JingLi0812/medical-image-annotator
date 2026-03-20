"""Annotation storage and management."""

import json
from datetime import datetime
from pathlib import Path
from typing import Union, Dict, List, Any, Optional
import numpy as np
import nibabel as nib
from src.utils.logger import logger
from src.utils.constants import (
    ANNOTATION_TYPE_SEGMENTATION,
    ANNOTATION_TYPE_CLASSIFICATION,
    ANNOTATION_TYPE_LANDMARK,
)


class AnnotationStore:
    """Store and manage image annotations."""
    
    def __init__(self, storage_dir: Union[str, Path] = None):
        """
        Initialize AnnotationStore.
        
        Args:
            storage_dir: Directory for storing annotations
        """
        self.storage_dir = Path(storage_dir) if storage_dir else Path("./annotations")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.annotations: Dict[str, Dict[str, Any]] = {}
    
    def create_annotation(
        self,
        image_id: str,
        annotation_type: str,
        data: Any,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create a new annotation.
        
        Args:
            image_id: Unique identifier for the image
            annotation_type: Type of annotation (segmentation, classification, landmark)
            data: Annotation data (mask array, label dict, points list)
            metadata: Additional metadata
            
        Returns:
            Annotation dictionary
        """
        if image_id not in self.annotations:
            self.annotations[image_id] = []
        
        annotation = {
            'id': f"{image_id}_{len(self.annotations[image_id])}_{datetime.now().timestamp()}",
            'image_id': image_id,
            'type': annotation_type,
            'data': data,
            'metadata': metadata or {},
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
        }
        
        self.annotations[image_id].append(annotation)
        logger.info(f"Created annotation {annotation['id']}")
        return annotation
    
    def save_segmentation(
        self,
        image_id: str,
        mask: np.ndarray,
        output_path: Optional[Union[str, Path]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Path:
        """
        Save segmentation mask as NIfTI file.
        
        Args:
            image_id: Image identifier
            mask: Binary or multi-label mask array
            output_path: Output file path (auto-generated if None)
            metadata: Annotation metadata
            
        Returns:
            Path to saved file
        """
        if output_path is None:
            output_path = self.storage_dir / f"{image_id}_segmentation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.nii.gz"
        else:
            output_path = Path(output_path)
        
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert mask to proper dtype
            if mask.dtype != np.uint8 and mask.dtype != np.uint16:
                mask = mask.astype(np.uint8)
            
            # Create NIfTI image
            nifti_img = nib.Nifti1Image(mask, np.eye(4))
            nib.save(nifti_img, output_path)
            
            # Create annotation record
            self.create_annotation(
                image_id=image_id,
                annotation_type=ANNOTATION_TYPE_SEGMENTATION,
                data={'path': str(output_path), 'shape': mask.shape},
                metadata=metadata,
            )
            
            logger.info(f"Segmentation saved to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving segmentation: {str(e)}")
            raise
    
    def save_classification(
        self,
        image_id: str,
        label: str,
        confidence: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Save image classification annotation.
        
        Args:
            image_id: Image identifier
            label: Classification label
            confidence: Confidence score (0-1)
            metadata: Additional metadata
            
        Returns:
            Annotation dictionary
        """
        annotation = self.create_annotation(
            image_id=image_id,
            annotation_type=ANNOTATION_TYPE_CLASSIFICATION,
            data={'label': label, 'confidence': confidence},
            metadata=metadata,
        )
        logger.info(f"Classification saved: {label}")
        return annotation
    
    def save_landmark(
        self,
        image_id: str,
        points: List[tuple],
        labels: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Save landmark points annotation.
        
        Args:
            image_id: Image identifier
            points: List of (x, y, z) or (x, y) coordinates
            labels: Optional labels for each point
            metadata: Additional metadata
            
        Returns:
            Annotation dictionary
        """
        if labels and len(labels) != len(points):
            raise ValueError("Number of labels must match number of points")
        
        annotation = self.create_annotation(
            image_id=image_id,
            annotation_type=ANNOTATION_TYPE_LANDMARK,
            data={'points': points, 'labels': labels or []},
            metadata=metadata,
        )
        logger.info(f"Landmarks saved: {len(points)} points")
        return annotation
    
    def load_segmentation(self, filepath: Union[str, Path]) -> np.ndarray:
        """
        Load segmentation mask from NIfTI file.
        
        Args:
            filepath: Path to NIfTI file
            
        Returns:
            Mask array
        """
        try:
            nifti_img = nib.load(filepath)
            mask = nifti_img.get_fdata()
            logger.info(f"Loaded segmentation from {filepath}")
            return mask
        except Exception as e:
            logger.error(f"Error loading segmentation: {str(e)}")
            raise
    
    def save_metadata_json(
        self,
        image_id: str,
        output_path: Optional[Union[str, Path]] = None,
    ) -> Path:
        """
        Save all annotations as JSON metadata.
        
        Args:
            image_id: Image identifier
            output_path: Output file path (auto-generated if None)
            
        Returns:
            Path to saved file
        """
        if output_path is None:
            output_path = self.storage_dir / f"{image_id}_annotations.json"
        else:
            output_path = Path(output_path)
        
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Prepare data for JSON serialization
            data_to_save = {
                'image_id': image_id,
                'saved_at': datetime.now().isoformat(),
                'annotations': [],
            }
            
            if image_id in self.annotations:
                for ann in self.annotations[image_id]:
                    ann_copy = ann.copy()
                    # Convert numpy arrays to lists
                    if isinstance(ann_copy['data'].get('points'), list):
                        ann_copy['data']['points'] = [list(p) for p in ann_copy['data']['points']]
                    data_to_save['annotations'].append(ann_copy)
            
            with open(output_path, 'w') as f:
                json.dump(data_to_save, f, indent=2)
            
            logger.info(f"Metadata saved to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving metadata JSON: {str(e)}")
            raise
    
    def load_metadata_json(self, filepath: Union[str, Path]) -> Dict[str, Any]:
        """
        Load annotations from JSON metadata file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Metadata dictionary
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            logger.info(f"Loaded metadata from {filepath}")
            return data
        except Exception as e:
            logger.error(f"Error loading metadata JSON: {str(e)}")
            raise
    
    def get_image_annotations(self, image_id: str) -> List[Dict[str, Any]]:
        """Get all annotations for an image."""
        return self.annotations.get(image_id, [])
    
    def delete_annotation(self, image_id: str, annotation_id: str) -> bool:
        """Delete a specific annotation."""
        if image_id in self.annotations:
            self.annotations[image_id] = [
                ann for ann in self.annotations[image_id]
                if ann['id'] != annotation_id
            ]
            logger.info(f"Deleted annotation {annotation_id}")
            return True
        return False
