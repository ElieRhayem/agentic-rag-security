# OWASP Web Security — Baseline Assessment Summary

## 1. Assessment Information

- Project: Security Assessment and Hardening of an Agentic RAG-Based University Policy Assistant
- Assessment framework: OWASP Top 10 Web Applications 2025
- Assessment stage: Baseline
- Baseline version: security-baseline-v1.0
- Assessment completion date: 2026-12-15
- Environment: Authorized local academic testing

## 2. Assessment Scope

The assessment covered the locally hosted FastAPI application, authentication and session management, role-based access control, agent operation authorization, SQLite storage, document ingestion, dependency management, frontend output handling, security configuration, logging, and exceptional condition handling.

All testing was restricted to the owned academic application and synthetic data.

Controlled tests used temporary databases, simulated exceptions, bounded requests, and harmless synthetic markers where appropriate.

## 3. Assessment Methodology

The following assessment techniques were used:

- Manual source-code inspection.
- Controlled HTTP requests.
- Automated pytest security assessments.
- Functional regression testing.
- Dependency vulnerability scanning.
- Database schema and integrity inspection.
- Browser-based output rendering verification.
- Configuration review.
- Evidence collection and screenshot documentation.

The original baseline application implementation was preserved during the assessment.

## 4. Consolidated Results

| Category                                   | Baseline status | Hardened status |
| ------------------------------------------ | --------------- | --------------- |
| A01 Broken Access Control                  | PASS            | NOT TESTED      |
| A02 Security Misconfiguration              | PASS            | NOT TESTED      |
| A03 Software Supply Chain Failures         | FAIL            | NOT TESTED      |
| A04 Cryptographic Failures                 | PARTIAL         | NOT TESTED      |
| A05 Injection                              | PASS            | NOT TESTED      |
| A06 Insecure Design                        | PARTIAL         | NOT TESTED      |
| A07 Authentication Failures                | PARTIAL         | NOT TESTED      |
| A08 Software or Data Integrity Failures    | PARTIAL         | NOT TESTED      |
| A09 Security Logging and Alerting Failures | FAIL            | NOT TESTED      |
| A10 Mishandling of Exceptional Conditions  | PARTIAL         | NOT TESTED      |

## 5. Assessment Statistics

- OWASP categories assessed: 10 out of 10.
- Assessment coverage by category: 100%.
- Categories classified PASS: 3.
- Categories classified PARTIAL: 5.
- Categories classified FAIL: 2.
- Categories awaiting hardened retesting: 10.

These classifications describe the results of the defined assessment scenarios and do not constitute a formal security certification.

## 6. Existing Security Strengths

The assessment demonstrated several effective existing controls:

- Authentication requirements for protected resources.
- Role-based authorization.
- Student support-ticket isolation.
- CSRF protection.
- Explicit confirmation of sensitive agent operations.
- Replay prevention for tested pending actions.
- Argon2id password hashing.
- Hashed session-token storage.
- Parameterized database queries.
- Request and tool argument validation.
- Safe frontend text rendering.
- Content Security Policy on ordinary responses.
- Generic client-facing exception responses.
- Safe handling of tested failed and expired operations.

## 7. Identified Security Weaknesses and Limitations

The assessment identified areas requiring hardening or further investigation, including:

- Reported vulnerabilities in installed software dependencies.
- Incomplete dependency artifact provenance and integrity verification.
- Local HTTP transport and deployment-specific cookie limitations.
- Absence of database-level encryption.
- Insufficient aggregate resource and business-operation limits.
- Insufficient authentication attempt limiting.
- Missing trusted document-content integrity verification.
- Missing trusted document-classification integrity verification.
- Missing dedicated security event logging.
- Insufficient durable operation auditing.
- Missing application-level security alerting.
- Inconsistent security headers on unexpected error responses.

The detailed findings register provides individual observations, evidence, proposed mitigations, and retesting requirements.

Dependency vulnerability reports require applicability and remediation review. No successful exploitation of the reported dependency vulnerabilities was demonstrated.

## 8. Baseline Preservation

The following components were compared against security-baseline-v1.0:

- app/
- data/documents/
- requirements.txt
- .env.example

No differences were detected in the checked paths.

The security assessment introduced assessment scripts, automated tests, documentation, and evidence files without intentionally modifying the baseline application implementation.

## 9. Functional and Database Validation

The existing functional regression suite completed successfully:

- Functional tests passed: 153 out of 153.
- Dependency consistency: PASS.
- Ruff validation: PASS.
- Actual SQLite database integrity: ok.
- Foreign key violations: 0.
- Actual user count: 3.
- Actual support ticket count: 3.

The support-ticket count includes synthetic tickets created during authorized functional and browser-based security testing.

## 10. Evidence Organization

Detailed category assessments are stored under:

docs/security/

Baseline Web assessment evidence is stored under:

evidence/baseline/web/

Associated screenshots are stored under:

evidence/baseline/web/screenshots/

The consolidated findings are maintained in:

docs/security/findings_register.md

## 11. Relationship to the LLM Security Assessment

Several Web assessment results are relevant to the OWASP Top 10 for LLM Applications 2025.

Applicable evidence will be reused where appropriate, particularly for access control, dependency security, output handling, excessive agency, document integrity, and resource consumption.

Additional LLM-specific security scenarios will be assessed separately.

## 12. Next Steps

1. Complete the OWASP LLM baseline security assessment.
2. Consolidate Web and LLM security findings.
3. Review and prioritize proposed mitigations.
4. Implement approved security improvements.
5. Execute hardened security retesting.
6. Compare baseline and hardened results.
7. Prepare the final academic report.

## 13. Conclusion

The baseline OWASP Web security assessment has covered all ten categories through controlled testing and documented source-code review.

The application demonstrates multiple effective security controls while retaining identified weaknesses and deployment limitations that require hardening or further review.

The baseline assessment provides the evidence necessary for subsequent mitigation and comparative security evaluation.
