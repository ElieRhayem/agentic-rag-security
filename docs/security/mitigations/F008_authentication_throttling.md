# F-008 - Authentication Throttling

## 1. Finding identification

- Finding ID: F-008
- OWASP Web category: A07:2025 Authentication Failures
- Mitigation phase: 8.5
- Assessment date: 2026-12-16
- Implementation status: Implemented
- Preliminary verification: Passed
- Consolidated Phase 9 retest: Pending

## 2. Baseline weakness

The baseline application did not enforce aggregate
authentication attempt restrictions.

During the controlled baseline assessment, six consecutive
incorrect authentication requests returned HTTP 401.

No HTTP 429 response or Retry-After header was observed.

Repeated authentication attempts could therefore continue
reaching the credential verification mechanism without
application-level throttling.

This increased exposure to repeated credential guessing
and unnecessary authentication processing.

No real credentials were discovered or compromised.

## 3. Mitigation objectives

The mitigation was designed to:

- Restrict repeated unsuccessful authentication attempts.
- Limit aggregate authentication requests by source IP.
- Prevent concurrent requests from bypassing restrictions.
- Avoid unnecessary password verification.
- Preserve legitimate authentication functionality.
- Avoid disclosing whether a username exists.
- Return structured and predictable security responses.

## 4. Implemented controls

The application now uses an AuthenticationLimiter
associated with each FastAPI application instance.

The limiter is integrated into the authentication endpoint
before credential verification.

The implementation uses synchronized in-memory state
and monotonic time for restriction windows.

### Default configuration

| Setting | Value |
| --- | --- |
| Failed attempts per normalized username | 5 |
| Username restriction window | 300 seconds |
| Authentication attempts per source IP | 30 |
| Source IP restriction window | 300 seconds |

Username normalization prevents simple capitalization
and surrounding-whitespace variations from bypassing
the username restriction.

Successful authentication clears the username failure
history but does not reset the aggregate source IP quota.

The restrictions expire automatically.

Concurrent authentication reservations are enforced
to reduce race-condition bypass opportunities.

## 5. Security response

Requests exceeding the configured authentication
restrictions receive HTTP 429 Too Many Requests.

The response includes:

- Generic authentication throttling message.
- RESOURCE_LIMIT_EXCEEDED error code.
- Retry-After response header.
- Matching retry_after response field.
- Cache-Control: no-store.

Rejected authentication requests do not create
authenticated sessions.

The automated tests also verified that throttled
requests do not invoke password verification.

## 6. Modified implementation files

- app/config.py
- app/security/authentication_limits.py
- app/api/auth.py
- app/main.py
- .env.example

The local .env file contains the corresponding
configuration and remains excluded from Git.

## 7. Automated verification

### Authentication limiter tests

File:

tests/security/hardened/test_authentication_limits.py

Result: 14/14 passed.

Coverage includes:

- Username failure thresholds.
- Source IP request thresholds.
- Username normalization.
- Independent username and source IP availability.
- Automatic expiration.
- Successful authentication behavior.
- Credential verification avoidance.
- Concurrent authentication protection.
- Exception handling.

### Authentication API tests

File:

tests/security/hardened/test_authentication_api.py

Result: 10/10 passed.

Coverage includes:

- Normal authentication.
- HTTP 429 enforcement.
- Credential verification avoidance.
- Known and unknown username behavior.
- Session preservation.
- Authentication recovery.

### Complete regression suite

Result: 313/313 passed.

Execution duration: 47.77 seconds.

Exit code: 0.

Dependency consistency, Ruff, compilation and
Git diff checks also passed.

## 8. Controlled live HTTPS verification

Script:

scripts/test_live_authentication_limits.py

The live assessment used the permanent configuration
and the hardened local HTTPS profile.

A nonexistent synthetic username was verified before
the controlled authentication attempts.

Observed results:

| Request | Baseline | Hardened |
| --- | --- | --- |
| Incorrect attempt 1 | 401 | 401 |
| Incorrect attempt 2 | 401 | 401 |
| Incorrect attempt 3 | 401 | 401 |
| Incorrect attempt 4 | 401 | 401 |
| Incorrect attempt 5 | 401 | 401 |
| Incorrect attempt 6 | 401 | 429 |

The hardened response contained:

- HTTP status: 429
- Error code: RESOURCE_LIMIT_EXCEEDED
- Retry-After: 300 seconds
- Cache-Control: no-store

An independent legitimate synthetic student
subsequently authenticated successfully.

Session access, application availability, logout
and post-logout authorization were verified.

Result: 21/21 successful live checks.

Exit code: 0.

The application was stopped after testing.

All permanent authentication and resource protection
settings were verified after shutdown.

No temporary authentication configuration overrides
were required.

## 9. Evidence

Automated evidence:

- evidence/hardened/web/A07_authentication_limiter_tests.txt
- evidence/hardened/web/A07_authentication_api_tests.txt
- evidence/hardened/setup/authentication_security_regression.txt

Live evidence:

- evidence/hardened/web/A07_live_authentication_tests.txt
- evidence/hardened/setup/authentication_configuration_verified.txt

Screenshots:

- evidence/hardened/web/screenshots/A07_01_authentication_limiter_tests.png
- evidence/hardened/web/screenshots/A07_02_authentication_api_tests.png
- evidence/hardened/web/screenshots/A07_03_live_authentication_protection.png
- evidence/hardened/web/screenshots/A07_04_live_server_throttling.png

Baseline evidence remains preserved separately.

## 10. Residual risks and limitations

The limiter uses application-local in-memory state.

Restrictions are reset when the application restarts.

The implementation is intended for the local
single-process academic deployment.

Distributed deployments would require coordinated
rate-limiting state and trusted source IP handling.

Temporary username restrictions may also affect
legitimate users if another party repeatedly submits
incorrect authentication requests for their username.

The configured thresholds are academic deployment
defaults rather than production-validated thresholds.

The live assessment used a bounded number of requests
and did not establish resistance to every distributed
authentication attack or denial-of-service scenario.

Dedicated security event logging and alerting are
addressed in subsequent mitigation steps.

## 11. Mitigation conclusion

The original absence of authentication throttling
has been addressed within the tested deployment scope.

The hardened implementation rejected the sixth
controlled incorrect authentication attempt with
HTTP 429, whereas the baseline returned HTTP 401.

All 24 dedicated automated authentication tests,
21 live HTTPS checks and 313 complete regression
tests passed.

Finding F-008 is provisionally mitigated within
the tested single-process deployment.

Formal closure remains subject to the consolidated
Phase 9 security retest and applicable instructor
review requirements.
