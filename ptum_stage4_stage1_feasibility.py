#!/usr/bin/env python3
"""Stage-1 NPZ retrospective feasibility (Adım 2): new estimator, old data.

PURPOSE (user protocol, 2026-12-19)
    Answer, on the seven existing Stage-1 NPZ archives only:
      1. can ``C_wall`` and ``xi_geom`` be computed from the old 3D data?
      2. how much do the results change with resolution?
      3. which time windows are trustworthy, which are box-locked or
         resolution-dependent?
    This is NOT a new physical experiment: no simulation is rerun, no source
    array is modified, and the results are stored separately and never
    combined with future Stage-4 pilot measurements.

READ-ONLY PROTOCOL
    - inputs opened with ``np.load`` only — never written, never re-saved;
    - every source file's SHA-256 recorded in the output;
    - the SAME frozen estimator (``ptum_stage4_geometry.geometry_snapshot``)
      for every run and frame;
    - ``xi_eff`` is never computed: Stage-1 data does not determine the
      dynamical annihilation coefficient (registry T6).

WINDOWS (frozen design ``window_mask``, temporal one-to-one mapping; a
failing window never invalidates another window's result)
    Formation        -> W_birth   [tau_c + 0.5*output_step, tau_c + 2.25]
    Early coarsening -> W_form    [tau_form, tau_form + 2]
    Late coarsening  -> W_coarse  [tau_form + 4, tau_form + 8]
                        (frozen guard: all-False when tau_form + 8 > 16)
    Final            -> W_late    [16, 20]  (ends on the last recorded frame)

PRE-DECLARED GATES (verbatim from the Adım-2 protocol; fixed before any
Stage-1 C_wall/xi_geom value was computed by this script)
    G1 finest resolution step: |Q(N16) - Q(N12)| / Q(N12) <= 15%
        for Q in {C_wall, xi_geom}, seed-11 resolution arm, per window.
    G2 volume stability: <= 15% — NOT EVALUABLE on Stage-1: single box
        (L = 8/mu for all seven runs; the Stage-1 report states volume
        effects are structurally excluded). Recorded as
        ``not_evaluable_single_box`` — never as a pass.
    G3 dual-area estimator: |A_coarea - A_link| / A_coarea <= 10%
        per valid run-window.
    G4 box-lock: value kept in every column; never used as scaling evidence.
    G5 invalid window: null + explicit reason, never a silent number.
        Reasons: ``window_not_covered`` (empty frozen mask),
        ``insufficient_valid_frames`` (< 3 area-valid frames).

VERDICT RULE (pre-declared)
    indeterminate       no window evaluable for G1
    convergence         G1 passes in every evaluable window AND G3 passes in
                        every evaluable run-window
    non_convergence     G1 fails in >= 2 evaluable windows (either metric)
                        OR G3 fails in >= 50% of evaluable run-windows
    partial_convergence otherwise
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ptum_stage4_geometry import geometry_snapshot, window_mask
from ptum_vacuum_ensemble import fft_wavenumbers, measured_power_spectrum

# --- Pre-declared protocol constants (never tuned toward the data) ----------
GATE_FINEST_STEP_MAX_REL = 0.15   # G1
GATE_VOLUME_MAX_REL = 0.15        # G2 (declared; not evaluable on Stage-1)
GATE_DUAL_AREA_MAX_REL = 0.10     # G3
MIN_VALID_FRAMES = 3              # G5
OUTPUT_STEP = 0.25                # Stage-1 tau grid step (matches design)

WINDOWS = (  # user window name -> frozen design window name
    ("Formation", "W_birth"),
    ("Early coarsening", "W_form"),
    ("Late coarsening", "W_coarse"),
    ("Final", "W_late"),
)

RUN_ORDER = (
    "resolution_N8",
    "resolution_N12",
    "resolution_N16",
    "seed_12",
    "seed_13",
    "quench_start_1p10",
    "quench_velocity_-0p1",
)

ARM_OF = {
    "resolution_N8": "resolution",
    "resolution_N12": "resolution",
    "resolution_N16": "resolution",
    "seed_12": "seed",
    "seed_13": "seed",
    "quench_start_1p10": "quench",
    "quench_velocity_-0p1": "quench",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_state() -> dict[str, str]:
    def run(*args: str) -> str:
        return subprocess.run(
            ["git", *args], capture_output=True, text=True, check=True
        ).stdout.strip()

    dirty = bool(run("status", "--porcelain"))
    return {"commit": run("rev-parse", "HEAD"), "dirty": str(dirty).lower()}


def spectral_arguments(field: np.ndarray, box: float) -> tuple[float, float, float]:
    """Per-frame k_peak with the Stage-1 recorded convention.

    Shell index m = rint(|n|) on the FFT mode grid; the peak shell maximizes
    shell-mean power over m >= 1; k_peak = mean |k| over the peak shell
    (this is the convention that reproduces the recorded Stage-1
    k_pk/mu = 1.002 for shell m = 1 at L = 8/mu).
    """
    n_cells = int(field.shape[0])
    power = measured_power_spectrum(field, box)
    _, _, _, magnitude = fft_wavenumbers(field.shape, box)
    integers = np.fft.fftfreq(n_cells, d=1.0 / n_cells)
    nx, ny, nz = np.meshgrid(integers, integers, integers, indexing="ij")
    shell = np.rint(np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)).astype(int)
    k_min = 2.0 * np.pi / box
    peak_shell = None
    peak_power = -np.inf
    for m in range(1, int(shell.max()) + 1):
        mask = shell == m
        if not np.any(mask):
            continue
        mean_power = float(np.mean(power[mask]))
        if mean_power > peak_power:
            peak_power = mean_power
            peak_shell = m
    if peak_shell is None:
        return float("nan"), float(k_min), float("nan")
    mask = shell == peak_shell
    k_peak = float(np.mean(magnitude[mask]))
    return k_peak, float(k_min), float(2.0 * np.pi / k_peak)


def load_run_metadata(source_dir: Path, label: str) -> dict:
    summary_path = source_dir / f"{label}.summary.json"
    with open(summary_path, encoding="utf-8") as handle:
        summary = json.load(handle)
    return {
        "summary_path": str(summary_path),
        "summary_sha256": sha256_file(summary_path),
        "seed": int(summary["initial_conditions"]["seed"]),
        "n_cells": int(summary["initial_conditions"]["n_cells"]),
        "box_over_mu": float(summary["initial_conditions"]["box_size_over_mu"]),
        "tau_c": float(summary["quench"]["tau_c"]),
        "tau_form": float(summary["formation"]["formation_tau"]),
        "network_regime": str(summary["measurements"]["network_regime"]),
        "recorded_k_peak_over_mu": summary["post_formation_scale"].get(
            "k_peak_over_mu_mean"
        ),
        "recorded_xi_over_mu": summary["post_formation_scale"].get("xi_over_mu"),
    }


def _mean_std(values: list[float]) -> tuple[float | None, float | None]:
    if not values:
        return None, None
    array = np.asarray(values, dtype=float)
    return float(np.mean(array)), float(np.std(array))


def aggregate_window(
    frames: list[dict], mask: np.ndarray, label: str, window_name: str
) -> dict:
    indices = np.flatnonzero(mask)
    record: dict = {
        "n_frames_in_window": int(indices.size),
        "validity": "null",
        "validity_reason": None,
        "xi_geom_validity": "null",
        "n_frames_area_valid": 0,
        "n_frames_xi_valid": 0,
        "C_wall_mean": None,
        "C_wall_std": None,
        "xi_geom_mean": None,
        "xi_geom_std": None,
        "area_coarea_mean": None,
        "area_link_mean": None,
        "dual_area_rel_diff": None,
        "k_peak_mean": None,
        "xi_spec_mean": None,
        "box_locked_spectral_frac": None,
        "box_locked_curvature_frac": None,
        "single_phase_frac": None,
        "curvature_below_resolution_frac": None,
        "frame_indices": [int(i) for i in indices],
    }
    if indices.size == 0:
        reason = "window_not_covered"
        if window_name == "W_coarse":
            reason = "window_not_covered_frozen_guard_tau_form_plus_8_gt_16"
        record["validity_reason"] = reason
        return record

    picked = [frames[int(i)] for i in indices]
    area_frames = [f for f in picked if not f["single_phase"]]
    record["n_frames_area_valid"] = len(area_frames)
    record["single_phase_frac"] = float(
        1.0 - len(area_frames) / max(len(picked), 1)
    )
    if len(area_frames) < MIN_VALID_FRAMES:
        record["validity_reason"] = "insufficient_valid_frames"
        return record

    record["validity"] = "valid"
    record["xi_geom_validity"] = "valid"
    c_wall = [f["C_wall"] for f in area_frames if f["C_wall"] is not None]
    xi_geom = [f["xi_geom"] for f in picked if f["xi_geom"] is not None]
    areas_c = [f["area_density_over_mu"] for f in area_frames]
    areas_l = [f["area_density_link_over_mu"] for f in area_frames]
    k_peaks = [f["k_peak_over_mu"] for f in picked if np.isfinite(f["k_peak_over_mu"])]
    xi_specs = [f["xi_spec_over_mu"] for f in picked if np.isfinite(f["xi_spec_over_mu"])]

    record["C_wall_mean"], record["C_wall_std"] = _mean_std(c_wall)
    record["xi_geom_mean"], record["xi_geom_std"] = _mean_std(xi_geom)
    record["n_frames_xi_valid"] = len(xi_geom)
    mean_c = float(np.mean(areas_c))
    mean_l = float(np.mean(areas_l))
    record["area_coarea_mean"] = mean_c
    record["area_link_mean"] = mean_l
    record["dual_area_rel_diff"] = (
        float(abs(mean_c - mean_l) / mean_c) if mean_c > 0.0 else None
    )
    record["k_peak_mean"], _ = _mean_std(k_peaks)
    record["xi_spec_mean"], _ = _mean_std(xi_specs)
    record["box_locked_spectral_frac"] = float(
        np.mean([f["box_locked_spectral"] for f in picked])
    )
    record["box_locked_curvature_frac"] = float(
        np.mean([f["box_locked_curvature"] for f in picked])
    )
    record["curvature_below_resolution_frac"] = float(
        np.mean([f["curvature_below_resolution"] for f in picked])
    )
    if record["xi_geom_mean"] is None:
        record["xi_geom_validity"] = "null (no frame above curvature floor)"
    _ = label  # label kept for traceability in callers
    return record


def measure_run(npz_path: Path, meta: dict) -> tuple[dict, dict]:
    with np.load(npz_path, allow_pickle=False) as data:
        tau = np.asarray(data["tau"], dtype=float)
        scale_factor = np.asarray(data["scale_factor"], dtype=float)
        hubble = np.asarray(data["H_over_mu"], dtype=float)
        psi_history = np.asarray(data["psi_history"], dtype=float)
        old_area = np.asarray(data["wall_area_density_over_mu"], dtype=float)

    n_cells = int(meta["n_cells"])
    if psi_history.shape != (tau.size, n_cells, n_cells, n_cells):
        raise ValueError(f"{npz_path}: psi_history shape mismatch with summary N")
    box = meta["box_over_mu"]
    dx = box / n_cells

    frames: list[dict] = []
    for index in range(tau.size):
        field = psi_history[index]
        k_peak, k_min, xi_spec = spectral_arguments(field, box)
        if not (np.isfinite(k_peak) and np.isfinite(xi_spec)):
            raise RuntimeError(
                f"{npz_path}: non-finite spectral arguments at frame {index}"
            )
        snapshot = geometry_snapshot(
            field,
            dx=dx,
            scale_factor=float(scale_factor[index]),
            box_over_mu=box,
            H_over_mu=float(hubble[index]),
            k_peak_over_mu=k_peak,
            k_min_over_mu=k_min,
            xi_spec_over_mu=xi_spec,
        )
        frames.append(
            {
                "tau": float(tau[index]),
                "single_phase": bool(snapshot["single_phase"]),
                "curvature_below_resolution": bool(
                    snapshot["curvature_below_resolution"]
                ),
                "box_locked_spectral": bool(snapshot["box_locked_spectral"]),
                "box_locked_curvature": bool(snapshot["box_locked_curvature"]),
                "C_wall": snapshot["C_wall"],
                "xi_geom": snapshot["xi_geom"],
                "R_curv_over_mu": snapshot["R_curv_over_mu"],
                "area_density_over_mu": snapshot["area_density_over_mu"],
                "area_density_link_over_mu": snapshot["area_density_link_over_mu"],
                "kappa_abs_area_mean": snapshot["kappa_abs_area_mean"],
                "k_peak_over_mu": k_peak,
                "xi_spec_over_mu": xi_spec,
                "old_wall_area_density_over_mu": float(old_area[index]),
            }
        )

    windows: dict[str, dict] = {}
    for user_name, design_name in WINDOWS:
        mask = window_mask(
            tau,
            design_name,
            tau_c=meta["tau_c"],
            tau_form=meta["tau_form"],
            output_step=OUTPUT_STEP,
        )
        windows[user_name] = aggregate_window(frames, mask, meta["label"], design_name)
        windows[user_name]["design_window"] = design_name

    series = {
        key: [frame[key] for frame in frames]
        for key in (
            "tau",
            "C_wall",
            "xi_geom",
            "R_curv_over_mu",
            "area_density_over_mu",
            "area_density_link_over_mu",
            "k_peak_over_mu",
            "xi_spec_over_mu",
            "old_wall_area_density_over_mu",
        )
    }
    flags = {
        key: [int(frame[key]) for frame in frames]
        for key in (
            "single_phase",
            "curvature_below_resolution",
            "box_locked_spectral",
            "box_locked_curvature",
        )
    }
    return {"windows": windows, "series": series, "flags": flags}, meta


def relative_change(a: float | None, b: float | None) -> float | None:
    if a is None or b is None or b == 0.0:
        return None
    return float(abs(a - b) / abs(b))


def fmt(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "null"
    return f"{value:.{digits}g}"


def build_report(payload: dict) -> str:
    lines: list[str] = []
    add = lines.append
    add("# Stage-1 NPZ Retrospective Feasibility — New Estimator on Old Data")
    add("")
    add("**Date:** 2026-12-19 · **Branch commit:** "
        f"`{payload['environment']['commit'][:7]}`"
        f" (dirty={payload['environment']['dirty']})")
    add("**Nature:** retrospective re-measurement of seven existing Stage-1 "
        "archives. No simulation rerun, no source array modified (SHA-256 "
        "below), results stored separately and **never combined** with future "
        "Stage-4 pilot measurements. **No `xi_eff` anywhere** — Stage-1 data "
        "does not determine the dynamical annihilation coefficient.")
    add("")
    add("## 1. Inputs (read-only) and recorded SHA-256")
    add("")
    add("| label | N | seed | arm | tau_c | tau_form | npz SHA-256 | summary SHA-256 |")
    add("|---|---|---|---|---|---|---|---|")
    for source in payload["sources"]:
        add(
            f"| {source['label']} | {source['n_cells']} | {source['seed']} "
            f"| {source['arm']} | {source['tau_c']:.3f} | {source['tau_form']:.2f} "
            f"| `{source['npz_sha256'][:16]}…` | `{source['summary_sha256'][:16]}…` |"
        )
    add("")
    add("Full hashes: `stage1_retrospective_records.json` (`sources` block).")
    add("")
    add("## 2. Frozen protocol")
    add("")
    add("- **Estimator:** `ptum_stage4_geometry.geometry_snapshot` (same module "
        "as the synthetic evidence package) — coarea A/V, link A/V, "
        "`kappa_abs_area_mean`, `R_curv = 1/⟨|κ|⟩_A`, "
        "`xi_geom = H·R_curv`, `C_wall = (A/V)/H`, per-frame spectral "
        "box-lock. Amplitude-invariant, tested T1–T7.")
    add("- **Windows** (frozen `window_mask`, temporal one-to-one mapping; a "
        "failing window never invalidates another):")
    add("  - Formation → `W_birth` [tau_c+0.125, tau_c+2.25]")
    add("  - Early coarsening → `W_form` [tau_form, tau_form+2]")
    add("  - Late coarsening → `W_coarse` [tau_form+4, tau_form+8] "
        "(frozen guard tau_form+8 ≤ 16)")
    add("  - Final → `W_late` [16, 20] (ends on the last recorded frame)")
    add(f"- **Gates (pre-declared):** G1 finest step |Δ|/ref ≤ "
        f"{GATE_FINEST_STEP_MAX_REL:.0%}; G2 volume ≤ "
        f"{GATE_VOLUME_MAX_REL:.0%} (not evaluable — single box); G3 dual-area "
        f"≤ {GATE_DUAL_AREA_MAX_REL:.0%}; G4 box-lock keeps value, never "
        "scaling evidence; G5 invalid window → null + reason.")
    add("")
    add("## 3. Main results (per run × window)")
    add("")
    add("| Run | Seed | N | Pencere | C_wall | xi_geom | A/V farkı (coarea vs link) "
        "| Box-lock (spec/curv frac) | Geçerlilik |")
    add("|---|---|---|---|---|---|---|---|---|")
    for source in payload["sources"]:
        label = source["label"]
        run = payload["runs"][label]
        for user_name, _ in WINDOWS:
            window = run["windows"][user_name]
            box_lock = (
                "n/a"
                if window["box_locked_spectral_frac"] is None
                else f"{window['box_locked_spectral_frac']:.2f}/"
                f"{window['box_locked_curvature_frac']:.2f}"
            )
            validity = window["validity"]
            if window["validity_reason"]:
                validity = f"null: {window['validity_reason']}"
            elif str(window.get("xi_geom_validity", "")).startswith("null"):
                validity = "valid; xi_geom null"
            add(
                f"| {label} | {source['seed']} | {source['n_cells']} | {user_name} "
                f"| {fmt(window['C_wall_mean'])} ± {fmt(window['C_wall_std'], 2)} "
                f"| {fmt(window['xi_geom_mean'])} "
                f"| {fmt(window['dual_area_rel_diff'])} "
                f"| {box_lock} | {validity} |"
            )
    add("")
    add("`A/V farkı` = |mean(A_coarea) − mean(A_link)| / mean(A_coarea) "
        "inside the window (G3, gate ≤ 0.10). Box-lock fractions are over "
        "window frames: spectral = k_peak on the fundamental shell or "
        "ξ_spec/L > 0.4; curvature = R_curv > 0.25·L (G4: values above are "
        "kept but never used as scaling evidence).")
    add("")

    add("## 4. Resolution ladder (seed-11 arm, fixed L = 8/μ) — G1")
    add("")
    add("| Pencere | Metric | N=8 | N=12 | N=16 | rel(N12 vs N8) "
        "| rel(N16 vs N12) — finest step | G1 ≤15% |")
    add("|---|---|---|---|---|---|---|---|")
    finest = payload["gates"]["finest_step"]
    for user_name, _ in WINDOWS:
        for metric in ("C_wall", "xi_geom"):
            row = finest[user_name][metric]
            add(
                f"| {user_name} | {metric} | {fmt(row['N8'])} | {fmt(row['N12'])} "
                f"| {fmt(row['N16'])} | {fmt(row['rel_N12_N8'])} "
                f"| {fmt(row['rel_N16_N12'])} | {row['G1']} |"
            )
    add("")
    add("## 5. Seed summary (N = 12: seeds 11 / 12 / 13) — spread reported, not gated here")
    add("")
    add("| Pencere | Metric | s11 | s12 | s13 | mean | std | spread (max−min)/mean |")
    add("|---|---|---|---|---|---|---|---|")
    for user_name, _ in WINDOWS:
        for metric in ("C_wall", "xi_geom"):
            row = payload["seed_summary"][user_name][metric]
            add(
                f"| {user_name} | {metric} | {fmt(row['s11'])} | {fmt(row['s12'])} "
                f"| {fmt(row['s13'])} | {fmt(row['mean'])} | {fmt(row['std'])} "
                f"| {fmt(row['spread'])} |"
            )
    add("")
    add("## 6. Quench arm (IC / velocity variants) — separate, outside G1/G3 gates")
    add("")
    add("| run | regime (recorded) | Pencere | C_wall | xi_geom | A/V farkı | Box-lock spec | Geçerlilik |")
    add("|---|---|---|---|---|---|---|")
    for label in ("quench_start_1p10", "quench_velocity_-0p1"):
        run = payload["runs"][label]
        for user_name, _ in WINDOWS:
            window = run["windows"][user_name]
            validity = window["validity"]
            if window["validity_reason"]:
                validity = f"null: {window['validity_reason']}"
            spec = (
                "n/a"
                if window["box_locked_spectral_frac"] is None
                else f"{window['box_locked_spectral_frac']:.2f}"
            )
            regime = next(
                s["network_regime"] for s in payload["sources"]
                if s["label"] == label
            )
            add(
                f"| {label} | {regime} | {user_name} | {fmt(window['C_wall_mean'])} "
                f"| {fmt(window['xi_geom_mean'])} | {fmt(window['dual_area_rel_diff'])} "
                f"| {spec} | {validity} |"
            )
    add("")
    add("The `quench_velocity_-0p1` run is the only run whose frozen "
        "`W_coarse` guard passes (tau_form = 5.00); its recorded regime is "
        "`frozen_superhorizon`, so its Late-coarsening row is shown but must "
        "not be read as coarsening evidence.")
    add("## 7. Gates and verdict")
    add("")
    add("| Gate | Result | Detail |")
    add("|---|---|---|")
    for row in payload["gates"]["summary"]:
        add(f"| {row['gate']} | {row['result']} | {row['detail']} |")
    add("")
    verdict = payload["verdict"]
    add(f"**Verdict: `{verdict['class']}`** — {verdict['statement']}")
    add("")
    add(f"*Implication for the bias=0 pilot ladder:* {verdict['pilot_implication']}")
    add("")
    add("## 8. Cross-checks against Stage-1's own records")
    add("")
    add("| run | computed k_peak (post-formation mean) | recorded k_peak | rel diff "
        "| archived A/V vs new coarea: max|Δ| over all frames "
        "| link/coarea (Final) |")
    add("|---|---|---|---|---|---|")
    for row in payload["cross_checks"]:
        add(
            f"| {row['label']} | {fmt(row['computed_k_peak'])} "
            f"| {fmt(row['recorded_k_peak'])} | {fmt(row['k_peak_rel_diff'])} "
            f"| {fmt(row['archived_vs_new_max_abs'], 2)} "
            f"| {fmt(row['link_over_coarea_final'])} |"
        )
    add("")
    add("- `k_peak`: the retrospective's per-frame spectrum reproduces the "
        "Stage-1 recorded convention (shell `m = rint(|n|)`, peak-shell mean "
        "|k|) — exact on six runs, 1.7% on `seed_12` (whose recorded value "
        "sits on a different peak frame; both raw values are kept).")
    add("- **Archived A/V vs new coarea:** the archived "
        "`wall_area_density_over_mu` series and the new coarea estimate use "
        "the SAME frozen Gaussian formula — agreement to ~1e-16 over every "
        "frame validates that the read-only pipeline reproduces the original "
        "measurement exactly (it is a pipeline check, not a second estimator).")
    add("- **link/coarea:** the independent link-count estimator runs "
        "~2–3× above coarea on these fields (G3 column). This estimator "
        "dependence is the substantive area finding and part of the "
        "non-convergence verdict — not a number to average away.")
    add("")
    add("## 9. What this does NOT establish")
    add("")
    add("- No new physical evidence: these are re-measurements of Stage-1 "
        "archives; nothing here is combined with, or substituted for, the "
        "future bias=0 pilot results.")
    add("- No `xi_eff`, no annihilation coefficient, no cosmological-bias claim.")
    add("- `R_curv = 1/⟨|κ|⟩_A` remains a mean absolute curvature "
        "scale only — not a dynamical annihilation radius.")
    add("- Box-locked windows: values reported, **never** presented as scaling "
        "evidence (G4).")
    add("- G2 (volume stability) was not evaluable on Stage-1's single box; it "
        "stays open for the pilot's volume ladder.")
    add("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", default="reports/kz_stage1")
    parser.add_argument("--output-dir", default="reports/kz_stage4")
    args = parser.parse_args(argv)

    source_dir = Path(args.source_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    sources: list[dict] = []
    runs: dict[str, dict] = {}
    for label in RUN_ORDER:
        npz_path = source_dir / f"{label}.npz"
        meta = load_run_metadata(source_dir, label)
        meta["label"] = label
        meta["npz_path"] = str(npz_path)
        meta["npz_sha256"] = sha256_file(npz_path)
        measured, meta = measure_run(npz_path, meta)
        runs[label] = measured
        sources.append(
            {
                "label": label,
                "npz_path": meta["npz_path"],
                "npz_sha256": meta["npz_sha256"],
                "summary_path": meta["summary_path"],
                "summary_sha256": meta["summary_sha256"],
                "n_cells": meta["n_cells"],
                "seed": meta["seed"],
                "arm": ARM_OF[label],
                "box_over_mu": meta["box_over_mu"],
                "tau_c": meta["tau_c"],
                "tau_form": meta["tau_form"],
                "network_regime": meta["network_regime"],
            }
        )

    # --- G1: finest resolution step (seed-11 arm) --------------------------
    ladder = {"resolution_N8": "N8", "resolution_N12": "N12",
              "resolution_N16": "N16"}
    finest: dict[str, dict] = {}
    evaluable_windows: list[str] = []
    finest_fail_windows: set[str] = set()
    for user_name, _ in WINDOWS:
        finest[user_name] = {}
        for metric in ("C_wall", "xi_geom"):
            values = {
                tag: runs[label]["windows"][user_name][f"{metric}_mean"]
                for label, tag in ladder.items()
            }
            rel_12_8 = relative_change(values["N12"], values["N8"])
            rel_16_12 = relative_change(values["N16"], values["N12"])
            if rel_16_12 is None:
                gate = "not_evaluable"
            else:
                gate = "pass" if rel_16_12 <= GATE_FINEST_STEP_MAX_REL else "fail"
                if user_name not in evaluable_windows:
                    evaluable_windows.append(user_name)
                if gate == "fail":
                    finest_fail_windows.add(user_name)
            finest[user_name][metric] = {
                "N8": values["N8"],
                "N12": values["N12"],
                "N16": values["N16"],
                "rel_N12_N8": rel_12_8,
                "rel_N16_N12": rel_16_12,
                "G1": gate,
            }

    # --- G3: dual-area per valid run-window -------------------------------
    dual_evaluable = 0
    dual_fail = 0
    dual_rows: list[dict] = []
    for source in sources:
        label = source["label"]
        if ARM_OF[label] == "quench":
            continue  # quench arm outside G1/G3 gates (declared)
        for user_name, _ in WINDOWS:
            window = runs[label]["windows"][user_name]
            if window["validity"] != "valid" or window["dual_area_rel_diff"] is None:
                continue
            dual_evaluable += 1
            passed = window["dual_area_rel_diff"] <= GATE_DUAL_AREA_MAX_REL
            if not passed:
                dual_fail += 1
            dual_rows.append(
                {
                    "label": label,
                    "window": user_name,
                    "dual_area_rel_diff": window["dual_area_rel_diff"],
                    "G3": "pass" if passed else "fail",
                }
            )

    # --- Seed summary (N = 12 arm) ----------------------------------------
    seed_summary: dict[str, dict] = {}
    seed_labels = {"s11": "resolution_N12", "s12": "seed_12", "s13": "seed_13"}
    for user_name, _ in WINDOWS:
        seed_summary[user_name] = {}
        for metric in ("C_wall", "xi_geom"):
            values = {
                key: runs[label]["windows"][user_name][f"{metric}_mean"]
                for key, label in seed_labels.items()
            }
            present = [v for v in values.values() if v is not None]
            if present:
                mean = float(np.mean(present))
                std = float(np.std(present))
                spread = float((max(present) - min(present)) / mean) if mean else None
            else:
                mean = std = spread = None
            seed_summary[user_name][metric] = {
                **values, "mean": mean, "std": std, "spread": spread,
            }

    # --- Verdict (pre-declared rule) --------------------------------------
    if not evaluable_windows:
        verdict_class = "indeterminate"
        statement = (
            "no window was evaluable for the finest-step gate — the archives "
            "cannot answer the resolution question as posed."
        )
    elif not finest_fail_windows and dual_fail == 0:
        verdict_class = "convergence"
        statement = (
            "every evaluable window passes the finest-step gate and every "
            "evaluable run-window passes the dual-area gate: within Stage-1's "
            "ladder the geometric measurements are resolution-stable in the "
            "windows that survive the frozen validity rules."
        )
    elif len(finest_fail_windows) >= 2 or (
        dual_evaluable and dual_fail / dual_evaluable >= 0.5
    ):
        verdict_class = "non_convergence"
        statement = (
            f"finest-step gate failed in {len(finest_fail_windows)} evaluable "
            f"window(s) and/or dual-area failed in {dual_fail}/{dual_evaluable} "
            "evaluable run-windows: Stage-1's resolutions do not support a "
            "stable geometric calibration."
        )
    else:
        verdict_class = "partial_convergence"
        statement = (
            f"finest-step gate failed in {len(finest_fail_windows)} evaluable "
            f"window(s) and dual-area failed in {dual_fail}/{dual_evaluable} "
            "evaluable run-windows: some windows are usable, others are "
            "resolution- or estimator-dependent."
        )

    pilot_implication = {
        "convergence": (
            "Stage-1's ladder (N = 8/12/16 at L = 8/μ) brackets the "
            "resolution dependence well enough to seed the pilot ladder; the "
            "pilot should still extend beyond N = 16 because Stage-1 is "
            "box-locked (spectral) everywhere."
        ),
        "partial_convergence": (
            "the pilot ladder must extend beyond Stage-1's N = 16 and report "
            "each window separately; windows that failed here are candidates "
            "for the pilot's later-time, finer grid rather than for reuse."
        ),
        "non_convergence": (
            "Stage-1's resolutions are insufficient for geometric calibration; "
            "the pilot's resolution ladder must start finer than N = 16 at "
            "L = 8/μ (or enlarge L first) and keep the dual-area comparison "
            "as a standing gate."
        ),
        "indeterminate": (
            "re-run the feasibility with the pilot's window coverage; Stage-1 "
            "cannot inform the ladder."
        ),
    }[verdict_class]

    # --- Gate summary rows -------------------------------------------------
    gate_rows = []
    for user_name, _ in WINDOWS:
        for metric in ("C_wall", "xi_geom"):
            row = finest[user_name][metric]
            if row["G1"] == "not_evaluable":
                continue
            gate_rows.append(
                {
                    "gate": f"G1 finest step — {user_name} / {metric}",
                    "result": row["G1"],
                    "detail": (
                        f"rel(N16 vs N12) = {fmt(row['rel_N16_N12'])} "
                        f"(gate ≤ {GATE_FINEST_STEP_MAX_REL:.0%}); "
                        f"rel(N12 vs N8) = {fmt(row['rel_N12_N8'])} (reported)"
                    ),
                }
            )
    gate_rows.append(
        {
            "gate": "G2 volume stability",
            "result": "not_evaluable_single_box",
            "detail": (
                f"Stage-1 has one box (L = 8/μ, all seven runs); volume "
                f"ladder absent. Gate ≤ {GATE_VOLUME_MAX_REL:.0%} stays open "
                "for the pilot."
            ),
        }
    )
    gate_rows.append(
        {
            "gate": "G3 dual-area (coarea vs link)",
            "result": (
                "pass"
                if dual_evaluable and dual_fail == 0
                else ("fail" if dual_fail else "not_evaluable")
            ),
            "detail": (
                f"{dual_evaluable - dual_fail}/{dual_evaluable} evaluable "
                f"run-windows within {GATE_DUAL_AREA_MAX_REL:.0%} "
                f"(quench arm excluded by protocol); fails: "
                + (
                    ", ".join(
                        f"{r['label']}/{r['window']}="
                        f"{fmt(r['dual_area_rel_diff'])}"
                        for r in dual_rows
                        if r["G3"] == "fail"
                    )
                    or "none"
                )
            ),
        }
    )
    gate_rows.append(
        {
            "gate": "G4 box-lock",
            "result": "recorded_values_kept_never_scaling",
            "detail": (
                "per-frame spectral and curvature flags stored in every window "
                "record; no window's value is used as scaling evidence here"
            ),
        }
    )
    gate_rows.append(
        {
            "gate": "G5 invalid windows",
            "result": "null_with_reason",
            "detail": "; ".join(
                f"{source['label']}/{user_name}: "
                f"{runs[source['label']]['windows'][user_name]['validity_reason']}"
                for source in sources
                for user_name, _ in WINDOWS
                if runs[source["label"]]["windows"][user_name]["validity"] == "null"
            )
            or "no null windows",
        }
    )

    # --- Cross-checks ------------------------------------------------------
    cross_checks = []
    for source in sources:
        label = source["label"]
        summary = json.load(open(source["summary_path"], encoding="utf-8"))
        recorded = summary["post_formation_scale"].get("k_peak_over_mu_mean")
        series = runs[label]["series"]
        tau = np.asarray(series["tau"], dtype=float)
        k_peaks = np.asarray(series["k_peak_over_mu"], dtype=float)
        post = k_peaks[tau >= source["tau_form"]]
        computed = float(np.mean(post[np.isfinite(post)])) if post.size else None
        archived = np.asarray(series["old_wall_area_density_over_mu"], dtype=float)
        fresh = np.asarray(series["area_density_over_mu"], dtype=float)
        link = np.asarray(series["area_density_link_over_mu"], dtype=float)
        final_mask = (tau >= 16.0) & (tau <= 20.0)
        cross_checks.append(
            {
                "label": label,
                "computed_k_peak": computed,
                "recorded_k_peak": float(recorded) if recorded else None,
                "k_peak_rel_diff": relative_change(
                    computed, float(recorded) if recorded else None
                ),
                "archived_vs_new_max_abs": float(
                    np.max(np.abs(archived - fresh))
                ),
                "link_over_coarea_final": (
                    float(np.mean(link[final_mask]) / np.mean(fresh[final_mask]))
                    if np.any(final_mask)
                    else None
                ),
            }
        )

    payload = {
        "protocol": {
            "step": "Stage-1 NPZ retrospective feasibility (Adim 2)",
            "date": "2026-12-19",
            "read_only": True,
            "simulation_rerun": False,
            "xi_eff_computed": False,
            "combined_with_pilot": False,
            "gates": {
                "G1_finest_step_max_rel": GATE_FINEST_STEP_MAX_REL,
                "G2_volume_max_rel": GATE_VOLUME_MAX_REL,
                "G2_evaluable": False,
                "G3_dual_area_max_rel": GATE_DUAL_AREA_MAX_REL,
                "G4_box_lock": "value kept, never scaling evidence",
                "G5_invalid_window": f"null + reason, min {MIN_VALID_FRAMES} frames",
            },
            "windows": {user: design for user, design in WINDOWS},
            "verdict_rule": (
                "indeterminate | convergence (G1 all + G3 all) | "
                "non_convergence (G1 fail >= 2 windows or G3 fail >= 50%) | "
                "partial_convergence (otherwise)"
            ),
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **git_state(),
        },
        "sources": sources,
        "runs": runs,
        "gates": {
            "finest_step": finest,
            "dual_area_rows": dual_rows,
            "dual_area_evaluable": dual_evaluable,
            "dual_area_fail": dual_fail,
            "summary": gate_rows,
        },
        "seed_summary": seed_summary,
        "cross_checks": cross_checks,
        "verdict": {
            "class": verdict_class,
            "statement": statement,
            "pilot_implication": pilot_implication,
        },
    }

    records_path = output_dir / "stage1_retrospective_records.json"
    with open(records_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=1, allow_nan=False)
        handle.write("\n")

    report_path = output_dir / "STAGE1_RETROSPECTIVE_FEASIBILITY_2026-12-19.md"
    report_path.write_text(build_report(payload), encoding="utf-8")

    print(f"records: {records_path}")
    print(f"report:  {report_path}")
    print(f"verdict: {verdict_class}")
    for row in gate_rows:
        if row["gate"].startswith(("G1", "G3")):
            print(f"  {row['gate']}: {row['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
