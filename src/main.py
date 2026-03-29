from fastapi import FastAPI
from src.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="NLP document analysis API with async processing",
    )

    @application.get("/health", tags=["Health"])
    async def health_check():
        return {"status": "healthy"}

    return application


app = create_app()
