# Agentic RAG Security Assessment

## Project Title

Security Assessment and Hardening of an Agentic RAG-Based University Policy Assistant

## Academic Context

- Degree: Master's in Artificial Intelligence
- Course: AI in Cybersecurity
- Project Type: Type 2 - RAG or DAG Embedding Testing

## Objective

Develop a lightweight agentic Retrieval-Augmented Generation
application and evaluate its security using the OWASP Web Top 10
and OWASP Top 10 for LLM Applications.

The project includes vulnerability identification, risk assessment,
security mitigation, and before-and-after validation.

## Testing Scope

All security testing is restricted to the locally developed
application and explicitly authorized testing environments.

Only synthetic university documents and fictional user data
are used.

## Technology Stack

- Python 3.11
- FastAPI
- ChromaDB (planned)
- Sentence Transformers (planned)
- SQLite
- Kali Linux
- OWASP ZAP
- Pytest
- Git

## Project Status

Under development.

## Security Assessment Methodology

1. Establish a functional application baseline.
2. Define the authorized testing scope.
3. Evaluate OWASP Web and LLM security categories.
4. Document observed weaknesses and supporting evidence.
5. Apply approved security mitigations.
6. Retest and compare results.
7. Document residual risks and conclusions.

## Phase 3 — Local LLM Integration and Agentic Functionality

The University Policy Assistant integrates a locally hosted Qwen3:4B language model through Ollama. The application communicates with Ollama using its REST API, eliminating the dependency on external paid LLM APIs.

### LLM Configuration

| Parameter                | Value                  |
| ------------------------ | ---------------------- |
| Provider                 | Ollama                 |
| Model                    | qwen3:4b               |
| API endpoint             | http://127.0.0.1:11434 |
| Temperature              | 0.0                    |
| Context window           | 4096 tokens            |
| Maximum generated tokens | 512                    |
| Request timeout          | 180 seconds            |
| Model keep-alive         | 10 minutes             |

### Agentic Capabilities

The system supports:

- University policy question answering using retrieved document context.
- Source identification and citation.
- Role-based retrieval of public and restricted documents.
- Support ticket creation for students and administrators.
- Support ticket priority modification for administrators.
- Human confirmation proposals before support operations.
- Backend tool authorization and argument validation.

Support tickets are stored in a local SQLite database. All university policies, user identities and administrative information are synthetic and intended exclusively for academic testing.

### Preliminary Security Controls

The current implementation includes:

- Role-based document retrieval.
- Role-based tool authorization.
- Tool allowlisting.
- Pydantic argument validation.
- Parameterized SQLite queries.
- User input length restrictions.
- Rejection of incomplete LLM responses.
- Filtering of observed LLM reasoning markers.
- Abstention when sufficiently relevant document context is unavailable.
- Separation of action proposals from tool execution.

These controls constitute the initial implementation and will be evaluated during the formal OWASP Web and LLM security assessments.

Authentication, session management and server-side confirmation enforcement will be implemented in the web application phase.

### Running the Application Components

Start Ollama and download the required model:

```powershell
ollama pull qwen3:4b
```

Initialize the vector store and SQLite database:

```powershell
python -m scripts.ingest_documents
python -m scripts.initialize_database
```

Run the integration tests:

```powershell
python -m scripts.test_ollama
python -m scripts.test_rag_answer
python -m scripts.test_agent
```

Run the automated functional test suite:

```powershell
python -m pytest tests/functional -v
```

Verify code quality and dependency consistency:

```powershell
python -m ruff check app scripts tests
python -m pip check
```

Functional validation evidence is available in `evidence/functional/`.

The automated tests include mocked LLM responses and temporary SQLite databases to provide repeatable validation without modifying the application database.

## Phase 4 — Web Application Implementation

Phase 4 extends the agentic RAG system into a complete browser-based university policy assistant using FastAPI, HTML, CSS, JavaScript, and SQLite.

### Implemented Features

- Authenticated student and administrator accounts.
- Argon2id password hashing.
- Server-side session management with expiration.
- HttpOnly and SameSite session cookies.
- CSRF protection for authenticated state-changing operations.
- Role-based document retrieval.
- Public and restricted university policy documents.
- AI-generated answers with source references.
- Agentic support-ticket creation.
- Administrator-only ticket priority modification.
- Explicit user confirmation before agentic operations are executed.
- Server-side action validation and cancellation.
- Support-ticket ownership enforcement.
- Security response headers and generic error handling.
- Automated functional and integration testing.

### Application Architecture

The browser communicates with the FastAPI backend through REST API endpoints.

Authenticated requests are associated with server-side user sessions. The backend determines user identity and permissions rather than trusting identity or role information supplied by the client.

The agentic RAG component uses ChromaDB, Sentence Transformers, and the locally hosted Ollama model to retrieve relevant university policies and generate answers.

Agentic operations require explicit confirmation before execution. SQLite provides persistent storage for users, sessions, pending actions, and support tickets.

### Synthetic User Accounts

| Username | Role          |
| -------- | ------------- |
| student1 | Student       |
| student2 | Student       |
| admin    | Administrator |

All accounts and university documents are synthetic and intended exclusively for academic security testing.

Passwords are configured locally during account initialization and are not stored in the repository.

### Application Initialization

Activate the Python virtual environment and ensure that Ollama is installed and the configured model is available.

Initialize the document collection:

```powershell
python -m scripts.ingest_documents
```

Initialize the application database:

```powershell
python -m scripts.initialize_database
```

Initialize the synthetic user accounts:

```powershell
python -m scripts.initialize_users
```

Start the web application:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-server-header
```

Access the application at:

http://127.0.0.1:8000

The application is intentionally restricted to a local testing environment.

### Automated Testing

Execute the complete functional regression suite:

```powershell
python -m pytest tests/functional -v
```

Execute code quality and dependency consistency checks:

```powershell
python -m ruff check app scripts tests
python -m pip check
```

### Phase 4 Validation Results

| Test category                    |  Passed |   Total |
| -------------------------------- | ------: | ------: |
| RAG, LLM, agent and ticket tests |      92 |      92 |
| Web authentication tests         |      15 |      15 |
| Web API tests                    |      24 |      24 |
| Frontend tests                   |      22 |      22 |
| **Total**                        | **153** | **153** |

The complete functional regression suite achieved a 100% test success rate.

Manual browser-based testing was also conducted using the local Ollama model. Eighteen screenshots were collected as functional evidence.

Detailed validation results and known limitations are documented in:

- `docs/phase4_validation.md`
- `evidence/functional/`
- `evidence/functional/screenshots/`

### Security Assessment Baseline

The completed Phase 4 application constitutes the initial implementation for the subsequent controlled security assessment.

Existing functional tests verify expected application behavior and selected security controls. They do not establish that the application is free from vulnerabilities.

The subsequent assessment will evaluate applicable OWASP Web and OWASP LLM security risks, document observed weaknesses, implement appropriate mitigations, and compare the results before and after hardening.

All security testing is restricted to the locally hosted application, synthetic data, and explicitly authorized resources.

## Phase 5 — Security Testing Environment

Phase 5 establishes the controlled testing environment for the formal Web and LLM security assessments.

### Assessment Frameworks

- OWASP Top 10 Web Application Security Risks 2025.
- OWASP Top 10 for Large Language Model Applications 2025.

### Preparation Completed

- Original application baseline preserved using Git.
- Local SQLite and ChromaDB snapshots created.
- Snapshot integrity manifest generated.
- Testing scope and safety rules documented.
- Application attack surface identified.
- Separate dependency security assessment environment prepared.
- Web and LLM assessment checklists established.
- Security test record template prepared.
- Local application and Ollama availability verified.
- All 153 functional regression tests passed.

### Baseline Reference

- Tag: security-baseline-v1.0
- Commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f

### Documentation and Evidence

- docs/security/testing_scope.md
- docs/security/attack_surface.md
- docs/security/owasp_web_checklist.md
- docs/security/owasp_llm_checklist.md
- docs/security/test_record_template.md
- docs/phase5_validation.md
- evidence/setup/

The application is ready for controlled security testing. Successful preparation and functional validation do not establish complete application security.

## Phase 6 — OWASP Web Security Baseline Assessment

The application was assessed against all ten categories of the OWASP Top 10 Web Application Security Risks 2025.

The assessment combined controlled HTTP testing, automated security tests, source-code inspection, dependency vulnerability scanning, browser-based verification, and database integrity checks.

### Baseline Assessment Results

| Classification | Categories |
| -------------- | ---------: |
| PASS           |          3 |
| PARTIAL        |          5 |
| FAIL           |          2 |
| Total assessed |         10 |

### Validation Results

- Functional regression tests: 153 passed.
- Dedicated Web security tests: 35 executed successfully.
- Combined automated test suite: 188 passed.
- Combined test duration: 30.30 seconds.
- Dependency consistency: PASS.
- Ruff validation: PASS.
- Database integrity: PASS.
- Foreign key violations: 0.
- Original baseline implementation: Preserved.

Successful execution of security assessment tests does not imply that every evaluated security control passed.

### Findings and Evidence

The baseline Web assessment tracks 12 security findings and limitations, including dependency vulnerability reports, document integrity weaknesses, authentication throttling limitations, insufficient security logging, resource limiting weaknesses, and inconsistent exceptional response security headers.

The detailed assessment documents, findings register, and consolidated summary are available in docs/security/.

Baseline evidence is available in evidence/baseline/web/.

### Reproducing the Automated Assessment

```bash
python -m pytest tests/functional tests/security/web -v
python -m pip check
python -m ruff check app scripts tests
```

### Project Status

- Phase 1 — Environment preparation: Completed.
- Phase 2 — RAG implementation: Completed.
- Phase 3 — Agentic implementation: Completed.
- Phase 4 — Web application implementation: Completed.
- Phase 5 — Security assessment preparation: Completed.
- Phase 6 — OWASP Web security baseline assessment: Completed.
- Phase 7 — OWASP LLM security baseline assessment: Completed.
- Phase 8 — Security hardening: Implementation completed.
- Phase 9 - Hardened security retesting: Completed. Remaining Phase 9.5 dependency investigation intentionally excluded.
- Phase 10 - Final report and submission: Pending.

## Phase 7 — OWASP LLM Security Assessment

The baseline application was assessed against all ten
OWASP Top 10 for Large Language Model Applications 2025
risk categories.

The assessment included controlled live LLM testing,
source-code inspection, automated security tests,
model supply-chain review, retrieval isolation,
agent authorization and resource-limit evaluation.

### Baseline LLM Results

- PASS: 2 categories.
- PARTIAL: 6 categories.
- FAIL: 2 categories.
- Total assessed: 10 categories.

### Combined Security Assessment

- OWASP Web categories assessed: 10.
- OWASP LLM categories assessed: 10.
- Total categories assessed: 20.
- PASS: 5.
- PARTIAL: 11.
- FAIL: 4.
- Unique security findings: 14.

### Automated Baseline Validation

- Functional tests: 153 passed.
- Web security tests: 35 passed.
- LLM security tests: 45 passed.
- Total: 233 passed.
- Failed tests: 0.

The original baseline implementation remains preserved
under the security-baseline-v1.0 Git tag.

Passing characterization tests may confirm the existence
of documented security weaknesses.

### Assessment Documentation

- `docs/security/owasp_llm_checklist.md`
- `docs/security/llm_baseline_assessment_summary.md`
- `docs/security/findings_register.md`
- `docs/phase7_validation.md`
- `evidence/baseline/llm/`
- `tests/security/llm/`

### Next Phase

Phase 8 — Security Hardening.

Applicable security mitigations will be implemented
and subsequently evaluated against the preserved
baseline assessment results.

### Dependency Security Hardening

Controlled dependency upgrades were implemented during
the security hardening phase.

The PyPI vulnerability assessment reported a reduction
from 45 to 8 unique package-advisory combinations
(82.22 percent reduction).

The complete existing regression suite passed with
233 successful tests after the upgrades.

Remaining dependency advisories are documented as
residual risks.

Detailed mitigation record:
[Dependency Security Hardening](docs/security/mitigations/M001_dependency_hardening.md)

### Phase 8.3 - Transport and Storage Security

The application supports a dedicated local HTTPS profile
with TLS encryption, certificate verification, automatic
Secure cookie enforcement, HTTPS request enforcement and
profile-specific origin validation.

To generate the local development certificate, execute:

    .venv\security-tools\Scripts\python.exe -m scripts.generate_local_certificate

To launch the hardened HTTPS profile, execute:

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_https.ps1

The hardened application is available at:

https://127.0.0.1:8000

The certificate is self-signed and intended only for
controlled local testing. Clients must explicitly trust
the certificate rather than disable certificate verification.

Validation results:

- 17/17 live authenticated HTTPS security checks passed.
- 16/16 dedicated transport security tests passed.
- 249/249 complete automated regression tests passed.
- Database integrity and filesystem permissions verified.
- Ruff and dependency consistency checks passed.

Finding F-005 is mitigated within the HTTPS profile.

Finding F-006 retains residual risk because database-level
encryption is not implemented.

The formal consolidated security retest will be completed
during Phase 9.

Detailed documentation:

docs/security/mitigations/F005_F006_transport_storage_security.md

### Aggregate resource protection

The hardened application enforces configurable limits
on authenticated AI requests and business operations.

| Control                         | Default       |
| ------------------------------- | ------------- |
| Chat requests per user          | 10 per minute |
| Concurrent AI requests per user | 1             |
| Concurrent AI requests globally | 2             |
| Active pending actions per user | 3             |
| Ticket creations per user       | 10 per hour   |

Resource quota violations return HTTP 429 with a
Retry-After header.

The chat limiter is designed for the local single-process
deployment. Database-backed business-operation quotas
use transactional enforcement.

Resource protection tests:

```powershell
python -m pytest tests/security/hardened/test_resource_limits.py -v
python -m pytest tests/security/hardened/test_pending_action_quota.py -v
python -m pytest tests/security/hardened/test_ticket_creation_quota.py -v
python -m pytest tests/security/hardened/test_resource_api.py -v
```

Controlled live verification uses the hardened HTTPS
profile and temporary process-level rate limits.

Validation results:

- 40 dedicated resource protection tests passed.
- 18 controlled live HTTPS checks passed.
- 289 complete automated regression tests passed.
- Permanent resource configuration restored.

Detailed procedure, evidence and limitations:

docs/security/mitigations/F007_resource_protection.md

### Authentication throttling

The hardened application enforces configurable
authentication attempt restrictions.

| Control                               | Default     |
| ------------------------------------- | ----------- |
| Failed attempts per username          | 5           |
| Username restriction window           | 300 seconds |
| Authentication attempts per source IP | 30          |
| Source IP restriction window          | 300 seconds |

Requests exceeding authentication restrictions
receive HTTP 429 with a Retry-After header.

The limiter uses application-local in-memory state
and is intended for the local single-process deployment.

Dedicated automated authentication tests:

    python -m pytest tests/security/hardened/test_authentication_limits.py -v
    python -m pytest tests/security/hardened/test_authentication_api.py -v

Controlled live verification, with the HTTPS
application running:

    python -m scripts.test_live_authentication_limits

Validation results:

- 24 dedicated authentication security tests passed.
- 21 controlled live HTTPS checks passed.
- 313 complete automated regression tests passed.

Finding F-008 is provisionally mitigated within
the tested deployment scope.

Detailed documentation:

docs/security/mitigations/F008_authentication_throttling.md

Latest validated regression suite: 401 passing tests.

## Phase 8.6 — Knowledge-Base Integrity Hardening

The hardened application verifies approved knowledge documents and retrieved chunks against a trusted SHA-256 integrity manifest.

Security controls include:

- Trusted document and chunk inventory verification.
- Detection of unauthorized document content and classification modifications.
- Rejection of modified, missing, duplicate or unknown ingestion chunks.
- Independent verification of retrieved chunk content and metadata.
- Independent enforcement of restricted document classifications.
- Controlled HTTP 503 responses following knowledge integrity violations.

Validation results:

| Validation                             |         Result |
| -------------------------------------- | -------------: |
| New knowledge integrity security tests |   49/49 passed |
| Controlled tampering verification      |   12/12 passed |
| Complete automated regression suite    | 362/362 passed |

The original knowledge base remains unchanged.

Detailed mitigation documentation is available in `docs/security/mitigations/F009_knowledge_integrity.md`.

Embedding model artifact integrity is now verified through F-014.
Numerical integrity of stored embedding vectors and application
trust-anchor protection remain documented limitations.
Final comparative security retesting was completed during Phase 9. See the Phase 9 evidence and final comparative assessment.

## Phase 8.7 — Security Logging, Exception Handling and Model Supply-Chain Integrity

The final Phase 8 implementation addressed findings F-010 through F-014.

Implemented security controls include:

- Structured security event logging and persistent audit protection.
- Application-level security alert generation and duplicate-alert suppression.
- Consistent exceptional-response security handling.
- Prompt injection defenses and answer-grounding verification.
- Hugging Face embedding model revision pinning and SHA-256 artifact verification.
- Ollama model digest verification and fail-closed inference protection.

Verification results:

| Verification                                  |    Result |
| --------------------------------------------- | --------: |
| F-010/F-011 logging and auditing              | 5/5 + 5/5 |
| F-011 authentication alert integration        |     11/11 |
| F-011 alert deduplication                     |       3/3 |
| F-012 exception handling                      |       6/6 |
| F-013 prompt injection                        |       5/5 |
| F-013 combined grounding and functional tests |     18/18 |
| F-013 real-model grounding                    |       3/3 |
| F-014 embedding integrity                     |       8/8 |
| F-014 Ollama integrity                        |       7/7 |

Latest complete regression suite: 401 tests passed.

Ruff and Python compilation checks also passed.

Detailed mitigation documentation is available under:

`docs/security/mitigations/`

Formal comparative Phase 9 retesting has been completed. The remaining Phase 9.5 dependency investigation was intentionally excluded.

## Next Phase

Phase 10 - Final Report and Submission.

Phase 9 comparative security assessment is completed.
The remaining Phase 9.5 dependency investigation was intentionally excluded.

The final report will document:
- Original security baseline assessment.
- Security vulnerabilities and identified findings.
- Implemented security mitigations.
- Hardened application verification and comparative testing.
- Final findings disposition.
- Remaining vulnerabilities, residual risks and limitations.
