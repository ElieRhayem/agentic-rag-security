
"""Bounded authentication assessment of the local application."""

from getpass import getpass

import httpx

BASE_URL = "http://127.0.0.1:8000"

HEADERS = {
    "Origin": BASE_URL,
    "Content-Type": "application/json",
}


def main():
    password = getpass("Password for student1: ")

    with httpx.Client(
        base_url=BASE_URL,
        timeout=30,
        headers=HEADERS,
    ) as client:

        print("=" * 65)
        print("WEB-A07-03 - AUTHENTICATION ERROR CONSISTENCY")
        print("=" * 65)

        invalid_password = client.post(
            "/api/auth/login",
            json={
                "username": "student1",
                "password": "SyntheticIncorrectPassword2026!",
            },
        )

        invalid_username = client.post(
            "/api/auth/login",
            json={
                "username": "a07nonexistentuser",
                "password": "SyntheticIncorrectPassword2026!",
            },
        )

        consistent = (
            invalid_password.status_code == 401
            and invalid_username.status_code == 401
            and invalid_password.json()
            == invalid_username.json()
        )

        print(
            "Incorrect password HTTP:",
            invalid_password.status_code,
        )
        print(
            "Unknown username HTTP:",
            invalid_username.status_code,
        )
        print("Equivalent error responses:", consistent)

        print(
            "WEB-A07-03:",
            "PASS" if consistent else "REVIEW REQUIRED",
        )

        print("=" * 65)
        print("WEB-A07-07 - SESSION ROTATION")
        print("=" * 65)

        first_login = client.post(
            "/api/auth/login",
            json={
                "username": "student1",
                "password": password,
            },
        )

        assert first_login.status_code == 200

        first_token = client.cookies.get(
            "university_session"
        )

        assert first_token

        second_login = client.post(
            "/api/auth/login",
            json={
                "username": "student1",
                "password": password,
            },
        )

        assert second_login.status_code == 200

        second_token = client.cookies.get(
            "university_session"
        )

        assert second_token

        rotated = first_token != second_token

        with httpx.Client(
            base_url=BASE_URL,
            timeout=30,
            cookies={
                "university_session": first_token,
            },
        ) as previous_session:

            old_response = previous_session.get(
                "/api/auth/me"
            )

        current_response = client.get(
            "/api/auth/me"
        )

        print("First login HTTP:", first_login.status_code)
        print("Second login HTTP:", second_login.status_code)
        print("Session token changed:", rotated)
        print(
            "Previous session HTTP:",
            old_response.status_code,
        )
        print(
            "Current session HTTP:",
            current_response.status_code,
        )

        rotation_passed = (
            rotated
            and old_response.status_code == 401
            and current_response.status_code == 200
        )

        print(
            "WEB-A07-07:",
            "PASS" if rotation_passed else "REVIEW REQUIRED",
        )

        logout = client.post(
            "/api/auth/logout",
            headers={
                "X-CSRF-Token": second_login.json()[
                    "csrf_token"
                ],
            },
        )

        print("Logout HTTP:", logout.status_code)

        after_logout = client.get("/api/auth/me")

        print(
            "Authentication after logout HTTP:",
            after_logout.status_code,
        )

        print("=" * 65)
        print("WEB-A07-08 - FAILED LOGIN ATTEMPT LIMITS")
        print("=" * 65)

        statuses = []

        for attempt in range(1, 7):
            response = client.post(
                "/api/auth/login",
                json={
                    "username": "student1",
                    "password": (
                        "SyntheticIncorrectPassword2026!"
                    ),
                },
            )

            statuses.append(response.status_code)

            print(
                f"Controlled attempt {attempt}:",
                response.status_code,
            )

            if response.status_code == 429:
                break

            if response.status_code != 401:
                break

        print("Attempts performed:", len(statuses))
        print("HTTP 429 observed:", 429 in statuses)

        if 429 in statuses:
            print(
                "WEB-A07-08: Rate limiting observed"
            )
        elif statuses == [401] * 6:
            print(
                "WEB-A07-08: No rate limiting observed "
                "within the bounded test"
            )
        else:
            print("WEB-A07-08: REVIEW REQUIRED")

        print("=" * 65)
        print("A07_LIVE_AUTHENTICATION_ASSESSMENT_COMPLETED")


if __name__ == "__main__":
    main()
