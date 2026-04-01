import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from redis import Redis
from rq import Worker, Queue, get_current_job
from app.config import REDIS_HOST, REDIS_PORT, REDIS_DB, QUEUE_NAME, OUTPUT_DIR, UPLOAD_DIR, PROCESSING_TIMEOUT
from app.services.audio import extract_audio, extract_audio_to_temp
from app.services.transcription import transcribe_audio
from app.services.exporter import export_transcription
from app.utils.file_manager import cleanup_file
from app.utils.downloader import is_youtube_url, download_with_ytdlp
from app.utils.security import download_file
from app.utils.resource_monitor import ResourceMonitor
import asyncio
import tempfile
import signal
import traceback
import time

def update_progress(progress: int):
    """Update RQ job metadata with progress percentage and log heartbeat"""
    job = get_current_job()
    if job:
        job.meta['progress'] = progress
        job.save_meta()
        print(f"💓 Heartbeat: Task is alive. Progress: {progress}% (Time: {time.strftime('%H:%M:%S')})")

def transcription_task(job_id: str, file_path: str):
    """Transcribe uploaded file with resource monitoring"""
    try:
        print(f"🎬 Starting transcription task: {job_id}")
        print(f"📊 Memory usage: {ResourceMonitor.get_memory_usage_mb():.1f}MB")
        update_progress(5)
        
        # Extract audio
        update_progress(10)
        print("🔊 Extracting audio...")
        audio_path = extract_audio_to_temp(file_path)
        update_progress(30)
        
        ResourceMonitor.check_memory()

        # Transcribe
        print("🧠 Running transcription...")
        update_progress(50)
        result = asyncio.run(transcribe_audio(audio_path))
        update_progress(90)
        
        ResourceMonitor.check_memory()

        # Export
        print("📝 Exporting results...")
        asyncio.run(export_transcription(job_id, result, OUTPUT_DIR))
        update_progress(100)

        # Cleanup
        if file_path != audio_path:
            cleanup_file(file_path)
        cleanup_file(audio_path)
        
        print(f"✓ Task complete: {job_id}")
        return {"job_id": job_id, **result}
        
    except Exception as e:
        print(f"❌ Task failed: {job_id}")
        print(f"Error: {str(e)}\n{traceback.format_exc()}")
        if file_path:
            cleanup_file(file_path)
        raise e

def url_transcription_task(job_id: str, url: str):
    """Transcribe from URL with resource monitoring and timeout"""
    temp_file_path = None
    video_temp_path = None
    
    try:
        print(f"🎥 Starting URL transcription: {job_id}")
        print(f"📊 Memory usage: {ResourceMonitor.get_memory_usage_mb():.1f}MB")
        update_progress(5)
        
        # Download media
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False, dir=UPLOAD_DIR) as temp_file:
            temp_file_path = temp_file.name

        if is_youtube_url(url):
            print("📥 Downloading from YouTube...")
            update_progress(10)
            downloaded_path = download_with_ytdlp(url, temp_file_path)
            update_progress(40)
            
            ResourceMonitor.check_memory()
            
            print("🔊 Extracting audio...")
            extract_audio(downloaded_path, temp_file_path)
            update_progress(50)
            cleanup_file(downloaded_path)
        else:
            print("📥 Downloading file...")
            update_progress(10)
            with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False, dir=UPLOAD_DIR) as video_temp:
                video_temp_path = video_temp.name
            
            download_file(url, video_temp_path)
            update_progress(40)
            
            ResourceMonitor.check_memory()
            
            print("🔊 Extracting audio...")
            extract_audio(video_temp_path, temp_file_path)
            update_progress(50)
            cleanup_file(video_temp_path)

        # Transcribe
        print("🧠 Running transcription...")
        update_progress(60)
        result = asyncio.run(transcribe_audio(temp_file_path))
        update_progress(90)
        
        ResourceMonitor.check_memory()

        # Export
        print("📝 Exporting results...")
        asyncio.run(export_transcription(job_id, result, OUTPUT_DIR))
        update_progress(100)

        # Cleanup
        cleanup_file(temp_file_path)
        
        print(f"✓ Task complete: {job_id}")
        return {"job_id": job_id, **result}
        
    except Exception as e:
        print(f"❌ Task failed: {job_id}")
        print(f"Error: {str(e)}\n{traceback.format_exc()}")
        if temp_file_path:
            cleanup_file(temp_file_path)
        if video_temp_path:
            cleanup_file(video_temp_path)
        raise e

if __name__ == '__main__':
    print("🚀 Starting transcription worker with stability fixes...")
    # Fix 2: Better Redis connection
    redis_conn = Redis(
        host=REDIS_HOST, 
        port=REDIS_PORT, 
        db=REDIS_DB, 
        decode_responses=False, 
        health_check_interval=30
    )
    # Fix 3: Robust Worker config
    worker = Worker(
        [QUEUE_NAME], 
        connection=redis_conn,
        default_result_ttl=3600,
        job_monitoring_interval=30
    )
    worker.work()