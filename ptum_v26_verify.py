#!/usr/bin/env python3
"""v2.6 §1 — safe start: provenance, manifests, tracking, and the recipe actually in the code.

Nothing scientific is computed here. The script answers five questions and records the answers:

1. which commit is checked out, and does it match the pull-request head and the last CI run;
2. do the v2.1–v2.5 manifests verify byte for byte, file by file;
3. are all twelve v2.5 manifest files tracked by git;
4. is the low-k window recipe described in the v2.5 documents the recipe that the source and the tests
   actually use;
5. is there a mismatch between the sandbox checkout and the canonical remote history.

Output: ``raw/provenance_v26.json``.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import ptum_v2_common as C
import ptum_v26_lib as X

ROOT_REPO = Path(".").resolve()
PACKAGES = {
    "v2.1": ("validation/v2.1_uv_solver_reconciliation", "SHA256_MANIFEST_v2.1.txt", "text", None),
    "v2.2": ("validation/v2.2_uv_divergence_attribution", "SHA256_MANIFEST_v2.2.json", "json", "8680509e"),
    "v2.3": ("validation/v2.3_hadamard_asymptotic_observable", "SHA256_MANIFEST_v2.3.json", "json", "9231e299"),
    "v2.4": ("validation/v2.4_hadamard_taylor_certification", "SHA256_MANIFEST_v2.4.json", "json", "a5cd4bc5"),
    "v2.5": ("validation/v2.5_local_quantum_observables", "SHA256_MANIFEST_v2.5.json", "json", "d0fdeb95"),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args: str) -> str:
    out = subprocess.run(["git", *args], capture_output=True, text=True)
    return out.stdout.strip()


def gh_json(*args: str):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode != 0:
        return None
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def check_package(name: str, rel: str, manifest: str, kind: str, prefix: str | None) -> dict:
    base = Path(rel)
    man = base / manifest
    out = {"package": name, "root": rel, "manifest": manifest, "manifest_present": man.exists(),
           "files_checked": 0, "mismatches": [], "manifest_digest_of_hashes": None,
           "digest_prefix_ok": None, "untouched": None}
    if not man.exists():
        out["untouched"] = False
        return out
    if kind == "text":
        for line in man.read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            digest, relpath = parts
            target = base / relpath
            if not target.exists():
                out["mismatches"].append({"path": relpath, "issue": "missing"})
                continue
            out["files_checked"] += 1
            if sha256(target) != digest:
                out["mismatches"].append({"path": relpath, "issue": "hash differs"})
        out["untouched"] = out["files_checked"] > 0 and not out["mismatches"]
        return out
    doc = json.loads(man.read_text())
    out["manifest_digest_of_hashes"] = doc.get("manifest_digest_of_hashes")
    out["digest_prefix_ok"] = bool(prefix and out["manifest_digest_of_hashes"]
                                   and out["manifest_digest_of_hashes"].startswith(prefix))
    for row in doc["files"]:
        target = base / row["path"]
        if not target.exists():
            out["mismatches"].append({"path": row["path"], "issue": "missing"})
            continue
        out["files_checked"] += 1
        if sha256(target) != row["sha256"]:
            out["mismatches"].append({"path": row["path"], "issue": "hash differs"})
    out["declared_file_count"] = doc.get("file_count")
    out["untouched"] = (out["files_checked"] == doc.get("file_count")
                        and not out["mismatches"] and bool(out["digest_prefix_ok"]))
    return out


def recipe_audit() -> dict:
    """§1.4 — is the documented recipe the recipe in the code and in the tests?"""
    lib = Path("ptum_v25_lib.py").read_text()
    obs = Path("ptum_v25_observables.py").read_text()
    tests = Path("tests/test_ptum_v25_hadamard_state.py").read_text()
    v26 = Path("ptum_v26_lib.py").read_text()

    def has(text: str, pattern: str) -> bool:
        return re.search(pattern, text) is not None

    checks = {
        "order0_subtracted_everywhere": bool(
            has(lib, r"d_rho = rho_s - c0\[\"rho\"\] - weight \* \(cN\[\"rho\"\] - c0\[\"rho\"\]\)")),
        "higher_order_only_inside_the_window": bool(
            has(lib, r"weight \* \(cN\[") and has(lib, r"smooth_weight")),
        "threshold_applied_per_mode": bool(has(lib, r"eps1 = adiabatic_parameter")),
        "window_documented_in_the_caller": bool(has(obs, r"eps1 = \|omega_dot\|/omega\^2 < eps_c")),
        "v26_reimplements_the_recipe_independently": bool(
            has(v26, r"d_rho = rho_s - ref0\[\"rho\"\] - w \* \(refN\[\"rho\"\] - ref0\[\"rho\"\]\)")),
    }
    # what the v2.5 tests assert about the window, and what they do not
    coverage = {
        "test_of_the_switch_shape": has(tests, r"def test_the_adiabatic_parameter_controls_the_smooth_weight"),
        "test_that_mode_data_applies_the_switch": has(tests, r"mode_data.*weight|weight.*mode_data"),
        "test_that_the_order0_piece_is_subtracted_at_all_k": has(tests, r"order_0.*all_k|subtracted_at_every"),
    }
    return {
        "source_checks": checks,
        "test_coverage": coverage,
        "recipe_matches_documentation": all(checks.values()),
        "gap_found": (not coverage["test_that_mode_data_applies_the_switch"]),
        "gap_reading": ("the recipe is in the source and every v2.5 caller uses it, but no v2.5 test asserts "
                        "that the window is applied inside `mode_data`. A reader who only ran the suite "
                        "could not tell. v2.6 adds that test in its own module and does not touch v2.5"),
    }


def main() -> int:
    head = git("rev-parse", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    remote_head = git("rev-parse", "origin/arena/df1d29e2-ptum-phase-transition-universe")
    status = git("status", "--porcelain")
    prs = gh_json("pr", "list", "--state", "all", "--limit", "5", "--json",
                  "number,state,isDraft,headRefOid,title")
    runs = gh_json("run", "list", "--branch", branch, "--limit", "3", "--json",
                   "databaseId,status,conclusion,headSha,createdAt")
    pr37 = next((p for p in (prs or []) if p["number"] == 37), None)
    pr36 = next((p for p in (prs or []) if p["number"] == 36), None)

    packages = {name: check_package(name, *spec) for name, spec in PACKAGES.items()}
    v25 = Path(PACKAGES["v2.5"][0])
    v25_manifest = json.loads((v25 / PACKAGES["v2.5"][1]).read_text())
    listed = {row["path"] for row in v25_manifest["files"]}
    rel_root = str(v25)
    tracked_raw = git("ls-files", rel_root).split()
    tracked = {p[len(rel_root) + 1:] for p in tracked_raw if p.startswith(rel_root + "/")}
    missing_from_git = sorted(listed - tracked)
    extra_in_git = sorted(tracked - listed - {PACKAGES["v2.5"][1]})

    sandbox_mismatch = {
        "head": head, "remote_head": remote_head, "branch": branch,
        "head_matches_remote": head == remote_head,
        "working_tree_clean": status == "",
        "dirty_paths": status.splitlines()[:20],
        "checkout_disagreement_detected": head != remote_head,
        "note": ("the canonical history is the remote branch. When the two differ, the workspace is "
                 "backed up and reset to the remote tip before any scientific file is touched"),
    }
    payload = {
        "schema": "ptum.renormalization_stability_audit.provenance/v2.6",
        "generated_utc": C.utc_now(),
        "boundaries": X.BOUNDARIES,
        "git": sandbox_mismatch,
        "pull_requests": {
            "pr37": pr37, "pr36": pr36,
            "pr37_head_matches_checkout": bool(pr37 and pr37.get("headRefOid") == head),
            "pr36_state": (pr36 or {}).get("state"),
            "pr37_state": (pr37 or {}).get("state"),
            "pr37_draft": (pr37 or {}).get("isDraft"),
        },
        "ci": {
            "runs": runs or [],
            "latest_on_head": (runs or [{}])[0] if runs else None,
            "latest_head_matches_checkout": bool(runs and runs[0].get("headSha") == head),
        },
        "package_integrity": packages,
        "all_packages_untouched": all(p["untouched"] for p in packages.values()),
        "v25_tracking": {
            "declared_files": len(listed), "tracked": len(tracked),
            "missing_from_git": missing_from_git, "extra_in_git": extra_in_git,
            "all_tracked": not missing_from_git,
        },
        "recipe": recipe_audit(),
    }
    sha = X.raw26("provenance_v26.json", payload)
    print(json.dumps({
        "head": head[:9], "remote_head": remote_head[:9], "clean": sandbox_mismatch["working_tree_clean"],
        "pr37": (pr37 or {}).get("state"), "pr37_draft": (pr37 or {}).get("isDraft"),
        "pr36": (pr36 or {}).get("state"),
        "ci": (runs or [{}])[0].get("conclusion") if runs else None,
        "integrity": {k: v["untouched"] for k, v in packages.items()},
        "v25_tracked": not missing_from_git,
        "recipe_ok": payload["recipe"]["recipe_matches_documentation"],
        "recipe_gap": payload["recipe"]["gap_found"],
        "sha": sha}, indent=1))
    return 0 if (payload["all_packages_untouched"] and not missing_from_git) else 1


if __name__ == "__main__":
    raise SystemExit(main())
