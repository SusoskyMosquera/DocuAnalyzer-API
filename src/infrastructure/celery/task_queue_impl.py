from uuid import UUID
from src.domain.interfaces import TaskQueue
from src.infrastructure.celery.celery_app import celery_app


class CeleryTaskQueue(TaskQueue):
    def enqueue_analysis(self, document_id: UUID) -> str:
        # Avoid direct circular imports by importing task here if necessary, 
        # or sending by string name. We will use the string name of the Celery task.
        task = celery_app.send_task(
            "src.infrastructure.celery.tasks.process_document_task",
            args=[str(document_id)]
        )
        return task.id
