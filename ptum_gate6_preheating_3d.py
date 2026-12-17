#!/usr/bin/env python3
"""Gate 6 PTUM-matched Hartree relic contour & 3D nonlinear preheating comparison.

Bridges two specific gaps identified in ``PTUM_10_OF_10_ACCEPTANCE.md`` Gate 6:

1. ``run_ptum_matched_hartree_and_relic``: matches ``H_c / omega_psi`` directly
   to ``PTUMParameters(V0=...)`` (rather than arbitrary toy parameters), runs
   self-consistent expanding-FRW Hartree resonance via
   ``ptum_resonance_relic.run_backreacting_resonance``, and computes the
   conditional entropy-diluted ``(T_reh, m_chi)`` contour giving
   ``Omega_chi h^2 = 0.120`` (plus overclosure check for ``m_chi = 0.1 omega``).
2. ``run_3d_nonlinear_preheating_compare``: evolves the full inhomogeneous 3D
   two-field ``(phi, chi)`` system with interaction ``g_dm phi^2 chi^2`` on a
   periodic cubic lattice (Minkowski, symplectic velocity Verlet) alongside
   the exact same-parameter Hartree solver, quantifying nonlinear ``phi_k != 0``
   fragmentation and Hartree overestimation at large ``|q|``.

Scope boundary: Gate 6 remains NOT MET. Expanding 3D PTUM-coupled
``(Phi, psi, chi)`` rescattering, Boltzmann thermalization/freeze-out, and
microscopically derived ``(g_dm, m_chi)`` remain open (and downstream of Gate 5).
"""
from __future__ import annotations

import math

import numpy as np

from ptum_resonance_relic import (
    ENTROPY_DENSITY_TODAY_GEV3,
    OMEGA_CDM_H2_REFERENCE,
    RHO_CRIT_OVER_H2_TODAY_GEV4,
    run_backreacting_resonance,
)
from ptum_task1_simulation import M_PL, PTUMParameters


def run_ptum_matched_hartree_and_relic(
    *,
    V0: float = 1.0e60,
    g_dm: float = 8.0,
    m_chi_over_omega: float = 0.1,
    t_end_omega: float = 24.0,
    n_k: int = 64,
    k_max_over_omega: float = 4.0,
    reheating_temperatures_gev: tuple[float, ...] = (1.0e6, 1.0e9, 1.0e12, 1.0e14),
    g_star: float = 106.75,
) -> dict[str, object]:
    """Run expanding-FRW Hartree resonance matched to PTUM ``H_c / omega_psi``."""
    params = PTUMParameters(V0=float(V0))
    omega_psi = math.sqrt(2.0) * params.m_psi
    h_c = params.H_threshold_exact_end
    h_over_omega = h_c / omega_psi
    # rho_tot(0) = 0.5 * phi0^2 * w^2 = 3 H_c^2 M_pl^2 with phi0 = 1.0.
    rpl_over_omega = 1.0 / (math.sqrt(6.0) * h_over_omega)
    k_grid = np.linspace(0.05, float(k_max_over_omega), int(n_k))
    res = run_backreacting_resonance(
        g_dm=float(g_dm),
        m_chi_over_omega=float(m_chi_over_omega),
        phi_amp_over_omega=1.0,
        t_end_omega=float(t_end_omega),
        k_over_omega=k_grid,
        include_backreaction=True,
        reduced_planck_over_omega=rpl_over_omega,
        coupling_mode_norm=1.0,
        n_output_points=121,
    )
    a_end = float(res["scale_factor"][-1])
    n_com_dim = float(res["n_chi_comoving_final"])
    n_phys_end = n_com_dim * (omega_psi**3) / (a_end**3)
    rho_end = 3.0 * (h_c**2) * (M_PL**2)
    s0_over_rc = ENTROPY_DENSITY_TODAY_GEV3 / RHO_CRIT_OVER_H2_TODAY_GEV4

    relic_rows: list[dict[str, float]] = []
    for t_reh in reheating_temperatures_gev:
        tr = float(t_reh)
        rho_reh = (math.pi**2 / 30.0) * float(g_star) * (tr**4)
        if rho_reh > rho_end:
            continue
        s_reh = (2.0 * math.pi**2 / 45.0) * float(g_star) * (tr**3)
        dil_matter = rho_end / rho_reh
        y_chi = n_phys_end / (s_reh * dil_matter)
        omega_sim = (float(m_chi_over_omega) * omega_psi) * y_chi * s0_over_rc
        m_target = (
            OMEGA_CDM_H2_REFERENCE / (y_chi * s0_over_rc)
            if y_chi > 0.0
            else float("inf")
        )
        relic_rows.append(
            {
                "T_reh_GeV": tr,
                "Y_chi_matter_dilution": float(y_chi),
                "omega_h2_at_simulated_m_chi": float(omega_sim),
                "m_chi_for_omega_0p12_GeV": float(m_target),
            }
        )

    return {
        "schema": "ptum.gate6_ptum_matched_hartree",
        "schema_version": 1,
        "V0_GeV4": float(V0),
        "g_dm": float(g_dm),
        "omega_psi_GeV": float(omega_psi),
        "H_c_over_omega_psi": float(h_over_omega),
        "a_end": a_end,
        "n_chi_comoving_final": n_com_dim,
        "chi_energy_fraction_final": float(res["chi_energy_fraction_final"]),
        "max_wronskian_error": float(res["max_wronskian_error"]),
        "relic_contours": relic_rows,
        "policy": {
            "hartree_mean_field_only": True,
            "couplings_derived_from_uv": False,
            "gate5_closed": False,
            "gate6_met": False,
        },
    }


def run_3d_nonlinear_preheating_compare(
    *,
    g_dm: float,
    phi0: float = 5.0,
    m_chi: float = 0.1,
    k_cut: float = 2.5,
    n_grid: int = 24,
    box_length: float = 16.0,
    dt: float = 0.04,
    t_end: float = 40.0,
    seed: int = 7,
) -> dict[str, object]:
    """Compare full 3D classical ``(phi, chi)`` lattice vs Hartree mean-field."""
    n = int(n_grid)
    L = float(box_length)
    dx = L / n
    g = float(g_dm)
    mc = float(m_chi)
    p0 = float(phi0)
    rng = np.random.default_rng(int(seed))

    k1d = 2.0 * math.pi * np.fft.fftfreq(n, d=dx)
    kx, ky, kz = np.meshgrid(k1d, k1d, k1d, indexing="ij")
    k_mag = np.sqrt(kx * kx + ky * ky + kz * kz)
    omega_k = np.sqrt(k_mag**2 + mc**2 + 2.0 * g * p0**2)
    mask = (k_mag > 0.0) & (k_mag <= float(k_cut))
    vol = L**3
    c_k = np.where(
        mask,
        (rng.standard_normal((n, n, n)) + 1j * rng.standard_normal((n, n, n)))
        / math.sqrt(2.0),
        0.0,
    )
    chi = np.fft.ifftn(
        c_k * (n**3) * np.where(mask, 1.0 / np.sqrt(vol * omega_k), 0.0)
    ).real
    chi_d = np.fft.ifftn(
        c_k * (n**3) * np.where(mask, -1j * np.sqrt(omega_k / vol), 0.0)
    ).real
    phi = np.full((n, n, n), p0, dtype=float)
    phi_d = np.zeros((n, n, n), dtype=float)

    def lap3(f: np.ndarray) -> np.ndarray:
        return (
            np.roll(f, 1, 0)
            + np.roll(f, -1, 0)
            + np.roll(f, 1, 1)
            + np.roll(f, -1, 1)
            + np.roll(f, 1, 2)
            + np.roll(f, -1, 2)
            - 6.0 * f
        ) / (dx * dx)

    def energies(
        p: np.ndarray, pd: np.ndarray, c: np.ndarray, cd: np.ndarray
    ) -> tuple[float, float, float, float, float]:
        gp = 0.5 * sum(float(np.mean(((np.roll(p, -1, ax) - p) / dx) ** 2)) for ax in range(3))
        gc = 0.5 * sum(float(np.mean(((np.roll(c, -1, ax) - c) / dx) ** 2)) for ax in range(3))
        ep = 0.5 * float(np.mean(pd**2)) + gp + 0.5 * float(np.mean(p**2))
        ec = 0.5 * float(np.mean(cd**2)) + gc + 0.5 * (mc**2) * float(np.mean(c**2))
        eint = g * float(np.mean((p**2) * (c**2)))
        return ep, gp, ec, eint, ep + ec + eint

    ep0, _gp0, ec0, eint0, et0 = energies(phi, phi_d, chi, chi_d)
    steps = int(round(float(t_end) / float(dt)))
    dt_f = float(t_end) / steps
    ap = lap3(phi) - phi - 2.0 * g * phi * (chi**2)
    ac = lap3(chi) - (mc**2 + 2.0 * g * phi**2) * chi
    for _ in range(steps):
        phi_d += 0.5 * dt_f * ap
        chi_d += 0.5 * dt_f * ac
        phi += dt_f * phi_d
        chi += dt_f * chi_d
        ap = lap3(phi) - phi - 2.0 * g * phi * (chi**2)
        ac = lap3(chi) - (mc**2 + 2.0 * g * phi**2) * chi
        phi_d += 0.5 * dt_f * ap
        chi_d += 0.5 * dt_f * ac

    ep, gp, ec, eint, et = energies(phi, phi_d, chi, chi_d)
    e_exc_tot = max(et - ec0 - eint0, 1.0e-300)
    f_chi_3d = (ec + eint - ec0 - eint0) / e_exc_tot
    f_grad_phi = gp / e_exc_tot

    hartree_f_chi: float | None = None
    if g > 0.0:
        rh = run_backreacting_resonance(
            g_dm=g,
            m_chi_over_omega=mc,
            phi_amp_over_omega=p0,
            t_end_omega=float(t_end),
            k_over_omega=np.linspace(0.05, float(k_cut), 64),
            include_backreaction=True,
            reduced_planck_over_omega=None,
            coupling_mode_norm=1.0,
            n_output_points=101,
        )
        hartree_f_chi = float(rh["chi_energy_fraction_final"])

    return {
        "schema": "ptum.gate6_3d_preheating_compare",
        "schema_version": 1,
        "g_dm": g,
        "mathieu_q_initial": float(-0.5 * g * p0**2),
        "n_grid": n,
        "initial_rho_phi": float(ep0),
        "initial_rho_chi_vac": float(ec0),
        "energy_drift_relative": float((et - et0) / max(et0, 1.0e-300)),
        "lattice_3d_f_chi_exc": float(f_chi_3d),
        "lattice_3d_f_grad_phi_fragmented": float(f_grad_phi),
        "hartree_f_chi": hartree_f_chi,
        "policy": {
            "minkowski_classical_lattice_only": True,
            "boltzmann_thermalization_included": False,
            "gate5_closed": False,
            "gate6_met": False,
        },
    }
