import logging
from typing import Tuple, Optional
from PIL import Image
from fastapi import UploadFile
from config.config import Config

logger = logging.getLogger(__name__)

def allowed_file(filename: str) -> bool:
    """
    Checks if the file has an allowed extension
    
    Args:
        filename: Filename
        
    Returns:
        bool: True if the extension is allowed
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def validate_image_file(file: UploadFile) -> Tuple[bool, str]:
    """
    Validates an image file
    
    Args:
        file: Uploaded file
        
    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    if not file:
        return False, "No file provided"
    
    if file.filename == '':
        return False, "No file selected"
    
    if not allowed_file(file.filename):
        return False, f"File type not allowed. Allowed extensions: {', '.join(Config.ALLOWED_EXTENSIONS)}"
    
    # Check file size
    if hasattr(file, 'size') and file.size and file.size > Config.MAX_IMAGE_SIZE:
        return False, f"File is too large. Maximum allowed size: {Config.MAX_IMAGE_SIZE / (1024*1024):.1f}MB"
    
    return True, ""

def process_uploaded_image(file: UploadFile) -> Optional[Image.Image]:
    """
    Processes and converts an uploaded file to PIL Image
    
    Args:
        file: Uploaded file
        
    Returns:
        Image.Image or None if error
    """
    try:
        # Validate the file
        is_valid, error_message = validate_image_file(file)
        if not is_valid:
            logger.error(f"Invalid file: {error_message}")
            return None
        
        # Try to open the image
        image = Image.open(file.file)
        
        # Verify it's a valid image
        image.verify()
        
        file.file.seek(0)
        image = Image.open(file.file)
        
        logger.info(f"Image processed successfully: {file.filename}, Size: {image.size}, Mode: {image.mode}")
        return image
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        return None
