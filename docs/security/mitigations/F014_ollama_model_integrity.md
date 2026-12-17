# F-014 — AI Model Supply-Chain and Artifact Integrity

## 1. Overview

This document records the security hardening implemented for finding F-014, identified during the OWASP LLM Top 10 2025 baseline assessment.

The finding concerns insufficient model revision pinning and independent artifact integrity verification across the application's AI model supply chain.

Two model components are covered:

- Local Ollama language model: qwen3:4b.
- Hugging Face embedding model: sentence-transformers/all-MiniLM-L6-v2.

All verification was performed locally using the authorized development environment and controlled synthetic test scenarios.

## 2. Hugging Face Embedding Model Integrity

### 2.1 Implemented Controls

The embedding model now uses an explicitly pinned immutable Hugging Face revision.

The trusted manifest records:

- Model identifier.
- Immutable repository revision.
- SHA-256 hashes of approved model artifacts.
- Expected artifact file sizes.
- Verification method.

The manifest covers five files:

- model.safetensors
- config.json
- modules.json
- tokenizer.json
- 1_Pooling/config.json

The application verifies model artifacts against the trusted manifest before using the embedding model.

The implementation also rejects:

- Modified model files.
- Missing model files.
- Incorrect file sizes.
- Incorrect SHA-256 hashes.
- Invalid manifests.
- Path traversal attempts.
- Missing manifests.

### 2.2 Automated Verification

Eight dedicated security tests were executed.

| Verification                  | Result |
| ----------------------------- | ------ |
| Valid model integrity         | PASS   |
| Modified model file detection | PASS   |
| Missing model file detection  | PASS   |
| Incorrect file size detection | PASS   |
| Incorrect SHA-256 detection   | PASS   |
| Invalid manifest rejection    | PASS   |
| Path traversal rejection      | PASS   |
| Missing manifest rejection    | PASS   |

**Result: 8/8 tests passed.**

### 2.3 Real Embedding Model Verification

The actual Hugging Face embedding model was loaded and verified.

Results:

- Trusted model revision verification: PASS.
- Model artifact integrity verification: PASS.
- Embedding model loading: PASS.
- Expected embedding dimension: 384.
- Actual embedding vector dimension: 384.
- Real embedding generation: PASS.

The real model successfully generated an embedding for the synthetic query "University attendance requirements".

## 3. Ollama Language Model Integrity

### 3.1 Implemented Controls

The application implements:

- An explicitly configured expected SHA-256 model digest.
- Retrieval of the installed Ollama model inventory.
- Verification that the configured model exists.
- Comparison of the installed model digest against the trusted expected digest.
- Rejection of missing or invalid model inventory information.
- Fail-closed behavior when Ollama is unavailable.
- Prevention of inference when model integrity verification fails.

The configured model is `qwen3:4b`.

### 3.2 Automated Security Verification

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

### 3.3 Real Ollama Verification

The mitigation was additionally verified against the actual local Ollama installation.

Environment:

- Model: qwen3:4b.
- Ollama version: 0.40.22.

Results:

- Ollama health check: PASS.
- Installed model digest verification: PASS.
- Real model inference: PASS.

The installed model was successfully verified against the configured expected SHA-256 digest before inference.

## 4. Consolidated Regression Testing

The complete project test suite was executed after the implementation.

| Validation                | Result            |
| ------------------------- | ----------------- |
| Complete pytest suite     | 401 passed        |
| Ruff                      | All checks passed |
| Python compilation        | Successful        |
| Git whitespace validation | Passed            |

The dedicated model-integrity tests account for 15 successful automated security tests across both model components.

## 5. Evidence Inventory

### Hugging Face Embedding Model

- `evidence/hardened/llm/F014_embedding_integrity_tests.txt`
- `evidence/hardened/llm/F014_embedding_integrity_verification.txt`

### Ollama Language Model

- `evidence/hardened/llm/F014_ollama_model_integrity_tests.txt`
- `evidence/hardened/llm/F014_ollama_integrity_verification.txt`

## 6. Residual Limitations

The implemented controls improve model supply-chain integrity and reproducibility.

However, several limitations remain:

- The trusted manifest and expected digest configuration depend on the integrity of the application environment.
- An attacker capable of modifying both model artifacts and their trusted reference configuration could potentially bypass verification.
- Operating-system-level access controls and protected configuration management remain important.
- The assessment does not establish protection against every possible model supply-chain attack.
- The integrity of the embedding model does not independently establish the integrity of numerical embeddings stored in the vector database.

These limitations remain documented for the final assessment.

## 7. Mitigation Status

| Finding | Implementation status                                                            | Formal retesting |
| ------- | -------------------------------------------------------------------------------- | ---------------- |
| F-014   | Both embedding and language model integrity protections implemented and verified | Pending Phase 9  |

The finding should not be declared fully resolved until comparative OWASP security retesting is completed during Phase 9.
