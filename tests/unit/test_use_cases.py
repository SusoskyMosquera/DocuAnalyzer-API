import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from src.domain.entities import Document, DocumentStatus, AnalysisResult
from src.domain.exceptions import (
    DocumentNotFoundException,
    DocumentAlreadyProcessedException,
    AnalysisFailedException,
)
from src.use_cases import (
    SubmitDocumentUseCase,
    GetDocumentUseCase,
    ProcessDocumentUseCase,
)


@pytest.fixture
def mock_document_repository():
    repo = AsyncMock()
    return repo


@pytest.fixture
def mock_ai_service():
    service = AsyncMock()
    return service


@pytest.fixture
def mock_task_queue():
    queue = MagicMock()
    queue.enqueue_analysis.return_value = "task-id-123"
    return queue


@pytest.fixture
def sample_analysis_result() -> AnalysisResult:
    return AnalysisResult(
        classification="legal",
        confidence=0.95,
        entities=[{"type": "organization", "value": "Acme Corp"}],
        language="en",
        summary="A legal document.",
    )


# ── SubmitDocumentUseCase ──────────────────────────────────────────────


class TestSubmitDocumentUseCase:
    @pytest.mark.asyncio
    async def test_creates_and_enqueues_document(
        self, mock_document_repository, mock_task_queue
    ):
        mock_document_repository.save.return_value = Document(content="test content")
        use_case = SubmitDocumentUseCase(mock_document_repository, mock_task_queue)

        result = await use_case.execute("test content")

        mock_document_repository.save.assert_called_once()
        mock_task_queue.enqueue_analysis.assert_called_once_with(result.id)
        assert result.content == "test content"
        assert result.status == DocumentStatus.PENDING

    @pytest.mark.asyncio
    async def test_returns_saved_document(
        self, mock_document_repository, mock_task_queue
    ):
        expected = Document(content="my doc")
        mock_document_repository.save.return_value = expected
        use_case = SubmitDocumentUseCase(mock_document_repository, mock_task_queue)

        result = await use_case.execute("my doc")

        assert result.id == expected.id
        assert result.content == expected.content


# ── GetDocumentUseCase ─────────────────────────────────────────────────


class TestGetDocumentUseCase:
    @pytest.mark.asyncio
    async def test_returns_document_when_found(self, mock_document_repository):
        doc = Document(content="existing")
        mock_document_repository.find_by_id.return_value = doc
        use_case = GetDocumentUseCase(mock_document_repository)

        result = await use_case.execute(doc.id)

        assert result.id == doc.id
        mock_document_repository.find_by_id.assert_called_once_with(doc.id)

    @pytest.mark.asyncio
    async def test_raises_not_found_when_missing(self, mock_document_repository):
        mock_document_repository.find_by_id.return_value = None
        use_case = GetDocumentUseCase(mock_document_repository)

        with pytest.raises(DocumentNotFoundException):
            await use_case.execute(uuid4())


# ── ProcessDocumentUseCase ─────────────────────────────────────────────


class TestProcessDocumentUseCase:
    @pytest.mark.asyncio
    async def test_processes_document_successfully(
        self,
        mock_document_repository,
        mock_ai_service,
        sample_analysis_result,
    ):
        doc = Document(content="process me")
        mock_document_repository.find_by_id.return_value = doc
        mock_ai_service.analyze.return_value = sample_analysis_result
        mock_document_repository.update.return_value = doc

        use_case = ProcessDocumentUseCase(mock_document_repository, mock_ai_service)
        result = await use_case.execute(doc.id)

        assert result.status == DocumentStatus.COMPLETED
        assert result.analysis_result == sample_analysis_result
        assert mock_document_repository.update.call_count == 2  # processing + completed
        mock_ai_service.analyze.assert_called_once_with(doc.content)

    @pytest.mark.asyncio
    async def test_raises_not_found(self, mock_document_repository, mock_ai_service):
        mock_document_repository.find_by_id.return_value = None

        use_case = ProcessDocumentUseCase(mock_document_repository, mock_ai_service)

        with pytest.raises(DocumentNotFoundException):
            await use_case.execute(uuid4())

    @pytest.mark.asyncio
    async def test_raises_already_processed(
        self, mock_document_repository, mock_ai_service, sample_analysis_result
    ):
        doc = Document(content="done")
        doc.complete_analysis(sample_analysis_result)
        mock_document_repository.find_by_id.return_value = doc

        use_case = ProcessDocumentUseCase(mock_document_repository, mock_ai_service)

        with pytest.raises(DocumentAlreadyProcessedException):
            await use_case.execute(doc.id)

    @pytest.mark.asyncio
    async def test_marks_failed_on_ai_error(
        self, mock_document_repository, mock_ai_service
    ):
        doc = Document(content="will fail")
        mock_document_repository.find_by_id.return_value = doc
        mock_ai_service.analyze.side_effect = RuntimeError("AI exploded")
        mock_document_repository.update.return_value = doc

        use_case = ProcessDocumentUseCase(mock_document_repository, mock_ai_service)

        with pytest.raises(AnalysisFailedException) as exc_info:
            await use_case.execute(doc.id)

        assert doc.status == DocumentStatus.FAILED
        assert "AI exploded" in str(exc_info.value)
        # update called twice: once for PROCESSING, once for FAILED
        assert mock_document_repository.update.call_count == 2
