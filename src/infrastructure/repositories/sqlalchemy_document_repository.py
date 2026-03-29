from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from src.domain.entities import Document, AnalysisResult
from src.domain.interfaces import DocumentRepository
from src.infrastructure.database.models import DocumentModel, AnalysisResultModel


class SqlAlchemyDocumentRepository(DocumentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _to_entity(self, model: DocumentModel) -> Document:
        doc = Document(
            id=model.id,
            content=model.content,
            status=model.status,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
        if model.analysis_result:
            doc.analysis_result = AnalysisResult(
                classification=model.analysis_result.classification,
                confidence=model.analysis_result.confidence,
                entities=model.analysis_result.entities,
                language=model.analysis_result.language,
                summary=model.analysis_result.summary,
            )
        return doc

    def _to_model(self, entity: Document) -> DocumentModel:
        model = DocumentModel(
            id=entity.id,
            content=entity.content,
            status=entity.status,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
        if entity.analysis_result:
            model.analysis_result = AnalysisResultModel(
                document_id=entity.id,
                classification=entity.analysis_result.classification,
                confidence=entity.analysis_result.confidence,
                entities=entity.analysis_result.entities,
                language=entity.analysis_result.language,
                summary=entity.analysis_result.summary,
            )
        return model

    async def save(self, document: Document) -> Document:
        model = self._to_model(document)
        self._session.add(model)
        await self._session.commit()
        return document

    async def find_by_id(self, document_id: UUID) -> Document | None:
        stmt = select(DocumentModel).options(selectinload(DocumentModel.analysis_result)).where(DocumentModel.id == document_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_entity(model)

    async def update(self, document: Document) -> Document:
        model = await self._session.get(DocumentModel, document.id)
        if not model:
            return document

        model.status = document.status
        model.updated_at = document.updated_at
        
        if document.analysis_result:
            # Add or update relation
            if not model.analysis_result:
                model.analysis_result = AnalysisResultModel(document_id=document.id)
            
            model.analysis_result.classification = document.analysis_result.classification
            model.analysis_result.confidence = document.analysis_result.confidence
            model.analysis_result.entities = document.analysis_result.entities
            model.analysis_result.language = document.analysis_result.language
            model.analysis_result.summary = document.analysis_result.summary

        await self._session.commit()
        return document
