import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from src.infrastructure.database.models import Base
from src.domain.entities import Document, DocumentStatus, AnalysisResult
from src.infrastructure.repositories.sqlalchemy_document_repository import SqlAlchemyDocumentRepository

# Use SQLite in-memory with aiosqlite for isolated integration testing
# Since your original dialect was postgres, SQLite works well enough for basic CRUD testing.
# Needs 'aiosqlite' installed for async sqlite. We will assume it's added or use an appropriate dialect.

@pytest.fixture
async def sqlite_engine():
    # SQLite async engine
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def sqlite_session(sqlite_engine):
    async_session = async_sessionmaker(
        sqlite_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session


@pytest.mark.asyncio
async def test_repository_save_and_find(sqlite_session):
    repo = SqlAlchemyDocumentRepository(sqlite_session)
    doc = Document(content="Integration Test Document")
    
    # Save
    saved_doc = await repo.save(doc)
    assert saved_doc.id is not None
    
    # Find
    found_doc = await repo.find_by_id(saved_doc.id)
    assert found_doc is not None
    assert found_doc.id == saved_doc.id
    assert found_doc.content == "Integration Test Document"
    assert found_doc.status == DocumentStatus.PENDING


@pytest.mark.asyncio
async def test_repository_update_with_analysis(sqlite_session):
    repo = SqlAlchemyDocumentRepository(sqlite_session)
    doc = Document(content="Update Test")
    await repo.save(doc)
    
    # Update state
    doc.mark_as_processing()
    await repo.update(doc)
    
    # Add AnalysisResult
    result = AnalysisResult(
        classification="test_class",
        confidence=0.99,
        entities=[],
        language="en",
        summary="summary"
    )
    doc.complete_analysis(result)
    await repo.update(doc)
    
    # Find and verify
    found_doc = await repo.find_by_id(doc.id)
    assert found_doc.status == DocumentStatus.COMPLETED
    assert found_doc.analysis_result is not None
    assert found_doc.analysis_result.classification == "test_class"
    assert found_doc.analysis_result.confidence == 0.99
    assert found_doc.analysis_result.summary == "summary"
