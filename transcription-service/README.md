# Transcription Microservice

A production-ready transcription service using FastAPI, faster-whisper, Redis, and RQ.

## 🚀 Production Features

- **Smart Resource Management**: Memory monitoring, timeout protection, rate limiting
- **Graceful Error Handling**: Detailed logging, automatic cleanup, retry-safe design
- **Security Built-in**: SSRF protection, input validation, file size limits
- **Performance Optimized**: Streaming downloads, chunked processing, progress tracking

## Tech Stack

- Python 3.10+
- FastAPI
- Redis + RQ
- faster-whisper
- FFmpeg
- Uvicorn
- Docker

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Start Redis server (locally or via Docker)
4. Run the worker: `python -m app.workers.worker`
5. Run the API: `uvicorn app.main:app --reload`

## Running Locally

### Start Redis

Using Docker:
```bash
docker run -d -p 6379:6379 redis:alpine
```

### Run Worker

```bash
python -m app.workers.worker
```

### Run API Server

```bash
uvicorn app.main:app --reload
```

## ⚙️ Configuration

Environment variables for resource management:

```bash
# Model size (base, small, medium, large)
WHISPER_MODEL=base

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# File limits (bytes)
MAX_FILE_SIZE=524288000  # 500MB

# Timeouts (seconds)
DOWNLOAD_TIMEOUT=300     # 5 minutes
PROCESSING_TIMEOUT=1800  # 30 minutes

# Memory monitoring (MB)
MEMORY_WARNING_THRESHOLD=500
```

## 📊 Resource Management

The service includes intelligent resource management:

- **Memory Monitoring**: Tracks process memory and warns when threshold is exceeded
- **Timeout Protection**: Automatic timeout for downloads (5 min) and processing (30 min)
- **Rate Limiting**: Downloads limited to 500KB/s to prevent overload
- **Cleanup**: Automatic temp file cleanup after each job
- **Streaming**: Downloads use streaming to avoid loading entire file into memory

## API Usage

### Upload File for Transcription

```bash
curl -X POST "http://localhost:8000/v1/transcriptions" \
  -F "file=@video.mp4"
```

Response:
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "queued"
}
```

### Transcribe from URL

```bash
curl -X POST "http://localhost:8000/v1/transcriptions/url" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/video.mp4"}'
```

Response:
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "queued"
}
```

### Get Job Status

```bash
curl "http://localhost:8000/v1/transcriptions/123e4567-e89b-12d3-a456-426614174000"
```

Response:
```json
{
  "status": "finished",
  "result": {
    "text": "Full transcript text...",
    "segments": [
      {"start": 0.0, "end": 2.1, "text": "Hello world"}
    ]
  }
}
```

### Download Transcript

TXT:
```bash
curl "http://localhost:8000/v1/transcriptions/123e4567-e89b-12d3-a456-426614174000/download?format=txt"
```

JSON:
```bash
curl "http://localhost:8000/v1/transcriptions/123e4567-e89b-12d3-a456-426614174000/download?format=json"
```

## WebSocket Live Transcription

Connect to `ws://localhost:8000/v1/live`

Send audio chunks as bytes.

Receive text chunks in real-time.

Example (using websocat):

```bash
websocat ws://localhost:8000/v1/live
# Then send audio data
```

## Testing

Use the curl examples above to test the endpoints.

## Deployment

Build and run with Docker:

```bash
docker build -t transcription-service .
docker run -p 8000:8000 transcription-service
```

For production, ensure Redis is accessible and configure environment variables as needed.