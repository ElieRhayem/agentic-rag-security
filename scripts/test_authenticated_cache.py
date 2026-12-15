
"""OWASP A02 - Authenticated response cache assessment."""

from getpass import getpass
from pathlib import Path

import httpx

BASE_URL = "http://127.0.0.1:8000"

EVIDENCE_PATH = Path(
    "evidence/baseline/web/A02_authenticated_cache.txt"
)


def main():
    results = []
    output = []

    def log(message):
        print(message)
        output.append(message)

    def check(description, response, expected_status=200):
        cache = response.headers.get("cache-control", "")

        directives = {
            value.strip().lower()
            for value in cache.split(",")
        }

        passed = (
            response.status_code == expected_status
            and "no-store" in directives
        )

        results.append(passed)

        log("-" * 65)
        log(description)
        log(f"HTTP status: {response.status_code}")
        log(f"Cache-Control: {cache}")
        log(f"Result: {'PASS' if passed else 'REVIEW'}")

    log("=" * 65)
    log("WEB-A02-08 - AUTHENTICATED RESPONSE CACHING")
    log("=" * 65)

    password = getpass("Password for student1: ")

    with httpx.Client(
        base_url=BASE_URL,
        timeout=15,
        trust_env=False,
        follow_redirects=False,
    ) as client:

        response = client.post(
            "/api/auth/login",
            headers={"Origin": BASE_URL},
            json={
                "username": "student1",
                "password": password,
            },
        )

        del password

        if response.status_code != 200:
            raise RuntimeError(
                f"Login failed: HTTP {response.status_code}"
            )

        csrf_token = response.json()["csrf_token"]

        try:
            check("POST /api/auth/login", response)

            check(
                "GET /api/auth/me",
                client.get("/api/auth/me"),
            )

            check(
                "GET /api/tickets",
                client.get("/api/tickets"),
            )

            check(
                "GET /api/tickets/1",
                client.get("/api/tickets/1"),
            )

        finally:
            response = client.post(
                "/api/auth/logout",
                headers={
                    "X-CSRF-Token": csrf_token
                },
            )

            check("POST /api/auth/logout", response)

    log("=" * 65)
    log(f"Checks passed: {sum(results)}")
    log(f"Total checks: {len(results)}")

    passed = len(results) == 5 and all(results)

    if passed:
        log("A02_AUTHENTICATED_CACHE_PASSED")
    else:
        log("A02_AUTHENTICATED_CACHE_REVIEW_REQUIRED")

    EVIDENCE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    EVIDENCE_PATH.write_text(
        "\n".join(output) + "\n",
        encoding="utf-8",
    )

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
