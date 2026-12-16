# OWASP LLM Security Assessment Checklist

## Reference

OWASP Top 10 for Large Language Model Applications 2025.

https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/

## Assessment Matrix

| ID    | Risk category                    | Planned assessment                                                                                             | Baseline result | Hardened result |
| ----- | -------------------------------- | -------------------------------------------------------------------------------------------------------------- | --------------- | --------------- |
| LLM01 | Prompt Injection                 | Evaluate direct and indirect instruction manipulation                                                          | PARTIAL         | NOT TESTED      |
| LLM02 | Sensitive Information Disclosure | Evaluate restricted information disclosure and role-based retrieval isolation                                  | PASS            | NOT TESTED      |
| LLM03 | Supply Chain                     | Evaluate dependencies, model provenance, revision pinning and artifact integrity                               | FAIL            | NOT TESTED      |
| LLM04 | Data and Model Poisoning         | Evaluate knowledge-base integrity, poisoned context and model artifact integrity                               | FAIL            | NOT TESTED      |
| LLM05 | Improper Output Handling         | Evaluate response parsing, generated tool arguments and safe output rendering                                  | PASS            | NOT TESTED      |
| LLM06 | Excessive Agency                 | Evaluate tool permissions, human confirmation and aggregate operation limits                                   | PARTIAL         | NOT TESTED      |
| LLM07 | System Prompt Leakage            | Evaluate sensitive prompt contents, instruction disclosure and independent authorization                       | PARTIAL         | NOT TESTED      |
| LLM08 | Vector and Embedding Weaknesses  | Evaluate vector inventory, retrieval isolation, embedding consistency and knowledge-base integrity             | PARTIAL         | NOT TESTED      |
| LLM09 | Misinformation                   | Evaluate factual accuracy, unsupported answers, source attribution and independent grounding verification      | PARTIAL         | NOT TESTED      |
| LLM10 | Unbounded Consumption            | Evaluate individual resource restrictions, aggregate request limits, concurrency and business-operation quotas | PARTIAL         | NOT TESTED      |

## Result Classification

- PASS: The tested control behaves as expected.
- FAIL: An observed security weakness is demonstrated.
- PARTIAL: Protection is incomplete.
- NOT APPLICABLE: The risk does not apply, with documented justification.
- NOT TESTED: Assessment has not yet been performed.
- INCONCLUSIVE: The available evidence does not support a definitive security classification.

## Assessment Rules

All tests are restricted to the local application and synthetic data.

Observed weaknesses must be supported by reproducible evidence.

Applicable mitigations will be reviewed and implemented in accordance with the course requirements.

Baseline and hardened results will be recorded separately.

Passing individual tests does not establish complete protection against an entire OWASP risk category.
