#!/usr/bin/env python3
"""Linear tachyonic waterfall modes on the exact single-field FRW background.

The homogeneous psi=0 trajectory is an exact classical invariant solution.
This module initializes linear psi_k fluctuations in an adiabatic vacuum
before threshold crossing and evolves them through m_eff^2(Phi)<0. It does
not include nonlinear backreaction, rescattering or fragmentation.
"""
from __future__ import annotations

from typing import Iterable

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline

from ptum_floquet import integrate_expanding_mode, integrate_expanding_spectrum
from ptum_inflation_background import state_at_field_value
from ptum_task1_simulation import (
    M_PL,
    PTUMParameters,
    dveff_dphi,
    meff_sq_psi,
    veff_phi,
)


def build_waterfall_background(
    params: PTUMParameters,
    *,
    start_fraction: float = 0.05,
    t_end_mu: float = 20.0,
    n_points: int = 4001,
    rtol: float = 2.0e-9,
    atol: float = 1.0e-11,
) -> dict[str, object]:
    """Build a psi=0 FRW background spanning the threshold and waterfall.

    Time is measured in tau=mu*t, Hubble rates in H/mu, and masses squared
    in mu^2. The initial fuel-field position is (1+start_fraction)*Phi_c,
    with Phi_dot taken from the integrated single-field inflationary
    trajectory. The psi=0 homogeneous solution is kept exact; its linear
    perturbations are evolved separately.
    """
    scalars = np.asarray([start_fraction, t_end_mu, rtol, atol], dtype=float)
    if not np.all(np.isfinite(scalars)) or start_fraction <= 0.0:
        raise ValueError("start_fraction, t_end_mu and tolerances must be finite")
    if t_end_mu <= 0.0 or n_points < 32 or rtol <= 0.0 or atol <= 0.0:
        raise ValueError("require t_end_mu>0, n_points>=32 and positive tolerances")
    mu = float(params.mu)
    if not np.isfinite(mu) or mu <= 0.0:
        raise ValueError("the waterfall reference scale mu must be positive")

    x_c = params.Phi_c / M_PL
    x_initial = x_c * (1.0 + start_fraction)
    state = state_at_field_value(
        params.lambda_phi, x_initial, V0=params.V0
    )
    y_initial = np.asarray([
        x_initial,
        state["Phi_dot"] / (M_PL * mu),
        0.0,
    ], dtype=float)

    def rhs(tau: float, y: np.ndarray) -> np.ndarray:
        x, x_prime, _log_a = y
        phi = x * M_PL
        phi_dot = x_prime * M_PL * mu
        rho = 0.5 * phi_dot**2 + veff_phi(phi, params)
        if not np.isfinite(rho) or rho <= 0.0:
            raise ValueError("single-field background reached non-positive density")
        h_over_mu = np.sqrt(rho / (3.0 * M_PL**2)) / mu
        x_second = (
            -3.0 * h_over_mu * x_prime
            - dveff_dphi(phi, params) / (M_PL * mu**2)
        )
        return np.asarray([x_prime, x_second, h_over_mu], dtype=float)

    tau = np.linspace(0.0, t_end_mu, n_points)
    solution = solve_ivp(
        rhs,
        (0.0, t_end_mu),
        y_initial,
        t_eval=tau,
        method="DOP853",
        rtol=rtol,
        atol=atol,
    )
    if not solution.success or len(solution.t) != n_points:
        raise RuntimeError(f"waterfall background integration failed: {solution.message}")

    x = solution.y[0]
    x_prime = solution.y[1]
    log_a = solution.y[2]
    phi = x * M_PL
    phi_dot = x_prime * M_PL * mu
    scale_factor = np.exp(log_a)
    rho = 0.5 * phi_dot**2 + np.asarray([veff_phi(value, params) for value in phi])
    hubble_over_mu = np.sqrt(rho / (3.0 * M_PL**2)) / mu
    effective_mass_sq = np.asarray([
        meff_sq_psi(value, params) / mu**2 for value in phi
    ])

    threshold_offset = phi - params.Phi_c
    crossings = []
    for i in range(len(tau) - 1):
        if threshold_offset[i] >= 0.0 and threshold_offset[i + 1] < 0.0:
            fraction = threshold_offset[i] / (
                threshold_offset[i] - threshold_offset[i + 1]
            )
            crossings.append(float(tau[i] + fraction * (tau[i + 1] - tau[i])))

    if not crossings:
        raise RuntimeError(
            "fuel field did not cross Phi_c during the requested background interval"
        )
    if effective_mass_sq[0] <= 0.0:
        raise RuntimeError("initial waterfall mass is not in the stable phase")

    return {
        "tau": tau,
        "scale_factor": scale_factor,
        "hubble_over_mu": hubble_over_mu,
        "Phi_over_Mpl": x,
        "Phi_dot_over_Mpl_mu": x_prime,
        "effective_mass_sq_over_mu2": effective_mass_sq,
        "threshold_crossing_tau": crossings[0],
        "all_threshold_crossings_tau": crossings,
        "mu_GeV": mu,
        "initial_state": state,
        "psi_homogeneous_exact_zero": True,
        "adiabatic_vacuum_initialized": False,
        "backreaction_included": False,
    }


def integrate_waterfall_mode(
    background: dict[str, object],
    *,
    k_over_mu: float,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-12,
    max_initial_adiabaticity: float = 0.1,
    max_final_adiabaticity: float = 0.1,
    wronskian_tolerance: float = 1.0e-7,
) -> dict[str, object]:
    """Evolve one linear psi_k mode, allowing a tachyonic mass interval."""
    tau = np.asarray(background["tau"], dtype=float)
    scale_factor = np.asarray(background["scale_factor"], dtype=float)
    hubble = np.asarray(background["hubble_over_mu"], dtype=float)
    mass_sq = np.asarray(background["effective_mass_sq_over_mu2"], dtype=float)
    result = integrate_expanding_mode(
        tau,
        scale_factor,
        hubble,
        np.zeros_like(tau),
        k_comoving=float(k_over_mu),
        m_chi=0.0,
        g_dm=0.0,
        rtol=rtol,
        atol=atol,
        max_initial_adiabaticity=max_initial_adiabaticity,
        max_final_adiabaticity=max_final_adiabaticity,
        effective_mass_sq=mass_sq,
        wronskian_tolerance=wronskian_tolerance,
    )
    result["psi_k"] = result["chi"]
    result["psi_k_dot"] = result["chi_dot"]
    result["k_over_mu"] = float(k_over_mu)
    result["tachyonic_mass_interval"] = bool(np.any(mass_sq < 0.0))
    result["initial_adiabatic_vacuum"] = True
    return result


def integrate_waterfall_spectrum(
    background: dict[str, object],
    k_over_mu_values: Iterable[float],
    *,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-12,
    max_initial_adiabaticity: float = 0.1,
    max_final_adiabaticity: float = 0.1,
    wronskian_tolerance: float = 1.0e-7,
) -> dict[str, object]:
    """Integrate a finite dimensionless momentum band of linear waterfall modes."""
    tau = np.asarray(background["tau"], dtype=float)
    scale_factor = np.asarray(background["scale_factor"], dtype=float)
    hubble = np.asarray(background["hubble_over_mu"], dtype=float)
    mass_sq = np.asarray(background["effective_mass_sq_over_mu2"], dtype=float)
    result = integrate_expanding_spectrum(
        k_over_mu_values,
        tau,
        scale_factor,
        hubble,
        np.zeros_like(tau),
        m_chi=0.0,
        g_dm=0.0,
        rtol=rtol,
        atol=atol,
        max_initial_adiabaticity=max_initial_adiabaticity,
        max_final_adiabaticity=max_final_adiabaticity,
        effective_mass_sq=mass_sq,
        wronskian_tolerance=wronskian_tolerance,
    )
    result["k_over_mu"] = result["k_comoving"]
    result["tachyonic_mass_interval"] = bool(np.any(mass_sq < 0.0))
    result["finite_band_only"] = True
    result["momentum_unit"] = "mu"
    result["number_density_unit"] = "mu^3"
    return result


def converge_waterfall_band_resolution(
    background: dict[str, object],
    *,
    k_min_over_mu: float,
    k_max_over_mu: float,
    resolutions: Iterable[int] = (8, 16, 32),
    relative_tolerance: float = 0.05,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-12,
    max_initial_adiabaticity: float = 0.1,
    max_final_adiabaticity: float = 0.1,
    wronskian_tolerance: float = 1.0e-7,
) -> dict[str, object]:
    """Check quadrature resolution on a fixed finite momentum band.

    This compares trapezoidal estimates at increasing log-spaced k-grid
    resolutions. It does not test convergence of the omitted infrared or
    ultraviolet tails and therefore never labels the full spectrum converged.
    """
    raw_counts = tuple(resolutions)
    if any(
        isinstance(value, (bool, np.bool_))
        or not isinstance(value, (int, np.integer))
        for value in raw_counts
    ):
        raise ValueError("resolutions must contain integers, not rounded numeric values")
    counts = tuple(int(value) for value in raw_counts)
    if (len(counts) < 2 or any(value < 4 for value in counts)
            or any(b <= a for a, b in zip(counts[:-1], counts[1:]))):
        raise ValueError("resolutions must be at least two strictly increasing integers >= 4")
    scalars = np.asarray(
        [k_min_over_mu, k_max_over_mu, relative_tolerance, rtol, atol,
         max_initial_adiabaticity, max_final_adiabaticity,
         wronskian_tolerance],
        dtype=float,
    )
    if not np.all(np.isfinite(scalars)):
        raise ValueError("band limits and tolerances must be finite")
    if (k_min_over_mu <= 0.0 or k_max_over_mu <= k_min_over_mu
            or relative_tolerance <= 0.0 or rtol <= 0.0 or atol <= 0.0):
        raise ValueError("require 0<k_min<k_max and positive tolerances")

    estimates = []
    all_wronskians_valid = True
    all_final_frequencies_valid = True
    all_particle_numbers_valid = True
    for count in counts:
        k_values = np.geomspace(k_min_over_mu, k_max_over_mu, count)
        spectrum = integrate_waterfall_spectrum(
            background,
            k_values,
            rtol=rtol,
            atol=atol,
            max_initial_adiabaticity=max_initial_adiabaticity,
            max_final_adiabaticity=max_final_adiabaticity,
            wronskian_tolerance=wronskian_tolerance,
        )
        all_wronskians_valid = (
            all_wronskians_valid and bool(spectrum["all_wronskians_valid"])
        )
        all_final_frequencies_valid = (
            all_final_frequencies_valid
            and bool(spectrum["all_final_frequencies_valid"])
        )
        all_particle_numbers_valid = (
            all_particle_numbers_valid
            and bool(spectrum["all_particle_numbers_valid"])
        )
        estimates.append(float(spectrum["n_comoving_finite_band"]))

    relative_changes = []
    for previous, current in zip(estimates[:-1], estimates[1:]):
        scale = max(abs(previous), abs(current), np.finfo(float).tiny)
        relative_changes.append(float(abs(current - previous) / scale))

    finite_estimates = bool(np.all(np.isfinite(estimates)))
    band_resolution_converged = bool(
        finite_estimates
        and all_wronskians_valid
        and all_final_frequencies_valid
        and all_particle_numbers_valid
        and relative_changes
        and relative_changes[-1] <= relative_tolerance
    )
    return {
        "resolution_counts": list(counts),
        "n_comoving_finite_band_estimates": estimates,
        "relative_changes": relative_changes,
        "relative_tolerance": float(relative_tolerance),
        "k_min_over_mu": float(k_min_over_mu),
        "k_max_over_mu": float(k_max_over_mu),
        "band_resolution_converged": band_resolution_converged,
        "all_wronskians_valid": all_wronskians_valid,
        "all_final_frequencies_valid": all_final_frequencies_valid,
        "all_particle_numbers_valid": all_particle_numbers_valid,
        "uv_ir_tail_converged": False,
        "finite_band_only": True,
        "number_density_unit": "mu^3",
    }


def audit_prethreshold_mode_stability(
    background: dict[str, object],
    k_over_mu_values: Iterable[float],
    *,
    max_initial_adiabaticity: float = 0.1,
    max_prethreshold_adiabaticity: float = 0.1,
    background_consistency_tolerance: float = 5.0e-2,
) -> dict[str, object]:
    """Audit physical and canonical mode stability before the waterfall.

    For X_k=a^(3/2) psi_k, the canonical oscillator is
        X_ddot + Omega_k^2 X = 0,
        Omega_k^2 = k^2/a^2 + m_eff^2 - 3 Hdot/2 - 9 H^2/4.
    The physical mass term m_eff^2 and the canonical WKB frequency Omega_k^2
    are deliberately reported separately: expansion can make Omega_k^2
    non-positive for an infrared mode even while m_eff^2 is positive and the
    original damped-field equation has no tachyonic mass instability.

    The audit covers only the supplied finite k-grid and sampled
    pre-threshold interval. It does not establish continuum all-k stability,
    a Hadamard state, quantum backreaction, or nonlinear evolution.
    """
    try:
        tau = np.asarray(background["tau"], dtype=float)
        scale_factor = np.asarray(background["scale_factor"], dtype=float)
        hubble = np.asarray(background["hubble_over_mu"], dtype=float)
        mass_sq = np.asarray(
            background["effective_mass_sq_over_mu2"], dtype=float
        )
        crossing = float(background["threshold_crossing_tau"])
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError("background is missing valid waterfall histories") from exc

    try:
        raw_k = np.asarray(tuple(k_over_mu_values))
    except TypeError as exc:
        raise ValueError("k_over_mu_values must be an iterable of real momenta") from exc
    if raw_k.dtype.kind == "b":
        raise ValueError("k_over_mu_values must contain finite real momenta")
    try:
        k_values = np.asarray(raw_k, dtype=float)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("k_over_mu_values must contain finite real momenta") from exc
    if (k_values.ndim != 1 or k_values.size < 1
            or not np.all(np.isfinite(k_values))
            or np.any(k_values < 0.0)
            or np.any(np.diff(k_values) <= 0.0)):
        raise ValueError(
            "k_over_mu_values must be a finite, non-negative, strictly "
            "increasing one-dimensional grid"
        )

    histories = (tau, scale_factor, hubble, mass_sq)
    if any(values.ndim != 1 for values in histories):
        raise ValueError("background histories must be one-dimensional")
    if (tau.size < 5 or any(values.size != tau.size for values in histories[1:])
            or not all(np.all(np.isfinite(values)) for values in histories)
            or np.any(np.diff(tau) <= 0.0)
            or np.any(scale_factor <= 0.0)):
        raise ValueError(
            "background histories must be finite, aligned, increasing, "
            "and contain at least five samples"
        )
    if (not np.isfinite(crossing)
            or crossing <= tau[0] or crossing > tau[-1]):
        raise ValueError("threshold_crossing_tau must lie inside the background")
    thresholds = np.asarray(
        [
            max_initial_adiabaticity,
            max_prethreshold_adiabaticity,
            background_consistency_tolerance,
        ],
        dtype=float,
    )
    if (not np.all(np.isfinite(thresholds))
            or np.any(thresholds <= 0.0)):
        raise ValueError("adiabaticity and background tolerances must be positive")

    pre_mask = tau < crossing
    if np.count_nonzero(pre_mask) < 3:
        raise ValueError("at least three sampled points are required before crossing")
    tau_open = tau[pre_mask]
    mass_open = mass_sq[pre_mask]

    log_a_spline = CubicSpline(tau, np.log(scale_factor), extrapolate=False)
    mass_spline = CubicSpline(tau, mass_sq, extrapolate=False)
    # Include the one-sided threshold limit in the canonical-frequency
    # audit. Omitting it would let the final pre-crossing sample hide an
    # infrared Omega_k^2 zero immediately before m_eff^2 reaches zero.
    tau_pre = np.concatenate([tau_open, np.asarray([crossing])])
    mass_pre = np.asarray(mass_spline(tau_pre), dtype=float)
    # The crossing is defined by Phi=Phi_c, so m_eff^2 is exactly zero
    # there even if the sampled mass spline has a small interpolation error.
    mass_pre[-1] = 0.0
    h_open = np.asarray(log_a_spline.derivative()(tau_open), dtype=float)
    h_pre = np.asarray(log_a_spline.derivative()(tau_pre), dtype=float)
    hdot_pre = np.asarray(log_a_spline.derivative(2)(tau_pre), dtype=float)
    hddot_pre = np.asarray(log_a_spline.derivative(3)(tau_pre), dtype=float)
    mass_dot_pre = np.asarray(mass_spline.derivative()(tau_pre), dtype=float)
    a_open = np.exp(np.asarray(log_a_spline(tau_open), dtype=float))
    a_pre = np.exp(np.asarray(log_a_spline(tau_pre), dtype=float))

    hubble_scale = max(
        float(np.max(np.abs(h_open))),
        float(np.max(np.abs(hubble[pre_mask]))),
        1.0e-12 / float(tau[-1] - tau[0]),
    )
    hubble_consistency_error = float(
        np.max(np.abs(h_open - hubble[pre_mask])) / hubble_scale
    )
    if hubble_consistency_error > background_consistency_tolerance:
        raise ValueError(
            "inconsistent background histories: interpolated H=a_dot/a "
            f"differs by {hubble_consistency_error:.6g}"
        )

    expansion_shift = 1.5 * hdot_pre + 2.25 * h_pre**2
    canonical_offset = mass_pre - expansion_shift
    k2_over_a2_open = k_values[:, None] ** 2 / a_open[None, :] ** 2
    k2_over_a2_pre = k_values[:, None] ** 2 / a_pre[None, :] ** 2
    physical_frequency_sq = k2_over_a2_open + mass_open[None, :]
    canonical_frequency_sq = k2_over_a2_pre + canonical_offset[None, :]
    canonical_frequency_dot = (
        -2.0 * h_pre[None, :] * k2_over_a2_pre
        + mass_dot_pre[None, :]
        - 1.5 * hddot_pre[None, :]
        - 4.5 * h_pre[None, :] * hdot_pre[None, :]
    )

    physical_positive = np.all(physical_frequency_sq > 0.0, axis=1)
    canonical_positive = np.all(canonical_frequency_sq > 0.0, axis=1)
    initial_q = canonical_frequency_sq[:, 0]
    initial_qdot = canonical_frequency_dot[:, 0]
    initial_adiabaticity = np.full(k_values.shape, np.nan, dtype=float)
    initial_positive = initial_q > 0.0
    initial_adiabaticity[initial_positive] = (
        np.abs(initial_qdot[initial_positive])
        / (2.0 * initial_q[initial_positive] ** 1.5)
    )
    initial_wkb_valid = (
        initial_positive
        & np.isfinite(initial_adiabaticity)
        & (initial_adiabaticity <= max_initial_adiabaticity)
    )

    maximum_adiabaticity: list[float | None] = []
    for index in range(k_values.size):
        if not canonical_positive[index]:
            maximum_adiabaticity.append(None)
            continue
        epsilon = (
            np.abs(canonical_frequency_dot[index])
            / (2.0 * canonical_frequency_sq[index] ** 1.5)
        )
        maximum_adiabaticity.append(float(np.max(epsilon)))

    required_k_squared = a_pre**2 * (
        expansion_shift - mass_pre
    )
    k_minimum = float(np.sqrt(max(0.0, float(np.max(required_k_squared)))))
    k_minimum_initial = float(
        np.sqrt(max(0.0, float(required_k_squared[0])))
    )

    rows = []
    for index, k_value in enumerate(k_values):
        rows.append({
            "k_over_mu": float(k_value),
            "minimum_physical_frequency_squared_over_mu2": float(
                np.min(physical_frequency_sq[index])
            ),
            "minimum_canonical_frequency_squared_over_mu2": float(
                np.min(canonical_frequency_sq[index])
            ),
            "initial_canonical_frequency_squared_over_mu2": float(initial_q[index]),
            "initial_first_order_adiabaticity": (
                None if not np.isfinite(initial_adiabaticity[index])
                else float(initial_adiabaticity[index])
            ),
            "maximum_first_order_adiabaticity_prethreshold": (
                maximum_adiabaticity[index]
            ),
            "physical_frequency_positive_prethreshold": bool(
                physical_positive[index]
            ),
            "canonical_frequency_positive_prethreshold": bool(
                canonical_positive[index]
            ),
            "initial_first_order_wkb_valid": bool(initial_wkb_valid[index]),
        })

    mass_positive = bool(np.all(mass_open > 0.0))
    return {
        "prethreshold_interval_tau": [
            float(tau_pre[0]), float(tau_pre[-1])
        ],
        "threshold_crossing_tau": crossing,
        "prethreshold_sample_count": int(tau_open.size),
        "minimum_effective_mass_squared_over_mu2": float(np.min(mass_open)),
        "effective_mass_squared_positive_prethreshold": mass_positive,
        "all_modes_in_supplied_band_physically_stable_prethreshold": bool(
            mass_positive and np.all(physical_positive)
        ),
        "all_modes_in_supplied_band_physical_frequency_positive_prethreshold": bool(
            np.all(physical_positive)
        ),
        "all_modes_in_supplied_band_canonical_frequency_positive_prethreshold": bool(
            np.all(canonical_positive)
        ),
        "all_modes_in_supplied_band_initially_first_order_adiabatic": bool(
            np.all(initial_wkb_valid)
        ),
        "all_modes_in_supplied_band_first_order_adiabatic_throughout_prethreshold": bool(
            np.all(canonical_positive)
            and all(
                value is not None
                and value <= max_prethreshold_adiabaticity
                for value in maximum_adiabaticity
            )
        ),
        "minimum_k_over_mu_for_positive_canonical_frequency_on_sampled_prehistory": (
            k_minimum
        ),
        "minimum_k_over_mu_for_positive_canonical_frequency_at_initial_time": (
            k_minimum_initial
        ),
        "minimum_k_threshold_is_sampled_not_continuum_certified": True,
        "threshold_mass_squared_set_by_exact_model_definition_over_mu2": 0.0,
        "max_hubble_interpolation_consistency_error": hubble_consistency_error,
        "max_initial_adiabaticity": float(max_initial_adiabaticity),
        "max_prethreshold_adiabaticity": float(max_prethreshold_adiabaticity),
        "modes": rows,
        "finite_k_band_only": True,
        "continuum_all_k_stability_claimed": False,
        "quantum_backreaction_included": False,
        "initial_state_order": "first_order_WKB",
    }

def converge_prethreshold_mode_stability(
    backgrounds: Iterable[dict[str, object]],
    k_over_mu_values: Iterable[float],
    *,
    relative_tolerance: float = 2.0e-2,
    max_initial_adiabaticity: float = 0.1,
    max_prethreshold_adiabaticity: float = 0.1,
    background_consistency_tolerance: float = 5.0e-2,
) -> dict[str, object]:
    """Check sampled-time-grid convergence of the finite-band pre-threshold audit.

    The supplied backgrounds must describe the same physical interval and be
    ordered from coarsest to finest pre-threshold sampling. This compares the
    sampled threshold time, the sampled canonical-frequency k bound, and the
    sampled first-order WKB measures. It is not a continuum-time or all-k
    certificate and does not upgrade the prescribed-background calculation
    into a self-consistent quantum evolution.
    """
    profiles = tuple(backgrounds)
    if len(profiles) < 2:
        raise ValueError("at least two background resolutions are required")
    if (not np.isfinite(relative_tolerance) or relative_tolerance <= 0.0
            or not np.isfinite(background_consistency_tolerance)
            or background_consistency_tolerance <= 0.0):
        raise ValueError("convergence and background tolerances must be finite and positive")
    try:
        k_values = tuple(k_over_mu_values)
    except TypeError as exc:
        raise ValueError("k_over_mu_values must be an iterable of real momenta") from exc

    audits = []
    sample_counts = []
    time_bounds = []
    for background in profiles:
        audit = audit_prethreshold_mode_stability(
            background,
            k_values,
            max_initial_adiabaticity=max_initial_adiabaticity,
            max_prethreshold_adiabaticity=max_prethreshold_adiabaticity,
            background_consistency_tolerance=background_consistency_tolerance,
        )
        tau = np.asarray(background["tau"], dtype=float)
        time_bounds.append((float(tau[0]), float(tau[-1])))
        audits.append(audit)
        sample_counts.append(int(audit["prethreshold_sample_count"]))

    if any(b <= a for a, b in zip(sample_counts[:-1], sample_counts[1:])):
        raise ValueError(
            "backgrounds must be ordered by strictly increasing pre-threshold sample resolution"
        )
    reference_bounds = time_bounds[0]
    for bounds in time_bounds[1:]:
        if not (
            np.isclose(bounds[0], reference_bounds[0], rtol=1.0e-12, atol=1.0e-12)
            and np.isclose(bounds[1], reference_bounds[1], rtol=1.0e-12, atol=1.0e-12)
        ):
            raise ValueError("all background resolutions must cover the same time interval")

    def finite_max(values):
        supplied = tuple(values)
        if (not supplied or any(value is None for value in supplied)):
            return None
        selected = [float(value) for value in supplied]
        if not np.all(np.isfinite(selected)):
            return None
        return float(max(selected))

    metric_series = {
        "threshold_crossing_tau": [
            float(audit["threshold_crossing_tau"]) for audit in audits
        ],
        "minimum_k_over_mu": [
            float(audit[
                "minimum_k_over_mu_for_positive_canonical_frequency_on_sampled_prehistory"
            ]) for audit in audits
        ],
        "maximum_initial_first_order_adiabaticity": [
            finite_max([
                row["initial_first_order_adiabaticity"]
                for row in audit["modes"]
            ]) for audit in audits
        ],
        "maximum_prehistory_first_order_adiabaticity": [
            finite_max([
                row["maximum_first_order_adiabaticity_prethreshold"]
                for row in audit["modes"]
            ]) for audit in audits
        ],
    }

    relative_changes = {}
    for name, values in metric_series.items():
        changes = []
        for previous, current in zip(values[:-1], values[1:]):
            if previous is None or current is None:
                changes.append(None)
            else:
                scale = max(abs(previous), abs(current), np.finfo(float).tiny)
                changes.append(float(abs(current - previous) / scale))
        relative_changes[name] = changes

    flag_names = (
        "effective_mass_squared_positive_prethreshold",
        "all_modes_in_supplied_band_physically_stable_prethreshold",
        "all_modes_in_supplied_band_canonical_frequency_positive_prethreshold",
        "all_modes_in_supplied_band_initially_first_order_adiabatic",
        "all_modes_in_supplied_band_first_order_adiabatic_throughout_prethreshold",
    )
    flag_rows = [
        {name: bool(audit[name]) for name in flag_names}
        for audit in audits
    ]
    stability_flags_unchanged = all(
        row == flag_rows[0] for row in flag_rows[1:]
    )
    final_relative_changes = {
        name: (changes[-1] if changes else None)
        for name, changes in relative_changes.items()
    }
    finite_metrics = all(
        value is not None and np.isfinite(value)
        for values in metric_series.values()
        for value in values
    )
    final_changes_pass = all(
        value is not None and value <= relative_tolerance
        for value in final_relative_changes.values()
    )
    background_consistency_pass = all(
        audit["max_hubble_interpolation_consistency_error"]
        <= background_consistency_tolerance
        for audit in audits
    )
    sampled_time_grid_converged = bool(
        finite_metrics
        and stability_flags_unchanged
        and final_changes_pass
        and background_consistency_pass
    )

    summaries = []
    for audit, flags in zip(audits, flag_rows):
        summaries.append({
            "prethreshold_sample_count": audit["prethreshold_sample_count"],
            "threshold_crossing_tau": audit["threshold_crossing_tau"],
            "minimum_k_over_mu": (
                audit[
                    "minimum_k_over_mu_for_positive_canonical_frequency_on_sampled_prehistory"
                ]
            ),
            "maximum_hubble_interpolation_consistency_error": (
                audit["max_hubble_interpolation_consistency_error"]
            ),
            **flags,
        })

    return {
        "prethreshold_sample_counts": sample_counts,
        "profile_summaries": summaries,
        "metric_series": metric_series,
        "successive_relative_changes": relative_changes,
        "final_relative_changes": final_relative_changes,
        "relative_tolerance": float(relative_tolerance),
        "stability_flags_unchanged": stability_flags_unchanged,
        "background_consistency_pass": background_consistency_pass,
        "sampled_time_grid_converged": sampled_time_grid_converged,
        "finite_k_band_only": True,
        "sampled_time_grid_only": True,
        "continuum_all_k_stability_claimed": False,
        "quantum_backreaction_included": False,
        "initial_state_order": "first_order_WKB",
    }

