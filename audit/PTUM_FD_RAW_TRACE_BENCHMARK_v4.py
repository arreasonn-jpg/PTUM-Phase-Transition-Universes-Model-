#!/usr/bin/env python3
"""Raw-trace finite-difference vs dense-output interpolant-defect benchmark.

Evaluates physical-time FD3 and FD5 energy derivatives on ``t`` (GeV^-1) and
compares them against both:
1. the exact analytical RHS continuity expectation ``-3 H (Phi_dot^2 + psi_dot^2)``,
2. the exact chain-rule derivative of the solver's local dense polynomial.

This isolates the solver's dense-output interpolation defect from finite-difference
truncation and floating-point round-off error.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from ptum_dense_output_audit import dense_energy_derivative_point
from ptum_inflation_background import compute_observables, state_at_field_value
import ptum_task1_simulation as sim


def total_energy_state_gradient(y_physical: np.ndarray, params: sim.PTUMParameters) -> np.ndarray:
    """Exact gradient d(rho_total)/d(Phi, Phi_dot, psi, psi_dot) in physical units."""
    Phi, Phi_dot, psi, psi_dot = np.asarray(y_physical, dtype=float)
    coupling = params.alpha * params.m_psi**2 / params.E_th**2
    m2 = sim.meff_sq_psi(Phi, params)
    dVdPhi = sim.dveff_dphi(Phi, params)
    return np.array(
        [
            dVdPhi + coupling * Phi * psi**2,
            Phi_dot,
            m2 * psi + params.lambda_psi * psi**3,
            psi_dot,
        ],
        dtype=float,
    )


def run_raw_trace_benchmark(
    *,
    n_points: int = 64001,
    target_tau: float = 4.2178125,
    tolerances: tuple[tuple[float, float], ...] = (
        (1.0e-9, 1.0e-12),
        (1.0e-10, 1.0e-13),
        (1.0e-11, 1.0e-14),
        (1.0e-12, 1.0e-15),
    ),
) -> dict[str, object]:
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
    scales = sim.dimensionless_state_scales(params)
    state_hf = state_at_field_value(
        params.lambda_phi, 0.99 * params.Phi_c / sim.M_PL, V0=params.V0
    )
    ic_hf = sim.InitialConditions(
        Phi=0.99 * params.Phi_c,
        Phi_dot=state_hf["Phi_dot"],
        psi=5.0 * params.psi_0,
        psi_dot=5.0 * params.mu * params.psi_0,
    )

    t_end = 20.0 / params.mu
    t_eval = np.linspace(0.0, t_end, int(n_points))
    records = []

    for rtol, atol in tolerances:
        res = sim.run_simulation(
            params,
            ic_hf,
            (0.0, t_end),
            t_eval=t_eval,
            rtol=rtol,
            atol=atol,
            max_rhs_evaluations=1_000_000,
            solver_method="DOP853",
            retain_dense_solution=True,
        )
        t = res["t"]
        tau = t * params.mu
        idx = int(np.argmin(np.abs(tau - target_tau)))
        tau_sample = float(tau[idx])
        dt = float(t[1] - t[0])
        rho = res["rho_total"]

        # Physical-time FD3 and FD5 derivatives (directly in GeV^5):
        fd3 = float(np.gradient(rho, t, edge_order=2)[idx])
        fd5 = float(
            (rho[idx - 2] - 8.0 * rho[idx - 1] + 8.0 * rho[idx + 1] - rho[idx + 2])
            / (12.0 * dt)
        )
        exp_term = float(
            3.0 * res["H"][idx] * (res["Phi_dot"][idx] ** 2 + res["psi_dot"][idx] ** 2)
        )
        dense_pt = dense_energy_derivative_point(
            res["_dense_solution"],
            tau_sample,
            params,
            scales,
            total_energy_state_gradient,
            sim.background_equations,
        )

        drho_dt_rhs = -exp_term
        drho_dt_dense = dense_pt["drho_dt_dense_GeV5"]
        ulp_floor_rel = float(
            (np.finfo(float).eps * abs(rho[idx]) / dt) / abs(drho_dt_rhs)
        )
        records.append(
            {
                "rtol": float(rtol),
                "atol": float(atol),
                "sample_index": idx,
                "tau": tau_sample,
                "t_GeV_inv": float(t[idx]),
                "expansion_term_GeV5": exp_term,
                "drho_dt_rhs_GeV5": drho_dt_rhs,
                "drho_dt_dense_GeV5": drho_dt_dense,
                "fd3_drho_dt_GeV5": fd3,
                "fd5_drho_dt_GeV5": fd5,
                "fd3_vs_rhs_relative": float(abs(fd3 - drho_dt_rhs) / exp_term),
                "fd5_vs_rhs_relative": float(abs(fd5 - drho_dt_rhs) / exp_term),
                "dense_interpolant_defect_relative": float(
                    dense_pt["interpolant_defect_rhs_relative"]
                ),
                "fd5_vs_dense_relative": float(
                    abs(fd5 - drho_dt_dense) / abs(drho_dt_dense)
                ),
                "floating_point_ulp_floor_relative": ulp_floor_rel,
                "max_analytic_chain_rule_relative": float(
                    np.max(np.abs(res["continuity_residual_relative"]))
                ),
            }
        )

    return {
        "schema": "ptum.fd_raw_trace_benchmark.v4",
        "time_variable_differentiated": "t (physical GeV^-1)",
        "mu_GeV": float(params.mu),
        "n_points": int(n_points),
        "target_tau": float(target_tau),
        "tolerance_ladder": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    report = run_raw_trace_benchmark()
    if args.output is not None:
        args.output.write_text(
            json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
            encoding="utf-8",
        )
    for row in report["tolerance_ladder"]:
        print(
            f"rtol={row['rtol']:.0e}: "
            f"FD5_vs_RHS={row['fd5_vs_rhs_relative']:.3e}, "
            f"dense_defect={row['dense_interpolant_defect_relative']:.3e}, "
            f"FD5_vs_dense={row['fd5_vs_dense_relative']:.3e}"
        )


if __name__ == "__main__":
    main()
