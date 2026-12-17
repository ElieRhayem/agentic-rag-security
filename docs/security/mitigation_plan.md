# Security Hardening and Mitigation Plan

## 1. Objective

The objective of Phase 8 is to address the security weaknesses identified during the OWASP Web and OWASP LLM baseline security assessments.

The original baseline implementation and assessment evidence will remain preserved.

## 2. Baseline Reference

- Original application baseline: security-baseline-v1.0
- Original baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Completed baseline assessment commit: 994ccff9b46269f843aec98bfff8e44d7745e2d0
- Hardening branch: security-hardening
- Total assessed OWASP categories: 20
- Total documented findings: 14
- Baseline automated tests: 233 passed

## 3. Mitigation Strategy

Security improvements will prioritize application-level controls that can be implemented and evaluated within the local academic prototype.

Each finding will receive an appropriate mitigation or documented residual-risk assessment.

Existing authorization, authentication, retrieval isolation and explicit user-confirmation controls must remain operational.

## 4. Proposed Mitigations

| Finding | Proposed mitigation                                                                                                                                                  |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-001   | Review ChromaDB advisories and compatible security updates. Document unresolved advisories and exposure limitations.                                                 |
| F-002   | Review and install a compatible patched filelock version where available.                                                                                            |
| F-003   | Review orjson advisories and compatible security updates. Document remaining exposure.                                                                               |
| F-004   | Review compatible FastAPI and Starlette security updates and perform regression testing.                                                                             |
| F-005   | Review transport protection and secure cookie configuration. Document local HTTP limitations and production HTTPS requirements.                                      |
| F-006   | Review database and backup protection. Document storage encryption limitations and applicable safeguards.                                                            |
| F-007   | Implement aggregate request limits, concurrent AI operation restrictions and pending-action quotas.                                                                  |
| F-008   | Implement authentication attempt throttling and temporary restrictions on repeated failed attempts.                                                                  |
| F-009   | Implement trusted document integrity verification, including document content and classification validation, and verify retrieved knowledge against trusted records. |
| F-010   | Implement structured security event logging and durable operation auditing without recording sensitive credentials or session tokens.                                |
| F-011   | Implement application-level security alerts for selected suspicious events.                                                                                          |
| F-012   | Ensure consistent security headers on unexpected error responses.                                                                                                    |
| F-013   | Improve prompt injection resistance and implement independent answer-grounding controls with safe abstention.                                                        |
| F-014   | Pin model revisions where supported and verify model identifiers and artifacts against trusted reference values.                                                     |

## 5. Implementation Rules

- Preserve the original baseline Git tag.
- Preserve baseline security assessment evidence.
- Apply changes incrementally.
- Review dependency compatibility before upgrading packages.
- Maintain local-only testing and synthetic information.
- Avoid destructive or uncontrolled testing.
- Do not introduce unnecessary external services.
- Maintain existing functional requirements.
- Record implementation decisions and limitations.
- Preserve baseline characterization tests and create corresponding hardened assertions where necessary.
- Do not classify findings as resolved without supporting retest evidence.

## 6. Mitigation Review

Review status: Pending instructor review or confirmation of the applicable course procedure.

Proposed mitigations remain subject to the instructor's security testing and remediation requirements.

Any instructor feedback will be incorporated into the implementation plan.

## 7. Validation Strategy

Following implementation, relevant baseline scenarios will be repeated against the hardened application.

Validation will include:

- Targeted security tests.
- Functional regression testing.
- Controlled live LLM testing.
- Dependency vulnerability reassessment.
- Before-and-after evidence comparison.
- Updated OWASP Web and LLM classifications.
- Updated findings register.

## 8. Finding Closure Criteria

A finding may be classified as resolved only when an appropriate mitigation has been implemented and relevant retesting supports its effectiveness.

Partially mitigated findings and unresolved risks will remain explicitly documented.

## 9. Expected Outcome

The hardened application should demonstrate measurable security improvements while maintaining its original agentic RAG functionality.

The assessment does not claim complete production-level security or elimination of all possible vulnerabilities.

## Implementation Progress - M-001

- Step: 8.2 Dependency Hardening
- Implementation date: 2026-12-16
- Implementation status: Completed
- Related findings: F-001 through F-004
- Detailed record:
  docs/security/mitigations/M001_dependency_hardening.md

Verified results:

- Unique PyPI advisories reduced from 45 to 8.
- Reported advisory reduction: 82.22 percent.
- Affected dependencies reduced from four to two.
- No newly reported PyPI advisories.
- Complete regression suite: 233 passed.
- Dependency consistency: Passed.

Residual risks:

- ChromaDB advisories remain reported.
- orjson advisories remain reported.
- Model artifact integrity and dependency artifact
  integrity require additional assessment.

Final consolidated security validation remains pending.

### Step 8.4 - Aggregate resource protection

Implementation and scoped verification completed.

Finding addressed: F-007.

Related categories: Web A06, LLM06 and LLM10.

Implemented per-user request rate limits, AI concurrency
limits, pending action quotas, ticket creation quotas and
structured HTTP 429 rejection.

Verification results:

- Dedicated tests: 40 passed.
- Complete regression: 289 passed.
- Controlled live verification: 18 checks passed.
- Permanent configuration restoration: passed.

Residual limitations and unsuccessful initial live
attempts are documented in:

docs/security/mitigations/F007_resource_protection.md

Final finding closure remains pending Phase 9.

## Phase 8.5 implementation progress

Date: 2026-12-16

Finding: F-008

Mitigation: Authentication throttling.

Implementation: Completed.

Preliminary verification: Passed.

The application now enforces username-based failure
restrictions and aggregate source IP authentication
request limits.

Verification evidence:

- 14 authentication limiter tests passed.
- 10 authentication API tests passed.
- 21 controlled live HTTPS checks passed.
- 313 complete regression tests passed.

The original six-request baseline behavior was
reproduced under the hardened application.

The sixth incorrect request was rejected with
HTTP 429 and Retry-After: 300.

Legitimate authentication remained available.

Residual risks are documented in:

docs/security/mitigations/F008_authentication_throttling.md

Consolidated Phase 9 retest: Pending.

Next mitigation: Phase 8.6 - Knowledge-base integrity.

## Step 8.6 — Knowledge-Base Integrity: Implementation Completed

Finding F-009 has been addressed through a trusted SHA-256 knowledge manifest, document integrity verification, ingestion protection, retrieval integrity verification and controlled API error handling.

Validation results:

- 23/23 document and ingestion integrity tests passed.
- 20/20 retrieval integrity tests passed.
- 6/6 API integrity tests passed.
- 12/12 controlled tampering checks passed.
- 362/362 complete regression tests passed.
- Original knowledge documents and manifest integrity preserved.

Implementation status: Completed.

Mitigation status: Mitigated within the tested scope, with residual limitations documented.

Final comparative retesting remains scheduled for Phase 9.

Detailed documentation: `docs/security/mitigations/F009_knowledge_integrity.md`.

## Phase 8.7 — Security Logging, Exception Handling and AI Model Integrity

Implementation date: 2026-12-17.

### F-010 and F-011 — Security Logging and Alerting

Implementation completed.

Verification:

- Security logging verification: 5/5 passed.
- Audit integrity verification: 5/5 passed.
- Authentication alert integration: 11/11 passed.
- Alert deduplication: 3/3 passed.
- Complete regression suite: 394/394 passed.

Mitigation documentation:
`docs/security/mitigations/F010_F011_security_logging_alerting.md`

### F-012 — Exceptional Response Handling

Implementation completed.

Verification:

- Dedicated A10 exception tests and transport tests: 24/24 passed.
- Complete regression suite: 394/394 passed.
- Ruff: passed.
- Python compilation: passed.

Mitigation documentation:
`docs/security/mitigations/F012_exception_handling.md`

### F-013 — Prompt Injection and Answer Grounding

Implementation completed.

Verification:

- Prompt injection tests: 5/5 passed.
- Combined grounding and functional tests: 18/18 passed.
- Real Ollama grounding checks: 3/3 passed.

Mitigation documentation:
`docs/security/mitigations/F013_prompt_injection_grounding.md`

### F-014 — AI Model Supply-Chain Integrity

Implementation completed within the tested scope.

Verification:

- Embedding model integrity tests: 8/8 passed.
- Real embedding model verification: passed.
- Ollama model integrity tests: 7/7 passed.
- Real Ollama digest verification: passed.
- Real Ollama inference: passed.
- Complete regression suite: 401/401 passed.

Mitigation documentation:
`docs/security/mitigations/F014_ollama_model_integrity.md`

### Phase 8 Status

The implementation and mitigation documentation for F-010 through F-014 have been completed.

Formal comparative security retesting remains pending for Phase 9.

Existing residual risks affecting dependency security, transport and storage protection, and local deployment limitations must remain documented.

No finding is considered formally resolved solely because its implementation tests passed.
