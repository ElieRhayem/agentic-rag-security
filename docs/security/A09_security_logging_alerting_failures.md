# A09:2025 — Security Logging and Alerting Failures

## 1. Assessment Information

- Assessment category: OWASP Top 10 Web Applications 2025 — A09 Security Logging and Alerting Failures
- Assessment stage: Baseline
- Baseline version: security-baseline-v1.0
- Assessment date: 2026-12-15
- Target: Agentic RAG-Based University Policy Assistant
- Environment: Authorized local academic testing
- Overall baseline classification: FAIL

## 2. Assessment Objective

The objective was to evaluate whether the application records security-relevant events, maintains a durable audit trail, protects sensitive information in logs, and provides mechanisms for detecting suspicious activity.

The assessment combined source-code inspection, database schema inspection, controlled automated tests, and log-file inventory review.

## 3. Test Scenarios and Results

| Test ID    | Scenario                                  | Baseline result |
| ---------- | ----------------------------------------- | --------------- |
| WEB-A09-01 | Application logging infrastructure        | PARTIAL         |
| WEB-A09-02 | Authentication failure logging            | FAIL            |
| WEB-A09-03 | Authentication success and logout logging | FAIL            |
| WEB-A09-04 | Authorization failure logging             | FAIL            |
| WEB-A09-05 | Sensitive operation audit trail           | FAIL            |
| WEB-A09-06 | Sensitive information protection in logs  | INCONCLUSIVE    |
| WEB-A09-07 | Security alerting mechanisms              | FAIL            |

## 4. Existing Logging Infrastructure

Source-code inspection identified application logging in app/api/errors.py.

The unexpected exception handler records the exception class using Python logging.

The application also supports ordinary HTTP access logging through Uvicorn.

However, the reviewed implementation does not provide dedicated security event logging for authentication, authorization, or sensitive agent operations.

The local logs directory contained a dependency inventory backup but no dedicated security audit log files.

Classification: PARTIAL.

## 5. Authentication Failure Logging

A controlled authentication attempt using an incorrect synthetic password was performed against a temporary database.

Results:

- Incorrect credentials rejected: True.
- Application log records: 0.

The authentication control correctly rejected the credentials, but the tested authentication function did not generate a security log.

Classification: FAIL.

## 6. Authentication Success and Logout Logging

Successful authentication, session creation, and session deletion were performed using a temporary database.

Results:

- Authentication successful: True.
- Session created and deleted: True.
- Application log records: 0.

The tested operations did not generate dedicated application security logs.

Classification: FAIL.

## 7. Authorization Failure Logging

A student account attempted to propose an administrator-only ticket priority modification.

Results:

- Unauthorized operation rejected: True.
- Application log records: 0.

The authorization control operated correctly, but the rejected operation was not recorded through application-layer logging.

Classification: FAIL.

## 8. Durable Operation Audit Trail

Database schema inspection identified no dedicated security audit table.

The pending_actions table references the sessions table using a cascading deletion relationship.

A controlled support-ticket operation was executed using a temporary database.

Results:

- Operation executed successfully: True.
- Executed action records before logout: 1.
- Action records after logout: 0.
- Support tickets retained: 1.
- Application log records: 0.

The operational action record was deleted when the associated session was removed.

Therefore, the pending_actions table does not provide a durable audit trail independent of session lifecycle.

Classification: FAIL.

## 9. Sensitive Information Protection

Captured Python logging records were inspected for synthetic passwords, session tokens, and CSRF tokens.

Results:

- Captured log records: 0.
- Synthetic credentials exposed: False.

No sensitive values were observed. However, because the tested operations generated no application security logs, effective sanitization of future security logs could not be established.

Classification: INCONCLUSIVE.

## 10. Security Alerting

Source-code inspection identified no dedicated application security alerting implementation.

The application does not currently provide an identified mechanism for generating security alerts following repeated authentication failures or other suspicious security events.

Classification: FAIL.

External monitoring and production infrastructure alerting were outside the assessment scope.

## 11. Identified Weaknesses

### Weakness 1: Missing dedicated security event logging and durable audit trail

The application does not record the tested authentication and authorization events through dedicated application logging.

Executed pending-action records are removed when their associated sessions are deleted.

Potential consequences include:

- Reduced ability to investigate security incidents.
- Insufficient traceability of sensitive operations.
- Difficulty identifying repeated unauthorized activity.
- Reduced accountability for agent-executed operations.

### Weakness 2: Missing application-level security alerting

No dedicated application-level security alerting mechanism was identified.

Potential consequences include delayed detection of suspicious authentication attempts and unauthorized activity.

No actual security incident or successful account compromise was demonstrated.

## 12. Proposed Hardening

The following improvements should be considered:

- Persistent structured security event storage.
- Authentication success and failure logging.
- Logout and session lifecycle event logging.
- Authorization failure logging.
- Agent action proposal, confirmation, cancellation, and execution logging.
- Audit records independent of session deletion.
- UTC timestamps and relevant event identifiers.
- Exclusion of passwords, session tokens, CSRF tokens, and unnecessary sensitive content.
- Controlled security alerts following configured suspicious activity thresholds.
- Appropriate audit storage access restrictions and retention policies.

## 13. Automated Test Execution

- Dedicated security tests collected: 5.
- Tests executed successfully: 5.
- Execution duration: 1.11 seconds.
- Exit code: 0.

Successful pytest execution indicates that the assessment procedures completed. It does not indicate that all evaluated security controls passed.

## 14. Evidence

Evidence directory: evidence/baseline/web/

- A09_logging_infrastructure.txt
- A09_logging_source_review.txt
- A09_database_audit_review.txt
- A09_logging_security_tests.txt
- A09_alerting_controls.txt
- A09_existing_log_inventory.txt

Associated screenshot:

- screenshots/16_security_logging_tests.png

## 15. Assessment Limitations

The automated tests inspected application-layer Python logging records during controlled operations.

The tests did not capture every possible external logging destination or production monitoring service.

The dedicated tests used temporary SQLite databases and did not modify actual application users or support tickets.

Sensitive information protection could not be conclusively assessed because the tested operations produced no application security logs.

## 16. Retesting Plan

Following hardening, controlled tests should verify that:

- Authentication failures generate security events.
- Successful authentication and logout generate security events.
- Unauthorized operations generate security events.
- Sensitive operations generate durable audit records.
- Audit records remain available after logout.
- Passwords and session credentials are excluded from logs.
- Configured suspicious activity thresholds generate security alerts.
- Existing authentication and authorization controls remain functional.

Hardened classification: NOT TESTED.

## 17. Conclusion

The application provides basic exception logging but lacks adequate dedicated security event logging, durable operation auditing, and application-level security alerting.

The overall baseline classification is FAIL.

The original application implementation remained unchanged throughout the assessment.
