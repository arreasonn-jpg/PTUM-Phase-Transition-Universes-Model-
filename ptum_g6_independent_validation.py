#!/usr/bin/env python3
"""Gate 6 independent particle-production & energy validation (v1.0).

PREDEFINED bounded validation experiment (no Stage-5 campaign; all runs small
mode-ODE / 16^3 lattice jobs on the pinned baseline config).

Baseline config (same as tests/test_ptum_resonance_relic.py):
  g_dm=4.0, m_chi/omega=0.1, phi_amp/omega=1.0, t_end=16,
  coupling_mode_norm=0.1, expanding with reduced_planck/omega=10, n_out=401,
  k window [0.05, 2.0], N_k=24.

Parts (all raw outputs -> validation/g6_g8_chain/g6_runs.json + this JSON):
  A. Producer reruns: baseline (expanding + Minkowski), N_k sweep
     (16,32,64,128), k_min sweep (0.005,0.02,0.05,0.1) - THE missing IR sweep,
     k_max sweep (1,2,4,8) - test-pins the audit UV item, tolerance/output
     robustness (3 rtol/atol x 2 n_output) for Wronskian/n_chi stability.
  B. INDEPENDENT integrator: fresh RK4 fixed-step implementation of the
     documented mode system (phi, log a, chi_k) written from the equations,
     NOT calling the producer ODE; shared physics equations + adiabatic IC
     formula (documented physics), independent code and integrator (RK4 vs
     DOP853). Compares n_chi_final, n_k_final, Wronskian, Minkowski energy
     drift, expanding continuity. dt-halving convergence recorded.
  C. Same-conditions Hartree vs 3D classical lattice comparison
     (run_3d_nonlinear_preheating_compare, identical parameters) - recorded as
     cross-implementation INSIDE the producer (never used to inflate E4).

Independence classes: A = SIMC (producer reruns/sensitivity),
B = IN (independent implementation of documented equations, shared IC
convention noted), C = cross-implementation inside producer.
No universal claims: all results are configuration-specific.
Gate 5 NOT MET / Stage-5 CLOSED / PR #36 OPEN (unchanged).

Output: validation/G6_INDEPENDENT_VALIDATION_v1.0.json
"""
from __future__ import annotations

import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ptum_gate6_preheating_3d import run_3d_nonlinear_preheating_compare
from ptum_resonance_relic import (
    _initial_adiabatic_chi,
    _trapz_weights,
    run_backreacting_resonance,
    resonance_grid_convergence,
)

SCHEMA = "ptum.g6_independent_validation/v1"
OUT_DIR = Path("validation/g6_g8_chain")

BASE = dict(
    g_dm=4.0,
    m_chi_over_omega=0.1,
    phi_amp_over_omega=1.0,
    t_end_omega=16.0,
    coupling_mode_norm=1.0e-1,
    n_output_points=401,
)

THRESHOLDS = {
    "n_chi_mine_vs_prod_max_rel": 1.0e-4,      # RK4 vs DOP853 final comoving number
    "n_k_mine_vs_prod_max_rel": 1.0e-4,        # per-mode occupations
    "wronskian_producer_max": 1.0e-6,          # test-pinned level
    "wronskian_rk4_max": 1.0e-5,               # fixed-step RK4 at dt<=5e-4
    "energy_drift_minkowski_rk4_max": 1.0e-5,
    "energy_drift_minkowski_prod_max": 1.0e-6,
    "rk4_dt_halving_reduces_error": True,
    "n_k_finest_pair_max_rel": 1.0e-3,         # matches pinned convergence test
}


def sha256_file(path: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Part B: independent implementation (documented equations, own RK4)
# ---------------------------------------------------------------------------

def _trapz_weights_independent(k: np.ndarray) -> np.ndarray:
    w = np.zeros_like(k)
    dk = np.diff(k)
    w[:-1] += 0.5 * dk
    w[1:] += 0.5 * dk
    return w


def _adiabatic_ic_independent(k: np.ndarray, a0: float, h0: float,
                              m_eff_sq0: float, dm_eff_sq_dt0: float):
    """1st-order adiabatic positive-frequency IC (standard formula, own code)."""
    omega = np.sqrt((k / a0) ** 2 + m_eff_sq0)
    omega_dot = (dm_eff_sq_dt0 - 2.0 * h0 * (k / a0) ** 2) / (2.0 * omega)
    x0 = 1.0 / np.sqrt(2.0 * omega)
    x_dot0 = (-1j * omega - 0.5 * omega_dot / omega) * x0
    chi0 = x0 / a0 ** 1.5
    chi_dot0 = (x_dot0 - 1.5 * h0 * x0) / a0 ** 1.5
    return chi0.astype(complex), chi_dot0.astype(complex), omega


def rk4_run(*, g: float, m_chi: float, phi0: float, phid0: float, k: np.ndarray,
            mpl: float | None, t_end: float, dt: float,
            include_backreaction: bool = True) -> dict:
    """Independent fixed-step RK4 integration of the documented system."""
    n_k = k.size
    wk = _trapz_weights_independent(k)
    phase_pref = 1.0e-1 / (2.0 * math.pi ** 2)  # coupling_mode_norm=0.1 baseline

    rho_phi0 = 0.5 * phid0 ** 2 + 0.5 * phi0 ** 2
    h0 = 0.0 if mpl is None else math.sqrt(max(rho_phi0, 0.0) / (3.0 * mpl ** 2))
    m_eff_sq0 = m_chi ** 2 + 2.0 * g * phi0 ** 2
    dm0 = 4.0 * g * phi0 * phid0
    chi0, chid0, _ = _adiabatic_ic_independent(k, 1.0, h0, m_eff_sq0, dm0)

    # state: [phi, phid, log_a, re(chi), im(chi), re(chid), im(chid)]
    y = np.concatenate(([phi0, phid0, 0.0], chi0.real, chi0.imag,
                        chid0.real, chid0.imag))

    def deriv(yv: np.ndarray) -> np.ndarray:
        phi, phid, log_a = yv[0], yv[1], yv[2]
        re_c, im_c = yv[3:3 + n_k], yv[3 + n_k:3 + 2 * n_k]
        re_d, im_d = yv[3 + 2 * n_k:3 + 3 * n_k], yv[3 + 3 * n_k:3 + 4 * n_k]
        chi = re_c + 1j * im_c
        chid = re_d + 1j * im_d
        a = math.exp(log_a)
        a3 = a ** 3
        m_eff_sq = m_chi ** 2 + 2.0 * g * phi ** 2
        kphys_sq = (k / a) ** 2
        omega_sq = kphys_sq + m_eff_sq
        omega = np.sqrt(np.maximum(omega_sq, 1e-300))
        # renormalized variance (instantaneous adiabatic subtraction)
        var_ren = phase_pref * np.sum(wk * k ** 2 * ((np.abs(chi) ** 2) - 1.0 / (2.0 * a3 * omega)))
        rho_k = 0.5 * (np.abs(chid) ** 2 + omega_sq * np.abs(chi) ** 2)
        rho_chi = phase_pref * np.sum(wk * k ** 2 * (rho_k - omega / (2.0 * a3)))
        p_k = (0.5 * np.abs(chid) ** 2 - 0.5 * m_eff_sq * np.abs(chi) ** 2
               - (kphys_sq / 6.0) * np.abs(chi) ** 2)
        p_chi = phase_pref * np.sum(wk * k ** 2 * (p_k - kphys_sq / (6.0 * a3 * omega)))
        rho_phi = 0.5 * phid ** 2 + 0.5 * phi ** 2
        rho_tot = rho_phi + (rho_chi if include_backreaction else 0.0)
        p_tot = (0.5 * phid ** 2 - 0.5 * phi ** 2) + (p_chi if include_backreaction else 0.0)
        h_now = 0.0 if mpl is None else math.sqrt(max(rho_tot, 1e-300) / (3.0 * mpl ** 2))
        eff_var = var_ren if include_backreaction else 0.0
        phi_dd = -3.0 * h_now * phid - (1.0 + 2.0 * g * eff_var) * phi
        chi_dd = -3.0 * h_now * chid - omega_sq * chi
        d = np.empty_like(yv)
        d[0] = phid
        d[1] = phi_dd
        d[2] = h_now
        d[3:3 + n_k] = chid.real
        d[3 + n_k:3 + 2 * n_k] = chid.imag
        d[3 + 2 * n_k:3 + 3 * n_k] = chi_dd.real
        d[3 + 3 * n_k:3 + 4 * n_k] = chi_dd.imag
        return d

    def diagnostics(yv: np.ndarray) -> dict:
        phi, phid, log_a = yv[0], yv[1], yv[2]
        chi = yv[3:3 + n_k] + 1j * yv[3 + n_k:3 + 2 * n_k]
        chid = yv[3 + 2 * n_k:3 + 3 * n_k] + 1j * yv[3 + 3 * n_k:3 + 4 * n_k]
        a = math.exp(log_a)
        a3 = a ** 3
        m_eff_sq = m_chi ** 2 + 2.0 * g * phi ** 2
        kphys_sq = (k / a) ** 2
        omega_sq = kphys_sq + m_eff_sq
        omega = np.sqrt(np.maximum(omega_sq, 1e-300))
        var_ren = phase_pref * np.sum(wk * k ** 2 * ((np.abs(chi) ** 2) - 1.0 / (2.0 * a3 * omega)))
        rho_k = 0.5 * (np.abs(chid) ** 2 + omega_sq * np.abs(chi) ** 2)
        rho_chi = phase_pref * np.sum(wk * k ** 2 * (rho_k - omega / (2.0 * a3)))
        rho_phi = 0.5 * phid ** 2 + 0.5 * phi ** 2
        rho_tot = rho_phi + (rho_chi if include_backreaction else 0.0)
        h_now = 0.0 if mpl is None else math.sqrt(max(rho_tot, 1e-300) / (3.0 * mpl ** 2))
        x = a ** 1.5 * chi
        x_dot = a ** 1.5 * (chid + 1.5 * h_now * chi)
        w = x * np.conjugate(x_dot) - np.conjugate(x) * x_dot
        n_k_arr = (np.abs(x_dot) ** 2 + omega_sq * np.abs(x) ** 2) / (2.0 * omega) - 0.5
        n_chi = phase_pref * np.sum(wk * k ** 2 * n_k_arr)
        return {"rho_phi": rho_phi, "rho_chi": rho_chi, "rho_tot": rho_tot,
                "wronskian": w, "n_k": n_k_arr, "n_chi": float(n_chi),
                "phi": phi, "log_a": log_a}

    n_steps = int(math.ceil(t_end / dt))
    dt_eff = t_end / n_steps
    max_w_err = 0.0
    energy0 = diagnostics(y)["rho_tot"]
    energy_max_dev = 0.0
    n_t_save = 401
    save_idx = set(np.linspace(0, n_steps, n_t_save).astype(int).tolist())
    rho_series = []
    for step in range(n_steps):
        k1 = deriv(y)
        k2 = deriv(y + 0.5 * dt_eff * k1)
        k3 = deriv(y + 0.5 * dt_eff * k2)
        k4 = deriv(y + dt_eff * k3)
        y = y + (dt_eff / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if step in save_idx or step == n_steps - 1:
            dg = diagnostics(y)
            max_w_err = max(max_w_err, float(np.max(np.abs(dg["wronskian"] - 1j))))
            if mpl is None:
                energy_max_dev = max(energy_max_dev,
                                     abs(dg["rho_tot"] - energy0) / max(abs(energy0), 1e-300))
            rho_series.append(dg["rho_tot"])
    dg = diagnostics(y)
    return {
        "dt": dt_eff,
        "n_steps": n_steps,
        "n_chi_final": dg["n_chi"],
        "n_k_final": dg["n_k"].tolist(),
        "max_wronskian_error": max_w_err,
        "energy_drift_relative": energy_max_dev if mpl is None else None,
        "rho_series": rho_series,
        "phi_final": dg["phi"],
        "scale_factor_final": math.exp(dg["log_a"]),
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    runs: dict[str, object] = {}

    k_base = np.linspace(0.05, 2.0, 24)

    # ---- A. producer baseline (expanding + Minkowski) ----
    t0 = time.time()
    base_exp = run_backreacting_resonance(
        **BASE, k_over_omega=k_base, reduced_planck_over_omega=10.0)
    runs["producer_baseline_expanding"] = {k: v for k, v in base_exp.items()}
    runs["producer_baseline_expanding"]["wall_seconds"] = round(time.time() - t0, 2)

    t0 = time.time()
    base_mink = run_backreacting_resonance(
        **BASE, k_over_omega=k_base, reduced_planck_over_omega=None)
    runs["producer_baseline_minkowski"] = dict(base_mink)
    runs["producer_baseline_minkowski"]["wall_seconds"] = round(time.time() - t0, 2)

    # ---- A2. N_k sweep (fixed window) ----
    nk_rows = []
    for n_k in (16, 32, 64, 128):
        kk = np.linspace(0.05, 2.0, n_k)
        r = run_backreacting_resonance(**BASE, k_over_omega=kk,
                                       reduced_planck_over_omega=10.0)
        nk_rows.append({"n_k": n_k, "n_chi_comoving_final": r["n_chi_comoving_final"],
                        "max_wronskian_error": r["max_wronskian_error"],
                        "rhs_evaluations": r["rhs_evaluations"]})
    finest, prev = nk_rows[-1]["n_chi_comoving_final"], nk_rows[-2]["n_chi_comoving_final"]
    runs["n_k_sweep"] = {
        "rows": nk_rows,
        "finest_pair_relative_diff": abs(finest - prev) / max(abs(finest), 1e-300),
        "class": "SIMC",
        "note": "extends the pinned (16,32,64) test with N_k=128",
    }

    # ---- A3. k_min sweep (THE missing IR sweep) ----
    kmin_rows = []
    for k_min in (0.005, 0.02, 0.05, 0.1):
        kk = np.linspace(k_min, 2.0, 32)
        r = run_backreacting_resonance(**BASE, k_over_omega=kk,
                                       reduced_planck_over_omega=10.0)
        kmin_rows.append({"k_min": k_min, "n_chi_comoving_final": r["n_chi_comoving_final"],
                          "max_wronskian_error": r["max_wronskian_error"]})
    ref = next(r["n_chi_comoving_final"] for r in kmin_rows if r["k_min"] == 0.05)
    for r in kmin_rows:
        r["rel_vs_kmin0p05"] = abs(r["n_chi_comoving_final"] - ref) / max(abs(ref), 1e-300)
    runs["k_min_sweep"] = {"rows": kmin_rows, "class": "SIMC",
                           "status": "MEASURED (fills acceptance's missing IR sweep)"}

    # ---- A4. k_max sweep (test-pins the audit UV item) ----
    kmax_rows = []
    for k_max in (1.0, 2.0, 4.0, 8.0):
        kk = np.linspace(0.05, k_max, 32)
        r = run_backreacting_resonance(**BASE, k_over_omega=kk,
                                       reduced_planck_over_omega=10.0)
        kmax_rows.append({"k_max": k_max, "n_chi_comoving_final": r["n_chi_comoving_final"],
                          "max_wronskian_error": r["max_wronskian_error"]})
    ref = next(r["n_chi_comoving_final"] for r in kmax_rows if r["k_max"] == 2.0)
    for r in kmax_rows:
        r["rel_vs_kmax2"] = abs(r["n_chi_comoving_final"] - ref) / max(abs(ref), 1e-300)
    runs["k_max_sweep"] = {"rows": kmax_rows, "class": "SIMC",
                           "status": "MEASURED (audit item now raw-recorded)"}

    # ---- A5. tolerance / output robustness (different solver settings) ----
    tol_rows = []
    for rtol, atol in ((1e-6, 1e-8), (1e-8, 1e-10), (1e-10, 1e-12)):
        for n_out in (101, 401):
            r = run_backreacting_resonance(
                **{**BASE, "n_output_points": n_out}, k_over_omega=k_base,
                reduced_planck_over_omega=10.0, rtol=rtol, atol=atol)
            tol_rows.append({"rtol": rtol, "atol": atol, "n_output_points": n_out,
                             "n_chi_comoving_final": r["n_chi_comoving_final"],
                             "max_wronskian_error": r["max_wronskian_error"],
                             "max_continuity_residual_relative":
                                 r["max_continuity_residual_relative"],
                             "rhs_evaluations": r["rhs_evaluations"]})
    n_ref = tol_rows[3]["n_chi_comoving_final"]  # rtol1e-8/1e-10, n_out401 (baseline)
    for r in tol_rows:
        r["rel_vs_baseline"] = abs(r["n_chi_comoving_final"] - n_ref) / max(abs(n_ref), 1e-300)
    runs["tolerance_output_robustness"] = {
        "rows": tol_rows, "class": "SIMC",
        "note": "Wronskian and n_chi under different solve_ivp tolerances and output grids",
    }

    # ---- A6. same-conditions Hartree vs 3D lattice (inside producer) ----
    t0 = time.time()
    cmp_res = run_3d_nonlinear_preheating_compare(
        g_dm=0.80, n_grid=16, t_end=40.0, dt=0.04)
    runs["hartree_vs_lattice_same_conditions"] = {
        "config": {"g_dm": 0.80, "n_grid": 16, "t_end": 40.0, "dt": 0.04},
        "lattice_3d_f_chi_exc": cmp_res["lattice_3d_f_chi_exc"],
        "hartree_f_chi": cmp_res["hartree_f_chi"],
        "lattice_3d_f_grad_phi_fragmented": cmp_res["lattice_3d_f_grad_phi_fragmented"],
        "energy_drift_relative": cmp_res["energy_drift_relative"],
        "ratio_hartree_over_lattice": (
            cmp_res["hartree_f_chi"] / cmp_res["lattice_3d_f_chi_exc"]
            if cmp_res["lattice_3d_f_chi_exc"] else None),
        "policy": cmp_res.get("policy"),
        "class": "cross-implementation INSIDE producer (not counted for E4)",
        "wall_seconds": round(time.time() - t0, 2),
    }

    # ---- B. independent RK4 ----
    t0 = time.time()
    prod_mink_final = base_mink["n_chi_comoving_final"]
    prod_mink_nk = np.asarray(base_mink["n_k_final"], dtype=float)

    rk4_mink = {}
    for dt in (1.0e-3, 5.0e-4):
        res = rk4_run(g=4.0, m_chi=0.1, phi0=1.0, phid0=0.0, k=k_base,
                      mpl=None, t_end=16.0, dt=dt)
        rk4_mink[f"dt={dt}"] = res
    best = rk4_mink["dt=0.0005"]
    worst = rk4_mink["dt=0.001"]

    prod_exp = base_exp
    rk4_exp = {}
    for dt in (1.0e-3, 5.0e-4):
        res = rk4_run(g=4.0, m_chi=0.1, phi0=1.0, phid0=0.0, k=k_base,
                      mpl=10.0, t_end=16.0, dt=dt)
        rk4_exp[f"dt={dt}"] = res
    best_e = rk4_exp["dt=0.0005"]

    n_chi_mink_rel = abs(best["n_chi_final"] - prod_mink_final) / max(abs(prod_mink_final), 1e-300)
    n_chi_exp_rel = abs(best_e["n_chi_final"] - prod_exp["n_chi_comoving_final"]) / max(
        abs(prod_exp["n_chi_comoving_final"]), 1e-300)
    nk_rel = float(np.max(np.abs(np.asarray(best["n_k_final"]) - prod_mink_nk)
                          / np.maximum(np.abs(prod_mink_nk), 1e-300)))
    dt_improve_mink = (abs(worst["n_chi_final"] - prod_mink_final)
                       > abs(best["n_chi_final"] - prod_mink_final))
    dt_improve_exp = (abs(rk4_exp["dt=0.001"]["n_chi_final"] - prod_exp["n_chi_comoving_final"])
                      > abs(best_e["n_chi_final"] - prod_exp["n_chi_comoving_final"]))

    runs["independent_rk4"] = {
        "class": "IN (own RK4 implementation of documented equations; shared physics/"
                 "IC convention with producer, independent code+integrator)",
        "minkowski": {
            "producer_n_chi_final": prod_mink_final,
            "rk4_n_chi_final_dt1e-3": worst["n_chi_final"],
            "rk4_n_chi_final_dt5e-4": best["n_chi_final"],
            "n_chi_rel_vs_producer": n_chi_mink_rel,
            "n_k_max_rel_vs_producer": nk_rel,
            "rk4_max_wronskian_error": max(worst["max_wronskian_error"],
                                           best["max_wronskian_error"]),
            "producer_max_wronskian_error": base_mink["max_wronskian_error"],
            "rk4_energy_drift": max(worst["energy_drift_relative"],
                                    best["energy_drift_relative"]),
            "producer_energy_drift": base_mink["minkowski_energy_drift_relative"],
            "dt_halving_reduces_producer_error": dt_improve_mink,
        },
        "expanding": {
            "producer_n_chi_final": prod_exp["n_chi_comoving_final"],
            "rk4_n_chi_final_dt5e-4": best_e["n_chi_final"],
            "n_chi_rel_vs_producer": n_chi_exp_rel,
            "rk4_max_wronskian_error": best_e["max_wronskian_error"],
            "producer_max_wronskian_error": prod_exp["max_wronskian_error"],
            "dt_halving_reduces_producer_error": dt_improve_exp,
        },
        "wall_seconds": round(time.time() - t0, 2),
    }

    # ---- acceptance ----
    checks = {}

    def add(tid, ok, detail):
        checks[tid] = {"pass": bool(ok), "detail": detail}

    add("T1_n_chi_mink_rk4_vs_producer",
        n_chi_mink_rel < THRESHOLDS["n_chi_mine_vs_prod_max_rel"], n_chi_mink_rel)
    add("T2_n_chi_expanding_rk4_vs_producer",
        n_chi_exp_rel < THRESHOLDS["n_chi_mine_vs_prod_max_rel"], n_chi_exp_rel)
    add("T3_n_k_occupations_match",
        nk_rel < THRESHOLDS["n_k_mine_vs_prod_max_rel"], nk_rel)
    add("T4_wronskian_producer",
        max(base_mink["max_wronskian_error"], prod_exp["max_wronskian_error"])
        < THRESHOLDS["wronskian_producer_max"],
        {"mink": base_mink["max_wronskian_error"],
         "exp": prod_exp["max_wronskian_error"]})
    add("T5_wronskian_rk4",
        max(worst["max_wronskian_error"], best["max_wronskian_error"],
            best_e["max_wronskian_error"]) < THRESHOLDS["wronskian_rk4_max"],
        {"mink_dt1e-3": worst["max_wronskian_error"],
         "mink_dt5e-4": best["max_wronskian_error"],
         "exp_dt5e-4": best_e["max_wronskian_error"]})
    add("T6_energy_drift_both",
        (worst["energy_drift_relative"] < THRESHOLDS["energy_drift_minkowski_rk4_max"]
         and best["energy_drift_relative"] < THRESHOLDS["energy_drift_minkowski_rk4_max"]
         and base_mink["minkowski_energy_drift_relative"]
         < THRESHOLDS["energy_drift_minkowski_prod_max"]),
        {"rk4_worst": worst["energy_drift_relative"],
         "rk4_best": best["energy_drift_relative"],
         "producer": base_mink["minkowski_energy_drift_relative"]})
    add("T7_rk4_dt_halving_convergence", dt_improve_mink and dt_improve_exp,
        {"mink": dt_improve_mink, "exp": dt_improve_exp})
    add("T8_nk_convergence_matches_pinned",
        runs["n_k_sweep"]["finest_pair_relative_diff"]
        < THRESHOLDS["n_k_finest_pair_max_rel"],
        runs["n_k_sweep"]["finest_pair_relative_diff"])

    all_pass = all(c["pass"] for c in checks.values())
    result = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "baseline_config": {**BASE, "k_window": [0.05, 2.0], "n_k": 24,
                            "reduced_planck_over_omega": 10.0},
        "thresholds_predefined": THRESHOLDS,
        "runs": runs,
        "checks": checks,
        "all_checks_pass": all_pass,
        "status": "VALIDATED (configuration-specific numerical layer)"
        if all_pass else "NOT MET / UNRESOLVED (see checks)",
        "raw_output": str(OUT_DIR / "g6_runs.json"),
        "interpretation": (
            "INDEPENDENT (RK4) vs producer (DOP853) agreement on n_chi/n_k/Wronskian/"
            "energy at shared physics+IC convention; sensitivity sweeps for N_k, k_min "
            "(new), k_max (new raw pin), tolerance/output. Same-condition Hartree-vs-"
            "lattice recorded as inside-producer cross-implementation. No universal "
            "claim; Gate 6 stays NOT MET."),
        "wall_seconds_total": round(time.time() - t_start, 1),
    }

    # raw dump (producer series + sweeps) - separate raw file
    raw_path = OUT_DIR / "g6_runs.json"
    raw_path.write_text(json.dumps({
        "schema": "ptum.g6_runs_raw/v1",
        "generated_utc": result["generated_utc"],
        "baseline_config": result["baseline_config"],
        "producer_baseline_expanding": runs["producer_baseline_expanding"],
        "producer_baseline_minkowski": runs["producer_baseline_minkowski"],
        "n_k_sweep": runs["n_k_sweep"],
        "k_min_sweep": runs["k_min_sweep"],
        "k_max_sweep": runs["k_max_sweep"],
        "tolerance_output_robustness": runs["tolerance_output_robustness"],
        "hartree_vs_lattice_same_conditions": runs["hartree_vs_lattice_same_conditions"],
        "independent_rk4": runs["independent_rk4"],
    }, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    out = Path("validation/G6_INDEPENDENT_VALIDATION_v1.0.json")
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=float),
                   encoding="utf-8")
    print(json.dumps({
        "all_pass": all_pass,
        "checks": {k: v["pass"] for k, v in checks.items()},
        "n_chi_mink_rel": n_chi_mink_rel,
        "n_chi_exp_rel": n_chi_exp_rel,
        "k_min_sweep": [(r["k_min"], round(r["rel_vs_kmin0p05"], 4)) for r in kmin_rows],
        "k_max_sweep": [(r["k_max"], round(r["rel_vs_kmax2"], 4)) for r in kmax_rows],
        "sha256": sha256_file(str(out)),
        "raw_sha256": sha256_file(str(raw_path)),
        "wall_s": result["wall_seconds_total"],
    }, indent=1, default=float))
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
