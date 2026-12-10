#!/usr/bin/env python3
"""Finite-band sampled-time-grid convergence audit for the PTUM pre-threshold phase."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from ptum_task1_simulation import PTUMParameters
from ptum_waterfall_modes import (
    build_waterfall_background,
    converge_prethreshold_mode_stability,
)


def build_report() -> dict[str, object]:
    params = PTUMParameters(V0=1.0e64)
    resolutions = (1001, 2001, 4001, 8001)
    backgrounds = [
        build_waterfall_background(
            params,
            start_fraction=0.5,
            t_end_mu=10.0,
            n_points=count,
            rtol=2.0e-9,
            atol=1.0e-11,
        )
        for count in resolutions
    ]
    result = converge_prethreshold_mode_stability(
        backgrounds,
        np.geomspace(50.0, 500.0, 16),
        relative_tolerance=2.0e-2,
        max_initial_adiabaticity=0.1,
        max_prethreshold_adiabaticity=0.1,
        background_consistency_tolerance=5.0e-2,
    )
    result.update({
        "schema": "ptum.prethreshold_mode_grid_convergence",
        "schema_version": 1,
        "inputs": {
            "V0_GeV4": params.V0,
            "start_fraction_above_Phi_c": 0.5,
            "t_end_mu_inverse": 10.0,
            "output_grid_points": list(resolutions),
            "k_min_over_mu": 50.0,
            "k_max_over_mu": 500.0,
            "k_grid_points": 16,
            "rtol": 2.0e-9,
            "atol": 1.0e-11,
            "relative_grid_tolerance": 2.0e-2,
        },
        "scope": {
            "finite_k_band_only": True,
            "sampled_time_grid_only": True,
            "continuum_all_k_stability_claimed": False,
            "hadamard_state_claimed": False,
            "quantum_backreaction_included": False,
            "nonlinear_rescattering_included": False,
            "physical_PTUM_prediction": False,
        },
    })
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ptum_prethreshold_mode_grid_audit.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(
        "Pre-threshold sampled-grid convergence: "
        f"{'PASS' if report['sampled_time_grid_converged'] else 'FAIL'}"
    )
    print("Pre-threshold sample counts:", report["prethreshold_sample_counts"])
    print("Final relative changes:", report["final_relative_changes"])
    print("Output:", args.output)
    if not report["sampled_time_grid_converged"]:
        raise SystemExit(1)
    if not all(
        profile["effective_mass_squared_positive_prethreshold"]
        for profile in report["profile_summaries"]
    ):
        raise SystemExit("physical mass was not positive throughout the sampled pre-threshold interval")


if __name__ == "__main__":
    main()
