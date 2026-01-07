from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from src.utils.config import API_KEY, API_KEY_HEADER, ENABLE_AUTH
import logging

logger = logging.getLogger(__name__)

# API Key header security scheme
api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """
    Verify API key from request header.
    
    Args:
        api_key: API key from request header
        
    Returns:
        str: Verified API key
        
    Raises:
        HTTPException: If authentication is enabled and API key is invalid/missing
    """
    # If authentication is disabled, allow all requests
    if not ENABLE_AUTH:
        return api_key or "anonymous"
    
    # Check if API key is provided
    if not api_key:
        logger.warning("API key missing from request")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required. Please provide X-API-Key header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    # Verify API key matches
    if api_key != API_KEY:
        logger.warning(f"Invalid API key attempted: {api_key[:10]}...")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    logger.debug("API key verified successfully")
    return api_key

