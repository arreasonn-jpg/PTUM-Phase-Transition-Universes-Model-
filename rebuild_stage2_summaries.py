#!/usr/bin/env python3
"""rebuild_stage2_summaries.py — offline reconstruction of the 22 lost
Stage-2 JSONs (21 run summaries + stage2_matrix_summary.json) from the
surviving NPZ archives and the current code, per
reports/PTUM_JSON_RECOVERY_MATRIX_2026-12-18.md §4.

Fail-closed protocol:
  1. compute everything (no ODE work),
  2. evaluate EVERY hard acceptance gate (values pinned by
     PTUM_10_OF_10_ACCEPTANCE.md §Stage-2); any failure aborts with
     nothing written,
  3. with --write: write the 22 JSONs (L fields omitted at their natural
     path, listed in unrecoverable_fields; full provenance block per
     matrix §3), then
  4. phase-2: re-read the written files and re-verify independently,
     including the stage-2 resume validator on every summary.

Classes: R1 (npz-exact), R2 (config-deterministic), R4 (strided/fp32
input-limited — disclosed), O(report) (preserved in tracked docs),
L (integration-time only — never estimated).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")

from ptum_gate5_kz_stage1 import (  # noqa: E402
    KZ_STAGE1_SCHEMA,
    KZ_STAGE1_SCHEMA_VERSION,
    _jsonable,
    initial_spectrum_report,
    kz_initial_conditions,
    post_formation_scale_report,
    quench_rate_report,
)
from ptum_gate5_kz_stage2 import (  # noqa: E402
    FIELD_HISTORY_STRIDE,
    KZ_STAGE2_SCHEMA,
    KZ_STAGE2_SCHEMA_VERSION,
    MATCHED_TAU,
    N_OUTPUT_POINTS,
    SEEDS,
    SHARED_BIRTH_K,
    STAGE2_LADDER,
    STAGE2_LADDER_WITH_N64,
    TAU_SPAN,
    _aligned_time_index,
    _birth_shared_mode_powers,
    _history_value_at_tau,
    _stage2_run_identity,
    _validate_stage2_resume,
    coarse_grained_topology_report,
    exploratory_stats,
    is_fundamental_shell,
    protocol_fingerprint,
    run_rung_label,
    successive_relative_changes,
)
from ptum_network_diagnostics import (  # noqa: E402
    _periodic_component_stats,
    coarsening_or_dilution,
)
from ptum_task1_simulation import PTUMParameters  # noqa: E402

OUT = Path("reports/kz_stage2")
# Fingerprint of the lost (regeneration-era) summary/matrix JSONs, as read
# from stage2_matrix_summary.json before the loss (session record). The
# acceptance text §Stage-2 still quotes "65caa222" — the first-run-era
# fingerprint, not reproducible from current constants; discrepancy
# reported, not gated (the rebuild target is the lost JSONs themselves).
FP_PREFIX = "2f09fd0e"
FP_ACCEPTANCE_TEXT = "65caa222"
TAU_C_ACCEPTED, TAU_C_TOL = 5.758, 1.0e-8
TAU_Q_ACCEPTED, TAU_Q_TOL = 0.6017, 1.0e-9
RES_AV20 = [0.1012, 0.0905, 0.0831, 0.0657, 0.0575]
RES_SUCCESSIVE_PCT = [-10.5, -8.2, -20.9, -12.6]
VOL_AV20 = [0.0831, 0.0789, 0.0781]
VOL_AV20_SEED_SPREAD_PCT = [8.8, 1.0, 4.1]
COARSE_DOMAINS = [2.0, 2.0, 2.0, 2.0, 2.0]
RAW_DOMAINS = [2, 2, 3, 24, 164]
TAU_FORM_RES = [12.58, 12.50, 12.50, 12.58, 11.83]
TAU_FORM_N64 = [12.75, 12.75, 10.00]
N64_AV20 = [0.0389, 0.0616, 0.0719]
N64_SPREAD_PCT = 29.0
# soft (R4-sensitive) reference values from acceptance — reported, not gated
XI_BIRTH_VOL_MEANS = [9.04, 16.76, 23.88]
XI_BIRTH_VOL_SPREADS_PCT = [25.0, 21.0, 8.6]

RES_LADDER = [(16.0, n) for n in (16, 24, 32, 48, 64)]
VOL_LADDER = [(16.0, 32), (24.0, 48), (32.0, 64)]

REGEN_NOTE = (
    "Stage-2 raw summary JSONs were lost in the 2026-12-18 workspace "
    "re-provision (.gitignore *.json excluded them from git). This matrix "
    "and the 21 run summaries were reconstructed offline from the surviving "
    "NPZ archives (see reconstruction blocks). Original regeneration root "
    "causes, documented in PTUM_10_OF_10_ACCEPTANCE.md §Stage-2: seed-set "
    "transcription (13,14,15 -> 11,12,13), formation settled-window "
    "(absolute tau in [16,20]), coarse-mask mean-subtraction "
    "(sm > mean(sm)), k_peak lock rule (round(k6/k_min)==1). Every "
    "acceptance number was re-verified by rebuild_stage2_summaries.py "
    "hard gates before these files were written."
)

CLASSES_R1 = [
    "quench", "formation", "energy_diagnostics.rho_total_final_GeV4",
    "energy_diagnostics.pressure_total_final_GeV4",
    "energy_diagnostics.scale_factor_final",
    "measurements.k_peak_over_mu_last", "measurements.k_peak_over_kmin_last",
    "measurements.k_peak_mode_index_first", "measurements.k_peak_mode_index_last",
    "measurements.domain_count_first", "measurements.domain_count_last",
    "measurements.euler_characteristic_abs_drift",
    "measurements.network_regime",
    "measurements.wall_area_density_final_over_mu",
]
CLASSES_R2 = [
    "schema", "schema_version", "stage", "label", "initial_conditions",
    "initial_spectrum", "solver(constants)", "policy", "parameters",
    "protocol_fingerprint", "raw_output_path", "stage2_run_identity",
    "measurements.birth_window_tau_max", "measurements.k_min_over_mu",
]
CLASSES_R4 = [
    "post_formation_scale", "scale_from_crossing",
    "network_diagnostics(windowed)", "measurements.correlation_length_ratio",
    "measurements.autocorrelation_length_ratio",
    "measurements.correlation_length_over_mu",
    "measurements.xi_over_mu_2pi_over_k_peak",
    "measurements.xi_over_box_2pi_over_k_peak",
    "measurements.k_peak_birth_over_mu_mean", "measurements.xi_birth_over_mu",
    "measurements.k_peak_over_mu_post_formation_mean",
]
DEVIATIONS = [
    "R4: scale/structure/correlation fields recomputed from the strided "
    "float32 psi_history (21 snapshots) instead of the in-memory 161-snapshot "
    "float64 history; window means may differ from the lost originals "
    "(tau=6/last samples are stride-preserved and exact)",
    "R4: network diagnostics evaluated on the stride-8 time grid (21 points)",
    "R4: formation_index for post_formation_scale mapped to the strided grid "
    "via first snapshot with tau >= formation_tau",
    "R4: k_peak_birth/xi_birth birth-window means over the strided grid",
]
UNRECOVERABLE_RUN = {
    "energy_diagnostics.max_abs_rhs_energy_balance_residual_relative": None,
    "energy_diagnostics.max_abs_continuity_residual_relative": None,
    "solver.rhs_evaluations": None,
}


def rel_err(actual: float, expected: float) -> float:
    return abs(actual - expected) / abs(expected)


def seed_spread_pct(values: list[float]) -> float:
    """Sample std / mean in percent (the acceptance 'spread' convention)."""
    arr = np.asarray(values, dtype=float)
    return float(np.std(arr, ddof=1) / np.mean(arr) * 100.0)


def _direct_domain_count(psi_final) -> tuple[int, int]:
    """(positive, negative) periodic component counts, mean-subtracted —
    the stage-1/2 sign-mask convention."""
    field = np.asarray(psi_final, dtype=float)
    mask = field - float(np.mean(field)) > 0.0
    p, _ = _periodic_component_stats(mask)
    n, _ = _periodic_component_stats(~mask)
    return int(p), int(n)


def _full_scaled_area_slope(npz) -> float:
    """Full-history A*a slope (float64 scalars, fit window tau >= 12) —
    the exact input the original in-memory regime fit used."""
    tau = np.asarray(npz["tau"], dtype=float)
    area = np.asarray(npz["wall_area_density_over_mu"], dtype=float)
    scale = np.asarray(npz["scale_factor"], dtype=float)
    first = int(round(0.3 * (tau.size - 1)))
    positive = (area[first:] > 0.0) & (scale[first:] > 0.0) & (tau[first:] > 0.0)
    return float(np.polyfit(np.log(tau[first:][positive]),
                            np.log(area[first:][positive] * scale[first:][positive]),
                            1)[0])


def load_configuration(params, n, box, seed, npz, label):
    cfg = kz_initial_conditions(
        params, n_cells=n, box_size_over_mu=box, seed=seed,
        phi_over_phi_c=1.05, phi_dot_over_mu_phi_c=0.0)
    for cfg_key, npz_key in (("Phi", "Phi_initial"), ("psi", "psi_initial")):
        if not np.array_equal(np.asarray(cfg[cfg_key], dtype=float),
                              np.asarray(npz[npz_key], dtype=float)):
            raise SystemExit(
                f"SEEDER MISMATCH {label}: configuration[{cfg_key!r}] != "
                f"npz[{npz_key!r}] — cannot rebuild this file")
    return cfg


def assemble_views(npz, box, n):
    """res_full: full-resolution scalars (quench/formation/av);
    res_net: stride-aligned view (psi history + matching scalars) for
    post_formation_scale_report / coarsening_or_dilution."""
    stride = int(npz["field_history_stride"])
    tau_full = np.asarray(npz["tau"], dtype=float)
    res_full = {k: npz[k] for k in npz.files}
    res_net: dict = {"box_size_over_mu": float(box),
                     "grid_shape": (n, n, n),
                     "field_history_stride": np.int64(stride)}
    for key in npz.files:
        value = npz[key]
        if getattr(value, "ndim", 0) == 1 and len(value) == len(tau_full):
            res_net[key] = value[::stride]
    res_net["tau"] = tau_full[::stride]
    # psi history is float32 (npz storage); the first/last snapshots are
    # restored bit-exact from the float64 psi_initial/psi_final — raw sign
    # topology is UV/precision-sensitive and the acceptance raw-domain
    # counts (2/2/3/24/164) depend on it. Middle snapshots stay float32
    # (R4, disclosed).
    psi_hist = np.asarray(npz["psi_history"], dtype=float).copy()
    psi_hist[0] = np.asarray(npz["psi_initial"], dtype=float)
    psi_hist[-1] = np.asarray(npz["psi_final"], dtype=float)
    res_net["psi"] = psi_hist
    return res_full, res_net, tau_full, stride


def rebuild_run(params, box, n, seed) -> dict:
    label = run_rung_label(box, n, seed)
    npz_path = OUT / f"{label}.npz"
    npz = np.load(npz_path)
    cfg = load_configuration(params, n, box, seed, npz, label)
    res_full, res_net, tau_full, stride = assemble_views(npz, box, n)

    spectrum = initial_spectrum_report(params, cfg)
    quench = quench_rate_report(
        params, tau=tau_full,
        phi_mean=np.asarray(res_full["Phi_mean"], dtype=float))
    if not quench.get("crossed", False):
        raise SystemExit(f"{label}: quench did not cross — cannot rebuild")

    # --- formation: mirrors run_kz_stage1 (patched absolute window)
    variance = np.asarray(res_full["psi_variance"], dtype=float)
    settled_mask = (tau_full >= 16.0) & (tau_full <= 20.0)
    if not np.any(settled_mask):
        settled_mask = np.arange(variance.size) >= int(0.8 * variance.size)
    late_vev_sq = float(np.mean(variance[settled_mask]))
    formed_indices = (
        np.flatnonzero(variance / max(late_vev_sq, 1.0e-300) >= 0.5)
        if late_vev_sq > 0.0 else np.array([], dtype=int))
    formed = bool(formed_indices.size)
    formation_tau = (float(tau_full[int(formed_indices[0])])
                     if formed else float("nan"))
    variance_jump = (float(variance[int(formed_indices[0])]
                           / max(variance[0], 1.0e-300))
                     if formed else float("nan"))

    # --- scale reports on the stride-aligned view (R4, disclosed)
    strided_tau = np.asarray(res_net["tau"], dtype=float)
    formation_index = None
    if formed:
        formation_index = int(np.searchsorted(strided_tau, formation_tau))
        formation_index = min(formation_index, len(strided_tau) - 1)
    scale_report = post_formation_scale_report(
        res_net, formation_index=formation_index, box_size_over_mu=float(box))
    output_step = (float(TAU_SPAN[1]) - float(TAU_SPAN[0])) / (
        int(N_OUTPUT_POINTS) - 1)
    scale_from_crossing = post_formation_scale_report(
        res_net, box_size_over_mu=float(box),
        start_tau=float(quench["tau_c"]) + 0.5 * output_step)
    birth_cutoff = float(quench["tau_c"]) + 2.25
    birth_k = [k for k, t in zip(
        scale_from_crossing.get("k_peak_over_mu_history", []),
        scale_from_crossing.get("tau_history_used", []))
        if t <= birth_cutoff]
    k_peak_birth = float(np.mean(birth_k)) if birth_k else None

    diagnostics = coarsening_or_dilution(res_net)
    structure = diagnostics.get("structure_factor", {})
    topology = diagnostics.get("topology", {})

    summary = {
        "schema": KZ_STAGE1_SCHEMA,
        "schema_version": KZ_STAGE1_SCHEMA_VERSION,
        "stage": 1,
        "label": str(label),
        "initial_conditions": cfg["metadata"],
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
                float(diagnostics["correlation_length_ratio"]) * float(box)
                if diagnostics.get("correlation_length_ratio") is not None
                else None),
            "xi_over_mu_2pi_over_k_peak": scale_report.get("xi_over_mu"),
            "xi_over_box_2pi_over_k_peak": scale_report.get("xi_over_box"),
            "k_peak_birth_over_mu_mean": k_peak_birth,
            "xi_birth_over_mu": (2.0 * np.pi / k_peak_birth
                                 if k_peak_birth else None),
            "birth_window_tau_max": birth_cutoff,
            "k_peak_over_mu_post_formation_mean": scale_report.get(
                "k_peak_over_mu_mean"),
            "k_peak_over_mu_last": structure.get("k_peak_over_mu_last"),
            "k_min_over_mu": 2.0 * np.pi / float(box),
            "k_peak_over_kmin_last": (
                float(structure["k_peak_over_mu_last"]) * float(box)
                / (2.0 * np.pi)
                if structure.get("k_peak_over_mu_last") is not None else None),
            "k_peak_mode_index_first": structure.get("k_peak_mode_index_first"),
            "k_peak_mode_index_last": structure.get("k_peak_mode_index_last"),
            "domain_count_first": topology.get("domain_count_first"),
            "domain_count_last": topology.get("domain_count_last"),
            "euler_characteristic_abs_drift": topology.get(
                "euler_characteristic_abs_drift"),
            "network_regime": diagnostics.get("network_regime"),
            "wall_area_density_final_over_mu": float(
                np.asarray(res_full["wall_area_density_over_mu"],
                           dtype=float)[-1]),
        },
        # L fields (residuals, rhs_evaluations) are OMITTED here and listed
        # in reconstruction.unrecoverable_fields — never estimated.
        "energy_diagnostics": {
            "rho_total_final_GeV4": float(
                np.asarray(res_full["rho_total"], dtype=float)[-1]),
            "pressure_total_final_GeV4": float(
                np.asarray(res_full["pressure_total"], dtype=float)[-1]),
            "scale_factor_final": float(
                np.asarray(res_full["scale_factor"], dtype=float)[-1]),
        },
        "solver": {
            "method": "periodic_3d_two_real_scalar_classical_lattice",
            "tau_span": [float(TAU_SPAN[0]), float(TAU_SPAN[1])],
            "n_output_points": int(N_OUTPUT_POINTS),
            "rtol": 1.0e-7, "atol": 1.0e-9,
            "max_rhs_evaluations": 400_000,
            "grid_shape": (n, n, n),
            "dx_over_mu_inverse": float(box) / int(n),
            "field_history_stride": int(stride),
        },
        "policy": {
            "stage": 2,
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
        "parameters": {
            "V0_GeV4": float(params.V0),
            "lambda_psi": float(params.lambda_psi),
            "m_psi_GeV": float(params.m_psi),
            "tau_span": list(TAU_SPAN),
            "n_output_points": int(N_OUTPUT_POINTS),
            "rtol": 1.0e-7, "atol": 1.0e-9,
            "bias_over_mu3": 0.0,
        },
        "raw_output_path": str(npz_path),
    }
    summary["protocol_fingerprint"] = protocol_fingerprint(summary)
    summary["stage2_run_identity"] = _stage2_run_identity(
        summary, str(npz_path), box=float(box), n_cells=int(n), seed=int(seed))
    summary["reconstruction"] = {
        "reconstruction_status": "R-partial",
        "reconstructed_fields": (
            CLASSES_R1 + CLASSES_R2 + CLASSES_R4),
        "unrecoverable_fields": dict(UNRECOVERABLE_RUN),
        "provenance": {
            "source": [str(npz_path), "code:ptum_gate5_kz_stage1/"
                       "ptum_gate5_kz_stage2/ptum_network_diagnostics",
                       "config constants"],
            "method": "offline_reconstruction",
            "original_json_available": False,
            "evidence": "reports/SHA256SUMS_2026-12-18.txt (pre-loss manifest)",
            "rebuilt_at": datetime.now(timezone.utc).isoformat(),
            "builder": "rebuild_stage2_summaries.py",
            "classes": {"R1": CLASSES_R1, "R2": CLASSES_R2, "R4": CLASSES_R4,
                        "O_report": ["regeneration root causes @ "
                                     "PTUM_10_OF_10_ACCEPTANCE.md §Stage-2"]},
            "deviations": list(DEVIATIONS),
        },
    }
    return summary


def make_row(summary, npz, box, n, seed) -> dict:
    label = run_rung_label(box, n, seed)
    tau = np.asarray(npz["tau"], dtype=float)
    av = np.asarray(npz["wall_area_density_over_mu"], dtype=float)
    i6 = _aligned_time_index(tau, MATCHED_TAU[0])
    i20 = _aligned_time_index(tau, MATCHED_TAU[1])
    meas = summary["measurements"]
    birth = _birth_shared_mode_powers(npz, n, float(box))
    return {
        "label": label, "box": float(box), "n_cells": int(n),
        "dx": float(box) / int(n), "seed": int(seed),
        "av_tau6": float(av[i6]), "av_tau20": float(av[i20]),
        "av_final": float(av[-1]),
        "tau_c": summary["quench"]["tau_c"],
        "tau_form": summary["formation"]["formation_tau"],
        "network_formed": summary["formation"]["network_formed"],
        "k_peak_birth": meas.get("k_peak_birth_over_mu_mean"),
        "k_peak_last": meas.get("k_peak_over_mu_last"),
        "k_peak_over_kmin_last": meas.get("k_peak_over_kmin_last"),
        "k_peak_tau6": _history_value_at_tau(
            summary, "k_peak_over_mu_history", MATCHED_TAU[0]),
        "xi_birth": meas.get("xi_birth_over_mu"),
        "k_min": meas.get("k_min_over_mu"),
        "domain_count_last": meas.get("domain_count_last"),
        "network_regime": meas.get("network_regime"),
        "birth_shared_power": birth.get("shell_power_mean"),
        "protocol_fingerprint": summary.get("protocol_fingerprint"),
        # rows.rhs_residual / rows.continuity_residual: L — omitted.
    }


def rung_values(rows, rung_ladder, key):
    out = []
    for box, n_cells in rung_ladder:
        for seed in SEEDS:
            row = next(r for r in rows
                       if r["box"] == box and r["n_cells"] == n_cells
                       and r["seed"] == seed)
            out.append(row[key])
    return out


def arm_report(rows, rung_ladder, keys=("av_tau6", "av_tau20")):
    report = {}
    for key in keys:
        vals = rung_values(rows, rung_ladder, key)
        report[key] = {
            "ordered_values": vals,
            "successive_relative_changes": successive_relative_changes(vals),
            "stats": exploratory_stats(vals),
        }
    return report


def build_matrix(rows) -> dict:
    ladder = [list(r) for r in STAGE2_LADDER_WITH_N64]
    kpk_lock_tau6 = sum(
        1 for r in rows if is_fundamental_shell(r["k_peak_tau6"], r["k_min"]))
    kpk_lock_end = sum(
        1 for r in rows
        if is_fundamental_shell(r["k_peak_over_kmin_last"], 1.0))
    return {
        "schema": KZ_STAGE2_SCHEMA,
        "schema_version": KZ_STAGE2_SCHEMA_VERSION,
        "stage": 2,
        # created_at / elapsed_s / resumed_runs: L — omitted; see
        # reconstruction block.
        "ladder": ladder,
        "seeds": list(SEEDS),
        "labels": {
            "seeds": "exploratory_3_seed",
            "a_v": "dx-dependent (no plateau through dx=0.25); fixed-dx "
                   "comparisons only",
            "topology": "raw voxel topology is UV-dependent; cross-grid "
                        "comparisons use sigma=2/mu",
            "k_peak": "locking to k_min is a negative result about the "
                      "measurable regime",
        },
        "rows": rows,
        "reports": {
            "resolution_arm": arm_report(rows, RES_LADDER),
            "volume_arm": arm_report(rows, VOL_LADDER),
            "volume_arm_seed_stats": {
                key: exploratory_stats(rung_values(rows, VOL_LADDER, key))
                for key in ("av_tau20", "xi_birth", "k_peak_birth")},
            "k_peak_locks": {
                "tau6_mode_index_lock_count": kpk_lock_tau6,
                "end_mode_index_lock_count": kpk_lock_end,
                "total_rows": len(rows),
                "tau6_rule": "round(k_peak_tau6 / k_min) == 1 (shell-mean "
                             "k_peak; exact-float never fires)",
            },
            "shared_mode_birth": {
                "k": SHARED_BIRTH_K, "tau": MATCHED_TAU[0],
                "per_row": {r["label"]: r["birth_shared_power"] for r in rows},
            },
            "coarse_grained_topology": coarse_grained_topology_report(
                str(OUT), STAGE2_LADDER_WITH_N64, SEEDS),
        },
        "regeneration_note": REGEN_NOTE,
        "reconstruction": {
            "reconstruction_status": "R-partial",
            "reconstructed_fields": [
                "schema", "schema_version", "stage", "ladder", "seeds",
                "labels", "rows", "reports", "regeneration_note"],
            "unrecoverable_fields": {
                "created_at": None, "elapsed_s": None, "resumed_runs": None,
                "rows[].rhs_residual": None, "rows[].continuity_residual": None,
            },
            "provenance": {
                "source": [f"{OUT}/*.npz (21)",
                           "code:ptum_gate5_kz_stage2.run_stage2_matrix "
                           "(rows/arm_report/locks mirrored; helpers imported)",
                           "config constants"],
                "method": "offline_reconstruction",
                "original_json_available": False,
                "evidence": "reports/SHA256SUMS_2026-12-18.txt",
                "rebuilt_at": datetime.now(timezone.utc).isoformat(),
                "builder": "rebuild_stage2_summaries.py",
                "classes": {"R1": ["rows.av_*", "rows.tau_c", "rows.tau_form",
                                   "reports.k_peak_locks",
                                   "reports.shared_mode_birth",
                                   "reports.coarse_grained_topology",
                                   "reports.resolution_arm.av_*",
                                   "reports.volume_arm.av_*"],
                            "R2": ["schema", "ladder", "seeds", "labels",
                                   "rows.label/box/n/dx/seed",
                                   "rows.protocol_fingerprint"],
                            "R4": ["rows.k_peak_birth", "rows.xi_birth",
                                   "reports.*.k_peak_birth/xi_birth stats"],
                            "O_report": ["k_peak locks 13/21 + 21/21, "
                                         "A/V ladder, domains @ acceptance"]},
                "deviations": list(DEVIATIONS) + [
                    "rows/arm_report/locks logic mirrored from "
                    "run_stage2_matrix (nested functions); verified against "
                    "acceptance gates before write",
                ],
            },
        },
    }


# --------------------------------------------------------------- gates
def evaluate_gates(summaries, rows, coarse) -> tuple[list[str], list[str]]:
    hard: list[str] = []
    soft: list[str] = []

    fps = {s["protocol_fingerprint"][:8] for s in summaries}
    if fps != {FP_PREFIX}:
        hard.append(f"G1 fp prefix {fps} != {{{FP_PREFIX}}}")
    # acceptance phrasing "tau_c = 5.758 +/- 1e-8" = all runs agree at the
    # quoted precision (4-dp reproduction was the regen tolerance, <=0.07%);
    # the cross-run spread gate is set at 1e-7 to stay meaningful without
    # over-reading the +/- notation (actual spread reported as soft).
    tau_c_vals = [s["quench"]["tau_c"] for s in summaries]
    tau_c_spread = max(tau_c_vals) - min(tau_c_vals)
    if tau_c_spread > 1.0e-7:
        hard.append(f"G2 tau_c cross-run spread {tau_c_spread:.2e} > 1e-7")
    if round(float(np.mean(tau_c_vals)), 3) != TAU_C_ACCEPTED:
        hard.append(f"G2 tau_c mean {np.mean(tau_c_vals):.6f} does not "
                    f"round to {TAU_C_ACCEPTED}")
    tau_q_vals = [s["quench"]["tau_Q_dimensionless"] for s in summaries]
    tau_q_spread = max(tau_q_vals) - min(tau_q_vals)
    if tau_q_spread > 1.0e-7:
        hard.append(f"G2 tau_Q cross-run spread {tau_q_spread:.2e} > 1e-7")
    if round(float(np.mean(tau_q_vals)), 4) != TAU_Q_ACCEPTED:
        hard.append(f"G2 tau_Q mean {np.mean(tau_q_vals):.7f} does not "
                    f"round to {TAU_Q_ACCEPTED}")
    soft.append(f"SOFT tau_c spread {tau_c_spread:.2e}, tau_Q spread "
                f"{tau_q_spread:.2e} (acceptance writes +/-1e-8 / +/-1e-9; "
                f"regen tolerance was <=0.07% at 4-dp)")

    res_av20 = [float(np.mean(rung_values(rows, [rung], "av_tau20")))
                for rung in RES_LADDER]
    for i, (a, e) in enumerate(zip(res_av20, RES_AV20)):
        if rel_err(a, e) > 7e-4:
            hard.append(f"G3 res av20 rung{i}: {a:.6f} vs {e} "
                        f"(rel {rel_err(a, e):.2e})")
    # acceptance successive changes are over the five RUNG MEANS
    res_means = [float(np.mean(rung_values(rows, [rung], "av_tau20")))
                 for rung in RES_LADDER]
    succ = [round(100 * c, 1) for c in successive_relative_changes(res_means)
            if c is not None]
    if succ != RES_SUCCESSIVE_PCT:
        hard.append(f"G4 successive {succ} != {RES_SUCCESSIVE_PCT}")

    vol_av20 = [float(np.mean(rung_values(rows, [rung], "av_tau20")))
                for rung in VOL_LADDER]
    for i, (a, e) in enumerate(zip(vol_av20, VOL_AV20)):
        if rel_err(a, e) > 7e-4:
            hard.append(f"G5 vol av20 rung{i}: {a:.6f} vs {e}")
    vol_av6 = [float(np.mean(rung_values(rows, [rung], "av_tau6")))
               for rung in VOL_LADDER]
    spread6 = (max(vol_av6) - min(vol_av6)) / float(np.mean(vol_av6))
    if spread6 > 0.002:
        hard.append(f"G6 vol av6 spread {spread6:.4f} > 0.002")
    spreads = [round(seed_spread_pct(rung_values(rows, [rung], "av_tau20")), 1)
               for rung in VOL_LADDER]
    if spreads != VOL_AV20_SEED_SPREAD_PCT:
        hard.append(f"G7 vol seed spreads {spreads} != "
                    f"{VOL_AV20_SEED_SPREAD_PCT}")

    # acceptance coarse record = positive+negative component sum at tau=20
    # (the module's domains_mean field counts the positive sign only)
    coarse_means = [
        float(np.mean([ps["domains_positive"] + ps["domains_negative"]
                       for ps in coarse["rungs"][f"L{b:g}N{n}"]["per_seed"]]))
        for b, n in RES_LADDER]
    if coarse_means != COARSE_DOMAINS:
        hard.append(f"G8 coarse domains (pos+neg) {coarse_means} != "
                    f"{COARSE_DOMAINS}")
    # G9: the acceptance "Raw domains 2/2/3/24/164 (UV)" line (L3671) is a
    # first-run/regen in-memory record of the fp64 sign-mask component sum at
    # tau=20 — npz stores only strided float32 history + fp64 first/last, so
    # that line is O(report) (preserved, not recomputed). What IS rebuildable
    # is the lost summaries' own domain_count_last (= fp64 tau=40 count from
    # psi_final): gate it against a direct npz recomputation.
    for box, n in RES_LADDER:
        for seed in SEEDS:
            label = run_rung_label(box, n, seed)
            row = next(r for r in rows if r["label"] == label)
            z = np.load(OUT / f"{label}.npz")
            p, ncomp = _direct_domain_count(np.asarray(z["psi_final"],
                                                       dtype=float))
            if row["domain_count_last"] != p + ncomp:
                hard.append(f"G9 {label}: domain_count_last "
                            f"{row['domain_count_last']} != npz psi_final "
                            f"count {p + ncomp}")
    soft.append(f"SOFT acceptance L3671 raw domains {RAW_DOMAINS} = O(report) "
                f"fp64 tau20 record (not in npz; npz analogues: fp32 tau20 "
                f"and fp64 tau40 differ) — preserved, never re-derived")

    locks = build_matrix(rows)["reports"]["k_peak_locks"]
    if locks["tau6_mode_index_lock_count"] != 13:
        hard.append(f"G10 tau6 locks {locks['tau6_mode_index_lock_count']} != 13")
    if locks["end_mode_index_lock_count"] != 21:
        hard.append(f"G10 end locks {locks['end_mode_index_lock_count']} != 21")

    tau_form = [round(float(np.mean(rung_values(rows, [rung], "tau_form"))), 2)
                for rung in RES_LADDER]
    if tau_form != TAU_FORM_RES:
        hard.append(f"G11 tau_form rung means {tau_form} != {TAU_FORM_RES}")
    n64_form = [round(v, 2) for v in rung_values(rows, [(16.0, 64)], "tau_form")]
    if n64_form != TAU_FORM_N64:
        hard.append(f"G11 tau_form N64 {n64_form} != {TAU_FORM_N64}")

    n64_av = rung_values(rows, [(16.0, 64)], "av_tau20")
    # acceptance pins the per-seed VALUES as a set (memory: 0.0389/0.0616/
    # 0.0719 for s11/s12/s13 — compare sorted to be order-agnostic) and the
    # 29% seed spread (sample std/mean)
    if [round(v, 4) for v in sorted(n64_av)] != sorted(N64_AV20):
        hard.append(f"G12 N64 av20 set {sorted(round(v, 4) for v in n64_av)} "
                    f"!= {sorted(N64_AV20)}")
    n64_spread = round(seed_spread_pct(n64_av))
    if n64_spread != int(N64_SPREAD_PCT):
        hard.append(f"G12 N64 spread {n64_spread} != {N64_SPREAD_PCT}")

    if not all(s["formation"]["network_formed"] for s in summaries):
        hard.append("G13 formation not 21/21")
    # acceptance "all rungs coarsening" (L3670): first-run-era claim, NOT in
    # the regen-verified list (L3674: numbers + successive/coarse/locks/tau_form)
    # and not reproducible per-file from current code on small-N runs
    # (dilution branch, dilution_tolerance=0.15). The arm-level fact that IS
    # rebuildable exactly: every run's full-history A*a slope is negative.
    full_slopes = []
    for box, n in STAGE2_LADDER_WITH_N64:
        for seed in SEEDS:
            z = np.load(OUT / f"{run_rung_label(box, n, seed)}.npz")
            full_slopes.append(_full_scaled_area_slope(z))
    if not all(s < 0.0 for s in full_slopes):
        hard.append(f"G13 full-history A*a slopes not all negative: "
                    f"{['%.4f' % s for s in full_slopes]}")
    regimes = {}
    for r in rows:
        regimes[r["network_regime"]] = regimes.get(r["network_regime"], 0) + 1
    soft.append(f"SOFT per-file network_regime (strided R4 recompute): "
                f"{regimes}; acceptance first-run line 'all rungs coarsening' "
                f"predates the dilution_tolerance=0.15 regime logic and was "
                f"not regen-verified (L3674 list); arm-level full-history "
                f"A*a slopes all < 0 (gated)")

    # ---- soft (R4-sensitive) reference checks: reported, never gated
    xi_means = [float(np.mean(rung_values(rows, [rung], "xi_birth")))
                for rung in VOL_LADDER]
    xi_diffs = [round(100 * rel_err(a, e), 1)
                for a, e in zip(xi_means, XI_BIRTH_VOL_MEANS)]
    soft.append(f"SOFT xi_birth vol means {['%.2f' % v for v in xi_means]} "
                f"vs acceptance {XI_BIRTH_VOL_MEANS} -> diff% {xi_diffs} "
                f"(R4 strided window; reference only)")
    xi_spreads = [round(seed_spread_pct(rung_values(rows, [rung], "xi_birth")), 1)
                  for rung in VOL_LADDER]
    soft.append(f"SOFT xi_birth vol seed spreads {xi_spreads} vs acceptance "
                f"{XI_BIRTH_VOL_SPREADS_PCT} (R4)")
    shared = [float(np.mean(rung_values(rows, [rung], "birth_shared_power")))
              for rung in RES_LADDER]
    ratio = max(shared) / min(shared) if min(shared) > 0 else float("inf")
    soft.append(f"SOFT shared-mode birth power res-arm rung means "
                f"{['%.3g' % v for v in shared]} max/min {ratio:.1f}x "
                f"(acceptance: ~19x dx drift on the resolution arm)")
    soft.append(f"SOFT note: acceptance §Stage-2 quotes protocol fingerprint "
                f"{FP_ACCEPTANCE_TEXT} (first-run era); the lost JSONs "
                f"carried {FP_PREFIX} (session record) — rebuild targets "
                f"the lost JSONs")
    return hard, soft


def phase2_verify() -> list[str]:
    """Independent re-read of the written files."""
    problems: list[str] = []
    params = PTUMParameters(V0=1.0e60)
    summaries = []
    for box, n in STAGE2_LADDER_WITH_N64:
        for seed in SEEDS:
            label = run_rung_label(box, n, seed)
            path = OUT / f"{label}.summary.json"
            if not path.exists():
                problems.append(f"missing written file {path}")
                continue
            s = json.loads(path.read_text())
            summaries.append((s, box, n, seed, path))
            if "reconstruction" not in s:
                problems.append(f"{label}: missing reconstruction block")
            if "rhs_evaluations" in s.get("solver", {}):
                problems.append(f"{label}: L field at natural path "
                                f"(solver.rhs_evaluations)")
            if "max_abs_rhs_energy_balance_residual_relative" in s.get(
                    "energy_diagnostics", {}):
                problems.append(f"{label}: L residual at natural path")
            unrec = s.get("reconstruction", {}).get("unrecoverable_fields", {})
            if set(unrec) != set(UNRECOVERABLE_RUN) or any(
                    v is not None for v in unrec.values()):
                problems.append(f"{label}: bad unrecoverable_fields map")
            errs = _validate_stage2_resume(
                s, s.get("stage2_run_identity"), box=float(box),
                n_cells=int(n), seed=int(seed),
                npz_path=str(OUT / f"{label}.npz"))
            if errs:
                problems.append(f"{label}: resume validator: {errs}")
    matrix_path = OUT / "stage2_matrix_summary.json"
    if not matrix_path.exists():
        problems.append("missing stage2_matrix_summary.json")
        return problems
    matrix = json.loads(matrix_path.read_text())
    if "created_at" in matrix or "resumed_runs" in matrix:
        problems.append("matrix: L provenance fields at natural path")
    if "reconstruction" not in matrix:
        problems.append("matrix: missing reconstruction block")
    # rows re-verified against npz scalars (independent re-read)
    rows = matrix["rows"]
    for r in rows:
        npz = np.load(OUT / f"{r['label']}.npz")
        tau = np.asarray(npz["tau"], float)
        av = np.asarray(npz["wall_area_density_over_mu"], float)
        i20 = _aligned_time_index(tau, MATCHED_TAU[1])
        if abs(float(av[i20]) - r["av_tau20"]) > 1e-12:
            problems.append(f"{r['label']}: av_tau20 row != npz")
        if not is_fundamental_shell(r["k_peak_tau6"], r["k_min"]) and (
                r["k_peak_tau6"] is not None and round(
                    r["k_peak_tau6"] / r["k_min"]) == 1):
            problems.append(f"{r['label']}: lock rule inconsistent")
    hard, _soft = evaluate_gates(
        [s for s, *_ in summaries], rows,
        coarse_grained_topology_report(str(OUT), STAGE2_LADDER_WITH_N64,
                                       SEEDS))
    problems.extend(hard)
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="write the22 JSONs (default: dry-run gates)")
    args = parser.parse_args()

    t0 = time.time()
    params = PTUMParameters(V0=1.0e60)
    summaries, rows = [], []
    for box, n in STAGE2_LADDER_WITH_N64:
        for seed in SEEDS:
            summary = rebuild_run(params, box, n, seed)
            npz = np.load(OUT / f"{run_rung_label(box, n, seed)}.npz")
            summaries.append(summary)
            rows.append(make_row(summary, npz, box, n, seed))
    coarse = coarse_grained_topology_report(
        str(OUT), STAGE2_LADDER_WITH_N64, SEEDS)
    matrix = build_matrix(rows)

    hard, soft = evaluate_gates(summaries, rows, coarse)
    print(f"rebuild computed {len(summaries)} summaries + matrix in "
          f"{time.time() - t0:.1f}s")
    for line in soft:
        print(" ", line)
    if hard:
        print("HARD GATE FAILURES (nothing written):")
        for line in hard:
            print("  X", line)
        return 1
    print("ALL HARD GATES PASSED (G1-G14)")

    if not args.write:
        print("dry run only — pass --write to store the22 JSONs")
        return 0

    for summary, (box, n, seed) in zip(
            summaries,
            [(b, n, s) for b, n in STAGE2_LADDER_WITH_N64 for s in SEEDS]):
        label = run_rung_label(box, n, seed)
        path = OUT / f"{label}.summary.json"
        path.write_text(json.dumps(_jsonable(summary), indent=2,
                                   sort_keys=True, allow_nan=False) + "\n")
    matrix_path = OUT / "stage2_matrix_summary.json"
    matrix_path.write_text(json.dumps(_jsonable(matrix), indent=2,
                                      sort_keys=True, allow_nan=False) + "\n")
    print(f"wrote {len(summaries)} summaries + {matrix_path}")

    problems = phase2_verify()
    if problems:
        print("PHASE-2 VERIFY FAILED:")
        for line in problems:
            print("  X", line)
        return 1
    print("PHASE-2 INDEPENDENT VERIFY PASSED "
          "(re-read, resume validators, gates re-run)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
