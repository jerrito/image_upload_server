import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base directory for the project
BASE_DIR = Path(__file__).parent.parent.parent

# Upload directory configuration
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# File validation settings
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB in bytes
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/jpg"}

# API Key authentication
API_KEY = os.getenv("API_KEY", "dev-api-key-change-in-production")
API_KEY_HEADER = "X-API-Key"
ENABLE_AUTH = os.getenv("ENABLE_AUTH", "false").lower() == "true"

