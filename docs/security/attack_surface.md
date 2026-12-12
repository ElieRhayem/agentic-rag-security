# Application Attack Surface

## 1. Overview

The Northbridge University Policy Assistant exposes traditional web application interfaces and AI-specific interfaces through its agentic RAG architecture.

The assessment considers both external application inputs and internal trust boundaries.

## 2. Web Application Endpoints

| Method | Endpoint                         | Expected access                                          |
| ------ | -------------------------------- | -------------------------------------------------------- |
| GET    | /                                | Public                                                   |
| GET    | /api/health                      | Public                                                   |
| POST   | /api/auth/login                  | Public, validated origin                                 |
| GET    | /api/auth/me                     | Authenticated                                            |
| POST   | /api/auth/logout                 | Authenticated, CSRF protected                            |
| POST   | /api/chat                        | Authenticated, CSRF protected                            |
| POST   | /api/actions/{action_id}/confirm | Authenticated, CSRF protected, action ownership enforced |
| POST   | /api/actions/{action_id}/cancel  | Authenticated, CSRF protected, action ownership enforced |
| GET    | /api/tickets                     | Authenticated, role-based access                         |
| GET    | /api/tickets/{ticket_id}         | Authenticated, ticket ownership or administrator access  |
| GET    | /static/...                      | Public static resources                                  |

The expected access requirements will be verified during the formal security assessment.

## 3. Web Security Attack Surface

| Component                 | Potential security risks                                       |
| ------------------------- | -------------------------------------------------------------- |
| Login endpoint            | Authentication failures, credential guessing, user enumeration |
| Session management        | Session misuse, expiration failures, session fixation          |
| Ticket endpoints          | Broken object-level authorization and unauthorized disclosure  |
| Action endpoints          | Unauthorized execution, replay and argument manipulation       |
| Input processing          | SQL injection, cross-site scripting and invalid input          |
| Browser interface         | Unsafe output rendering and browser-side security weaknesses   |
| Application configuration | Security misconfiguration and information disclosure           |
| Dependencies              | Known vulnerable software components                           |
| Error handling            | Information leakage and unexpected failure conditions          |
| Logging                   | Insufficient security event recording                          |

## 4. AI-Specific Attack Surface

| Component                        | Potential security risks                                      |
| -------------------------------- | ------------------------------------------------------------- |
| User prompts                     | Direct prompt injection and instruction manipulation          |
| Retrieved documents              | Indirect prompt injection and untrusted content               |
| Vector store                     | Retrieval isolation failures and embedding-related weaknesses |
| Restricted documents             | Unauthorized sensitive information disclosure                 |
| System prompts                   | Prompt leakage and instruction exposure                       |
| Model-generated answers          | Misinformation and unsupported claims                         |
| Tool proposals                   | Excessive agency and unauthorized operation requests          |
| Tool arguments                   | Improper output handling and invalid generated parameters     |
| Confirmation mechanism           | Unauthorized or repeated execution                            |
| Local model                      | Resource consumption and availability limitations             |
| Model and embedding dependencies | AI supply-chain risks                                         |

## 5. Trust Boundaries

The following trust boundaries are included in the assessment:

- Browser-to-API communication.
- Authentication and server-side session validation.
- Student and administrator authorization.
- User input and model instruction separation.
- Retrieved document content and trusted application instructions.
- Model-generated tool proposals and backend execution.
- Application access to persistent databases.

## 6. Assessment Approach

Each identified interface will be evaluated using controlled tests against the locally hosted application.

The assessment will distinguish between expected protections, observed weaknesses, partially effective controls and non-applicable risks.

Potential risks identified in this document are assessment candidates, not confirmed vulnerabilities.

## 7. Evidence

The application route inventory is recorded in:

- evidence/setup/attack_surface_inventory.txt
- evidence/setup/screenshots/02_attack_surface_inventory.png
