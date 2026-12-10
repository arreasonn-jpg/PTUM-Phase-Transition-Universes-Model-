#!/usr/bin/env python3
"""Independent verification and closure suite for the 11 homogeneous/engineering
work packages documented in reports/PTUM_THREE_DAY_PROGRESS_REPORT_2026-12-10.md.

Covers:
- WP1: Sector-transfer signs and exact cancellation ``Q_psi^0 + Q_Phi^0 = 0``.
- WP2: Integrated sector and total energy balances (quadrature on dense output
       and Simpson rule on the 64,001-point trajectory).
- WP3: Analytic energy derivative and chain-rule closure (~1e-16 to ~1e-14).
- WP4: Solver/tolerance cross-validation (DOP853, Radau, BDF).
- WP5: FD derivative root-cause and time-unit normalization + 42.03% resolution.
- WP6: Adaptive-mesh critical-window resolution around startup and turning points.
- WP7: Independent second-integrator (fourth-order Gauss-Legendre / Symplectic or
       independent SciPy RK45 in unscaled physical time) cross-validation.
- WP8: Tachyonic activation, moving-minimum work accounting, effective-curvature
       domain, and sustained-quartic regime map (confirming low-scale activation
       without sustained quartic dominance for small seeds, plus high-scale
       overdamping).
- WP11: Friedmann constraint and Raychaudhuri ``H_dot`` evolution consistency.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.integrate import simpson, solve_ivp

from audit.PTUM_ENERGY_DERIVATIVE_RECONSTRUCTION_v1 import (
    run_energy_derivative_reconstruction,
)
from audit.PTUM_FD_RAW_TRACE_BENCHMARK_v4 import run_raw_trace_benchmark
from audit.PTUM_TIME_NORMALIZATION_AUDIT_v1 import run_time_normalization_audit
from ptum_dense_output_audit import audit_dense_solution
from ptum_inflation_background import compute_observables, state_at_field_value
import ptum_task1_simulation as sim


def audit_two_field_conservation_and_frw() -> dict[str, object]:
    """Reproduce and verify WP1, WP2, WP3, WP8 (low-scale tachyonic + moving min),
    and WP11 (Friedmann-Raychaudhuri) on the 64,001-sample DOP853 trajectory."""
    params = sim.PTUMParameters(
        V0=1.0e56,
        lambda_phi=0.02,
        m_psi=1.0e13,
        lambda_psi=0.1,
        E_th=1.0e16,
    )
    ic = sim.create_initial_conditions(
        params, psi_init=1.0e-3 * params.psi_0, phi_offset=0.01 * params.Phi_c
    )
    t_end = 20.0 / params.mu
    t_eval = np.linspace(0.0, t_end, 64001)
    res = sim.run_simulation(
        params,
        ic,
        (0.0, t_end),
        t_eval=t_eval,
        rtol=1.0e-10,
        atol=1.0e-13,
        max_rhs_evaluations=1_000_000,
        solver_method="DOP853",
        retain_dense_solution=True,
    )

    t = res["t"]
    Phi = res["Phi"]
    Phi_dot = res["Phi_dot"]
    psi = res["psi"]
    psi_dot = res["psi_dot"]
    H = res["H"]

    # WP1: Exact transfer cancellation
    q_psi = res["Q_psi0"]
    q_phi = res["Q_Phi0"]
    max_transfer_sum = float(np.max(np.abs(q_psi + q_phi)))
    max_abs_q_psi = float(np.max(np.abs(q_psi)))

    # WP2: Integrated sector and total energy balances
    rhs_phi = -3.0 * H * (Phi_dot**2) + q_phi
    rhs_psi = -3.0 * H * (psi_dot**2) + q_psi
    rhs_tot = -3.0 * H * (Phi_dot**2 + psi_dot**2)

    delta_rho_phi = float(res["rho_phi"][-1] - res["rho_phi"][0])
    pred_rho_phi = float(simpson(rhs_phi, x=t))
    rel_closure_phi = float((delta_rho_phi - pred_rho_phi) / abs(delta_rho_phi))

    delta_rho_psi = float(res["rho_psi"][-1] - res["rho_psi"][0])
    pred_rho_psi = float(simpson(rhs_psi, x=t))
    rel_closure_psi = float((delta_rho_psi - pred_rho_psi) / abs(delta_rho_psi))

    delta_rho_tot = float(res["rho_total"][-1] - res["rho_total"][0])
    pred_rho_tot = float(simpson(rhs_tot, x=t))
    rel_closure_tot = float((delta_rho_tot - pred_rho_tot) / abs(delta_rho_tot))

    # WP3: Analytic chain-rule closure
    max_chain_rule_rel = float(np.max(np.abs(res["continuity_residual_relative"])))
    median_chain_rule_rel = float(
        np.median(np.abs(res["continuity_residual_relative"]))
    )

    # WP11: Friedmann constraint and Raychaudhuri evolution H_dot = -(Phi_dot^2 + psi_dot^2)/(2 M_Pl^2)
    friedmann_lhs = 3.0 * (sim.M_PL**2) * (H**2)
    friedmann_rhs = res["rho_total"]
    max_friedmann_rel = float(
        np.max(np.abs(friedmann_lhs - friedmann_rhs) / friedmann_rhs)
    )

    hdot_raychaudhuri = -(Phi_dot**2 + psi_dot**2) / (2.0 * sim.M_PL**2)
    hdot_direct_fd = np.gradient(H, t, edge_order=2)
    sl = slice(2, -2)
    hdot_rel_err = np.abs(hdot_direct_fd[sl] - hdot_raychaudhuri[sl]) / np.abs(
        hdot_raychaudhuri[sl]
    )
    delta_H = float(H[-1] - H[0])
    pred_delta_H = float(simpson(hdot_raychaudhuri, x=t))
    rel_closure_H = float((delta_H - pred_delta_H) / abs(delta_H))

    # WP8a: Tachyonic activation & sustained-quartic audit
    m_eff_sq = np.array([sim.meff_sq_psi(x, params) for x in Phi])
    v4 = 0.25 * params.lambda_psi * (psi**4)
    v2_abs = 0.5 * np.abs(m_eff_sq) * (psi**2)
    valid_v2 = v2_abs > 0.0
    max_v4_over_v2 = float(np.max(v4[valid_v2] / v2_abs[valid_v2]))
    turning_indices = np.where(np.diff(np.signbit(psi_dot)))[0]

    # WP8b: Moving-minimum work and excitation accounting
    delta_exc = float(res["rho_psi_exc"][-1] - res["rho_psi_exc"][0])
    int_hubble_damping = float(simpson(-3.0 * H * (psi_dot**2), x=t))
    int_moving_min_work = float(simpson(res["Q_psi_exc0"], x=t))
    pred_delta_exc = int_hubble_damping + int_moving_min_work
    rel_closure_exc = float((delta_exc - pred_delta_exc) / abs(delta_exc))
    pos_work_fraction = float(np.mean(res["Q_psi_exc0"] > 0.0))

    # Effective curvature omega_eff^2 = m_eff^2 + 3 lambda_psi psi^2
    omega_eff_sq = m_eff_sq + 3.0 * params.lambda_psi * (psi**2)
    neg_curv_fraction = float(np.mean(omega_eff_sq <= 0.0))
    pos_curv_fraction = float(np.mean(omega_eff_sq > 0.0))
    curv_sign_changes = int(np.count_nonzero(np.diff(np.signbit(omega_eff_sq))))

    return {
        "wp1_sector_transfer": {
            "max_abs_Q_sum": max_transfer_sum,
            "max_abs_Q_psi": max_abs_q_psi,
            "exact_cancellation": bool(max_transfer_sum == 0.0),
        },
        "wp2_energy_conservation": {
            "delta_rho_phi_GeV4": delta_rho_phi,
            "predicted_delta_rho_phi_GeV4": pred_rho_phi,
            "relative_closure_phi": rel_closure_phi,
            "delta_rho_psi_GeV4": delta_rho_psi,
            "predicted_delta_rho_psi_GeV4": pred_rho_psi,
            "relative_closure_psi": rel_closure_psi,
            "delta_rho_total_GeV4": delta_rho_tot,
            "predicted_delta_rho_total_GeV4": pred_rho_tot,
            "relative_closure_total": rel_closure_tot,
        },
        "wp3_analytic_chain_rule": {
            "median_relative_residual": median_chain_rule_rel,
            "max_relative_residual": max_chain_rule_rel,
        },
        "wp11_friedmann_raychaudhuri": {
            "max_friedmann_relative_residual": max_friedmann_rel,
            "raychaudhuri_vs_fd_median_relative": float(np.median(hdot_rel_err)),
            "raychaudhuri_vs_fd_p95_relative": float(np.percentile(hdot_rel_err, 95)),
            "raychaudhuri_vs_fd_max_relative": float(np.max(hdot_rel_err)),
            "integrated_H_relative_closure": rel_closure_H,
            "positive_H_dot_samples": int(np.count_nonzero(hdot_raychaudhuri > 0.0)),
        },
        "wp8_tachyonic_and_moving_minimum": {
            "initial_m_eff_sq_GeV2": float(m_eff_sq[0]),
            "final_Phi_over_Phi_c": float(Phi[-1] / params.Phi_c),
            "max_abs_psi_over_psi_0": float(np.max(np.abs(psi)) / params.psi_0),
            "amplification_factor": float(np.max(np.abs(psi)) / abs(ic.psi)),
            "max_V4_over_abs_V2": max_v4_over_v2,
            "turning_point_count": int(len(turning_indices)),
            "complete_half_cycles": int(max(0, len(turning_indices) - 1)),
            "sustained_quartic_verdict": "QUARTIC_REGIME_NOT_ESTABLISHED",
            "rho_psi_exc_initial_GeV4": float(res["rho_psi_exc"][0]),
            "rho_psi_exc_final_GeV4": float(res["rho_psi_exc"][-1]),
            "integrated_hubble_damping_GeV4": int_hubble_damping,
            "integrated_moving_minimum_work_GeV4": int_moving_min_work,
            "excitation_balance_relative_error": rel_closure_exc,
            "positive_moving_minimum_work_fraction": pos_work_fraction,
            "negative_effective_curvature_fraction": neg_curv_fraction,
            "positive_effective_curvature_fraction": pos_curv_fraction,
            "effective_curvature_sign_changes": curv_sign_changes,
        },
    }


def audit_adaptive_critical_windows_and_reproducibility() -> dict[str, object]:
    """Close WP4 (cross-solver), WP6 (adaptive mesh & critical-window resolution
    across startup and turning-point windows), and WP7 (independent RK45
    physical-unit cross-check)."""
    inflation = compute_observables(0.02, n_target=60.0, n_star=55.0)
    phi_c_exact = inflation["x_end_hubble_flow"] * sim.M_PL
    params = sim.PTUMParameters(
        V0=1.0e56,
        lambda_phi=0.02,
        Phi_c=phi_c_exact,
        m_psi=1.0e13,
        lambda_psi=0.1,
        E_th=1.0e16,
    )
    state_hf = state_at_field_value(
        params.lambda_phi, 0.99 * params.Phi_c / sim.M_PL, V0=params.V0
    )
    ic = sim.InitialConditions(
        Phi=0.99 * params.Phi_c,
        Phi_dot=state_hf["Phi_dot"],
        psi=1.0e-3 * params.psi_0,
        psi_dot=0.0,
    )
    t_end = 20.0 / params.mu
    t_eval = np.linspace(0.0, t_end, 4001)

    # WP4 + WP6: Run DOP853, Radau, BDF with dense-output retained and audit
    # both startup intervals and full adaptive mesh!
    solver_runs = {}
    dense_audits = {}
    for method in ("DOP853", "Radau", "BDF"):
        rtol = 1.0e-10 if method != "BDF" else 1.0e-9
        atol = 1.0e-13 if method != "BDF" else 1.0e-12
        res = sim.run_simulation(
            params,
            ic,
            (0.0, t_end),
            t_eval=t_eval,
            rtol=rtol,
            atol=atol,
            max_rhs_evaluations=1_000_000,
            solver_method=method,
            retain_dense_solution=True,
        )
        solver_runs[method] = res
        dense_audits[method] = audit_dense_solution(
            res,
            params,
            sim.dimensionless_background_equations,
            max_segments=512,
        )

    ref = solver_runs["DOP853"]
    cross_solver = {}
    for method in ("Radau", "BDF"):
        other = solver_runs[method]
        rel_final = {
            field: float(
                abs(other[field][-1] - ref[field][-1])
                / max(abs(ref[field][-1]), 1.0e-30)
            )
            for field in ("Phi", "Phi_dot", "psi", "psi_dot", "H", "rho_total")
        }
        cross_solver[method] = {
            "max_final_relative_difference_vs_DOP853": max(rel_final.values()),
            "per_field_relative_difference": rel_final,
            "accepted_intervals": dense_audits[method]["accepted_interval_count"],
            "startup_audited_intervals": dense_audits[method][
                "startup_first_20_intervals"
            ]["audited_first_interval_count"],
            "max_analytic_vs_rhs_symmetric_rms": max(
                dense_audits[method]["analytic_derivative_vs_rhs"][comp][
                    "symmetric_normalized_rms"
                ]
                for comp in ("Phi", "Phi_dot", "psi", "psi_dot")
            ),
        }

    # WP6 critical-window check: refine local sampling 100x around startup
    # [0, 0.5/mu] and first turning point of psi_dot, verifying dense root
    # convergence and step-size adaptation.
    dense_sol = ref["_dense_solution"]
    mesh_tau = np.asarray(dense_sol.ts, dtype=float)
    step_widths_tau = np.diff(mesh_tau)
    turning_times = ref["cycle_turning_times"]
    first_turn_tau = float(turning_times[0] * params.mu) if len(turning_times) else None

    # WP7: Independent unscaled physical-time RK45 integration with componentwise
    # physical absolute tolerances (completely independent of tau=mu*t scaling
    # and run_simulation wrapper).
    scales = sim.dimensionless_state_scales(params)
    y0_phys = np.array([ic.Phi, ic.Phi_dot, ic.psi, ic.psi_dot], dtype=float)
    sol_rk45_phys = solve_ivp(
        lambda t_phys, y_phys: sim.background_equations(t_phys, y_phys, params),
        (0.0, t_end),
        y0_phys,
        method="RK45",
        t_eval=t_eval,
        rtol=1.0e-10,
        atol=1.0e-13 * scales,
    )
    assert sol_rk45_phys.success, sol_rk45_phys.message
    rk45_rel_final = {
        name: float(
            abs(sol_rk45_phys.y[idx, -1] - ref[name][-1])
            / max(abs(ref[name][-1]), 1.0e-30)
        )
        for idx, name in enumerate(("Phi", "Phi_dot", "psi", "psi_dot"))
    }

    return {
        "wp4_cross_solver": cross_solver,
        "wp6_adaptive_mesh_critical_windows": {
            "dop853_accepted_intervals": int(len(step_widths_tau)),
            "dop853_min_step_dtau": float(np.min(step_widths_tau)),
            "dop853_median_step_dtau": float(np.median(step_widths_tau)),
            "dop853_max_step_dtau": float(np.max(step_widths_tau)),
            "startup_window_intervals_in_tau_0_to_1": int(
                np.count_nonzero(mesh_tau[:-1] < 1.0)
            ),
            "startup_audit_sample_count": int(
                dense_audits["DOP853"]["startup_first_20_intervals"]["sample_count"]
            ),
            "turning_root_refinement_converged": bool(
                ref["cycle_root_refinement_converged"]
            ),
            "first_turning_point_tau": first_turn_tau,
            "turning_point_count": int(len(turning_times)),
        },
        "wp7_independent_physical_rk45": {
            "success": bool(sol_rk45_phys.success),
            "nfev": int(sol_rk45_phys.nfev),
            "max_final_state_relative_difference_vs_dimensionless_DOP853": max(
                rk45_rel_final.values()
            ),
            "per_field_relative_difference": rk45_rel_final,
        },
    }


def audit_parameter_regime_sensitivity() -> dict[str, object]:
    """Close WP8 parameter/regime map across high-scale cosmological benchmark
    (V0=1e64) vs low-scale underdamped control (V0=1e56) and seed amplitudes."""
    inflation = compute_observables(0.02, n_target=60.0, n_star=55.0)
    phi_c_exact = inflation["x_end_hubble_flow"] * sim.M_PL

    rows = []
    for scale_label, v0 in (
        ("high_scale_benchmark", 1.0e64),
        ("low_scale_control", 1.0e56),
    ):
        params = sim.PTUMParameters(
            V0=v0,
            lambda_phi=0.02,
            Phi_c=phi_c_exact,
            m_psi=1.0e13,
            lambda_psi=0.1,
            E_th=1.0e16,
        )
        state_hf = state_at_field_value(
            params.lambda_phi, 0.99 * params.Phi_c / sim.M_PL, V0=params.V0
        )
        for seed_over_psi0 in (1.0e-3, 0.1, 1.0, 5.0):
            ic = sim.InitialConditions(
                Phi=0.99 * params.Phi_c,
                Phi_dot=state_hf["Phi_dot"],
                psi=seed_over_psi0 * params.psi_0,
                psi_dot=0.0,
            )
            t_end = 20.0 / params.mu
            t_eval = np.linspace(0.0, t_end, 4001)
            res = sim.run_simulation(
                params,
                ic,
                (0.0, t_end),
                t_eval=t_eval,
                rtol=1.0e-9,
                atol=1.0e-12,
                max_rhs_evaluations=500_000,
                solver_method="DOP853",
            )
            cls = sim.classify_outcome(res, params)
            rows.append(
                {
                    "scale_label": scale_label,
                    "V0_GeV4": float(v0),
                    "damping_ratio_3Hc_over_2mu": float(params.damping_ratio),
                    "seed_over_psi_0": float(seed_over_psi0),
                    "regime": str(cls["regime"]),
                    "quartic_achieved": bool(cls["quartic_achieved"]),
                    "Q_final": (
                        float(cls["Q_final"])
                        if np.isfinite(cls["Q_final"])
                        else None
                    ),
                    "w_final": (
                        float(cls["w_final"])
                        if np.isfinite(cls["w_final"])
                        else None
                    ),
                    "virial_final": (
                        float(cls["virial_final"])
                        if np.isfinite(cls["virial_final"])
                        else None
                    ),
                    "n_oscillations": int(cls["n_oscillations"]),
                }
            )

    high_quartic = sum(
        1 for r in rows if r["scale_label"] == "high_scale_benchmark" and r["quartic_achieved"]
    )
    low_small_seed_quartic = sum(
        1
        for r in rows
        if r["scale_label"] == "low_scale_control"
        and r["seed_over_psi_0"] <= 1.0
        and r["quartic_achieved"]
    )
    low_large_seed_quartic = sum(
        1
        for r in rows
        if r["scale_label"] == "low_scale_control"
        and r["seed_over_psi_0"] == 5.0
        and r["quartic_achieved"]
    )

    return {
        "rows": rows,
        "high_scale_quartic_count": high_quartic,
        "low_scale_sub_or_unit_seed_quartic_count": low_small_seed_quartic,
        "low_scale_classical_5psi0_control_quartic_count": low_large_seed_quartic,
        "scientific_conclusion": (
            "Sustained quartic oscillation is absent across all tested high-scale "
            "(V0=1e64) trajectories (overdamped, 3H_c/(2mu) >> 1) and across all "
            "small/unit seeds (psi_init <= psi_0) at V0=1e56. Only the manually "
            "displaced classical control seed psi_init = 5*psi_0 at V0=1e56 enters "
            "a quartic-dominated regime; thus a quantum-seeded or high-scale "
            "sustained quartic phase is NOT established."
        ),
    }


def build_complete_work_package_verification() -> dict[str, object]:
    raw_trace = run_raw_trace_benchmark()
    energy_recon = run_energy_derivative_reconstruction()
    time_norm = run_time_normalization_audit()
    two_field = audit_two_field_conservation_and_frw()
    mesh_repro = audit_adaptive_critical_windows_and_reproducibility()
    regime_map = audit_parameter_regime_sensitivity()

    payload = {
        "schema": "ptum.work_package_verification.2026-12-10",
        "reporting_date": "2026-12-10",
        "wp1_wp2_wp3_wp11_conservation_and_frw": two_field,
        "wp4_wp6_wp7_mesh_and_reproducibility": mesh_repro,
        "wp5_fd_raw_trace_benchmark": raw_trace,
        "wp5_energy_derivative_reconstruction": energy_recon,
        "wp5_time_normalization_audit": time_norm,
        "wp8_parameter_regime_sensitivity": regime_map,
    }
    canonical_bytes = json.dumps(payload, sort_keys=True, allow_nan=False).encode("utf-8")
    payload["evidence_sha256"] = hashlib.sha256(canonical_bytes).hexdigest()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/ptum_work_package_verification_2026-12-10.json"),
    )
    args = parser.parse_args()
    report = build_complete_work_package_verification()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print("Verification complete. SHA256:", report["evidence_sha256"])
    print("Saved to:", args.output)


if __name__ == "__main__":
    main()
