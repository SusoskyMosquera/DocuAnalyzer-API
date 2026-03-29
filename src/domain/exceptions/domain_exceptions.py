from uuid import UUID


class DomainException(Exception):
    pass


class DocumentNotFoundException(DomainException):
    def __init__(self, document_id: UUID) -> None:
        self.document_id = document_id
        super().__init__(f"Document with id '{document_id}' not found")


class DocumentAlreadyProcessedException(DomainException):
    def __init__(self, document_id: UUID) -> None:
        self.document_id = document_id
        super().__init__(f"Document with id '{document_id}' has already been processed")


class AnalysisFailedException(DomainException):
    def __init__(self, document_id: UUID, reason: str = "") -> None:
        self.document_id = document_id
        self.reason = reason
        super().__init__(f"Analysis failed for document '{document_id}': {reason}")
