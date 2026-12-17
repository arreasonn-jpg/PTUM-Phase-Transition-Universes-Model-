"""Tests for Gate 5 1D cosmological-bias kink & 2D radiation-era KZ scaling."""
from __future__ import annotations

from ptum_gate5_continuum_bias import (
    run_1d_kink_bias_audit,
    run_2d_kz_scaling_and_annihilation,
)


def test_1d_kink_matches_relativistic_thin_wall_at_cosmological_bias() -> None:
    res = run_1d_kink_bias_audit(
        eps_over_mu3_values=(0.0, -1.57e-8, 1.57e-8, 1.0e-4, 5.0e-2),
        n_grid=2048,
        box_length=102.4,
        dt=0.02,
        t_end=40.0,
    )
    assert res["zero_bias_abs_drift"] < 1.0e-12
    assert res["max_rel_error_vs_thin_wall"] < 5.0e-3
    by_eps = {r["eps_over_mu3"]: r for r in res["rows"]}
    assert abs(float(by_eps[1.57e-8]["dx_pde"]) + float(by_eps[-1.57e-8]["dx_pde"])) < 1.0e-12
    assert res["policy"]["gate5_met"] is False


def test_2d_kz_scaling_coarsens_and_annihilates_under_barrier_intact_bias() -> None:
    unbiased = run_2d_kz_scaling_and_annihilation(
        eps_dim=0.0, seed=42, n_grid=128, dx_comoving=0.5, eta_end=60.0, dt=0.10
    )
    biased_pos = run_2d_kz_scaling_and_annihilation(
        eps_dim=0.05, seed=42, n_grid=128, dx_comoving=0.5, eta_end=60.0, dt=0.10
    )
    biased_neg = run_2d_kz_scaling_and_annihilation(
        eps_dim=-0.05, seed=42, n_grid=128, dx_comoving=0.5, eta_end=60.0, dt=0.10
    )
    assert 1.0 < float(unbiased["c_wall_2d_final"]) < 3.0
    assert biased_pos["barrier_intact"] is True
    assert float(biased_pos["positive_fraction_final"]) > 0.95
    assert float(biased_neg["positive_fraction_final"]) < 0.05
    assert float(biased_pos["area_reduction_factor"]) > 20.0
    assert unbiased["policy"]["gate5_met"] is False
