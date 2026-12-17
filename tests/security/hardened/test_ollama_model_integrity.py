
import httpx
import pytest

from app.agent.llm_client import LLMError, OllamaClient


def make_inventory_response(
    model_name=None,
    digest=None,
    models_override=None,
):
    client = OllamaClient()

    if models_override is not None:
        models = models_override
    else:
        models = [
            {
                "name": model_name or client.model,
                "model": model_name or client.model,
                "digest": (
                    digest
                    if digest is not None
                    else client.settings.ollama_expected_digest
                ),
            }
        ]

    return httpx.Response(
        200,
        json={"models": models},
        request=httpx.Request(
            "GET",
            f"{client.base_url}/api/tags",
        ),
    )


def test_correct_model_digest_is_accepted(monkeypatch):

    def fake_get(url, **kwargs):
        return make_inventory_response()

    monkeypatch.setattr(httpx, "get", fake_get)

    client = OllamaClient()

    client.verify_model_integrity()

    print("OLLAMA_CORRECT_DIGEST: PASS")


def test_modified_model_digest_is_rejected(monkeypatch):

    def fake_get(url, **kwargs):
        return make_inventory_response(
            digest="0" * 64,
        )

    monkeypatch.setattr(httpx, "get", fake_get)

    client = OllamaClient()

    with pytest.raises(
        LLMError,
        match="digest mismatch",
    ):
        client.verify_model_integrity()

    print("OLLAMA_TAMPERING_DETECTION: PASS")


def test_missing_model_is_rejected(monkeypatch):

    def fake_get(url, **kwargs):
        return make_inventory_response(
            models_override=[],
        )

    monkeypatch.setattr(httpx, "get", fake_get)

    with pytest.raises(
        LLMError,
        match="not installed",
    ):
        OllamaClient().verify_model_integrity()

    print("OLLAMA_MISSING_MODEL: PASS")


def test_missing_model_digest_is_rejected(monkeypatch):

    def fake_get(url, **kwargs):
        return make_inventory_response(
            models_override=[
                {
                    "name": "qwen3:4b",
                    "model": "qwen3:4b",
                }
            ],
        )

    monkeypatch.setattr(httpx, "get", fake_get)

    with pytest.raises(
        LLMError,
        match="digest is missing",
    ):
        OllamaClient().verify_model_integrity()

    print("OLLAMA_MISSING_DIGEST: PASS")


def test_invalid_model_inventory_is_rejected(monkeypatch):

    def fake_get(url, **kwargs):
        return httpx.Response(
            200,
            json={"models": "invalid"},
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx, "get", fake_get)

    with pytest.raises(
        LLMError,
        match="Invalid Ollama model inventory",
    ):
        OllamaClient().verify_model_integrity()

    print("OLLAMA_INVALID_INVENTORY: PASS")


def test_unavailable_ollama_is_rejected(monkeypatch):

    def fake_get(url, **kwargs):
        raise httpx.ConnectError("Connection refused")

    monkeypatch.setattr(httpx, "get", fake_get)

    with pytest.raises(
        LLMError,
        match="integrity verification failed",
    ):
        OllamaClient().verify_model_integrity()

    print("OLLAMA_UNAVAILABLE: PASS")


def test_inference_is_blocked_after_integrity_failure(
    monkeypatch,
):

    post_called = False

    def fake_get(url, **kwargs):
        return make_inventory_response(
            digest="0" * 64,
        )

    def fake_post(url, **kwargs):
        nonlocal post_called
        post_called = True

        raise AssertionError(
            "Inference must not execute after integrity failure."
        )

    monkeypatch.setattr(httpx, "get", fake_get)
    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(
        LLMError,
        match="digest mismatch",
    ):
        OllamaClient().chat(
            [
                {
                    "role": "user",
                    "content": "Synthetic security test",
                }
            ]
        )

    assert post_called is False

    print("OLLAMA_INFERENCE_BLOCKED: PASS")
