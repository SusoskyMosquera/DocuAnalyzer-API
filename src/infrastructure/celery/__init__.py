from src.infrastructure.celery.celery_app import celery_app
from src.infrastructure.celery.task_queue_impl import CeleryTaskQueue

# Expose tasks so Celery autodiscovers them
import src.infrastructure.celery.tasks

__all__ = ["celery_app", "CeleryTaskQueue"]
