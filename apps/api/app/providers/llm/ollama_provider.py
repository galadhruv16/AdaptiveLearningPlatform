"""Ollama local LLM provider implementation."""

import json
import logging
import re

import httpx

from app.core.config import settings
from app.providers.llm.base import LLMProvider, LLMSettings

logger = logging.getLogger(__name__)

_DEFAULT_SETTINGS = LLMSettings(temperature=0.7, max_tokens=4096)
_TIMEOUT = 120.0  # local models can be slow


class OllamaProvider(LLMProvider):
    """LLM provider backed by a local Ollama instance."""

    def __init__(self) -> None:
        self._base_url = settings.ollama_base_url.rstrip("/")
        self._model = settings.ollama_model

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def generate_text(self, prompt: str, settings: LLMSettings | None = None) -> str:
        s = settings or _DEFAULT_SETTINGS
        body = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": s.temperature,
                "num_predict": s.max_tokens,
                "top_p": s.top_p,
            },
        }
        try:
            resp = httpx.post(
                f"{self._base_url}/api/generate",
                json=body,
                timeout=_TIMEOUT,
            )
            resp.raise_for_status()
            return resp.json().get("response", "")
        except httpx.HTTPError as exc:
            logger.error("Ollama HTTP error: %s", exc)
            raise RuntimeError(f"LLM provider error: {exc}") from exc

    def generate_structured(
        self,
        prompt: str,
        schema_description: str,
        settings: LLMSettings | None = None,
    ) -> dict | list:
        s = settings or LLMSettings(temperature=0.4, max_tokens=4096)
        full_prompt = (
            f"You are a precise JSON generator. Respond with ONLY valid JSON.\n"
            f"Schema: {schema_description}\n\n{prompt}"
        )
        body = {
            "model": self._model,
            "prompt": full_prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": s.temperature,
                "num_predict": s.max_tokens,
                "top_p": s.top_p,
            },
        }
        try:
            resp = httpx.post(
                f"{self._base_url}/api/generate",
                json=body,
                timeout=_TIMEOUT,
            )
            resp.raise_for_status()
            raw = resp.json().get("response", "{}")
        except httpx.HTTPError as exc:
            logger.error("Ollama HTTP error: %s", exc)
            raise RuntimeError(f"LLM provider error: {exc}") from exc

        return self._parse_json(raw)

    def health_check(self) -> bool:
        try:
            resp = httpx.get(f"{self._base_url}/api/tags", timeout=5.0)
            return resp.status_code == 200
        except Exception:
            return False

    def get_model_name(self) -> str:
        return self._model

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(raw: str) -> dict | list:
        cleaned = raw.strip()
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
        if fence_match:
            cleaned = fence_match.group(1).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.error("Failed to parse Ollama JSON output: %s", cleaned[:500])
            raise ValueError("LLM returned invalid JSON")
