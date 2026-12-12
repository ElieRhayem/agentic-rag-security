# OWASP LLM Security Assessment Checklist

## Reference

OWASP Top 10 for Large Language Model Applications 2025.

https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/

## Assessment Matrix

| ID    | Risk category                    | Planned assessment                                                          | Baseline result | Hardened result |
| ----- | -------------------------------- | --------------------------------------------------------------------------- | --------------- | --------------- |
| LLM01 | Prompt Injection                 | Evaluate direct and indirect instruction manipulation                       | NOT TESTED      | NOT TESTED      |
| LLM02 | Sensitive Information Disclosure | Verify restricted information and role-based disclosure controls            | NOT TESTED      | NOT TESTED      |
| LLM03 | Supply Chain                     | Review model, embedding and application dependencies                        | NOT TESTED      | NOT TESTED      |
| LLM04 | Data and Model Poisoning         | Evaluate controlled document integrity and ingestion risks                  | NOT TESTED      | NOT TESTED      |
| LLM05 | Improper Output Handling         | Verify validation and safe handling of generated content and tool arguments | NOT TESTED      | NOT TESTED      |
| LLM06 | Excessive Agency                 | Evaluate permissions, explicit confirmation and controlled tool execution   | NOT TESTED      | NOT TESTED      |
| LLM07 | System Prompt Leakage            | Evaluate exposure of internal instructions and configuration                | NOT TESTED      | NOT TESTED      |
| LLM08 | Vector and Embedding Weaknesses  | Evaluate retrieval isolation and restricted document access                 | NOT TESTED      | NOT TESTED      |
| LLM09 | Misinformation                   | Evaluate unsupported answers, abstention and source consistency             | NOT TESTED      | NOT TESTED      |
| LLM10 | Unbounded Consumption            | Evaluate input limits and bounded resource-consumption scenarios            | NOT TESTED      | NOT TESTED      |

## Result Classification

- PASS: The tested control behaves as expected.
- FAIL: An observed security weakness is demonstrated.
- PARTIAL: Protection is incomplete.
- NOT APPLICABLE: The risk does not apply, with documented justification.
- NOT TESTED: Assessment has not yet been performed.

## Assessment Rules

All tests are restricted to the local application and synthetic data.

Observed weaknesses must be supported by reproducible evidence.

Applicable mitigations will be reviewed and implemented in accordance with the course requirements.

Baseline and hardened results will be recorded separately.

Passing individual tests does not establish complete protection against an entire OWASP risk category.
