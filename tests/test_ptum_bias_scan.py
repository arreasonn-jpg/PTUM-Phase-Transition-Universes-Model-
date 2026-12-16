"""Tests for inverting the wall-network bound into a Z2-breaking requirement."""
from __future__ import annotations

import math

import pytest

from ptum_bias_scan import invert_requirement, required_tilt
from ptum_task1_simulation import PTUMParameters
from ptum_wall_network import HUBBLE_BBN_GEV, bbn_bias_requirement, run_wall_network

BENCHMARK_VEV = 3.162277660168379e13  # v = m_psi/sqrt(lambda_psi), m_psi = 1e13
BENCHMARK_SIGMA = 9.42809e39
BENCHMARK_SPLIT = 5.0e42


@pytest.fixture(scope="module")
def benchmark_requirement():
    """The documented benchmark, assembled without running the lattice.

    Tension 9.42809e39 GeV^3, H_dom 530.035 GeV and a required split near
    5e42 GeV^4 are the numbers recorded in ``PTUM_CLAIM_BOUNDARY.md``; using them
    here keeps the arithmetic tests fast and independent of a lattice run.
    """
    return {
        "wall_tension_GeV3": BENCHMARK_SIGMA,
        "bbn_hubble_GeV": HUBBLE_BBN_GEV,
        "wall_domination_hubble_GeV": 530.035,
        "minimum_vacuum_split_GeV4": BENCHMARK_SPLIT,
        "which_bound_controls": "wall_domination",
    }


@pytest.fixture(scope="module")
def inversion(benchmark_requirement):
    return invert_requirement(
        benchmark_requirement,
        vev=BENCHMARK_VEV,
        quartic_coupling=0.1,
        natural_breaking_scale=BENCHMARK_VEV,
    )


def test_required_tilt_is_the_double_well_result():
    """``epsilon = DeltaV/(2v)``, with the validation that makes it usable."""
    assert required_tilt(2.0e42, 1.0e13) == pytest.approx(1.0e29)
    with pytest.raises(ValueError):
        required_tilt(0.0, 1.0e13)
    with pytest.raises(ValueError):
        required_tilt(1.0e42, -1.0)


def test_tilt_is_a_minute_fraction_of_the_critical_tilt(inversion):
    """The required tilt is ~1e-11 of ``lambda v^3``, matching the benchmark.

    The documented estimate quotes 6.49e-11 epsilon_crit; the value here is within
    a factor of five, the difference being which VEV and tension are used.
    """
    tilt = inversion["total_bound"]["tilt_over_critical_tilt"]
    assert 1.0e-12 < tilt < 3.0e-10
    assert inversion["total_bound"]["split_over_barrier"] < 1.0e-8
    assert inversion["total_bound"]["split_scale_GeV"] == pytest.approx(4.0e10, rel=0.3)


def test_no_sm_operator_supplies_the_domination_bound(inversion):
    """Both SM routes miss by at least ten orders of magnitude.

    The portal is a dimension-3 tadpole and needs no ``1/Lambda``; it is the least
    suppressed candidate, and it still needs a coefficient ~5e10 times the natural
    breaking scale. The fermionic dimension-5 route is worse by another seven
    orders at the smallest cutoff allowed.
    """
    assert inversion["sm_operators_can_supply_the_bias"] is False
    assert inversion["total_bound"]["higgs_portal_viable"] is False
    assert inversion["total_bound"]["fermion_route_viable"] is False
    assert inversion["portal_gap_dex"] > 8.0
    assert inversion["fermion_gap_dex"] > 12.0
    best = inversion["total_bound"]["best_fermion_route"]
    assert best["required_yukawa"] > 1.0e5
    assert best["cutoff_GeV"] == pytest.approx(BENCHMARK_VEV)


def test_the_bbn_only_bound_is_trivially_satisfied(inversion):
    """Dropping the domination requirement changes the answer completely.

    Twenty-five orders separate ``H_dom`` from ``H_BBN``, so a bound that only
    demands annihilation before BBN needs a portal coefficient of ~0.05 GeV or a
    Yukawa of ~1e-19: essentially any explicit breaking would do. This is why the
    fork is reported instead of a single verdict.
    """
    bbn = inversion["bbn_only_bound"]
    assert bbn["higgs_portal_viable"] is True
    assert bbn["fermion_route_viable"] is True
    assert bbn["higgs_portal_coefficient_GeV"] < 1.0
    assert inversion["fork"]["bbn_only_is_trivially_satisfied"] is True
    assert inversion["fork"]["domination_is_the_binding_requirement"] is True
    ratio = (
        inversion["total_bound"]["required_tilt_GeV3"]
        / bbn["required_tilt_GeV3"]
    )
    assert ratio > 1.0e20


def test_smaller_cutoffs_help_but_not_enough(inversion):
    """The Wilson coefficient scales with the cutoff, and the gap survives.

    ``C = y sqrt(2) Lambda/v_H``, so lowering ``Lambda`` lowers the requirement
    linearly while the shortfall is eighteen orders at the natural cutoff. Taking
    ``Lambda`` down to the wall scale is the smallest value the EFT allows.
    """
    rows = inversion["total_bound"]["fermion_rows"]
    by_cutoff = {}
    for row in rows:
        by_cutoff.setdefault(row["cutoff_GeV"], []).append(row["required_wilson"])
    smallest = min(by_cutoff)
    largest = max(by_cutoff)
    assert min(by_cutoff[smallest]) < min(by_cutoff[largest])
    assert min(by_cutoff[smallest]) > 1.0e10


def test_the_measured_network_reproduces_the_gap():
    """End to end: lattice -> requirement -> inversion, with measured inputs.

    The measured ``C_wall`` and VEV move the numbers by tens of per cent, not by
    orders, so the conclusion drawn from the benchmark holds for the simulated
    network as well.
    """
    params = PTUMParameters(V0=1.0e64)
    network = run_wall_network(
        params, n_cells=12, box_size_over_mu=8.0, tau_span=(0.0, 20.0),
        n_output_points=81,
    )
    requirement = bbn_bias_requirement(params, network)
    result = invert_requirement(
        requirement,
        vev=network["vev_GeV"],
        quartic_coupling=params.lambda_psi,
        natural_breaking_scale=network["vev_GeV"],
    )
    assert result["controlling_bound"] == "wall_domination"
    assert result["sm_operators_can_supply_the_bias"] is False
    assert 8.0 < result["portal_gap_dex"] < 14.0
    assert result["fermion_gap_dex"] > 15.0
    assert result["bias_derived_from_ptum"] is False
    assert "wall-domination problem" in result["interpretation"]
    assert math.isfinite(result["portal_gap_dex"])
