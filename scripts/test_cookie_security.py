
"""Assess session cookie protection without exposing credentials."""

from getpass import getpass
from http.cookies import SimpleCookie

import httpx

BASE_URL = "http://127.0.0.1:8000"


def main():
    print("=" * 65)
    print("WEB-A04-04 - SESSION COOKIE SECURITY")
    print("=" * 65)

    password = getpass("Password for student1: ")

    with httpx.Client(
        base_url=BASE_URL,
        timeout=15,
        trust_env=False,
        follow_redirects=False,
    ) as client:

        response = client.post(
            "/api/auth/login",
            json={
                "username": "student1",
                "password": password,
            },
            headers={"Origin": BASE_URL},
        )

        del password

        print("Login HTTP status:", response.status_code)

        if response.status_code != 200:
            try:
                detail = response.json().get(
                    "detail",
                    "No error detail available.",
                )
            except ValueError:
                detail = "Non-JSON error response."
        
            print("Login error:", detail)
        
            raise RuntimeError(
                "Synthetic account login failed."
            )

        csrf_token = response.json()["csrf_token"]

        try:
            cookies = SimpleCookie()

            for header in response.headers.get_list("set-cookie"):
                cookies.load(header)

            session_cookie = cookies.get("university_session")

            if session_cookie is None:
                raise RuntimeError("Session cookie not found.")

            checks = {
                "HttpOnly enabled": bool(
                    session_cookie["httponly"]
                ),
                "SameSite Strict": (
                    session_cookie["samesite"].lower() == "strict"
                ),
                "Host-only cookie": not bool(
                    session_cookie["domain"]
                ),
                "Path is root": (
                    session_cookie["path"] == "/"
                ),
                "Expected lifetime": (
                    session_cookie["max-age"] == "3600"
                ),
            }

            for name, result in checks.items():
                print(
                    f"{name}:",
                    "PASS" if result else "FAIL",
                )

            secure = bool(session_cookie["secure"])

            print("Secure flag enabled:", secure)
            print("Transport: Local HTTP")

            print(
                "Cookie controls passed:",
                sum(checks.values()),
                "/",
                len(checks),
            )

            if not all(checks.values()):
                print("WEB-A04-04: FAIL")

            elif not secure:
                print(
                    "WEB-A04-04: PARTIAL "
                    "- Local HTTP transport limitation"
                )

            else:
                print("WEB-A04-04: PASS")

        finally:
            logout = client.post(
                "/api/auth/logout",
                headers={"X-CSRF-Token": csrf_token},
            )

            print("Session cleanup HTTP:", logout.status_code)


if __name__ == "__main__":
    main()
