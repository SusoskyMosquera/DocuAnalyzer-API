import pytest
from uuid import uuid4
from datetime import datetime

from src.domain.entities import Document, DocumentStatus, AnalysisResult


class TestDocument:
    def test_create_document_defaults(self):
        doc = Document(content="Hello world")
        assert doc.content == "Hello world"
        assert doc.status == DocumentStatus.PENDING
        assert doc.analysis_result is None
        assert doc.id is not None

    def test_mark_as_processing(self):
        doc = Document(content="test")
        original_updated = doc.updated_at

        doc.mark_as_processing()

        assert doc.status == DocumentStatus.PROCESSING
        assert doc.updated_at >= original_updated

    def test_complete_analysis(self):
        doc = Document(content="test")
        result = AnalysisResult(
            classification="legal",
            confidence=0.95,
            entities=[{"type": "organization", "value": "Acme Corp"}],
            language="en",
            summary="A legal document about Acme Corp.",
        )

        doc.complete_analysis(result)

        assert doc.status == DocumentStatus.COMPLETED
        assert doc.analysis_result == result
        assert doc.analysis_result.classification == "legal"

    def test_fail_analysis(self):
        doc = Document(content="test")

        doc.fail_analysis()

        assert doc.status == DocumentStatus.FAILED
        assert doc.analysis_result is None


class TestAnalysisResult:
    def test_to_dict(self):
        result = AnalysisResult(
            classification="finance",
            confidence=0.88,
            entities=[{"type": "amount", "value": "$1000"}],
            language="en",
            summary="A financial report.",
        )
        data = result.to_dict()

        assert data["classification"] == "finance"
        assert data["confidence"] == 0.88
        assert len(data["entities"]) == 1
        assert data["language"] == "en"
        assert data["summary"] == "A financial report."

    def test_from_dict(self):
        data = {
            "classification": "tech",
            "confidence": 0.92,
            "entities": [],
            "language": "es",
            "summary": "Un documento técnico.",
        }
        result = AnalysisResult.from_dict(data)

        assert result.classification == "tech"
        assert result.confidence == 0.92
        assert result.entities == []
        assert result.language == "es"

    def test_roundtrip_dict(self):
        original = AnalysisResult(
            classification="medical",
            confidence=0.75,
            entities=[{"type": "drug", "value": "Aspirin"}],
            language="en",
            summary="Medical report.",
        )
        restored = AnalysisResult.from_dict(original.to_dict())

        assert restored.classification == original.classification
        assert restored.confidence == original.confidence
        assert restored.entities == original.entities
