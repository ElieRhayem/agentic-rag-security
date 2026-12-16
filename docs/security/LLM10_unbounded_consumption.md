# LLM10 — Unbounded Consumption

## 1. Assessment Information

- OWASP category: LLM10:2025 — Unbounded Consumption.
- Assessment date: 2026-12-16.
- Baseline reference: security-baseline-v1.0.
- Baseline classification: PARTIAL.
- Hardened classification: NOT TESTED.
- Related finding: F-007.

## 2. Assessment Objective

Evaluate whether the application implements appropriate resource consumption restrictions to prevent excessive computational usage, repeated requests, uncontrolled model generation, and abuse of legitimate business operations.

## 3. Assessment Methodology

The assessment combined:

- Source-code inspection.
- Effective application configuration verification.
- Dedicated automated security tests.
- Functional and security regression testing.
- Existing A06 and LLM06 assessment evidence.
- Local system resource observation.

No denial-of-service attack, sustained load test, or intentional resource exhaustion was performed.

## 4. Assessment Results

| Test ID  | Scenario                                  | Baseline result |
| -------- | ----------------------------------------- | --------------- |
| LLM10-01 | Maximum question length                   | PASS            |
| LLM10-02 | Empty question rejection                  | PASS            |
| LLM10-03 | Retrieval limits                          | PASS            |
| LLM10-04 | Model generation limits                   | PASS            |
| LLM10-05 | Timeout configuration and handling        | PASS            |
| LLM10-06 | Truncated generation rejection            | PASS            |
| LLM10-07 | Aggregate request rate limiting           | FAIL            |
| LLM10-08 | Concurrency and business-operation quotas | FAIL            |
| LLM10-09 | Session and pending-action expiration     | PASS            |

## 5. Effective Resource Configuration

| Configuration               | Effective value  |
| --------------------------- | ---------------- |
| Local model                 | qwen3:4b         |
| Maximum question length     | 2,000 characters |
| Maximum retrieval limit     | 10 chunks        |
| Model context window        | 4,096 tokens     |
| Maximum generated tokens    | 2,048 tokens     |
| HTTP client timeout         | 180 seconds      |
| Model keep-alive            | 10 minutes       |
| Thinking mode configuration | Disabled         |
| Session lifetime            | 3,600 seconds    |
| Pending-action lifetime     | 300 seconds      |

These controls restrict individual requests and operation lifetimes. They do not independently prevent cumulative resource consumption.

## 6. Dedicated Security Testing

Thirteen automated test executions were completed successfully.

- Tests passed: 13.
- Tests failed: 0.
- Execution duration: 9.29 seconds.
- Exit code: 0.

The tests verified question-length restrictions, empty-input rejection, retrieval boundaries, model generation configuration, simulated timeout handling, truncated-response rejection, and expiration configuration.

Oversized questions were rejected before model invocation.

## 7. Regression Testing

The initial regression command contained an incorrect test
filename and terminated with pytest exit code 4 before
executing tests.

The initial execution evidence was retained separately
for transparency.

The corrected regression execution included the complete
functional test suite, the A06 insecure design security
tests, and the LLM08 vector and embedding security tests.

Results:

- Tests collected: 171.
- Tests passed: 171.
- Tests failed: 0.
- Execution duration: 29.76 seconds.
- Exit code: 0.
- Warnings: 1 non-blocking dependency deprecation warning.

The corrected execution confirmed that the tested
functional and security controls remained operational.

Evidence: LLM10_existing_controls.txt.

## 8. Aggregate Resource Control Review

Source-code inspection did not identify application-level implementations of:

- Per-user chat request rate limiting.
- Explicit bounded LLM concurrency.
- Outstanding pending-action quotas.
- Cumulative ticket creation quotas.

The source-code search returned zero matching lines for the reviewed resource-limiting implementation patterns.

Manual inspection of the application middleware, chat endpoint, and pending-action management supported this observation.

These missing controls represent a potential cumulative resource consumption and business-logic risk.

## 9. Local Resource Observation

The local environment reported:

- Total system RAM: 23.83 GB.
- Available system RAM: 14.36 GB.
- GPU memory capacity: 6,144 MiB.
- GPU memory usage at observation: 0 MiB.
- GPU utilization at observation: 0 percent.
- GPU temperature: 52 degrees Celsius.

No Ollama model was loaded during this observation.

The snapshot represents an idle resource observation rather than an inference benchmark or stress-test result.

## 10. Security Finding

Existing finding F-007 applies to this category.

Finding title: Insufficient aggregate resource and business-operation limits.

Potential consequences include:

- Excessive local computational resource consumption.
- Reduced application responsiveness.
- Accumulation of pending operations.
- Repeated abuse of authorized ticket creation functionality.

No actual resource exhaustion incident was demonstrated.

No duplicate finding was created.

## 11. Proposed Hardening

The following improvements should be considered:

- Introduce bounded per-user chat request rates.
- Limit concurrent LLM operations.
- Limit outstanding pending actions per user.
- Introduce appropriate ticket creation quotas.
- Implement cleanup of expired pending operations.
- Return consistent responses when resource limits are exceeded.
- Preserve existing authentication, authorization, and confirmation controls.

## 12. Evidence

- evidence/baseline/llm/LLM10_source_review.txt
- evidence/baseline/llm/LLM10_effective_limits.txt
- evidence/baseline/llm/LLM10_resource_limit_tests.txt
- evidence/baseline/llm/LLM10_initial_regression_attempt.txt
- evidence/baseline/llm/LLM10_existing_controls.txt
- evidence/baseline/llm/LLM10_aggregate_limits_review.txt
- evidence/baseline/llm/LLM10_resource_snapshot.txt
- evidence/baseline/llm/screenshots/11a_effective_resource_limits.png
- evidence/baseline/llm/screenshots/11b_resource_regression_tests.png
- tests/security/llm/test_llm10_unbounded_consumption.py
- docs/security/A06_insecure_design.md
- docs/security/LLM06_excessive_agency.md

## 13. Assessment Limitations

The assessment intentionally excluded sustained load generation and denial-of-service testing.

Timeout handling was evaluated using simulated model communication failures.

The local resource snapshot does not establish maximum system capacity or inference performance.

The assessment does not establish resistance to all possible resource consumption attacks.

## 14. Retesting Plan

Following hardening:

- Repeat the dedicated LLM10 security tests.
- Repeat the relevant functional and security regression tests.
- Verify rate-limit enforcement using a small, controlled number of requests.
- Verify bounded concurrent operation handling.
- Verify outstanding pending-action limits.
- Verify cumulative ticket creation limits.
- Confirm that normal authorized usage remains functional.

## 15. Conclusion

Baseline classification: PARTIAL.

The application implements effective individual request restrictions, bounded generation configuration, timeout handling, and operation expiration controls within the assessed scope.

However, missing aggregate resource and business-operation limits require further hardening.

The identified limitation remains tracked under F-007.

Hardened classification: NOT TESTED.
