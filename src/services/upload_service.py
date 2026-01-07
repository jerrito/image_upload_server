import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException
from src.utils.config import UPLOAD_DIR, MAX_FILE_SIZE, ALLOWED_EXTENSIONS, ALLOWED_MIME_TYPES


def validate_image_file(file: UploadFile) -> None:
    """
    Validate image file type and size.
    
    Args:
        file: The uploaded file
        
    Raises:
        HTTPException: If validation fails
    """
    import logging
    logger = logging.getLogger(__name__)
    
    # Check file extension
    if not file.filename:
        logger.warning("Upload request missing filename")
        raise HTTPException(
            status_code=400,
            detail="File must have a filename"
        )
    
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        logger.warning(f"Invalid file extension: {file_extension} for file: {file.filename}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Check MIME type (more lenient - allow None or common variations)
    content_type = file.content_type or ""
    # Normalize common MIME type variations
    normalized_content_type = content_type.lower().replace("jpg", "jpeg")
    
    # Allow if MIME type matches or if extension is valid (mobile apps sometimes send wrong MIME types)
    if content_type and normalized_content_type not in [m.lower() for m in ALLOWED_MIME_TYPES]:
        # If we have a valid extension, be lenient with MIME type (common mobile app issue)
        if file_extension in ALLOWED_EXTENSIONS:
            logger.info(f"Accepting file with valid extension but non-standard MIME type: {content_type}")
            return  # Allow it since extension is valid
        else:
            logger.warning(f"Invalid MIME type: {content_type} for file: {file.filename}")
            raise HTTPException(
                status_code=400,
                detail=f"Invalid MIME type: {content_type}. Allowed types: {', '.join(ALLOWED_MIME_TYPES)}"
            )


async def save_uploaded_image(file: UploadFile) -> str:
    """
    Save uploaded image to local storage and return image_id.
    
    Args:
        file: The uploaded file
        
    Returns:
        str: Generated image_id
        
    Raises:
        HTTPException: If file is too large or save fails
    """
    # Validate file
    validate_image_file(file)
    
    # Read file content to check size
    content = await file.read()
    file_size = len(content)
    
    # Check file size
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / (1024 * 1024):.1f}MB"
        )
    
    # Generate unique image_id
    image_id = str(uuid.uuid4())
    
    # Determine file extension
    file_extension = Path(file.filename).suffix.lower()
    
    # Save file
    file_path = UPLOAD_DIR / f"{image_id}{file_extension}"
    
    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )
    
    return image_id


def get_image_path(image_id: str) -> Path:
    """
    Get the file path for a given image_id.
    
    Args:
        image_id: The image identifier
        
    Returns:
        Path: Path to the image file
        
    Raises:
        HTTPException: If image not found
    """
    # Try to find the file with any allowed extension
    for ext in ALLOWED_EXTENSIONS:
        file_path = UPLOAD_DIR / f"{image_id}{ext}"
        if file_path.exists():
            return file_path
    
    raise HTTPException(
        status_code=404,
        detail=f"Image with id '{image_id}' not found"
    )


def image_exists(image_id: str) -> bool:
    """
    Check if an image exists for the given image_id.
    
    Args:
        image_id: The image identifier
        
    Returns:
        bool: True if image exists, False otherwise
    """
    for ext in ALLOWED_EXTENSIONS:
        file_path = UPLOAD_DIR / f"{image_id}{ext}"
        if file_path.exists():
            return True
    return False

