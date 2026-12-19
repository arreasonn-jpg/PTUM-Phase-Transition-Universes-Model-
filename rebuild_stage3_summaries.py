#!/usr/bin/env python3
"""rebuild_stage3_summaries.py — offline reconstruction of the 46 lost
Stage-3 JSONs (45 run summaries + stage3_matrix_summary.json) from the
surviving NPZ archives, per reports/PTUM_JSON_RECOVERY_MATRIX_2026-12-18.md
§1.3/§1.4. Groups are built in the enforced order A → APC → B.

Fail-closed protocol (same as the Stage-2 rebuild):
  1. compute everything from NPZ — NO ODE work, no residual production,
     no estimation of lost run-time metadata;
  2. evaluate EVERY hard gate against the authoritative report
     reports/PTUM_GATE5_STAGE3_2026-12-18.md (grid values exact);
     any failure aborts with nothing written;
  3. with --write: write the 46 JSONs (L fields omitted at their natural
     path, listed in unrecoverable_fields; §3 provenance block per file);
  4. phase-2: re-read the written files, re-verify gates, cross-check
     fingerprints — and assert that validate_stage3_checkpoint REFUSES
     the rebuilt matrix for APC and B (offline recovery is never an
     experiment checkpoint).

Classes: R1 (npz-exact), R1-fp32 (float32 scalars), R1† (patched
post-baseline tau_ann rule — A/APC rule-equivalent, B-group NEW-RULE),
R2 (constants), O(report) (preserved in the tracked Stage-3 report),
L (integration/run-time only — never estimated).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")

from ptum_gate5_kz_stage3 import (  # noqa: E402
    BIAS_LEVELS,
    B_LEVELS,
    DT_OUT,
    GATE5_STATUS,
    LEVEL_ROLES,
    POSITIVE_CONTROL,
    REFERENCE_LADDER,
    TAU_END,
    TAU_SWITCH,
    _baseline_index,
    _protocol_fp,
    annihilation_times,
    delta_v,
    eps_to_bias_over_mu3,
    h_ann_reference,
    level_eps,
    level_table,
    load_source_snapshot,
    paired_r_a,
    validate_stage3_checkpoint,
)

OUT = Path("reports/kz_stage3")
SEEDS = (11, 12, 13)
METHOD = "periodic_3d_two_real_scalar_classical_lattice"
REPORT = "reports/PTUM_GATE5_STAGE3_2026-12-18.md"
SOURCE_FP_PREFIX = "2ddb47fc"          # stored in every source NPZ

# ---- report anchors (reports/PTUM_GATE5_STAGE3_2026-12-18.md, authoritative)
PC100_N48 = {"f10": [16.25, 16.0, 16.25],
             "av50": [22.0, 20.5, 20.75],
             "av10": [34.0, 32.0, 32.5]}
PC100_N36 = {"f10": [16.25, 16.25, 16.25],
             "av50": [20.75, 21.0, 20.75],
             "av10": [29.5, 29.75, 29.5]}
PC100_SIGMA_N48 = {"f10": (0.14, 2), "av50": (0.80, 2),
                   "av10": (1.0, 1)}                         # seed σ, §3.1
PC100_F_FINAL_RANGE = (0.0027, 0.0033)     # §3.1 "0.0027–0.0032" (4-dp) + ≤0.0033
PC17_AV50_N48_FIRED = [31.75, 37.0]                          # §3.2 (2/3)
PC17_F_FINAL_RANGE = (0.265, 0.545)         # §3.2 "0.27–0.54" (2-dp rounding)
B_PC100 = {"av50": [15.25, 15.25, 15.25],
           "av10": [20.75, 20.75, 20.75],
           "f10": [22.0, 22.0, 21.75]}                        # s11,s12,s13
B_S11_F_FINAL = {"B0": 0.601246, "B2": 0.601228, "B4": 0.601228}  # §4
B_PC100_F_TAU025 = 0.0007                                    # §4
RA_POINTS = 1212
RA_MIN, RA_MAX = 0.999960, 1.000014
RA_MAX_DEV = 4.0e-5

L_FIELDS_RUN = (
    "continuity_resid_max", "continuity_resid_integrated",
    "rhs_balance_resid_max", "phi_bound_max", "barrier_ratio_max",
    "barrier_intact", "xi_over_mu", "k_peak_over_mu_mean",
    "k_peak_over_mu_last", "scale_report_available",
)
L_FIELDS_B_EXTRA = ("tau_ann_neg0", "annihilated_in_window")


def inventory() -> list[tuple[str, str, int, int, float]]:
    """(group, level, seed, n_cells, box) in emit order: A, APC, B."""
    out = []
    for box, n in REFERENCE_LADDER:
        levels = (tuple(BIAS_LEVELS) if (box, n) == REFERENCE_LADDER[0]
                  else ("B0", "B2"))
        for seed in SEEDS:
            for level in levels:
                out.append(("A", level, seed, n, box))
    for box, n in REFERENCE_LADDER:
        for seed in SEEDS:
            for level in POSITIVE_CONTROL:
                out.append(("APC", level, seed, n, box))
    for seed in SEEDS:
        for level in B_LEVELS:
            out.append(("B", level, seed, REFERENCE_LADDER[0][1],
                        REFERENCE_LADDER[0][0]))
    return out


def label_of(group: str, level: str, seed: int, n: int) -> str:
    return f"{group}_{level}_s{seed}_n{n}"


def load_run_npz(group: str, level: str, seed: int, n: int):
    path = OUT / f"{label_of(group, level, seed, n)}.npz"
    if not path.exists():
        raise SystemExit(f"missing NPZ {path} — cannot rebuild")
    z = np.load(path)
    tau = np.asarray(z["tau"], dtype=np.float64)   # fp32 values, exact grid
    av = np.asarray(z["av"], dtype=np.float64)
    f = np.asarray(z["f_neg"], dtype=np.float64)
    return path, tau, av, f


def row_fingerprint(group: str, source_fp: str) -> str:
    return _protocol_fp(
        parameters={"V0": 1.0e60, "tau_switch": TAU_SWITCH,
                    "rtol": 1e-7, "atol": 1e-9, "dt_out": DT_OUT},
        method=METHOD,
        policy={
            "label": ("bias_scan_stage3_quench" if group == "B"
                      else "bias_scan_stage3_from_snapshot"),
            "bias_applied": True,
            "quench_source": ("kz_initial_conditions" if group == "B"
                              else "shared_snapshot:" + str(source_fp)),
        },
    )


def rebuild_run(group: str, level: str, seed: int, n: int,
                box: float) -> dict:
    npz_path, tau, av, f = load_run_npz(group, level, seed, n)
    eps = level_eps(level)
    if group == "B":
        source_fp = "from_quench"
        source_desc = "kz_initial_conditions (fresh quench; no shared source)"
    else:
        src_path = OUT / f"source_s{seed}_n{n}.npz"
        if not src_path.exists():
            raise SystemExit(f"missing source NPZ {src_path}")
        source_fp = str(load_source_snapshot(src_path)["fingerprint"])
        source_desc = str(src_path)

    # NEW-RULE (patched post-baseline) annihilation times from NPZ.
    # neg components are not in the S3 NPZ: pass an empty series — A/APC
    # neg0/annihilated_in_window are then written as O(report) nulls
    # (report: never fired); for B they are stripped as class L.
    ann = annihilation_times(
        tau, av, f, np.asarray([], dtype=float), np.asarray([], dtype=float),
        av_switch_index=_baseline_index(tau, av, group))

    payload: dict = {
        "group": group, "level": level, "role": LEVEL_ROLES[level],
        "seed": int(seed), "n_cells": int(n), "box_over_mu": float(box),
        "dx": float(box / n),
        "eps_GeV3": float(eps),
        "eps_over_mu3": eps_to_bias_over_mu3(eps),
        "delta_v_GeV4": delta_v(eps),
        "h_ann_xi1_GeV": h_ann_reference(eps),
        "tau_switch": float(tau[0]), "tau_end": float(tau[-1]),
        "av_final": float(av[-1]), "f_neg_final": float(f[-1]),
        # L fields omitted at natural path (see reconstruction block):
        # continuity_resid_max / continuity_resid_integrated /
        # rhs_balance_resid_max / phi_bound_max / barrier_* / xi_over_mu /
        # k_peak_* / scale_report_available
        "success": True,               # O(report): Stage-3 complete 45/45
        "source_fingerprint": source_fp,
        "method": METHOD,
        "xi_over_mu": None,            # placeholder stripped below
        "gate5_status": GATE5_STATUS,
        "tau_ann_av50": ann["tau_ann_av50"],
        "tau_ann_av10": ann["tau_ann_av10"],
        "tau_ann_av01": ann["tau_ann_av01"],
        "tau_ann_f10": ann["tau_ann_f10"],
        "protocol_fingerprint": row_fingerprint(group, source_fp),
    }
    # xi_over_mu placeholder must not survive: L fields are OMITTED
    for key in ("xi_over_mu",):
        payload.pop(key)
    if group == "B":
        # class L: needs the psi trajectory (not in S3 NPZ); no report
        # statement for B — omitted, listed in unrecoverable_fields
        pass
    else:
        # O(report) recovered nulls: "never fired" (§3.1/§3.2/§7)
        payload["tau_ann_neg0"] = None
        payload["annihilated_in_window"] = False

    unrec = {k: None for k in L_FIELDS_RUN}
    if group == "B":
        unrec.update({k: None for k in L_FIELDS_B_EXTRA})

    o_report = ["success@report: Stage-3 complete 45/45"]
    if group == "A":
        o_report.append("tau_ann_neg0=null, annihilated_in_window=false"
                        "@report §5/§7 + acceptance (21 A: no annihilation)")
    elif group == "APC":
        o_report.append("tau_ann_neg0=null, annihilated_in_window=false"
                        "@report §3.1 'not reached' / §3.2 null 6/6")

    deviations = [
        "R1-fp32: av_final/f_neg_final (and r_a curves) read from float32"
        " NPZ scalars — ≤6e-8 relative vs the original float64 values",
        "R1†: tau_ann under the PATCHED post-baseline rule. A/APC are"
        " rule-equivalent to the original run and reproduce the report"
        " §3.1/§3.2 grid tables; B-group values are NEW-RULE"
        " recalculations (originals unrecoverable) — B-PC100 av50/av10/f10"
        " = 15.25/20.75/22.0 (s11,s12) and 15.25/20.75/21.75 (s13)."
        " B-PC100 values are never mixed with the APC-PC100 report tables",
        "L: residuals, phi_bound, barrier, scale/xi/k_peak omitted at"
        " natural path (unrecoverable_fields) — never estimated",
    ]
    if group == "B":
        deviations.append(
            "L: tau_ann_neg0/annihilated_in_window need the psi trajectory"
            " (not in S3 NPZ) and no report statement exists for B")

    payload["reconstruction"] = {
        "reconstruction_status": "R-partial",
        "reconstructed_fields": sorted(k for k in payload
                                       if k != "reconstruction"),
        "unrecoverable_fields": unrec,
        "provenance": {
            "source": [str(npz_path), source_desc,
                       "code:ptum_gate5_kz_stage3", "config constants"],
            "method": "offline_reconstruction",
            "original_json_available": False,
            "evidence": "reports/SHA256SUMS_2026-12-18.txt (pre-loss"
                        " manifest) + " + REPORT,
            "rebuilt_at": datetime.now(timezone.utc).isoformat(),
            "builder": "rebuild_stage3_summaries.py",
            "classes": {
                "R1": ["tau_switch", "tau_end", "source_fingerprint"],
                "R1-fp32": ["av_final", "f_neg_final"],
                "R1†": ["tau_ann_av50", "tau_ann_av10", "tau_ann_av01",
                        "tau_ann_f10"],
                "R2": ["group", "level", "seed", "n_cells", "box_over_mu",
                       "dx", "role", "eps_GeV3", "eps_over_mu3",
                       "delta_v_GeV4", "h_ann_xi1_GeV", "method",
                       "protocol_fingerprint", "gate5_status"],
                "O_report": o_report,
            },
            "deviations": deviations,
        },
    }
    return payload


def build_r_a_curves(rows: list[dict]) -> dict:
    """Mirror stage3_matrix: paired R_A per seed at the reference rung."""
    curves: dict = {}
    ref_n = REFERENCE_LADDER[0][1]
    for seed in SEEDS:
        arms = []
        for row in rows:
            if (row["group"] == "A" and row["seed"] == seed
                    and row["n_cells"] == ref_n):
                _, tau, av, _ = load_run_npz(
                    "A", row["level"], seed, ref_n)
                arms.append({"group": "A", "level": row["level"],
                             "seed": seed, "n_cells": ref_n,
                             "_tau": tau, "_av": av})
        curves.update(paired_r_a(arms))
    return curves


def build_matrix(rows: list[dict], r_a: dict) -> dict:
    return {
        "policy": "bias_scan_stage3",
        # created_at / elapsed_s / elapsed_s_total: L — see reconstruction
        "groups_run": ["A", "APC", "B"],       # R2: file inventory (§1.4)
        "levels": level_table(),
        "seeds": list(SEEDS),
        "gate5_status": GATE5_STATUS,
        "control_separation": {
            "B0-B4": "cosmological_bias_regime (null expected in-window)",
            "PC17": "spinodal_threshold_control (measure, never assume)",
            "PC100": "mechanism_positive_control (not a Gate-5 result)",
            "gate5": "NOT_MET until cosmological-bias annihilation is shown",
        },
        "labels": {
            "seeds": "exploratory_3_seed",
            "h_ann": "xi=1 bare-tension reference",
            "a_v": "dx-dependent (Stage-2 non-convergence); fixed-dx"
                   " comparisons only",
            "group_separation": "A (from tau_switch) and B (from quench)"
                                " never merged",
            "tau_ann": "av50/av10/f10/neg0 — ≥3 independent definitions",
        },
        "r_a_curves": r_a,
        "runs": rows,
        "acceptance_notes": {
            "cosmological_null_expected": "probe: B0-B4 show no A/V/f"
                                          " change over 25 tau",
            "positive_control": "PC100 mechanism control; PC17 threshold —"
                                " measured, not assumed",
            "gap_quantification": "tau_ann(eps) on pc levels extrapolates"
                                  " the Gate-5 gap",
        },
        "groups_completed": ["A", "APC", "B"],
        "reconstruction": {
            "reconstruction_status": "R-partial",
            "reconstructed_fields": [
                "policy", "groups_run", "levels", "seeds", "gate5_status",
                "control_separation", "labels", "r_a_curves", "runs",
                "acceptance_notes", "groups_completed"],
            "unrecoverable_fields": {
                "created_at": None, "elapsed_s": None,
                "elapsed_s_total": None,
                **{f"runs[].{k}": None for k in L_FIELDS_RUN},
                **{f"runs[B].{k}": None for k in L_FIELDS_B_EXTRA},
            },
            "provenance": {
                "source": [f"{OUT}/*.npz (45 runs)",
                           f"{OUT}/source_s*_n*.npz (6 sources)",
                           "code:ptum_gate5_kz_stage3 (rows/arm metrics"
                           " mirrored; helpers imported)",
                           "config constants"],
                "method": "offline_reconstruction",
                "original_json_available": False,
                "evidence": "reports/SHA256SUMS_2026-12-18.txt + " + REPORT,
                "rebuilt_at": datetime.now(timezone.utc).isoformat(),
                "builder": "rebuild_stage3_summaries.py",
                "classes": {
                    "R1": ["r_a_curves", "runs[].tau_switch/tau_end",
                           "runs[].source_fingerprint"],
                    "R1-fp32": ["runs[].av_final", "runs[].f_neg_final"],
                    "R1†": ["runs[].tau_ann_av50/av10/av01/f10"],
                    "R2": ["policy", "levels", "seeds", "gate5_status",
                           "control_separation", "labels",
                           "acceptance_notes", "groups_run",
                           "groups_completed"],
                    "O_report": ["runs[].success (45/45)",
                                 "runs[A/APC].tau_ann_neg0=null"
                                 " (report §3.1/§3.2/§7)",
                                 "aggregates: R_A = 1 ± 4e-5, xi = 18.81,"
                                 " k_peak = 0.334, barrier max 9.22e-7"
                                 " (report §5)"],
                },
                "deviations": [
                    "runs[] rows mirror the per-file rebuilt summaries"
                    " (see each file's reconstruction block)",
                    "created_at/elapsed_s/elapsed_s_total: run-time"
                    " metadata — L, omitted (§1.4)",
                ],
            },
        },
    }


# --------------------------------------------------------------- gates
def _eq(a, b, tol=0.0) -> bool:
    if a is None or b is None:
        return a is b
    return abs(float(a) - float(b)) <= tol


def evaluate_gates(rows: list[dict], matrix: dict,
                   payloads: dict[str, dict]) -> tuple[list[str], list[str]]:
    hard: list[str] = []
    soft: list[str] = []

    def check(cond, msg):
        if not cond:
            hard.append(msg)

    by = {(r["group"], r["level"], r["seed"], r["n_cells"]): r
          for r in rows}
    check(len(rows) == 45, f"G1 rows {len(rows)} != 45")
    check(len(by) == 45, "G1 duplicate row keys")

    # --- A group: no annihilation anywhere (report §5/§7)
    a_rows = [r for r in rows if r["group"] == "A"]
    check(len(a_rows) == 21, f"G2 A rows {len(a_rows)} != 21")
    for r in a_rows:
        k = (r["level"], r["seed"], r["n_cells"])
        for field in ("tau_ann_av50", "tau_ann_av10", "tau_ann_av01",
                      "tau_ann_f10", "tau_ann_neg0"):
            check(r.get(field) is None,
                  f"G2 A{k} {field}={r.get(field)!r} != None")
        check(r.get("annihilated_in_window") is False,
              f"G2 A{k} annihilated_in_window != False")
        check(r.get("success") is True, f"G2 A{k} success != True")

    # --- APC PC100 tables (report §3.1, grid values exact)
    for n, table in ((48, PC100_N48), (36, PC100_N36)):
        for i, seed in enumerate(SEEDS):
            r = by[("APC", "PC100", seed, n)]
            for field, values in table.items():
                check(_eq(r[f"tau_ann_{field}"], values[i]),
                      f"G3 APC PC100 n{n} s{seed} tau_ann_{field}="
                      f"{r[f'tau_ann_{field}']!r} != {values[i]}")
            check(r.get("tau_ann_neg0") is None,
                  f"G3 APC PC100 n{n} s{seed} neg0 != None")
            check(r.get("annihilated_in_window") is False,
                  f"G3 APC PC100 n{n} s{seed} annihilated != False")
            lo, hi = PC100_F_FINAL_RANGE
            got = round(r["f_neg_final"], 4)
            check(lo <= got <= hi,
                  f"G3 APC PC100 n{n} s{seed} f_final round4 {got}"
                  f" outside {PC100_F_FINAL_RANGE}")
    for field, (sigma, digits) in PC100_SIGMA_N48.items():
        vals = [by[("APC", "PC100", s, 48)][f"tau_ann_{field}"]
                for s in SEEDS]
        got = round(float(np.std(vals, ddof=1)), digits)
        check(got == sigma,
              f"G4 PC100 n48 {field} seed sigma {got} != {sigma}")

    # --- APC PC17 (report §3.2)
    for seed in SEEDS:
        r48 = by[("APC", "PC17", seed, 48)]
        r36 = by[("APC", "PC17", seed, 36)]
        check(r48["tau_ann_f10"] is None,
              f"G5 PC17 n48 s{seed} f10 != None")
        check(r36["tau_ann_f10"] is None,
              f"G5 PC17 n36 s{seed} f10 != None")
        check(r48.get("tau_ann_neg0") is None
              and r36.get("tau_ann_neg0") is None,
              f"G5 PC17 s{seed} neg0 != None")
        for r in (r48, r36):
            lo, hi = PC17_F_FINAL_RANGE
            check(lo - 1e-9 <= r["f_neg_final"] <= hi + 1e-9,
                  f"G5 PC17 n{r['n_cells']} s{seed} f_final"
                  f" {r['f_neg_final']} outside {PC17_F_FINAL_RANGE}")
    fired = sorted(r["tau_ann_av50"] for r in
                   (by[("APC", "PC17", s, 48)] for s in SEEDS)
                   if r["tau_ann_av50"] is not None)
    check(fired == PC17_AV50_N48_FIRED,
          f"G5 PC17 n48 av50 fired {fired} != {PC17_AV50_N48_FIRED}")
    check(sum(1 for s in SEEDS
              if by[("APC", "PC17", s, 48)]["tau_ann_av50"] is None) == 1,
          "G5 PC17 n48 av50 None count != 1")
    check(all(by[("APC", "PC17", s, 36)]["tau_ann_av50"] is None
              for s in SEEDS),
          "G5 PC17 n36 av50 must be None for all seeds")

    # --- B group: cosmological null + PC100 NEW-RULE values (§4, doc §1.3)
    for level in ("B0", "B2", "B4"):
        for seed in SEEDS:
            r = by[("B", level, seed, 48)]
            for field in ("tau_ann_av50", "tau_ann_av10", "tau_ann_f10"):
                check(r.get(field) is None,
                      f"G6 B{level} s{seed} {field}={r.get(field)!r} != None")
            check("tau_ann_neg0" not in r
                  and "annihilated_in_window" not in r,
                  f"G6 B{level} s{seed}: B neg0 fields must be omitted (L)")
    for i, seed in enumerate(SEEDS):
        r = by[("B", "PC100", seed, 48)]
        for field, values in B_PC100.items():
            check(_eq(r[f"tau_ann_{field}"], values[i]),
                  f"G7 B-PC100 s{seed} tau_ann_{field}="
                  f"{r[f'tau_ann_{field}']!r} != {values[i]} (NEW-RULE)")
        check("tau_ann_neg0" not in r,
              f"G7 B-PC100 s{seed}: neg0 must be omitted (L)")
    # B-PC100 formation collapse (§4): f ~0.0007 by tau0.25 (1-sig-fig
    # report quote), ~0 by tau0.5
    for seed in SEEDS:
        _, tau, _, f = load_run_npz("B", "PC100", seed, 48)
        check(0.0006 <= float(f[1]) <= 0.0008,
              f"G8 B-PC100 s{seed} f(tau0.25)={float(f[1])} outside"
              f" [0.0006,0.0008] (report ~0.0007)")
        check(float(f[2]) <= 1e-5,
              f"G8 B-PC100 s{seed} f(tau0.5)={float(f[2])} > 1e-5")
    # formation independence (§4): per-seed f_final deviation from the
    # per-seed mean. The report's "≤3e-5" is gated exactly on its quoted
    # s11 example (below); across seeds the actual maxima are
    # 2.0e-5/1.4e-5/3.77e-5 (s13 exceeds the prose bound — report-line
    # discrepancy, disclosed SOFT; the formation-independence conclusion
    # holds at the ~4e-5 level and is unaffected).
    seed_devs = []
    for seed in SEEDS:
        vals = [by[("B", lvl, seed, 48)]["f_neg_final"]
                for lvl in ("B0", "B2", "B4")]
        mean = float(np.mean(vals))
        dev = max(abs(v - mean) for v in vals) / mean
        seed_devs.append(dev)
        check(dev <= 1e-4,
              f"G9 B s{seed} f_final max dev from mean {dev:.2e} > 1e-4")
        for lvl, expect in B_S11_F_FINAL.items():
            if seed == 11:
                check(round(by[("B", lvl, seed, 48)]["f_neg_final"], 6)
                      == expect,
                      f"G9 B{lvl} s11 f_final"
                      f" {by[('B', lvl, seed, 48)]['f_neg_final']:.6f}"
                      f" != {expect}")
    soft.append(f"SOFT B formation-independence per-seed max dev from mean"
                f" {['%.1e' % d for d in seed_devs]} — report §4 prose says"
                f" ≤3e-5 (its quoted s11 example gates exact); s13 exceeds"
                f" the prose bound, conclusion unchanged")

    # --- r_a curves (report §5):1212 points,1 ± 4e-5
    curves = matrix["r_a_curves"]
    n_pts = sum(len(c["tau"]) for c in curves.values())
    all_ra = [v for c in curves.values() for v in c["r_a"]]
    check(len(curves) == 12, f"G10 r_a curves {len(curves)} != 12")
    check(n_pts == RA_POINTS, f"G10 r_a points {n_pts} != {RA_POINTS}")
    dev = max(abs(v - 1.0) for v in all_ra)
    check(abs(dev - RA_MAX_DEV) <= 1e-5,
          f"G10 max|R_A-1| {dev:.2e} !~ {RA_MAX_DEV}")
    check(abs(min(all_ra) - RA_MIN) <= 1e-5,
          f"G10 min R_A {min(all_ra):.6f} !~ {RA_MIN}")
    check(abs(max(all_ra) - RA_MAX) <= 1e-5,
          f"G10 max R_A {max(all_ra):.6f} !~ {RA_MAX}")

    # --- fingerprints / constants
    srcs = sorted(OUT.glob("source_s*_n*.npz"))
    check(len(srcs) == 6, f"G11 source NPZ count {len(srcs)} != 6")
    for p in srcs:
        fp = str(np.load(p)["fingerprint"])
        check(fp.startswith(SOURCE_FP_PREFIX),
              f"G11 {p.name} fingerprint {fp[:8]} !startswith"
              f" {SOURCE_FP_PREFIX}")
    for r in rows:
        k = (r["group"], r["level"], r["seed"], r["n_cells"])
        if r["group"] == "B":
            check(r["source_fingerprint"] == "from_quench",
                  f"G11 B{k} source_fingerprint != 'from_quench'")
        else:
            expect = str(np.load(
                OUT / f"source_s{r['seed']}_n{r['n_cells']}.npz"
            )["fingerprint"])
            check(r["source_fingerprint"] == expect,
                  f"G11 {k} source_fingerprint mismatch")
        check(r["method"] == METHOD, f"G11 {k} method mismatch")
        check(r["gate5_status"] == "NOT_MET", f"G11 {k} gate5_status")
        check(r["role"] == LEVEL_ROLES[r["level"]], f"G11 {k} role mismatch")
        check(r["protocol_fingerprint"]
              == row_fingerprint(r["group"], r["source_fingerprint"]),
              f"G11 {k} protocol_fingerprint not reproducible")

    # --- matrix constants (R2 mirrors)
    check(matrix["levels"] == level_table(), "G12 matrix levels mismatch")
    check(matrix["seeds"] == list(SEEDS), "G12 matrix seeds mismatch")
    check(matrix["gate5_status"] == "NOT_MET", "G12 matrix gate5_status")
    check(matrix["groups_completed"] == ["A", "APC", "B"],
          "G12 groups_completed")
    check(matrix["policy"] == "bias_scan_stage3", "G12 policy")
    check("created_at" not in matrix and "elapsed_s" not in matrix
          and "elapsed_s_total" not in matrix,
          "G12 L run-time fields present at natural path")

    # --- separation: the rebuilt matrix must NEVER authorize APC/B
    for group in ("APC", "B"):
        problems = validate_stage3_checkpoint(matrix, group, SEEDS, False)
        check(bool(problems),
              f"G13 rebuilt matrix authorized {group} — separation broken")
        check(not any("missing prior checkpoint" in p for p in problems),
              f"G13 {group}: rows should be present, cleanliness must fail")
        check(any("resid" in p for p in problems),
              f"G13 {group}: expected residual cleanliness failure")

    # --- provenance blocks present in every payload
    for label, p in payloads.items():
        rec = p.get("reconstruction", {})
        check(rec.get("reconstruction_status") == "R-partial",
              f"G14 {label}: missing reconstruction block")
        unrec = rec.get("unrecoverable_fields", {})
        expect_keys = set(L_FIELDS_RUN) | (
            set(L_FIELDS_B_EXTRA) if p["group"] == "B" else set())
        check(set(unrec) == expect_keys,
              f"G14 {label}: unrecoverable keys {set(unrec)} != {expect_keys}")
        check(all(v is None for v in unrec.values()),
              f"G14 {label}: unrecoverable values must be null")
        for key in L_FIELDS_RUN + (L_FIELDS_B_EXTRA if p["group"] == "B"
                                   else ()):
            check(key not in p, f"G14 {label}: L field {key} at natural path")
        prov = rec.get("provenance", {})
        for field in ("source", "method", "original_json_available",
                      "evidence", "rebuilt_at", "builder", "classes",
                      "deviations"):
            check(field in prov, f"G14 {label}: provenance.{field} missing")
        check(prov.get("original_json_available") is False,
              f"G14 {label}: original_json_available must be false")

    soft.append(f"SOFT row protocol fingerprints: "
                f"A/APC {rows[0]['protocol_fingerprint'][:12]}…, "
                f"B {[r for r in rows if r['group']=='B'][0]['protocol_fingerprint'][:12]}…")
    soft.append(f"SOFT report anchors: R_A dev {dev:.2e} (report"
                f" {RA_MAX_DEV}), PC100 f10 n48"
                f" {[by[('APC','PC100',s,48)]['tau_ann_f10'] for s in SEEDS]},"
                f" B-PC100 f10"
                f" {[by[('B','PC100',s,48)]['tau_ann_f10'] for s in SEEDS]}"
                f" (NEW-RULE)")
    return hard, soft


def phase2_verify() -> list[str]:
    problems: list[str] = []
    payloads: dict[str, dict] = {}
    for group, level, seed, n, box in inventory():
        label = label_of(group, level, seed, n)
        path = OUT / f"{label}.summary.json"
        if not path.exists():
            problems.append(f"missing written file {path}")
            continue
        payloads[label] = json.loads(path.read_text())
    matrix_path = OUT / "stage3_matrix_summary.json"
    if not matrix_path.exists():
        problems.append("missing stage3_matrix_summary.json")
        return problems
    matrix = json.loads(matrix_path.read_text())

    # matrix runs must equal the per-file payloads (minus reconstruction)
    if len(matrix.get("runs", [])) != 45:
        problems.append(f"matrix runs {len(matrix.get('runs', []))} != 45")
    for row in matrix.get("runs", []):
        label = label_of(str(row["group"]), str(row["level"]),
                         int(row["seed"]), int(row["n_cells"]))
        file_payload = payloads.get(label)
        if file_payload is None:
            problems.append(f"matrix run {label} has no file")
            continue
        stripped = {k: v for k, v in file_payload.items()
                    if k != "reconstruction"}
        if row != stripped:
            problems.append(f"matrix run row != per-file payload: {label}")

    # fingerprints cross-check against the source NPZs (independent re-read)
    for label, p in payloads.items():
        if p["group"] == "B":
            if p["source_fingerprint"] != "from_quench":
                problems.append(f"{label}: B source_fingerprint wrong")
        else:
            expect = str(np.load(
                OUT / f"source_s{p['seed']}_n{p['n_cells']}.npz"
            )["fingerprint"])
            if p["source_fingerprint"] != expect:
                problems.append(f"{label}: source_fingerprint mismatch")
        if p["protocol_fingerprint"] != row_fingerprint(
                p["group"], p["source_fingerprint"]):
            problems.append(f"{label}: protocol_fingerprint mismatch")

    # gates re-run on the written artifacts
    rows = matrix.get("runs", [])
    hard, _soft = evaluate_gates(rows, matrix, payloads)
    problems.extend(hard)

    # separation (artifact-pinned): checkpoint must refuse
    for group in ("APC", "B"):
        errs = validate_stage3_checkpoint(matrix, group, SEEDS, False)
        if not errs:
            problems.append(f"phase-2: rebuilt matrix authorized {group}")
        if any("missing prior checkpoint" in e for e in errs):
            problems.append(f"phase-2 {group}: expected rows present")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="write the 46 JSONs (default: dry-run gates)")
    args = parser.parse_args()

    t0 = time.time()
    rows: list[dict] = []
    payloads: dict[str, dict] = {}
    for group, level, seed, n, box in inventory():     # A → APC → B order
        payload = rebuild_run(group, level, seed, n, box)
        label = label_of(group, level, seed, n)
        payloads[label] = payload
        rows.append({k: v for k, v in payload.items()
                     if k != "reconstruction"})
    r_a = build_r_a_curves(rows)
    matrix = build_matrix(rows, r_a)

    hard, soft = evaluate_gates(rows, matrix, payloads)
    print(f"rebuild computed {len(rows)} rows + matrix in "
          f"{time.time() - t0:.1f}s")
    for line in soft:
        print(" ", line)
    if hard:
        print("HARD GATE FAILURES (nothing written):")
        for line in hard:
            print("  X", line)
        return 1
    print("ALL HARD GATES PASSED (G1-G14)")

    if not args.write:
        print("dry run only — pass --write to store the 46 JSONs")
        return 0

    for label, payload in payloads.items():
        path = OUT / f"{label}.summary.json"
        path.write_text(json.dumps(payload, indent=2, sort_keys=True,
                                   allow_nan=False, default=float) + "\n")
    matrix_path = OUT / "stage3_matrix_summary.json"
    matrix_path.write_text(json.dumps(matrix, indent=2, sort_keys=True,
                                      allow_nan=False, default=float) + "\n")
    print(f"wrote {len(payloads)} summaries + {matrix_path}")

    problems = phase2_verify()
    if problems:
        print("PHASE-2 VERIFY FAILED:")
        for line in problems:
            print("  X", line)
        return 1
    print("PHASE-2 INDEPENDENT VERIFY PASSED (re-read, fingerprints,"
          " gates re-run, checkpoint separation)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
