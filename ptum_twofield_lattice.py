#!/usr/bin/env python3
"""Two-field inhomogeneous classical PTUM lattice on a volume-averaged FRW metric.

This solver evolves both real scalar fields Phi(x,t) and psi(x,t), their
nonlinear local interaction, periodic spatial gradients, and the scale factor.
The Friedmann source is the spatial average of the scalar stress tensor.

The metric is constrained to spatially flat FRW: metric perturbations,
anisotropic-stress backreaction, SM fields, and quantum commutators are not
evolved. Initial fields are caller-supplied classical configurations. No
vacuum subtraction, counterterms, or continuum renormalization are applied.
This is therefore a finite-cutoff classical nonlinear solver, not a quantum
waterfall prediction.

Natural units are used. tau=mu*t and comoving coordinates are measured in
mu^{-1}. The periodic finite-difference Laplacian and forward-gradient
quadratic form are a matched pair under discrete integration by parts.
"""
from __future__ import annotations

from typing import Iterable

import numpy as np
from scipy.integrate import solve_ivp

from ptum_lattice_waterfall import (
    COAREA_WALL_WIDTH_IN_CELLS,
    _wall_area_density_coarea_over_mu,
    periodic_laplacian_and_gradient_energy,
)
from ptum_task1_simulation import (
    M_PL,
    PTUMParameters,
    dveff_dphi,
    meff_sq_psi,
    veff_phi,
)


def _cubic_field(name: str, values: Iterable[float] | np.ndarray) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 3 or min(array.shape) < 4:
        raise ValueError(f"{name} must be a 3-D array with at least four cells per axis")
    if len(set(array.shape)) != 1:
        raise ValueError(f"{name} must be cubic")
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values")
    return array


def run_twofield_lattice_waterfall(
    params: PTUMParameters,
    *,
    Phi_initial: Iterable[float] | np.ndarray,
    Phi_dot_initial: Iterable[float] | np.ndarray,
    psi_initial: Iterable[float] | np.ndarray,
    psi_dot_initial: Iterable[float] | np.ndarray,
    box_size_over_mu: float,
    tau_span: tuple[float, float],
    n_output_points: int = 101,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-11,
    max_rhs_evaluations: int | None = 500_000,
    max_step: float | None = None,
    record_internal_steps: bool = False,
    bias_over_mu3: float | object = 0.0,
) -> dict[str, object]:
    """Evolve both Phi and psi as inhomogeneous real fields on a periodic 3-D grid.

    The action density is
      L = 1/2 (dPhi)^2 + 1/2 (dpsi)^2 - V_phi(Phi)
          - 1/2 m_eff^2(Phi) psi^2 - lambda_psi psi^4/4 + epsilon psi.

    ``epsilon`` is the Z2-breaking linear tilt, supplied as
    ``bias_over_mu3 = epsilon/mu^3`` and zero by default, so every existing
    caller keeps the symmetric potential. It enters both the psi force and the
    energy density, so the scale factor responds to it consistently. A callable
    is also accepted and is evaluated at the current tau, which allows the bias
    to be switched on after the network has formed.
    Both field equations follow by variation of this same action. The scale
    factor is sourced by the volume-averaged rho and isotropic pressure.
    This is a classical scalar truncation on an unperturbed FRW metric.
    """
    phi0 = _cubic_field("Phi_initial", Phi_initial)
    phi_dot0 = _cubic_field("Phi_dot_initial", Phi_dot_initial)
    psi0_field = _cubic_field("psi_initial", psi_initial)
    psi_dot0 = _cubic_field("psi_dot_initial", psi_dot_initial)
    if not (
        phi0.shape == phi_dot0.shape == psi0_field.shape == psi_dot0.shape
    ):
        raise ValueError("all four initial field arrays must have identical cubic shapes")

    mu = float(params.mu)
    psi_scale = float(params.psi_0)
    phi_scale = float(params.Phi_c)
    if (
        not np.isfinite(mu) or mu <= 0.0
        or not np.isfinite(psi_scale) or psi_scale <= 0.0
        or not np.isfinite(phi_scale) or phi_scale <= 0.0
    ):
        raise ValueError("PTUM mass and field scales must be finite and positive")
    if (
        not np.isfinite(params.lambda_psi) or params.lambda_psi <= 0.0
        or not np.isfinite(params.E_th) or params.E_th <= 0.0
        or not np.isfinite(params.V0) or params.V0 <= 0.0
    ):
        raise ValueError("quartic coupling, threshold, and V0 must be positive")

    box_length = float(box_size_over_mu)
    if not np.isfinite(box_length) or box_length <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    try:
        span = tuple(float(value) for value in tau_span)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("tau_span must contain two finite increasing values") from exc
    if len(span) != 2 or not np.all(np.isfinite(span)) or span[1] <= span[0]:
        raise ValueError("tau_span must contain two finite increasing values")
    if (
        isinstance(n_output_points, (bool, np.bool_))
        or int(n_output_points) != n_output_points
        or n_output_points < 3
    ):
        raise ValueError("n_output_points must be an integer >= 3")
    if not np.isfinite(rtol) or rtol <= 0.0 or not np.isfinite(atol) or atol <= 0.0:
        raise ValueError("solver tolerances must be finite and positive")
    if max_step is not None:
        if isinstance(max_step, (bool, np.bool_)):
            raise ValueError("max_step must be finite and positive when supplied")
        try:
            max_step = float(max_step)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("max_step must be finite and positive when supplied") from exc
        if not np.isfinite(max_step) or max_step <= 0.0:
            raise ValueError("max_step must be finite and positive when supplied")
    if not isinstance(record_internal_steps, (bool, np.bool_)):
        raise ValueError("record_internal_steps must be boolean")
    mu_cubed = float(params.mu) ** 3
    if callable(bias_over_mu3):
        bias_profile = bias_over_mu3

        def bias_epsilon_at(tau: float) -> float:
            value = float(bias_profile(float(tau)))
            if not np.isfinite(value):
                raise ValueError("bias_over_mu3 callable returned a non-finite value")
            return value * mu_cubed

    else:
        try:
            bias_constant = float(bias_over_mu3)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(
                "bias_over_mu3 must be a finite number or a callable"
            ) from exc
        if not np.isfinite(bias_constant):
            raise ValueError("bias_over_mu3 must be a finite number or a callable")
        bias_constant *= mu_cubed

        def bias_epsilon_at(_tau: float) -> float:
            return bias_constant
    if max_rhs_evaluations is not None and (
        isinstance(max_rhs_evaluations, (bool, np.bool_))
        or int(max_rhs_evaluations) != max_rhs_evaluations
        or max_rhs_evaluations < 1
    ):
        raise ValueError("max_rhs_evaluations must be a positive integer or None")

    shape = phi0.shape
    n_cells = phi0.size
    dx = box_length / shape[0]
    rho_scale = mu**2 * psi_scale**2
    phi_kinetic_coefficient = (phi_scale / psi_scale) ** 2
    # epsilon psi with psi = psi_scale s, measured in rho_scale = mu^2 psi_scale^2
    bias_normalization = float(params.mu) ** 2 * psi_scale
    phi_psi_force_coefficient = (
        params.m_psi**2 * params.alpha
        / (params.lambda_psi * params.E_th**2)
    )
    hubble_prefactor = psi_scale / (np.sqrt(3.0) * M_PL)
    if not np.isfinite(rho_scale) or rho_scale <= 0.0:
        raise ValueError("the two-field lattice energy scale must be finite and positive")

    def unpack(state: np.ndarray):
        x = state[:n_cells].reshape(shape)
        u = state[n_cells:2 * n_cells].reshape(shape)
        s = state[2 * n_cells:3 * n_cells].reshape(shape)
        v = state[3 * n_cells:4 * n_cells].reshape(shape)
        log_a = float(state[-1])
        return x, u, s, v, log_a

    def energy_pressure(
        x: np.ndarray,
        u: np.ndarray,
        s: np.ndarray,
        v: np.ndarray,
        log_a: float,
        bias_force: float = 0.0,
    ) -> tuple[float, float, float, float, np.ndarray]:
        if not np.isfinite(log_a):
            raise ValueError("the logarithmic scale factor became non-finite")
        scale_factor = float(np.exp(log_a))
        if not np.isfinite(scale_factor) or scale_factor <= 0.0:
            raise ValueError("the scale factor became non-finite or non-positive")
        inverse_a2 = 1.0 / scale_factor**2
        phi = phi_scale * x
        eta = np.asarray(meff_sq_psi(phi, params), dtype=float) / mu**2
        _, grad_x_sq = periodic_laplacian_and_gradient_energy(x, dx)
        _, grad_s_sq = periodic_laplacian_and_gradient_energy(s, dx)
        grad_x_mean = float(np.mean(grad_x_sq))
        grad_s_mean = float(np.mean(grad_s_sq))
        potential_phi = float(np.mean(veff_phi(phi, params)) / rho_scale)

        rho_phi = (
            0.5 * phi_kinetic_coefficient
            * (float(np.mean(u**2)) + inverse_a2 * grad_x_mean)
            + potential_phi
        )
        pressure_phi = (
            0.5 * phi_kinetic_coefficient * float(np.mean(u**2))
            - phi_kinetic_coefficient * inverse_a2 * grad_x_mean / 6.0
            - potential_phi
        )
        rho_psi = float(np.mean(
            0.5 * v**2 + 0.5 * inverse_a2 * grad_s_sq
            + 0.5 * eta * s**2 + 0.25 * s**4 - bias_force * s
        ))
        pressure_psi = float(np.mean(
            0.5 * v**2 - inverse_a2 * grad_s_sq / 6.0
            - 0.5 * eta * s**2 - 0.25 * s**4 + bias_force * s
        ))
        return (
            rho_phi + rho_psi,
            pressure_phi + pressure_psi,
            grad_x_mean,
            grad_s_mean,
            eta,
        )

    x0 = phi0 / phi_scale
    u0 = phi_dot0 / (mu * phi_scale)
    s0 = psi0_field / psi_scale
    v0 = psi_dot0 / (mu * psi_scale)
    initial_state = np.concatenate((
        x0.ravel(), u0.ravel(), s0.ravel(), v0.ravel(), np.asarray([0.0])
    ))
    tau_eval = np.linspace(span[0], span[1], int(n_output_points))
    rhs_evaluations = 0

    def rhs(_tau: float, state: np.ndarray) -> np.ndarray:
        nonlocal rhs_evaluations
        rhs_evaluations += 1
        if max_rhs_evaluations is not None and rhs_evaluations > max_rhs_evaluations:
            raise RuntimeError(
                f"two-field lattice RHS evaluation budget exceeded: {max_rhs_evaluations}"
            )
        x, u, s, v, log_a = unpack(state)
        bias_force = bias_epsilon_at(_tau) / bias_normalization
        rho_norm, _pressure_norm, _gx, _gs, eta = energy_pressure(
            x, u, s, v, log_a, bias_force
        )
        if not np.isfinite(rho_norm) or rho_norm <= 0.0:
            raise ValueError("two-field lattice reached non-positive total energy")
        h = hubble_prefactor * np.sqrt(rho_norm)
        scale_factor = float(np.exp(log_a))
        inverse_a2 = 1.0 / scale_factor**2
        lap_x, _ = periodic_laplacian_and_gradient_energy(x, dx)
        lap_s, _ = periodic_laplacian_and_gradient_energy(s, dx)
        phi = phi_scale * x
        phi_acceleration = (
            inverse_a2 * lap_x
            - 3.0 * h * u
            - np.asarray(dveff_dphi(phi, params), dtype=float)
            / (mu**2 * phi_scale)
            - phi_psi_force_coefficient * x * s**2
        )
        psi_acceleration = (
            inverse_a2 * lap_s - 3.0 * h * v - eta * s - s**3 + bias_force
        )
        return np.concatenate((
            u.ravel(),
            phi_acceleration.ravel(),
            v.ravel(),
            psi_acceleration.ravel(),
            np.asarray([h]),
        ))

    solver_options = {
        "method": "DOP853",
        "rtol": float(rtol),
        "atol": float(atol),
        "max_step": np.inf if max_step is None else float(max_step),
    }
    if record_internal_steps:
        solution = solve_ivp(
            rhs, span, initial_state, dense_output=True, **solver_options
        )
        if not solution.success or solution.sol is None:
            raise RuntimeError(f"two-field lattice integration failed: {solution.message}")
        sampled_state = np.asarray(solution.sol(tau_eval), dtype=float)
        internal_step_sizes = np.diff(np.asarray(solution.t, dtype=float))
    else:
        solution = solve_ivp(
            rhs, span, initial_state, t_eval=tau_eval, **solver_options
        )
        sampled_state = np.asarray(solution.y, dtype=float)
        internal_step_sizes = np.empty(0, dtype=float)
    if not solution.success or sampled_state.shape[1] != len(tau_eval):
        raise RuntimeError(f"two-field lattice integration failed: {solution.message}")

    n_times = len(tau_eval)
    x_history = sampled_state[:n_cells].T.reshape((n_times,) + shape)
    u_history = sampled_state[n_cells:2 * n_cells].T.reshape((n_times,) + shape)
    s_history = sampled_state[2 * n_cells:3 * n_cells].T.reshape((n_times,) + shape)
    v_history = sampled_state[3 * n_cells:4 * n_cells].T.reshape((n_times,) + shape)
    log_a_history = sampled_state[-1]
    scale_factor_history = np.exp(log_a_history)

    rho_history = np.empty(n_times)
    pressure_history = np.empty(n_times)
    hubble_history = np.empty(n_times)
    phi_gradient_history = np.empty(n_times)
    psi_gradient_history = np.empty(n_times)
    wall_area_history = np.empty(n_times)
    phi_mean_history = np.empty(n_times)
    phi_variance_history = np.empty(n_times)
    psi_mean_history = np.empty(n_times)
    psi_variance_history = np.empty(n_times)
    rhs_balance_relative_history = np.empty(n_times)

    for index in range(n_times):
        x = x_history[index]
        u = u_history[index]
        s = s_history[index]
        v = v_history[index]
        log_a = float(log_a_history[index])
        rho_norm, pressure_norm, grad_x_mean, grad_s_mean, eta = energy_pressure(
            x, u, s, v, log_a, bias_epsilon_at(float(tau_eval[index])) / bias_normalization
        )
        if not np.isfinite(rho_norm) or rho_norm <= 0.0:
            raise ValueError("non-positive two-field lattice energy in output history")
        h = hubble_prefactor * np.sqrt(rho_norm)
        scale_factor = float(scale_factor_history[index])
        inverse_a2 = 1.0 / scale_factor**2
        phi = phi_scale * x
        lap_x, _ = periodic_laplacian_and_gradient_energy(x, dx)
        lap_s, _ = periodic_laplacian_and_gradient_energy(s, dx)
        phi_acceleration = (
            inverse_a2 * lap_x
            - 3.0 * h * u
            - np.asarray(dveff_dphi(phi, params), dtype=float)
            / (mu**2 * phi_scale)
            - phi_psi_force_coefficient * x * s**2
        )
        psi_acceleration = inverse_a2 * lap_s - 3.0 * h * v - eta * s - s**3

        grad_dot_x = 0.0
        grad_dot_s = 0.0
        for axis in range(3):
            grad_x = np.roll(x, -1, axis=axis) - x
            grad_u = np.roll(u, -1, axis=axis) - u
            grad_s = np.roll(s, -1, axis=axis) - s
            grad_v = np.roll(v, -1, axis=axis) - v
            grad_dot_x += float(np.mean(grad_x * grad_u) / dx**2)
            grad_dot_s += float(np.mean(grad_s * grad_v) / dx**2)

        potential_phi_derivative = (
            np.asarray(dveff_dphi(phi, params), dtype=float)
            * phi_scale / rho_scale
        )
        eta_x = (
            2.0 * params.m_psi**2 * params.alpha * phi_scale**2 * x
            / (mu**2 * params.E_th**2)
        )
        rho_derivative = (
            phi_kinetic_coefficient * float(np.mean(u * phi_acceleration))
            + float(np.mean(potential_phi_derivative * u))
            + float(np.mean(v * psi_acceleration))
            + phi_kinetic_coefficient * grad_dot_x * inverse_a2
            + grad_dot_s * inverse_a2
            - h * (
                phi_kinetic_coefficient * grad_x_mean + grad_s_mean
            ) * inverse_a2
            + 0.5 * float(np.mean(eta_x * u * s**2))
            + float(np.mean(eta * s * v))
            + float(np.mean(s**3 * v))
        )
        rhs_balance = rho_derivative + 3.0 * h * (rho_norm + pressure_norm)
        rhs_balance_relative_history[index] = (
            abs(rhs_balance) / max(abs(rho_norm), np.finfo(float).tiny)
        )

        rho_history[index] = rho_norm * rho_scale
        pressure_history[index] = pressure_norm * rho_scale
        hubble_history[index] = mu * h
        phi_gradient_history[index] = (
            0.5 * rho_scale * phi_kinetic_coefficient
            * grad_x_mean * inverse_a2
        )
        psi_gradient_history[index] = 0.5 * rho_scale * grad_s_mean * inverse_a2
        phi_physical = phi
        psi_physical = psi_scale * s
        phi_mean_history[index] = float(np.mean(phi_physical))
        phi_variance_history[index] = float(np.var(phi_physical))
        psi_mean_history[index] = float(np.mean(psi_physical))
        psi_variance_history[index] = float(np.var(psi_physical))
        wall_area_history[index] = _wall_area_density_coarea_over_mu(
            s, dx, scale_factor,
            width_in_cells=COAREA_WALL_WIDTH_IN_CELLS,
        )

    rho_norm_history = rho_history / rho_scale
    pressure_norm_history = pressure_history / rho_scale
    hubble_over_mu_history = hubble_history / mu
    continuity_residual = (
        np.gradient(rho_norm_history, tau_eval, edge_order=2)
        + 3.0 * hubble_over_mu_history
        * (rho_norm_history + pressure_norm_history)
    )
    continuity_relative = np.abs(continuity_residual) / np.maximum(
        np.abs(rho_norm_history), np.finfo(float).tiny
    )
    continuity_source = 3.0 * hubble_over_mu_history * (
        rho_norm_history + pressure_norm_history
    )
    integrated_continuity_residual = (
        float(rho_norm_history[-1] - rho_norm_history[0])
        + float(np.sum(
            0.5 * (continuity_source[1:] + continuity_source[:-1])
            * np.diff(tau_eval)
        ))
    )
    integrated_continuity_scale = max(
        abs(float(rho_norm_history[0])),
        abs(float(rho_norm_history[-1])),
        np.finfo(float).tiny,
    )
    integrated_continuity_relative = (
        abs(integrated_continuity_residual) / integrated_continuity_scale
    )

    return {
        "success": True,
        "method": "periodic_3d_two_real_scalar_classical_lattice",
        "tau": tau_eval,
        "scale_factor": scale_factor_history,
        "Phi": phi_scale * x_history,
        "Phi_dot": mu * phi_scale * u_history,
        "psi": psi_scale * s_history,
        "psi_dot": mu * psi_scale * v_history,
        "H": hubble_history,
        "H_over_mu": hubble_over_mu_history,
        "rho_total": rho_history,
        "pressure_total": pressure_history,
        "Phi_gradient_energy_density": phi_gradient_history,
        "psi_gradient_energy_density": psi_gradient_history,
        "Phi_mean": phi_mean_history,
        "Phi_variance": phi_variance_history,
        "psi_mean": psi_mean_history,
        "psi_variance": psi_variance_history,
        "wall_area_density_over_mu": wall_area_history,
        "wall_area_method": "gaussian_delta_sequence_coarea_local_gradient_width",
        "wall_area_delta_width_in_cells": COAREA_WALL_WIDTH_IN_CELLS,
        "continuity_residual_relative": continuity_relative,
        "max_abs_continuity_residual_relative": float(np.max(continuity_relative)),
        "integrated_continuity_residual_normalized": integrated_continuity_residual,
        "integrated_continuity_residual_relative": integrated_continuity_relative,
        "rhs_energy_balance_residual_relative": rhs_balance_relative_history,
        "max_abs_rhs_energy_balance_residual_relative": float(
            np.max(rhs_balance_relative_history)
        ),
        "grid_shape": list(shape),
        "box_size_over_mu": box_length,
        "dx_over_mu_inverse": dx,
        "rhs_evaluations": rhs_evaluations,
        "rtol": float(rtol),
        "atol": float(atol),
        "max_step_over_mu": None if max_step is None else float(max_step),
        "record_internal_steps": bool(record_internal_steps),
        "accepted_step_count": (
            int(internal_step_sizes.size) if record_internal_steps else None
        ),
        "max_accepted_step_over_mu": (
            float(np.max(internal_step_sizes))
            if record_internal_steps and internal_step_sizes.size else None
        ),
        "spatially_inhomogeneous_Phi_evolved": True,
        "spatially_inhomogeneous_psi_evolved": True,
        "volume_averaged_FRW_source": True,
        "metric_perturbations_included": False,
        "anisotropic_stress_backreaction_included": False,
        "backreaction_included": True,
        "nonlinear_mode_coupling_included": True,
        "classical_rescattering_included": True,
        "quantum_vacuum_seeded": False,
        "vacuum_renormalized": False,
        "vacuum_subtraction_applied": False,
        "counterterms_applied": False,
        "continuum_limit_demonstrated": False,
        "sm_sector_included": False,
        "initial_seed_interpretation": "caller_supplied_classical_two_field_configuration",
        "time_integrated_energy_conservation_measured": True,
        "time_integrated_energy_conservation_demonstrated": False,
    }
