from fastapi import FastAPI
import uvicorn
import logging
import os
from fastapi.middleware.cors import CORSMiddleware
from src.routes.upload_routes import upload_routes
from src.middleware.logging_middleware import LoggingMiddleware
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

version = "v1"
api = f'/api/{version}'

# CORS configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true"
CORS_ALLOW_METHODS = os.getenv("CORS_ALLOW_METHODS", "*").split(",")
CORS_ALLOW_HEADERS = os.getenv("CORS_ALLOW_HEADERS", "*").split(",")

app = FastAPI(
    version=version,
    title = "Small backend service API",
    description= "This is a fastapi small backend service api for uploading images",
    contact={
        "name": "Jerry Boateng",
        "email": "jerryboateng300@gmail.com",
    },
   
)

# Add CORS middleware (must be added before other middleware)
# Handle wildcard origins - if "*" is in the list, use ["*"] for allow_origins
cors_origins = ["*"] if "*" in CORS_ORIGINS else CORS_ORIGINS
cors_methods = ["*"] if "*" in CORS_ALLOW_METHODS else CORS_ALLOW_METHODS
cors_headers = ["*"] if "*" in CORS_ALLOW_HEADERS else CORS_ALLOW_HEADERS

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=CORS_ALLOW_CREDENTIALS,
    allow_methods=cors_methods,
    allow_headers=cors_headers,
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

app.include_router(upload_routes, prefix=api)

@app.get(api + "/health")
# Health check endpoint
def health_check():
    return {"message": "OK"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)