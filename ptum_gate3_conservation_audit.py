#!/usr/bin/env python3
"""Multi-sector current cancellation & conservation convergence audit (Gate 3).

Per Gate 3 requirements:
1. All sector transfer currents ``Q_i^nu`` come from the same action split
   (``ptum_sector_currents.action_derived_sector_currents``) and cancel identically
   ``sum_i Q_i^nu = 0`` for arbitrary inhomogeneous 4-gradients.
2. On the integrated coupled FRW two-field + radiation system, total energy
   conservation ``C_FRW = d(rho_tot)/dt + 3 H (rho_tot + p_tot)`` converges
   independently under **solver-tolerance refinement** and **output-grid (dt)
   refinement** with measurable observed convergence order.
3. Negative controls: omitting a transfer current breaks ``sum Q_i^nu = 0``,
   and double-counting ``U_int`` breaks ``C_FRW = 0``.

Scope (Gate 3 remains PARTIAL): SM gauge/Higgs/fermion dynamical evolution is
not solved in the coupled FRW integrator.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp

from ptum_sector_currents import action_derived_sector_currents
from ptum_task1_simulation import (
    M_PL,
    PTUMParameters,
    dveff_dphi,
    meff_sq_psi,
    veff_phi,
)


def audit_five_sector_current_cancellation(*, seed: int = 20261216, n_samples: int = 20) -> dict[str, object]:
    """Verify ``sum_i Q_i^nu = 0`` across all 5 PTUM sectors on random 4-gradients."""
    rng = np.random.default_rng(int(seed))
    max_rel_sum = 0.0
    max_rel_negative_control = 0.0
    for _ in range(int(n_samples)):
        currents = action_derived_sector_currents(
            Phi=float(rng.normal(2.0e18, 5.0e17)),
            psi=float(rng.normal(1.0e13, 3.0e12)),
            grad_Phi=rng.normal(0.0, 1.0e30, size=4),
            grad_psi=rng.normal(0.0, 1.0e26, size=4),
            grad_HdaggerH=rng.normal(0.0, 1.0e24, size=4),
            chi=float(rng.normal(1.0e12, 2.0e11)),
            Phi_res=float(rng.normal(5.0e12, 1.0e12)),
            grad_Phi_res=rng.normal(0.0, 1.0e25, size=4),
            O_SM=float(rng.normal(1.0e22, 3.0e21)),
            alpha=1.0e-5,
            m_psi=1.0e13,
            E_th=1.0e16,
            g_psiH=1.0e-4,
            g_DM=1.0e-3,
            Lambda=1.0e16,
        )
        scale = max(float(np.max(np.abs(v))) for v in currents.values())
        total = sum(currents.values())
        max_rel_sum = max(max_rel_sum, float(np.max(np.abs(total)) / max(scale, 1.0e-300)))
        # Negative control: drop the DE current.
        broken = sum(v for k, v in currents.items() if k != "DE")
        max_rel_negative_control = max(
            max_rel_negative_control,
            float(np.max(np.abs(broken)) / max(scale, 1.0e-300)),
        )
    return {
        "schema": "ptum.five_sector_current_audit",
        "schema_version": 1,
        "n_samples": int(n_samples),
        "max_relative_sum_violation": max_rel_sum,
        "negative_control_drop_de_relative_violation": max_rel_negative_control,
        "all_sectors_cancel_to_machine_precision": bool(max_rel_sum < 1.0e-13),
        "negative_control_detected": bool(max_rel_negative_control > 1.0e-8),
    }


def audit_coupled_conservation_convergence(
    params: PTUMParameters | None = None,
    *,
    gamma_over_mu: float = 0.05,
    t_end_mu: float = 4.0,
    tolerances: tuple[float, ...] = (1.0e-5, 1.0e-7, 1.0e-9, 1.0e-11),
    grid_counts: tuple[int, ...] = (401, 801, 1601, 3201),
) -> dict[str, object]:
    """Check ``C_FRW`` convergence vs solver tolerance and output timestep ``dt``."""
    cfg = PTUMParameters(V0=1.0e56) if params is None else params
    mu = float(cfg.mu)
    psi_s = float(cfg.psi_0)
    rho_s = (mu**2) * (psi_s**2)
    alpha_c = float(cfg.alpha) * float(cfg.m_psi) ** 2 / float(cfg.E_th) ** 2
    gamma = float(gamma_over_mu)

    # State: [x=Phi/M_Pl, xd=Phi_dot/(M_Pl mu), s=psi/psi_0, sd=psi_dot/(mu psi_0), yr=rho_r/rho_s]
    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        x, xd, s, sd, yr = y
        yr_pos = max(float(yr), 0.0)
        phi = x * M_PL
        phi_dot = xd * M_PL * mu
        eta = float(meff_sq_psi(phi, cfg)) / (mu**2)
        rho_phi = 0.5 * phi_dot**2 + float(veff_phi(phi, cfg))
        rho_psi_exc = rho_s * (0.5 * sd**2 + 0.5 * eta * s**2 + 0.25 * s**4)
        rho_tot = max(rho_phi + rho_psi_exc + yr_pos * rho_s, 1.0e-300)
        h = math.sqrt(rho_tot / (3.0 * M_PL**2)) / mu
        # Phenomenological friction transfer Gamma*sd^2 from psi kinetic energy into radiation
        # (preserves exact total continuity: d rho_psi + 3H(rho_psi+p_psi) = -Gamma sd^2 rho_s).
        transfer_r = gamma * (sd**2)
        xdd = -3.0 * h * xd - float(dveff_dphi(phi, cfg)) / (M_PL * mu**2) - alpha_c * phi * (psi_s * s) ** 2 / (M_PL * mu**2)
        sdd = -(3.0 * h + gamma) * sd - eta * s - s**3
        dyr = -4.0 * h * yr_pos + transfer_r
        return np.asarray([xd, xdd, sd, sdd, dyr], dtype=float)

    y0 = np.asarray([0.99 * cfg.Phi_c / M_PL, -1.0e-4, 2.0, 0.0, 0.01], dtype=float)

    def evaluate_run(rtol: float, n_pts: int) -> tuple[np.ndarray, float, float]:
        t_ev = np.linspace(0.0, float(t_end_mu), int(n_pts))
        sol = solve_ivp(
            rhs, (0.0, float(t_end_mu)), y0, t_eval=t_ev,
            method="DOP853", rtol=float(rtol), atol=float(rtol) * 1.0e-2,
        )
        if not sol.success:
            raise RuntimeError(f"conservation audit run failed: {sol.message}")
        x, xd, s, sd, yr = sol.y
        rho_t = np.empty(n_pts)
        p_t = np.empty(n_pts)
        h_t = np.empty(n_pts)
        rho_t_double_u = np.empty(n_pts)
        for i in range(n_pts):
            phi = x[i] * M_PL
            phi_dot = xd[i] * M_PL * mu
            eta = float(meff_sq_psi(phi, cfg)) / (mu**2)
            v_phi = float(veff_phi(phi, cfg))
            u_int = 0.5 * alpha_c * (phi**2) * ((psi_s * s[i]) ** 2)
            rho_phi = 0.5 * phi_dot**2 + v_phi
            p_phi = 0.5 * phi_dot**2 - v_phi
            rho_psi = rho_s * (0.5 * sd[i] ** 2 + 0.5 * eta * s[i] ** 2 + 0.25 * s[i] ** 4)
            p_psi = rho_s * (0.5 * sd[i] ** 2 - 0.5 * eta * s[i] ** 2 - 0.25 * s[i] ** 4)
            rho_r = max(yr[i], 0.0) * rho_s
            p_r = rho_r / 3.0
            rho_t[i] = rho_phi + rho_psi + rho_r
            p_t[i] = p_phi + p_psi + p_r
            rho_t_double_u[i] = rho_t[i] + u_int
            h_t[i] = math.sqrt(rho_t[i] / (3.0 * M_PL**2)) / mu
        scale = float(np.max(np.abs(rho_t)))
        c_frw = np.gradient(rho_t, t_ev, edge_order=2) + 3.0 * h_t * (rho_t + p_t)
        c_bad = np.gradient(rho_t_double_u, t_ev, edge_order=2) + 3.0 * h_t * (rho_t_double_u + p_t)
        return (
            sol.y[:, -1],
            float(np.max(np.abs(c_frw[2:-2])) / scale),
            float(np.max(np.abs(c_bad[2:-2])) / scale),
        )

    # Reference solution at tightest tolerance.
    y_ref, _, _ = evaluate_run(min(tolerances) * 0.1, 1601)
    tol_rows = []
    for rtol in tolerances:
        yf, c_res, c_bad = evaluate_run(rtol, 1601)
        state_err = float(np.linalg.norm((yf - y_ref) / np.maximum(np.abs(y_ref), 1.0e-12)))
        tol_rows.append({"rtol": float(rtol), "state_error_vs_ref": state_err, "c_frw_rel": c_res, "double_count_u_rel": c_bad})

    dt_rows = []
    for n_pts in grid_counts:
        _, c_res, c_bad = evaluate_run(1.0e-11, n_pts)
        dt_rows.append({"n_points": int(n_pts), "dt_over_mu_inv": float(t_end_mu) / (n_pts - 1), "c_frw_rel": c_res, "double_count_u_rel": c_bad})

    dts = np.asarray([r["dt_over_mu_inv"] for r in dt_rows], dtype=float)
    errs = np.asarray([r["c_frw_rel"] for r in dt_rows], dtype=float)
    obs_order = float(np.polyfit(np.log(dts), np.log(np.maximum(errs, 1.0e-30)), 1)[0])
    return {
        "schema": "ptum.gate3_conservation_convergence",
        "schema_version": 1,
        "tolerance_rows": tol_rows,
        "timestep_rows": dt_rows,
        "observed_dt_convergence_order": obs_order,
        "tolerance_error_monotonic": bool(tol_rows[-1]["state_error_vs_ref"] < tol_rows[0]["state_error_vs_ref"]),
        "double_count_negative_control_violates": bool(dt_rows[-1]["double_count_u_rel"] > 100.0 * dt_rows[-1]["c_frw_rel"]),
        "policy": {
            "sm_gauge_higgs_fermion_fields_evolved": False,
            "gate3_met": False,
        },
    }
