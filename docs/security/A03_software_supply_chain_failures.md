# A03:2025 — Software Supply Chain Failures

## 1. Assessment Identification

- Category: OWASP A03:2025 — Software Supply Chain Failures
- Related LLM category: LLM03:2025 — Supply Chain
- Application: Northbridge University Policy Assistant
- Baseline tag: security-baseline-v1.0
- Baseline commit: 7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f
- Baseline classification: FAIL
- Hardened classification: NOT TESTED

## 2. Assessment Objective

Evaluate dependency management, installed software versions, known dependency vulnerabilities, version pinning and available software provenance controls.

The assessment was performed without modifying the application implementation or its installed dependencies.

## 3. Assessment Methodology

The assessment consisted of:

- Comparing installed dependencies with requirements.txt.
- Checking dependency compatibility using pip check.
- Performing a vulnerability assessment using pip-audit 2.10.1 and the PyPI vulnerability service.
- Deduplicating repeated vulnerability identifiers.
- Performing a secondary assessment using the OSV vulnerability service.
- Reviewing dependency version pinning.
- Reconciling the declared and audited package inventories.
- Reviewing available installation metadata.

The vulnerability assessment tool was installed in a separate virtual environment to preserve the original application dependencies.

## 4. Test Results

| Test ID    | Description                               | Observed result                                                                                         | Classification |
| ---------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------- | -------------- |
| WEB-A03-01 | Dependency inventory consistency          | 113 declared entries matched 113 installed entries                                                      | PASS           |
| WEB-A03-02 | Known dependency vulnerability assessment | Four affected packages reported by both vulnerability services                                          | FAIL           |
| WEB-A03-03 | Exact dependency version pinning          | All 113 declared dependencies were exactly pinned                                                       | PASS           |
| WEB-A03-04 | Software provenance and integrity         | Installation metadata available, but cryptographic authenticity and dependency hashes were not verified | PARTIAL        |

## 5. Primary Vulnerability Assessment

The PyPI vulnerability service reported 53 vulnerability records across four installed packages.

Deduplication of identical identifiers within each package produced the following results:

| Package   | Installed version | Raw records | Unique identifiers |
| --------- | ----------------- | ----------: | -----------------: |
| ChromaDB  | 1.5.9             |           5 |                  4 |
| filelock  | 4.2.4             |          30 |                 30 |
| orjson    | 3.13.0            |           4 |                  4 |
| Starlette | 0.46.2            |          14 |                  7 |
| Total     |                   |          53 |                 45 |

Eight repeated records were identified.

The primary assessment included 116 dependency entries, of which 115 were assessed. The CPU-specific PyTorch distribution was skipped because the service could not locate the corresponding distribution.

The deduplicated count represents unique identifiers within each affected package and does not establish that every identifier represents a distinct underlying vulnerability.

## 6. Secondary OSV Assessment

The secondary assessment included 116 dependency entries, with no skipped entries.

| Package   | Vulnerability records |
| --------- | --------------------: |
| ChromaDB  |                     8 |
| filelock  |                    30 |
| orjson    |                     4 |
| Starlette |                    14 |
| Total     |                    56 |

Both services identified the same four affected packages.

The OSV service included PyTorch 2.15.0+cpu and reported no vulnerability records for that distribution.

The vulnerability counts from the two services are not combined because their advisory records may overlap.

## 7. Dependency Inventory and Pinning

The application declared 113 dependency entries, all of which matched the installed dependency inventory.

The vulnerability assessment inventory contained three additional packaging tools:

- pip 26.3
- setuptools 84.2.1
- wheel 0.48.0

No declared packages were missing from the assessment inventory.

All 113 declared dependencies were exactly version-pinned. However, dependency artifact hash verification was not configured in requirements.txt.

## 8. Software Provenance

Installation metadata was available for the four affected packages and PyTorch.

All five packages reported pip as their installer and contained RECORD metadata.

The presence of this metadata does not independently establish package authenticity or demonstrate that installed files have not been modified.

Cryptographic package authenticity was not independently verified.

## 9. Identified Findings

The following findings were added to the security findings register:

- F-001: Known vulnerabilities reported for ChromaDB 1.5.9.
- F-002: Known vulnerabilities reported for filelock 4.2.4.
- F-003: Known vulnerabilities reported for orjson 3.13.0.
- F-004: Known vulnerabilities reported for Starlette 0.46.2.

Dependency hash verification was also identified as a potential hardening opportunity.

## 10. Potential Security Impact

Vulnerable software dependencies may introduce security weaknesses even when application-specific controls are implemented correctly.

The actual impact depends on the affected functionality, dependency configuration, advisory applicability and whether vulnerable execution paths are reachable.

No exploitation of the reported dependency vulnerabilities was attempted.

## 11. Proposed Mitigation

- Review upstream advisories and their applicability.
- Evaluate compatible patched versions.
- Assess framework compatibility before upgrading Starlette and FastAPI.
- Investigate compensating controls when patched releases are unavailable.
- Evaluate dependency integrity verification.
- Repeat dependency vulnerability assessments after approved changes.
- Execute functional and security regression tests.

## 12. Supporting Evidence

- evidence/baseline/web/A03_dependency_inventory.txt
- evidence/baseline/web/A03_pip_audit.json
- evidence/baseline/web/A03_vulnerability_summary.txt
- evidence/baseline/web/A03_deduplicated_findings.json
- evidence/baseline/web/A03_deduplicated_summary.txt
- evidence/baseline/web/A03_osv_audit.json
- evidence/baseline/web/A03_osv_summary.txt
- evidence/baseline/web/A03_dependency_pinning.txt
- evidence/baseline/web/A03_inventory_reconciliation.txt
- evidence/baseline/web/A03_software_provenance.txt
- evidence/baseline/web/screenshots/06_dependency_vulnerability_assessment.png
- evidence/baseline/web/screenshots/06b_dependency_vulnerability_details.png

## 13. Assessment Limitations

The vulnerability findings are based on the installed versions and the records returned by the vulnerability services.

The individual advisories have not yet been independently validated against their upstream publications.

Application-specific exploitability has not been demonstrated.

The assessment does not establish the absence of unknown vulnerabilities, compromised packages or weaknesses outside the scanned Python dependency inventory.

The secondary service reported no PyTorch vulnerability records, but this does not guarantee that the distribution is free of vulnerabilities.

## 14. Conclusion

The application demonstrates consistent dependency management and exact version pinning.

However, both vulnerability services reported known vulnerabilities affecting four installed packages.

Therefore, the A03 baseline assessment is classified as FAIL.

The original application and dependency versions remain unchanged. Mitigation and subsequent verification will be performed during the hardening and retesting phases.
