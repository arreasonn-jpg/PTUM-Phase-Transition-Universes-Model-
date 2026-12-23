"""Independence tests for the convergence checker itself (Audit v1.0).

These tests validate the *checker* `ptum_independent_convergence` against an
INDEPENDENT ANALYTIC reference (closed-form radiation solution), a negative
control (deliberately broken data), and method-stability criteria on the
archived Stage-1 arrays.  They are deliberately few and independence-bearing;
they do not re-assert v1.0 thresholds and they run no new simulation.
"""
from __future__ import annotations

import os

import pytest

import ptum_independent_convergence as ic

REPO_ROOT = os.path.dirname(os.path.abspath(ic.__file__))
NPZ_DIR = os.path.join(REPO_ROOT, "reports", "kz_stage1")


@pytest.fixture(scope="module")
def calibration() -> dict:
    return ic.analytic_radiation_calibration()


@pytest.fixture(scope="module")
def results() -> dict:
    return ic.run(NPZ_DIR)


def test_checker_matches_closed_form_radiation_solution(calibration):
    """INDEPENDENT_ANALYTIC: exact derivatives of the known solution must
    close the three equations to machine precision — this validates the
    checker against analytic truth, not against the producer."""
    cf = calibration["closed_form"]
    assert cf["friedmann_rel"] < 1e-12
    assert cf["continuity_rel_exact_derivative"] < 1e-12
    assert cf["expansion_rel_exact_derivative"] < 1e-12


def test_checker_detects_broken_data_negative_control(calibration):
    """A +100% unphysical jump must be detected with an excess at least half
    the analytically expected jump size — the checker can fail, so its PASS
    on archived data is not vacuous."""
    assert calibration["negative_control_broken_rho_detected"] is True
    assert (
        calibration["negative_control_excess_rel"]
        > calibration["negative_control_threshold"]
    )
    # excess must agree with the analytic jump contribution to a factor 2
    assert (
        calibration["negative_control_excess_rel"]
        < 2.0 * calibration["negative_control_expected_jump_rel"]
    )


def test_archived_residuals_stable_across_integration_methods(results):
    """INDEPENDENT_NUMERICAL: Simpson endpoint balance must not be worse than
    trapezoid by an order of magnitude, and subsampling to every-4th point
    must keep the integral residual in the same order (<1e-1)."""
    worst = results["worst"]
    assert worst["continuity_simpson"] <= max(worst["continuity_trap_full"], 1e-12) * 10.0
    assert worst["continuity_trap_sub4"] < 1e-1
    # boundary sensitivity: dropping4 points must not change the order
    assert worst["continuity_drop4"] < 1e-1
    # the Friedmann residual stays at machine precision under all variants
    assert worst["friedmann"] < 1e-12


def test_solver_dependence_is_registered_not_tested(results):
    """Honesty guard: solver-tolerance/algorithm dependence must be listed as
    NOT_TESTED — subsampling archived outputs is not a solver rerun."""
    items = {item["item"]: item["status"] for item in results["not_tested"]}
    assert any("tolerance" in k and v == "NOT_TESTED" for k, v in items.items())
    assert any("algorithm" in k and v == "NOT_TESTED" for k, v in items.items())
    assert results["new_simulation_run"] is False
    # no oscillation may be invented when none is resolvable
    for row in results["rows"]:
        if not row["oscillation"]["oscillation_resolved"]:
            assert row["oscillation"]["samples_per_period"] == "NOT_APPLICABLE"
