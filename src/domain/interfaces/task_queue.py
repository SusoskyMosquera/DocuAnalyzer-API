from abc import ABC, abstractmethod
from uuid import UUID


class TaskQueue(ABC):
    @abstractmethod
    def enqueue_analysis(self, document_id: UUID) -> str:
        raise NotImplementedError
