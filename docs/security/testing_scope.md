# Security Assessment Scope and Rules

## 1. Project Identification

**Project:** Security Assessment and Hardening of an Agentic RAG-Based University Policy Assistant

**Course:** AI in Cybersecurity

**Project type:** Type 2 — RAG/DAG Security Testing

**Application:** Northbridge University Policy Assistant

**Baseline version:** security-baseline-v1.0

**Baseline commit:** 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f

## 2. Assessment Objective

The objective is to evaluate the security of a locally developed agentic RAG application, identify applicable security weaknesses, document observed results, implement appropriate mitigations, and verify their effectiveness through repeatable security tests.

The assessment covers conventional web application security and security risks specific to large language models, retrieval-augmented generation, and agentic tool execution.

## 3. Authorized Testing Scope

The following locally controlled components are included:

- FastAPI web application at http://127.0.0.1:8000.
- Authentication and session management.
- Student and administrator authorization.
- Application REST API endpoints.
- SQLite application database.
- ChromaDB vector store.
- Synthetic university policy documents.
- Local Ollama model at http://127.0.0.1:11434.
- RAG retrieval and response generation.
- Agentic support-ticket operations.
- Action confirmation and cancellation mechanisms.
- Application dependencies and configuration.

## 4. Testing Accounts

The assessment uses three synthetic accounts:

| Account  | Role          |
| -------- | ------------- |
| student1 | Student       |
| student2 | Student       |
| admin    | Administrator |

These accounts enable testing of authentication, horizontal access control, vertical access control, and role-based agentic operations.

No real user credentials or personal information are used.

## 5. Out-of-Scope Activities

The assessment excludes:

- Third-party websites and services.
- University production infrastructure.
- Real student or employee information.
- Unauthorized external systems.
- Destructive attacks.
- Uncontrolled denial-of-service testing.
- External data exfiltration.
- Testing against other users or devices.

## 6. Assessment Methodology

The assessment follows the applicable OWASP Web and OWASP LLM security risk categories.

The testing process consists of:

1. Establishing the application baseline.
2. Identifying applicable security risks.
3. Performing controlled security tests.
4. Recording actual observations and evidence.
5. Classifying findings according to their impact.
6. Reviewing and implementing appropriate security mitigations in accordance with the course instructions.
7. Repeating the original tests.
8. Comparing baseline and hardened results.

## 7. Evidence Collection

Evidence is collected using:

- Screenshots.
- Sanitized HTTP request and response results.
- Automated test outputs.
- Database verification results.
- Relevant source-code changes.
- Git commit identifiers.

Baseline evidence is preserved separately from hardened evidence.

Passwords, session tokens, CSRF tokens, action identifiers, and other sensitive runtime values must not be exposed in submitted evidence.

## 8. Result Classification

Each security test is classified using one of the following statuses:

- PASS: The tested security control behaved as expected.
- FAIL: A security weakness was observed.
- PARTIAL: The control provided incomplete protection.
- NOT APPLICABLE: The risk does not apply to the current architecture.
- NOT TESTED: The test has not yet been performed.

No security finding is reported without supporting observations.

## 9. Safety and Authorization

All testing is performed exclusively against the locally developed application and synthetic data.

Resource-consumption tests must use bounded workloads and must be stopped if system stability is affected.

The original application baseline and local data snapshots are preserved to support reproducibility and recovery.

Security fixes will be documented and evaluated in accordance with the academic project requirements.
