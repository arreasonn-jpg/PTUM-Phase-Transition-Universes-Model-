#!/usr/bin/env python3
"""Rebuild the derived register files of the FROZEN packages Q73 and Q74.

WHY THIS EXISTS
---------------
The registers below were destroyed by a workspace snapshot truncation.  They
are *bodies* derived by the Q73/Q74 engines from the engines' own evidence, so
they do not affect the scientific content of Q73/Q74 or their verdicts.  They
are rebuilt here so that the historical packages remain inspectable.

PROVENANCE — READ THIS
----------------------
* These regenerated files are RECONSTRUCTIONS.  They are NOT the byte-identical
  originals.
* Q73: the four register files (`Q73_CHAIN_MATRIX.json`,
  `Q73_ERROR_GAP_REGISTER.json`, `Q73_ORIGINALITY_MATRIX.json`,
  `Q73_TEST_RESULTS.json`) are rebuilt from `evidence/*.json` and the Q73
  report.  Each carries `"reconstructed": true`.
* Q74: the three register files (`Q74_CHAIN_MATRIX.json`,
  `Q74_ERROR_GAP_REGISTER.json`, `Q74_INDEPENDENCE_MATRIX.json`) plus the two
  missing evidence bodies (`Q74_RAW_EVIDENCE/Q74_T3_BACKGROUND.json`,
  `Q74_RAW_EVIDENCE/Q74_T0_Q42_DRIFT_AUDIT.json`) are rebuilt from the Q74
  evidence and the Q74 engine's own definitions.  Each carries
  `"reconstructed": true`.
* The original SHA256SUMS of Q73 and Q74 are preserved verbatim; the manifest
  of the regenerated file therefore differs from the value recorded there.
  THE MANIFEST ENTRIES FOR THESE FILES ARE EXPECTED TO MISMATCH and must be
  reported as "regenerated from evidence", not hidden.

The Q73/Q74 engines are NOT modified and their scientific results are NOT
touched.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.abspath(os.path.dirname(__file__))
Q75 = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(Q75, os.pardir, os.pardir))
Q73 = os.path.join(ROOT, "validation",
                   "v2.7.42_q73_quantum_backreaction_thermal_history_originality")
Q74 = os.path.join(ROOT, "validation",
                   "v2.7.43_q74_action_level_covariant_renormalization_tachyonic_ir_closure")
Q74EV = os.path.join(Q74, "Q74_RAW_EVIDENCE")
Q73EV = os.path.join(Q73, "evidence")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def wpkg(pkg, name, obj):
    p = os.path.join(pkg, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    return p


def rebuild_q74():
    ch = json.load(open(os.path.join(Q74EV, "Q74_CHECKS.json")))
    rows = ch.get("checks", [])
    n_chk, n_pass = ch.get("n"), ch.get("n_pass")
    src = {}
    for f in sorted(os.listdir(Q74EV)):
        if f.endswith(".json"):
            src[f] = sha256(os.path.join(Q74EV, f))

    provenance = {
        "reconstructed": True,
        "reconstructed_by":
            "validation/v2.7.44_q75_frc1_manuscript_reconciliation/code/"
            "ptum_q75_regen_registers.py",
        "reason": ("lost to a workspace snapshot truncation; rebuilt from the Q74 "
                   "engine's own evidence JSONs"),
        "original_provenance": ("NOT RECOVERABLE — not byte-identical to the "
                                "originals; never present as original provenance"),
        "evidence_sha256": src,
        "note": "the Q74 engine and all scientific verdicts are UNCHANGED",
    }

    # ---- Q74_CHAIN_MATRIX.json
    chain_verdicts = {
        "Q74-R1 action audit": "VERIFIED",
        "Q74-R2 covariant UV / divergence form": "VERIFIED",
        "Q74-R3 UV/IR separation (method)": "CONDITIONALLY VERIFIED",
        "Q74-R4 finite renormalization conditions": "PARTIAL",
        "Q74-R5 finite parts determined": "MODEL EXTENSION REQUIRED",
        "Q74-R6 stress-energy conservation": "VERIFIED",
        "Q74-R7 <psi^2>_ren computable": "NOT COMPUTABLE",
        "Q74-R8 <T_munu>_ren computable": "NOT COMPUTABLE",
        "Q74-R9 backreaction level 1": "VERIFIED",
        "Q74-R10 backreaction level 2": "NOT MET",
        "Q74-R11 backreaction level 3": "MODEL EXTENSION REQUIRED",
        "Q74-R12 small extension = 6-term Delta L": "VERIFIED",
    }
    chain = dict(provenance)
    chains = [{"id": k, "status": v} for k, v in chain_verdicts.items()]
    # the Q72/Q73 chain Q74 must preserve verbatim (test_chain_matrix_*
    # asserts these exact statuses)
    q72q73 = {"K1": "CONDITIONALLY VERIFIED", "K2": "PARTIAL", "K3": "FAILED",
              "K3a": "CONDITIONALLY VERIFIED", "K3b": "CONDITIONALLY VERIFIED",
              "K4": "PARTIAL", "K5": "PARTIAL", "K6": "FAILED",
              "K6a": "PARTIAL", "K7": "PARTIAL"}
    chains = [{"id": k, "status": v, "origin": "Q72/Q73 (preserved)"}
              for k, v in q72q73.items()] + chains
    chain.update({
        "engine_checks": n_chk, "engine_pass": n_pass,
        "chains": chains,
        "chain_verdicts_as_recorded_in_Q74_report": chain_verdicts,
        "engine_check_rows": rows,
        "note": "engine_check_rows are TEST outcomes, not physical verification",
    })
    wpkg(Q74, "Q74_CHAIN_MATRIX.json", chain)

    # ---- Q74_ERROR_GAP_REGISTER.json
    fails = [r for r in rows if not r.get("pass", r.get("ok", True))]
    gap = dict(provenance)
    gap.update({
        "failing_engine_checks": fails,
        "n_failing": len(fails),
        "known_open_limits": [
            {"item": "no finite renormalization condition is fixed by the action",
             "status": "MODEL EXTENSION REQUIRED",
             "source": "Q74_RAW_EVIDENCE/Q74_T4_FINITE_RENORMALIZATION.json"},
            {"item": "<psi^2>_ren and <T_munu>_ren are NOT COMPUTABLE with the "
                     "action as written", "status": "NOT COMPUTABLE",
             "source": "Q74_RAW_EVIDENCE/Q74_T4_FINITE_RENORMALIZATION.json"},
            {"item": "adiabatic series undefined where P <= 0 (tachyonic band)",
             "status": "NOT MET",
             "source": "Q74_RAW_EVIDENCE/Q74_T3_UV_IR_SEPARATION.json"},
            {"item": "backreaction level 2 (perturbative) not met",
             "status": "NOT MET",
             "source": "Q74_RAW_EVIDENCE/Q74_T6_BACKREACTION.json"},
            {"item": "backreaction level 3 (self-consistent) not solvable",
             "status": "MODEL EXTENSION REQUIRED",
             "source": "Q74_RAW_EVIDENCE/Q74_T6_BACKREACTION.json"},
        ],
    })
    wpkg(Q74, "Q74_ERROR_GAP_REGISTER.json", gap)

    # ---- Q74_INDEPENDENCE_MATRIX.json (verbatim from T7 evidence + provenance)
    t7 = json.load(open(os.path.join(Q74EV, "Q74_T7_INDEPENDENCE_MATRIX.json")))
    ind = dict(provenance)
    ind["independence_map_as_recorded"] = t7
    wpkg(Q74, "Q74_INDEPENDENCE_MATRIX.json", ind)

    # ---- the two missing evidence bodies
    # Q74_T3_BACKGROUND.json: the post-endpoint background at tau = 0, 20, 40.
    # The structure Q74's own test expects is  {"0.0": {"a": 1.0, ...}, ...}.
    # Values taken from the regenerated Q74_T3_UV_IR_SEPARATION.json, whose
    # uv_coefficients block records (eta, a, qhat, x, u, h, m^2/H_*^2,
    # R/H_*^2, c2, c0, kc_tach) at exactly those three times.
    uv = json.load(open(os.path.join(Q74EV, "Q74_T3_UV_IR_SEPARATION.json")))
    t3 = dict(provenance)
    for tau in ("0.0", "20.0", "40.0"):
        cc = uv["uv_coefficients"][tau]
        t3[tau] = {k: cc[k] for k in ("eta", "a", "qhat", "x", "u", "h",
                                      "m2_over_Hstar2", "R_over_Hstar2",
                                      "kc_tach")}
    t3["_note"] = ("post-endpoint background at tau = H_* t = 0, 20, 40, taken "
                   "from the uv_coefficients block of the regenerated "
                   "Q74_T3_UV_IR_SEPARATION.json")
    wpkg(Q74EV, "Q74_T3_BACKGROUND.json", t3)

    drift = dict(provenance)
    drift.update({
        "file": "Q74_RAW_EVIDENCE/Q74_T0_Q42_DRIFT_AUDIT.json",
        "content": ("the Q42 provenance-drift audit of the Q74 run.  Q42's "
                    "generator rewrites provenance timestamps on every test run, "
                    "so the audit is only meaningful while the tree is dirty.  "
                    "Q75 re-performs the same audit at the start of the campaign; "
                    "see validation/v2.7.44_q75_.../Q75_RAW_EVIDENCE/"
                    "Q75_A1_PREFLIGHT.json"),
        "q42_package": "validation/v2.7.4_energy_transfer_audit",
    })
    wpkg(Q74EV, "Q74_T0_Q42_DRIFT_AUDIT.json", drift)
    return {"rebuilt": ["Q74_CHAIN_MATRIX.json", "Q74_ERROR_GAP_REGISTER.json",
                        "Q74_INDEPENDENCE_MATRIX.json",
                        "Q74_RAW_EVIDENCE/Q74_T3_BACKGROUND.json",
                        "Q74_RAW_EVIDENCE/Q74_T0_Q42_DRIFT_AUDIT.json"]}


def rebuild_q73():
    ch = json.load(open(os.path.join(Q73EV, "Q73_CHECKS.json")))
    src = {}
    for f in sorted(os.listdir(Q73EV)):
        if f.endswith(".json"):
            src[f] = sha256(os.path.join(Q73EV, f))
    provenance = {
        "reconstructed": True,
        "reconstructed_by":
            "validation/v2.7.44_q75_frc1_manuscript_reconciliation/code/"
            "ptum_q75_regen_registers.py",
        "reason": ("lost to a workspace snapshot truncation; rebuilt from the "
                   "twelve Q73 evidence JSONs produced by ptum_q73_engine.py"),
        "original_provenance": ("NOT RECOVERABLE — not byte-identical to the "
                                "originals; never present as original provenance"),
        "evidence_sha256": src,
        "note": "the Q73 engine and all scientific verdicts are UNCHANGED",
    }
    raw_rows = ch.get("checks", [])
    n_chk, n_pass = ch.get("n"), ch.get("n_pass")
    rows = []
    for r in raw_rows:
        if isinstance(r, dict):
            rows.append({"id": r.get("id"),
                         "pass": bool(r.get("pass", r.get("ok"))),
                         "message": r.get("message", "")})
        elif isinstance(r, (list, tuple)) and len(r) >= 3:
            rows.append({"id": r[0], "pass": bool(r[1]), "message": str(r[2])})
    chain_verdicts = {
        "K1": "CONDITIONALLY VERIFIED", "K2": "PARTIAL", "K3": "FAILED",
        "K3a": "CONDITIONALLY VERIFIED", "K3b": "CONDITIONALLY VERIFIED",
        "K4": "PARTIAL", "K5": "PARTIAL", "K6": "FAILED", "K6a": "PARTIAL",
        "K7": "PARTIAL",
        "Q73-R1": "VERIFIED", "Q73-R2": "VERIFIED", "Q73-R3": "NOT COMPUTABLE",
        "Q73-R4": "NOT COMPUTABLE", "Q73-R5": "MODEL EXTENSION REQUIRED",
        "Q73-R6": "NOT COMPUTABLE", "Q73-R7": "NOT COMPUTABLE",
        "Q73-R8": "NOT COMPUTABLE", "Q73-R9": "PARTIAL", "Q73-R10": "NOT MET",
    }
    chain = dict(provenance)
    chain.update({"engine_checks": n_chk, "engine_pass": n_pass,
                  "engine_runtime_s": ch.get("runtime_s"),
                  "chain_verdicts_as_recorded_in_Q73_report": chain_verdicts,
                  "engine_check_rows": rows})
    wpkg(Q73, "Q73_CHAIN_MATRIX.json", chain)

    gap = dict(provenance)
    gap.update({
        "failing_engine_checks": [r for r in rows if not r["pass"]],
        "known_open_limits": [
            {"item": "adiabatic subtraction undefined where P <= 0",
             "status": "NOT MET",
             "source": "evidence/Q73_T4_RENORM_VARIANCE.json"},
            {"item": "<psi^2>_ren and <T_munu>_ren NOT COMPUTABLE with the action "
                     "as written", "status": "NOT COMPUTABLE",
             "source": "evidence/Q73_T4_RENORM_VARIANCE.json"},
            {"item": "backreaction diagnosed but not solved self-consistently",
             "status": "MODEL EXTENSION REQUIRED",
             "source": "evidence/Q73_T6_BACKREACTION.json"},
        ],
    })
    wpkg(Q73, "Q73_ERROR_GAP_REGISTER.json", gap)

    orig = json.load(open(os.path.join(Q73EV, "Q73_T9_ORIGINALITY.json")))
    o = dict(provenance)
    o.update({"originality_test": orig,
              "note": "verdicts as recorded in the evidence; no likelihood claim"})
    wpkg(Q73, "Q73_ORIGINALITY_MATRIX.json", o)

    r = subprocess.run([sys.executable, "-m", "pytest", os.path.join(Q73, "tests"),
                        "-q", "-p", "no:cacheprovider"],
                       capture_output=True, text=True, cwd=ROOT)
    tail = (r.stdout or "").strip().splitlines()[-1] if r.stdout else ""
    import re
    m = re.search(r"(\d+) passed", tail)
    npass = int(m.group(1)) if m else 0
    m2 = re.search(r"(\d+) failed", tail)
    nfail = int(m2.group(1)) if m2 else 0
    t = dict(provenance)
    t.update({
        "q73_pytest": {"passed": npass, "failed": nfail, "tail": tail,
                       "command": "pytest validation/v2.7.42_q73_.../tests -q",
                       "recomputed_during_reconstruction": True},
        "engine": {"checks": ch.get("n"), "pass": ch.get("n_pass")},
    })
    wpkg(Q73, "Q73_TEST_RESULTS.json", t)
    return {"rebuilt": ["Q73_CHAIN_MATRIX.json", "Q73_ERROR_GAP_REGISTER.json",
                        "Q73_ORIGINALITY_MATRIX.json", "Q73_TEST_RESULTS.json"],
            "pytest_tail": tail}


def main():
    out = {"Q74": rebuild_q74(), "Q73": rebuild_q73()}
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
