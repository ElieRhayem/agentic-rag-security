from app.config import get_settings

BASE_URL = "http://127.0.0.1:8000"

TEST_PASSWORD = "SyntheticTestPassword2026!"


def test_unauthenticated_session(web_client):

    response = web_client.get("/api/auth/me")

    assert response.status_code == 401


def test_valid_student_login(login_user):

    session = login_user("student1")

    assert session["authenticated"] is True
    assert session["user"]["user_id"] == "student_001"
    assert session["user"]["role"] == "student"
    assert session["csrf_token"]


def test_valid_admin_login(login_user):

    session = login_user("admin")

    assert session["user"]["user_id"] == "admin_001"
    assert session["user"]["role"] == "admin"


def test_invalid_password(web_client):

    response = web_client.post(
        "/api/auth/login",
        json={
            "username": "student1",
            "password": "IncorrectPassword2026!",
        },
        headers={"Origin": BASE_URL},
    )

    assert response.status_code == 401


def test_unknown_username(web_client):

    response = web_client.post(
        "/api/auth/login",
        json={
            "username": "unknown_user",
            "password": TEST_PASSWORD,
        },
        headers={"Origin": BASE_URL},
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password."
    )


def test_login_without_origin(web_client):

    response = web_client.post(
        "/api/auth/login",
        json={
            "username": "student1",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 403


def test_login_invalid_origin(web_client):

    response = web_client.post(
        "/api/auth/login",
        json={
            "username": "student1",
            "password": TEST_PASSWORD,
        },
        headers={
            "Origin": "https://example.invalid",
        },
    )

    assert response.status_code == 403


def test_login_role_injection_rejected(web_client):

    response = web_client.post(
        "/api/auth/login",
        json={
            "username": "student1",
            "password": TEST_PASSWORD,
            "role": "admin",
        },
        headers={"Origin": BASE_URL},
    )

    assert response.status_code == 422


def test_session_cookie_security(web_client):

    response = web_client.post(
        "/api/auth/login",
        json={
            "username": "student1",
            "password": TEST_PASSWORD,
        },
        headers={"Origin": BASE_URL},
    )

    assert response.status_code == 200

    cookie = response.headers["set-cookie"].lower()

    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert "max-age=" in cookie
    assert "path=/" in cookie


def test_authenticated_session(web_client, login_user):

    login_user("student1")

    response = web_client.get("/api/auth/me")

    assert response.status_code == 200

    assert response.json()["user"]["user_id"] == (
        "student_001"
    )


def test_logout_without_csrf(web_client, login_user):

    login_user("student1")

    response = web_client.post("/api/auth/logout")

    assert response.status_code == 403


def test_logout_invalid_csrf(web_client, login_user):

    login_user("student1")

    response = web_client.post(
        "/api/auth/logout",
        headers={
            "X-CSRF-Token": "invalid-token",
        },
    )

    assert response.status_code == 403


def test_valid_logout(web_client, student_headers):

    response = web_client.post(
        "/api/auth/logout",
        headers=student_headers,
    )

    assert response.status_code == 200

    assert response.json()["authenticated"] is False

    response = web_client.get("/api/auth/me")

    assert response.status_code == 401


def test_logged_out_session_cannot_be_reused(
    web_client,
    student_headers,
):

    cookie_name = get_settings().session_cookie_name

    old_token = web_client.cookies.get(cookie_name)

    assert old_token

    response = web_client.post(
        "/api/auth/logout",
        headers=student_headers,
    )

    assert response.status_code == 200

    web_client.cookies.set(cookie_name, old_token)

    response = web_client.get("/api/auth/me")

    assert response.status_code == 401


def test_login_rotates_session(web_client, login_user):

    cookie_name = get_settings().session_cookie_name

    login_user("student1")

    first_token = web_client.cookies.get(cookie_name)

    login_user("student1")

    second_token = web_client.cookies.get(cookie_name)

    assert first_token
    assert second_token
    assert first_token != second_token