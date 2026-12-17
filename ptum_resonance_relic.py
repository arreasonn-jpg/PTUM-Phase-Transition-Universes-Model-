#!/usr/bin/env python3
"""Backreacting expanding-FRW resonance and relic-budget tools (Gate 6).

``ptum_floquet.py`` provides frozen-background Mathieu monodromy and linear
expanding-mode evolution on a *prescribed* background. This module adds:

1. **Self-consistent Hartree/mean-field backreacting resonance**
   (``run_backreacting_resonance``): simultaneously integrates the homogeneous
   oscillating scalar ``Phi_res(t)``, ``N_k`` complex modes ``chi_k(t)`` with
   instantaneous adiabatic vacuum subtraction, and (optionally) the
   self-consistent scale factor ``a(t)`` driven by
   ``rho_tot = rho_Phi_res + rho_chi_ren``. The same momentum quadrature weights
   are used in the backreaction variance ``<chi^2>_ren``, energy density
   ``rho_chi_ren``, and pressure ``p_chi_ren``, giving exact Hamiltonian energy
   conservation (up to ODE tolerance).
2. **Momentum-grid and UV-cutoff convergence audit**
   (``resonance_grid_convergence``): repeats the backreacting integration across
   refining ``N_k`` and ``k_max`` choices to measure numerical convergence of
   total comoving number density ``a^3 n_chi`` and renormalized energy fraction
   ``rho_chi_ren / rho_tot``.
3. **Parameterized relic-abundance / entropy bookkeeping**
   (``compute_relic_abundance_budget``): converts a supplied comoving number
   density ``a^3 n_chi`` and reference temperature/entropy into a conditional
   ``Omega_chi h^2`` estimate using Planck/PDG reference constants.

Scientific scope (Gate 6 remains NOT MET; Gate 5 not closed):
* No nonlinear mode-mode rescattering (full 3D lattice preheating) is included;
  this is the Hartree/mean-field approximation only.
* No thermalization kinetics, Boltzmann inverse processes, or PTUM-derived
  ``g_dm``/``m_chi``/``T_reh`` are assumed; ``Omega_chi h^2`` is a conditional
  bookkeeping calculation, not a PTUM dark-matter prediction.
"""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from scipy.integrate import solve_ivp

# Standard late-time cosmology bookkeeping constants (Planck/PDG order).
ENTROPY_DENSITY_TODAY_GEV3 = 2.222e-38   # s_0 ~ 2891 cm^-3 in GeV^3
RHO_CRIT_OVER_H2_TODAY_GEV4 = 8.098e-47  # rho_crit / h^2 in GeV^4
OMEGA_CDM_H2_REFERENCE = 0.120           # observational reference only


def _trapz_weights(k: np.ndarray) -> np.ndarray:
    """Return 1D trapezoidal quadrature weights on strictly increasing ``k``."""
    weights = np.zeros_like(k, dtype=float)
    dk = np.diff(k)
    weights[:-1] += 0.5 * dk
    weights[1:] += 0.5 * dk
    return weights


def _initial_adiabatic_chi(
    k: np.ndarray,
    a0: float,
    h0: float,
    m_eff_sq0: float,
    dm_eff_sq_dt0: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Initialize positive-frequency adiabatic vacuum ``chi_k(0), chi_k'(0)``."""
    omega_sq = (k / a0) ** 2 + m_eff_sq0
    if np.any(omega_sq <= 0.0):
        raise ValueError("initial mode frequency squared must be strictly positive")
    omega = np.sqrt(omega_sq)
    omega_dot = (dm_eff_sq_dt0 - 2.0 * h0 * (k / a0) ** 2) / (2.0 * omega)
    x0 = 1.0 / np.sqrt(2.0 * omega)
    x_dot0 = (-1j * omega - 0.5 * omega_dot / omega) * x0
    chi0 = x0 / (a0 ** 1.5)
    chi_dot0 = (x_dot0 - 1.5 * h0 * x0) / (a0 ** 1.5)
    return chi0.astype(complex), chi_dot0.astype(complex), omega


def run_backreacting_resonance(
    *,
    g_dm: float,
    m_chi_over_omega: float,
    phi_amp_over_omega: float,
    t_end_omega: float,
    k_over_omega: Iterable[float],
    include_backreaction: bool = True,
    reduced_planck_over_omega: float | None = None,
    phi_dot0_over_omega2: float = 0.0,
    coupling_mode_norm: float = 1.0,
    n_output_points: int = 201,
    rtol: float = 1.0e-8,
    atol: float = 1.0e-10,
    max_rhs_evaluations: int = 200_000,
) -> dict[str, object]:
    """Integrate ``Phi_res`` coupled to ``chi_k`` modes in dimensionless time.

    Units: ``omega_res = 1`` (so time is ``z = omega_res * t``, masses/momenta
    are in units of ``omega_res``). The interaction matches ``ptum_floquet.py``:
    ``m_eff^2(chi) = m_chi^2 + 2 g_dm Phi_res^2``, giving Mathieu parameter
    ``q = -g_dm Phi_amp^2 / 2``.

    Setting ``coupling_mode_norm`` rescales the momentum-space phase-space
    factor ``lambda_eff / (2 pi^2)`` (default ``1.0`` is exact canonical QFT).
    Setting ``reduced_planck_over_omega = None`` runs in non-expanding
    Minkowski spacetime (``H = 0, a = 1``), isolating pure backreaction.
    """
    k = np.asarray(tuple(k_over_omega), dtype=float)
    if k.ndim != 1 or k.size < 3:
        raise ValueError("k_over_omega must be a 1D sequence of length >= 3")
    if not np.all(np.isfinite(k)) or np.any(k < 0.0) or np.any(np.diff(k) <= 0.0):
        raise ValueError("k_over_omega must be finite, non-negative, and strictly increasing")
    if not math.isfinite(float(g_dm)) or float(g_dm) < 0.0:
        raise ValueError("g_dm must be finite and non-negative")
    if not math.isfinite(float(m_chi_over_omega)) or float(m_chi_over_omega) < 0.0:
        raise ValueError("m_chi_over_omega must be finite and non-negative")
    if not math.isfinite(float(phi_amp_over_omega)) or float(phi_amp_over_omega) < 0.0:
        raise ValueError("phi_amp_over_omega must be finite and non-negative")
    if not math.isfinite(float(t_end_omega)) or float(t_end_omega) <= 0.0:
        raise ValueError("t_end_omega must be finite and positive")
    if not math.isfinite(float(coupling_mode_norm)) or float(coupling_mode_norm) <= 0.0:
        raise ValueError("coupling_mode_norm must be finite and positive")
    if int(n_output_points) < 11:
        raise ValueError("n_output_points must be >= 11")
    if reduced_planck_over_omega is not None:
        mpl = float(reduced_planck_over_omega)
        if not math.isfinite(mpl) or mpl <= 0.0:
            raise ValueError("reduced_planck_over_omega must be finite and positive")
    else:
        mpl = None

    g = float(g_dm)
    m_chi = float(m_chi_over_omega)
    phi0 = float(phi_amp_over_omega)
    phid0 = float(phi_dot0_over_omega2)
    phase_pref = float(coupling_mode_norm) / (2.0 * math.pi**2)
    wk = _trapz_weights(k)
    n_k = k.size

    rho_phi0 = 0.5 * phid0**2 + 0.5 * phi0**2
    if mpl is None:
        h0 = 0.0
    else:
        h0 = math.sqrt(max(rho_phi0, 0.0) / (3.0 * mpl**2))
    m_eff_sq0 = m_chi**2 + 2.0 * g * phi0**2
    dm_eff_sq_dt0 = 4.0 * g * phi0 * phid0
    chi0, chid0, _omega0 = _initial_adiabatic_chi(k, 1.0, h0, m_eff_sq0, dm_eff_sq_dt0)

    def pack(phi: float, phid: float, log_a: float, chi: np.ndarray, chid: np.ndarray) -> np.ndarray:
        return np.concatenate((
            np.asarray([phi, phid, log_a], dtype=float),
            chi.real, chi.imag, chid.real, chid.imag,
        ))

    def unpack(y: np.ndarray) -> tuple[float, float, float, np.ndarray, np.ndarray]:
        phi = float(y[0])
        phid = float(y[1])
        log_a = float(y[2])
        re_c = y[3:3 + n_k]
        im_c = y[3 + n_k:3 + 2 * n_k]
        re_d = y[3 + 2 * n_k:3 + 3 * n_k]
        im_d = y[3 + 3 * n_k:3 + 4 * n_k]
        return phi, phid, log_a, re_c + 1j * im_c, re_d + 1j * im_d

    def diagnostics_at(
        phi: float, phid: float, log_a: float, chi: np.ndarray, chid: np.ndarray
    ) -> tuple[float, float, float, float, float, float, np.ndarray, np.ndarray]:
        a = math.exp(log_a)
        a3 = a**3
        k_phys_sq = (k / a) ** 2
        m_eff_sq = m_chi**2 + 2.0 * g * phi**2
        omega_sq = k_phys_sq + m_eff_sq
        omega = np.sqrt(np.maximum(omega_sq, 1.0e-300))

        # Subtract instantaneous positive-frequency adiabatic vacuum term.
        chi_sq_ren_k = (np.abs(chi) ** 2) - 1.0 / (2.0 * a3 * omega)
        chi_var_ren = float(phase_pref * np.sum(wk * k**2 * chi_sq_ren_k))

        rho_k_bare = 0.5 * (np.abs(chid) ** 2 + omega_sq * np.abs(chi) ** 2)
        rho_k_vac = omega / (2.0 * a3)
        rho_chi_ren = float(phase_pref * np.sum(wk * k**2 * (rho_k_bare - rho_k_vac)))

        p_k_bare = (
            0.5 * np.abs(chid) ** 2
            - 0.5 * m_eff_sq * np.abs(chi) ** 2
            - (k_phys_sq / 6.0) * np.abs(chi) ** 2
        )
        p_k_vac = k_phys_sq / (6.0 * a3 * omega)
        p_chi_ren = float(phase_pref * np.sum(wk * k**2 * (p_k_bare - p_k_vac)))

        rho_phi = 0.5 * phid**2 + 0.5 * phi**2
        rho_tot = rho_phi + (rho_chi_ren if include_backreaction else 0.0)
        p_phi = 0.5 * phid**2 - 0.5 * phi**2
        p_tot = p_phi + (p_chi_ren if include_backreaction else 0.0)

        h_now = 0.0 if mpl is None else math.sqrt(max(rho_tot, 1.0e-300) / (3.0 * mpl**2))
        x = (a**1.5) * chi
        x_dot = (a**1.5) * (chid + 1.5 * h_now * chi)
        n_k = (np.abs(x_dot) ** 2 + omega_sq * np.abs(x) ** 2) / (2.0 * omega) - 0.5
        wronskian = x * np.conjugate(x_dot) - np.conjugate(x) * x_dot
        return chi_var_ren, rho_phi, rho_chi_ren, p_tot, h_now, rho_tot, n_k, wronskian

    rhs_evals = 0

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        nonlocal rhs_evals
        rhs_evals += 1
        if max_rhs_evaluations is not None and rhs_evals > int(max_rhs_evaluations):
            raise RuntimeError(
                f"backreacting resonance RHS budget exceeded: {max_rhs_evaluations}"
            )
        phi, phid, log_a, chi, chid = unpack(y)
        chi_var_ren, _rho_phi, _rho_chi, _p_tot, h_now, _rho_tot, _nk, _w = diagnostics_at(
            phi, phid, log_a, chi, chid
        )
        a = math.exp(log_a)
        m_eff_sq = m_chi**2 + 2.0 * g * phi**2
        omega_sq = (k / a) ** 2 + m_eff_sq
        eff_var = chi_var_ren if include_backreaction else 0.0
        phi_dd = -3.0 * h_now * phid - (1.0 + 2.0 * g * eff_var) * phi
        chi_dd = -3.0 * h_now * chid - omega_sq * chi
        return pack(phid, phi_dd, h_now, chid, chi_dd)

    t_eval = np.linspace(0.0, float(t_end_omega), int(n_output_points))
    y0 = pack(phi0, phid0, 0.0, chi0, chid0)
    sol = solve_ivp(
        rhs,
        (0.0, float(t_end_omega)),
        y0,
        t_eval=t_eval,
        method="DOP853",
        rtol=float(rtol),
        atol=float(atol),
    )
    if not sol.success or sol.y.shape[1] != t_eval.size:
        raise RuntimeError(f"backreacting resonance integration failed: {sol.message}")

    n_t = t_eval.size
    phi_h = np.empty(n_t)
    scale_h = np.empty(n_t)
    hubble_h = np.empty(n_t)
    var_h = np.empty(n_t)
    rho_phi_h = np.empty(n_t)
    rho_chi_h = np.empty(n_t)
    rho_tot_h = np.empty(n_t)
    p_tot_h = np.empty(n_t)
    n_chi_comov_h = np.empty(n_t)
    max_w_err = 0.0
    n_k_final = np.zeros(n_k)

    for i in range(n_t):
        phi, phid, log_a, chi, chid = unpack(sol.y[:, i])
        chi_var, r_phi, r_chi, p_tot, h_now, r_tot, n_k_arr, w = diagnostics_at(
            phi, phid, log_a, chi, chid
        )
        phi_h[i] = phi
        scale_h[i] = math.exp(log_a)
        hubble_h[i] = h_now
        var_h[i] = chi_var
        rho_phi_h[i] = r_phi
        rho_chi_h[i] = r_chi
        rho_tot_h[i] = r_tot
        p_tot_h[i] = p_tot
        n_chi_comov_h[i] = float(phase_pref * np.sum(wk * k**2 * n_k_arr))
        w_err = float(np.max(np.abs(w - 1j)))
        if w_err > max_w_err:
            max_w_err = w_err
        if i == n_t - 1:
            n_k_final = n_k_arr

    # Exact continuity check: d(rho_tot)/dt + 3 H (rho_tot + p_tot) = 0.
    rho_cont_res = (
        np.gradient(rho_tot_h, t_eval, edge_order=2)
        + 3.0 * hubble_h * (rho_tot_h + p_tot_h)
    )
    rho_scale = max(float(np.max(np.abs(rho_tot_h))), 1.0e-300)
    # Exclude endpoints where second-order one-sided gradient sees oscillation curvature.
    interior = slice(2, -2) if n_t > 6 else slice(None)
    max_continuity_rel = float(np.max(np.abs(rho_cont_res[interior])) / rho_scale)
    energy_drift_minkowski = (
        float(np.max(np.abs(rho_tot_h - rho_tot_h[0])) / rho_scale)
        if mpl is None
        else None
    )

    chi_energy_fraction_final = float(rho_chi_h[-1] / max(rho_phi_h[-1] + rho_chi_h[-1], 1.0e-300))
    backreaction_ratio_peak = float(np.max(2.0 * g * np.maximum(var_h, 0.0)))
    return {
        "schema": "ptum.backreacting_resonance",
        "schema_version": 1,
        "include_backreaction": bool(include_backreaction),
        "expanding": bool(mpl is not None),
        "g_dm": g,
        "m_chi_over_omega": m_chi,
        "phi_amp_over_omega": phi0,
        "mathieu_q_initial": float(-g * phi0**2 / 2.0),
        "k_over_omega": k.tolist(),
        "t_over_omega": t_eval.tolist(),
        "phi_over_omega": phi_h.tolist(),
        "scale_factor": scale_h.tolist(),
        "hubble_over_omega": hubble_h.tolist(),
        "chi_variance_ren": var_h.tolist(),
        "rho_phi": rho_phi_h.tolist(),
        "rho_chi_ren": rho_chi_h.tolist(),
        "rho_total": rho_tot_h.tolist(),
        "n_chi_comoving": n_chi_comov_h.tolist(),
        "n_k_final": n_k_final.tolist(),
        "n_chi_comoving_final": float(n_chi_comov_h[-1]),
        "chi_energy_fraction_final": chi_energy_fraction_final,
        "backreaction_mass_ratio_peak": backreaction_ratio_peak,
        "max_wronskian_error": max_w_err,
        "max_continuity_residual_relative": max_continuity_rel,
        "minkowski_energy_drift_relative": energy_drift_minkowski,
        "rhs_evaluations": int(rhs_evals),
        "policy": {
            "hartree_mean_field_only": True,
            "rescattering_included": False,
            "thermalization_derived": False,
            "gate5_closed": False,
            "ptum_relic_abundance_claimed": False,
        },
    }


def resonance_grid_convergence(
    *,
    g_dm: float,
    m_chi_over_omega: float,
    phi_amp_over_omega: float,
    t_end_omega: float,
    k_min_over_omega: float = 0.05,
    k_max_over_omega: float = 2.0,
    n_k_values: tuple[int, ...] = (16, 32, 64),
    include_backreaction: bool = True,
    reduced_planck_over_omega: float | None = None,
    coupling_mode_norm: float = 1.0,
) -> dict[str, object]:
    """Measure ``n_chi_comoving`` and ``rho_chi_ren`` convergence vs ``N_k``."""
    sizes = [int(n) for n in n_k_values]
    if len(sizes) < 2 or sizes != sorted(set(sizes)) or min(sizes) < 8:
        raise ValueError("n_k_values must be at least two unique increasing integers >= 8")
    rows: list[dict[str, float | int]] = []
    for n_k in sizes:
        k_grid = np.linspace(float(k_min_over_omega), float(k_max_over_omega), n_k)
        res = run_backreacting_resonance(
            g_dm=g_dm,
            m_chi_over_omega=m_chi_over_omega,
            phi_amp_over_omega=phi_amp_over_omega,
            t_end_omega=t_end_omega,
            k_over_omega=k_grid,
            include_backreaction=include_backreaction,
            reduced_planck_over_omega=reduced_planck_over_omega,
            coupling_mode_norm=coupling_mode_norm,
            n_output_points=101,
        )
        rows.append(
            {
                "n_k": n_k,
                "n_chi_comoving_final": float(res["n_chi_comoving_final"]),
                "rho_chi_ren_final": float(res["rho_chi_ren"][-1]),
                "chi_energy_fraction_final": float(res["chi_energy_fraction_final"]),
                "max_wronskian_error": float(res["max_wronskian_error"]),
            }
        )
    finest = float(rows[-1]["n_chi_comoving_final"])
    prev = float(rows[-2]["n_chi_comoving_final"])
    denom = max(abs(finest), 1.0e-30)
    return {
        "schema": "ptum.resonance_grid_convergence",
        "schema_version": 1,
        "rows": rows,
        "finest_pair_relative_diff_n_chi": float(abs(finest - prev) / denom),
        "policy": {
            "fixed_k_window_only": True,
            "uv_cutoff_continuum_claimed": False,
            "ptum_relic_abundance_claimed": False,
        },
    }


def compute_relic_abundance_budget(
    *,
    n_chi_comoving_at_end: float,
    scale_factor_at_end: float,
    m_chi_gev: float,
    temperature_reh_gev: float,
    g_star_s: float = 106.75,
    dilution_factor_after_end: float = 1.0,
) -> dict[str, object]:
    """Conditional entropy-budget conversion from ``a^3 n_chi`` to ``Omega_chi h^2``.

    ``dilution_factor_after_end = (s_end a_end^3) / (s_reh a_reh^3)`` accounts
    for entropy injection between resonance end and radiation domination (<= 1).
    This function performs exact bookkeeping only; it does not claim any
    PTUM-derived relic abundance.
    """
    n_comov = float(n_chi_comoving_at_end)
    a_end = float(scale_factor_at_end)
    m_chi = float(m_chi_gev)
    t_reh = float(temperature_reh_gev)
    gs = float(g_star_s)
    dil = float(dilution_factor_after_end)
    if any(not math.isfinite(x) for x in (n_comov, a_end, m_chi, t_reh, gs, dil)):
        raise ValueError("all relic-budget inputs must be finite")
    if n_comov < 0.0 or m_chi < 0.0 or a_end <= 0.0 or t_reh <= 0.0 or gs <= 0.0:
        raise ValueError("invalid physical range for relic-budget inputs")
    if not (0.0 < dil <= 1.0):
        raise ValueError("dilution_factor_after_end must satisfy 0 < dilution <= 1")

    n_phys_end = n_comov / (a_end**3)
    s_at_t_reh = (2.0 * math.pi**2 / 45.0) * gs * (t_reh**3)
    yield_y = (n_phys_end / s_at_t_reh) * dil
    omega_h2 = m_chi * yield_y * ENTROPY_DENSITY_TODAY_GEV3 / RHO_CRIT_OVER_H2_TODAY_GEV4
    return {
        "schema": "ptum.relic_abundance_budget",
        "schema_version": 1,
        "n_chi_physical_at_end_gev3": n_phys_end,
        "entropy_density_at_t_reh_gev3": s_at_t_reh,
        "dilution_factor_after_end": dil,
        "yield_Y_chi": yield_y,
        "omega_chi_h2": omega_h2,
        "ratio_to_omega_cdm_h2_ref": omega_h2 / OMEGA_CDM_H2_REFERENCE,
        "policy": {
            "parameterized_bookkeeping_only": True,
            "ptum_relic_abundance_claimed": False,
            "freeze_out_or_thermalization_modeled": False,
        },
    }
