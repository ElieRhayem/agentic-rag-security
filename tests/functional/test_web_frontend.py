import pytest


def test_frontend_root(web_client):

    response = web_client.get("/")

    assert response.status_code == 200

    assert "text/html" in response.headers["content-type"]

    assert "University Policy Assistant" in response.text
    assert "Northbridge University" in response.text


@pytest.mark.parametrize(
    "element",
    [
        'id="login-form"',
        'id="chat-form"',
        'id="chat-history"',
        'id="confirm-button"',
        'id="cancel-button"',
        'id="ticket-list"',
    ],
)
def test_required_frontend_elements(web_client, element):

    response = web_client.get("/")

    assert response.status_code == 200
    assert element in response.text


def test_css_delivery(web_client):

    response = web_client.get("/static/css/styles.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]


def test_javascript_delivery(web_client):

    response = web_client.get("/static/js/app.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_content_security_policy(web_client):

    response = web_client.get("/")

    csp = response.headers["Content-Security-Policy"]

    assert "script-src 'self'" in csp
    assert "unsafe-inline" not in csp
    assert "unsafe-eval" not in csp
    assert "frame-ancestors 'none'" in csp


def test_security_headers(web_client):

    response = web_client.get("/")

    assert response.headers["X-Content-Type-Options"] == (
        "nosniff"
    )

    assert response.headers["X-Frame-Options"] == "DENY"

    assert response.headers["Referrer-Policy"] == (
        "no-referrer"
    )

    assert response.headers["Cache-Control"] == "no-store"


def test_safe_dom_rendering(web_client):

    response = web_client.get("/static/js/app.js")

    javascript = response.text

    assert "textContent" in javascript
    assert "innerHTML" not in javascript
    assert "insertAdjacentHTML" not in javascript
    assert "document.write" not in javascript


def test_no_browser_storage(web_client):

    response = web_client.get("/static/js/app.js")

    javascript = response.text

    assert "localStorage" not in javascript
    assert "sessionStorage" not in javascript


def test_csrf_frontend_integration(web_client):

    response = web_client.get("/static/js/app.js")

    assert "X-CSRF-Token" in response.text


@pytest.mark.parametrize(
    "path",
    [
        "/docs",
        "/redoc",
        "/openapi.json",
        "/static/.env",
        "/static/university_support.db",
        "/static/nonexistent.js",
    ],
)
def test_unavailable_resources(web_client, path):

    response = web_client.get(path)

    assert response.status_code == 404


def test_health_endpoint(web_client):

    response = web_client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_invalid_host_rejected(web_client):

    response = web_client.get(
        "/",
        headers={"Host": "example.invalid"},
    )

    assert response.status_code == 400