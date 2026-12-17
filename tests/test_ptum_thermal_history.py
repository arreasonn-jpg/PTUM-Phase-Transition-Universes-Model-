"""Tests for temperature-dependent g_*(T)/g_{*s}(T) thermal history and BBN scan (Gate 8)."""
from __future__ import annotations

import math

import pytest

from ptum_thermal_history import (
    entropy_density_sm,
    integrate_thermal_reheating_history,
    radiation_density_sm,
    scan_reheating_widths_bbn,
    sm_effective_dof,
    temperature_from_radiation_density,
)


def test_sm_dof_asymptotics_monotonicity_and_inversion() -> None:
    g_uv, gs_uv = sm_effective_dof(1.0e4)
    g_qcd, gs_qcd = sm_effective_dof(1.0)
    g_mev, gs_mev = sm_effective_dof(1.0e-2)
    g_ir, gs_ir = sm_effective_dof(1.0e-5)

    assert math.isclose(g_uv, 106.75, abs_tol=0.1)
    assert math.isclose(gs_uv, 106.75, abs_tol=0.1)
    assert 50.0 < g_qcd < 75.0
    assert math.isclose(g_mev, 10.75, abs_tol=0.3)
    assert math.isclose(g_ir, 3.363, abs_tol=0.05)
    assert math.isclose(gs_ir, 3.909, abs_tol=0.05)
    assert g_uv > g_qcd > g_mev > g_ir
    assert gs_uv > gs_qcd > gs_mev > gs_ir

    for t in (1.0e-5, 5.0e-4, 0.17, 1.0, 100.0, 1.0e5):
        rho = radiation_density_sm(t)
        assert math.isclose(temperature_from_radiation_density(rho), t, rel_tol=1.0e-10)
        assert entropy_density_sm(t) > 0.0

    with pytest.raises(ValueError, match="positive"):
        sm_effective_dof(0.0)


def test_comoving_entropy_conserved_across_qcd_and_ee_drops() -> None:
    # Choose moderate initial radiation well above QCD (10 GeV) with fast decay
    # so decay completes quickly, then cools across QCD (~170 MeV) and e+e- (~0.35 MeV).
    rho_c0 = radiation_density_sm(10.0)
    gamma = 1.0e-16  # Gamma/H_0 ~ 2.5: smooth resolved decay well above QCD
    run = integrate_thermal_reheating_history(
        rho_c0,
        gamma,
        condensate_equation_of_state=1.0 / 3.0,
        max_efolds=18.0,
        n_output_points=1025,
    )
    assert run["max_energy_continuity_relative_residual"] < 1.0e-3
    # g_{*s} drops by > 20x across QCD + e+e-, yet S_com = a^3 s(T) stays constant!
    assert float(run["post_decay_g_star_s_drop_factor"]) > 20.0
    assert float(run["post_decay_a3T3_ratio"]) > 20.0
    assert float(run["post_decay_comoving_entropy_drift_relative"]) < 1.0e-6
    assert run["policy"]["gate8_met"] is False
    assert run["policy"]["wilson_coefficients_derived"] is False


def test_bbn_width_scan_separates_low_and_high_widths() -> None:
    scan = scan_reheating_widths_bbn(
        initial_condensate_density_gev4=1.0e48,
        log10_gamma_gev_values=(-26.0, -22.0, -16.0, -8.0),
        mediator_mass_gev=1.0e12,
        cutoff_gev=1.0e15,
    )
    rows = scan["rows"]
    assert rows[0]["bbn_compatible"] is False
    assert rows[-1]["bbn_compatible"] is True
    assert rows[-1]["t_at_h_equals_gamma_gev"] > rows[-2]["t_at_h_equals_gamma_gev"]
    assert scan["policy"]["t_reh_computed_not_chosen"] is True
    assert scan["policy"]["gate8_met"] is False
