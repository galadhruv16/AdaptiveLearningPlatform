"""Abstract base class for all LLM providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class LLMSettings:
    """Configuration passed to every LLM call."""

    temperature: float = 0.7
    max_tokens: int = 4096
    top_p: float = 0.9
    stop_sequences: list[str] = field(default_factory=list)


class LLMProvider(ABC):
    """Provider-agnostic interface for text generation."""

    @abstractmethod
    def generate_text(self, prompt: str, settings: LLMSettings | None = None) -> str:
        """Send a plain-text prompt and return the raw text response."""

    @abstractmethod
    def generate_structured(
        self,
        prompt: str,
        schema_description: str,
        settings: LLMSettings | None = None,
    ) -> dict | list:
        """Send a prompt expecting JSON output, parse and return it."""

    @abstractmethod
    def health_check(self) -> bool:
        """Return True when the provider is reachable and ready."""

    @abstractmethod
    def get_model_name(self) -> str:
        """Return the model identifier string."""
