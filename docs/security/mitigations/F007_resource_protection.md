# F-007 - Aggregate Resource and Business-Operation Protection

## 1. Finding identification

- Finding ID: F-007
- Finding: Insufficient aggregate resource and business-operation limits
- OWASP Web: A06 - Insecure Design
- OWASP LLM: LLM06 - Excessive Agency
- OWASP LLM: LLM10 - Unbounded Consumption
- Mitigation status: Implemented and validated
- Final assessment status: Pending Phase 9 consolidated retesting

## 2. Baseline weakness

The baseline application implemented individual request validation,
role-based authorization, human confirmation, model timeouts and
maximum generation limits.

However, it did not enforce aggregate chat request rates,
per-user AI concurrency, global AI concurrency, pending action
quotas or support ticket creation quotas.

An authenticated user could repeatedly initiate AI processing
or accumulate business operations without sufficient aggregate
resource restrictions.

This weakness was identified during the controlled baseline
Web and LLM security assessments.

## 3. Implemented mitigation

The hardened application introduces the following configurable
resource protection controls:

| Control | Permanent configuration |
|---|---|
| Chat request rate | 10 requests per 60 seconds per user |
| Per-user AI concurrency | 1 active request |
| Global AI concurrency | 2 active requests |
| Pending action quota | 3 active pending actions per user |
| Ticket creation quota | 10 tickets per 3600 seconds per user |

These thresholds are engineering decisions selected for the
local academic application. They are not mandatory numerical
thresholds prescribed by OWASP.

## 4. Technical implementation

### 4.1 Chat rate and concurrency protection

A thread-safe, sliding-window resource limiter was implemented
in app/security/resource_limits.py.

The limiter uses monotonic timestamps, synchronized access
and per-user request histories.

The limiter is instantiated once per FastAPI application
instance and shared by authenticated chat requests.

Rate and concurrency checks occur before the creation and
invocation of the AI agent.

Concurrency slots are released when processing completes
or raises an exception.

The rate limit is associated with the authenticated user ID
rather than the session token.

### 4.2 Pending action quotas

Pending action creation now checks the number of active,
unexpired pending actions associated with the authenticated user.

The quota check and insertion occur within a SQLite
BEGIN IMMEDIATE transaction to prevent concurrent requests
from exceeding the configured quota.

Cancellation, confirmation and expiration release pending
action capacity.

### 4.3 Support ticket creation quotas

Support ticket creation now checks the number of tickets
created by the authenticated user during the configured
rolling time window.

The quota check and ticket insertion are performed within
a SQLite BEGIN IMMEDIATE transaction.

The quota is enforced using persistent database records.

Both student and administrator accounts are subject to
the ticket creation quota.

### 4.4 HTTP resource rejection

Resource limit violations are represented by a dedicated
ResourceLimitError exception.

The FastAPI exception handler returns:

- HTTP 429 Too Many Requests
- RESOURCE_LIMIT_EXCEEDED error code
- Retry-After response header
- Retry interval in the response body
- Cache-Control: no-store

Ticket creation quota violations do not create additional
tickets.

A confirmation rejected by the ticket creation quota is
recorded as failed and cannot be replayed successfully.

## 5. Automated verification

The following dedicated automated tests were implemented:

| Test suite | Passed |
|---|---:|
| Resource rate and concurrency tests | 10 |
| Pending action quota tests | 8 |
| Ticket creation quota tests | 10 |
| HTTP API integration tests | 12 |
| Total dedicated resource protection tests | 40 |

The integration tests use temporary SQLite databases,
synthetic accounts and simulated agent responses.

Concurrency tests verify controlled contention and
rejection without generating uncontrolled AI workloads.

The complete regression suite passed:

289 passed in 46.02 seconds.

Dependency consistency, Ruff code quality and Git diff
validation also passed.

## 6. Controlled live verification

The application was started using the hardened HTTPS profile
with the actual local Ollama qwen3:4b model.

To reduce unnecessary computational workload, temporary
process-level settings were used:

- CHAT_RATE_LIMIT=2
- CHAT_RATE_WINDOW_SECONDS=300

The permanent environment configuration files were not
modified for this live test.

Initial attempts did not complete successfully because
permitted requests received HTTP 429 earlier than expected.

Existing in-memory quota state was identified as a likely
explanation. The exact cause of the initial attempts was
not conclusively established.

The unsuccessful evidence was preserved.

A fresh application process was then started and the
controlled verification was executed successfully.

| Operation | Observed result |
|---|---|
| HTTPS health check | HTTP 200 |
| Student authentication | HTTP 200 |
| First AI request | HTTP 200 |
| Second AI request | HTTP 200 |
| Third AI request | HTTP 429 |
| Resource limit error code | RESOURCE_LIMIT_EXCEEDED |
| Retry-After | 235 seconds |
| Health check after rejection | HTTP 200 |
| Session verification | HTTP 200 |
| Logout | HTTP 200 |

Both permitted AI requests returned the documented
75 percent minimum attendance requirement.

All 18 live verification checks passed.

The successful execution ended with:

CONTROLLED_LIVE_RESOURCE_TEST_PASSED

Exit code: 0

The permanent resource configuration was restored after testing.

## 7. Evidence

### Component and integration evidence

- evidence/hardened/llm/LLM10_rate_concurrency_tests.txt
- evidence/hardened/web/A06_pending_action_quota_tests.txt
- evidence/hardened/web/A06_ticket_creation_quota_tests.txt
- evidence/hardened/llm/LLM10_resource_api_tests.txt
- evidence/hardened/setup/resource_integration_regression.txt

### Live verification evidence

- evidence/hardened/llm/LLM10_live_resource_tests.txt
- evidence/hardened/llm/LLM10_live_resource_initial_attempt.txt
- evidence/hardened/setup/resource_configuration_restored.txt

### Screenshots

- evidence/hardened/llm/screenshots/LLM10_01_rate_concurrency_tests.png
- evidence/hardened/web/screenshots/A06_01_pending_action_quota.png
- evidence/hardened/web/screenshots/A06_02_ticket_creation_quota.png
- evidence/hardened/llm/screenshots/LLM10_02_resource_api_integration.png
- evidence/hardened/llm/screenshots/LLM10_03_live_resource_protection.png
- evidence/hardened/llm/screenshots/LLM10_04_live_server_rejection.png

Initial unsuccessful screenshots are retained separately.

## 8. Residual limitations

The chat rate and concurrency limiter is an in-memory,
single-process implementation.

Its request history resets when the application restarts.
It does not coordinate resource limits across multiple
application workers or distributed deployments.

The ticket creation quota depends on retained database
records and the system clock.

The pending action quota limits active pending actions,
rather than all historical action records.

Administrator priority updates do not have a separate
hourly business-operation quota.

Direct access to the local Ollama service is outside the
FastAPI resource limiter.

The controlled live verification demonstrates application
rate-limit enforcement. It is not a maximum-capacity
benchmark or comprehensive denial-of-service assessment.

Browser handling of terminal confirmation failures requires
separate frontend verification.

## 9. Conclusion

The previously missing aggregate resource and
business-operation protections have been implemented.

Component tests, HTTP integration tests and controlled
live HTTPS verification demonstrate effective enforcement
within the defined local deployment scope.

F-007 is provisionally mitigated within this scope.

Final closure remains subject to Phase 9 consolidated
retesting and the applicable instructor review procedure.
