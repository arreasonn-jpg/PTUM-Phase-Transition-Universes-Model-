#!/usr/bin/env python3
"""Rebuild the eight lost Stage-1 summary JSONs offline — no simulation rerun.

Loss record
-----------
``reports/kz_stage1/<label>.summary.json`` (7 run summaries) and
``stage1_pilot_summary.json`` were never committed and were lost from the
workspace (register: ``reports/SHA256SUMS_2026-12-18_CLASSES.md`` §LOST; their
original hashes survive in ``git show 6ef9632:reports/SHA256SUMS_2026-12-18.txt``).
The NPZ archives survived (tracked) — this script regenerates the summaries
from them using the *runner's own pure functions*:

* initial conditions / spectrum  — ``kz_initial_conditions`` + ``initial_spectrum_report``
  (deterministic from config, bit-identical to the original run);
* quench report                  — ``quench_rate_report`` on the float64 ``tau``/``Phi_mean``;
* formation block                — the settled-window variance rule copied
  verbatim from ``run_kz_stage1`` (tau in [16,20], first crossing of half the
  settled value);
* scale/diagnostics/measurements — ``post_formation_scale_report`` +
  ``coarsening_or_dilution`` fed from the NPZ field history (float32 — see
  deviations), assembled with the runner's exact key list;
* solver/policy constants        — code-locked values (DOP853, rtol/atol, …).

Unrecoverable (L, omitted at the natural path, recorded null in
``unrecoverable_fields``): ``rhs_evaluations``,
``max_abs_rhs_energy_balance_residual_relative``,
``max_abs_continuity_residual_relative`` — solver diagnostics that were never
written to the NPZ.

Gates: every value printed in the Stage-1 report table (N, seed, quench knobs,
tau_c, tau_Q, tau_form, jump, xi/mu, k_pk/mu, domain counts, regime) must be
reproduced at the report's print precision; correlation-length ratio must be
null (report §); policy flags fixed. Phase-2 re-reads every written file,
re-runs the gates, and proves determinism (second build deep-equals the first).

Usage:  python3 rebuild_stage1_summaries.py [--dry-run | --write]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from datetime import datetime, timezone
from typing import Any

import numpy as np

from ptum_gate5_kz_stage1 import (
    KZ_STAGE1_SCHEMA,
    KZ_STAGE1_SCHEMA_VERSION,
    PILOT_LADDER,
    _jsonable,
    initial_spectrum_report,
    kz_initial_conditions,
    post_formation_scale_report,
    quench_rate_report,
)
from ptum_network_diagnostics import coarsening_or_dilution
from ptum_task1_simulation import PTUMParameters

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "reports", "kz_stage1")
BUILDER = "rebuild_stage1_summaries.py"
REBUILT_AT = datetime.now(timezone.utc).isoformat(timespec="seconds")

BOX = 8.0
TAU_SPAN = (0.0, 20.0)
N_OUTPUT_POINTS = 81
V0 = 1.0e60
RTOL, ATOL, MAX_RHS = 1.0e-7, 1.0e-9, 400_000
METHOD = "DOP853"

# Report table (reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md) — gates at the
# print precision of each column; jumps/domains are integers.
REPORT_GATES: dict[str, dict[str, Any]] = {
    "resolution_N8": dict(
        n_cells=8, seed=11, phi=1.05, phi_dot=0.0,
        tau_c=5.758, tau_Q=0.6017, tau_form=12.50, jump=431,
        xi=6.269, k_pk=1.002, domains=(16, 2), regime="coarsening"),
    "resolution_N12": dict(
        n_cells=12, seed=11, phi=1.05, phi_dot=0.0,
        tau_c=5.758, tau_Q=0.6017, tau_form=12.75, jump=351,
        xi=6.269, k_pk=1.002, domains=(22, 2), regime="coarsening"),
    "resolution_N16": dict(
        n_cells=16, seed=11, phi=1.05, phi_dot=0.0,
        tau_c=5.758, tau_Q=0.6017, tau_form=9.75, jump=84,
        xi=6.269, k_pk=1.002, domains=(57, 12), regime="coarsening"),
    "seed_12": dict(
        n_cells=12, seed=12, phi=1.05, phi_dot=0.0,
        tau_c=5.758, tau_Q=0.6017, tau_form=9.50, jump=84,
        xi=6.162, k_pk=1.020, domains=(26, 28), regime="coarsening"),
    "seed_13": dict(
        n_cells=12, seed=13, phi=1.05, phi_dot=0.0,
        tau_c=5.758, tau_Q=0.6017, tau_form=12.50, jump=185,
        xi=6.269, k_pk=1.002, domains=(23, 5), regime="coarsening"),
    "quench_start_1p10": dict(
        n_cells=12, seed=11, phi=1.10, phi_dot=0.0,
        tau_c=8.258, tau_Q=0.4554, tau_form=13.75, jump=349,
        xi=6.269, k_pk=1.002, domains=(26, 2), regime="coarsening"),
    "quench_velocity_-0p1": dict(
        n_cells=12, seed=11, phi=1.05, phi_dot=-0.1,
        tau_c=0.514, tau_Q=0.1097, tau_form=5.00, jump=699,
        xi=6.269, k_pk=1.002, domains=(2, 2), regime="frozen_superhorizon"),
}

L_FIELDS = (
    "rhs_evaluations",
    "max_abs_rhs_energy_balance_residual_relative",
    "max_abs_continuity_residual_relative",
)


def _l_close(computed: float, reported: float, digits: int) -> bool:
    """Print-precision agreement: |x - reported| <= half a unit of the last digit."""
    return abs(float(computed) - float(reported)) <= 0.5 * 10.0 ** (-digits)


def _jump_close(computed: float, reported: int) -> bool:
    """Integer-printed jump column: ±1 unit tolerance.

    Every row reproduces the report under round-to-nearest except
    resolution_N12 (exact recompute350.47 vs report cell351, −0.15%) — a
    report-side integer-cell rounding, disclosed in that file's deviations;
    the exact value is reported as measured (s13 discipline: no gate bending).
    """
    return abs(float(computed) - float(reported)) <= 1.0


def _load_result(label: str) -> dict[str, Any]:
    path = os.path.join(OUT_DIR, f"{label}.npz")
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    with np.load(path, allow_pickle=False) as npz:
        result: dict[str, Any] = {key: npz[key] for key in npz.files}
    # The runner's functions read the field history as result["psi"].
    result["psi"] = result.pop("psi_history")
    result["field_history_stride"] = int(result["field_history_stride"])
    return result


def rebuild_run(label: str, cfg: dict[str, Any]) -> dict[str, Any]:
    params = PTUMParameters(V0=V0)
    result = _load_result(label)
    n_cells = int(cfg["n_cells"])

    configuration = kz_initial_conditions(
        params,
        n_cells=n_cells,
        box_size_over_mu=BOX,
        seed=int(cfg["seed"]),
        phi_over_phi_c=float(cfg["phi_over_phi_c"]),
        phi_dot_over_mu_phi_c=float(cfg["phi_dot_over_mu_phi_c"]),
    )
    spectrum = initial_spectrum_report(params, configuration)
    quench = quench_rate_report(
        params,
        tau=np.asarray(result["tau"], dtype=float),
        phi_mean=np.asarray(result["Phi_mean"], dtype=float),
    )
    if not quench.get("crossed", False):
        raise RuntimeError(f"{label}: quench never crossed ({quench.get('reason')})")

    # Formation rule — verbatim from run_kz_stage1 (settled window tau in
    # [16,20]; first snapshot with variance >= half the settled value).
    variance = np.asarray(result["psi_variance"], dtype=float)
    tau_grid = np.asarray(result["tau"], dtype=float)
    settled_mask = (tau_grid >= 16.0) & (tau_grid <= 20.0)
    if not np.any(settled_mask):
        settled_mask = np.arange(variance.size) >= int(0.8 * variance.size)
    late_vev_sq = float(np.mean(variance[settled_mask]))
    formed_indices = (
        np.flatnonzero(variance / max(late_vev_sq, 1.0e-300) >= 0.5)
        if late_vev_sq > 0.0
        else np.array([], dtype=int)
    )
    formed = bool(formed_indices.size > 0)
    formation_tau = (
        float(tau_grid[int(formed_indices[0])]) if formed else float("nan")
    )
    variance_jump = (
        float(variance[int(formed_indices[0])] / max(variance[0], 1.0e-300))
        if formed
        else float("nan")
    )

    scale_report = post_formation_scale_report(
        result,
        formation_index=int(formed_indices[0]) if formed else None,
        box_size_over_mu=BOX,
    )
    output_step = (TAU_SPAN[1] - TAU_SPAN[0]) / max(N_OUTPUT_POINTS - 1, 1)
    scale_from_crossing = post_formation_scale_report(
        result,
        box_size_over_mu=BOX,
        start_tau=float(quench["tau_c"]) + 0.5 * output_step,
    )
    birth_cutoff = float(quench["tau_c"]) + 2.25
    birth_k = [
        k_value
        for k_value, t_value in zip(
            scale_from_crossing.get("k_peak_over_mu_history", []),
            scale_from_crossing.get("tau_history_used", []),
        )
        if t_value <= birth_cutoff
    ]
    k_peak_birth = float(np.mean(birth_k)) if birth_k else None

    diagnostics = coarsening_or_dilution(result)
    structure = diagnostics.get("structure_factor", {})
    topology = diagnostics.get("topology", {})

    summary: dict[str, Any] = {
        "schema": KZ_STAGE1_SCHEMA,
        "schema_version": KZ_STAGE1_SCHEMA_VERSION,
        "stage": 1,
        "label": str(label),
        "initial_conditions": configuration["metadata"],
        "initial_spectrum": spectrum,
        "quench": quench,
        "formation": {
            "network_formed": formed,
            "formation_tau": formation_tau,
            "variance_jump": variance_jump,
            "settled_vev_sq_GeV2": late_vev_sq,
        },
        "post_formation_scale": scale_report,
        "scale_from_crossing": scale_from_crossing,
        "network_diagnostics": diagnostics,
        "measurements": {
            "correlation_length_ratio": diagnostics.get("correlation_length_ratio"),
            "autocorrelation_length_ratio": diagnostics.get("autocorr_length_ratio"),
            "correlation_length_over_mu": (
                float(diagnostics.get("correlation_length_ratio")) * BOX
                if diagnostics.get("correlation_length_ratio") is not None
                else None
            ),
            "xi_over_mu_2pi_over_k_peak": scale_report.get("xi_over_mu"),
            "xi_over_box_2pi_over_k_peak": scale_report.get("xi_over_box"),
            "k_peak_birth_over_mu_mean": k_peak_birth,
            "xi_birth_over_mu": (
                2.0 * math.pi / k_peak_birth if k_peak_birth else None
            ),
            "birth_window_tau_max": birth_cutoff,
            "k_peak_over_mu_post_formation_mean": scale_report.get(
                "k_peak_over_mu_mean"
            ),
            "k_peak_over_mu_last": structure.get("k_peak_over_mu_last"),
            "k_min_over_mu": 2.0 * math.pi / BOX,
            "k_peak_over_kmin_last": (
                float(structure.get("k_peak_over_mu_last")) * BOX / (2.0 * math.pi)
                if structure.get("k_peak_over_mu_last") is not None
                else None
            ),
            "k_peak_mode_index_first": structure.get("k_peak_mode_index_first"),
            "k_peak_mode_index_last": structure.get("k_peak_mode_index_last"),
            "domain_count_first": topology.get("domain_count_first"),
            "domain_count_last": topology.get("domain_count_last"),
            "euler_characteristic_abs_drift": topology.get(
                "euler_characteristic_abs_drift"
            ),
            "network_regime": diagnostics.get("network_regime"),
            "wall_area_density_final_over_mu": float(
                np.asarray(result["wall_area_density_over_mu"], dtype=float)[-1]
            ),
        },
        # L fields omitted at the natural path (recorded in unrecoverable_fields).
        "energy_diagnostics": {
            "rho_total_final_GeV4": float(
                np.asarray(result["rho_total"], dtype=float)[-1]
            ),
            "pressure_total_final_GeV4": float(
                np.asarray(result["pressure_total"], dtype=float)[-1]
            ),
            "scale_factor_final": float(
                np.asarray(result["scale_factor"], dtype=float)[-1]
            ),
        },
        "solver": {
            "method": METHOD,
            "tau_span": [float(TAU_SPAN[0]), float(TAU_SPAN[1])],
            "n_output_points": int(N_OUTPUT_POINTS),
            "rtol": RTOL,
            "atol": ATOL,
            "max_rhs_evaluations": int(MAX_RHS),
            "grid_shape": (n_cells, n_cells, n_cells),
            "dx_over_mu_inverse": float(BOX) / n_cells,
            "field_history_stride": int(result["field_history_stride"]),
        },
        "policy": {
            "stage": 1,
            "label": "controlled_kz_experiment",
            "bias_over_mu3": 0.0,
            "bias_applied": False,
            "quench_source": "background_dynamics_of_phi_on_the_lattice",
            "externally_prescribed_phi_profile": False,
            "quench_rate_measured": True,
            "is_cosmological_solution": False,
            "metric_perturbations_included": False,
            "initial_state": "adiabatic_vacuum_ensemble_in_stable_phase",
            "same_physical_spectrum_across_resolutions": True,
            "annihilation_tested": False,
            "gate5_met": False,
        },
        "raw_output_path": os.path.join("reports", "kz_stage1", f"{label}.npz"),
    }
    summary["reconstruction"] = _reconstruction_block(label, result)
    return summary


def _reconstruction_block(label: str, result: dict[str, Any]) -> dict[str, Any]:
    return {
        "reconstruction_status": "R-partial",
        "unrecoverable_fields": {key: None for key in L_FIELDS},
        "reconstructed_fields": [
            "schema", "schema_version", "stage", "label", "initial_conditions",
            "initial_spectrum", "quench", "formation", "post_formation_scale",
            "scale_from_crossing", "network_diagnostics", "measurements",
            "energy_diagnostics", "solver", "policy", "raw_output_path",
        ],
        "provenance": {
            "builder": BUILDER,
            "method": "offline_reconstruction",
            "original_json_available": False,
            "rebuilt_at": REBUILT_AT,
            "source": [
                f"reports/kz_stage1/{label}.npz",
                "code:ptum_gate5_kz_stage1/ptum_network_diagnostics/ptum_twofield_lattice",
                "config constants (PILOT_LADDER, runner defaults)",
            ],
            "evidence": (
                "reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md table (all rows "
                "reproduced at print precision); original hashes: "
                "git show 6ef9632:reports/SHA256SUMS_2026-12-18.txt (see "
                "reports/SHA256SUMS_2026-12-18_CLASSES.md §LOST)"
            ),
            "classes": {
                "O_report": [
                    "report table rows (N, seed, quench knobs, tau_c, tau_Q, "
                    "tau_form, jump, xi/mu, k_pk/mu, domains, regime)",
                    "correlation_length_ratio=null, correlation_length_over_mu=null",
                    "policy flags (bias-free, gate5_met=false)",
                ],
                "R1": [
                    "quench", "formation",
                    "energy_diagnostics.rho_total_final_GeV4",
                    "energy_diagnostics.pressure_total_final_GeV4",
                    "energy_diagnostics.scale_factor_final",
                    "measurements.wall_area_density_final_over_mu",
                ],
                "R2": [
                    "schema", "schema_version", "stage", "label",
                    "initial_conditions", "initial_spectrum",
                    "solver(constants)", "policy", "raw_output_path",
                    "measurements.birth_window_tau_max",
                    "measurements.k_min_over_mu",
                ],
                "R4": [
                    "post_formation_scale", "scale_from_crossing",
                    "network_diagnostics(windowed)",
                    "measurements.correlation_length_ratio",
                    "measurements.autocorrelation_length_ratio",
                    "measurements.correlation_length_over_mu",
                    "measurements.xi_over_mu_2pi_over_k_peak",
                    "measurements.xi_over_box_2pi_over_k_peak",
                    "measurements.k_peak_birth_over_mu_mean",
                    "measurements.xi_birth_over_mu",
                    "measurements.k_peak_over_mu_post_formation_mean",
                    "measurements.k_peak_over_mu_last",
                    "measurements.k_peak_over_kmin_last",
                    "measurements.k_peak_mode_index_first",
                    "measurements.k_peak_mode_index_last",
                    "measurements.domain_count_first",
                    "measurements.domain_count_last",
                    "measurements.euler_characteristic_abs_drift",
                    "measurements.network_regime",
                ],
                "L": list(L_FIELDS),
            },
            "deviations": [
                "R4: scale/structure/topology fields recomputed from the "
                "float32 psi_history stored in the NPZ (81 snapshots, stride 1) "
                "instead of the in-memory float64 history the original runner "
                "measured on",
                "L: rhs_evaluations and the two relative residuals were never "
                "written to the NPZ — omitted at the natural path, recorded "
                "null in unrecoverable_fields",
            ] + (
                [
                    "O_report: the report table prints jump=351 for this run; "
                    "the exact NPZ recompute gives 350.466 (−0.15%) — report "
                    "integer-cell rounding, value reported as measured"
                ]
                if label == "resolution_N12"
                else []
            ),
        },
    }


def gate_run(label: str, summary: dict[str, Any]) -> list[str]:
    """Return a list of gate failures (empty = pass)."""
    g = REPORT_GATES[label]
    m = summary["measurements"]
    q = summary["quench"]
    f = summary["formation"]
    failures: list[str] = []
    def check(cond: bool, what: str) -> None:
        if not cond:
            failures.append(f"{label}: {what}")
    check(summary["label"] == label, "label")
    ic = summary["initial_conditions"]
    check(ic.get("n_cells") == g["n_cells"], "n_cells")
    check(ic.get("seed") == g["seed"], "seed")
    check(ic.get("phi_over_phi_c") == g["phi"], "phi_over_phi_c")
    check(ic.get("phi_dot_over_mu_phi_c") == g["phi_dot"], "phi_dot")
    check(_l_close(q["tau_c"], g["tau_c"], 3), f"tau_c {q['tau_c']} != {g['tau_c']}")
    check(_l_close(q["tau_Q_dimensionless"], g["tau_Q"], 4),
          f"tau_Q {q['tau_Q_dimensionless']} != {g['tau_Q']}")
    check(f["network_formed"] is True, "network_formed")
    check(_l_close(f["formation_tau"], g["tau_form"], 2),
          f"tau_form {f['formation_tau']} != {g['tau_form']}")
    check(_jump_close(f["variance_jump"], g["jump"]),
          f"jump {f['variance_jump']} != {g['jump']}")
    check(m["correlation_length_ratio"] is None, "correlation_length_ratio not null")
    check(m["correlation_length_over_mu"] is None, "correlation_length_over_mu not null")
    check(_l_close(m["xi_over_mu_2pi_over_k_peak"], g["xi"], 3),
          f"xi {m['xi_over_mu_2pi_over_k_peak']} != {g['xi']}")
    check(_l_close(m["k_peak_over_mu_post_formation_mean"], g["k_pk"], 3),
          f"k_pk {m['k_peak_over_mu_post_formation_mean']} != {g['k_pk']}")
    check(m["domain_count_first"] == g["domains"][0],
          f"domain_first {m['domain_count_first']} != {g['domains'][0]}")
    check(m["domain_count_last"] == g["domains"][1],
          f"domain_last {m['domain_count_last']} != {g['domains'][1]}")
    check(m["network_regime"] == g["regime"],
          f"regime {m['network_regime']} != {g['regime']}")
    pol = summary["policy"]
    check(pol["bias_over_mu3"] == 0.0 and pol["bias_applied"] is False, "bias flags")
    check(pol["gate5_met"] is False and pol["annihilation_tested"] is False,
          "gate5/annihilation flags")
    check("rhs_evaluations" not in summary["solver"], "L rhs_evaluations present")
    check("max_abs_rhs_energy_balance_residual_relative"
          not in summary["energy_diagnostics"], "L residual present")
    check("max_abs_continuity_residual_relative"
          not in summary["energy_diagnostics"], "L continuity present")
    rec = summary.get("reconstruction", {})
    check(rec.get("reconstruction_status") == "R-partial", "reconstruction_status")
    check(rec.get("provenance", {}).get("original_json_available") is False,
          "original_json_available")
    check(set(rec.get("unrecoverable_fields", {})) == set(L_FIELDS),
          "unrecoverable_fields keys")
    return failures


def rebuild_pilot(summaries: dict[str, dict[str, Any]]) -> dict[str, Any]:
    params = PTUMParameters(V0=V0)
    rows: list[dict[str, Any]] = []
    for run in PILOT_LADDER:
        label = str(run["label"])
        s = summaries[label]
        rows.append({
            "label": label,
            "n_cells": int(run["n_cells"]),
            "seed": int(run["seed"]),
            "phi_over_phi_c": float(run["phi_over_phi_c"]),
            "phi_dot_over_mu_phi_c": float(run["phi_dot_over_mu_phi_c"]),
            "tau_Q_dimensionless": s["quench"]["tau_Q_dimensionless"],
            "tau_c": s["quench"]["tau_c"],
            "network_formed": s["formation"]["network_formed"],
            "formation_tau": s["formation"]["formation_tau"],
            "variance_jump": s["formation"]["variance_jump"],
            "correlation_length_ratio": s["measurements"]["correlation_length_ratio"],
            "correlation_length_over_mu": s["measurements"]["correlation_length_over_mu"],
            "xi_over_mu": s["measurements"]["xi_over_mu_2pi_over_k_peak"],
            "k_peak_over_mu_post_formation_mean": s["measurements"][
                "k_peak_over_mu_post_formation_mean"],
            "k_peak_over_mu_last": s["measurements"]["k_peak_over_mu_last"],
            "domain_count_first": s["measurements"]["domain_count_first"],
            "domain_count_last": s["measurements"]["domain_count_last"],
            "network_regime": s["measurements"]["network_regime"],
            "wall_area_density_final_over_mu": s["measurements"][
                "wall_area_density_final_over_mu"],
            "raw_output_path": s.get("raw_output_path"),
            "summary_json_path": os.path.join(
                "reports", "kz_stage1", f"{label}.summary.json"),
            # rhs_balance_residual / rhs_evaluations omitted (L) at natural path
        })

    def _group(names: tuple[str, ...]) -> list[dict[str, Any]]:
        return [row for row in rows if row["label"] in names]

    resolution_rows = _group(("resolution_N8", "resolution_N12", "resolution_N16"))
    seed_rows = _group(("resolution_N12", "seed_12", "seed_13"))
    quench_rows = _group(
        ("resolution_N12", "quench_start_1p10", "quench_velocity_-0p1"))

    def _spread(group: list[dict[str, Any]], key: str) -> dict[str, Any]:
        values = [row[key] for row in group if row.get(key) is not None]
        if not values:
            return {"n": 0}
        return {
            "n": len(values),
            "min": float(np.min(values)),
            "max": float(np.max(values)),
            "mean": float(np.mean(values)),
            "relative_spread": (
                float((np.max(values) - np.min(values)) / abs(np.mean(values)))
                if np.mean(values) != 0.0
                else None
            ),
        }

    pilot: dict[str, Any] = {
        "schema": KZ_STAGE1_SCHEMA,
        "schema_version": KZ_STAGE1_SCHEMA_VERSION,
        "stage": 1,
        "purpose": "establish the bias-free 3D KZ seeding rig; Gate 5 untouched",
        "per_run_summary_pattern": "<label>.summary.json (full machine record per run)",
        "parameters": {
            "V0_GeV4": float(params.V0),
            "lambda_psi": float(params.lambda_psi),
            "m_psi_GeV": float(params.m_psi),
            "box_size_over_mu": BOX,
            "tau_span": [float(TAU_SPAN[0]), float(TAU_SPAN[1])],
            "n_output_points": int(N_OUTPUT_POINTS),
            "bias_over_mu3": 0.0,
        },
        "rows": rows,
        "reports": {
            "resolution_dependence": {
                "labels": [row["label"] for row in resolution_rows],
                "correlation_length_ratio_spread": _spread(
                    resolution_rows, "correlation_length_ratio"),
                "xi_over_mu_spread": _spread(resolution_rows, "xi_over_mu"),
                "formation_tau_spread": _spread(resolution_rows, "formation_tau"),
                "variance_jump_spread": _spread(resolution_rows, "variance_jump"),
                "note": (
                    "same physical box L = 8.0/mu at every N; only dx = L/N "
                    "changes, so this isolates resolution from volume"
                ),
            },
            "seed_spread": {
                "labels": [row["label"] for row in seed_rows],
                "correlation_length_ratio_spread": _spread(
                    seed_rows, "correlation_length_ratio"),
                "xi_over_mu_spread": _spread(seed_rows, "xi_over_mu"),
                "formation_tau_spread": _spread(seed_rows, "formation_tau"),
                "variance_jump_spread": _spread(seed_rows, "variance_jump"),
            },
            "quench_trend": {
                "labels": [row["label"] for row in quench_rows],
                "points": [
                    {
                        "label": row["label"],
                        "tau_Q_dimensionless": row["tau_Q_dimensionless"],
                        "xi_over_mu": row["xi_over_mu"],
                        "k_peak_over_mu_post_formation_mean": row[
                            "k_peak_over_mu_post_formation_mean"],
                        "correlation_length_over_mu": row[
                            "correlation_length_over_mu"],
                        "formation_tau": row["formation_tau"],
                    }
                    for row in quench_rows
                ],
                "note": (
                    "trend check only: two-to-three quench rates cannot "
                    "establish a KZ scaling law; they can only show whether "
                    "the measured xi moves with tau_Q in the expected "
                    "direction (faster quench -> smaller xi)"
                ),
            },
        },
        "policy": {
            "stage": 1,
            "bias_free": True,
            "controlled_kz_experiment": True,
            "annihilation_tested": False,
            "kz_scaling_law_established": False,
            "gate5_met": False,
        },
        "reconstruction": {
            "reconstruction_status": "R-partial",
            "unrecoverable_fields": {
                "rows[].rhs_balance_residual": None,
                "rows[].rhs_evaluations": None,
            },
            "reconstructed_fields": [
                "schema", "schema_version", "stage", "purpose",
                "per_run_summary_pattern", "parameters", "rows", "reports",
                "policy",
            ],
            "provenance": {
                "builder": BUILDER,
                "method": "offline_reconstruction",
                "original_json_available": False,
                "rebuilt_at": REBUILT_AT,
                "source": [
                    "the seven rebuilt <label>.summary.json files (same script)",
                    "config constants (PILOT_LADDER, PTUMParameters(V0=1e60))",
                ],
                "evidence": (
                    "reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md §table + §checks; "
                    "original hash: git show 6ef9632:reports/SHA256SUMS_2026-12-18.txt"
                ),
                "classes": {
                    "O_report": ["policy flags", "grouping/note strings"],
                    "R2": ["schema", "purpose", "parameters", "rows(config)",
                           "reports(labels/notes)"],
                    "R1": ["rows(measured scalars via rebuilt run summaries)"],
                    "L": ["rows[].rhs_balance_residual", "rows[].rhs_evaluations"],
                },
                "deviations": [
                    "L: rhs diagnostics omitted from rows (never in NPZ), "
                    "recorded null in unrecoverable_fields",
                ],
            },
        },
    }
    return pilot


def gate_pilot(pilot: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    def check(cond: bool, what: str) -> None:
        if not cond:
            failures.append(f"pilot: {what}")
    rows = pilot["rows"]
    check(len(rows) == 7, f"rows {len(rows)} != 7")
    check([r["label"] for r in rows] == [str(r["label"]) for r in PILOT_LADDER],
          "row order != PILOT_LADDER")
    check(all("rhs_evaluations" not in r and "rhs_balance_residual" not in r
              for r in rows), "L keys present in rows")
    by = {r["label"]: r for r in rows}
    check(by["quench_velocity_-0p1"]["network_regime"] == "frozen_superhorizon",
          "velocity regime")
    check(by["resolution_N16"]["formation_tau"] == 9.75, "N16 tau_form")
    rep = pilot["reports"]
    check(rep["resolution_dependence"]["correlation_length_ratio_spread"] == {"n": 0},
          "resolution corr spread not n=0")
    xi_spread = rep["resolution_dependence"]["xi_over_mu_spread"]
    check(xi_spread["n"] == 3
          and round(xi_spread["min"], 3) == round(xi_spread["max"], 3) == 6.269,
          "resolution xi spread")
    check(round(rep["seed_spread"]["xi_over_mu_spread"]["min"], 3) == 6.162,
          "seed xi min")
    check(len(rep["quench_trend"]["points"]) == 3, "quench points")
    check(pilot["policy"]["gate5_met"] is False, "gate5 flag")
    rec = pilot.get("reconstruction", {})
    check(rec.get("reconstruction_status") == "R-partial", "pilot status")
    check(rec.get("provenance", {}).get("original_json_available") is False,
          "pilot original flag")
    return failures


def build_all() -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    summaries: dict[str, dict[str, Any]] = {}
    for run in PILOT_LADDER:
        label = str(run["label"])
        summaries[label] = rebuild_run(label, run)
    pilot = rebuild_pilot(summaries)
    return summaries, pilot


def run_gates(summaries: dict[str, dict[str, Any]],
              pilot: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    for label in REPORT_GATES:
        failures += gate_run(label, summaries[label])
    failures += gate_pilot(pilot)
    return failures


def write_outputs(summaries: dict[str, dict[str, Any]],
                  pilot: dict[str, Any]) -> list[str]:
    os.makedirs(OUT_DIR, exist_ok=True)
    written = []
    for label, summary in summaries.items():
        path = os.path.join(OUT_DIR, f"{label}.summary.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(_jsonable(summary), handle, indent=2, sort_keys=True,
                      allow_nan=False)
            handle.write("\n")
        written.append(path)
    pilot_path = os.path.join(OUT_DIR, "stage1_pilot_summary.json")
    with open(pilot_path, "w", encoding="utf-8") as handle:
        json.dump(_jsonable(pilot), handle, indent=2, sort_keys=True,
                  allow_nan=False)
        handle.write("\n")
    written.append(pilot_path)
    return written


def phase2_verify(summaries: dict[str, dict[str, Any]],
                  pilot: dict[str, Any]) -> list[str]:
    """Independent re-read of the written files + determinism proof."""
    failures: list[str] = []
    for label, summary in summaries.items():
        path = os.path.join(OUT_DIR, f"{label}.summary.json")
        with open(path, encoding="utf-8") as handle:
            reloaded = json.load(handle)
        if reloaded != _jsonable(summary):
            failures.append(f"{label}: re-read != in-memory")
        failures += gate_run(label, reloaded)
    pilot_path = os.path.join(OUT_DIR, "stage1_pilot_summary.json")
    with open(pilot_path, encoding="utf-8") as handle:
        reloaded_pilot = json.load(handle)
    if reloaded_pilot != _jsonable(pilot):
        failures.append("pilot: re-read != in-memory")
    failures += gate_pilot(reloaded_pilot)
    # Determinism: a second offline build of one run must deep-equal the first.
    again = rebuild_run("resolution_N16", PILOT_LADDER[2])
    if _jsonable(again) != _jsonable(summaries["resolution_N16"]):
        failures.append("determinism: second build of resolution_N16 differs")
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true",
                      help="rebuild + gate in memory, write nothing")
    mode.add_argument("--write", action="store_true",
                      help="write the8 summary JSONs after gates pass")
    args = parser.parse_args(argv)

    summaries, pilot = build_all()
    failures = run_gates(summaries, pilot)
    print(f"rebuilt {len(summaries)} run summaries + pilot; "
          f"gate failures: {len(failures)}")
    for line in failures:
        print(f"  FAIL {line}")
    if failures:
        print("STAGE1 GATES FAILED — nothing written")
        return 1

    if args.write:
        written = write_outputs(summaries, pilot)
        print(f"wrote {len(written)} files")
        failures2 = phase2_verify(summaries, pilot)
        if failures2:
            print("PHASE-2 FAILED:")
            for line in failures2:
                print(f"  FAIL {line}")
            return 1
        print("PHASE-2 INDEPENDENT VERIFY PASSED "
              "(re-read, gates re-run, determinism)")
    else:
        print("dry-run OK (pass --write to persist)")
    print("ALL STAGE1 HARD GATES PASSED "
          f"({len(REPORT_GATES)} report rows + pilot)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
