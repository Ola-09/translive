from redis import Redis
from rq import Queue
from rq.registry import FailedJobRegistry
import os
import sys

# Add project root to path to use app.config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.config import REDIS_HOST, REDIS_PORT, REDIS_DB, QUEUE_NAME

def clear_failed_jobs():
    print(f"🧹 Connecting to Redis at {REDIS_HOST}:{REDIS_PORT}...")
    redis_conn = Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)
    queue = Queue(QUEUE_NAME, connection=redis_conn)
    
    registry = FailedJobRegistry(queue=queue)
    count = registry.count
    print(f"Found {count} failed jobs.")
    
    if count > 0:
        for job_id in registry.get_job_ids():
            registry.remove(job_id, delete_job=True)
        print("✅ Failed job registry cleared.")
    else:
        print("No failed jobs to clear.")

if __name__ == "__main__":
    clear_failed_jobs()
