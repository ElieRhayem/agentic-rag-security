# A04:2025 — Cryptographic Failures

## 1. Assessment Identification

- Category: OWASP A04:2025 — Cryptographic Failures
- Application: Northbridge University Policy Assistant
- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Baseline classification: PARTIAL
- Hardened classification: NOT TESTED

## 2. Assessment Objective

Evaluate the cryptographic mechanisms used to protect passwords, session authentication tokens, cookies, communication channels and stored application information.

The assessment was conducted against the original security baseline using synthetic academic data.

## 3. Assessment Methodology

The assessment included:

- Read-only inspection of existing password storage.
- Automated password salting and verification tests.
- Automated session token protection tests using temporary databases.
- Live inspection of session cookie attributes.
- Source code review of cryptographic mechanisms.
- Review of transport security configuration.
- Read-only inspection of database storage protection.

No real passwords, password hashes or authentication tokens were included in the assessment evidence.

## 4. Test Results

| Test ID    | Description                          | Classification |
| ---------- | ------------------------------------ | -------------- |
| WEB-A04-01 | Password hashing and storage         | PASS           |
| WEB-A04-02 | Password salting and verification    | PASS           |
| WEB-A04-03 | Session token generation and storage | PASS           |
| WEB-A04-04 | Session cookie protection            | PARTIAL        |
| WEB-A04-05 | Transport security                   | PARTIAL        |
| WEB-A04-06 | Database storage protection          | PARTIAL        |

## 5. Password Protection

The password storage assessment verified the use of Argon2id password hashing.

Controlled automated tests verified that hashing the same synthetic password produces different hashes and that valid passwords can be verified while incorrect passwords are rejected.

The application also supports checking whether stored password hashes require rehashing.

No plaintext password storage was identified in the assessed password fields.

## 6. Session Token Protection

Source code inspection confirmed that session authentication tokens and CSRF tokens are generated using secrets.token_urlsafe(32).

Session authentication tokens are hashed using SHA-256 before being stored in the sessions table.

Automated tests verified token uniqueness in the tested samples, expected token hash storage and session invalidation following deletion.

The CSRF validation implementation uses secrets.compare_digest for token comparison.

These tests demonstrate the expected behavior of the implemented controls but do not constitute a formal cryptographic analysis.

## 7. Session Cookie Protection

A successful authenticated request was used to inspect the session cookie attributes.

| Cookie attribute | Observed result |
| ---------------- | --------------- |
| HttpOnly         | Enabled         |
| SameSite         | Strict          |
| Domain           | Host-only       |
| Path             | /               |
| Maximum age      | 3600 seconds    |
| Secure           | Disabled        |

All five evaluated cookie controls passed.

However, the Secure attribute was disabled because the application currently operates over local HTTP.

The assessment was therefore classified as PARTIAL.

The test session was successfully terminated through the logout endpoint.

## 8. Transport Security

The application operates at http://127.0.0.1:8000.

The local Ollama service operates at http://127.0.0.1:11434.

Both services were previously verified to listen only on loopback addresses.

TLS is not configured for the current academic deployment.

This represents a deployment limitation that must be addressed before exposing the application to external networks.

No interception of authentication credentials or session information was demonstrated.

## 9. Database Storage Protection

Read-only inspection confirmed that the application uses a standard SQLite database containing users, sessions and support ticket tables.

Database-level encryption is not configured.

Password hashes and hashed session authentication tokens provide protection for their respective fields, but they do not provide encryption for the complete database.

Operating system disk encryption and filesystem access restrictions were not assessed.

The database contains synthetic academic information rather than real university records.

## 10. Identified Limitations

- Local HTTP transport without TLS.
- Session cookies without the Secure attribute.
- Absence of database-level encryption.
- Operating system disk encryption and filesystem permissions not assessed.

These limitations were identified through configuration and implementation review. No successful credential interception or unauthorized database access was demonstrated.

## 11. Proposed Mitigation

- Require HTTPS before external deployment.
- Enable the Secure cookie attribute when HTTPS is configured.
- Maintain loopback-only network exposure for the academic environment.
- Review filesystem permissions and database backup protection.
- Evaluate disk-level or database-level encryption when handling real sensitive information.
- Preserve the existing Argon2id password hashing and secure session token generation mechanisms.

## 12. Supporting Evidence

- evidence/baseline/web/A04_password_storage.txt
- evidence/baseline/web/A04_cryptography_tests.txt
- evidence/baseline/web/A04_cookie_security.txt
- evidence/baseline/web/A04_transport_security.txt
- evidence/baseline/web/A04_database_storage.txt
- evidence/baseline/web/screenshots/07_password_storage_security.png
- evidence/baseline/web/screenshots/08_password_and_session_cryptography.png
- tests/security/web/test_a04_cryptography.py
- scripts/test_cookie_security.py

## 13. Assessment Limitations

The assessment was limited to the current local academic environment.

The tests did not include formal cryptographic verification, network interception, operating system encryption assessment or unauthorized filesystem access.

Production deployment requirements may differ from the requirements of the current controlled testing environment.

## 14. Conclusion

The application demonstrates appropriate password hashing, session authentication token protection and several secure cookie controls.

However, limitations remain concerning transport encryption, the Secure cookie attribute and database storage encryption.

The overall A04 baseline assessment is therefore classified as PARTIAL.

The original application implementation remains unchanged pending the hardening phase.
