import os
from abc import ABC, abstractmethod
import openai
import logging

logger = logging.getLogger(__name__)
class LLMClientBase(ABC):
    @abstractmethod
    def summarize(self, prompt: str, **kwargs) -> str:
        """Return summary text or structured JSON string."""
        raise NotImplementedError

class OpenAIClient(LLMClientBase):
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not set; OpenAI client may fail.")
        openai.api_key = self.api_key
        self.model = model or os.getenv('OPENAI_MODEL', 'gpt-4o-mini')

    def summarize(self, prompt: str, max_tokens: int = 500, temperature: float = 0.2) -> str:
        resp = openai.ChatCompletion.create(
            model=self.model,
            messages=[{"role": "system", "content": ""}, {"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return resp['choices'][0]['message']['content'].strip()
