from pydantic import BaseModel
from typing import List, Optional


class UploadImageResponseModel(BaseModel):
    """Response model for image upload endpoint."""
    image_id: str


class AnalyzeImageRequestModel(BaseModel):
    """Request model for image analysis endpoint."""
    image_id: str


class AnalyzeImageResponseModel(BaseModel):
    """Response model for image analysis endpoint."""
    image_id: str
    skin_type: str
    issues: List[str]
    confidence: Optional[float] = None


class ErrorResponseModel(BaseModel):
    """Error response model."""
    detail: str
