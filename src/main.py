from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from src.config import get_settings
from src.interfaces.api.routers import documents_router
from src.domain.exceptions import DomainException, DocumentNotFoundException, DocumentAlreadyProcessedException, AnalysisFailedException


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="NLP document analysis API with async processing",
    )

    # Attach Routers
    application.include_router(documents_router)

    # Exception Handlers
    @application.exception_handler(DocumentNotFoundException)
    async def not_found_exception_handler(request: Request, exc: DocumentNotFoundException):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @application.exception_handler(DocumentAlreadyProcessedException)
    async def already_processed_exception_handler(request: Request, exc: DocumentAlreadyProcessedException):
        return JSONResponse(
            status_code=409,  # Conflict
            content={"detail": str(exc)},
        )
        
    @application.exception_handler(AnalysisFailedException)
    async def analysis_failed_exception_handler(request: Request, exc: AnalysisFailedException):
        return JSONResponse(
            status_code=422,  # Unprocessable Entity
            content={"detail": str(exc)},
        )

    @application.exception_handler(DomainException)
    async def domain_exception_handler(request: Request, exc: DomainException):
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @application.get("/health", tags=["Health"])
    async def health_check():
        return {"status": "healthy"}

    return application


app = create_app()
