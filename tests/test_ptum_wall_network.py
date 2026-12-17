"""Tests for the 3D Z2 wall network and the bias requirement (Gate 5, step 5)."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_task1_simulation import PTUMParameters
from ptum_wall_network import (
    HUBBLE_BBN_GEV,
    bbn_bias_requirement,
    run_wall_network,
)

PARAMS = PTUMParameters(V0=1.0e64)


@pytest.fixture(scope="module")
def network():
    return run_wall_network(
        PARAMS, n_cells=16, box_size_over_mu=8.0, tau_span=(0.0, 20.0),
        n_output_points=101,
    )


def test_walls_form_when_the_spinodal_completes(network):
    """The variance jumps from the vacuum value to the broken-phase value.

    A wall network needs domains first. The jump in ``<psi^2>`` from a fraction of
    a per cent of ``v^2`` to the full broken-phase value is the formation event,
    and it happens within about one mu-time of the crossing.
    """
    assert network["variance_jump"] > 100.0
    assert network["formation_psi_over_psi0"] < 0.1
    assert 0.0 <= network["formation_tau"] < 0.3 * float(network["tau"][-1])
    assert network["policy"]["network_dynamics_simulated"] is True
    assert network["policy"]["bias_included"] is False
    assert network["energy_balance_residual_relative"] < 1.0e-12


def test_the_area_falls_by_dilution_and_the_network_does_not_vanish(network):
    """The falling area is ``1/a`` dilution of a frozen network, not coarsening.

    Step 5 read the negative slope as coarsening. The diagnostics say otherwise:
    the comoving area ``A a`` is constant, the sign structure never changes, and
    the slope magnitude equals the expansion exponent. The network is frozen
    because the box is superhorizon, and it cannot vanish for the same reason.
    """
    area = np.asarray(network["wall_area_density_over_mu"])
    assert network["network_regime"] == "frozen_superhorizon"
    assert network["policy"]["coarsening_measured"] is False
    assert network["policy"]["area_fall_is_dilution"] is True
    diagnostics = network["coarsening_diagnostics"]
    assert abs(diagnostics["scaled_area_slope"]) < 0.02
    assert diagnostics["sign_structure_frozen"] is True
    assert diagnostics["sign_mask_frozen"] is True
    assert diagnostics["sign_mask_hamming_max"] == 0.0
    assert diagnostics["wall_translation_detected"] is False
    assert diagnostics["topology"]["domain_count_first"] == (
        diagnostics["topology"]["domain_count_last"]
    )
    assert diagnostics["topology"]["euler_characteristic_abs_drift"] == 0
    assert diagnostics["structure_factor"]["spectrum_l1_drift"] == 0.0
    assert diagnostics["coarsening_detected"] is False
    assert diagnostics["slope_accounted_for_by_expansion"] is True
    # The retained index is the expansion exponent with a minus sign.
    assert network["coarsening_index"] == pytest.approx(
        -diagnostics["expansion_exponent"], abs=0.15
    )
    assert 0.0 < network["residual_over_peak"] < 0.3
    assert area[-1] < 0.5 * np.max(area)
    assert network["residual_area_density_over_mu"] > 0.0
    assert network["policy"]["network_can_vanish_in_periodic_box"] is False


def test_the_network_coefficient_is_not_a_scaling_coefficient(network):
    """``A/H`` is reported, and it is refused as a measurement of ``C_wall``.

    A scaling coefficient needs a scaling network. This box has none, so the
    ratio belongs to a frozen configuration and cannot corroborate ``C_wall = 1``.
    The requirement therefore defaults to the conservative value and says which
    value it used and why.
    """
    coefficient = float(network["network_coefficient_C_wall"])
    assert np.isfinite(coefficient) and coefficient > 0.0
    expected = float(network["residual_area_density_over_mu"]) / float(
        network["hubble_over_mu"][-1]
    )
    assert coefficient == pytest.approx(expected)
    assert network["C_wall_is_a_scaling_coefficient"] is False

    default = bbn_bias_requirement(PARAMS, network)
    assert default["wall_density_coefficient"] == pytest.approx(1.0)
    assert "not a scaling coefficient" in default["coefficient_source"]
    explicit = bbn_bias_requirement(PARAMS, network, wall_density_coefficient=1.0)
    assert explicit["wall_density_coefficient"] == pytest.approx(1.0)
    assert explicit["coefficient_source"] == "caller supplied"
    assert explicit["minimum_vacuum_split_GeV4"] == pytest.approx(
        default["minimum_vacuum_split_GeV4"]
    )
    assert float(network["vev_over_mu"]) > 1.0


def test_requirement_reproduces_the_documented_benchmark(network):
    """With ``C_wall = 1`` the module returns the published numbers.

    This is a regression check against the conditional benchmark recorded in
    ``PTUM_CLAIM_BOUNDARY.md``: tension 9.42809e39 GeV^3, H_dom 530.035 GeV,
    minimum source 7.90130e28 GeV^3. Agreement to a few tenths of a per cent
    comes from using the measured VEV rather than the analytic one.
    """
    audit = bbn_bias_requirement(PARAMS, network, wall_density_coefficient=1.0)
    assert audit["wall_tension_GeV3"] == pytest.approx(9.42809e39, rel=0.01)
    assert audit["wall_domination_hubble_GeV"] == pytest.approx(530.035, rel=0.01)
    assert audit["minimum_linear_source_GeV3"] == pytest.approx(7.90130e28, rel=0.01)
    assert audit["bbn_hubble_GeV"] == pytest.approx(HUBBLE_BBN_GEV, rel=1.0e-6)


def test_requirement_is_a_bound_not_a_derivation(network):
    """The bias required is minute, so the open question is its existence.

    ``H_dom`` exceeds ``H_BBN`` by more than twenty orders of magnitude, so wall
    domination, not BBN, sets the requirement. The required splitting is a tiny
    fraction of ``V0`` either way, and the module states that the bias is not
    derived from PTUM.
    """
    audit = bbn_bias_requirement(PARAMS, network)
    assert audit["which_bound_controls"] == "wall_domination"
    assert audit["wall_domination_hubble_GeV"] > 1.0e10 * audit["bbn_hubble_GeV"]
    assert audit["minimum_split_over_V0"] < 1.0e-12
    assert audit["requirement_is_small"] is True
    assert audit["bias_derived_from_ptum"] is False
    assert "dimension-five operator" in audit["interpretation"]
