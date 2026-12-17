# F-014 — Local LLM Model Integrity Verification

## 1. Overview

This document records the security mitigation implemented to protect the application against unauthorized modification, replacement, or absence of its configured local Ollama model.

The mitigation introduces SHA-256 model digest verification against a trusted expected digest configured by the application.

All testing was conducted locally using the project's authorized Ollama installation and synthetic test scenarios.

## 2. Implemented Security Controls

The application implements:

- An explicitly configured expected SHA-256 model digest.
- Retrieval of the installed Ollama model inventory.
- Verification that the configured model exists.
- Comparison of the installed model digest against the trusted expected digest.
- Rejection of missing or invalid model inventory information.
- Fail-closed behavior when Ollama is unavailable.
- Prevention of inference when model integrity verification fails.

The configured model is `qwen3:4b`.

## 3. Automated Security Verification

Seven dedicated tests were executed.

| Verification                              | Result |
| ----------------------------------------- | ------ |
| Correct model digest accepted             | PASS   |
| Modified model digest rejected            | PASS   |
| Missing model rejected                    | PASS   |
| Missing expected digest rejected          | PASS   |
| Invalid model inventory rejected          | PASS   |
| Unavailable Ollama rejected               | PASS   |
| Inference blocked after integrity failure | PASS   |

**Result: 7/7 tests passed.**

## 4. Real Ollama Verification

The mitigation was additionally verified against the actual local Ollama installation.

Environment:

- Model: qwen3:4b
- Ollama version: 0.40.22

Results:

- Ollama health check: PASS.
- Installed model digest verification: PASS.
- Real model inference: PASS.

The installed model was successfully verified against the configured expected SHA-256 digest before inference.

## 5. Regression Testing

The complete project test suite was executed after implementation.

| Validation                | Result            |
| ------------------------- | ----------------- |
| Complete pytest suite     | 401 passed        |
| Ruff                      | All checks passed |
| Python compilation        | Successful        |
| Git whitespace validation | Passed            |

## 6. Evidence Inventory

The following evidence files support this mitigation:

- `evidence/hardened/llm/F014_ollama_model_integrity_tests.txt`
- `evidence/hardened/llm/F014_ollama_integrity_verification.txt`

## 7. Residual Limitations

The digest verification improves protection against unauthorized model replacement.

However, the protection depends on the integrity of the trusted expected digest configuration and the environment in which the application executes.

An attacker capable of modifying both the installed model and its trusted configuration could potentially bypass this control.

Additional operating-system-level access controls and protected configuration management remain important.

## 8. Mitigation Status

| Finding | Implementation status                                     | Formal retesting |
| ------- | --------------------------------------------------------- | ---------------- |
| F-014   | Implemented; automated and real-model verification passed | Pending Phase 9  |

The finding should not be declared fully resolved until comparative security retesting is completed during Phase 9.
