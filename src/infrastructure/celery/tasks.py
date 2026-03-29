import asyncio
from uuid import UUID

from src.infrastructure.celery.celery_app import celery_app
from src.infrastructure.database.session import AsyncSessionLocal
from src.infrastructure.repositories.sqlalchemy_document_repository import SqlAlchemyDocumentRepository
from src.infrastructure.services.mock_ai_service import MockAIService
from src.use_cases.process_document import ProcessDocumentUseCase
from src.domain.exceptions import DomainException


async def _run_process_document(document_id: UUID) -> None:
    async with AsyncSessionLocal() as session:
        document_repository = SqlAlchemyDocumentRepository(session)
        ai_service = MockAIService()
        
        use_case = ProcessDocumentUseCase(
            document_repository=document_repository,
            ai_service=ai_service,
        )
        
        try:
            await use_case.execute(document_id)
        except DomainException as e:
            # We catch domain exceptions here, maybe log them in a real app
            print(f"Domain error processing {document_id}: {e}")
        except Exception as e:
            print(f"Unexpected error processing {document_id}: {e}")
            raise


@celery_app.task(name="src.infrastructure.celery.tasks.process_document_task")
def process_document_task(document_id_str: str) -> None:
    """
    Celery task that acts as an entry point for the worker.
    Since Celery is synchronous and our core is async, we use asyncio.run.
    """
    document_id = UUID(document_id_str)
    asyncio.run(_run_process_document(document_id))
