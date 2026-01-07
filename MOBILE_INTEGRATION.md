# Mobile App Integration Guide

Complete guide for integrating the Image Upload & Analysis Service API with mobile applications (iOS and Android).

## Table of Contents

- [Base URL Configuration](#base-url-configuration)
- [Authentication](#authentication)
- [API Endpoints](#api-endpoints)
  - [Health Check](#1-health-check)
  - [Upload Image](#2-upload-image)
  - [Analyze Image](#3-analyze-image)
- [Error Handling](#error-handling)
- [Platform-Specific Examples](#platform-specific-examples)
  - [iOS (Swift)](#ios-swift)
  - [Android (Kotlin)](#android-kotlin)
  - [React Native](#react-native)
  - [Flutter (Dart)](#flutter-dart)

---

## Base URL Configuration

### Local Development

1. **Find your computer's IP address**:
   ```bash
   # macOS/Linux
   ifconfig | grep "inet " | grep -v 127.0.0.1
   
   # Windows
   ipconfig
   ```

2. **Configure base URL** in your mobile app:
   ```
   http://YOUR_IP_ADDRESS:8000
   ```
   
   Example: `http://192.168.1.100:8000`

### Production

Use your production server URL:
```
https://your-api-domain.com
```

### API Version

All endpoints are prefixed with `/api/v1`

**Full base URL**: `http://YOUR_IP:8000/api/v1`

---

## Authentication

### API Key Authentication (Optional)

If authentication is enabled (`ENABLE_AUTH=true`), include the API key in all requests:

**Header**: `X-API-Key: your-api-key-here`

**Note**: By default, authentication is disabled for easier local development.

---

## API Endpoints

### 1. Health Check

Check if the API service is running.

**Endpoint**: `GET /api/v1/health`

**Authentication**: Not required

**Request**:
```http
GET /api/v1/health HTTP/1.1
Host: YOUR_IP:8000
```

**Success Response** (200):
```json
{
  "message": "OK"
}
```

**Use Case**: Use this endpoint to verify connectivity before making other API calls.

---

### 2. Upload Image

Upload a JPEG or PNG image for analysis.

**Endpoint**: `POST /api/v1/upload`

**Authentication**: Required if `ENABLE_AUTH=true` (header: `X-API-Key`)

**Content-Type**: `multipart/form-data`

**Request Parameters**:
- `file` (required): Image file (JPEG or PNG, max 5MB)

**Request Example**:
```http
POST /api/v1/upload HTTP/1.1
Host: YOUR_IP:8000
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW
X-API-Key: your-api-key-here (if auth enabled)

------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="file"; filename="image.jpg"
Content-Type: image/jpeg

[BINARY IMAGE DATA]
------WebKitFormBoundary7MA4YWxkTrZu0gW--
```

**Success Response** (201):
```json
{
  "image_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Error Responses**:

| Status Code | Description | Response Body |
|------------|-------------|---------------|
| 400 | Invalid file type or size exceeded | `{"detail": "Invalid file type. Allowed types: .jpg, .jpeg, .png"}` |
| 401 | API key missing (if auth enabled) | `{"detail": "API key is required. Please provide X-API-Key header."}` |
| 403 | Invalid API key (if auth enabled) | `{"detail": "Invalid API key"}` |
| 500 | Internal server error | `{"detail": "Internal server error: ..."}` |

**Validation Rules**:
- File types: `.jpg`, `.jpeg`, `.png`
- Maximum file size: 5MB
- MIME types: `image/jpeg`, `image/png`, `image/jpg`

---

### 3. Analyze Image

Analyze an uploaded image by its `image_id`.

**Endpoint**: `POST /api/v1/analyze`

**Authentication**: Required if `ENABLE_AUTH=true` (header: `X-API-Key`)

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "image_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Request Example**:
```http
POST /api/v1/analyze HTTP/1.1
Host: YOUR_IP:8000
Content-Type: application/json
X-API-Key: your-api-key-here (if auth enabled)

{
  "image_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Success Response** (200):
```json
{
  "image_id": "550e8400-e29b-41d4-a716-446655440000",
  "skin_type": "Oily",
  "issues": ["Hyperpigmentation", "Acne"],
  "confidence": 0.87
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `image_id` | string | The unique identifier of the analyzed image |
| `skin_type` | string | Detected skin type: "Oily", "Dry", "Combination", "Normal", or "Sensitive" |
| `issues` | array[string] | List of detected skin issues (e.g., "Hyperpigmentation", "Acne", "Wrinkles") |
| `confidence` | float | Analysis confidence score (0.70 - 0.95) |

**Error Responses**:

| Status Code | Description | Response Body |
|------------|-------------|---------------|
| 401 | API key missing (if auth enabled) | `{"detail": "API key is required. Please provide X-API-Key header."}` |
| 403 | Invalid API key (if auth enabled) | `{"detail": "Invalid API key"}` |
| 404 | Image not found | `{"detail": "Image with id 'xxx' not found"}` |
| 500 | Internal server error | `{"detail": "Internal server error: ..."}` |

---

## Error Handling

### Standard Error Response Format

All errors follow this format:
```json
{
  "detail": "Error message description"
}
```

### Error Handling Best Practices

1. **Always check HTTP status codes** before parsing response
2. **Handle network errors** (timeout, no connection)
3. **Validate file size** before upload (client-side)
4. **Show user-friendly error messages** based on status codes
5. **Retry logic** for 500 errors (with exponential backoff)

### Common Error Scenarios

| Scenario | Status Code | User Action |
|----------|-------------|-------------|
| Network unavailable | N/A | Show "No internet connection" |
| File too large | 400 | Show "File must be less than 5MB" |
| Invalid file type | 400 | Show "Only JPEG and PNG images are supported" |
| Image not found | 404 | Show "Image not found. Please upload again." |
| Server error | 500 | Show "Server error. Please try again." |

---

## Platform-Specific Examples

### iOS (Swift)

#### Setup

Add to your `Info.plist`:
```xml
<key>NSAppTransportSecurity</key>
<dict>
    <key>NSAllowsArbitraryLoads</key>
    <true/>
</dict>
```

#### API Service Class

```swift
import Foundation
import UIKit

class ImageUploadService {
    private let baseURL = "http://YOUR_IP:8000/api/v1"
    private let apiKey = "your-api-key-here" // Optional if auth enabled
    private let enableAuth = false // Set to true if auth enabled
    
    // MARK: - Health Check
    func checkHealth(completion: @escaping (Result<String, Error>) -> Void) {
        guard let url = URL(string: "\(baseURL)/health") else {
            completion(.failure(NSError(domain: "Invalid URL", code: -1)))
            return
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = "GET"
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            if let error = error {
                completion(.failure(error))
                return
            }
            
            guard let httpResponse = response as? HTTPURLResponse,
                  httpResponse.statusCode == 200,
                  let data = data,
                  let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let message = json["message"] as? String else {
                completion(.failure(NSError(domain: "Invalid response", code: -1)))
                return
            }
            
            completion(.success(message))
        }.resume()
    }
    
    // MARK: - Upload Image
    func uploadImage(image: UIImage, completion: @escaping (Result<String, Error>) -> Void) {
        guard let url = URL(string: "\(baseURL)/upload"),
              let imageData = image.jpegData(compressionQuality: 0.8) else {
            completion(.failure(NSError(domain: "Invalid image", code: -1)))
            return
        }
        
        // Validate file size (5MB max)
        if imageData.count > 5 * 1024 * 1024 {
            completion(.failure(NSError(domain: "File too large", code: -1)))
            return
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        
        // Add API key if auth enabled
        if enableAuth {
            request.setValue(apiKey, forHTTPHeaderField: "X-API-Key")
        }
        
        let boundary = UUID().uuidString
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
        
        var body = Data()
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"file\"; filename=\"image.jpg\"\r\n".data(using: .utf8)!)
        body.append("Content-Type: image/jpeg\r\n\r\n".data(using: .utf8)!)
        body.append(imageData)
        body.append("\r\n--\(boundary)--\r\n".data(using: .utf8)!)
        
        request.httpBody = body
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            if let error = error {
                completion(.failure(error))
                return
            }
            
            guard let httpResponse = response as? HTTPURLResponse else {
                completion(.failure(NSError(domain: "Invalid response", code: -1)))
                return
            }
            
            if httpResponse.statusCode == 201,
               let data = data,
               let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let imageId = json["image_id"] as? String {
                completion(.success(imageId))
            } else if let data = data,
                      let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                      let detail = json["detail"] as? String {
                completion(.failure(NSError(domain: detail, code: httpResponse.statusCode)))
            } else {
                completion(.failure(NSError(domain: "Unknown error", code: httpResponse.statusCode)))
            }
        }.resume()
    }
    
    // MARK: - Analyze Image
    func analyzeImage(imageId: String, completion: @escaping (Result<AnalysisResult, Error>) -> Void) {
        guard let url = URL(string: "\(baseURL)/analyze") else {
            completion(.failure(NSError(domain: "Invalid URL", code: -1)))
            return
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        // Add API key if auth enabled
        if enableAuth {
            request.setValue(apiKey, forHTTPHeaderField: "X-API-Key")
        }
        
        let requestBody: [String: Any] = ["image_id": imageId]
        request.httpBody = try? JSONSerialization.data(withJSONObject: requestBody)
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            if let error = error {
                completion(.failure(error))
                return
            }
            
            guard let httpResponse = response as? HTTPURLResponse else {
                completion(.failure(NSError(domain: "Invalid response", code: -1)))
                return
            }
            
            if httpResponse.statusCode == 200,
               let data = data,
               let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let result = AnalysisResult(from: json) {
                completion(.success(result))
            } else if let data = data,
                      let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                      let detail = json["detail"] as? String {
                completion(.failure(NSError(domain: detail, code: httpResponse.statusCode)))
            } else {
                completion(.failure(NSError(domain: "Unknown error", code: httpResponse.statusCode)))
            }
        }.resume()
    }
}

// MARK: - Analysis Result Model
struct AnalysisResult {
    let imageId: String
    let skinType: String
    let issues: [String]
    let confidence: Double?
    
    init?(from json: [String: Any]) {
        guard let imageId = json["image_id"] as? String,
              let skinType = json["skin_type"] as? String,
              let issues = json["issues"] as? [String] else {
            return nil
        }
        
        self.imageId = imageId
        self.skinType = skinType
        self.issues = issues
        self.confidence = json["confidence"] as? Double
    }
}
```

#### Usage Example

```swift
let service = ImageUploadService()

// 1. Check health
service.checkHealth { result in
    switch result {
    case .success(let message):
        print("API is healthy: \(message)")
    case .failure(let error):
        print("Health check failed: \(error)")
    }
}

// 2. Upload image
if let image = UIImage(named: "test_image") {
    service.uploadImage(image: image) { result in
        switch result {
        case .success(let imageId):
            print("Uploaded! Image ID: \(imageId)")
            
            // 3. Analyze image
            service.analyzeImage(imageId: imageId) { result in
                switch result {
                case .success(let analysis):
                    print("Skin Type: \(analysis.skinType)")
                    print("Issues: \(analysis.issues.joined(separator: ", "))")
                    print("Confidence: \(analysis.confidence ?? 0)")
                case .failure(let error):
                    print("Analysis failed: \(error)")
                }
            }
        case .failure(let error):
            print("Upload failed: \(error)")
        }
    }
}
```

---

### Android (Kotlin)

#### Add Network Permission

Add to `AndroidManifest.xml`:
```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
```

#### API Service Class

```kotlin
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.File
import java.io.IOException

class ImageUploadService {
    private val baseURL = "http://YOUR_IP:8000/api/v1"
    private val apiKey = "your-api-key-here" // Optional if auth enabled
    private val enableAuth = false // Set to true if auth enabled
    private val client = OkHttpClient()
    
    // MARK: - Health Check
    fun checkHealth(callback: (Result<String>) -> Unit) {
        val request = Request.Builder()
            .url("$baseURL/health")
            .get()
            .build()
        
        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                callback(Result.failure(e))
            }
            
            override fun onResponse(call: Call, response: Response) {
                if (response.isSuccessful) {
                    val json = JSONObject(response.body?.string() ?: "")
                    val message = json.getString("message")
                    callback(Result.success(message))
                } else {
                    callback(Result.failure(IOException("Unexpected code: ${response.code}")))
                }
            }
        })
    }
    
    // MARK: - Upload Image
    fun uploadImage(imageFile: File, callback: (Result<String>) -> Unit) {
        // Validate file size (5MB max)
        if (imageFile.length() > 5 * 1024 * 1024) {
            callback(Result.failure(IOException("File too large. Maximum size is 5MB")))
            return
        }
        
        val requestBody = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart(
                "file",
                imageFile.name,
                imageFile.asRequestBody("image/jpeg".toMediaType())
            )
            .build()
        
        val requestBuilder = Request.Builder()
            .url("$baseURL/upload")
            .post(requestBody)
        
        // Add API key if auth enabled
        if (enableAuth) {
            requestBuilder.addHeader("X-API-Key", apiKey)
        }
        
        client.newCall(requestBuilder.build()).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                callback(Result.failure(e))
            }
            
            override fun onResponse(call: Call, response: Response) {
                if (response.code == 201) {
                    val json = JSONObject(response.body?.string() ?: "")
                    val imageId = json.getString("image_id")
                    callback(Result.success(imageId))
                } else {
                    val errorBody = response.body?.string() ?: ""
                    val errorMessage = try {
                        val json = JSONObject(errorBody)
                        json.getString("detail")
                    } catch (e: Exception) {
                        "Error: ${response.code}"
                    }
                    callback(Result.failure(IOException(errorMessage)))
                }
            }
        })
    }
    
    // MARK: - Analyze Image
    fun analyzeImage(imageId: String, callback: (Result<AnalysisResult>) -> Unit) {
        val jsonBody = JSONObject().apply {
            put("image_id", imageId)
        }
        
        val requestBody = jsonBody.toString()
            .toRequestBody("application/json".toMediaType())
        
        val requestBuilder = Request.Builder()
            .url("$baseURL/analyze")
            .post(requestBody)
            .addHeader("Content-Type", "application/json")
        
        // Add API key if auth enabled
        if (enableAuth) {
            requestBuilder.addHeader("X-API-Key", apiKey)
        }
        
        client.newCall(requestBuilder.build()).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                callback(Result.failure(e))
            }
            
            override fun onResponse(call: Call, response: Response) {
                if (response.isSuccessful) {
                    val json = JSONObject(response.body?.string() ?: "")
                    val result = AnalysisResult.fromJson(json)
                    callback(Result.success(result))
                } else {
                    val errorBody = response.body?.string() ?: ""
                    val errorMessage = try {
                        val json = JSONObject(errorBody)
                        json.getString("detail")
                    } catch (e: Exception) {
                        "Error: ${response.code}"
                    }
                    callback(Result.failure(IOException(errorMessage)))
                }
            }
        })
    }
}

// MARK: - Analysis Result Data Class
data class AnalysisResult(
    val imageId: String,
    val skinType: String,
    val issues: List<String>,
    val confidence: Double?
) {
    companion object {
        fun fromJson(json: JSONObject): AnalysisResult {
            val issuesList = mutableListOf<String>()
            val issuesArray = json.getJSONArray("issues")
            for (i in 0 until issuesArray.length()) {
                issuesList.add(issuesArray.getString(i))
            }
            
            return AnalysisResult(
                imageId = json.getString("image_id"),
                skinType = json.getString("skin_type"),
                issues = issuesList,
                confidence = if (json.has("confidence") && !json.isNull("confidence")) {
                    json.getDouble("confidence")
                } else {
                    null
                }
            )
        }
    }
}
```

#### Add OkHttp Dependency

Add to `build.gradle` (Module: app):
```gradle
dependencies {
    implementation 'com.squareup.okhttp3:okhttp:4.12.0'
}
```

#### Usage Example

```kotlin
val service = ImageUploadService()

// 1. Check health
service.checkHealth { result ->
    result.onSuccess { message ->
        Log.d("API", "Health check: $message")
    }.onFailure { error ->
        Log.e("API", "Health check failed: ${error.message}")
    }
}

// 2. Upload image
val imageFile = File("/path/to/image.jpg")
service.uploadImage(imageFile) { result ->
    result.onSuccess { imageId ->
        Log.d("API", "Uploaded! Image ID: $imageId")
        
        // 3. Analyze image
        service.analyzeImage(imageId) { analysisResult ->
            analysisResult.onSuccess { analysis ->
                Log.d("API", "Skin Type: ${analysis.skinType}")
                Log.d("API", "Issues: ${analysis.issues.joinToString()}")
                Log.d("API", "Confidence: ${analysis.confidence}")
            }.onFailure { error ->
                Log.e("API", "Analysis failed: ${error.message}")
            }
        }
    }.onFailure { error ->
        Log.e("API", "Upload failed: ${error.message}")
    }
}
```

---

### React Native

#### Install Dependencies

```bash
npm install axios
# or
yarn add axios
```

#### API Service

```javascript
import axios from 'axios';

const BASE_URL = 'http://YOUR_IP:8000/api/v1';
const API_KEY = 'your-api-key-here'; // Optional if auth enabled
const ENABLE_AUTH = false; // Set to true if auth enabled

const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
});

// Add API key to requests if auth enabled
if (ENABLE_AUTH) {
  apiClient.interceptors.request.use((config) => {
    config.headers['X-API-Key'] = API_KEY;
    return config;
  });
}

export const ImageUploadService = {
  // Health Check
  checkHealth: async () => {
    try {
      const response = await apiClient.get('/health');
      return { success: true, data: response.data };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || error.message,
      };
    }
  },

  // Upload Image
  uploadImage: async (imageUri) => {
    try {
      const formData = new FormData();
      formData.append('file', {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'image.jpg',
      });

      const response = await apiClient.post('/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      return { success: true, data: response.data };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || error.message,
        statusCode: error.response?.status,
      };
    }
  },

  // Analyze Image
  analyzeImage: async (imageId) => {
    try {
      const response = await apiClient.post('/analyze', {
        image_id: imageId,
      });

      return { success: true, data: response.data };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || error.message,
        statusCode: error.response?.status,
      };
    }
  },
};
```

#### Usage Example

```javascript
import { ImageUploadService } from './services/ImageUploadService';
import { launchImageLibrary } from 'react-native-image-picker';

// 1. Check health
const healthCheck = async () => {
  const result = await ImageUploadService.checkHealth();
  if (result.success) {
    console.log('API is healthy:', result.data.message);
  } else {
    console.error('Health check failed:', result.error);
  }
};

// 2. Upload and analyze image
const uploadAndAnalyze = async () => {
  // Pick image
  const result = await launchImageLibrary({
    mediaType: 'photo',
    quality: 0.8,
  });

  if (result.assets && result.assets[0]) {
    const imageUri = result.assets[0].uri;

    // Upload
    const uploadResult = await ImageUploadService.uploadImage(imageUri);
    if (uploadResult.success) {
      const imageId = uploadResult.data.image_id;
      console.log('Uploaded! Image ID:', imageId);

      // Analyze
      const analysisResult = await ImageUploadService.analyzeImage(imageId);
      if (analysisResult.success) {
        const analysis = analysisResult.data;
        console.log('Skin Type:', analysis.skin_type);
        console.log('Issues:', analysis.issues);
        console.log('Confidence:', analysis.confidence);
      } else {
        console.error('Analysis failed:', analysisResult.error);
      }
    } else {
      console.error('Upload failed:', uploadResult.error);
    }
  }
};
```

---

### Flutter (Dart)

#### Add Dependencies

Add to `pubspec.yaml`:
```yaml
dependencies:
  http: ^1.1.0
  image_picker: ^1.0.0
```

#### API Service

```dart
import 'dart:io';
import 'package:http/http.dart' as http;
import 'dart:convert';

class ImageUploadService {
  static const String baseURL = 'http://YOUR_IP:8000/api/v1';
  static const String apiKey = 'your-api-key-here'; // Optional if auth enabled
  static const bool enableAuth = false; // Set to true if auth enabled

  // Health Check
  static Future<Map<String, dynamic>> checkHealth() async {
    try {
      final response = await http.get(
        Uri.parse('$baseURL/health'),
      );

      if (response.statusCode == 200) {
        return {
          'success': true,
          'data': json.decode(response.body),
        };
      } else {
        return {
          'success': false,
          'error': 'Unexpected status: ${response.statusCode}',
        };
      }
    } catch (e) {
      return {
        'success': false,
        'error': e.toString(),
      };
    }
  }

  // Upload Image
  static Future<Map<String, dynamic>> uploadImage(File imageFile) async {
    try {
      // Validate file size (5MB max)
      final fileSize = await imageFile.length();
      if (fileSize > 5 * 1024 * 1024) {
        return {
          'success': false,
          'error': 'File too large. Maximum size is 5MB',
        };
      }

      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseURL/upload'),
      );

      // Add API key if auth enabled
      if (enableAuth) {
        request.headers['X-API-Key'] = apiKey;
      }

      request.files.add(
        await http.MultipartFile.fromPath('file', imageFile.path),
      );

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 201) {
        return {
          'success': true,
          'data': json.decode(response.body),
        };
      } else {
        final errorData = json.decode(response.body);
        return {
          'success': false,
          'error': errorData['detail'] ?? 'Upload failed',
          'statusCode': response.statusCode,
        };
      }
    } catch (e) {
      return {
        'success': false,
        'error': e.toString(),
      };
    }
  }

  // Analyze Image
  static Future<Map<String, dynamic>> analyzeImage(String imageId) async {
    try {
      final response = await http.post(
        Uri.parse('$baseURL/analyze'),
        headers: {
          'Content-Type': 'application/json',
          if (enableAuth) 'X-API-Key': apiKey,
        },
        body: json.encode({
          'image_id': imageId,
        }),
      );

      if (response.statusCode == 200) {
        return {
          'success': true,
          'data': json.decode(response.body),
        };
      } else {
        final errorData = json.decode(response.body);
        return {
          'success': false,
          'error': errorData['detail'] ?? 'Analysis failed',
          'statusCode': response.statusCode,
        };
      }
    } catch (e) {
      return {
        'success': false,
        'error': e.toString(),
      };
    }
  }
}

// Analysis Result Model
class AnalysisResult {
  final String imageId;
  final String skinType;
  final List<String> issues;
  final double? confidence;

  AnalysisResult({
    required this.imageId,
    required this.skinType,
    required this.issues,
    this.confidence,
  });

  factory AnalysisResult.fromJson(Map<String, dynamic> json) {
    return AnalysisResult(
      imageId: json['image_id'],
      skinType: json['skin_type'],
      issues: List<String>.from(json['issues']),
      confidence: json['confidence']?.toDouble(),
    );
  }
}
```

#### Usage Example

```dart
import 'package:image_picker/image_picker.dart';

// 1. Check health
final healthResult = await ImageUploadService.checkHealth();
if (healthResult['success']) {
  print('API is healthy: ${healthResult['data']['message']}');
} else {
  print('Health check failed: ${healthResult['error']}');
}

// 2. Upload and analyze image
final picker = ImagePicker();
final pickedFile = await picker.pickImage(source: ImageSource.gallery);

if (pickedFile != null) {
  final file = File(pickedFile.path);
  
  // Upload
  final uploadResult = await ImageUploadService.uploadImage(file);
  if (uploadResult['success']) {
    final imageId = uploadResult['data']['image_id'];
    print('Uploaded! Image ID: $imageId');
    
    // Analyze
    final analysisResult = await ImageUploadService.analyzeImage(imageId);
    if (analysisResult['success']) {
      final analysis = AnalysisResult.fromJson(analysisResult['data']);
      print('Skin Type: ${analysis.skinType}');
      print('Issues: ${analysis.issues.join(', ')}');
      print('Confidence: ${analysis.confidence}');
    } else {
      print('Analysis failed: ${analysisResult['error']}');
    }
  } else {
    print('Upload failed: ${uploadResult['error']}');
  }
}
```

---

## Complete Workflow Example

### Typical Mobile App Flow

1. **App Launch**: Check API health
2. **User Selects Image**: From gallery or camera
3. **Validate Image**: Check size and type (client-side)
4. **Upload Image**: Show loading indicator
5. **Receive Image ID**: Store for later use
6. **Analyze Image**: Call analyze endpoint
7. **Display Results**: Show skin type, issues, confidence
8. **Handle Errors**: Show user-friendly error messages

### Error Handling Flow

```
Upload Request
    ↓
[Network Error?] → Show "No internet connection"
    ↓
[File Too Large?] → Show "File must be less than 5MB"
    ↓
[Invalid Type?] → Show "Only JPEG and PNG supported"
    ↓
[Server Error?] → Show "Server error. Please try again."
    ↓
Success → Proceed to Analysis
```

---

## Testing Tips

1. **Use Postman/Insomnia** to test endpoints before mobile integration
2. **Test with real device IP** (not localhost)
3. **Test error scenarios** (large files, wrong types, network errors)
4. **Monitor server logs** for debugging
5. **Use HTTPS in production** (update base URL accordingly)

---

## Security Notes

1. **Never hardcode API keys** in mobile apps - use secure storage
2. **Use HTTPS in production** - HTTP is only for local development
3. **Validate files client-side** before upload to improve UX
4. **Handle sensitive data** (API keys) securely
5. **Implement certificate pinning** for production apps

---

## Support

For issues or questions:
- Check server logs: `docker-compose logs -f` or check console output
- Verify network connectivity: Ensure mobile device and server are on same network
- Test with curl/Postman first to isolate mobile app issues
- Check CORS configuration if seeing CORS errors

---

## Quick Reference

### Base URL
```
Local: http://YOUR_IP:8000/api/v1
Production: https://your-domain.com/api/v1
```

### Endpoints Summary

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| GET | `/health` | No | Health check |
| POST | `/upload` | Optional | Upload image |
| POST | `/analyze` | Optional | Analyze image |

### Common Headers

```
Content-Type: application/json (for analyze endpoint)
Content-Type: multipart/form-data (for upload endpoint)
X-API-Key: your-api-key (if auth enabled)
```

---

**Last Updated**: 2024

