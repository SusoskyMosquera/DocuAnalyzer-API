from uuid import UUID

from src.domain.entities import Document
from src.domain.interfaces import DocumentRepository, TaskQueue


class SubmitDocumentUseCase:
    def __init__(
        self,
        document_repository: DocumentRepository,
        task_queue: TaskQueue,
    ) -> None:
        self._document_repository = document_repository
        self._task_queue = task_queue

    async def execute(self, content: str) -> Document:
        document = Document(content=content)
        saved_document = await self._document_repository.save(document)
        self._task_queue.enqueue_analysis(saved_document.id)
        return saved_document
