#!/usr/bin/env python3
"""Wall resolution pinning, scaling-window entry, and bias-switched annihilation.

This module advances Priority 2 of the Gate 5 programme on the real expanding
two-field PTUM lattice (``ptum_twofield_lattice.run_twofield_lattice_waterfall``)
while keeping every physical claim strictly bounded:

1. **Controlled Peierls-Nabarro pinning audit** (``pinning_resolution_audit``):
   fixes ``V0 = 1e62`` and ``L = 4.0 mu^-1`` so ``a L H`` stays identically
   inside ``[0.3, 3.0]`` across all runs, and varies only grid resolution
   ``N = 8, 12, 16, 24``. Shows that discrete-lattice pinning (``a dx / xi >> 1``)
   freezes domain walls *even inside the ``a L H`` scaling window* — an
   obstruction distinct from superhorizon freezing.
2. **Box-size scaling comparison** (``box_size_scaling_comparison``):
   runs self-consistently vacuum-seeded lattices at ``V0 = 1e60`` across
   multiple box sizes ``L`` where ``H xi << 0.1`` and ``0.3 <= a L H <= 3.0`` is
   actually entered, measuring genuine coarsening via ``ptum_network_diagnostics``.
3. **Barrier-intact, bias-switched 3D minimal-surface annihilation**
   (``minimal_surface_bias_annihilation``): evolves a symmetric zero-mean-curvature
   curved 3D bicontinuous domain network (``Schwarz-P`` or ``Gyroid``) on the
   expanding PTUM two-field lattice at ``V0 = 1e60, Phi = 0.75 Phi_c`` with
   ``a dx / xi_eff ~ 1.2``. Ramps a linear tilt ``epsilon`` on *after* ``tau_on``
   while verifying ``|epsilon| < epsilon_max(Phi(tau))`` at every output time so
   barrier erasure can never masquerade as biased wall annihilation.

What this does NOT establish (Gate 5 remains NOT MET):
* The minimal-surface runs use a controlled symmetric initial geometry, not a
  spontaneously formed Kibble-Zurek network.
* The controllable bias (``O(1-20) mu^3``, 0.8-16% of the barrier cusp) is
  ``~10^8-10^9`` times larger than the cosmological benchmark requirement
  (``1.57e-8 mu^3`` / ``2.8e-8 mu^3`` at ``C_wall = 1.0``).
* Therefore pre-BBN annihilation of the cosmological network at
  ``epsilon ~ 1e-8 mu^3`` remains unsimulated and ``CONDITIONAL``.
"""
from __future__ import annotations

import math

import numpy as np

from ptum_inflation_background import state_at_field_value
from ptum_lattice_ensemble import seed_lattice_configuration
from ptum_network_diagnostics import (
    _periodic_component_stats,
    coarsening_or_dilution,
)
from ptum_network_scale_audit import run_scaled_network, scale_audit
from ptum_task1_simulation import M_PL, PTUMParameters, meff_sq_psi
from ptum_twofield_lattice import run_twofield_lattice_waterfall


def _cusp_epsilon_max_over_mu3(params: PTUMParameters, phi_gev: float) -> float:
    """Return ``epsilon_max(Phi) / mu^3``; 0 if ``Phi`` is not in broken phase."""
    m2 = float(meff_sq_psi(float(phi_gev), params))
    if m2 >= 0.0:
        return 0.0
    m_over_mu = math.sqrt(-m2) / float(params.mu)
    return float(
        2.0 * m_over_mu**3 / (3.0 * math.sqrt(3.0) * math.sqrt(float(params.lambda_psi)))
    )


def _wall_thickness_over_mu_inv(params: PTUMParameters, phi_gev: float) -> float:
    """Instantaneous wall width ``xi_eff = 1 / sqrt(|m_eff^2(Phi)|)`` in ``mu^-1``."""
    m2 = float(meff_sq_psi(float(phi_gev), params))
    if m2 >= 0.0:
        return float("inf")
    return float(float(params.mu) / math.sqrt(-m2))


def pinning_resolution_audit(
    params: PTUMParameters | None = None,
    *,
    box_size_over_mu: float = 4.0,
    grid_sizes: tuple[int, ...] = (8, 12, 16, 24),
    tau_span: tuple[float, float] = (0.0, 16.0),
    n_output_points: int = 33,
    seed: int = 11,
    rtol: float = 1.0e-6,
    atol: float = 1.0e-8,
    max_rhs_evaluations: int = 150_000,
) -> dict[str, object]:
    """Vary only ``N`` at fixed ``L`` and ``a L H`` to isolate discrete grid pinning."""
    cfg_params = PTUMParameters(V0=1.0e62) if params is None else params
    sizes = [int(n) for n in grid_sizes]
    if len(sizes) < 3 or sizes != sorted(set(sizes)) or min(sizes) < 4:
        raise ValueError("grid_sizes must be at least three unique increasing integers >= 4")
    box = float(box_size_over_mu)
    if not math.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")

    rows: list[dict[str, object]] = []
    for n_cells in sizes:
        result = run_scaled_network(
            cfg_params,
            n_cells=n_cells,
            box_size_over_mu=box,
            tau_span=tau_span,
            n_output_points=n_output_points,
            seed=seed,
            rtol=rtol,
            atol=atol,
            max_rhs_evaluations=max_rhs_evaluations,
        )
        diag = coarsening_or_dilution(result)
        sa = scale_audit(cfg_params, result, box_size_over_mu=box)
        a = np.asarray(result["scale_factor"], dtype=float)
        phi_end = float(result["Phi_mean"][-1])
        xi_eff = _wall_thickness_over_mu_inv(cfg_params, phi_end)
        dx_init = (float(a[0]) * box / n_cells) / xi_eff
        dx_final = (float(a[-1]) * box / n_cells) / xi_eff
        topo = diag["topology"]
        rows.append(
            {
                "grid_size": n_cells,
                "box_over_hubble_initial": float(sa["box_over_hubble_radius_initial"]),
                "box_over_hubble_final": float(sa["box_over_hubble_radius_final"]),
                "scaling_window_entries": int(sa["scaling_window_entries"]),
                "dx_phys_over_xi_eff_initial": float(dx_init),
                "dx_phys_over_xi_eff_final": float(dx_final),
                "network_regime": str(diag["network_regime"]),
                "sign_mask_hamming_max": float(diag["sign_mask_hamming_max"]),
                "scaled_area_slope": float(diag["scaled_area_slope"]),
                "domain_count_first": int(topo["domain_count_first"]),
                "domain_count_last": int(topo["domain_count_last"]),
            }
        )

    hammings = [float(r["sign_mask_hamming_max"]) for r in rows]
    abs_slopes = [abs(float(r["scaled_area_slope"])) for r in rows]
    return {
        "schema": "ptum.pinning_resolution_audit",
        "schema_version": 1,
        "V0_GeV4": float(cfg_params.V0),
        "box_size_over_mu": box,
        "rows": rows,
        "all_in_scaling_window": all(int(r["scaling_window_entries"]) > 0 for r in rows),
        "coarsest_is_frozen": bool(rows[0]["network_regime"] == "frozen_superhorizon"),
        "hamming_increases_with_resolution": bool(hammings[-1] > hammings[0]),
        "abs_scaled_slope_increases_with_resolution": bool(abs_slopes[-1] > abs_slopes[0]),
        "policy": {
            "fixed_box_and_expansion": True,
            "peierls_nabarro_pinning_identified": bool(
                all(int(r["scaling_window_entries"]) > 0 for r in rows)
                and rows[0]["network_regime"] == "frozen_superhorizon"
                and hammings[-1] > hammings[0]
            ),
            "continuum_limit_claimed": False,
        },
    }


def box_size_scaling_comparison(
    params: PTUMParameters | None = None,
    *,
    box_sizes: tuple[float, ...] = (8.0, 12.0, 16.0),
    n_cells: int = 16,
    tau_span: tuple[float, float] = (0.0, 20.0),
    n_output_points: int = 41,
    seed: int = 11,
    rtol: float = 1.0e-6,
    atol: float = 1.0e-8,
    max_rhs_evaluations: int = 200_000,
) -> dict[str, object]:
    """Compare vacuum-seeded 3D network evolution across box sizes at lower ``H``."""
    cfg_params = PTUMParameters(V0=1.0e60) if params is None else params
    boxes = [float(b) for b in box_sizes]
    if len(boxes) < 2 or boxes != sorted(set(boxes)) or min(boxes) <= 0.0:
        raise ValueError("box_sizes must be at least two unique increasing positive floats")

    rows: list[dict[str, object]] = []
    for box in boxes:
        result = run_scaled_network(
            cfg_params,
            n_cells=int(n_cells),
            box_size_over_mu=box,
            tau_span=tau_span,
            n_output_points=n_output_points,
            seed=seed,
            rtol=rtol,
            atol=atol,
            max_rhs_evaluations=max_rhs_evaluations,
        )
        diag = coarsening_or_dilution(result)
        sa = scale_audit(cfg_params, result, box_size_over_mu=box)
        area = np.asarray(result["wall_area_density_over_mu"], dtype=float)
        hubble = np.asarray(result["H_over_mu"], dtype=float)
        a = np.asarray(result["scale_factor"], dtype=float)
        phi_end = float(result["Phi_mean"][-1])
        xi_eff = _wall_thickness_over_mu_inv(cfg_params, phi_end)
        topo = diag["topology"]
        spec = diag["structure_factor"]
        rows.append(
            {
                "box_size_over_mu": box,
                "n_cells": int(n_cells),
                "box_over_hubble_initial": float(sa["box_over_hubble_radius_initial"]),
                "box_over_hubble_final": float(sa["box_over_hubble_radius_final"]),
                "hubble_over_thickness_final": float(sa["hubble_over_wall_thickness_final"]),
                "scaling_window_entries": int(sa["scaling_window_entries"]),
                "dx_phys_over_xi_eff_final": float((a[-1] * box / n_cells) / xi_eff),
                "network_regime": str(diag["network_regime"]),
                "coarsening_detected": bool(diag["coarsening_detected"]),
                "scaled_area_slope": float(diag["scaled_area_slope"]),
                "sign_mask_hamming_max": float(diag["sign_mask_hamming_max"]),
                "domain_count_first": int(topo["domain_count_first"]),
                "domain_count_last": int(topo["domain_count_last"]),
                "euler_plus_first": int(topo["euler_characteristic_plus_first"]),
                "euler_plus_last": int(topo["euler_characteristic_plus_last"]),
                "k_peak_first": int(spec["k_peak_mode_index_first"]),
                "k_peak_last": int(spec["k_peak_mode_index_last"]),
                "autocorr_length_ratio": float(spec["autocorr_length_ratio"]),
                "area_over_hubble_final": float(area[-1] / hubble[-1]),
            }
        )

    return {
        "schema": "ptum.box_size_scaling_comparison",
        "schema_version": 1,
        "V0_GeV4": float(cfg_params.V0),
        "rows": rows,
        "any_window_entered": any(int(r["scaling_window_entries"]) > 0 for r in rows),
        "any_coarsening_detected": any(bool(r["coarsening_detected"]) for r in rows),
        "policy": {
            "measured_at_lower_V0_than_benchmark": bool(float(cfg_params.V0) < 1.0e64),
            "c_wall_benchmark_superseded": False,
            "bbn_annihilation_demonstrated": False,
        },
    }


def _minimal_surface_field(
    surface: str,
    n_cells: int,
    vev: float,
    *,
    steepness: float = 2.5,
    repetitions: int = 1,
) -> np.ndarray:
    """Build a zero-mean-curvature symmetric 3D bicontinuous domain network."""
    coords = np.linspace(0.0, 2.0 * math.pi * int(repetitions), int(n_cells), endpoint=False)
    x, y, z = np.meshgrid(coords, coords, coords, indexing="ij")
    if surface == "schwarz_p":
        level = np.cos(x) + np.cos(y) + np.cos(z)
    elif surface == "gyroid":
        level = (
            np.sin(x) * np.cos(y)
            + np.sin(y) * np.cos(z)
            + np.sin(z) * np.cos(x)
        )
    else:
        raise ValueError(f"unknown surface {surface!r}; expected 'schwarz_p' or 'gyroid'")
    field = float(vev) * np.tanh(float(steepness) * level)
    return field - float(np.mean(field))


def minimal_surface_bias_annihilation(
    params: PTUMParameters | None = None,
    *,
    epsilon_over_mu3: float,
    surface: str = "schwarz_p",
    repetitions: int = 1,
    box_size_over_mu: float = 4.0,
    n_cells: int = 16,
    phi_over_phi_c: float = 0.75,
    tau_span: tuple[float, float] = (0.0, 12.0),
    tau_on: float = 1.5,
    ramp_width: float = 0.3,
    n_output_points: int = 49,
    rtol: float = 1.0e-6,
    atol: float = 1.0e-8,
    max_rhs_evaluations: int = 250_000,
) -> dict[str, object]:
    """Switch a barrier-intact bias onto a curved 3D bicontinuous network.

    The bias is ramped smoothly on via ``0.5 * (1 + tanh((tau - tau_on) / ramp_width))``
    after the initial symmetric evolution. ``epsilon_over_mu3`` is checked
    against the instantaneous cusp limit ``epsilon_max(Phi(tau))`` over all
    ``tau >= tau_on`` so barrier erasure cannot masquerade as domain-wall
    annihilation.
    """
    cfg_params = PTUMParameters(V0=1.0e60) if params is None else params
    eps = float(epsilon_over_mu3)
    if not math.isfinite(eps):
        raise ValueError("epsilon_over_mu3 must be finite")
    tau_start, tau_end = (float(v) for v in tau_span)
    if not (tau_start < float(tau_on) < tau_end):
        raise ValueError("tau_on must lie strictly inside tau_span")
    if not math.isfinite(float(ramp_width)) or float(ramp_width) <= 0.0:
        raise ValueError("ramp_width must be finite and positive")

    phi_val = float(phi_over_phi_c) * float(cfg_params.Phi_c)
    m2_0 = float(meff_sq_psi(phi_val, cfg_params))
    if m2_0 >= 0.0:
        raise ValueError("phi_over_phi_c must lie in the broken phase")
    v_eff = math.sqrt(-m2_0 / float(cfg_params.lambda_psi))
    shape = (int(n_cells), int(n_cells), int(n_cells))
    psi0 = _minimal_surface_field(surface, int(n_cells), v_eff, repetitions=int(repetitions))
    phi0 = np.full(shape, phi_val, dtype=float)
    zero = np.zeros(shape, dtype=float)

    if eps == 0.0:
        bias_fn: float | object = 0.0
    else:
        bias_fn = lambda tau: eps * 0.5 * (1.0 + math.tanh((tau - float(tau_on)) / float(ramp_width)))

    result = run_twofield_lattice_waterfall(
        cfg_params,
        Phi_initial=phi0,
        Phi_dot_initial=zero,
        psi_initial=psi0,
        psi_dot_initial=zero,
        box_size_over_mu=float(box_size_over_mu),
        tau_span=(tau_start, tau_end),
        n_output_points=int(n_output_points),
        rtol=rtol,
        atol=atol,
        max_rhs_evaluations=int(max_rhs_evaluations),
        bias_over_mu3=bias_fn,
    )
    if not result["success"]:
        raise RuntimeError("minimal-surface bias annihilation run failed")

    tau = np.asarray(result["tau"], dtype=float)
    area = np.asarray(result["wall_area_density_over_mu"], dtype=float)
    psi = np.asarray(result["psi"], dtype=float)
    phi_mean = np.asarray(result["Phi_mean"], dtype=float)
    scale = np.asarray(result["scale_factor"], dtype=float)

    on_idx = int(np.flatnonzero(tau >= float(tau_on))[0])
    emax_after = [
        _cusp_epsilon_max_over_mu3(cfg_params, float(phi_mean[k]))
        for k in range(on_idx, tau.size)
    ]
    emax_min = float(min(emax_after))
    eps_over_emax = float(abs(eps) / emax_min) if emax_min > 0.0 else float("inf")
    barrier_intact = bool(eps_over_emax < 1.0)

    xi_on = _wall_thickness_over_mu_inv(cfg_params, float(phi_mean[on_idx]))
    xi_end = _wall_thickness_over_mu_inv(cfg_params, float(phi_mean[-1]))
    dx_xi_on = float((scale[on_idx] * float(box_size_over_mu) / int(n_cells)) / xi_on)
    dx_xi_end = float((scale[-1] * float(box_size_over_mu) / int(n_cells)) / xi_end)

    pos_frac_history = np.asarray(
        [float(np.mean(psi[k] > 0.0)) for k in range(tau.size)], dtype=float
    )
    fav_frac_history = pos_frac_history if eps >= 0.0 else (1.0 - pos_frac_history)
    hit_fav95 = np.flatnonzero((tau >= float(tau_on)) & (fav_frac_history >= 0.95))
    t_fav95 = float(tau[hit_fav95[0]]) if hit_fav95.size else None

    area_on = float(area[on_idx])
    area_end = float(area[-1])
    area_ratio = float(area_end / area_on) if area_on > 0.0 else float("nan")
    hit_area10 = np.flatnonzero((tau >= float(tau_on)) & (area <= 0.10 * area_on))
    t_area10 = float(tau[hit_area10[0]]) if hit_area10.size else None

    d_init = (
        _periodic_component_stats(psi[0] > 0.0)[0]
        + _periodic_component_stats(psi[0] <= 0.0)[0]
    )
    d_end = (
        _periodic_component_stats(psi[-1] > 0.0)[0]
        + _periodic_component_stats(psi[-1] <= 0.0)[0]
    )
    annihilated = bool(
        barrier_intact
        and abs(eps) > 0.0
        and float(fav_frac_history[-1]) >= 0.95
        and area_ratio <= 0.10
    )
    return {
        "schema": "ptum.minimal_surface_bias_annihilation",
        "schema_version": 1,
        "surface": surface,
        "repetitions": int(repetitions),
        "V0_GeV4": float(cfg_params.V0),
        "box_size_over_mu": float(box_size_over_mu),
        "n_cells": int(n_cells),
        "epsilon_over_mu3": eps,
        "tau_on": float(tau_on),
        "epsilon_max_min_over_mu3": emax_min,
        "abs_epsilon_over_epsilon_max": eps_over_emax,
        "barrier_intact_throughout": barrier_intact,
        "dx_phys_over_xi_eff_at_tau_on": dx_xi_on,
        "dx_phys_over_xi_eff_final": dx_xi_end,
        "scale_factor_initial": float(scale[0]),
        "scale_factor_final": float(scale[-1]),
        "area_at_tau_on": area_on,
        "area_final": area_end,
        "area_final_over_tau_on": area_ratio,
        "positive_fraction_initial": float(pos_frac_history[0]),
        "positive_fraction_final": float(pos_frac_history[-1]),
        "favoured_fraction_final": float(fav_frac_history[-1]),
        "tau_favoured_95pct": t_fav95,
        "tau_area_10pct": t_area10,
        "domain_count_initial": int(d_init),
        "domain_count_final": int(d_end),
        "energy_balance_residual_relative": float(
            result["max_abs_rhs_energy_balance_residual_relative"]
        ),
        "network_consumed_under_barrier_intact_bias": annihilated,
        "policy": {
            "spontaneously_formed_kibble_zurek_network": False,
            "bias_switched_on_after_symmetric_evolution": True,
            "barrier_intact_throughout": barrier_intact,
            "cosmological_benchmark_bias_tested": False,
            "bbn_annihilation_demonstrated": False,
            "controllable_bias_orders_above_benchmark": (
                float(math.log10(abs(eps) / 1.57e-8)) if abs(eps) > 0.0 else None
            ),
        },
    }


def spontaneous_kz_bias_check(
    params: PTUMParameters | None = None,
    *,
    epsilon_values: tuple[float, ...] = (0.0, 10.0, -10.0, 20.0, -20.0),
    box_size_over_mu: float = 6.0,
    n_cells: int = 16,
    tau_span: tuple[float, float] = (0.0, 22.0),
    tau_on: float = 7.0,
    ramp_width: float = 0.5,
    n_output_points: int = 45,
    seed: int = 11,
    rtol: float = 1.0e-6,
    atol: float = 1.0e-8,
    max_rhs_evaluations: int = 200_000,
) -> dict[str, object]:
    """Switch barrier-intact bias onto a spontaneously quantum-seeded 3D network.

    Starts in the stable phase (``Phi = 1.05 Phi_c``) with ``Phi_dot`` from the
    integrated inflationary trajectory and an adiabatic quantum-vacuum seed
    from ``seed_lattice_configuration``. After threshold crossing and initial
    domain formation, ramps ``epsilon`` smoothly on at ``tau_on`` while checking
    ``|epsilon| / epsilon_max(Phi(tau)) < 1`` throughout ``tau >= tau_on``.
    """
    cfg = PTUMParameters(V0=1.0e60) if params is None else params
    shape = (int(n_cells), int(n_cells), int(n_cells))
    x_init = (float(cfg.Phi_c) / float(M_PL)) * 1.05
    st = state_at_field_value(cfg.lambda_phi, x_init, V0=cfg.V0)
    rng = np.random.default_rng(int(seed))
    ic = seed_lattice_configuration(
        cfg,
        n_cells=int(n_cells),
        box_size_over_mu=float(box_size_over_mu),
        rng=rng,
        phi_over_phi_c=1.05,
        occupation=0.0,
    )
    phi0 = np.full(shape, 1.05 * float(cfg.Phi_c), dtype=float)
    phi_dot0 = np.full(shape, float(st["Phi_dot"]), dtype=float)

    rows: list[dict[str, object]] = []
    for raw_eps in epsilon_values:
        eps = float(raw_eps)
        bias_fn: float | object = (
            0.0
            if eps == 0.0
            else (lambda t, e=eps: e * 0.5 * (1.0 + math.tanh((t - float(tau_on)) / float(ramp_width))))
        )
        res = run_twofield_lattice_waterfall(
            cfg,
            Phi_initial=phi0,
            Phi_dot_initial=phi_dot0,
            psi_initial=ic["psi"],
            psi_dot_initial=ic["psi_dot"],
            box_size_over_mu=float(box_size_over_mu),
            tau_span=tau_span,
            n_output_points=int(n_output_points),
            rtol=rtol,
            atol=atol,
            max_rhs_evaluations=int(max_rhs_evaluations),
            bias_over_mu3=bias_fn,
        )
        tau = np.asarray(res["tau"], dtype=float)
        psi = np.asarray(res["psi"], dtype=float)
        area = np.asarray(res["wall_area_density_over_mu"], dtype=float)
        phi_m = np.asarray(res["Phi_mean"], dtype=float)
        scale = np.asarray(res["scale_factor"], dtype=float)
        on = int(np.flatnonzero(tau >= float(tau_on))[0])
        emax_min = float(min(_cusp_epsilon_max_over_mu3(cfg, float(p)) for p in phi_m[on:]))
        eps_ratio = float(abs(eps) / emax_min) if emax_min > 0.0 else float("inf")
        xi_on = _wall_thickness_over_mu_inv(cfg, float(phi_m[on]))
        xi_end = _wall_thickness_over_mu_inv(cfg, float(phi_m[-1]))
        pos_on = float(np.mean(psi[on] > 0.0))
        pos_end = float(np.mean(psi[-1] > 0.0))
        d_on = _periodic_component_stats(psi[on] > 0.0)[0] + _periodic_component_stats(psi[on] <= 0.0)[0]
        d_end = _periodic_component_stats(psi[-1] > 0.0)[0] + _periodic_component_stats(psi[-1] <= 0.0)[0]
        rows.append(
            {
                "epsilon_over_mu3": eps,
                "abs_epsilon_over_epsilon_max": eps_ratio,
                "barrier_intact_throughout": bool(eps_ratio < 1.0),
                "dx_phys_over_xi_eff_at_tau_on": float((scale[on] * float(box_size_over_mu) / int(n_cells)) / xi_on),
                "dx_phys_over_xi_eff_final": float((scale[-1] * float(box_size_over_mu) / int(n_cells)) / xi_end),
                "domain_count_at_tau_on": int(d_on),
                "domain_count_final": int(d_end),
                "area_at_tau_on": float(area[on]),
                "area_final": float(area[-1]),
                "positive_fraction_at_tau_on": pos_on,
                "positive_fraction_final": pos_end,
                "energy_balance_residual_relative": float(res["max_abs_rhs_energy_balance_residual_relative"]),
            }
        )

    pos_by_eps = {float(r["epsilon_over_mu3"]): float(r["positive_fraction_final"]) for r in rows}
    max_eps = max(abs(float(e)) for e in epsilon_values)
    opposite_sign_split = (
        float(pos_by_eps[max_eps] - pos_by_eps[-max_eps])
        if (max_eps in pos_by_eps and -max_eps in pos_by_eps and max_eps > 0.0)
        else None
    )
    return {
        "schema": "ptum.spontaneous_kz_bias_check",
        "schema_version": 1,
        "V0_GeV4": float(cfg.V0),
        "box_size_over_mu": float(box_size_over_mu),
        "n_cells": int(n_cells),
        "tau_on": float(tau_on),
        "rows": rows,
        "max_bias_opposite_sign_volume_split": opposite_sign_split,
        "policy": {
            "spontaneously_formed_kibble_zurek_network": True,
            "quantum_vacuum_seeded": True,
            "cosmological_benchmark_bias_tested": False,
            "bbn_annihilation_demonstrated": False,
            "gate5_closed": False,
        },
    }
