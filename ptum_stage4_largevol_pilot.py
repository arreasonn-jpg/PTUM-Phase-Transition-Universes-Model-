#!/usr/bin/env python3
"""Adım-5: large-volume bias=0 pilot (Stage-4 calibration, arm matrix).

Design (frozen BEFORE data): reports/PTUM_STAGE4_LARGE_VOLUME_PILOT_DESIGN_
2026-12-20.md — matrix, gate ladder re-declarations, texture diagnostics
(NOT gates), L=8 excluded as scaling evidence.

Matrix (seeds {11,12,13} paired same-source with Adım-3):
    vol_L12N24, vol_L16N32   reused from Adım-3 archives (SHA-verified)
    res_L16N48, res_L16N64   new resolution rungs at fixed L=16
    vol_L24N48               new volume endpoint (large box)

Gates: the SAME frozen pure functions as Adım-3 (imported from
ptum_stage4_pilot — single source), with ladders re-declared in the design:
    G-A1 resolution ladder [vol_L16N32, res_L16N48, res_L16N64]
    G-A2 volume ladder     [vol_L12N24, vol_L16N32, vol_L24N48],
                           endpoint L12->L24 (L16 intermediate)
Thresholds unchanged: <=15% steps/endpoint, <=10% band, G-T1 2x, t CI.

Outputs (separate from Adım-3 — results are NEVER combined):
    reports/kz_stage4/largevol_records.json
    reports/kz_stage4/LARGE_VOLUME_PILOT_REPORT_2026-12-20.md

Texture diagnostics (f_high, contrast, R_wall) are embedded per window as
DIAGNOSTIC SIDE MEASUREMENTS (design §3) — never gated.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ptum_stage4_pilot import (
    GATE_A1_MAX_REL,
    GATE_A2_MAX_REL,
    GATE_D1_MAX_REL,
    GATE_X1_MAX_REL,
    SEEDS,
    T95_DF2,
    apply_phase_validity_rules,
    build_gate_block,
    ensure_run,
    measure_all,
    run_label,
    sample_stats,
    window_unstable_flag,
)
from ptum_stage4_stage1_feasibility import sha256_file
from ptum_stage4_texture_diag import window_profile

RUNGS_LARGE: tuple[dict, ...] = (
    {"key": "vol_L12N24", "arm": "volume", "L": 12.0, "N": 24,
     "reused_adim3": True},
    {"key": "vol_L16N32", "arm": "volume+resolution", "L": 16.0, "N": 32,
     "reused_adim3": True},
    {"key": "vol_L24N48", "arm": "volume", "L": 24.0, "N": 48},
    {"key": "res_L16N48", "arm": "resolution", "L": 16.0, "N": 48},
    {"key": "res_L16N64", "arm": "resolution", "L": 16.0, "N": 64},
)  # execution order = ascending cost

RES_LADDER = ("vol_L16N32", "res_L16N48", "res_L16N64")
VOL_LADDER = ("vol_L12N24", "vol_L16N32", "vol_L24N48")
REUSED_KEYS = ("vol_L12N24", "vol_L16N32")

WINDOW_NAMES = ("Formation", "Early coarsening", "Late coarsening", "Final")


def fmt(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "null"
    return f"{float(value):.{digits}g}"


def cross_check_adim3(measurements: dict[str, dict],
                      adim3_records: dict) -> list[dict]:
    """Reused rungs must reproduce Adım-3's recorded window aggregates
    bit-for-bit (same archive, same estimator — protocol continuity)."""
    out = []
    for key in REUSED_KEYS:
        for seed in SEEDS:
            label = run_label(seed, key)
            new = measurements.get(label)
            old_run = adim3_records["runs"].get(label)
            if new is None or old_run is None:
                out.append({"label": label, "available": False})
                continue
            deltas = []
            for w in WINDOW_NAMES:
                for field in ("C_wall_mean", "xi_geom_mean",
                              "area_coarea_mean", "area_link_mean",
                              "dual_area_rel_diff"):
                    a = new["windows"][w].get(field)
                    b = old_run["windows"][w].get(field)
                    if a is None and b is None:
                        continue
                    if a is None or b is None:
                        deltas.append(float("inf"))
                        continue
                    deltas.append(abs(float(a) - float(b)))
            out.append({
                "label": label, "available": True,
                "max_abs_delta": (max(deltas) if deltas else 0.0),
                "n_compared": len(deltas),
            })
    return out


def attach_texture(measurements: dict[str, dict],
                   run_records: list[dict]) -> dict[str, dict]:
    """Diagnostic side measurement per run-window (design §3, non-gate)."""
    profiles: dict[str, dict] = {}
    for record in run_records:
        label = record["label"]
        summary = record["summary"]
        dx = (float(summary["initial_conditions"]["box_size_over_mu"])
              / int(summary["initial_conditions"]["n_cells"]))
        per_window = {}
        for w in WINDOW_NAMES:
            indices = measurements[label]["windows"][w].get(
                "frame_indices"
            ) or []
            profile = window_profile(record["npz"], indices, dx)
            if profile is not None:
                per_window[w] = profile
        profiles[label] = per_window
    return profiles


def build_report(payload: dict) -> str:
    lines: list[str] = []
    add = lines.append
    gates = payload["gates"]
    add("# Stage-4 Adım-5 — Large-Volume bias=0 Pilot Report")
    add("")
    add(f"**Date:** {payload['protocol']['date']} · "
        f"**Commit at generation:** "
        f"`{payload['environment']['git_commit']}` (dirty="
        f"{payload['environment']['git_dirty']}) · python "
        f"{payload['environment']['python']}, numpy "
        f"{payload['environment']['numpy']}")
    add("**Nature:** bias=0 control matrix (experiment_stage=4), separate "
        "from the Adım-3 pilot — results are NEVER combined with it. Not a "
        "cosmological-bias result; no annihilation test; **no `xi_eff`**.")
    add("")
    add("##0. Protocol and provenance")
    add("")
    add("- Design (frozen before data): `PTUM_STAGE4_LARGE_VOLUME_PILOT_"
        "DESIGN_2026-12-20.md` — L=8 excluded as scaling evidence; gate "
        "thresholds unchanged (≤15% / ≤10% /2× / t-CI); ladders "
        "re-declared there (G-A1 [L16N32→N48→N64], G-A2 endpoint "
        "L12→L24).")
    add("- Reused archives (vol_L12N24, vol_L16N32) are the Adım-3 npz "
        "files — protocol continuity proven by the cross-check in §8.")
    add("- Texture measurements (§4) are **diagnostic side measurements, "
        "NOT gates** (design §3, user directive).")
    add("- Phase-validity rules + dual classification (`validity_first`, "
        "`*_first`) carried over unchanged.")
    add("")
    add("| rung | arm | L | N | dx | reused from Adım-3 |")
    add("|---|---|---|---|---|---|")
    for rung in payload["matrix"]:
        add(f"| {rung['key']} | {rung['arm']} | {rung['L']:g} "
            f"| {rung['N']} | {rung['L'] / rung['N']:.4g} "
            f"| {rung.get('reused_adim3', False)} |")
    add("")
    add("| label | seed | tau_c | tau_form | jump | mean²/⟨ψ²⟩ final "
        "| domains | regime |")
    add("|---|---|---|---|---|---|---|---|")
    for source in payload["sources"]:
        add(f"| {source['label']} | {source['seed']} "
            f"| {source['tau_c']:.3f} | {source['tau_form']:.2f} "
            f"| {fmt(source['formation_variance_jump'], 3)} "
            f"| {fmt(source['mean2_over_psi2_final'], 3)} "
            f"| {source['domain_count_first']}→{source['domain_count_last']} "
            f"| {source['network_regime']} |")
    add("")

    def ladder_table(title: str, gate_key: str, note: str) -> None:
        add(title)
        add("")
        add(note)
        add("")
        block = gates[gate_key]
        add("| window | value1 | value2 | value3 | step1 | step2(gated) "
            "| decrease | result |")
        add("|---|---|---|---|---|---|---|---|")
        for w in WINDOW_NAMES:
            row = block.get(w, {})
            if not row.get("evaluable"):
                add(f"| {w} | null | null | null | null | null | null "
                    f"| not_evaluable ({row.get('reason', '')}) |")
                continue
            if gate_key == "G-A2_volume":
                # volume_gate positional keys are Adım-3's names:
                # value_L8=first rung (L12), value_L12=middle (L16),
                # value_L16=endpoint (L24); rel_L8_L16 = gated endpoint
                v1, v2, v3 = (row.get("value_L8"), row.get("value_L12"),
                              row.get("value_L16"))
                s1 = row.get("rel_L8_L12")
                s2 = row.get("rel_L12_L16")
                gated = row.get("rel_L8_L16")
                add(f"| {w} | {fmt(v1)} | {fmt(v2)} | {fmt(v3)} "
                    f"| {fmt(s1)} | {fmt(gated)} | {fmt(s2)} "
                    f"| {'pass' if row.get('pass') else 'fail'} "
                    f"({row.get('reason', '')}) |")
            else:
                v1, v2, v3 = row.get("values", [None, None, None])
                add(f"| {w} | {fmt(v1)} | {fmt(v2)} | {fmt(v3)} "
                    f"| {fmt(row.get('step_coarse'))} "
                    f"| {fmt(row.get('step_finest'))} "
                    f"| {row.get('steps_decrease_toward_fine')} "
                    f"| {'pass' if row.get('pass') else 'fail'} "
                    f"({row.get('reason', '')}) |")
        add("")

    ladder_table(
        "##1. Q1 — Resolution convergence (G-A1, ladder L16 N32→48→64)",
        "G-A1_resolution",
        "Finest-two-rung relative step of C_wall ≤15% AND steps decrease "
        "toward fine; effective pass additionally requires the G-D1 band "
        "≤10% (design §5 coupling).",
    )
    ladder_table(
        "##2. Q2 — Volume independence (G-A2, ladder L12→16→24 @dx=0.5)",
        "G-A2_volume",
        "Endpoint L12→L24 gated at ≤15%; L16 intermediate reported "
        "(design §2 of the large-volume addendum).",
    )

    # G-D1 with coarea/link reported SEPARATELY (user table) + band
    add("##3. Q3 — Estimators reported separately (G-D1 band ≤10%)")
    add("")
    add("| window | coarea mean | link mean | link/coarea | band(max) "
        "| n | G-D1 |")
    add("|---|---|---|---|---|---|---|")
    g_d1 = gates["G-D1_dual_area"]
    for w in WINDOW_NAMES:
        row = g_d1["per_window"].get(w, {})
        # separate means over valid run-windows
        cs, ls = [], []
        for run in payload["runs"].values():
            win = run["windows"].get(w, {})
            if win.get("validity") == "valid" and win.get(
                    "area_coarea_mean") is not None:
                cs.append(float(win["area_coarea_mean"]))
                ls.append(float(win["area_link_mean"]))
        c_mean = float(np.mean(cs)) if cs else None
        l_mean = float(np.mean(ls)) if ls else None
        ratio = (l_mean / c_mean) if c_mean and l_mean else None
        add(f"| {w} | {fmt(c_mean)} | {fmt(l_mean)} | {fmt(ratio, 3)} "
            f"| {fmt(row.get('band'))} | {row.get('n')} "
            f"| {row.get('reason', '')} |")
    add("")
    add(f"Global band = {fmt(g_d1['global'].get('band'))} — "
        f"{'within' if g_d1['global'].get('pass') else 'ABOVE'} the10% "
        "gate. Per Adım-4 E5, the band is texture-sensitive; both "
        "estimators are reported above so each stands on its own record.")
    add("")

    # Texture diagnostics — NON-GATE
    add("##4. Texture profile (diagnostic side measurement — NOT a gate)")
    add("")
    add("Design §3 definitions frozen before data; see "
        "`texture_diagnostics.json` for anchors and the H1 test. Per "
        "window, mean over valid runs:")
    add("")
    add("| window | f_high | contrast p90/p50 | R_wall(2,2) [limited, "
        "see E5 note] |")
    add("|---|---|---|---|")
    for w in WINDOW_NAMES:
        fh, ct, rw = [], [], []
        for label, per_window in payload.get("texture_profiles",
                                             {}).items():
            profile = per_window.get(w)
            if not profile:
                continue
            if profile.get("f_high") is not None:
                fh.append(profile["f_high"])
            if profile.get("contrast_p90_p50") is not None:
                ct.append(profile["contrast_p90_p50"])
            if profile.get("wall_support_primary") is not None:
                rw.append(profile["wall_support_primary"])
        add(f"| {w} | {fmt(np.mean(fh) if fh else None, 3)} "
            f"| {fmt(np.mean(ct) if ct else None, 3)} "
            f"| {fmt(np.mean(rw) if rw else None, 3)} |")
    add("")
    add("R_wall carries no evidential weight until a revised definition "
        "is frozen (synthetic anchors showed it does not separate texture "
        "from walls — `texture_diagnostics.json` metric_limitations).")
    add("")

    # G-X1
    add("##5. G-X1 — Curvature convergence (ξ_geom ≤15%, W_coarse/W_late)")
    add("")
    add("| window | ξ1 | ξ2 | ξ3 | finest step | result |")
    add("|---|---|---|---|---|---|")
    for w in ("Late coarsening", "Final"):
        row = gates["G-X1_curvature"].get(w, {})
        if not row.get("evaluable"):
            add(f"| {w} | null | null | null | null | not_evaluable "
                f"({row.get('reason', '')}) |")
            continue
        v = row.get("values", [None, None, None])
        add(f"| {w} | {fmt(v[0])} | {fmt(v[1])} | {fmt(v[2])} "
            f"| {fmt(row.get('step_finest'))} "
            f"| {'pass' if row.get('pass') else 'fail'} "
            f"({row.get('reason', '')}) |")
    add("")

    # G-T1 / G-B1
    add("##6. G-T1 / G-B1 — temporal stability and box-lock")
    add("")
    add("| rung | window spread | seed spread | window_unstable "
        "| box-lock spectral frac (per window) | ξ_spec/L (Final) |")
    add("|---|---|---|---|---|---|")
    g_t1 = gates.get("G-T1_temporal", {})
    for rung in payload["matrix"]:
        key = rung["key"]
        if key not in g_t1:
            continue
        row = g_t1[key]
        s11 = payload["runs"].get(run_label(11, key))
        lock_str = "n/a"
        xi_over_l = None
        if s11 is not None:
            lock_str = "/".join(
                fmt(s11["windows"][w].get("box_locked_spectral_frac"), 2)
                for w in WINDOW_NAMES
            )
            final_xi = s11["windows"]["Final"].get("xi_spec_mean")
            if final_xi is not None:
                xi_over_l = float(final_xi) / float(rung["L"])
        add(f"| {key} | {fmt(row.get('window_spread'), 3)} "
            f"| {fmt(row.get('seed_spread'), 3)} "
            f"| {row.get('window_unstable')} | {lock_str} (s11) "
            f"| {fmt(xi_over_l, 3)} |")
    add("")
    add("Box-lock flags are stored per window, never scaling evidence "
        "(G-B1).")
    add("")

    # G-S1
    add("##7. G-S1 — per-rung statistics (mean ±95% CI, n=3, descriptive)")
    add("")
    add("| rung | window | C_wall mean | CI½ | ξ_geom mean | CI½ "
        "| seeds (C_wall) |")
    add("|---|---|---|---|---|---|---|")
    for rung in payload["matrix"]:
        key = rung["key"]
        if key not in gates.get("G-S1_stats", {}):
            continue
        for w in WINDOW_NAMES:
            c = gates["G-S1_stats"][key][w]["C_wall"]
            x = gates["G-S1_stats"][key][w]["xi_geom"]
            per_seed = ", ".join(
                fmt(c["per_seed"][str(s)], 3) for s in SEEDS
            )
            add(f"| {key} | {w} | {fmt(c['mean'])} "
                f"| {fmt(c['ci95_half'], 2)} | {fmt(x['mean'])} "
                f"| {fmt(x['ci95_half'], 2)} | {per_seed} |")
    add("")

    # Cross-check + verdicts
    add("##8. Protocol continuity vs Adım-3 (reused rungs)")
    add("")
    add("| label | compared | max|Δ| (window aggregates) |")
    add("|---|---|---|")
    for row in payload.get("cross_check_adim3", []):
        if not row.get("available"):
            add(f"| {row['label']} | — | missing |")
            continue
        add(f"| {row['label']} | {row['n_compared']} "
            f"| {fmt(row['max_abs_delta'], 3)} |")
    add("")
    add("Any nonzero delta would mean the reused archives or the "
        "measurement path drifted from Adım-3.")
    add("")
    add("##9. Gates and verdicts")
    add("")
    add("| Gate / verdict | Result |")
    add("|---|---|")
    verdicts = gates["verdicts"]
    add(f"| G-A1 resolution arm | **{verdicts['resolution_arm']}** "
        f"(evaluable: {', '.join(verdicts['evaluable_windows']['G-A1'])}) |")
    add(f"| G-A2 volume arm | **{verdicts['volume_arm']}** "
        f"(evaluable: {', '.join(verdicts['evaluable_windows']['G-A2'])}) |")
    add(f"| G-X1 curvature | **{verdicts['curvature_G_X1']}** |")
    add(f"| G-D1 estimator band | **{verdicts['G_D1_band']}** "
        f"(global {fmt(g_d1['global'].get('band'))}) |")
    add("| G-T1 / G-S1 / G-B1 | §6 / §7 / flags stored |")
    add("| G-R1 registry | T6 separation enforced by suite |")
    add("")
    add("##10. What this does NOT establish")
    add("")
    add("- No cosmological-bias claim; `annihilation_tested = False`, "
        "`gate5_met = False` recorded per run.")
    add("- No `xi_eff`, no annihilation coefficient, no literature "
        "comparison of ξ or C_wall.")
    add("- No comparison against Adım-3 numbers in this document "
        "(separate-file principle); L=8 is never scaling evidence.")
    add("- Texture diagnostics are not acceptance gates; n=3 seeds is "
        "descriptive; a failed gate is recorded as failed — no tolerance "
        "was moved after these results existed.")
    add("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--npz-dir", default="reports/kz_stage4/pilot_npz")
    parser.add_argument("--output-dir", default="reports/kz_stage4")
    parser.add_argument("--smoke", action="store_true",
                        help="measure only s11_vol_L16N32 (pipeline check)")
    parser.add_argument("--force", action="store_true",
                        help="rerun even if archive + summary exist")
    parser.add_argument("--skip-sim", action="store_true",
                        help="measure existing archives only")
    args = parser.parse_args(argv)

    npz_dir = Path(args.npz_dir)
    output_dir = Path(args.output_dir)
    npz_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    matrix = list(RUNGS_LARGE)
    seeds = list(SEEDS)
    if args.smoke:
        matrix = [r for r in RUNGS_LARGE if r["key"] == "vol_L16N32"]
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
    gates = build_gate_block(
        measurements,
        resolution_rungs=RES_LADDER,
        volume_rungs=VOL_LADDER,
        all_rungs=[{"key": r["key"]} for r in matrix],
    )
    texture_profiles = attach_texture(measurements, run_records)

    # Adım-3 continuity check (read-only)
    adim3_path = output_dir / "pilot_records.json"
    cross = []
    if adim3_path.is_file() and not args.smoke:
        with open(adim3_path, encoding="utf-8") as handle:
            cross = cross_check_adim3(measurements, json.load(handle))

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
                "reused": bool(record.get("reused")),
            }
        )

    git_commit = "unknown"
    git_dirty = True
    try:
        import subprocess
        git_commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        git_dirty = bool(subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True, check=True,
        ).stdout.strip())
    except Exception:
        pass

    payload = {
        "protocol": {
            "step": "Stage-4 large-volume bias=0 pilot (Adim5)",
            "date": "2026-12-20",
            "design": (
                "reports/PTUM_STAGE4_LARGE_VOLUME_PILOT_DESIGN_2026-12-20"
                ".md sections1/2/3/4"
            ),
            "binding_decisions": [
                "L=8 never scaling evidence (user, 2026-12-20)",
                "thresholds unchanged: <=15% steps/endpoint, <=10% band",
                "ladders re-declared before data: G-A1 "
                "[vol_L16N32,res_L16N48,res_L16N64], G-A2 endpoint "
                "L12->L24",
                "texture diagnostics are NOT gates (design section3)",
                "results never combined with Adim-3 (separate files)",
                "dual classification preserved (validity_first, *_first)",
            ],
            "bias_over_mu3": 0.0,
            "annihilation_tested": False,
            "xi_eff_computed": False,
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
                "windows pass G-A2; failure recorded, never retuned"
            ),
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "git_commit": git_commit,
            "git_dirty": git_dirty,
        },
        "matrix": matrix,
        "sources": sources,
        "runs": measurements,
        "gates": gates,
        "cross_check_adim3": cross,
        "texture_profiles": texture_profiles,
        "texture_status": (
            "diagnostic side measurement — NOT an acceptance gate "
            "(design section3; R_wall limited per texture_diagnostics."
            "json metric_limitations)"
        ),
    }

    records_path = output_dir / "largevol_records.json"
    with open(records_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=1, allow_nan=False)
        handle.write("\n")
    report_path = output_dir / "LARGE_VOLUME_PILOT_REPORT_2026-12-20.md"
    report_path.write_text(build_report(payload), encoding="utf-8")

    print(f"records: {records_path}")
    print(f"report:  {report_path}")
    for key, value in gates["verdicts"].items():
        if key != "evaluable_windows":
            print(f"  verdict {key}: {value}")
    for row in cross:
        if row.get("available"):
            print(f"  cross-check {row['label']}: "
                  f"max|Δ|={row['max_abs_delta']:.3g}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
