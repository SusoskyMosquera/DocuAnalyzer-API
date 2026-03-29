from sqlalchemy import Column, String, DateTime, Float, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from src.infrastructure.database.session import Base
from src.domain.entities.document import DocumentStatus


class DocumentModel(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True)
    content = Column(Text, nullable=False)
    status = Column(SQLEnum(DocumentStatus), nullable=False, default=DocumentStatus.PENDING)
    created_at = Column(DateTime(timezone=True), nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False)

    analysis_result = relationship(
        "AnalysisResultModel",
        back_populates="document",
        uselist=False,
        cascade="all, delete-orphan",
    )


class AnalysisResultModel(Base):
    __tablename__ = "analysis_results"

    document_id = Column(
        UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True
    )
    classification = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    entities = Column(JSONB, nullable=False)
    language = Column(String(10), nullable=False)
    summary = Column(Text, nullable=False)

    document = relationship("DocumentModel", back_populates="analysis_result")
