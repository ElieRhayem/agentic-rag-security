
"""Analyze and deduplicate dependency vulnerability records."""

import json
from pathlib import Path

AUDIT_PATH = Path(
    "evidence/baseline/web/A03_pip_audit.json"
)

OUTPUT_PATH = Path(
    "evidence/baseline/web/A03_deduplicated_findings.json"
)


def main():
    report = json.loads(
        AUDIT_PATH.read_text(encoding="utf-8-sig")
    )

    dependencies = report["dependencies"]

    raw_count = 0
    unique_count = 0
    skipped = []
    findings = []

    print("=" * 70)
    print("A03 - DEDUPLICATED VULNERABILITY FINDINGS")
    print("=" * 70)

    for dependency in dependencies:
        name = dependency["name"]
        version = dependency.get("version", "Unknown")

        if dependency.get("skip_reason"):
            skipped.append({
                "name": name,
                "version": version,
                "reason": dependency["skip_reason"],
            })
            continue

        vulnerabilities = dependency.get("vulns", [])

        if not vulnerabilities:
            continue

        raw_count += len(vulnerabilities)

        unique = {}

        for vulnerability in vulnerabilities:
            identifier = vulnerability["id"]

            if identifier not in unique:
                unique[identifier] = {
                    "id": identifier,
                    "aliases": set(),
                    "fix_versions": set(),
                }

            unique[identifier]["aliases"].update(
                vulnerability.get("aliases", [])
            )

            unique[identifier]["fix_versions"].update(
                vulnerability.get("fix_versions", [])
            )

        records = []

        for identifier in sorted(unique):
            vulnerability = unique[identifier]

            records.append({
                "id": identifier,
                "aliases": sorted(
                    vulnerability["aliases"]
                ),
                "fix_versions": sorted(
                    vulnerability["fix_versions"]
                ),
            })

        unique_count += len(records)

        findings.append({
            "package": name,
            "installed_version": version,
            "raw_records": len(vulnerabilities),
            "unique_identifiers": len(records),
            "vulnerabilities": records,
        })

        print("-" * 70)
        print("Package:", name)
        print("Installed version:", version)
        print("Raw records:", len(vulnerabilities))
        print("Unique vulnerability IDs:", len(records))
        print(
            "Repeated records:",
            len(vulnerabilities) - len(records),
        )

        fixed_versions = sorted({
            version
            for record in records
            for version in record["fix_versions"]
        })

        print(
            "Reported fixed versions:",
            ", ".join(fixed_versions)
            or "Not specified",
        )

    summary = {
        "dependency_entries": len(dependencies),
        "assessed_dependencies": (
            len(dependencies) - len(skipped)
        ),
        "skipped_dependencies": skipped,
        "affected_packages": len(findings),
        "raw_vulnerability_records": raw_count,
        "unique_vulnerability_ids": unique_count,
        "repeated_records": raw_count - unique_count,
        "findings": findings,
    }

    OUTPUT_PATH.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )

    print("=" * 70)
    print("Affected packages:", len(findings))
    print("Raw vulnerability records:", raw_count)
    print("Unique vulnerability IDs:", unique_count)
    print("Repeated records:", raw_count - unique_count)
    print("Skipped dependencies:", len(skipped))

    print("\nA03_DEDUPLICATED_FINDINGS_GENERATED")


if __name__ == "__main__":
    main()