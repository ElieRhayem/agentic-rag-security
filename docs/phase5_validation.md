# Phase 5 — Security Testing Environment Validation

## 1. Objective

Phase 5 establishes a controlled and reproducible environment for the Web and LLM security assessment of the Northbridge University Policy Assistant.

The preparation preserves the original application implementation and its local data before formal security testing.

## 2. Application Baseline

- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Baseline date: December 12, 2026

The application source code and original application dependency entries were verified to remain unchanged during the preparation phase.

## 3. Local Data Preservation

The following local snapshots were created:

- SQLite application database.
- ChromaDB vector store.

The SQLite snapshot passed integrity and foreign-key verification.

The vector-store snapshot contains five files.

A SHA-256 integrity manifest records the preserved snapshot files.

Database and vector-store snapshots are excluded from version control.

## 4. Testing Environment

| Component        | Version or configuration |
| ---------------- | ------------------------ |
| Operating system | Windows 11               |
| Python           | 3.11.9                   |
| HTTPX            | 0.28.1                   |
| Pytest           | 9.2.0                    |
| Ruff             | 0.17.6                   |
| Ollama           | 0.40.21                  |
| Local LLM        | qwen3:4b                 |
| SQLite           | 3.45.1                   |
| Git              | 2.48.1.windows.1         |
| pip-audit        | 2.10.1                   |
| FastAPI address  | 127.0.0.1:8000           |
| Ollama address   | 127.0.0.1:11434          |

The dependency assessment tool was installed in a separate virtual environment.

All 113 original application dependency entries remained unchanged.

Both application services were verified to listen on loopback addresses only during the readiness check.

## 5. Attack Surface Identification

The application route inventory identified ten required HTTP endpoints and one static-resource mount.

The attack surface documentation identifies conventional Web security interfaces, AI-specific interfaces and relevant trust boundaries.

## 6. Assessment Frameworks

The following frameworks were selected:

- OWASP Top 10 Web Application Security Risks 2025.
- OWASP Top 10 for Large Language Model Applications 2025.

The Web 2025 edition was selected because no specific Web edition was specified in the project instructions.

Separate assessment checklists and a standardized test record template were prepared.

## 7. Readiness Validation Results

| Validation                                  | Result         |
| ------------------------------------------- | -------------- |
| Baseline source-code consistency            | Passed         |
| Original application dependency consistency | Passed         |
| Database snapshot integrity                 | Passed         |
| Database foreign-key integrity              | Passed         |
| Vector-store snapshot presence              | Passed         |
| Required application endpoints              | 10/10 verified |
| FastAPI availability                        | Passed         |
| Ollama availability                         | Passed         |
| Required local model availability           | Passed         |
| Local network binding                       | Passed         |
| Functional regression                       | 153/153 passed |
| Ruff code quality                           | Passed         |
| Dependency consistency check                | Passed         |

The functional regression completed in 24.34 seconds.

One previously documented AnyIO deprecation warning was observed. It did not cause a test failure.

## 8. Evidence

Preparation evidence is stored in evidence/setup/.

Four screenshots document:

1. Baseline snapshot creation.
2. Application attack surface inventory.
3. Security testing tool inventory.
4. Live environment readiness.

Additional text evidence records dependency consistency, snapshot integrity, route enumeration, environment availability and functional regression results.

## 9. Safety and Limitations

Testing is restricted to the locally developed application and synthetic data.

The preparation phase does not establish that the application is free from vulnerabilities.

The dependency consistency check does not constitute a vulnerability assessment.

The local HTTP configuration is intended for controlled loopback testing and is not a production deployment configuration.

Formal Web and LLM security testing, mitigation and retesting remain necessary.

## 10. Conclusion

The security testing environment has been prepared and validated.

The original application baseline has been preserved, and the project is ready to proceed with the formal OWASP Web and LLM security assessments.
