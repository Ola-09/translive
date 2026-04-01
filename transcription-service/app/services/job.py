from celery.result import AsyncResult
from app.core.celery import celery_app
from app.tasks.transcribe import transcribe_task, url_transcribe_task

def enqueue_transcription_job(job_id: str, file_path: str):
    """Enqueue a file transcription task using Celery"""
    task = transcribe_task.delay(job_id, file_path)
    return task

def enqueue_url_transcription_job(job_id: str, url: str):
    """Enqueue a URL transcription task using Celery"""
    task = url_transcribe_task.delay(job_id, url)
    return task

def get_job_status(task_id: str):
    """Get the status of a Celery task"""
    res = AsyncResult(task_id, app=celery_app)
    
    if res.state == "PENDING":
        return {"status": "queued", "task_id": task_id}
    elif res.state == "STARTED":
        return {"status": "started", "progress": 5, "task_id": task_id}
    elif res.state == "PROCESSING":
        # Custom state we set in the task
        return {
            "status": "started", 
            "stage": res.info.get("stage"), 
            "progress": res.info.get("progress"),
            "task_id": task_id
        }
    elif res.state == "SUCCESS":
        return {"status": "finished", "result": res.result, "task_id": task_id}
    elif res.state == "FAILURE":
        return {"status": "failed", "error": str(res.info), "task_id": task_id}
    else:
        return {"status": res.state.lower(), "task_id": task_id}
