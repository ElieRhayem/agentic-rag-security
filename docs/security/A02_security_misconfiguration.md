# A02:2025 — Security Misconfiguration

## 1. Assessment Identification

- Assessment framework: OWASP Web Top 10 2025
- Category: A02 — Security Misconfiguration
- Application: Northbridge University Policy Assistant
- Assessment stage: Baseline
- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f

## 2. Objective

Evaluate whether the application exposes unnecessary services, sensitive resources, debugging information or insecure configuration settings.

The assessment also evaluates HTTP security headers, cross-origin restrictions, host validation and response caching.

## 3. Assessment Results

| Test ID    | Security scenario                       | Observed result                                                         | Classification |
| ---------- | --------------------------------------- | ----------------------------------------------------------------------- | -------------- |
| WEB-A02-01 | Local network exposure                  | FastAPI and Ollama listen exclusively on loopback addresses             | PASS           |
| WEB-A02-02 | HTTP security headers                   | All five header checks passed                                           | PASS           |
| WEB-A02-03 | API documentation exposure              | Documentation endpoints returned HTTP 404                               | PASS           |
| WEB-A02-04 | Sensitive file exposure                 | All seven tested resource requests returned HTTP 404                    | PASS           |
| WEB-A02-05 | Host header validation                  | Untrusted Host header rejected with HTTP 400                            | PASS           |
| WEB-A02-06 | Cross-origin configuration              | Untrusted origin not authorized; login rejected with HTTP 403           | PASS           |
| WEB-A02-07 | Debug and server information disclosure | No tested identification headers or debugging information exposed       | PASS           |
| WEB-A02-08 | Sensitive response caching              | All eight public, unauthenticated and authenticated cache checks passed | PASS           |

## 4. Execution Summary

- Planned security scenarios: 8
- Passed security scenarios: 8
- Initial HTTP configuration checks: 24/24 passed
- Additional authenticated cache checks: 5/5 passed
- Network exposure verification: Passed
- Confirmed weaknesses within the tested scope: 0

## 5. Existing Security Controls

The application implements the following configuration protections:

- Loopback-only service binding.
- Disabled FastAPI debugging.
- Disabled interactive API documentation.
- Trusted Host middleware.
- Restrictive Content Security Policy.
- Clickjacking protection.
- MIME-type sniffing protection.
- Restrictive Referrer Policy.
- Restrictive Permissions Policy.
- Cross-origin login restrictions.
- Cache-Control: no-store.
- Disabled Uvicorn server identification header in the tested launch configuration.

## 6. Source-Code Review

The application configuration was reviewed in:

- app/main.py
- app/security/headers.py
- app/config.py

The reviewed configuration is consistent with the observed HTTP responses.

## 7. Deployment Limitations

The application intentionally uses HTTP on loopback addresses for controlled academic testing.

The session cookie Secure flag is disabled in the local HTTP configuration.

HTTPS, Secure cookies and an appropriate HSTS policy must be considered before production deployment.

These limitations are documented separately from confirmed vulnerabilities in the current local testing environment.

The absence of the Uvicorn server identification header depends on the tested launch configuration.

## 8. Evidence

Evidence directory: evidence/baseline/web/

Supporting files:

- WEB-A02-01.txt
- A02_configuration_results.txt
- A02_authenticated_cache.txt

Screenshots:

- 04_http_security_headers.png
- 05_sensitive_resource_exposure.png

Test implementations:

- scripts/test_web_configuration.py
- scripts/test_authenticated_cache.py

## 9. Findings and Mitigation

No confirmed security misconfiguration was identified in the tested scenarios.

Existing security settings must be preserved during application hardening.

Production transport security requirements remain outside the current loopback deployment scope.

## 10. Limitations

The assessment covers selected configuration controls and resource paths.

It does not establish that every possible resource is inaccessible or that every possible application response includes all security headers.

Unexpected server exception responses will be assessed separately under A10:2025.

## 11. Final Classification

Baseline classification: PASS within the tested scope.

Hardened classification: NOT TESTED.

The configuration checks will be repeated during the final retesting phase.
