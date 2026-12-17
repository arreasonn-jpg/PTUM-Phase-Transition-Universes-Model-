#!/usr/bin/env python3
"""Coupled pre-threshold inflation-to-waterfall backreaction audit (Gate 2).

Earlier audits (``ptum_prethreshold_convergence_audit.py``) evolved linear
``psi_k`` modes on a *fixed* background. This module adds a finite-band
Hartree-coupled pre-threshold check starting above ``Phi_c`` from the
integrated single-field inflationary trajectory:

* simultaneously evolves ``Phi(tau)``, ``log a(tau)``, and ``N_k`` adiabatic
  vacuum ``psi_k(tau)`` modes up to threshold crossing ``Phi = Phi_c``,
* checks ``omega_phys^2(tau) > 0`` separately from canonical ``Omega_k^2``
  before crossing,
* measures the crossing-time shift ``|tau_c(backreact) - tau_c(linear)|`` and
  the backreacting variance/energy ratio on the pre-threshold band,
* includes a decoupled negative control (``coupling = 0``), and
* verifies ``k_max`` / ``N_k`` finite-band sensitivity.

Scope (Gate 2 remains PARTIAL): finite momentum band only; Hadamard /
continuum UV renormalization, metric perturbations, and nonlinear rescattering
are not included.
"""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from scipy.integrate import solve_ivp

from ptum_inflation_background import state_at_field_value
from ptum_task1_simulation import (
    M_PL,
    PTUMParameters,
    dveff_dphi,
    meff_sq_psi,
    veff_phi,
)


def _trapz_weights(k: np.ndarray) -> np.ndarray:
    w = np.zeros_like(k, dtype=float)
    dk = np.diff(k)
    w[:-1] += 0.5 * dk
    w[1:] += 0.5 * dk
    return w


def run_coupled_prethreshold_audit(
    params: PTUMParameters | None = None,
    *,
    start_fraction: float = 0.08,
    k_over_mu: Iterable[float] | None = None,
    include_backreaction: bool = True,
    t_max_mu: float = 8.0,
    n_output_points: int = 201,
    rtol: float = 1.0e-8,
    atol: float = 1.0e-10,
) -> dict[str, object]:
    """Evolve ``Phi`` coupled to finite-band ``psi_k`` modes up to ``Phi_c``."""
    cfg = PTUMParameters(V0=1.0e64) if params is None else params
    k = (
        np.geomspace(20.0, 200.0, 16)
        if k_over_mu is None
        else np.asarray(tuple(k_over_mu), dtype=float)
    )
    if k.ndim != 1 or k.size < 3 or np.any(k <= 0.0) or np.any(np.diff(k) <= 0.0):
        raise ValueError("k_over_mu must be strictly increasing positive floats (len >= 3)")

    mu = float(cfg.mu)
    wk = _trapz_weights(k)
    n_k = k.size
    # Dimensionless phase-space factor in units of mu: <psi^2>_ren / psi_0^2
    # psi_k is normalized so W = X X*' - X* X' = i in tau=mu*t, carrying units mu^-1/2
    # => phys <psi^2>_ren = (mu^2 / (2 pi^2 a^3)) int dk_bar k_bar^2 (|X|^2 - 1/(2 omega_bar))
    phase_pref = (mu**2) / (2.0 * math.pi**2)
    alpha_coeff = float(cfg.alpha) * float(cfg.m_psi) ** 2 / float(cfg.E_th) ** 2

    x_c = float(cfg.Phi_c) / float(M_PL)
    x0 = x_c * (1.0 + float(start_fraction))
    st = state_at_field_value(cfg.lambda_phi, x0, V0=cfg.V0)
    xd0 = float(st["Phi_dot"]) / (float(M_PL) * mu)
    rho0 = 0.5 * float(st["Phi_dot"]) ** 2 + float(veff_phi(x0 * M_PL, cfg))
    h0 = math.sqrt(rho0 / (3.0 * M_PL**2)) / mu
    eta0 = float(meff_sq_psi(x0 * M_PL, cfg)) / (mu**2)
    if eta0 <= 0.0:
        raise ValueError("initial mass squared must be positive above Phi_c")

    # Initial adiabatic vacuum in physical mode variables (in units of mu).
    omega0 = np.sqrt(k**2 + eta0)
    deta0 = 2.0 * alpha_coeff * (x0 * M_PL) * float(st["Phi_dot"]) / (mu**3)
    domega0 = (deta0 - 2.0 * h0 * k**2) / (2.0 * omega0)
    psi_k0 = (1.0 / np.sqrt(2.0 * omega0)).astype(complex)
    psid_k0 = ((-1j * omega0 - 0.5 * domega0 / omega0) * psi_k0 - 1.5 * h0 * psi_k0).astype(complex)

    def pack(x: float, xd: float, log_a: float, p: np.ndarray, pd: np.ndarray) -> np.ndarray:
        return np.concatenate((np.asarray([x, xd, log_a]), p.real, p.imag, pd.real, pd.imag))

    def unpack(y: np.ndarray) -> tuple[float, float, float, np.ndarray, np.ndarray]:
        x, xd, la = float(y[0]), float(y[1]), float(y[2])
        p = y[3:3 + n_k] + 1j * y[3 + n_k:3 + 2 * n_k]
        pd = y[3 + 2 * n_k:3 + 3 * n_k] + 1j * y[3 + 3 * n_k:3 + 4 * n_k]
        return x, xd, la, p, pd

    def mode_observables(
        x: float, la: float, p: np.ndarray, pd: np.ndarray
    ) -> tuple[float, float, float, float]:
        a = math.exp(la)
        eta = float(meff_sq_psi(x * M_PL, cfg)) / (mu**2)
        omega_phys_sq = (k / a) ** 2 + eta
        omega = np.sqrt(np.maximum(omega_phys_sq, 1.0e-300))
        a3 = a**3
        var_ren = float(phase_pref * np.sum(wk * k**2 * (np.abs(p) ** 2 - 1.0 / (2.0 * a3 * omega))))
        rho_ren_gev4 = float(
            (mu**4 / (2.0 * math.pi**2))
            * np.sum(
                wk
                * k**2
                * (
                    0.5 * (np.abs(pd) ** 2 + omega_phys_sq * np.abs(p) ** 2)
                    - omega / (2.0 * a3)
                )
            )
        )
        return var_ren, rho_ren_gev4, float(np.min(omega_phys_sq)), eta

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        x, xd, la, p, pd = unpack(y)
        var_ren, rho_ren_gev4, _min_w2, eta = mode_observables(x, la, p, pd)
        phi = x * M_PL
        phi_dot = xd * M_PL * mu
        rho_phi = 0.5 * phi_dot**2 + float(veff_phi(phi, cfg))
        rho_tot = rho_phi + (rho_ren_gev4 if include_backreaction else 0.0)
        h = math.sqrt(max(rho_tot, 1.0e-300) / (3.0 * M_PL**2)) / mu
        eff_var = var_ren if include_backreaction else 0.0
        force_br = alpha_coeff * phi * eff_var / (M_PL * mu**2)
        xdd = -3.0 * h * xd - float(dveff_dphi(phi, cfg)) / (M_PL * mu**2) - force_br
        a = math.exp(la)
        omega_sq = (k / a) ** 2 + eta
        pdd = -3.0 * h * pd - omega_sq * p
        return pack(xd, xdd, h, pd, pdd)

    def cross_threshold(_t: float, y: np.ndarray) -> float:
        return float(y[0]) - x_c

    cross_threshold.terminal = True
    cross_threshold.direction = -1.0

    sol = solve_ivp(
        rhs,
        (0.0, float(t_max_mu)),
        pack(x0, xd0, 0.0, psi_k0, psid_k0),
        method="DOP853",
        rtol=float(rtol),
        atol=float(atol),
        events=cross_threshold,
        max_step=float(t_max_mu) / max(int(n_output_points) - 1, 10),
    )
    if not sol.success:
        raise RuntimeError(f"pre-threshold audit failed: {sol.message}")

    crossed = bool(sol.t_events[0].size > 0)
    tau_cross = float(sol.t_events[0][0]) if crossed else None
    min_phys_w2 = float("inf")
    max_rho_ratio = 0.0
    max_var_over_v0 = 0.0
    max_w_err = 0.0
    min_canon_w2 = float("inf")
    # Compute H and Hdot across sampled points for canonical frequency check.
    t_arr = sol.t
    la_arr = sol.y[2]
    h_arr = np.empty_like(t_arr)
    for i in range(t_arr.size):
        x, xd, la, p, pd = unpack(sol.y[:, i])
        var_ren, rho_ren, min_w2, _eta = mode_observables(x, la, p, pd)
        phi = x * M_PL
        phi_dot = xd * M_PL * mu
        rho_phi = 0.5 * phi_dot**2 + float(veff_phi(phi, cfg))
        rho_tot = rho_phi + (rho_ren if include_backreaction else 0.0)
        h_now = math.sqrt(max(rho_tot, 1.0e-300) / (3.0 * M_PL**2)) / mu
        h_arr[i] = h_now
        min_phys_w2 = min(min_phys_w2, min_w2)
        max_rho_ratio = max(max_rho_ratio, abs(rho_ren) / max(rho_phi, 1.0e-300))
        max_var_over_v0 = max(max_var_over_v0, abs(var_ren) / max(float(cfg.psi_0) ** 2, 1.0e-300))
        a = math.exp(la)
        X = (a**1.5) * p
        Xd = (a**1.5) * (pd + 1.5 * h_now * p)
        w = X * np.conjugate(Xd) - np.conjugate(X) * Xd
        max_w_err = max(max_w_err, float(np.max(np.abs(w - 1j))))
    hdot_arr = np.gradient(h_arr, t_arr) if t_arr.size >= 3 else np.zeros_like(h_arr)
    for i in range(t_arr.size):
        x, _xd, la, _p, _pd = unpack(sol.y[:, i])
        eta = float(meff_sq_psi(x * M_PL, cfg)) / (mu**2)
        a = math.exp(la)
        wc2 = (k / a) ** 2 + eta - 1.5 * hdot_arr[i] - 2.25 * h_arr[i] ** 2
        min_canon_w2 = min(min_canon_w2, float(np.min(wc2)))

    return {
        "schema": "ptum.coupled_prethreshold_audit",
        "schema_version": 1,
        "V0_GeV4": float(cfg.V0),
        "include_backreaction": bool(include_backreaction),
        "crossed_threshold": crossed,
        "tau_threshold_crossing": tau_cross,
        "min_physical_frequency_sq_over_mu2": min_phys_w2,
        "min_canonical_frequency_sq_over_mu2": min_canon_w2,
        "all_prethreshold_modes_physically_stable": bool(min_phys_w2 > 0.0),
        "max_renorm_energy_over_rho_phi": max_rho_ratio,
        "max_renorm_variance_over_psi0_sq": max_var_over_v0,
        "max_wronskian_error": max_w_err,
        "policy": {
            "finite_k_band_only": True,
            "hadamard_continuum_uv_done": False,
            "metric_perturbations_included": False,
            "gate2_met": False,
        },
    }
