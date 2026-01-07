from fastapi import APIRouter, File, UploadFile, HTTPException, status, Depends
from src.schema.upload_image_model import (
    UploadImageResponseModel,
    AnalyzeImageRequestModel,
    AnalyzeImageResponseModel
)
from src.services.upload_service import save_uploaded_image
from src.services.analysis_service import analyze_image
from src.middleware.auth import verify_api_key
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

upload_routes = APIRouter()


@upload_routes.post(
    "/upload",
    response_model=UploadImageResponseModel,
    status_code=status.HTTP_201_CREATED,
    summary="Upload an image",
    description="Upload a JPEG or PNG image (max 5MB). Returns a unique image_id."
)
async def upload_image(
    file: UploadFile = File(...),
    api_key: str = Depends(verify_api_key)
):
    """
    Upload an image endpoint.
    
    Validates the image file (type and size) and saves it to local storage.
    Returns a unique image_id that can be used for analysis.
    
    Args:
        file: The image file to upload (JPEG or PNG, max 5MB)
        
    Returns:
        UploadImageResponseModel: Contains the generated image_id
        
    Raises:
        HTTPException: If validation fails or upload error occurs
    """
    try:
        logger.info(f"Received upload request for file: {file.filename}, content_type: {file.content_type}")
        
        image_id = await save_uploaded_image(file)
        
        logger.info(f"Successfully uploaded image with id: {image_id}")
        
        return UploadImageResponseModel(image_id=image_id)
    
    except HTTPException as e:
        # Log validation errors with details
        logger.warning(f"Upload validation failed: {e.detail} for file: {file.filename}")
        # Re-raise HTTP exceptions (validation errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error during upload: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@upload_routes.post(
    "/analyze",
    response_model=AnalyzeImageResponseModel,
    summary="Analyze an uploaded image",
    description="Analyze an uploaded image by image_id. Returns mock analysis results including skin type, detected issues, and confidence score."
)
async def analyze_image_endpoint(
    request: AnalyzeImageRequestModel,
    api_key: str = Depends(verify_api_key)
):
    """
    Analyze an image endpoint.
    
    Performs mock analysis on an uploaded image identified by image_id.
    Returns structured analysis results including skin type, detected issues, and confidence score.
    
    Args:
        request: Request body containing the image_id
        
    Returns:
        AnalyzeImageResponseModel: Analysis results with skin_type, issues, and confidence
        
    Raises:
        HTTPException: If image_id not found or analysis fails
    """
    try:
        logger.info(f"Received analysis request for image_id: {request.image_id}")
        
        analysis_result = analyze_image(request.image_id)
        
        logger.info(f"Successfully analyzed image {request.image_id}")
        
        return AnalyzeImageResponseModel(**analysis_result)
    
    except HTTPException:
        # Re-raise HTTP exceptions (not found errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error during analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
