from fastapi import APIRouter, Depends, status
from uuid import UUID

from src.interfaces.api.schemas import DocumentCreateRequest, DocumentResponse
from src.interfaces.api.dependencies.core import (
    get_submit_document_use_case,
    get_find_document_use_case,
)
from src.use_cases.submit_document import SubmitDocumentUseCase
from src.use_cases.get_document import GetDocumentUseCase

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit a document for async NLP analysis",
)
async def submit_document(
    request: DocumentCreateRequest,
    use_case: SubmitDocumentUseCase = Depends(get_submit_document_use_case),
):
    """
    Accepts raw text content and enqueues an asynchronous task to analyze it.
    Returns the created document with a 'pending' status.
    """
    document = await use_case.execute(content=request.content)
    return DocumentResponse.model_validate(document)


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    summary="Get document analysis result and status",
)
async def get_document(
    document_id: UUID,
    use_case: GetDocumentUseCase = Depends(get_find_document_use_case),
):
    """
    Retrieves a document by its ID. Look at the 'status' field to see if 
    the NLP processing has finished.
    """
    document = await use_case.execute(document_id=document_id)
    return DocumentResponse.model_validate(document)
