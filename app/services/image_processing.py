import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)


class ImageProcessingService:
    """Service for image preprocessing operations"""
    
    def __init__(self, config):
        self.config = config
        self.max_dimension = config.get('MAX_IMAGE_DIMENSION', 3000)
        self.png_compression = config.get('PNG_COMPRESSION', 9)
    
    def preprocess_image(self, input_path, output_path):
        """
        Apply comprehensive preprocessing to improve OCR accuracy
        
        Args:
            input_path: Path to input image
            output_path: Path to save processed image
            
        Returns:
            tuple: (success, message)
        """
        try:
            # Read image
            img = cv2.imread(input_path)
            
            if img is None:
                return False, "Failed to read image"
            
            logger.info(f"Original image shape: {img.shape}")
            
            # Step 1: Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Step 2: Noise removal
            denoised = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Step 3: Contrast enhancement
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            contrast_enhanced = clahe.apply(denoised)
            
            # Step 4: Thresholding
            _, binary = cv2.threshold(
                contrast_enhanced, 0, 255,
                cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )
            
            # Step 5: Morphological operations
            kernel = np.ones((2, 2), np.uint8)
            morphed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            morphed = cv2.morphologyEx(morphed, cv2.MORPH_OPEN, kernel)
            
            # Step 6: Sharpening
            sharpen_kernel = np.array([[-1, -1, -1],
                                      [-1,  9, -1],
                                      [-1, -1, -1]])
            sharpened = cv2.filter2D(morphed, -1, sharpen_kernel)
            
            # Step 7: Resize if needed
            sharpened = self._resize_if_needed(sharpened)
            
            # Step 8: Save as PNG
            cv2.imwrite(
                output_path, sharpened,
                [cv2.IMWRITE_PNG_COMPRESSION, self.png_compression]
            )
            
            logger.info(f"Successfully preprocessed image: {output_path}")
            return True, "Image preprocessed successfully"
            
        except Exception as e:
            logger.error(f"Error in image preprocessing: {str(e)}")
            return False, str(e)
    
    def _resize_if_needed(self, img):
        """Resize image if it exceeds maximum dimension"""
        height, width = img.shape
        
        if max(height, width) > self.max_dimension:
            scale = self.max_dimension / max(height, width)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            resized = cv2.resize(
                img, (new_width, new_height),
                interpolation=cv2.INTER_CUBIC
            )
            
            logger.info(f"Resized image to: {resized.shape}")
            return resized
        
        return img