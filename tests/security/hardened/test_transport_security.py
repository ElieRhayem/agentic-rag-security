import pytest
from fastapi import FastAPI, Response
from fastapi.testclient import TestClient

from app.config import get_settings
from app.security.authentication import (
    clear_session_cookie,
    set_session_cookie,
)
from app.security.headers import SecurityHeadersMiddleware
from app.security.request_validation import (
    get_allowed_origins,
    require_login_request,
)
from app.security.transport import HTTPSRequiredMiddleware


@pytest.fixture
def configure_profile(monkeypatch):
    def configure(https_enabled, secure_cookie=False):
        monkeypatch.setenv(
            "APP_HTTPS_ENABLED",
            str(https_enabled).lower(),
        )

        monkeypatch.setenv(
            "SESSION_COOKIE_SECURE",
            str(secure_cookie).lower(),
        )

        monkeypatch.setenv("APP_PORT", "8000")

        get_settings.cache_clear()

    yield configure

    get_settings.cache_clear()


@pytest.mark.parametrize(
    "https_enabled,configured_secure,expected",
    [
        (False, False, False),
        (False, True, True),
        (True, False, True),
        (True, True, True),
    ],
)
def test_secure_cookie_enforcement(
    configure_profile,
    https_enabled,
    configured_secure,
    expected,
):
    configure_profile(
        https_enabled,
        configured_secure,
    )

    response = Response()

    set_session_cookie(
        response,
        "SYNTHETIC-TEST-TOKEN",
    )

    attributes = {
        part.strip().lower()
        for part in response.headers[
            "set-cookie"
        ].split(";")[1:]
    }

    assert ("secure" in attributes) == expected
    assert "httponly" in attributes
    assert "samesite=strict" in attributes


def test_secure_cookie_deletion(configure_profile):
    configure_profile(True, False)

    response = Response()

    clear_session_cookie(response)

    attributes = {
        part.strip().lower()
        for part in response.headers[
            "set-cookie"
        ].split(";")[1:]
    }

    assert "secure" in attributes
    assert "max-age=0" in attributes


@pytest.mark.parametrize(
    "enabled,scheme",
    [
        (False, "http"),
        (True, "https"),
    ],
)
def test_profile_specific_origins(
    configure_profile,
    enabled,
    scheme,
):
    configure_profile(enabled)

    assert get_allowed_origins() == {
        f"{scheme}://127.0.0.1:8000",
        f"{scheme}://localhost:8000",
    }


def create_test_application():
    application = FastAPI()

    application.add_middleware(
        HTTPSRequiredMiddleware
    )

    application.add_middleware(
        SecurityHeadersMiddleware
    )

    @application.get("/health")
    def health():
        return {"status": "ok"}

    from fastapi import Depends

    @application.post(
        "/login",
        dependencies=[
            Depends(require_login_request)
        ],
    )
    def login():
        return {"status": "ok"}

    return application


@pytest.mark.parametrize(
    "enabled,scheme,expected",
    [
        (False, "http", 200),
        (True, "http", 403),
        (True, "https", 200),
    ],
)
def test_https_middleware(
    configure_profile,
    enabled,
    scheme,
    expected,
):
    configure_profile(enabled)

    with TestClient(
        create_test_application(),
        base_url=f"{scheme}://127.0.0.1:8000",
    ) as client:

        response = client.get("/health")

        assert response.status_code == expected

        assert response.headers[
            "cache-control"
        ] == "no-store"

        assert response.headers[
            "x-content-type-options"
        ] == "nosniff"


@pytest.mark.parametrize(
    "origin,expected",
    [
        ("https://127.0.0.1:8000", 200),
        ("https://localhost:8000", 200),
        ("http://127.0.0.1:8000", 403),
        ("https://example.invalid", 403),
        ("null", 403),
        (None, 403),
    ],
)
def test_https_login_origin_validation(
    configure_profile,
    origin,
    expected,
):
    configure_profile(True)

    headers = {}

    if origin is not None:
        headers["Origin"] = origin

    with TestClient(
        create_test_application(),
        base_url="https://127.0.0.1:8000",
    ) as client:

        response = client.post(
            "/login",
            json={},
            headers=headers,
        )

        assert response.status_code == expected
