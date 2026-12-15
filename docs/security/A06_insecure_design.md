# A06:2025 — Insecure Design

## 1. Assessment Information

- Assessment category: OWASP Top 10 Web Applications 2025 — A06 Insecure Design
- Assessment stage: Baseline
- Baseline version: security-baseline-v1.0
- Assessment date: 2026-12-15
- Target: Agentic RAG-Based University Policy Assistant
- Environment: Authorized local academic testing
- Overall baseline classification: PARTIAL

## 2. Assessment Objective

The objective was to evaluate whether the application architecture and business logic enforce appropriate security controls, particularly for AI-generated operations capable of modifying the database.

The assessment included source-code inspection, functional regression testing, dedicated security testing, and resource-control analysis.

## 3. Test Scenarios and Results

| Test ID    | Scenario                             | Baseline result |
| ---------- | ------------------------------------ | --------------- |
| WEB-A06-01 | Separation of proposal and execution | PASS            |
| WEB-A06-02 | Explicit user confirmation           | PASS            |
| WEB-A06-03 | Action cancellation                  | PASS            |
| WEB-A06-04 | Expired action rejection             | PASS            |
| WEB-A06-05 | Confirmation argument tampering      | PASS            |
| WEB-A06-06 | Permission revalidation              | PASS            |
| WEB-A06-07 | Concurrent confirmation protection   | PASS            |
| WEB-A06-08 | Resource and business-logic limits   | PARTIAL         |

## 4. Security Architecture Assessment

The application separates AI-generated proposals from actual database operations.

The agent identifies potential operations and returns structured proposals. The backend validates the proposed tool, arguments, authenticated user, and associated permissions.

Database modifications require explicit confirmation of a server-side pending action.

The confirmation process retrieves the stored arguments rather than accepting replacement arguments from the client.

## 5. Automated Regression Testing

The existing agent, web API, and access-control regression suites were executed.

Results:

- Tests collected: 40
- Tests passed: 40
- Tests failed: 0
- Execution duration: 8.74 seconds
- Exit code: 0

One dependency-related deprecation warning was reported. It did not prevent successful execution.

## 6. Dedicated Security Testing

Six additional security tests were executed using temporary SQLite databases.

### Proposal Without Execution

The proposed operation remained pending, and no support ticket was created.

### Explicit Confirmation

The confirmed operation executed successfully and created exactly one support ticket.

### Cancellation

The operation was cancelled, subsequent confirmation was rejected, and no ticket was created.

### Expired Action

An expired pending action was rejected, and no ticket was created.

### Permission Revalidation

An administrator account was changed to a student account after proposing a priority modification.

The confirmation attempt was rejected, and the ticket priority remained normal.

### Concurrent Confirmation

Two concurrent confirmation attempts were submitted for the same pending action.

Results:

- Confirmation attempts: 2
- Successful executions: 1
- Rejected attempts: 1
- Tickets created: 1

The tested duplicate-execution protection operated correctly.

Overall dedicated test results:

- Tests passed: 6
- Tests failed: 0
- Execution duration: 1.63 seconds
- Exit code: 0

## 7. Resource and Business-Logic Controls

The source-code review identified the following existing protections:

- Maximum question length.
- Maximum ticket subject and description lengths.
- Session expiration.
- Pending-action expiration.
- LLM context-window limits.
- LLM output-token limits.
- LLM request timeouts.

However, the reviewed chat and pending-action creation paths did not enforce application-level request rate limits or quotas on outstanding pending actions.

The additional source-code search returned zero potential matching resource-limiting implementations.

Ticket creation quotas require further review.

## 8. Identified Weakness

Title: Insufficient aggregate resource and business-operation limits.

The application limits individual requests but does not adequately restrict repeated requests or the accumulation of pending actions in the reviewed paths.

Potential consequences include:

- Excessive LLM resource consumption.
- Reduced application responsiveness.
- Accumulation of pending-action records.
- Abuse of otherwise legitimate application operations.

No resource-exhaustion attack was performed. The potential impact is based on the reviewed implementation rather than an observed denial-of-service incident.

Related OWASP category: LLM10:2025 — Unbounded Consumption.

## 9. Proposed Hardening

The following improvements should be considered during the hardening phase:

- Application-level chat rate limiting.
- Per-user outstanding pending-action limits.
- Appropriate ticket creation quotas.
- Controlled LLM concurrency.
- Cleanup of expired pending actions.
- Consistent HTTP responses when resource limits are exceeded.

Existing authorization, confirmation, expiration, and duplicate-execution protections should be preserved.

## 10. Evidence

Evidence directory: evidence/baseline/web/

- A06_design_source_review.txt
- A06_existing_design_controls.txt
- A06_insecure_design_tests.txt
- A06_resource_controls.txt
- A06_business_logic_limits.txt

Associated screenshot: 12_insecure_design_security_tests.png, if captured.

## 11. Assessment Limitations

The concurrency assessment used two simultaneous confirmation attempts against a temporary database.

It does not establish correctness under every possible concurrency or failure condition.

Permission revalidation was tested before confirmation. Changes occurring between action authorization and actual execution were not assessed.

Resource-exhaustion testing was intentionally excluded to preserve the controlled academic testing environment.

## 12. Retesting Plan

Following the hardening phase, the existing security tests should be repeated.

Additional controlled tests should verify that configured resource limits are enforced without preventing normal authorized application usage.

Hardened classification: NOT TESTED.

## 13. Conclusion

The application demonstrated effective security controls for AI-generated operation proposals, explicit confirmation, cancellation, expiration, permission revalidation, and duplicate-execution prevention.

However, missing aggregate resource controls represent a design weakness requiring hardening.

The overall baseline classification is PARTIAL.

The baseline application implementation remained unchanged throughout the assessment.
