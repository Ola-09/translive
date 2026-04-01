import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Uploads directory
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Outputs directory
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# Transcription configuration
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "distil-medium.en")

# Redis configuration
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

# Celery configuration
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", f"redis://{REDIS_HOST}:{REDIS_PORT}/1")

# Queue name
QUEUE_NAME = "transcription_queue"

# Supported file types
SUPPORTED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".wav", ".mp3", ".flac", ".aac", ".m4a", ".webm"}

# Max file size (500MB for videos, more tolerant)
MAX_FILE_SIZE = 500 * 1024 * 1024

# Download timeout (5 minutes)
DOWNLOAD_TIMEOUT = 300

# Processing timeout (30 minutes)
PROCESSING_TIMEOUT = 1800

# Memory warning threshold (MB)
MEMORY_WARNING_THRESHOLD = 500

# Chunk size for audio processing (MB)
CHUNK_SIZE_MB = 10