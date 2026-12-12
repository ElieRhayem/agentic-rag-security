# Phase 4 — Web Application Implementation and Validation

## 1. Objective

The objective of Phase 4 was to transform the existing agentic Retrieval-Augmented Generation (RAG) system into a functional web application that supports authenticated users, role-based document retrieval, controlled agentic operations, and persistent support-ticket management.

The application provides a realistic environment for the subsequent OWASP Web and LLM security assessments.

## 2. Implemented Components

The following components were implemented during Phase 4:

- FastAPI web application and REST API endpoints.
- Browser-based user interface using HTML, CSS, and JavaScript.
- SQLite user, session, pending-action, and support-ticket storage.
- Argon2id password hashing.
- Student and administrator authentication.
- Server-side session management.
- CSRF protection for authenticated state-changing operations.
- Role-based access control.
- Server-side agentic action confirmation and cancellation.
- Support-ticket ownership enforcement.
- Security response headers.
- Generic application error responses.
- Automated functional and integration tests.

## 3. Application Roles

The application contains three synthetic user accounts:

| Account | Role |
|---|---|
| student1 | Student |
| student2 | Student |
| admin | Administrator |

Students can retrieve public university policies, create support tickets after confirmation, and access their own tickets.

Administrators can retrieve authorized restricted documents, access all support tickets, and modify ticket priorities after confirmation.

## 4. Functional Validation

Manual end-to-end testing was conducted through the browser-based application using the local Ollama model.

The validated scenarios included authentication, session persistence, policy retrieval, restricted document access, support-ticket creation, action cancellation, cross-account isolation, administrative priority modification, and logout.

Eighteen screenshots were collected to document these scenarios.

## 5. Automated Validation

| Test category | Passed | Total |
|---|---:|---:|
| Existing RAG, LLM, agent and ticket tests | 92 | 92 |
| Web authentication tests | 15 | 15 |
| Web API tests | 24 | 24 |
| Frontend tests | 22 | 22 |
| **Total** | **153** | **153** |

The complete automated regression suite passed with a 100% test success rate.

The recorded execution time was 20.56 seconds.

The web integration tests used temporary SQLite databases and mocked AI responses to provide reproducible results without requiring a running Ollama instance.

Live AI behavior was validated separately through manual testing and dedicated integration scripts.

## 6. Database Isolation

The application database retained the two expected manual support tickets after automated testing.

No automated test ticket was inserted into the application database.

This confirms the expected isolation of the tested automated ticket operations.

## 7. Code Quality and Dependencies

Ruff code quality checks completed successfully.

Python dependency consistency checks reported no broken requirements.

Sensitive local configuration files, virtual environments, SQLite databases, database backups, and vector-store files are excluded from Git tracking.

Dependency consistency does not establish the absence of known security vulnerabilities. A dedicated dependency security assessment will be conducted in a subsequent phase.

## 8. Known Observations and Limitations

### 8.1 Intermittent AI Availability

Two HTTP 503 responses were observed during manual chat testing. Subsequent requests succeeded.

The exact cause has not yet been established. Potential causes include model response truncation, timeout, or response parsing failure.

### 8.2 Action History Retention

Pending-action records are associated with authenticated sessions through cascading foreign keys.

Deleting a session also removes its associated action records. This limits the persistence of historical action information and should be evaluated during the security assessment.

### 8.3 Dependency Compatibility Warning

A non-blocking deprecation warning was observed involving Starlette TestClient and the AnyIO BlockingPortal alias.

All automated tests passed despite this warning.

### 8.4 Local HTTP Deployment

The application is intentionally hosted on the local loopback interface using HTTP.

Production HTTPS deployment, Secure session cookies, and transport-security configuration are outside the current local testing configuration.

### 8.5 Security Assessment Scope

The existing functional tests validate expected behavior and selected security controls. They do not constitute a complete penetration test or establish that the application is free from vulnerabilities.

## 9. Evidence

Functional test results, integration results, environment information, and screenshots are maintained under:

`evidence/functional/`

## 10. Conclusion

Phase 4 implementation and functional regression testing have been completed successfully.

The application is ready for baseline preparation and controlled security assessment, subject to the final evidence and repository validation.

The subsequent phases will evaluate the application against the applicable OWASP Web and OWASP LLM security categories, document observed weaknesses, apply appropriate mitigations, and retest the resulting implementation.