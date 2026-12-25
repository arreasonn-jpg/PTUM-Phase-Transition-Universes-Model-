#!/usr/bin/env python3
"""Temperature-dependent g_*(T)/g_{*s}(T) thermal history and BBN scan (Gate 8).

``ptum_reheating_history.py`` integrates a constant-``g_*`` bath. Per
``PTUM_PHYSICS_DECISIONS_2026-12-10.md`` D2, Gate 8 needs:

* temperature-dependent relativistic degrees of freedom ``g_*(T)`` and
  ``g_{*s}(T)`` across the electroweak, heavy-flavour, QCD crossover, and
  ``e^+ e^-`` annihilation epochs,
* comoving entropy ``S_com = a^3 (2 pi^2 / 45) g_{*s}(T) T^3`` verified to stay
  conserved *after* decay completes even as ``g_{*s}(T)`` drops by ``~27x``
  (so ``a^3 T^3`` increases while ``S_com`` stays constant), and
* a BBN-bounded ``log10(Gamma)`` scan mapping ``T_reh`` (computed, never
  assumed) and an EFT three-body Wilson ratio ``|C|/Lambda`` via
  ``ptum_reheating.chiral_dimension_five_three_body_width``.

Scientific scope (Gate 8 remains PARTIAL):
* The ``g_*(T)``/``g_{*s}(T)`` curves are smooth analytic SM-threshold
  parameterizations (matching standard asymptotic limits ``106.75 -> 3.363``
  and ``106.75 -> 3.909``), not a tabulated lattice-QCD EOS file.
* Thermal blocking/enhancement, inverse decays, quasiparticle mass evolution,
  and Wilson-matrix derivation remain open.

Tolerance policy (v2.0, closure report §4/§5)
---------------------------------------------
The second state component is ``u = S_tilde^(4/3)`` with ``S_tilde`` the comoving
entropy in units of ``s_ref``. With ``rho_r(0) = 0`` the initial value is exactly
zero and its first-e-fold physical scale is the analytical source rate

    alpha_u = |du/dN|(N=0) = (Gamma/H_i) z_c0 (4/3)(rho_scale/s_ref)
              (2 pi^2 / (45 s_ref))^(1/3) g_{*s,IR}^(1/3),

which can be many decades below the default ``atol=1e-12``. In that regime the
startup of ``u`` (and therefore the early temperature) is set by the tolerance
floor rather than by the equation. ``atol_policy="scale_aware"`` sets
``atol = [atol * max(z_c0, 1e-12 z_c0), atol * alpha_u]``; the default stays
``"scalar"`` for bit-reproducibility and issues a ``RuntimeWarning`` when the
scalar floor is expected to swamp the source.
"""
from __future__ import annotations

import math
import warnings
from typing import Sequence

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from ptum_reheating import (
    DEFAULT_BBN_TEMPERATURE_GEV,
    REDUCED_PLANCK_MASS_GEV,
    chiral_dimension_five_three_body_width,
)
from ptum_reheating_history import _resolve_atol

# Smooth SM threshold steps: (log10(T_step / GeV), width_dex, delta_g_star, delta_g_star_s)
# Chosen so:
#   T >> 173 GeV: g_* = 106.75, g_{*s} = 106.75
#   T ~ 1 GeV:    g_* ~ 61.75,  g_{*s} ~ 61.75
#   T ~ 10 MeV:   g_* = 10.75,  g_{*s} = 10.75
#   T << 0.1 MeV: g_* = 3.363,  g_{*s} = 3.909
_SM_STEPS: tuple[tuple[float, float, float, float], ...] = (
    (2.10, 0.25, 10.50, 10.50),   # top / EW bosons / Higgs
    (0.60, 0.25, 14.00, 14.00),   # bottom + tau
    (0.05, 0.20, 20.50, 20.50),   # charm + glue/light above QCD
    (-0.77, 0.08, 51.00, 51.00),  # QCD crossover (~170 MeV)
    (-3.45, 0.15, 7.387, 6.841),  # e+e- annihilation (~0.35 MeV, post-neutrino decoupling)
)
_G_STAR_IR = 3.363
_G_STAR_S_IR = 3.909


def sm_effective_dof(temperature_gev: float) -> tuple[float, float]:
    """Return smooth SM-like ``(g_*(T), g_{*s}(T))`` for ``T > 0`` in GeV."""
    t = float(temperature_gev)
    if not math.isfinite(t) or t <= 0.0:
        raise ValueError("temperature_gev must be finite and positive")
    log_t = math.log10(t)
    g_e = _G_STAR_IR
    g_s = _G_STAR_S_IR
    for log_tc, width, dg_e, dg_s in _SM_STEPS:
        step = 0.5 * (1.0 + math.tanh((log_t - log_tc) / width))
        g_e += dg_e * step
        g_s += dg_s * step
    return float(g_e), float(g_s)


def radiation_density_sm(temperature_gev: float) -> float:
    """Return ``rho_r(T) = (pi^2 / 30) g_*(T) T^4`` in GeV^4."""
    g_e, _ = sm_effective_dof(temperature_gev)
    return float((math.pi**2 / 30.0) * g_e * float(temperature_gev) ** 4)


def entropy_density_sm(temperature_gev: float) -> float:
    """Return ``s(T) = (2 pi^2 / 45) g_{*s}(T) T^3`` in GeV^3."""
    _, g_s = sm_effective_dof(temperature_gev)
    return float((2.0 * math.pi**2 / 45.0) * g_s * float(temperature_gev) ** 3)


def temperature_from_radiation_density(rho_r_gev4: float) -> float:
    """Invert ``rho_r = (pi^2/30) g_*(T) T^4`` using monotone bracketed root-finding."""
    rho = float(rho_r_gev4)
    if not math.isfinite(rho) or rho < 0.0:
        raise ValueError("rho_r_gev4 must be finite and non-negative")
    if rho == 0.0:
        return 0.0
    t_low = (30.0 * rho / (math.pi**2 * 110.0)) ** 0.25 * 0.5
    t_high = (30.0 * rho / (math.pi**2 * 3.0)) ** 0.25 * 2.0
    return float(
        brentq(
            lambda t: radiation_density_sm(t) - rho,
            t_low,
            t_high,
            rtol=1.0e-12,
            xtol=1.0e-30,
        )
    )


def temperature_from_entropy_density(s_gev3: float) -> float:
    """Invert ``s = (2 pi^2/45) g_{*s}(T) T^3`` using monotone bracketed root-finding."""
    s_val = float(s_gev3)
    if not math.isfinite(s_val) or s_val < 0.0:
        raise ValueError("s_gev3 must be finite and non-negative")
    if s_val == 0.0:
        return 0.0
    t_low = (45.0 * s_val / (2.0 * math.pi**2 * 110.0)) ** (1.0 / 3.0) * 0.5
    t_high = (45.0 * s_val / (2.0 * math.pi**2 * 3.0)) ** (1.0 / 3.0) * 2.0
    return float(
        brentq(
            lambda t: entropy_density_sm(t) - s_val,
            t_low,
            t_high,
            rtol=1.0e-12,
            xtol=1.0e-30,
        )
    )


def integrate_thermal_reheating_history(
    initial_condensate_density_gev4: float,
    decay_width_gev: float,
    *,
    initial_radiation_density_gev4: float = 0.0,
    condensate_equation_of_state: float = 0.0,
    max_efolds: float = 40.0,
    n_output_points: int = 1025,
    minimum_bbn_temperature_gev: float = DEFAULT_BBN_TEMPERATURE_GEV,
    reduced_planck_mass_gev: float = REDUCED_PLANCK_MASS_GEV,
    rtol: float = 1.0e-9,
    atol: float | Sequence[float] = 1.0e-12,
    atol_policy: str = "scalar",
    return_history: bool = False,
) -> dict[str, object]:
    """Integrate condensate/radiation FRW reheating with exact entropy evolution.

    Evolves comoving condensate density ``Z_c = a^4 rho_c / rho_scale`` together
    with dimensionless comoving entropy ``S_tilde = a^3 s(T) / s_ref``, so the
    first law ``d(a^3 s) = a^3 (Gamma rho_c / T) dt`` holds identically across
    the EW, heavy-flavour, QCD, and ``e^+e^-`` drops in ``g_*(T), g_{*s}(T)``
    (where ``d rho_r/dN = -4 rho_r`` would otherwise violate entropy conservation
    by ~50%).
    """
    rho_c0 = float(initial_condensate_density_gev4)
    gamma = float(decay_width_gev)
    rho_r0 = float(initial_radiation_density_gev4)
    w_c = float(condensate_equation_of_state)
    mpl = float(reduced_planck_mass_gev)
    if rho_c0 <= 0.0 or gamma < 0.0 or rho_r0 < 0.0 or mpl <= 0.0:
        raise ValueError("invalid physical inputs for thermal reheating history")
    if not (-1.0 / 3.0 <= w_c <= 1.0):
        raise ValueError("condensate_equation_of_state must lie in [-1/3, 1]")

    rho_scale = rho_c0 + rho_r0
    t_ref = temperature_from_radiation_density(rho_scale)
    s_ref = entropy_density_sm(t_ref)
    zc0 = rho_c0 / rho_scale
    s0 = (
        entropy_density_sm(temperature_from_radiation_density(rho_r0)) / s_ref
        if rho_r0 > 0.0
        else 0.0
    )

    def rad_state(n_val: float, u_var: float) -> tuple[float, float, float]:
        """Return ``(T, rho_r / rho_scale, S_tilde)`` from ``u = S_tilde^(4/3)``."""
        u_pos = max(u_var, 0.0)
        if u_pos <= 0.0:
            return 0.0, 0.0, 0.0
        s_tilde = u_pos**0.75
        s_phys = s_tilde * s_ref * math.exp(-3.0 * n_val)
        t_val = temperature_from_entropy_density(s_phys)
        return t_val, radiation_density_sm(t_val) / rho_scale, s_tilde

    # Exact cancellation of the 1/T singularity at u=0:
    # u = S_tilde^(4/3) => du/dN = (4/3) (Gamma/H) Z_c (rho_scale / s_ref) * (S_tilde^(1/3) e^{-N} / T)
    # and S_tilde^(1/3) e^{-N} / T = ((2 pi^2 / 45) g_{*s}(T) / s_ref)^(1/3).
    pref_u = (4.0 / 3.0) * (rho_scale / s_ref)
    g_s_uv_factor = (2.0 * math.pi**2 / (45.0 * s_ref)) ** (1.0 / 3.0)

    # Physical per-component scales for atol_policy="scale_aware".
    h_initial = math.sqrt(max(rho_scale / (3.0 * mpl**2), 1.0e-300))
    alpha_u = ((gamma / h_initial) * zc0 * pref_u * g_s_uv_factor
               * _G_STAR_S_IR ** (1.0 / 3.0)) if gamma > 0.0 else 0.0
    tol_scales = (max(1.0e-12 * abs(zc0), 1.0e-300), max(abs(alpha_u), 1.0e-300))
    abs_tol_vec = _resolve_atol(atol, atol_policy, tol_scales, expected_length=2)
    scalar_atol = (isinstance(atol, (int, float)) and not isinstance(atol, bool)
                   and atol_policy == "scalar")
    if scalar_atol and alpha_u > 0.0 and float(abs_tol_vec[1]) > 1.0e3 * alpha_u:
        warnings.warn(
            "scalar atol floor is above the physical early-time source scale of u "
            f"(atol={float(abs_tol_vec[1]):.3e} vs alpha_u={alpha_u:.3e}); the startup "
            "of the entropy variable (and the early temperature) will be tolerance-"
            "limited. Use atol_policy='scale_aware'.",
            RuntimeWarning,
            stacklevel=2,
        )

    def rhs(n_val: float, state: np.ndarray) -> np.ndarray:
        zc = max(float(state[0]), 0.0)
        u_var = max(float(state[1]), 0.0)
        t_val, yr, _s_tilde = rad_state(float(n_val), u_var)
        yc = zc * math.exp(-4.0 * float(n_val))
        rho_tot = max(yc + yr, 1.0e-300) * rho_scale
        h = math.sqrt(max(rho_tot / (3.0 * mpl**2), 1.0e-300))
        transfer_z = (gamma / h) * zc if (gamma > 0.0 and h > 0.0 and zc > 0.0) else 0.0
        dzc = (1.0 - 3.0 * w_c) * zc - transfer_z
        # Use the continuous T -> 0+ limit (_G_STAR_S_IR) when u == 0 so Radau's
        # finite-difference Jacobian never sees a jump discontinuity at u = 0.
        _, gs_now = sm_effective_dof(t_val) if t_val > 0.0 else (0.0, _G_STAR_S_IR)
        du = transfer_z * pref_u * g_s_uv_factor * (gs_now ** (1.0 / 3.0))
        return np.asarray([dzc, du], dtype=float)

    n_eval = np.linspace(0.0, float(max_efolds), int(n_output_points))
    u0 = s0 ** (4.0 / 3.0)
    # Use BDF (matching ptum_reheating_history.py) for stiff late-time decay tails;
    # Radau's finite-difference collocation Jacobian clips u = 0 at startup here.
    sol = solve_ivp(
        rhs,
        (0.0, float(max_efolds)),
        np.asarray([zc0, u0], dtype=float),
        t_eval=n_eval,
        method="BDF",
        rtol=float(rtol),
        atol=float(abs_tol_vec[0]) if scalar_atol else abs_tol_vec,
    )
    if not sol.success or sol.y.shape[1] != n_eval.size:
        raise RuntimeError(f"thermal reheating integration failed: {sol.message}")

    zc_h = np.maximum(sol.y[0], 0.0)
    u_h = np.maximum(sol.y[1], 0.0)
    s_tilde_h = u_h**0.75
    rho_c_h = zc_h * np.exp(-4.0 * n_eval) * rho_scale
    t_h = np.empty(n_eval.size)
    rho_r_h = np.empty(n_eval.size)
    for i in range(n_eval.size):
        tv, yr, _st = rad_state(float(n_eval[i]), float(u_h[i]))
        t_h[i] = tv
        rho_r_h[i] = yr * rho_scale
    rho_tot_h = rho_c_h + rho_r_h
    h_h = np.sqrt(np.maximum(rho_tot_h / (3.0 * mpl**2), 1.0e-300))
    gs_h = np.asarray([sm_effective_dof(float(t))[1] if t > 0.0 else _G_STAR_S_IR for t in t_h])
    s_com_h = s_tilde_h * s_ref
    a3t3_h = np.exp(3.0 * n_eval) * (t_h**3)

    # Exact first-law residual for S_tilde = S_com / s_ref, normalized by max(S_com)
    # on post-startup points where the ODE output grid resolves the slope.
    s_scale = max(float(np.max(s_com_h)), 1.0e-300)
    # Exclude points where Gamma/H > 20 makes finite-difference dN miss the stiff front.
    resolved = np.asarray(
        [(gamma / max(float(h_h[i]), 1.0e-300)) <= 20.0 for i in range(n_eval.size)]
    )
    rhs_s = np.asarray(
        [
            (gamma / max(float(h_h[i]), 1.0e-300))
            * math.exp(3.0 * float(n_eval[i]))
            * float(rho_c_h[i])
            / float(t_h[i])
            if (gamma > 0.0 and rho_c_h[i] > 0.0 and t_h[i] > 0.0)
            else 0.0
            for i in range(n_eval.size)
        ]
    )
    cont = np.gradient(s_com_h, n_eval, edge_order=2) - rhs_s
    mask = np.zeros(n_eval.size, dtype=bool)
    mask[2:-2] = True
    # Exclude the singular N^(3/4) startup bend where central FD misses curvature.
    mask &= resolved & (s_com_h >= 0.25 * s_scale)
    cont_rel = (
        float(np.max(np.abs(cont[mask])) / s_scale)
        if np.any(mask)
        else float("nan")
    )

    # Locate H = Gamma and radiation-domination (rho_r >= rho_c) events.
    idx_eq = np.flatnonzero(h_h <= gamma) if gamma > 0.0 else np.empty(0, dtype=int)
    t_at_gamma = float(t_h[idx_eq[0]]) if idx_eq.size else None
    n_at_gamma = float(n_eval[idx_eq[0]]) if idx_eq.size else None

    idx_rd = np.flatnonzero(rho_r_h >= rho_c_h)
    t_at_rd = float(t_h[idx_rd[0]]) if idx_rd.size else None
    n_at_rd = float(n_eval[idx_rd[0]]) if idx_rd.size else None

    # Measure post-decay comoving entropy conservation across g_{*s}(T) drops.
    post_idx = np.flatnonzero(rho_c_h <= 1.0e-6 * np.maximum(rho_r_h, 1.0e-300))
    if post_idx.size >= 5:
        s_post = s_com_h[post_idx]
        s_post_drift = float(np.max(np.abs(s_post - s_post[0])) / max(s_post[0], 1.0e-300))
        a3t3_post = a3t3_h[post_idx]
        a3t3_ratio = float(a3t3_post[-1] / max(a3t3_post[0], 1.0e-300))
        gs_post_drop = float(gs_h[post_idx[0]] / max(gs_h[post_idx[-1]], 1.0e-300))
    else:
        s_post_drift = float("nan")
        a3t3_ratio = float("nan")
        gs_post_drop = float("nan")

    history_block = None
    if return_history:
        history_block = {
            "N": n_eval.tolist(),
            "T_GeV": t_h.tolist(),
            "rho_condensate_GeV4": rho_c_h.tolist(),
            "rho_radiation_GeV4": rho_r_h.tolist(),
            "H_GeV": h_h.tolist(),
            "comoving_entropy_GeV3": s_com_h.tolist(),
            "g_star_s": gs_h.tolist(),
            "a3T3_GeV3": a3t3_h.tolist(),
        }

    return {
        "schema": "ptum.thermal_reheating_history",
        "history": history_block,
        "schema_version": 1,
        "decay_width_gev": gamma,
        "condensate_equation_of_state": w_c,
        "tolerance": {
            "rtol": float(rtol),
            "atol": float(abs_tol_vec[0]) if scalar_atol else abs_tol_vec.tolist(),
            "atol_policy": atol_policy,
            "atol_state_scales": list(tol_scales),
            "alpha_u_source_rate": float(alpha_u),
        },
        "t_max_gev": float(np.max(t_h)),
        "t_final_gev": float(t_h[-1]),
        "n_at_h_equals_gamma": n_at_gamma,
        "t_at_h_equals_gamma_gev": t_at_gamma,
        "n_at_radiation_domination": n_at_rd,
        "t_at_radiation_domination_gev": t_at_rd,
        "bbn_compatible_at_h_equals_gamma": (
            bool(t_at_gamma >= float(minimum_bbn_temperature_gev))
            if t_at_gamma is not None
            else False
        ),
        "max_energy_continuity_relative_residual": cont_rel,
        "post_decay_comoving_entropy_drift_relative": s_post_drift,
        "post_decay_a3T3_ratio": a3t3_ratio,
        "post_decay_g_star_s_drop_factor": gs_post_drop,
        "policy": {
            "analytic_sm_dof_parameterization": True,
            "tabulated_lattice_qcd_eos_used": False,
            "thermal_blocking_or_inverse_decays_included": False,
            "wilson_coefficients_derived": False,
            "gate8_met": False,
        },
    }


def scan_reheating_widths_bbn(
    *,
    initial_condensate_density_gev4: float,
    log10_gamma_gev_values: tuple[float, ...] = (-24.0, -20.0, -16.0, -12.0, -8.0, -4.0, 0.0, 4.0),
    mediator_mass_gev: float = 1.0e12,
    cutoff_gev: float = 1.0e15,
    channel_multiplicity: int = 1,
    condensate_equation_of_state: float = 1.0 / 3.0,
    minimum_bbn_temperature_gev: float = DEFAULT_BBN_TEMPERATURE_GEV,
) -> dict[str, object]:
    """Scan ``log10(Gamma)`` against BBN and infer implied ``|C|`` for reference EFT."""
    unit_width = chiral_dimension_five_three_body_width(
        mediator_mass_gev, 1.0, cutoff_gev, channel_multiplicity=channel_multiplicity
    )
    rows: list[dict[str, object]] = []
    for log_g in log10_gamma_gev_values:
        gamma = 10.0 ** float(log_g)
        run = integrate_thermal_reheating_history(
            initial_condensate_density_gev4,
            gamma,
            condensate_equation_of_state=condensate_equation_of_state,
            max_efolds=45.0,
            n_output_points=513,
            minimum_bbn_temperature_gev=minimum_bbn_temperature_gev,
        )
        rows.append(
            {
                "log10_gamma_gev": float(log_g),
                "gamma_gev": gamma,
                "implied_abs_C_at_ref_cutoff": math.sqrt(gamma / unit_width),
                "t_at_h_equals_gamma_gev": run["t_at_h_equals_gamma_gev"],
                "t_max_gev": run["t_max_gev"],
                "bbn_compatible": bool(run["bbn_compatible_at_h_equals_gamma"]),
            }
        )
    return {
        "schema": "ptum.reheating_bbn_scan",
        "schema_version": 1,
        "mediator_mass_gev": float(mediator_mass_gev),
        "cutoff_gev": float(cutoff_gev),
        "rows": rows,
        "policy": {
            "t_reh_computed_not_chosen": True,
            "wilson_coefficients_derived": False,
            "gate8_met": False,
        },
    }
