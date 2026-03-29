from uuid import UUID

from src.domain.entities import Document
from src.domain.exceptions import DocumentNotFoundException
from src.domain.interfaces import DocumentRepository


class GetDocumentUseCase:
    def __init__(self, document_repository: DocumentRepository) -> None:
        self._document_repository = document_repository

    async def execute(self, document_id: UUID) -> Document:
        document = await self._document_repository.find_by_id(document_id)
        if document is None:
            raise DocumentNotFoundException(document_id)
        return document
