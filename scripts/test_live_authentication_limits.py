from getpass import getpass
from pathlib import Path

import httpx

from app.database.connection import get_connection

BASE_URL = "https://127.0.0.1:8000"

CERTIFICATE = Path("certificates/localhost-cert.pem")

TEST_USERNAME = "synthetic_auth_probe_2026"

TEST_PASSWORD = "SyntheticIncorrectPassword2026!"


def main():

    assert CERTIFICATE.is_file(), "Local certificate not found."

    connection = get_connection()

    try:

        existing = connection.execute(
            "SELECT 1 FROM users WHERE username = ?",
            (TEST_USERNAME,),
        ).fetchone()

        assert existing is None, "Synthetic username already exists."

    finally:

        connection.close()

    password = getpass("Student1 password: ")

    checks = 0

    def check(description, condition):

        nonlocal checks

        if not condition:

            raise AssertionError(description)

        checks += 1

        print(f"[PASS] {description}")

    check(
        "Synthetic test username is not an existing account",
        existing is None,
    )

    with httpx.Client(
        base_url=BASE_URL,
        verify=str(CERTIFICATE),
        timeout=30.0,
        trust_env=False,
    ) as client:

        health = client.get("/api/health")

        check(
            "HTTPS application available",
            health.status_code == 200,
        )

        print("\nTesting five controlled incorrect login attempts...")

        for number in range(1, 6):

            response = client.post(
                "/api/auth/login",
                json={
                    "username": TEST_USERNAME,
                    "password": TEST_PASSWORD,
                },
                headers={"Origin": BASE_URL},
            )

            print(
                f"Attempt {number}: HTTP {response.status_code}"
            )

            check(
                f"Incorrect login attempt {number} rejected",
                response.status_code == 401,
            )

        print("\nTesting sixth authentication attempt...")

        response = client.post(
            "/api/auth/login",
            json={
                "username": TEST_USERNAME,
                "password": TEST_PASSWORD,
            },
            headers={"Origin": BASE_URL},
        )

        print("HTTP status:", response.status_code)
        print("Response:", response.json())

        check(
            "Sixth attempt throttled with HTTP 429",
            response.status_code == 429,
        )

        body = response.json()

        check(
            "Structured resource limit error",
            body.get("error_code") == "RESOURCE_LIMIT_EXCEEDED",
        )

        check(
            "Generic authentication throttling message",
            body.get("detail")
            == "Too many authentication attempts. Try again later.",
        )

        retry_after = int(
            response.headers.get("Retry-After", "0")
        )

        print("Retry-After:", retry_after)

        check(
            "Valid Retry-After interval",
            1 <= retry_after <= 300,
        )

        check(
            "Retry-After header matches response",
            retry_after == body.get("retry_after"),
        )

        check(
            "Throttled response is not cacheable",
            response.headers.get("Cache-Control") == "no-store",
        )

        check(
            "Throttled response did not issue a session cookie",
            "set-cookie" not in response.headers,
        )

        check(
            "Unauthenticated session remains unauthorized",
            client.get("/api/auth/me").status_code == 401,
        )

        print("\nTesting legitimate student authentication...")

        login = client.post(
            "/api/auth/login",
            json={
                "username": "student1",
                "password": password,
            },
            headers={"Origin": BASE_URL},
        )

        check(
            "Independent legitimate student can authenticate",
            login.status_code == 200,
        )

        login_body = login.json()

        csrf_token = login_body["csrf_token"]

        try:

            check(
                "Legitimate student identity preserved",
                login_body["user"]["user_id"] == "student_001",
            )

            check(
                "Authenticated session remains accessible",
                client.get("/api/auth/me").status_code == 200,
            )

            check(
                "Application remains healthy",
                client.get("/api/health").status_code == 200,
            )

        finally:

            logout = client.post(
                "/api/auth/logout",
                headers={"X-CSRF-Token": csrf_token},
            )

            check(
                "Successful logout",
                logout.status_code == 200,
            )

        check(
            "Logged-out session is unauthorized",
            client.get("/api/auth/me").status_code == 401,
        )

    print(f"\nTotal successful checks: {checks}")

    print("CONTROLLED_LIVE_AUTHENTICATION_TEST_PASSED")


if __name__ == "__main__":

    main()
