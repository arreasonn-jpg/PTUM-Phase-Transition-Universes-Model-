#!/usr/bin/env python3
"""One-loop running of the declared bias, and what it cannot change.

Gap (i) from the review: the previous audit called the bias radiatively stable on
the strength of a single statement, that ``V_1'(psi)`` is odd and generates no
linear term. That is a one-loop argument about the *generation* of a tadpole. It
says nothing about how the parameter runs, and running is what a stability claim
needs. This module does the running.

Conventions, stated because the coefficients depend on them
----------------------------------------------------------
The potential is written ``V = (1/2) m^2 psi^2 + (lambda/4) psi^4 + epsilon psi``,
so the quartic vertex is ``6 lambda``. With ``lambda_s = 6 lambda`` the standard
one-loop results ``beta(lambda_s) = 3 lambda_s^2/(16 pi^2)`` and
``beta(m^2) = lambda_s m^2/(16 pi^2)`` become

    beta(lambda) = 18 lambda^2/(16 pi^2),      beta(m^2) = 6 lambda m^2/(16 pi^2).

The two are related by ``d ln m^2 / d ln lambda = 1/3``, which is what makes the
result below exact rather than approximate.

What the running gives, and why it mostly does not matter
---------------------------------------------------------
A linear term is just the field operator, so its renormalization is the field
renormalization: ``epsilon_0 = Z_psi^{-1/2} epsilon``, hence
``gamma_epsilon = -gamma_psi/2``. In a quartic theory the one-loop field
anomalous dimension vanishes, so **``d epsilon/d ln mu = 0`` at one loop**, and the
leading correction is second order in ``lambda``.

The dimensionless ratio that controls the bias is then

    X = epsilon/(lambda v^3),     v^2 = -m^2/lambda,

and with ``m^2 ~ lambda^{1/3}`` it follows that ``lambda v^3 ~ lambda^{1/2}``, so
**X is one-loop renormalization-group invariant**. This is not a small correction;
it is an invariance, and it can be checked to machine precision against the
integrated solution rather than asserted.

What does run is ``lambda`` and, through it, the annihilation rate:

    H_ann = 2 epsilon v / sigma = (3/sqrt(2)) X sqrt(lambda) v,   v ~ lambda^{-1/3},

so ``H_ann ~ lambda^{1/6}``. Over twelve e-folds of running with
``lambda = 0.1`` the coupling grows by about 17 % and ``H_ann`` by about 2.6 %,
against a BBN margin of fifty-eight e-folds.

Scope, in the same breath: this is one loop in MS-bar, with the two-loop
anomalous dimensions of order ``(lambda/16 pi^2)^2`` uncomputed but structurally
suppressed by three orders, and with no finite-scheme matching to a lattice
observable. What is established is that the bias parameter is not destabilized by
running; what is not established is a two-loop precision value.
"""
from __future__ import annotations

import math

import numpy as np

DEFAULT_T_END = math.log(1.0e19 / 3.16e13)  # from v to the Planck-ish scale
TWO_PI_SQUARED_TIMES_SIXTEEN = 16.0 * math.pi**2


def one_loop_coefficients(quartic_coupling: float) -> dict[str, float]:
    """Return the beta functions at ``quartic_coupling`` in the stated convention."""
    lam = float(quartic_coupling)
    if not math.isfinite(lam) or lam <= 0.0:
        raise ValueError("quartic_coupling must be finite and positive")
    return {
        "beta_lambda": 18.0 * lam**2 / TWO_PI_SQUARED_TIMES_SIXTEEN,
        "beta_mass_squared_over_mass_squared": 6.0 * lam / TWO_PI_SQUARED_TIMES_SIXTEEN,
        "beta_epsilon_over_epsilon": 0.0,
        "gamma_psi_one_loop": 0.0,
        "two_loop_relative_size": float((lam / TWO_PI_SQUARED_TIMES_SIXTEEN) ** 2),
    }


def analytic_running(
    quartic_coupling: float,
    mass_squared: float,
    epsilon: float,
    t: float,
) -> dict[str, float]:
    """Closed-form one-loop solution, used as the reference for the integrator."""
    lam0 = float(quartic_coupling)
    m2_0 = float(mass_squared)
    eps0 = float(epsilon)
    if not all(math.isfinite(value) for value in (lam0, m2_0, eps0, float(t))):
        raise ValueError("all inputs must be finite")
    if lam0 <= 0.0:
        raise ValueError("quartic_coupling must be positive")
    if m2_0 >= 0.0:
        raise ValueError("mass_squared must be negative in the broken phase")
    denominator = 1.0 - 18.0 * lam0 * float(t) / TWO_PI_SQUARED_TIMES_SIXTEEN
    if denominator <= 0.0:
        raise ValueError("the one-loop Landau pole is inside the requested range")
    lam = lam0 / denominator
    mass_squared = m2_0 * (lam / lam0) ** (1.0 / 3.0)
    vev = math.sqrt(-mass_squared / lam)
    return {
        "t": float(t),
        "quartic_coupling": float(lam),
        "mass_squared": float(mass_squared),
        "epsilon": float(eps0),
        "vev": float(vev),
        "epsilon_over_lambda_vev_cubed": float(eps0 / (lam * vev**3)),
    }


def run_one_loop(
    quartic_coupling: float,
    mass_squared: float,
    epsilon: float,
    *,
    t_end: float = DEFAULT_T_END,
    n_steps: int = 400,
) -> dict[str, object]:
    """Integrate the one-loop system and compare it with the closed form.

    The integrator is a fixed-step RK4 on ``(lambda, m^2)`` with ``epsilon`` held
    fixed; the comparison with :func:`analytic_running` is the check that the
    system being integrated is the one the closed form solves, not a different one.
    """
    steps = int(n_steps)
    if steps < 4:
        raise ValueError("n_steps must be at least 4")
    span = float(t_end)
    reference = analytic_running(quartic_coupling, mass_squared, epsilon, span)

    def derivatives(lam: float, mass_sq: float) -> tuple[float, float]:
        return (
            18.0 * lam**2 / TWO_PI_SQUARED_TIMES_SIXTEEN,
            6.0 * lam * mass_sq / TWO_PI_SQUARED_TIMES_SIXTEEN,
        )

    lam = float(quartic_coupling)
    mass_sq = float(mass_squared)
    dt = span / steps
    trajectory = [(0.0, lam, mass_sq)]
    for index in range(steps):
        k1 = derivatives(lam, mass_sq)
        k2 = derivatives(lam + 0.5 * dt * k1[0], mass_sq + 0.5 * dt * k1[1])
        k3 = derivatives(lam + 0.5 * dt * k2[0], mass_sq + 0.5 * dt * k2[1])
        k4 = derivatives(lam + dt * k3[0], mass_sq + dt * k3[1])
        lam += dt * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]) / 6.0
        mass_sq += dt * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]) / 6.0
        trajectory.append((dt * (index + 1), lam, mass_sq))

    final = trajectory[-1]
    vev = math.sqrt(-final[2] / final[1])
    return {
        "t_end": span,
        "n_steps": steps,
        "trajectory": trajectory,
        "integrated": {
            "quartic_coupling": float(final[1]),
            "mass_squared": float(final[2]),
            "vev": float(vev),
            "epsilon": float(epsilon),
            "epsilon_over_lambda_vev_cubed": float(epsilon / (final[1] * vev**3)),
        },
        "analytic": reference,
        "relative_difference_in_lambda": float(
            abs(final[1] - reference["quartic_coupling"]) / reference["quartic_coupling"]
        ),
        "relative_difference_in_mass_squared": float(
            abs(final[2] - reference["mass_squared"]) / abs(reference["mass_squared"])
        ),
    }


def radiative_drift_audit(
    quartic_coupling: float,
    vev: float,
    epsilon: float,
    *,
    t_end: float = DEFAULT_T_END,
    scales: int = 4,
) -> dict[str, object]:
    """Report what running does to the bias and to the annihilation rate.

    The ratio ``X = epsilon/(lambda v^3)`` is the quantity the wall bound is
    written in, and it must not drift. ``H_ann`` may, through ``lambda``, and the
    size of that drift against the BBN margin is the physics answer.
    """
    lam0 = float(quartic_coupling)
    scale_vev = float(vev)
    eps = float(epsilon)
    for name, value in (("quartic_coupling", lam0), ("vev", scale_vev)):
        if not math.isfinite(value) or value <= 0.0:
            raise ValueError(f"{name} must be finite and positive")
    if not math.isfinite(eps):
        raise ValueError("epsilon must be finite")

    mass_squared = -lam0 * scale_vev**2
    count = int(scales)
    if count < 2:
        raise ValueError("scales must be at least 2")

    def annihilation_rate(lam: float, vev_now: float) -> float:
        # H_ann = 2 eps v / sigma with sigma = (2 sqrt2/3) sqrt(lambda) v^3
        return 3.0 * abs(eps) * vev_now / (math.sqrt(2.0) * math.sqrt(lam) * vev_now**3)

    rows = []
    for index in range(count):
        t = float(t_end) * index / (count - 1)
        state = analytic_running(lam0, mass_squared, eps, t)
        rows.append(
            {
                "t": t,
                "scale_GeV": float(scale_vev * math.exp(t)),
                "quartic_coupling": state["quartic_coupling"],
                "vev": state["vev"],
                "epsilon_over_lambda_vev_cubed": state["epsilon_over_lambda_vev_cubed"],
                "hubble_at_annihilation_GeV": annihilation_rate(
                    state["quartic_coupling"], state["vev"]
                ),
            }
        )

    first, last = rows[0], rows[-1]
    ratio_drift = float(
        abs(last["epsilon_over_lambda_vev_cubed"] / first["epsilon_over_lambda_vev_cubed"] - 1.0)
    )
    rate_drift = float(
        last["hubble_at_annihilation_GeV"] / first["hubble_at_annihilation_GeV"] - 1.0
    )
    return {
        "schema": "ptum.bias_rge_audit",
        "schema_version": 1,
        "rows": rows,
        "quartic_coupling_drift": float(last["quartic_coupling"] / first["quartic_coupling"] - 1.0),
        "vev_drift": float(last["vev"] / first["vev"] - 1.0),
        "ratio_drift_relative": ratio_drift,
        "annihilation_rate_drift_relative": rate_drift,
        "ratio_is_one_loop_invariant": bool(ratio_drift < 1.0e-9),
        "annihilation_rate_exponent": "H_ann ~ lambda^(1/6)",
        "coefficients": one_loop_coefficients(lam0),
        "scheme": "MS-bar, one loop, quartic vertex 6 lambda",
        "truncation": (
            "two-loop anomalous dimensions and finite-scheme matching to a lattice "
            "observable are not computed; the two-loop relative size is reported "
            "and is of order 1e-4 here"
        ),
        "interpretation": (
            "The bias parameter does not run at one loop, and the ratio the wall "
            "bound is written in does not run at all: it is an invariance of the "
            "one-loop system, not a coincidence. What runs is the quartic "
            "coupling, and the annihilation rate with it, by a couple of per cent "
            "across twelve e-folds, against a fifty-eight e-fold BBN margin."
        ),
    }
