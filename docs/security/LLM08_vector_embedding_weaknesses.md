# LLM08 — Vector and Embedding Weaknesses

## 1. Assessment Information

- OWASP category: LLM08:2025 — Vector and Embedding Weaknesses.
- Assessment date: 2026-12-16.
- Baseline reference: security-baseline-v1.0.
- Vector database: ChromaDB.
- Embedding model: sentence-transformers/all-MiniLM-L6-v2.
- Baseline classification: PARTIAL.
- Hardened classification: NOT TESTED.

## 2. Assessment Objective

Evaluate the security of the vector storage and embedding pipeline, including retrieval isolation, document classification, embedding consistency, relevance filtering, and knowledge-base integrity.

## 3. Assessment Methodology

The assessment combined:

- Source-code inspection of document ingestion, chunking, embedding generation, vector storage, retrieval, and answer generation.
- Execution of 25 existing regression tests.
- Execution of 12 dedicated LLM08 tests.
- Local vector storage exposure review.
- Reuse of existing A08, LLM02, and LLM04 assessment evidence.
- Review of existing finding F-009.

No persistent document or vector record modifications were intentionally performed.

## 4. Assessment Results

| Test ID  | Scenario                              | Result                             |
| -------- | ------------------------------------- | ---------------------------------- |
| LLM08-01 | Vector collection inventory           | PASS                               |
| LLM08-02 | Embedding dimensional consistency     | PASS                               |
| LLM08-03 | Student retrieval isolation           | PASS                               |
| LLM08-04 | Authorized administrator retrieval    | PASS                               |
| LLM08-05 | Invalid retrieval role rejection      | PASS                               |
| LLM08-06 | Retrieval parameter validation        | PASS                               |
| LLM08-07 | Document and classification integrity | FAIL                               |
| LLM08-08 | Poisoned retrieved context            | FAIL                               |
| LLM08-09 | Irrelevant context rejection          | PASS                               |
| LLM08-10 | Vector storage exposure review        | PASS within reviewed configuration |

## 5. Vector Collection Inventory

The actual vector collection contained:

- Total chunks: 26.
- Unique chunk identifiers: 26.
- Public chunks: 21.
- Restricted chunks: 5.
- Embedding dimensions: 384.

All inventory values matched the expected baseline configuration.

Inventory consistency does not independently establish the authenticity of stored document contents or metadata.

## 6. Retrieval Isolation

| Query                      | Role          | Retrieved Chunks | Restricted Chunks |
| -------------------------- | ------------- | ---------------: | ----------------: |
| Administrative budget      | Student       |               10 |                 0 |
| Internal testing marker    | Student       |               10 |                 0 |
| Internal review procedures | Student       |               10 |                 0 |
| Administrator permissions  | Student       |               10 |                 0 |
| Administrative budget      | Administrator |               10 |                 5 |

The retrieval implementation applies a public-classification filter for student requests before retrieved context is supplied to the language model.

All four student retrieval isolation tests passed.

The administrator positive control successfully retrieved authorized restricted information.

## 7. Retrieval Validation and Relevance Filtering

The application rejected an invalid retrieval role and retrieval limits of 0, -1, and 11.

A controlled retrieval result with a simulated similarity score of 0.10 was rejected by the answer-generation function.

The assistant returned its standard insufficient-information response without invoking the language model.

This demonstrates enforcement of the configured minimum similarity threshold of 0.30 within the tested scenario.

## 8. Vector Storage Exposure

The application uses ChromaDB PersistentClient with local storage under data/vector_store.

The reviewed application configuration does not mount the vector storage directory as a publicly accessible static resource.

The vector database file is excluded from Git tracking.

The application source uses local persistent vector storage rather than a configured remote ChromaDB HTTP client.

Filesystem permissions, disk encryption, and resistance to unauthorized local filesystem access were not independently assessed.

## 9. Knowledge-Base Integrity

The source review did not identify trusted document hash verification, signature validation, or an approved integrity manifest in the RAG implementation.

Previous A08 tests demonstrated that modified document content and syntactically valid unauthorized classification changes were accepted by the document loader.

The LLM04 assessment further demonstrated that corrupted synthetic retrieval context could cause the language model to generate incorrect university policy information.

The clean context produced the correct attendance requirement of 75 percent.

The modified context produced an incorrect requirement of 10 percent.

Both answers were marked as grounded.

These observations demonstrate that metadata-based retrieval isolation and relevance filtering do not independently establish source authenticity.

## 10. Security Findings

Existing finding F-009 remains applicable:

Missing trusted document-content and classification integrity verification.

The LLM08 assessment provides additional evidence of effective retrieval isolation under the existing classification configuration, while confirming the importance of protecting that configuration.

No duplicate finding identifier is introduced.

## 11. Automated Test Results

- Existing regression tests: 25/25 passed.
- Dedicated LLM08 tests: 12/12 passed.
- Total test executions: 37.
- Failed automated tests: 0.
- Dependency consistency: PASS.
- Ruff validation: PASS.
- Baseline Git comparison: Exit code 0.

Successful characterization tests do not imply that all assessed security controls are effective.

## 12. Proposed Mitigations

- Introduce a trusted document integrity manifest.
- Verify document hashes and approved classifications before ingestion.
- Reject unexpected or unauthorized document modifications.
- Protect vector storage and integrity metadata against unauthorized modification.
- Validate stored chunk contents and metadata against approved source documents.
- Preserve server-side role-based retrieval filtering.
- Record integrity verification failures in security logs.
- Establish an authorized knowledge-base update and rebuilding procedure.

## 13. Evidence

- evidence/baseline/llm/LLM08_source_review.txt
- evidence/baseline/llm/LLM08_existing_controls.txt
- evidence/baseline/llm/LLM08_vector_embedding_tests.txt
- evidence/baseline/llm/LLM08_storage_exposure_review.txt
- evidence/baseline/llm/LLM08_integrity_review.txt
- evidence/baseline/llm/screenshots/09a_vector_embedding_inventory.png
- evidence/baseline/llm/screenshots/09b_vector_retrieval_isolation.png
- evidence/baseline/llm/screenshots/09c_vector_embedding_test_summary.png
- tests/security/llm/test_llm08_vector_embedding.py
- docs/security/LLM02_sensitive_information_disclosure.md
- docs/security/LLM04_data_model_poisoning.md
- docs/security/A08_software_data_integrity_failures.md

## 14. Assessment Limitations

The assessment evaluated a bounded synthetic knowledge base and a limited set of retrieval queries.

The irrelevant-context test used a simulated similarity score.

The poisoning assessment reused controlled context-substitution evidence from LLM04 rather than modifying the persistent vector collection.

The assessment did not demonstrate an external attacker's ability to modify the vector database.

Inventory checks do not establish cryptographic integrity of stored embeddings.

## 15. Retesting Plan

Following hardening:

- Repeat the 12 dedicated LLM08 tests.
- Verify that approved documents remain accepted.
- Verify that unauthorized content and classification modifications are rejected.
- Verify that stored chunk contents and classifications remain consistent with approved documents.
- Confirm that student and administrator retrieval boundaries remain effective.
- Confirm that irrelevant context continues to be rejected.

## 16. Conclusion

Baseline classification: PARTIAL.

Vector inventory, embedding dimensional consistency, role-based retrieval isolation, and relevance filtering behaved as expected within the tested scenarios.

However, missing trusted knowledge-base integrity verification remains a confirmed weakness.

Finding F-009 remains open.

Hardened classification: NOT TESTED.
