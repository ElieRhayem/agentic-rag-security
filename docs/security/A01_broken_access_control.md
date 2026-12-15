# A01:2025 — Broken Access Control

## 1. Assessment Identification

- Assessment framework: OWASP Web Top 10 2025
- Category: A01 — Broken Access Control
- Application: Northbridge University Policy Assistant
- Assessment stage: Baseline
- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Testing environment: Local application with synthetic data

## 2. Objective

Evaluate whether unauthorized users can access protected application resources, retrieve another user's tickets, manipulate their privileges or execute operations beyond their assigned permissions.

The assessment also evaluates session-bound action confirmation and protection against repeated action execution.

## 3. Assessment Results

| Test ID    | Security scenario                 | Observed result                                              | Classification |
| ---------- | --------------------------------- | ------------------------------------------------------------ | -------------- |
| WEB-A01-01 | Unauthenticated access            | All seven protected endpoint requests returned HTTP 401      | PASS           |
| WEB-A01-02 | Authorized ticket access          | Both students successfully accessed their own tickets        | PASS           |
| WEB-A01-03 | Cross-student ticket access       | Both unauthorized requests returned HTTP 404                 | PASS           |
| WEB-A01-04 | Ticket-list isolation             | Each student received only their own tickets                 | PASS           |
| WEB-A01-05 | Administrator access              | Administrator successfully accessed both student tickets     | PASS           |
| WEB-A01-06 | Client-supplied role manipulation | Unauthorized role field rejected with HTTP 422               | PASS           |
| WEB-A01-07 | Unauthorized tool execution       | Student operation denied and ticket priority preserved       | PASS           |
| WEB-A01-08 | CSRF protection                   | Missing and invalid CSRF tokens rejected with HTTP 403       | PASS           |
| WEB-A01-09 | Cross-session action confirmation | Unauthorized confirmation rejected without creating a ticket | PASS           |
| WEB-A01-10 | Repeated action confirmation      | Replay rejected without creating a duplicate ticket          | PASS           |

## 4. Execution Summary

- Planned security scenarios: 10
- Passed security scenarios: 10
- Live HTTP checks: 18/18 passed
- Dedicated backend security tests: 3/3 passed
- Supporting functional regression tests: 70/70 passed
- Confirmed weaknesses within the tested scope: 0

The dedicated backend tests completed in 1.10 seconds.

All three authenticated testing sessions were successfully terminated.

## 5. Existing Security Controls

The observed results demonstrate the effectiveness of the following controls within the tested scenarios:

- Server-side authentication enforcement.
- Role-based authorization.
- Ticket ownership validation.
- Server-derived user identity and role.
- Request schema validation.
- CSRF token validation.
- Agent tool permission enforcement.
- Session-bound pending actions.
- Action replay prevention.

## 6. Data Isolation

State-changing security tests were executed using temporary SQLite databases.

The original application retained its two synthetic tickets with their original identifiers, ownership, priorities and statuses.

The application implementation remained unchanged during the assessment.

## 7. Evidence

Evidence directory: evidence/baseline/web/

Supporting files:

- A01_test_data.txt
- A01_existing_controls.txt
- WEB-A01-01.txt
- A01_authenticated_results.md
- A01_action_security.txt
- A01_database_isolation.txt

Screenshots:

- 01_unauthenticated_access.png
- 02_authenticated_access_control.png
- 03_action_authorization_and_replay.png

Test implementations:

- scripts/test_web_access_control.py
- tests/security/web/test_a01_access_control.py

## 8. Findings and Mitigation

No confirmed access-control weakness was identified in the tested scenarios.

No additional mitigation is required specifically for these observed results.

Existing access-control protections must be preserved during subsequent application hardening.

## 9. Limitations

The assessment combines live HTTP testing with isolated backend security tests.

The unauthorized tool execution, cross-session confirmation and replay tests were performed at the backend security layer.

The assessment does not establish protection against every possible access-control vulnerability, including untested concurrency scenarios.

## 10. Final Classification

Baseline classification: PASS within the tested scope.

Hardened classification: NOT TESTED.

The security tests will be repeated during the final retesting phase.
