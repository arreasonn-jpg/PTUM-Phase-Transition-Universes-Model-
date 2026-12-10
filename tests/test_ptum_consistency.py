"""Regression tests for PTUM homogeneous energy bookkeeping and diagnostics."""
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from ptum_full_grid_convergence import (
    EXPECTED_ROWS as FULL_GRID_EXPECTED_ROWS,
    N_POINTS as FULL_GRID_N_POINTS,
    RTOL as FULL_GRID_RTOL,
    ATOL as FULL_GRID_ATOL,
    MAX_RHS_EVALUATIONS as FULL_GRID_MAX_RHS,
    json_safe as full_grid_json_safe,
)
from ptum_scan_convergence import (
    CASES as CONVERGENCE_CASES,
    OUTPUT_GRIDS,
    TOLERANCE_LEVELS,
    TARGETED_GRID_LIMITS,
    TARGETED_TOLERANCE_LIMITS,
    _compare_records,
    _finite_float,
    relative_difference,
)

from ptum_task1_simulation import (
    DEFAULT_MAX_RHS_EVALUATIONS,
    RHSWorkBudgetExceeded,
    RHSIntegrationError,
    PTUMParameters,
    background_equations,
    dimensionless_state_scales,
    dimensionless_state_scale_metadata,
    dimensionless_background_equations,
    M_PL,
    meff_sq_psi,
    veff_phi,
    dveff_dphi,
    rho_phi,
    rho_psi,
    rho_total,
    pressure_phi,
    pressure_psi,
    hubble_rate,
    compute_quartic_dominance,
    compute_quartic_virial_ratio,
    compute_quadratic_virial_ratio,
    waterfall_transfer_rate,
    w_psi,
    psi_minimum_potential,
    psi_minimum_squared,
    psi_excitation_potential,
    psi_excitation_energy,
    psi_excitation_pressure,
    waterfall_excitation_transfer_rate,
    InitialConditions,
    create_initial_conditions,
    run_simulation,
    compute_time_averaged_w,
    compute_dense_cycle_diagnostics,
    classify_outcome,
    run_parameter_scan,
    save_results,
)


def _add_fast_adiabatic_oscillation_history(result, hubble=0.01, t_end=100.0):
    t = np.linspace(0.0, t_end, 10001)
    result.update({
        "t": t,
        "H": np.full_like(t, hubble),
        "psi": np.cos(t),
        "psi_dot": -np.sin(t),
    })
    return result


def _minimal_successful_scan_row(*, classification=None, scan_metadata=None):
    """Return a complete two-sample success record for strict-JSON tests."""
    return {
        "success": True,
        "classification": classification or {
            "regime": "insufficient_oscillation_data",
            "quartic_achieved": False,
            "w_final": float("nan"),
            "Q_final": float("nan"),
            "virial_final": float("nan"),
            "n_oscillations": 0,
        },
        "ic_params": {"psi_init": 0.0, "psi_dot_init": 0.0, "phi_offset": 0.0},
        "scan_metadata": scan_metadata or {},
        "psi": np.array([0.0, 0.0]),
        "psi_dot": np.array([0.0, 0.0]),
        "Phi": np.array([1.0, 1.0]),
        "Phi_dot": np.array([0.0, 0.0]),
        "H": np.array([1.0, 1.0]),
        "rho_total": np.array([1.0, 1.0]),
        "w_psi_exc": np.array([np.nan, np.nan]),
        "Q": np.array([np.nan, np.nan]),
        "virial_ratio": np.array([np.nan, np.nan]),
        "continuity_residual_relative": np.array([0.0, 0.0]),
        "continuity_residual_finite_difference_background_relative": np.array([0.0, 0.0]),
    }


def test_interaction_energy_is_counted_exactly_once():
    p = PTUMParameters(V0=2.0e50, m_psi=3.0e8, lambda_psi=0.2)
    phi, phi_dot, psi, psi_dot = 1.01 * p.Phi_c, 2.0e7, 4.0e5, 5.0e6
    expected = (
        0.5 * phi_dot**2
        + veff_phi(phi, p)
        + 0.5 * psi_dot**2
        + 0.5 * meff_sq_psi(phi, p) * psi**2
        + 0.25 * p.lambda_psi * psi**4
    )
    assert rho_total(phi, phi_dot, psi, psi_dot, p) == pytest.approx(expected)
    assert rho_phi(phi, phi_dot, psi, p) == pytest.approx(
        0.5 * phi_dot**2 + veff_phi(phi, p)
    )


def test_friedmann_rate_uses_single_total_density():
    p = PTUMParameters(V0=2.0e50, m_psi=3.0e8, lambda_psi=0.2)
    phi, phi_dot, psi, psi_dot = 1.01 * p.Phi_c, 2.0e7, 4.0e5, 5.0e6
    expected = np.sqrt(rho_total(phi, phi_dot, psi, psi_dot, p) / (3.0 * M_PL**2))
    assert hubble_rate(phi, phi_dot, psi, psi_dot, p) == pytest.approx(expected)


def test_quartic_diagnostic_uses_local_phi_history():
    p = PTUMParameters(V0=2.0e50, m_psi=3.0e8, lambda_psi=0.2)
    t = np.linspace(0.0, 8.0 * np.pi, 4001)
    psi = 2.0e5 * np.sin(t)
    psi_dot = 2.0e5 * np.cos(t)
    phi = np.full_like(t, 1.01 * p.Phi_c)
    q = compute_quartic_dominance(t, psi, psi_dot, p, phi)
    assert np.isfinite(q).any()
    assert np.isnan(q).any()


def test_quartic_diagnostic_marks_nonoscillatory_history_unavailable():
    p = PTUMParameters()
    t = np.linspace(0.0, 1.0, 100)
    psi = np.ones_like(t)
    psi_dot = np.zeros_like(t)
    q = compute_quartic_dominance(t, psi, psi_dot, p, np.full_like(t, 1.01 * p.Phi_c))
    assert np.isnan(q).all()


def test_scalar_pressure_and_density_are_consistent_components():
    p = PTUMParameters(V0=2.0e50, m_psi=3.0e8, lambda_psi=0.2)
    phi, phi_dot, psi, psi_dot = 1.01 * p.Phi_c, 2.0e7, 4.0e5, 5.0e6
    rho = rho_phi(phi, phi_dot, psi, p) + rho_psi(phi, psi, psi_dot, p)
    pressure = pressure_phi(phi, phi_dot, p) + pressure_psi(phi, psi, psi_dot, p)
    assert np.isfinite(rho + pressure)



def test_quartic_virial_ratio_is_defined_only_on_complete_half_cycles():
    p = PTUMParameters(lambda_psi=0.1)
    t = np.linspace(0.0, 8.0 * np.pi, 4001)
    psi = np.sin(t)
    psi_dot = np.cos(t)
    ratio = compute_quartic_virial_ratio(t, psi, psi_dot, p)
    assert np.isfinite(ratio).any()
    assert np.isnan(ratio).any()



def test_vacuum_dominated_near_static_background_satisfies_frw_continuity_diagnostic():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=0.0,
        psi=0.0,
        psi_dot=0.0,
    )
    t = np.linspace(0.0, 1.0e-9, 101)
    result = run_simulation(p, ic, (t[0], t[-1]), t_eval=t)
    assert result["success"]
    assert np.allclose(
        result["rho_phi_split"] + result["rho_psi_exc"],
        result["rho_total"], rtol=1.0e-12, atol=1.0e-30
    )
    assert np.allclose(
        result["p_phi_split"] + result["p_psi_exc"],
        result["p_total"], rtol=1.0e-12, atol=1.0e-30
    )
    assert np.allclose(result["Q_psi_exc0"] + result["Q_Phi_split0"], 0.0)
    # The chain-rule residual must vanish for the near-static background.
    assert np.max(np.abs(result["continuity_residual_relative"])) < 1.0e-10
    assert np.max(np.abs(result["continuity_residual_background_relative"])) < 1.0e-10
    assert np.max(np.abs(result["continuity_residual_finite_difference_background_relative"])) < 1.0e-6
    # The sampled finite-difference estimate is retained separately; its
    # local normalization is ill-conditioned when rho is vacuum dominated.
    assert result["continuity_residual_finite_difference"].shape == t.shape
    assert result["continuity_residual_finite_difference_relative"].shape == t.shape



def test_frw_chain_rule_residual_closes_for_evolving_two_field_solution():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=1.0e20,
        psi=1.0e4,
        psi_dot=1.0e8,
    )
    t = np.linspace(0.0, 1.0e-9, 101)
    result = run_simulation(p, ic, (t[0], t[-1]), t_eval=t)
    assert result["success"]
    assert np.max(np.abs(result["continuity_residual_relative"])) < 1.0e-10
    assert np.max(np.abs(result["continuity_residual_background_relative"])) < 1.0e-10
    assert np.max(np.abs(result["continuity_residual_finite_difference_background_relative"])) < 1.0e-6
    assert np.max(np.abs(result["Phi"] - result["Phi"][0])) > 0.0
    assert np.max(np.abs(result["psi"] - result["psi"][0])) > 0.0



def test_cycle_averaged_equation_of_state_is_ratio_of_averages():
    t = np.arange(5.0)
    psi_dot = np.array([1.0, 1.0, -1.0, -1.0, 1.0])
    pressure = np.array([0.0, 4.0, 3.0, 2.0, 0.0])
    density = np.array([1.0, 2.0, 6.0, 2.0, 1.0])
    w_avg, t_avg = compute_time_averaged_w(t, pressure, density, psi_dot)

    # The first complete half-cycle uses indices 1, 2, 3:
    # <p>/<rho> = (4+3+2)/(2+6+2) = 0.9.
    assert w_avg[0] == pytest.approx(0.9)
    assert t_avg[0] == pytest.approx(2.0)
    # This differs from mean(p/rho), which would be 1.0 here.
    assert w_avg[0] != pytest.approx(np.mean(pressure[1:4] / density[1:4]))



def test_regime_classifier_uses_late_time_diagnostics():
    result = {
        "success": True,
        "w_psi_avg": np.array([0.0, 0.1, 0.2, 1.0 / 3.0, 1.0 / 3.0]),
        "Q": np.concatenate([np.zeros(80), np.full(20, 10.0)]),
        "virial_ratio": np.concatenate([np.full(80, 0.2), np.ones(20)]),
    }
    _add_fast_adiabatic_oscillation_history(result)
    classification = classify_outcome(result, PTUMParameters())
    assert classification["regime"] == "quartic"
    assert classification["quartic_achieved"]
    assert classification["Q_final"] == pytest.approx(10.0)
    assert classification["virial_final"] == pytest.approx(1.0)
    assert classification["H_over_omega_max"] < 0.1
    assert classification["n_late_half_cycles"] >= 3



def test_fuel_potential_exponent_is_dimensionless_and_threshold_is_independent():
    p = PTUMParameters(V0=3.0e50, lambda_phi=0.02, Phi_c=1.4 * M_PL)
    phi_lambda = M_PL / np.sqrt(p.lambda_phi)

    assert veff_phi(phi_lambda, p) == pytest.approx(
        p.V0 * (1.0 - np.exp(-1.0))
    )
    expected_derivative = (
        2.0 * p.V0 * p.lambda_phi * phi_lambda / M_PL**2 * np.exp(-1.0)
    )
    assert dveff_dphi(phi_lambda, p) == pytest.approx(expected_derivative)

    step = 1.0e-6 * phi_lambda
    finite_difference = (
        veff_phi(phi_lambda + step, p) - veff_phi(phi_lambda - step, p)
    ) / (2.0 * step)
    assert dveff_dphi(phi_lambda, p) == pytest.approx(
        finite_difference, rel=1.0e-8
    )
    assert meff_sq_psi(p.Phi_c, p) == pytest.approx(0.0, abs=1.0e-10 * p.m_psi**2)
    assert meff_sq_psi(1.01 * p.Phi_c, p) > 0.0



def test_reproducible_inflation_background_scan():
    from ptum_inflation_background import run_scan

    results = run_scan(n_target=60.0, n_star=55.0)
    assert len(results) == 8
    assert all(row["n_end"] == pytest.approx(60.0, abs=1.0e-6)
               for row in results)

    reference = results[0]
    assert reference["lambda_phi"] == pytest.approx(0.02)
    assert reference["x_initial"] == pytest.approx(10.71523918, rel=2.0e-7)
    assert reference["x_star"] == pytest.approx(10.46534426, rel=2.0e-7)
    assert reference["n_s_hubble_flow_1st_order"] == pytest.approx(
        0.95808593, abs=2.0e-7
    )
    assert reference["r_hubble_flow_1st_order"] == pytest.approx(
        0.02195265, abs=2.0e-7
    )



def test_mathieu_floquet_solver_has_unit_wronskian_and_stable_q_zero():
    from ptum_floquet import floquet_diagnostic

    result = floquet_diagnostic(A_k=0.7, q=0.0)
    assert not result["unstable"]
    assert result["mu_z"] == pytest.approx(0.0)
    assert result["det_monodromy"] == pytest.approx(1.0, abs=1.0e-8)


def test_mathieu_primary_resonance_matches_narrow_band_limit():
    from ptum_floquet import floquet_diagnostic

    q = 0.01
    result = floquet_diagnostic(A_k=1.0, q=q)
    assert result["unstable"]
    # For |q| << 1, the primary-band exponent at A=1 is mu_z ~ |q|/2.
    assert result["mu_z"] == pytest.approx(abs(q) / 2.0, rel=2.0e-3)
    assert result["det_monodromy"] == pytest.approx(1.0, abs=1.0e-8)



def test_damping_ratio_uses_local_threshold_hubble_scale():
    p = PTUMParameters(
        V0=1.0e64,
        lambda_phi=0.02,
        Phi_c=1.4 * M_PL,
        m_psi=1.0e13,
        E_th=1.0e16,
    )
    expected_hc_potential = np.sqrt(veff_phi(p.Phi_c, p) / (3.0 * M_PL**2))
    expected_hc_exact_end = np.sqrt(1.5) * expected_hc_potential
    assert p.H_threshold_potential == pytest.approx(expected_hc_potential)
    assert p.H_threshold_exact_end == pytest.approx(expected_hc_exact_end)
    assert p.damping_ratio_potential == pytest.approx(
        3.0 * expected_hc_potential / (2.0 * p.mu)
    )
    assert p.damping_ratio == pytest.approx(
        3.0 * expected_hc_exact_end / (2.0 * p.mu)
    )
    assert p.damping_ratio > p.damping_ratio_potential
    assert p.damping_ratio < p.damping_ratio_plateau



def test_two_field_parameter_scan_returns_explicit_classification():
    from ptum_task1_simulation import run_parameter_scan

    p = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    results = run_parameter_scan(
        p,
        psi_init_range=[0.01 * p.psi_0],
        psi_dot_init_range=[0.1 * p.mu * p.psi_0],
        phi_offset_range=[0.01 * p.Phi_c],
        t_max=1.0,
        n_points=40,
    )
    assert len(results) == 1
    assert results[0]["success"]
    assert "regime" in results[0]["classification"]
    assert "quartic_achieved" in results[0]["classification"]



def test_high_w_does_not_claim_barrier_crossing_without_a_barrier_diagnostic():
    result = {
        "success": True,
        "w_psi_avg": np.array([0.8, 0.9, 1.0]),
        "Q": np.full(100, 2.0),
        "virial_ratio": np.full(100, 0.4),
    }
    classification = classify_outcome(result, PTUMParameters())
    assert classification["regime"] == "non_quartic"
    assert "barrier_crossed" not in classification



def test_parameter_scan_calls_result_callback_for_each_completed_trajectory():
    from ptum_task1_simulation import run_parameter_scan

    p = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    observed = []
    results = run_parameter_scan(
        p,
        psi_init_range=[0.01 * p.psi_0],
        psi_dot_init_range=[0.1 * p.mu * p.psi_0],
        phi_offset_range=[0.01 * p.Phi_c],
        t_max=1.0,
        n_points=40,
        result_callback=observed.append,
    )
    assert len(results) == 1
    assert observed == results
    assert observed[0]["success"]


def test_scan_summary_is_strict_json_and_nonfinite_values_become_null(tmp_path):
    from ptum_task1_simulation import save_results

    result = _minimal_successful_scan_row(
        scan_metadata={"scenario": "unit_test", "n_output_points": 101}
    )
    output = tmp_path / "scan.json"
    save_results([result], str(output))
    raw = output.read_text(encoding="utf-8")
    parsed = json.loads(
        raw,
        parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)),
    )
    assert parsed[0]["classification"]["w_final"] is None
    assert parsed[0]["classification"]["Q_final"] is None
    assert "NaN" not in raw
    assert "max_abs_psi_over_trajectory" in parsed[0]
    assert parsed[0]["scan_metadata"]["scenario"] == "unit_test"
    assert parsed[0]["scan_metadata"]["n_output_points"] == 101




def test_scan_summary_replaces_checkpoint_atomically(tmp_path):
    from ptum_task1_simulation import save_results

    result = _minimal_successful_scan_row(
        classification={"regime": "insufficient_oscillation_data"}
    )
    output = tmp_path / "checkpoint.json"
    save_results([result], str(output))
    assert output.exists()
    assert not (tmp_path / "checkpoint.json.tmp").exists()
    assert json.loads(output.read_text(encoding="utf-8"))[0]["ic_params"]["psi_init"] == 0.0


def test_task1_scan_includes_threshold_matched_high_scale_and_low_scale_control():
    from ptum_task1_scan import (
        DEFAULT_N_POINTS,
        build_initial_condition_grid,
        build_scan_scenarios,
    )

    scenarios = dict(build_scan_scenarios())
    assert set(scenarios) == {
        "high_scale_threshold_matched",
        "low_scale_underdamped_control",
    }
    high = scenarios["high_scale_threshold_matched"]
    low = scenarios["low_scale_underdamped_control"]
    assert high.Phi_c / M_PL == pytest.approx(0.9862280831209068, rel=1.0e-8)
    assert high.V0 == pytest.approx(1.0e64)
    assert low.V0 == pytest.approx(1.0e56)
    assert high.damping_ratio > 1.0
    assert low.damping_ratio < 1.0
    assert high.damping_ratio == pytest.approx(4.2858253624, rel=1.0e-8)
    assert high.damping_ratio_potential == pytest.approx(3.4993617549, rel=1.0e-8)
    assert high.damping_ratio == pytest.approx(
        np.sqrt(1.5) * high.damping_ratio_potential
    )
    assert DEFAULT_N_POINTS >= 4001
    psi, psi_dot, offsets = build_initial_condition_grid(high)
    assert len(psi) * len(psi_dot) * len(offsets) == 50
    assert max(psi) == pytest.approx(5.0 * high.psi_0)
    assert max(psi_dot) == pytest.approx(5.0 * high.mu * high.psi_0)



def test_quartic_threshold_matches_potential_energy_dominance():
    base = {
        "success": True,
        "w_psi_avg": np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]),
        "virial_ratio": np.ones(100),
    }
    quartic = dict(base, Q=np.full(100, 2.1))
    non_quartic = dict(base, Q=np.full(100, 1.9))

    _add_fast_adiabatic_oscillation_history(quartic)
    _add_fast_adiabatic_oscillation_history(non_quartic)
    q_class = classify_outcome(quartic, PTUMParameters())
    non_q_class = classify_outcome(non_quartic, PTUMParameters())

    assert q_class["quartic_achieved"]
    assert q_class["quartic_to_tachyonic_potential_ratio"] == pytest.approx(1.05)
    assert not non_q_class["quartic_achieved"]
    assert non_q_class["quartic_to_tachyonic_potential_ratio"] == pytest.approx(0.95)





def test_quartic_classification_rejects_hubble_damped_oscillations():
    result = {
        "success": True,
        "w_psi_avg": np.full(5, 1.0 / 3.0),
        "Q": np.full(100, 2.1),
        "virial_ratio": np.ones(100),
    }
    _add_fast_adiabatic_oscillation_history(result, hubble=0.2)
    classification = classify_outcome(result, PTUMParameters())
    assert not classification["quartic_achieved"]
    assert classification["H_over_omega_max"] >= 0.1
    assert not classification["adiabaticity_valid"]


def test_quartic_classification_requires_three_late_half_cycles():
    result = {
        "success": True,
        "w_psi_avg": np.full(5, 1.0 / 3.0),
        "Q": np.full(100, 2.1),
        "virial_ratio": np.ones(100),
    }
    _add_fast_adiabatic_oscillation_history(result, hubble=0.001, t_end=10.0)
    classification = classify_outcome(result, PTUMParameters())
    assert not classification["quartic_achieved"]
    assert classification["n_late_half_cycles"] < 3
    assert not classification["adiabaticity_valid"]


def test_quartic_classification_rejects_missing_hubble_and_time_history():
    result = {
        "success": True,
        "w_psi_avg": np.full(5, 1.0 / 3.0),
        "Q": np.full(100, 2.1),
        "virial_ratio": np.ones(100),
    }
    classification = classify_outcome(result, PTUMParameters())
    assert not classification["quartic_achieved"]
    assert np.isnan(classification["H_over_omega_max"])
    assert classification["n_late_half_cycles"] == 0
    assert classification["regime"] == "insufficient_oscillation_data"


def test_threshold_matched_inflation_starts_dormant_and_becomes_tachyonic():
    # The revised waterfall mass is positive during slow roll above Phi_c
    # and negative after the field crosses below the critical value.
    p = PTUMParameters(
        lambda_phi=0.02,
        Phi_c=0.9862280831209068 * M_PL,
        m_psi=1.0e13,
        E_th=1.0e16,
    )
    phi_star = 10.7152391828 * M_PL
    phi_end = 0.9862280831 * M_PL
    assert meff_sq_psi(phi_star, p) > 0.0
    assert meff_sq_psi(phi_end, p) == pytest.approx(
        0.0, abs=1.0e-10 * p.m_psi**2
    )
    assert meff_sq_psi(0.99 * phi_end, p) < 0.0



def test_quadratic_virial_ratio_is_unity_for_harmonic_oscillator():
    p = PTUMParameters()
    phi = 1.1 * p.Phi_c
    mass = np.sqrt(meff_sq_psi(phi, p))
    t = np.linspace(0.0, 20.0 * np.pi / mass, 4001)
    amplitude = 1.0e10
    psi = amplitude * np.cos(mass * t)
    psi_dot = -mass * amplitude * np.sin(mass * t)
    Phi = np.full_like(t, phi)

    ratio = compute_quadratic_virial_ratio(t, psi, psi_dot, Phi, p)
    valid = ratio[np.isfinite(ratio)]
    assert len(valid) > 0
    # Turning points are represented by the nearest output-grid sample;
    # with 100 samples per half-cycle the expected endpoint bias is about 1%.
    assert np.mean(valid) == pytest.approx(1.0, rel=1.2e-2)


def test_quadratic_virial_ratio_is_unavailable_for_tachyonic_mass():
    p = PTUMParameters()
    phi = 0.9 * p.Phi_c
    t = np.linspace(0.0, 10.0, 1001)
    psi = np.cos(t)
    psi_dot = -np.sin(t)
    Phi = np.full_like(t, phi)

    ratio = compute_quadratic_virial_ratio(t, psi, psi_dot, Phi, p)
    assert np.all(np.isnan(ratio))




def test_late_time_adiabaticity_ignores_tangential_zero_without_sign_change():
    from ptum_task1_simulation import _late_time_adiabaticity_diagnostic

    t = np.linspace(0.0, 100.0, 10001)
    psi_dot = -np.sin(t)
    psi_dot[np.argmin(np.abs(t - 85.0))] = 0.0
    result = {
        "t": t,
        "H": np.full_like(t, 0.01),
        "psi_dot": psi_dot,
    }
    diagnostic = _late_time_adiabaticity_diagnostic(result)
    assert diagnostic["n_late_half_cycles"] == 5
    assert diagnostic["adiabaticity_valid"]

def test_quadratic_candidate_requires_its_own_virial_balance():
    base = {
        "success": True,
        "w_psi_avg": np.array([0.0, 0.02, -0.02]),
        "Q": np.full(100, 0.1),
        "virial_ratio": np.full(100, 1.0e6),
    }
    no_balance = dict(base, quadratic_virial_ratio=np.full(100, 4.0))
    with_balance = dict(base, quadratic_virial_ratio=np.full(100, 1.0))
    _add_fast_adiabatic_oscillation_history(with_balance)

    assert classify_outcome(no_balance, PTUMParameters())["regime"] == "non_quartic"
    assert classify_outcome(with_balance, PTUMParameters())["regime"] == "quadratic_candidate"


def test_quadratic_candidate_rejects_hubble_damped_oscillations():
    result = {
        "success": True,
        "w_psi_avg": np.array([0.0, 0.02, -0.02]),
        "Q": np.full(100, 0.1),
        "virial_ratio": np.full(100, 1.0e6),
        "quadratic_virial_ratio": np.ones(100),
    }
    _add_fast_adiabatic_oscillation_history(result, hubble=0.2)
    classification = classify_outcome(result, PTUMParameters())
    assert classification["regime"] == "non_quartic"
    assert not classification["adiabaticity_valid"]
    assert classification["H_over_omega_max"] >= 0.1


def test_quadratic_candidate_requires_oscillation_history():
    result = {
        "success": True,
        "w_psi_avg": np.array([0.0, 0.02, -0.02]),
        "Q": np.full(100, 0.1),
        "virial_ratio": np.full(100, 1.0e6),
        "quadratic_virial_ratio": np.ones(100),
    }
    classification = classify_outcome(result, PTUMParameters())
    assert classification["regime"] == "insufficient_oscillation_data"
    assert not classification["adiabaticity_valid"]



def test_positive_phi_offset_initializes_below_threshold_on_waterfall_side():
    p = PTUMParameters(Phi_c=0.9862280831209068 * M_PL)
    ic = create_initial_conditions(p, psi_init=0.01 * p.psi_0, phi_offset=0.01 * p.Phi_c)
    assert ic.Phi < p.Phi_c
    assert meff_sq_psi(ic.Phi, p) < 0.0



def test_threshold_matching_uses_exact_hubble_flow_end_not_epsilon_v_estimate():
    from ptum_inflation_background import compute_observables

    result = compute_observables(0.02, n_target=60.0, n_star=55.0)
    assert result["x_end_slow_roll"] == pytest.approx(1.3871750383, rel=1.0e-8)
    assert result["x_end_hubble_flow"] == pytest.approx(0.9862280831, rel=1.0e-8)
    assert result["epsilon_V_at_hubble_end"] > 2.0
    assert result["X_end"] ** 2 == pytest.approx(1.0 / 3.0, rel=1.0e-8)
    assert result["V_end_over_V0"] == pytest.approx(0.0192649296, rel=1.0e-8)
    assert result["kinetic_end_over_V0"] == pytest.approx(0.0096324648, rel=1.0e-8)
    assert result["rho_end_over_V0"] == pytest.approx(0.0288973944, rel=1.0e-8)
    assert result["old_potential_end_threshold_lead_efolds"] == pytest.approx(
        0.31852, rel=1.0e-3
    )



def test_waterfall_sector_transfer_rates_cancel_with_revised_sign():
    p = PTUMParameters()
    q_psi, q_phi = waterfall_transfer_rate(
        Phi=0.9 * p.Phi_c,
        psi=0.2 * p.psi_0,
        Phi_dot=-1.0e20,
        params=p,
    )
    assert q_psi < 0.0
    assert q_phi > 0.0
    assert q_psi + q_phi == pytest.approx(0.0, abs=1.0e-30)



def test_instantaneous_minimum_excitation_split_preserves_total_stress():
    p = PTUMParameters()
    Phi = 0.9 * p.Phi_c
    psi = 0.2 * p.psi_0
    Phi_dot = -1.0e20
    psi_dot = 2.0e18

    v_min = psi_minimum_potential(Phi, p)
    rho_phi_raw = rho_phi(Phi, Phi_dot, psi, p)
    rho_psi_raw = rho_psi(Phi, psi, psi_dot, p)
    p_phi_raw = pressure_phi(Phi, Phi_dot, p)
    p_psi_raw = pressure_psi(Phi, psi, psi_dot, p)

    rho_phi_split = rho_phi_raw + v_min
    rho_psi_exc = psi_excitation_energy(Phi, psi, psi_dot, p)
    p_phi_split = p_phi_raw - v_min
    p_psi_exc = psi_excitation_pressure(Phi, psi, psi_dot, p)

    assert rho_psi_exc >= 0.0
    assert rho_phi_split + rho_psi_exc == pytest.approx(
        rho_phi_raw + rho_psi_raw
    )
    assert p_phi_split + p_psi_exc == pytest.approx(
        p_phi_raw + p_psi_raw
    )


def test_excitation_potential_vanishes_at_instantaneous_broken_minimum():
    p = PTUMParameters()
    Phi = 0.9 * p.Phi_c
    psi_min_sq = psi_minimum_squared(Phi, p)
    assert psi_min_sq > 0.0
    psi_min = np.sqrt(psi_min_sq)
    v_exc = psi_excitation_potential(Phi, psi_min, p)
    v_min = psi_minimum_potential(Phi, p)
    # sqrt followed by squaring incurs round-off at the 1e-16 relative
    # field level; the residual energy must nevertheless be negligible
    # compared with the double-well barrier.
    assert v_exc <= 1.0e-28 * abs(v_min)


def test_shifted_excitation_transfer_vanishes_at_moving_minimum():
    p = PTUMParameters()
    Phi = 0.9 * p.Phi_c
    psi_min = np.sqrt(psi_minimum_squared(Phi, p))
    q_psi_exc, q_phi_split = waterfall_excitation_transfer_rate(
        Phi, psi_min, -1.0e20, p
    )
    q_psi_raw, _ = waterfall_transfer_rate(Phi, psi_min, -1.0e20, p)
    assert abs(q_psi_exc) <= 1.0e-12 * abs(q_psi_raw)
    assert q_phi_split == pytest.approx(-q_psi_exc, rel=1.0e-14, abs=0.0)


def test_unbroken_phase_excitation_potential_matches_raw_potential():
    p = PTUMParameters()
    Phi = 1.1 * p.Phi_c
    psi = 0.3 * p.psi_0
    m_eff_sq = meff_sq_psi(Phi, p)
    raw = 0.5 * m_eff_sq * psi**2 + 0.25 * p.lambda_psi * psi**4
    assert psi_minimum_potential(Phi, p) == pytest.approx(0.0)
    assert psi_excitation_potential(Phi, psi, p) == pytest.approx(raw)



def test_raw_psi_equation_of_state_is_nan_when_sector_density_is_zero():
    p = PTUMParameters()
    assert np.isnan(w_psi(1.1 * p.Phi_c, 0.0, 0.0, p))




def test_scan_profiles_keep_ci_smoke_separate_from_full_high_resolution_scan():
    from ptum_task1_scan import (
        build_initial_condition_grid,
        build_scan_scenarios,
        expected_scan_count,
        validate_scan_results,
    )

    assert expected_scan_count("ci") == 4
    assert expected_scan_count("full") == 100
    params = build_scan_scenarios()[0][1]
    ci_grid = build_initial_condition_grid(params, profile="ci")
    assert tuple(map(len, ci_grid)) == (2, 1, 1)
    assert len(build_initial_condition_grid(params, profile="full")[0]) == 5

    ci_rows = [
        {"success": True, "scan_metadata": {"scenario": "ci"}}
        for _ in range(4)
    ]
    assert validate_scan_results(ci_rows, expected_count=4) == 4

def test_high_resolution_scan_validation_fails_closed():
    from ptum_task1_scan import validate_scan_results

    valid_rows = [
        {"success": True, "scan_metadata": {"scenario": "test"}}
        for _ in range(100)
    ]
    assert validate_scan_results(valid_rows) == 100

    with pytest.raises(RuntimeError, match="Incomplete scan"):
        validate_scan_results(valid_rows[:-1])

    failed_rows = [dict(row) for row in valid_rows]
    failed_rows[17] = {
        "success": False,
        "scan_metadata": {"scenario": "test"},
        "ic_params": {"psi_init": 0.0},
        "error": "synthetic integration failure",
    }
    with pytest.raises(RuntimeError, match="integrations failed"):
        validate_scan_results(failed_rows)



def test_post_inflation_threshold_state_uses_exact_background_velocity():
    from ptum_inflation_background import (
        compute_observables,
        state_at_field_value,
    )

    benchmark = compute_observables(0.02, n_target=60.0, n_star=55.0)
    x_end = benchmark["x_end_hubble_flow"]
    endpoint = state_at_field_value(
        0.02, x_end, V0=1.0e64
    )
    assert endpoint["x"] == pytest.approx(x_end, rel=1.0e-9)
    assert endpoint["epsilon_H"] == pytest.approx(1.0, abs=2.0e-7)
    assert endpoint["X"] == pytest.approx(-1.0 / np.sqrt(3.0), abs=2.0e-7)
    assert endpoint["Phi_dot"] < 0.0

    post_threshold = state_at_field_value(
        0.02, 0.9 * x_end, V0=1.0e64
    )
    assert post_threshold["N"] > endpoint["N"]
    assert post_threshold["x"] == pytest.approx(0.9 * x_end, rel=1.0e-9)
    assert post_threshold["Phi_dot"] < 0.0
    assert post_threshold["epsilon_H"] > 1.0


def test_scan_initial_conditions_accept_integrated_fuel_velocity():
    p = PTUMParameters()
    expected_phi_dot = -2.5e30
    ic = create_initial_conditions(
        p,
        psi_init=0.1 * p.psi_0,
        phi_offset=0.01 * p.Phi_c,
        Phi_dot_override=expected_phi_dot,
    )
    assert ic.Phi_dot == expected_phi_dot


# Gauge-representation, operator-dimension and manuscript/action regressions.
def test_ptum_sm_yukawa_operators_are_hypercharge_neutral():
    from ptum_covariant_action import yukawa_hypercharge_residuals

    assert set(yukawa_hypercharge_residuals()) == {"down", "up", "charged_lepton"}
    assert all(value == 0 for value in yukawa_hypercharge_residuals().values())


def test_ptum_sm_yukawa_operators_form_nonabelian_singlets():
    from ptum_covariant_action import yukawa_nonabelian_singlet_checks

    checks = yukawa_nonabelian_singlet_checks()
    assert set(checks) == {"down", "up", "charged_lepton"}
    assert all(all(groups.values()) for groups in checks.values())


def test_manuscript_displays_chiral_sm_gauge_anomaly_cancellation():
    from pathlib import Path

    source = " ".join(
        Path("main.tex").read_text(encoding="utf-8").split()
    )
    assert r"\mathcal A_{SU(3)^3}" in source
    assert r"\mathcal A_{SU(3)^2U(1)_Y}" in source
    assert r"\mathcal A_{SU(2)^2U(1)_Y}" in source
    assert r"\mathcal A_{U(1)_Y^3}" in source
    assert r"\mathcal A_{\mathrm{grav}^2U(1)_Y}" in source
    assert r"\label{eq:sm_gauge_anomaly_cancellation}" in source
    assert r"&=6\left(\frac16\right)^3+3\left(-\frac23\right)^3" in source
    assert r"&\quad+3\left(\frac13\right)^3" in source
    assert "twelve across the three generations" in source
    assert "do not supply a PTUM UV completion" in source


def test_ptum_action_operator_mass_dimensions_are_four():
    from fractions import Fraction
    from ptum_covariant_action import operator_mass_dimensions

    dimensions = operator_mass_dimensions()
    assert dimensions
    assert all(value == Fraction(4, 1) for value in dimensions.values())


def test_ptum_scalar_fields_are_real_standard_model_gauge_singlets():
    from ptum_covariant_action import PTUM_SCALAR_REPRESENTATIONS

    assert set(PTUM_SCALAR_REPRESENTATIONS) == {"Phi", "psi", "chi", "Phi_res"}
    for rep in PTUM_SCALAR_REPRESENTATIONS.values():
        assert rep["su3"] == "1"
        assert rep["su2"] == "1"
        assert rep["hypercharge"] == 0
        assert rep["reality"] == "real"


def test_ptum_covariant_action_registry_passes_all_algebraic_checks():
    from ptum_covariant_action import validate_action_registry

    assert validate_action_registry()


def test_ptum_standard_model_gauge_anomalies_cancel_exactly():
    from fractions import Fraction
    from ptum_covariant_action import (
        gauge_anomaly_audit,
        validate_gauge_anomaly_cancellation,
    )

    audit = gauge_anomaly_audit()
    anomalies = audit["perturbative_anomalies_per_generation"]
    assert anomalies == {
        "su3_cubic": 0,
        "su3_squared_u1": Fraction(0, 1),
        "su2_squared_u1": Fraction(0, 1),
        "u1_cubic": Fraction(0, 1),
        "mixed_gravitational_u1": Fraction(0, 1),
    }
    assert audit["weak_doublets_per_generation"] == 4
    assert audit["weak_doublets_total"] == 12
    assert audit["witten_su2_anomaly_absent"]
    assert not audit["right_handed_neutrino_included"]
    assert validate_gauge_anomaly_cancellation()


def test_manuscript_uses_one_waterfall_mass_parameter():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    assert "m^2" not in source
    assert r"m_\psi^2" in source
    assert r"m_{\rm eff}^2(\Phi)" in source


def test_manuscript_contains_explicit_curved_sm_action_and_hilbert_tensor():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    normalized_source = " ".join(source.split())
    for required in (
        r"\label{sec:sm_covariant_action}",
        r"\label{eq:sm_curved_action}",
        r"\label{eq:sm_hilbert_tensor}",
        r"T_{\rm gauge}^{\mu\nu}",
        r"T_H^{\mu\nu}",
        r"T_{f,\mathrm{kin}}^{\mu\nu}",
        r"T_{f,0}^{\mu\nu}",
        r"\mathcal K_f",
        r"T_{{\rm SM},0}^{\mu\nu}",
        r"-\frac{i}{4}",
    ):
        assert required in source


def test_manuscript_does_not_overstate_psi_z2_or_phi_res_shift_symmetry():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    assert "explicitly broken when any" in source
    assert "No exact or technically protected shift symmetry" in source



def test_manuscript_loads_mathrsfs_for_covariant_spinor_derivative():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    assert r"\usepackage{mathrsfs}" in source
    assert r"\mathscr D_\mu" in source


def test_off_shell_sm_hilbert_tensor_reduces_with_full_ptum_fermion_eom():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    start = source.index(r"T_{f,\mathrm{kin}}^{\mu\nu}={}&")
    end = source.index(r"\label{eq:sm_hilbert_tensor}", start)
    tensor_definition = source[start:end]
    assert r"\mathcal K_f" in tensor_definition
    assert r"g^{\mu\nu}\left(\mathcal K_f-U_{{\rm SM},Y}\right)" in tensor_definition
    assert r"T_{\rm gauge}^{\mu\nu}+T_H^{\mu\nu}+T_{f,0}^{\mu\nu}" in tensor_definition
    assert r"U_{{\rm SM},Y}+U_Y" in source
    normalized_source = " ".join(source.split())
    assert "full PTUM+SM fermion equations of motion" in normalized_source
    assert r"T_{{\rm SM},0}^{\mu\nu}-g^{\mu\nu}U_Y" in source
    assert r"T_{\rm gauge}^{\mu\nu}+T_H^{\mu\nu}" in source
    assert r"T_{f,\mathrm{kin}}^{\mu\nu}" in source
    assert "must be retained before applying" in source



def test_expanding_mode_solver_accepts_tachyonic_effective_mass_history():
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 10.0, 1001)
    mass_sq = 1.0 - 2.0 * np.exp(-((t - 5.0) / 1.2) ** 2)
    result = integrate_expanding_mode(
        t=t,
        scale_factor=np.ones_like(t),
        hubble=np.zeros_like(t),
        phi_res=np.zeros_like(t),
        k_comoving=0.0,
        m_chi=0.0,
        g_dm=0.0,
        effective_mass_sq=mass_sq,
    )
    assert np.min(result["effective_mass_sq"]) < 0.0
    assert np.min(result["canonical_frequency_sq"]) < 0.0
    assert result["final_frequency_valid"]
    assert np.isfinite(result["particle_number"])
    assert result["wronskian_valid"]
    assert result["particle_number_valid"]
    assert result["wronskian_relative_error"] < 1.0e-7


def test_expanding_mode_solver_rejects_tachyonic_initial_effective_mass():
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 2.0, 101)
    with pytest.raises(ValueError, match="initial canonical mode frequency"):
        integrate_expanding_mode(
            t=t,
            scale_factor=np.ones_like(t),
            hubble=np.zeros_like(t),
            phi_res=np.zeros_like(t),
            k_comoving=0.0,
            m_chi=0.0,
            g_dm=0.0,
            effective_mass_sq=-np.ones_like(t),
        )


def test_waterfall_background_crosses_threshold_from_stable_phase():
    from ptum_waterfall_modes import build_waterfall_background

    params = PTUMParameters(V0=1.0e64)
    background = build_waterfall_background(
        params, start_fraction=0.05, t_end_mu=1.0, n_points=1001
    )
    mass_sq = background["effective_mass_sq_over_mu2"]
    assert mass_sq[0] > 0.0
    assert np.min(mass_sq) < 0.0
    assert 0.0 < background["threshold_crossing_tau"] < 10.0
    assert np.all(np.diff(background["scale_factor"]) > 0.0)
    assert background["psi_homogeneous_exact_zero"]
    assert not background["backreaction_included"]


def test_waterfall_mode_uses_adiabatic_vacuum_and_preserves_wronskian():
    from ptum_waterfall_modes import build_waterfall_background, integrate_waterfall_mode

    background = build_waterfall_background(
        PTUMParameters(V0=1.0e64),
        start_fraction=0.05,
        t_end_mu=1.0,
        n_points=1001,
    )
    mode = integrate_waterfall_mode(
        background, k_over_mu=60.0, max_initial_adiabaticity=0.1
    )
    assert mode["integration_success"]
    assert mode["initial_adiabatic_vacuum"]
    assert mode["tachyonic_mass_interval"]
    assert mode["wronskian_valid"]
    assert mode["particle_number_valid"]
    assert mode["wronskian_relative_error"] < 1.0e-7





def test_forecast_methodology_discloses_missing_reproducibility_artifacts():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    normalized_source = " ".join(source.split())
    required = (
        "not independently reproduced from the present repository",
        r"modified \texttt{CLASS} implementation",
        "Fisher code",
        "bandpower covariance outputs",
        "foreground and delensing-residual model",
        "indicative forecasts rather than independently validated detection significances",
        "derivative step-size tests",
    )
    for phrase in required:
        assert phrase in normalized_source


def test_manuscript_documents_linear_waterfall_mode_hierarchy():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    normalized_source = " ".join(source.split())
    for required in (
        r"\label{sec:linear_waterfall_modes}",
        r"\label{eq:waterfall_mode_eom}",
        r"\label{eq:waterfall_canonical_frequency}",
        r"\label{eq:waterfall_wkb_initial}",
        r"\label{eq:waterfall_wronskian}",
        r"\label{eq:waterfall_finite_band_number}",
        "the occupation number and the associated finite-band number density are withheld",
        "does not include mode backreaction",
        "single-field inflationary background",
        "evolves it through the threshold",
        "quantum mode stress and force do not feed back into the Friedmann or",
    ):
        assert required in normalized_source


def test_waterfall_finite_band_spectrum_reports_units_and_wronskian_status():
    from ptum_waterfall_modes import (
        build_waterfall_background,
        integrate_waterfall_spectrum,
    )

    background = build_waterfall_background(
        PTUMParameters(V0=1.0e64),
        start_fraction=0.05,
        t_end_mu=1.0,
        n_points=1001,
    )
    spectrum = integrate_waterfall_spectrum(
        background, [60.0, 80.0, 100.0]
    )
    assert spectrum["finite_band_only"]
    assert spectrum["all_wronskians_valid"]
    assert spectrum["number_density_unit"] == "mu^3"
    assert spectrum["momentum_unit"] == "mu"
    assert np.isfinite(spectrum["n_comoving_finite_band"])



def test_waterfall_band_resolution_helper_never_claims_uv_ir_convergence():
    from ptum_waterfall_modes import (
        build_waterfall_background,
        converge_waterfall_band_resolution,
    )

    background = build_waterfall_background(
        PTUMParameters(V0=1.0e64),
        start_fraction=0.05,
        t_end_mu=1.0,
        n_points=1001,
    )
    result = converge_waterfall_band_resolution(
        background,
        k_min_over_mu=60.0,
        k_max_over_mu=100.0,
        resolutions=(4, 8),
        relative_tolerance=0.5,
    )
    assert result["resolution_counts"] == [4, 8]
    assert result["finite_band_only"]
    assert result["all_wronskians_valid"]
    assert result["uv_ir_tail_converged"] is False
    assert len(result["n_comoving_finite_band_estimates"]) == 2
    assert result["band_resolution_converged"] == (
        result["relative_changes"][-1] <= result["relative_tolerance"]
    )



def test_waterfall_band_resolution_rejects_non_integer_grid_counts():
    from ptum_waterfall_modes import converge_waterfall_band_resolution

    with pytest.raises(ValueError, match="integers"):
        converge_waterfall_band_resolution(
            {},
            k_min_over_mu=60.0,
            k_max_over_mu=100.0,
            resolutions=(4, 8.5),
        )


def test_deep_tachyonic_growth_with_wronskian_drift_withholds_particle_number():
    from ptum_waterfall_modes import build_waterfall_background, integrate_waterfall_mode

    background = build_waterfall_background(
        PTUMParameters(V0=1.0e64),
        start_fraction=0.05,
        t_end_mu=10.0,
        n_points=2001,
    )
    mode = integrate_waterfall_mode(
        background, k_over_mu=60.0, wronskian_tolerance=1.0e-7
    )
    assert mode["integration_success"]
    assert mode["tachyonic_mass_interval"]
    assert not mode["wronskian_valid"]
    assert not mode["particle_number_valid"]
    assert np.isnan(mode["particle_number"])


def test_expanding_mode_solver_preserves_adiabatic_vacuum_in_de_sitter():
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 10.0, 501)
    H0 = 0.1
    result = integrate_expanding_mode(
        t=t,
        scale_factor=np.exp(H0 * t),
        hubble=np.full_like(t, H0),
        phi_res=np.zeros_like(t),
        k_comoving=0.0,
        m_chi=1.0,
        g_dm=0.0,
    )
    assert result["integration_success"]
    assert result["final_frequency_valid"]
    assert result["initial_adiabaticity"] < 1.0e-10
    assert result["background_hubble_consistency_max_relative"] < 1.0e-8
    assert result["particle_number"] == pytest.approx(0.0, abs=2.0e-8)
    assert result["wronskian_relative_error"] < 2.0e-8


def test_expanding_mode_solver_rejects_non_adiabatic_initial_vacuum():
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 1.0, 101)
    phi_res = np.zeros_like(t)
    phi_res[0] = 0.0
    phi_res[1:] = np.linspace(0.0, 1.0e4, len(t) - 1)
    with pytest.raises(ValueError, match="not sufficiently adiabatic"):
        integrate_expanding_mode(
            t=t,
            scale_factor=np.ones_like(t),
            hubble=np.zeros_like(t),
            phi_res=phi_res,
            k_comoving=0.0,
            m_chi=1.0,
            g_dm=1.0,
            max_initial_adiabaticity=1.0e-12,
        )



def test_expanding_spectrum_integrates_finite_band_vacuum_control():
    from ptum_floquet import integrate_expanding_spectrum

    t = np.linspace(0.0, 5.0, 251)
    H0 = 0.05
    result = integrate_expanding_spectrum(
        k_values=np.array([0.0, 1.0e-5]),
        t=t,
        scale_factor=np.exp(H0 * t),
        hubble=np.full_like(t, H0),
        phi_res=np.zeros_like(t),
        m_chi=1.0,
        g_dm=0.0,
    )
    assert result["all_final_frequencies_valid"]
    assert result["finite_band_only"]
    assert result["n_comoving_finite_band"] == pytest.approx(0.0, abs=2.0e-7)
    assert result["n_physical_finite_band"] == pytest.approx(0.0, abs=2.0e-7)
    assert len(result["occupation_numbers"]) == 2


def test_expanding_spectrum_rejects_unsorted_momentum_grid():
    from ptum_floquet import integrate_expanding_spectrum

    t = np.linspace(0.0, 1.0, 11)
    with pytest.raises(ValueError, match="strictly increasing"):
        integrate_expanding_spectrum(
            k_values=[0.0, 2.0, 1.0],
            t=t,
            scale_factor=np.ones_like(t),
            hubble=np.zeros_like(t),
            phi_res=np.zeros_like(t),
            m_chi=1.0,
            g_dm=0.0,
        )



def test_expanding_mode_solver_rejects_inconsistent_scale_factor_and_hubble():
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 2.0, 101)
    with pytest.raises(ValueError, match="inconsistent background histories"):
        integrate_expanding_mode(
            t=t,
            scale_factor=np.exp(0.1 * t),
            hubble=np.zeros_like(t),
            phi_res=np.zeros_like(t),
            k_comoving=0.0,
            m_chi=1.0,
            g_dm=0.0,
        )



def test_expanding_mode_solver_allows_intermediate_tachyonic_canonical_frequency():
    from scipy.integrate import cumulative_trapezoid
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 3.0, 1201)
    H = np.sin(np.pi * t / 3.0) ** 4
    log_a = np.concatenate(([0.0], cumulative_trapezoid(H, t)))
    a = np.exp(log_a)
    result = integrate_expanding_mode(
        t=t,
        scale_factor=a,
        hubble=H,
        phi_res=np.zeros_like(t),
        k_comoving=0.0,
        m_chi=1.0,
        g_dm=0.0,
    )
    assert result["integration_success"]
    assert np.min(result["canonical_frequency_sq"]) < 0.0
    assert result["final_frequency_valid"]
    assert np.isfinite(result["particle_number"])
    assert result["wronskian_relative_error"] < 1.0e-7


def test_manuscript_withdraws_unverified_lattice_outputs_and_reproduction_claims():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    start = source.index(r"\subsection{Nonlinear lattice validation: current status}")
    end = source.index("%============================================================\n% REFERENCES", start)
    section = source[start:end]
    normalized_section = " ".join(section.split()).lower()
    assert "versioned periodic cubic finite-difference prototype" in normalized_section
    assert "not a renormalized quantum-seeded waterfall" in normalized_section
    assert "bare first-order adiabatic-wkb gaussian samples" in normalized_section
    assert "zero-point energy is retained" in normalized_section
    assert "vacuum subtraction" in normalized_section
    assert "does not generate adiabatic-vacuum initial conditions" not in normalized_section
    assert "does not expose an individually reviewable ptum lattice solver" not in normalized_section
    assert r"does \emph{not} claim".lower() in normalized_section
    assert "sub-percent time-integrated energy-conservation" in normalized_section
    assert "raw field configurations, outputs, and checksums" in normalized_section
    for unsupported_claim in (
        "The following lattice outputs are included",
        "convergence tested up to",
        r"0.198 \pm 0.005",
        r"0.118 \pm 0.015",
        r"S_{\rm obs} \sim 10^{88}",
        "docker run -v",
    ):
        assert unsupported_claim.lower() not in normalized_section


def test_manuscript_describes_proxy_fluid_as_a_phenomenological_closure():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    assert "specifies a phenomenological linear proxy-fluid perturbation closure" in source



def test_expanding_mode_withholds_particle_number_for_nonadiabatic_final_basis():
    from ptum_floquet import integrate_expanding_mode

    t = np.linspace(0.0, 1.0, 501)
    mass_sq = 1.0 + 10.0 * t**2
    result = integrate_expanding_mode(
        t=t,
        scale_factor=np.ones_like(t),
        hubble=np.zeros_like(t),
        phi_res=np.zeros_like(t),
        k_comoving=0.0,
        m_chi=0.0,
        g_dm=0.0,
        effective_mass_sq=mass_sq,
        max_initial_adiabaticity=0.1,
        max_final_adiabaticity=0.1,
    )
    assert result["integration_success"]
    assert result["final_frequency_valid"]
    assert result["wronskian_valid"]
    assert result["final_adiabaticity"] > 0.1
    assert not result["final_adiabaticity_valid"]
    assert not result["particle_number_valid"]
    assert np.isnan(result["particle_number"])


def test_expanding_spectrum_withholds_finite_band_density_if_final_basis_is_nonadiabatic():
    from ptum_floquet import integrate_expanding_spectrum

    t = np.linspace(0.0, 1.0, 501)
    mass_sq = 1.0 + 10.0 * t**2
    result = integrate_expanding_spectrum(
        k_values=[0.0, 0.1],
        t=t,
        scale_factor=np.ones_like(t),
        hubble=np.zeros_like(t),
        phi_res=np.zeros_like(t),
        m_chi=0.0,
        g_dm=0.0,
        effective_mass_sq=mass_sq,
        max_initial_adiabaticity=0.1,
        max_final_adiabaticity=0.1,
    )
    assert result["all_final_frequencies_valid"]
    assert result["all_wronskians_valid"]
    assert not result["all_particle_numbers_valid"]
    assert np.isnan(result["n_comoving_finite_band"])
    assert np.isnan(result["n_physical_finite_band"])



def test_manuscript_requires_final_wkb_adiabaticity_for_particle_number():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert "final first-order WKB" in source
    assert r"\(|\dot\Omega_{k,f}/\Omega_{k,f}^2|\)" in source
    assert "occupation number and the associated finite-band number density are withheld" in source



def test_radiation_hubble_rate_uses_reduced_planck_friedmann_equation():
    from ptum_defects import radiation_hubble_rate

    value = radiation_hubble_rate(
        temperature=5.0e-3,
        g_star=10.75,
        reduced_planck_mass=2.435e18,
    )
    assert value == pytest.approx(1.1147407908489041e-23, rel=2.0e-15)
    with pytest.raises(ValueError):
        radiation_hubble_rate(temperature=0.0, g_star=10.75,
                              reduced_planck_mass=2.435e18)
    with pytest.raises(ValueError):
        radiation_hubble_rate(temperature=5.0e-3, g_star=-1.0,
                              reduced_planck_mass=2.435e18)


def test_ptum_real_psi_benchmark_has_catastrophic_unbiased_wall_scaling():
    from ptum_defects import (
        domain_wall_bias_diagnostics,
        radiation_hubble_rate,
    )

    mu_eff = 1.0e13
    lambda_psi = 0.1
    reduced_planck_mass = 2.435e18
    hubble_bbn = radiation_hubble_rate(
        temperature=5.0e-3,
        g_star=10.75,
        reduced_planck_mass=reduced_planck_mass,
    )
    unbiased = domain_wall_bias_diagnostics(
        mu_eff, lambda_psi, 0.0,
        hubble_bbn=hubble_bbn,
        reduced_planck_mass=reduced_planck_mass,
        network_area_factor=1.0,
    )
    assert unbiased["wall_tension"] == pytest.approx(9.428090415820633e39)
    assert unbiased["hubble_domination_estimate"] == pytest.approx(
        530.0350054642124, rel=2.0e-14
    )
    assert unbiased["hubble_domination_estimate"] / hubble_bbn > 4.0e25
    assert not unbiased["annihilation_before_bbn"]
    assert not unbiased["annihilation_before_wall_domination"]

    required_source = unbiased["required_linear_source_for_bbn_and_domination"]
    required_ratio = required_source / unbiased["epsilon_critical"]
    assert required_source == pytest.approx(7.9012953511496755e28, rel=2.0e-14)
    assert required_ratio == pytest.approx(6.49157654600307e-11, rel=2.0e-14)

    safely_biased = domain_wall_bias_diagnostics(
        mu_eff, lambda_psi, 2.0 * required_source,
        hubble_bbn=hubble_bbn,
        reduced_planck_mass=reduced_planck_mass,
        network_area_factor=1.0,
    )
    assert safely_biased["small_bias_tension_approx_valid"]
    assert safely_biased["annihilation_before_bbn"]
    assert safely_biased["annihilation_before_wall_domination"]


def test_domain_wall_bbn_risk_reports_critical_network_area_factor():
    from ptum_defects import (
        domain_wall_bias_diagnostics,
        radiation_hubble_rate,
    )

    mu_eff = 1.0e13
    lambda_psi = 0.1
    reduced_planck_mass = 2.435e18
    hubble_bbn = radiation_hubble_rate(
        temperature=5.0e-3,
        g_star=10.75,
        reduced_planck_mass=reduced_planck_mass,
    )
    benchmark = domain_wall_bias_diagnostics(
        mu_eff, lambda_psi, 0.0,
        hubble_bbn=hubble_bbn,
        reduced_planck_mass=reduced_planck_mass,
        network_area_factor=1.0,
    )
    critical_area = benchmark[
        "critical_network_area_factor_for_domination_before_bbn"
    ]
    assert critical_area == pytest.approx(2.1031456023788425e-26, rel=2.0e-14)
    assert benchmark["wall_domination_before_bbn"]
    assert benchmark["wall_domination_hubble_ratio_to_bbn"] == pytest.approx(
        1.0 / critical_area, rel=2.0e-14
    )

    below = domain_wall_bias_diagnostics(
        mu_eff, lambda_psi, 0.0,
        hubble_bbn=hubble_bbn,
        reduced_planck_mass=reduced_planck_mass,
        network_area_factor=0.5 * critical_area,
    )
    above = domain_wall_bias_diagnostics(
        mu_eff, lambda_psi, 0.0,
        hubble_bbn=hubble_bbn,
        reduced_planck_mass=reduced_planck_mass,
        network_area_factor=2.0 * critical_area,
    )
    assert not below["wall_domination_before_bbn"]
    assert below["wall_domination_hubble_ratio_to_bbn"] == pytest.approx(0.5)
    assert above["wall_domination_before_bbn"]
    assert above["wall_domination_hubble_ratio_to_bbn"] == pytest.approx(2.0)
    assert below["required_vacuum_bias_for_bbn_and_domination"] == pytest.approx(
        below["wall_tension"] * hubble_bbn
    )
    assert above["required_vacuum_bias_for_bbn_and_domination"] == pytest.approx(
        above["wall_tension"] * 2.0 * hubble_bbn
    )


def test_real_psi_domain_wall_kink_solves_static_field_equation():
    from ptum_defects import domain_wall_profile

    mu = 3.0
    lam = 0.2
    v = mu / np.sqrt(lam)
    z = np.linspace(-1.5 / mu, 1.5 / mu, 101)
    h = 1.0e-4 / mu
    psi = domain_wall_profile(z, mu, lam)
    psi_plus = domain_wall_profile(z + h, mu, lam)
    psi_minus = domain_wall_profile(z - h, mu, lam)
    second_derivative = (psi_plus - 2.0 * psi + psi_minus) / h**2
    residual = second_derivative - lam * psi * (psi**2 - v**2)
    scale = mu**2 * v
    assert np.max(np.abs(residual)) / scale < 2.0e-7


def test_real_psi_domain_wall_tension_matches_profile_energy_integral():
    from ptum_defects import domain_wall_energy_density, domain_wall_tension

    mu = 2.5
    lam = 0.15
    z = np.linspace(-20.0 / mu, 20.0 / mu, 40001)
    numerical = np.trapezoid(domain_wall_energy_density(z, mu, lam), z)
    analytic = domain_wall_tension(mu, lam)
    assert numerical == pytest.approx(analytic, rel=2.0e-8)


def test_small_explicit_bias_splits_the_two_vacua_by_two_epsilon_v():
    from ptum_defects import domain_wall_bias_diagnostics

    mu = 1.0e4
    lam = 0.1
    epsilon_critical = 2.0 * mu**3 / (3.0 * np.sqrt(3.0 * lam))
    epsilon = 1.0e-6 * epsilon_critical
    result = domain_wall_bias_diagnostics(
        mu, lam, epsilon, hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    expected = 2.0 * epsilon * mu / np.sqrt(lam)
    assert result["metastable_vacuum_exists"]
    assert result["small_bias_tension_approx_valid"]
    assert result["vacuum_bias"] == pytest.approx(expected, rel=2.0e-6)


def test_tilted_quartic_bias_matches_stationary_potential_at_moderate_bias():
    from ptum_defects import domain_wall_bias_diagnostics

    mu = 1.0e4
    lam = 0.1
    epsilon_critical = 2.0 * mu**3 / (3.0 * np.sqrt(3.0 * lam))
    epsilon = 0.35 * epsilon_critical
    result = domain_wall_bias_diagnostics(
        mu, lam, epsilon, hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    v = mu / np.sqrt(lam)
    y_true = result["true_minimum"] / v
    y_false = result["false_minimum"] / v
    b = epsilon * np.sqrt(lam) / mu**3

    # Both returned field values must be stationary local minima of
    # f(y)=y^4/4-y^2/2-b*y, not merely roots with the expected signs.
    assert y_true**3 - y_true - b == pytest.approx(0.0, abs=2.0e-14)
    assert y_false**3 - y_false - b == pytest.approx(0.0, abs=2.0e-14)
    assert 3.0 * y_true**2 - 1.0 > 0.0
    assert 3.0 * y_false**2 - 1.0 > 0.0

    def dimensionless_potential(y):
        return 0.25 * y**4 - 0.5 * y**2 - b * y

    direct = (dimensionless_potential(y_false)
              - dimensionless_potential(y_true)) * mu**4 / lam
    assert result["vacuum_bias"] == pytest.approx(direct, rel=2.0e-13)
    assert result["true_minimum"] > 0.0
    assert result["false_minimum"] < 0.0


def test_signed_domain_wall_bias_swaps_true_and_false_vacua():
    from ptum_defects import (
        domain_wall_bias_diagnostics,
        thermal_fermion_bias,
    )

    mu = 1.0e4
    lam = 0.1
    epsilon_critical = 2.0 * mu**3 / (3.0 * np.sqrt(3.0 * lam))
    epsilon = 0.2 * epsilon_critical
    kwargs = dict(
        mu_eff=mu,
        lambda_psi=lam,
        hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    positive = domain_wall_bias_diagnostics(epsilon_bias=epsilon, **kwargs)
    negative = domain_wall_bias_diagnostics(epsilon_bias=-epsilon, **kwargs)

    assert positive["true_minimum"] > 0.0
    assert positive["false_minimum"] < 0.0
    assert negative["true_minimum"] < 0.0
    assert negative["false_minimum"] > 0.0
    assert negative["true_minimum"] == pytest.approx(
        -positive["true_minimum"], rel=2.0e-14
    )
    assert negative["false_minimum"] == pytest.approx(
        -positive["false_minimum"], rel=2.0e-14
    )
    assert negative["vacuum_bias"] == pytest.approx(
        positive["vacuum_bias"], rel=2.0e-14
    )
    assert negative["epsilon_bias"] == pytest.approx(-epsilon)
    assert negative["epsilon_bias_magnitude"] == pytest.approx(epsilon)
    assert negative["bias_favors_positive_psi"] is False

    thermal = thermal_fermion_bias([(0.5, 0.2, 1)], temperature=1.0)
    thermal_result = domain_wall_bias_diagnostics(
        mu, lam, thermal["epsilon_bias"],
        hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    assert thermal["epsilon_bias"] < 0.0
    assert thermal_result["true_minimum"] < 0.0
    assert thermal_result["vacuum_bias"] > 0.0


def test_domain_wall_bias_spinodal_removes_false_vacuum():
    from ptum_defects import domain_wall_bias_diagnostics

    mu = 1.0e4
    lam = 0.1
    epsilon_critical = 2.0 * mu**3 / (3.0 * np.sqrt(3.0 * lam))
    result = domain_wall_bias_diagnostics(
        mu, lam, 1.01 * epsilon_critical, hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    assert not result["metastable_vacuum_exists"]
    assert result["true_minimum"] is None
    assert result["false_minimum"] is None
    assert not result["small_bias_tension_approx_valid"]
    assert result["hubble_annihilation_estimate"] is None
    assert result["annihilation_before_bbn"] is None


def test_zero_domain_wall_bias_cannot_annihilate_scaling_network():
    from ptum_defects import domain_wall_bias_diagnostics

    result = domain_wall_bias_diagnostics(
        1.0e4, 0.1, 0.0, hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    assert result["vacuum_bias"] == pytest.approx(0.0, abs=1.0e-20)
    assert result["hubble_annihilation_estimate"] == pytest.approx(0.0)
    assert not result["annihilation_before_bbn"]
    assert not result["annihilation_before_wall_domination"]


def test_domain_wall_bias_required_source_can_annihilate_before_bbn():
    from ptum_defects import domain_wall_bias_diagnostics

    kwargs = dict(
        mu_eff=1.0e4, lambda_psi=0.1,
        hubble_bbn=1.0e-20, reduced_planck_mass=2.435e18,
    )
    threshold = domain_wall_bias_diagnostics(epsilon_bias=0.0, **kwargs)
    epsilon = 2.0 * threshold["required_linear_source_for_bbn_and_domination"]
    result = domain_wall_bias_diagnostics(epsilon_bias=epsilon, **kwargs)
    expected_linear_bias = 2.0 * epsilon * result["vev"]
    assert result["small_bias_tension_approx_valid"]
    # Here epsilon/epsilon_crit is about 1e-24. Direct subtraction of
    # the two O(mu^4/lambda) minima rounds their splitting to exactly zero.
    assert result["vacuum_bias"] == pytest.approx(expected_linear_bias, rel=2.0e-14)
    assert result["hubble_annihilation_estimate"] == pytest.approx(
        expected_linear_bias / result["wall_tension"], rel=2.0e-14
    )
    assert result["annihilation_before_bbn"]
    assert result["annihilation_before_wall_domination"]

def test_required_domain_wall_source_flags_small_bias_extrapolation():
    from ptum_defects import domain_wall_bias_diagnostics

    kwargs = dict(
        mu_eff=1.0e4, lambda_psi=0.1, hubble_bbn=1.0e-20,
        reduced_planck_mass=2.435e18,
    )
    controlled = domain_wall_bias_diagnostics(
        epsilon_bias=0.0, network_area_factor=1.0, **kwargs
    )
    assert controlled["required_linear_source_small_bias_approx_valid"]
    assert controlled["required_linear_source_to_spinodal_ratio"] == pytest.approx(
        controlled["required_linear_source_for_bbn_and_domination"]
        / controlled["epsilon_critical"]
    )
    assert controlled["required_linear_source_to_spinodal_ratio"] < 0.1

    extrapolated = domain_wall_bias_diagnostics(
        epsilon_bias=0.0, network_area_factor=3.0e27, **kwargs
    )
    ratio = extrapolated["required_linear_source_to_spinodal_ratio"]
    assert ratio == pytest.approx(
        extrapolated["required_linear_source_for_bbn_and_domination"]
        / extrapolated["epsilon_critical"]
    )
    assert 0.1 < ratio < 1.0
    assert not extrapolated["required_linear_source_small_bias_approx_valid"]


def test_complex_dimension_five_wilson_coefficient_splits_scalar_and_pseudoscalar_couplings():
    from ptum_defects import broken_phase_fermion_couplings_from_wilson

    coefficient = 0.3 + 0.4j
    vev = 246.0
    cutoff = 1.0e5
    result = broken_phase_fermion_couplings_from_wilson(
        coefficient, higgs_vev=vev, cutoff=cutoff
    )
    factor = vev / (np.sqrt(2.0) * cutoff)
    assert result["scalar_coupling"] == pytest.approx(0.3 * factor)
    assert result["pseudoscalar_coupling"] == pytest.approx(0.4 * factor)
    pure_imaginary = broken_phase_fermion_couplings_from_wilson(
        0.5j, higgs_vev=vev, cutoff=cutoff
    )
    assert pure_imaginary["scalar_coupling"] == 0.0
    assert pure_imaginary["pseudoscalar_coupling"] != 0.0
    doubled_cutoff = broken_phase_fermion_couplings_from_wilson(
        coefficient, higgs_vev=vev, cutoff=2.0 * cutoff
    )
    assert doubled_cutoff["scalar_coupling"] == pytest.approx(
        0.5 * result["scalar_coupling"]
    )
    with pytest.raises(ValueError):
        broken_phase_fermion_couplings_from_wilson(
            coefficient, higgs_vev=vev, cutoff=0.0
        )


def test_wilson_derived_thermal_bias_uses_only_cp_even_scalar_component():
    from ptum_defects import (
        thermal_fermion_bias,
        thermal_fermion_bias_from_wilson,
    )

    temperature = 1.0
    higgs_vev = 246.0
    cutoff = 1.0e5
    coefficient = 0.3 + 0.4j
    scalar_coupling = coefficient.real * higgs_vev / (np.sqrt(2.0) * cutoff)
    result = thermal_fermion_bias_from_wilson(
        [(0.5, coefficient, 3)],
        temperature=temperature,
        higgs_vev=higgs_vev,
        cutoff=cutoff,
    )
    direct = thermal_fermion_bias(
        [(0.5, scalar_coupling, 3)], temperature=temperature
    )
    assert result["epsilon_bias"] == pytest.approx(
        direct["epsilon_bias"], rel=2.0e-14
    )
    term = result["species_terms"][0]
    assert term["pseudoscalar_coupling"] == pytest.approx(
        coefficient.imag * higgs_vev / (np.sqrt(2.0) * cutoff)
    )
    assert result["pseudoscalar_thermal_condensate_assumed_zero"] is True
    assert result["zero_temperature_condensate_included"] is False

    pseudoscalar_only = thermal_fermion_bias_from_wilson(
        [(0.5, 0.4j, 3)],
        temperature=temperature,
        higgs_vev=higgs_vev,
        cutoff=cutoff,
    )
    assert pseudoscalar_only["epsilon_bias"] == 0.0
    assert pseudoscalar_only["species_terms"][0]["pseudoscalar_coupling"] != 0.0


def test_dimension_five_operator_vev_maps_to_dimension_three_bias_source():
    from ptum_defects import bias_from_operator_vev

    epsilon = bias_from_operator_vev(
        operator_vev=2.0e12, cutoff=1.0e16, wilson_coefficient=0.5
    )
    assert epsilon == pytest.approx(1.0e-4)
    with pytest.raises(ValueError):
        bias_from_operator_vev(operator_vev=1.0, cutoff=0.0)


def test_thermal_dirac_condensate_has_correct_relativistic_limit():
    from ptum_defects import thermal_dirac_scalar_condensate

    mass = 1.0e-4
    temperature = 1.0
    nc = 3
    value = thermal_dirac_scalar_condensate(mass, temperature, nc)
    expected = nc * mass * temperature**2 / 6.0
    assert value == pytest.approx(expected, rel=2.0e-6)


def test_thermal_dirac_condensate_scales_as_mass_times_temperature_squared():
    from ptum_defects import thermal_dirac_scalar_condensate

    base = thermal_dirac_scalar_condensate(0.7, 1.4, 3)
    scaled = thermal_dirac_scalar_condensate(1.4, 2.8, 3)
    assert scaled == pytest.approx(8.0 * base, rel=2.0e-11)


def test_thermal_dirac_condensate_vanishes_for_zero_mass_or_temperature():
    from ptum_defects import thermal_dirac_scalar_condensate

    assert thermal_dirac_scalar_condensate(0.0, 1.0, 3) == 0.0
    assert thermal_dirac_scalar_condensate(1.0, 0.0, 3) == 0.0


def test_thermal_fermion_bias_uses_signed_real_couplings_and_cancels():
    from ptum_defects import thermal_fermion_bias

    positive = thermal_fermion_bias([(0.5, 0.2, 1)], temperature=1.0)
    negative = thermal_fermion_bias([(0.5, -0.2, 1)], temperature=1.0)
    cancelled = thermal_fermion_bias(
        [(0.5, 0.2, 1), (0.5, -0.2, 1)], temperature=1.0
    )
    assert positive["epsilon_bias"] < 0.0
    assert negative["epsilon_bias"] > 0.0
    assert cancelled["epsilon_bias"] == pytest.approx(0.0, abs=1.0e-14)
    assert positive["uses_zero_temperature_subtracted_condensate"]
    assert positive["ideal_equilibrium_dirac_gas_only"]


def test_thermal_fermion_bias_rejects_invalid_degeneracy_and_temperature():
    from ptum_defects import thermal_fermion_bias

    with pytest.raises(ValueError):
        thermal_fermion_bias([(0.5, 0.2, 1.5)], temperature=1.0)
    with pytest.raises(ValueError):
        thermal_fermion_bias([(0.5, 0.2, 1)], temperature=-1.0)


def test_manuscript_thermal_domain_wall_bias_keeps_ideal_gas_scope_explicit():
    from pathlib import Path

    manuscript = Path("main.tex").read_text(encoding="utf-8")
    normalized_manuscript = " ".join(manuscript.split())
    assert "eq:ptum_thermal_fermion_condensate" in normalized_manuscript
    assert "eq:ptum_thermal_bias" in normalized_manuscript
    assert "Re}[(C_f)_{ii}]" in normalized_manuscript
    assert "ideal-gas contribution only" in normalized_manuscript
    assert "electroweak crossover" in normalized_manuscript
    assert "not a prediction of the PTUM bias or" in normalized_manuscript
    assert "For a conditional benchmark" in normalized_manuscript
    assert "6.49\\times10^{-11}" in normalized_manuscript
    assert "eq:ptum_domain_wall_area_critical" in normalized_manuscript
    assert "2.10\\times10^{-26}" in normalized_manuscript
    assert "does not evolve wall formation or annihilation" in normalized_manuscript



def test_simulation_reports_deterministic_solver_work_statistics():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=1.0e20,
        psi=1.0e4,
        psi_dot=1.0e8,
    )
    t = np.linspace(0.0, 1.0e-9, 51)
    result = run_simulation(
        p, ic, (t[0], t[-1]), t_eval=t,
        max_rhs_evaluations=DEFAULT_MAX_RHS_EVALUATIONS,
    )
    stats = result["solver_stats"]
    assert stats["method"] == "DOP853"
    assert stats["rhs_evaluations"] == stats["nfev"]
    assert 0 < stats["rhs_evaluations"] <= DEFAULT_MAX_RHS_EVALUATIONS
    assert not stats["budget_exhausted"]
    assert stats["time_variable"] == "tau=mu*t"
    assert stats["state_variables_dimensionless"] is True
    assert stats["state_scales"] == dimensionless_state_scale_metadata(p)


def test_simulation_rhs_work_budget_raises_with_exact_attempt_count():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=1.0e20,
        psi=1.0e4,
        psi_dot=1.0e8,
    )
    t = np.linspace(0.0, 1.0e-9, 11)
    with pytest.raises(RHSWorkBudgetExceeded) as error:
        run_simulation(
            p, ic, (t[0], t[-1]), t_eval=t,
            max_rhs_evaluations=1,
        )
    assert error.value.limit == 1
    assert error.value.evaluations == 2


def test_scan_records_budget_exhaustion_and_preserves_it_in_strict_json(tmp_path):
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    rows = run_parameter_scan(
        p,
        psi_init_range=[0.0],
        psi_dot_init_range=[0.0],
        phi_offset_range=[0.01 * p.Phi_c],
        t_max=0.01,
        n_points=5,
        max_rhs_evaluations=1,
    )
    assert len(rows) == 1
    assert not rows[0]["success"]
    assert rows[0]["solver_stats"] == {
        "method": "DOP853",
        "rhs_evaluations": 2,
        "rhs_evaluation_limit": 1,
        "rtol": 1.0e-9,
        "atol": 1.0e-12,
        "budget_exhausted": True,
        "time_variable": "tau=mu*t",
        "state_variables_dimensionless": True,
        "state_scales": dimensionless_state_scale_metadata(p),
    }

    output = tmp_path / "partial_scan.json"
    save_results(rows, str(output))
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert len(payload) == 1
    assert payload[0]["success"] is False
    assert payload[0]["solver_stats"]["budget_exhausted"] is True
    assert payload[0]["solver_stats"]["rhs_evaluations"] == 2



def test_manuscript_thermal_condensate_and_table_floats_have_safe_layout():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    assert r"\qquad\times" in source
    assert r"\begin{table}[h]" not in source
    assert r"\begin{table}[htbp]" in source



def test_nonfinite_background_state_is_annotated_with_rhs_work_and_fields():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=0.0,
        psi=1.0e100,
        psi_dot=0.0,
    )
    # The deliberately extreme field value overflows the quartic energy
    # term before the solver rejects the non-finite Friedmann source. Treat
    # that warning as part of the tested failure path, not as an unexamined
    # warning in the suite summary.
    with pytest.warns(RuntimeWarning, match="overflow encountered in scalar power"):
        with pytest.raises(RHSIntegrationError) as error:
            run_simulation(
                p, ic, (0.0, 1.0e-9),
                t_eval=np.linspace(0.0, 1.0e-9, 3),
                max_rhs_evaluations=100,
            )
    assert error.value.rhs_evaluations == 1
    assert "rho_psi=inf" in str(error.value)
    assert "psi=1e+100" in str(error.value)


def test_simulation_rejects_nonpositive_or_nonfinite_solver_tolerances():
    p = PTUMParameters()
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=0.0,
        psi=0.0,
        psi_dot=0.0,
    )
    with pytest.raises(ValueError, match="rtol"):
        run_simulation(p, ic, (0.0, 1.0e-9), rtol=0.0)
    with pytest.raises(ValueError, match="atol"):
        run_simulation(p, ic, (0.0, 1.0e-9), atol=float("nan"))



def test_radau_and_dop853_agree_on_a_smooth_evolving_two_field_case():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=1.0e20,
        psi=1.0e4,
        psi_dot=1.0e8,
    )
    t = np.linspace(0.0, 1.0e-9, 101)
    explicit = run_simulation(
        p, ic, (t[0], t[-1]), t_eval=t,
        rtol=1.0e-8, atol=1.0e-10,
        solver_method="DOP853",
    )
    implicit = run_simulation(
        p, ic, (t[0], t[-1]), t_eval=t,
        rtol=1.0e-8, atol=1.0e-10,
        solver_method="Radau",
    )
    assert explicit["solver_stats"]["method"] == "DOP853"
    assert implicit["solver_stats"]["method"] == "Radau"
    scales = {
        "Phi": M_PL,
        "Phi_dot": 1.0e20,
        "psi": 1.0e4,
        "psi_dot": 1.0e8,
    }
    for key, scale in scales.items():
        relative_max = np.max(
            np.abs(explicit[key] - implicit[key])
        ) / scale
        assert relative_max < 5.0e-6


def test_simulation_rejects_unknown_solver_method():
    p = PTUMParameters()
    ic = InitialConditions(
        Phi=0.9 * p.Phi_c,
        Phi_dot=0.0,
        psi=0.0,
        psi_dot=0.0,
    )
    with pytest.raises(ValueError, match="solver_method"):
        run_simulation(
            p, ic, (0.0, 1.0e-9), solver_method="ExplicitEuler"
        )



def test_successful_scan_json_preserves_final_state_for_solver_comparison(tmp_path):
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    rows = run_parameter_scan(
        p,
        psi_init_range=[0.0],
        psi_dot_init_range=[0.0],
        phi_offset_range=[0.01 * p.Phi_c],
        t_max=0.01,
        n_points=11,
        max_rhs_evaluations=DEFAULT_MAX_RHS_EVALUATIONS,
        solver_method="Radau",
    )
    assert rows[0]["success"]
    output = tmp_path / "successful_scan.json"
    save_results(rows, str(output))
    row = json.loads(output.read_text(encoding="utf-8"))[0]
    for key in (
        "final_Phi", "final_Phi_dot", "final_psi", "final_psi_dot",
        "final_H", "final_rho_total", "final_w_psi_exc", "final_Q",
        "final_virial_ratio",
        "max_abs_finite_difference_frw_residual_over_Hrho",
    ):
        assert key in row
    assert row["solver_stats"]["method"] == "Radau"



def test_main_tex_environments_are_balanced_and_nested():
    import re
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    stack = []
    errors = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        # Ignore unescaped comments so commented-out environments do not count.
        line = re.sub(r"(?<!\\)%.*$", "", line)
        for match in re.finditer(r"\\(begin|end)\{([^}]+)\}", line):
            action, environment = match.groups()
            if action == "begin":
                stack.append((environment, line_number))
                continue
            if not stack or stack[-1][0] != environment:
                errors.append((line_number, environment, stack[-1] if stack else None))
            else:
                stack.pop()

    assert not errors, f"Mismatched LaTeX environments: {errors}"
    assert not stack, f"Unclosed LaTeX environments: {stack}"


def test_mukhanov_sasaki_spectrum_claim_remains_author_reported():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    subsection = source.split(
        r"\subsection{Mukhanov--Sasaki mode-by-mode integration}", 1
    )[1].split(r"\section{Late-time dark sector viability}", 1)[0]
    normalized = " ".join(subsection.split())
    # The authors' 200-mode spectrum stays AUTHOR-REPORTED; the repository
    # contains only a partial re-implementation with stated assumptions.
    assert "AUTHOR-REPORTED" in normalized
    assert "re-implementation" in normalized
    assert "not the authors' solver" in normalized
    assert "independently reproduced by a standalone" not in normalized
    assert "does not integrate" in normalized
    assert r"\begin{itemize}" not in subsection
    assert "we performed a full mode-by-mode integration" not in subsection



def test_manuscript_reports_exact_head_scan_and_paired_convergence():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    required = (
        "historical engineering evidence",
        "fresh exact-head DOP853 baseline",
        "100/100",
        "48 non-quartic and 2 insufficient-oscillation rows",
        "41 non-quartic, 4 insufficient-oscillation, and 5 quartic-classifier rows",
        "All five quartic-classifier rows occur only in the low-scale control",
        r"\psi_{\rm init}=5\psi_0",
        r"quantum\_vacuum\_seeded=false",
        "paired exact-head 100-row output-grid/solver-tolerance study",
        "completed 500/500 successful integrations and 400 comparisons",
        "All 100 output-grid comparisons passed",
        "Every row's sampled finite-difference continuity residual decreased",
        "median observed order was 0.9906",
        "The three intermediate comparisons that exceeded the strict state threshold",
        "The finest adjacent tolerance comparison passed 100/100",
        "all 100 regime flags and metric-availability patterns remained unchanged",
        "not evidence for a quantum-seeded attractor",
        "not a microscopic prediction of the present",
    )
    for phrase in required:
        assert phrase in source
    assert "is still running" not in source
    assert "No trajectory passes the joint quartic classifier" not in source
    assert "only two late half-cycles occur" not in source


def test_dimensionless_background_rhs_is_equivalent_to_physical_rhs():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    state_physical = np.array([
        0.9 * p.Phi_c,
        -1.0e20,
        0.2 * p.psi_0,
        0.1 * p.mu * p.psi_0,
    ])
    scales = dimensionless_state_scales(p)
    assert scales.shape == (4,)
    assert np.all(np.isfinite(scales))
    assert np.all(scales > 0.0)
    tau = 0.37
    rhs_physical = background_equations(tau / p.mu, state_physical, p)
    rhs_dimensionless = dimensionless_background_equations(
        tau, state_physical / scales, p
    )
    expected = rhs_physical / (p.mu * scales)
    np.testing.assert_allclose(
        rhs_dimensionless, expected, rtol=1.0e-13, atol=1.0e-13
    )


def test_dimensionless_state_scale_metadata_has_correct_component_order():
    p = PTUMParameters(V0=1.0e50, m_psi=1.0e5, lambda_psi=0.1)
    metadata = dimensionless_state_scale_metadata(p)
    assert set(metadata) == {
        "mu_GeV", "Phi_GeV", "Phi_dot_GeV2", "psi_GeV", "psi_dot_GeV2"
    }
    scales = dimensionless_state_scales(p)
    assert metadata["mu_GeV"] == p.mu
    assert metadata["Phi_GeV"] == scales[0]
    assert metadata["Phi_dot_GeV2"] == scales[1]
    assert metadata["psi_GeV"] == scales[2]
    assert metadata["psi_dot_GeV2"] == scales[3]



def test_targeted_convergence_probe_covers_two_budget_rows_and_two_high_Q_controls():
    assert len(CONVERGENCE_CASES) == 4
    assert {case["name"] for case in CONVERGENCE_CASES} == {
        "high_scale_implicit_budget_row",
        "low_scale_implicit_budget_row",
        "high_scale_largest_Q_row",
        "low_scale_largest_Q_row",
    }
    assert OUTPUT_GRIDS == (4001, 8001, 16001, 32001, 64001, 128001, 256001)
    assert TOLERANCE_LEVELS == (
        (1.0e-9, 1.0e-12),
        (1.0e-10, 1.0e-13),
        (1.0e-11, 1.0e-14),
    )


def test_convergence_relative_difference_is_scale_aware_and_handles_missing_values():
    assert relative_difference(1.0, 1.0 + 1.0e-8, 1.0) == pytest.approx(1.0e-8)
    assert relative_difference(0.0, 1.0e-16, 1.0) == pytest.approx(1.0e-2)
    assert relative_difference(None, 1.0, 1.0) is None
    assert _finite_float(float("nan")) is None
    assert _finite_float(float("inf")) is None


def test_convergence_comparison_fails_closed_when_a_run_is_unsuccessful():
    failed = {"success": False, "error": "budget exhausted"}
    successful = {"success": True}
    comparison = _compare_records(failed, successful, None, "tolerance")
    assert comparison["comparison_available"] is False
    assert comparison["reference_success"] is False
    assert comparison["candidate_success"] is True



def test_targeted_convergence_acceptance_limits_are_explicit_and_provisional():
    assert TARGETED_TOLERANCE_LIMITS == {
        "max_final_state_relative_difference": 1.0e-6,
        "max_classification_relative_difference": 1.0e-5,
    }
    assert TARGETED_GRID_LIMITS == {
        "Q_final_absolute_difference": 1.0e-3,
        "w_final_absolute_difference": 1.0e-3,
        "virial_final_absolute_difference": 1.0e-3,
        "finite_difference_continuity_residual_absolute_difference": 1.0e-3,
    }



def test_full_grid_convergence_profile_matches_declared_100_row_dop853_grid():
    assert FULL_GRID_EXPECTED_ROWS == 100
    assert FULL_GRID_N_POINTS == 256001
    assert FULL_GRID_RTOL == 1.0e-9
    assert FULL_GRID_ATOL == 1.0e-12
    assert FULL_GRID_MAX_RHS == 1_000_000



def test_full_grid_json_sanitizer_replaces_nonfinite_values_with_null():
    sanitized = full_grid_json_safe({
        "nan": float("nan"),
        "positive_inf": float("inf"),
        "negative_inf": float("-inf"),
        "nested": [1.0, float("nan")],
    })
    assert sanitized == {
        "nan": None,
        "positive_inf": None,
        "negative_inf": None,
        "nested": [1.0, None],
    }



def test_dense_cycle_integrals_are_invariant_to_output_sampling_density():
    from ptum_task1_simulation import PTUMParameters

    params = PTUMParameters(lambda_psi=0.1)
    mu = params.mu
    amplitude = 0.2 * params.psi_0
    phi_value = 0.99 * params.Phi_c

    # Analytic harmonic trajectory used as a continuous dense-output oracle.
    # Keep tau=mu*t and the physical-time derivative dimensionally consistent
    # with the model mass scale, then vary only the requested output grid.
    def dense_state(tau):
        return np.asarray([
            phi_value,
            0.0,
            amplitude * np.cos(tau),
            -mu * amplitude * np.sin(tau),
        ])

    # Mimic OdeSolution.ts: the adaptive solver mesh is held fixed while
    # t_eval/output sampling changes by a factor of forty.
    dense_state.ts = np.linspace(0.0, 4.0 * np.pi, 4001)
    scales = np.ones(4)
    coarse_tau = np.linspace(0.0, 4.0 * np.pi, 101)
    fine_tau = np.linspace(0.0, 4.0 * np.pi, 4001)
    coarse = compute_dense_cycle_diagnostics(
        dense_state, coarse_tau, mu, scales, params, len(coarse_tau)
    )
    fine = compute_dense_cycle_diagnostics(
        dense_state, fine_tau, mu, scales, params, len(fine_tau)
    )

    expected_q = (
        3.0 * params.lambda_psi * amplitude**2
        / (4.0 * abs(meff_sq_psi(phi_value, params)))
    )
    expected_virial = (
        4.0 * mu**2 / (3.0 * params.lambda_psi * amplitude**2)
    )
    np.testing.assert_allclose(
        coarse["Q"][np.isfinite(coarse["Q"])],
        expected_q, rtol=2.0e-8, atol=0.0,
    )
    np.testing.assert_allclose(
        fine["Q"][np.isfinite(fine["Q"])],
        expected_q, rtol=2.0e-8, atol=0.0,
    )
    np.testing.assert_allclose(
        coarse["virial_ratio"][np.isfinite(coarse["virial_ratio"])],
        expected_virial, rtol=2.0e-8, atol=0.0,
    )
    np.testing.assert_allclose(
        fine["virial_ratio"][np.isfinite(fine["virial_ratio"])],
        expected_virial, rtol=2.0e-8, atol=0.0,
    )
    assert len(coarse["w_avg"]) == len(fine["w_avg"]) == 4
    assert len(coarse["Q_cycle"]) == len(coarse["virial_ratio_cycle"]) == 4
    assert len(coarse["H_avg_cycle"]) == 4
    assert np.all(np.isfinite(coarse["H_avg_cycle"]))
    assert np.all(coarse["H_avg_cycle"] > 0.0)
    np.testing.assert_allclose(
        coarse["turning_times"],
        np.arange(5, dtype=float) * np.pi / mu,
        rtol=0.0, atol=2.0e-10,
    )
    assert coarse["turning_times"] == pytest.approx(
        fine["turning_times"], abs=2.0e-10
    )
    assert coarse["max_relative_quadrature_error"] < 1.0e-8
    assert fine["max_relative_quadrature_error"] < 1.0e-8



def test_dense_cycle_integrals_preserve_physical_units_when_mu_is_not_one():
    from ptum_task1_simulation import PTUMParameters

    mu = 2.5
    # Choose m_psi so the model's tachyonic scale is exactly the non-unit
    # frequency used by the synthetic dense solution.
    params = PTUMParameters(
        lambda_psi=0.1,
        m_psi=mu / np.sqrt(1.0 - 0.99**2),
    )
    assert params.mu == pytest.approx(mu, rel=1.0e-12)
    amplitude = 0.2 * params.psi_0
    phi_value = 0.99 * params.Phi_c

    # The dense ODE solution is parameterized by tau=mu*t, while psi_dot
    # remains a physical-time derivative. This catches accidental mixing
    # of tau derivatives with physical velocities in cycle energies.
    def dense_state(tau):
        return np.asarray([
            phi_value,
            0.0,
            amplitude * np.cos(tau),
            -mu * amplitude * np.sin(tau),
        ])

    dense_state.ts = np.linspace(0.0, 4.0 * np.pi, 4001)
    tau = np.linspace(0.0, 4.0 * np.pi, 101)
    result = compute_dense_cycle_diagnostics(
        dense_state, tau, mu, np.ones(4), params, len(tau)
    )

    expected_q = (
        3.0 * params.lambda_psi * amplitude**2
        / (4.0 * abs(meff_sq_psi(phi_value, params)))
    )
    expected_virial = (
        4.0 * mu**2 / (3.0 * params.lambda_psi * amplitude**2)
    )
    np.testing.assert_allclose(
        result["Q_cycle"], expected_q, rtol=2.0e-8, atol=0.0
    )
    np.testing.assert_allclose(
        result["virial_ratio_cycle"], expected_virial,
        rtol=2.0e-8, atol=0.0,
    )
    np.testing.assert_allclose(
        result["turning_times"],
        np.arange(5, dtype=float) * np.pi / mu,
        rtol=0.0, atol=2.0e-10,
    )
    assert result["root_refinement_converged"]
    assert result["max_relative_quadrature_error"] < 1.0e-8

def test_dense_cycle_root_bracketing_resolves_multiple_turns_per_solver_step():
    params = PTUMParameters()
    tau = np.linspace(0.0, 1.0, 101)
    scales = np.ones(4)

    # Ten simple roots of psi_dot lie inside one deliberately coarse
    # accepted-step interval. Endpoint and midpoint-only bracketing misses
    # most of them, while dense interval subdivision resolves each root.
    frequency = 10.0 * np.pi

    def rapidly_oscillating_state(time):
        return np.asarray([
            0.99 * params.Phi_c,
            0.0,
            np.sin(frequency * time) / frequency,
            np.cos(frequency * time),
        ])

    rapidly_oscillating_state.ts = np.asarray([0.0, 1.0])
    result = compute_dense_cycle_diagnostics(
        rapidly_oscillating_state,
        tau,
        1.0,
        scales,
        params,
        len(tau),
    )
    expected_roots = (np.arange(10, dtype=float) + 0.5) / 10.0
    assert result["turning_times"] == pytest.approx(
        expected_roots, abs=2.0e-10
    )



def test_dense_cycle_root_bracketing_refines_until_root_count_stabilizes():
    params = PTUMParameters()
    tau = np.linspace(0.0, 1.0, 101)
    scales = np.ones(4)
    frequency = 40.0 * np.pi

    def high_frequency_state(time):
        return np.asarray([
            0.99 * params.Phi_c,
            0.0,
            np.sin(frequency * time) / frequency,
            np.cos(frequency * time),
        ])

    # One coarse accepted interval hides many roots at low subdivision
    # counts. The diagnostic must refine until root count and locations agree.
    high_frequency_state.ts = np.asarray([0.0, 1.0])
    result = compute_dense_cycle_diagnostics(
        high_frequency_state, tau, 1.0, scales, params, len(tau)
    )
    expected_roots = (np.arange(40, dtype=float) + 0.5) / 40.0
    assert result["turning_times"] == pytest.approx(
        expected_roots, abs=2.0e-10
    )
    assert result["root_refinement_converged"] is True
    assert result["root_bracketing_subdivisions"] in (32, 64, 128)


def test_dense_cycle_integrals_are_invariant_to_adaptive_solver_mesh_partition():
    params = PTUMParameters()
    tau = np.linspace(0.0, 1.0, 101)
    scales = np.ones(4)
    frequency = 10.0 * np.pi
    phi_value = 0.99 * params.Phi_c
    amplitude = 0.2 * params.psi_0

    def make_dense_state(mesh):
        def dense_state(time):
            return np.asarray([
                phi_value,
                0.0,
                amplitude * np.sin(frequency * time),
                amplitude * frequency * np.cos(frequency * time),
            ])
        dense_state.ts = np.asarray(mesh, dtype=float)
        return dense_state

    coarse_mesh_state = make_dense_state([0.0, 1.0])
    irregular_mesh_state = make_dense_state(
        [0.0, 0.07, 0.19, 0.31, 0.58, 0.73, 0.91, 1.0]
    )
    coarse = compute_dense_cycle_diagnostics(
        coarse_mesh_state, tau, 1.0, scales, params, len(tau)
    )
    irregular = compute_dense_cycle_diagnostics(
        irregular_mesh_state, tau, 1.0, scales, params, len(tau)
    )

    assert coarse["root_refinement_converged"]
    assert irregular["root_refinement_converged"]
    np.testing.assert_allclose(
        coarse["turning_times"], irregular["turning_times"],
        rtol=0.0, atol=2.0e-10,
    )
    np.testing.assert_allclose(
        coarse["Q_cycle"], irregular["Q_cycle"],
        rtol=2.0e-9, atol=0.0,
    )
    np.testing.assert_allclose(
        coarse["virial_ratio_cycle"], irregular["virial_ratio_cycle"],
        rtol=2.0e-9, atol=0.0,
    )
    np.testing.assert_allclose(
        coarse["w_avg"], irregular["w_avg"],
        rtol=2.0e-9, atol=2.0e-12,
    )
    np.testing.assert_allclose(
        coarse["H_avg_cycle"], irregular["H_avg_cycle"],
        rtol=2.0e-9, atol=0.0,
    )



def test_dense_cycle_diagnostics_are_stable_across_real_dop853_step_sizes():
    params = PTUMParameters()
    tau = np.linspace(0.0, 1.0, 501)
    scales = np.ones(4)
    omega = 10.0 * np.pi
    initial = np.asarray([
        0.99 * params.Phi_c,
        0.0,
        0.2 * params.psi_0,
        0.0,
    ])

    def rhs(_time, state):
        return np.asarray([
            state[1],
            0.0,
            state[3],
            -(omega**2) * state[2],
        ])

    solutions = [
        solve_ivp(
            rhs, (0.0, 1.0), initial, method="DOP853",
            rtol=rtol, atol=atol, max_step=max_step,
            dense_output=True,
        )
        for rtol, atol, max_step in (
            (1.0e-8, 1.0e-11, 0.08),
            (1.0e-11, 1.0e-14, 0.025),
        )
    ]
    assert all(solution.success for solution in solutions)
    assert all(solution.sol is not None for solution in solutions)

    diagnostics = [
        compute_dense_cycle_diagnostics(
            solution.sol, tau, 1.0, scales, params, len(tau)
        )
        for solution in solutions
    ]
    coarse, fine = diagnostics
    assert coarse["root_refinement_converged"]
    assert fine["root_refinement_converged"]
    np.testing.assert_allclose(
        coarse["turning_times"], fine["turning_times"],
        rtol=0.0, atol=2.0e-6,
    )
    np.testing.assert_allclose(
        coarse["Q_cycle"], fine["Q_cycle"],
        rtol=2.0e-5, atol=2.0e-10,
    )
    np.testing.assert_allclose(
        coarse["virial_ratio_cycle"], fine["virial_ratio_cycle"],
        rtol=2.0e-5, atol=2.0e-10,
    )
    np.testing.assert_allclose(
        coarse["w_avg"], fine["w_avg"],
        rtol=2.0e-5, atol=2.0e-10,
    )
    np.testing.assert_allclose(
        coarse["H_avg_cycle"], fine["H_avg_cycle"],
        rtol=2.0e-5, atol=2.0e-10,
    )



@pytest.mark.parametrize("bad_time", [np.nan, np.inf, -np.inf])
def test_dense_cycle_diagnostics_reject_nonfinite_output_times(bad_time):
    params = PTUMParameters()
    tau = np.linspace(0.0, 1.0, 11)
    tau[5] = bad_time
    with pytest.raises(ValueError, match="invalid dense-cycle diagnostic inputs"):
        compute_dense_cycle_diagnostics(
            lambda _time: np.zeros(4), tau, 1.0, np.ones(4), params, len(tau)
        )


@pytest.mark.parametrize(
    "bad_state",
    [
        np.zeros(3),
        np.asarray([0.0, 0.0, 0.0, np.nan]),
        np.asarray([0.0, 0.0, 0.0, np.inf]),
    ],
)
def test_dense_cycle_diagnostics_reject_malformed_or_nonfinite_dense_states(
    bad_state,
):
    params = PTUMParameters()
    tau = np.linspace(0.0, 1.0, 11)
    with pytest.raises(
        ValueError, match="dense solution must return four finite state components"
    ):
        compute_dense_cycle_diagnostics(
            lambda _time: bad_state, tau, 1.0, np.ones(4), params, len(tau)
        )



def test_dense_cycle_diagnostics_are_independent_of_output_sampling_density():
    params = PTUMParameters()
    scales = np.ones(4)
    omega = 10.0 * np.pi
    initial = np.asarray([
        0.99 * params.Phi_c,
        0.0,
        0.2 * params.psi_0,
        0.0,
    ])

    def rhs(_time, state):
        return np.asarray([
            state[1],
            0.0,
            state[3],
            -(omega**2) * state[2],
        ])

    solution = solve_ivp(
        rhs, (0.0, 1.0), initial, method="DOP853",
        rtol=1.0e-11, atol=1.0e-14, max_step=0.025,
        dense_output=True,
    )
    assert solution.success
    assert solution.sol is not None

    outputs = [
        np.linspace(0.0, 1.0, count)
        for count in (31, 501, 4001)
    ]
    diagnostics = [
        compute_dense_cycle_diagnostics(
            solution.sol, output_times, 1.0, scales, params, len(output_times)
        )
        for output_times in outputs
    ]
    reference = diagnostics[0]
    for result in diagnostics[1:]:
        np.testing.assert_array_equal(
            result["turning_times"], reference["turning_times"]
        )
        np.testing.assert_array_equal(result["Q_cycle"], reference["Q_cycle"])
        np.testing.assert_array_equal(
            result["virial_ratio_cycle"], reference["virial_ratio_cycle"]
        )
        np.testing.assert_array_equal(result["w_avg"], reference["w_avg"])
        np.testing.assert_array_equal(
            result["H_avg_cycle"], reference["H_avg_cycle"]
        )


def test_dense_cycle_diagnostics_reject_stationary_zero_solution():
    params = PTUMParameters()
    tau = np.linspace(0.0, 20.0, 1001)
    scales = np.ones(4)

    def stationary_state(_tau):
        return np.zeros(4, dtype=float)

    result = compute_dense_cycle_diagnostics(
        stationary_state, tau, 1.0, scales, params, len(tau)
    )
    assert result["turning_times"] == []
    assert len(result["w_avg"]) == 0
    assert len(result["t_avg"]) == 0
    assert not np.any(np.isfinite(result["Q"]))
    assert not np.any(np.isfinite(result["virial_ratio"]))


def test_dense_cycle_diagnostics_do_not_count_monotonic_motion_as_cycles():
    params = PTUMParameters()
    tau = np.linspace(0.0, 20.0, 1001)
    scales = np.ones(4)

    def monotonic_state(time):
        return np.asarray([0.99 * params.Phi_c, 0.0, time, 1.0])

    result = compute_dense_cycle_diagnostics(
        monotonic_state, tau, 1.0, scales, params, len(tau)
    )
    assert result["turning_times"] == []
    assert len(result["w_avg"]) == 0
    assert len(result["t_avg"]) == 0



def test_late_time_adiabaticity_uses_dense_cycle_boundaries_and_hubble_means():
    from ptum_task1_simulation import _late_time_adiabaticity_diagnostic

    # Deliberately nonuniform output times: the final 20% in physical
    # elapsed time starts at t=8. The first late cycle straddles t=8 but
    # has its midpoint at t=8, matching the classifier's midpoint rule.
    # Dense-cycle diagnostics must not depend on sampled H or psi_dot arrays.
    result = {
        "t": np.asarray([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 9.0, 9.5, 10.0]),
        "H": np.asarray([0.5]),
        "psi_dot": np.asarray([0.0]),
        "cycle_turning_times": [1.0, 2.0, 3.0, 4.0, 7.5, 8.5, 9.0, 9.5, 10.0],
        "H_avg_cycle": [0.5, 0.5, 0.5, 0.5, 0.01, 0.01, 0.01, 0.01],
    }
    diagnostic = _late_time_adiabaticity_diagnostic(result)
    expected = 0.01 / (np.pi / 0.5)
    assert diagnostic["n_late_half_cycles"] == 4
    assert diagnostic["H_over_omega_max"] == pytest.approx(expected)
    assert diagnostic["adiabaticity_valid"]



def test_classifier_uses_elapsed_physical_time_for_dense_cycle_tail():
    from ptum_task1_simulation import classify_outcome

    times = np.asarray([
        0.0, 0.1, 0.2, 0.3, 0.4, 0.5,
        0.6, 0.7, 0.8, 9.0, 9.5, 10.0,
    ])
    cycle_midpoints = np.asarray([1.5, 2.5, 3.5, 6.0, 8.25, 8.75, 9.25, 9.75])
    result = {
        "success": True,
        "t": times,
        "w_psi_avg": np.full(8, 1.0 / 3.0),
        "t_avg": cycle_midpoints,
        # The early-time cycles look quartic, but the final 20% in elapsed
        # physical time is deliberately non-quartic.
        "Q_cycle": np.asarray([4.0, 4.0, 4.0, 4.0, 0.2, 0.2, 0.2, 0.2]),
        "virial_ratio_cycle": np.ones(8),
        "quadratic_virial_ratio": np.ones(len(times)),
        "cycle_turning_times": [1.0, 2.0, 3.0, 4.0, 8.0, 8.5, 9.0, 9.5, 10.0],
        "H_avg_cycle": np.full(8, 0.01),
    }
    classification = classify_outcome(result, PTUMParameters())
    assert classification["Q_final"] == pytest.approx(0.2)
    assert classification["regime"] == "non_quartic"
    assert not classification["quartic_achieved"]


def test_full_reheating_scalar_and_higgs_eom_sources_are_explicit_in_manuscript():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert "eq:psi_full_reheating_eom" in source
    assert "eq:higgs_full_reheating_eom" in source
    assert r"\begin{aligned} D_\mu D^\mu H" in source
    assert r"=J_H." in source
    assert r"J_H \equiv{}&" in source
    assert r"\frac{\partial U_{{\rm SM},Y}}{\partial H^\dagger}" in source
    assert r"\frac{\partial U_Y}{\partial H^\dagger}" in source
    assert "g_{\\psi H}\\psi H^\\dagger H" in source
    assert "mathcal O_{\\rm SM}" in source
    assert "do not imply that the present homogeneous code evolves the Higgs or fermion fields" in source


def test_pr2_full_scan_opt_in_runs_targeted_convergence_job():
    from pathlib import Path

    workflow = Path(".github/workflows/ptum-scientific-tests.yml").read_text(
        encoding="utf-8"
    )
    convergence_job = workflow.split("  scan-convergence:", 1)[1].split(
        "  latex-build:", 1
    )[0]
    normalized = " ".join(convergence_job.split())
    assert (
        "github.event.pull_request.head.ref == "
        "'ptum/scientific-consistency-fixes-2026-11-13'"
    ) in normalized
    assert "contains(github.event.pull_request.title, '[FULL-SCAN]')" in normalized
    assert "ptum/convergence-" in normalized



def test_pr2_full_scan_opt_in_runs_full_grid_convergence_job():
    from pathlib import Path

    workflow = Path(".github/workflows/ptum-scientific-tests.yml").read_text(
        encoding="utf-8"
    )
    full_grid_job = workflow.split(
        "  scan-full-grid-convergence:", 1
    )[1].split("  latex-build:", 1)[0]
    normalized = " ".join(full_grid_job.split())
    assert (
        "github.event.pull_request.head.ref == "
        "'ptum/scientific-consistency-fixes-2026-11-13'"
    ) in normalized
    assert "contains(github.event.pull_request.title, '[FULL-SCAN]')" in normalized
    assert "python ptum_full_grid_convergence_study.py" in normalized
    assert "256,001" in normalized
    assert "--output ptum_full_grid_convergence_study.json" in normalized
    assert "--checkpoint ptum_full_grid_convergence_study_checkpoint.json" in normalized


def test_paired_convergence_profiles_reuse_one_complete_initial_condition_grid():
    from ptum_full_grid_convergence_study import (
        EXPECTED_ROWS,
        OUTPUT_GRID_REFERENCE,
        OUTPUT_GRID_REFINED,
        STUDY_SPECS,
        TOLERANCE_LEVELS,
        _build_cases,
    )

    cases, scenario_params = _build_cases()
    assert len(cases) == EXPECTED_ROWS == 100
    assert len({case["row_key"] for case in cases}) == EXPECTED_ROWS
    assert len(scenario_params) == 2
    assert all(
        case["params"] is scenario_params[case["scenario"]]
        for case in cases
    )
    assert [spec["n_output_points"] for spec in STUDY_SPECS] == [
        OUTPUT_GRID_REFERENCE,
        OUTPUT_GRID_REFINED,
        OUTPUT_GRID_REFINED,
        OUTPUT_GRID_REFINED,
        OUTPUT_GRID_REFINED,
    ]
    assert len(STUDY_SPECS) == 5
    assert [(spec["rtol"], spec["atol"]) for spec in STUDY_SPECS] == [
        TOLERANCE_LEVELS[0],
        TOLERANCE_LEVELS[0],
        TOLERANCE_LEVELS[1],
        TOLERANCE_LEVELS[2],
        TOLERANCE_LEVELS[3],
    ]


def test_classifier_falls_back_to_sampled_diagnostics_when_dense_cycle_arrays_are_empty():
    result = {
        "success": True,
        "w_psi_avg": np.array([0.0, 0.1, 0.2, 1.0 / 3.0, 1.0 / 3.0]),
        "Q": np.concatenate([np.zeros(80), np.full(20, 10.0)]),
        "virial_ratio": np.concatenate([np.full(80, 0.2), np.ones(20)]),
        "t_avg": np.array([]),
        "Q_cycle": np.array([]),
        "virial_ratio_cycle": np.array([]),
    }
    _add_fast_adiabatic_oscillation_history(result)
    classification = classify_outcome(result, PTUMParameters())
    assert classification["regime"] == "quartic"
    assert classification["quartic_achieved"]
    assert classification["Q_final"] == pytest.approx(10.0)


def test_dense_cycle_root_detector_keeps_roundoff_zero_final_endpoint():
    params = PTUMParameters()
    amplitude = 0.2 * params.psi_0

    def dense_state(tau):
        return np.asarray([
            0.99 * params.Phi_c,
            0.0,
            amplitude * np.cos(tau),
            -amplitude * np.sin(tau),
        ])

    dense_state.ts = np.linspace(0.0, 4.0 * np.pi, 401)
    tau = np.linspace(0.0, 4.0 * np.pi, 31)
    result = compute_dense_cycle_diagnostics(
        dense_state, tau, 1.0, np.ones(4), params, len(tau)
    )
    np.testing.assert_allclose(
        result["turning_times"],
        np.arange(5, dtype=float) * np.pi,
        rtol=0.0,
        atol=2.0e-10,
    )
    assert len(result["Q_cycle"]) == 4


def test_paired_full_grid_study_uses_five_complete_profiles():
    from ptum_full_grid_convergence_study import STUDY_SPECS

    assert [item["name"] for item in STUDY_SPECS] == [
        "reference_4001",
        "grid_256001",
        "tolerance_1e-10_1e-13",
        "tolerance_1e-11_1e-14",
        "tolerance_1e-12_1e-15",
    ]
    assert [item["comparison_role"] for item in STUDY_SPECS] == [
        "reference",
        "output_grid",
        "solver_tolerance",
        "solver_tolerance",
        "solver_tolerance",
    ]
    assert [(item["rtol"], item["atol"]) for item in STUDY_SPECS] == [
        (1.0e-9, 1.0e-12),
        (1.0e-9, 1.0e-12),
        (1.0e-10, 1.0e-13),
        (1.0e-11, 1.0e-14),
        (1.0e-12, 1.0e-15),
    ]
    assert STUDY_SPECS[0]["n_output_points"] == 4001
    assert all(item["n_output_points"] == 256001 for item in STUDY_SPECS[1:])


def test_paired_full_grid_row_key_uses_dimensionless_initial_conditions():
    from ptum_full_grid_convergence_study import build_row_key

    params = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    key = build_row_key(
        "low_scale_underdamped_control",
        {
            "psi_init": 2.0 * params.psi_0,
            "psi_dot_init": 0.5 * params.mu * params.psi_0,
            "phi_offset": 0.01 * params.Phi_c,
        },
        params,
    )
    assert key == (
        "low_scale_underdamped_control|seed=2|velocity=0.5|offset=0.01"
    )


def test_paired_full_grid_comparator_accepts_identical_complete_records():
    from ptum_full_grid_convergence_study import compare_records

    params = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    record = {
        "success": True,
        "row_key": "synthetic|seed=1|velocity=0|offset=0.01",
        "final_state": {
            "Phi": params.Phi_c,
            "Phi_dot": params.mu * params.Phi_c,
            "psi": params.psi_0,
            "psi_dot": params.mu * params.psi_0,
            "H": params.H_threshold_exact_end,
            "rho_total": params.V0,
        },
        "classification": {
            "Q_final": 2.2,
            "w_final": 1.0 / 3.0,
            "virial_final": 1.0,
            "quadratic_virial_final": 0.0,
            "H_over_omega_max": 0.01,
            "regime": "quartic",
            "quartic_achieved": True,
            "n_late_half_cycles": 5,
            "n_oscillations": 5,
            "adiabaticity_valid": True,
        },
        "diagnostics": {
            "max_abs_relative_frw_continuity_residual": 1.0e-10,
            "max_abs_finite_difference_frw_residual_over_Hrho": 1.0e-3,
        },
    }
    comparison = compare_records(record, record, params, "solver_tolerance")
    assert comparison["comparison_available"]
    assert comparison["comparison_pass"]


def test_paired_full_grid_comparator_rejects_state_or_regime_instability():
    from copy import deepcopy
    from ptum_full_grid_convergence_study import compare_records

    params = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    reference = {
        "success": True,
        "row_key": "synthetic|seed=1|velocity=0|offset=0.01",
        "final_state": {
            "Phi": params.Phi_c,
            "Phi_dot": params.mu * params.Phi_c,
            "psi": params.psi_0,
            "psi_dot": params.mu * params.psi_0,
            "H": params.H_threshold_exact_end,
            "rho_total": params.V0,
        },
        "classification": {
            "Q_final": 2.2,
            "w_final": 1.0 / 3.0,
            "virial_final": 1.0,
            "quadratic_virial_final": 0.0,
            "H_over_omega_max": 0.01,
            "regime": "quartic",
            "quartic_achieved": True,
            "n_late_half_cycles": 5,
            "n_oscillations": 5,
            "adiabaticity_valid": True,
        },
        "diagnostics": {
            "max_abs_relative_frw_continuity_residual": 1.0e-10,
            "max_abs_finite_difference_frw_residual_over_Hrho": 1.0e-3,
        },
    }
    unstable_state = deepcopy(reference)
    unstable_state["final_state"]["Phi"] *= 1.0 + 2.0e-6
    assert not compare_records(
        reference, unstable_state, params, "solver_tolerance"
    )["comparison_pass"]

    unstable_regime = deepcopy(reference)
    unstable_regime["classification"]["regime"] = "non_quartic"
    unstable_regime["classification"]["quartic_achieved"] = False
    assert not compare_records(
        reference, unstable_regime, params, "solver_tolerance"
    )["comparison_pass"]


def test_paired_comparator_normalizes_near_zero_dimensionless_w_absolutely():
    from copy import deepcopy
    from ptum_full_grid_convergence_study import compare_records

    params = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    reference = {
        "success": True,
        "row_key": "synthetic|seed=1|velocity=0|offset=0.01",
        "final_state": {
            "Phi": params.Phi_c,
            "Phi_dot": params.mu * params.Phi_c,
            "psi": params.psi_0,
            "psi_dot": params.mu * params.psi_0,
            "H": params.H_threshold_exact_end,
            "rho_total": params.V0,
        },
        "classification": {
            "Q_final": 1.0,
            "w_final": -2.5329e-6,
            "virial_final": 1.0,
            "quadratic_virial_final": None,
            "H_over_omega_max": 0.01,
            "regime": "non_quartic",
            "quartic_achieved": False,
            "n_late_half_cycles": 5,
            "n_oscillations": 5,
            "adiabaticity_valid": True,
        },
        "diagnostics": {
            "max_abs_relative_frw_continuity_residual": 1.0e-10,
            "max_abs_finite_difference_frw_residual_over_Hrho": 1.0e-3,
        },
    }
    candidate = deepcopy(reference)
    candidate["classification"]["w_final"] += 1.0e-10

    comparison = compare_records(
        reference, candidate, params, "solver_tolerance"
    )
    assert (
        comparison["classification_relative_differences"]["w_final"]
        > 1.0e-5
    )
    assert (
        comparison["classification_normalized_absolute_differences"]["w_final"]
        == pytest.approx(1.0e-10)
    )
    assert comparison["classification_pass"]
    assert comparison["comparison_pass"]


def test_output_grid_comparison_requires_finite_difference_residual_reduction():
    from copy import deepcopy
    from ptum_full_grid_convergence_study import compare_records

    params = PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1)
    reference = {
        "success": True,
        "row_key": "synthetic|seed=1|velocity=0|offset=0.01",
        "final_state": {
            "Phi": params.Phi_c,
            "Phi_dot": params.mu * params.Phi_c,
            "psi": params.psi_0,
            "psi_dot": params.mu * params.psi_0,
            "H": params.H_threshold_exact_end,
            "rho_total": params.V0,
        },
        "classification": {
            "Q_final": 2.2,
            "w_final": 1.0 / 3.0,
            "virial_final": 1.0,
            "quadratic_virial_final": None,
            "H_over_omega_max": 0.01,
            "regime": "non_quartic",
            "quartic_achieved": False,
            "n_late_half_cycles": 5,
            "n_oscillations": 5,
            "adiabaticity_valid": True,
        },
        "diagnostics": {
            "max_abs_relative_frw_continuity_residual": 1.0e-10,
            "max_abs_finite_difference_frw_residual_over_Hrho": 1.0e-2,
        },
    }
    refined = deepcopy(reference)
    refined["diagnostics"][
        "max_abs_finite_difference_frw_residual_over_Hrho"
    ] = 1.0e-2 / 64.0
    comparison = compare_records(reference, refined, params, "output_grid")
    assert comparison["comparison_pass"]
    assert comparison["finite_difference_residual_grid_reduction_factor"] == pytest.approx(64.0)
    assert comparison["finite_difference_residual_grid_observed_order"] == pytest.approx(1.0)

    no_improvement = deepcopy(reference)
    no_improvement["diagnostics"][
        "max_abs_finite_difference_frw_residual_over_Hrho"
    ] = 1.01e-2
    assert not compare_records(
        reference, no_improvement, params, "output_grid"
    )["comparison_pass"]


def test_output_grid_fd_summary_requires_all_rows_and_near_first_order_scaling():
    from ptum_full_grid_convergence_study import (
        summarize_output_grid_finite_difference_convergence,
    )

    comparisons = [
        {
            "comparison_role": "output_grid",
            "comparison_available": True,
            "reference_finite_difference_residual_over_Hrho": 1.0,
            "candidate_finite_difference_residual_over_Hrho": 1.0 / 64.0,
        },
        {
            "comparison_role": "output_grid",
            "comparison_available": True,
            "reference_finite_difference_residual_over_Hrho": 1.0,
            "candidate_finite_difference_residual_over_Hrho": 1.0 / 32.0,
        },
    ]
    summary = summarize_output_grid_finite_difference_convergence(
        comparisons, expected_rows=2
    )
    assert summary["pass"]
    assert summary["median_observed_order"] == pytest.approx(11.0 / 12.0)

    failed = [dict(item) for item in comparisons]
    failed[1]["candidate_finite_difference_residual_over_Hrho"] = 1.1
    assert not summarize_output_grid_finite_difference_convergence(
        failed, expected_rows=2
    )["pass"]
    assert not summarize_output_grid_finite_difference_convergence(
        comparisons[:1], expected_rows=2
    )["pass"]


def test_paired_tolerance_summary_requires_monotonic_envelopes_and_final_pair():
    from copy import deepcopy
    from ptum_full_grid_convergence_study import (
        FINAL_FIELDS,
        CLASSIFICATION_METRICS,
        STUDY_SPECS,
        summarize_solver_tolerance_convergence,
    )

    tolerance_specs = [
        item["name"] for item in STUDY_SPECS
        if item["comparison_role"] == "solver_tolerance"
    ]
    comparisons = []
    for step_index, candidate_spec in enumerate(tolerance_specs):
        state_error = 1.0e-3 * (0.1 ** step_index)
        classification_error = 1.0e-5 * (0.1 ** step_index)
        for row_index in range(2):
            comparisons.append({
                "comparison_role": "solver_tolerance",
                "candidate_spec": candidate_spec,
                "row_key": f"row-{row_index}",
                "comparison_pass": step_index == len(tolerance_specs) - 1,
                "state_relative_differences": {
                    field: state_error for field in FINAL_FIELDS
                },
                "classification_normalized_absolute_differences": {
                    field: classification_error
                    for field in CLASSIFICATION_METRICS
                },
                "flags_pass": True,
                "classification_metric_availability_match": True,
                "chain_rule_pass": True,
                "finite_difference_residual_pass": True,
                "max_chain_rule_residual_absolute_difference": 1.0e-10,
                "max_finite_difference_residual_absolute_difference": 1.0e-6,
            })

    summary = summarize_solver_tolerance_convergence(
        comparisons, expected_rows=2
    )
    assert summary["pass"]
    assert summary["final_refinement_passing_comparisons"] == 2
    assert summary["monotonic_state_error_envelope"]
    assert summary["monotonic_classification_error_envelope"]

    unavailable_metric = deepcopy(comparisons)
    for row in unavailable_metric:
        row["classification_normalized_absolute_differences"][
            "quadratic_virial_final"
        ] = None
    unavailable_summary = summarize_solver_tolerance_convergence(
        unavailable_metric, expected_rows=2
    )
    assert unavailable_summary["pass"]
    assert "quadratic_virial_final" in (
        unavailable_summary["consistently_unavailable_classification_fields"]
    )

    incomplete_state = deepcopy(comparisons)
    first_spec = tolerance_specs[0]
    first_row = next(
        row for row in incomplete_state
        if row["candidate_spec"] == first_spec
    )
    first_row["state_relative_differences"]["psi"] = None
    assert not summarize_solver_tolerance_convergence(
        incomplete_state, expected_rows=2
    )["pass"]

    nonmonotonic = deepcopy(comparisons)
    last_spec = tolerance_specs[-1]
    last_row = next(
        row for row in nonmonotonic
        if row["candidate_spec"] == last_spec
    )
    last_row["state_relative_differences"]["psi_dot"] = 2.0e-3
    assert not summarize_solver_tolerance_convergence(
        nonmonotonic, expected_rows=2
    )["pass"]

    final_pair_failure = deepcopy(comparisons)
    final_row = next(
        row for row in final_pair_failure
        if row["candidate_spec"] == last_spec
    )
    final_row["comparison_pass"] = False
    assert not summarize_solver_tolerance_convergence(
        final_pair_failure, expected_rows=2
    )["pass"]


def test_pr2_full_scan_opt_in_runs_paired_full_grid_convergence_job():
    from pathlib import Path

    workflow = Path(".github/workflows/ptum-scientific-tests.yml").read_text(
        encoding="utf-8"
    )
    push_branches = workflow.split("  push:", 1)[1].split(
        "  pull_request:", 1
    )[0]
    assert "ptum/scientific-consistency-fixes-2026-11-13" in push_branches
    assert "contains(github.event.head_commit.message, '[FULL-SCAN]')" in workflow
    assert "ptum_full_grid_convergence_study.py" in workflow

    for job_name in ("full-waterfall-scan:", "scan-convergence:",
                     "scan-full-grid-convergence:"):
        job = workflow.split(f"  {job_name}", 1)[1]
        if job_name != "scan-full-grid-convergence:":
            job = job.split(f"  {('scan-convergence:' if job_name == 'full-waterfall-scan:' else 'scan-full-grid-convergence:')}", 1)[0]
        else:
            job = job.split("  latex-build:", 1)[0]
        assert "github.event_name == 'workflow_dispatch'" in job
        assert "github.event_name == 'push'" in job
        assert "github.event.head_commit.message" in job

    assert "ptum-full-grid-convergence-study" in workflow


def test_action_derived_sector_currents_match_variations_and_cancel():
    from ptum_sector_currents import action_derived_sector_currents

    Phi, psi = 0.73, -0.41
    chi, Phi_res = 0.62, -0.88
    alpha, m_psi, E_th = 1.3, 2.2, 4.7
    g_psiH, g_DM, Lambda, O_SM = 0.37, 0.21, 3.4, -0.29
    grad_phi = np.array([0.2, -0.1, 0.07, 0.3])
    grad_psi = np.array([-0.11, 0.09, 0.04, -0.2])
    grad_phi_res = np.array([0.08, 0.12, -0.17, 0.03])
    higgs_real = np.array([0.4, -0.2, 0.6, 0.3])
    higgs_covariant_grad = np.array(
        [
            [0.03, -0.02, 0.04, 0.01],
            [0.05, 0.01, -0.03, 0.02],
            [-0.04, 0.06, 0.02, -0.01],
            [0.02, -0.03, 0.05, 0.07],
        ]
    )
    grad_higgs_norm = np.sum(
        higgs_real[:, None] * higgs_covariant_grad, axis=0
    )

    currents = action_derived_sector_currents(
        Phi=Phi,
        psi=psi,
        grad_Phi=grad_phi,
        grad_psi=grad_psi,
        grad_HdaggerH=grad_higgs_norm,
        chi=chi,
        Phi_res=Phi_res,
        grad_Phi_res=grad_phi_res,
        O_SM=O_SM,
        alpha=alpha,
        m_psi=m_psi,
        E_th=E_th,
        g_psiH=g_psiH,
        g_DM=g_DM,
        Lambda=Lambda,
    )

    eps = 1.0e-6
    coeff = alpha * m_psi**2 / E_th**2
    U_phi_psi = lambda value: 0.5 * coeff * value**2 * psi**2
    dU_dPhi_fd = (
        U_phi_psi(Phi + eps) - U_phi_psi(Phi - eps)
    ) / (2.0 * eps)
    np.testing.assert_allclose(
        currents["Phi"], dU_dPhi_fd * grad_phi, rtol=2.0e-9, atol=1.0e-13
    )

    def U_psi_H(h):
        return 0.5 * g_psiH * psi**2 * (0.5 * np.dot(h, h))

    q_higgs_fd = np.empty(4)
    for nu in range(4):
        plus = higgs_real + eps * higgs_covariant_grad[:, nu]
        minus = higgs_real - eps * higgs_covariant_grad[:, nu]
        q_higgs_fd[nu] = (U_psi_H(plus) - U_psi_H(minus)) / (2.0 * eps)
    q_yukawa = (O_SM / Lambda) * grad_psi
    np.testing.assert_allclose(
        currents["SM"] + q_yukawa,
        q_higgs_fd,
        rtol=2.0e-9,
        atol=1.0e-13,
    )

    U_chi_res = lambda value: g_DM * chi**2 * value**2
    dU_dPhi_res_fd = (
        U_chi_res(Phi_res + eps) - U_chi_res(Phi_res - eps)
    ) / (2.0 * eps)
    np.testing.assert_allclose(
        currents["DE"],
        dU_dPhi_res_fd * grad_phi_res,
        rtol=2.0e-9,
        atol=1.0e-13,
    )

    q_phi = dU_dPhi_fd * grad_phi
    q_higgs = q_higgs_fd
    q_yukawa_fd = (O_SM / Lambda) * grad_psi
    np.testing.assert_allclose(
        currents["psi"],
        -q_phi - q_higgs + q_yukawa_fd,
        rtol=2.0e-9,
        atol=1.0e-13,
    )
    np.testing.assert_allclose(
        sum(currents.values()),
        np.zeros(4),
        rtol=0.0,
        atol=2.0e-15,
    )


def test_action_derived_homogeneous_current_matches_minus_plus_metric_sign():
    from ptum_sector_currents import action_derived_sector_currents

    params = PTUMParameters()
    Phi = 0.9 * params.Phi_c
    psi = 0.2 * params.psi_0
    Phi_dot = -1.0e20
    currents = action_derived_sector_currents(
        Phi=Phi,
        psi=psi,
        grad_Phi=np.array([-Phi_dot, 0.0, 0.0, 0.0]),
        grad_psi=np.zeros(4),
        grad_HdaggerH=np.zeros(4),
        chi=0.0,
        Phi_res=0.0,
        grad_Phi_res=np.zeros(4),
        O_SM=0.0,
        alpha=params.alpha,
        m_psi=params.m_psi,
        E_th=params.E_th,
        g_psiH=0.0,
        g_DM=0.0,
        Lambda=1.0,
    )
    q_psi_code, _ = waterfall_transfer_rate(
        Phi=Phi, psi=psi, Phi_dot=Phi_dot, params=params
    )
    assert currents["psi"][0] == pytest.approx(q_psi_code, rel=2.0e-15)
    assert currents["psi"][0] < 0.0
    np.testing.assert_allclose(
        sum(currents.values()), np.zeros(4), rtol=0.0, atol=0.0
    )


def test_action_derived_sector_currents_reject_malformed_gradients_and_scales():
    from ptum_sector_currents import action_derived_sector_currents

    arguments = dict(
        Phi=1.0,
        psi=0.2,
        grad_Phi=np.zeros(4),
        grad_psi=np.zeros(4),
        grad_HdaggerH=np.zeros(4),
        chi=0.3,
        Phi_res=0.4,
        grad_Phi_res=np.zeros(4),
        O_SM=0.1,
        alpha=1.0,
        m_psi=2.0,
        E_th=3.0,
        g_psiH=0.1,
        g_DM=0.2,
        Lambda=4.0,
    )
    with pytest.raises(ValueError, match="contravariant four-vector"):
        action_derived_sector_currents(**{**arguments, "grad_Phi": np.zeros(3)})
    with pytest.raises(ValueError, match="strictly positive"):
        action_derived_sector_currents(**{**arguments, "Lambda": 0.0})


def test_dirac_and_real_scalar_reheating_examples_are_explicitly_toy_models():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    normalized = " ".join(source.split())
    assert r"\mathcal{L}_{Y}^{\rm toy}=-y_\psi\psi\bar f f" in normalized
    assert "generic vector-like Dirac toy" in normalized
    assert "not the gauge-invariant electroweak operator" in normalized
    assert r"\psi\mathcal O_{\rm SM}/\Lambda" in normalized
    assert r"\bar Q_L C_d H d_R" in normalized
    assert r"\bar Q_L C_u\widetilde H u_R" in normalized
    assert r"\bar L_L C_e H e_R" in normalized
    assert r"U_{\rm toy}=\tfrac12g_{\rm toy}\psi^2\varphi_{\rm toy}^2" in normalized
    assert "not identified with the Standard Model Higgs doublet" in normalized
    assert r"\eqref{eq:sm_hilbert_tensor}" in normalized
    assert "do not replace the still-missing explicit SM action" not in normalized

def test_periodic_lattice_operators_satisfy_discrete_integration_by_parts():
    from ptum_lattice_waterfall import periodic_laplacian_and_gradient_energy

    rng = np.random.default_rng(20261119)
    field = rng.normal(size=(8, 8, 8))
    laplacian, gradient_norm_squared = periodic_laplacian_and_gradient_energy(
        field, dx=0.37
    )
    np.testing.assert_allclose(
        np.mean(field * laplacian),
        -np.mean(gradient_norm_squared),
        rtol=2.0e-14,
        atol=2.0e-14,
    )


def test_lattice_homogeneous_limit_matches_existing_two_field_ode():
    from ptum_lattice_waterfall import run_lattice_waterfall

    params = PTUMParameters(V0=1.0e56)
    mu = params.mu
    psi0 = params.psi_0
    phi = 0.99 * params.Phi_c
    phi_dot = -0.005 * mu * params.Phi_c
    psi = 0.03 * psi0
    psi_dot = 0.001 * mu * psi0
    tau = np.linspace(0.0, 0.03, 31)

    lattice = run_lattice_waterfall(
        params,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        psi_initial=np.full((4, 4, 4), psi),
        psi_dot_initial=np.full((4, 4, 4), psi_dot),
        box_size_over_mu=4.0,
        tau_span=(float(tau[0]), float(tau[-1])),
        n_output_points=len(tau),
        rtol=1.0e-10,
        atol=1.0e-12,
    )
    ode = run_simulation(
        params,
        InitialConditions(
            Phi=phi,
            Phi_dot=phi_dot,
            psi=psi,
            psi_dot=psi_dot,
        ),
        (float(tau[0] / mu), float(tau[-1] / mu)),
        t_eval=tau / mu,
        rtol=1.0e-10,
        atol=1.0e-12,
        max_rhs_evaluations=None,
    )

    assert ode["success"]
    np.testing.assert_allclose(lattice["Phi"], ode["Phi"], rtol=5.0e-8)
    np.testing.assert_allclose(lattice["Phi_dot"], ode["Phi_dot"], rtol=5.0e-8)
    np.testing.assert_allclose(
        lattice["psi"][:, 0, 0, 0], ode["psi"], rtol=5.0e-8
    )
    np.testing.assert_allclose(
        lattice["psi_dot"][:, 0, 0, 0], ode["psi_dot"], rtol=5.0e-8
    )
    np.testing.assert_allclose(lattice["H"], ode["H"], rtol=5.0e-8)
    assert np.allclose(lattice["wall_area_density_over_mu"], 0.0)
    assert lattice["max_abs_rhs_energy_balance_residual_relative"] < 1.0e-12


def test_inhomogeneous_lattice_reports_classical_backreaction_and_wall_geometry():
    from ptum_lattice_waterfall import run_lattice_waterfall

    params = PTUMParameters(V0=1.0e56)
    n = 8
    coordinate = np.arange(n, dtype=float)
    profile = np.cos(2.0 * np.pi * coordinate / n + 0.23)
    psi_initial = (
        0.03 * params.psi_0
        * profile[:, None, None]
        * np.ones((1, n, n))
    )
    result = run_lattice_waterfall(
        params,
        Phi_initial=0.99 * params.Phi_c,
        Phi_dot_initial=-0.005 * params.mu * params.Phi_c,
        psi_initial=psi_initial,
        psi_dot_initial=np.zeros_like(psi_initial),
        box_size_over_mu=8.0,
        tau_span=(0.0, 0.02),
        n_output_points=21,
        rtol=1.0e-9,
        atol=1.0e-11,
    )

    assert result["success"]
    assert result["backreaction_included"]
    assert result["nonlinear_mode_coupling_included"]
    assert result["classical_rescattering_included"]
    assert not result["quantum_vacuum_seeded"]
    assert not result["vacuum_renormalized"]
    assert not result["continuum_limit_demonstrated"]
    assert result["initial_seed_interpretation"] == "caller_supplied_classical_field"
    assert np.all(np.isfinite(result["rho_total"]))
    assert np.all(np.isfinite(result["psi_gradient_energy_density"]))
    assert np.max(result["psi_gradient_energy_density"]) > 0.0
    assert np.max(result["psi_variance"]) > 0.0
    assert np.max(result["wall_area_density_over_mu"]) > 0.0
    assert np.all(np.diff(result["scale_factor"]) > 0.0)
    assert np.all(np.isfinite(result["continuity_residual_relative"]))
    assert result["max_abs_rhs_energy_balance_residual_relative"] < 1.0e-12

def test_lattice_wall_area_counts_zero_crossings_once_with_periodic_boundaries():
    from ptum_lattice_waterfall import _wall_area_density_over_mu

    profile = np.array([-1.0, 0.0, 1.0, 1.0])
    field = np.broadcast_to(profile[:, None, None], (4, 4, 4)).copy()
    # Two planar sign changes per periodic length L=4*dx.
    assert _wall_area_density_over_mu(field, dx=1.0, scale_factor=1.0) == pytest.approx(0.5)

def test_manuscript_distinguishes_classical_lattice_prototype_from_quantum_waterfall():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    required = (
        r"\texttt{ptum\_lattice\_waterfall.py}",
        r"\label{eq:ptum_lattice_psi}",
        r"\label{eq:ptum_lattice_phi}",
        r"\label{eq:ptum_lattice_friedmann}",
        r"\label{eq:ptum_lattice_pressure}",
        r"\partial_\Phi m_{\rm eff}^2",
        "caller-supplied classical initial fields",
        "bare first-order adiabatic-WKB Gaussian samples",
        "symmetrized free-mode two-point covariance",
        "zero-point energy is retained",
        "not a renormalized quantum-seeded waterfall",
        "No vacuum subtraction, counterterms, or continuum renormalization are applied",
        "not a quantum renormalized lattice simulation of the full four-field system",
        "internal identity of the implemented discrete equations",
        "the authors' original lattice/perturbation implementation is not public",
    )
    for phrase in required:
        assert phrase in source
    assert "does not expose an individually reviewable PTUM lattice solver" not in source
    assert "lattice code not yet public" not in source



def test_adiabatic_vacuum_sampler_is_reproducible_and_uses_lattice_dispersion():
    from ptum_lattice_waterfall import sample_adiabatic_vacuum_initial_conditions

    params = PTUMParameters(V0=1.0e56)
    n = 4
    box = 8.0
    phi = 1.2 * params.Phi_c
    phi_dot = -1.0e-4 * params.mu * params.Phi_c
    first = sample_adiabatic_vacuum_initial_conditions(
        params,
        grid_size=n,
        box_size_over_mu=box,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        seed=20261120,
    )
    repeated = sample_adiabatic_vacuum_initial_conditions(
        params,
        grid_size=n,
        box_size_over_mu=box,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        seed=20261120,
    )

    np.testing.assert_array_equal(first["psi_initial"], repeated["psi_initial"])
    np.testing.assert_array_equal(first["psi_dot_initial"], repeated["psi_dot_initial"])
    assert first["metadata"]["all_modes_stable"]
    assert first["metadata"]["all_modes_adiabatic"]
    assert first["metadata"]["maximum_adiabaticity_parameter"] <= 0.1
    assert first["metadata"]["vacuum_renormalized"] is False
    assert first["metadata"]["zero_point_energy_retained"] is True
    assert first["metadata"]["full_quantum_evolution"] is False

    dx = box / n
    expected_k2 = 4.0 * np.sin(np.pi / n) ** 2 / dx**2
    assert first["diagnostics"]["lattice_k_squared_over_mu2"][1, 0, 0] == pytest.approx(
        expected_k2, rel=1.0e-14
    )
    eta = first["metadata"]["m_eff_squared_over_mu2"]
    h = first["metadata"]["H_background_over_mu"]
    h_prime = first["metadata"]["H_prime_over_mu2"]
    expected_omega_squared = expected_k2 + eta - 1.5 * h_prime - 2.25 * h**2
    omega = first["diagnostics"]["mode_frequency_over_mu"][1, 0, 0]
    assert omega**2 == pytest.approx(expected_omega_squared, rel=1.0e-13)


def test_adiabatic_vacuum_sampler_rejects_tachyonic_and_nonadiabatic_states():
    from ptum_lattice_waterfall import sample_adiabatic_vacuum_initial_conditions

    params = PTUMParameters(V0=1.0e56)
    common = {
        "grid_size": 4,
        "box_size_over_mu": 8.0,
        "Phi_dot_initial": -1.0e-4 * params.mu * params.Phi_c,
        "seed": 7,
    }
    with pytest.raises(ValueError, match="tachyonic threshold"):
        sample_adiabatic_vacuum_initial_conditions(
            params, Phi_initial=0.99 * params.Phi_c, **common
        )
    with pytest.raises(ValueError, match="not adiabatic"):
        sample_adiabatic_vacuum_initial_conditions(
            params,
            Phi_initial=1.2 * params.Phi_c,
            adiabaticity_tolerance=1.0e-12,
            **common,
        )


def test_adiabatic_vacuum_sampler_reproduces_symmetrized_free_mode_covariance():
    from ptum_lattice_waterfall import sample_adiabatic_vacuum_initial_conditions

    params = PTUMParameters(V0=1.0e56)
    n = 4
    box = 8.0
    volume = box**3
    mode = (1, 0, 0)
    phi = 1.2 * params.Phi_c
    phi_dot = -1.0e-4 * params.mu * params.Phi_c
    reference = sample_adiabatic_vacuum_initial_conditions(
        params,
        grid_size=n,
        box_size_over_mu=box,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        seed=0,
    )
    omega = reference["diagnostics"]["mode_frequency_over_mu"][mode]
    omega_prime = reference["diagnostics"]["mode_frequency_derivative"][mode]
    velocity_shift = reference["diagnostics"]["velocity_shift"]
    expected_field_power = params.lambda_psi / (2.0 * omega)
    expected_residual_velocity_power = params.lambda_psi * omega / 2.0

    field_powers = []
    residual_velocity_powers = []
    cross_powers = []
    for realization in range(256):
        sample = sample_adiabatic_vacuum_initial_conditions(
            params,
            grid_size=n,
            box_size_over_mu=box,
            Phi_initial=phi,
            Phi_dot_initial=phi_dot,
            seed=realization,
        )
        dimensionless_field = sample["psi_initial"] / params.psi_0
        dimensionless_velocity = sample["psi_dot_initial"] / (
            params.mu * params.psi_0
        )
        field_fourier = np.fft.fftn(dimensionless_field) * np.sqrt(volume) / n**3
        residual_fourier = (
            np.fft.fftn(dimensionless_velocity - velocity_shift * dimensionless_field)
            * np.sqrt(volume) / n**3
        )
        q_mode = field_fourier[mode]
        r_mode = residual_fourier[mode]
        field_powers.append(abs(q_mode) ** 2)
        residual_velocity_powers.append(abs(r_mode) ** 2)
        cross_powers.append((q_mode * np.conjugate(r_mode)).real)

    assert np.mean(field_powers) == pytest.approx(expected_field_power, rel=0.2)
    assert np.mean(residual_velocity_powers) == pytest.approx(
        expected_residual_velocity_power, rel=0.2
    )
    assert abs(np.mean(cross_powers)) < (
        0.15 * np.sqrt(expected_field_power * expected_residual_velocity_power)
    )
    assert np.isfinite(omega_prime)


def test_lattice_tracks_bare_adiabatic_sample_without_claiming_quantum_evolution():
    from ptum_lattice_waterfall import (
        run_lattice_waterfall,
        sample_adiabatic_vacuum_initial_conditions,
    )

    params = PTUMParameters(V0=1.0e56)
    sample = sample_adiabatic_vacuum_initial_conditions(
        params,
        grid_size=4,
        box_size_over_mu=4.0,
        Phi_initial=1.2 * params.Phi_c,
        Phi_dot_initial=-1.0e-4 * params.mu * params.Phi_c,
        seed=41,
    )
    result = run_lattice_waterfall(
        params,
        Phi_initial=1.2 * params.Phi_c,
        Phi_dot_initial=-1.0e-4 * params.mu * params.Phi_c,
        psi_initial=sample["psi_initial"],
        psi_dot_initial=sample["psi_dot_initial"],
        box_size_over_mu=4.0,
        tau_span=(0.0, 1.0e-3),
        n_output_points=3,
        rtol=1.0e-8,
        atol=1.0e-10,
        initial_state_metadata=sample["metadata"],
    )
    assert result["bare_adiabatic_vacuum_sampled"]
    assert result["bare_zero_point_energy_present"]
    assert result["initial_seed_interpretation"] == (
        "bare_first_order_adiabatic_wkb_gaussian_classical_statistical_sample"
    )
    assert result["quantum_vacuum_seeded"] is False
    assert result["vacuum_renormalized"] is False
    assert result["initial_state_metadata"]["seed"] == 41
    assert result["initial_hubble_self_consistent_with_lattice"] is False
    assert result["subsequent_lattice_includes_bare_psi_energy"] is True
    assert result["initial_lattice_H_over_mu"] > result["initial_sampler_H_over_mu"]
    assert result["initial_H_relative_mismatch_vs_sampler_background"] > 0.0

    altered_field = sample["psi_initial"].copy()
    altered_field[0, 0, 0] += 1.0
    with pytest.raises(ValueError, match="field hash does not match"):
        run_lattice_waterfall(
            params,
            Phi_initial=1.2 * params.Phi_c,
            Phi_dot_initial=-1.0e-4 * params.mu * params.Phi_c,
            psi_initial=altered_field,
            psi_dot_initial=sample["psi_dot_initial"],
            box_size_over_mu=4.0,
            tau_span=(0.0, 1.0e-3),
            n_output_points=3,
            initial_state_metadata=sample["metadata"],
        )


def test_lattice_friedmann_and_pressure_equations_are_line_broken():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert source.count(r"\begin{aligned}") >= 3
    assert r"\label{eq:ptum_lattice_friedmann}" in source
    assert r"\label{eq:ptum_lattice_pressure}" in source


def test_bare_wkb_stress_expectation_matches_gaussian_lattice_mode_sum():
    from ptum_lattice_uv_audit import compute_bare_wkb_stress_expectation
    from ptum_lattice_waterfall import sample_adiabatic_vacuum_initial_conditions

    params = PTUMParameters(V0=1.0e56)
    sample = sample_adiabatic_vacuum_initial_conditions(
        params,
        grid_size=4,
        box_size_over_mu=8.0,
        Phi_initial=1.2 * params.Phi_c,
        Phi_dot_initial=-1.0e-4 * params.mu * params.Phi_c,
        seed=20261121,
    )
    diagnostics = sample["diagnostics"]
    omega = diagnostics["mode_frequency_over_mu"]
    k_squared = diagnostics["lattice_k_squared_over_mu2"]
    shift = diagnostics["velocity_shift"]
    volume = 8.0**3
    field_power = params.lambda_psi / (2.0 * omega)
    residual_power = params.lambda_psi * omega / 2.0
    field_variance = np.sum(field_power) / volume
    velocity_variance = np.sum(residual_power + shift**2 * field_power) / volume
    gradient_variance = np.sum(k_squared * field_power) / volume

    result = compute_bare_wkb_stress_expectation(params, sample)
    assert result["mean_s_squared"] == pytest.approx(field_variance, rel=1e-14)
    assert result["mean_s_prime_squared"] == pytest.approx(velocity_variance, rel=1e-14)
    assert result["mean_lattice_gradient_squared"] == pytest.approx(
        gradient_variance, rel=1e-14
    )
    assert result["rho_psi_quartic_wick_over_rho_scale"] == pytest.approx(
        0.75 * field_variance**2, rel=1e-14
    )
    assert result["vacuum_subtraction_applied"] is False
    assert result["counterterms_applied"] is False
    assert result["vacuum_renormalized"] is False
    assert result["H_bare_total_over_mu"] > result["H_background_over_mu"]


def test_bare_wkb_fixed_box_cutoff_audit_exposes_uv_growth():
    import json
    from ptum_lattice_uv_audit import build_bare_wkb_cutoff_audit

    params = PTUMParameters(V0=1.0e56)
    report = build_bare_wkb_cutoff_audit(
        params,
        grid_sizes=(4, 6, 8),
        box_size_over_mu=8.0,
        seed=20261121,
    )
    assert report["schema"] == "ptum.bare_wkb_lattice_cutoff_audit"
    assert report["schema_version"] == 2
    assert report["cutoff_increases_monotonically"] is True
    assert report["bare_psi_energy_increases_monotonically"] is True
    assert report["successive_log_slopes_rho_vs_lattice_cutoff"]
    assert report["high_cutoff_log_slope_rho_vs_lattice_cutoff"] > 0.0
    assert [row["grid_size"] for row in report["rows"]] == [4, 6, 8]
    assert all(row["H_relative_mismatch"] > 0.0 for row in report["rows"])
    assert all(row["vacuum_subtraction_applied"] is False for row in report["rows"])
    volume = report["fixed_spacing_volume_audit"]
    assert volume["density_stable_at_fixed_spacing"] is True
    assert volume["relative_density_spread"] < volume["relative_density_spread_tolerance"]
    assert [row["grid_size"] for row in volume["rows"]] == [8, 12, 16, 24]
    assert report["renormalization"]["physical_quantum_prediction"] is False
    json.dumps(report, allow_nan=False)


def test_manuscript_documents_bare_wkb_mode_sum_and_cutoff_dependence():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    required = (
        r"\label{eq:ptum_wkb_bare_variances}",
        r"\label{eq:ptum_wkb_bare_stress}",
        r"\label{eq:ptum_wkb_bare_friedmann}",
        "Gaussian quartic term is an ensemble Wick expectation",
        "fixed-box sequence therefore isolates UV-cutoff dependence",
        r"factor $1.66642\times10^4$",
        r"the $N=32\to64$ log slope is $3.88227$",
        r"relative spread of the equal-time bare energy density is $2.38\times10^{-13}$",
        "Neither sequence subtracts the vacuum energy",
        "or defines a physical continuum limit",
    )
    for phrase in required:
        assert phrase in source


def test_bare_wkb_uv_slope_approaches_three_dimensional_quartic_divergence():
    from ptum_lattice_uv_audit import build_bare_wkb_cutoff_audit

    report = build_bare_wkb_cutoff_audit(
        PTUMParameters(V0=1.0e56),
        grid_sizes=(16, 24, 32, 48, 64),
        box_size_over_mu=8.0,
        volume_grid_sizes=(8, 12, 16, 24),
        fixed_dx_over_mu_inverse=1.0,
        seed=20261121,
    )
    slopes = report["successive_log_slopes_rho_vs_lattice_cutoff"]
    assert len(slopes) == 4
    assert all(right > left for left, right in zip(slopes, slopes[1:]))
    # In three spatial dimensions the leading bare zero-point stress scales as Lambda^4.
    assert 3.5 < report["high_cutoff_log_slope_rho_vs_lattice_cutoff"] < 4.5
    assert report["renormalization"]["vacuum_subtraction_applied"] is False
    assert report["renormalization"]["continuum_limit_claimed"] is False


def test_bare_wkb_fixed_spacing_volume_sequence_stabilizes_mode_sum_density():
    from ptum_lattice_uv_audit import build_bare_wkb_cutoff_audit

    report = build_bare_wkb_cutoff_audit(
        PTUMParameters(V0=1.0e56),
        grid_sizes=(4, 6, 8),
        box_size_over_mu=8.0,
        volume_grid_sizes=(8, 12, 16, 24, 32),
        fixed_dx_over_mu_inverse=1.0,
        seed=20261121,
    )
    volume = report["fixed_spacing_volume_audit"]
    assert volume["box_sizes_over_mu"] == [8.0, 12.0, 16.0, 24.0, 32.0]
    assert all(row["dx_over_mu_inverse"] == pytest.approx(1.0) for row in volume["rows"])
    assert volume["density_stable_at_fixed_spacing"] is True
    assert volume["relative_density_spread"] < 1.0e-8
    assert all(row["rho_relative_difference_from_largest_box"] >= 0.0 for row in volume["rows"])



def test_unbroken_dimension_five_chiral_three_body_width_matches_phase_space_integral():
    from math import pi
    from scipy.integrate import quad
    from ptum_reheating import chiral_dimension_five_three_body_width

    mass = 4.0e5
    cutoff = 1.0e8
    coefficient = 0.6 + 0.8j
    multiplicity = 12
    observed = chiral_dimension_five_three_body_width(
        mass, coefficient, cutoff, channel_multiplicity=multiplicity
    )
    phase_space_integral, _ = quad(
        lambda invariant: invariant * (mass**2 - invariant),
        0.0, mass**2, epsabs=0.0, epsrel=1.0e-12,
    )
    expected = (
        multiplicity * abs(coefficient)**2
        * phase_space_integral
        / (256.0 * pi**3 * mass**3 * cutoff**2)
    )
    assert observed == pytest.approx(expected, rel=2.0e-14)
    assert observed > 0.0


def test_unbroken_dimension_five_width_has_correct_mass_cutoff_and_wilson_scaling():
    from ptum_reheating import chiral_dimension_five_three_body_width

    base = chiral_dimension_five_three_body_width(
        2.0e5, 0.5 + 0.25j, 1.0e8, channel_multiplicity=3
    )
    doubled_mass = chiral_dimension_five_three_body_width(
        4.0e5, 0.5 + 0.25j, 1.0e8, channel_multiplicity=3
    )
    doubled_cutoff = chiral_dimension_five_three_body_width(
        2.0e5, 0.5 + 0.25j, 2.0e8, channel_multiplicity=3
    )
    doubled_coefficient = chiral_dimension_five_three_body_width(
        2.0e5, 1.0 + 0.5j, 1.0e8, channel_multiplicity=3
    )
    doubled_channels = chiral_dimension_five_three_body_width(
        2.0e5, 0.5 + 0.25j, 1.0e8, channel_multiplicity=6
    )
    assert doubled_mass == pytest.approx(8.0 * base, rel=2.0e-14)
    assert doubled_cutoff == pytest.approx(0.25 * base, rel=2.0e-14)
    assert doubled_coefficient == pytest.approx(4.0 * base, rel=2.0e-14)
    assert doubled_channels == pytest.approx(2.0 * base, rel=2.0e-14)
    with pytest.raises(ValueError):
        chiral_dimension_five_three_body_width(
            1.0e8, 1.0, 1.0e8, channel_multiplicity=1
        )
    with pytest.raises(ValueError):
        chiral_dimension_five_three_body_width(
            1.0e5, 1.0, 1.0e8, channel_multiplicity=0
        )


def test_broken_phase_dirac_width_separates_scalar_and_pseudoscalar_thresholds():
    from math import pi, sqrt
    from ptum_reheating import broken_phase_dirac_pair_width

    mass = 10.0
    fermion_mass = 4.0
    colors = 3
    beta = sqrt(1.0 - 4.0 * fermion_mass**2 / mass**2)
    scalar = broken_phase_dirac_pair_width(
        mass, fermion_mass, 0.2, 0.0, color_multiplicity=colors
    )
    pseudoscalar = broken_phase_dirac_pair_width(
        mass, fermion_mass, 0.0, 0.3, color_multiplicity=colors
    )
    combined = broken_phase_dirac_pair_width(
        mass, fermion_mass, 0.2, 0.3, color_multiplicity=colors
    )
    expected_scalar = colors * mass * 0.2**2 * beta**3 / (8.0 * pi)
    expected_pseudoscalar = colors * mass * 0.3**2 * beta / (8.0 * pi)
    assert scalar == pytest.approx(expected_scalar, rel=2.0e-14)
    assert pseudoscalar == pytest.approx(expected_pseudoscalar, rel=2.0e-14)
    assert combined == pytest.approx(scalar + pseudoscalar, rel=2.0e-14)
    assert pseudoscalar > scalar
    assert broken_phase_dirac_pair_width(
        8.0, 4.0, 1.0, 1.0
    ) == 0.0
    assert broken_phase_dirac_pair_width(
        7.0, 4.0, 1.0, 1.0
    ) == 0.0
    massless = broken_phase_dirac_pair_width(
        10.0, 0.0, 0.2, 0.3, color_multiplicity=colors
    )
    assert massless == pytest.approx(
        colors * mass * (0.2**2 + 0.3**2) / (8.0 * pi),
        rel=2.0e-14,
    )


def test_unbroken_phase_reheating_report_tracks_branching_bbn_and_phase_validity():
    from math import pi, sqrt
    from ptum_reheating import (
        build_unbroken_phase_reheating_report,
        reheating_temperature_from_width,
    )

    channels = [
        {
            "name": "up-type example",
            "wilson_coefficient": 1.0e-5 + 2.0e-5j,
            "cutoff": 1.0e8,
            "channel_multiplicity": 6,
        },
        {
            "name": "charged-lepton example",
            "wilson_coefficient": 2.0e-5,
            "cutoff": 2.0e8,
            "channel_multiplicity": 2,
        },
    ]
    report = build_unbroken_phase_reheating_report(
        1.0e5, channels, g_star=100.0
    )
    widths = [row["partial_width_GeV"] for row in report["channels"]]
    assert report["total_width_GeV"] == pytest.approx(sum(widths), rel=2.0e-14)
    assert sum(row["branching_fraction"] for row in report["channels"]) == pytest.approx(
        1.0, rel=2.0e-14
    )
    assert report["sudden_decay_reheating_temperature_GeV"] == pytest.approx(
        reheating_temperature_from_width(report["total_width_GeV"], 100.0),
        rel=2.0e-14,
    )
    assert report["electroweak_symmetric_approximation_consistent_with_T_RH"] is False
    assert report["reheating_temperature_below_all_channel_cutoffs"] is True
    assert report["assumptions"]["thermal_blocking_and_enhancement"] is False

    zero = build_unbroken_phase_reheating_report(
        1.0e5,
        [{
            "name": "zero-coupling limit",
            "wilson_coefficient": 0.0,
            "cutoff": 1.0e8,
            "channel_multiplicity": 1,
        }],
        g_star=100.0,
    )
    assert zero["total_width_GeV"] == 0.0
    assert zero["sudden_decay_reheating_temperature_GeV"] is None
    assert zero["bbn_temperature_test_passes_under_sudden_decay_assumption"] is None
    with pytest.raises(ValueError):
        build_unbroken_phase_reheating_report(
            1.0e5, [], g_star=100.0
        )
    with pytest.raises(ValueError):
        reheating_temperature_from_width(0.0, 100.0)



def test_reheating_width_derivations_and_phase_boundaries_are_in_manuscript():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    normalized = " ".join(source.split())
    assert "eq:ptum_broken_phase_decay_width" in normalized
    assert "eq:ptum_unbroken_phase_three_body_width" in normalized
    assert "(y^S_{\\psi f})^2\\beta_f^3" in normalized
    assert "(y^P_{\\psi f})^2\\beta_f" in normalized
    assert "|C_f|^2m_{\\rm osc}^3}" in normalized
    assert "{1536\\pi^3\\Lambda^2}" in normalized
    assert "N_{\\rm ch}" in normalized
    assert "Coherent amplitudes to the same final state must be summed before squaring" in normalized
    assert "not a condensate-depletion rate" in normalized
    assert "ptum\\_reheating.py" in normalized


def test_continuous_reheating_zero_width_preserves_fluid_redshifting_and_comoving_entropy():
    from ptum_reheating_history import integrate_perturbative_reheating_history

    result = integrate_perturbative_reheating_history(
        1.0e40,
        0.0,
        initial_radiation_density=2.0e39,
        condensate_equation_of_state=1.0 / 3.0,
        max_efolds=2.0,
        n_output_points=301,
        rtol=1.0e-10,
        atol=1.0e-13,
    )
    history = result["history"]
    efolds = np.asarray(history["N"])
    rho_c = np.asarray(history["rho_condensate_GeV4"])
    rho_r = np.asarray(history["rho_radiation_GeV4"])
    entropy = np.asarray(history["comoving_entropy_GeV3"])
    assert np.allclose(rho_c / rho_c[0], np.exp(-4.0 * efolds), rtol=2.0e-8, atol=1.0e-12)
    assert np.allclose(rho_r / rho_r[0], np.exp(-4.0 * efolds), rtol=2.0e-8, atol=1.0e-12)
    assert np.max(np.abs(entropy / entropy[0] - 1.0)) < 2.0e-8
    assert result["energy_budget"]["max_abs_residual_normalized_to_initial_total"] < 1.0e-9
    assert result["energy_budget"]["cumulative_condensate_to_radiation_transfer_fraction"] == 0.0
    assert result["reheating_diagnostics"]["sudden_decay_temperature_GeV"] is None
    assert result["events"]["H_equals_Gamma"] is None
    assert result["reheating_diagnostics"]["bbn_proxy_at_H_equals_Gamma_passes"] is None


def test_continuous_reheating_closes_energy_budget_and_matches_H_equals_Gamma_temperature_identity():
    import json
    from ptum_reheating_history import integrate_perturbative_reheating_history

    result = integrate_perturbative_reheating_history(
        1.0e40,
        5.0e-2,
        condensate_equation_of_state=0.0,
        max_efolds=20.0,
        n_output_points=1201,
        rtol=1.0e-10,
        atol=1.0e-13,
    )
    budget = result["energy_budget"]
    diagnostics = result["reheating_diagnostics"]
    events = result["events"]
    entropy = result["entropy"]
    assert budget["max_abs_residual_normalized_to_initial_total"] < 1.0e-8
    assert budget["cumulative_condensate_to_radiation_transfer_fraction"] > 0.0
    assert events["H_equals_Gamma"] is not None
    assert events["radiation_domination"] is not None
    assert result["integration"]["condensate_decay_completion_reached"] is True
    assert result["integration"]["solver"] == "BDF"
    omega_r = events["H_equals_Gamma"]["radiation_fraction"]
    observed_ratio = diagnostics["continuous_to_sudden_temperature_ratio_at_H_equals_Gamma"]
    assert 0.0 < omega_r < 1.0
    assert observed_ratio == pytest.approx(omega_r**0.25, rel=2.0e-10, abs=1.0e-12)
    assert observed_ratio < 1.0
    assert diagnostics["continuous_temperature_at_H_equals_Gamma_GeV"] < diagnostics["sudden_decay_temperature_GeV"]
    assert diagnostics["maximum_temperature_sampled_GeV"] >= diagnostics["continuous_temperature_at_H_equals_Gamma_GeV"]
    assert entropy["comoving_entropy_non_decreasing_within_tolerance"] is True
    assert entropy["final_comoving_entropy_GeV3"] > entropy["initial_comoving_entropy_GeV3"]
    assert result["assumptions"]["physical_PTUM_benchmark_prediction"] is False
    json.dumps(result, allow_nan=False)


def test_continuous_reheating_initial_radiation_domination_and_width_dominance_are_reported():
    from ptum_reheating_history import integrate_perturbative_reheating_history

    result = integrate_perturbative_reheating_history(
        1.0e30,
        1.0e3,
        initial_radiation_density=2.0e30,
        max_efolds=1.0,
        n_output_points=101,
    )
    assert result["events"]["radiation_domination"]["N"] == 0.0
    assert result["events"]["H_equals_Gamma"] is None
    assert result["events"]["initial_H_below_Gamma"] is True
    assert result["reheating_diagnostics"]["continuous_temperature_at_H_equals_Gamma_GeV"] is None


def test_continuous_reheating_rejects_unphysical_or_ambiguous_inputs():
    from ptum_reheating_history import integrate_perturbative_reheating_history

    with pytest.raises(ValueError, match="equation_of_state"):
        integrate_perturbative_reheating_history(1.0e40, 1.0, condensate_equation_of_state=-0.5)
    with pytest.raises(ValueError, match="finite real"):
        integrate_perturbative_reheating_history(1.0e40, True)
    with pytest.raises(ValueError, match="must not exceed 100"):
        integrate_perturbative_reheating_history(1.0e40, 1.0, max_efolds=101.0)
    with pytest.raises(ValueError, match="rtol must be"):
        integrate_perturbative_reheating_history(1.0e40, 1.0, rtol=1.0e-14)


def test_continuous_reheating_equations_and_entropy_definition_are_in_manuscript():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert r"\label{eq:ptum_continuous_reheating_boltzmann}" in source
    assert r"\label{eq:ptum_continuous_reheating_entropy}" in source
    assert r"\frac{d\rho_c}{dN}" in source
    assert r"\frac{d\rho_r}{dN}" in source
    assert r"\Omega_r^{1/4}" in source
    assert r"ptum\_reheating\_history.py" in source


# Scalar-sector one-loop UV coefficient regressions. These verify the
# local heat-kernel coefficient only; they do not assert renormalization.
def test_ptum_scalar_hessian_contains_the_full_two_field_mixing_matrix():
    from ptum_renormalization import ptum_scalar_hessian

    params = PTUMParameters()
    phi = 0.73 * params.Phi_c
    psi = 0.41 * params.psi_0
    x = params.lambda_phi * (phi / M_PL) ** 2
    c_psi = params.alpha * params.m_psi**2 / params.E_th**2
    expected_phi_phi = (
        2.0 * params.V0 * params.lambda_phi / M_PL**2
        * np.exp(-x) * (1.0 - 2.0 * x)
        + c_psi * psi**2
    )
    expected_mixed = 2.0 * c_psi * phi * psi
    expected_psi_psi = (
        meff_sq_psi(phi, params) + 3.0 * params.lambda_psi * psi**2
    )
    hessian = ptum_scalar_hessian(phi, psi, params)
    assert hessian.shape == (2, 2)
    assert hessian[0, 0] == pytest.approx(expected_phi_phi, rel=2.0e-14)
    assert hessian[0, 1] == pytest.approx(expected_mixed, rel=2.0e-14)
    assert hessian[1, 0] == pytest.approx(expected_mixed, rel=2.0e-14)
    assert hessian[1, 1] == pytest.approx(expected_psi_psi, rel=2.0e-14)


def test_scalar_heat_kernel_a2_flat_two_field_limit_includes_mixing():
    from ptum_renormalization import scalar_heat_kernel_a2

    hessian = np.array([[2.0, 3.0], [3.0, 5.0]])
    result = scalar_heat_kernel_a2(
        hessian, (0.0, 0.0),
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    # 1/2 tr(H^2) = 1/2 (2^2 + 5^2 + 2*3^2) = 23.5.
    assert result["a2_mass_curvature_GeV4"] == pytest.approx(23.5)
    assert result["a2_geometry_GeV4"] == 0.0
    assert result["a2_bulk_GeV4"] == pytest.approx(23.5)


def test_scalar_heat_kernel_a2_conformal_maximally_symmetric_limit():
    from ptum_renormalization import scalar_heat_kernel_a2

    result = scalar_heat_kernel_a2(
        np.zeros((2, 2)), (1.0 / 6.0, 1.0 / 6.0),
        ricci_scalar_gev2=12.0,
        riemann_squared_gev4=24.0,
        ricci_tensor_squared_gev4=36.0,
    )
    assert result["a2_mass_curvature_GeV4"] == 0.0
    assert result["a2_geometry_GeV4"] == pytest.approx(-2.0 / 15.0)
    assert result["a2_bulk_GeV4"] == pytest.approx(-2.0 / 15.0)


def test_ptum_scalar_heat_kernel_a2_remains_real_in_tachyonic_region():
    from ptum_renormalization import ptum_scalar_heat_kernel_a2, ptum_scalar_hessian

    params = PTUMParameters()
    phi = 0.5 * params.Phi_c
    hessian = ptum_scalar_hessian(phi, 0.0, params)
    assert hessian[1, 1] < 0.0
    result = ptum_scalar_heat_kernel_a2(
        phi, 0.0, params,
        xi_phi=0.0, xi_psi=0.0,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    assert np.isfinite(result["a2_bulk_GeV4"])
    assert result["a2_mass_curvature_GeV4"] >= 0.0
    assert result["assumptions"]["physical_prediction"] is False


def test_ptum_scalar_heat_kernel_a2_uses_explicit_curvature_couplings():
    from ptum_renormalization import ptum_scalar_heat_kernel_a2, ptum_scalar_hessian

    params = PTUMParameters()
    phi, psi, ricci = 0.8 * params.Phi_c, 0.0, 5.0
    xi_phi, xi_psi = 0.0, 1.0 / 6.0
    hessian = ptum_scalar_hessian(phi, psi, params)
    expected = 0.5 * (
        (hessian[0, 0] + (xi_phi - 1.0 / 6.0) * ricci) ** 2
        + (hessian[1, 1] + (xi_psi - 1.0 / 6.0) * ricci) ** 2
    )
    result = ptum_scalar_heat_kernel_a2(
        phi, psi, params,
        xi_phi=xi_phi, xi_psi=xi_psi,
        ricci_scalar_gev2=ricci,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    assert result["a2_mass_curvature_GeV4"] == pytest.approx(expected, rel=2.0e-14)


def test_scalar_heat_kernel_a2_rejects_invalid_matrix_and_curvature_inputs():
    from ptum_renormalization import scalar_heat_kernel_a2

    with pytest.raises(ValueError, match="symmetric"):
        scalar_heat_kernel_a2(
            np.array([[1.0, 2.0], [0.0, 1.0]]), (0.0, 0.0),
            ricci_scalar_gev2=0.0,
            riemann_squared_gev4=0.0,
            ricci_tensor_squared_gev4=0.0,
        )
    with pytest.raises(ValueError, match="one value per scalar field"):
        scalar_heat_kernel_a2(
            np.eye(2), (0.0,),
            ricci_scalar_gev2=0.0,
            riemann_squared_gev4=0.0,
            ricci_tensor_squared_gev4=0.0,
        )
    with pytest.raises(ValueError, match="finite real scalar"):
        scalar_heat_kernel_a2(
            np.eye(2), (0.0, 0.0),
            ricci_scalar_gev2=float("nan"),
            riemann_squared_gev4=0.0,
            ricci_tensor_squared_gev4=0.0,
        )


def test_ptum_scalar_heat_kernel_a2_report_is_strict_json_and_not_renormalized():
    import json
    from ptum_renormalization import ptum_scalar_heat_kernel_a2

    params = PTUMParameters()
    result = ptum_scalar_heat_kernel_a2(
        0.8 * params.Phi_c, 0.2 * params.psi_0, params,
        xi_phi=0.0, xi_psi=0.0,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    json.dumps(result, allow_nan=False)
    assert result["field_basis"] == ["Phi", "psi"]
    assert result["assumptions"]["finite_renormalization_conditions_fixed"] is False
    assert result["assumptions"]["renormalized_stress_tensor_computed"] is False
    assert result["assumptions"]["real_time_CTP_finite_part_computed"] is False


def test_ptum_scalar_heat_kernel_derivation_and_claim_boundary_are_in_manuscript():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert r"\label{eq:ptum_scalar_hessian}" in source
    assert r"\label{eq:ptum_scalar_heat_kernel_a2}" in source
    assert r"\operatorname{tr}" in source
    assert r"ptum\_renormalization.py" in source
    assert "not a renormalized quantum-seeded waterfall" in source


def test_ptum_scalar_heat_kernel_expanded_operator_basis_matches_matrix_trace():
    from ptum_renormalization import (
        ptum_scalar_heat_kernel_a2,
        ptum_scalar_heat_kernel_a2_decomposition,
    )

    params = PTUMParameters()
    phi = 0.91 * params.Phi_c
    psi = 0.27 * params.psi_0
    ricci = 0.31 * params.m_psi**2
    riemann_sq = 0.73 * params.m_psi**4
    ricci_tensor_sq = 0.42 * params.m_psi**4
    kwargs = dict(
        xi_phi=0.03,
        xi_psi=0.11,
        ricci_scalar_gev2=ricci,
        riemann_squared_gev4=riemann_sq,
        ricci_tensor_squared_gev4=ricci_tensor_sq,
    )
    expanded = ptum_scalar_heat_kernel_a2_decomposition(
        phi, psi, params, **kwargs
    )
    matrix = ptum_scalar_heat_kernel_a2(phi, psi, params, **kwargs)
    assert expanded["a2_bulk_GeV4"] == pytest.approx(
        matrix["a2_bulk_GeV4"], rel=5.0e-13, abs=1.0e-30
    )
    assert abs(expanded["matrix_identity_residual_GeV4"]) <= (
        5.0e-13 * max(1.0, sum(abs(v) for v in expanded["components_GeV4"].values()))
    )
    assert "V_eff''(Phi)^2" in expanded["operator_basis"]
    assert "R*Phi^2" in expanded["operator_basis"]
    assert "psi^4" in expanded["operator_basis"]


def test_ptum_scalar_heat_kernel_expansion_reduces_cleanly_at_psi_zero():
    from ptum_renormalization import ptum_scalar_heat_kernel_a2_decomposition

    params = PTUMParameters()
    phi = 0.82 * params.Phi_c
    result = ptum_scalar_heat_kernel_a2_decomposition(
        phi, 0.0, params,
        xi_phi=0.0,
        xi_psi=0.0,
        ricci_scalar_gev2=0.2 * params.m_psi**2,
        riemann_squared_gev4=0.3 * params.m_psi**4,
        ricci_tensor_squared_gev4=0.1 * params.m_psi**4,
    )
    components = result["components_GeV4"]
    assert components["mixed_quadratic_psi2_GeV4"] == 0.0
    assert components["quartic_psi4_GeV4"] == 0.0
    assert components["curvature_psi2_GeV4"] == 0.0
    assert np.isfinite(result["a2_bulk_GeV4"])


# Dimensional-regularization pole normalization for the scalar bulk a_2.
def test_scalar_one_loop_euclidean_pole_matches_single_real_scalar_constant_mass():
    from ptum_renormalization import scalar_one_loop_pole_coefficients

    mass_squared_gev2 = 7.0
    a2_gev4 = 0.5 * mass_squared_gev2**2
    result = scalar_one_loop_pole_coefficients(a2_gev4)
    expected = mass_squared_gev2**2 / (32.0 * np.pi**2)
    assert result["gamma1_divergent_density_coefficient_GeV4"] == pytest.approx(
        -expected, rel=2.0e-15
    )
    assert result["euclidean_counterterm_density_coefficient_GeV4"] == pytest.approx(
        expected, rel=2.0e-15
    )
    assert result["pole_cancellation_residual_GeV4"] == 0.0
    assert result["dimensional_regularization"] == "d=4-epsilon, epsilon=4-d"
    assert result["assumptions"]["finite_renormalization_conditions_fixed"] is False
    assert result["assumptions"]["physical_prediction"] is False


def test_scalar_one_loop_pole_rejects_nonfinite_and_boolean_coefficients():
    from ptum_renormalization import scalar_one_loop_pole_coefficients

    with pytest.raises(ValueError, match="finite real scalar"):
        scalar_one_loop_pole_coefficients(float("nan"))
    with pytest.raises(ValueError, match="finite real scalar"):
        scalar_one_loop_pole_coefficients(True)


def test_scalar_one_loop_pole_normalization_and_sign_are_displayed_in_manuscript():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert r"\label{eq:ptum_scalar_one_loop_pole}" in source
    assert r"\Gamma_E^{(1)}=+\tfrac12\operatorname{Tr}\ln\mathcal D_E" in source
    assert r"-\frac{a_2^{\rm bulk}}{16\pi^2\epsilon}" in source
    assert r"+\frac{a_2^{\rm bulk}}{16\pi^2\epsilon}" in source
    assert "not a finite in-in effective action" in source


def test_scalar_bulk_pole_field_gradients_match_independent_central_differences():
    from ptum_renormalization import (
        ptum_scalar_heat_kernel_a2,
        ptum_scalar_one_loop_pole_field_gradients,
    )

    params = PTUMParameters()
    phi = 0.91 * params.Phi_c
    psi = 0.27 * params.psi_0
    kwargs = dict(
        xi_phi=0.03,
        xi_psi=0.11,
        ricci_scalar_gev2=0.31 * params.m_psi**2,
        riemann_squared_gev4=0.73 * params.m_psi**4,
        ricci_tensor_squared_gev4=0.42 * params.m_psi**4,
    )
    gradient = ptum_scalar_one_loop_pole_field_gradients(
        phi, psi, params,
        xi_phi=kwargs["xi_phi"],
        xi_psi=kwargs["xi_psi"],
        ricci_scalar_gev2=kwargs["ricci_scalar_gev2"],
    )

    def a2_at(phi_value, psi_value):
        return ptum_scalar_heat_kernel_a2(
            phi_value, psi_value, params, **kwargs
        )["a2_bulk_GeV4"]

    h_phi = 2.0e-5 * params.Phi_c
    h_psi = 2.0e-5 * params.psi_0
    fd_phi = (a2_at(phi + h_phi, psi) - a2_at(phi - h_phi, psi)) / (2.0 * h_phi)
    fd_psi = (a2_at(phi, psi + h_psi) - a2_at(phi, psi - h_psi)) / (2.0 * h_psi)
    assert gradient["a2_field_gradient_GeV3"]["Phi"] == pytest.approx(
        fd_phi, rel=2.0e-5
    )
    assert gradient["a2_field_gradient_GeV3"]["psi"] == pytest.approx(
        fd_psi, rel=2.0e-5
    )
    pole_phi = gradient["gamma1_divergent_density_field_gradient_coefficient_GeV3"]["Phi"]
    ct_phi = gradient["euclidean_counterterm_density_field_gradient_coefficient_GeV3"]["Phi"]
    assert pole_phi == pytest.approx(-ct_phi, rel=0.0, abs=0.0)
    assert gradient["assumptions"]["renormalized_real_time_force_computed"] is False


def test_scalar_bulk_pole_field_gradient_respects_real_psi_z2_symmetry():
    from ptum_renormalization import ptum_scalar_one_loop_pole_field_gradients

    params = PTUMParameters()
    result = ptum_scalar_one_loop_pole_field_gradients(
        0.83 * params.Phi_c,
        0.0,
        params,
        xi_phi=0.0,
        xi_psi=0.0,
        ricci_scalar_gev2=0.2 * params.m_psi**2,
    )
    assert result["a2_field_gradient_GeV3"]["psi"] == 0.0
    assert np.isfinite(result["a2_field_gradient_GeV3"]["Phi"])


def test_scalar_bulk_pole_field_derivative_identity_is_displayed_in_manuscript():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert r"\label{eq:ptum_scalar_heat_kernel_field_derivatives}" in source
    assert r"\partial_I a_2^{\rm bulk}" in source
    assert r"\operatorname{tr}\!\left[" in source
    assert r"\mathcal A\,\partial_I\mathcal H" in source
    assert r"\right]" in source
    assert r"\partial_\Phi\mathcal H" in source
    assert r"\partial_\psi\mathcal H" in source



def _conformally_flat_euclidean_riemann(metric, ricci):
    inverse_metric = np.linalg.inv(metric)
    scalar = float(np.einsum("mn,mn", inverse_metric, ricci))
    riemann = np.zeros((4, 4, 4, 4), dtype=float)
    for mu in range(4):
        for alpha in range(4):
            for nu in range(4):
                for beta in range(4):
                    riemann[mu, alpha, nu, beta] = (
                        metric[mu, nu] * ricci[alpha, beta]
                        - metric[mu, beta] * ricci[alpha, nu]
                        - metric[alpha, nu] * ricci[mu, beta]
                        + metric[alpha, beta] * ricci[mu, nu]
                    ) / 2.0 - scalar / 6.0 * (
                        metric[mu, nu] * metric[alpha, beta]
                        - metric[mu, beta] * metric[alpha, nu]
                    )
    return riemann, scalar


def test_scalar_pole_metric_variation_flat_constant_background_limit():
    from ptum_renormalization import (
        ptum_scalar_hessian,
        ptum_scalar_one_loop_pole_metric_variation,
    )

    params = PTUMParameters()
    phi = 0.87 * params.Phi_c
    psi = 0.23 * params.psi_0
    metric = np.eye(4)
    zero2 = np.zeros((4, 4))
    zero4 = np.zeros((4, 4, 4, 4))
    result = ptum_scalar_one_loop_pole_metric_variation(
        phi, psi, params,
        xi_phi=0.0, xi_psi=0.0,
        metric_euclidean=metric,
        ricci_tensor_euclidean_gev2=zero2,
        ricci_scalar_euclidean_gev2=0.0,
        riemann_tensor_euclidean_gev2=zero4,
        box_ricci_tensor_euclidean_gev4=zero2,
        hessian_ricci_scalar_euclidean_gev4=zero2,
        hessian_F_euclidean_gev4=zero2,
    )
    hessian = ptum_scalar_hessian(phi, psi, params)
    U = 0.5 * np.trace(hessian @ hessian)
    expected = -0.5 * U * metric
    assert np.asarray(result["metric_euler_derivative_a2_GeV4"]) == pytest.approx(
        expected, rel=2.0e-14, abs=1.0e-20
    )
    assert result["a2_bulk_GeV4"] == pytest.approx(U, rel=2.0e-14)
    assert np.asarray(
        result["gamma1_divergent_metric_euler_derivative_coefficient_GeV4"]
    ) == pytest.approx(-expected / (16.0 * np.pi**2), rel=2.0e-14)
    assert np.asarray(
        result["euclidean_counterterm_metric_euler_derivative_coefficient_GeV4"]
    ) == pytest.approx(expected / (16.0 * np.pi**2), rel=2.0e-14)
    json.dumps(result, allow_nan=False)
    components = [
        np.asarray(value)
        for value in result["metric_variation_components_GeV4"].values()
    ]
    assert np.sum(components, axis=0) == pytest.approx(expected, rel=2.0e-14)
    assert result["assumptions"]["result_is_metric_euler_derivative_not_stress_tensor"] is True
    assert result["assumptions"]["renormalized_stress_tensor_computed"] is False


def test_scalar_pole_metric_variation_constant_curvature_reduces_to_FR_plus_U():
    from ptum_renormalization import (
        ptum_scalar_hessian,
        ptum_scalar_one_loop_pole_metric_variation,
    )

    params = PTUMParameters()
    phi = 0.92 * params.Phi_c
    psi = 0.19 * params.psi_0
    metric = np.diag([1.0, 1.5, 2.0, 2.5])
    curvature_scale = 0.07 * params.m_psi**2
    ricci = 3.0 * curvature_scale * metric
    scalar = 12.0 * curvature_scale
    riemann = np.empty((4, 4, 4, 4), dtype=float)
    for mu in range(4):
        for alpha in range(4):
            for nu in range(4):
                for beta in range(4):
                    riemann[mu, alpha, nu, beta] = curvature_scale * (
                        metric[mu, nu] * metric[alpha, beta]
                        - metric[mu, beta] * metric[alpha, nu]
                    )
    zero2 = np.zeros((4, 4))
    result = ptum_scalar_one_loop_pole_metric_variation(
        phi, psi, params,
        xi_phi=0.13, xi_psi=0.21,
        metric_euclidean=metric,
        ricci_tensor_euclidean_gev2=ricci,
        ricci_scalar_euclidean_gev2=scalar,
        riemann_tensor_euclidean_gev2=riemann,
        box_ricci_tensor_euclidean_gev4=zero2,
        hessian_ricci_scalar_euclidean_gev4=zero2,
        hessian_F_euclidean_gev4=zero2,
    )
    hessian = ptum_scalar_hessian(phi, psi, params)
    delta_xi = np.diag([0.13 - 1.0 / 6.0, 0.21 - 1.0 / 6.0])
    U = 0.5 * np.trace(hessian @ hessian)
    F = np.trace(delta_xi @ hessian)
    einstein = ricci - 0.5 * metric * scalar
    expected = -0.5 * U * metric + F * einstein
    assert np.asarray(result["metric_euler_derivative_a2_GeV4"]) == pytest.approx(
        expected, rel=3.0e-13, abs=1.0e-20
    )


def test_scalar_pole_metric_variation_conformal_trace_identity():
    from ptum_renormalization import (
        ptum_scalar_hessian,
        ptum_scalar_one_loop_pole_metric_variation,
    )

    params = PTUMParameters()
    phi = 0.88 * params.Phi_c
    psi = 0.31 * params.psi_0
    metric = np.eye(4)
    scale = params.m_psi**2
    ricci = np.diag([0.7, 0.9, 1.1, 1.3]) * scale
    riemann, scalar = _conformally_flat_euclidean_riemann(metric, ricci)
    hessian_R = np.diag([0.11, 0.12, 0.08, 0.06]) * scale**2
    box_ricci = np.diag([0.13, 0.07, 0.09, 0.08]) * scale**2
    assert np.trace(hessian_R) == pytest.approx(np.trace(box_ricci))
    zero2 = np.zeros((4, 4))
    result = ptum_scalar_one_loop_pole_metric_variation(
        phi, psi, params,
        xi_phi=1.0 / 6.0, xi_psi=1.0 / 6.0,
        metric_euclidean=metric,
        ricci_tensor_euclidean_gev2=ricci,
        ricci_scalar_euclidean_gev2=scalar,
        riemann_tensor_euclidean_gev2=riemann,
        box_ricci_tensor_euclidean_gev4=box_ricci,
        hessian_ricci_scalar_euclidean_gev4=hessian_R,
        hessian_F_euclidean_gev4=zero2,
    )
    hessian = ptum_scalar_hessian(phi, psi, params)
    U = 0.5 * np.trace(hessian @ hessian)
    assert result["metric_euler_derivative_trace_GeV4"] == pytest.approx(
        -2.0 * U, rel=2.0e-11, abs=1.0e-20
    )


def test_scalar_pole_metric_variation_rejects_inconsistent_curvature_jets():
    from ptum_renormalization import ptum_scalar_one_loop_pole_metric_variation

    params = PTUMParameters()
    metric = np.eye(4)
    ricci = np.diag([1.0, 2.0, 3.0, 4.0]) * params.m_psi**2
    riemann, scalar = _conformally_flat_euclidean_riemann(metric, ricci)
    zero2 = np.zeros((4, 4))
    kwargs = dict(
        xi_phi=0.0, xi_psi=0.0,
        metric_euclidean=metric,
        ricci_tensor_euclidean_gev2=ricci,
        ricci_scalar_euclidean_gev2=scalar,
        riemann_tensor_euclidean_gev2=riemann,
        box_ricci_tensor_euclidean_gev4=zero2,
        hessian_ricci_scalar_euclidean_gev4=zero2,
        hessian_F_euclidean_gev4=zero2,
    )
    with pytest.raises(ValueError, match="Ricci scalar is inconsistent"):
        ptum_scalar_one_loop_pole_metric_variation(
            0.9 * params.Phi_c, 0.2 * params.psi_0, params,
            **{**kwargs, "ricci_scalar_euclidean_gev2": scalar + 1.0e-3 * params.m_psi**2},
        )
    with pytest.raises(ValueError, match=r"Box\(R\) must equal"):
        ptum_scalar_one_loop_pole_metric_variation(
            0.9 * params.Phi_c, 0.2 * params.psi_0, params,
            **{
                **kwargs,
                "box_ricci_tensor_euclidean_gev4": np.eye(4),
            },
        )

    import itertools
    levi_civita = np.zeros((4, 4, 4, 4), dtype=float)
    for permutation in itertools.permutations(range(4)):
        inversions = sum(
            permutation[i] > permutation[j]
            for i in range(4) for j in range(i + 1, 4)
        )
        levi_civita[permutation] = (-1.0) ** inversions
    with pytest.raises(ValueError, match="first Bianchi"):
        ptum_scalar_one_loop_pole_metric_variation(
            0.9 * params.Phi_c, 0.2 * params.psi_0, params,
            **{
                **kwargs,
                "riemann_tensor_euclidean_gev2": (
                    riemann + 1.0e-3 * params.m_psi**2 * levi_civita
                ),
            },
        )


def test_scalar_pole_metric_variation_derivation_is_displayed_in_manuscript():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    assert r"\label{eq:ptum_scalar_metric_variation_h1}" in source
    assert r"\label{eq:ptum_scalar_metric_variation_h2}" in source
    assert r"\label{eq:ptum_scalar_pole_metric_variation}" in source
    assert r"\mathcal E_{\mu\nu}^{(a_2)}" in source
    assert r"G_{\mu\nu}^{E}&\equiv R_{\mu\nu}-\frac12g_{\mu\nu}R_E" in source
    assert r"\frac{N}{60}" in source
    assert "four-dimensional Euler density" in source
    assert "not a renormalized stress tensor" in source



def test_scalar_pole_metric_variation_matches_product_sphere_action_finite_difference():
    from ptum_renormalization import (
        ptum_scalar_heat_kernel_a2,
        ptum_scalar_one_loop_pole_metric_variation,
    )

    params = PTUMParameters()
    phi = 0.91 * params.Phi_c
    psi = 0.24 * params.psi_0
    xi_phi = 0.03
    xi_psi = 0.12
    metric = np.eye(4)
    K1 = 0.17 * params.m_psi**2
    K2 = 0.31 * params.m_psi**2
    ricci = np.diag([K1, K1, K2, K2])
    scalar = 2.0 * (K1 + K2)
    riemann = np.zeros((4, 4, 4, 4), dtype=float)
    for mu in range(4):
        for alpha in range(4):
            for nu in range(4):
                for beta in range(4):
                    if mu < 2 and alpha < 2 and nu < 2 and beta < 2:
                        curvature = K1
                    elif mu >= 2 and alpha >= 2 and nu >= 2 and beta >= 2:
                        curvature = K2
                    else:
                        curvature = 0.0
                    riemann[mu, alpha, nu, beta] = curvature * (
                        metric[mu, nu] * metric[alpha, beta]
                        - metric[mu, beta] * metric[alpha, nu]
                    )

    zero2 = np.zeros((4, 4))
    result = ptum_scalar_one_loop_pole_metric_variation(
        phi, psi, params,
        xi_phi=xi_phi, xi_psi=xi_psi,
        metric_euclidean=metric,
        ricci_tensor_euclidean_gev2=ricci,
        ricci_scalar_euclidean_gev2=scalar,
        riemann_tensor_euclidean_gev2=riemann,
        box_ricci_tensor_euclidean_gev4=zero2,
        hessian_ricci_scalar_euclidean_gev4=zero2,
        hessian_F_euclidean_gev4=zero2,
    )
    volume = 16.0 * np.pi**2 / (K1 * K2)
    metric_euler = np.asarray(result["metric_euler_derivative_a2_GeV4"])

    def integrated_a2_action(delta, block):
        k1 = K1 / (1.0 + delta) if block == 0 else K1
        k2 = K2 / (1.0 + delta) if block == 1 else K2
        ricci_scalar = 2.0 * (k1 + k2)
        ricci_squared = 2.0 * (k1**2 + k2**2)
        riemann_squared = 4.0 * (k1**2 + k2**2)
        a2 = ptum_scalar_heat_kernel_a2(
            phi, psi, params,
            xi_phi=xi_phi,
            xi_psi=xi_psi,
            ricci_scalar_gev2=ricci_scalar,
            riemann_squared_gev4=riemann_squared,
            ricci_tensor_squared_gev4=ricci_squared,
        )["a2_bulk_GeV4"]
        varied_volume = 16.0 * np.pi**2 / (k1 * k2)
        return varied_volume * a2

    step = 1.0e-5
    for block, indices in ((0, (0, 1)), (1, (2, 3))):
        finite_difference = (
            integrated_a2_action(step, block)
            - integrated_a2_action(-step, block)
        ) / (2.0 * step)
        predicted_variation = -volume * sum(
            metric_euler[index, index] for index in indices
        )
        assert finite_difference == pytest.approx(
            predicted_variation, rel=2.0e-8, abs=1.0e-18
        )


# One-loop RG extraction from the same two-scalar heat-kernel pole.
def test_scalar_quartic_rg_betas_reconstruct_the_full_heat_kernel_residue():
    from ptum_renormalization import (
        scalar_heat_kernel_a2,
        scalar_quartic_one_loop_rg_beta_functions,
    )

    m_phi2, m_psi2 = 3.2, 4.7
    lambda_phi4, lambda_psi4, mixed = 0.17, 0.23, 0.08
    xi_phi, xi_psi = 0.12, 0.31
    phi, psi = 0.7, -0.4
    ricci_scalar = 0.19
    riemann_squared = ricci_scalar**2 / 6.0
    ricci_tensor_squared = ricci_scalar**2 / 4.0

    hessian = np.array(
        [
            [
                m_phi2 + 3.0 * lambda_phi4 * phi**2 + mixed * psi**2,
                2.0 * mixed * phi * psi,
            ],
            [
                2.0 * mixed * phi * psi,
                m_psi2 + mixed * phi**2 + 3.0 * lambda_psi4 * psi**2,
            ],
        ],
        dtype=float,
    )
    a2 = scalar_heat_kernel_a2(
        hessian,
        (xi_phi, xi_psi),
        ricci_scalar_gev2=ricci_scalar,
        riemann_squared_gev4=riemann_squared,
        ricci_tensor_squared_gev4=ricci_tensor_squared,
    )["a2_bulk_GeV4"]

    result = scalar_quartic_one_loop_rg_beta_functions(
        m_phi2, m_psi2, lambda_phi4, lambda_psi4, mixed, xi_phi, xi_psi
    )
    beta = result["beta_coefficients"]
    curvature_beta = result["curvature_beta_coefficients"]
    euler_density = (
        riemann_squared - 4.0 * ricci_tensor_squared + ricci_scalar**2
    )
    reconstructed = (
        beta["rho_vacuum_Euclidean_GeV4"]
        + 0.5 * beta["m_phi_squared_GeV2"] * phi**2
        + 0.5 * beta["m_psi_squared_GeV2"] * psi**2
        + 0.25 * beta["lambda_phi4"] * phi**4
        + 0.25 * beta["lambda_psi4"] * psi**4
        + 0.5 * beta["mixed_coupling"] * phi**2 * psi**2
        + ricci_scalar * (
            beta["einstein_R_E_coefficient_GeV2"]
            + 0.5 * beta["xi_phi"] * phi**2
            + 0.5 * beta["xi_psi"] * psi**2
        )
        + curvature_beta["R_E_squared"] * ricci_scalar**2
        + curvature_beta["Ricci_tensor_squared"] * ricci_tensor_squared
        + curvature_beta["Euler_density"] * euler_density
    )
    expected = a2 / (16.0 * np.pi**2)
    assert reconstructed == pytest.approx(expected, rel=3.0e-14, abs=1.0e-18)
    assert result["scheme"] == "MS-bar"
    assert result["assumptions"]["finite_renormalization_conditions_selected"] is False
    assert result["assumptions"]["nonpolynomial_ptum_plateau_beta_functions_returned"] is False
    json.dumps(result, allow_nan=False)


def test_scalar_quartic_rg_betas_recover_decoupled_and_conformal_limits():
    from ptum_renormalization import scalar_quartic_one_loop_rg_beta_functions

    loop = 1.0 / (16.0 * np.pi**2)
    result = scalar_quartic_one_loop_rg_beta_functions(
        2.5, 4.0, 0.12, 0.21, 0.0, 1.0 / 6.0, 1.0 / 6.0
    )
    beta = result["beta_coefficients"]
    assert beta["lambda_phi4"] == pytest.approx(18.0 * 0.12**2 * loop)
    assert beta["lambda_psi4"] == pytest.approx(18.0 * 0.21**2 * loop)
    assert beta["mixed_coupling"] == 0.0
    assert beta["xi_phi"] == 0.0
    assert beta["xi_psi"] == 0.0
    assert beta["m_phi_squared_GeV2"] == pytest.approx(6.0 * 0.12 * 2.5 * loop)
    assert beta["m_psi_squared_GeV2"] == pytest.approx(6.0 * 0.21 * 4.0 * loop)

    mixed_result = scalar_quartic_one_loop_rg_beta_functions(
        2.5, 4.0, 0.12, 0.21, 0.08, 0.1, 0.2
    )
    mixed_beta = mixed_result["beta_coefficients"]["mixed_coupling"]
    expected_mixed = (
        6.0 * 0.08 * (0.12 + 0.21) + 8.0 * 0.08**2
    ) * loop
    assert mixed_beta == pytest.approx(expected_mixed)


def test_scalar_quartic_rg_betas_reject_unbounded_and_nonfinite_inputs():
    from ptum_renormalization import scalar_quartic_one_loop_rg_beta_functions

    with pytest.raises(ValueError, match="unbounded below"):
        scalar_quartic_one_loop_rg_beta_functions(
            1.0, 1.0, 0.1, 0.2, -0.2, 0.0, 0.0
        )
    with pytest.raises(ValueError, match="non-negative"):
        scalar_quartic_one_loop_rg_beta_functions(
            1.0, 1.0, -0.1, 0.2, 0.0, 0.0, 0.0
        )
    with pytest.raises(ValueError, match="finite real scalar"):
        scalar_quartic_one_loop_rg_beta_functions(
            True, 1.0, 0.1, 0.2, 0.0, 0.0, 0.0
        )


# Exact free conformal-scalar radiation-FRW renormalization benchmark.
@pytest.mark.parametrize(
    "k,eta",
    [(0.01, -12.0), (0.7, 0.0), (3.5, 8.2)],
)
def test_conformal_massless_vacuum_mode_has_exact_equation_and_wronskian(k, eta):
    from ptum_free_field_renormalization import conformal_massless_vacuum_mode

    result = conformal_massless_vacuum_mode(k, eta)
    assert result["mode_equation_residual"] == pytest.approx(0.0j, abs=1.0e-15)
    assert result["wronskian"] == pytest.approx(1.0j, rel=2.0e-15, abs=2.0e-15)
    assert result["occupation_number"] == 0.0
    assert result["positive_frequency"] is True


@pytest.mark.parametrize("hubble", [0.0, 1.0e-9, 2.5e-4, 3.0])
def test_conformal_scalar_radiation_anomaly_stress_satisfies_trace_and_conservation(hubble):
    from ptum_free_field_renormalization import (
        conformal_scalar_radiation_flrw_anomaly_stress,
    )

    result = conformal_scalar_radiation_flrw_anomaly_stress(hubble)
    h4 = hubble**4
    assert result["curvature_invariants_GeV4"]["Riemann_squared"] == pytest.approx(
        24.0 * h4, rel=2.0e-15, abs=1.0e-300
    )
    assert result["curvature_invariants_GeV4"]["Ricci_tensor_squared"] == pytest.approx(
        12.0 * h4, rel=2.0e-15, abs=1.0e-300
    )
    assert result["heat_kernel_a2_bulk_GeV4"] == pytest.approx(
        h4 / 15.0, rel=2.0e-15, abs=1.0e-300
    )
    assert result["trace_anomaly_GeV4"] == pytest.approx(
        h4 / (240.0 * np.pi**2), rel=2.0e-15, abs=1.0e-300
    )
    assert result["rho_renormalized_GeV4"] == pytest.approx(
        h4 / (960.0 * np.pi**2), rel=2.0e-15, abs=1.0e-300
    )
    assert result["pressure_renormalized_GeV4"] == pytest.approx(
        h4 / (576.0 * np.pi**2), rel=2.0e-15, abs=1.0e-300
    )
    assert result["continuity_residual_normalized"] == pytest.approx(0.0, abs=5.0e-15)
    assert result["trace_identity_residual_normalized"] == pytest.approx(0.0, abs=5.0e-15)
    assert result["renormalization"]["physical_PTUM_prediction"] is False
    json.dumps(result, allow_nan=False)


def test_conformal_scalar_radiation_benchmark_rejects_invalid_inputs():
    from ptum_free_field_renormalization import (
        conformal_massless_vacuum_mode,
        conformal_scalar_radiation_flrw_anomaly_stress,
    )

    with pytest.raises(ValueError, match="positive"):
        conformal_massless_vacuum_mode(0.0, 0.0)
    with pytest.raises(ValueError, match="finite real scalar"):
        conformal_massless_vacuum_mode(True, 0.0)
    with pytest.raises(ValueError, match="non-negative"):
        conformal_scalar_radiation_flrw_anomaly_stress(-1.0)
    with pytest.raises(ValueError, match="finite real scalar"):
        conformal_scalar_radiation_flrw_anomaly_stress(float("nan"))


# Second-order adiabatic subtraction for finite-band scalar field variance.
def test_adiabatic_variance_subtraction_has_exact_conformal_massless_limit():
    from ptum_adiabatic_subtraction import (
        adiabatically_subtracted_field_variance_finite_band,
        second_order_adiabatic_mode_variance,
    )

    k = np.geomspace(0.05, 8.0, 40)
    eta = 0.37
    mode = np.exp(-1j * k * eta) / np.sqrt(2.0 * k)
    derivative = -1j * k * mode
    coefficients = second_order_adiabatic_mode_variance(
        k,
        scale_factor=2.4,
        scale_factor_prime=0.37,
        scale_factor_second=0.0,
        effective_mass_squared=0.0,
        curvature_coupling=1.0 / 6.0,
    )
    assert np.all(coefficients["WKB_frequency_order2"] == 0.0)
    assert np.allclose(
        coefficients["mode_variance_adiabatic_order0_to_2"],
        1.0 / (2.0 * k),
        rtol=0.0,
        atol=0.0,
    )
    result = adiabatically_subtracted_field_variance_finite_band(
        k, mode, derivative,
        scale_factor=2.4,
        scale_factor_prime=0.37,
        scale_factor_second=0.0,
        effective_mass_squared=0.0,
        curvature_coupling=1.0 / 6.0,
    )
    assert result["variance_subtracted_finite_band"] == pytest.approx(
        0.0, abs=1.0e-16
    )
    assert result["mode_wronskian_max_normalized_error"] < 1.0e-14
    assert result["fully_renormalized_expectation_claimed"] is False
    json.dumps(result, allow_nan=False)


def test_adiabatic_variance_subtraction_has_exact_minkowski_massive_limit():
    from ptum_adiabatic_subtraction import (
        adiabatically_subtracted_field_variance_finite_band,
    )

    k = np.geomspace(0.1, 12.0, 48)
    mass_squared = 2.5
    omega = np.sqrt(k**2 + mass_squared)
    eta = -0.23
    mode = np.exp(-1j * omega * eta) / np.sqrt(2.0 * omega)
    derivative = -1j * omega * mode
    result = adiabatically_subtracted_field_variance_finite_band(
        k, mode, derivative,
        scale_factor=1.0,
        scale_factor_prime=0.0,
        scale_factor_second=0.0,
        effective_mass_squared=mass_squared,
        curvature_coupling=0.13,
    )
    assert abs(result["variance_subtracted_finite_band"]) / max(
        result["variance_bare_finite_band"], 1.0e-300
    ) < 3.0e-15
    assert result["variance_bare_finite_band"] == pytest.approx(
        result["variance_adiabatic_counterterm_finite_band"],
        rel=3.0e-15,
        abs=1.0e-15,
    )


def test_adiabatic_frequency_derivatives_match_an_independent_background_jet():
    from ptum_adiabatic_subtraction import second_order_adiabatic_mode_variance

    k = np.array([0.7, 1.4, 3.2])
    a, ap, app = 1.3, 0.2, 0.07
    mass2, mass2p, mass2pp = 0.8, 0.11, -0.03
    result = second_order_adiabatic_mode_variance(
        k,
        scale_factor=a,
        scale_factor_prime=ap,
        scale_factor_second=app,
        effective_mass_squared=mass2,
        effective_mass_squared_prime=mass2p,
        effective_mass_squared_second=mass2pp,
        curvature_coupling=0.1,
    )

    step = 1.0e-4

    def independent_frequency(delta):
        a_delta = a + ap * delta + 0.5 * app * delta**2
        mass2_delta = mass2 + mass2p * delta + 0.5 * mass2pp * delta**2
        return np.sqrt(k**2 + a_delta**2 * mass2_delta)

    omega_minus = independent_frequency(-step)
    omega_zero = independent_frequency(0.0)
    omega_plus = independent_frequency(step)
    omega_prime_fd = (omega_plus - omega_minus) / (2.0 * step)
    omega_second_fd = (
        omega_plus - 2.0 * omega_zero + omega_minus
    ) / step**2
    assert np.allclose(
        result["omega0_prime"], omega_prime_fd, rtol=2.0e-8, atol=1.0e-10
    )
    assert np.allclose(
        result["omega0_second"], omega_second_fd, rtol=2.0e-6, atol=1.0e-9
    )


def test_adiabatic_variance_subtraction_fails_closed_on_bad_wronskian():
    from ptum_adiabatic_subtraction import (
        adiabatically_subtracted_field_variance_finite_band,
    )

    k = np.array([0.5, 1.0, 2.0])
    modes = np.ones(3, dtype=complex)
    derivatives = np.zeros(3, dtype=complex)
    with pytest.raises(ValueError, match="Wronskian normalization"):
        adiabatically_subtracted_field_variance_finite_band(
            k, modes, derivatives,
            scale_factor=1.0,
            scale_factor_prime=0.0,
            scale_factor_second=0.0,
            effective_mass_squared=1.0,
        )


def test_adiabatic_variance_subtraction_rejects_nonpositive_frequency_and_bad_grid():
    from ptum_adiabatic_subtraction import second_order_adiabatic_mode_variance

    with pytest.raises(ValueError, match="frequency squared"):
        second_order_adiabatic_mode_variance(
            np.array([0.1, 0.2]),
            scale_factor=1.0,
            scale_factor_prime=0.0,
            scale_factor_second=0.0,
            effective_mass_squared=-1.0,
        )
    with pytest.raises(ValueError, match="strictly increasing"):
        second_order_adiabatic_mode_variance(
            np.array([0.2, 0.1]),
            scale_factor=1.0,
            scale_factor_prime=0.0,
            scale_factor_second=0.0,
            effective_mass_squared=1.0,
        )


# Fourth-order adiabatic stress-tensor subtraction controls.
def _ptum_polynomial_derivatives_at(coefficients, eta):
    import math
    return [
        sum(
            coefficients[order] * eta ** (order - derivative_order)
            / math.factorial(order - derivative_order)
            for order in range(derivative_order, 5)
        )
        for derivative_order in range(5)
    ]


def test_fourth_order_adiabatic_stress_has_exact_conformal_massless_limit():
    from ptum_adiabatic_stress import fourth_order_adiabatic_stress_coefficients

    k = np.geomspace(0.05, 8.0, 40)
    a = 2.4
    result = fourth_order_adiabatic_stress_coefficients(
        k,
        scale_factor_derivatives=(a, 0.37, 0.0, 0.0, 0.0),
        effective_mass_squared_derivatives=(0.0, 0.0, 0.0, 0.0, 0.0),
        curvature_coupling=1.0 / 6.0,
    )
    assert np.allclose(
        result["rho_mode_counterterm"], k / (2.0 * a**4),
        rtol=2.0e-15, atol=1.0e-300,
    )
    assert np.allclose(
        result["pressure_mode_counterterm"], k / (6.0 * a**4),
        rtol=2.0e-15, atol=1.0e-300,
    )
    assert np.allclose(
        result["field_variance_mode_counterterm_order0_to2"],
        1.0 / (2.0 * k * a**2),
        rtol=2.0e-15, atol=1.0e-300,
    )
    assert np.all(result["WKB_frequency_order2"] == 0.0)
    assert np.all(result["WKB_frequency_order4"] == 0.0)
    assert result["adiabatic_order_stress_tensor"] == 4
    assert result["assumptions"]["renormalized_PTUM_stress_tensor_claimed"] is False


def test_fourth_order_adiabatic_stress_has_exact_minkowski_massive_limit():
    from ptum_adiabatic_stress import fourth_order_adiabatic_stress_coefficients

    k = np.geomspace(0.1, 12.0, 48)
    mass_squared = 2.5
    omega = np.sqrt(k**2 + mass_squared)
    result = fourth_order_adiabatic_stress_coefficients(
        k,
        scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
        effective_mass_squared_derivatives=(
            mass_squared, 0.0, 0.0, 0.0, 0.0
        ),
        curvature_coupling=0.13,
    )
    assert np.allclose(result["rho_mode_counterterm"], omega / 2.0)
    assert np.allclose(result["pressure_mode_counterterm"], k**2 / (6.0 * omega))
    assert np.allclose(
        result["field_variance_mode_counterterm_order0_to2"],
        1.0 / (2.0 * omega),
    )
    assert np.all(result["WKB_frequency_order2"] == 0.0)
    assert np.all(result["WKB_frequency_order4"] == 0.0)


def test_fourth_order_stress_subtraction_removes_exact_conformal_and_minkowski_vacua():
    from ptum_adiabatic_stress import adiabatically_subtracted_stress_tensor_finite_band

    k = np.geomspace(0.1, 8.0, 64)
    eta = 0.23
    conformal_modes = np.exp(-1j * k * eta) / np.sqrt(2.0 * k)
    conformal_derivatives = -1j * k * conformal_modes
    conformal = adiabatically_subtracted_stress_tensor_finite_band(
        k, conformal_modes, conformal_derivatives,
        scale_factor_derivatives=(2.4, 0.37, 0.0, 0.0, 0.0),
        effective_mass_squared_derivatives=(0.0, 0.0, 0.0, 0.0, 0.0),
        curvature_coupling=1.0 / 6.0,
    )
    comparisons = (
        ("rho_subtracted_finite_band_GeV4", "rho_bare_finite_band_GeV4"),
        ("pressure_subtracted_finite_band_GeV4", "pressure_bare_finite_band_GeV4"),
        (
            "variance_subtracted_order0_to2_finite_band_GeV2",
            "variance_bare_finite_band_GeV2",
        ),
    )
    for subtracted_key, bare_key in comparisons:
        assert abs(conformal[subtracted_key]) < 2.0e-14 * max(
            abs(conformal[bare_key]), 1.0e-300
        )
    assert conformal["mode_wronskian_max_normalized_error"] < 1.0e-14

    mass_squared = 2.5
    omega = np.sqrt(k**2 + mass_squared)
    minkowski_modes = np.exp(-1j * omega * eta) / np.sqrt(2.0 * omega)
    minkowski_derivatives = -1j * omega * minkowski_modes
    minkowski = adiabatically_subtracted_stress_tensor_finite_band(
        k, minkowski_modes, minkowski_derivatives,
        scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
        effective_mass_squared_derivatives=(
            mass_squared, 0.0, 0.0, 0.0, 0.0
        ),
        curvature_coupling=0.13,
    )
    comparisons = (
        ("rho_subtracted_finite_band_GeV4", "rho_bare_finite_band_GeV4"),
        ("pressure_subtracted_finite_band_GeV4", "pressure_bare_finite_band_GeV4"),
        (
            "variance_subtracted_order0_to2_finite_band_GeV2",
            "variance_bare_finite_band_GeV2",
        ),
    )
    for subtracted_key, bare_key in comparisons:
        assert abs(minkowski[subtracted_key]) < 2.0e-14 * max(
            abs(minkowski[bare_key]), 1.0e-300
        )
    assert minkowski["renormalized_stress_tensor_claimed"] is False
    json.dumps(minkowski, allow_nan=False)


def test_fourth_order_wkb_frequency_derivatives_match_independent_finite_differences():
    from ptum_adiabatic_stress import fourth_order_adiabatic_stress_coefficients

    k = np.asarray([1.7, 2.1])
    a0 = [2.3, 0.4, 0.08, -0.03, 0.015]
    m0 = [1.2, 0.2, -0.05, 0.02, -0.01]
    eta = 0.13
    step = 3.0e-4

    def coefficients_at(time):
        return fourth_order_adiabatic_stress_coefficients(
            k,
            scale_factor_derivatives=_ptum_polynomial_derivatives_at(a0, time),
            effective_mass_squared_derivatives=_ptum_polynomial_derivatives_at(
                m0, time
            ),
            curvature_coupling=0.17,
        )

    center = coefficients_at(eta)
    plus = coefficients_at(eta + step)
    minus = coefficients_at(eta - step)
    w2_fd_first = (
        plus["WKB_frequency_order2"][0]
        - minus["WKB_frequency_order2"][0]
    ) / (2.0 * step)
    w2_fd_second = (
        plus["WKB_frequency_order2"][0]
        - 2.0 * center["WKB_frequency_order2"][0]
        + minus["WKB_frequency_order2"][0]
    ) / step**2
    assert center["WKB_frequency_order2_prime"][0] == pytest.approx(
        w2_fd_first, rel=2.0e-7, abs=1.0e-10
    )
    assert center["WKB_frequency_order2_second"][0] == pytest.approx(
        w2_fd_second, rel=2.0e-6, abs=1.0e-9
    )


def test_fourth_order_adiabatic_counterterms_satisfy_external_mass_ward_identity():
    from ptum_adiabatic_stress import fourth_order_adiabatic_stress_coefficients

    k = np.geomspace(1.0, 10.0, 320)
    a0 = [1.3, 0.2, 0.07, 0.015, -0.006]
    m0 = [0.8, 0.11, -0.03, 0.012, -0.004]
    xi = 0.1
    step = 1.0e-4
    measure = k**2 / (2.0 * np.pi**2)

    def integrated_counterterms(time):
        a = _ptum_polynomial_derivatives_at(a0, time)
        mass = _ptum_polynomial_derivatives_at(m0, time)
        result = fourth_order_adiabatic_stress_coefficients(
            k,
            scale_factor_derivatives=a,
            effective_mass_squared_derivatives=mass,
            curvature_coupling=xi,
        )
        rho = float(np.trapezoid(measure * result["rho_mode_counterterm"], k))
        pressure = float(np.trapezoid(
            measure * result["pressure_mode_counterterm"], k
        ))
        variance4 = float(np.trapezoid(
            measure * result["field_variance_mode_counterterm_order0_to4"], k
        ))
        return rho, pressure, variance4, a, mass

    rho, pressure, variance4, a, mass = integrated_counterterms(0.0)
    rho_plus = integrated_counterterms(step)[0]
    rho_minus = integrated_counterterms(-step)[0]
    rho_dot = (rho_plus - rho_minus) / (2.0 * step * a[0])
    hubble = a[1] / a[0]**2
    mass_squared_dot = mass[1] / a[0]
    transfer = 0.5 * mass_squared_dot * variance4
    residual = rho_dot + 3.0 * hubble * (rho + pressure) - transfer
    scale = max(
        abs(rho_dot),
        abs(3.0 * hubble * (rho + pressure)),
        abs(transfer),
        1.0e-30,
    )
    assert abs(residual) / scale < 1.0e-7


def test_fourth_order_adiabatic_stress_rejects_bad_wronskian_and_unstable_band():
    from ptum_adiabatic_stress import (
        adiabatically_subtracted_stress_tensor_finite_band,
        fourth_order_adiabatic_stress_coefficients,
    )

    k = np.asarray([0.5, 1.0, 2.0])
    with pytest.raises(ValueError, match="Wronskian normalization"):
        adiabatically_subtracted_stress_tensor_finite_band(
            k, np.ones(3, dtype=complex), np.zeros(3, dtype=complex),
            scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
            effective_mass_squared_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
        )
    with pytest.raises(ValueError, match="full zeroth-plus-curvature frequency"):
        fourth_order_adiabatic_stress_coefficients(
            np.asarray([0.1, 0.2]),
            scale_factor_derivatives=(1.0, 0.0, 2.0, 0.0, 0.0),
            effective_mass_squared_derivatives=(0.0, 0.0, 0.0, 0.0, 0.0),
            curvature_coupling=0.0,
        )
    with pytest.raises(ValueError, match="five conformal-time derivatives"):
        fourth_order_adiabatic_stress_coefficients(
            k,
            scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0),
            effective_mass_squared_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
        )
def test_fourth_order_adiabatic_stress_matches_exact_massive_de_sitter_modes():
    """Check the order-four UV subtraction against an exact massive de Sitter mode.

    In units H=1 at eta=-1, a=-1/eta gives a=1, a''/a=2 and
    M^2=2 with xi=0.  The curvature and mass terms cancel in the
    canonical mode equation, so v_k=exp(-ik eta)/sqrt(2k) is exact.
    The first omitted sixth adiabatic order gives a k^-7 remainder
    in each mode stress component.
    """
    from pathlib import Path

    from ptum_adiabatic_stress import fourth_order_adiabatic_stress_coefficients

    k = np.asarray([20.0, 40.0, 80.0])
    a_derivatives = (1.0, 1.0, 2.0, 6.0, 24.0)
    mass_derivatives = (2.0, 0.0, 0.0, 0.0, 0.0)
    result = fourth_order_adiabatic_stress_coefficients(
        k,
        scale_factor_derivatives=a_derivatives,
        effective_mass_squared_derivatives=mass_derivatives,
        curvature_coupling=0.0,
    )

    # Omega_k^2 = k^2 + a^2 M^2 - a''/a = k^2 exactly.
    omega_squared = k**2 + 1.0**2 * 2.0 - 2.0
    assert np.allclose(omega_squared, k**2, rtol=0.0, atol=0.0)

    eta = -1.0
    modes = np.exp(-1j * k * eta) / np.sqrt(2.0 * k)
    mode_derivatives = -1j * k * modes
    wronskian = (
        modes * np.conjugate(mode_derivatives)
        - mode_derivatives * np.conjugate(modes)
    )
    assert np.allclose(wronskian, 1j, rtol=0.0, atol=2.0e-15)

    # Exact bare Hilbert mode contributions at a=1 and H=1.
    rho_exact = k / 2.0 + 3.0 / (4.0 * k)
    pressure_exact = k / 6.0 - 1.0 / (4.0 * k)
    rho_remainder = result["rho_mode_counterterm"] - rho_exact
    pressure_remainder = result["pressure_mode_counterterm"] - pressure_exact

    assert np.all(np.isfinite(rho_remainder))
    assert np.all(np.isfinite(pressure_remainder))
    assert np.all(rho_remainder > 0.0)
    assert np.all(pressure_remainder < 0.0)

    # The order-four counterterms remove all k, k^-1, k^-3 and k^-5
    # terms: the remaining exact-mode mismatch is O(k^-7).
    assert np.all((rho_remainder * k**7 > 3.5) & (rho_remainder * k**7 < 5.0))
    assert np.all(
        (pressure_remainder * k**7 < -8.0)
        & (pressure_remainder * k**7 > -12.0)
    )
    np.testing.assert_allclose(
        rho_remainder[:-1] / rho_remainder[1:], 2.0**7, rtol=0.04
    )
    np.testing.assert_allclose(
        pressure_remainder[:-1] / pressure_remainder[1:], 2.0**7, rtol=0.04
    )

    manuscript = Path("main.tex").read_text(encoding="utf-8")
    assert "Independent massive de Sitter control" in manuscript
    assert r"\rho_{k,\mathrm{bare}}=\frac{k}{2}+\frac{3}{4k}" in manuscript
    assert r"p_{k,\mathrm{bare}}=\frac{k}{6}-\frac{1}{4k}" in manuscript


def test_waterfall_background_initializes_from_integrated_inflationary_state():
    from ptum_inflation_background import state_at_field_value
    from ptum_waterfall_modes import build_waterfall_background

    params = PTUMParameters(V0=1.0e64)
    start_fraction = 0.05
    x_initial = (params.Phi_c / M_PL) * (1.0 + start_fraction)
    inflation_state = state_at_field_value(
        params.lambda_phi, x_initial, V0=params.V0
    )
    background = build_waterfall_background(
        params,
        start_fraction=start_fraction,
        t_end_mu=10.0,
        n_points=1001,
    )

    assert background["initial_state"] == inflation_state
    assert background["Phi_over_Mpl"][0] == pytest.approx(x_initial, rel=0.0, abs=1e-14)
    assert background["Phi_dot_over_Mpl_mu"][0] == pytest.approx(
        inflation_state["Phi_dot"] / (M_PL * params.mu), rel=2e-14, abs=1e-14
    )
    mass_squared = background["effective_mass_sq_over_mu2"]
    assert mass_squared[0] > 0.0
    assert np.min(mass_squared) < 0.0
    assert 0.0 < background["threshold_crossing_tau"] < 10.0
    assert np.all(np.diff(background["scale_factor"]) > 0.0)
    assert background["psi_homogeneous_exact_zero"] is True
    assert background["backreaction_included"] is False


def test_conformal_scalar_flat_flrw_anomaly_stress_closes_trace_and_conservation():
    from ptum_free_field_renormalization import (
        conformal_scalar_flat_flrw_anomaly_stress,
        conformal_scalar_radiation_flrw_anomaly_stress,
    )

    cases = [
        (0.0, 0.0, 1.0, 0.0),
        (1.3, 0.0, 1.2, 0.17),
        (2.0, -8.0, 0.75, 0.2),
        (0.8, -0.13, 1.1, -0.03),
    ]
    for hubble, dot_hubble, scale_factor, radiation_constant in cases:
        result = conformal_scalar_flat_flrw_anomaly_stress(
            hubble,
            dot_hubble,
            scale_factor=scale_factor,
            state_radiation_constant_gev4=radiation_constant,
        )
        expected_trace = (
            -hubble**2 * (hubble**2 + dot_hubble) / (240.0 * np.pi**2)
        )
        expected_rho = (
            hubble**4 / (960.0 * np.pi**2)
            + radiation_constant / scale_factor**4
        )
        assert result["trace_anomaly_GeV4"] == pytest.approx(
            expected_trace, rel=3.0e-14, abs=1.0e-30
        )
        assert result["rho_anomaly_plus_state_GeV4"] == pytest.approx(
            expected_rho, rel=3.0e-14, abs=1.0e-30
        )
        assert result["pressure_anomaly_plus_state_GeV4"] == pytest.approx(
            (expected_trace + expected_rho) / 3.0,
            rel=3.0e-14,
            abs=1.0e-30,
        )
        assert abs(result["continuity_residual_normalized"]) < 2.0e-14
        assert abs(result["trace_identity_residual_normalized"]) < 2.0e-14
        assert result["renormalization"]["scheme_dependent_Box_R_coefficient"] == 0.0

    radiation_general = conformal_scalar_flat_flrw_anomaly_stress(2.0, -8.0)
    radiation_special = conformal_scalar_radiation_flrw_anomaly_stress(2.0)
    assert radiation_general["trace_anomaly_GeV4"] == pytest.approx(
        radiation_special["trace_anomaly_GeV4"], rel=2.0e-14
    )
    assert radiation_general["rho_anomaly_plus_state_GeV4"] == pytest.approx(
        radiation_special["rho_renormalized_GeV4"], rel=2.0e-14
    )
    assert radiation_general["pressure_anomaly_plus_state_GeV4"] == pytest.approx(
        radiation_special["pressure_renormalized_GeV4"], rel=2.0e-14
    )


def test_conformal_scalar_flat_flrw_anomaly_stress_rejects_ambiguous_inputs():
    from ptum_free_field_renormalization import conformal_scalar_flat_flrw_anomaly_stress

    with pytest.raises(ValueError, match="hubble_gev"):
        conformal_scalar_flat_flrw_anomaly_stress(True, 0.0)
    with pytest.raises(ValueError, match="scale_factor"):
        conformal_scalar_flat_flrw_anomaly_stress(1.0, 0.0, scale_factor=0.0)
    with pytest.raises(ValueError, match="state_radiation_constant_gev4"):
        conformal_scalar_flat_flrw_anomaly_stress(
            1.0, 0.0, state_radiation_constant_gev4=np.nan
        )


def test_reproducibility_inventory_keeps_ptum_archive_and_class_pipeline_unverified():
    from pathlib import Path

    notes = Path("PTUM_REPRODUCIBILITY_NOTES.md").read_text(encoding="utf-8")
    manifest = Path("PTUM_LIBRARY_MANIFEST.md").read_text(encoding="utf-8")
    normalized_notes = " ".join(notes.split())
    normalized_manifest = " ".join(manifest.split())
    for phrase in (
        "2026-11-29 exact PTUM.zip content inspection",
        "has SHA-256 d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac",
        "38 non-directory entries",
        "The archive contains no CLASS patch/diff/source",
        "no production Cobaya YAML",
        "no MCMC chain",
        "no pinned dependency lock",

        "Gate 9 remains NOT MET",
        "244 Python tests passed",
        "full 100-row scan and paired scan-convergence jobs were skipped",
    ):
        assert phrase in normalized_notes
    assert "The current PTUM.zip was inspected" in normalized_manifest
    assert "all CLASS/Cobaya candidate groups are empty" in normalized_manifest
    assert "No individually reviewable CLASS patch" in normalized_manifest


def test_finite_band_adiabatic_stress_returns_action_matched_phi_sector_source():
    from ptum_adiabatic_stress import adiabatically_subtracted_stress_tensor_finite_band

    k = np.geomspace(1.0, 10.0, 128)
    mass_squared = 3.5
    mass_squared_dot = -0.6
    mass_phi_derivative = 0.3
    phi_dot = -2.0
    omega = np.sqrt(k**2 + mass_squared)
    beta = 2.0
    alpha = np.sqrt(1.0 + beta**2)
    normalization = np.sqrt(2.0 * omega)
    modes = (alpha + beta) / normalization
    mode_derivatives = -1j * omega * (alpha - beta) / normalization

    result = adiabatically_subtracted_stress_tensor_finite_band(
        k,
        modes,
        mode_derivatives,
        scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
        effective_mass_squared_derivatives=(
            mass_squared, mass_squared_dot, 0.0, 0.0, 0.0
        ),
        curvature_coupling=0.13,
        effective_mass_squared_phi_derivative_GeV=mass_phi_derivative,
        phi_dot_GeV2=phi_dot,
    )

    assert result["finite_band_Phi_equation_mass_term_computed"] is True
    assert result["mass_chain_rule_relative_residual"] < 1.0e-14
    for order in ("order0_to2", "order0_to4"):
        phi_term = result[
            f"finite_band_Phi_equation_mass_term_{order}_GeV3"
        ]
        psi_source = result[
            f"external_mass_energy_transfer_source_{order}_GeV5"
        ]
        phi_source = result[f"finite_band_Q_Phi_0_{order}_GeV5"]
        assert psi_source == pytest.approx(phi_dot * phi_term, rel=2.0e-14, abs=1.0e-30)
        assert phi_source == pytest.approx(-psi_source, rel=2.0e-14, abs=1.0e-30)
        assert psi_source < 0.0
        assert phi_source > 0.0

    assert result["renormalized_force_on_Phi_computed"] is False
    assert result["self_consistent_friedmann_backreaction"] is False
    json.dumps(result, allow_nan=False)


def test_finite_band_phi_source_requires_a_consistent_mass_chain_rule():
    from ptum_adiabatic_stress import adiabatically_subtracted_stress_tensor_finite_band

    k = np.asarray([1.0, 2.0, 3.0])
    mass_squared = 2.0
    omega = np.sqrt(k**2 + mass_squared)
    modes = 1.0 / np.sqrt(2.0 * omega)
    mode_derivatives = -1j * omega * modes
    common = dict(
        scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
        effective_mass_squared_derivatives=(mass_squared, 0.4, 0.0, 0.0, 0.0),
    )
    with pytest.raises(ValueError, match="must be supplied together"):
        adiabatically_subtracted_stress_tensor_finite_band(
            k, modes, mode_derivatives,
            **common,
            effective_mass_squared_phi_derivative_GeV=0.2,
        )
    with pytest.raises(ValueError, match="mass chain rule mismatch"):
        adiabatically_subtracted_stress_tensor_finite_band(
            k, modes, mode_derivatives,
            **common,
            effective_mass_squared_phi_derivative_GeV=0.2,
            phi_dot_GeV2=1.0,
        )


def test_finite_band_subtracted_stress_obeys_time_dependent_mass_ward_identity():
    from scipy.integrate import solve_ivp

    from ptum_adiabatic_stress import adiabatically_subtracted_stress_tensor_finite_band

    k = np.geomspace(1.5, 8.0, 64)
    mode_count = k.size
    initial_time = -0.08

    def mass_squared(time):
        return 3.0 - 0.2 * time + 0.05 * time**2

    def mass_squared_dot(time):
        return -0.2 + 0.1 * time

    omega_initial = np.sqrt(k**2 + mass_squared(initial_time))
    beta = 0.2
    alpha = np.sqrt(1.0 + beta**2)
    normalization = np.sqrt(2.0 * omega_initial)
    modes_initial = (alpha + beta) / normalization
    omega_dot_initial = mass_squared_dot(initial_time) / (2.0 * omega_initial)
    derivatives_initial = (
        -1j * omega_initial * (alpha - beta)
        - omega_dot_initial * (alpha + beta) / (2.0 * omega_initial)
    ) / normalization
    initial_state = np.concatenate((modes_initial, derivatives_initial)).astype(complex)

    def rhs(time, state):
        modes = state[:mode_count]
        derivatives = state[mode_count:]
        frequency_squared = k**2 + mass_squared(time)
        return np.concatenate((derivatives, -frequency_squared * modes))

    solution = solve_ivp(
        rhs,
        (initial_time, 0.01),
        initial_state,
        method="DOP853",
        rtol=2.0e-12,
        atol=2.0e-14,
        dense_output=True,
    )
    assert solution.success

    phi_dot = -0.7

    def evaluate(time):
        state = solution.sol(time)
        mass_dot = mass_squared_dot(time)
        return adiabatically_subtracted_stress_tensor_finite_band(
            k,
            state[:mode_count],
            state[mode_count:],
            scale_factor_derivatives=(1.0, 0.0, 0.0, 0.0, 0.0),
            effective_mass_squared_derivatives=(
                mass_squared(time), mass_dot, 0.1, 0.0, 0.0
            ),
            effective_mass_squared_phi_derivative_GeV=mass_dot / phi_dot,
            phi_dot_GeV2=phi_dot,
            curvature_coupling=0.0,
            wronskian_tolerance=1.0e-8,
        )

    step = 2.0e-4
    plus = evaluate(step)
    minus = evaluate(-step)
    center = evaluate(0.0)
    rho_dot = (
        plus["rho_subtracted_finite_band_GeV4"]
        - minus["rho_subtracted_finite_band_GeV4"]
    ) / (2.0 * step)
    transfer = center["external_mass_energy_transfer_source_order0_to4_GeV5"]
    scale = max(abs(rho_dot), abs(transfer), 1.0e-30)
    assert abs(rho_dot - transfer) / scale < 2.0e-5


def test_finite_band_phi_source_derivation_is_line_broken_in_manuscript():
    from pathlib import Path

    manuscript = Path("main.tex").read_text(encoding="utf-8")
    start = manuscript.index("When the external mass is a function of the homogeneous PTUM field")
    end = manuscript.index("The implementation remains deliberately finite-band", start)
    derivation = manuscript[start:end]
    assert r"\begin{align}" in derivation
    assert r"Q_\psi^0" in derivation
    assert r"Q_\Phi^0" in derivation
    assert r"\dot M^2" in derivation
    assert derivation.count(r"\\") >= 2


def test_finite_band_momentum_convergence_matches_minkowski_squeezed_state_reference():
    from ptum_adiabatic_band_audit import run_minkowski_squeezed_band_audit

    report = run_minkowski_squeezed_band_audit()
    assert report["passed"]
    assert report["subtraction"]["vacuum_piece_removed"]
    assert report["subtraction"]["particle_spectrum_preserved"]
    for family in report["families"].values():
        assert family["passed"]
        assert max(family["finest_relative_errors"].values()) < 2.0e-7
        assert family["finest_wronskian_error"] < 1.0e-12
        assert all(row["finite_band_only"] for row in family["rows"])
        assert not any(row["renormalized_stress_tensor_claimed"] for row in family["rows"])
    assert report["scope"]["infrared_and_ultraviolet_extensions_compared"]
    assert report["scope"]["free_field_control_only"]
    assert report["scope"]["physical_PTUM_prediction"] is False
    json.dumps(report, allow_nan=False)


def test_finite_band_minkowski_audit_keeps_the_exact_particle_spectrum():
    from ptum_adiabatic_band_audit import (
        MASS_SQUARED_GEV2,
        _squeezed_minkowski_modes,
    )

    k = np.asarray([0.4, 1.2, 2.5])
    modes, derivatives = _squeezed_minkowski_modes(k)
    wronskian = modes * np.conjugate(derivatives) - derivatives * np.conjugate(modes)
    assert wronskian == pytest.approx(1.0j, rel=0.0, abs=2.0e-15)

    beta_squared = 0.25**2 * np.exp(-2.0 * k / 0.8)
    omega = np.sqrt(k**2 + MASS_SQUARED_GEV2)
    bare_rho = 0.5 * (
        np.abs(derivatives)**2 + omega**2 * np.abs(modes)**2
    )
    vacuum_rho = 0.5 * omega
    assert bare_rho - vacuum_rho == pytest.approx(omega * beta_squared, rel=2.0e-14)

    bare_pressure = 0.5 * (
        np.abs(derivatives)**2
        - (k**2 / 3.0 + MASS_SQUARED_GEV2) * np.abs(modes)**2
    )
    vacuum_pressure = k**2 / (6.0 * omega)
    assert bare_pressure - vacuum_pressure == pytest.approx(
        k**2 * beta_squared / (3.0 * omega), rel=2.0e-14
    )


def test_class_cobaya_archive_audit_inventory_classifies_reproduction_inputs(tmp_path):
    import zipfile

    from ptum_class_cobaya_archive_audit import audit_archive

    archive_path = tmp_path / "synthetic_ptum.zip"
    class_commit = "0123456789abcdef0123456789abcdef01234567"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "CLASS/patches/ptum.patch",
            "diff --git a/classy/background.c b/classy/background.c\n"
            "--- a/classy/background.c\n+++ b/classy/background.c\n"
            "@@ -1 +1 @@\n",
        )
        archive.writestr(
            "CLASS_COMMIT.txt",
            f"CLASS_COMMIT={class_commit}\n",
        )
        archive.writestr(
            "cobaya/run.yaml",
            "theory:\n  classy:\nlikelihood:\n  planck_2018_highl_plik.TTTEEE: null\n"
            "sampler:\n  mcmc: null\n",
        )
        archive.writestr("requirements.txt", "cobaya==3.5.0\nclassy==3.2.1.0\n")
        archive.writestr("chains/run_chain_1.txt", "0.1 0.2\n")
        archive.writestr("highlights.txt", "A short manuscript highlights file, not likelihood data.\n")
        archive.writestr("data/planck_plik.fits", b"SYNTHETIC-LIKELIHOOD-DATA")

    report = audit_archive(archive_path)
    assert report["archive_valid"]
    assert report["crc_test_passed"]
    assert report["candidate_groups"]["valid_class_patch_candidates"]
    assert report["candidate_groups"]["complete_cobaya_yaml_candidates"]
    assert report["candidate_groups"]["pinned_dependency_locks"]
    assert report["candidate_groups"]["chain_candidates"]
    assert report["candidate_groups"]["likelihood_data_candidates"]
    assert all(item["path"] != "highlights.txt" for item in report["candidate_groups"]["likelihood_data_candidates"])
    assert report["candidate_groups"]["raw_data_candidates"]
    assert report["commit_hash_evidence"][0]["hashes"] == [class_commit]
    assert report["reproduction_checklist"]["candidate_input_categories_present"]
    assert report["reproduction_checklist"]["independent_reproduction_verified"] is False
    assert report["scope"]["patch_applied"] is False
    assert report["scope"]["cobaya_executed"] is False
    assert report["scope"]["posterior_independently_reproduced"] is False
    json.dumps(report, allow_nan=False)


def test_class_cobaya_archive_audit_fails_closed_on_invalid_zip(tmp_path):
    from ptum_class_cobaya_archive_audit import audit_archive

    archive_path = tmp_path / "not_a_zip.zip"
    archive_path.write_bytes(b"not a zip archive")
    report = audit_archive(archive_path)
    assert not report["archive_valid"]
    assert not report["crc_test_passed"]
    assert not report["reproduction_checklist"]["candidate_input_categories_present"]
    assert report["reproduction_checklist"]["independent_reproduction_verified"] is False

def test_ptum_scalar_heat_kernel_a2_field_derivatives_match_finite_differences():
    from ptum_renormalization import (
        ptum_scalar_heat_kernel_a2,
        ptum_scalar_heat_kernel_a2_field_derivatives,
    )

    params = PTUMParameters(V0=1.0e56)
    hubble_scale = 1.0e10
    curvature = 12.0 * hubble_scale**2
    riemann_squared = 24.0 * hubble_scale**4
    ricci_tensor_squared = 36.0 * hubble_scale**4
    xi_phi = 0.03
    xi_psi = 0.17
    cases = (
        (0.80 * params.Phi_c, 0.35 * params.psi_0),
        (1.20 * params.Phi_c, -0.20 * params.psi_0),
        (0.50 * params.Phi_c, 0.60 * params.psi_0),
    )

    def coefficient(phi, psi):
        return ptum_scalar_heat_kernel_a2(
            phi,
            psi,
            params,
            xi_phi=xi_phi,
            xi_psi=xi_psi,
            ricci_scalar_gev2=curvature,
            riemann_squared_gev4=riemann_squared,
            ricci_tensor_squared_gev4=ricci_tensor_squared,
        )["a2_bulk_GeV4"]

    for phi, psi in cases:
        result = ptum_scalar_heat_kernel_a2_field_derivatives(
            phi,
            psi,
            params,
            xi_phi=xi_phi,
            xi_psi=xi_psi,
            ricci_scalar_gev2=curvature,
            riemann_squared_gev4=riemann_squared,
            ricci_tensor_squared_gev4=ricci_tensor_squared,
        )
        h_phi = 1.0e-5 * M_PL
        h_psi = 1.0e-5 * params.psi_0
        finite_difference_phi = (
            coefficient(phi + h_phi, psi) - coefficient(phi - h_phi, psi)
        ) / (2.0 * h_phi)
        finite_difference_psi = (
            coefficient(phi, psi + h_psi) - coefficient(phi, psi - h_psi)
        ) / (2.0 * h_psi)

        assert result["matrix_expansion_relative_residual_Phi"] < 5.0e-12
        assert result["matrix_expansion_relative_residual_psi"] < 5.0e-12
        assert result["d_a2_dPhi_GeV3"] == pytest.approx(
            finite_difference_phi, rel=2.0e-6, abs=1.0e-280
        )
        assert result["d_a2_dpsi_GeV3"] == pytest.approx(
            finite_difference_psi, rel=2.0e-6, abs=1.0e-280
        )
        assert result["field_derivative_mass_dimension"] == 3
        assert result["a2_mass_dimension"] == 4
        assert result["derivative_at_fixed_metric"] is True
        assert result["assumptions"]["counterterm_sign_selected"] is False
        assert result["assumptions"]["physical_PTUM_prediction"] is False


def test_ptum_scalar_heat_kernel_a2_field_derivatives_respect_real_psi_z2():
    from ptum_renormalization import (
        ptum_scalar_heat_kernel_a2,
        ptum_scalar_heat_kernel_a2_field_derivatives,
    )

    params = PTUMParameters(V0=1.0e56)
    phi = 0.73 * params.Phi_c
    psi = 0.41 * params.psi_0
    curvature = 8.0e20
    common = dict(
        xi_phi=0.02,
        xi_psi=0.11,
        ricci_scalar_gev2=curvature,
        riemann_squared_gev4=2.0e41,
        ricci_tensor_squared_gev4=3.0e41,
    )
    positive = ptum_scalar_heat_kernel_a2_field_derivatives(
        phi, psi, params, **common
    )
    negative = ptum_scalar_heat_kernel_a2_field_derivatives(
        phi, -psi, params, **common
    )
    at_origin = ptum_scalar_heat_kernel_a2_field_derivatives(
        phi, 0.0, params, **common
    )
    coefficient_positive = ptum_scalar_heat_kernel_a2(
        phi, psi, params, **common
    )["a2_bulk_GeV4"]
    coefficient_negative = ptum_scalar_heat_kernel_a2(
        phi, -psi, params, **common
    )["a2_bulk_GeV4"]

    assert coefficient_positive == pytest.approx(
        coefficient_negative, rel=2.0e-14
    )
    assert positive["d_a2_dPhi_GeV3"] == pytest.approx(
        negative["d_a2_dPhi_GeV3"], rel=2.0e-14
    )
    assert positive["d_a2_dpsi_GeV3"] == pytest.approx(
        -negative["d_a2_dpsi_GeV3"], rel=2.0e-14
    )
    assert at_origin["d_a2_dpsi_GeV3"] == 0.0


def test_ptum_scalar_heat_kernel_a2_field_derivatives_reject_nonfinite_inputs():
    from ptum_renormalization import ptum_scalar_heat_kernel_a2_field_derivatives

    params = PTUMParameters(V0=1.0e56)
    common = dict(
        xi_phi=0.0,
        xi_psi=0.0,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    with pytest.raises(ValueError, match="Phi must be a finite real scalar"):
        ptum_scalar_heat_kernel_a2_field_derivatives(
            True, 0.0, params, **common
        )
    with pytest.raises(ValueError, match="ricci_scalar_gev2"):
        ptum_scalar_heat_kernel_a2_field_derivatives(
            params.Phi_c, 0.0, params, **{**common, "ricci_scalar_gev2": np.nan}
        )

def test_ptum_scalar_potential_one_loop_beta_matches_polynomial_control_limit():
    from ptum_renormalization import (
        ptum_scalar_potential_one_loop_beta,
        scalar_quartic_one_loop_rg_beta_functions,
    )

    # lambda_phi=0 removes the plateau self-potential and leaves the exact
    # polynomial (Phi,psi) control potential used by the RG beta oracle.
    params = PTUMParameters(V0=1.0e56, lambda_phi=0.0)
    mixed = params.alpha * params.m_psi**2 / params.E_th**2
    polynomial = scalar_quartic_one_loop_rg_beta_functions(
        m_phi_squared_gev2=0.0,
        m_psi_squared_gev2=-params.m_psi**2,
        lambda_phi4=0.0,
        lambda_psi4=params.lambda_psi,
        mixed_coupling=mixed,
        xi_phi=1.0 / 6.0,
        xi_psi=1.0 / 6.0,
    )
    beta = polynomial["beta_coefficients"]

    for phi, psi in (
        (0.30 * params.Phi_c, 0.40 * params.psi_0),
        (1.20 * params.Phi_c, -0.20 * params.psi_0),
    ):
        result = ptum_scalar_potential_one_loop_beta(phi, psi, params)
        reconstructed = (
            beta["rho_vacuum_Euclidean_GeV4"]
            + 0.5 * beta["m_phi_squared_GeV2"] * phi**2
            + 0.5 * beta["m_psi_squared_GeV2"] * psi**2
            + 0.25 * beta["lambda_phi4"] * phi**4
            + 0.25 * beta["lambda_psi4"] * psi**4
            + 0.5 * beta["mixed_coupling"] * phi**2 * psi**2
        )
        assert result["beta_V_scalar_one_loop_GeV4"] == pytest.approx(
            reconstructed, rel=3.0e-13
        )
        assert result["trace_identity_relative_residual"] < 5.0e-13
        assert result["assumptions"]["rg_flow_integrated"] is False
        assert result["assumptions"]["physical_PTUM_prediction"] is False


def test_ptum_scalar_potential_one_loop_beta_and_gradients_match_finite_differences():
    from ptum_renormalization import ptum_scalar_potential_one_loop_beta

    params = PTUMParameters(V0=1.0e56)
    cases = (
        (0.80 * params.Phi_c, 0.35 * params.psi_0),
        (1.20 * params.Phi_c, -0.20 * params.psi_0),
        (0.50 * params.Phi_c, 0.60 * params.psi_0),
    )
    for phi, psi in cases:
        result = ptum_scalar_potential_one_loop_beta(phi, psi, params)
        h_phi = 1.0e-5 * M_PL
        h_psi = 1.0e-5 * params.psi_0
        finite_difference_phi = (
            ptum_scalar_potential_one_loop_beta(phi + h_phi, psi, params)[
                "beta_V_scalar_one_loop_GeV4"
            ]
            - ptum_scalar_potential_one_loop_beta(phi - h_phi, psi, params)[
                "beta_V_scalar_one_loop_GeV4"
            ]
        ) / (2.0 * h_phi)
        finite_difference_psi = (
            ptum_scalar_potential_one_loop_beta(phi, psi + h_psi, params)[
                "beta_V_scalar_one_loop_GeV4"
            ]
            - ptum_scalar_potential_one_loop_beta(phi, psi - h_psi, params)[
                "beta_V_scalar_one_loop_GeV4"
            ]
        ) / (2.0 * h_psi)

        assert result["beta_V_scalar_one_loop_GeV4"] >= 0.0
        assert result["d_beta_V_dPhi_scalar_one_loop_GeV3"] == pytest.approx(
            finite_difference_phi, rel=2.0e-6, abs=1.0e-280
        )
        assert result["d_beta_V_dpsi_scalar_one_loop_GeV3"] == pytest.approx(
            finite_difference_psi, rel=2.0e-6, abs=1.0e-280
        )
        assert result["assumptions"]["scalar_loops_only"] is True
        assert result["assumptions"]["curvature_beta_functions_included"] is False
        assert result["assumptions"]["finite_renormalization_conditions_selected"] is False


def test_ptum_scalar_heat_kernel_total_derivative_matches_local_current_divergence():
    from ptum_renormalization import (
        ptum_scalar_heat_kernel_a2_total_derivative,
        ptum_scalar_hessian,
    )

    params = PTUMParameters(V0=1.0e56)
    phi0 = 0.80 * params.Phi_c
    psi0 = 0.35 * params.psi_0
    scale = params.m_psi
    metric = np.diag([2.0, 0.5, 1.5, 1.0])
    inverse_metric = np.linalg.inv(metric)

    gx, gy = 0.07 * M_PL, -0.03 * M_PL
    bx, by = 0.02 * M_PL, -0.01 * M_PL
    hx, hy = 0.04 * psi0, -0.02 * psi0
    cx, cy = 0.03 * psi0, 0.01 * psi0
    rx, ry = 0.30 * params.m_psi**2, -0.10 * params.m_psi**2
    rxx, ryy = 0.20 * params.m_psi**2, 0.03 * params.m_psi**2
    xi_phi, xi_psi = 0.0, 0.25

    def evaluate(y, z):
        phi = phi0 + gx*y + gy*z + 0.5*(bx*y*y + by*z*z)
        psi = psi0 + hx*y + hy*z + 0.5*(cx*y*y + cy*z*z)
        grad_phi = scale * np.array([gx + bx*y, gy + by*z, 0.0, 0.0])
        grad_psi = scale * np.array([hx + cx*y, hy + cy*z, 0.0, 0.0])
        grad_ricci = scale * np.array(
            [rx + rxx*y, ry + ryy*z, 0.0, 0.0]
        )
        box_phi = scale**2 * (
            inverse_metric[0, 0]*bx + inverse_metric[1, 1]*by
        )
        box_psi = scale**2 * (
            inverse_metric[0, 0]*cx + inverse_metric[1, 1]*cy
        )
        box_ricci = scale**2 * (
            inverse_metric[0, 0]*rxx + inverse_metric[1, 1]*ryy
        )
        return ptum_scalar_heat_kernel_a2_total_derivative(
            phi,
            psi,
            params,
            xi_phi=xi_phi,
            xi_psi=xi_psi,
            metric_euclidean=metric,
            grad_phi_covector_euclidean_gev2=grad_phi,
            grad_psi_covector_euclidean_gev2=grad_psi,
            grad_ricci_scalar_covector_euclidean_gev3=grad_ricci,
            box_phi_gev3=box_phi,
            box_psi_gev3=box_psi,
            box_ricci_scalar_gev4=box_ricci,
        )

    def trace_hessian(y, z):
        phi = phi0 + gx*y + gy*z + 0.5*(bx*y*y + by*z*z)
        psi = psi0 + hx*y + hy*z + 0.5*(cx*y*y + cy*z*z)
        return float(np.trace(ptum_scalar_hessian(phi, psi, params)))

    origin = evaluate(0.0, 0.0)
    h = 1.0e-3
    f0 = trace_hessian(0.0, 0.0)
    d2_y = (
        trace_hessian(h, 0.0) + trace_hessian(-h, 0.0) - 2.0*f0
    ) / h**2
    d2_z = (
        trace_hessian(0.0, h) + trace_hessian(0.0, -h) - 2.0*f0
    ) / h**2
    box_trace_fd = scale**2 * (
        inverse_metric[0, 0]*d2_y + inverse_metric[1, 1]*d2_z
    )
    assert origin["box_trace_hessian_GeV4"] == pytest.approx(
        box_trace_fd, rel=2.0e-7
    )

    j0_plus = evaluate(h, 0.0)[
        "total_derivative_current_contravariant_GeV3"
    ][0]
    j0_minus = evaluate(-h, 0.0)[
        "total_derivative_current_contravariant_GeV3"
    ][0]
    j1_plus = evaluate(0.0, h)[
        "total_derivative_current_contravariant_GeV3"
    ][1]
    j1_minus = evaluate(0.0, -h)[
        "total_derivative_current_contravariant_GeV3"
    ][1]
    divergence_fd = scale * (
        (j0_plus - j0_minus)/(2.0*h)
        + (j1_plus - j1_minus)/(2.0*h)
    )
    assert origin["a2_total_derivative_GeV4"] == pytest.approx(
        divergence_fd, rel=2.0e-7
    )
    assert origin["assumptions"]["boundary_flux_current_returned"] is True
    assert origin["assumptions"]["boundary_integral_evaluated"] is False
    assert origin["assumptions"]["physical_prediction"] is False


def test_ptum_scalar_heat_kernel_total_derivative_conformal_curvature_limit():
    from ptum_renormalization import ptum_scalar_heat_kernel_a2_total_derivative

    params = PTUMParameters(V0=1.0e56)
    box_ricci = 3.0e40
    zeros = np.zeros(4)
    result = ptum_scalar_heat_kernel_a2_total_derivative(
        1.1 * params.Phi_c,
        0.0,
        params,
        xi_phi=1.0/6.0,
        xi_psi=1.0/6.0,
        metric_euclidean=np.eye(4),
        grad_phi_covector_euclidean_gev2=zeros,
        grad_psi_covector_euclidean_gev2=zeros,
        grad_ricci_scalar_covector_euclidean_gev3=zeros,
        box_phi_gev3=0.0,
        box_psi_gev3=0.0,
        box_ricci_scalar_gev4=box_ricci,
    )
    assert result["ricci_box_coefficient"] == pytest.approx(1.0/90.0)
    assert result["a2_total_derivative_GeV4"] == pytest.approx(
        box_ricci / 90.0
    )
    assert result["box_trace_hessian_GeV4"] == pytest.approx(0.0)


def test_ptum_scalar_heat_kernel_total_derivative_rejects_invalid_geometry_and_jets():
    from ptum_renormalization import ptum_scalar_heat_kernel_a2_total_derivative

    params = PTUMParameters(V0=1.0e56)
    zeros = np.zeros(4)
    common = dict(
        xi_phi=0.0,
        xi_psi=0.0,
        metric_euclidean=np.eye(4),
        grad_phi_covector_euclidean_gev2=zeros,
        grad_psi_covector_euclidean_gev2=zeros,
        grad_ricci_scalar_covector_euclidean_gev3=zeros,
        box_phi_gev3=0.0,
        box_psi_gev3=0.0,
        box_ricci_scalar_gev4=0.0,
    )
    with pytest.raises(ValueError, match="positive definite"):
        ptum_scalar_heat_kernel_a2_total_derivative(
            params.Phi_c, 0.0, params,
            **{**common, "metric_euclidean": np.diag([1.0, 1.0, 1.0, -1.0])}
        )
    with pytest.raises(ValueError, match="finite four-vector"):
        ptum_scalar_heat_kernel_a2_total_derivative(
            params.Phi_c, 0.0, params,
            **{**common, "grad_phi_covector_euclidean_gev2": np.zeros(3)}
        )
    with pytest.raises(ValueError, match="box_psi_gev3"):
        ptum_scalar_heat_kernel_a2_total_derivative(
            params.Phi_c, 0.0, params,
            **{**common, "box_psi_gev3": np.nan}
        )


def test_tracked_ptum_zip_archive_inventory_is_pinned_and_contains_no_class_cobaya_inputs():
    from pathlib import Path
    from ptum_class_cobaya_archive_audit import audit_archive

    # zip-test-skip-v1
    if not Path("PTUM.zip").exists():
        pytest.skip(
            "PTUM.zip is not in the tracked tree of this "
            "branch (history only); the pinned archive "
            "inventory cannot be re-run without the file"
        )
    report = audit_archive(Path("PTUM.zip"))
    assert report["archive_valid"] is True
    assert report["crc_test_passed"] is True
    assert report["archive_size_bytes"] == 6_248_335
    assert report["archive_sha256"] == (
        "d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac"
    )
    assert report["entry_count"] == 38
    assert report["candidate_groups"]
    assert all(not candidates for candidates in report["candidate_groups"].values())
    assert report["commit_hash_evidence"] == []
    assert report["reproduction_checklist"]["candidate_input_categories_present"] is False
    assert report["reproduction_checklist"]["independent_reproduction_verified"] is False
    assert report["scope"] == {
        "inventory_only": True,
        "patch_applied": False,
        "class_built": False,
        "cobaya_executed": False,
        "posterior_independently_reproduced": False,
    }


def test_ptum_scalar_curved_one_loop_beta_decomposition_and_flat_limit():
    from ptum_renormalization import (
        ptum_scalar_curved_one_loop_beta,
        ptum_scalar_potential_one_loop_beta,
    )

    params = PTUMParameters(V0=1.0e56)
    phi = 0.82 * params.Phi_c
    psi = 0.30 * params.psi_0
    xi_phi, xi_psi = 0.0, 0.25
    curved = ptum_scalar_curved_one_loop_beta(
        phi,
        psi,
        params,
        xi_phi=xi_phi,
        xi_psi=xi_psi,
        ricci_scalar_gev2=1.7e26,
        riemann_squared_gev4=3.2e52,
        ricci_tensor_squared_gev4=1.1e52,
    )
    reconstructed = (
        curved["beta_flat_potential_GeV4"]
        + curved["beta_R_term_GeV4"]
        + curved["beta_R2_term_GeV4"]
        + curved["beta_geometric_curvature_squared_GeV4"]
    )
    assert curved["beta_curved_scalar_one_loop_GeV4"] == pytest.approx(
        reconstructed, rel=5.0e-13
    )
    assert curved["decomposition_relative_residual"] < 5.0e-13

    flat = ptum_scalar_curved_one_loop_beta(
        phi,
        psi,
        params,
        xi_phi=xi_phi,
        xi_psi=xi_psi,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    existing_flat = ptum_scalar_potential_one_loop_beta(phi, psi, params)
    assert flat["beta_curved_scalar_one_loop_GeV4"] == pytest.approx(
        existing_flat["beta_V_scalar_one_loop_GeV4"], rel=5.0e-13
    )
    assert flat["beta_R_term_GeV4"] == pytest.approx(0.0)
    assert flat["beta_R2_term_GeV4"] == pytest.approx(0.0)
    assert flat["beta_geometric_curvature_squared_GeV4"] == pytest.approx(0.0)


def test_ptum_scalar_curved_one_loop_beta_R_coefficient_gradients_match_finite_differences():
    from ptum_renormalization import ptum_scalar_curved_one_loop_beta

    params = PTUMParameters(V0=1.0e56)
    phi = 0.79 * params.Phi_c
    psi = 0.33 * params.psi_0
    xi_phi, xi_psi = 0.03, 0.29

    def evaluate(p, s):
        return ptum_scalar_curved_one_loop_beta(
            p,
            s,
            params,
            xi_phi=xi_phi,
            xi_psi=xi_psi,
            ricci_scalar_gev2=1.0e25,
            riemann_squared_gev4=2.0e50,
            ricci_tensor_squared_gev4=0.7e50,
        )

    result = evaluate(phi, psi)
    h_phi = 1.0e-5 * M_PL
    h_psi = 1.0e-5 * params.psi_0
    fd_phi = (
        evaluate(phi + h_phi, psi)["beta_R_coefficient_GeV2"]
        - evaluate(phi - h_phi, psi)["beta_R_coefficient_GeV2"]
    ) / (2.0 * h_phi)
    fd_psi = (
        evaluate(phi, psi + h_psi)["beta_R_coefficient_GeV2"]
        - evaluate(phi, psi - h_psi)["beta_R_coefficient_GeV2"]
    ) / (2.0 * h_psi)
    fd_total_phi = (
        evaluate(phi + h_phi, psi)["beta_curved_scalar_one_loop_GeV4"]
        - evaluate(phi - h_phi, psi)["beta_curved_scalar_one_loop_GeV4"]
    ) / (2.0 * h_phi)
    fd_total_psi = (
        evaluate(phi, psi + h_psi)["beta_curved_scalar_one_loop_GeV4"]
        - evaluate(phi, psi - h_psi)["beta_curved_scalar_one_loop_GeV4"]
    ) / (2.0 * h_psi)

    assert result["d_beta_R_coefficient_dPhi_GeV1"] == pytest.approx(
        fd_phi, rel=2.0e-6, abs=1.0e-280
    )
    assert result["d_beta_R_coefficient_dpsi_GeV1"] == pytest.approx(
        fd_psi, rel=2.0e-6, abs=1.0e-280
    )
    assert result["d_beta_curved_dPhi_GeV3"] == pytest.approx(
        fd_total_phi, rel=2.0e-6, abs=1.0e-280
    )
    assert result["d_beta_curved_dpsi_GeV3"] == pytest.approx(
        fd_total_psi, rel=2.0e-6, abs=1.0e-280
    )


def test_ptum_scalar_curved_one_loop_beta_conformal_curvature_limit():
    from ptum_renormalization import ptum_scalar_curved_one_loop_beta

    params = PTUMParameters(V0=1.0e56)
    result = ptum_scalar_curved_one_loop_beta(
        1.1 * params.Phi_c,
        0.0,
        params,
        xi_phi=1.0/6.0,
        xi_psi=1.0/6.0,
        ricci_scalar_gev2=2.0e25,
        riemann_squared_gev4=3.0e50,
        ricci_tensor_squared_gev4=1.0e50,
    )
    assert result["beta_R_coefficient_GeV2"] == pytest.approx(0.0)
    assert result["beta_R2_coefficient_dimensionless"] == pytest.approx(0.0)
    assert result["beta_curved_scalar_one_loop_GeV4"] == pytest.approx(
        result["beta_flat_potential_GeV4"]
        + result["beta_geometric_curvature_squared_GeV4"],
        rel=5.0e-13,
    )


def test_ptum_scalar_curved_one_loop_beta_rejects_nonfinite_curvature_inputs():
    from ptum_renormalization import ptum_scalar_curved_one_loop_beta

    params = PTUMParameters(V0=1.0e56)
    common = dict(
        xi_phi=0.0,
        xi_psi=0.0,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    with pytest.raises(ValueError, match="ricci_scalar_gev2"):
        ptum_scalar_curved_one_loop_beta(
            params.Phi_c, 0.0, params,
            **{**common, "ricci_scalar_gev2": np.nan}
        )
    with pytest.raises(ValueError, match="xi_phi"):
        ptum_scalar_curved_one_loop_beta(
            params.Phi_c, 0.0, params,
            **{**common, "xi_phi": np.nan}
        )


def test_waterfall_prethreshold_audit_separates_physical_and_canonical_stability():
    from ptum_waterfall_modes import audit_prethreshold_mode_stability

    tau = np.linspace(0.0, 2.0, 201)
    hubble_value = 0.05
    scale_factor = np.exp(hubble_value * tau)
    mass_squared = 4.0 - 5.0 * tau
    background = {
        "tau": tau,
        "scale_factor": scale_factor,
        "hubble_over_mu": np.full_like(tau, hubble_value),
        "effective_mass_sq_over_mu2": mass_squared,
        "threshold_crossing_tau": 0.8,
    }

    result = audit_prethreshold_mode_stability(
        background, [0.05, 10.0],
        max_initial_adiabaticity=0.1,
        max_prethreshold_adiabaticity=0.01,
    )

    assert result["effective_mass_squared_positive_prethreshold"] is True
    assert result["all_modes_in_supplied_band_physically_stable_prethreshold"] is True
    assert result["all_modes_in_supplied_band_physical_frequency_positive_prethreshold"] is True
    assert result["minimum_k_over_mu_for_positive_canonical_frequency_on_sampled_prehistory"] > 0.05
    low_k, high_k = result["modes"]
    assert low_k["canonical_frequency_positive_prethreshold"] is False
    assert low_k["initial_canonical_frequency_squared_over_mu2"] > 0.0
    assert low_k["initial_first_order_wkb_valid"] is False
    assert high_k["canonical_frequency_positive_prethreshold"] is True
    assert high_k["initial_first_order_wkb_valid"] is True
    assert high_k["maximum_first_order_adiabaticity_prethreshold"] < 0.01
    assert result["max_prethreshold_adiabaticity"] == pytest.approx(0.01)
    assert result["finite_k_band_only"] is True
    assert result["continuum_all_k_stability_claimed"] is False


def test_waterfall_prethreshold_audit_does_not_hide_an_early_tachyonic_mass_with_large_k():
    from ptum_waterfall_modes import audit_prethreshold_mode_stability

    tau = np.linspace(0.0, 2.0, 201)
    background = {
        "tau": tau,
        "scale_factor": np.exp(0.02 * tau),
        "hubble_over_mu": np.full_like(tau, 0.02),
        "effective_mass_sq_over_mu2": np.where(tau < 1.0, -0.1, -1.0),
        "threshold_crossing_tau": 1.0,
    }
    result = audit_prethreshold_mode_stability(background, [10.0])

    assert result["effective_mass_squared_positive_prethreshold"] is False
    assert result["modes"][0]["physical_frequency_positive_prethreshold"] is True
    assert result["all_modes_in_supplied_band_physically_stable_prethreshold"] is False


def test_waterfall_prethreshold_audit_rejects_invalid_band_and_crossing():
    from ptum_waterfall_modes import audit_prethreshold_mode_stability

    tau = np.linspace(0.0, 2.0, 21)
    background = {
        "tau": tau,
        "scale_factor": np.exp(0.01 * tau),
        "hubble_over_mu": np.full_like(tau, 0.01),
        "effective_mass_sq_over_mu2": np.where(tau < 1.0, 1.0, -1.0),
        "threshold_crossing_tau": 1.0,
    }
    with pytest.raises(ValueError, match="strictly increasing"):
        audit_prethreshold_mode_stability(background, [1.0, 0.5])
    with pytest.raises(ValueError, match="threshold_crossing_tau"):
        audit_prethreshold_mode_stability(
            {**background, "threshold_crossing_tau": 3.0}, [1.0]
        )

    # A near-threshold start with too few pre-crossing samples must not be
    # silently accepted as an interval-wide sampled WKB audit.
    with pytest.raises(ValueError, match="at least three sampled points"):
        audit_prethreshold_mode_stability(
            {**background, "threshold_crossing_tau": 0.1}, [1.0]
        )


def test_exact_waterfall_background_prethreshold_audit_converges_with_output_grid():
    from ptum_waterfall_modes import (
        build_waterfall_background,
        converge_prethreshold_mode_stability,
    )

    params = PTUMParameters(V0=1.0e64)
    backgrounds = [
        build_waterfall_background(
            params, start_fraction=0.5, t_end_mu=10.0, n_points=n_points
        )
        for n_points in (1001, 2001, 4001)
    ]
    result = converge_prethreshold_mode_stability(
        backgrounds,
        np.geomspace(10.0, 100.0, 4),
        relative_tolerance=2.0e-2,
    )

    assert result["sampled_time_grid_converged"] is True
    assert result["stability_flags_unchanged"] is True
    assert result["prethreshold_sample_counts"][0] < result["prethreshold_sample_counts"][1]
    assert result["prethreshold_sample_counts"][1] < result["prethreshold_sample_counts"][2]
    finest = result["profile_summaries"][-1]
    assert finest["effective_mass_squared_positive_prethreshold"] is True
    assert finest["all_modes_in_supplied_band_physically_stable_prethreshold"] is True
    assert finest["all_modes_in_supplied_band_canonical_frequency_positive_prethreshold"] is True
    assert finest["minimum_k_over_mu"] < 10.0
    assert finest["maximum_hubble_interpolation_consistency_error"] < 5.0e-2
    assert result["continuum_all_k_stability_claimed"] is False
    assert result["quantum_backreaction_included"] is False

def test_prethreshold_mode_grid_convergence_rejects_unordered_profiles():
    from ptum_waterfall_modes import converge_prethreshold_mode_stability

    def profile(n_points):
        tau = np.linspace(0.0, 2.0, n_points)
        return {
            "tau": tau,
            "scale_factor": np.exp(0.01 * tau),
            "hubble_over_mu": np.full_like(tau, 0.01),
            "effective_mass_sq_over_mu2": 2.0 * (1.0 - tau),
            "threshold_crossing_tau": 1.0,
        }

    with pytest.raises(ValueError, match="strictly increasing"):
        converge_prethreshold_mode_stability(
            [profile(401), profile(201)], [10.0, 20.0]
        )
    with pytest.raises(ValueError, match="at least two background resolutions"):
        converge_prethreshold_mode_stability([profile(201)], [10.0, 20.0])

def test_prethreshold_mode_grid_convergence_fails_closed_when_band_has_invalid_wkb_modes():
    from ptum_waterfall_modes import converge_prethreshold_mode_stability

    def profile(n_points):
        tau = np.linspace(0.0, 2.0, n_points)
        return {
            "tau": tau,
            "scale_factor": np.exp(0.05 * tau),
            "hubble_over_mu": np.full_like(tau, 0.05),
            "effective_mass_sq_over_mu2": 4.0 - 5.0 * tau,
            "threshold_crossing_tau": 0.8,
        }

    result = converge_prethreshold_mode_stability(
        [profile(201), profile(401)], [0.05, 10.0]
    )
    assert result["stability_flags_unchanged"] is True
    assert result["profile_summaries"][-1][
        "all_modes_in_supplied_band_canonical_frequency_positive_prethreshold"
    ] is False
    assert result["sampled_time_grid_converged"] is False



def test_twofield_lattice_homogeneous_limit_matches_existing_lattice():
    from ptum_lattice_waterfall import run_lattice_waterfall
    from ptum_twofield_lattice import run_twofield_lattice_waterfall

    params = PTUMParameters(V0=1.0e56)
    mu = params.mu
    phi = 0.99 * params.Phi_c
    phi_dot = -0.005 * mu * params.Phi_c
    psi = 0.03 * params.psi_0
    psi_dot = 0.001 * mu * params.psi_0
    tau = np.linspace(0.0, 0.02, 11)
    shape = (4, 4, 4)

    old = run_lattice_waterfall(
        params,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        psi_initial=np.full(shape, psi),
        psi_dot_initial=np.full(shape, psi_dot),
        box_size_over_mu=8.0,
        tau_span=(float(tau[0]), float(tau[-1])),
        n_output_points=len(tau),
        rtol=1.0e-10,
        atol=1.0e-12,
    )
    new = run_twofield_lattice_waterfall(
        params,
        Phi_initial=np.full(shape, phi),
        Phi_dot_initial=np.full(shape, phi_dot),
        psi_initial=np.full(shape, psi),
        psi_dot_initial=np.full(shape, psi_dot),
        box_size_over_mu=8.0,
        tau_span=(float(tau[0]), float(tau[-1])),
        n_output_points=len(tau),
        rtol=1.0e-10,
        atol=1.0e-12,
    )

    np.testing.assert_allclose(new["Phi"][:, 0, 0, 0], old["Phi"], rtol=2e-8)
    np.testing.assert_allclose(new["Phi_dot"][:, 0, 0, 0], old["Phi_dot"], rtol=2e-8)
    np.testing.assert_allclose(new["psi"][:, 0, 0, 0], old["psi"][:, 0, 0, 0], rtol=2e-8)
    np.testing.assert_allclose(new["psi_dot"][:, 0, 0, 0], old["psi_dot"][:, 0, 0, 0], rtol=2e-8)
    np.testing.assert_allclose(new["H"], old["H"], rtol=2e-8)
    np.testing.assert_allclose(new["rho_total"], old["rho_total"], rtol=2e-8)
    assert new["max_abs_rhs_energy_balance_residual_relative"] < 1.0e-11
    assert new["spatially_inhomogeneous_Phi_evolved"] is True
    assert new["spatially_inhomogeneous_psi_evolved"] is True
    assert new["metric_perturbations_included"] is False
    assert new["quantum_vacuum_seeded"] is False


def test_twofield_lattice_discrete_energy_balance_with_both_fields_inhomogeneous():
    from ptum_twofield_lattice import run_twofield_lattice_waterfall

    params = PTUMParameters(V0=1.0e56)
    n = 4
    coordinate = np.arange(n, dtype=float)
    phase = 2.0 * np.pi * coordinate / n
    x_mode = np.cos(phase)
    y_mode = np.cos(phase + 0.23)
    z_mode = np.sin(phase + 0.19)
    phi = np.broadcast_to(
        0.99 * params.Phi_c + 1.0e-4 * params.Phi_c * x_mode[:, None, None],
        (n, n, n),
    ).copy()
    phi_dot = np.broadcast_to(
        -0.005 * params.mu * params.Phi_c + 1.0e-5 * params.mu * params.Phi_c * z_mode[:, None, None],
        (n, n, n),
    ).copy()
    psi = np.broadcast_to(
        params.psi_0 * (0.03 * x_mode[:, None, None] + 0.01 * y_mode[None, :, None]),
        (n, n, n),
    ).copy()
    psi_dot = np.broadcast_to(
        0.001 * params.mu * params.psi_0 * z_mode[None, None, :],
        (n, n, n),
    ).copy()

    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        psi_initial=psi,
        psi_dot_initial=psi_dot,
        box_size_over_mu=8.0,
        tau_span=(0.0, 0.02),
        n_output_points=11,
        rtol=1.0e-9,
        atol=1.0e-11,
    )

    assert result["success"]
    assert result["spatially_inhomogeneous_Phi_evolved"]
    assert result["spatially_inhomogeneous_psi_evolved"]
    assert result["backreaction_included"]
    assert result["nonlinear_mode_coupling_included"]
    assert result["classical_rescattering_included"]
    assert result["volume_averaged_FRW_source"]
    assert not result["metric_perturbations_included"]
    assert not result["anisotropic_stress_backreaction_included"]
    assert not result["quantum_vacuum_seeded"]
    assert not result["vacuum_renormalized"]
    assert not result["continuum_limit_demonstrated"]
    assert result["time_integrated_energy_conservation_measured"]
    assert not result["time_integrated_energy_conservation_demonstrated"]
    assert np.isfinite(result["integrated_continuity_residual_relative"])
    assert result["integrated_continuity_residual_relative"] < 1.0e-6
    assert np.all(np.isfinite(result["rho_total"]))
    assert np.all(np.isfinite(result["pressure_total"]))
    assert np.all(np.isfinite(result["Phi_gradient_energy_density"]))
    assert np.all(np.isfinite(result["psi_gradient_energy_density"]))
    assert np.max(result["Phi_gradient_energy_density"]) > 0.0
    assert np.max(result["psi_gradient_energy_density"]) > 0.0
    assert np.max(result["Phi_variance"]) > 0.0
    assert np.max(result["psi_variance"]) > 0.0
    assert np.all(np.diff(result["scale_factor"]) > 0.0)
    assert result["max_abs_rhs_energy_balance_residual_relative"] < 1.0e-10


def test_twofield_lattice_rejects_mismatched_nonfinite_and_underresolved_fields():
    from ptum_twofield_lattice import run_twofield_lattice_waterfall

    params = PTUMParameters(V0=1.0e56)
    field = np.full((4, 4, 4), 0.99 * params.Phi_c)
    velocity = np.zeros_like(field)
    psi = np.zeros_like(field)
    with pytest.raises(ValueError, match="identical cubic shapes"):
        run_twofield_lattice_waterfall(
            params,
            Phi_initial=field,
            Phi_dot_initial=velocity,
            psi_initial=np.zeros((6, 6, 6)),
            psi_dot_initial=psi,
            box_size_over_mu=8.0,
            tau_span=(0.0, 0.01),
        )
    bad = field.copy()
    bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        run_twofield_lattice_waterfall(
            params,
            Phi_initial=bad,
            Phi_dot_initial=velocity,
            psi_initial=psi,
            psi_dot_initial=psi,
            box_size_over_mu=8.0,
            tau_span=(0.0, 0.01),
        )
    with pytest.raises(ValueError, match="at least four"):
        run_twofield_lattice_waterfall(
            params,
            Phi_initial=np.ones((3, 3, 3)),
            Phi_dot_initial=np.zeros((3, 3, 3)),
            psi_initial=np.zeros((3, 3, 3)),
            psi_dot_initial=np.zeros((3, 3, 3)),
            box_size_over_mu=8.0,
            tau_span=(0.0, 0.01),
        )


def test_twofield_lattice_smoke_artifact_is_strict_json_and_claim_bounded():
    import json
    from ptum_twofield_lattice_smoke import build_twofield_lattice_smoke_report

    report = build_twofield_lattice_smoke_report()
    json.dumps(report, allow_nan=False)
    assert report["schema"] == "ptum.twofield_classical_lattice_smoke"
    assert report["schema_version"] == 2
    assert report["time_integrated_energy_conservation_measured"] is True
    assert report["integrated_continuity_residual_relative"] < 1.0e-6
    assert report["spatially_inhomogeneous_Phi_evolved"] is True
    assert report["spatially_inhomogeneous_psi_evolved"] is True
    assert report["metric_perturbations_included"] is False
    assert report["quantum_vacuum_seeded"] is False
    assert report["vacuum_renormalized"] is False
    assert report["physical_quantum_prediction"] is False
    assert report["max_abs_rhs_energy_balance_residual_relative"] < 1.0e-10


def test_twofield_lattice_manuscript_states_volume_averaged_classical_scope():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    required = (
        r"\texttt{ptum\_twofield\_lattice.py}",
        r"\label{eq:ptum_twofield_lattice_phi}",
        r"\label{eq:ptum_twofield_lattice_psi}",
        r"\label{eq:ptum_twofield_lattice_friedmann}",
        r"\label{eq:ptum_twofield_lattice_pressure}",
        "Both real fields are spatially inhomogeneous in this extension.",
        "volume-averaged FRW source",
        "metric perturbations are not evolved",
        "classical finite-cutoff calculation",
        "not a renormalized quantum waterfall",
    )
    assert source.count(r"\right.\nonumber\\") >= 2
    for phrase in required:
        assert phrase in source


def test_periodic_planar_domain_wall_area_density_has_correct_physical_scaling():
    from ptum_lattice_waterfall import _wall_area_density_over_mu

    n = 8
    box_length = 8.0
    dx = box_length / n
    one_dimensional = np.where(np.arange(n) < n // 2, -1.0, 1.0)
    field = np.broadcast_to(one_dimensional[:, None, None], (n, n, n)).copy()

    # Periodicity requires two parallel walls in this sign-changing slab.
    assert _wall_area_density_over_mu(field, dx, 1.0) == pytest.approx(
        2.0 / box_length
    )
    assert _wall_area_density_over_mu(field, dx, 2.0) == pytest.approx(
        1.0 / box_length
    )
    field[n // 2, :, :] = 0.0
    assert _wall_area_density_over_mu(field, dx, 1.0) == pytest.approx(
        2.0 / box_length
    )
    assert _wall_area_density_over_mu(np.ones_like(field), dx, 1.0) == 0.0


def test_oblique_planar_domain_wall_area_is_orientation_corrected_and_convergent():
    from ptum_lattice_waterfall import _wall_area_density_over_mu

    box_length = 8.0
    expected = 2.0 * np.sqrt(3.0) / box_length
    errors = []
    for n in (8, 16, 32):
        coordinate = np.arange(n, dtype=float) * box_length / n
        xx, yy, zz = np.meshgrid(
            coordinate, coordinate, coordinate, indexing="ij"
        )
        field = np.sin(2.0 * np.pi * (xx + yy + zz) / box_length)
        measured = _wall_area_density_over_mu(
            field, box_length / n, 1.0
        )
        errors.append(abs(measured - expected) / expected)

    assert errors[1] < errors[0]
    assert errors[2] < errors[1]
    assert errors[2] < 2.0e-5


def test_wall_area_estimator_rejects_invalid_spacing_scale_and_field():
    from ptum_lattice_waterfall import _wall_area_density_over_mu

    field = np.ones((4, 4, 4), dtype=float)
    for spacing in (0.0, -1.0, np.nan, np.inf):
        with pytest.raises(ValueError, match="spacing"):
            _wall_area_density_over_mu(field, spacing, 1.0)
    for scale_factor in (0.0, -1.0, np.nan, np.inf):
        with pytest.raises(ValueError, match="scale factor"):
            _wall_area_density_over_mu(field, 1.0, scale_factor)
    bad = field.copy()
    bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="finite three-dimensional"):
        _wall_area_density_over_mu(bad, 1.0, 1.0)


def test_twofield_lattice_max_step_is_validated_and_reported():
    from ptum_twofield_lattice import run_twofield_lattice_waterfall

    params = PTUMParameters(V0=1.0e56)
    n = 4
    coordinate = np.arange(n, dtype=float)
    mode = np.cos(2.0 * np.pi * coordinate / n)
    phi = np.broadcast_to(
        0.99 * params.Phi_c + 1.0e-5 * params.Phi_c * mode[:, None, None],
        (n, n, n),
    ).copy()
    phi_dot = np.full_like(phi, -0.005 * params.mu * params.Phi_c)
    psi = np.broadcast_to(
        0.01 * params.psi_0 * mode[:, None, None], (n, n, n)
    ).copy()
    psi_dot = np.zeros_like(psi)

    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=phi,
        Phi_dot_initial=phi_dot,
        psi_initial=psi,
        psi_dot_initial=psi_dot,
        box_size_over_mu=8.0,
        tau_span=(0.0, 0.01),
        n_output_points=3,
        max_step=0.002,
        record_internal_steps=True,
    )
    assert result["max_step_over_mu"] == pytest.approx(0.002)
    assert result["record_internal_steps"]
    assert result["accepted_step_count"] >= 1
    assert result["max_accepted_step_over_mu"] <= 0.002 * (1.0 + 1.0e-12)

    for invalid in (0.0, -0.1, np.nan, np.inf, True):
        with pytest.raises(ValueError, match="max_step"):
            run_twofield_lattice_waterfall(
                params,
                Phi_initial=phi,
                Phi_dot_initial=phi_dot,
                psi_initial=psi,
                psi_dot_initial=psi_dot,
                box_size_over_mu=8.0,
                tau_span=(0.0, 0.01),
                n_output_points=3,
                max_step=invalid,
                record_internal_steps=True,
            )


def test_twofield_lattice_convergence_initial_data_repeat_at_fixed_physical_dx():
    from ptum_twofield_lattice_convergence import build_classical_initial_fields

    params = PTUMParameters(V0=1.0e56)
    small = build_classical_initial_fields(
        params, grid_size=8, box_size_over_mu=8.0
    )
    large = build_classical_initial_fields(
        params, grid_size=16, box_size_over_mu=16.0
    )
    for key in ("Phi", "Phi_dot", "psi", "psi_dot"):
        assert np.array_equal(small[key], large[key][:8, :8, :8])

    repeated = build_classical_initial_fields(
        params, grid_size=8, box_size_over_mu=8.0, phase_seed=20261201
    )
    repeated_again = build_classical_initial_fields(
        params, grid_size=8, box_size_over_mu=8.0, phase_seed=20261201
    )
    different = build_classical_initial_fields(
        params, grid_size=8, box_size_over_mu=8.0, phase_seed=20261202
    )
    assert np.array_equal(repeated["psi"], repeated_again["psi"])
    assert not np.array_equal(repeated["psi"], different["psi"])


def test_twofield_lattice_convergence_audit_claims_remain_classical_only():
    from ptum_twofield_lattice_convergence import (
        RELATIVE_CHANGE_THRESHOLD,
        VOLUME_REPLICATION_THRESHOLD,
    )

    assert RELATIVE_CHANGE_THRESHOLD == pytest.approx(0.02)
    assert VOLUME_REPLICATION_THRESHOLD == pytest.approx(1.0e-8)
    from ptum_twofield_lattice_convergence import _observed_power_order
    h0, h1, h2 = 1.0, 2.0 / 3.0, 0.5
    d01, d12 = h0**2 - h1**2, h1**2 - h2**2
    assert _observed_power_order(h0, h1, h2, d01, d12) == pytest.approx(2.0)
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    normalized = " ".join(source.split())
    assert "periodic-volume replication" in normalized
    assert "maximum internal solver step" in normalized
    assert "classical phase-sensitivity ensemble" in normalized
    assert "not a quantum vacuum ensemble" in normalized

def test_spatial_asymptotic_refinement_requires_complete_fine_window():
    from ptum_twofield_lattice_convergence import (
        SPATIAL_FINE_PAIR_COUNT,
        SPATIAL_GRID_SIZES,
        _spatial_asymptotic_refinement_supported,
    )

    assert SPATIAL_GRID_SIZES[-3:] == (128, 160, 192)
    assert SPATIAL_FINE_PAIR_COUNT == 3
    profiles = [{} for _ in SPATIAL_GRID_SIZES]
    comparisons = [
        {"within_declared_threshold": False}
        for _ in range(len(SPATIAL_GRID_SIZES) - SPATIAL_FINE_PAIR_COUNT - 1)
    ] + [
        {"within_declared_threshold": True}
        for _ in range(SPATIAL_FINE_PAIR_COUNT)
    ]
    orders = [{
        "observed_order_from_adjacent_differences": {
            "rho_over_scale": 1.0,
            "wall_area_density_over_mu": 1.5,
        }
    }]
    assert _spatial_asymptotic_refinement_supported(
        profiles,
        comparisons,
        orders,
        expected_profile_count=len(SPATIAL_GRID_SIZES),
    )
    assert not _spatial_asymptotic_refinement_supported(
        profiles[:-1],
        comparisons[:-1],
        orders,
        expected_profile_count=len(SPATIAL_GRID_SIZES),
    )
    assert not _spatial_asymptotic_refinement_supported(
        profiles,
        comparisons[:-1] + [{"within_declared_threshold": False}],
        orders,
        expected_profile_count=len(SPATIAL_GRID_SIZES),
    )
    assert not _spatial_asymptotic_refinement_supported(
        profiles,
        comparisons,
        [{"observed_order_from_adjacent_differences": {"rho_over_scale": 0.0}}],
        expected_profile_count=len(SPATIAL_GRID_SIZES),
    )


def test_twofield_convergence_ladder_requires_complete_expected_profile_count():
    from ptum_twofield_lattice_convergence import _ladder_passes

    profiles = [{}, {}, {}]
    comparisons = [
        {"within_declared_threshold": True},
        {"within_declared_threshold": True},
    ]
    assert _ladder_passes(
        profiles, comparisons, expected_profile_count=3
    )
    assert not _ladder_passes(
        profiles[:-1], comparisons[:-1], expected_profile_count=3
    )
    assert not _ladder_passes(
        profiles, comparisons[:1], expected_profile_count=3
    )
    assert not _ladder_passes(
        profiles,
        comparisons + [{"within_declared_threshold": True}],
        expected_profile_count=3,
    )


def test_solver_tolerance_refinement_requires_an_exercised_adaptive_control():
    from ptum_twofield_lattice_convergence import (
        _solver_tolerance_control_exercised,
    )

    one_step = [
        {"rtol": 1.0e-7, "atol": 1.0e-9, "accepted_step_count": 1, "rhs_evaluations": 17},
        {"rtol": 1.0e-9, "atol": 1.0e-11, "accepted_step_count": 1, "rhs_evaluations": 17},
        {"rtol": 1.0e-11, "atol": 1.0e-13, "accepted_step_count": 1, "rhs_evaluations": 17},
    ]
    exercised = [
        {"rtol": 1.0e-7, "atol": 1.0e-9, "accepted_step_count": 2, "rhs_evaluations": 32},
        {"rtol": 1.0e-9, "atol": 1.0e-11, "accepted_step_count": 3, "rhs_evaluations": 47},
        {"rtol": 1.0e-11, "atol": 1.0e-13, "accepted_step_count": 5, "rhs_evaluations": 77},
    ]
    assert not _solver_tolerance_control_exercised(one_step)
    assert _solver_tolerance_control_exercised(exercised)

def test_manuscript_abstract_remains_compact_for_journal_title_block():
    from pathlib import Path

    source = Path("main.tex").read_text(encoding="utf-8")
    start = source.index(r"\abstract{")
    end = source.index("} % abstract", start)
    abstract = source[start:end]
    normalized = " ".join(abstract.split())
    assert len(abstract) < 2600
    assert "not been independently reproduced" in normalized
    assert "not a first-principles account" in normalized



def test_ptum_action_sector_transfer_pairs_cancel_with_exact_signature_signs():
    from fractions import Fraction
    from ptum_covariant_action import (
        sector_transfer_audit,
        validate_sector_transfer_audit,
    )

    audit = sector_transfer_audit()
    assert validate_sector_transfer_audit()
    assert set(audit["sector_hilbert_tensor_assignments"]) == {
        "Phi", "psi", "DM", "DE", "SM"
    }
    assert audit["interaction_assignment_counts"] == {
        "U_PhiPsi": 1,
        "U_psiH": 1,
        "U_chi_r": 1,
        "U_Y": 1,
    }
    expected = {
        "waterfall_phi_psi": (
            {"psi": Fraction(-1), "Phi": Fraction(1)},
            {"psi": Fraction(1), "Phi": Fraction(-1)},
            ("Phi",),
        ),
        "dark_matter_residual": (
            {"DM": Fraction(-1), "DE": Fraction(1)},
            {"DM": Fraction(1), "DE": Fraction(-1)},
            ("Phi_res",),
        ),
        "dimension_five_yukawa": (
            {"SM": Fraction(-1), "psi": Fraction(1)},
            {"SM": Fraction(1), "psi": Fraction(-1)},
            ("psi",),
        ),
        "higgs_portal": (
            {"psi": Fraction(-1), "SM": Fraction(1)},
            {"psi": Fraction(1), "SM": Fraction(-1)},
            ("H", "H_dagger"),
        ),
    }
    for name, (covariant, homogeneous, derivative_fields) in expected.items():
        item = audit["interaction_transfer_pairs"][name]
        assert item["derivative_fields"] == derivative_fields
        assert item["covariant_sector_coefficients"] == covariant
        assert item["homogeneous_time_coefficients"] == homogeneous
        assert item["interaction_mass_dimension"] == Fraction(4)
        assert item["current_mass_dimension"] == Fraction(5)
        assert item["interaction_dimension_four"]
        assert item["current_dimension_five"]
        assert item["assignment_matches"]
        assert item["field_sectors_match_split"]
        assert item["derivative_fields_complete"]
        assert item["derivative_fields_match_partner"]
        assert item["covariant_pair_sum"] == 0
        assert item["homogeneous_pair_sum"] == 0
        assert item["pairwise_conservation"]
        expected_component_data = {
            "waterfall_phi_psi": {
                "Phi": (Fraction(1), {"Phi": 1, "psi": 2}),
            },
            "dark_matter_residual": {
                "Phi_res": (Fraction(2), {"chi": 2, "Phi_res": 1}),
            },
            "dimension_five_yukawa": {
                "psi": (Fraction(1), {"O_SM": 1}),
            },
            "higgs_portal": {
                "H": (Fraction(1, 2), {"psi": 2, "H_dagger": 1}),
                "H_dagger": (Fraction(1, 2), {"psi": 2, "H": 1}),
            },
        }
        for component in item["current_components"]:
            field = component["derivative_field"]
            derivative_factor, derivative_powers = expected_component_data[name][field]
            assert component["derivative_coefficient_factor"] == derivative_factor
            assert component["derivative_monomial_powers"] == derivative_powers
            assert component["covariant_assigned_sector_coefficient_factor"] == -derivative_factor
            assert component["covariant_partner_sector_coefficient_factor"] == derivative_factor
            assert component["homogeneous_assigned_sector_coefficient_factor"] == derivative_factor
            assert component["homogeneous_partner_sector_coefficient_factor"] == -derivative_factor
            assert component["potential_derivative_mass_dimension"] == Fraction(3)
            assert component["field_gradient_mass_dimension"] == Fraction(2)
            assert component["current_mass_dimension"] == Fraction(5)
    assert audit["ordinary_sm_yukawa_internal_to_sm"]
    assert not audit["dynamic_conservation_demonstrated"]
    assert not audit["quantum_conservation_demonstrated"]


def test_sector_transfer_audit_rejects_dimensionally_inconsistent_higgs_portal(monkeypatch):
    from fractions import Fraction
    import ptum_covariant_action as action

    monkeypatch.setitem(action.ACTION_FIELD_MASS_DIMENSIONS, "H_dagger", Fraction(2))
    assert not action.validate_sector_transfer_audit()
    assert not action.validate_action_registry()


def test_sector_transfer_audit_rejects_double_assigned_interaction(monkeypatch):
    import ptum_covariant_action as action

    monkeypatch.setitem(
        action.SECTOR_HILBERT_TENSOR_ASSIGNMENTS,
        "SM",
        action.SECTOR_HILBERT_TENSOR_ASSIGNMENTS["SM"] + ("U_psiH",),
    )
    assert not action.validate_sector_transfer_audit()


def test_sector_transfer_audit_rejects_missing_complex_higgs_variation(monkeypatch):
    import ptum_covariant_action as action

    monkeypatch.setitem(
        action.ACTION_INTERACTION_REGISTRY["higgs_portal"],
        "derivative_fields",
        ("H",),
    )
    assert not action.validate_sector_transfer_audit()


def test_manuscript_exposes_each_sector_hilbert_tensor_and_transfer_pair():
    from pathlib import Path

    source = " ".join(Path("main.tex").read_text(encoding="utf-8").split())
    for expression in (
        r"T^{\mu\nu}_{\rm DM}",
        r"T^{\mu\nu}_{\rm DE}",
        r"T_\psi^{\mu\nu}",
        r"T_\Phi^{\mu\nu}",
        r"T_{\rm SM}^{\mu\nu}",
        r"Q_{\rm DM}^\nu",
        r"Q_{\rm DE}^\nu",
        r"Q_\psi^\nu",
        r"Q_\Phi^\nu",
        r"Q_{\rm SM}^\nu",
        r"eq:sm_hilbert_tensor",
        r"H^\dagger D^\nu H+(D^\nu H)^\dagger H",
        r"\frac{\mathcal{O}_{\rm SM}}{\Lambda}\nabla^\nu\psi",
        r"-\alpha m_\psi^2 \frac{\Phi}{E_{\rm th}^2} \psi^2 \partial^\nu\Phi",
        r"+\alpha m_\psi^2 \frac{\Phi}{E_{\rm th}^2} \psi^2 \partial^\nu\Phi",
        r"-2g_{\rm DM}\chi^2\Phi_{\rm res}\partial^\nu\Phi_{\rm res}",
        r"+2g_{\rm DM}\chi^2\Phi_{\rm res}\partial^\nu\Phi_{\rm res}",
        r"- \frac{g_{\psi H}}{2}\psi^2",
        r"+ \frac{g_{\psi H}}{2}\psi^2",
        r"-\frac{\mathcal{O}_{\rm SM}}{\Lambda}\nabla^\nu\psi",
    ):
        assert expression in source


