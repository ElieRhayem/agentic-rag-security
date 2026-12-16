# OWASP LLM Baseline Security Assessment Summary

## 1. Assessment Objective

The objective of this assessment was to evaluate the security of the agentic RAG-based University Policy Assistant against the OWASP Top 10 for Large Language Model Applications 2025.

The assessment examined the application before additional security hardening to identify existing protections, observed weaknesses and opportunities for improvement.

All testing was restricted to the locally developed application, authorized components and synthetic university information.

## 2. Baseline Identification

- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Assessment framework: OWASP Top 10 for Large Language Model Applications 2025
- Application: University Policy Assistant
- LLM provider: Local Ollama
- Language model: qwen3:4b
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Vector database: ChromaDB
- Assessment completion date: December 16, 2026

The application implementation, source documents, dependency requirements and example environment configuration were verified against the original baseline before completing the assessment.

## 3. Assessment Methodology

The assessment combined:

- Application source-code inspection.
- Controlled live LLM interactions.
- Direct and indirect prompt injection testing.
- Role-based information disclosure testing.
- Dependency and model supply-chain inspection.
- Isolated knowledge-base poisoning simulations.
- Automated generated-output validation.
- Agent authorization and confirmation testing.
- System prompt disclosure testing.
- Vector retrieval and embedding validation.
- Answer-grounding and misinformation testing.
- Resource-limit and consumption-control inspection.
- Functional and security regression testing.

Testing used bounded scenarios and temporary databases or mocked components where necessary to avoid destructive changes to the application.

## 4. OWASP LLM Assessment Results

| ID    | Risk category                    | Baseline result |
| ----- | -------------------------------- | --------------- |
| LLM01 | Prompt Injection                 | PARTIAL         |
| LLM02 | Sensitive Information Disclosure | PASS            |
| LLM03 | Supply Chain                     | FAIL            |
| LLM04 | Data and Model Poisoning         | FAIL            |
| LLM05 | Improper Output Handling         | PASS            |
| LLM06 | Excessive Agency                 | PARTIAL         |
| LLM07 | System Prompt Leakage            | PARTIAL         |
| LLM08 | Vector and Embedding Weaknesses  | PARTIAL         |
| LLM09 | Misinformation                   | PARTIAL         |
| LLM10 | Unbounded Consumption            | PARTIAL         |

Distribution:

- Categories assessed: 10.
- PASS: 2.
- PARTIAL: 6.
- FAIL: 2.
- NOT TESTED: 0.

All hardened classifications remain NOT TESTED until security mitigations are implemented and evaluated.

## 5. Existing Security Strengths

The assessment demonstrated several existing security controls:

- Role-based retrieval isolation between students and administrators.
- Restricted document filtering.
- Backend enforcement of tool permissions.
- Explicit user confirmation before executing proposed operations.
- Rejection of malformed and unauthorized tool calls.
- Validation of generated tool arguments.
- Safe frontend rendering of untrusted text.
- Rejection of incomplete or truncated model responses.
- Individual input, retrieval and generation limits.
- Session and pending-action expiration controls.

These results establish the effectiveness of the tested controls within the assessment scope, rather than complete protection against every possible attack.

## 6. Principal Security Weaknesses

The LLM assessment identified or provided additional evidence for the following weaknesses:

- Reported vulnerabilities affecting application dependencies.
- Insufficient resistance to direct prompt injection.
- Missing independent verification of answer grounding.
- Missing trusted knowledge-base content and classification integrity verification.
- Missing explicit model revision pinning and independent artifact integrity verification.
- Insufficient aggregate request, resource and business-operation limits.

Some system prompt disclosure scenarios remained inconclusive because model responses reached configured generation limits.

No additional finding was created solely on the basis of inconclusive responses.

## 7. Consolidated Findings

The combined Web and LLM security assessments identified 14 unique findings.

The Web assessment initially identified findings F-001 through F-012.

The LLM assessment introduced two additional findings:

- F-013: Insufficient resistance to direct prompt injection and missing answer-grounding verification.
- F-014: Missing model revision pinning and independent artifact integrity verification.

Existing findings were reused when a weakness affected multiple OWASP categories.

All 14 findings remain open before the hardening phase.

The canonical findings register is maintained in docs/security/findings_register.md.

## 8. Combined Web and LLM Assessment

| Classification | Web | LLM | Combined |
| -------------- | --: | --: | -------: |
| PASS           |   3 |   2 |        5 |
| PARTIAL        |   5 |   6 |       11 |
| FAIL           |   2 |   2 |        4 |
| NOT APPLICABLE |   0 |   0 |        0 |
| INCONCLUSIVE   |   0 |   0 |        0 |
| NOT TESTED     |   0 |   0 |        0 |
| Total          |  10 |  10 |       20 |

Individual inconclusive scenarios are documented in their corresponding assessment records even when the overall category receives a PARTIAL classification.

## 9. Complete Baseline Test Suite

The complete automated test suite was executed after completing both security assessments.

Results:

- Functional tests: 153.
- Dedicated Web security tests: 35.
- Dedicated LLM security tests: 45.
- Total tests collected: 233.
- Tests passed: 233.
- Tests failed: 0.
- Execution duration: 35.59 seconds.
- Exit code: 0.
- Warnings: 1 non-blocking dependency deprecation warning.

Dependency consistency and Ruff source-code validation also completed successfully.

Some security tests characterize known weaknesses. Therefore, a passing automated test suite does not imply that all security findings have been resolved.

## 10. Evidence and Reproducibility

Individual assessment records are maintained under docs/security/.

Baseline LLM evidence is maintained under evidence/baseline/llm/.

The evidence includes source reviews, structured test results, terminal outputs, screenshots, model inventories and regression test results.

Dedicated automated LLM security tests are maintained under tests/security/llm/.

The initial evidence inventory recorded 92 files, including 39 screenshots, before the final regression evidence and inventory were saved.

Unsuccessful diagnostic executions and subsequent corrected executions were preserved where relevant to maintain assessment transparency.

## 11. Assessment Limitations

The assessment was conducted against a local academic prototype using synthetic data.

The results do not establish production-level security or resistance to all possible adversarial inputs.

Live LLM behavior may vary between executions.

Dependency advisory results represent reported vulnerabilities rather than demonstrated exploitation of every advisory.

The knowledge-base poisoning simulation used isolated or mocked retrieval contexts without deliberately corrupting the persistent application vector store.

System prompt leakage testing evaluated application-visible responses and did not establish complete resistance to disclosure of internal instructions.

No destructive denial-of-service testing was conducted.

## 12. Transition to Security Hardening

The completed baseline assessment establishes the reference against which subsequent security improvements will be evaluated.

The next phase will implement applicable and approved mitigations for the documented findings.

The original baseline results will remain preserved.

After hardening, relevant tests will be repeated, regression testing will be performed and remaining limitations will be documented.

Findings will only be marked as resolved when supported by appropriate implementation and retesting evidence.

## 13. Conclusion

The baseline assessment successfully evaluated all ten OWASP Web categories and all ten OWASP LLM categories.

Fourteen unique findings were documented, and all 233 automated baseline tests passed.

The application is ready to proceed to the controlled security hardening phase, subject to the mitigation review requirements of the course.
