"""Groq cloud LLM provider implementation."""

import json
import logging
import re

from groq import Groq, APIError, RateLimitError

from app.core.config import settings
from app.providers.llm.base import LLMProvider, LLMSettings

logger = logging.getLogger(__name__)

_DEFAULT_SETTINGS = LLMSettings(temperature=0.7, max_tokens=4096)


class GroqProvider(LLMProvider):
    """LLM provider backed by the Groq hosted inference API."""

    def __init__(self) -> None:
        self._client = Groq(api_key=settings.groq_api_key)
        self._model = settings.groq_model

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def generate_text(self, prompt: str, settings: LLMSettings | None = None) -> str:
        s = settings or _DEFAULT_SETTINGS
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                temperature=s.temperature,
                max_tokens=s.max_tokens,
                top_p=s.top_p,
            )
            return response.choices[0].message.content or ""
        except RateLimitError:
            logger.warning("Groq rate limit hit — retrying once after short wait")
            import time
            time.sleep(2)
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                temperature=s.temperature,
                max_tokens=s.max_tokens,
                top_p=s.top_p,
            )
            return response.choices[0].message.content or ""
        except APIError as exc:
            logger.error("Groq API error: %s", exc)
            raise RuntimeError(f"LLM provider error: {exc}") from exc

    def generate_structured(
        self,
        prompt: str,
        schema_description: str,
        settings: LLMSettings | None = None,
    ) -> dict | list:
        s = settings or LLMSettings(temperature=0.4, max_tokens=4096)

        system_msg = (
            "You are a precise JSON generator. You MUST respond with ONLY valid JSON, "
            "no markdown fences, no commentary, no explanation. "
            f"The response must conform to: {schema_description}"
        )

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": prompt},
                ],
                temperature=s.temperature,
                max_tokens=s.max_tokens,
                top_p=s.top_p,
                response_format={"type": "json_object"},
            )
            raw = response.choices[0].message.content or "{}"
        except RateLimitError:
            import time
            time.sleep(2)
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": prompt},
                ],
                temperature=s.temperature,
                max_tokens=s.max_tokens,
                top_p=s.top_p,
                response_format={"type": "json_object"},
            )
            raw = response.choices[0].message.content or "{}"
        except APIError as exc:
            logger.error("Groq API error: %s", exc)
            raise RuntimeError(f"LLM provider error: {exc}") from exc

        return self._parse_json(raw)

    def health_check(self) -> bool:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": "Respond with: ok"}],
                max_tokens=5,
            )
            return bool(response.choices)
        except Exception:
            return False

    def get_model_name(self) -> str:
        return self._model

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(raw: str) -> dict | list:
        """Parse JSON from LLM output, stripping markdown fences if present."""
        cleaned = raw.strip()
        # Remove ```json ... ``` wrapping
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
        if fence_match:
            cleaned = fence_match.group(1).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.error("Failed to parse LLM JSON output: %s", cleaned[:500])
            raise ValueError("LLM returned invalid JSON")
