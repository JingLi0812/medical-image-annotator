"""Image processing utilities using SimpleITK."""

from typing import Union, Tuple
import numpy as np
import SimpleITK as sitk
from src.utils.logger import logger


class ImageProcessor:
    """Medical image processing with SimpleITK."""
    
    def __init__(self):
        """Initialize ImageProcessor."""
        self.current_image: Union[sitk.Image, None] = None
    
    def set_image(self, image: Union[sitk.Image, np.ndarray]) -> None:
        """
        Set current image.
        
        Args:
            image: SimpleITK Image or numpy array
        """
        if isinstance(image, np.ndarray):
            self.current_image = sitk.GetImageFromArray(image)
        else:
            self.current_image = image
    
    def get_statistics(self, image: Union[sitk.Image, np.ndarray, None] = None) -> dict:
        """
        Get image statistics.
        
        Args:
            image: Optional image (uses current if None)
            
        Returns:
            Dictionary with statistics
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        stats_filter = sitk.StatisticsImageFilter()
        stats_filter.Execute(image)
        
        return {
            'mean': stats_filter.GetMean(),
            'std': stats_filter.GetSigma(),
            'min': stats_filter.GetMinimum(),
            'max': stats_filter.GetMaximum(),
            'variance': stats_filter.GetVariance(),
        }
    
    def rescale_intensity(
        self,
        output_min: float = 0,
        output_max: float = 255,
        image: Union[sitk.Image, np.ndarray, None] = None
    ) -> np.ndarray:
        """
        Rescale image intensity.
        
        Args:
            output_min: Output minimum value
            output_max: Output maximum value
            image: Optional image (uses current if None)
            
        Returns:
            Rescaled image as numpy array
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        try:
            rescaled = sitk.Rescale(image, output_min, output_max)
            return sitk.GetArrayFromImage(rescaled)
        except Exception as e:
            logger.error(f"Error rescaling intensity: {str(e)}")
            raise
    
    def normalize_image(
        self,
        image: Union[sitk.Image, np.ndarray, None] = None
    ) -> np.ndarray:
        """
        Normalize image (zero mean, unit variance).
        
        Args:
            image: Optional image (uses current if None)
            
        Returns:
            Normalized image as numpy array
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        try:
            normalized = sitk.Normalize(image)
            return sitk.GetArrayFromImage(normalized)
        except Exception as e:
            logger.error(f"Error normalizing image: {str(e)}")
            raise
    
    def resample_image(
        self,
        new_spacing: Tuple[float, float, float],
        image: Union[sitk.Image, np.ndarray, None] = None
    ) -> np.ndarray:
        """
        Resample image to new spacing.
        
        Args:
            new_spacing: Target voxel spacing
            image: Optional image (uses current if None)
            
        Returns:
            Resampled image as numpy array
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        try:
            orig_spacing = image.GetSpacing()
            orig_size = image.GetSize()
            
            new_size = tuple(int(round(orig_size[i] * orig_spacing[i] / new_spacing[i])) 
                            for i in range(3))
            
            resample = sitk.ResampleImageFilter()
            resample.SetOutputSpacing(new_spacing)
            resample.SetSize(new_size)
            resample.SetOutputOrigin(image.GetOrigin())
            resample.SetOutputDirection(image.GetDirection())
            
            resampled = resample.Execute(sitk.Cast(image, sitk.sitkFloat32))
            return sitk.GetArrayFromImage(resampled)
        except Exception as e:
            logger.error(f"Error resampling image: {str(e)}")
            raise
    
    def gaussian_blur(
        self,
        sigma: float = 1.0,
        image: Union[sitk.Image, np.ndarray, None] = None
    ) -> np.ndarray:
        """
        Apply Gaussian blur.
        
        Args:
            sigma: Standard deviation
            image: Optional image (uses current if None)
            
        Returns:
            Blurred image as numpy array
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        try:
            blurred = sitk.Median(image)
            return sitk.GetArrayFromImage(blurred)
        except Exception as e:
            logger.error(f"Error applying blur: {str(e)}")
            raise
    
    def threshold(
        self,
        lower: float,
        upper: float,
        inside_value: int = 1,
        outside_value: int = 0,
        image: Union[sitk.Image, np.ndarray, None] = None
    ) -> np.ndarray:
        """
        Apply threshold.
        
        Args:
            lower: Lower threshold value
            upper: Upper threshold value
            inside_value: Value for voxels inside range
            outside_value: Value for voxels outside range
            image: Optional image (uses current if None)
            
        Returns:
            Thresholded image as numpy array
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        try:
            thresholded = sitk.BinaryThreshold(
                image, lower, upper, inside_value, outside_value
            )
            return sitk.GetArrayFromImage(thresholded)
        except Exception as e:
            logger.error(f"Error applying threshold: {str(e)}")
            raise
    
    def connected_component_analysis(
        self,
        image: Union[sitk.Image, np.ndarray, None] = None
    ) -> Tuple[np.ndarray, int]:
        """
        Perform connected component analysis.
        
        Args:
            image: Optional binary image (uses current if None)
            
        Returns:
            Tuple of (labeled image, number of components)
        """
        if image is None:
            image = self.current_image
        
        if image is None:
            raise ValueError("No image set")
        
        if isinstance(image, np.ndarray):
            image = sitk.GetImageFromArray(image)
        
        try:
            labeled = sitk.ConnectedComponent(image)
            num_components = sitk.GetArrayFromImage(labeled).max()
            return sitk.GetArrayFromImage(labeled), int(num_components)
        except Exception as e:
            logger.error(f"Error in connected component analysis: {str(e)}")
            raise
    
    @staticmethod
    def crop_image(
        image: np.ndarray,
        roi: Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]
    ) -> np.ndarray:
        """
        Crop image to ROI.
        
        Args:
            image: Image array
            roi: Region of interest as ((x_min, x_max), (y_min, y_max), (z_min, z_max))
            
        Returns:
            Cropped image
        """
        return image[
            roi[2][0]:roi[2][1],
            roi[1][0]:roi[1][1],
            roi[0][0]:roi[0][1]
        ]
