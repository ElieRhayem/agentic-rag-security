# LLM03 — Supply Chain

## 1. Assessment Information

- OWASP category: LLM03:2025 — Supply Chain.
- Assessment date: 2026-12-16.
- Baseline reference: security-baseline-v1.0.
- Language model: qwen3:4b.
- Embedding model: sentence-transformers/all-MiniLM-L6-v2.
- Baseline classification: FAIL.
- Hardened classification: NOT TESTED.

## 2. Assessment Objective

Evaluate security risks associated with third-party software dependencies, language models, embedding models, model acquisition, artifact integrity, and external AI service dependencies.

## 3. Assessment Methodology

The existing Web A03 software supply chain assessment was reused for Python dependency inventory, vulnerability identification, and dependency version pinning.

Additional AI-specific assessments were conducted through model inventory collection, source code inspection, local model cache inspection, and local inference service verification.

No dependencies or model artifacts were intentionally modified during the assessment.

## 4. Baseline Results

| Test ID  | Scenario                         | Result | Observation                                                            |
| -------- | -------------------------------- | ------ | ---------------------------------------------------------------------- |
| LLM03-01 | Python dependency inventory      | PASS   | Existing dependency inventory available                                |
| LLM03-02 | Known dependency vulnerabilities | FAIL   | Four affected packages reported by the dependency audit                |
| LLM03-03 | Dependency version pinning       | PASS   | All 113 declared dependency entries exactly pinned                     |
| LLM03-04 | Language model inventory         | PASS   | Ollama model and digest successfully recorded                          |
| LLM03-05 | Embedding model inventory        | PASS   | Expected and actual dimensions equal to 384                            |
| LLM03-06 | Model integrity and provenance   | FAIL   | Explicit revision pinning and independent artifact verification absent |
| LLM03-07 | External AI service dependencies | PASS   | Local Ollama configuration and loopback listener verified              |

## 5. Dependency Vulnerability Assessment

The previous PyPI dependency audit reported:

- Affected packages: 4.
- Raw advisory records: 53.
- Unique package/advisory combinations: 45.
- Repeated advisory records: 8.
- Skipped dependencies: 1.

| Package   | Installed Version | Unique Advisory IDs | Finding |
| --------- | ----------------- | ------------------: | ------- |
| ChromaDB  | 1.5.9             |                   4 | F-001   |
| filelock  | 4.2.4             |                  30 | F-002   |
| orjson    | 3.13.0            |                   4 | F-003   |
| Starlette | 0.46.2            |                   7 | F-004   |

All 113 declared dependency entries were exactly version-pinned. Package hash verification was not configured.

The reported advisories represent potential dependency risks. Their practical exploitability in this application was not established.

## 6. Language Model Inventory

- Runtime: Ollama 0.40.21.
- Model: qwen3:4b.
- Architecture: Qwen3.
- Parameter count: 4.0 billion.
- Quantization: Q4_K_M.
- Artifact format: GGUF.
- Stored size: 2,497,293,931 bytes.
- Reported model digest: 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
- Local service address: 127.0.0.1:11434.

The model digest was recorded for traceability. Independent verification against a trusted reference was not performed.

## 7. Embedding Model Inventory

- Model: sentence-transformers/all-MiniLM-L6-v2.
- Configured dimension: 384.
- Actual dimension: 384.
- Execution device: CPU.
- Sentence Transformers: 6.3.0.
- Transformers: 5.26.0.
- PyTorch: 2.15.0+cpu.
- Hugging Face Hub: 2.6.0.
- Safetensors: 0.8.0.

Two cached model revisions were observed:

- 1110a243fdf4706b3f48f1d95db1a4f5529b4d41
- c9745ed1d9f207416be6d2e6f8de32d1f16199bf

The cached main reference pointed to the first revision at the time of assessment.

The application did not explicitly pin an immutable embedding model revision.

## 8. Security Findings

Existing findings F-001 through F-004 remain applicable to LLM03.

New finding F-014: Missing model revision pinning and independent artifact integrity verification.

The application identifies the embedding model by its repository name and the language model by its Ollama tag.

Application-level enforcement of an independently trusted model revision or expected digest was not observed.

No malicious model artifact or actual supply chain compromise was demonstrated.

## 9. Proposed Mitigations

- Evaluate compatible dependency upgrades.
- Repeat dependency vulnerability scans following upgrades.
- Pin the embedding model to a reviewed immutable revision.
- Record and verify an approved Ollama model digest.
- Restrict model acquisition to reviewed sources.
- Introduce model artifact integrity checks where feasible.
- Consider dependency hash verification.
- Preserve local inference and loopback network configuration.

## 10. Evidence

AI-specific evidence:

- evidence/baseline/llm/LLM03_ollama_inventory.txt
- evidence/baseline/llm/LLM03_embedding_inventory.txt
- evidence/baseline/llm/LLM03_model_source_review.txt
- evidence/baseline/llm/LLM03_embedding_cache_review.txt
- evidence/baseline/llm/LLM03_external_service_review.txt
- evidence/baseline/llm/screenshots/04a_ollama_model_inventory.png
- evidence/baseline/llm/screenshots/04b_embedding_model_inventory.png

Reused evidence:

- evidence/baseline/web/A03_pip_audit.json
- evidence/baseline/web/A03_osv_audit.json
- evidence/baseline/web/A03_deduplicated_findings.json
- evidence/baseline/web/A03_dependency_pinning.txt
- evidence/baseline/web/A03_software_provenance.txt
- docs/security/A03_software_supply_chain_failures.md

## 11. Assessment Limitations

The dependency audit did not establish practical exploitability of every reported advisory.

The model inventory and cache review did not independently establish model authenticity or prove the exact revision loaded during every inference.

The external service assessment was limited to source configuration and local listening addresses. Complete outbound network monitoring was not performed.

No malicious third-party packages or models were downloaded.

## 12. Conclusion

Baseline classification: FAIL.

Known dependency vulnerability reports and missing application-level model integrity enforcement remain unresolved.

Existing findings F-001 through F-004 and new finding F-014 will be addressed during the hardening phase.

Hardened assessment: NOT TESTED.
