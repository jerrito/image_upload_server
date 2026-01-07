# Image Upload & Analysis Service

A FastAPI-based backend service that allows mobile apps to upload images and receive mock AI-style analysis results. This service handles image uploads, validates file types and sizes, stores images locally, and provides analysis endpoints with structured JSON responses.

## 📱 Mobile Integration

**For complete mobile app integration guide with code examples for iOS, Android, React Native, and Flutter, see [MOBILE_INTEGRATION.md](./MOBILE_INTEGRATION.md)**

## Features

- **Image Upload**: Accept JPEG/PNG images up to 5MB
- **File Validation**: Validates file type, MIME type, and size
- **Local Storage**: Stores uploaded images in a local directory
- **Mock Analysis**: Provides simulated skin analysis results
- **Error Handling**: Comprehensive error handling with meaningful messages
- **Structured Responses**: Clean JSON API responses
- **API Key Authentication**: Optional API key authentication (configurable)
- **Request/Response Logging**: Comprehensive logging middleware for all requests
- **CORS Support**: Cross-Origin Resource Sharing enabled for mobile and web app integration
- **Docker Support**: Containerized deployment with Docker and Docker Compose

## Project Structure

```
image-upload-service/
├── main.py                 # FastAPI application entry point
├── Dockerfile              # Docker container configuration
├── docker-compose.yml      # Docker Compose configuration
├── requirements.txt        # Python dependencies
├── src/
│   ├── routes/
│   │   └── upload_routes.py    # API route handlers
│   ├── services/
│   │   ├── upload_service.py      # Image upload logic
│   │   └── analysis_service.py    # Mock analysis logic
│   ├── middleware/
│   │   ├── auth.py              # API key authentication
│   │   └── logging_middleware.py # Request/response logging
│   ├── schema/
│   │   └── upload_image_model.py   # Pydantic models
│   └── utils/
│       └── config.py              # Configuration settings
├── uploads/                # Local storage for uploaded images (created automatically)
└── README.md
```

## Prerequisites

- Python 3.8+ (for local development)
- pip (Python package manager)
- Docker & Docker Compose (optional, for containerized deployment)

## Installation

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd image-upload-service
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Set up environment variables** (optional):
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` to configure:
   - `API_KEY`: Your API key for authentication (default: `dev-api-key-change-in-production`)
   - `ENABLE_AUTH`: Set to `true` to enable API key authentication (default: `false`)
   - `CORS_ORIGINS`: Comma-separated list of allowed origins, or `*` for all (default: `*`)
   - `CORS_ALLOW_CREDENTIALS`: Allow credentials in CORS requests (default: `true`)
   - `CORS_ALLOW_METHODS`: Comma-separated list of allowed HTTP methods, or `*` for all (default: `*`)
   - `CORS_ALLOW_HEADERS`: Comma-separated list of allowed headers, or `*` for all (default: `*`)

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Service

1. **Activate your virtual environment** (if not already activated):
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Start the server**:
   ```bash
   python main.py
   ```

   Or using uvicorn directly:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access the API**:
   - API Base URL: `http://localhost:8000`
   - Interactive API Docs: `http://localhost:8000/docs`
   - Alternative API Docs: `http://localhost:8000/redoc`

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Set environment variables**:
   ```bash
   export API_KEY=your-secret-api-key
   export ENABLE_AUTH=true  # Set to false to disable auth
   ```

2. **Build and run**:
   ```bash
   docker-compose up --build
   ```

3. **Run in detached mode**:
   ```bash
   docker-compose up -d
   ```

4. **View logs**:
   ```bash
   docker-compose logs -f
   ```

5. **Stop the service**:
   ```bash
   docker-compose down
   ```

### Using Docker directly

1. **Build the image**:
   ```bash
   docker build -t image-upload-service .
   ```

2. **Run the container**:
   ```bash
   docker run -d \
     -p 8000:8000 \
     -e API_KEY=your-secret-api-key \
     -e ENABLE_AUTH=true \
     -v $(pwd)/uploads:/app/uploads \
     --name image-upload-service \
     image-upload-service
   ```

3. **View logs**:
   ```bash
   docker logs -f image-upload-service
   ```

4. **Stop the container**:
   ```bash
   docker stop image-upload-service
   docker rm image-upload-service
   ```

## Authentication

The service supports optional API key authentication. By default, authentication is **disabled** for easier development.

### Enabling Authentication

1. **Set environment variable**:
   ```bash
   export ENABLE_AUTH=true
   ```
   
   Or in your `.env` file:
   ```
   ENABLE_AUTH=true
   API_KEY=your-secret-api-key-here
   ```

2. **Restart the service**

### Using API Key Authentication

When authentication is enabled, include the API key in the `X-API-Key` header:

**Example with curl**:
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "X-API-Key: your-secret-api-key-here" \
  -F "file=@image.jpg"
```

**Example with Python requests**:
```python
import requests

headers = {"X-API-Key": "your-secret-api-key-here"}
url = "http://localhost:8000/api/v1/upload"

with open("image.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files, headers=headers)
    print(response.json())
```

**Error Responses**:
- `401 Unauthorized`: API key missing
- `403 Forbidden`: Invalid API key

### Health Check Endpoint

The `/api/v1/health` endpoint does **not** require authentication and can be used for health checks and monitoring.

## CORS Configuration

The service includes CORS (Cross-Origin Resource Sharing) support to allow requests from mobile devices and web applications running on different origins.

### Default Configuration

By default, CORS is configured to allow **all origins** (`*`), which is suitable for local development. This allows mobile devices on your local network to connect to the API.

### Configuration Options

Configure CORS via environment variables in your `.env` file:

```bash
# Allow all origins (default for local development)
CORS_ORIGINS=*

# Or specify specific origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://192.168.1.100:3000,https://yourdomain.com

# Allow credentials (cookies, authorization headers)
CORS_ALLOW_CREDENTIALS=true

# Allowed HTTP methods (default: all)
CORS_ALLOW_METHODS=*

# Or specify specific methods
CORS_ALLOW_METHODS=GET,POST,PUT,DELETE,OPTIONS

# Allowed headers (default: all)
CORS_ALLOW_HEADERS=*
```

### Mobile Development Setup

For local mobile development:

1. **Find your computer's local IP address**:
   ```bash
   # macOS/Linux
   ifconfig | grep "inet " | grep -v 127.0.0.1
   
   # Windows
   ipconfig
   ```

2. **Start the server** (it already binds to `0.0.0.0` by default):
   ```bash
   python main.py
   ```

3. **Configure your mobile app** to use your computer's IP:
   ```
   http://192.168.1.XXX:8000/api/v1/upload
   ```

4. **With default CORS settings**, your mobile device should be able to make requests without issues.

### Production Configuration

For production, restrict CORS to specific origins:

```bash
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
CORS_ALLOW_CREDENTIALS=true
CORS_ALLOW_METHODS=GET,POST,OPTIONS
CORS_ALLOW_HEADERS=Content-Type,Authorization,X-API-Key
```

## Logging

The service includes comprehensive logging:

- **Request Logging**: All incoming requests are logged with method, path, client IP, and query parameters
- **Response Logging**: All responses are logged with status code and process time
- **Error Logging**: Errors are logged with full stack traces
- **Process Time**: Response headers include `X-Process-Time` for performance monitoring

### Log Format

```
2024-01-15 10:30:45 - src.middleware.logging_middleware - INFO - Request: POST /api/v1/upload | Client IP: 127.0.0.1 | Query params: {}
2024-01-15 10:30:45 - src.routes.upload_routes - INFO - Received upload request for file: image.jpg
2024-01-15 10:30:45 - src.routes.upload_routes - INFO - Successfully uploaded image with id: abc123-def456
2024-01-15 10:30:45 - src.middleware.logging_middleware - INFO - Response: POST /api/v1/upload | Status: 201 | Process time: 0.0234s
```

### Viewing Logs

**Local Development**:
Logs are printed to stdout/stderr.

**Docker**:
```bash
docker-compose logs -f
# or
docker logs -f image-upload-service
```

## API Endpoints

### 1. Health Check
- **Endpoint**: `GET /api/v1/health`
- **Description**: Check if the service is running
- **Response**:
  ```json
  {
    "message": "OK"
  }
  ```

### 2. Upload Image
- **Endpoint**: `POST /api/v1/upload`
- **Description**: Upload a JPEG or PNG image (max 5MB)
- **Authentication**: Required if `ENABLE_AUTH=true` (header: `X-API-Key`)
- **Request**: Multipart form data with `file` field
- **Success Response** (201):
  ```json
  {
    "image_id": "abc123-def456-ghi789"
  }
  ```
- **Error Responses**:
  - `400`: Invalid file type or size exceeded
  - `401`: API key missing (if auth enabled)
  - `403`: Invalid API key (if auth enabled)
  - `500`: Internal server error

**Example using curl** (without auth):
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@/path/to/your/image.jpg"
```

**Example using curl** (with auth):
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "X-API-Key: your-api-key" \
  -F "file=@/path/to/your/image.jpg"
```

**Example using Python requests**:
```python
import requests

url = "http://localhost:8000/api/v1/upload"
with open("image.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files)
    print(response.json())
```

### 3. Analyze Image
- **Endpoint**: `POST /api/v1/analyze`
- **Description**: Analyze an uploaded image by image_id
- **Authentication**: Required if `ENABLE_AUTH=true` (header: `X-API-Key`)
- **Request Body**:
  ```json
  {
    "image_id": "abc123-def456-ghi789"
  }
  ```
- **Success Response** (200):
  ```json
  {
    "image_id": "abc123-def456-ghi789",
    "skin_type": "Oily",
    "issues": ["Hyperpigmentation", "Acne"],
    "confidence": 0.87
  }
  ```
- **Error Responses**:
  - `401`: API key missing (if auth enabled)
  - `403`: Invalid API key (if auth enabled)
  - `404`: Image not found
  - `500`: Internal server error

**Example using curl** (without auth):
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"image_id": "abc123-def456-ghi789"}'
```

**Example using curl** (with auth):
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{"image_id": "abc123-def456-ghi789"}'
```

**Example using Python requests**:
```python
import requests

url = "http://localhost:8000/api/v1/analyze"
data = {"image_id": "abc123-def456-ghi789"}
response = requests.post(url, json=data)
print(response.json())
```

## Assumptions Made

1. **Local Storage**: Images are stored in a local `uploads/` directory. In production, this would typically be cloud storage (S3, GCS, etc.).

2. **Mock Analysis**: The analysis endpoint uses deterministic random generation based on image_id. Same image_id will always return the same results, but this is purely simulated logic.

3. **File Naming**: Images are stored with their original extension but renamed using UUIDs to prevent conflicts.

4. **Optional Authentication**: API key authentication is available but disabled by default. Set `ENABLE_AUTH=true` to enable it.

5. **Single Server**: Designed for single-server deployment. For production, you'd need distributed storage and potentially a database to track image metadata.

## Production Improvements

If this were a production service, I would implement:

1. **Cloud Storage**: Replace local file storage with cloud storage (AWS S3, Google Cloud Storage, Azure Blob Storage)

2. **Database**: Add a database (PostgreSQL/MongoDB) to store:
   - Image metadata
   - Analysis history
   - User associations
   - Upload timestamps

3. **Authentication & Authorization**: 
   - ✅ API key authentication (implemented)
   - JWT tokens for user sessions
   - Rate limiting per user/API key

4. **Real AI Integration**:
   - Integrate with actual ML models (TensorFlow, PyTorch)
   - Use image processing libraries (OpenCV, PIL)
   - Implement proper image preprocessing pipelines

5. **Error Handling & Logging**:
   - ✅ Request/response logging middleware (implemented)
   - Structured logging (JSON logs)
   - Error tracking (Sentry, Rollbar)

6. **Performance**:
   - Image compression/optimization
   - Caching for analysis results
   - Async processing with Celery/RQ for long-running analysis
   - CDN for serving images

7. **Testing**:
   - Unit tests for services
   - Integration tests for endpoints
   - Load testing

8. **Monitoring & Observability**:
   - Health check endpoints
   - Metrics collection (Prometheus)
   - Distributed tracing

9. **Security**:
   - Input sanitization
   - Virus scanning for uploads
   - CORS configuration
   - Rate limiting
   - File type validation (magic bytes, not just extension)

10. **Deployment**:
    - ✅ Docker containerization (implemented)
    - Kubernetes deployment configs
    - CI/CD pipeline
    - Environment-specific configurations

11. **API Versioning**: Proper API versioning strategy for backward compatibility

12. **Documentation**: OpenAPI/Swagger documentation with examples

## Testing the API

### Using the Interactive Docs
Visit `http://localhost:8000/docs` to use the Swagger UI interface for testing endpoints directly.

### Example Workflow

1. **Upload an image** (if auth enabled, add `-H "X-API-Key: your-api-key"`):
   ```bash
   curl -X POST "http://localhost:8000/api/v1/upload" \
     -F "file=@test_image.jpg"
   ```
   
   Response:
   ```json
   {"image_id": "550e8400-e29b-41d4-a716-446655440000"}
   ```

2. **Analyze the image** (if auth enabled, add `-H "X-API-Key: your-api-key"`):
   ```bash
   curl -X POST "http://localhost:8000/api/v1/analyze" \
     -H "Content-Type: application/json" \
     -d '{"image_id": "550e8400-e29b-41d4-a716-446655440000"}'
   ```
   
   Response:
   ```json
   {
     "image_id": "550e8400-e29b-41d4-a716-446655440000",
     "skin_type": "Combination",
     "issues": ["Hyperpigmentation", "Fine Lines"],
     "confidence": 0.82
   }
   ```

## License

This project is provided as-is for demonstration purposes.

