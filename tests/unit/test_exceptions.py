import pytest
from uuid import uuid4

from src.domain.exceptions import (
    DocumentNotFoundException,
    DocumentAlreadyProcessedException,
    AnalysisFailedException,
)


class TestDomainExceptions:
    def test_document_not_found_message(self):
        doc_id = uuid4()
        exc = DocumentNotFoundException(doc_id)

        assert str(doc_id) in str(exc)
        assert exc.document_id == doc_id

    def test_document_already_processed_message(self):
        doc_id = uuid4()
        exc = DocumentAlreadyProcessedException(doc_id)

        assert str(doc_id) in str(exc)
        assert exc.document_id == doc_id

    def test_analysis_failed_message(self):
        doc_id = uuid4()
        exc = AnalysisFailedException(doc_id, reason="timeout")

        assert str(doc_id) in str(exc)
        assert "timeout" in str(exc)
        assert exc.document_id == doc_id
        assert exc.reason == "timeout"
