# Transcription Microservice

A production-ready transcription service using FastAPI, faster-whisper, Redis, and RQ.

## 🚀 Production Features

- **Distributed Task Queue**: Powered by **Celery + Redis** for robust background processing
- **Smart Resource Management**: Memory monitoring, timeout protection, rate limiting
- **Optimized VAD (Voice Activity Detection)**: Reduced aggression for better coverage (250ms silence, 200ms padding)
- **Security Built-in**: SSRF protection, input validation, file size limits
- **Performance Optimized**: Streaming downloads, chunked processing, progress tracking

## Tech Stack

- Python 3.10+
- FastAPI
- **Celery + Redis**
- faster-whisper
- FFmpeg
- Uvicorn
- Docker

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Ensure Redis is installed and running:
   ```bash
   # Using Docker:
   docker run -d -p 6379:6379 redis:alpine
   ```

## Running Locally

To run the full architecture, start both the worker and the API server:

### 1. Start Celery Worker
```bash
source venv/bin/activate
celery -A app.core.celery worker --loglevel=info --pool=solo
```

### 2. Start API Server
```bash
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## ⚙️ Configuration

### Optimized Transcription Settings
The service now uses optimized VAD parameters to ensure better speech coverage and fewer missed segments:
- `min_silence_duration_ms`: 250 (Reduced from 500)
- `speech_pad_ms`: 200 (Reduced from 400)

### Environment Variables
Edit `app/config.py` or set env vars for resource management:
- `WHISPER_MODEL`: Model size (base, small, medium, large)
- `REDIS_HOST`: Redis host (defaults to localhost)
- `MAX_FILE_SIZE`: Max file size in bytes (defaults to 500MB)
- `PROCESSING_TIMEOUT`: Audio processing timeout (defaults to 30 min)

## API Usage

### Upload File for Transcription
```bash
curl -X POST "http://localhost:8000/v1/transcriptions" \
  -F "file=@audio.wav"
```

### Transcribe from URL
```bash
curl -X POST "http://localhost:8000/v1/transcriptions/url" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/audio.mp3"}'
```

### Get Job Status
```bash
curl "http://localhost:8000/v1/transcriptions/<job_id>"
```

## Testing

1. Ensure Redis is running
2. Start the Celery worker
3. Start the API server
4. Use the `curl` examples above to verify functionality.

## Recent Fixes
- **FIX 1**: Reduced VAD aggression to prevent missing words at the start/end of segments.
- **Bugfix**: Resolved `AttributeError: 'function' object has no attribute 'delay'` in task invocation by correctly registering tasks with the Celery app instance.

## Deployment

Build and run with Docker:
```bash
docker build -t transcription-service .
docker run -p 8000:8000 transcription-service
```

For production, ensure Redis is accessible and configure environment variables as needed.