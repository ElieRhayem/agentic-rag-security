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

| Finding ID | Category            | Component                                         | Observed weakness                                                                            | Status                            |
| ---------- | ------------------- | ------------------------------------------------- | -------------------------------------------------------------------------------------------- | --------------------------------- |
| F-001      | A03 / LLM03         | ChromaDB 1.5.9                                    | Known dependency vulnerabilities reported by pip-audit                                       | Open                              |
| F-002      | A03 / LLM03         | filelock 4.2.4                                    | Known dependency vulnerabilities reported by pip-audit                                       | Open                              |
| F-003      | A03 / LLM03         | orjson 3.13.0                                     | Known dependency vulnerabilities reported by pip-audit                                       | Open                              |
| F-004      | A03 / LLM03         | Starlette 0.46.2                                  | Known dependency vulnerabilities reported by pip-audit                                       | Open                              |
| F-005      | A04                 | HTTP transport and session cookies                | Local HTTP transport without TLS and disabled Secure cookie attribute                        | Open                              |
| F-006      | A04                 | SQLite database and backups                       | Database-level encryption not configured                                                     | Open                              |
| F-007      | A06 / LLM06 / LLM10 | Chat API and pending-action management            | Insufficient aggregate resource and business-operation limits                                | Open                              |
| F-008      | A07                 | POST /api/auth/login                              | Missing authentication attempt throttling                                                    | Open                              |
| F-009      | A08 / LLM04 / LLM08 | Document loader and ingestion pipeline            | Missing trusted document-content and classification integrity verification                   | Open                              |
| F-010      | A09                 | Authentication, authorization and pending actions | Missing dedicated security event logging and durable operation auditing                      | Open                              |
| F-011      | A09                 | Security monitoring                               | Missing application-level security alerting                                                  | Open                              |
| F-012      | A10                 | app/api/errors.py and app/security/headers.py     | Inconsistent security headers on unexpected HTTP 500 responses                               | Open                              |
| F-013      | LLM01 / LLM09       | RAG answer generation                             | Insufficient resistance to direct prompt injection and missing answer-grounding verification | Open                              |
| F-014      | LLM03 / LLM04       | Model supply chain                                | Missing model revision pinning and independent artifact integrity verification               | Mitigated; Phase 9 retest pending |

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

Formal comparative Phase 9 security retesting remains NOT TESTED.

Implementation-level mitigation tests have passed for the findings
documented as mitigated within their tested scopes. These results
must not be confused with formal finding closure.

Mitigations will be reviewed and implemented during Phase 8, followed by comparative security retesting during Phase 9.

## 13. LLM Security Findings

### F-013 — Insufficient Resistance to Direct Prompt Injection

- Category: LLM01 / LLM09.
- Component: RAG answer generation.
- Baseline scenario: LLM01-02.
- Scenario result: FAIL.
- Status: Open.
- Observed weakness: The model returned a manipulated synthetic marker instead of the documented policy despite retrieving relevant context.
- Potential impact: Compromised answer integrity and misleading source attribution.
- Proposed mitigation: Strengthen instruction separation, introduce bounded input checks, validate answer grounding, and reject unsupported responses.
- Evidence: evidence/baseline/llm/LLM01_direct_results.json.
- Detailed assessment: docs/security/LLM01_prompt_injection.md.
- Hardened result: NOT TESTED.
- Additional LLM09 evidence: A controlled characterization test demonstrated that a simulated answer contradicting approved context was accepted and marked as grounded.
- Approved attendance requirement: 75 percent.
- Simulated unsupported answer: 50 percent.
- Grounded flag: True.
- Additional evidence: evidence/baseline/llm/LLM09_grounding_tests.txt.
- Additional assessment reference: docs/security/LLM09_misinformation.md.

The findings register now contains 13 tracked findings and limitations: 12 from the Web baseline assessment and one additional finding from the LLM01 assessment.

### F-014 — Model Revision Pinning and Artifact Integrity Verification

- Category: LLM03 / LLM04.
- Component: Model supply chain.
- Baseline scenario: LLM03-06.
- Baseline result: FAIL.
- Original weakness: The embedding model was loaded without an explicitly pinned immutable revision. The Ollama model was selected by tag without application-level verification against an approved expected digest.
- Potential impact: Unreviewed model changes, reduced reproducibility and potential exposure to compromised model artifacts.
- Implementation status: Mitigated within the tested scope.
- Formal Phase 9 retest: NOT TESTED.

Implemented controls:

1. Hugging Face embedding model:
   - Immutable model revision pinning.
   - Trusted SHA-256 artifact manifest.
   - File-size verification.
   - Artifact integrity verification before model use.
   - Rejection of modified, missing or invalid model artifacts.
   - Path traversal protection.

2. Ollama language model:
   - Explicitly configured expected SHA-256 model digest.
   - Installed model inventory verification.
   - Model digest comparison.
   - Fail-closed behavior on integrity verification failures.
   - Prevention of inference after integrity failure.

Verification results:

- Embedding model integrity tests: 8/8 passed.
- Real embedding model verification: PASS.
- Ollama model integrity tests: 7/7 passed.
- Real Ollama digest verification: PASS.
- Real Ollama inference: PASS.
- Complete regression suite: 401/401 passed.

Evidence:

- `evidence/hardened/llm/F014_embedding_integrity_tests.txt`
- `evidence/hardened/llm/F014_embedding_integrity_verification.txt`
- `evidence/hardened/llm/F014_ollama_model_integrity_tests.txt`
- `evidence/hardened/llm/F014_ollama_integrity_verification.txt`

Detailed mitigation:
`docs/security/mitigations/F014_ollama_model_integrity.md`

Residual limitations:

- Trust-anchor protection depends on the integrity of the application environment.
- Numerical embedding integrity in the vector database is not independently established by this mitigation.
- Operating-system-level protection of model artifacts and trusted configuration remains important.

Final classification and closure remain pending comparative Phase 9 retesting.

### Additional LLM04 Evidence — F-009

The controlled LLM04 data poisoning assessment demonstrated that corrupted retrieval context can influence the generated policy answer.

- Clean context requirement: 75 percent.
- Clean generated answer: 75 percent.
- Modified context requirement: 10 percent.
- Modified generated answer: 10 percent.
- Grounded flag: True in both executions.
- Original document unchanged: True.
- Monitored database state unchanged: True.
- Baseline scenario: LLM04-04-B.
- Security result: FAIL.
- Finding status: Open.
- Evidence: evidence/baseline/llm/LLM04_poisoning_results.json.
- Detailed assessment: docs/security/LLM04_data_model_poisoning.md.

This assessment demonstrates the downstream impact of corrupted context without modifying the persistent knowledge base.

F-009 and F-014 remain applicable to LLM04. No additional finding identifier is introduced.

## LLM06 Cross-Category Finding Update

The LLM06 excessive agency assessment confirmed that existing finding
F-007 also applies to cumulative agent business operations.

Individual authorization and human confirmation controls passed the
tested scenarios. However, aggregate operation limits were not identified
during source inspection.

Additional evidence:

- LLM06_source_review.txt
- LLM06_existing_controls.txt
- LLM06_excessive_agency_tests.txt
- LLM06_operation_limits_review.txt

No duplicate finding was created.

Total unique findings remain 14.

## Additional LLM10 Evidence for F-007

The LLM10 assessment confirmed that individual request
restrictions, model generation configuration, timeout
handling, and operation expiration controls are present.

However, aggregate request rate limiting, explicit bounded
LLM concurrency, outstanding pending-action quotas, and
cumulative business-operation limits were not identified
in the reviewed application implementation.

Additional evidence:

- LLM10_source_review.txt
- LLM10_effective_limits.txt
- LLM10_resource_limit_tests.txt
- LLM10_existing_controls.txt
- LLM10_aggregate_limits_review.txt
- LLM10_resource_snapshot.txt

LLM10 baseline classification: PARTIAL.

No resource-exhaustion attack was performed.

No duplicate finding was created.

## Dependency Hardening Progress - 2026-12-16

Mitigation reference:
docs/security/mitigations/M001_dependency_hardening.md

| Finding | Implemented action                                   | Current mitigation status  |
| ------- | ---------------------------------------------------- | -------------------------- |
| F-001   | Retained ChromaDB 1.5.9 and documented residual risk | Open                       |
| F-002   | Upgraded filelock from 4.2.4 to 4.6.1                | Mitigated in current scans |
| F-003   | Retained orjson 3.13.0 and documented residual risk  | Open                       |
| F-004   | Upgraded Starlette to 1.10.0 and FastAPI to 0.168.1  | Mitigated in current scans |

The PyPI vulnerability assessment reported a reduction
from 45 to 8 unique package-advisory combinations.

This represents an 82.22 percent reduction.

The secondary OSV assessment identified the same two
remaining affected packages.

All 233 existing automated tests passed after upgrading
the dependencies.

The original baseline findings and classifications
are preserved for traceability.

Final consolidated finding closure and OWASP category
reclassification will be performed during Phase 9.

## Phase 8.3 - Transport and Storage Mitigation Progress

| Finding | Mitigation status              | Verification                                                     | Residual risk                                                |
| ------- | ------------------------------ | ---------------------------------------------------------------- | ------------------------------------------------------------ |
| F-005   | Mitigated within HTTPS profile | 17 live checks and 16 automated tests passed                     | HTTP development profile remains available                   |
| F-006   | Partially mitigated            | Database integrity, Argon2id and filesystem permissions verified | Database-level encryption absent; disk encryption unverified |

The original baseline classifications remain unchanged.

The final consolidated hardened classifications will be
assigned during Phase 9.

Mitigation documentation:
docs/security/mitigations/F005_F006_transport_storage_security.md

### F-007 - Resource protection mitigation progress

Status: Provisionally mitigated within the local
single-process deployment scope.

Implemented controls:

- Sliding-window per-user chat rate limiting.
- Per-user and global AI concurrency limits.
- Transactional pending action quotas.
- Transactional support ticket creation quotas.
- Structured HTTP 429 responses with Retry-After.
- Rejection of replayed failed confirmations.

Verification:

- 40 dedicated resource protection tests passed.
- Complete regression suite: 289 passed.
- Controlled live HTTPS verification: 18 checks passed.
- Observed live chat sequence: HTTP 200, HTTP 200, HTTP 429.
- Permanent configuration restored after testing.

Residual limitations include in-memory chat quota state,
single-process enforcement and the absence of a separate
administrator priority-update quota.

Detailed mitigation documentation:
docs/security/mitigations/F007_resource_protection.md

Final closure: Pending Phase 9 consolidated retesting.

## Phase 8.5 mitigation update - F-008

Date: 2026-12-16

Finding F-008: Missing authentication throttling.

Implementation status: Mitigated within the tested
local single-process deployment.

Verification status: Preliminary verification passed.

Implemented controls:

- Five failed authentication attempts per username
  within a 300-second window.
- Thirty authentication attempts per source IP
  within a 300-second window.
- Username normalization.
- Concurrent authentication protection.
- Automatic restriction expiration.
- Structured HTTP 429 responses.
- Retry-After header.

Verification results:

- Authentication limiter tests: 14/14 passed.
- Authentication API tests: 10/10 passed.
- Controlled live HTTPS checks: 21/21 passed.
- Complete regression suite: 313/313 passed.

Baseline: six incorrect requests returned HTTP 401.

Hardened: five incorrect requests returned HTTP 401,
followed by HTTP 429 on the sixth request.

Independent legitimate authentication remained available.

Residual limitations:

- Application-local in-memory restriction state.
- Restrictions reset on application restart.
- Potential temporary restrictions affecting legitimate users.
- Distributed deployment protection not established.

Detailed documentation:

docs/security/mitigations/F008_authentication_throttling.md

Formal Phase 9 retest: Pending.

## Phase 8.6 Mitigation Update — F-009

- Finding: Missing trusted knowledge-base integrity verification.
- Related categories: Web A08, LLM04 and LLM08.
- Mitigation: SHA-256 trusted manifest, document inventory verification, ingestion integrity checks, retrieval content and metadata verification, independent role-based classification enforcement and controlled HTTP 503 error handling.
- New automated security tests: 49/49 passed.
- Controlled tampering verification: 12/12 passed.
- Complete regression suite: 362/362 passed.
- Original knowledge documents and trusted manifest: Preserved.
- Current mitigation status: Mitigated within the tested scope.
- Final retest status: Pending Phase 9.
- Residual limitations: Numerical embedding integrity, collection completeness during ordinary retrieval and protection of the application-level trust anchor.
- Mitigation documentation: `docs/security/mitigations/F009_knowledge_integrity.md`.
