"""Tests for Peierls-Nabarro pinning, scaling window, and barrier-intact annihilation."""
from __future__ import annotations

import math

import pytest

from ptum_task1_simulation import PTUMParameters
from ptum_wall_annihilation import (
    box_size_scaling_comparison,
    minimal_surface_bias_annihilation,
    pinning_resolution_audit,
    spontaneous_kz_bias_check,
)


def test_pinning_resolution_audit_isolates_grid_pinning() -> None:
    audit = pinning_resolution_audit(
        PTUMParameters(V0=1.0e62),
        box_size_over_mu=4.0,
        grid_sizes=(8, 12, 16),
        tau_span=(0.0, 16.0),
        n_output_points=17,
        seed=11,
    )
    assert audit["schema"] == "ptum.pinning_resolution_audit"
    assert audit["all_in_scaling_window"] is True
    assert audit["coarsest_is_frozen"] is True
    assert audit["hamming_increases_with_resolution"] is True
    assert audit["abs_scaled_slope_increases_with_resolution"] is True
    assert audit["policy"]["peierls_nabarro_pinning_identified"] is True
    assert audit["policy"]["continuum_limit_claimed"] is False

    dx_vals = [float(r["dx_phys_over_xi_eff_final"]) for r in audit["rows"]]
    assert dx_vals[0] > dx_vals[1] > dx_vals[2]


def test_box_size_scaling_comparison_coarsens_in_window_at_lower_v0() -> None:
    comp = box_size_scaling_comparison(
        PTUMParameters(V0=1.0e60),
        box_sizes=(12.0, 16.0),
        n_cells=12,
        tau_span=(0.0, 20.0),
        n_output_points=21,
        seed=11,
    )
    assert comp["schema"] == "ptum.box_size_scaling_comparison"
    assert comp["any_window_entered"] is True
    assert comp["any_coarsening_detected"] is True
    assert comp["policy"]["c_wall_benchmark_superseded"] is False
    assert comp["policy"]["bbn_annihilation_demonstrated"] is False
    for row in comp["rows"]:
        assert int(row["domain_count_last"]) < int(row["domain_count_first"])


def test_minimal_surface_bias_annihilation_z2_symmetry_and_zero_control() -> None:
    params = PTUMParameters(V0=1.0e60)
    ctrl = minimal_surface_bias_annihilation(
        params, epsilon_over_mu3=0.0, surface="schwarz_p", n_cells=16, tau_span=(0.0, 10.0), n_output_points=21
    )
    pos_b = minimal_surface_bias_annihilation(
        params, epsilon_over_mu3=5.0, surface="schwarz_p", n_cells=16, tau_span=(0.0, 10.0), n_output_points=21
    )
    neg_b = minimal_surface_bias_annihilation(
        params, epsilon_over_mu3=-5.0, surface="schwarz_p", n_cells=16, tau_span=(0.0, 10.0), n_output_points=21
    )

    # Zero-bias negative control stays symmetric and does NOT annihilate.
    assert ctrl["barrier_intact_throughout"] is True
    assert ctrl["network_consumed_under_barrier_intact_bias"] is False
    assert 0.40 <= ctrl["positive_fraction_final"] <= 0.60
    assert ctrl["area_final_over_tau_on"] > 0.60

    # Barrier-intact nonzero bias consumes >95% of volume and >90% of wall area.
    assert pos_b["barrier_intact_throughout"] is True
    assert pos_b["abs_epsilon_over_epsilon_max"] < 0.05
    assert pos_b["network_consumed_under_barrier_intact_bias"] is True
    assert pos_b["favoured_fraction_final"] > 0.95
    assert pos_b["area_final_over_tau_on"] < 0.10
    assert pos_b["energy_balance_residual_relative"] < 1.0e-12

    # Exact Z2 antisymmetry under epsilon -> -epsilon.
    assert neg_b["network_consumed_under_barrier_intact_bias"] is True
    assert math.isclose(
        pos_b["positive_fraction_final"] + neg_b["positive_fraction_final"], 1.0, abs_tol=1.0e-6
    )
    assert math.isclose(pos_b["area_final"], neg_b["area_final"], rel_tol=1.0e-6, abs_tol=1.0e-8)
    assert pos_b["tau_favoured_95pct"] == neg_b["tau_favoured_95pct"]

    # Honest policy boundaries: controllable bias is ~10^8.5x above cosmological benchmark.
    assert pos_b["policy"]["spontaneously_formed_kibble_zurek_network"] is False
    assert pos_b["policy"]["cosmological_benchmark_bias_tested"] is False
    assert pos_b["policy"]["bbn_annihilation_demonstrated"] is False
    assert pos_b["policy"]["controllable_bias_orders_above_benchmark"] > 8.0


def test_minimal_surface_barrier_erasure_cannot_masquerade_as_annihilation() -> None:
    params = PTUMParameters(V0=1.0e60)
    huge = minimal_surface_bias_annihilation(
        params,
        epsilon_over_mu3=200.0,
        surface="schwarz_p",
        n_cells=12,
        tau_span=(0.0, 5.0),
        tau_on=1.5,
        n_output_points=11,
    )
    assert huge["abs_epsilon_over_epsilon_max"] > 1.0
    assert huge["barrier_intact_throughout"] is False
    assert huge["network_consumed_under_barrier_intact_bias"] is False

    with pytest.raises(ValueError, match="unknown surface"):
        minimal_surface_bias_annihilation(params, epsilon_over_mu3=1.0, surface="invalid")


def test_spontaneous_kz_bias_check_moves_domains_opposite_ways_with_barrier_intact() -> None:
    res = spontaneous_kz_bias_check(
        PTUMParameters(V0=1.0e60),
        epsilon_values=(0.0, 20.0, -20.0),
        box_size_over_mu=6.0,
        n_cells=16,
        tau_span=(0.0, 22.0),
        tau_on=7.0,
        n_output_points=23,
        seed=11,
    )
    assert res["schema"] == "ptum.spontaneous_kz_bias_check"
    assert res["policy"]["spontaneously_formed_kibble_zurek_network"] is True
    assert res["policy"]["quantum_vacuum_seeded"] is True
    assert res["policy"]["cosmological_benchmark_bias_tested"] is False
    assert res["policy"]["bbn_annihilation_demonstrated"] is False
    assert res["policy"]["gate5_closed"] is False

    by_eps = {float(r["epsilon_over_mu3"]): r for r in res["rows"]}
    for r in res["rows"]:
        assert r["barrier_intact_throughout"] is True
        assert float(r["abs_epsilon_over_epsilon_max"]) < 0.25
        assert int(r["domain_count_at_tau_on"]) >= 2

    # Barrier-intact opposite biases drive volume fraction strongly apart (> 25%).
    assert float(by_eps[20.0]["positive_fraction_final"]) > 0.99
    assert float(by_eps[20.0]["area_final"]) < 0.01 * float(by_eps[20.0]["area_at_tau_on"])
    assert float(by_eps[-20.0]["positive_fraction_final"]) < float(by_eps[0.0]["positive_fraction_final"]) - 0.15
    assert float(res["max_bias_opposite_sign_volume_split"]) > 0.25
