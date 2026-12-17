"""Tests for finite-scheme renormalization and reference-vacuum checks (§5.2)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from ptum_renormalization_scheme import (
    analytic_lattice_tadpole_variance,
    normal_ordered_force,
    reference_scheme_shift_quartic,
    renormalization_scheme_audit,
)
from ptum_task1_simulation import PTUMParameters


def test_analytic_tadpole_matches_mc_and_quadratically_diverges() -> None:
    params = PTUMParameters(V0=1.0e64)
    audit = renormalization_scheme_audit(
        params,
        grid_sizes=(8, 16, 24, 32),
        n_realizations=24,
        seed=20261216,
    )
    assert audit["schema"] == "ptum.renormalization_scheme_audit"
    assert audit["vacuum_variance_cutoff_slope"] > 1.8
    assert audit["joint_observable_consistency"]["max_v0_mc_vs_analytic_zscore"] < 4.0
    crit = audit["critical_delta_lambda_equals_lambda"]
    assert 20.0 < crit["n_crit_at_box"] < 28.0
    assert crit["exceeds_bare_coupling_on_finest"] is True
    assert abs(crit["finest_delta_lambda_over_lambda"]) > 1.5


def test_mass_difference_is_logarithmic_and_joint_observables_flatten() -> None:
    params = PTUMParameters(V0=1.0e64)
    audit = renormalization_scheme_audit(
        params,
        grid_sizes=(8, 16, 24, 32),
        n_realizations=24,
        seed=20261216,
    )
    assert audit["mass_diff_log_log_slope"] < audit["vacuum_variance_cutoff_slope"]
    assert audit["mass_diff_r2_vs_log_cutoff"] > 0.98
    joint = audit["joint_observable_consistency"]
    assert joint["all_observables_consistent"] is True
    assert abs(joint["energy_no_slope_in_cutoff"]) < 0.1
    assert abs(joint["normal_ordered_force_slope_in_cutoff"]) < 0.1
    assert joint["bare_force_slope_in_cutoff"] > 0.5
    assert joint["max_energy_plus_pressure_residual"] == 0.0
    assert joint["max_energy_force_derivative_rel_residual"] < 1.0e-8


def test_reference_scheme_shift_exact_and_policy_honest() -> None:
    params = PTUMParameters(V0=1.0e64)
    audit = renormalization_scheme_audit(
        params,
        grid_sizes=(8, 16, 24),
        n_realizations=12,
        seed=7,
    )
    assert audit["max_scheme_matching_relative_residual"] < 1.0e-12
    assert audit["policy"]["analytic_tadpole_matches_ensemble_convention"] is True
    assert audit["policy"]["finite_scheme_shift_verified"] is True
    assert audit["policy"]["two_loop_matching_done"] is False
    assert audit["policy"]["interacting_time_dependent_renormalization_done"] is False
    assert audit["policy"]["continuum_limit_claimed"] is False

    # Direct negative/boundary check on reference_scheme_shift_quartic.
    rng = np.random.default_rng(1)
    sample = rng.normal(0.4, 0.3, size=(8, 8, 8))
    shift = reference_scheme_shift_quartic(sample, 0.09, 0.25)
    assert abs(shift["raw_scheme_difference"]) > 1.0e-2
    assert shift["scheme_matching_relative_residual"] < 1.0e-13
    assert math.isclose(shift["delta_lambda_finite_over_lambda"], 6.0 * (0.25 - 0.09))

    with pytest.raises(ValueError, match="non-negative"):
        normal_ordered_force(sample, -1.0)
    with pytest.raises(ValueError, match="exactly one"):
        analytic_lattice_tadpole_variance(
            params, n_cells=8, box_size_over_mu=8.0, phi_gev=params.Phi_c * 1.05, mass_over_mu=1.0
        )
