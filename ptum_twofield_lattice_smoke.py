#!/usr/bin/env python3
"""Deterministic strict-JSON smoke test for the two-inhomogeneous-field lattice."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall


def build_twofield_lattice_smoke_report() -> dict[str, object]:
    params = PTUMParameters(V0=1.0e56)
    n = 4
    coordinate = np.arange(n, dtype=float)
    phase = 2.0 * np.pi * coordinate / n
    x_mode = np.cos(phase)
    y_mode = np.cos(phase + 0.31)
    z_mode = np.sin(phase + 0.17)
    phi = np.broadcast_to(
        0.99 * params.Phi_c
        + 1.0e-4 * params.Phi_c * x_mode[:, None, None],
        (n, n, n),
    ).copy()
    phi_dot = np.broadcast_to(
        -0.005 * params.mu * params.Phi_c
        + 1.0e-5 * params.mu * params.Phi_c * z_mode[:, None, None],
        (n, n, n),
    ).copy()
    psi = np.broadcast_to(
        params.psi_0 * (
            0.03 * x_mode[:, None, None]
            + 0.01 * y_mode[None, :, None]
        ),
        (n, n, n),
    ).copy()
    psi_dot = np.broadcast_to(
        0.001 * params.mu * params.psi_0 * z_mode[None, None, :],
        (n, n, n),
    ).copy()

    digest = hashlib.sha256()
    for values in (phi, phi_dot, psi, psi_dot):
        digest.update(np.ascontiguousarray(values, dtype=np.float64).tobytes())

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
        max_rhs_evaluations=100_000,
    )
    report = {
        "schema": "ptum.twofield_classical_lattice_smoke",
        "schema_version": 2,
        "initial_condition_sha256": digest.hexdigest(),
        "grid_shape": result["grid_shape"],
        "box_size_over_mu": result["box_size_over_mu"],
        "dx_over_mu_inverse": result["dx_over_mu_inverse"],
        "tau_start": float(result["tau"][0]),
        "tau_end": float(result["tau"][-1]),
        "n_output_points": len(result["tau"]),
        "rtol": result["rtol"],
        "atol": result["atol"],
        "rhs_evaluations": result["rhs_evaluations"],
        "initial_rho_GeV4": float(result["rho_total"][0]),
        "final_rho_GeV4": float(result["rho_total"][-1]),
        "initial_H_over_mu": float(result["H_over_mu"][0]),
        "final_H_over_mu": float(result["H_over_mu"][-1]),
        "final_scale_factor": float(result["scale_factor"][-1]),
        "max_abs_rhs_energy_balance_residual_relative": (
            result["max_abs_rhs_energy_balance_residual_relative"]
        ),
        "max_abs_sampled_continuity_residual_relative": (
            result["max_abs_continuity_residual_relative"]
        ),
        "integrated_continuity_residual_relative": (
            result["integrated_continuity_residual_relative"]
        ),
        "time_integrated_energy_conservation_measured": (
            result["time_integrated_energy_conservation_measured"]
        ),
        "initial_Phi_variance_GeV2": float(result["Phi_variance"][0]),
        "final_Phi_variance_GeV2": float(result["Phi_variance"][-1]),
        "initial_psi_variance_GeV2": float(result["psi_variance"][0]),
        "final_psi_variance_GeV2": float(result["psi_variance"][-1]),
        "initial_wall_area_density_over_mu": float(
            result["wall_area_density_over_mu"][0]
        ),
        "final_wall_area_density_over_mu": float(
            result["wall_area_density_over_mu"][-1]
        ),
        "spatially_inhomogeneous_Phi_evolved": (
            result["spatially_inhomogeneous_Phi_evolved"]
        ),
        "spatially_inhomogeneous_psi_evolved": (
            result["spatially_inhomogeneous_psi_evolved"]
        ),
        "volume_averaged_FRW_source": result["volume_averaged_FRW_source"],
        "metric_perturbations_included": result["metric_perturbations_included"],
        "anisotropic_stress_backreaction_included": (
            result["anisotropic_stress_backreaction_included"]
        ),
        "classical_rescattering_included": result["classical_rescattering_included"],
        "quantum_vacuum_seeded": result["quantum_vacuum_seeded"],
        "vacuum_renormalized": result["vacuum_renormalized"],
        "vacuum_subtraction_applied": result["vacuum_subtraction_applied"],
        "counterterms_applied": result["counterterms_applied"],
        "continuum_limit_demonstrated": result["continuum_limit_demonstrated"],
        "time_integrated_energy_conservation_demonstrated": (
            result["time_integrated_energy_conservation_demonstrated"]
        ),
        "physical_quantum_prediction": False,
    }
    if not result["success"]:
        raise RuntimeError("two-field lattice smoke did not complete")
    if not (
        report["spatially_inhomogeneous_Phi_evolved"]
        and report["spatially_inhomogeneous_psi_evolved"]
        and report["volume_averaged_FRW_source"]
    ):
        raise RuntimeError("two-field lattice smoke did not evolve both fields")
    if not np.isfinite(report["max_abs_rhs_energy_balance_residual_relative"]):
        raise RuntimeError("two-field lattice RHS balance residual is non-finite")
    if report["max_abs_rhs_energy_balance_residual_relative"] > 1.0e-10:
        raise RuntimeError("two-field lattice discrete RHS energy identity failed")
    if not np.isfinite(report["final_scale_factor"]) or report["final_scale_factor"] <= 1.0:
        raise RuntimeError("two-field lattice scale factor did not expand")
    if not np.isfinite(report["final_rho_GeV4"]) or report["final_rho_GeV4"] <= 0.0:
        raise RuntimeError("two-field lattice total energy is invalid")
    json.dumps(report, allow_nan=False)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ptum_twofield_lattice_smoke.json"),
    )
    args = parser.parse_args()
    report = build_twofield_lattice_smoke_report()
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
