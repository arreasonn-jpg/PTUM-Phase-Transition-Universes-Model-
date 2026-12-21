"""PTUM Stage-4 Adım-8 — Box-lock vs finite-volume separation (read-only).

Research question (frozen, user 2026-12-21):
    Does the Final window's GEOMETRIC stability correspond to a real
    physical network scale INDEPENDENT of the spectral box-lock?

Design (frozen BEFORE any Adım-8 verdict number existed):
    reports/PTUM_STAGE4_BOXLOCK_SPLIT_DESIGN_2026-12-21.md

Binding methodological rules (user):
    1. k_peak = k_min results are NEVER scaling evidence.
    2. No separation from the fundamental mode in larger boxes is an
       EXPLICIT FINITE-VOLUME LIMITATION — never a failure.
    3. L=8 is excluded entirely (never scaling evidence); ladder is
       L=12 → 16 → 24 @ dx = 0.5.
    4. Geometric numerical convergence ≠ physical-coefficient
       justification; no coefficient is produced; C_wall stays
       uncalibrated for cosmological use until this gate closes.
    5. Gate 5 = NOT MET; four-thing separation holds.

NO NEW SIMULATION MATRIX. Inputs read-only: largevol_records.json
(window aggregates + per-frame series) and Adım-6 final_verify_evidence.json
(R_curv ladder continuity). Frozen constants are QUOTED from
ptum_stage4_geometry.py (SPECTRAL_KPEAK_KMIN_TOL=1.05,
SPECTRAL_XI_OVER_L_MAX=0.4, CURVATURE_R_OVER_L_MAX=0.25), never
re-derived. pilot_npz archives are NOT required (CI-checkout compatible;
Adım-7 Tier-2 semantics unchanged).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

from ptum_stage4_final_verify import (
    seed_mean_ladder,
    window_series_mean,
)
from ptum_stage4_gd1_interpret import (
    _tier1_integrity,
    _tier2_npz,
    load_records,
)
from ptum_stage4_largevol_pilot import RES_LADDER, WINDOW_NAMES
from ptum_stage4_pilot import SEEDS, relative_change

# --- Frozen constants -------------------------------------------------------

VOLUME_LADDER: tuple[tuple[str, float], ...] = (
    ("vol_L12N24", 12.0),
    ("vol_L16N32", 16.0),
    ("vol_L24N48", 24.0),
)  # dx = 0.5; L=8 EXCLUDED (standing rule: never scaling evidence)

# quoted from ptum_stage4_geometry.py — never re-derived
SPECTRAL_KPEAK_KMIN_TOL = 1.05
SPECTRAL_XI_OVER_L_MAX = 0.4
CURVATURE_R_OVER_L_MAX = 0.25

# frozen decision rules (design §2, pre-analysis)
TRACKS_MAX_RATIO = 1.25       # A1 tracks_fundamental
SEPARATING_MIN_RATIO = 2.0    # A1 separating (ratio ∝ L)
XI_BOX_MAX_RATIO = 1.25       # A2 box_scaled
XI_PHYSICAL_MAX = 0.75        # A2 physical (L24 ≤ 0.75 × L12)
DX_INVARIANT_MAX_REL = 0.01   # supporting: k_peak dx-invariance
GEOM_CONVERGED_MAX_REL = 0.15 # A3 (unchanged gate threshold)
LOCK_FRAC_MIN = 0.5

NON_CLAIMS: tuple[str, ...] = (
    "k_peak = k_min / on-fundamental results are NEVER scaling evidence; "
    "non-separation from the fundamental mode is an EXPLICIT FINITE-"
    "VOLUME LIMITATION, never a failure.",
    "No new physical claim; no coefficient; C_wall stays uncalibrated "
    "for cosmological use until this finite-volume gate closes.",
    "Estimators/gates/thresholds/verdicts unchanged; no winner between "
    "estimators; sensitivity blocks stay labeled.",
    "CI success does NOT re-verify raw npz (Tier-2 semantics from "
    "Adım-7 unchanged).",
    "R_curv is not an annihilation radius; H1 diagnostic-only; "
    "Formation/Early texture arm; four-thing separation holds; "
    "Gate 5 = NOT MET.",
)

DESIGN_PATH = "reports/PTUM_STAGE4_BOXLOCK_SPLIT_DESIGN_2026-12-21.md"


# --- Frozen classification helpers (pure; unit-tested) ----------------------

def classify_kpeak(ratios: list[float | None]) -> str:
    """A1: does k_peak/k_min leave the box as L grows?"""
    if any(v is None or v <= 0.0 for v in ratios) or len(ratios) != 3:
        return "not_evaluable"
    lo, hi = float(min(ratios)), float(max(ratios))
    r12, r24 = float(ratios[0]), float(ratios[2])
    if hi / lo <= TRACKS_MAX_RATIO and r24 / r12 <= TRACKS_MAX_RATIO:
        return "tracks_fundamental"
    if r24 / r12 >= SEPARATING_MIN_RATIO:
        return "separating"
    return "inconclusive"


def classify_xi_over_l(values: list[float | None]) -> str:
    """A2: does ξ_spec/L fall like 1/L (physical) or stay flat (box)?"""
    if any(v is None or v <= 0.0 for v in values) or len(values) != 3:
        return "not_evaluable"
    lo, hi = float(min(values)), float(max(values))
    if hi / lo <= XI_BOX_MAX_RATIO:
        return "box_scaled"
    if float(values[2]) <= XI_PHYSICAL_MAX * float(values[0]):
        return "physical"
    return "inconclusive"


def classify_spectral(a1: str, a2: str) -> str:
    """A4 per-window spectral verdict (design §2/A4)."""
    if a1 == "not_evaluable" or a2 == "not_evaluable":
        return "not_evaluable"
    if a1 == "tracks_fundamental" and a2 == "box_scaled":
        return "finite_volume_limited"
    if a1 == "separating" and a2 == "physical":
        return "physical_scale_established"
    return "mixed"


# --- Axis A1 — k_peak vs the fundamental mode ------------------------------

def _seed_mean(runs: dict, window: str, field: str,
               rung: str) -> float | None:
    return seed_mean_ladder(runs, window, field, (rung,))[0]


def axis_a1_kpeak(runs: dict) -> dict:
    per_window: dict[str, dict] = {}
    for window in WINDOW_NAMES:
        ratios: list[float | None] = []
        k_peaks: list[float | None] = []
        xi_means: list[float | None] = []
        lock_fracs: list[float | None] = []
        branch_attribution: dict[str, str] = {}
        for rung, box in VOLUME_LADDER:
            k = _seed_mean(runs, window, "k_peak_mean", rung)
            xi = _seed_mean(runs, window, "xi_spec_mean", rung)
            frac = _seed_mean(runs, window, "box_locked_spectral_frac",
                              rung)
            k_min = 2.0 * math.pi / box
            k_peaks.append(k)
            xi_means.append(xi)
            lock_fracs.append(frac)
            ratios.append(None if k is None else k / k_min)
            if k is None or xi is None:
                branch_attribution[rung] = "not_evaluable"
            else:
                k_branch = k <= SPECTRAL_KPEAK_KMIN_TOL * k_min
                xi_branch = xi > SPECTRAL_XI_OVER_L_MAX * box
                branch_attribution[rung] = (
                    "k_branch" if k_branch
                    else ("xi_branch" if xi_branch else "none"))
        # supporting: dx-invariance of k_peak over the L=16 res ladder
        res_k = [_seed_mean(runs, window, "k_peak_mean", rung)
                 for rung in RES_LADDER]
        res_present = [v for v in res_k if v is not None]
        if len(res_present) == len(RES_LADDER) and \
                float(np.mean(res_present)) != 0.0:
            dev = (max(res_present) - min(res_present)) / \
                float(np.mean(res_present))
            dx_class = ("dx_invariant" if dev <= DX_INVARIANT_MAX_REL
                        else "dx_sensitive")
        else:
            dev, dx_class = None, "not_evaluable"
        classification = ("no_data" if window == "Late coarsening"
                          else classify_kpeak(ratios))
        per_window[window] = {
            "k_peak_by_volume": dict(
                zip([r for r, _ in VOLUME_LADDER], k_peaks)),
            "k_peak_over_kmin_by_volume": dict(
                zip([r for r, _ in VOLUME_LADDER], ratios)),
            "classification": classification,
            "branch_attribution": branch_attribution,
            "lock_frac_by_volume": dict(
                zip([r for r, _ in VOLUME_LADDER], lock_fracs)),
            "locked_all_volumes": bool(
                all(f is not None and f >= LOCK_FRAC_MIN
                    for f in lock_fracs)),
            "k_peak_dx_invariance": {"max_rel_dev": dev,
                                     "classification": dx_class,
                                     "values_res_ladder": res_k},
        }
    return {"per_window": per_window,
            "k_min_definition": "k_min = 2π/L (fundamental mode)",
            "ladder": [r for r, _ in VOLUME_LADDER],
            "l8_excluded": True}


# --- Axis A2 — ξ_spec/L ladder ---------------------------------------------

def axis_a2_xi_over_l(runs: dict) -> dict:
    per_window: dict[str, dict] = {}
    for window in WINDOW_NAMES:
        values: list[float | None] = []
        xi_means: list[float | None] = []
        for rung, box in VOLUME_LADDER:
            xi = _seed_mean(runs, window, "xi_spec_mean", rung)
            xi_means.append(xi)
            values.append(None if xi is None else xi / box)
        classification = ("no_data" if window == "Late coarsening"
                          else classify_xi_over_l(values))
        per_window[window] = {
            "xi_spec_by_volume": dict(
                zip([r for r, _ in VOLUME_LADDER], xi_means)),
            "xi_over_L_by_volume": dict(
                zip([r for r, _ in VOLUME_LADDER], values)),
            "classification": classification,
        }
    return {"per_window": per_window,
            "frozen_flag_second_branch": "ξ_spec > "
            f"{SPECTRAL_XI_OVER_L_MAX}·L ⇒ box-locked (never scaling)"}


# --- Axis A3 — geometric side, side-by-side --------------------------------

def axis_c_geometric(runs: dict, adim6: dict | None) -> dict:
    per_window: dict[str, dict] = {}
    continuity_max = 0.0
    continuity_rows: list[dict] = []
    for window in WINDOW_NAMES:
        ladder: list[float | None] = []
        for rung, _ in VOLUME_LADDER:
            values: list[float] = []
            complete = True
            for seed in SEEDS:
                record = runs.get(f"s{seed}_{rung}")
                value = (None if record is None
                         else window_series_mean(record, window,
                                                 "R_curv_over_mu"))
                if value is None:
                    complete = False
                    break
                values.append(value)
            ladder.append(float(np.mean(values)) if complete else None)
        endpoint = (relative_change(ladder[2], ladder[0])
                    if ladder[0] is not None and ladder[2] is not None
                    else None)
        volume_class = (
            "no_data" if window == "Late coarsening"
            else ("volume_converged" if endpoint is not None
                  and endpoint <= GEOM_CONVERGED_MAX_REL
                  else ("not_converged" if endpoint is not None
                        else "not_evaluable")))
        curv_fracs: dict[str, float | None] = {}
        below_fracs: dict[str, float | None] = {}
        for rung, _ in VOLUME_LADDER:
            curv_fracs[rung] = _seed_mean(
                runs, window, "box_locked_curvature_frac", rung)
            below_fracs[rung] = _seed_mean(
                runs, window, "curvature_below_resolution_frac", rung)
        curvature_unlocked = bool(
            all(f is not None and f < LOCK_FRAC_MIN
                for f in list(curv_fracs.values())
                + list(below_fracs.values())))
        # continuity vs Adım-6 V2 ladder (SHA-style, expect 0)
        if adim6 is not None:
            stored = adim6.get("V2_rcurv_xispec", {}).get(
                "ratio_ladders_volume", {}).get(window, {})
            for rung, _ in VOLUME_LADDER:
                s = stored.get(rung, {}).get("r_curv_seed_mean")
                m = dict(zip([r for r, _ in VOLUME_LADDER],
                             ladder)).get(rung)
                if s is None or m is None:
                    continue
                delta = abs(float(s) - float(m))
                continuity_max = max(continuity_max, delta)
                continuity_rows.append({"window": window, "rung": rung,
                                        "adim6": s, "adim8": m,
                                        "abs_delta": delta})
        per_window[window] = {
            "r_curv_ladder": dict(
                zip([r for r, _ in VOLUME_LADDER], ladder)),
            "volume_endpoint_rel_L12_L24": endpoint,
            "volume_class": volume_class,
            "box_locked_curvature_frac": curv_fracs,
            "curvature_below_resolution_frac": below_fracs,
            "curvature_unlocked": curvature_unlocked,
        }
    return {"per_window": per_window,
            "continuity_vs_adim6": {
                "max_abs_delta": continuity_max,
                "rows": continuity_rows,
                "available": adim6 is not None}}


# --- Axis A4 — verdict (the answer) ----------------------------------------

def axis_d_verdict(a1: dict, a2: dict, a3: dict) -> dict:
    spectral: dict[str, str] = {}
    for window in WINDOW_NAMES:
        c1 = a1["per_window"][window]["classification"]
        c2 = a2["per_window"][window]["classification"]
        if c1 == "no_data" or c2 == "no_data":
            spectral[window] = "no_data"
        else:
            spectral[window] = classify_spectral(c1, c2)

    final_geo = a3["per_window"]["Final"]
    geo_ok = (final_geo["volume_class"] == "volume_converged"
              and final_geo["curvature_unlocked"])
    final_spec = spectral["Final"]
    if geo_ok and final_spec == "finite_volume_limited":
        answer = (
            "geometric lengths: established at fixed physical scale "
            "(volume-converged, curvature not box-locked); spectral "
            "correlation length: NOT established — explicit "
            "finite-volume limitation (k_peak tracks k_min, ξ_spec/L "
            "flat across L=12→24).")
    elif geo_ok and final_spec == "physical_scale_established":
        answer = (
            "geometric lengths established; spectral scale separates "
            "from the fundamental mode and ξ_spec/L falls like 1/L — "
            "box-independent spectral scale evidenced (still no "
            "coefficient produced here).")
    else:
        answer = (
            f"geometric Final = {final_geo['volume_class']}/"
            f"curvature_unlocked={final_geo['curvature_unlocked']}; "
            f"spectral Final = {final_spec} — reported verbatim as "
            "evidenced (mixed outcomes included).")
    return {"spectral_by_window": spectral,
            "geometric_final": {
                "volume_class": final_geo["volume_class"],
                "curvature_unlocked": final_geo["curvature_unlocked"],
                "established": geo_ok},
            "research_question_answer": answer,
            "template": "A3 geometric verdict + A4 spectral verdict "
                        "(frozen design §2/A4)"}


# --- Orchestration ----------------------------------------------------------

def verify(records_path: Path, repo_root: Path) -> dict:
    payload = load_records(records_path)
    runs = payload["runs"]

    adim6_path = repo_root / "reports/kz_stage4/final_verify_evidence.json"
    adim6 = None
    if adim6_path.is_file():
        with open(adim6_path, encoding="utf-8") as handle:
            adim6 = json.load(handle)

    a1 = axis_a1_kpeak(runs)
    a2 = axis_a2_xi_over_l(runs)
    a3 = axis_c_geometric(runs, adim6)
    a4 = axis_d_verdict(a1, a2, a3)

    return {
        "protocol": {
            "step": "Adim-8 box-lock / finite-volume split",
            "date": "2026-12-21",
            "design": DESIGN_PATH,
            "input": (str(records_path.relative_to(repo_root))
                      if records_path.is_relative_to(repo_root)
                      else str(records_path)),
            "input_sha256": sha256_of(records_path),
            "new_simulations": False,
            "l8_excluded": True,
            "frozen_constants_quoted_from": "ptum_stage4_geometry.py",
            "seeds": list(SEEDS),
            "volume_ladder": [r for r, _ in VOLUME_LADDER],
        },
        "evidence_tiers": {
            "tier1_committed_integrity": _tier1_integrity(repo_root),
            "tier2_local_raw_npz": _tier2_npz(payload, repo_root),
            "tier3_ci": {
                "statement": "CI success = code/tests in an "
                             "archive-less checkout; run id recorded "
                             "in the CLASSES ledger after ship"},
        },
        "axis_A1_kpeak_vs_kmin": a1,
        "axis_A2_xi_over_L": a2,
        "axis_A3_geometric_side": a3,
        "axis_A4_verdict": a4,
        "non_claims": list(NON_CLAIMS),
        "gate5": "NOT_MET",
        "new_physical_coefficient_produced": False,
        "cwall_calibrated_for_cosmology": False,
    }


def sha256_of(path: Path) -> str:
    from ptum_stage4_stage1_feasibility import sha256_file
    return sha256_file(path)


# --- Report -----------------------------------------------------------------

def fmt(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "null"
    return f"{float(value):.{digits}g}"


def build_report(evidence: dict) -> str:
    lines: list[str] = []
    add = lines.append
    p = evidence["protocol"]
    add("# PTUM Stage-4 Adım-8 — Box-lock ve Sonlu Hacim Etkisinin "
        "Ayrıştırılması (2026-12-21)")
    add("")
    add(f"Input: `{p['input']}` (SHA-256 `{p['input_sha256'][:16]}…`), "
        "read-only; **yeni simülasyon matrisi YOK**; L=8 merdivenden "
        "tamamen çıkarıldı (asla ölçek kanıtı). Design frozen before "
        f"analysis: `{p['design']}`.")
    add("")
    add("##0. Research question (frozen)")
    add("")
    add("> Final penceresindeki geometrik kararlılık, spektral "
        "box-lock'tan bağımsız olarak gerçek bir fiziksel ağ ölçeğine "
        "karşılık geliyor mu?")
    add("")
    add("##0b. Binding rules (verbatim)")
    add("")
    for claim in evidence["non_claims"][:2]:
        add(f"- {claim}")
    add("")
    add("##1. Axis A1 — k_peak vs fundamental mode (L=12→16→24)")
    add("")
    add("| window | k_peak/k_min L12 | L16 | L24 | class | lock frac "
        "(L12/L16/L24) | branch | k_peak dx |")
    add("|---|---|---|---|---|---|---|---|")
    a1 = evidence["axis_A1_kpeak_vs_kmin"]
    for window in WINDOW_NAMES:
        row = a1["per_window"][window]
        ratios = row["k_peak_over_kmin_by_volume"]
        fracs = row["lock_frac_by_volume"]
        branches = row["branch_attribution"]
        dx = row["k_peak_dx_invariance"]
        add(f"| {window} | {fmt(ratios['vol_L12N24'])} "
            f"| {fmt(ratios['vol_L16N32'])} | {fmt(ratios['vol_L24N48'])} "
            f"| {row['classification']} | "
            + "/".join(fmt(fracs[r]) for r, _ in VOLUME_LADDER)
            + " | "
            + "/".join(branches[r] for r, _ in VOLUME_LADDER)
            + f" | {dx['classification']} |")
    add("")
    add("Reading: Early and Final coincide exactly (the spectral peak is "
        "stationary from early coarsening onward); Formation is "
        "texture-driven — non-monotone ladder → inconclusive, "
        "dx_sensitive peak (the known texture arm, reported, never "
        "promoted).")
    add("")
    add("`k_peak = k_min` (and on-fundamental) results are NEVER scaling "
        "evidence; non-separation = explicit finite-volume limitation, "
        "NOT a failure.")
    add("")
    add("##2. Axis A2 — ξ_spec/L ladder")
    add("")
    add("| window | ξ/L L12 | L16 | L24 | class |")
    add("|---|---|---|---|---|")
    a2 = evidence["axis_A2_xi_over_L"]
    for window in WINDOW_NAMES:
        row = a2["per_window"][window]
        vals = row["xi_over_L_by_volume"]
        add(f"| {window} | {fmt(vals['vol_L12N24'])} "
            f"| {fmt(vals['vol_L16N32'])} | {fmt(vals['vol_L24N48'])} "
            f"| {row['classification']} |")
    add("")
    add("##3. Axis A3 — Geometric side (side-by-side)")
    add("")
    add("| window | R_curv L12 | L16 | L24 | endpoint | volume class "
        "| curvature locked fracs | curvature_unlocked |")
    add("|---|---|---|---|---|---|---|---|")
    a3 = evidence["axis_A3_geometric_side"]
    for window in WINDOW_NAMES:
        row = a3["per_window"][window]
        ladder = row["r_curv_ladder"]
        fr = row["box_locked_curvature_frac"]
        add(f"| {window} | {fmt(ladder['vol_L12N24'])} "
            f"| {fmt(ladder['vol_L16N32'])} | {fmt(ladder['vol_L24N48'])} "
            f"| {fmt(row['volume_endpoint_rel_L12_L24'])} "
            f"| {row['volume_class']} | "
            + "/".join(fmt(fr[r]) for r, _ in VOLUME_LADDER)
            + f" | {row['curvature_unlocked']} |")
    add("")
    cont = a3["continuity_vs_adim6"]
    add(f"Continuity vs Adım-6 R_curv ladders: max|Δ| = "
        f"{fmt(cont['max_abs_delta'])} (available="
        f"{cont['available']}).")
    add("")
    add("##4. Axis A4 — Verdict (the answer)")
    add("")
    a4 = evidence["axis_A4_verdict"]
    add("| window | spectral verdict |")
    add("|---|---|")
    for window in WINDOW_NAMES:
        add(f"| {window} | {a4['spectral_by_window'][window]} |")
    add("")
    geo = a4["geometric_final"]
    add(f"Geometric Final: volume_class={geo['volume_class']}, "
        f"curvature_unlocked={geo['curvature_unlocked']} → established = "
        f"{geo['established']}.")
    add("")
    add("**Answer:** " + a4["research_question_answer"])
    add("")
    add("##5. Non-claims (verbatim)")
    add("")
    for claim in evidence["non_claims"]:
        add(f"- {claim}")
    add("")
    add("##6. Bottom line")
    add("")
    add("- " + a4["research_question_answer"])
    add("- No coefficient; C_wall stays uncalibrated for cosmological "
        "use until this gate closes; **Gate 5 = NOT MET**.")
    add("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Adım-8 box-lock / finite-volume split (read-only; "
                    "no new simulation matrix)")
    parser.add_argument("--records",
                        default="reports/kz_stage4/largevol_records.json",
                        help="Adım-5/6/7 records JSON (read-only input)")
    parser.add_argument("--out-dir", default="reports/kz_stage4",
                        help="output directory for evidence + report")
    args = parser.parse_args(argv)

    repo_root = Path.cwd()
    records_path = repo_root / args.records
    out_dir = repo_root / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    evidence = verify(records_path, repo_root)
    evidence_path = out_dir / "boxlock_evidence.json"
    with open(evidence_path, "w", encoding="utf-8") as handle:
        json.dump(evidence, handle, indent=1, sort_keys=True)
        handle.write("\n")

    report_path = out_dir / "BOXLOCK_SPLIT_2026-12-21.md"
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write(build_report(evidence))

    a1 = evidence["axis_A1_kpeak_vs_kmin"]["per_window"]["Final"]
    a2 = evidence["axis_A2_xi_over_L"]["per_window"]["Final"]
    a4 = evidence["axis_A4_verdict"]
    a3 = evidence["axis_A3_geometric_side"]
    print(f"[A1] Final k_peak class={a1['classification']} "
          f"ratios={ {k: round(v, 3) if v else v for k, v in a1['k_peak_over_kmin_by_volume'].items()} }")
    print(f"[A2] Final xi/L class={a2['classification']}")
    print(f"[A3] Final volume={a3['per_window']['Final']['volume_class']} "
          f"curv_unlocked={a3['per_window']['Final']['curvature_unlocked']} "
          f"continuity max|Δ|={a3['continuity_vs_adim6']['max_abs_delta']}")
    print(f"[A4] {a4['research_question_answer'][:120]}...")
    print(f"[wrote] {evidence_path}")
    print(f"[wrote] {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
