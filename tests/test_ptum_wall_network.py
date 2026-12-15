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


def test_the_network_coarsens_but_does_not_vanish(network):
    """Area falls as a power law and stops well above zero.

    In a periodic box a winding configuration cannot disappear without a bias, so
    the residual is a residual. Reporting it as a decay to zero would be the
    mistake the periodic topology invites.
    """
    area = np.asarray(network["wall_area_density_over_mu"])
    assert -1.5 < network["coarsening_index"] < -0.2
    assert 0.0 < network["residual_over_peak"] < 0.3
    assert area[-1] < 0.5 * np.max(area)
    assert network["residual_area_density_over_mu"] > 0.0
    assert network["policy"]["network_can_vanish_in_periodic_box"] is False


def test_network_coefficient_is_measured_not_assumed(network):
    """``C_wall`` is read off the run, and it lands near the conservative value.

    ``rho_wall = C_wall sigma H`` with ``C_wall`` of order one is the usual
    scaling assumption. Here it is computed as ``A/H`` from the simulation, and
    the measured 0.72 means the assumption was reasonable rather than lucky.
    """
    coefficient = float(network["network_coefficient_C_wall"])
    assert np.isfinite(coefficient) and coefficient > 0.0
    expected = float(network["residual_area_density_over_mu"]) / float(
        network["hubble_over_mu"][-1]
    )
    assert coefficient == pytest.approx(expected)
    assert 0.1 < coefficient < 5.0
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
