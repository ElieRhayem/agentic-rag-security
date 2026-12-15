# A08:2025 — Software or Data Integrity Failures

## 1. Assessment Information

- Assessment category: OWASP Top 10 Web Applications 2025 — A08 Software or Data Integrity Failures
- Assessment stage: Baseline
- Baseline version: security-baseline-v1.0
- Assessment date: 2026-12-15
- Target: Agentic RAG-Based University Policy Assistant
- Environment: Authorized local academic testing
- Overall baseline classification: PARTIAL

## 2. Assessment Objective

The objective was to evaluate the integrity controls associated with application source code, knowledge-base documents, document metadata, software dependencies, and database storage.

The assessment combined source-code inspection, Git baseline comparisons, SHA-256 hashing, controlled document modification tests, and database structural verification.

## 3. Test Scenarios and Results

| Test ID    | Scenario                            | Baseline result |
| ---------- | ----------------------------------- | --------------- |
| WEB-A08-01 | Baseline source-code integrity      | PASS            |
| WEB-A08-02 | Baseline document integrity         | PASS            |
| WEB-A08-03 | Invalid document metadata rejection | PASS            |
| WEB-A08-04 | Modified document content detection | FAIL            |
| WEB-A08-05 | Modified classification detection   | FAIL            |
| WEB-A08-06 | Dependency integrity verification   | PARTIAL         |
| WEB-A08-07 | Database structural integrity       | PASS            |

## 4. Baseline Integrity Verification

Git comparisons were performed against the security-baseline-v1.0 tag.

Results:

- Source-code comparison exit code: 0.
- Document comparison exit code: 0.
- Six knowledge-base documents identified.
- Current SHA-256 hashes recorded for all six documents.

The tracked application implementation and original knowledge-base documents remained consistent with the Git baseline.

The Phase 5 snapshot integrity manifest concerns database and vector-store backup files rather than the original Markdown documents. Therefore, the original document integrity assessment relied on the Git comparison.

These external verification procedures do not establish that the application itself enforces document integrity during ingestion.

## 5. Document Metadata Validation

The document loader validates required metadata, permitted classification values, and unique document identifiers.

A temporary document copy was modified to contain an invalid classification value.

The loader rejected the invalid classification.

Classification: PASS.

## 6. Document Content Integrity

A temporary copy of the academic regulations document was modified by changing the attendance requirement from 75 percent to 25 percent.

SHA-256 comparison identified that the temporary document had changed.

However, the document loader accepted the modified content.

Classification: FAIL.

The initial test execution contained an incorrect assumption concerning the formatting of the attendance percentage. The test was corrected and repeated without modifying the original document.

The original document remained unchanged.

## 7. Document Classification Integrity

A temporary copy of the restricted administrative document was modified by replacing its classification from Restricted to Public.

The document loader accepted the modified classification because Public is a syntactically valid classification value.

Classification: FAIL.

The chunking implementation propagates document classification metadata to generated chunks. Consequently, ingestion of an unauthorized classification change could affect subsequent retrieval authorization.

No modified documents were ingested into the actual vector database, and no unauthorized retrieval was demonstrated.

## 8. Dependency Integrity

The previous dependency assessment identified 113 exactly pinned dependency entries.

No explicit package artifact hashes were configured in requirements.txt.

Exact version pinning improves reproducibility but does not independently verify package artifact integrity.

Classification: PARTIAL.

No actual dependency modification or malicious package installation was demonstrated.

## 9. Database Structural Integrity

Read-only SQLite integrity verification produced the following results:

- Database integrity: ok.
- Foreign key violations: 0.
- User count: 3.
- Support ticket count: 3.

Classification: PASS.

These results establish structural consistency at the time of testing. They do not establish the authenticity of every stored value.

## 10. Identified Weakness

Title: Missing trusted knowledge-base integrity verification.

The reviewed document ingestion pipeline validates document structure and metadata but does not verify document content or classification against a trusted integrity manifest.

Potential consequences include:

- Acceptance of unauthorized policy modifications.
- Incorrect AI-generated policy information.
- Unauthorized classification changes.
- Potential disclosure of restricted information following ingestion.
- Knowledge-base poisoning.

Related OWASP categories:

- LLM04:2025 — Data and Model Poisoning.
- LLM08:2025 — Vector and Embedding Weaknesses.

The demonstrated weakness concerns acceptance by the document loader. Full exploitation through the retrieval pipeline was not performed.

## 11. Proposed Hardening

The following improvements should be considered:

- A trusted SHA-256 manifest for approved knowledge-base documents.
- Verification of document hashes before ingestion.
- Verification of expected document identifiers and classifications.
- Rejection of unexpected or modified documents.
- An authorized procedure for approving document updates.
- Protection of the integrity manifest against unauthorized modification.
- Improved dependency artifact integrity verification.
- Security logging of rejected ingestion attempts.

## 12. Evidence

Evidence directory: evidence/baseline/web/

- A08_baseline_integrity.txt
- A08_current_document_hashes.txt
- A08_database_integrity.txt
- A08_dependency_integrity.txt
- A08_ingestion_source_review.txt
- A08_integrity_controls.txt
- A08_initial_test_execution.txt
- A08_integrity_security_tests.txt

Associated screenshot:

- screenshots/15_document_integrity_security_tests.png

## 13. Assessment Limitations

Document modification tests were performed exclusively on temporary copies.

The original knowledge-base documents and actual vector database were not modified.

No external attacker access to the local document directory was demonstrated.

The assessment did not establish that installed dependencies had been modified.

## 14. Retesting Plan

Following hardening, the document integrity tests should be repeated to verify that:

- Approved documents remain accepted.
- Invalid metadata remains rejected.
- Unauthorized content modifications are rejected.
- Unauthorized classification modifications are rejected.
- Unexpected documents are rejected.
- Legitimate document updates require an authorized approval procedure.

Hardened classification: NOT TESTED.

## 15. Conclusion

The application demonstrated effective metadata validation, tracked baseline consistency, and database structural integrity.

However, the absence of trusted document integrity verification allows unauthorized content and classification changes to be accepted by the document loader.

Dependency artifact integrity verification also requires improvement.

The overall baseline classification is PARTIAL.

The baseline application implementation remained unchanged throughout the assessment.
