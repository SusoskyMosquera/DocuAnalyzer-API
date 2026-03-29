from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities import Document


class DocumentRepository(ABC):
    @abstractmethod
    async def save(self, document: Document) -> Document:
        raise NotImplementedError

    @abstractmethod
    async def find_by_id(self, document_id: UUID) -> Document | None:
        raise NotImplementedError

    @abstractmethod
    async def update(self, document: Document) -> Document:
        raise NotImplementedError
