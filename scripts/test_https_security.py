import getpass
import ssl

import httpx

BASE_URL = "https://127.0.0.1:8000"
CERTIFICATE = "certificates/localhost-cert.pem"

COOKIE_NAME = "university_session"


def cookie_attributes(response):
    for header in response.headers.get_list("set-cookie"):
        parts = header.split(";")

        if parts[0].startswith(f"{COOKIE_NAME}="):
            return {
                part.strip().lower()
                for part in parts[1:]
            }

    raise AssertionError("Session cookie was not issued.")


def main():
    context = ssl.create_default_context(
        cafile=CERTIFICATE
    )

    password = getpass.getpass(
        "Enter the student1 password: "
    )

    credentials = {
        "username": "student1",
        "password": password,
    }

    checks = 0

    with httpx.Client(
        base_url=BASE_URL,
        verify=context,
        timeout=15,
        trust_env=False,
    ) as client:

        response = client.get("/api/auth/me")

        assert response.status_code == 401

        checks += 1
        print("01 - Unauthenticated access rejected: PASS")

        for origin in (
            "http://127.0.0.1:8000",
            "https://example.invalid",
            "null",
        ):
            response = client.post(
                "/api/auth/login",
                json=credentials,
                headers={"Origin": origin},
            )

            assert response.status_code == 403

            checks += 1
            print(f"Invalid origin {origin}: PASS")

        response = client.post(
            "/api/auth/login",
            json=credentials,
        )

        assert response.status_code == 403

        checks += 1
        print("05 - Missing origin rejected: PASS")

        response = client.post(
            "/api/auth/login",
            json=credentials,
            headers={"Origin": BASE_URL},
        )

        assert response.status_code == 200

        session = response.json()

        assert session["authenticated"] is True
        assert session["user"]["role"] == "student"

        csrf_token = session["csrf_token"]

        checks += 1
        print("06 - Valid HTTPS login: PASS")

        attributes = cookie_attributes(response)

        assert "secure" in attributes

        checks += 1
        print("07 - Secure cookie attribute: PASS")

        assert "httponly" in attributes

        checks += 1
        print("08 - HttpOnly cookie attribute: PASS")

        assert "samesite=strict" in attributes

        checks += 1
        print("09 - SameSite Strict cookie attribute: PASS")

        assert "path=/" in attributes
        assert not any(
            attribute.startswith("domain=")
            for attribute in attributes
        )

        checks += 1
        print("10 - Host-only cookie and root path: PASS")

        response = client.get("/api/auth/me")

        assert response.status_code == 200
        assert response.json()["authenticated"] is True

        checks += 1
        print("11 - Authenticated HTTPS session: PASS")

        response = client.get("/api/tickets")

        assert response.status_code == 200

        checks += 1
        print("12 - Authenticated ticket access: PASS")

        response = client.post("/api/auth/logout")

        assert response.status_code == 403

        checks += 1
        print("13 - Missing CSRF token rejected: PASS")

        response = client.post(
            "/api/auth/logout",
            headers={
                "X-CSRF-Token": "INVALID-SYNTHETIC-TOKEN"
            },
        )

        assert response.status_code == 403

        checks += 1
        print("14 - Invalid CSRF token rejected: PASS")

        response = client.post(
            "/api/auth/logout",
            headers={"X-CSRF-Token": csrf_token},
        )

        assert response.status_code == 200

        deletion_attributes = cookie_attributes(response)

        assert "secure" in deletion_attributes
        assert "max-age=0" in deletion_attributes

        checks += 1
        print("15 - Secure logout and cookie deletion: PASS")

        response = client.get("/api/auth/me")

        assert response.status_code == 401

        checks += 1
        print("16 - Session unavailable after logout: PASS")

    with httpx.Client(
        timeout=5,
        trust_env=False,
        follow_redirects=False,
    ) as client:

        try:
            response = client.get(
                "http://127.0.0.1:8000/api/health"
            )
        except httpx.TransportError:
            checks += 1
            print("17 - Plaintext HTTP connection rejected: PASS")
        else:
            raise AssertionError(
                "Unexpected plaintext HTTP response: "
                f"{response.status_code}"
            )

    print(f"\nSuccessful security checks: {checks}/17")

    assert checks == 17

    print("LIVE_HTTPS_SECURITY_TESTS_PASSED")


if __name__ == "__main__":
    main()
