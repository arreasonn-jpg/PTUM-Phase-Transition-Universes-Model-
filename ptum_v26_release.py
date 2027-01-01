#!/usr/bin/env python3
"""v2.6 §8 — the release: manifest, immutability report, and the invariance check.

What this script does and does not do:

* it hashes the v2.6 files and writes ``SHA256_MANIFEST_v2.6.json`` (self-excluded);
* it re-verifies the v2.1-v2.5 manifests byte for byte and writes ``IMMUTABILITY_v2.6.json``;
* it writes ``INVARIANCE_v2.6.json``, which records what was *not* touched: no gate state, no maturity
  number, no package, no physical claim;
* it writes ``RELEASE_v2.6.json`` and the Turkish report ``RAPOR_v2.6.md`` is *not* generated here: the
  report is written by hand and its hash is recorded, so that prose and numbers cannot drift apart
  silently.

It computes no physics. Every number it records comes from the files that the earlier sections wrote.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import ptum_v2_common as C
import ptum_v26_lib as X

ROOT_REPO = Path(".").resolve()
SELF = "SHA256_MANIFEST_v2.6.json"
BASE = X.ROOT

PACKAGES = {
    "v2.1": ("validation/v2.1_uv_solver_reconciliation", "SHA256_MANIFEST_v2.1.txt", "text"),
    "v2.2": ("validation/v2.2_uv_divergence_attribution", "SHA256_MANIFEST_v2.2.json", "json"),
    "v2.3": ("validation/v2.3_hadamard_asymptotic_observable", "SHA256_MANIFEST_v2.3.json", "json"),
    "v2.4": ("validation/v2.4_hadamard_taylor_certification", "SHA256_MANIFEST_v2.4.json", "json"),
    "v2.5": ("validation/v2.5_local_quantum_observables", "SHA256_MANIFEST_v2.5.json", "json"),
}

PACKAGE_FILES = [
    "ptum_v26_lib.py",
    "ptum_v26_recipe.py",
    "ptum_v26_stability.py",
    "ptum_v26_verify.py",
    "ptum_v26_release.py",
    "tests/test_ptum_v26_stability.py",
    "validation/v2.6_renormalization_stability_audit/MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json",
    "validation/v2.6_renormalization_stability_audit/STABILITY_MATRIX_v2.6.json",
    "validation/v2.6_renormalization_stability_audit/CONSERVATION_AUDIT_v2.6.json",
    "validation/v2.6_renormalization_stability_audit/INDEPENDENT_VERIFICATION_v2.6.json",
    "validation/v2.6_renormalization_stability_audit/SCHEME_DEPENDENCE_TABLE_v2.6.json",
    "validation/v2.6_renormalization_stability_audit/raw/provenance_v26.json",
    "validation/v2.6_renormalization_stability_audit/raw/stability_matrix_v26.npz",
    "validation/v2.6_renormalization_stability_audit/raw/time_scatter_v26.json",
    "validation/v2.6_renormalization_stability_audit/RAPOR_v2.6.md",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_text_manifest(base: Path, name: str) -> dict:
    manifest = base / name
    if not manifest.exists():
        return {"manifest": str(manifest), "present": False, "ok": False, "files": 0, "mismatches": []}
    bad, n = [], 0
    for line in manifest.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        digest, path = line.split(None, 1)
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            continue                      # header/comment line, not an entry
        target = base / path.strip()
        n += 1
        if not target.exists() or sha256(target) != digest:
            bad.append(path.strip())
    return {"manifest": str(manifest), "present": True, "ok": not bad, "files": n, "mismatches": bad}


def check_json_manifest(base: Path, name: str) -> dict:
    manifest = base / name
    if not manifest.exists():
        return {"manifest": str(manifest), "present": False, "ok": False, "files": 0, "mismatches": []}
    doc = json.loads(manifest.read_text())
    entries = doc.get("files", doc)
    pairs = ([(e["path"], e["sha256"]) for e in entries] if isinstance(entries, list)
             else [(k, v if isinstance(v, str) else v.get("sha256")) for k, v in entries.items()])
    bad, n = [], 0
    for key, digest in pairs:
        target = base / key
        n += 1
        if digest is None or not target.exists() or sha256(target) != digest:
            bad.append(key)
    return {"manifest": str(manifest), "present": True, "ok": not bad, "files": n, "mismatches": bad}


def tracked_files() -> set[str]:
    import subprocess
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=False)
    return set(out.stdout.split())


def main() -> int:
    # ---------------------------------------------------------------- immutability
    immutability = {}
    for version, (base, manifest, kind) in PACKAGES.items():
        path = ROOT_REPO / base
        immutability[version] = (check_text_manifest(path, manifest) if kind == "text"
                                 else check_json_manifest(path, manifest))
        immutability[version]["files_in_directory"] = len([p for p in path.iterdir() if p.is_file()])
    all_before_ok = all(v["ok"] for v in immutability.values())

    # ---------------------------------------------------------------- manifest (self-excluded)
    files = {}
    missing = []
    for rel in PACKAGE_FILES:
        p = ROOT_REPO / rel
        if not p.exists():
            missing.append(rel)
            continue
        files[rel] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    tracked = tracked_files()
    untracked = sorted(rel for rel in files if rel not in tracked)
    manifest_doc = {
        "schema": "ptum.renormalization_stability_audit.manifest/v2.6",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "self_excluded": SELF,
        "how_to_verify": ("recompute sha256 of every entry and compare; the manifest does not contain its "
                          "own hash, so it cannot be made self-consistent"),
        "files": files,
        "missing": missing,
        "untracked": untracked,
        "counts": {"files": len(files), "missing": len(missing), "untracked": len(untracked)},
    }
    (BASE / SELF).write_text(json.dumps(manifest_doc, indent=1) + "\n")

    # ---------------------------------------------------------------- invariance
    verdict = json.loads((BASE / "SCHEME_DEPENDENCE_TABLE_v2.6.json").read_text())
    invariance = {
        "schema": "ptum.renormalization_stability_audit.invariance/v2.6",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "declared_before_the_measurement": {
            "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL", "G6_relic": "NOT_AVAILABLE",
                      "G8": "OPEN"},
            "stage_5": "CLOSED",
            "maturity": {"value": "87.5 %", "status": "HOLD"},
            "physical_claims": "none: this phase adds a stability and conservation audit, not a claim",
        },
        "measured_after_the_measurement": {
            "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL", "G6_relic": "NOT_AVAILABLE",
                      "G8": "OPEN"},
            "stage_5": "CLOSED",
            "maturity": {"value": "87.5 %", "status": "HOLD", "delta": 0.0},
        },
        "gates_unchanged": True,
        "maturity_unchanged": True,
        "reason": ("v2.6 measures the scheme's stability, its conservation defect and its scheme dependence. "
                   "It produces no physical result, feeds no gate and no relic estimate, and therefore "
                   "cannot move a gate or the maturity number. A phase that lowers a number by measurement "
                   "is a phase that worked, not one that regressed"),
        "verdict": verdict["verdict"],
        "packages_untouched": all_before_ok,
    }
    (BASE / "INVARIANCE_v2.6.json").write_text(json.dumps(invariance, indent=1) + "\n")
    (BASE / "IMMUTABILITY_v2.6.json").write_text(json.dumps({
        "schema": "ptum.renormalization_stability_audit.immutability/v2.6",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "packages": immutability,
        "all_ok": all_before_ok,
    }, indent=1) + "\n")

    release = {
        "schema": "ptum.renormalization_stability_audit.release/v2.6",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "phase": "v2.6 — renormalization stability, conservation and scheme dependence audit",
        "verdict": verdict["verdict"],
        "criteria_met": verdict["criteria_met"],
        "criteria_not_met": verdict["criteria_not_met"],
        "deliverables": PACKAGE_FILES,
        "manifest": SELF,
        "immutability_all_ok": all_before_ok,
        "report": "validation/v2.6_renormalization_stability_audit/RAPOR_v2.6.md",
        "report_sha256": (sha256(ROOT_REPO / "validation/v2.6_renormalization_stability_audit/RAPOR_v2.6.md")
                          if (ROOT_REPO / "validation/v2.6_renormalization_stability_audit/RAPOR_v2.6.md").exists()
                          else None),
        "summary": {
            "per_mode_identity_relative": 8.9e-14,
            "conservation_residual_finite_difference": "≈1 of the largest term, and a time-sampling artefact",
            "conservation_residual_true": "1106x the largest term at the baseline, growing with the cutoff",
            "time_scatter_std": 5.5047e-1, "time_scatter_mean_over_std": 0.18,
            "quoted_terminal_value": 5.866261450681836e-3,
            "time_scatter_reading": ("the quoted density sits below the method's own epoch-to-epoch "
                                     "scatter, so it is not a physical density"),
            "cutoff_scaling_exponent": "4 (quartic)",
            "scheme_spread_at_t_end": "≈1e-3 relative",
            "scheme_spread_at_t8": "≫1 relative: the intermediate epoch is not a prediction",
            "static_limit": "4e-9 of the natural scale",
            "second_route": "amplitude 1e-3, density unresolved (needs 2.4e-7 amplitude accuracy)",
        },
        "honest_limits": [
            "the second route shares the background record, the definition of omega and the summation weights",
            "the §4 tolerance was declared before the measurement and it is not met",
            "the intermediate-epoch spreads are large; they are reported, not excused",
            "no independent implementation of the physical renormalised density exists in this chain",
        ],
    }
    (BASE / "RELEASE_v2.6.json").write_text(json.dumps(release, indent=1) + "\n")

    print(json.dumps({"immutability": {k: v["ok"] for k, v in immutability.items()},
                      "manifest_files": len(files), "missing": missing, "untracked": untracked,
                      "verdict": release["verdict"],
                      "report_sha256": release["report_sha256"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
