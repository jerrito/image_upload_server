import random
from typing import List
from fastapi import HTTPException
from src.services.upload_service import image_exists


# Mock data for skin analysis
IMAGE_TYPES = ["black and white", "color", "grayscale", "sepia", "negative","normal"]
IMAGE_PROBLEMS = [
   "blurry image",
   "dark image",
   "light image",
   "noise image",
   "blurry image with low contrast",
   "dark image with low contrast",
   "light image with low contrast",
   "noise image with low contrast",
]


def analyze_image(image_id: str) -> dict:
    """
    Perform mock analysis on an image.
    
    This function simulates AI-style image analysis by generating
    random but realistic results based on the image_id.
    
    Args:
        image_id: The image identifier to analyze
        
    Returns:
        dict: Analysis results with skin_type, issues, and confidence
        
    Raises:
        HTTPException: If image not found
    """
    # Check if image exists
    if not image_exists(image_id):
        raise HTTPException(
            status_code=404,
            detail=f"Image with id '{image_id}' not found"
        )
    
    # Use image_id as seed for consistent results (same image_id = same results)
    # Convert UUID string to integer seed
    seed = hash(image_id) % (2**31)
    random.seed(seed)
    
    # Generate mock analysis results
    skin_type = random.choice(IMAGE_TYPES)
    
    # Generate 1-3 random issues
    num_issues = random.randint(1, 3)
    issues = random.sample(IMAGE_PROBLEMS, num_issues)
    
    # Generate confidence score between 0.7 and 0.95
    confidence = round(random.uniform(0.70, 0.95), 2)
    
    # Reset random seed to avoid affecting other operations
    random.seed()
    
    return {
        "image_id": image_id,
        "skin_type": skin_type,
        "issues": issues,
        "confidence": confidence
    }

