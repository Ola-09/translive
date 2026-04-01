# Resource Management Improvements

## Overview
Enhanced the transcription service with robust resource management to handle large files, prevent memory exhaustion, and provide better error handling.

## Key Improvements

### 1. **Memory Monitoring**
- Added `ResourceMonitor` utility class to track RAM usage
- Warns when memory usage exceeds 500MB threshold
- Provides available system memory reporting
- File: `app/utils/resource_monitor.py`

### 2. **Timeout Protection**
- Download timeout: 5 minutes (prevents hanging on slow/unreliable connections)
- Processing timeout: 30 minutes (prevents indefinite processing)
- Socket-level timeouts on network requests
- Graceful timeout exception handling with cleanup
- Files: `app/config.py`, `app/workers/worker.py`

### 3. **Rate Limiting**
- Downloads limited to 500KB/s to prevent system overload
- Streaming downloads instead of buffering entire files
- Chunked processing to reduce memory peaks
- File: `app/utils/downloader.py`

### 4. **Better Error Handling**
- Detailed error logging with stack traces
- Distinguishes between different failure types
- Proper signal handling for process interruption
- Automatic resource cleanup on errors
- File: `app/workers/worker.py`

### 5. **Increased File Limits**
- Max file size increased from 100MB to 500MB
- Better size validation with human-readable error messages
- Streaming validation during downloads
- Files: `app/config.py`, `app/utils/security.py`

### 6. **Progress Tracking**
- Detailed logging at each processing stage
- Emojis for visual feedback (🎬, 📥, 🔊, 🧠, 📝, ✓, ❌)
- Memory usage reported at key points
- File: `app/workers/worker.py`

### 7. **Dependency Addition**
- Added `psutil` for system resource monitoring
- Updated `requirements.txt`

## Configuration

Edit `app/config.py` to adjust limits:

```python
MAX_FILE_SIZE = 500 * 1024 * 1024      # 500MB
DOWNLOAD_TIMEOUT = 300                  # 5 minutes
PROCESSING_TIMEOUT = 1800               # 30 minutes
MEMORY_WARNING_THRESHOLD = 500           # 500MB
```

## Testing

Start services with improved observability:

```bash
# Terminal 1: Start Redis
docker run -d -p 6379:6379 redis:alpine

# Terminal 2: Start Celery Worker
celery -A app.core.celery worker --loglevel=info --pool=solo

# Terminal 3: Start API
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 4: Submit job and monitor
curl -X POST "http://localhost:8000/v1/transcriptions/url" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://youtu.be/..."}'
```

Worker output example:
```
[tasks]
  . app.tasks.transcribe.transcribe_task
  . app.tasks.transcribe.url_transcribe_task

[2026-04-01 18:41:19,153: INFO/MainProcess] celery@bros ready.
[2026-04-01 18:41:20,000: INFO/MainProcess] Received task: app.tasks.transcribe.url_transcribe_task[job-id]
🎥 [Celery] Starting URL transcription for job: job-id
📥 [Celery] Downloading from YouTube...
✓ Download complete
🔊 [Celery] Extracting audio...
🧠 [Celery] Running transcription...
📝 [Celery] Exporting results...
✅ [Celery] URL task completed successfully: job-id
```

## Benefits

✅ **Stability**: Prevents OOM crashes with monitoring and limits
✅ **Reliability**: Celery provides robust task management and retries
✅ **Visibility**: Detailed logging for debugging
✅ **Safety**: Automatic cleanup prevents disk exhaustion
✅ **Performance**: Distributed architecture allows scaling workers
✅ **Coverage**: Reduced VAD aggression (FIX 1) ensures higher quality transcripts

## Distributed Architecture

The transition from RQ to **Celery + Redis** allows for:
- Better task monitoring and state management
- Reliable job results storage
- Easier horizontal scaling by adding more worker nodes
- Improved handling of heavy CPU-bound transcription tasks without blocking the API server