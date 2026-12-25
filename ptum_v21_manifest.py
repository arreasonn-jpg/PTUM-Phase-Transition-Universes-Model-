#!/usr/bin/env python3
"""v2.1 SHA256 manifest for ``validation/v2.1_uv_solver_reconciliation/``.

Paths are recorded relative to the v2.1 directory, matching the v2.0 manifest convention so
``sha256sum -c`` works from inside the directory in a clean clone. The manifest never contains
its own hash; the report and the PR record the manifest's hash instead.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import ptum_v2_common as C

ROOT = Path("validation/v2.1_uv_solver_reconciliation")
MANIFEST = ROOT / "SHA256_MANIFEST_v2.1.txt"
SELF = MANIFEST.name


def main() -> int:
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and p.name != SELF)
    lines = [
        "# PTUM UV convergence, solver robustness & evidence reconciliation v2.1",
        "# SHA256 manifest - authoritative for every file in this directory tree",
        f"# Generated (UTC): {C.utc_now()}   git HEAD at generation: {C.git_head()}",
        f"# Files: {len(files)}   algorithm: sha256   format: <hash>  <relative path>",
        "",
    ]
    for path in files:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.relative_to(ROOT).as_posix()}")
    MANIFEST.write_text("\n".join(lines) + "\n")
    own = hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
    print(f"files={len(files)} manifest_sha256={own}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
