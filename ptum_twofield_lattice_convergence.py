#!/usr/bin/env python3
"""Numerical-method convergence audit for the classical two-field PTUM lattice.

All initial data are deterministic or fixed-seed classical smooth fields.
They are deliberately not interpreted as a quantum vacuum or a cosmological
initial-state prescription. The audit separates spatial, periodic-volume,
maximum-internal-step, solver-tolerance, output-sampling, and phase-sensitivity
checks so that one type of convergence cannot stand in for another.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall


DIAGNOSTIC_KEYS = (
    "rho_over_scale",
    "pressure_over_scale",
    "H_over_mu",
    "scale_factor",
    "Phi_mean_over_Phi_c",
    "Phi_variance_over_Phi_c2",
    "psi_mean_over_psi0",
    "psi_variance_over_psi02",
    "Phi_gradient_over_scale",
    "psi_gradient_over_scale",
    "wall_area_density_over_mu",
)
FINAL_KEYS = DIAGNOSTIC_KEYS
RELATIVE_CHANGE_THRESHOLD = 0.02
VOLUME_REPLICATION_THRESHOLD = 1.0e-8
SPATIAL_GRID_SIZES = (8, 12, 16, 24, 32, 48, 64, 96, 128, 160, 192)
SPATIAL_FINE_PAIR_COUNT = 3
# Large spatial states use a short common output grid and avoid retaining every
# DOP853 dense interpolant. Temporal sampling is checked separately below.
SPATIAL_OUTPUT_POINTS = 5
SPATIAL_RECORD_INTERNAL_STEPS = False


def build_classical_initial_fields(
    params: PTUMParameters,
    *,
    grid_size: int,
    box_size_over_mu: float,
    phase_seed: int | None = None,
    mode_period_over_mu: float = 4.0,
) -> dict[str, np.ndarray]:
    """Sample a smooth periodic classical configuration on a cubic grid.

    The fixed physical mode period makes the same analytic field repeat exactly
    when the box is enlarged by an integer multiple of that period. Random
    phases, when requested, are a classical sensitivity ensemble only.
    """
    if isinstance(grid_size, (bool, np.bool_)) or int(grid_size) != grid_size or grid_size < 4:
        raise ValueError("grid_size must be an integer >= 4")
    n = int(grid_size)
    box = float(box_size_over_mu)
    period = float(mode_period_over_mu)
    if not np.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    if not np.isfinite(period) or period <= 0.0:
        raise ValueError("mode_period_over_mu must be finite and positive")
    repetitions = box / period
    if not np.isclose(repetitions, round(repetitions), rtol=0.0, atol=1.0e-12):
        raise ValueError("box size must be an integer multiple of the mode period")
    if phase_seed is None:
        phases = np.asarray(
            [0.13, 0.31, 0.47, 0.59, 0.73, 0.89,
             1.07, 1.19, 1.37, 1.51, 1.73, 1.91],
            dtype=float,
        )
    else:
        if isinstance(phase_seed, (bool, np.bool_)) or int(phase_seed) != phase_seed:
            raise ValueError("phase_seed must be an integer or None")
        phases = np.random.default_rng(int(phase_seed)).uniform(0.0, 2.0 * np.pi, 12)

    coordinate = np.arange(n, dtype=float) * box / n
    xx, yy, zz = np.meshgrid(coordinate, coordinate, coordinate, indexing="ij")
    wave_number = 2.0 * np.pi / period
    f_phi = (
        np.cos(wave_number * xx + phases[0])
        + 0.5 * np.cos(wave_number * yy + phases[1])
        + 0.25 * np.sin(wave_number * zz + phases[2])
    )
    f_phi_dot = (
        np.sin(wave_number * xx + phases[3])
        + 0.3 * np.cos(wave_number * yy + phases[4])
        + 0.2 * np.sin(wave_number * zz + phases[5])
    )
    f_psi = (
        np.cos(wave_number * xx + phases[6])
        + 0.7 * np.sin(wave_number * yy + phases[7])
        + 0.4 * np.cos(wave_number * zz + phases[8])
    )
    f_psi_dot = (
        np.sin(wave_number * xx + phases[9])
        + 0.5 * np.cos(wave_number * yy + phases[10])
        + 0.25 * np.sin(wave_number * zz + phases[11])
    )

    return {
        "Phi": 0.99 * params.Phi_c + 1.0e-4 * params.Phi_c * f_phi,
        "Phi_dot": -0.005 * params.mu * params.Phi_c
        + 1.0e-5 * params.mu * params.Phi_c * f_phi_dot,
        "psi": 0.03 * params.psi_0 * f_psi,
        "psi_dot": 0.001 * params.mu * params.psi_0 * f_psi_dot,
    }


def _initial_hash(fields: dict[str, np.ndarray]) -> str:
    digest = hashlib.sha256()
    for name in ("Phi", "Phi_dot", "psi", "psi_dot"):
        digest.update(np.ascontiguousarray(fields[name], dtype=np.float64).tobytes())
    return digest.hexdigest()


def _relative_linf(reference: np.ndarray, candidate: np.ndarray) -> float:
    reference = np.asarray(reference, dtype=float)
    candidate = np.asarray(candidate, dtype=float)
    if reference.shape != candidate.shape:
        raise ValueError("convergence histories must have identical output shapes")
    if not np.all(np.isfinite(reference)) or not np.all(np.isfinite(candidate)):
        raise ValueError("convergence histories must be finite")
    scale = max(
        float(np.max(np.abs(reference))),
        float(np.max(np.abs(candidate))),
        1.0e-10,
    )
    return float(np.max(np.abs(candidate - reference)) / scale)


def _run_case(
    params: PTUMParameters,
    *,
    grid_size: int,
    box_size_over_mu: float,
    phase_seed: int | None,
    rtol: float,
    atol: float,
    max_step: float | None,
    n_output_points: int,
    mode_period_over_mu: float,
    tau_end: float,
    max_rhs_evaluations: int,
    record_internal_steps: bool = True,
) -> dict[str, Any]:
    fields = build_classical_initial_fields(
        params,
        grid_size=grid_size,
        box_size_over_mu=box_size_over_mu,
        phase_seed=phase_seed,
        mode_period_over_mu=mode_period_over_mu,
    )
    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=fields["Phi"],
        Phi_dot_initial=fields["Phi_dot"],
        psi_initial=fields["psi"],
        psi_dot_initial=fields["psi_dot"],
        box_size_over_mu=box_size_over_mu,
        tau_span=(0.0, float(tau_end)),
        n_output_points=n_output_points,
        rtol=rtol,
        atol=atol,
        max_step=max_step,
        max_rhs_evaluations=max_rhs_evaluations,
        record_internal_steps=record_internal_steps,
    )
    rho_scale = params.mu**2 * params.psi_0**2
    histories = {
        "rho_over_scale": np.asarray(result["rho_total"]) / rho_scale,
        "pressure_over_scale": np.asarray(result["pressure_total"]) / rho_scale,
        "H_over_mu": np.asarray(result["H_over_mu"]),
        "scale_factor": np.asarray(result["scale_factor"]),
        "Phi_mean_over_Phi_c": np.asarray(result["Phi_mean"]) / params.Phi_c,
        "Phi_variance_over_Phi_c2": np.asarray(result["Phi_variance"]) / params.Phi_c**2,
        "psi_mean_over_psi0": np.asarray(result["psi_mean"]) / params.psi_0,
        "psi_variance_over_psi02": np.asarray(result["psi_variance"]) / params.psi_0**2,
        "Phi_gradient_over_scale": np.asarray(result["Phi_gradient_energy_density"]) / rho_scale,
        "psi_gradient_over_scale": np.asarray(result["psi_gradient_energy_density"]) / rho_scale,
        "wall_area_density_over_mu": np.asarray(result["wall_area_density_over_mu"]),
    }
    final = {key: float(value[-1]) for key, value in histories.items()}
    return {
        "grid_size": int(grid_size),
        "grid_shape": list(result["grid_shape"]),
        "box_size_over_mu": float(box_size_over_mu),
        "dx_over_mu_inverse": float(result["dx_over_mu_inverse"]),
        "phase_seed": None if phase_seed is None else int(phase_seed),
        "initial_condition_sha256": _initial_hash(fields),
        "rtol": float(rtol),
        "atol": float(atol),
        "max_step_over_mu": None if max_step is None else float(max_step),
        "record_internal_steps": bool(result["record_internal_steps"]),
        "accepted_step_count": result["accepted_step_count"],
        "max_accepted_step_over_mu": result["max_accepted_step_over_mu"],
        "n_output_points": int(n_output_points),
        "wall_area_method": result["wall_area_method"],
        "wall_area_delta_width_in_cells": result["wall_area_delta_width_in_cells"],
        "tau_end_over_mu": float(tau_end),
        "rhs_evaluations": int(result["rhs_evaluations"]),
        "final_diagnostics": final,
        "max_abs_rhs_energy_balance_residual_relative": float(
            result["max_abs_rhs_energy_balance_residual_relative"]
        ),
        "max_abs_sampled_continuity_residual_relative": float(
            result["max_abs_continuity_residual_relative"]
        ),
        "integrated_continuity_residual_relative": float(
            result["integrated_continuity_residual_relative"]
        ),
        "_histories": histories,
    }


def _observed_power_order(
    h0: float, h1: float, h2: float, d01: float, d12: float
) -> float | None:
    """Estimate p from adjacent differences for q(h)=q0+C*h**p."""
    if not (h0 > h1 > h2 > 0.0 and d01 > d12 > 0.0):
        return None
    observed_ratio = d01 / d12

    def model_ratio(power: float) -> float:
        denominator = h1**power - h2**power
        if denominator <= 0.0:
            return math.inf
        return (h0**power - h1**power) / denominator

    lower, upper = 0.01, 8.0
    if observed_ratio < model_ratio(lower) or observed_ratio > model_ratio(upper):
        return None
    for _ in range(80):
        middle = 0.5 * (lower + upper)
        if model_ratio(middle) < observed_ratio:
            lower = middle
        else:
            upper = middle
    return float(0.5 * (lower + upper))


def _relative_linf_scalar(reference: float, candidate: float) -> float:
    scale = max(abs(reference), abs(candidate), 1.0e-10)
    return float(abs(candidate - reference) / scale)


def _ladder_passes(
    profiles: list[dict[str, Any]],
    comparisons: list[dict[str, Any]],
    *,
    expected_profile_count: int,
) -> bool:
    """Require a complete adjacent ladder; missing runs can never pass."""
    return bool(
        len(profiles) == expected_profile_count
        and len(comparisons) == max(0, expected_profile_count - 1)
        and all(item["within_declared_threshold"] for item in comparisons)
    )


def _solver_tolerance_control_exercised(profiles: list[dict[str, Any]]) -> bool:
    """Reject a tolerance 'pass' when the adaptive solver took one identical step."""
    if len(profiles) != 3:
        return False
    rtol = [float(item["rtol"]) for item in profiles]
    atol = [float(item["atol"]) for item in profiles]
    if not all(rtol[i] > rtol[i + 1] and atol[i] > atol[i + 1] for i in range(2)):
        return False
    accepted = [int(item["accepted_step_count"]) for item in profiles]
    rhs = [int(item["rhs_evaluations"]) for item in profiles]
    if min(accepted) < 2:
        return False
    return len(set(accepted)) > 1 or len(set(rhs)) > 1


def _pairwise_comparisons(
    profiles: list[dict[str, Any]],
    *,
    label: str,
    threshold: float = RELATIVE_CHANGE_THRESHOLD,
) -> list[dict[str, Any]]:
    comparisons: list[dict[str, Any]] = []
    for coarse, fine in zip(profiles[:-1], profiles[1:]):
        changes = {
            key: _relative_linf(fine["_histories"][key], coarse["_histories"][key])
            for key in DIAGNOSTIC_KEYS
        }
        maximum = max(changes.values()) if changes else 0.0
        comparisons.append({
            "comparison": label,
            "coarse_grid_size": coarse["grid_size"],
            "fine_grid_size": fine["grid_size"],
            "coarse_box_size_over_mu": coarse["box_size_over_mu"],
            "fine_box_size_over_mu": fine["box_size_over_mu"],
            "max_relative_linf_change": float(maximum),
            "diagnostic_relative_linf_changes": changes,
            "within_declared_threshold": bool(maximum <= threshold),
        })
    return comparisons


def _spatial_asymptotic_refinement_supported(
    profiles: list[dict[str, Any]],
    comparisons: list[dict[str, Any]],
    order_estimates: list[dict[str, Any]],
    *,
    expected_profile_count: int,
    finest_pair_count: int = SPATIAL_FINE_PAIR_COUNT,
) -> bool:
    """Require a complete ladder and a resolved finest adjacent-pair window."""
    if (
        len(profiles) != expected_profile_count
        or len(comparisons) != max(0, expected_profile_count - 1)
        or finest_pair_count < 2
        or len(comparisons) < finest_pair_count
        or not order_estimates
    ):
        return False
    if not all(
        item.get("within_declared_threshold") is True
        for item in comparisons[-finest_pair_count:]
    ):
        return False
    finest_order_map = order_estimates[-1].get(
        "observed_order_from_adjacent_differences", {}
    )
    return bool(
        finest_order_map
        and all(
            isinstance(value, (int, float))
            and np.isfinite(value)
            and value > 0.0
            for value in finest_order_map.values()
        )
    )


def _public_profile(profile: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in profile.items() if key != "_histories"}


def build_twofield_lattice_convergence_report(
    *,
    max_rhs_evaluations: int = 200_000,
) -> dict[str, Any]:
    """Run separated numerical-method checks on smooth classical initial data."""
    params = PTUMParameters(V0=1.0e56)
    failures: list[dict[str, str]] = []
    cache: dict[tuple[Any, ...], dict[str, Any]] = {}
    cache_hits = 0

    def execute(
        label: str,
        *,
        n: int,
        box: float,
        seed: int | None = None,
        rtol: float = 1.0e-9,
        atol: float = 1.0e-11,
        max_step: float | None = 0.0025,
        n_output: int = 41,
        period: float = 4.0,
        tau_end: float = 0.02,
        record_internal_steps: bool = True,
    ) -> dict[str, Any] | None:
        nonlocal cache_hits
        key = (n, box, seed, rtol, atol, max_step, n_output, period, tau_end, record_internal_steps)
        if key in cache:
            cache_hits += 1
            return cache[key]
        try:
            profile = _run_case(
                params,
                grid_size=n,
                box_size_over_mu=box,
                phase_seed=seed,
                rtol=rtol,
                atol=atol,
                max_step=max_step,
                n_output_points=n_output,
                mode_period_over_mu=period,
                tau_end=tau_end,
                max_rhs_evaluations=max_rhs_evaluations,
                record_internal_steps=record_internal_steps,
            )
            cache[key] = profile
            return profile
        except Exception as exc:
            failures.append({
                "label": label,
                "grid_size": str(n),
                "box_size_over_mu": str(box),
                "phase_seed": "fixed" if seed is None else str(seed),
                "error": f"{type(exc).__name__}: {exc}",
            })
            return None

    spatial = [
        execute(
            "spatial_refinement",
            n=n,
            box=8.0,
            n_output=SPATIAL_OUTPUT_POINTS,
            record_internal_steps=SPATIAL_RECORD_INTERNAL_STEPS,
        )
        for n in SPATIAL_GRID_SIZES
    ]
    volume = [
        execute("periodic_volume_replication", n=n, box=float(n))
        for n in (8, 12, 16, 24, 32)
    ]
    timestep = [
        execute("maximum_internal_step_refinement", n=8, box=8.0, max_step=step)
        for step in (0.01, 0.005, 0.0025)
    ]
    tolerance = [
        execute("solver_tolerance_refinement", n=8, box=8.0,
                rtol=rtol, atol=atol, max_step=None, tau_end=2.0)
        for rtol, atol in ((1.0e-7, 1.0e-9), (1.0e-9, 1.0e-11), (1.0e-11, 1.0e-13))
    ]
    output_sampling = [
        execute("output_sampling_refinement", n=8, box=8.0,
                n_output=points, max_step=0.0025)
        for points in (11, 21, 41)
    ]
    ensemble = [
        execute("classical_phase_sensitivity", n=8, box=8.0,
                seed=20261201 + index, max_step=0.005)
        for index in range(8)
    ]

    def valid(items: list[dict[str, Any] | None]) -> list[dict[str, Any]]:
        return [item for item in items if item is not None]

    spatial_valid = valid(spatial)
    volume_valid = valid(volume)
    timestep_valid = valid(timestep)
    tolerance_valid = valid(tolerance)
    sampling_valid = valid(output_sampling)
    ensemble_valid = valid(ensemble)

    spatial_pairs = _pairwise_comparisons(spatial_valid, label="fixed_box_spatial_grid")
    timestep_pairs = _pairwise_comparisons(timestep_valid, label="maximum_internal_step")
    tolerance_pairs = _pairwise_comparisons(tolerance_valid, label="solver_tolerance")
    volume_pairs = _pairwise_comparisons(
        volume_valid,
        label="fixed_dx_periodic_replication",
        threshold=VOLUME_REPLICATION_THRESHOLD,
    )

    spatial_order_estimates: list[dict[str, Any]] = []
    for offset in range(max(0, len(spatial_valid) - 2)):
        coarse, middle, fine = spatial_valid[offset:offset + 3]
        h0 = coarse["dx_over_mu_inverse"]
        h1 = middle["dx_over_mu_inverse"]
        h2 = fine["dx_over_mu_inverse"]
        order_map: dict[str, float | None] = {}
        for key in DIAGNOSTIC_KEYS:
            q0 = coarse["_histories"][key]
            q1 = middle["_histories"][key]
            q2 = fine["_histories"][key]
            common_scale = max(
                float(np.max(np.abs(q0))),
                float(np.max(np.abs(q1))),
                float(np.max(np.abs(q2))),
                1.0e-10,
            )
            d01 = float(np.max(np.abs(q0 - q1))) / common_scale
            d12 = float(np.max(np.abs(q1 - q2))) / common_scale
            order_map[key] = _observed_power_order(h0, h1, h2, d01, d12)
        spatial_order_estimates.append({
            "grid_sizes": [coarse["grid_size"], middle["grid_size"], fine["grid_size"]],
            "dx_over_mu_inverse": [h0, h1, h2],
            "observed_order_from_adjacent_differences": order_map,
        })

    sampling_summary = []
    if sampling_valid:
        finest = sampling_valid[-1]
        for profile in sampling_valid:
            sampling_summary.append({
                "n_output_points": profile["n_output_points"],
                "integrated_continuity_residual_relative": profile[
                    "integrated_continuity_residual_relative"
                ],
                "max_abs_sampled_continuity_residual_relative": profile[
                    "max_abs_sampled_continuity_residual_relative"
                ],
                "relative_change_in_integrated_residual_vs_finest": (
                    _relative_linf_scalar(
                        finest["integrated_continuity_residual_relative"],
                        profile["integrated_continuity_residual_relative"],
                    )
                ),
            })

    ensemble_summary: dict[str, Any] = {
        "members_requested": 8,
        "members_completed": len(ensemble_valid),
        "phase_seed_start": 20261201,
        "phase_seed_end": 20261208,
        "phase_distribution": "independent_uniform_fourier_phases",
        "physical_quantum_ensemble": False,
        "ensemble_convergence_demonstrated": False,
        "final_diagnostics": {},
    }
    if ensemble_valid:
        for key in FINAL_KEYS:
            values = np.asarray(
                [item["final_diagnostics"][key] for item in ensemble_valid],
                dtype=float,
            )
            mean = float(np.mean(values))
            std = float(np.std(values, ddof=1)) if values.size > 1 else 0.0
            sem = std / math.sqrt(values.size) if values.size > 0 else 0.0
            half_mean = float(np.mean(values[: max(1, values.size // 2)]))
            ensemble_summary["final_diagnostics"][key] = {
                "sample_mean": mean,
                "sample_standard_deviation": std,
                "standard_error_of_mean": float(sem),
                "first_half_to_full_mean_shift_in_sample_std": float(
                    abs(half_mean - mean) / max(std, 1.0e-10)
                ),
            }

    all_profiles = (
        spatial_valid + volume_valid + timestep_valid
        + tolerance_valid + sampling_valid + ensemble_valid
    )
    spatial_all_pairs_pass = _ladder_passes(
        spatial_valid,
        spatial_pairs,
        expected_profile_count=len(SPATIAL_GRID_SIZES),
    )
    spatial_finest_two_pairs_pass = bool(
        len(spatial_pairs) >= 2
        and all(item["within_declared_threshold"] for item in spatial_pairs[-2:])
    )
    finest_order_map = (
        spatial_order_estimates[-1]["observed_order_from_adjacent_differences"]
        if spatial_order_estimates else {}
    )
    finest_order_available = bool(
        finest_order_map
        and all(
            isinstance(value, (int, float))
            and np.isfinite(value) and value > 0.0
            for value in finest_order_map.values()
        )
    )
    spatial_finest_three_pairs_pass = bool(
        len(spatial_pairs) >= SPATIAL_FINE_PAIR_COUNT
        and all(
            item["within_declared_threshold"]
            for item in spatial_pairs[-SPATIAL_FINE_PAIR_COUNT:]
        )
    )
    spatial_asymptotic_refinement_supported = _spatial_asymptotic_refinement_supported(
        spatial_valid,
        spatial_pairs,
        spatial_order_estimates,
        expected_profile_count=len(SPATIAL_GRID_SIZES),
    )
    volume_replication_pass = _ladder_passes(
        volume_valid, volume_pairs, expected_profile_count=5
    )
    timestep_refinement_pass = _ladder_passes(
        timestep_valid, timestep_pairs, expected_profile_count=3
    )
    tolerance_control_exercised = _solver_tolerance_control_exercised(tolerance_valid)
    tolerance_refinement_pass = bool(
        tolerance_control_exercised
        and _ladder_passes(tolerance_valid, tolerance_pairs, expected_profile_count=3)
    )
    all_numerical_checks_passed = bool(
        spatial_asymptotic_refinement_supported
        and volume_replication_pass
        and timestep_refinement_pass
        and tolerance_refinement_pass
    )
    integration_success = len(failures) == 0
    report = {
        "schema": "ptum.twofield_classical_lattice_convergence",
        "schema_version": 2,
        "success": integration_success,
        "integration_success": integration_success,
        "all_fine_grid_numerical_checks_passed": all_numerical_checks_passed,
        "audit_outcome": (
            "FINE_GRID_NUMERICAL_CHECKS_PASSED_COARSE_SPATIAL_PAIRS_REMAIN_UNDERRESOLVED_NO_CONTINUUM_CLAIM"
            if all_numerical_checks_passed
            else "COMPLETED_WITH_UNRESOLVED_NUMERICAL_CHECKS"
            if integration_success
            else "INTEGRATION_FAILURES_PRESENT"
        ),
        "method": "finite_cutoff_classical_two_real_scalar_lattice",
        "background": "spatially_flat_FRW_with_volume_averaged_scalar_source",
        "tau_start": 0.0,
        "tau_end": 0.02,
        "mode_period_over_mu": 4.0,
        "max_rhs_evaluations_per_run": int(max_rhs_evaluations),
        "relative_change_threshold": RELATIVE_CHANGE_THRESHOLD,
        "volume_replication_threshold": VOLUME_REPLICATION_THRESHOLD,
        "spatial_refinement": {
            "profiles": [_public_profile(item) for item in spatial_valid],
            "adjacent_comparisons": spatial_pairs,
            "observed_order_estimates_from_adjacent_differences": spatial_order_estimates,
            "within_declared_2pct_threshold": spatial_all_pairs_pass,
            "finest_adjacent_pair_within_2pct_threshold": bool(
                len(spatial_pairs) > 0 and spatial_pairs[-1]["within_declared_threshold"]
            ),
            "finest_two_adjacent_pairs_within_2pct_threshold": spatial_finest_two_pairs_pass,
            "finest_three_adjacent_pairs_within_2pct_threshold": spatial_finest_three_pairs_pass,
            "finest_triplet_observed_orders_all_positive_and_available": finest_order_available,
            "asymptotic_refinement_supported_on_finest_triplet": spatial_asymptotic_refinement_supported,
            "requested_grid_sizes": list(SPATIAL_GRID_SIZES),
            "output_points_per_profile": SPATIAL_OUTPUT_POINTS,
            "internal_dense_output_retained": SPATIAL_RECORD_INTERNAL_STEPS,
            "temporal_sampling_controlled_separately": True,
            "finest_refinement_grid_sizes": (
                list(SPATIAL_GRID_SIZES[-SPATIAL_FINE_PAIR_COUNT:])
                if len(spatial_valid) == len(SPATIAL_GRID_SIZES) else []
            ),
            "coarse_adjacent_pairs_not_within_2pct_threshold_count": sum(
                not item["within_declared_threshold"]
                for item in spatial_pairs[:-SPATIAL_FINE_PAIR_COUNT]
            ),
            "continuum_limit_demonstrated": False,
        },
        "periodic_volume_replication": {
            "profiles": [_public_profile(item) for item in volume_valid],
            "adjacent_comparisons": volume_pairs,
            "periodic_replication_invariance_passed": volume_replication_pass,
            "statistical_finite_volume_convergence_demonstrated": False,
        },
        "maximum_internal_step_refinement": {
            "profiles": [_public_profile(item) for item in timestep_valid],
            "adjacent_comparisons": timestep_pairs,
            "within_declared_2pct_threshold": timestep_refinement_pass,
        },
        "solver_tolerance_refinement": {
            "profiles": [_public_profile(item) for item in tolerance_valid],
            "adjacent_comparisons": tolerance_pairs,
            "tau_end_over_mu": 2.0,
            "control_exercised": tolerance_control_exercised,
            "within_declared_2pct_threshold": tolerance_refinement_pass,
        },
        "output_sampling_refinement": {
            "profiles": sampling_summary,
            "output_sampling_is_not_internal_step_convergence": True,
        },
        "classical_phase_ensemble_sensitivity": ensemble_summary,
        "run_count_unique": len(cache),
        "cache_hits": cache_hits,
        "completed_profile_count": len(all_profiles),
        "failures": failures,
        "claim_boundary": {
            "quantum_vacuum_seeded": False,
            "vacuum_renormalized": False,
            "vacuum_subtraction_applied": False,
            "counterterms_applied": False,
            "metric_perturbations_included": False,
            "anisotropic_stress_backreaction_included": False,
            "sm_sector_included": False,
            "continuum_limit_demonstrated": False,
            "physical_quantum_prediction": False,
            "physical_ensemble_convergence_demonstrated": False,
            "periodic_volume_replication_is_not_statistical_convergence": True,
            "classical_numerical_method_audit_only": True,
            "internal_accepted_steps_recorded_for_step_and_tolerance_controls": True,
            "internal_accepted_steps_recorded_for_spatial_profiles": SPATIAL_RECORD_INTERNAL_STEPS,
            "spatial_profile_temporal_sampling_refined_separately": True,
        },
    }
    json.dumps(report, allow_nan=False)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ptum_twofield_lattice_convergence.json"),
    )
    parser.add_argument("--max-rhs-evaluations", type=int, default=200_000)
    args = parser.parse_args()
    report = build_twofield_lattice_convergence_report(
        max_rhs_evaluations=args.max_rhs_evaluations
    )
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    if not report["integration_success"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
