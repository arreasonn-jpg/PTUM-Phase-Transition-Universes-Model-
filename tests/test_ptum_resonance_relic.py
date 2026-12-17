"""Tests for backreacting expanding-FRW resonance, relic budget, and Floquet invariants."""
from __future__ import annotations

import math

import numpy as np
import pytest

from ptum_floquet import floquet_diagnostic, mathieu_parameters, monodromy_matrix
from ptum_resonance_relic import (
    compute_relic_abundance_budget,
    resonance_grid_convergence,
    run_backreacting_resonance,
)


def test_floquet_monodromy_det_and_narrow_resonance_scaling() -> None:
    A_k, q = mathieu_parameters(
        g_dm=0.2,
        phi_res_amplitude=1.0,
        omega_res=1.0,
        k_comoving=0.95,
        m_chi=0.0,
    )
    M = monodromy_matrix(A_k, q)
    assert math.isclose(float(np.linalg.det(M)), 1.0, rel_tol=1.0e-8, abs_tol=1.0e-8)
    # Narrow resonance peak at A_k = 1 gives mu_z / |q| -> 0.5 for small |q|.
    diag = floquet_diagnostic(1.0, 0.05)
    assert diag["unstable"] is True
    assert math.isclose(float(diag["mu_z"]) / 0.05, 0.5, rel_tol=0.02)


def test_backreaction_suppresses_runaway_and_conserves_energy_and_wronskian() -> None:
    k = np.linspace(0.05, 2.0, 32)
    lin = run_backreacting_resonance(
        g_dm=4.0,
        m_chi_over_omega=0.1,
        phi_amp_over_omega=1.0,
        t_end_omega=20.0,
        k_over_omega=k,
        include_backreaction=False,
        coupling_mode_norm=1.0e-1,
    )
    br = run_backreacting_resonance(
        g_dm=4.0,
        m_chi_over_omega=0.1,
        phi_amp_over_omega=1.0,
        t_end_omega=20.0,
        k_over_omega=k,
        include_backreaction=True,
        coupling_mode_norm=1.0e-1,
    )
    # Negative control: zero coupling produces no particles.
    zero = run_backreacting_resonance(
        g_dm=0.0,
        m_chi_over_omega=0.5,
        phi_amp_over_omega=1.0,
        t_end_omega=10.0,
        k_over_omega=k,
        include_backreaction=True,
    )
    assert br["n_chi_comoving_final"] > 1.0e-3
    assert br["n_chi_comoving_final"] < 0.2 * lin["n_chi_comoving_final"]
    assert br["max_wronskian_error"] < 1.0e-6
    assert br["minkowski_energy_drift_relative"] < 1.0e-6
    assert br["max_continuity_residual_relative"] < 1.0e-5
    assert abs(zero["n_chi_comoving_final"]) < 1.0e-7
    assert br["policy"]["hartree_mean_field_only"] is True
    assert br["policy"]["rescattering_included"] is False
    assert br["policy"]["gate5_closed"] is False
    assert br["policy"]["ptum_relic_abundance_claimed"] is False


def test_expanding_resonance_grid_convergence_and_relic_budget() -> None:
    k = np.linspace(0.05, 2.0, 24)
    exp_br = run_backreacting_resonance(
        g_dm=4.0,
        m_chi_over_omega=0.1,
        phi_amp_over_omega=1.0,
        t_end_omega=16.0,
        k_over_omega=k,
        include_backreaction=True,
        reduced_planck_over_omega=10.0,
        coupling_mode_norm=1.0e-1,
        n_output_points=401,
    )
    assert exp_br["expanding"] is True
    assert exp_br["scale_factor"][-1] > 1.3
    assert exp_br["max_wronskian_error"] < 1.0e-6
    assert exp_br["max_continuity_residual_relative"] < 1.0e-3

    conv = resonance_grid_convergence(
        g_dm=4.0,
        m_chi_over_omega=0.1,
        phi_amp_over_omega=1.0,
        t_end_omega=16.0,
        n_k_values=(16, 32, 64),
        coupling_mode_norm=1.0e-1,
    )
    assert conv["finest_pair_relative_diff_n_chi"] < 1.0e-3
    assert conv["policy"]["ptum_relic_abundance_claimed"] is False

    rb = compute_relic_abundance_budget(
        n_chi_comoving_at_end=1.0e20,
        scale_factor_at_end=2.0,
        m_chi_gev=1.0e3,
        temperature_reh_gev=1.0e10,
        dilution_factor_after_end=0.5,
    )
    rb_nodil = compute_relic_abundance_budget(
        n_chi_comoving_at_end=1.0e20,
        scale_factor_at_end=2.0,
        m_chi_gev=1.0e3,
        temperature_reh_gev=1.0e10,
        dilution_factor_after_end=1.0,
    )
    assert math.isclose(rb["omega_chi_h2"], 0.5 * rb_nodil["omega_chi_h2"], rel_tol=1.0e-12)
    assert rb["policy"]["parameterized_bookkeeping_only"] is True
    assert rb["policy"]["ptum_relic_abundance_claimed"] is False

    with pytest.raises(ValueError, match="dilution"):
        compute_relic_abundance_budget(
            n_chi_comoving_at_end=1.0,
            scale_factor_at_end=1.0,
            m_chi_gev=1.0,
            temperature_reh_gev=1.0,
            dilution_factor_after_end=1.5,
        )
