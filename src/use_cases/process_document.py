from uuid import UUID

from src.domain.entities import Document, DocumentStatus
from src.domain.exceptions import (
    DocumentNotFoundException,
    DocumentAlreadyProcessedException,
    AnalysisFailedException,
)
from src.domain.interfaces import DocumentRepository, AIService


class ProcessDocumentUseCase:
    def __init__(
        self,
        document_repository: DocumentRepository,
        ai_service: AIService,
    ) -> None:
        self._document_repository = document_repository
        self._ai_service = ai_service

    async def execute(self, document_id: UUID) -> Document:
        document = await self._document_repository.find_by_id(document_id)
        if document is None:
            raise DocumentNotFoundException(document_id)

        if document.status == DocumentStatus.COMPLETED:
            raise DocumentAlreadyProcessedException(document_id)

        document.mark_as_processing()
        await self._document_repository.update(document)

        try:
            analysis_result = await self._ai_service.analyze(document.content)
            document.complete_analysis(analysis_result)
        except Exception as exc:
            document.fail_analysis()
            await self._document_repository.update(document)
            raise AnalysisFailedException(document_id, str(exc)) from exc

        await self._document_repository.update(document)
        return document
