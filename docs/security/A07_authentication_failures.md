# A07:2025 — Authentication Failures

## 1. Assessment Information

- Assessment category: OWASP Top 10 Web Applications 2025 — A07 Authentication Failures
- Assessment stage: Baseline
- Baseline version: security-baseline-v1.0
- Assessment date: 2026-12-15
- Target: Agentic RAG-Based University Policy Assistant
- Environment: Authorized local academic testing
- Overall baseline classification: PARTIAL

## 2. Assessment Objective

The objective was to evaluate the effectiveness of authentication and session-management controls, including credential validation, account status enforcement, session expiration, session rotation, logout invalidation, and failed authentication attempt restrictions.

The assessment combined source-code inspection, automated regression tests, dedicated security tests, and bounded live HTTP requests.

## 3. Test Scenarios and Results

| Test ID    | Scenario                             | Baseline result |
| ---------- | ------------------------------------ | --------------- |
| WEB-A07-01 | Valid authentication                 | PASS            |
| WEB-A07-02 | Invalid credential rejection         | PASS            |
| WEB-A07-03 | Authentication error consistency     | PASS            |
| WEB-A07-04 | Inactive account rejection           | PASS            |
| WEB-A07-05 | Session expiration                   | PASS            |
| WEB-A07-06 | Session invalidation after logout    | PASS            |
| WEB-A07-07 | Session rotation during login        | PASS            |
| WEB-A07-08 | Failed authentication attempt limits | FAIL            |

## 4. Existing Authentication Controls

The application implements the following authentication and session-management protections:

- Argon2id password hashing.
- Server-side credential verification.
- Username normalization.
- Parameterized database queries.
- Generic authentication error messages.
- Dummy password-hash verification for nonexistent usernames.
- Inactive account rejection.
- Cryptographically generated session tokens.
- Hashed session-token storage.
- Server-side session expiration.
- Session rotation during successful login.
- Session invalidation during logout.
- CSRF protection for authenticated state-changing operations.

Password storage and cookie security were additionally evaluated under A04 Cryptographic Failures.

## 5. Automated Regression Testing

The existing authentication regression suite was executed.

Results:

- Tests collected: 15
- Tests passed: 15
- Tests failed: 0
- Execution duration: 4.61 seconds
- Exit code: 0

One dependency-related deprecation warning was reported and did not prevent successful execution.

## 6. Dedicated Authentication Security Testing

Five dedicated tests were executed using temporary SQLite databases.

The tests verified successful authentication, incorrect credential rejection, inactive account rejection, session expiration, and session invalidation.

Results:

- Tests collected: 5
- Tests passed: 5
- Tests failed: 0
- Execution duration: 1.12 seconds
- Exit code: 0

No actual application accounts or tickets were modified by these temporary-database tests.

## 7. Live Authentication Assessment

### Authentication Error Consistency

An incorrect password and a nonexistent username both produced HTTP 401 responses with equivalent error messages.

Classification: PASS.

This reduces direct username enumeration through differing authentication error messages. Timing-based enumeration was not assessed.

### Session Rotation

Two consecutive successful login requests returned HTTP 200.

The session token changed following the second login.

The previous session returned HTTP 401, while the current session returned HTTP 200.

Classification: PASS.

### Logout Invalidation

The logout request returned HTTP 200.

A subsequent authenticated-session request returned HTTP 401.

Classification: PASS.

### Failed Authentication Attempt Limits

Six sequential requests containing a fixed synthetic incorrect password were submitted to the authorized local application.

All six requests returned HTTP 401.

No HTTP 429 response was observed.

The source-code review identified no application-level failed-attempt tracking, authentication throttling, or temporary account lockout implementation.

Classification: FAIL.

## 8. Identified Weakness

Title: Missing authentication throttling.

Affected component: POST /api/auth/login.

The application rejects incorrect credentials but does not implement application-level restrictions on repeated failed authentication attempts in the reviewed login path.

Potential consequences include:

- Increased exposure to password-guessing attempts.
- Increased exposure to credential-stuffing attempts.
- Excessive authentication-related computational resource consumption.

No successful password guessing, account compromise, or resource-exhaustion incident was demonstrated.

The live assessment was intentionally limited to a small number of requests.

## 9. Proposed Hardening

The following improvements should be considered during the hardening phase:

- Failed authentication attempt tracking.
- Temporary authentication throttling.
- Appropriate per-account and request-source limits.
- Automatic expiration of temporary restrictions.
- Consistent authentication error handling.
- Security logging of failed authentication attempts.
- HTTP 429 responses when configured request limits are exceeded.

The implementation should avoid indefinite account lockouts and preserve existing authentication and session-management protections.

## 10. Evidence

Evidence directory: evidence/baseline/web/

- A07_authentication_source_review.txt
- A07_existing_authentication_tests.txt
- A07_authentication_security_tests.txt
- A07_live_authentication_results.txt
- A07_authentication_limits.txt

Associated screenshots:

- screenshots/13_authentication_security_tests.png
- screenshots/14_live_authentication_assessment.png

## 11. Assessment Limitations

The assessment was restricted to the authorized local academic environment.

The bounded authentication test did not attempt to discover passwords or compromise accounts.

The absence of HTTP 429 responses during six requests alone does not establish the absence of every possible higher-threshold restriction. The finding is additionally supported by the reviewed application implementation.

Timing-based username enumeration, distributed authentication attempts, and production infrastructure controls were not assessed.

## 12. Retesting Plan

Following hardening, the authentication regression tests and dedicated security tests should be repeated.

Additional controlled tests should verify that:

- Normal authentication remains functional.
- Incorrect credentials remain rejected.
- Configured authentication limits are enforced.
- Temporary restrictions expire correctly.
- Authentication error messages do not unnecessarily disclose account existence.
- Security events are recorded without exposing passwords or session credentials.

Hardened classification: NOT TESTED.

## 13. Conclusion

The application demonstrated effective credential validation, account status enforcement, session expiration, session rotation, and logout invalidation.

However, missing authentication throttling represents a weakness requiring hardening.

Seven of the eight defined security scenarios passed, while one failed.

The overall baseline classification is PARTIAL.

The baseline application implementation remained unchanged throughout the assessment.
