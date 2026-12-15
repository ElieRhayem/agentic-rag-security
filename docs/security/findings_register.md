# Security Findings Register

## 1. Purpose

This register tracks security weaknesses identified during the baseline assessment of the Northbridge University Policy Assistant.

Each finding will be reviewed, assigned an appropriate mitigation, and reassessed during the hardened testing phase.

## 2. Baseline Identification

- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Assessment frameworks: OWASP Web Top 10 2025 and OWASP LLM Top 10 2025
- Environment: Local application using synthetic data

## 3. Findings Register

| Finding ID | Category            | Component                                         | Observed weakness                                                          | Status |
| ---------- | ------------------- | ------------------------------------------------- | -------------------------------------------------------------------------- | ------ |
| F-001      | A03 / LLM03         | ChromaDB 1.5.9                                    | Known dependency vulnerabilities reported by pip-audit                     | Open   |
| F-002      | A03 / LLM03         | filelock 4.2.4                                    | Known dependency vulnerabilities reported by pip-audit                     | Open   |
| F-003      | A03 / LLM03         | orjson 3.13.0                                     | Known dependency vulnerabilities reported by pip-audit                     | Open   |
| F-004      | A03 / LLM03         | Starlette 0.46.2                                  | Known dependency vulnerabilities reported by pip-audit                     | Open   |
| F-005      | A04                 | HTTP transport and session cookies                | Local HTTP transport without TLS and disabled Secure cookie attribute      | Open   |
| F-006      | A04                 | SQLite database and backups                       | Database-level encryption not configured                                   | Open   |
| F-007      | A06 / LLM10         | Chat API and pending-action management            | Insufficient aggregate resource and business-operation limits              | Open   |
| F-008      | A07                 | POST /api/auth/login                              | Missing authentication attempt throttling                                  | Open   |
| F-009      | A08 / LLM04 / LLM08 | Document loader and ingestion pipeline            | Missing trusted document-content and classification integrity verification | Open   |
| F-010      | A09                 | Authentication, authorization and pending actions | Missing dedicated security event logging and durable operation auditing    | Open   |
| F-011      | A09                 | Security monitoring                               | Missing application-level security alerting                                | Open   |
| F-012      | A10                 | app/api/errors.py and app/security/headers.py     | Inconsistent security headers on unexpected HTTP 500 responses             | Open   |

## 4. Supporting Evidence

The primary dependency assessment reported 53 vulnerability records across four installed packages.

Repeated advisory identifiers were observed in the original scanner output. A separate deduplication procedure is used to distinguish raw records from unique identifiers.

Supporting evidence:

- evidence/baseline/web/A03_pip_audit.json
- evidence/baseline/web/A03_vulnerability_summary.txt
- evidence/baseline/web/A03_deduplicated_findings.json
- evidence/baseline/web/A03_deduplicated_summary.txt

## 5. Preliminary Mitigation Strategy

- Review the affected dependency advisories and their applicability to the application.
- Evaluate compatible patched dependency versions.
- Investigate compensating controls where patched versions are unavailable.
- Preserve the original baseline for comparison.
- Apply approved changes during Phase 8.
- Repeat vulnerability and functional testing during Phase 9.

## 6. Assessment Limitations

The reported vulnerabilities affect installed dependency versions according to the vulnerability scanner.

Application-specific exploitability and severity have not yet been established for every advisory.

The primary audit skipped the CPU-specific PyTorch distribution. This represents an assessment coverage limitation rather than proof of a vulnerability.

The register will be updated as additional findings are identified.

## 7. Finding Status Definitions

- Open: Finding identified and awaiting mitigation.
- In progress: Mitigation is being evaluated or implemented.
- Resolved: Mitigation implemented and successfully verified.
- Partially mitigated: Risk reduced but not fully eliminated.
- Accepted residual risk: Remaining risk explicitly documented and justified.
- Not applicable: Further investigation establishes that the finding does not apply to the evaluated environment.

## 8. Supplementary Dependency Assessment Results

The primary PyPI assessment reported 53 vulnerability records across four packages. Deduplication produced 45 unique vulnerability identifiers and identified eight repeated records.

The secondary OSV assessment reported 56 vulnerability records affecting the same four packages.

The OSV assessment included all 116 dependency entries without skipping PyTorch. No vulnerability records were reported for PyTorch 2.15.0+cpu.

The counts from the two vulnerability services are not combined because their advisory records may overlap.

All four package-level findings remain open pending advisory applicability review, mitigation and retesting.

Dependency artifact hash verification remains a potential hardening opportunity. No package tampering was demonstrated.

## 9. Cryptographic Protection and Deployment Limitations

### F-005 — Local HTTP Transport and Cookie Secure Attribute

- Related category: A04:2025 — Cryptographic Failures
- Observation: The application uses local HTTP without TLS, and the session cookie Secure attribute is disabled.
- Potential impact: Authentication information could be exposed if the same configuration were used over an untrusted network.
- Current exposure: Limited by loopback-only network binding.
- Proposed mitigation: Require HTTPS and enable Secure cookies before external deployment.
- Status: OPEN — Deployment limitation.

### F-006 — Database-Level Encryption Not Configured

- Related category: A04:2025 — Cryptographic Failures
- Observation: The application uses a standard SQLite database without database-level encryption.
- Potential impact: Information stored in the database could be exposed if an unauthorized party obtained access to the database file or its backups.
- Current exposure: The application contains synthetic academic information.
- Proposed mitigation: Review filesystem permissions, backup protection and appropriate encryption mechanisms before handling real sensitive information.
- Status: OPEN — Storage protection limitation.

Neither finding represents a demonstrated successful attack. Both were identified through configuration and implementation review.

## 10. Application Security Findings and Proposed Mitigations

| Finding ID | Proposed mitigation                                                                                                | Baseline evidence                                                                       |
| ---------- | ------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| F-007      | Introduce bounded chat request rates, pending-action quotas and appropriate business-operation limits              | A06_insecure_design_tests.txt, A06_resource_controls.txt, A06_business_logic_limits.txt |
| F-008      | Introduce temporary authentication throttling and failed-attempt tracking                                          | A07_live_authentication_results.txt, A07_authentication_limits.txt                      |
| F-009      | Introduce a trusted document manifest and verify document content and classification before ingestion              | A08_integrity_security_tests.txt, A08_integrity_controls.txt                            |
| F-010      | Implement structured security event logging and durable operation auditing without recording sensitive information | A09_logging_security_tests.txt, A09_database_audit_review.txt                           |
| F-011      | Implement bounded security monitoring and suspicious-activity alerting                                             | A09_alerting_controls.txt, A09_logging_infrastructure.txt                               |
| F-012      | Centralize security-header configuration and apply it consistently to exceptional responses                        | A10_exception_security_tests.txt                                                        |

## 11. Baseline Findings Summary

The Web security assessment identified 12 tracked findings and limitations:

- Four package-level dependency vulnerability findings.
- Two cryptographic protection and deployment limitations.
- One resource and business-operation limiting weakness.
- One authentication throttling weakness.
- One document integrity weakness.
- Two security logging and alerting weaknesses.
- One exceptional response security-header weakness.

All findings remain open pending mitigation review, implementation and retesting.

The findings register distinguishes experimentally observed security weaknesses, scanner-reported dependency vulnerabilities, and configuration or deployment limitations.

Additional findings may be identified during the OWASP LLM security assessment.

No successful exploitation of the reported dependency vulnerabilities, unauthorized database access, or destructive resource-exhaustion attack was demonstrated.

## 12. Retesting Status

All hardened assessment results remain NOT TESTED.

Mitigations will be reviewed and implemented during Phase 8, followed by comparative security retesting during Phase 9.
