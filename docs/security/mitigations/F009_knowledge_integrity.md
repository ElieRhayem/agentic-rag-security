# F-009 — Knowledge-Base Integrity Protection

## 1. Finding Identification

- Finding ID: F-009
- Mitigation phase: 8.6
- OWASP Web 2025: A08 — Software or Data Integrity Failures
- OWASP LLM 2025: LLM04 — Data and Model Poisoning
- OWASP LLM 2025: LLM08 — Vector and Embedding Weaknesses
- Status: Mitigated within the tested scope; final Phase 9 retesting pending.

## 2. Baseline Weakness

The baseline application implemented role-based retrieval and document classification but did not independently verify the integrity of knowledge documents or retrieved vector records.

Controlled baseline testing demonstrated that unauthorized modifications to document content and classification could be accepted by the document-loading process. Poisoned retrieval context could also influence generated answers.

The absence of a trusted integrity reference increased the risk of unauthorized policy modification, data poisoning and restricted information disclosure.

## 3. Mitigation Objectives

The mitigation was designed to:

- Establish a trusted reference for the approved knowledge base.
- Detect unauthorized document content and classification changes.
- Prevent untrusted chunks from reaching persistent vector storage.
- Independently verify retrieved chunk content and metadata.
- Enforce classification restrictions independently of vector database filtering.
- Prevent rejected retrieval context from reaching the answer-generation model.
- Return controlled API errors without exposing internal integrity information.

## 4. Implemented Security Controls

### 4.1 Trusted Knowledge Manifest

A SHA-256 integrity manifest was generated from the preserved security baseline.

The manifest contains:

- Six approved knowledge documents.
- Twenty-six approved document chunks.
- Twenty-one public chunks.
- Five restricted chunks.
- Document content hashes.
- Document identifiers, classifications and versions.
- Canonical chunk content and metadata hashes.
- Baseline version and commit information.

Manifest location: `data/integrity/knowledge_manifest.json`

Trusted manifest SHA-256:

`84084171d941d09b9a5b23145cfb2f8ef615fb6a93db6d59653c0aa37b865acd`

The application independently verifies the manifest against its pinned SHA-256 digest.

Git line-ending configuration preserves the manifest's LF representation across supported checkouts.

### 4.2 Document Integrity Verification

The ingestion process verifies the approved document inventory and normalized document content before loading.

Loaded documents are independently verified before chunk generation and storage.

Unauthorized modifications, missing documents, unexpected documents and invalid document metadata are rejected.

### 4.3 Ingestion Integrity Protection

The vector storage boundary verifies the complete approved chunk inventory and each chunk's canonical integrity digest.

Modified, missing, duplicate or unknown chunks are rejected before embedding generation or vector storage operations.

### 4.4 Retrieval Integrity Protection

Retrieved chunk identifiers, text and metadata are verified against the trusted manifest before being returned to the answer-generation pipeline.

Student access to restricted content is independently rejected, even when a simulated vector database response bypasses the original classification filter.

An integrity violation causes the retrieval operation to fail closed.

### 4.5 Controlled API Error Handling

Knowledge integrity violations produce HTTP 503 Service Unavailable with the following generic message:

"The knowledge service is temporarily unavailable."

Internal integrity details, exception information and expected hashes are not returned to the client.

Existing authentication, CSRF protection, resource limits and security headers remain operational.

## 5. Modified and Added Components

- `app/security/knowledge_integrity.py`
- `app/rag/vector_store.py`
- `app/rag/retriever.py`
- `app/api/chat.py`
- `scripts/ingest_documents.py`
- `scripts/generate_knowledge_manifest.py`
- `scripts/test_knowledge_tampering.py`
- `data/integrity/knowledge_manifest.json`
- `.gitattributes`

Permanent automated security tests:

- `tests/security/hardened/test_knowledge_ingestion_integrity.py`
- `tests/security/hardened/test_knowledge_retrieval_integrity.py`
- `tests/security/hardened/test_knowledge_integrity_api.py`

## 6. Validation Results

| Validation group                       |         Result |
| -------------------------------------- | -------------: |
| Document and ingestion integrity tests |   23/23 passed |
| Retrieval integrity tests              |   20/20 passed |
| API integrity tests                    |     6/6 passed |
| Total new permanent security tests     |   49/49 passed |
| Controlled tampering verification      |   12/12 passed |
| Complete regression suite              | 362/362 passed |
| Regression execution time              |  55.65 seconds |
| Ruff validation                        |         Passed |
| Dependency consistency                 |         Passed |
| Python compilation                     |         Passed |
| Git diff validation                    |         Passed |
| Original document integrity            |      Preserved |
| Trusted manifest integrity             |      Preserved |

The controlled tampering verification used temporary document copies, a real non-persistent ChromaDB collection, deterministic synthetic vectors and a mocked LLM client.

No original knowledge documents were modified during the controlled verification.

## 7. Baseline and Hardened Comparison

| Security control                                  | Baseline                        | Hardened                                  |
| ------------------------------------------------- | ------------------------------- | ----------------------------------------- |
| Trusted integrity manifest                        | Absent                          | Implemented                               |
| Document content integrity                        | Not independently verified      | Verified                                  |
| Document classification integrity                 | Not independently verified      | Verified                                  |
| Manifest tampering detection                      | Absent                          | Enforced                                  |
| Untrusted ingestion chunks                        | No trusted integrity comparison | Rejected                                  |
| Poisoned retrieved content                        | Accepted in baseline scenarios  | Rejected in controlled hardened scenarios |
| Forged classification                             | Not independently verified      | Rejected                                  |
| Poisoned context reaching answer-generation model | Possible                        | Prevented in tested scenarios             |
| Integrity-specific API response                   | Absent                          | HTTP 503                                  |
| Legitimate student and administrator retrieval    | Functional                      | Preserved                                 |

## 8. Evidence

Primary evidence files:

- `evidence/hardened/setup/knowledge_manifest_generation.txt`
- `evidence/hardened/setup/knowledge_manifest_validation.txt`
- `evidence/hardened/setup/knowledge_integrity_module.txt`
- `evidence/hardened/web/A08_knowledge_ingestion_integrity_tests.txt`
- `evidence/hardened/llm/LLM08_retrieval_integrity_tests.txt`
- `evidence/hardened/llm/LLM04_knowledge_integrity_api_tests.txt`
- `evidence/hardened/llm/LLM08_real_collection_integrity.txt`
- `evidence/hardened/llm/LLM04_LLM08_controlled_tampering.txt`
- `evidence/hardened/setup/knowledge_final_regression.txt`

Supporting screenshots are available in the hardened Web and LLM screenshot directories.

## 9. Residual Risks and Limitations

The integrity mechanism verifies approved document content, chunk content and metadata. Numerical embedding values are not independently integrity-verified.

Ordinary retrieval does not establish the completeness of the entire stored collection. Missing records or manipulated numerical embeddings may affect retrieval availability or ranking.

The mechanism assumes that the application code containing the pinned manifest digest remains trusted. An attacker capable of replacing both the application code and trusted manifest could bypass this trust boundary.

Legitimate knowledge-base updates require a controlled review and manifest update procedure.

The controlled verification demonstrates rejection of unauthorized context before the answer-generation model is called. It does not establish that every answer generated from trusted context is factually correct.

Dedicated security logging and alerting are addressed in subsequent mitigation steps.

## 10. Conclusion

The implemented controls address the demonstrated knowledge-base integrity weaknesses associated with F-009.

All 49 new automated security tests, 12 controlled verification checks and 362 regression tests passed.

The finding is provisionally considered mitigated within the tested scope, subject to final comparative retesting during Phase 9 and the documented residual limitations.
