#!/usr/bin/env python3
"""Regenerate the v2.0 evidence artifacts that were never version-controlled.

Context (v2.1, critical finding C1): ``.gitignore`` line 40 carries a bare
``*.json`` rule with negations only at the repository root and for
``reports/*.json``. Every JSON artifact written by the v2.0 scripts therefore
stayed untracked; the v2.0 SHA256 manifest is committed, the files it lists are
not. This driver re-executes the committed v2.0 scripts with their output
directory redirected, so the *numbers* can be checked against the committed
report, while the objects are explicitly labelled REGENERATED_FROM_CODE.

The v2.0 directory itself is not written to.
"""
from __future__ import annotations

import importlib
import json
import pathlib
import sys

ROOT = pathlib.Path("validation/v2.1_uv_solver_reconciliation/regenerated/v2.0_chain_closure")
RAW = ROOT / "raw"

COMMON_OVERRIDES = {
    "_OUT": ROOT,
    "_RAW": RAW,
}

SCRIPTS = [
    ("ptum_g6_uv_convergence_v2", "§2 G6 UV convergence"),
    ("ptum_bdf_tolerance_remediation_v2", "§4 BDF tolerance remediation"),
    ("ptum_entropy_thermo_audit_v2", "§5 entropy/thermodynamics"),
    ("ptum_g6_g8_transfer_v2", "§7 G6->G8 bridge"),
    ("ptum_provenance_wilson_v2", "§3+§6 provenance / Wilson"),
    ("ptum_qcd_scope_e2e_v2", "§8+§9 QCD scope / end-to-end"),
]


def main() -> int:
    ROOT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    log = {"schema": "ptum.v21.regen_v2.0/v1", "scripts": []}
    for name, label in SCRIPTS:
        mod = importlib.import_module(name)
        before = set(p.name for p in ROOT.rglob("*") if p.is_file())
        mod.OUT = ROOT
        if hasattr(mod, "RAW"):
            mod.RAW = RAW
        mod.OUT.mkdir(parents=True, exist_ok=True)
        try:
            code = mod.main()
        except SystemExit as exc:  # pragma: no cover
            code = exc.code
        after = set(p.name for p in ROOT.rglob("*") if p.is_file())
        log["scripts"].append({"script": f"{name}.py", "label": label,
                               "exit_code": int(code or 0),
                               "new_files": sorted(after - before)})
        print(f"[regen] {name}: exit={code}", flush=True)
    pathlib.Path("validation/v2.1_uv_solver_reconciliation/raw/regen_v20_log.json").write_text(
        json.dumps(log, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
