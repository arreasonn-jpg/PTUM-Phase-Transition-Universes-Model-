#!/usr/bin/env python3
"""v2.3 §9 — SHA256 manifest for the package, plus the integrity of the sealed packages.

Every file under ``validation/v2.3_hadamard_asymptotic_observable/`` is hashed with its byte size;
the manifest hashes itself out and the report quotes the digest instead.

The two sealed packages are re-verified byte for byte: the sixteen-file v2.1 text manifest and the
v2.2 JSON manifest (whose own digest is quoted in the v2.2 report). Any difference is an error and the
script exits non-zero — v2.3 must not be able to modify v2.1/v2.2 evidence.

Output: ``SHA256_MANIFEST_v2.3.json``
"""
from __future__ import annotations

import hashlib
import json

import ptum_v2_common as C
import ptum_v23_lib as V

PACKAGE = V.ROOT
V21 = PACKAGE.parent / "v2.1_uv_solver_reconciliation"
V22 = PACKAGE.parent / "v2.2_uv_divergence_attribution"
SELF = "SHA256_MANIFEST_v2.3.json"
V22_EXPECTED_DIGEST_PREFIX = "8680509e"


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_v21() -> dict:
    man = V21 / "SHA256_MANIFEST_v2.1.txt"
    out = {"manifest_present": man.exists(), "files_checked": 0, "mismatches": [], "untouched": None}
    if not man.exists():
        return out
    for line in man.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        digest, rel = parts
        target = V21 / rel
        if not target.exists():
            out["mismatches"].append({"path": rel, "issue": "missing"})
            continue
        out["files_checked"] += 1
        if sha256(target) != digest:
            out["mismatches"].append({"path": rel, "issue": "hash differs"})
    out["untouched"] = out["files_checked"] >= 30 and not out["mismatches"]
    return out


def check_v22() -> dict:
    man = V22 / "SHA256_MANIFEST_v2.2.json"
    out = {"manifest_present": man.exists(), "files_checked": 0, "mismatches": [],
           "manifest_digest_of_hashes": None, "digest_prefix_ok": None, "untouched": None}
    if not man.exists():
        return out
    doc = json.loads(man.read_text())
    out["manifest_digest_of_hashes"] = doc["manifest_digest_of_hashes"]
    out["digest_prefix_ok"] = doc["manifest_digest_of_hashes"].startswith(V22_EXPECTED_DIGEST_PREFIX)
    for row in doc["files"]:
        target = V22 / row["path"]
        if not target.exists():
            out["mismatches"].append({"path": row["path"], "issue": "missing"})
            continue
        out["files_checked"] += 1
        if sha256(target) != row["sha256"]:
            out["mismatches"].append({"path": row["path"], "issue": "hash differs"})
    out["untouched"] = bool(out["digest_prefix_ok"] and out["files_checked"] >= 16
                            and not out["mismatches"])
    return out


def main() -> int:
    files = []
    for path in sorted(PACKAGE.rglob("*")):
        if not path.is_file() or path.name == SELF:
            continue
        files.append({"path": str(path.relative_to(PACKAGE)), "bytes": path.stat().st_size,
                      "sha256": sha256(path)})
    v21, v22 = check_v21(), check_v22()
    payload = {
        "schema": "ptum.hadamard_asymptotic_observable.manifest/v2.3",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "boundaries": C.BOUNDARIES,
        "package_root": "validation/v2.3_hadamard_asymptotic_observable",
        "algorithm": "sha256 over raw bytes",
        "files": files, "file_count": len(files),
        "v21_package_integrity": v21,
        "v22_package_integrity": v22,
        "manifest_digest_of_hashes": hashlib.sha256(
            json.dumps([{"path": f["path"], "sha256": f["sha256"]} for f in files],
                       sort_keys=True).encode()).hexdigest(),
    }
    sha = C.write_json(PACKAGE / SELF, payload)
    print(json.dumps({"files": len(files), "v21": v21["untouched"], "v22": v22["untouched"],
                      "v22_digest": v22["manifest_digest_of_hashes"], "sha": sha,
                      "digest": payload["manifest_digest_of_hashes"]}, indent=1))
    return 0 if (v21["untouched"] and v22["untouched"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
