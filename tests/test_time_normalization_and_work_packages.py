import numpy as np
import pytest

from audit.PTUM_ENERGY_DERIVATIVE_RECONSTRUCTION_v1 import (
    run_energy_derivative_reconstruction,
)
from audit.PTUM_FD_RAW_TRACE_BENCHMARK_v4 import (
    run_raw_trace_benchmark,
    total_energy_state_gradient,
)
from audit.PTUM_TIME_NORMALIZATION_AUDIT_v1 import run_time_normalization_audit
from audit.ptum_work_package_verification import (
    audit_adaptive_critical_windows_and_reproducibility,
    audit_two_field_conservation_and_frw,
)
from ptum_dense_output_audit import (
    audit_dense_solution,
    dense_energy_derivative_point,
    sampled_time_normalized_energy_derivative,
)
import ptum_task1_simulation as sim


def test_sampled_time_normalized_energy_derivative_enforces_mu_conversion():
    """Regression test that would fail by ~12 orders of magnitude if dE/dtau
    were compared to physical-time rates without multiplying by mu."""
    mu = 1.410673597967e12
    tau = np.linspace(0.0, 2.0, 2001)
    t = tau / mu
    # Smooth synthetic cubic energy profile E(tau) = E0 - c1*tau - c2*tau^3
    e0 = 1.0e54
    c1 = 2.0e51
    c2 = 3.0e49
    energy = e0 - c1 * tau - c2 * (tau**3)
    exact_dE_dtau = -c1 - 3.0 * c2 * (tau**2)
    exact_dE_dt = mu * exact_dE_dtau

    conv = sampled_time_normalized_energy_derivative(
        energy, tau, mu, stencil_order=4
    )
    assert np.allclose(conv["t_GeV_inv"], t, rtol=1e-15, atol=0.0)
    # FD5 is exact up to floating-point round-off on a cubic polynomial!
    rel_converted = np.max(
        np.abs(conv["dE_dt"][2:-2] - exact_dE_dt[2:-2])
        / np.abs(exact_dE_dt[2:-2])
    )
    rel_unconverted = np.max(
        np.abs(conv["dE_dtau"][2:-2] - exact_dE_dt[2:-2])
        / np.abs(exact_dE_dt[2:-2])
    )
    # FD5 is exact on a cubic polynomial up to floating-point cancellation
    # bounded by (16/12) * eps * E0 / (dtau * c1) ~ 1.48e-10:
    dtau = float(tau[1] - tau[0])
    ulp_bound = 4.0 * np.finfo(float).eps * e0 / (dtau * c1)
    assert rel_converted <= ulp_bound
    assert rel_unconverted > 0.99999999999


def test_run_simulation_retains_dense_solution_when_requested():
    params = sim.PTUMParameters(V0=1.0e56, m_psi=1.0e13, lambda_psi=0.1, E_th=1.0e16)
    ic = sim.create_initial_conditions(
        params, psi_init=1.0e-3 * params.psi_0, phi_offset=0.01 * params.Phi_c
    )
    t_end = 2.0 / params.mu
    t_eval = np.linspace(0.0, t_end, 401)

    default_res = sim.run_simulation(params, ic, (0.0, t_end), t_eval=t_eval)
    assert "_dense_solution" not in default_res

    retained_res = sim.run_simulation(
        params, ic, (0.0, t_end), t_eval=t_eval, retain_dense_solution=True
    )
    assert callable(retained_res.get("_dense_solution"))

    audit = audit_dense_solution(
        retained_res,
        params,
        sim.dimensionless_background_equations,
        max_segments=64,
    )
    assert audit["available"] is True
    for comp in ("Phi", "Phi_dot", "psi", "psi_dot"):
        assert audit["analytic_derivative_vs_rhs"][comp]["symmetric_normalized_rms"] < 1.0e-6


def test_dense_energy_derivative_point_and_42_percent_ic_resolution():
    """Verify that on identical trajectories dense-output and RHS analytic
    energy derivatives match to ~1e-7, while the 42.03% difference comes from
    comparing potential-slow-roll vs Hubble-flow initial fuel velocities."""
    report = run_energy_derivative_reconstruction(n_points=8001, target_tau=4.2175)
    hf = report["branches"]["hubble_flow_scan_ic"]
    sr = report["branches"]["potential_slow_roll_ic"]
    expl = report["cross_branch_discrepancy_explanation"]

    assert hf["dense_vs_rhs_relative"] < 1.0e-6
    assert sr["dense_vs_rhs_relative"] < 1.0e-6
    assert hf["fd5_vs_dense_relative"] < 1.0e-8
    assert sr["fd5_vs_dense_relative"] < 1.0e-8
    assert pytest.approx(
        expl["relative_difference_slow_roll_vs_hubble_flow"], rel=1.0e-3
    ) == 0.42027


def test_raw_trace_fd_tracks_dense_interpolant_polynomial():
    report = run_raw_trace_benchmark(
        n_points=16001,
        target_tau=4.2175,
        tolerances=((1.0e-9, 1.0e-12), (1.0e-12, 1.0e-15)),
    )
    coarse, fine = report["tolerance_ladder"]
    # FD5 tracks the local dense polynomial to ~1e-9 even when the polynomial's
    # ODE defect vs RHS is ~6e-7 at rtol=1e-9, and both shrink on refinement.
    assert coarse["fd5_vs_dense_relative"] < 5.0e-9
    assert fine["dense_interpolant_defect_relative"] < 5.0e-8
    assert fine["fd5_vs_rhs_relative"] < 5.0e-8


def test_time_normalization_audit_passes_all_sectors():
    report = run_time_normalization_audit(n_points=8001)
    assert report["all_sectors_verified"] is True
    for metrics in report["sectors"].values():
        assert metrics["unit_conversion_verified"] is True
        assert metrics["unconverted_dtau_vs_physical_rhs_max_relative"] > 0.99


def test_two_field_conservation_frw_and_cross_solver_reproducibility():
    two_field = audit_two_field_conservation_and_frw()
    assert two_field["wp1_sector_transfer"]["exact_cancellation"] is True
    assert abs(two_field["wp2_energy_conservation"]["relative_closure_total"]) < 1.0e-12
    assert abs(two_field["wp2_energy_conservation"]["relative_closure_phi"]) < 1.0e-12
    assert abs(two_field["wp2_energy_conservation"]["relative_closure_psi"]) < 1.0e-8
    assert two_field["wp3_analytic_chain_rule"]["max_relative_residual"] < 1.0e-13
    assert (
        two_field["wp11_friedmann_raychaudhuri"]["max_friedmann_relative_residual"]
        < 1.0e-14
    )
    assert (
        two_field["wp11_friedmann_raychaudhuri"]["raychaudhuri_vs_fd_max_relative"]
        < 1.0e-8
    )
    assert (
        two_field["wp8_tachyonic_and_moving_minimum"]["sustained_quartic_verdict"]
        == "QUARTIC_REGIME_NOT_ESTABLISHED"
    )

    mesh_repro = audit_adaptive_critical_windows_and_reproducibility()
    assert (
        mesh_repro["wp4_cross_solver"]["Radau"][
            "max_final_relative_difference_vs_DOP853"
        ]
        < 1.0e-9
    )
    assert (
        mesh_repro["wp7_independent_physical_rk45"][
            "max_final_state_relative_difference_vs_dimensionless_DOP853"
        ]
        < 1.0e-7
    )
    assert (
        mesh_repro["wp6_adaptive_mesh_critical_windows"][
            "turning_root_refinement_converged"
        ]
        is True
    )
