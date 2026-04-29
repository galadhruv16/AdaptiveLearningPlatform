"""Factory for creating the configured LLM provider."""

import logging

from app.core.config import settings
from app.providers.llm.base import LLMProvider

logger = logging.getLogger(__name__)

_cached_provider: LLMProvider | None = None


def get_llm_provider() -> LLMProvider:
    """Return the LLM provider instance configured via LLM_PROVIDER env var.

    The instance is cached after first creation so all callers share one
    client (and its connection pool).
    """
    global _cached_provider
    if _cached_provider is not None:
        return _cached_provider

    provider_name = settings.llm_provider.lower()

    if provider_name == "groq":
        from app.providers.llm.groq_provider import GroqProvider

        _cached_provider = GroqProvider()
        logger.info("LLM provider initialised: Groq (%s)", _cached_provider.get_model_name())
    elif provider_name == "ollama":
        from app.providers.llm.ollama_provider import OllamaProvider

        _cached_provider = OllamaProvider()
        logger.info("LLM provider initialised: Ollama (%s)", _cached_provider.get_model_name())
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider_name}. Use 'groq' or 'ollama'.")

    return _cached_provider
