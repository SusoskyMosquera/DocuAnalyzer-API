from abc import ABC, abstractmethod

from src.domain.entities import AnalysisResult


class AIService(ABC):
    @abstractmethod
    async def analyze(self, content: str) -> AnalysisResult:
        raise NotImplementedError
