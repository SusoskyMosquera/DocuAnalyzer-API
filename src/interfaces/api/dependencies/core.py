from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.session import get_async_session
from src.domain.interfaces import DocumentRepository, TaskQueue
from src.infrastructure.repositories.sqlalchemy_document_repository import SqlAlchemyDocumentRepository
from src.infrastructure.celery.task_queue_impl import CeleryTaskQueue
from src.use_cases.submit_document import SubmitDocumentUseCase
from src.use_cases.get_document import GetDocumentUseCase


def get_document_repository(
    session: AsyncSession = Depends(get_async_session),
) -> DocumentRepository:
    return SqlAlchemyDocumentRepository(session)


def get_task_queue() -> TaskQueue:
    return CeleryTaskQueue()


def get_submit_document_use_case(
    repository: DocumentRepository = Depends(get_document_repository),
    task_queue: TaskQueue = Depends(get_task_queue),
) -> SubmitDocumentUseCase:
    return SubmitDocumentUseCase(
        document_repository=repository,
        task_queue=task_queue,
    )


def get_find_document_use_case(
    repository: DocumentRepository = Depends(get_document_repository),
) -> GetDocumentUseCase:
    return GetDocumentUseCase(document_repository=repository)
