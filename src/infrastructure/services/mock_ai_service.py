import asyncio
from src.domain.entities import AnalysisResult
from src.domain.interfaces import AIService


class MockAIService(AIService):
    """
    Fake AI Service simulating processing delay and returning structured dummy data.
    """
    async def analyze(self, content: str) -> AnalysisResult:
        await asyncio.sleep(2)  # Simulate API latency

        content_length = len(content)
        classification = "short_text" if content_length < 50 else "long_document"
        
        entities = []
        if "urgent" in content.lower():
            entities.append({"type": "priority", "value": "high"})
        if "John" in content:
            entities.append({"type": "person", "value": "John"})

        return AnalysisResult(
            classification=classification,
            confidence=0.89,
            entities=entities,
            language="en",
            summary=f"Mock summary of content with length {content_length}.",
        )
