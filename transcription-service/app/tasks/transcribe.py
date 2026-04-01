import os
import asyncio
import traceback
from app.core.celery import celery_app
from app.services.audio import extract_audio_to_temp
from app.services.transcription import transcribe_audio
from app.services.exporter import export_transcription
from app.utils.file_manager import cleanup_file
from app.utils.downloader import is_youtube_url, download_with_ytdlp
from app.utils.security import download_file
from app.config import OUTPUT_DIR, UPLOAD_DIR
import tempfile

@celery_app.task(bind=True, name="app.tasks.transcribe.url_transcribe_task")
def url_transcribe_task(self, job_id: str, url: str):
    """
    Celery task for URL-based transcription.
    """
    temp_file_path = None
    video_temp_path = None
    try:
        print(f"🎥 [Celery] Starting URL transcription for job: {job_id}")
        self.update_state(state="PROCESSING", meta={"stage": "downloading", "progress": 10})

        # Create a temporary file for the extracted audio
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False, dir=UPLOAD_DIR) as temp_file:
            temp_file_path = temp_file.name

        if is_youtube_url(url):
            print(f"📥 [Celery] Downloading from YouTube: {url}")
            downloaded_path = download_with_ytdlp(url, temp_file_path)
            self.update_state(state="PROCESSING", meta={"stage": "audio extraction", "progress": 40})
            from app.services.audio import extract_audio
            extract_audio(downloaded_path, temp_file_path)
            cleanup_file(downloaded_path)
        else:
            print(f"📥 [Celery] Downloading file from URL: {url}")
            with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False, dir=UPLOAD_DIR) as video_temp:
                video_temp_path = video_temp.name
            download_file(url, video_temp_path)
            self.update_state(state="PROCESSING", meta={"stage": "audio extraction", "progress": 40})
            from app.services.audio import extract_audio
            extract_audio(video_temp_path, temp_file_path)
            cleanup_file(video_temp_path)

        # Transcribe
        self.update_state(state="PROCESSING", meta={"stage": "transcription", "progress": 60})
        print(f"🧠 [Celery] Running transcription for {temp_file_path}...")
        result = asyncio.run(transcribe_audio(temp_file_path))

        # Export
        self.update_state(state="PROCESSING", meta={"stage": "exporting", "progress": 90})
        asyncio.run(export_transcription(job_id, result, OUTPUT_DIR))

        # Cleanup
        cleanup_file(temp_file_path)

        print(f"✅ [Celery] URL task completed successfully: {job_id}")
        return {
            "job_id": job_id,
            "text": result["text"],
            "segments": result["segments"],
            "status": "completed"
        }

    except Exception as e:
        print(f"❌ [Celery] URL task failed: {job_id}")
        if temp_file_path: cleanup_file(temp_file_path)
        if video_temp_path: cleanup_file(video_temp_path)
        raise Exception(f"URL transcription failed: {str(e)}")
@celery_app.task(bind=True, name="app.tasks.transcribe.transcribe_task")
def transcribe_task(self, job_id: str, file_path: str):
    """
    Celery task for audio/video transcription.
    """
    audio_path = None
    try:
        print(f"🎬 [Celery] Starting task for job: {job_id}")
        
        # Update state: Audio extraction
        self.update_state(state="PROCESSING", meta={"stage": "audio extraction", "progress": 10})
        
        print(f"🔊 [Celery] Extracting audio from {file_path}...")
        audio_path = extract_audio_to_temp(file_path)
        
        # Update state: Transcription
        self.update_state(state="PROCESSING", meta={"stage": "transcription", "progress": 40})
        
        print(f"🧠 [Celery] Running transcription for {audio_path}...")
        # Since transcribe_audio is async, we run it in the event loop
        result = asyncio.run(transcribe_audio(audio_path))
        
        # Update state: Exporting
        self.update_state(state="PROCESSING", meta={"stage": "exporting", "progress": 90})
        
        print(f"📝 [Celery] Exporting results for job {job_id}...")
        asyncio.run(export_transcription(job_id, result, OUTPUT_DIR))
        
        # Final cleanup
        if audio_path and audio_path != file_path:
            cleanup_file(audio_path)
        cleanup_file(file_path)
        
        print(f"✅ [Celery] Task completed successfully: {job_id}")
        return {
            "job_id": job_id,
            "text": result["text"],
            "segments": result["segments"],
            "status": "completed"
        }

    except Exception as e:
        print(f"❌ [Celery] Task failed: {job_id}")
        print(f"Error: {str(e)}\n{traceback.format_exc()}")
        
        # Cleanup on failure
        if audio_path and audio_path != file_path:
            cleanup_file(audio_path)
        if file_path:
            cleanup_file(file_path)
            
        raise Exception(f"Transcription failed: {str(e)}")
