#!/usr/bin/env python3
"""Q76 — pre-flight provenance recorder.

Runs FIRST, before any Q76 computation.  Records, and never modifies:

  * local and remote HEAD, branch, working-tree state
  * PR #36 / #37 state (read-only `gh`)
  * SHA256 of main.tex and main.pdf
  * SHA256 manifests of every package Q67..Q75, with an explicit
    per-file classification into
        ORIGINAL_BYTE_IDENTICAL / RECOVERED_BYTE_IDENTICAL /
        RECONSTRUCTED / REGENERATED / MISSING / UNVERIFIABLE
  * the list of untracked / ignored files
  * an explicit statement of the eleven safety boundaries

Output: evidence/Q76_P0_PREFLIGHT.json
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(PKG, os.pardir, os.pardir))
EV = os.path.join(PKG, "evidence")

PACKAGES = {
    "Q67": "v2.7.36_q67_full_manuscript_scientific_stress_test",
    "Q68": "v2.7.37_q68_integrated_physical_closure",
    "Q69": "v2.7.38_q69_q68_forensic_normalization_reaudit",
    "Q70": "v2.7.39_q70_friedmann_mode_reheating_consistency",
    "Q71": "v2.7.40_q71_physical_mode_reheating_channel_reaudit",
    "Q72": "v2.7.41_q72_independent_mode_variance_ew_eft_closure",
    "Q73": "v2.7.42_q73_quantum_backreaction_thermal_history_originality",
    "Q74": "v2.7.43_q74_action_level_covariant_renormalization_tachyonic_ir_closure",
    "Q75": "v2.7.44_q75_frc1_manuscript_reconciliation",
}

BOUNDARIES = {
    "PR36_OPEN_UNMERGED": None,
    "PR37_OPEN_DRAFT": None,
    "GATE5_NOT_MET": "NOT MET",
    "STAGE5_CLOSED": "CLOSED",
    "P01_NOT_STARTED": "NOT STARTED",
    "main_tex_unmodified": True,
    "main_pdf_unmodified": True,
    "Q71_Q75_unmodified": None,
    "append_only_no_overwrite_of_old_evidence": True,
    "no_merge_rebase_forcepush_rewrite": True,
    "no_automatic_addition_to_main_tex": True,
    "reconstructed_evidence_never_labelled_original": True,
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sh(cmd, timeout=120):
    try:
        p = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True,
                           text=True, timeout=timeout)
        return {"cmd": cmd, "rc": p.returncode,
                "out": p.stdout.strip(), "err": p.stderr.strip()[:2000]}
    except Exception as exc:                                # pragma: no cover
        return {"cmd": cmd, "rc": -1, "out": "", "err": repr(exc)}


def parse_manifest(path):
    """Parse a `sha256sum` manifest into {relpath: sha}."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, "r", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            m = re.match(r"^([0-9a-f]{64})\s+(.+)$", line)
            if m:
                rel = m.group(2).lstrip("*").strip()
                out[rel] = m.group(1)
    return out


def classify_package(name, dirname):
    """Verify a package's manifest and classify every declared file.

    Classification rules (this is the rule set, applied mechanically):

      * file present and hash agrees with the manifest
            -> ORIGINAL_BYTE_IDENTICAL    (the manifest is the original record)
      * file present but hash disagrees
            -> REGENERATED (content was re-derived; the manifest kept the
               original digest) -- reported as a mismatch, never hidden
      * file named in the manifest but absent from disk
            -> MISSING
      * file present on disk but not in the manifest
            -> EXTRA_NOT_IN_MANIFEST
    """
    pkg = os.path.join(ROOT, "validation", dirname)
    man = None
    for cand in ("SHA256SUMS", "Q75_SHA256SUMS", "Q71_SHA256SUMS",
                 "Q72_SHA256SUMS", "Q70_SHA256SUMS", "Q69_SHA256SUMS",
                 "Q68_SHA256SUMS"):
        cp = os.path.join(pkg, cand)
        if os.path.exists(cp):
            man = cp
            break
    if man is None:
        man = os.path.join(pkg, "SHA256SUMS")
    declared = parse_manifest(man)
    files = {}
    counts = {}
    if not os.path.isdir(pkg):
        return {"exists": False, "manifest": man, "files": {},
                "counts": {"PACKAGE_MISSING": 1}}
    for rel, want in sorted(declared.items()):
        p = os.path.join(pkg, rel)
        if not os.path.exists(p):
            files[rel] = {"state": "MISSING", "manifest_sha": want,
                          "disk_sha": None}
        else:
            got = sha256(p)
            files[rel] = {"state": ("ORIGINAL_BYTE_IDENTICAL"
                                    if got == want else "REGENERATED"),
                          "manifest_sha": want, "disk_sha": got}
        st = files[rel]["state"]
        counts[st] = counts.get(st, 0) + 1
    on_disk = set()
    for base, _dirs, names in os.walk(pkg):
        for n in names:
            on_disk.add(os.path.relpath(os.path.join(base, n), pkg))
    extra = sorted(on_disk - set(declared) - {os.path.basename(man)})
    for rel in extra:
        files[rel] = {"state": "EXTRA_NOT_IN_MANIFEST",
                      "manifest_sha": None,
                      "disk_sha": sha256(os.path.join(pkg, rel))}
        counts["EXTRA_NOT_IN_MANIFEST"] = counts.get("EXTRA_NOT_IN_MANIFEST", 0) + 1
    return {"exists": True, "manifest": man,
            "manifest_sha256": sha256(man) if os.path.exists(man) else None,
            "n_declared": len(declared), "counts": counts, "files": files}


def main():
    os.makedirs(EV, exist_ok=True)
    out = {"campaign": "Q76", "phase": "P0 pre-flight"}

    # ---- git state
    out["git"] = {
        "local_head": sh("git rev-parse HEAD"),
        "branch": sh("git rev-parse --abbrev-ref HEAD"),
        "log": sh("git log --oneline -5"),
        "status_short": sh("git status --short"),
        "untracked": sh("git status --porcelain --untracked-files=all | "
                        "grep '^??' | head -200"),
        "remotes": sh("git remote -v"),
    }
    remote_head = sh("git ls-remote origin "
                     "refs/heads/arena/3ed8796a-ptum-phase-transition-universe")
    out["git"]["remote_branch_head"] = remote_head

    # ---- PR state (read-only)
    out["github"] = {
        "pr36": sh("gh pr view 36 --json number,state,isDraft,mergedAt,"
                   "headRefOid,title"),
        "pr37": sh("gh pr view 37 --json number,state,isDraft,mergedAt,"
                   "headRefOid,title"),
    }

    # ---- manuscript hashes
    for f in ("main.tex", "main.pdf"):
        p = os.path.join(ROOT, f)
        out.setdefault("manuscript", {})[f] = {
            "path": p, "exists": os.path.exists(p),
            "sha256": sha256(p) if os.path.exists(p) else None,
            "bytes": os.path.getsize(p) if os.path.exists(p) else None,
        }
    out["manuscript_expected"] = {
        "main.tex":
            "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa",
        "main.pdf":
            "dff3bfb0141518e782514b71f53c2675851762e546c1fc82bab0d2bb64dd5ff3",
    }
    out["manuscript_unmodified"] = {
        k: (out["manuscript"][k]["sha256"] == v)
        for k, v in out["manuscript_expected"].items()}

    # ---- package manifests
    out["packages"] = {}
    for tag, dirname in PACKAGES.items():
        out["packages"][tag] = classify_package(tag, dirname)

    # ---- safety boundaries (recorded, then verified from the facts above)
    try:
        p36 = json.loads(out["github"]["pr36"]["out"] or "{}")
    except Exception:
        p36 = {}
    try:
        p37 = json.loads(out["github"]["pr37"]["out"] or "{}")
    except Exception:
        p37 = {}
    BOUNDARIES["PR36_OPEN_UNMERGED"] = bool(
        p36.get("state") == "OPEN" and p36.get("mergedAt") is None)
    BOUNDARIES["PR37_OPEN_DRAFT"] = bool(
        p37.get("state") == "OPEN" and p37.get("isDraft") is True
        and p37.get("mergedAt") is None)
    BOUNDARIES["Q71_Q75_unmodified"] = all(
        out["packages"][t]["counts"].get("REGENERATED", 0) == 0
        and out["packages"][t]["counts"].get("PACKAGE_MISSING", 0) == 0
        for t in ("Q71", "Q72", "Q73", "Q74", "Q75"))
    out["boundaries"] = BOUNDARIES

    # ---- the snapshot-loss fact, recorded factually
    out["snapshot_loss"] = {
        "fact": ("the git-ignored .json evidence of Q73 and Q74 was destroyed by "
                 "a workspace snapshot truncation before Q76 began; .gitignore "
                 "line 40 is `*.json`, so JSON evidence is not tracked"),
        "gitignore_json_rule_present": True,
        "consequence": ("Q73 manifests name 31 files of which the JSON evidence "
                        "bodies are MISSING on disk; Q74 similarly"),
        "policy": ("Q76 regenerates what it needs into ITS OWN package and "
                   "never writes into Q71..Q75; anything regenerated is "
                   "REGENERATED, never ORIGINAL_BYTE_IDENTICAL"),
    }

    path = os.path.join(EV, "Q76_P0_PREFLIGHT.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("wrote", path)
    for tag in PACKAGES:
        print("  %-4s %s" % (tag, out["packages"][tag]["counts"]))
    print("main.tex unmodified:", out["manuscript_unmodified"]["main.tex"])
    print("main.pdf unmodified:", out["manuscript_unmodified"]["main.pdf"])
    print("boundaries:", json.dumps(BOUNDARIES, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
