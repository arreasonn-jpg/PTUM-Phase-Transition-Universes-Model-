#!/usr/bin/env python3
"""Separate coarsening from dilution: a correction to the step-5 reading.

Step 5 measured the coarea area density falling with a log slope of -0.646 and
called it coarsening. That reading is wrong, and this module shows why with two
independent diagnostics.

The measurement
---------------
The coarea area density in an expanding box is a *physical* quantity: walls that
keep their comoving area dilute as ``1/a``. So ``A(tau) ~ a(tau)^-1`` produces a
negative log slope with no coarsening whatsoever, and in this run the expansion
exponent is 0.66, which is exactly the magnitude of the reported slope. The two
are numerically indistinguishable in one diagnostic, which is why a second one is
needed.

The second diagnostic is the topology of the sign structure. Coarsening means
domains merge: the number of sign changes along a line must fall. It does not
fall. It is frozen to four decimals from the moment the transition completes,
along all three axes, for the whole run.

Why the network freezes
-----------------------
Because the box is superhorizon. ``a L H`` is 4 to 20 throughout, so a wall cannot
cross the box within a Hubble time and nothing can coarsen. That is the same
geometric fact as the failed annihilation experiments, seen from the other side:
a superhorizon box cannot coarsen a network, and a box that never holds
horizon-scale curvature cannot annihilate one.

Consequence for ``C_wall``
--------------------------
``C_wall = A/H`` is only a scaling coefficient if the network is scaling. It is
not: it is frozen and diluting. The number 0.72 is the ratio of a frozen
network's area density to H, and it does **not** corroborate the ``C_wall ~ 1``
benchmark. The benchmark value must stand as an input, which is what the earlier
documentation assumed and what this correction restores: the measurement does not
support it, it merely fails to contradict it for the wrong reason.
"""
from __future__ import annotations

import math

import numpy as np


def coarsening_or_dilution(
    result: dict[str, object],
    *,
    fit_from_fraction: float = 0.3,
    frozen_tolerance: float = 1.0e-3,
    dilution_tolerance: float = 0.15,
) -> dict[str, object]:
    """Decide whether an area-density history is coarsening or plain dilution.

    ``fit_from_fraction`` skips the formation epoch, where the area is still
    collapsing out of the random initial field and no scaling statement applies.
    ``frozen_tolerance`` is the relative drift of the sign-change count below
    which the topology is called frozen; ``dilution_tolerance`` is the residual
    log slope of ``A a`` below which dilution explains the history on its own.
    """
    tau = np.asarray(result["tau"], dtype=float)
    scale_factor = np.asarray(result["scale_factor"], dtype=float)
    area = np.asarray(result["wall_area_density_over_mu"], dtype=float)
    psi = np.asarray(result["psi"], dtype=float)
    if tau.size < 4:
        raise ValueError("at least four output times are required")
    start = float(fit_from_fraction)
    if not (0.0 <= start < 1.0):
        raise ValueError("fit_from_fraction must lie in [0, 1)")
    frozen_tol = float(frozen_tolerance)
    dilution_tol = float(dilution_tolerance)
    if frozen_tol <= 0.0 or dilution_tol <= 0.0:
        raise ValueError("tolerances must be positive")

    first = int(round(start * (tau.size - 1)))
    window = slice(first, None)
    fit_tau = tau[window]
    fit_area = area[window]
    fit_scale = scale_factor[window]
    positive = (fit_area > 0.0) & (fit_scale > 0.0)
    if np.count_nonzero(positive) < 3:
        raise ValueError("not enough positive samples for a fit")

    log_tau = np.log(fit_tau[positive])
    area_slope = float(np.polyfit(log_tau, np.log(fit_area[positive]), 1)[0])
    expansion_exponent = float(np.polyfit(log_tau, np.log(fit_scale[positive]), 1)[0])
    scaled = fit_area[positive] * fit_scale[positive]
    scaled_slope = float(np.polyfit(log_tau, np.log(scaled), 1)[0])
    scaled_drift = float(np.max(scaled) / np.min(scaled) - 1.0)

    # Topology: the fraction of nearest-neighbour links that cross the mean level,
    # summed over the three axes. Coarsening removes domains and lowers it.
    crossing = []
    for index in range(first, tau.size):
        field = psi[index] - float(np.mean(psi[index]))
        per_axis = [
            float(np.mean((field * np.roll(field, -1, axis=axis)) < 0.0))
            for axis in range(3)
        ]
        crossing.append(float(np.mean(per_axis)))
    crossing = np.asarray(crossing)
    crossing_drift = float(
        (np.max(crossing) - np.min(crossing)) / max(float(np.mean(crossing)), 1e-30)
    )
    frozen = bool(crossing_drift < frozen_tol)
    dilution_explains = bool(abs(scaled_slope) < dilution_tol)
    return {
        "schema": "ptum.network_coarsening_diagnostics",
        "schema_version": 1,
        "window_start_tau": float(fit_tau[0]),
        "area_slope": area_slope,
        "expansion_exponent": expansion_exponent,
        "scaled_area_slope": scaled_slope,
        "scaled_area_relative_drift": scaled_drift,
        "sign_change_fraction_first": float(crossing[0]),
        "sign_change_fraction_last": float(crossing[-1]),
        "sign_structure_relative_drift": crossing_drift,
        "sign_structure_frozen": frozen,
        "dilution_explains_area_history": dilution_explains,
        "coarsening_detected": bool(not dilution_explains and not frozen),
        "slope_accounted_for_by_expansion": bool(
            abs(area_slope + expansion_exponent) < dilution_tol
        ),
        "network_regime": (
            "frozen_superhorizon" if frozen and dilution_explains
            else "coarsening" if not dilution_explains
            else "undetermined"
        ),
        "c_wall_is_a_scaling_coefficient": bool(not frozen and not dilution_explains),
        "interpretation": (
            "The area density falls because the physical area dilutes as 1/a, not "
            "because domains merge: the scaled area A a is constant to a few per "
            "cent and the sign structure does not move. A superhorizon box cannot "
            "coarsen a network, so C_wall = A/H here is not a scaling coefficient "
            "and does not corroborate the benchmark."
            if frozen and dilution_explains else
            "The history is not explained by expansion alone; the network is "
            "coarsening and the area slope carries physical information."
        ),
    }
