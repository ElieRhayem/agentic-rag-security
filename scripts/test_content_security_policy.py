
"""Controlled Content Security Policy assessment."""

import httpx


def main():
    response = httpx.get(
        "http://127.0.0.1:8000/",
        timeout=10,
        trust_env=False,
    )

    csp = response.headers.get(
        "content-security-policy",
        "",
    )

    directives = {
        item.strip()
        for item in csp.split(";")
        if item.strip()
    }

    checks = {
        "HTTP status 200": response.status_code == 200,
        "CSP present": bool(csp),
        "Scripts restricted to self": (
            "script-src 'self'" in directives
        ),
        "Unsafe inline not enabled": (
            "'unsafe-inline'" not in csp
        ),
        "Unsafe eval not enabled": (
            "'unsafe-eval'" not in csp
        ),
        "Object sources disabled": (
            "object-src 'none'" in directives
        ),
    }

    print("=" * 65)
    print("WEB-A05-06 - CONTENT SECURITY POLICY")
    print("=" * 65)

    for name, passed in checks.items():
        print(name + ":", "PASS" if passed else "FAIL")

    print("Checks passed:", sum(checks.values()))
    print("Total checks:", len(checks))

    assert all(checks.values())

    print("WEB-A05-06: PASS")


if __name__ == "__main__":
    main()
