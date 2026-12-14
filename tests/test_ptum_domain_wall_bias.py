"""Regressions for conditional thin-wall bias estimates."""
import math

import pytest

from ptum_domain_wall_bias import quartic_wall_bias_audit


def _audit(**overrides):
    values = dict(
        quartic_coupling=0.2,
        vev=1.5,
        linear_bias=1e-4,
        reduced_planck_mass=2.435e18,
        hubble_bbn=1e-24,
    )
    values.update(overrides)
    return quartic_wall_bias_audit(**values)


def test_quartic_kink_tension_matches_analytic_planar_solution():
    result = _audit(linear_bias=0.0)
    expected = 2.0 * math.sqrt(2.0 * 0.2) * 1.5**3 / 3.0
    assert result["wall_tension"] == pytest.approx(expected, rel=1e-14)


def test_linear_bias_splitting_and_annihilation_scale():
    result = _audit(linear_bias=2e-5)
    delta_v = 2.0 * 2e-5 * 1.5
    assert result["vacuum_energy_bias_linear_order"] == pytest.approx(delta_v)
    assert result["annihilation_hubble_estimate"] == pytest.approx(
        delta_v / result["wall_tension"]
    )


def test_required_bias_is_maximum_of_bbn_and_domination_conditions():
    result = _audit()
    expected_delta = result["wall_tension"] * max(
        result["bbn_hubble_input"], result["wall_domination_hubble_estimate"]
    )
    assert result["minimum_bias_energy_for_bbn_and_no_domination"] == pytest.approx(
        expected_delta
    )
    assert result["minimum_linear_source_magnitude"] == pytest.approx(
        expected_delta / 3.0
    )
    expected_fraction = result["minimum_linear_source_magnitude"] / (
        0.2 * 1.5**3
    )
    assert result["minimum_required_bias_fraction"] == pytest.approx(
        expected_fraction
    )
    assert result["minimum_required_bias_within_linear_approximation"] is True


def test_required_bias_is_flagged_when_bound_exceeds_linear_regime():
    result = _audit(hubble_bbn=1e4)
    assert result["minimum_required_bias_fraction"] > 0.1
    assert result["minimum_required_bias_within_linear_approximation"] is False


def test_linear_approximation_is_explicitly_flagged_outside_small_bias_domain():
    result = _audit(linear_bias=0.5)
    assert result["linear_bias_approximation_valid"] is False
    assert result["physical_bias_derived_from_ptum"] is False
    assert result["network_dynamics_simulated"] is False


@pytest.mark.parametrize(
    "override",
    [
        {"quartic_coupling": 0.0},
        {"vev": -1.0},
        {"linear_bias": -1e-5},
        {"reduced_planck_mass": 0.0},
        {"hubble_bbn": 0.0},
        {"wall_density_coefficient": 0.0},
        {"max_linear_bias_fraction": 1.0},
        {"vev": float("nan")},
    ],
)
def test_invalid_parameters_fail_closed(override):
    with pytest.raises(ValueError):
        _audit(**override)



def test_spinodal_is_reported_for_supplied_and_required_bias():
    result = _audit(linear_bias=0.5 * 0.2 * 1.5**3, max_linear_bias_fraction=0.8)
    spinodal = 2.0 / (3.0 * math.sqrt(3.0))
    assert result["spinodal_bias_fraction"] == pytest.approx(spinodal)
    assert result["linear_bias_below_spinodal"] is False
    assert result["thin_wall_metastable_vacuum_exists_for_supplied_bias"] is False
    assert result["minimum_required_bias_below_spinodal"] is True


def test_required_bias_bound_can_exceed_spinodal():
    result = _audit(hubble_bbn=1e8)
    assert result["minimum_required_bias_fraction"] > 2.0 / (3.0 * math.sqrt(3.0))
    assert result["minimum_required_bias_below_spinodal"] is False
    assert result["thin_wall_metastable_vacuum_exists_for_required_bound"] is False


def test_annihilation_estimate_is_withheld_outside_declared_validity_domain():
    outside_linear = _audit(linear_bias=0.1)
    assert outside_linear["linear_bias_approximation_valid"] is False
    assert outside_linear["annihilation_estimate_valid"] is False
    assert outside_linear["annihilation_hubble_estimate"] is None
    assert outside_linear["annihilates_before_bbn_estimate"] is None
    assert outside_linear["annihilates_before_domination_estimate"] is None

    beyond_spinodal = _audit(
        linear_bias=0.5 * 0.2 * 1.5**3,
        max_linear_bias_fraction=0.8,
    )
    assert beyond_spinodal["thin_wall_metastable_vacuum_exists_for_supplied_bias"] is False
    assert beyond_spinodal["annihilation_estimate_valid"] is False
    assert beyond_spinodal["annihilation_hubble_estimate"] is None
