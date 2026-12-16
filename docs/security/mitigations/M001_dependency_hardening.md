# Dependency Security Hardening

## 1. Identification

- Mitigation: M-001
- Related findings: F-001, F-002, F-003, F-004
- OWASP Web: A03:2025 Software Supply Chain Failures
- OWASP LLM: LLM03:2025 Supply Chain
- Implementation date: 2026-12-16
- Baseline tag: security-baseline-v1.0

## 2. Baseline Findings

The baseline PyPI vulnerability assessment identified:

- 53 raw vulnerability records.
- 45 unique package-advisory combinations.
- Four affected dependencies.
- One skipped dependency.

Affected packages:

| Package | Version | Unique advisories |
|---|---|---:|
| ChromaDB | 1.5.9 | 4 |
| filelock | 4.2.4 | 30 |
| orjson | 3.13.0 | 4 |
| Starlette | 0.46.2 | 7 |

## 3. Implemented Mitigation

The following controlled upgrades were performed:

| Package | Baseline | Hardened |
|---|---|---|
| filelock | 4.2.4 | 4.6.1 |
| FastAPI | 0.115.12 | 0.168.1 |
| Starlette | 0.46.2 | 1.10.0 |

HTTPX 0.28.1 was retained.

FastAPI was upgraded to maintain compatibility with the
selected Starlette version.

Dependency resolution was evaluated using pip dry-run
reports before installation.

The original dependency versions were retained in Git
through the baseline tag.

The requirements file was updated to reflect the
validated dependency versions.

## 4. Compatibility and Recovery

The selected dependency upgrades passed:

- Package version validation.
- Dependency consistency verification.
- FastAPI and Starlette runtime compatibility testing.
- HTTP health endpoint validation.
- Complete automated regression testing.
- Ruff source validation.

The final regression suite completed with:

- 233 passing tests.
- Zero failed tests.
- Execution time: 39.20 seconds.

A Windows terminal encoding issue occurred during package
metadata inspection.

The original dependencies were temporarily restored
using the rollback procedure.

UTF-8 output configuration and importlib.metadata
inspection resolved the terminal output issue.

The selected upgrades were subsequently reinstalled
and the complete regression suite passed again.

## 5. Hardened PyPI Vulnerability Assessment

| Metric | Baseline | Hardened |
|---|---:|---:|
| Raw vulnerability records | 53 | 9 |
| Unique package-advisory combinations | 45 | 8 |
| Affected packages | 4 | 2 |
| Skipped packages | 1 | 1 |

Comparison results:

- Baseline advisories no longer reported: 37.
- Remaining baseline advisories: 8.
- Newly reported advisories: 0.
- Previously affected advisories not reassessed: 0.
- Net reported advisory reduction: 82.22 percent.

## 6. Secondary OSV Assessment

The hardened OSV audit assessed 116 dependency entries
without skipped entries.

Results:

- Raw vulnerability records: 12.
- Unique package-advisory combinations: 8.
- Affected packages: 2.

Both vulnerability databases identified ChromaDB and
orjson as the remaining affected dependencies.

The results of the two vulnerability databases are
reported separately to avoid double counting.

## 7. Finding-Level Mitigation Status

| Finding | Package | Before | After | Status |
|---|---|---:|---:|---|
| F-001 | ChromaDB | 4 | 4 | Open - residual risk |
| F-002 | filelock | 30 | 0 | Mitigated in current scans |
| F-003 | orjson | 4 | 4 | Open - residual risk |
| F-004 | Starlette | 7 | 0 | Mitigated in current scans |

The mitigation status refers to the observed dependency
audit results and does not establish the absence of
all possible vulnerabilities.

Final finding closure remains subject to the consolidated
security reassessment and applicable instructor review.

## 8. Residual Risks

ChromaDB 1.5.9 and orjson 3.13.0 remain affected by
reported advisories.

The baseline PyPI advisory records did not provide
fixed versions for these advisories.

No unsupported dependency replacement was performed.

Existing compensating controls include:

- Localhost-only application deployment.
- Synthetic university data.
- No public exposure of the vector database.
- Restricted application functionality.
- Role-based authorization.
- Controlled dependency versions.

These controls reduce certain exposure paths but do not
eliminate the underlying dependency vulnerabilities.

The PyPI audit skipped one dependency. The secondary
OSV assessment reported no skipped entries.

An absence of reported advisories is not proof that a
dependency is free of vulnerabilities.

The advisory databases may change over time.

## 9. Evidence

- evidence/baseline/web/A03_pip_audit.json
- evidence/baseline/web/A03_osv_audit.json
- evidence/hardened/web/A03_pip_audit.json
- evidence/hardened/web/A03_osv_audit.json
- evidence/comparison/A03_dependency_comparison.json
- evidence/comparison/A03_dependency_comparison.txt
- evidence/hardened/setup/dependency_regression_retest.txt
- evidence/hardened/setup/dependency_rollback_observation.txt
- evidence/hardened/setup/requirements_validation.txt
- evidence/hardened/web/A03_osv_audit_summary.txt

Screenshots:

- evidence/hardened/web/screenshots/A03_01_dependency_vulnerability_comparison.png
- evidence/hardened/web/screenshots/A03_02_hardened_osv_audit.png

## 10. Conclusion

The controlled dependency upgrades reduced the number
of reported unique package-advisory combinations from
45 to 8, representing an 82.22 percent reduction.

All 233 existing automated tests continued to pass.

Two package-level findings were mitigated according to
the current vulnerability scans, while two findings
remain open as documented residual risks.

The dependency hardening step is complete, but the
overall software supply chain assessment retains
unresolved security risks.
