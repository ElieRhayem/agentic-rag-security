import json
from pathlib import Path

BASELINE_PATH = Path(
    "evidence/baseline/web/A03_pip_audit.json"
)

HARDENED_PATH = Path(
    "evidence/hardened/web/A03_pip_audit.json"
)

OUTPUT_PATH = Path(
    "evidence/comparison/A03_dependency_comparison.json"
)


def load_audit(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))

    findings = {}
    versions = {}
    skipped = {}
    raw_count = 0

    for dependency in data["dependencies"]:
        name = dependency["name"].lower()

        if dependency.get("skip_reason"):
            skipped[name] = dependency["skip_reason"]
            continue

        versions[name] = dependency.get("version")

        for vulnerability in dependency.get("vulns", []):
            raw_count += 1

            key = (name, vulnerability["id"])

            findings[key] = {
                "package": name,
                "version": dependency.get("version"),
                "advisory": vulnerability["id"],
                "fix_versions": vulnerability.get(
                    "fix_versions", []
                ),
            }

    return {
        "findings": findings,
        "versions": versions,
        "skipped": skipped,
        "raw_count": raw_count,
    }


baseline = load_audit(BASELINE_PATH)
hardened = load_audit(HARDENED_PATH)

baseline_keys = set(baseline["findings"])
hardened_keys = set(hardened["findings"])

comparable_packages = (
    set(baseline["versions"])
    & set(hardened["versions"])
)

not_reassessed = {
    key for key in baseline_keys
    if key[0] not in comparable_packages
}

no_longer_reported = (
    baseline_keys - hardened_keys - not_reassessed
)

remaining = baseline_keys & hardened_keys
newly_reported = hardened_keys - baseline_keys

print("=== DEPENDENCY SECURITY COMPARISON ===")

print("\nBaseline:")
print("Raw records:", baseline["raw_count"])
print("Unique advisories:", len(baseline_keys))
print("Affected packages:", len({k[0] for k in baseline_keys}))
print("Skipped packages:", len(baseline["skipped"]))

print("\nHardened:")
print("Raw records:", hardened["raw_count"])
print("Unique advisories:", len(hardened_keys))
print("Affected packages:", len({k[0] for k in hardened_keys}))
print("Skipped packages:", len(hardened["skipped"]))

print("\nComparison:")
print("No longer reported:", len(no_longer_reported))
print("Remaining:", len(remaining))
print("Newly reported:", len(newly_reported))
print("Not reassessed:", len(not_reassessed))

print("\n=== PACKAGE-LEVEL COMPARISON ===")

packages = sorted(
    {key[0] for key in baseline_keys | hardened_keys}
)

package_results = []

for package in packages:
    before = sum(key[0] == package for key in baseline_keys)
    after = sum(key[0] == package for key in hardened_keys)

    old_version = baseline["versions"].get(package, "Unavailable")
    new_version = hardened["versions"].get(package, "Unavailable")

    print(f"\n{package}")
    print(f"Version: {old_version} -> {new_version}")
    print(f"Advisories: {before} -> {after}")

    package_results.append({
        "package": package,
        "baseline_version": old_version,
        "hardened_version": new_version,
        "baseline_advisories": before,
        "hardened_advisories": after,
        "reassessed": package in comparable_packages,
    })

reduction = (
    (len(baseline_keys) - len(hardened_keys))
    / len(baseline_keys) * 100
    if baseline_keys else 0
)

print(f"\nNet reported advisory reduction: {reduction:.2f}%")

report = {
    "baseline_unique_advisories": len(baseline_keys),
    "hardened_unique_advisories": len(hardened_keys),
    "baseline_raw_records": baseline["raw_count"],
    "hardened_raw_records": hardened["raw_count"],
    "baseline_skipped": baseline["skipped"],
    "hardened_skipped": hardened["skipped"],
    "no_longer_reported": [
        baseline["findings"][key]
        for key in sorted(no_longer_reported)
    ],
    "remaining": [
        hardened["findings"][key]
        for key in sorted(remaining)
    ],
    "newly_reported": [
        hardened["findings"][key]
        for key in sorted(newly_reported)
    ],
    "not_reassessed": [
        baseline["findings"][key]
        for key in sorted(not_reassessed)
    ],
    "package_comparison": package_results,
    "net_reported_reduction_percentage": round(reduction, 2),
}

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH.write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print("\nComparison saved:", OUTPUT_PATH)
print("DEPENDENCY_SECURITY_COMPARISON_COMPLETED")
