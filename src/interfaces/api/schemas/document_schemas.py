from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from src.domain.entities.document import DocumentStatus


class DocumentCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=100000, description="The raw text content to analyze.")


class AnalysisResultSchema(BaseModel):
    classification: str
    confidence: float
    entities: list[dict]
    language: str
    summary: str


class DocumentResponse(BaseModel):
    id: UUID
    status: DocumentStatus
    content: str
    analysis_result: AnalysisResultSchema | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
