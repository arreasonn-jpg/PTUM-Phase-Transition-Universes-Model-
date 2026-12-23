#!/usr/bin/env python3
"""Stage-4 bias=0 pilot matrix (Adım 3): resolution / volume / estimator gates.

DESIGN PROVENANCE (frozen before any pilot run exists)
    reports/PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md
      §4 matrix, §5 gates (G-A1, G-A2, G-X1, G-T1, G-S1, G-B1, G-R1, G-D1),
      §6 field registry, §8 guardrails (no tolerance ever moved toward
      literature values; failure = report, never retune).
    User revision (2026-12-19, after the Adım-2 verdict `non_convergence`):
      the resolution arm STARTS at N >= 24 — Stage-1's N = 16 rung is known
      insufficient, i.e. the design's own "extend to N = 48" trigger has
      fired, so the ladder is N ∈ {24, 32, 48} at L = 8.

MATRIX (18 runs = 6 rungs × seeds {11, 12, 13}; bias = 0 everywhere)
    resolution arm (fixed L = 8):    N = 24, 32, 48   (dx = 0.333, 0.25, 0.167)
    volume arm     (fixed dx = 0.5): (L, N) = (8, 16), (12, 24), (16, 32)
    everything else = stage-1 protocol: tau ∈ (0, 20), 81 outputs, stride 1,
    phi_i/Phi_c = 1.05, phidot_i = 0, solver tolerances = stage-1 defaults,
    bias_over_mu3 = 0.0 (hardcoded inside run_kz_stage1), experiment_stage=4.

THREE RESEARCH QUESTIONS → GATES (thresholds verbatim from design §5)
    Q1 resolution sufficiency   G-A1: per window, seed-mean C_wall
                                finest-two-rung relative step ≤ 15 % AND rung
                                steps decrease toward fine. Windows that are
                                invalid at any rung are recorded
                                `not_evaluable`, never silently dropped.
    Q2 volume independence      G-A2: seed-mean C_wall relative change
                                L = 8 → L = 16 at dx = 0.5 ≤ 15 % per window
                                (intermediate L = 12 step reported too).
    Q3 estimator consistency    G-D1: coarea-vs-link systematic band (worst
                                valid run-window across the pilot) ≤ 10 %;
                                band > 10 % means G-A1 cannot pass (design §5
                                coupling — declared, not improvised).
    plus: G-X1 curvature convergence (ξ_geom finest-two-rung ≤ 15 % in
          W_coarse and W_late), G-T1 temporal (window spread > 2× the seed
          spread → `window_unstable`, interpreted not averaged), G-S1 stats
          (mean, sample std, 95 % CI with t(2) = 4.303 — descriptive, n = 3),
          G-B1 box-lock flags on every row (never scaling evidence),
          G-R1 registry separation (T6, enforced by the test suite).

MEASUREMENT (single source with the Stage-1 retrospective)
    - each run archives float32 psi_history (design §2.2) to
      reports/kz_stage4/pilot_npz/ — LOCAL ONLY (gitignored); the committed
      records carry every archive's SHA-256;
    - measurement reads the archive back with np.load (read-only) through
      ptum_stage4_stage1_feasibility.measure_run — the same frozen
      geometry_snapshot, the same four windows, the same spectral
      convention as Adım-2;
    - xi_eff is never computed (registry T6); annihilation is not tested
      (policy flags recorded per run).

VERDICT RULES (pre-declared, before any pilot value existed)
    resolution arm  "converged"  only if every evaluable window passes G-A1
                                steps AND the G-D1 band ≤ 10 %; else
                                "not_converged".
    volume arm      "stable"    only if every evaluable window passes G-A2.
    curvature       G-X1 reported separately (W_coarse / W_late).
    A failing gate is recorded as failure; no threshold changes afterwards.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ptum_gate5_kz_stage1 import run_kz_stage1
from ptum_stage4_stage1_feasibility import (
    WINDOWS,
    measure_run,
    relative_change,
    sha256_file,
)
from ptum_task1_simulation import PTUMParameters

# --- Pre-declared constants (design §5; never tuned toward data) -----------
GATE_A1_MAX_REL = 0.15   # resolution: finest-two-rung step of C_wall
GATE_A2_MAX_REL = 0.15   # volume: L = 8 → L = 16 at dx = 0.5
GATE_X1_MAX_REL = 0.15   # curvature: finest-two-rung step of xi_geom
GATE_D1_MAX_REL = 0.10   # estimator: coarea-vs-link band
T95_DF2 = 4.302652729911275  # t(0.975, df=2) for the n = 3 CI

SEEDS = (11, 12, 13)

RUNGS: tuple[dict, ...] = (
    {"key": "vol_L8N16", "arm": "volume", "L": 8.0, "N": 16},
    {"key": "res_N24", "arm": "resolution", "L": 8.0, "N": 24},
    {"key": "vol_L12N24", "arm": "volume", "L": 12.0, "N": 24},
    {"key": "res_N32", "arm": "resolution", "L": 8.0, "N": 32},
    {"key": "vol_L16N32", "arm": "volume", "L": 16.0, "N": 32},
    {"key": "res_N48", "arm": "resolution", "L": 8.0, "N": 48},
)  # execution order = ascending cost (resume-friendly; arm membership fixed)

RESOLUTION_RUNGS = ("res_N24", "res_N32", "res_N48")
VOLUME_RUNGS = ("vol_L8N16", "vol_L12N24", "vol_L16N32")

RUN_META = {"phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": 0.0}


def run_label(seed: int, rung: str) -> str:
    return f"s{seed}_{rung}"


# --- Pure gate functions (unit-tested; design §5 verbatim) -----------------

def finest_two_rung_gate(values: list[float | None]) -> dict:
    """G-A1 / G-X1 on an ordered ladder of seed-mean values.

    Pass requires: all rungs evaluable, finest-two-rung relative step ≤ 15 %,
    and the rung steps decrease toward fine (coarser step ≥ finest step).
    """
    out: dict = {
        "values": values,
        "evaluable": False,
        "step_coarse": None,
        "step_finest": None,
        "steps_decrease_toward_fine": None,
        "pass": False,
        "reason": None,
    }
    if any(v is None for v in values):
        out["reason"] = "not_evaluable_missing_rung"
        return out
    v1, v2, v3 = (float(v) for v in values)
    if v1 == 0.0 or v2 == 0.0:
        out["reason"] = "not_evaluable_zero_reference"
        return out
    step_coarse = abs(v2 - v1) / abs(v1)
    step_finest = abs(v3 - v2) / abs(v2)
    decreases = bool(step_finest <= step_coarse)
    out.update({
        "evaluable": True,
        "step_coarse": float(step_coarse),
        "step_finest": float(step_finest),
        "steps_decrease_toward_fine": decreases,
        "pass": bool(step_finest <= GATE_A1_MAX_REL and decreases),
    })
    if step_finest > GATE_A1_MAX_REL:
        out["reason"] = "finest_step_above_15pct"
    elif not decreases:
        out["reason"] = "steps_not_decreasing_toward_fine"
    return out


def volume_gate(value_l8: float | None, value_l16: float | None,
                value_l12: float | None = None) -> dict:
    """G-A2: endpoint L = 8 → L = 16 at fixed dx ≤ 15 % (intermediate
    L = 12 steps reported, not gated — design gates the endpoint)."""
    out: dict = {
        "value_L8": value_l8,
        "value_L12": value_l12,
        "value_L16": value_l16,
        "rel_L8_L12": None,
        "rel_L12_L16": None,
        "rel_L8_L16": None,
        "evaluable": False,
        "pass": False,
        "reason": None,
    }
    if value_l8 is None or value_l16 is None:
        out["reason"] = "not_evaluable_missing_endpoint"
        return out
    out["rel_L8_L12"] = relative_change(value_l12, value_l8)
    out["rel_L12_L16"] = relative_change(value_l16, value_l12)
    endpoint = relative_change(value_l16, value_l8)
    out["rel_L8_L16"] = endpoint
    out["evaluable"] = True
    out["pass"] = bool(endpoint <= GATE_A2_MAX_REL)
    if not out["pass"]:
        out["reason"] = "endpoint_above_15pct"
    return out


def dual_band(values: list[float | None]) -> dict:
    """G-D1: worst-case coarea-vs-link relative difference over a set of
    valid run-windows; band > 10 % blocks G-A1 (design §5 coupling)."""
    present = [float(v) for v in values if v is not None]
    if not present:
        return {"band": None, "n": 0, "pass": False,
                "reason": "not_evaluable_no_valid_run_window"}
    band = max(present)
    return {
        "band": band,
        "n": len(present),
        "pass": bool(band <= GATE_D1_MAX_REL),
        "reason": None if band <= GATE_D1_MAX_REL else "band_above_10pct",
    }


def window_unstable_flag(window_spread: float | None,
                         seed_spread: float | None) -> bool | None:
    """G-T1: window spread exceeding 2× the seed spread flags the row."""
    if window_spread is None or seed_spread is None:
        return None
    return bool(window_spread > 2.0 * seed_spread)


def sample_stats(values: list[float]) -> dict:
    """G-S1: mean, sample std (ddof=1), 95 % CI half-width (t, n = 3)."""
    array = np.asarray([v for v in values if v is not None], dtype=float)
    if array.size == 0:
        return {"n": 0, "mean": None, "sample_std": None, "ci95_half": None}
    mean = float(np.mean(array))
    if array.size < 2:
        return {"n": int(array.size), "mean": mean, "sample_std": None,
                "ci95_half": None}
    std = float(np.std(array, ddof=1))
    return {
        "n": int(array.size),
        "mean": mean,
        "sample_std": std,
        "ci95_half": float(T95_DF2 * std / np.sqrt(array.size)),
    }


# --- Simulation -------------------------------------------------------------

def ensure_run(rung: dict, seed: int, npz_dir: Path, force: bool) -> dict:
    """Run one matrix point unless its archive + summary already exist."""
    label = run_label(seed, rung["key"])
    npz_path = npz_dir / f"{label}.npz"
    summary_path = npz_dir / f"{label}.summary.json"
    if npz_path.is_file() and summary_path.is_file() and not force:
        with open(summary_path, encoding="utf-8") as handle:
            summary = json.load(handle)
        print(f"[reuse] {label}", flush=True)
        return {"label": label, "summary": summary, "npz": npz_path,
                "summary_path": summary_path, "reused": True}
    started = time.time()
    params = PTUMParameters(V0=1.0e60)
    summary = run_kz_stage1(
        params,
        n_cells=int(rung["N"]),
        box_size_over_mu=float(rung["L"]),
        seed=int(seed),
        phi_over_phi_c=RUN_META["phi_over_phi_c"],
        phi_dot_over_mu_phi_c=RUN_META["phi_dot_over_mu_phi_c"],
        tau_span=(0.0, 20.0),
        n_output_points=81,
        raw_output_path=str(npz_path),
        field_history_stride=1,
        experiment_stage=4,
        label=label,
    )
    with open(summary_path, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=1, sort_keys=True, allow_nan=False)
        handle.write("\n")
    elapsed = time.time() - started
    print(f"[run] {label} {rung['L']:g}/{rung['N']} seed={seed} "
          f"{elapsed:.1f}s tau_c={summary['quench']['tau_c']:.3f} "
          f"tau_form={summary['formation']['formation_tau']:.2f} "
          f"rhs={summary['solver']['rhs_evaluations']}", flush=True)
    return {"label": label, "summary": summary, "npz": npz_path,
            "summary_path": summary_path, "reused": False}


# --- Measurement + aggregation ---------------------------------------------

def measure_all(run_records: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for record in run_records:
        summary = record["summary"]
        meta = {
            "label": record["label"],
            "n_cells": int(summary["initial_conditions"]["n_cells"]),
            "box_over_mu": float(
                summary["initial_conditions"]["box_size_over_mu"]
            ),
            "tau_c": float(summary["quench"]["tau_c"]),
            "tau_form": float(summary["formation"]["formation_tau"]),
        }
        measured, _ = measure_run(record["npz"], meta)
        out[record["label"]] = measured
        print(f"[measure] {record['label']} windows="
              + ",".join(
                  f"{name}:{measured['windows'][name]['validity'][:4]}"
                  for name, _ in WINDOWS
              ), flush=True)
    return out


def seed_means(measurements: dict[str, dict], rung_key: str,
               metric: str) -> dict[str, float | None]:
    """Per-window seed-mean of ``{metric}_mean`` for one rung."""
    out: dict[str, float | None] = {}
    for window_name, _ in WINDOWS:
        values = []
        complete = True
        for seed in SEEDS:
            record = measurements.get(run_label(seed, rung_key))
            value = (
                None if record is None
                else record["windows"][window_name].get(f"{metric}_mean")
            )
            if value is None:
                complete = False
                break
            values.append(value)
        # Complete-case ladder: a rung value exists only when EVERY seed has
        # a valid window there — gate comparisons never mix seed sets.
        out[window_name] = float(np.mean(values)) if complete else None
    return out


def _invalidate_window(window: dict, reason: str) -> None:
    """Null a window's validity AND its aggregates (flags/frames kept for
    diagnostics) so no gate can read a number from an invalid window.

    Dual-classification policy (user directive 2026-12-19): the FIRST
    (pre-rule) classification and every nulled aggregate are preserved as
    ``validity_first`` / ``<field>_first`` so the later-added phase-validity
    rules' effect on results can be examined independently.
    """
    window["validity"] = "null"
    window["validity_reason"] = reason
    window["xi_geom_validity"] = "null"
    for field in (
        "C_wall_mean", "C_wall_std", "xi_geom_mean", "xi_geom_std",
        "area_coarea_mean", "area_link_mean", "dual_area_rel_diff",
        "k_peak_mean", "xi_spec_mean",
    ):
        window.setdefault(f"{field}_first", window[field])
        window[field] = None


def apply_phase_validity_rules(measurements: dict[str, dict],
                               run_records: list[dict]) -> None:
    """Definitional window validity, added2026-12-19 after the (L=8, N=24,
    seed11) formation-rule misfire was observed — disclosed in the report;
    these are phase definitions, NOT tolerance changes (gates untouched).

    1. ``formation_rule_misfire``: the frozen Stage-1 rule (variance reaches
       half the settled value) can fire at the FIRST output step when a run's
       variance starts near its settled value (observed jump1.35 vs ≥84 on
       healthy runs). Then tau_form carries no formation transition, so the
       tau_form-derived windows (W_form, W_coarse) cannot measure network
       evolution → null + reason.
    2. ``window_precedes_quench``: a window that ends before tau_c cannot
       measure post-quench physics → null + reason.
    """
    for record in run_records:
        measured = measurements.get(record["label"])
        if measured is None:
            continue
        summary = record["summary"]
        tau_c = float(summary["quench"]["tau_c"])
        tau_form = float(summary["formation"]["formation_tau"])
        tau = measured["series"]["tau"]
        second_output = float(tau[1]) if len(tau) > 1 else float("inf")
        misfire = bool(tau_form <= second_output)
        for window_name, _ in WINDOWS:
            window = measured["windows"][window_name]
            # Dual classification (directive 2026-12-19): keep the pre-rule
            # state on every window before any rule can add a null.
            window.setdefault("validity_first", window["validity"])
            window.setdefault(
                "validity_reason_first", window["validity_reason"]
            )
            indices = window["frame_indices"]
            if not indices:
                continue
            if misfire and window_name in ("Early coarsening",
                                           "Late coarsening"):
                _invalidate_window(window, "formation_rule_misfire")
                continue
            if max(float(tau[i]) for i in indices) < tau_c:
                _invalidate_window(window, "window_precedes_quench")


def window_value(measurements: dict[str, dict], seed: int, rung_key: str,
                 window_name: str, metric: str) -> float | None:
    """Seed's window metric for one rung; None when the run/seed is absent
    or the window is invalid (smoke and resume modes run partial matrices)."""
    record = measurements.get(run_label(seed, rung_key))
    if record is None:
        return None
    return record["windows"][window_name].get(f"{metric}_mean")


def build_gate_block(
    measurements: dict[str, dict],
    *,
    resolution_rungs: tuple[str, ...] = RESOLUTION_RUNGS,
    volume_rungs: tuple[str, ...] = VOLUME_RUNGS,
    all_rungs: list[dict] | None = None,
) -> dict:
    if all_rungs is None:
        all_rungs = RUNGS
    window_names = [name for name, _ in WINDOWS]

    def ladder(metric: str, rungs: tuple[str, ...]) -> dict[str, list]:
        return {
            w: [seed_means(measurements, r, metric)[w] for r in rungs]
            for w in window_names
        }

    res_c_wall = ladder("C_wall", resolution_rungs)
    vol_c_wall = ladder("C_wall", volume_rungs)
    res_xi = ladder("xi_geom", resolution_rungs)

    g_a1 = {w: finest_two_rung_gate(res_c_wall[w]) for w in window_names}
    g_a2 = {
        w: volume_gate(vol_c_wall[w][0], vol_c_wall[w][2], vol_c_wall[w][1])
        for w in window_names
    }
    # G-X1 is scoped by design §5 to W_coarse and W_late only.
    g_x1 = {
        w: finest_two_rung_gate(res_xi[w])
        for w in ("Late coarsening", "Final")
    }

    # G-D1: band per window over every valid pilot run-window
    bands: dict[str, dict] = {}
    for w in window_names:
        values = []
        for rung in all_rungs:
            for seed in SEEDS:
                record = measurements.get(run_label(seed, rung["key"]))
                if record is None:
                    continue
                value = record["windows"][w].get("dual_area_rel_diff")
                if value is not None:
                    values.append(value)
        bands[w] = dual_band(values)
    global_band = dual_band(
        [b["band"] for b in bands.values() if b["band"] is not None]
    )
    # Band per rung (dx trend): does the coarea/link disagreement close as
    # the interface gets finer? Reported, never gated differently.
    band_by_rung: dict[str, dict] = {}
    for rung in all_rungs:
        key = rung["key"]
        rung_values: list[float] = []
        for seed in SEEDS:
            record = measurements.get(run_label(seed, key))
            if record is None:
                continue
            for w in window_names:
                value = record["windows"][w].get("dual_area_rel_diff")
                if value is not None:
                    rung_values.append(float(value))
        band_by_rung[key] = dual_band(rung_values)

    # G-A1 effective = steps pass AND G-D1 coupling (design §5)
    for w in window_names:
        g_a1[w]["G_D1_coupled_pass"] = bool(
            g_a1[w]["pass"] and global_band["pass"]
        )
        if g_a1[w]["pass"] and not global_band["pass"]:
            g_a1[w]["reason"] = "G-A1_blocked_by_G_D1_band"

    # G-T1 window vs seed spread, per rung (resolution arm reported; all
    # rungs computed)
    g_t1: dict[str, dict] = {}
    for rung in all_rungs:
        key = rung["key"]
        if not any(run_label(s, key) in measurements for s in SEEDS):
            continue
        window_values = {
            w: seed_means(measurements, key, "C_wall")[w]
            for w in window_names
        }
        present = [v for v in window_values.values() if v is not None]
        window_spread = (
            float((max(present) - min(present)) / np.mean(present))
            if present and np.mean(present) else None
        )
        seed_spreads = []
        for w in window_names:
            values = [
                window_value(measurements, seed, key, w, "C_wall")
                for seed in SEEDS
            ]
            stats = sample_stats(values)
            if stats["mean"] and stats["sample_std"] is not None:
                # (max-min)/mean over the three seeds, from raw values
                raw = [v for v in values if v is not None]
                if raw:
                    seed_spreads.append(
                        float((max(raw) - min(raw)) / stats["mean"])
                    )
        seed_spread = float(np.mean(seed_spreads)) if seed_spreads else None
        g_t1[key] = {
            "window_spread": window_spread,
            "seed_spread": seed_spread,
            "window_unstable": window_unstable_flag(
                window_spread, seed_spread
            ),
        }

    # G-S1 stats: rung × window × metric
    stats_block: dict[str, dict] = {}
    for rung in all_rungs:
        key = rung["key"]
        if not any(run_label(s, key) in measurements for s in SEEDS):
            continue
        stats_block[key] = {}
        for w in window_names:
            stats_block[key][w] = {}
            for metric in ("C_wall", "xi_geom"):
                values = [
                    window_value(measurements, seed, key, w, metric)
                    for seed in SEEDS
                ]
                stats_block[key][w][metric] = {
                    **sample_stats(values),
                    "per_seed": {
                        str(seed): window_value(
                            measurements, seed, key, w, metric
                        )
                        for seed in SEEDS
                    },
                }

    # Verdicts (pre-declared)
    evaluable_a1 = [w for w in window_names if g_a1[w]["evaluable"]]
    resolution_converged = bool(
        evaluable_a1
        and all(g_a1[w]["G_D1_coupled_pass"] for w in evaluable_a1)
    )
    evaluable_a2 = [w for w in window_names if g_a2[w]["evaluable"]]
    volume_stable = bool(
        evaluable_a2 and all(g_a2[w]["pass"] for w in evaluable_a2)
    )
    evaluable_x1 = [w for w in g_x1 if g_x1[w]["evaluable"]]
    curvature_converged = bool(
        evaluable_x1 and all(g_x1[w]["pass"] for w in evaluable_x1)
    ) if evaluable_x1 else None

    return {
        "G-A1_resolution": g_a1,
        "G-A2_volume": g_a2,
        "G-X1_curvature": g_x1,
        "G-D1_dual_area": {"per_window": bands, "global": global_band,
                           "band_by_rung": band_by_rung},
        "G-T1_temporal": g_t1,
        "G-S1_stats": stats_block,
        "verdicts": {
            "resolution_arm": "converged" if resolution_converged
            else "not_converged",
            "volume_arm": "stable" if volume_stable else "not_stable",
            "curvature_G_X1": (
                "converged" if curvature_converged
                else ("not_converged" if curvature_converged is False
                      else "not_evaluable")
            ),
            "G_D1_band": "within_10pct" if global_band["pass"]
            else "above_10pct",
            "evaluable_windows": {
                "G-A1": evaluable_a1,
                "G-A2": evaluable_a2,
                "G-X1": evaluable_x1,
            },
        },
    }


def cross_check_stage1(run_records: list[dict]) -> list[dict]:
    """vol_L8N16_s11 re-runs Stage-1's resolution_N16 bit-for-bit (same seed,
    same grid, same solver) — scalar series must match the archive."""
    checks = []
    stage1_npz = Path("reports/kz_stage1/resolution_N16.npz")
    pilot = next(
        (r for r in run_records if r["label"] == "s11_vol_L8N16"), None
    )
    if pilot is None or not stage1_npz.is_file():
        return checks
    with np.load(stage1_npz, allow_pickle=False) as old, \
            np.load(pilot["npz"], allow_pickle=False) as new:
        row = {"label": "s11_vol_L8N16 vs stage1 resolution_N16"}
        for key in ("tau", "scale_factor", "H_over_mu", "Phi_mean",
                    "psi_variance"):
            a = np.asarray(old[key], dtype=float)
            b = np.asarray(new[key], dtype=float)
            row[f"max_abs_delta_{key}"] = float(np.max(np.abs(a - b)))
        row["psi_history_max_abs_delta_float32_vs_float64"] = float(
            np.max(np.abs(
                np.asarray(old["psi_history"], dtype=np.float32)
                - np.asarray(new["psi_history"], dtype=np.float32)
            ))
        )
        checks.append(row)
    return checks


# --- Report -----------------------------------------------------------------

def fmt(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "null"
    return f"{value:.{digits}g}"


def build_report(payload: dict) -> str:
    lines: list[str] = []
    add = lines.append
    env = payload["environment"]
    verdicts = payload["gates"]["verdicts"]
    add("# Stage-4 Bias=0 Pilot — Resolution / Volume / Estimator Gates")
    add("")
    add(f"**Date:**2026-12-19 · **Commit at generation:** "
        f"`{env['commit'][:7]}` (dirty={env['dirty']}) · "
        f"python {env['python']}, numpy {env['numpy']}")
    add("**Nature:** new bias=0 control runs (experiment_stage=4) — the "
        "first Stage-4 *physical* data, control arm only. Not a "
        "cosmological-bias result, no annihilation test, **no `xi_eff`**. "
        "Stored separately from the Adım-2 retrospective; the two are never "
        "combined.")
    add("")
    add("##0. Matrix and provenance")
    add("")
    add("- Design: `PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md` "
        "§4/§5 (frozen) + user revision2026-12-19: resolution ladder starts "
        "at N ≥ 24 (Stage-1's N=16 rung already shown insufficient — the "
        "design's own extend-to-48 trigger had fired).")
    add("-18 runs: resolution {24,32,48}@L=8 (dx0.333/0.25/0.167) × seeds "
        "{11,12,13}; volume (8,16),(12,24),(16,32)@dx=0.5 × seeds; "
        "bias=0 hardcoded in `run_kz_stage1`; tau∈(0,20),81 outputs, "
        "float32 psi_history (design §2.2).")
    add("- Measurement: archives read back through the same "
        "`measure_run`/`geometry_snapshot` as Adım-2 (single source). "
        "Archives are local (`pilot_npz/`, gitignored); SHA-256 below.")
    add("- Records regenerated 2026-12-20 after a transient-tier loss: all "
        "18 archives re-created by the frozen protocol and verified "
        "**SHA-256-identical to the originals (18/18)**; gates, verdicts "
        "and the Stage-1 cross-check are unchanged. Per directive, every "
        "window now stores its pre-rule classification "
        "(`validity_first` / `*_first` aggregates) next to the post-rule "
        "state, so the effect of the later-added phase-validity rules can "
        "be examined independently.")
    add("")
    add("| rung | arm | L | N | dx |")
    add("|---|---|---|---|---|")
    for rung in payload["matrix"]:
        add(f"| {rung['key']} | {rung['arm']} | {rung['L']:g} "
            f"| {rung['N']} | {rung['L'] / rung['N']:.4g} |")
    add("")
    add("| label | seed | tau_c | tau_form | jump | mean²/⟨ψ²⟩ final "
        "| domains | regime | npz SHA-256 |")
    add("|---|---|---|---|---|---|---|---|---|")
    for source in payload["sources"]:
        add(f"| {source['label']} | {source['seed']} "
            f"| {source['tau_c']:.3f} | {source['tau_form']:.2f} "
            f"| {fmt(source['formation_variance_jump'], 3)} "
            f"| {fmt(source['mean2_over_psi2_final'], 3)} "
            f"| {source['domain_count_first']}→{source['domain_count_last']} "
            f"| {source['network_regime']} "
            f"| `{source['npz_sha256'][:16]}…` |")
    add("")
    add("**Rung behavior note (observed, recorded, not filtered):** several "
        "resolution-arm rungs end **single-phase-like** — N=48 for ALL three "
        "seeds, N=24 for seed11, N=32 for seed13 (volume arm: none) — and the frozen "
        "variance-based formation rule then misfires (`formation variance "
        "jump` ≈1 instead of ≳84, `tau_form` at the second output step, "
        "`mean²/⟨ψ²⟩` →1 with domain counts *rising* on noise). Two "
        "definitional validity rules were added on2026-12-19 after this was "
        "observed — `formation_rule_misfire` (nulls the tau_form-derived "
        "windows W_form/W_coarse for such runs) and `window_precedes_quench` "
        "(a window ending before tau_c cannot measure post-quench physics). "
        "They are phase definitions disclosed here per design §8; **no gate "
        "threshold changed**, and the affected rungs stay in the matrix — "
        "their geometry is measured and reported like every other rung.")
    add("")

    gates = payload["gates"]
    window_names = [name for name, _ in WINDOWS]

    add("##1. Q1 — Is the resolution sufficient? (G-A1, ≤15 % finest step)")
    add("")
    add("| Pencere | C_wall N=24 | N=32 | N=48 | step 24→32 "
        "| step 32→48 (gated) | steps decrease | G-A1 |")
    add("|---|---|---|---|---|---|---|---|")
    for w in window_names:
        row = gates["G-A1_resolution"][w]
        vals = row["values"]
        add(
            f"| {w} | {fmt(vals[0])} | {fmt(vals[1])} | {fmt(vals[2])} "
            f"| {fmt(row['step_coarse'])} | {fmt(row['step_finest'])} "
            f"| {row['steps_decrease_toward_fine']} "
            f"| {row['G_D1_coupled_pass'] if row['evaluable'] else 'not_evaluable'}"
            f"{' (' + row['reason'] + ')' if row['reason'] and row['evaluable'] else ''} |"
        )
    add("")
    add("Seed-mean values with95 % CI: §6 stats table. G-A1 columns show the "
        "design §5 rule (finest-two-rung ≤15 % **and** steps decrease toward "
        "fine); the effective pass additionally requires the G-D1 band ≤10 % "
        "(coupling declared in the design, applied here).")
    add("")
    add("##2. Q2 — Is the geometry volume-independent? (G-A2, ≤15 % endpoint)")
    add("")
    add("| Pencere | C_wall L=8 | L=12 | L=16 (dx=0.5) | rel8→12 "
        "| rel12→16 | rel8→16 (gated) | G-A2 |")
    add("|---|---|---|---|---|---|---|---|")
    for w in window_names:
        row = gates["G-A2_volume"][w]
        add(
            f"| {w} | {fmt(row['value_L8'])} | {fmt(row['value_L12'])} "
            f"| {fmt(row['value_L16'])} | {fmt(row['rel_L8_L12'])} "
            f"| {fmt(row['rel_L12_L16'])} | {fmt(row['rel_L8_L16'])} "
            f"| {('pass' if row['pass'] else 'fail') if row['evaluable'] else 'not_evaluable'} |"
        )
    add("")
    add("##3. Q3 — Do the two area estimators agree? (G-D1, band ≤10 %)")
    add("")
    add("| Pencere | band = max |coarea−link|/coarea (all valid run-windows) "
        "| n | G-D1 |")
    add("|---|---|---|---|")
    for w in window_names:
        row = gates["G-D1_dual_area"]["per_window"][w]
        add(f"| {w} | {fmt(row['band'])} | {row['n']} "
            f"| {'pass' if row['pass'] else 'fail (' + str(row['reason']) + ')'} |")
    gband = gates["G-D1_dual_area"]["global"]
    add("")
    add(f"**Global band = {fmt(gband['band'])}** over {gband['n']} valid "
        f"run-windows → {'within' if gband['pass'] else 'ABOVE'} the10 % "
        "gate; per the design §5 coupling this "
        f"{'allows' if gband['pass'] else 'blocks'} G-A1 from passing.")
    add("")
    add("Band per rung (does the disagreement close as dx →0?):")
    add("")
    add("| rung | dx | band (max over that rung's valid windows) | n |")
    add("|---|---|---|---|")
    dx_of = {r["key"]: r["L"] / r["N"] for r in payload["matrix"]}
    for key, row in gates["G-D1_dual_area"]["band_by_rung"].items():
        add(f"| {key} | {dx_of[key]:.4g} | {fmt(row['band'])} | {row['n']} |")
    add("")
    add("##4. G-X1 — Curvature convergence (ξ_geom, ≤15 % finest step)")
    add("")
    add("| Pencere | ξ N=24 | N=32 | N=48 | step32→48 | G-X1 |")
    add("|---|---|---|---|---|---|")
    for w in ("Late coarsening", "Final"):
        row = gates["G-X1_curvature"][w]
        vals = row["values"]
        add(
            f"| {w} | {fmt(vals[0])} | {fmt(vals[1])} | {fmt(vals[2])} "
            f"| {fmt(row['step_finest'])} "
            f"| {('pass' if row['pass'] else 'fail (' + str(row['reason']) + ')') if row['evaluable'] else 'not_evaluable'} |"
        )
    add("")
    add("##5. G-T1 / G-B1 — temporal stability and box-lock")
    add("")
    add("| rung | window spread | seed spread | window_unstable | "
        "box-lock spectral frac (per window) |")
    add("|---|---|---|---|---|")
    for rung in payload["matrix"]:
        key = rung["key"]
        if key not in gates["G-T1_temporal"]:
            continue
        t1 = gates["G-T1_temporal"][key]
        lock = "/".join(
            fmt(payload["runs"][run_label(seed, key)]["windows"][w]
                ["box_locked_spectral_frac"], 2)
            for seed in (11,)
            for w in window_names
        )
        add(f"| {key} | {fmt(t1['window_spread'])} "
            f"| {fmt(t1['seed_spread'])} | {t1['window_unstable']} "
            f"| {lock} (s11) |")
    add("")
    add("Box-lock rows are stored with every value (design G-B1) and are "
        "**never** used as scaling evidence.")
    add("")
    add("##6. G-S1 — per-rung statistics (mean ±95 % CI, n = 3, descriptive)")
    add("")
    add("| rung | pencere | C_wall mean | CI½ | ξ_geom mean | CI½ | seeds (C_wall) |")
    add("|---|---|---|---|---|---|---|")
    for rung in payload["matrix"]:
        key = rung["key"]
        if key not in gates["G-S1_stats"]:
            continue
        for w in window_names:
            c = gates["G-S1_stats"][key][w]["C_wall"]
            x = gates["G-S1_stats"][key][w]["xi_geom"]
            per_seed = ", ".join(
                fmt(c["per_seed"][str(s)], 3) for s in SEEDS
            )
            add(f"| {key} | {w} | {fmt(c['mean'])} | {fmt(c['ci95_half'], 2)} "
                f"| {fmt(x['mean'])} | {fmt(x['ci95_half'], 2)} "
                f"| {per_seed} |")
    add("")
    add("##7. Gates and verdicts")
    add("")
    add("| Gate / verdict | Result |")
    add("|---|---|")
    add(f"| G-A1 resolution arm | **{verdicts['resolution_arm']}** "
        f"(evaluable windows: {', '.join(verdicts['evaluable_windows']['G-A1']) or 'none'}) |")
    add(f"| G-A2 volume arm | **{verdicts['volume_arm']}** "
        f"(evaluable: {', '.join(verdicts['evaluable_windows']['G-A2']) or 'none'}) |")
    add(f"| G-X1 curvature | **{verdicts['curvature_G_X1']}** "
        f"(evaluable: {', '.join(verdicts['evaluable_windows']['G-X1']) or 'none'}) |")
    add(f"| G-D1 estimator band | **{verdicts['G_D1_band']}** "
        f"(global {fmt(gates['G-D1_dual_area']['global']['band'])}) |")
    add("| G-T1 temporal | per-rung flags in §5 |")
    add("| G-S1 statistics | §6 (n = 3, descriptive only) |")
    add("| G-B1 box-lock | flags on every row; excluded from scaling |")
    add("| G-R1 registry | T6 separation enforced by "
        "`tests/test_ptum_stage4_geometry.py` (suite) |")
    add("")
    if payload.get("stage1_cross_check"):
        add("##8. Cross-check vs Stage-1 (bit-identical rerun)")
        add("")
        add("| comparison | max|Δ| tau | H | Phi_mean | psi_variance "
            "| psi_history (f32) |")
        add("|---|---|---|---|---|---|")
        for row in payload["stage1_cross_check"]:
            add(
                f"| {row['label']} "
                f"| {fmt(row['max_abs_delta_tau'], 2)} "
                f"| {fmt(row['max_abs_delta_H_over_mu'], 2)} "
                f"| {fmt(row['max_abs_delta_Phi_mean'], 2)} "
                f"| {fmt(row['max_abs_delta_psi_variance'], 2)} "
                f"| {fmt(row['psi_history_max_abs_delta_float32_vs_float64'], 2)} |"
            )
        add("")
        add("Same seed/grid/solver as Stage-1's `resolution_N16` — the "
            "scalar series must reproduce exactly; any nonzero delta would "
            "mean the pilot protocol drifted from Stage-1.")
        add("")
    add("##9. What this does NOT establish")
    add("")
    add("- No cosmological-bias claim: every run is bias = 0 control; "
        "`annihilation_tested = False`, `gate5_met = False` recorded per run.")
    add("- No `xi_eff`, no annihilation coefficient, no literature "
        "comparison of ξ or C_wall (design §8 guardrail3).")
    add("- Box-locked rows are measurements, never scaling evidence.")
    add("- n = 3 seeds: statistics are descriptive; no pass/fail on CI width.")
    add("- A failed gate is recorded as failed — no tolerance was moved "
        "after these results existed.")
    add("")
    return "\n".join(lines)


# --- Main -------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--npz-dir", default="reports/kz_stage4/pilot_npz")
    parser.add_argument("--output-dir", default="reports/kz_stage4")
    parser.add_argument("--smoke", action="store_true",
                        help="run only s11_vol_L8N16 (pipeline check)")
    parser.add_argument("--force", action="store_true",
                        help="rerun even if archive + summary exist")
    parser.add_argument("--skip-sim", action="store_true",
                        help="measure existing archives only")
    args = parser.parse_args(argv)

    npz_dir = Path(args.npz_dir)
    output_dir = Path(args.output_dir)
    npz_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    matrix = list(RUNGS)
    seeds = list(SEEDS)
    if args.smoke:
        matrix = [r for r in RUNGS if r["key"] == "vol_L8N16"]
        seeds = [11]

    run_records: list[dict] = []
    for seed in seeds:
        for rung in matrix:
            if args.skip_sim:
                label = run_label(seed, rung["key"])
                npz_path = npz_dir / f"{label}.npz"
                summary_path = npz_dir / f"{label}.summary.json"
                if not (npz_path.is_file() and summary_path.is_file()):
                    print(f"[missing] {label}", flush=True)
                    return 2
                with open(summary_path, encoding="utf-8") as handle:
                    summary = json.load(handle)
                run_records.append(
                    {"label": label, "summary": summary, "npz": npz_path,
                     "summary_path": summary_path, "reused": True}
                )
                continue
            run_records.append(
                ensure_run(rung, seed, npz_dir, args.force)
            )

    measurements = measure_all(run_records)
    apply_phase_validity_rules(measurements, run_records)
    gates = build_gate_block(measurements)

    sources = []
    for record in run_records:
        summary = record["summary"]
        with np.load(record["npz"], allow_pickle=False) as data:
            psi_mean_final = float(data["psi_mean"][-1])
            psi_var_final = float(data["psi_variance"][-1])
        second_moment = psi_mean_final ** 2 + psi_var_final
        sources.append(
            {
                "label": record["label"],
                "seed": int(summary["initial_conditions"]["seed"]),
                "n_cells": int(summary["initial_conditions"]["n_cells"]),
                "box_over_mu": float(
                    summary["initial_conditions"]["box_size_over_mu"]
                ),
                "tau_c": float(summary["quench"]["tau_c"]),
                "tau_form": float(summary["formation"]["formation_tau"]),
                "formation_variance_jump": float(
                    summary["formation"]["variance_jump"]
                ),
                "mean2_over_psi2_final": (
                    float(psi_mean_final ** 2 / second_moment)
                    if second_moment > 0.0 else None
                ),
                "domain_count_first": summary["measurements"][
                    "domain_count_first"
                ],
                "domain_count_last": summary["measurements"][
                    "domain_count_last"
                ],
                "network_regime": str(
                    summary["measurements"]["network_regime"]
                ),
                "npz_path": str(record["npz"]),
                "npz_sha256": sha256_file(record["npz"]),
                "summary_path": str(record["summary_path"]),
                "summary_sha256": sha256_file(record["summary_path"]),
                "reused": record["reused"],
                "rhs_evaluations": int(
                    summary["solver"]["rhs_evaluations"]
                ),
                "max_rhs_energy_balance_residual_relative": summary[
                    "energy_diagnostics"
                ]["max_abs_rhs_energy_balance_residual_relative"],
                "policy": summary["policy"],
            }
        )

    cross = cross_check_stage1(run_records)

    payload = {
        "protocol": {
            "step": "Stage-4 bias=0 pilot (Adim3)",
            "date": "2026-12-19",
            "design": (
                "reports/PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_"
                "2026-12-19.md sections4/5/6/8"
            ),
            "user_revision": (
                "resolution ladder starts at N>=24 (Stage-1 N=16 rung "
                "already insufficient; design extend-to-48 trigger fired)"
            ),
            "bias_over_mu3": 0.0,
            "annihilation_tested": False,
            "xi_eff_computed": False,
            "storage": "float32 psi_history (design2.2), local pilot_npz/",
            "measurement_single_source": (
                "ptum_stage4_stage1_feasibility.measure_run -> "
                "ptum_stage4_geometry.geometry_snapshot"
            ),
            "phase_validity_rules_added_2026_12_19": (
                "formation_rule_misfire (tau_form at/below the second output "
                "step -> W_form/W_coarse null) and window_precedes_quench "
                "(window ends before tau_c) — definitional phase "
                "requirements observed necessary after the (L8,N24,seed11) "
                "formation-rule misfire; disclosed, gates untouched, no "
                "tolerance changed"
            ),
            "ladder_aggregation": (
                "complete-case seed means: a rung value exists for a ladder "
                "only when all three seeds have a valid window there"
            ),
            "records_regenerated_2026_12_20": (
                "transient pilot_npz/ lost in workspace re-provision; all18 "
                "archives re-created by the frozen protocol and verified "
                "SHA-256-IDENTICAL to the originals (18/18), gates/verdicts/"
                "cross-check byte-identical; dual-classification fields "
                "(*_first) added per user directive (pre-rule validity and "
                "nulled aggregates preserved alongside the post-rule state)"
            ),
            "gates": {
                "G-A1_max_rel": GATE_A1_MAX_REL,
                "G-A2_max_rel": GATE_A2_MAX_REL,
                "G-X1_max_rel": GATE_X1_MAX_REL,
                "G-D1_max_rel": GATE_D1_MAX_REL,
                "G-D1_blocks_G-A1": True,
                "t95_df2": T95_DF2,
            },
            "verdict_rules": (
                "resolution converged = all evaluable windows pass G-A1 "
                "steps AND G-D1 band<=10%; volume stable = all evaluable "
                "windows pass G-A2; failure is recorded, never retuned"
            ),
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **_git_state(),
        },
        "matrix": [
            {"key": r["key"], "arm": r["arm"], "L": r["L"], "N": r["N"]}
            for r in RUNGS
        ],
        "sources": sources,
        "runs": measurements,
        "gates": gates,
        "stage1_cross_check": cross,
    }

    records_path = output_dir / "pilot_records.json"
    with open(records_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=1, allow_nan=False)
        handle.write("\n")
    report_path = output_dir / "PILOT_BIAS0_REPORT_2026-12-19.md"
    report_path.write_text(build_report(payload), encoding="utf-8")

    print(f"records: {records_path}")
    print(f"report:  {report_path}")
    for key, value in gates["verdicts"].items():
        if key != "evaluable_windows":
            print(f"  verdict {key}: {value}")
    return 0


def _git_state() -> dict[str, str]:
    import subprocess

    def run(*cmd: str) -> str:
        return subprocess.run(
            ["git", *cmd], capture_output=True, text=True, check=True
        ).stdout.strip()

    return {"commit": run("rev-parse", "HEAD"),
            "dirty": str(bool(run("status", "--porcelain"))).lower()}


if __name__ == "__main__":
    sys.exit(main())
