from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4


class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AnalysisResult:
    classification: str
    confidence: float
    entities: list[dict]
    language: str
    summary: str

    def to_dict(self) -> dict:
        return {
            "classification": self.classification,
            "confidence": self.confidence,
            "entities": self.entities,
            "language": self.language,
            "summary": self.summary,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AnalysisResult":
        return cls(
            classification=data["classification"],
            confidence=data["confidence"],
            entities=data["entities"],
            language=data["language"],
            summary=data["summary"],
        )


@dataclass
class Document:
    content: str
    id: UUID = field(default_factory=uuid4)
    status: DocumentStatus = DocumentStatus.PENDING
    analysis_result: AnalysisResult | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def mark_as_processing(self) -> None:
        self.status = DocumentStatus.PROCESSING
        self.updated_at = datetime.utcnow()

    def complete_analysis(self, result: AnalysisResult) -> None:
        self.analysis_result = result
        self.status = DocumentStatus.COMPLETED
        self.updated_at = datetime.utcnow()

    def fail_analysis(self) -> None:
        self.status = DocumentStatus.FAILED
        self.updated_at = datetime.utcnow()
