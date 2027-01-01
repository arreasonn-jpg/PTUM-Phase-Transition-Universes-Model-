#!/usr/bin/env python3
"""v2.2 §9 — SHA256 manifest for the package.

Every file under ``validation/v2.2_uv_divergence_attribution/`` is hashed, with the byte size and
its role. The manifest is written last and hashes itself out (a manifest cannot contain its own
hash); the report quotes the manifest digest instead.

The v2.1 package is hashed as a cross-check that it has not been touched: the sixteen files of
``validation/v2.1_uv_solver_reconciliation/`` are compared against the v2.1 manifest and any
difference is reported as an error.

Output: ``SHA256_MANIFEST_v2.2.json``
"""
from __future__ import annotations

import hashlib
import json

import ptum_v2_common as C
import ptum_v22_lib as L

PACKAGE = L.ROOT
V21 = L.ROOT.parent / "v2.1_uv_solver_reconciliation"
SELF = "SHA256_MANIFEST_v2.2.json"


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    files = []
    for path in sorted(PACKAGE.rglob("*")):
        if not path.is_file() or path.name == SELF:
            continue
        rel = str(path.relative_to(PACKAGE))
        files.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha256(path)})

    v21_manifest = V21 / "SHA256_MANIFEST_v2.1.txt"
    v21 = {"manifest_present": v21_manifest.exists(), "files_checked": 0,
           "mismatches": [], "untouched": None,
           "method": "every digest in the v2.1 text manifest is re-verified here, byte for byte"}
    if v21_manifest.exists():
        for line in v21_manifest.read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            digest, rel = parts
            target = V21 / rel
            if not target.exists():
                v21["mismatches"].append({"path": rel, "issue": "missing"})
                continue
            v21["files_checked"] += 1
            if sha256(target) != digest:
                v21["mismatches"].append({"path": rel, "issue": "hash differs"})
        v21["untouched"] = v21["files_checked"] >= 30 and not v21["mismatches"]

    payload = {"schema": "ptum.uv_divergence_attribution.manifest/v2.2",
               "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
               "boundaries": C.BOUNDARIES,
               "package_root": "validation/v2.2_uv_divergence_attribution",
               "algorithm": "sha256 over raw bytes",
               "files": files,
               "file_count": len(files),
               "v21_package_integrity": v21,
               "manifest_digest_of_hashes": hashlib.sha256(
                   json.dumps([{"path": f["path"], "sha256": f["sha256"]} for f in files],
                              sort_keys=True).encode()).hexdigest()}
    sha = C.write_json(PACKAGE / SELF, payload)
    print(json.dumps({"files": len(files), "v21": v21, "sha": sha,
                      "digest": payload["manifest_digest_of_hashes"]}, indent=1))
    return 0 if v21.get("untouched", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
