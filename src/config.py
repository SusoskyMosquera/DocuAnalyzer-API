from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "DocuAnalyzer API"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://docuanalyzer:docuanalyzer_secret@localhost:5432/docuanalyzer_db"
    database_url_sync: str = "postgresql://docuanalyzer:docuanalyzer_secret@localhost:5432/docuanalyzer_db"

    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
