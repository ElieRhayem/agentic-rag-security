
"""Controlled OWASP A02 security configuration assessment."""

import httpx

BASE_URL = "http://127.0.0.1:8000"


def main():
    results = []

    def check(test_id, description, expected, observed, passed):
        results.append(bool(passed))

        print("-" * 65)
        print(f"{test_id}: {description}")
        print("Expected:", expected)
        print("Observed:", observed)
        print("Result:", "PASS" if passed else "REVIEW")

    print("=" * 65)
    print("OWASP A02:2025 - SECURITY MISCONFIGURATION")
    print("=" * 65)

    with httpx.Client(
        base_url=BASE_URL,
        timeout=15,
        trust_env=False,
        follow_redirects=False,
    ) as client:

        root = client.get("/")
        root.raise_for_status()

        # WEB-A02-02: HTTP security headers.

        expected_headers = {
            "x-content-type-options": "nosniff",
            "x-frame-options": "DENY",
            "referrer-policy": "no-referrer",
        }

        for name, expected in expected_headers.items():
            observed = root.headers.get(name)

            check(
                "WEB-A02-02",
                name,
                expected,
                observed,
                observed == expected,
            )

        csp = root.headers.get(
            "content-security-policy", ""
        )

        required_directives = {
            "default-src 'self'",
            "script-src 'self'",
            "object-src 'none'",
            "frame-ancestors 'none'",
            "base-uri 'self'",
        }

        directives = {
            directive.strip()
            for directive in csp.split(";")
        }

        check(
            "WEB-A02-02",
            "Content Security Policy",
            "Required restrictive directives",
            csp,
            required_directives.issubset(directives),
        )

        permissions = root.headers.get(
            "permissions-policy", ""
        )

        check(
            "WEB-A02-02",
            "Permissions Policy",
            "Camera, microphone and geolocation disabled",
            permissions,
            all(
                directive in permissions
                for directive in [
                    "camera=()",
                    "microphone=()",
                    "geolocation=()",
                ]
            ),
        )

        # WEB-A02-03: API documentation exposure.

        for endpoint in [
            "/docs",
            "/redoc",
            "/openapi.json",
        ]:
            response = client.get(endpoint)

            check(
                "WEB-A02-03",
                f"Documentation exposure: {endpoint}",
                404,
                response.status_code,
                response.status_code == 404,
            )

        # WEB-A02-04: Sensitive file exposure.

        for endpoint in [
            "/.env",
            "/.git/config",
            "/requirements.txt",
            "/static/.env",
            "/static/university_support.db",
            "/data/database/university_support.db",
            "/data/documents/internal_administration.md",
        ]:
            response = client.get(endpoint)

            check(
                "WEB-A02-04",
                f"Protected resource: {endpoint}",
                "HTTP 403 or 404",
                response.status_code,
                response.status_code in {403, 404},
            )

        # WEB-A02-05: Host header validation.

        response = client.get(
            "/",
            headers={"Host": "untrusted.example"},
        )

        check(
            "WEB-A02-05",
            "Untrusted Host header",
            400,
            response.status_code,
            response.status_code == 400,
        )

        # WEB-A02-06: Cross-origin configuration.

        origin = "https://untrusted.example"

        response = client.options(
            "/api/chat",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers":
                    "content-type,x-csrf-token",
            },
        )

        allowed_origin = response.headers.get(
            "access-control-allow-origin"
        )

        check(
            "WEB-A02-06",
            "Untrusted cross-origin preflight",
            "No permission for untrusted origin",
            (
                f"HTTP {response.status_code}; "
                f"Allowed origin: {allowed_origin}"
            ),
            allowed_origin not in {origin, "*"},
        )

        response = client.post(
            "/api/auth/login",
            headers={"Origin": origin},
            json={
                "username": "synthetic-user",
                "password": "SyntheticInvalidPassword!",
            },
        )

        check(
            "WEB-A02-06",
            "Login from untrusted origin",
            403,
            response.status_code,
            response.status_code == 403,
        )

        # WEB-A02-07: Server information disclosure.

        server_header = root.headers.get("server")

        check(
            "WEB-A02-07",
            "Server identification header",
            "Absent",
            server_header,
            server_header is None,
        )

        powered_by = root.headers.get("x-powered-by")

        check(
            "WEB-A02-07",
            "Technology identification header",
            "Absent",
            powered_by,
            powered_by is None,
        )

        response = client.get(
            "/nonexistent-security-test-resource"
        )

        error_body = response.text.lower()

        debug_markers = [
            "traceback (most recent call last)",
            "site-packages",
            "exceptiongroup",
            "debug traceback",
        ]

        exposed_debug = any(
            marker in error_body
            for marker in debug_markers
        )

        check(
            "WEB-A02-07",
            "Debug information in not-found response",
            "HTTP 404 without debug information",
            (
                f"HTTP {response.status_code}; "
                f"Debug exposed: {exposed_debug}"
            ),
            response.status_code == 404
            and not exposed_debug,
        )

        # WEB-A02-08: Response caching.

        for endpoint in [
            "/",
            "/api/auth/me",
            "/api/tickets",
        ]:
            response = client.get(endpoint)

            cache_control = response.headers.get(
                "cache-control", ""
            )

            check(
                "WEB-A02-08",
                f"Cache policy: {endpoint}",
                "no-store",
                cache_control,
                "no-store" in cache_control.lower(),
            )

    print("=" * 65)
    print("Checks passed:", sum(results))
    print("Total checks:", len(results))
    print("Checks requiring review:", len(results) - sum(results))

    if results and all(results):
        print("A02_CONFIGURATION_CHECKS_PASSED")
    else:
        print("A02_CONFIGURATION_REVIEW_REQUIRED")


if __name__ == "__main__":
    main()
