#!/usr/bin/env python3
"""Time-normalization audit verifying consistent physical-time vs dimensionless-time
energy derivatives across total, sector, and moving-minimum excitation splits.

Correct conversion enforced:
    tau = mu * t  ==>  dE/dt = mu * (dE/dtau)

Without the ``mu`` factor (~1.4107e12 GeV), comparing ``dE/dtau`` against
physical-time FRW expansion/transfer terms ``-3H(rho+p) + Q^0`` fails by 12
orders of magnitude.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from ptum_dense_output_audit import sampled_time_normalized_energy_derivative
from ptum_inflation_background import compute_observables, state_at_field_value
import ptum_task1_simulation as sim


def run_time_normalization_audit(
    *,
    n_points: int = 64001,
    rtol: float = 1.0e-10,
    atol: float = 1.0e-13,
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
    mu = float(params.mu)
    state_hf = state_at_field_value(
        params.lambda_phi, 0.99 * params.Phi_c / sim.M_PL, V0=params.V0
    )
    ic = sim.InitialConditions(
        Phi=0.99 * params.Phi_c,
        Phi_dot=state_hf["Phi_dot"],
        psi=1.0e-3 * params.psi_0,
        psi_dot=0.0,
    )
    t_end = 20.0 / mu
    t_eval = np.linspace(0.0, t_end, int(n_points))
    res = sim.run_simulation(
        params,
        ic,
        (0.0, t_end),
        t_eval=t_eval,
        rtol=rtol,
        atol=atol,
        max_rhs_evaluations=1_000_000,
        solver_method="DOP853",
    )

    t = res["t"]
    tau = t * mu
    H = res["H"]

    # Expected physical-time continuity RHS for each sector:
    rhs_total_dt = -3.0 * H * (res["Phi_dot"] ** 2 + res["psi_dot"] ** 2)
    rhs_phi_dt = -3.0 * H * (res["Phi_dot"] ** 2) + res["Q_Phi0"]
    rhs_psi_dt = -3.0 * H * (res["psi_dot"] ** 2) + res["Q_psi0"]
    rhs_psi_exc_dt = -3.0 * H * (res["psi_dot"] ** 2) + res["Q_psi_exc0"]

    balances = {}
    for label, energy_arr, rhs_dt in (
        ("total_energy", res["rho_total"], rhs_total_dt),
        ("phi_sector", res["rho_phi"], rhs_phi_dt),
        ("psi_sector", res["rho_psi"], rhs_psi_dt),
        ("psi_excitation_above_moving_min", res["rho_psi_exc"], rhs_psi_exc_dt),
    ):
        conv_fd3 = sampled_time_normalized_energy_derivative(
            energy_arr, tau, mu, stencil_order=2
        )
        conv_fd5 = sampled_time_normalized_energy_derivative(
            energy_arr, tau, mu, stencil_order=4
        )
        dt_uniform = float((t[-1] - t[0]) / float(t.size - 1))
        direct_t_fd3 = np.gradient(energy_arr, dt_uniform, edge_order=2)

        # Verify exact identity mu * (dE/dtau_uniform) == dE/dt_uniform
        peak_fd3 = float(np.max(np.abs(direct_t_fd3)))
        tau_vs_t_equiv_max = float(
            np.max(
                np.abs(conv_fd3["dE_dt"] - direct_t_fd3)
                / np.maximum(np.abs(direct_t_fd3), peak_fd3 * 1.0e-6)
            )
        )

        # Interior comparison (excluding 2 boundary points for FD5).
        # Normalize by max(|RHS_local|, 1e-2 * peak|RHS|) so exact sign-change
        # zero-crossings of Q_psi_exc^0 are not polluted by dividing 1e53 ULP
        # round-off by near-zero RHS samples.
        sl = slice(2, -2)
        peak_rhs = float(np.max(np.abs(rhs_dt[sl])))
        scale = np.maximum(np.abs(rhs_dt[sl]), peak_rhs * 1.0e-2)
        converted_fd5_rel_max = float(
            np.max(np.abs(conv_fd5["dE_dt"][sl] - rhs_dt[sl]) / scale)
        )
        converted_fd5_peak_normalized_max = float(
            np.max(np.abs(conv_fd5["dE_dt"][sl] - rhs_dt[sl])) / peak_rhs
        )
        # Negative control: what happens if mu conversion is omitted!
        unconverted_dtau_vs_dt_rel_max = float(
            np.max(np.abs(conv_fd5["dE_dtau"][sl] - rhs_dt[sl]) / scale)
        )

        # Expected floating-point round-off floor when subtracting E[i+1]-E[i-1]
        # across step dt_uniform on an array of scale max|E|:
        ulp_floor = (
            16.0
            * np.finfo(float).eps
            * float(np.max(np.abs(energy_arr)))
            / (dt_uniform * max(peak_fd3, np.finfo(float).tiny))
        )
        identity_tol = max(1.0e-12, ulp_floor)
        balances[label] = {
            "tau_to_t_identity_max_relative_error": tau_vs_t_equiv_max,
            "tau_to_t_ulp_floor_bound": float(identity_tol),
            "converted_fd5_vs_physical_rhs_max_relative": converted_fd5_rel_max,
            "converted_fd5_vs_peak_rhs_max_relative": converted_fd5_peak_normalized_max,
            "unconverted_dtau_vs_physical_rhs_max_relative": unconverted_dtau_vs_dt_rel_max,
            "unit_conversion_verified": bool(
                tau_vs_t_equiv_max <= identity_tol
                and converted_fd5_rel_max < 1.0e-4
                and converted_fd5_peak_normalized_max < 1.0e-6
                and unconverted_dtau_vs_dt_rel_max > 0.99
            ),
        }

    return {
        "schema": "ptum.time_normalization_audit.v2",
        "mu_GeV": mu,
        "conversion_formula": "dE/dt = mu * (dE/dtau)",
        "all_sectors_verified": all(
            item["unit_conversion_verified"] for item in balances.values()
        ),
        "sectors": balances,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    report = run_time_normalization_audit()
    if args.output is not None:
        args.output.write_text(
            json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
            encoding="utf-8",
        )
    print("Time-normalization audit all_sectors_verified:", report["all_sectors_verified"])
    for sector, metrics in report["sectors"].items():
        print(
            f"  {sector}: converted_FD5_rel={metrics['converted_fd5_vs_physical_rhs_max_relative']:.3e}, "
            f"unconverted_control_rel={metrics['unconverted_dtau_vs_physical_rhs_max_relative']:.3e}"
        )
    if not report["all_sectors_verified"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
