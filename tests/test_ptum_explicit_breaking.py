"""Tests for the declared Z2 breaking and the six checks it carries."""
from __future__ import annotations

import math

import pytest

from ptum_explicit_breaking import (
    barrier_limit,
    bbn_condition,
    explicit_breaking_audit,
    radiative_audit,
    spinodal_effect,
    tilted_minima,
)
from ptum_task1_simulation import PTUMParameters

PARAMS = PTUMParameters(V0=1.0e64)
VEV = 3.162277660168379e13  # sqrt(-m_eff^2/lambda) in the broken phase
LAMBDA = 0.1
EPSILON = 4.4e28  # the tilt the wall-network bound requires


def test_the_barrier_dies_exactly_at_the_cusp():
    """``epsilon_max`` is a hard limit, and the audit locates it to 1 %."""
    limit = barrier_limit(PARAMS, VEV, LAMBDA)
    epsilon_max = limit["epsilon_max_GeV3"]
    assert limit["effective_mass_GeV"] == pytest.approx(math.sqrt(LAMBDA) * VEV)
    assert epsilon_max == pytest.approx(
        2.0 * (LAMBDA * VEV**2) ** 1.5 / (3.0 * math.sqrt(3.0) * math.sqrt(LAMBDA)),
        rel=1e-12,
    )
    for fraction, survives in ((0.5, True), (0.99, True), (1.01, False), (2.0, False)):
        minima = tilted_minima(
            PARAMS, epsilon=fraction * epsilon_max, vev=VEV, quartic_coupling=LAMBDA
        )
        assert minima["barrier_survives"] is survives
        assert minima["root_count"] == (3 if survives else 1)
    assert "cusp" in tilted_minima(
        PARAMS, epsilon=2.0 * epsilon_max, vev=VEV, quartic_coupling=LAMBDA
    )["reason"]


def test_the_tilt_splits_the_vacua_by_two_epsilon_vev():
    """The well depths differ by ``2 epsilon v`` and the minima barely move.

    Both statements are checked: the splitting reproduces the linear formula to
    better than 1e-4, and the minimum shifts only at order ``epsilon/m^2``, which
    is 1e-11 of the VEV at the required tilt.
    """
    minima = tilted_minima(PARAMS, epsilon=EPSILON, vev=VEV, quartic_coupling=LAMBDA)
    assert minima["barrier_survives"] is True
    assert minima["vacuum_splitting_GeV4"] == pytest.approx(
        2.0 * EPSILON * VEV, rel=1e-4
    )
    assert minima["positive_minimum_GeV"] == pytest.approx(VEV, rel=1e-9)
    assert minima["minimum_shift_relative"] < 1e-10
    assert minima["epsilon_over_epsilon_max"] < 1e-9
    assert minima["favoured_well"] == "+"


def test_the_spinodal_growth_rate_does_not_depend_on_the_tilt():
    """A linear term leaves the curvature at ``psi = 0`` alone.

    This is the check that the waterfall timing is unaffected: the growth rate is
    identical for two very different tilts, and the displacement of the unstable
    point is a millionth of the seed that starts the roll.
    """
    small = spinodal_effect(PARAMS, epsilon=1.0e20, phi_gev=0.0)
    large = spinodal_effect(PARAMS, epsilon=1.0e30, phi_gev=0.0)
    assert small["growth_rate_over_mu"] == pytest.approx(large["growth_rate_over_mu"])
    assert small["growth_rate_over_mu"] > 1.0
    required = spinodal_effect(PARAMS, epsilon=EPSILON, phi_gev=0.0)
    assert required["displacement_over_seed"] < 1e-6
    assert required["unstable_point_displacement_GeV"] > 0.0
    assert required["curvature_at_zero_unchanged"] is True


def test_no_additive_one_loop_correction_to_the_tilt():
    """``V_1'(psi)`` is odd, so the symmetry-breaking direction is untouched.

    The audit must report a *zero* additive correction and say why, and it must
    label its own scope rather than implying a full renormalization-group result.
    """
    audit = radiative_audit(
        PARAMS, epsilon=EPSILON, vev=VEV, quartic_coupling=LAMBDA
    )
    assert audit["additive_correction_to_epsilon"] == 0.0
    assert "no linear term" in audit["reason"]
    assert "not done" in audit["scope"] or "not a full" in audit["scope"]
    assert audit["leading_log_coefficient"] == pytest.approx(3.0 * LAMBDA / (16 * math.pi**2))


def test_the_bbn_condition_is_checked_in_both_directions():
    """``H_ann`` is reported and so is the tilt needed to reach ``H_BBN``.

    At the required tilt the network annihilates near 300 GeV, dozens of e-folds
    above BBN; scaling the tilt scales ``H_ann`` linearly, and the threshold tilt
    reproduces ``H_BBN`` exactly.
    """
    condition = bbn_condition(PARAMS, epsilon=EPSILON, vev=VEV, quartic_coupling=LAMBDA)
    assert condition["condition_holds"] is True
    assert 100.0 < condition["hubble_at_annihilation_GeV"] < 1000.0
    assert condition["efolds_before_bbn"] > 50.0
    assert condition["tilt_over_minimum"] > 1.0e20

    half = bbn_condition(PARAMS, epsilon=EPSILON / 2.0, vev=VEV, quartic_coupling=LAMBDA)
    assert half["hubble_at_annihilation_GeV"] == pytest.approx(
        condition["hubble_at_annihilation_GeV"] / 2.0, rel=1e-12
    )
    threshold = bbn_condition(
        PARAMS, epsilon=condition["minimum_tilt_GeV3"], vev=VEV, quartic_coupling=LAMBDA
    )
    assert threshold["hubble_at_annihilation_GeV"] == pytest.approx(
        1.11474e-23, rel=1e-9
    )
    assert threshold["efolds_before_bbn"] == pytest.approx(0.0, abs=1e-9)


def test_the_audit_is_labelled_phenomenological():
    """The decisive honesty guard: the audit must never claim to have derived it.

    Every route that could quietly turn the parameter into a prediction is
    checked: the policy flags, the interpretation, and the absence of a
    derivation flag.
    """
    audit = explicit_breaking_audit(PARAMS, epsilon=EPSILON)
    policy = audit["policy"]
    assert policy["epsilon_is_phenomenological"] is True
    assert policy["epsilon_derived_from_sm"] is False
    assert policy["network_annihilation_simulated"] is False
    assert "not a full RGE" in policy["radiative_analysis_scope"]
    assert "parameter" in audit["interpretation"]
    assert audit["stability"]["barrier_survives"] is True
    assert audit["cross_check"]["tension_agrees"] is True
    assert audit["cross_check"]["annihilation_agrees"] is True
    for key in ("minima", "stability", "spinodal", "radiative", "bbn"):
        assert key in audit
    ratios = audit["dimensional_ratios"]
    assert ratios["epsilon_over_lambda_vev_cubed"] < ratios["splitting_over_barrier"] * 10.0
    assert 1e-12 < ratios["epsilon_over_lambda_vev_cubed"] < 1e-10
    assert 1e-11 < ratios["splitting_over_barrier"] < 1e-9


def test_the_audit_validates_its_inputs():
    with pytest.raises(ValueError):
        explicit_breaking_audit(PARAMS, epsilon=float("nan"))
    with pytest.raises(ValueError):
        barrier_limit(PARAMS, -1.0, LAMBDA)
    with pytest.raises(ValueError):
        bbn_condition(PARAMS, epsilon=EPSILON, vev=VEV, quartic_coupling=0.0)
    with pytest.raises(ValueError):
        explicit_breaking_audit(PARAMS, epsilon=EPSILON, phi_gev=1.05 * PARAMS.Phi_c)
