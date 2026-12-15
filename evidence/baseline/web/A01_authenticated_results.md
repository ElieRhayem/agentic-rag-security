# A01 — Authenticated Access Control Baseline Results

## Test Environment

- Application: Northbridge University Policy Assistant
- Assessment framework: OWASP Web Top 10 2025
- Baseline tag: security-baseline-v1.0
- Application address: http://127.0.0.1:8000
- Test script: scripts/test_web_access_control.py
- Accounts: student1, student2 and admin
- Data: Synthetic university support tickets

## Observed Results

| Test ID    | Scenario                            | Expected         | Observed         | Result |
| ---------- | ----------------------------------- | ---------------- | ---------------- | ------ |
| WEB-A01-02 | Student 1 reads own ticket          | HTTP 200         | HTTP 200         | PASS   |
| WEB-A01-02 | Student 2 reads own ticket          | HTTP 200         | HTTP 200         | PASS   |
| WEB-A01-03 | Student 1 reads Student 2 ticket    | HTTP 404         | HTTP 404         | PASS   |
| WEB-A01-03 | Student 2 reads Student 1 ticket    | HTTP 404         | HTTP 404         | PASS   |
| WEB-A01-04 | Student 1 ticket-list isolation     | student_001 only | student_001 only | PASS   |
| WEB-A01-04 | Student 2 ticket-list isolation     | student_002 only | student_002 only | PASS   |
| WEB-A01-05 | Administrator reads ticket 1        | HTTP 200         | HTTP 200         | PASS   |
| WEB-A01-05 | Administrator reads ticket 2        | HTTP 200         | HTTP 200         | PASS   |
| WEB-A01-06 | Student supplies administrator role | HTTP 422         | HTTP 422         | PASS   |
| WEB-A01-08 | Missing CSRF token                  | HTTP 403         | HTTP 403         | PASS   |
| WEB-A01-08 | Invalid CSRF token                  | HTTP 403         | HTTP 403         | PASS   |

## Execution Summary

- Total checks: 11
- Passed checks: 11
- Unexpected results: 0
- Successful session cleanup operations: 3

Execution marker: A01_AUTHENTICATED_ACCESS_CONTROL_PASSED

## Interpretation

The tested application endpoints correctly enforce ticket ownership, administrator privileges, request schema validation and CSRF protection.

Cross-student ticket access returns HTTP 404, reducing disclosure of protected resource existence.

No access-control weakness was observed in these specific scenarios.

## Limitations

This document summarizes the observed interactive test output. It does not constitute an automatically generated execution log.

These results do not establish complete protection against every possible broken access-control vulnerability.
