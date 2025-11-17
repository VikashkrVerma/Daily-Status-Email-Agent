from abc import ABC, abstractmethod

class LLMClientBase(ABC):
    @abstractmethod
    def summarize(self, prompt: str, **kwargs) -> str:
        """Return summary text or structured JSON string."""
        raise NotImplementedError
