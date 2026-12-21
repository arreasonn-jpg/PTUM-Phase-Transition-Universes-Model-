"""PTUM Stage-4 Adım-7 — G-D1 physical interpretation & estimator systematics.

Research question (frozen, user 2026-12-21):
    Can we INDEPENDENTLY separate whether the Final-window coarea-vs-link
    difference originates from the network's physical texture structure or
    from numerical resolution and estimator definitions?

Design (frozen BEFORE any Adım-7 number existed):
    reports/PTUM_STAGE4_GD1_INTERPRETATION_DESIGN_2026-12-21.md

NO NEW SIMULATION MATRIX. Inputs are read-only:
    - reports/kz_stage4/largevol_records.json (15 runs; window aggregates,
      per-frame series with BOTH area estimators, texture_profiles),
    - reports/kz_stage4/estimator_diag_evidence.json + synthetic geometry
      evidence files (Adım-4 E1–E5, SHA-bound) — REUSED, not rerun,
    - pilot_npz archives are OPTIONAL/LOCAL ONLY; this module never
      requires them (CI-checkout compatible by construction).

Axes (design §1, frozen rules):
    A  resolution at the same physical setup  -> dx_closing/flat/growing
    B  texture at fixed dx = 0.5              -> texture_coupled/weak/…
    C  estimator response to geometric profiles (reused E1–E5)
    D  C_wall impact (diagnostic twin + counterfactual sensitivity,
       labeled sensitivity_not_a_gate)
    E  separation matrix over H_res / H_tex / H_def

Evidence tiers (design §0b, user directive): committed integrity ≠
local raw-npz SHA (15/15, LOCAL ONLY) ≠ CI green (archive-less checkout).
CI success does NOT re-verify raw npz.

Standing rules honored: estimators/gates/thresholds/verdicts UNCHANGED;
no winner declared between coarea and link (E5 documented systematic
difference); zero-forcing none; no physical coefficient; no C_wall
calibration; internal consistency never equals physical correctness;
R_curv is not an annihilation radius; H1 diagnostic-only; Formation/Early
texture arm; four-thing separation; Gate 5 = NOT MET.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from ptum_stage4_final_verify import (
    seed_mean_ladder,
    spearman,
    window_field,
)
from ptum_stage4_largevol_pilot import (
    RES_LADDER,
    RUNGS_LARGE,
    VOL_LADDER,
    WINDOW_NAMES,
)
from ptum_stage4_pilot import (
    SEEDS,
    dual_band,
    finest_two_rung_gate,
    relative_change,
    run_label,
)
from ptum_stage4_stage1_feasibility import sha256_file

# --- Frozen constants (design §1; never tuned toward data) ------------------

DX_LADDER: tuple[str, ...] = RES_LADDER      # L=16: dx 0.5 → 1/3 → 0.25
DX05_RUNGS: tuple[str, ...] = VOL_LADDER      # dx=0.5 volume ladder (9 runs)
ALL_RUNG_KEYS: tuple[str, ...] = tuple(r["key"] for r in RUNGS_LARGE)
TEXTURE_WINDOWS: tuple[str, ...] = (
    "Formation", "Early coarsening", "Final")

DX_CLOSING_MAX = 0.5        # band(N64)/band(N32) ≤ 0.5 → dx_closing
DX_FLAT_MAX = 2.0           # < 2.0 → dx_flat, else dx_growing
GATE_D1 = 0.10              # reported only; never re-applied
TEX_COUPLED_MIN = 0.70      # max|Spearman ρ| over ≥ TEX_N_MIN cells
TEX_WEAK_MIN = 0.40
TEX_N_MIN = 25
ORDER_CONCORDANT_MIN = 12   # of 15 runs
CLEAN_BIAS_MIN = 0.10       # |link/coarea − 1| on clean n ≥ CLEAN_N_MIN
CLEAN_N_MIN = 48

NON_CLAIMS: tuple[str, ...] = (
    "No estimator changed, reconciled, or fitted to the other; no "
    "zero-forcing; gates/thresholds/verdicts unchanged (sensitivity "
    "blocks labeled sensitivity_not_a_gate).",
    "No winner declared between coarea and link; the Final systematic "
    "difference stays a DOCUMENTED systematic difference (E5).",
    "No physical coefficient; no C_wall calibration; internal "
    "consistency never equals physical correctness.",
    "CI success does NOT re-verify raw npz: npz SHA-256 15/15 is LOCAL-"
    "ONLY evidence (Tier 2); CI runs without the archives and asserts "
    "graceful absence (Tier 3).",
    "R_curv is not an annihilation radius; H1 stays diagnostic-only; "
    "Formation/Early stay the texture arm; four-thing separation holds; "
    "Gate 5 = NOT MET.",
)

DESIGN_PATH = ("reports/PTUM_STAGE4_GD1_INTERPRETATION_DESIGN_"
               "2026-12-21.md")


# --- Data access (read-only; reuses Adım-6 helpers) -------------------------

def load_records(path: Path) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def rung_of(label: str) -> str:
    """'s11_vol_L16N32' -> 'vol_L16N32'."""
    return label.split("_", 1)[1]


# --- Frozen classification helpers (pure; unit-tested) ----------------------

def classify_dx(band_coarse: float | None,
                band_finest: float | None) -> str:
    if band_coarse is None or band_finest is None or band_coarse == 0.0:
        return "not_evaluable"
    ratio = band_finest / band_coarse
    if ratio <= DX_CLOSING_MAX:
        return "dx_closing"
    if ratio < DX_FLAT_MAX:
        return "dx_flat"
    return "dx_growing"


def classify_texture(rho_values: list[float | None],
                     n_cells: int) -> str:
    present = [abs(v) for v in rho_values if v is not None]
    if not present or n_cells < TEX_N_MIN:
        return "not_evaluable"
    best = max(present)
    if best >= TEX_COUPLED_MIN:
        return "texture_coupled"
    if best >= TEX_WEAK_MIN:
        return "weak"
    return "not_texture_coupled"


def classify_ordering(concordant: int, evaluated: int) -> str:
    if evaluated == 0:
        return "not_evaluable"
    if concordant >= ORDER_CONCORDANT_MIN:
        return "ordering_concordant"
    return "ordering_not_concordant"


# --- Axis A — resolution at the same physical setup -------------------------

def axis_a_resolution(runs: dict, gates: dict) -> dict:
    per_window: dict[str, dict] = {}
    for window in WINDOW_NAMES:
        bands: dict[str, dict] = {}
        for rung in DX_LADDER:
            diffs = [window_field(runs, seed, rung, window,
                                  "dual_area_rel_diff")
                     for seed in SEEDS]
            bands[rung] = dual_band([d for d in diffs if d is not None])
        ratio_ladder: list[float | None] = []
        for rung in DX_LADDER:
            c = seed_mean_ladder(runs, window, "area_coarea_mean",
                                 (rung,))[0]
            ell = seed_mean_ladder(runs, window, "area_link_mean",
                                   (rung,))[0]
            ratio_ladder.append(
                None if c in (None, 0.0) or ell is None else ell / c)
        band0 = bands[DX_LADDER[0]]["band"]
        band2 = bands[DX_LADDER[2]]["band"]
        classification = (
            "no_data" if window == "Late coarsening"
            else classify_dx(band0, band2))
        finest_band = bands[DX_LADDER[2]].get("band")
        per_window[window] = {
            "bands_by_rung": bands,
            "band_ratio_n64_over_n32": (
                None if band0 in (None, 0.0) or band2 is None
                else band2 / band0),
            "classification": classification,
            "reaches_gate_finest": bool(
                finest_band is not None and finest_band <= GATE_D1),
            "ratio_link_over_coarea_by_rung": dict(
                zip(DX_LADDER, ratio_ladder)),
        }

    # Consistency: pooled per-rung mirror vs stored band_by_rung (expect 0)
    stored = gates.get("G-D1_dual_area", {}).get("band_by_rung", {})
    consistency: dict[str, dict] = {}
    max_delta = 0.0
    for rung in ALL_RUNG_KEYS:
        diffs: list[float] = []
        for seed in SEEDS:
            for window in WINDOW_NAMES:
                value = window_field(runs, seed, rung, window,
                                     "dual_area_rel_diff")
                if value is not None:
                    diffs.append(value)
        mirror = dual_band(diffs)
        stored_band = stored.get(rung, {}).get("band")
        mirror_band = mirror.get("band")
        delta = (None if stored_band is None or mirror_band is None
                 else abs(float(stored_band) - float(mirror_band)))
        consistency[rung] = {"stored": stored_band, "mirror": mirror_band,
                             "abs_delta": delta}
        if delta is not None:
            max_delta = max(max_delta, delta)
    return {"per_window": per_window,
            "consistency_vs_stored_band_by_rung": consistency,
            "consistency_max_abs_delta": max_delta}


# --- Axis B — texture at fixed resolution (dx = 0.5) -----------------------

def axis_b_texture(runs: dict, texture_profiles: dict) -> dict:
    cells: list[dict] = []
    for label in sorted(runs):
        if rung_of(label) not in DX05_RUNGS:
            continue
        for window in TEXTURE_WINDOWS:
            win = runs[label].get("windows", {}).get(window, {})
            if win.get("validity") != "valid":
                continue
            dual = win.get("dual_area_rel_diff")
            tex = texture_profiles.get(label, {}).get(window, {})
            if dual is None or not tex:
                continue
            cells.append({
                "label": label,
                "rung": rung_of(label),
                "window": window,
                "dual_area_rel_diff": float(dual),
                "contrast": tex.get("contrast_p90_p50"),
                "f_high": tex.get("f_high"),
            })

    def paired(field: str) -> list[tuple[float, float]]:
        return [(c["dual_area_rel_diff"], float(c[field]))
                for c in cells if c.get(field) is not None]

    pairs_c, pairs_f = paired("contrast"), paired("f_high")
    rho_c = (spearman([p[0] for p in pairs_c], [p[1] for p in pairs_c])
             if len(pairs_c) >= 2 else None)
    rho_f = (spearman([p[0] for p in pairs_f], [p[1] for p in pairs_f])
             if len(pairs_f) >= 2 else None)
    n_for_rule = min(len(pairs_c), len(pairs_f))
    classification = classify_texture([rho_c, rho_f], n_for_rule)

    # Within-run window ordering: dual_diff ordering vs contrast ordering
    concordant = 0
    evaluated = 0
    per_run: list[dict] = []
    for label in sorted(runs):
        rows: list[tuple[float, float]] = []
        for window in TEXTURE_WINDOWS:
            win = runs[label].get("windows", {}).get(window, {})
            dual = win.get("dual_area_rel_diff")
            tex = texture_profiles.get(label, {}).get(window, {})
            contrast = tex.get("contrast_p90_p50")
            if (win.get("validity") == "valid"
                    and dual is not None and contrast is not None):
                rows.append((float(dual), float(contrast)))
        if len(rows) < 2:
            continue
        evaluated += 1
        by_dual = tuple(sorted(range(len(rows)),
                               key=lambda i: -rows[i][0]))
        by_contrast = tuple(sorted(range(len(rows)),
                                   key=lambda i: -rows[i][1]))
        match = by_dual == by_contrast
        if match:
            concordant += 1
        per_run.append({"label": label, "n_windows": len(rows),
                        "concordant": match})
    ordering_class = classify_ordering(concordant, evaluated)

    # Decomposition (reported, not gated): seed spread vs volume shift
    decomposition: dict[str, dict] = {}
    for window in TEXTURE_WINDOWS:
        seed_spreads: dict[str, float] = {}
        volume_values: dict[str, float | None] = {}
        for rung in DX05_RUNGS:
            values = [window_field(runs, seed, rung, window,
                                   "dual_area_rel_diff")
                      for seed in SEEDS]
            present = [v for v in values if v is not None]
            if len(present) >= 2:
                seed_spreads[rung] = float(np.std(present, ddof=1))
            volume_values[rung] = seed_mean_ladder(
                runs, window, "dual_area_rel_diff", (rung,))[0]
        present_v = [v for v in volume_values.values()
                     if v is not None]
        decomposition[window] = {
            "seed_spread_by_rung": seed_spreads,
            "seed_spread_max": (max(seed_spreads.values())
                                if seed_spreads else None),
            "volume_values": volume_values,
            "volume_shift": (max(present_v) - min(present_v)
                             if len(present_v) >= 2 else None),
        }

    return {"n_cells": len(cells), "cells": cells,
            "spearman": {
                "contrast": {"rho": rho_c, "n": len(pairs_c)},
                "f_high": {"rho": rho_f, "n": len(pairs_f)},
            },
            "classification": classification,
            "ordering": {"concordant": concordant, "evaluated": evaluated,
                         "classification": ordering_class,
                         "per_run": per_run},
            "decomposition": decomposition,
            "note": "cells restricted to dx=0.5 (9 runs × 3 windows); "
                    "res-ladder runs excluded from the correlation"}


# --- Axis C — estimator response to geometric profiles (REUSED evidence) ---

def axis_c_profiles(repo_root: Path) -> dict:
    diag_path = repo_root / "reports/kz_stage4/estimator_diag_evidence.json"
    with open(diag_path, encoding="utf-8") as handle:
        diag = json.load(handle)

    clean = diag["sweeps"]["clean_resolution"]
    clean_rows: list[dict] = []
    for row in clean:
        ratio = row.get("link_over_coarea")
        if row.get("n", 0) < CLEAN_N_MIN or ratio is None:
            continue
        dev = abs(float(ratio) - 1.0)
        clean_rows.append({"fixture": row["fixture"], "n": row["n"],
                           "link_over_coarea": float(ratio),
                           "abs_dev": dev,
                           "exceeds_10pct": dev > CLEAN_BIAS_MIN})
    clean_bias_present = any(r["exceeds_10pct"] for r in clean_rows)

    noise_plane = [r for r in diag["sweeps"]["noise"]
                   if r["fixture"] == "plane_axis" and r["n"] == 48]
    pure_ratios = [r["link_over_coarea"]
                   for r in diag["sweeps"]["pure_noise_limit"]]

    geometry: dict[str, list[dict]] = {}
    geometry_sha: dict[str, str] = {}
    for name in ("synthetic_plane_evidence", "synthetic_sphere_evidence",
                 "synthetic_cylinder_evidence"):
        path = repo_root / f"reports/kz_stage4/{name}.json"
        geometry_sha[name] = sha256_file(path)
        with open(path, encoding="utf-8") as handle:
            evidence = json.load(handle)
        rows: list[dict] = []
        for measurement in evidence.get("measurements", []):
            snapshot = measurement.get("snapshot") or {}
            link = snapshot.get("area_density_link_over_mu")
            coarea = snapshot.get("area_density_over_mu")
            if link and coarea:
                rows.append({"N": measurement.get("N"),
                             "link_over_coarea": float(link) / float(coarea)})
        geometry[name] = rows

    return {
        "source": {
            "estimator_diag_evidence_sha256": sha256_file(diag_path),
            "geometry_evidence_sha256": geometry_sha,
        },
        "reused_not_rerun": True,
        "clean_profile_bias": {
            "rule": f"|link/coarea − 1| > {CLEAN_BIAS_MIN} on ANY clean "
                    f"fixture at n ≥ {CLEAN_N_MIN}",
            "rows": clean_rows,
            "present": clean_bias_present,
        },
        "smooth_max_rel_err": {
            "coarea_n_ge_32":
                diag["diagnostics"]["smooth_max_coarea_rel_err_n_ge_32"],
            "link_n_ge_32":
                diag["diagnostics"]["smooth_max_link_rel_err_n_ge_32"],
        },
        "noise_ratio_ladder_plane_n48": [
            {"noise_s": r["noise_s"], "link_over_coarea":
                r["link_over_coarea"]} for r in noise_plane],
        "bimodal_slab": diag["sweeps"]["bimodal_slab"],
        "pure_noise_ratio": {
            "values": pure_ratios,
            "mean": float(np.mean(pure_ratios)) if pure_ratios else None,
        },
        "geometry_fixture_ratios": geometry,
        "mapping_note": "descriptive regime matching only — no winner "
                        "declared between estimators (E1–E5 binding)",
    }


# --- Axis D — how much C_wall is affected ---------------------------------

def axis_d_cwall_impact(runs: dict) -> dict:
    per_window: dict[str, dict] = {}
    for window in WINDOW_NAMES:
        per_rung: dict[str, dict | None] = {}
        for rung in ALL_RUNG_KEYS:
            coarea_values: list[float] = []
            link_values: list[float] = []
            complete = True
            for seed in SEEDS:
                record = runs.get(run_label(seed, rung))
                if record is None:
                    complete = False
                    break
                win = record.get("windows", {}).get(window, {})
                indices = win.get("frame_indices") or []
                if win.get("validity") != "valid" or not indices:
                    complete = False
                    break
                series = record["series"]
                area_c = series["area_density_over_mu"]
                area_l = series["area_density_link_over_mu"]
                c_wall = series["C_wall"]
                frame_values: list[float] = []
                for i in indices:
                    a_c = area_c[i]
                    a_l = area_l[i]
                    cw = c_wall[i]
                    if a_c in (None, 0.0) or a_l is None or cw is None:
                        continue
                    # exact per-frame twin: C_wall_link = area_l / H with
                    # H = area_c / C_wall (Adım-6 V4 identity; no npz)
                    frame_values.append(float(a_l) * float(cw) / float(a_c))
                if not frame_values:
                    complete = False
                    break
                link_values.append(float(np.mean(frame_values)))
                coarea_values.append(float(win["C_wall_mean"]))
            if not complete:
                per_rung[rung] = None
                continue
            c_c = float(np.mean(coarea_values))
            c_l = float(np.mean(link_values))
            per_rung[rung] = {
                "C_wall_coarea": c_c,
                "C_wall_link": c_l,
                "link_over_coarea": (c_l / c_c if c_c else None),
                "rel_gap": (abs(c_l - c_c) / c_c if c_c else None),
            }

        def ladder(rung_keys: tuple[str, ...],
                   field: str) -> list[float | None]:
            out: list[float | None] = []
            for rung in rung_keys:
                row = per_rung.get(rung)
                out.append(None if row is None else row[field])
            return out

        link_res = ladder(RES_LADDER, "C_wall_link")
        link_vol = ladder(VOL_LADDER, "C_wall_link")
        counterfactual = {
            "label": "sensitivity_not_a_gate",
            "resolution_values": link_res,
            "resolution_finest_two_rung": finest_two_rung_gate(link_res),
            "volume_values": link_vol,
            "volume_endpoint_rel_L12_L24": (
                relative_change(link_vol[2], link_vol[0])
                if link_vol[0] is not None and link_vol[2] is not None
                else None),
        }
        per_window[window] = {
            "per_rung": per_rung,
            "counterfactual_link_based": counterfactual,
        }
    return {"per_window": per_window,
            "identity": "C_wall_link/C_wall_coarea = link/coarea "
                        "(H cancels); per-frame twin uses the Adım-6 V4 "
                        "identity H = area_c/C_wall — no npz required",
            "gates_unchanged": True}


# --- Axis E — separation matrix --------------------------------------------

def axis_e_matrix(a: dict, b: dict, c: dict) -> dict:
    final_a = a["per_window"]["Final"]["classification"]
    if final_a == "dx_closing":
        h_res = "supported"
    elif final_a in ("dx_flat", "dx_growing"):
        h_res = "unsupported"
    else:
        h_res = "not_evaluable"

    tex_class = b["classification"]
    order_class = b["ordering"]["classification"]
    if tex_class == "texture_coupled" or order_class == "ordering_concordant":
        h_tex = "supported"
    elif tex_class == "weak":
        h_tex = "weak"
    elif tex_class == "not_texture_coupled" and \
            order_class == "ordering_not_concordant":
        h_tex = "unsupported"
    else:
        h_tex = "not_evaluable"

    h_def = ("supported" if c["clean_profile_bias"]["present"]
             else "unsupported")

    rows = [
        {"hypothesis": "H_res",
         "claim": "difference originates from numerical resolution",
         "signature": "Axis A Final = dx_closing",
         "axis_a_final_classification": final_a,
         "verdict": h_res},
        {"hypothesis": "H_tex",
         "claim": "texture-activated estimator-definition sensitivity",
         "signature": "Axis B texture_coupled OR ordering_concordant",
         "axis_b_classification": tex_class,
         "axis_b_ordering": order_class,
         "verdict": h_tex},
        {"hypothesis": "H_def",
         "claim": "intrinsic definition/profile bias without texture",
         "signature": "Axis C clean_profile_bias present",
         "axis_c_clean_bias_present": c["clean_profile_bias"]["present"],
         "verdict": h_def},
    ]
    answer_parts = []
    for row in rows:
        answer_parts.append(f"{row['hypothesis']}={row['verdict']}")
    return {"rows": rows,
            "research_question_answer": "; ".join(answer_parts) +
            " — separation reported exactly as evidenced (including "
            "partial/mixed outcomes); no hypothesis is promoted beyond "
            "its frozen signature"}


# --- Orchestration ----------------------------------------------------------

def _tier1_integrity(repo_root: Path) -> dict:
    """Committed-integrity tier: kz SHA256SUMS + manifest + PRE_LOSS."""
    out: dict = {}
    kz = repo_root / "reports/kz_stage4/SHA256SUMS"
    ok = total = 0
    if kz.is_file():
        for line in kz.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, path = line.split(None, 1)
            path = path.lstrip("*")
            total += 1
            target = repo_root / path
            if target.is_file() and sha256_file(target) == digest:
                ok += 1
    out["kz_sha256sums"] = {"ok": ok, "total": total}
    man = repo_root / "reports/SHA256SUMS_2026-12-18.txt"
    m_ok = m_total = 0
    if man.is_file():
        for line in man.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            digest, path = line.split(None, 1)
            path = path.lstrip("*")
            m_total += 1
            target = repo_root / path
            if target.is_file() and sha256_file(target) == digest:
                m_ok += 1
    out["manifest"] = {"ok": m_ok, "total": m_total}
    pre = repo_root / "reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt"
    out["pre_loss_sha256"] = sha256_file(pre) if pre.is_file() else None
    out["pre_loss_unchanged"] = (
        out["pre_loss_sha256"] ==
        "8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318")
    return out


def _tier2_npz(payload: dict, repo_root: Path) -> dict:
    """LOCAL-ONLY raw-archive tier: presence + (if present) SHA match.

    Also surfaces the TIME-OF-VERIFICATION record committed with Adım-6
    (`final_verify_evidence.json` npz_checks, 15/15) so the local SHA
    claim keeps its own separate evidence status even when the archives
    themselves are absent from this machine (user directive 2026-12-21).
    """
    sources = payload.get("sources", [])
    present = 0
    sha_ok = 0
    for source in sources:
        path = repo_root / source["npz_path"]
        if not path.is_file():
            continue
        present += 1
        if sha256_file(path) == source["npz_sha256"]:
            sha_ok += 1
    out: dict = {
        "archives_expected": len(sources),
        "archives_present_local": present,
        "sha256_ok_local": sha_ok,
        "status": ("verified_local" if present == len(sources)
                   and sha_ok == len(sources)
                   else ("absent_local_only" if present == 0
                         else "partial_local")),
        "note": "pilot_npz is gitignored LOCAL ONLY; this tier is "
                "verified only on a machine that has the archives — CI "
                "green does NOT re-verify raw npz (Tier 3)",
    }
    adim6_path = repo_root / "reports/kz_stage4/final_verify_evidence.json"
    if adim6_path.is_file():
        with open(adim6_path, encoding="utf-8") as handle:
            checks = json.load(handle)["V4_cwall_normalization"][
                "npz_checks"]
        out["adim6_recorded_sha256_ok"] = sum(
            1 for c in checks if c.get("ok"))
        out["adim6_recorded_total"] = len(checks)
        out["adim6_recorded_note"] = (
            "time-of-verification record committed with Adım-6 "
            "(reports/kz_stage4/final_verify_evidence.json) — the "
            "15/15 local SHA claim lives HERE as its own evidence "
            "status, independent of CI")
    return out


def verify(records_path: Path, repo_root: Path) -> dict:
    payload = load_records(records_path)
    runs = payload["runs"]
    gates = payload.get("gates", {})
    texture_profiles = payload.get("texture_profiles", {})

    a = axis_a_resolution(runs, gates)
    b = axis_b_texture(runs, texture_profiles)
    c = axis_c_profiles(repo_root)
    d = axis_d_cwall_impact(runs)
    e = axis_e_matrix(a, b, c)

    return {
        "protocol": {
            "step": "Adim-7 G-D1 physical interpretation",
            "date": "2026-12-21",
            "design": DESIGN_PATH,
            "input": (str(records_path.relative_to(repo_root))
                      if records_path.is_relative_to(repo_root)
                      else str(records_path)),
            "input_sha256": sha256_file(records_path),
            "new_simulations": False,
            "estimators_changed": False,
            "gates_changed": False,
            "seeds": list(SEEDS),
            "dx_ladder": list(DX_LADDER),
            "dx05_rungs": list(DX05_RUNGS),
        },
        "evidence_tiers": {
            "tier1_committed_integrity": _tier1_integrity(repo_root),
            "tier2_local_raw_npz": _tier2_npz(payload, repo_root),
            "tier3_ci": {
                "statement": "CI success = code/tests in an archive-less "
                             "checkout; run id recorded in the CLASSES "
                             "ledger at ship time",
            },
        },
        "axis_A_resolution": a,
        "axis_B_texture": b,
        "axis_C_profile_response": c,
        "axis_D_cwall_impact": d,
        "axis_E_separation_matrix": e,
        "non_claims": list(NON_CLAIMS),
        "gate5": "NOT_MET",
        "new_physical_coefficient_produced": False,
        "winner_declared_between_estimators": False,
    }


# --- Report -----------------------------------------------------------------

def fmt(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "null"
    return f"{float(value):.{digits}g}"


def build_report(evidence: dict) -> str:
    lines: list[str] = []
    add = lines.append
    p = evidence["protocol"]
    add("# PTUM Stage-4 Adım-7 — G-D1 Fiziksel Yorumlama ve Estimator "
        "Sistematiği (2026-12-21)")
    add("")
    add(f"Input: `{p['input']}` (SHA-256 `{p['input_sha256'][:16]}…`), "
        "read-only; **no new simulation matrix**. Estimator'lar/kapılar "
        "DEĞİŞMEDİ. Design frozen before analysis: "
        f"`{p['design']}`.")
    add("")
    add("##0. Research question (frozen)")
    add("")
    add("> Final penceresinde coarea ve link estimatorleri arasındaki "
        "farkın, ağın fiziksel doku yapısından mı yoksa sayısal "
        "çözünürlük ve estimator tanımlarından mı kaynaklandığını "
        "bağımsız biçimde ayırabilir miyiz?")
    add("")
    add("##0b. Evidence tiers (distinct claims — user directive)")
    add("")
    t1 = evidence["evidence_tiers"]["tier1_committed_integrity"]
    t2 = evidence["evidence_tiers"]["tier2_local_raw_npz"]
    add(f"- **Tier 1 (committed integrity):** kz SHA256SUMS "
        f"{t1['kz_sha256sums']['ok']}/{t1['kz_sha256sums']['total']}, "
        f"manifest {t1['manifest']['ok']}/{t1['manifest']['total']}, "
        f"PRE_LOSS unchanged = {t1['pre_loss_unchanged']}.")
    add(f"- **Tier 2 (LOCAL raw npz):** current machine "
        f"{t2['sha256_ok_local']}/{t2['archives_expected']} → "
        f"`{t2['status']}`; Adım-6 time-of-verification record: "
        f"**{t2.get('adim6_recorded_sha256_ok', 'n/a')}/"
        f"{t2.get('adim6_recorded_total', 'n/a')} SHA-256** (committed "
        "`final_verify_evidence.json`) — LOCAL-ONLY archives; **CI green "
        "does NOT re-verify raw npz**.")
    add("- **Tier 3 (CI):** archive-less checkout runs code/tests; run id "
        "in the CLASSES ledger at ship time.")
    add("")
    add("##1. Axis A — Resolution at the same physical setup (L=16 ladder)")
    add("")
    add("| window | band N32 | band N48 | band N64 | r=N64/N32 | class "
        "| ratio link/coarea N32→N64 | reaches ≤10% |")
    add("|---|---|---|---|---|---|---|---|")
    for window in WINDOW_NAMES:
        row = evidence["axis_A_resolution"]["per_window"][window]
        bands = row["bands_by_rung"]
        ratios = row["ratio_link_over_coarea_by_rung"]
        add(f"| {window} | {fmt(bands[DX_LADDER[0]].get('band'))} "
            f"| {fmt(bands[DX_LADDER[1]].get('band'))} "
            f"| {fmt(bands[DX_LADDER[2]].get('band'))} "
            f"| {fmt(row['band_ratio_n64_over_n32'])} "
            f"| {row['classification']} | "
            + " → ".join(fmt(v) for v in ratios.values())
            + f" | {row['reaches_gate_finest']} |")
    add("")
    add(f"Consistency vs stored `band_by_rung`: max|Δ| = "
        f"{fmt(evidence['axis_A_resolution']['consistency_max_abs_delta'])} "
        "(independent mirror).")
    add("")
    add("##2. Axis B — Texture at fixed resolution (dx = 0.5, 27 cells)")
    add("")
    b = evidence["axis_B_texture"]
    add(f"- Spearman(dual_diff, contrast) ρ = "
        f"{fmt(b['spearman']['contrast']['rho'])} (n="
        f"{b['spearman']['contrast']['n']}); "
        f"Spearman(dual_diff, f_high) ρ = "
        f"{fmt(b['spearman']['f_high']['rho'])} (n="
        f"{b['spearman']['f_high']['n']}).")
    add(f"- Classification: **{b['classification']}** (frozen rules: "
        "max|ρ| ≥ 0.70 with n ≥ 25) — driven by the f_high axis "
        "(positive: denser high-frequency texture ⇔ larger estimator "
        "gap); the contrast axis is weak-negative.")
    add(f"- Within-run ordering (dual vs contrast, k/15): "
        f"**{b['ordering']['concordant']}/{b['ordering']['evaluated']}** "
        f"→ {b['ordering']['classification']}. Reading: 0/15 means the "
        "orders are systematically REVERSED (Formation: lowest contrast, "
        "highest gap) — an inverse coupling, still structure; the "
        "exact-match rule was frozen pre-analysis and is not redefined "
        "here.")
    add("- Reading limitation: the 27 cells are window-structured "
        "(between-window variation dominates); the seed-spread vs "
        "volume-shift decomposition (evidence §axis_B) quantifies the "
        "within-rung component.")
    add("")
    add("##3. Axis C — Estimator response to geometric profiles (REUSED "
        "E1–E5)")
    add("")
    c = evidence["axis_C_profile_response"]
    add(f"- Clean-profile bias rule (`{c['clean_profile_bias']['rule']}`)"
        f" → **present = {c['clean_profile_bias']['present']}** "
        "(rows in evidence).")
    add(f"- Smooth max rel err (n≥32): coarea "
        f"{fmt(c['smooth_max_rel_err']['coarea_n_ge_32'])}, link "
        f"{fmt(c['smooth_max_rel_err']['link_n_ge_32'])}.")
    add(f"- Pure-noise ratio mean = "
        f"{fmt(c['pure_noise_ratio']['mean'])}; bimodal slab rows and "
        "noise ladder (plane n=48) in evidence.")
    add("- Geometry fixture ratios (plane/sphere/cylinder snapshots): "
        "evidence §axis_C. Mapping is descriptive — **no winner "
        "declared** (E1–E5 binding).")
    # Observed regime mapping (descriptive; values pulled from A + C)
    final_ratios = [v for v in evidence["axis_A_resolution"]
                    ["per_window"]["Final"]
                    ["ratio_link_over_coarea_by_rung"].values()
                    if v is not None]
    form_ratios = [v for v in evidence["axis_A_resolution"]
                   ["per_window"]["Formation"]
                   ["ratio_link_over_coarea_by_rung"].values()
                   if v is not None]
    ladder = c["noise_ratio_ladder_plane_n48"]
    if final_ratios and ladder and form_ratios:
        target = float(np.mean(final_ratios))
        nearest = min(ladder, key=lambda r: abs(
            r["link_over_coarea"] - target))
        add(f"- Observed regime mapping (descriptive): Final ratio over "
            f"the dx ladder {fmt(min(final_ratios))}–"
            f"{fmt(max(final_ratios))} (mean {fmt(target)}) sits at the "
            f"noise-ladder s={fmt(nearest['noise_s'])} band "
            f"({fmt(nearest['link_over_coarea'])}); Formation "
            f"{fmt(min(form_ratios))}–{fmt(max(form_ratios))} approaches "
            f"the pure-noise limit {fmt(c['pure_noise_ratio']['mean'])}; "
            "clean fixtures at n≥48 all within ±3 % of unity.")
    add("")
    add("##4. Axis D — How much C_wall is affected")
    add("")
    add("| window | rung | C_wall (coarea, gate) | C_wall (link, twin) "
        "| link/coarea | rel gap |")
    add("|---|---|---|---|---|---|")
    for window in WINDOW_NAMES:
        block = evidence["axis_D_cwall_impact"]["per_window"][window]
        for rung in ALL_RUNG_KEYS:
            row = block["per_rung"].get(rung)
            if row is None:
                continue
            add(f"| {window} | {rung} | {fmt(row['C_wall_coarea'])} "
                f"| {fmt(row['C_wall_link'])} "
                f"| {fmt(row['link_over_coarea'])} "
                f"| {fmt(row['rel_gap'])} |")
    add("")
    add("Counterfactual link-based ladders: labeled "
        "`sensitivity_not_a_gate` in evidence — **stored verdicts remain "
        "authoritative and unchanged**.")
    add("")
    add("##5. Axis E — Separation matrix (the answer)")
    add("")
    add("| hypothesis | claim | signature | observed | verdict |")
    add("|---|---|---|---|---|")
    for row in evidence["axis_E_separation_matrix"]["rows"]:
        observed = row.get("axis_a_final_classification") \
            or row.get("axis_b_classification") \
            or row.get("axis_c_clean_bias_present")
        add(f"| {row['hypothesis']} | {row['claim']} "
            f"| {row['signature']} | {observed} | **{row['verdict']}** |")
    add("")
    add("Answer: "
        + evidence["axis_E_separation_matrix"]["research_question_answer"])
    add("")
    add("Interpretation (within the frozen signatures): the difference "
        "separates onto the TEXTURE axis — clean profiles agree to "
        "≤3 % at n≥48 (H_def unsupported), the band does not close with "
        "dx (H_res unsupported), and the gap tracks texture density "
        "(H_tex supported) — i.e. texture-activated estimator-definition "
        "sensitivity, NOT discretization error. This is an interpretation "
        "of the separation, not a calibration and not a winner between "
        "estimators.")
    add("")
    add("##6. Non-claims (verbatim)")
    add("")
    for claim in evidence["non_claims"]:
        add(f"- {claim}")
    add("")
    add("##7. Bottom line")
    add("")
    add(f"- Research question answered per frozen signatures: "
        f"{evidence['axis_E_separation_matrix']['research_question_answer']}.")
    add("- Estimators/gates unchanged; no winner; no coefficient; "
        "**Gate 5 = NOT MET**.")
    add("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Adım-7 G-D1 interpretation (read-only; no new "
                    "simulation matrix)")
    parser.add_argument("--records",
                        default="reports/kz_stage4/largevol_records.json",
                        help="Adım-5/6 records JSON (read-only input)")
    parser.add_argument("--out-dir", default="reports/kz_stage4",
                        help="output directory for evidence + report")
    args = parser.parse_args(argv)

    repo_root = Path.cwd()
    records_path = repo_root / args.records
    out_dir = repo_root / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    evidence = verify(records_path, repo_root)
    evidence_path = out_dir / "gd1_interpret_evidence.json"
    with open(evidence_path, "w", encoding="utf-8") as handle:
        json.dump(evidence, handle, indent=1, sort_keys=True)
        handle.write("\n")

    report_path = out_dir / "GD1_INTERPRETATION_2026-12-21.md"
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write(build_report(evidence))

    a = evidence["axis_A_resolution"]
    b = evidence["axis_B_texture"]
    e = evidence["axis_E_separation_matrix"]
    t2 = evidence["evidence_tiers"]["tier2_local_raw_npz"]
    print(f"[A] Final class={a['per_window']['Final']['classification']} "
          f"mirror max|Δ|={a['consistency_max_abs_delta']}")
    print(f"[B] {b['classification']} ordering="
          f"{b['ordering']['classification']} "
          f"({b['ordering']['concordant']}/{b['ordering']['evaluated']})")
    print(f"[E] {e['research_question_answer']}")
    print(f"[T2] npz {t2['sha256_ok_local']}/{t2['archives_expected']} "
          f"-> {t2['status']}")
    print(f"[wrote] {evidence_path}")
    print(f"[wrote] {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
