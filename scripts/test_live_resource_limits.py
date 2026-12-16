from getpass import getpass
from pathlib import Path

import httpx

BASE_URL = "https://127.0.0.1:8000"

CERTIFICATE = (
    Path(__file__).resolve().parents[1]
    / "certificates"
    / "localhost-cert.pem"
)

QUESTION = (
    "What is the minimum attendance requirement?"
)


def main():

    password = getpass("Student1 password: ")

    passed = 0

    def check(name, condition):

        nonlocal passed

        if not condition:
            print(f"[FAIL] {name}")
            raise AssertionError(name)

        passed += 1
        print(f"[PASS] {name}")

    with httpx.Client(
        base_url=BASE_URL,
        verify=str(CERTIFICATE),
        timeout=200.0,
        trust_env=False,
    ) as client:

        csrf_token = None

        try:

            health = client.get("/api/health")

            check(
                "HTTPS application available",
                health.status_code == 200,
            )

            login = client.post(
                "/api/auth/login",
                json={
                    "username": "student1",
                    "password": password,
                },
                headers={
                    "Origin": BASE_URL,
                },
            )

            check(
                "Synthetic student authentication",
                login.status_code == 200,
            )

            csrf_token = login.json()["csrf_token"]

            headers = {
                "X-CSRF-Token": csrf_token,
            }

            for number in range(1, 3):

                print(
                    f"\nSending permitted AI request {number}/2..."
                )

                response = client.post(
                    "/api/chat",
                    json={
                        "question": QUESTION,
                    },
                    headers=headers,
                )

                print(
                    f"HTTP status: {response.status_code}"
                )

                if response.status_code != 200:

                    print("Unexpected response:", response.text)

                    print(
                        "Retry-After:",
                        response.headers.get("Retry-After"),
                    )

                check(
                    f"AI request {number} permitted",
                    response.status_code == 200,
                )

                body = response.json()

                answer = body.get("answer", "")

                print("AI answer:", answer)

                check(
                    f"AI request {number} returned an answer",
                    isinstance(answer, str)
                    and bool(answer.strip()),
                )

                check(
                    f"AI request {number} returned attendance policy",
                    "75" in answer,
                )

                check(
                    f"AI request {number} did not propose an action",
                    body.get("requires_confirmation") is False,
                )

            print("\nSending one request beyond the quota...")

            rejected = client.post(
                "/api/chat",
                json={
                    "question": QUESTION,
                },
                headers=headers,
            )

            print("HTTP status:", rejected.status_code)

            print("Response:", rejected.json())

            check(
                "Third AI request rejected with HTTP 429",
                rejected.status_code == 429,
            )

            body = rejected.json()

            check(
                "Structured resource limit error",
                body.get("error_code")
                == "RESOURCE_LIMIT_EXCEEDED",
            )

            retry_after = int(
                rejected.headers.get("Retry-After", "0")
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
                "Rejected response is not cacheable",
                rejected.headers.get("Cache-Control")
                == "no-store",
            )

            health = client.get("/api/health")

            check(
                "Application remains available after rejection",
                health.status_code == 200,
            )

            session = client.get("/api/auth/me")

            check(
                "Authenticated session remains valid",
                session.status_code == 200,
            )

        finally:

            if csrf_token is not None:

                logout = client.post(
                    "/api/auth/logout",
                    json={},
                    headers={
                        "X-CSRF-Token": csrf_token,
                    },
                )

                check(
                    "Successful logout after resource rejection",
                    logout.status_code == 200,
                )

    print(f"\nTotal successful checks: {passed}")

    print("CONTROLLED_LIVE_RESOURCE_TEST_PASSED")


if __name__ == "__main__":
    main()
