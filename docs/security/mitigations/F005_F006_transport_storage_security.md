# F-005 and F-006 - Transport and Storage Security

## 1. Assessment Information

- Assessment date: 2026-12-16
- OWASP category: A04:2025 - Cryptographic Failures
- Findings: F-005 and F-006
- Implementation branch: security-hardening
- Environment: Local Windows development environment
- Application: Agentic RAG University Policy Assistant
- Data classification: Synthetic academic testing data

## 2. Baseline Findings

### F-005 - Unencrypted Transport and Session Cookies

The baseline application used plaintext HTTP on the
local loopback interface.

Session cookies implemented HttpOnly and SameSite Strict,
but the Secure attribute was disabled for HTTP compatibility.

Although the application was restricted to localhost,
transport encryption was not implemented.

### F-006 - Missing Database-Level Encryption

The application stored synthetic support tickets, user
records, session metadata and pending operations in SQLite.

Passwords were protected using Argon2id, and session tokens
were stored as cryptographic hashes.

However, the complete SQLite database was not encrypted.

## 3. Implemented Mitigations

### 3.1 Transport Encryption

A dedicated HTTPS profile was implemented using Uvicorn
and a locally generated self-signed TLS certificate.

The certificate supports localhost and 127.0.0.1.

The server remains restricted to the loopback interface.

The testing client explicitly trusts the local certificate
and performs certificate and hostname verification.

### 3.2 HTTPS Enforcement

HTTPSRequiredMiddleware rejects non-HTTPS application
requests when the HTTPS profile is enabled.

The middleware is integrated with the existing security
headers middleware.

The HTTPS startup script disables proxy-header processing.

### 3.3 Session Cookie Protection

The Secure cookie attribute is automatically enforced
when HTTPS is enabled, regardless of the independent
cookie configuration.

The existing HttpOnly, SameSite Strict and host-only
cookie controls are retained.

Secure cookie deletion is also enforced during logout.

### 3.4 Origin Validation

Login request origin validation is profile-specific.

The HTTPS profile accepts only the configured local HTTPS
origins and rejects HTTP, unrelated, null and missing origins.

### 3.5 Storage Protection

Filesystem permissions were inspected for the database
directory, database file, security snapshot directory,
certificate directory and TLS private key.

The inspected access control entries granted FullControl
only to SYSTEM, Administrators and the local owner.

The database, security snapshots, certificates, private
keys and environment configuration remain excluded from Git.

SQLite integrity and foreign key consistency were verified.

Database-level encryption was not introduced.

## 4. Verification Results

| Verification | Result |
|---|---|
| Secure cookie configuration cases | 4/4 passed |
| HTTPS middleware configuration cases | 3/3 passed |
| Negotiated TLS protocol | TLS 1.3 |
| Negotiated cipher suite | TLS_AES_256_GCM_SHA384 |
| Certificate verification | Enabled |
| Hostname verification | Enabled |
| Local HTTPS endpoints | Passed |
| Authenticated HTTPS security checks | 17/17 passed twice |
| Untrusted certificate rejection | Passed |
| Plaintext connection to HTTPS listener | Rejected |
| Database integrity | ok |
| Foreign key violations | 0 |
| Synthetic user accounts | 3 |
| Non-Argon2id password hashes | 0 |
| Support tickets at assessment time | 3 |
| Dedicated transport security tests | 16/16 passed |
| Complete automated regression suite | 249/249 passed |
| Ruff validation | Passed |
| Dependency consistency | Passed |

The complete automated regression suite executed
successfully in 35.64 seconds.

Passing characterization tests do not imply that every
previously identified security weakness has been resolved.

## 5. Baseline and Hardened Comparison

| Control | Baseline | Hardened HTTPS Profile |
|---|---|---|
| Transport | HTTP | HTTPS |
| Encryption in transit | Not implemented | TLS 1.3 observed |
| Secure cookie | Disabled | Automatically enforced |
| HttpOnly cookie | Enabled | Enabled |
| SameSite Strict | Enabled | Enabled |
| Origin validation | Local HTTP origins | Local HTTPS origins |
| HTTPS enforcement | Not implemented | Implemented |
| Certificate verification | Not applicable | Enabled |
| Network binding | Loopback | Loopback |
| Password hashing | Argon2id | Argon2id |
| Database-level encryption | Not implemented | Not implemented |
| Filesystem permissions | Not assessed | Inspected and restricted |

## 6. Evidence

- evidence/hardened/setup/certificate_generation.txt
- evidence/hardened/setup/certificate_validation.txt
- evidence/hardened/setup/https_origin_validation.txt
- evidence/hardened/setup/secure_cookie_enforcement.txt
- evidence/hardened/setup/https_middleware_validation.txt
- evidence/hardened/setup/live_tls_connection.txt
- evidence/hardened/setup/live_https_endpoints.txt
- evidence/hardened/web/A04_live_https_security.txt
- evidence/hardened/web/A04_certificate_trust.txt
- evidence/hardened/web/A04_database_storage.txt
- evidence/hardened/web/A04_filesystem_permissions.txt
- evidence/hardened/web/A04_transport_security_tests.txt
- evidence/hardened/setup/transport_regression_tests.txt
- Associated screenshots in the hardened evidence directories.

## 7. Residual Risks and Limitations

The HTTPS certificate is self-signed and intended only
for the controlled local academic environment.

Production deployment would require an appropriate trusted
certificate and secure deployment configuration.

The HTTP development profile remains available and must
not be treated as an encrypted deployment.

The observed TLS 1.3 negotiation does not establish
rejection of every obsolete TLS protocol version.

Database-level encryption remains absent.

BitLocker or other operating-system disk encryption
has not been verified.

Filesystem permissions and password hashing do not provide
complete database encryption.

No real private or production data is used.

## 8. Mitigation Status

F-005: Mitigated within the verified HTTPS profile.
Formal consolidated retesting remains scheduled for Phase 9.

F-006: Partially mitigated through verified storage access
restrictions and existing cryptographic protections.
Residual database encryption risk remains open.

A04 hardened classification: PARTIAL (provisional).

## 9. Conclusion

The implementation substantially improves transport
security without introducing detected functional regressions.

The remaining storage encryption limitation is explicitly
documented and must not be represented as fully resolved.
