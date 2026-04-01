from app.core.celery import celery_app

if __name__ == "__main__":
    # This allows running the worker directly from Python
    celery_app.worker_main(["worker", "--loglevel=info", "--pool=solo"])
