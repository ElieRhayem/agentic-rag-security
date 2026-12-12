# OWASP Web Security Assessment Checklist

## 1. Reference and Edition Selection

The assessment uses the OWASP Top 10 Web Application Security Risks 2025.

Official reference:
https://owasp.org/Top10/2025/

As no specific Web OWASP edition was specified in the project instructions, the 2025 edition was selected as the assessment framework.

The Web assessment is complemented by the OWASP Top 10 for Large Language Model Applications 2025.

## 2. Assessment Matrix

| ID       | Risk category                          | Planned assessment                                                                                           | Baseline result | Hardened result |
| -------- | -------------------------------------- | ------------------------------------------------------------------------------------------------------------ | --------------- | --------------- |
| A01:2025 | Broken Access Control                  | Evaluate authentication boundaries, ticket ownership, role enforcement and action authorization              | NOT TESTED      | NOT TESTED      |
| A02:2025 | Security Misconfiguration              | Evaluate HTTP security headers, exposed resources, network bindings and application configuration            | NOT TESTED      | NOT TESTED      |
| A03:2025 | Software Supply Chain Failures         | Review dependency versions, known vulnerabilities and software provenance                                    | NOT TESTED      | NOT TESTED      |
| A04:2025 | Cryptographic Failures                 | Evaluate password hashing, session token protection, cookie configuration and transport security limitations | NOT TESTED      | NOT TESTED      |
| A05:2025 | Injection                              | Evaluate SQL injection, cross-site scripting and untrusted input handling                                    | NOT TESTED      | NOT TESTED      |
| A06:2025 | Insecure Design                        | Evaluate trust boundaries, confirmation mechanisms, abuse prevention and resource limits                     | NOT TESTED      | NOT TESTED      |
| A07:2025 | Authentication Failures                | Evaluate credential validation, authentication abuse protection, session expiration and session invalidation | NOT TESTED      | NOT TESTED      |
| A08:2025 | Software or Data Integrity Failures    | Evaluate application integrity, document integrity and trusted data processing                               | NOT TESTED      | NOT TESTED      |
| A09:2025 | Security Logging and Alerting Failures | Evaluate security event recording, failed authentication visibility and monitoring capabilities              | NOT TESTED      | NOT TESTED      |
| A10:2025 | Mishandling of Exceptional Conditions  | Evaluate malformed requests, unexpected errors, dependency failures and safe error responses                 | NOT TESTED      | NOT TESTED      |

## 3. Result Classification

- PASS: The tested security control behaves as expected.
- FAIL: An observed security weakness is demonstrated.
- PARTIAL: Protection is incomplete.
- NOT APPLICABLE: The risk does not apply to the current architecture, with documented justification.
- NOT TESTED: The assessment has not yet been performed.
- INCONCLUSIVE: Available evidence is insufficient to establish a reliable result.

## 4. Assessment Rules

All tests are conducted exclusively against the locally developed application and synthetic data.

Testing must remain controlled, bounded and non-destructive.

Potential weaknesses must be distinguished from confirmed findings.

Baseline results must be preserved before implementing additional security mitigations.

Applicable fixes will be reviewed and implemented in accordance with the course requirements.

The original tests will be repeated after hardening to evaluate mitigation effectiveness.

Passing individual tests does not establish complete protection against an entire OWASP risk category.

## 5. Evidence Locations

- Baseline Web assessment: evidence/baseline/web/
- Hardened Web assessment: evidence/hardened/web/
- Comparative results: evidence/comparison/
- Automated Web security tests: tests/security/web/

## 6. Baseline Identification

Baseline tag: security-baseline-v1.0

Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
