"""Medical image loading and management."""

import os
from pathlib import Path
from typing import Union, List, Tuple, Optional
import numpy as np
import SimpleITK as sitk
import pydicom
import nibabel as nib
from src.utils.logger import logger


class ImageLoader:
    """Load and manage medical images (DICOM, NIfTI, MHD, etc.)."""
    
    SUPPORTED_FORMATS = {
        'dcm': 'DICOM',
        'nii': 'NIfTI',
        'nii.gz': 'NIfTI compressed',
        'mhd': 'MetaImage',
        'mha': 'MetaImage',
    }
    
    def __init__(self):
        """Initialize ImageLoader."""
        self.current_image: Optional[np.ndarray] = None
        self.current_metadata: Optional[dict] = None
        self.current_path: Optional[Path] = None
    
    def load_dicom_series(self, dirpath: Union[str, Path]) -> Tuple[np.ndarray, dict]:
        """
        Load DICOM series from directory.
        
        Args:
            dirpath: Path to directory containing DICOM files
            
        Returns:
            Tuple of (image_array, metadata_dict)
        """
        dirpath = Path(dirpath)
        if not dirpath.is_dir():
            raise ValueError(f"Invalid directory path: {dirpath}")
        
        try:
            # Use SimpleITK to read DICOM series
            reader = sitk.ImageSeriesReader()
            filenames = reader.GetGDCMSeriesFileNames(str(dirpath))
            
            if len(filenames) == 0:
                raise ValueError(f"No DICOM files found in {dirpath}")
            
            reader.SetFileNames(filenames)
            image = reader.Execute()
            
            # Convert to numpy array
            image_array = sitk.GetArrayFromImage(image)
            
            # Extract metadata from first file
            metadata = self._extract_dicom_metadata(filenames[0])
            metadata['spacing'] = image.GetSpacing()
            metadata['origin'] = image.GetOrigin()
            metadata['direction'] = image.GetDirection()
            metadata['num_files'] = len(filenames)
            
            self.current_image = image_array
            self.current_metadata = metadata
            self.current_path = dirpath
            
            logger.info(f"Loaded DICOM series from {dirpath}: shape={image_array.shape}")
            return image_array, metadata
            
        except Exception as e:
            logger.error(f"Error loading DICOM series from {dirpath}: {str(e)}")
            raise
    
    def load_single_dicom(self, filepath: Union[str, Path]) -> Tuple[np.ndarray, dict]:
        """
        Load single DICOM file.
        
        Args:
            filepath: Path to DICOM file
            
        Returns:
            Tuple of (image_array, metadata_dict)
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"DICOM file not found: {filepath}")
        
        try:
            image = sitk.ReadImage(str(filepath))
            image_array = sitk.GetArrayFromImage(image)
            metadata = self._extract_dicom_metadata(str(filepath))
            
            self.current_image = image_array
            self.current_metadata = metadata
            self.current_path = filepath
            
            logger.info(f"Loaded single DICOM from {filepath}: shape={image_array.shape}")
            return image_array, metadata
            
        except Exception as e:
            logger.error(f"Error loading DICOM file {filepath}: {str(e)}")
            raise
    
    def load_nifti(self, filepath: Union[str, Path]) -> Tuple[np.ndarray, dict]:
        """
        Load NIfTI file.
        
        Args:
            filepath: Path to NIfTI file
            
        Returns:
            Tuple of (image_array, metadata_dict)
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"NIfTI file not found: {filepath}")
        
        try:
            nifti_img = nib.load(filepath)
            image_array = nifti_img.get_fdata()
            
            metadata = {
                'affine': nifti_img.affine.tolist(),
                'header': {
                    'shape': nifti_img.shape,
                    'dtype': str(nifti_img.get_data_dtype()),
                },
                'filename': filepath.name,
            }
            
            self.current_image = image_array
            self.current_metadata = metadata
            self.current_path = filepath
            
            logger.info(f"Loaded NIfTI from {filepath}: shape={image_array.shape}")
            return image_array, metadata
            
        except Exception as e:
            logger.error(f"Error loading NIfTI file {filepath}: {str(e)}")
            raise
    
    def load_image(self, filepath: Union[str, Path]) -> Tuple[np.ndarray, dict]:
        """
        Load medical image from file (auto-detect format).
        
        Args:
            filepath: Path to medical image file
            
        Returns:
            Tuple of (image_array, metadata_dict)
        """
        filepath = Path(filepath)
        
        # Try to determine format from extension
        if filepath.suffix.lower() == '.dcm':
            return self.load_single_dicom(filepath)
        elif filepath.suffix.lower() == '.gz':  # .nii.gz
            return self.load_nifti(filepath)
        elif filepath.suffix.lower() in ['.nii', '.mhd', '.mha']:
            return self.load_nifti(filepath) if filepath.suffix == '.nii' else self._load_mhd(filepath)
        else:
            raise ValueError(f"Unsupported image format: {filepath.suffix}")
    
    def _load_mhd(self, filepath: Union[str, Path]) -> Tuple[np.ndarray, dict]:
        """Load MetaImage (MHD) file."""
        try:
            image = sitk.ReadImage(str(filepath))
            image_array = sitk.GetArrayFromImage(image)
            
            metadata = {
                'spacing': image.GetSpacing(),
                'origin': image.GetOrigin(),
                'filename': Path(filepath).name,
            }
            
            self.current_image = image_array
            self.current_metadata = metadata
            self.current_path = Path(filepath)
            
            logger.info(f"Loaded MHD from {filepath}: shape={image_array.shape}")
            return image_array, metadata
            
        except Exception as e:
            logger.error(f"Error loading MHD file {filepath}: {str(e)}")
            raise
    
    @staticmethod
    def _extract_dicom_metadata(filepath: str) -> dict:
        """Extract metadata from DICOM file."""
        try:
            dcm = pydicom.dcmread(filepath)
            metadata = {
                'patient_id': str(dcm.PatientID) if hasattr(dcm, 'PatientID') else 'Unknown',
                'patient_name': str(dcm.PatientName) if hasattr(dcm, 'PatientName') else 'Unknown',
                'modality': str(dcm.Modality) if hasattr(dcm, 'Modality') else 'Unknown',
                'study_date': str(dcm.StudyDate) if hasattr(dcm, 'StudyDate') else 'Unknown',
                'study_time': str(dcm.StudyTime) if hasattr(dcm, 'StudyTime') else 'Unknown',
                'series_description': str(dcm.SeriesDescription) if hasattr(dcm, 'SeriesDescription') else 'Unknown',
            }
            return metadata
        except Exception as e:
            logger.warning(f"Could not extract all DICOM metadata: {str(e)}")
            return {}
    
    def save_image_as_nifti(self, output_path: Union[str, Path], image: Optional[np.ndarray] = None) -> None:
        """
        Save image as NIfTI file.
        
        Args:
            output_path: Output file path
            image: Image array (uses current_image if None)
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image loaded")
        
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create NIfTI image
            nifti_img = nib.Nifti1Image(image, np.eye(4))
            nib.save(nifti_img, output_path)
            
            logger.info(f"Image saved as NIfTI to {output_path}")
        except Exception as e:
            logger.error(f"Error saving NIfTI file: {str(e)}")
            raise
    
    def get_current_image_info(self) -> dict:
        """Get information about current loaded image."""
        if self.current_image is None:
            return {}
        
        return {
            'shape': self.current_image.shape,
            'dtype': str(self.current_image.dtype),
            'min': float(np.min(self.current_image)),
            'max': float(np.max(self.current_image)),
            'mean': float(np.mean(self.current_image)),
            'path': str(self.current_path),
            'metadata': self.current_metadata,
        }
