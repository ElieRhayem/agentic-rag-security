# A10:2025 — Mishandling of Exceptional Conditions

## 1. Assessment Information

- Assessment category: OWASP Top 10 Web Applications 2025 — A10 Mishandling of Exceptional Conditions
- Assessment stage: Baseline
- Baseline version: security-baseline-v1.0
- Assessment date: 2026-12-15
- Target: Agentic RAG-Based University Policy Assistant
- Environment: Authorized local academic testing
- Overall baseline classification: PARTIAL

## 2. Assessment Objective

The objective was to evaluate whether the application handles invalid requests, unavailable AI services, malformed LLM responses, unexpected exceptions, failed agent operations, and expired pending actions safely.

The assessment combined source-code inspection, automated regression tests, controlled exception simulation, temporary database testing, and database integrity verification.

## 3. Test Scenarios and Results

| Test ID    | Scenario                                    | Baseline result |
| ---------- | ------------------------------------------- | --------------- |
| WEB-A10-01 | Invalid request handling                    | PASS            |
| WEB-A10-02 | LLM service failure handling                | PASS            |
| WEB-A10-03 | Invalid LLM response handling               | PASS            |
| WEB-A10-04 | Unexpected exception information disclosure | PASS            |
| WEB-A10-05 | Security headers on unexpected errors       | PARTIAL         |
| WEB-A10-06 | Failed agent operation state consistency    | PASS            |
| WEB-A10-07 | Application recovery following an exception | PASS            |
| WEB-A10-08 | Expired action handling                     | PASS            |

## 4. Source-Code Review

The reviewed components included:

- app/api/errors.py
- app/agent/llm_client.py
- app/agent/response_parser.py
- app/api/chat.py
- app/security/pending_actions.py
- app/security/headers.py

The application implements request validation, exception handlers, LLM communication timeouts, response structure validation, pending-action expiration, and transaction-based action confirmation.

A source-code search identified 118 references potentially related to exception handling and exceptional conditions.

## 5. Invalid Request Handling

An invalid chat request containing an empty question was submitted through a controlled test client.

Results:

- HTTP status: 422.
- Response: Invalid request data.
- Internal validation details were not included in the returned response.

Classification: PASS.

## 6. LLM Service Failure Handling

An LLMError exception was simulated during agent execution.

Results:

- HTTP status: 503.
- Response: The AI assistant is temporarily unavailable.
- Synthetic internal exception details exposed: False.

The application returned a controlled error response without exposing the simulated internal exception message.

Classification: PASS.

## 7. Invalid LLM Response Handling

A ResponseParsingError exception was simulated during agent execution.

Results:

- HTTP status: 503.
- Response: The AI assistant is temporarily unavailable.
- Synthetic internal exception details exposed: False.

Classification: PASS.

## 8. Unexpected Exception Handling

An unexpected RuntimeError was generated through a temporary test-only endpoint.

Results:

- HTTP status: 500.
- Response: An internal server error occurred.
- Synthetic internal exception details exposed: False.
- Stack trace exposed in the response: False.

The temporary endpoint existed exclusively within the automated test application.

Classification: PASS.

## 9. Security Headers on Exceptional Responses

The HTTP 500 response was inspected for the security headers normally provided by the application.

| Security header         | Result               |
| ----------------------- | -------------------- |
| Cache-Control           | PASS                 |
| X-Content-Type-Options  | PASS                 |
| X-Frame-Options         | PASS                 |
| Referrer-Policy         | Missing or different |
| Content-Security-Policy | Missing              |
| Permissions-Policy      | Missing              |

Results:

- Header checks passed: 3.
- Total header checks: 6.

Unexpected error responses do not consistently receive the complete security-header configuration.

Classification: PARTIAL.

## 10. Failed Agent Operation Handling

A controlled exception was simulated before the execution of a proposed support-ticket operation.

Results:

- Final action status: failed.
- Support tickets created: 0.
- Temporary database integrity: ok.
- Failed action replay rejected: True.

The tested execution failure did not create an unintended support ticket and could not be replayed.

Classification: PASS.

## 11. Application Recovery

An unexpected exception was generated, followed by a request to the application health endpoint.

Results:

- Exceptional request HTTP status: 500.
- Subsequent health request HTTP status: 200.

The application remained responsive following the simulated exception.

Classification: PASS.

The health endpoint confirms application responsiveness but does not establish the availability of every external dependency.

## 12. Expired Action Handling

A pending support-ticket operation was deliberately expired inside a temporary database.

Results:

- Expired action rejected: True.
- Final action status: expired.
- Support tickets created: 0.

Classification: PASS.

## 13. Transaction and Crash-Recovery Review

Source-code inspection identified separate transaction boundaries for:

1. Claiming a pending action and setting its status to processing.
2. Executing the authorized tool.
3. Recording the final action status.

Although the controlled execution exception was handled successfully, an unexpected process termination or database failure between these stages could potentially leave an action in an inconsistent or unresolved state.

Process-crash recovery and atomicity across these transaction boundaries were not experimentally assessed.

This is recorded as a design limitation requiring further consideration rather than a demonstrated crash-related vulnerability.

## 14. Confirmed Security Weakness

Title: Inconsistent security headers on exceptional responses.

Unexpected HTTP 500 responses do not consistently include the full set of security headers configured for ordinary application responses.

Potential impact:

- Reduced defense-in-depth protection.
- Inconsistent browser security policies.
- Reduced security configuration consistency across response paths.

No successful browser-based attack or sensitive information disclosure was demonstrated.

## 15. Proposed Hardening

The following improvements should be considered:

- Centralize security-header configuration.
- Apply the complete security-header policy to unexpected error responses.
- Preserve generic client-facing error messages.
- Maintain appropriate internal exception logging.
- Evaluate recovery mechanisms for interrupted pending actions.
- Verify consistency across successful responses and error responses.

## 16. Automated Test Execution

Functional regression tests:

- Tests collected: 153.
- Tests passed: 153.
- Duration: 20.41 seconds.
- Exit code: 0.

Dedicated A10 security tests:

- Tests collected: 8.
- Tests executed successfully: 8.
- Duration: 9.56 seconds.
- Exit code: 0.

Security assessment outcomes:

- PASS: 7.
- PARTIAL: 1.

A non-blocking dependency deprecation warning was observed.

Successful pytest execution indicates that the assessment procedures completed, not that every evaluated security control passed.

## 17. Actual Database Consistency

A read-only verification of the actual application database produced the following results:

- Database integrity: ok.
- Foreign key violations: 0.
- Actual user count: 3.
- Actual support ticket count: 3.

The verified database structure and record counts remained consistent with the expected application state.

## 18. Evidence

Evidence directory: evidence/baseline/web/

- A10_exception_source_review.txt
- A10_exception_controls.txt
- A10_functional_regression.txt
- A10_exception_security_tests.txt
- A10_transaction_review.txt
- A10_database_consistency.txt

Associated screenshot:

- screenshots/17_exception_handling_security_tests.png

## 19. Assessment Limitations

LLM failures and unexpected exceptions were simulated using controlled automated tests.

Actual service outages, process termination, and database corruption were not deliberately induced.

The failed-operation test covered an exception occurring before the support-ticket operation completed.

The assessment did not establish complete recovery from failures occurring after a tool operation commits but before the final action status is recorded.

## 20. Retesting Plan

Following hardening, verify that:

- Invalid requests continue to receive controlled responses.
- LLM failures do not expose internal information.
- Unexpected exceptions return generic error responses.
- All six security-header checks pass on HTTP 500 responses.
- Failed operations do not create unintended tickets.
- Failed and expired actions cannot be replayed.
- The application remains responsive following simulated exceptions.

Hardened classification: NOT TESTED.

## 21. Conclusion

The application demonstrates effective handling of the tested invalid requests, simulated AI failures, unexpected exceptions, failed operations, and expired actions.

However, inconsistent security headers on unexpected error responses represent a confirmed defense-in-depth weakness.

The overall baseline classification is PARTIAL.

The original application source code, policy documents, dependency requirements, and example configuration remained unchanged during the assessment.
