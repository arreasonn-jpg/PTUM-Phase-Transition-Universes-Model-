"""Regressions for the Gate 5 single-convention consistency audit.

These tests pin the three things the 17 December 2026 re-review asked for:

1. one canonical ``H_ann = DeltaV/sigma`` across every code path, at any
   ``C_wall`` (the old ``DeltaV/(C_wall sigma)`` convention is recorded as a
   divergence that agreed only at ``C_wall = 1.0``);
2. every analytic number recomputed at a single VEV/ΔV/σ per reference row,
   so the historical ``H_ann = 295.2`` and ``H_dom = 528.2`` pair is
   reconciled instead of compared across references;
3. the policy flags that keep the audit conditional rather than a claim.
"""
from __future__ import annotations

import math

import pytest

from ptum_bias_rge import radiative_drift_audit
from ptum_bias_scan import invert_requirement, required_tilt
from ptum_defects import domain_wall_bias_diagnostics
from ptum_domain_wall_bias import quartic_wall_bias_audit
from ptum_explicit_breaking import bbn_condition, tilted_minima
from ptum_gate5_consistency_audit import (
    LEGACY_C_WALL_CHECKED,
    QUOTED_H_ANN_GEV,
    QUOTED_H_DOM_GEV,
    RECORDED_MEASURED_16CUBE_SIGMA_GEV3,
    gate5_consistency_audit,
)
from ptum_task1_simulation import M_PL, PTUMParameters
from ptum_wall_network import HUBBLE_BBN_GEV, bbn_bias_requirement

PARAMS = PTUMParameters(V0=1.0e64)
EPSILON = 4.4e28
LAMBDA = 0.1
ANALYTIC_VEV = 3.162277660168379e13  # m_psi/sqrt(lambda_psi)
H_BBN = 1.11474e-23


def _audit(**overrides):
    values = dict(params=PARAMS, epsilon=EPSILON, quartic_coupling=LAMBDA)
    values.update(overrides)
    return gate5_consistency_audit(**values)


def test_every_cross_check_agrees_at_the_benchmark_convention():
    """All three code paths return the same numbers from one VEV/ΔV/σ."""
    audit = _audit()
    checks = audit["cross_checks"]
    assert checks["domain_wall_bias"]["agrees"] is True
    assert checks["explicit_breaking"]["agrees"] is True
    assert checks["wall_network_requirement"]["agrees"] is True
    assert checks["all_agree"] is True
    # The convention string must carry both the canonical formula and the
    # xi = 1 reference-estimate label.
    assert "DeltaV / sigma" in audit["conventions"]["H_ann"]
    assert "xi = 1" in audit["conventions"]["H_ann"]
    assert audit["conventions"]["xi_curvature_parameter_assumed"] == 1.0


@pytest.mark.parametrize("c_wall", [0.72, 1.0, 2.0])
def test_cross_checks_survive_any_c_wall(c_wall):
    """Post-fix, H_ann is C_wall-independent, so agreement cannot be
    an artefact of the C_wall = 1.0 benchmark."""
    audit = _audit(c_wall=c_wall)
    assert audit["cross_checks"]["all_agree"] is True
    # H_dom and the bound still scale with C_wall; H_ann does not.
    h_dom = audit["primary"]["h_dom_GeV"]
    sigma = audit["primary"]["sigma_GeV3"]
    assert h_dom == pytest.approx(c_wall * sigma / (3.0 * M_PL**2), rel=1e-12)
    assert audit["primary"]["h_ann_GeV"] == pytest.approx(
        2.0 * EPSILON * ANALYTIC_VEV / sigma, rel=1e-12
    )


def test_single_reference_numbers_reproduce_the_published_pair():
    """At one VEV both quoted numbers recompute, and H_dom controls."""
    audit = _audit()
    primary = audit["primary"]
    sigma = 2.0 * math.sqrt(2.0 * LAMBDA) * ANALYTIC_VEV**3 / 3.0
    assert primary["vev_GeV"] == pytest.approx(ANALYTIC_VEV, rel=1e-12)
    assert primary["sigma_GeV3"] == pytest.approx(sigma, rel=1e-12)
    # The published H_ann = 295.2 GeV (declared tilt, analytic VEV).
    assert primary["h_ann_GeV"] == pytest.approx(295.2, rel=2.0e-3)
    # The published H_dom = 530.035 GeV at the same (analytic) reference.
    assert primary["h_dom_GeV"] == pytest.approx(530.035, rel=1.0e-4)
    assert primary["which_bound_controls"] == "wall_domination"
    assert primary["efolds_above_bbn_at_declared_tilt"] == pytest.approx(
        math.log(primary["h_ann_GeV"] / H_BBN), rel=1e-12
    )
    assert primary["efolds_above_bbn_at_declared_tilt"] > 50.0


def test_historical_295_2_and_528_2_are_reconciled_not_mixed():
    """Each quoted number recomputes at the reference it came from, and the
    reconciliation says the pair must not be compared across references."""
    audit = _audit()
    rec = audit["historical_reconciliation"]
    assert rec["quoted_h_ann_GeV"] == QUOTED_H_ANN_GEV
    assert rec["quoted_h_dom_GeV"] == QUOTED_H_DOM_GEV
    assert rec["quoted_h_ann_relative_error"] < 2.0e-3
    assert rec["quoted_h_dom_relative_error"] < 2.0e-3

    rows = {row["name"]: row for row in audit["reference_rows"]}
    measured = rows["measured_16cube_recorded_sigma"]
    # The measured-sigma row is the 528.2 GeV / 7.856e28 GeV^3 row.
    assert measured["sigma_GeV3"] == pytest.approx(
        RECORDED_MEASURED_16CUBE_SIGMA_GEV3, rel=1e-12
    )
    assert measured["h_dom_GeV"] == pytest.approx(528.2, rel=1.0e-3)
    assert measured["required_tilt_GeV3"] == pytest.approx(7.856e28, rel=1.0e-3)
    # Inside either single reference H_ann < H_dom: domination controls.
    for row in audit["reference_rows"]:
        assert row["h_ann_GeV"] < row["h_dom_GeV"]
        assert row["which_bound_controls"] == "wall_domination"
    assert "different VEV references" in rec["note"]


def test_the_legacy_c_wall_divergence_is_quantified():
    """The old bbn_condition formula differed by exactly 1/C_wall."""
    audit = _audit()
    legacy = audit["legacy_convention_divergence"]
    assert legacy["agrees_only_at_c_wall_1"] is True
    assert legacy["current_bbn_condition_is_canonical"] is True
    assert legacy["checked_c_wall"] == list(LEGACY_C_WALL_CHECKED)
    by_c = {row["c_wall"]: row for row in legacy["rows"]}
    assert set(by_c) == set(LEGACY_C_WALL_CHECKED)
    for c_wall, row in by_c.items():
        assert row["legacy_over_canonical"] == pytest.approx(1.0 / c_wall, rel=1e-12)
        assert row["formulas_agree"] is (c_wall == 1.0)
        assert row["legacy_h_ann_GeV"] == pytest.approx(
            row["canonical_h_ann_GeV"] / c_wall, rel=1e-12
        )


def test_the_declared_tilt_beats_bbn_but_not_domination():
    """epsilon = 4.4e28 sits below the C_wall = 1.0 domination bound."""
    audit = _audit()
    primary = audit["primary"]
    assert primary["declared_tilt_beats_bbn"] is True
    assert primary["declared_tilt_beats_domination"] is False
    assert primary["required_tilt_GeV3"] > EPSILON
    assert primary["required_tilt_GeV3"] == pytest.approx(7.90e28, rel=1.0e-3)
    assert primary["tilt_over_required_tilt"] == pytest.approx(
        EPSILON / primary["required_tilt_GeV3"], rel=1e-12
    )


def test_the_audit_stays_conditional_never_a_claim():
    """Policy flags: nothing derived, nothing simulated, no measured C_wall."""
    audit = _audit()
    policy = audit["policy"]
    assert policy["physical_bias_derived_from_ptum"] is False
    assert policy["network_dynamics_simulated"] is False
    assert policy["c_wall_measured_as_scaling_coefficient"] is False
    assert policy["single_vev_delta_v_sigma_used_per_row"] is True
    assert audit["inputs"]["c_wall_is_a_measured_scaling_coefficient"] is False


def test_invalid_inputs_fail_closed():
    with pytest.raises(ValueError):
        _audit(epsilon=0.0)
    with pytest.raises(ValueError):
        _audit(c_wall=-1.0)
    with pytest.raises(ValueError):
        _audit(vev=float("nan"))
    with pytest.raises(ValueError):
        _audit(quartic_coupling=0.0)


def test_epsilon_to_delta_v_conversion_is_uniform_across_call_paths():
    """Every call path uses ``DeltaV = 2 epsilon v`` (or its exact
    small-bias equivalent) and the inverse ``epsilon = DeltaV/(2 v)``.

    No path may silently use ``epsilon v``, ``3 epsilon v``, or a
    ``C_wall``-divided variant. This is the pre-3D-experiment check the
    18 Dec 2026 review asked for: the analytic threshold the new
    simulation will rest on must be converted identically everywhere.
    """
    v, lam, eps = ANALYTIC_VEV, LAMBDA, EPSILON
    sigma = 2.0 * math.sqrt(2.0 * lam) * v**3 / 3.0
    expected_delta_v = 2.0 * eps * v

    # (1) conditional thin-wall audit: forward conversion and its inverse.
    wall = quartic_wall_bias_audit(
        quartic_coupling=lam,
        vev=v,
        linear_bias=eps,
        reduced_planck_mass=M_PL,
        hubble_bbn=H_BBN,
    )
    assert wall["vacuum_energy_bias_linear_order"] == pytest.approx(
        expected_delta_v, rel=1e-14
    )

    # (2) declared-breaking audit: same forward conversion.
    breaking = bbn_condition(PARAMS, epsilon=eps, vev=v, quartic_coupling=lam)
    assert breaking["vacuum_splitting_GeV4"] == pytest.approx(
        expected_delta_v, rel=1e-14
    )
    # Its minimum tilt is the BBN-only bound: sigma H_BBN /(2 v).
    assert breaking["minimum_tilt_GeV3"] == pytest.approx(
        sigma * H_BBN / (2.0 * v), rel=1e-12
    )

    # (3) exact tilted-minima splitting reduces to the linear 2 epsilon v.
    # Tolerance note: tilted_minima computes the two well depths by direct
    # subtraction of O(lambda v^4) ~ 1e53 GeV^4 numbers, so its splitting
    # carries ~1e-5 relative catastrophic-cancellation noise at v ~ 3e13
    # (ptum_defects uses a cancellation-free Hellmann-Feynman closed form
    # for the same quantity). The physical correction is O((eps/lambda v^3)^2)
    # and far below that floor.
    minima = tilted_minima(PARAMS, epsilon=eps, vev=v, quartic_coupling=lam)
    assert minima["vacuum_splitting_GeV4"] == pytest.approx(
        expected_delta_v, rel=1.0e-4
    )
    assert minima["splitting_over_two_epsilon_vev"] == pytest.approx(1.0, abs=1.0e-4)

    # (4) inverse conversion round-trips.
    assert required_tilt(expected_delta_v, v) == pytest.approx(eps, rel=1e-14)

    # (5) one-loop RGE path: H_ann = 2 epsilon v / sigma written out.
    rge = radiative_drift_audit(quartic_coupling=lam, vev=v, epsilon=eps, scales=2)
    assert rge["rows"][0]["hubble_at_annihilation_GeV"] == pytest.approx(
        expected_delta_v / sigma, rel=1e-12
    )

    # (6) defects path: exact vacuum_bias forward, linear inverse, same bound.
    defects = domain_wall_bias_diagnostics(
        1.0e13,
        lam,
        eps,
        hubble_bbn=H_BBN,
        reduced_planck_mass=M_PL,
    )
    assert defects["vacuum_bias"] == pytest.approx(expected_delta_v, rel=1.0e-6)
    assert defects["required_vacuum_bias_for_bbn_and_domination"] == pytest.approx(
        wall["minimum_bias_energy_for_bbn_and_no_domination"], rel=1e-12
    )
    assert defects["required_linear_source_for_bbn_and_domination"] == pytest.approx(
        wall["minimum_linear_source_magnitude"], rel=1e-12
    )

    # (7) wall-network + bias-scan paths carry the same domination-bound
    # required tilt as the thin-wall audit (all at C_wall = 1.0).
    network = {
        "vev_GeV": v,
        "C_wall_is_a_scaling_coefficient": False,
        "network_coefficient_C_wall": 1.0,
    }
    requirement = bbn_bias_requirement(PARAMS, network, hubble_bbn=H_BBN)
    assert requirement["minimum_linear_source_GeV3"] == pytest.approx(
        wall["minimum_linear_source_magnitude"], rel=1e-12
    )
    inversion = invert_requirement(
        requirement, vev=v, quartic_coupling=lam, natural_breaking_scale=v
    )
    assert inversion["total_bound"]["required_tilt_GeV3"] == pytest.approx(
        required_tilt(inversion["total_bound"]["minimum_vacuum_split_GeV4"], v),
        rel=1e-14,
    )

    # (8) the consistency audit itself.
    audit = _audit()
    assert audit["primary"]["delta_v_GeV4"] == pytest.approx(
        expected_delta_v, rel=1e-14
    )
    assert (
        audit["primary"]["required_tilt_GeV3"] * 2.0 * v
        == pytest.approx(audit["primary"]["delta_v_min_GeV4"], rel=1e-12)
    )

    # (9) the GeV^3 <-> mu^3 bridge used by every lattice experiment input
    # (bias_over_mu3 = epsilon/mu^3 in ptum_twofield_lattice).
    mu = float(PARAMS.mu)
    assert 1.57e-8 * mu**3 == pytest.approx(EPSILON, rel=1.0e-2)
    assert 2.8e-8 * mu**3 == pytest.approx(7.856e28, rel=1.0e-2)


def test_7856e28_is_the_required_tilt_not_the_vacuum_split():
    """The reported 7.856e28 GeV^3 is epsilon_psi,min — a tilt — while the
    vacuum splitting it comes from is DeltaV_min = 4.963e42 GeV^4; the two
    are different quantities related only by DeltaV = 2 epsilon v."""
    audit = _audit()
    rows = {row["name"]: row for row in audit["reference_rows"]}
    measured = rows["measured_16cube_recorded_sigma"]

    epsilon_min = measured["required_tilt_GeV3"]
    delta_v_min = measured["delta_v_min_GeV4"]
    v = measured["vev_GeV"]
    assert epsilon_min == pytest.approx(7.856e28, rel=1.0e-3)
    assert delta_v_min == pytest.approx(4.963e42, rel=1.0e-3)
    # The conversion identity, both directions.
    assert epsilon_min * 2.0 * v == pytest.approx(delta_v_min, rel=1e-12)
    assert required_tilt(delta_v_min, v) == pytest.approx(epsilon_min, rel=1e-12)
    # Units must not be interchanged: GeV^3 tilt vs GeV^4 energy.
    assert epsilon_min != pytest.approx(delta_v_min)
    # And the declared tilt is a different number again: eps -> DeltaV.
    assert 2.0 * EPSILON * v == pytest.approx(2.78e42, rel=1.0e-2)
