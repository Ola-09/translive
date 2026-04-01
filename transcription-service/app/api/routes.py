from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import FileResponse
from typing import Optional
import uuid
from app.services.job import enqueue_transcription_job, enqueue_url_transcription_job, get_job_status
from app.utils.file_manager import save_upload_file, validate_file
from app.utils.security import is_valid_url, is_internal_ip
from app.config import OUTPUT_DIR
from pydantic import BaseModel

router = APIRouter()

class URLRequest(BaseModel):
    url: str

@router.post("/transcriptions")
async def create_transcription(file: UploadFile = File(...)):
    # Validate file
    validate_file(file)

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Save file
    file_path = await save_upload_file(file, job_id)

    # Enqueue job
    task = enqueue_transcription_job(job_id, str(file_path))

    return {"job_id": task.id, "status": "queued"}

@router.post("/transcriptions/url")
async def create_transcription_from_url(request: URLRequest):
    # Validate URL
    if not is_valid_url(request.url):
        raise HTTPException(status_code=400, detail="Invalid URL")

    # Check for internal IPs (SSRF protection)
    if is_internal_ip(request.url):
        raise HTTPException(status_code=400, detail="URL not allowed")

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Enqueue job
    task = enqueue_url_transcription_job(job_id, str(request.url))

    return {"job_id": task.id, "status": "queued"}

@router.get("/transcriptions/{job_id}")
async def get_transcription_status(job_id: str):
    status = get_job_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
    return status

@router.get("/transcriptions/{job_id}/download")
async def download_transcription(job_id: str, format: str = Query(..., pattern="^(txt|json)$")):
    status = get_job_status(job_id)
    if not status or status["status"] != "finished":
        raise HTTPException(status_code=404, detail="Transcription not ready")

    custom_job_id = status["result"]["job_id"]

    if format == "txt":
        file_path = OUTPUT_DIR / f"{custom_job_id}.txt"
        media_type = "text/plain"
    else:
        file_path = OUTPUT_DIR / f"{custom_job_id}.json"
        media_type = "application/json"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=f"transcription_{custom_job_id}.{format}"
    )