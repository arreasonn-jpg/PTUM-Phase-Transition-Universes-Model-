"""Tests for the one-loop running of the declared bias."""
from __future__ import annotations

import math

import pytest

from ptum_bias_rge import (
    analytic_running,
    one_loop_coefficients,
    radiative_drift_audit,
    run_one_loop,
)

LAMBDA = 0.1
VEV = 3.16e13
MASS_SQUARED = -LAMBDA * VEV**2
EPSILON = 4.4e28


def test_beta_functions_follow_the_stated_convention():
    """``beta(lambda) = 18 lambda^2/(16 pi^2)`` for the vertex ``6 lambda``.

    The coefficient is convention dependent, so the convention is tested with it:
    the ratio ``beta(m^2)/m^2`` to ``beta(lambda)/lambda`` must be exactly 1/3,
    which is the relation the invariance below rests on.
    """
    coefficients = one_loop_coefficients(LAMBDA)
    assert coefficients["beta_lambda"] == pytest.approx(
        18.0 * LAMBDA**2 / (16.0 * math.pi**2), rel=1e-12
    )
    ratio = (
        coefficients["beta_mass_squared_over_mass_squared"]
        / (coefficients["beta_lambda"] / LAMBDA)
    )
    assert ratio == pytest.approx(1.0 / 3.0, rel=1e-12)
    assert coefficients["beta_epsilon_over_epsilon"] == 0.0
    assert coefficients["gamma_psi_one_loop"] == 0.0
    assert coefficients["two_loop_relative_size"] < 1e-6


def test_the_integrator_reproduces_the_closed_form():
    """RK4 and the analytic solution must agree to machine precision.

    Without this the invariance test below would only show that one piece of code
    is consistent with itself.
    """
    result = run_one_loop(LAMBDA, MASS_SQUARED, EPSILON)
    assert result["relative_difference_in_lambda"] < 1e-12
    assert result["relative_difference_in_mass_squared"] < 1e-12
    assert len(result["trajectory"]) == result["n_steps"] + 1
    with pytest.raises(ValueError):
        run_one_loop(LAMBDA, MASS_SQUARED, EPSILON, n_steps=2)


def test_the_bias_ratio_is_one_loop_invariant():
    """``epsilon/(lambda v^3)`` does not run, at one loop, at all.

    This is the statement the stability claim needs: the quantity the wall bound is
    written in is an invariant of the one-loop system, so no running can move the
    network from annihilation to survival.
    """
    audit = radiative_drift_audit(LAMBDA, VEV, EPSILON)
    assert audit["ratio_drift_relative"] < 1e-9
    assert audit["ratio_is_one_loop_invariant"] is True
    values = [row["epsilon_over_lambda_vev_cubed"] for row in audit["rows"]]
    # Invariance holds to floating point, not to zero: the spread is at the 1e-16
    # relative level that double precision leaves behind.
    assert (max(values) - min(values)) / values[0] < 1e-14
    assert len(audit["rows"]) == 4


def test_only_the_annihilation_rate_runs_and_only_slightly():
    """``H_ann ~ lambda^{1/6}``: the quartic grows, the rate grows by ~3 %.

    The drift is compared with the BBN margin rather than with zero, because a
    small drift is only relevant if it is small next to the margin.
    """
    audit = radiative_drift_audit(LAMBDA, VEV, EPSILON)
    assert audit["quartic_coupling_drift"] > 0.1
    assert audit["vev_drift"] < 0.0
    assert 0.0 < audit["annihilation_rate_drift_relative"] < 0.1
    rates = [row["hubble_at_annihilation_GeV"] for row in audit["rows"]]
    assert rates == sorted(rates)
    margin = math.log(rates[0] / 1.11474e-23)
    assert margin > 50.0
    assert audit["annihilation_rate_drift_relative"] * margin < 3.0


def test_the_scope_is_stated_and_the_landau_pole_refused():
    """The audit says what it is not, and refuses to run past the pole."""
    audit = radiative_drift_audit(LAMBDA, VEV, EPSILON)
    assert "MS-bar" in audit["scheme"]
    assert "not computed" in audit["truncation"]
    assert "invariance" in audit["interpretation"]
    with pytest.raises(ValueError):
        analytic_running(LAMBDA, MASS_SQUARED, EPSILON, 1000.0)
    with pytest.raises(ValueError):
        analytic_running(0.0, MASS_SQUARED, EPSILON, 1.0)
    with pytest.raises(ValueError):
        analytic_running(LAMBDA, abs(MASS_SQUARED), EPSILON, 1.0)
