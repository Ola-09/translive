import aiofiles
import os
from pathlib import Path
from fastapi import UploadFile, HTTPException
from app.config import UPLOAD_DIR, SUPPORTED_EXTENSIONS, MAX_FILE_SIZE

async def save_upload_file(file: UploadFile, job_id: str) -> Path:
    # Check extension
    ext = Path(file.filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # Save file
    file_path = UPLOAD_DIR / f"{job_id}{ext}"
    file_size = 0
    
    async with aiofiles.open(file_path, 'wb') as f:
        while chunk := await file.read(1024 * 1024):  # 1MB chunks
            file_size += len(chunk)
            if file_size > MAX_FILE_SIZE:
                # Cleanup before raising
                if file_path.exists():
                    os.unlink(file_path)
                raise HTTPException(status_code=413, detail="File too large")
            await f.write(chunk)

    print(f"✅ File saved: {file_path} ({file_size} bytes)")
    return file_path

def validate_file(file: UploadFile):
    ext = Path(file.filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type")

def cleanup_file(file_path: str):
    try:
        os.unlink(file_path)
    except OSError:
        pass