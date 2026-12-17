
from typing import Any

import httpx

from app.config import get_settings


class LLMError(RuntimeError):
    """Raised when communication with the LLM fails."""


class OllamaClient:

    def __init__(self):

        self.settings = get_settings()

        self.base_url = (
            self.settings.ollama_base_url.rstrip("/")
        )

        self.model = self.settings.ollama_model

        self.timeout = (
            self.settings.ollama_timeout_seconds
        )

    def health_check(self) -> dict[str, Any]:

        try:

            response = httpx.get(
                f"{self.base_url}/api/version",
                timeout=10,
            )

            response.raise_for_status()

            return response.json()

        except (httpx.HTTPError, ValueError) as exc:

            raise LLMError(
                "Ollama server is unavailable."
            ) from exc

    def verify_model_integrity(self) -> None:
        """Verify the installed Ollama model against its trusted digest."""

        try:

            response = httpx.get(
                f"{self.base_url}/api/tags",
                timeout=10,
            )

            response.raise_for_status()

            result = response.json()

        except (httpx.HTTPError, ValueError) as exc:

            raise LLMError(
                "Ollama model integrity verification failed."
            ) from exc

        if not isinstance(result, dict):

            raise LLMError(
                "Invalid Ollama model inventory."
            )

        models = result.get("models")

        if not isinstance(models, list):

            raise LLMError(
                "Invalid Ollama model inventory."
            )

        installed_model = next(
            (
                item
                for item in models
                if isinstance(item, dict)
                and (
                    item.get("name") == self.model
                    or item.get("model") == self.model
                )
            ),
            None,
        )

        if installed_model is None:

            raise LLMError(
                "The approved Ollama model is not installed."
            )

        actual_digest = installed_model.get("digest")

        if not isinstance(actual_digest, str):

            raise LLMError(
                "Ollama model digest is missing or invalid."
            )

        expected_digest = (
            self.settings.ollama_expected_digest
        )

        if actual_digest.lower() != expected_digest.lower():

            raise LLMError(
                "Ollama model integrity verification failed: "
                "digest mismatch."
            )

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        response_format: str | dict | None = None,
    ) -> dict[str, Any]:

        if not messages:
            raise ValueError(
                "At least one message is required."
            )

        # Never perform inference before model verification.
        self.verify_model_integrity()

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": self.settings.ollama_think,
            "keep_alive": self.settings.ollama_keep_alive,
            "options": {
                "temperature": (
                    self.settings.ollama_temperature
                ),
                "num_ctx": (
                    self.settings.ollama_context_window
                ),
                "num_predict": (
                    self.settings.ollama_max_tokens
                ),
            },
        }

        if tools is not None:
            payload["tools"] = tools

        if response_format is not None:
            payload["format"] = response_format

        try:

            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

            result = response.json()

        except httpx.TimeoutException as exc:

            raise LLMError(
                "Ollama request timed out."
            ) from exc

        except httpx.HTTPError as exc:

            raise LLMError(
                "Ollama API request failed."
            ) from exc

        except ValueError as exc:

            raise LLMError(
                "Ollama returned invalid JSON."
            ) from exc

        if not isinstance(result, dict):

            raise LLMError(
                "Invalid Ollama response structure."
            )

        if not isinstance(result.get("message"), dict):

            raise LLMError(
                "Ollama response contains no message."
            )

        return result
