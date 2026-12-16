#!/usr/bin/env python3
"""Post-spinodal background and the occupation it produces (Gate 5, step 4).

Step 3 ended on a negative result: on a ``psi = 0`` background the effective mass
is negative from the threshold onward, the adiabatic basis does not exist, and
``n_k >> 1`` cannot be demonstrated. This module supplies what was missing - a
background in which the waterfall field actually rolls into the broken phase -
and then measures the occupation against the post-transition adiabatic basis.

The background is the self-consistent homogeneous system already integrated by
:func:`ptum_task1_simulation.run_simulation`: Phi, psi, their velocities and the
scale factor, with psi's energy sourcing the expansion and the interaction term
acting back on Phi. It is the 0+1-dimensional (homogeneous) limit, so it carries
no gradients, no rescattering and no fragmentation. That limit is enough to
define a post-transition vacuum and therefore enough to test the classicality
condition; it is not enough to produce a spectrum, and the difference matters
below.

Two features of the result have to be reported together
------------------------------------------------------
At the *first closure* of the band - the first time after the spinodal era when
``Omega^2 > 0`` for every tracked mode - the occupation is large,
``n_k ~ 10^2 ... 10^7`` for ``k <~ 0.6 mu``, and the energy carried by those modes
is a fraction ``3e-6 ... 2.4e-4`` of the total. Both statements are needed: a
large occupation that also carried a large energy would invalidate the linear
treatment that produced it.

Evolving further is not meaningful. The homogeneous ``psi_bar`` oscillates
through the unstable point, so the band re-opens twice per period and the
amplification restarts indefinitely; the implied mode energy then exceeds the
total energy of the background. That is an artefact of imposing homogeneity - a
real field fragments and its volume average does not sweep through zero - and it
is the quantitative reason the next step must be a three-dimensional nonlinear
run rather than a longer linear one.

The magnitude of ``n_k`` is exponentially sensitive to the trajectory: moving the
start point from ``1.001 Phi_c`` to ``1.003 Phi_c`` changes ``n(0.3 mu)`` by more
than an order of magnitude. The inequality ``n_k >> 1`` survives that variation;
the number does not, and is not quoted as a prediction.
"""
from __future__ import annotations

import numpy as np

from ptum_inflation_background import state_at_field_value
from ptum_mode_occupation import occupation_history
from ptum_task1_simulation import (
    M_PL,
    PTUMParameters,
    InitialConditions,
    meff_sq_psi,
    psi_minimum_squared,
    run_simulation,
)


def build_postspinodal_background(
    params: PTUMParameters,
    *,
    phi_over_phi_c: float = 1.003,
    psi_seed_over_psi0: float = 1.0e-3,
    tau_end_mu: float = 80.0,
    n_points: int = 1201,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-13,
) -> dict[str, object]:
    """Integrate the homogeneous two-field background through the waterfall.

    The initial fuel-field velocity comes from the same slow-roll attractor used
    by :func:`ptum_waterfall_modes.build_waterfall_background`, so this background
    and the earlier ones differ only in carrying psi self-consistently.

    ``psi`` starts at ``psi_seed_over_psi0`` times its nominal scale with zero
    velocity. The seed decides *when* the roll begins and nothing else: the
    trajectory is then fixed by the potential, and the minimum it rolls to is
    ``sqrt(-m_eff^2/lambda_psi)``, not the seed. An exactly zero seed would sit on
    the unstable point forever, which is why a seed is required at all and why it
    is documented rather than hidden.

    The returned ``mode_background`` is ready for
    :func:`ptum_mode_occupation.occupation_history`. Its
    ``effective_mass_sq_over_mu2`` field carries the *fluctuation* mass
    ``m_eff^2(Phi) + 3 lambda psi_bar^2`` - the mass of a perturbation about the
    rolling background, not the mass of the background field itself.
    """
    start = float(phi_over_phi_c)
    if not np.isfinite(start) or start <= 0.0:
        raise ValueError("phi_over_phi_c must be finite and positive")
    seed = float(psi_seed_over_psi0)
    if not np.isfinite(seed) or seed <= 0.0:
        raise ValueError("psi_seed_over_psi0 must be finite and positive")
    end = float(tau_end_mu)
    if not np.isfinite(end) or end <= 0.0:
        raise ValueError("tau_end_mu must be finite and positive")
    count = int(n_points)
    if count < 33:
        raise ValueError("n_points must be at least 33")

    mu = float(params.mu)
    psi_scale = float(params.psi_0)
    x_target = start * float(params.Phi_c) / M_PL
    state = state_at_field_value(params.lambda_phi, x_target, V0=params.V0)
    initial = InitialConditions(
        Phi=start * float(params.Phi_c),
        Phi_dot=float(state["Phi_dot"]),
        psi=seed * psi_scale,
        psi_dot=0.0,
    )
    tau_output = np.linspace(0.0, end, count)
    result = run_simulation(
        params,
        initial,
        t_span=(0.0, end / mu),
        t_eval=tau_output / mu,
        rtol=rtol,
        atol=atol,
    )
    if not result["success"]:
        raise RuntimeError("homogeneous post-spinodal background integration failed")

    tau = np.asarray(result["t"], dtype=float) * mu
    hubble = np.asarray(result["H"], dtype=float) / mu
    phi = np.asarray(result["Phi"], dtype=float)
    psi = np.asarray(result["psi"], dtype=float)
    psi_dot = np.asarray(result["psi_dot"], dtype=float)
    rho_total = np.asarray(result["rho_total"], dtype=float)

    # a(tau) from H: the solver returns H but not the scale factor.
    log_a = np.concatenate(
        [[0.0], np.cumsum(0.5 * (hubble[1:] + hubble[:-1]) * np.diff(tau))]
    )
    scale_factor = np.exp(log_a)

    fuel_mass_sq = np.asarray([meff_sq_psi(value, params) for value in phi]) / mu**2
    fluctuation_mass_sq = fuel_mass_sq + 3.0 * params.lambda_psi * psi**2 / mu**2
    minimum = np.asarray([np.sqrt(float(psi_minimum_squared(value, params)))
                          for value in phi]) / psi_scale

    spinodal = fluctuation_mass_sq < 0.0
    onset = float(tau[np.argmax(spinodal)]) if np.any(spinodal) else float("nan")
    mode_background = {
        "tau": tau,
        "scale_factor": scale_factor,
        "hubble_over_mu": hubble,
        "effective_mass_sq_over_mu2": fluctuation_mass_sq,
        "mass_definition": "fluctuation_about_psi_bar",
    }
    return {
        "tau": tau,
        "scale_factor": scale_factor,
        "hubble_over_mu": hubble,
        "mu_GeV": mu,
        "Phi": phi,
        "psi_bar": psi,
        "psi_bar_dot": psi_dot,
        "rho_total": rho_total,
        "fuel_mass_sq_over_mu2": fuel_mass_sq,
        "fluctuation_mass_sq_over_mu2": fluctuation_mass_sq,
        "psi_minimum_over_psi0": minimum,
        "spinodal_onset_tau": onset,
        "policy": {
            "phi_over_phi_c": start,
            "psi_seed_over_psi0": seed,
            "tau_end_mu": end,
            "n_points": count,
            "psi_seed_sets_timing_only": True,
            "homogeneous": True,
            "gradients_included": False,
            "fragmentation_included": False,
            "mode_backreaction_included": False,
        },
        "mode_background": mode_background,
        "numerics": {
            "max_continuity_residual_relative": float(
                np.max(np.abs(np.asarray(result["continuity_residual_relative"])))
            ),
            "solver_success": bool(result["success"]),
        },
        "psi_reaches_broken_phase": bool(
            abs(psi[-1]) > 0.5 * psi_scale and fluctuation_mass_sq[-1] > 0.0
        ),
    }


def postspinodal_occupation(
    background: dict[str, object],
    *,
    k_over_mu,
    initial_adiabaticity_tolerance: float = 3.0,
    final_adiabaticity_tolerance: float = 2.0,
    output_points: int = 400,
    threshold: float = 1.0,
) -> dict[str, object]:
    """Measure ``n_k`` against the post-transition basis, at first closure.

    ``first_closure`` is the first output time after the spinodal era at which
    every tracked mode has ``Omega^2 > 0``. Evaluating there rather than at the
    end of the run is deliberate: after closure the homogeneous background
    oscillates through the unstable point and the band re-opens, so a late-time
    value measures the re-entry artefact instead of the transition.

    The energy fraction is computed on the same footing and is the check that
    matters: an occupation of ``10^6`` in a band whose energy is negligible
    relative to the background is a valid linear result, whereas the same
    occupation with a comparable energy would mean the background should have
    responded.

    ``initial_adiabaticity_tolerance`` is loosened relative to the default
    because the start point sits close to the threshold, where
    ``m_eff^2`` is small and the frequency changes comparatively fast. The
    initial occupation is returned so the size of that imperfection is visible
    rather than assumed small.
    """
    mode_background = background["mode_background"]
    history = occupation_history(
        mode_background,
        k_over_mu=k_over_mu,
        output_points=output_points,
        max_initial_adiabaticity=initial_adiabaticity_tolerance,
        max_final_adiabaticity=final_adiabaticity_tolerance,
    )
    times = np.asarray(history["tau_output"], dtype=float)
    defined = np.asarray(history["defined"], dtype=bool)
    occupation = np.asarray(history["n_k"], dtype=float)
    k_values = np.asarray(history["k_over_mu"], dtype=float)
    level = float(threshold)
    if level <= 0.0:
        raise ValueError("threshold must be positive")

    complete = np.all(defined, axis=0)
    incomplete = ~complete
    if not np.any(incomplete):
        raise ValueError(
            "no spinodal interval found for the tracked modes; this background "
            "does not exhibit the transition the module is validating"
        )
    onset_index = int(np.argmax(incomplete))
    closure_candidates = np.flatnonzero(complete & (np.arange(times.size) > onset_index))
    if closure_candidates.size == 0:
        raise ValueError("the band never closes within the integrated window")
    closure_index = int(closure_candidates[0])
    closure_tau = float(times[closure_index])

    n_at_closure = occupation[:, closure_index]
    finite = np.isfinite(n_at_closure)
    if not np.any(finite):
        raise ValueError("no finite occupation at first closure")

    def band_edge(multiple: float) -> float | None:
        above = k_values[finite & (n_at_closure >= multiple * level)]
        return float(np.max(above)) if above.size else None

    scale = float(np.interp(closure_tau, np.asarray(background["tau"]), background["scale_factor"]))
    mass_sq = float(
        np.interp(
            closure_tau,
            np.asarray(background["tau"]),
            background["fluctuation_mass_sq_over_mu2"],
        )
    )
    omega = np.sqrt(np.maximum(k_values**2 / scale**2 + mass_sq, 0.0))
    mode_energy = float(
        np.trapezoid(k_values[finite] ** 2 * omega[finite] * n_at_closure[finite],
                     k_values[finite])
        / (2.0 * np.pi**2)
    ) * float(background["mu_GeV"]) ** 4
    total_energy = float(
        np.interp(closure_tau, np.asarray(background["tau"]), background["rho_total"])
    )
    fraction = mode_energy / total_energy if total_energy > 0.0 else float("nan")

    # Which modes carry the energy? The classicality criterion is about the modes
    # that dominate the dynamics, so the occupation is averaged with the same
    # spectral weight (k^2 omega) the energy integral uses, not uniformly in k.
    spectral_weight = k_values[finite] ** 2 * omega[finite]
    weight_sum = float(np.sum(spectral_weight))
    occupation_energy_weighted = float(
        np.sum(spectral_weight * n_at_closure[finite]) / weight_sum
    ) if weight_sum > 0.0 else float("nan")
    occupation_number_weighted = float(np.mean(n_at_closure[finite]))
    band_fraction_classical = float(np.mean(n_at_closure[finite] >= 1.0))

    # A mean is not a distribution. The classical-statistical question is what
    # fraction of the *energy* sits in modes that are already classical, so the
    # energy share above several thresholds is measured rather than inferred, and
    # the percentiles of the tracked grid are reported alongside.
    def energy_shares(n_values: np.ndarray, mask: np.ndarray) -> dict[str, float]:
        weight = k_values[mask] ** 2 * omega[mask] * n_values[mask]
        total = float(np.sum(weight))
        if total <= 0.0:
            return {key: float("nan") for key in ("n_gt_1", "n_gt_10", "n_gt_100")}
        return {
            f"n_gt_{int(threshold)}": float(
                np.sum(weight[n_values[mask] > threshold]) / total
            )
            for threshold in (1.0, 10.0, 100.0)
        }

    def distribution_at(index: int) -> dict[str, object]:
        values = occupation[:, index]
        local_mask = np.isfinite(values) & (values > 0.0)
        if np.count_nonzero(local_mask) < 2:
            return {"defined": False}
        local_scale = float(np.interp(
            times[index], np.asarray(background["tau"]), background["scale_factor"]
        ))
        local_mass = float(np.interp(
            times[index],
            np.asarray(background["tau"]),
            background["fluctuation_mass_sq_over_mu2"],
        ))
        local_omega = np.sqrt(
            np.maximum(k_values**2 / local_scale**2 + local_mass, 0.0)
        )
        ordered = np.sort(values[local_mask])
        weight = k_values[local_mask] ** 2 * local_omega[local_mask] * values[local_mask]
        total = float(np.sum(weight))
        shares = {
            f"n_gt_{int(threshold)}": float(
                np.sum(
                    k_values[local_mask] ** 2 * local_omega[local_mask]
                    * values[local_mask] * (values[local_mask] > threshold)
                ) / total
            )
            if total > 0.0 else float("nan")
            for threshold in (1.0, 10.0, 100.0)
        }
        return {
            "defined": True,
            "tau_over_mu": float(times[index]),
            "percentiles": {
                f"p{int(p)}": float(np.percentile(ordered, p))
                for p in (10, 25, 50, 75, 90)
            },
            "median": float(np.percentile(ordered, 50)),
            "energy_share_above": shares,
            "spectral_slope_uv": float(
                np.polyfit(
                    np.log(k_values[local_mask][-3:]),
                    np.log(weight[-3:]),
                    1,
                )[0]
            ) if np.count_nonzero(local_mask) >= 3 else float("nan"),
        }

    distribution = distribution_at(closure_index)
    stability_times = [closure_index]
    # Not `fraction`: that name already holds the mode energy fraction above, and
    # reusing it here silently overwrote it with 0.5 (caught by the energy-budget
    # test, which is why that test exists).
    for span_fraction in (0.25, 0.5):
        candidate = closure_index + int(
            round(span_fraction * (times.size - 1 - closure_index))
        )
        if candidate < times.size and candidate not in stability_times:
            stability_times.append(candidate)
    time_stability = [
        distribution_at(index) for index in stability_times
    ]

    late_n = occupation[:, -1]
    late_finite = np.isfinite(late_n)
    late_energy = 0.0
    if np.any(late_finite):
        late_scale = float(background["scale_factor"][-1])
        late_mass = float(background["fluctuation_mass_sq_over_mu2"][-1])
        late_omega = np.sqrt(np.maximum(k_values**2 / late_scale**2 + late_mass, 0.0))
        late_energy = float(
            np.trapezoid(
                k_values[late_finite] ** 2 * late_omega[late_finite] * late_n[late_finite],
                k_values[late_finite],
            )
            / (2.0 * np.pi**2)
        ) * float(background["mu_GeV"]) ** 4
    late_total = float(background["rho_total"][-1])
    late_fraction = late_energy / late_total if late_total > 0.0 else float("nan")
    growth_after_closure = float(np.nanmax(late_n / np.maximum(n_at_closure, 1e-300)))

    established = bool(np.max(n_at_closure[finite]) >= 100.0 * level)
    return {
        "k_over_mu": k_values,
        "n_k_at_closure": n_at_closure,
        "n_k_history": occupation,
        "tau_output": times,
        "defined_history": defined,
        "closure_tau": closure_tau,
        "spinodal_onset_tau": float(times[onset_index]),
        "initial_n_k_max": float(np.nanmax(occupation[:, 0])),
        "band_edge_over_mu": band_edge(1.0),
        "band_edge_10x_over_mu": band_edge(10.0),
        "band_edge_100x_over_mu": band_edge(100.0),
        "max_n_k": float(np.nanmax(n_at_closure)),
        "occupation_energy_weighted_at_closure": occupation_energy_weighted,
        "occupation_number_weighted_at_closure": occupation_number_weighted,
        "band_fraction_with_n_at_least_one": band_fraction_classical,
        "occupation_distribution": {
            "at_closure": distribution,
            "time_stability": time_stability,
            "percentile_weighting": "equal weight over the tracked k grid",
            "energy_share_weighting": "k^2 omega, the same spectral weight as the energy integral",
            "ir_cutoff_over_mu": float(np.min(k_values)),
            "uv_note": (
                "The spectral slope is fitted on the three largest tracked k. A "
                "strongly negative slope means the energy is negligible in the UV "
                "after vacuum subtraction, which is the statement the classical "
                "description needs."
            ),
        },
        "mode_energy_fraction_at_closure": fraction,
        "mode_energy_fraction_at_end": late_fraction,
        "growth_after_closure": growth_after_closure,
        "classicality": {
            "established": established,
            "energy_weighted_at_least_ten": bool(
                np.isfinite(occupation_energy_weighted) and occupation_energy_weighted >= 10.0
            ),
            "energy_weighted_at_least_hundred": bool(
                np.isfinite(occupation_energy_weighted) and occupation_energy_weighted >= 100.0
            ),
            "energy_weighted_relative_error": (
                float(1.0 / occupation_energy_weighted)
                if np.isfinite(occupation_energy_weighted) and occupation_energy_weighted > 0.0
                else float("nan")
            ),
            "criterion": (
                "n_k >= 100 at first closure in at least one tracked mode. The "
                "energy-weighted mean occupation is reported separately, because "
                "the ensemble's validity condition applies to the modes that "
                "carry the energy; the classical-statistical error in those "
                "modes is 1/n, so a threshold of ten already bounds it at 10 %."
            ),
            "energy_weighted_occupation": occupation_energy_weighted,
            "band_over_mu": [float(np.min(k_values)), band_edge(1.0)],
            "energy_fraction": fraction,
            "energy_stays_small": bool(np.isfinite(fraction) and fraction < 1.0e-2),
            "reason": (
                "The occupation is measured, not assumed: it is large on the "
                "low-k band and negligible on the high-k modes, so the "
                "classical-statistical description is justified exactly where "
                "n_k >> 1 holds and nowhere else."
            ),
        },
        "late_time_artifact": {
            "present": bool(
                np.isfinite(late_fraction)
                and (late_fraction > 1.0 or growth_after_closure > 10.0)
            ),
            "growth_after_closure": growth_after_closure,
            "energy_fraction_at_end": late_fraction,
            "reason": (
                "After closure the homogeneous psi_bar oscillates through the "
                "unstable point, so the spinodal band re-opens twice per period "
                "and the amplification restarts without bound. A real field "
                "fragments instead, and its volume average does not sweep "
                "through zero. Late-time values therefore measure the "
                "homogeneity of this approximation, not the transition."
            ),
        },
        "wronskian_valid": bool(history["wronskian_valid"]),
        "method": history["method"],
        "nonlinear_effects_included": False,
        "backreaction_included": False,
    }
