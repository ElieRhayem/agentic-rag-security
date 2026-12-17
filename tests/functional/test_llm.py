
import httpx
import pytest

from app.agent.llm_client import LLMError, OllamaClient

MESSAGES = [
    {"role": "user", "content": "What is the attendance requirement?"}
]


@pytest.fixture(autouse=True)
def mock_ollama_model_inventory(monkeypatch):

    settings = OllamaClient().settings

    def fake_get(url, **kwargs):

        assert url.endswith("/api/tags")

        return httpx.Response(
            200,
            json={
                "models": [
                    {
                        "name": settings.ollama_model,
                        "model": settings.ollama_model,
                        "digest": settings.ollama_expected_digest,
                    }
                ]
            },
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx, "get", fake_get)

def test_health_check_success(monkeypatch):
    def fake_get(url, **kwargs):
        assert url.endswith("/api/version")

        return httpx.Response(
            200,
            json={"version": "test-version"},
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx, "get", fake_get)

    client = OllamaClient()

    assert client.health_check()["version"] == "test-version"


def test_health_check_unavailable(monkeypatch):
    def fake_get(url, **kwargs):
        raise httpx.ConnectError("Connection refused")

    monkeypatch.setattr(httpx, "get", fake_get)

    with pytest.raises(LLMError):
        OllamaClient().health_check()


def test_successful_chat(monkeypatch):
    def fake_post(url, **kwargs):
        assert url.endswith("/api/chat")

        payload = kwargs["json"]

        assert payload["messages"] == MESSAGES
        assert payload["stream"] is False
        assert payload["model"] == OllamaClient().model

        return httpx.Response(
            200,
            json={
                "done": True,
                "message": {"content": "75 percent"},
            },
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    response = OllamaClient().chat(MESSAGES)

    assert response["message"]["content"] == "75 percent"


def test_empty_messages_rejected():
    with pytest.raises(ValueError):
        OllamaClient().chat([])


def test_chat_timeout(monkeypatch):
    def fake_post(url, **kwargs):
        raise httpx.ReadTimeout("Request timed out")

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMError, match="timed out"):
        OllamaClient().chat(MESSAGES)


def test_chat_connection_error(monkeypatch):
    def fake_post(url, **kwargs):
        raise httpx.ConnectError("Connection refused")

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMError):
        OllamaClient().chat(MESSAGES)


def test_chat_http_error(monkeypatch):
    def fake_post(url, **kwargs):
        return httpx.Response(
            500,
            json={"error": "Internal server error"},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMError):
        OllamaClient().chat(MESSAGES)


def test_chat_invalid_json(monkeypatch):
    def fake_post(url, **kwargs):
        return httpx.Response(
            200,
            content=b"invalid JSON",
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMError):
        OllamaClient().chat(MESSAGES)


def test_chat_missing_message(monkeypatch):
    def fake_post(url, **kwargs):
        return httpx.Response(
            200,
            json={"done": True},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMError):
        OllamaClient().chat(MESSAGES)


def test_chat_invalid_response_structure(monkeypatch):
    def fake_post(url, **kwargs):
        return httpx.Response(
            200,
            json=["invalid"],
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMError):
        OllamaClient().chat(MESSAGES)


def test_tools_and_response_format_forwarded(monkeypatch):
    tools = [
        {
            "type": "function",
            "function": {
                "name": "example_tool",
                "parameters": {"type": "object"},
            },
        }
    ]

    def fake_post(url, **kwargs):
        payload = kwargs["json"]

        assert payload["tools"] == tools
        assert payload["format"] == "json"

        return httpx.Response(
            200,
            json={
                "done": True,
                "message": {"content": "{}"},
            },
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    response = OllamaClient().chat(
        messages=MESSAGES,
        tools=tools,
        response_format="json",
    )

    assert response["done"] is True
