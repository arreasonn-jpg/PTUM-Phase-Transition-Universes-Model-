#!/usr/bin/env python3
"""Stage-1 solver-tolerance & output-grid convergence experiment (v1.0).

PREDEFINED EXPERIMENT (bounds fixed BEFORE running; archived evidence is read
only; new outputs go to a separate directory with their own manifest).

Fixed physics/IC (pinned from reports/kz_stage1/quench_start_1p10.summary.json):
  PTUMParameters(V0=1e60) defaults, N=12, L=8/mu, seed=11,
  phi_over_phi_c=1.10, phi_dot=0, bias=0, adiabatic vacuum D1.4,
  tau in [0,20], DOP853, max_rhs=400000, units natural, M_PL reduced,
  metric signature (-+++).  regeneration_key:
  seed=11|n=12|L=8.0|phi_i=1.1|phidot_i=0.0

Runs (5):
  ref81    DOP853 rtol=1e-7 atol=1e-9  out=81   (reference rerun)
  tight81  DOP853 rtol=1e-9 atol=1e-11 out=81
  loose81  DOP853 rtol=1e-5 atol=1e-7  out=81
  ref161   DOP853 rtol=1e-7 atol=1e-9  out=161  (output-grid effect)
  tight161 DOP853 rtol=1e-9 atol=1e-11 out=161  (tolerance x grid cell)

PREDEFINED ACCEPTANCE (all must hold for VALIDATED numerical layer):
  T1 tolerance monotonicity: d(tight81,ref81) <= d(loose81,ref81)
        for each of rho_total, H_over_mu, scale_factor (max-rel over shared tau).
  T2 tight stability: d(tight81,ref81) < 1e-4 for rho, H, a, Phi_mean.
  T3 grid effect separated: d(ref161,ref81) < 1e-4 (evaluated on the81 shared
        points; 161-grid even indices coincide with the81-grid exactly);
        grid effect and tolerance effect are REPORTED SEPARATELY.
  T4 archived reproduction: d(ref81,archived_quench_start) < 1e-8 (near-
        deterministic rerun; actual value always reported).
  T5 residual stability: continuity/raychaudhuri/expansion residuals of
        tight81 <= 2x ref81 residual; Friedmann < 1e-9 on every run.
  T6 positivity: min(rho)>0, min(a)>0, min(H)>0 on every run.
  T7 formation observables: |d settled_vev_sq|/ref < 1e-4; |d tau_c| <= 0.25
        (one output step); |d formation_tau| <= 0.25.

NOT TESTED (recorded, never emulated):
  * solver FAMILY (Radau etc.): run_twofield_lattice_waterfall has no
    `method` parameter (DOP853 hardwired) -> NOT_SUPPORTED_BY_SOLVER;
    recipe: add method kwarg + cross-solver test (backlog).
  * field-equation residuals, energy-transfer closure, moving-minimum balance:
    require RHS re-evaluation / internal steps, not available from stored
    output arrays -> NOT_TESTED.
  * subsampled output grids are NOT a solver-tolerance probe.

Output: validation/solver_convergence_results_v1.0.json +
        validation/solver_convergence_runs/*.{npz,json} (separate manifest).
Statuses here are numerical-engineering only; Gate 5 stays NOT MET.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from datetime import datetime, timezone

import numpy as np

from ptum_gate5_kz_stage1 import run_kz_stage1
from ptum_task1_simulation import M_PL, PTUMParameters

SCHEMA = "ptum.stage1_solver_convergence/v1"
FIXED = {
    "V0_GeV4": 1.0e60, "n_cells": 12, "box_size_over_mu": 8.0, "seed": 11,
    "phi_over_phi_c": 1.10, "phi_dot_over_mu_phi_c": 0.0,
    "tau_span": [0.0, 20.0], "max_rhs_evaluations": 400000,
    "method": "DOP853", "bias_over_mu3": 0.0,
    "regeneration_key": "seed=11|n=12|L=8.0|phi_i=1.1|phidot_i=0.0",
    "M_PL_GeV_reduced": float(M_PL), "metric_signature": "(-+++)",
}
RUNS = {
    "ref81":    {"rtol": 1.0e-7, "atol": 1.0e-9, "n_output_points": 81},
    "tight81":  {"rtol": 1.0e-9, "atol": 1.0e-11, "n_output_points": 81},
    "loose81":  {"rtol": 1.0e-5, "atol": 1.0e-7, "n_output_points": 81},
    "ref161":   {"rtol": 1.0e-7, "atol": 1.0e-9, "n_output_points": 161},
    "tight161": {"rtol": 1.0e-9, "atol": 1.0e-11, "n_output_points": 161},
}
THRESHOLDS = {
    "T1_monotonic": "d(tight81,ref81) <= d(loose81,ref81) per series",
    "T2_tight_stability_max_rel": 1.0e-4,
    "T3_grid_effect_max_rel": 1.0e-4,
    "T4_archived_repro_max_rel": 1.0e-8,
    "T5_residual_tight_over_ref_max": 2.0,
    "T5_friedmann_max": 1.0e-9,
    "T6_positivity": "min rho,a,H > 0",
    "T7_settled_vev_sq_rel": 1.0e-4,
    "T7_tau_abs": 0.25,
}


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(path: str) -> dict[str, np.ndarray]:
    with np.load(path) as z:
        return {k: np.asarray(z[k], dtype=float) for k in z.files}


def friedmann_rel(d, mu):
    h2 = (d["H_over_mu"] * mu) ** 2
    h2r = d["rho_total"] / (3.0 * M_PL ** 2)
    return float(np.max(np.abs(h2 - h2r) / np.maximum(np.maximum(h2, h2r), 1e-300)))


def continuity_trap_rel(d):
    t, h, r, p = d["tau"], d["H_over_mu"], d["rho_total"], d["pressure_total"]
    ig = 3.0 * h * (r + p)
    cum = np.concatenate(([0.0], np.cumsum(0.5 * (ig[1:] + ig[:-1]) * np.diff(t))))
    bal = r - r[0] + cum
    return float(np.max(np.abs(bal)) / max(float(np.max(np.abs(r))), 1e-300))


def expansion_rel(d):
    t, h, a = d["tau"], d["H_over_mu"], d["scale_factor"]
    da = np.gradient(a, t, edge_order=2)
    rel = np.abs(da - h * a) / np.maximum(np.abs(da), 1e-300)
    return float(np.max(rel[2:-2]))


def raychaudhuri_rel(d, mu):
    t = d["tau"]
    H = d["H_over_mu"] * mu
    ig = -(d["rho_total"] + d["pressure_total"]) / (2.0 * M_PL ** 2 * mu)
    cum = np.concatenate(([0.0], np.cumsum(0.5 * (ig[1:] + ig[:-1]) * np.diff(t))))
    bal = H - H[0] - cum
    return float(np.max(np.abs(bal)) / max(float(np.max(np.abs(H))), 1e-300))


def series_max_rel(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.maximum(np.maximum(np.abs(a), np.abs(b)), 1e-300)
    return float(np.max(np.abs(a - b) / denom))


def diff_runs(x: dict, y: dict) -> dict[str, float]:
    """Max-relative trajectory difference on shared tau points."""
    tx, ty = x["tau"], y["tau"]
    if tx.size == ty.size:
        shared_x, shared_y = x, y
    elif tx.size > ty.size:
        # x is the finer grid: sample it at the coarser y points
        step = round((tx.size - 1) / (ty.size - 1))
        assert step >= 2 and tx.size == step * (ty.size - 1) + 1 and \
            np.allclose(tx[::step], ty, atol=1e-12), "grids do not coincide"
        shared_x = {k: (v[::step] if (v.ndim == 1 and v.size == tx.size) else v)
                    for k, v in x.items()}
        shared_y = y
    else:
        # y is the finer grid: sample it at the coarser x points
        step = round((ty.size - 1) / (tx.size - 1))
        assert step >= 2 and ty.size == step * (tx.size - 1) + 1 and \
            np.allclose(ty[::step], tx, atol=1e-12), "grids do not coincide"
        shared_x = x
        shared_y = {k: (v[::step] if (v.ndim == 1 and v.size == ty.size) else v)
                    for k, v in y.items()}
    out = {}
    for s in ("rho_total", "H_over_mu", "scale_factor", "Phi_mean", "psi_variance"):
        out[s] = series_max_rel(shared_x[s], shared_y[s])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", default="validation/solver_convergence_runs")
    ap.add_argument("--manifest", default="validation/solver_convergence_results_v1.0.json")
    ap.add_argument("--archive", default="reports/kz_stage1/quench_start_1p10.npz")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    params = PTUMParameters(V0=FIXED["V0_GeV4"])
    mu = float(params.mu)

    runs: dict[str, dict] = {}
    data: dict[str, dict] = {}
    timings = {}
    for name, cfg in RUNS.items():
        t0 = time.time()
        raw = os.path.join(args.out_dir, f"{name}.npz")
        summary = run_kz_stage1(
            params,
            n_cells=FIXED["n_cells"],
            box_size_over_mu=FIXED["box_size_over_mu"],
            seed=FIXED["seed"],
            phi_over_phi_c=FIXED["phi_over_phi_c"],
            phi_dot_over_mu_phi_c=FIXED["phi_dot_over_mu_phi_c"],
            tau_span=tuple(FIXED["tau_span"]),
            n_output_points=cfg["n_output_points"],
            rtol=cfg["rtol"],
            atol=cfg["atol"],
            max_rhs_evaluations=FIXED["max_rhs_evaluations"],
            raw_output_path=raw,
            label=name,
        )
        timings[name] = round(time.time() - t0, 1)
        d = _load(raw)
        data[name] = d
        runs[name] = {
            "config": cfg,
            "npz": raw,
            "npz_sha256": _sha256(raw),
            "wall_seconds": timings[name],
            "rhs_evaluations": summary["solver"].get("rhs_evaluations"),
            "success": True,
            "metrics": {
                "friedmann_max_rel": friedmann_rel(d, mu),
                "continuity_trap_max_rel": continuity_trap_rel(d),
                "expansion_max_rel": expansion_rel(d),
                "raychaudhuri_integral_max_rel": raychaudhuri_rel(d, mu),
                "min_rho": float(np.min(d["rho_total"])),
                "min_a": float(np.min(d["scale_factor"])),
                "min_H": float(np.min(d["H_over_mu"])),
                "tau_c": summary["quench"]["tau_c"],
                "tau_Q": summary["quench"]["tau_Q_dimensionless"],
                "formation_tau": summary["formation"]["formation_tau"],
                "settled_vev_sq_GeV2": summary["formation"]["settled_vev_sq_GeV2"],
            },
        }
        print(f"[run] {name} {timings[name]}s rhs={runs[name]['rhs_evaluations']}")

    # archived reference
    arch = _load(args.archive)
    data["archived"] = arch
    arch_metrics = {
        "friedmann_max_rel": friedmann_rel(arch, mu),
        "continuity_trap_max_rel": continuity_trap_rel(arch),
        "expansion_max_rel": expansion_rel(arch),
        "raychaudhuri_integral_max_rel": raychaudhuri_rel(arch, mu),
    }

    diffs = {
        "T4_ref81_vs_archived": diff_runs(data["ref81"], arch),
        "T1_tight81_vs_ref81": diff_runs(data["tight81"], data["ref81"]),
        "T1_loose81_vs_ref81": diff_runs(data["loose81"], data["ref81"]),
        "T3_ref161_vs_ref81": diff_runs(data["ref161"], data["ref81"]),
        "tight161_vs_ref161": diff_runs(data["tight161"], data["ref161"]),
        "tight161_vs_tight81": diff_runs(data["tight161"], data["tight81"]),
    }

    # ---- acceptance ----
    checks: dict[str, dict] = {}

    def add(tid, ok, detail):
        checks[tid] = {"pass": bool(ok), "detail": detail}

    key_series = ("rho_total", "H_over_mu", "scale_factor")
    t1 = {s: diffs["T1_tight81_vs_ref81"][s] <= diffs["T1_loose81_vs_ref81"][s]
          for s in key_series}
    add("T1_tolerance_monotonicity", all(t1.values()), t1)

    t2 = {s: diffs["T1_tight81_vs_ref81"][s] < THRESHOLDS["T2_tight_stability_max_rel"]
          for s in ("rho_total", "H_over_mu", "scale_factor", "Phi_mean")}
    add("T2_tight_stability", all(t2.values()), t2)

    t3 = diffs["T3_ref161_vs_ref81"]
    add("T3_grid_effect_separated",
        max(t3[s] for s in key_series) < THRESHOLDS["T3_grid_effect_max_rel"],
        {s: t3[s] for s in key_series})

    t4 = diffs["T4_ref81_vs_archived"]
    add("T4_archived_reproduction",
        max(t4.values()) < THRESHOLDS["T4_archived_repro_max_rel"], t4)

    m_ref, m_tight = runs["ref81"]["metrics"], runs["tight81"]["metrics"]
    t5 = {}
    for k in ("continuity_trap_max_rel", "raychaudhuri_integral_max_rel", "expansion_max_rel"):
        t5[k] = m_tight[k] <= THRESHOLDS["T5_residual_tight_over_ref_max"] * max(m_ref[k], 1e-300)
    t5["friedmann_all_runs"] = all(
        r["metrics"]["friedmann_max_rel"] < THRESHOLDS["T5_friedmann_max"]
        for r in runs.values())
    add("T5_residual_stability", all(t5.values()), t5)

    t6 = {name: (r["metrics"]["min_rho"] > 0 and r["metrics"]["min_a"] > 0
                 and r["metrics"]["min_H"] > 0)
          for name, r in runs.items()}
    add("T6_positivity", all(t6.values()), t6)

    t7 = {
        "settled_vev_sq_rel": abs(m_tight["settled_vev_sq_GeV2"] - m_ref["settled_vev_sq_GeV2"])
        / abs(m_ref["settled_vev_sq_GeV2"]),
        "tau_c_abs": abs(m_tight["tau_c"] - m_ref["tau_c"]),
        "formation_tau_abs": (abs(m_tight["formation_tau"] - m_ref["formation_tau"])
                              if m_tight["formation_tau"] == m_tight["formation_tau"]
                              and m_ref["formation_tau"] == m_ref["formation_tau"] else 0.0),
    }
    add("T7_formation_observables",
        t7["settled_vev_sq_rel"] < THRESHOLDS["T7_settled_vev_sq_rel"]
        and t7["tau_c_abs"] <= THRESHOLDS["T7_tau_abs"]
        and t7["formation_tau_abs"] <= THRESHOLDS["T7_tau_abs"], t7)

    all_pass = all(c["pass"] for c in checks.values())
    result = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "new_simulation_run": True,
        "new_outputs_directory": args.out_dir,
        "fixed_parameters": FIXED,
        "mu_GeV": mu,
        "runs": runs,
        "archived_reference": {"path": args.archive, "sha256": _sha256(args.archive),
                               "metrics": arch_metrics},
        "pairwise_trajectory_max_rel_diffs": diffs,
        "thresholds_predefined": THRESHOLDS,
        "checks": checks,
        "all_checks_pass": all_pass,
        "status": "VALIDATED (numerical layer)" if all_pass else "NOT MET / UNRESOLVED (see checks)",
        "not_tested": [
            {"item": "solver family (Radau/implicit)",
             "reason": "run_twofield_lattice_waterfall hardwires DOP853 (no method kwarg)",
             "recipe": "add method parameter + cross-solver Stage-1 test; compare same-IC orbits",
             "status": "NOT_SUPPORTED_BY_SOLVER -> NOT_TESTED"},
            {"item": "field-equation residuals / energy-transfer closure / moving-minimum balance",
             "reason": "require RHS re-evaluation or internal steps; stored output arrays insufficient",
             "recipe": "rerun with record_internal_steps/dense output and re-evaluate RHS",
             "status": "NOT_TESTED"},
            {"item": "looser-than-1e-5 / tighter-than-1e-9 tolerance trend",
             "reason": "bounds fixed by predefined design",
             "recipe": "extend RUNS table", "status": "NOT_TESTED"},
        ],
        "interpretation": "PROVISIONAL/VALIDATED numerical-engineering evidence only; "
                          "Gate 5 unchanged (NOT MET); no archived file touched.",
        "timings_seconds": timings,
    }
    os.makedirs(os.path.dirname(args.manifest) or ".", exist_ok=True)
    with open(args.manifest, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    print(json.dumps({"all_pass": all_pass, "status": result["status"],
                      "checks": {k: v["pass"] for k, v in checks.items()}}, indent=1))
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
