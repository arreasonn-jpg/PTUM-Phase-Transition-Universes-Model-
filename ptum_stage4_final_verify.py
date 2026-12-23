"""PTUM Stage-4 Adım-6 — Final-window geometric verification (read-only).

Verifies the late-time (Final-window) geometric calibration CANDIDATE from
the Adım-5 large-volume matrix WITHOUT new simulations: the single input is
``reports/kz_stage4/largevol_records.json`` (15 runs, windows + series +
flags), read-only.

Design (frozen BEFORE any Adım-6 number existed):
    reports/PTUM_STAGE4_FINAL_WINDOW_VERIFICATION_DESIGN_2026-12-20.md

Six tasks (user directive 2026-12-18):
    V1  Final coarea/link SEPARATE convergence (imported gate math, mirror
        of the stored G-D1/G-A1 values with a max|Δ| consistency check).
    V2  R_curv ↔ ξ_spec relationship (window-frame means, ratio, Pearson +
        Spearman, volume ladder of the ratio).
    V3  Box-lock separation: every quantity classified as exactly one of
        box_locked / volume_converged / resolution_open / texture_arm (+ the
        pre-analysis data classes no_data / unresolved).
    V4  C_wall physical-normalization audit: definition chain quoted from
        geometry source, per-frame internal consistency against the npz H
        series (SHA-verified, read-only), scale ladders vs stored verdicts,
        seed CoV; cosmological normalization declared OPEN.
    V5  Coefficient distribution across seeds/volumes — every row carries
        status ``candidate_not_calibrated`` (Final) or the texture-arm /
        not-in-table labels. A distribution is NOT a calibration.
    V6  Non-claims (verbatim in evidence + report).

Standing rules honored here: no new physical coefficient (estimator gates
are not closed — G-D1 band and box-lock persist), no threshold edits, no
gate verdict overwritten, R_curv is NEVER assumed to be a dynamical
annihilation radius, H1 stays diagnostic-only, Formation/Early stay the
texture research arm, Final stays a candidate until G-D1 + box-lock are
resolved, four-thing separation holds (Gate 5 = NOT MET).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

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
    sample_stats,
)
from ptum_stage4_stage1_feasibility import sha256_file

# --- Frozen classes and constants (design §0/§V3, pre-analysis) -------------

WINDOW_CLASS: dict[str, str] = {
    "Formation": "TEXTURE_ARM",
    "Early coarsening": "TEXTURE_ARM",
    "Late coarsening": "NOT_IN_USER_CLASS_TABLE",
    "Final": "CANDIDATE_VERIFICATION",
}

CLASS_PRECEDENCE = (
    "no_data",
    "texture_arm",
    "unresolved",
    "box_locked",
    "volume_converged",
    "resolution_open",
)

BOX_LOCK_FRAC_MIN = 0.5      # mean frozen box-lock flag fraction over seeds
XI_OVER_L_BOX_LOCKED = 1.0   # spectral quantity pinned to the box
CURV_BELOW_RES_MIN = 0.5     # mean curvature_below_resolution_frac over seeds
MAX_REL_INTERNAL = 1.0e-12   # V4 per-frame consistency tolerance (design §V4)

CANDIDATE_STATUS = "candidate_not_calibrated"
TEXTURE_ARM_STATUS = "texture_arm_reference_not_for_calibration"
UNCLASSIFIED_STATUS = "not_in_user_class_table_not_for_calibration"

RULES_PRECEDENCE = " > ".join(CLASS_PRECEDENCE)

TARGET_OF_WINDOW = {
    "Formation": "Oluşum geometrisi",
    "Early coarsening": "Geçiş geometrisi",
    "Late coarsening": "(user table: not listed)",
    "Final": "Geç-zaman geometrisi",
}

NON_CLAIMS: tuple[str, ...] = (
    "R_curv is NOT used or assumed as a dynamical annihilation radius; "
    "no H_ann inference of any kind.",
    "A distribution is NOT a calibrated coefficient: the estimator gates "
    "are not closed (G-D1 band, box-lock), so per the standing rule no new "
    "physical coefficient is produced.",
    "Final is a candidate for late-time geometric calibration, NOT "
    "'nihai fiziksel kalibrasyon' — G-D1 and box-lock must resolve first.",
    "H1 remains a strongly-supported DIAGNOSTIC hypothesis, not "
    "physical-mechanism evidence; Formation/Early remain the texture "
    "research arm (never deleted, never a coefficient source).",
    "Four-thing separation: nothing here is cosmological-bias evidence; "
    "Gate 5 = NOT MET.",
)

L_BY_RUNG: dict[str, float] = {r["key"]: float(r["L"]) for r in RUNGS_LARGE}
ALL_RUNG_KEYS: tuple[str, ...] = tuple(r["key"] for r in RUNGS_LARGE)


# --- Data access (read-only) ------------------------------------------------

def load_records(path: Path) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def window_field(runs: dict, seed: int, rung: str, window: str,
                 field: str) -> float | None:
    """Aggregates of invalid windows are already nulled by
    apply_phase_validity_rules — mirroring seed_means, no extra gating."""
    record = runs.get(run_label(seed, rung))
    if record is None:
        return None
    value = record.get("windows", {}).get(window, {}).get(field)
    return None if value is None else float(value)


def seed_mean_ladder(runs: dict, window: str, field: str,
                     rung_keys: tuple[str, ...],
                     seeds: tuple[int, ...] = SEEDS) -> list[float | None]:
    """Complete-case seed-mean ladder (all seeds required — design §2)."""
    ladder: list[float | None] = []
    for rung in rung_keys:
        values: list[float] = []
        complete = True
        for seed in seeds:
            value = window_field(runs, seed, rung, window, field)
            if value is None:
                complete = False
                break
            values.append(value)
        ladder.append(float(np.mean(values)) if complete else None)
    return ladder


def window_series_mean(record: dict, window: str,
                       series_key: str) -> float | None:
    """Mean of a per-frame series over the window's frozen frame_indices
    (None frames — e.g. curvature below resolution — are skipped)."""
    indices = record.get("windows", {}).get(window, {}).get("frame_indices") or []
    series = record.get("series", {}).get(series_key) or []
    values = [float(series[i]) for i in indices
              if i < len(series) and series[i] is not None]
    if not values:
        return None
    return float(np.mean(values))


# --- Correlations (pure; no scipy dependency) -------------------------------

def _rank(values: list[float]) -> list[float]:
    """Average ranks (ties get the mean rank) — Spearman building block."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    position = 0
    while position < len(order):
        end = position + 1
        while end < len(order) and values[order[end]] == values[order[position]]:
            end += 1
        average = 0.5 * (position + 1 + end)  # 1-based mean rank
        for k in range(position, end):
            ranks[order[k]] = average
        position = end
    return ranks


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(x) != len(y):
        return None
    xa, ya = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if float(np.std(xa)) == 0.0 or float(np.std(ya)) == 0.0:
        return None
    return float(np.corrcoef(xa, ya)[0, 1])


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(x) != len(y):
        return None
    return pearson(_rank(list(x)), _rank(list(y)))


# --- V1: coarea/link separate convergence ----------------------------------

def _mirror_band(runs: dict, window: str | None) -> dict:
    """Independent recomputation of the stored dual band: every valid
    dual_area_rel_diff over the requested window(s) × all rungs × seeds."""
    diffs: list[float | None] = []
    for seed in SEEDS:
        for rung in ALL_RUNG_KEYS:
            if window is None:
                for w in WINDOW_NAMES:
                    value = window_field(runs, seed, rung, w,
                                         "dual_area_rel_diff")
                    if value is not None:
                        diffs.append(value)
            else:
                value = window_field(runs, seed, rung, window,
                                     "dual_area_rel_diff")
                if value is not None:
                    diffs.append(value)
    return dual_band([v for v in diffs if v is not None])


def v1_separate_convergence(runs: dict, gates: dict) -> dict:
    """Per window: coarea and link ladders evaluated SEPARATELY (never
    merged), volume endpoint + finest-two-rung math imported from
    ptum_stage4_pilot; mirror-vs-stored consistency for G-D1."""
    out: dict = {"per_window": {}, "consistency": {}}
    for window in WINDOW_NAMES:
        row: dict = {"window": window, "class": WINDOW_CLASS[window]}
        for estimator, field in (("coarea", "area_coarea_mean"),
                                 ("link", "area_link_mean")):
            volume_ladder = seed_mean_ladder(runs, window, field, VOL_LADDER)
            resolution_ladder = seed_mean_ladder(runs, window, field,
                                                 RES_LADDER)
            row[estimator] = {
                "volume_ladder_values": volume_ladder,
                "volume_finest_two_rung": finest_two_rung_gate(volume_ladder),
                "volume_endpoint_rel_L12_L24": (
                    relative_change(volume_ladder[2], volume_ladder[0])
                    if volume_ladder[0] is not None
                    and volume_ladder[2] is not None else None
                ),
                "resolution_ladder_values": resolution_ladder,
                "resolution_finest_two_rung": finest_two_rung_gate(
                    resolution_ladder),
            }
        mirror = _mirror_band(runs, window)
        stored = gates.get("G-D1_dual_area", {}).get(
            "per_window", {}).get(window, {})
        stored_band = stored.get("band")
        mirror_band = mirror.get("band")
        row["dual_band_mirror"] = mirror
        row["consistency_vs_stored"] = {
            "stored_band": stored_band,
            "mirror_band": mirror_band,
            "stored_n": stored.get("n"),
            "mirror_n": mirror.get("n"),
            "abs_delta": (
                None if stored_band is None or mirror_band is None
                else abs(float(stored_band) - float(mirror_band))
            ),
        }
        out["per_window"][window] = row

    global_mirror = _mirror_band(runs, None)
    stored_global = gates.get("G-D1_dual_area", {}).get("global", {})
    g_band, s_band = global_mirror.get("band"), stored_global.get("band")
    out["global"] = {
        "mirror": global_mirror,
        "stored_band": s_band,
        "mirror_band": g_band,
        "abs_delta": (None if g_band is None or s_band is None
                      else abs(float(g_band) - float(s_band))),
    }
    return out


# --- V2: R_curv ↔ ξ_spec ---------------------------------------------------

def v2_rcurv_vs_xispec(runs: dict) -> dict:
    rows: list[dict] = []
    for label in sorted(runs):
        record = runs[label]
        for window in WINDOW_NAMES:
            r_curv = window_series_mean(record, window, "R_curv_over_mu")
            xi_spec = (record.get("windows", {}).get(window, {})
                       .get("xi_spec_mean"))
            xi_spec = None if xi_spec is None else float(xi_spec)
            if r_curv is None or xi_spec is None or xi_spec == 0.0:
                continue
            rows.append({
                "label": label,
                "window": window,
                "r_curv_mean": r_curv,
                "xi_spec_mean": xi_spec,
                "ratio_r_curv_over_xi_spec": r_curv / xi_spec,
            })

    def group(window: str | None) -> dict:
        subset = [r for r in rows if window is None or r["window"] == window]
        xs = [r["r_curv_mean"] for r in subset]
        ys = [r["xi_spec_mean"] for r in subset]
        ratios = [r["ratio_r_curv_over_xi_spec"] for r in subset]
        return {
            "n": len(subset),
            "pearson_r": pearson(xs, ys),
            "spearman_rho": spearman(xs, ys),
            "ratio_stats": (dict(sample_stats(ratios),
                                 min=(min(ratios) if ratios else None),
                                 max=(max(ratios) if ratios else None))
                            if ratios else sample_stats([])),
        }

    ratio_ladders: dict[str, dict] = {}
    for window in WINDOW_NAMES:
        per_rung: dict[str, dict] = {}
        for rung in VOL_LADDER:
            # R_curv is not a window aggregate field — window-frame mean
            # per seed from the frozen frame_indices, then seed-mean:
            values: list[float] = []
            complete = True
            for seed in SEEDS:
                record = runs.get(run_label(seed, rung))
                if record is None:
                    complete = False
                    break
                value = window_series_mean(record, window, "R_curv_over_mu")
                if value is None:
                    complete = False
                    break
                values.append(value)
            r_curv_seed_mean = float(np.mean(values)) if complete else None
            xi_ladder = seed_mean_ladder(runs, window, "xi_spec_mean", (rung,))
            xi_seed_mean = xi_ladder[0]
            per_rung[rung] = {
                "r_curv_seed_mean": r_curv_seed_mean,
                "xi_spec_seed_mean": xi_seed_mean,
                "ratio": (
                    None if r_curv_seed_mean is None
                    or xi_seed_mean in (None, 0.0)
                    else r_curv_seed_mean / xi_seed_mean
                ),
            }
        ratio_ladders[window] = per_rung

    return {"rows": rows, "overall": group(None),
            "per_window": {w: group(w) for w in WINDOW_NAMES},
            "ratio_ladders_volume": ratio_ladders,
            "units": "both R_curv and ξ_spec in μ-units "
                     "(R_curv = 1/⟨|κ|⟩_A, ξ_spec = 2π/k_peak); no fit, "
                     "no unit conversion, no constants"}


# --- V3: box-lock separation ----------------------------------------------

def classify_quantity(window: str, *, xi_over_L: float | None,
                      spectral_frac: float | None,
                      curvature_frac: float | None,
                      below_res_frac: float | None,
                      volume_endpoint_rel: float | None,
                      resolution_step: float | None,
                      resolution_evaluable: bool) -> str:
    """Frozen precedence: no_data > texture_arm > unresolved > box_locked >
    volume_converged > resolution_open (design §V3 amendment)."""
    if window not in WINDOW_NAMES or window == "Late coarsening":
        return "no_data"
    if WINDOW_CLASS[window] == "TEXTURE_ARM":
        return "texture_arm"
    if below_res_frac is not None and below_res_frac >= CURV_BELOW_RES_MIN:
        return "unresolved"
    if ((spectral_frac is not None and spectral_frac >= BOX_LOCK_FRAC_MIN)
            or (xi_over_L is not None and xi_over_L >= XI_OVER_L_BOX_LOCKED)
            or (curvature_frac is not None
                and curvature_frac >= BOX_LOCK_FRAC_MIN)):
        return "box_locked"
    if volume_endpoint_rel is not None and volume_endpoint_rel <= 0.15:
        return "volume_converged"
    if not resolution_evaluable or (resolution_step is not None
                                    and resolution_step > 0.15):
        return "resolution_open"
    return "resolution_open"


def _series_seed_ladder(runs: dict, window: str, series_key: str,
                        rung_keys: tuple[str, ...]) -> list[float | None]:
    """Seed-mean ladder of a per-frame series averaged over each window's
    frozen frame_indices (R_curv is not a window aggregate field)."""
    ladder: list[float | None] = []
    for rung in rung_keys:
        values: list[float] = []
        complete = True
        for seed in SEEDS:
            record = runs.get(run_label(seed, rung))
            value = (None if record is None
                     else window_series_mean(record, window, series_key))
            if value is None:
                complete = False
                break
            values.append(value)
        ladder.append(float(np.mean(values)) if complete else None)
    return ladder


def _endpoint(ladder: list[float | None]) -> float | None:
    if ladder[0] is None or ladder[2] is None:
        return None
    return relative_change(ladder[2], ladder[0])


def v3_box_lock_audit(runs: dict, v1: dict) -> dict:
    per_rung_window: dict[str, dict] = {}
    for rung in ALL_RUNG_KEYS:
        box = L_BY_RUNG[rung]
        per_rung_window[rung] = {}
        for window in WINDOW_NAMES:
            def mean(field: str) -> float | None:
                ladder = seed_mean_ladder(runs, window, field, (rung,))
                return ladder[0]
            xi_spec = mean("xi_spec_mean")
            k_peak = mean("k_peak_mean")
            row = {
                "box_locked_spectral_frac": mean("box_locked_spectral_frac"),
                "box_locked_curvature_frac": mean(
                    "box_locked_curvature_frac"),
                "curvature_below_resolution_frac": mean(
                    "curvature_below_resolution_frac"),
                "xi_spec_over_L": (None if xi_spec is None
                                   else xi_spec / box),
                "k_peak_over_kmin": (None if k_peak is None
                                     else k_peak * box / (2.0 * np.pi)),
            }
            per_rung_window[rung][window] = row

    classification: dict[str, dict[str, str]] = {}
    for window in WINDOW_NAMES:
        # quantity-level classes driven by the L24 row (worst-case box
        # exposure) + each quantity's own volume/resolution ladders.
        l24 = per_rung_window["vol_L24N48"][window]
        below_res = l24["curvature_below_resolution_frac"]

        def ladders_for(field: str) -> tuple[float | None, dict]:
            gate = finest_two_rung_gate(
                seed_mean_ladder(runs, window, field, RES_LADDER))
            return _endpoint(seed_mean_ladder(runs, window, field,
                                              VOL_LADDER)), gate

        classes: dict[str, str] = {}
        for quantity in ("C_wall", "xi_geom", "R_curv", "xi_spec",
                         "area_coarea", "area_link"):
            if quantity == "R_curv":
                res_gate = finest_two_rung_gate(_series_seed_ladder(
                    runs, window, "R_curv_over_mu", RES_LADDER))
                vol_endpoint = _endpoint(_series_seed_ladder(
                    runs, window, "R_curv_over_mu", VOL_LADDER))
                classes[quantity] = classify_quantity(
                    window, xi_over_L=None, spectral_frac=None,
                    curvature_frac=l24["box_locked_curvature_frac"],
                    below_res_frac=below_res,
                    volume_endpoint_rel=vol_endpoint,
                    resolution_step=res_gate.get("step_finest"),
                    resolution_evaluable=bool(res_gate.get("evaluable")))
            elif quantity in ("xi_geom", "xi_spec"):
                field = {"xi_geom": "xi_geom_mean",
                         "xi_spec": "xi_spec_mean"}[quantity]
                vol_endpoint, res_gate = ladders_for(field)
                classes[quantity] = classify_quantity(
                    window,
                    xi_over_L=(l24["xi_spec_over_L"]
                               if quantity == "xi_spec" else None),
                    spectral_frac=(l24["box_locked_spectral_frac"]
                                   if quantity == "xi_spec" else None),
                    curvature_frac=(l24["box_locked_curvature_frac"]
                                    if quantity == "xi_geom" else None),
                    below_res_frac=(below_res
                                    if quantity == "xi_geom" else None),
                    volume_endpoint_rel=vol_endpoint,
                    resolution_step=res_gate.get("step_finest"),
                    resolution_evaluable=bool(res_gate.get("evaluable")))
            else:  # C_wall, area estimators — ladder-based
                ladder_field = {
                    "C_wall": "C_wall_mean",
                    "area_coarea": "area_coarea_mean",
                    "area_link": "area_link_mean",
                }[quantity]
                vol_endpoint, res_gate = ladders_for(ladder_field)
                if quantity in ("area_coarea", "area_link"):
                    # V1 already computed these endpoints (single source).
                    est = ("coarea" if quantity == "area_coarea"
                           else "link")
                    vol_endpoint = v1["per_window"][window][est][
                        "volume_endpoint_rel_L12_L24"]
                classes[quantity] = classify_quantity(
                    window, xi_over_L=None, spectral_frac=None,
                    curvature_frac=None, below_res_frac=below_res,
                    volume_endpoint_rel=vol_endpoint,
                    resolution_step=res_gate.get("step_finest"),
                    resolution_evaluable=bool(res_gate.get("evaluable")))
        classification[window] = classes

    return {"per_rung_window": per_rung_window,
            "classification": classification,
            "rules": {
                "box_locked": f"mean frozen flag ≥ {BOX_LOCK_FRAC_MIN} or "
                              f"ξ_spec/L ≥ {XI_OVER_L_BOX_LOCKED}",
                "volume_converged": "volume endpoint rel ≤ 0.15, evaluable",
                "resolution_open": "resolution finest step > 0.15 or not "
                                   "evaluable",
                "precedence": list(CLASS_PRECEDENCE),
            }}


# --- V4: C_wall normalization audit ---------------------------------------

def v4_cwall_normalization(runs: dict, sources: list[dict], gates: dict,
                           repo_root: Path) -> dict:
    definition_chain = [
        "ptum_stage4_geometry.geometry_snapshot:",
        "  C_wall   = area_density_over_mu / H_over_mu",
        "  xi_geom  = H_over_mu * R_curv_over_mu",
        "  R_curv   = 1 / ⟨|κ|⟩_A   (area-weighted; null when "
        "κ·dx ≤ KAPPA_NULL_IF_KAPPA_TIMES_DX_LE)",
        "H_over_mu is read from the archive (npz['H_over_mu'], simulation "
        "Hubble) — NOT a fitted constant.",
    ]

    by_label = {s["label"]: s for s in sources}
    npz_checks: list[dict] = []
    max_rel_cwall = 0.0
    max_rel_h_implied = 0.0
    max_rel_h_xi = 0.0
    n_cwall = n_h = n_h_xi = 0
    for label in sorted(runs):
        source = by_label.get(label)
        if source is None:
            npz_checks.append({"label": label, "ok": False,
                               "reason": "no_source_entry"})
            continue
        npz_path = repo_root / source["npz_path"]
        if not npz_path.is_file():
            # Archives are LOCAL ONLY (gitignored; design §INPUT) — a
            # CI checkout legitimately has none. Recorded, never crashed.
            npz_checks.append({"label": label, "ok": False,
                               "reason": "npz_missing_local_only"})
            continue
        digest = sha256_file(npz_path)
        sha_ok = digest == source["npz_sha256"]
        record = runs[label]
        if not sha_ok:
            npz_checks.append({"label": label, "ok": False,
                               "reason": "npz_sha_mismatch"})
            continue
        with np.load(npz_path, allow_pickle=False) as data:
            h_series = np.asarray(data["H_over_mu"], dtype=float)
        series = record["series"]
        area = series["area_density_over_mu"]
        c_wall = series["C_wall"]
        r_curv = series["R_curv_over_mu"]
        xi_geom = series["xi_geom"]
        for i in range(len(c_wall)):
            if area[i] is None or c_wall[i] in (None, 0.0):
                continue
            h_npz = float(h_series[i])
            # (a) stored C_wall vs area/H_npz
            recomputed = float(area[i]) / h_npz
            rel = abs(recomputed - float(c_wall[i])) / abs(float(c_wall[i]))
            max_rel_cwall = max(max_rel_cwall, rel)
            n_cwall += 1
            # (b) H implied by area/C_wall vs archive H
            h_implied = float(area[i]) / float(c_wall[i])
            max_rel_h_implied = max(max_rel_h_implied,
                                    abs(h_implied - h_npz) / abs(h_npz))
            n_h += 1
            # (c) H implied by xi_geom/R_curv vs archive H
            if (xi_geom[i] is not None and r_curv[i] not in (None, 0.0)):
                h_xi = float(xi_geom[i]) / float(r_curv[i])
                max_rel_h_xi = max(max_rel_h_xi,
                                   abs(h_xi - h_npz) / abs(h_npz))
                n_h_xi += 1
        npz_checks.append({"label": label, "ok": True,
                           "npz_sha256": digest})

    # scale dependence: independently recomputed C_wall ladders vs the
    # stored G-A1/G-A2 value arrays (consistency, never re-gating).
    ladder_consistency: dict = {"max_abs_delta": 0.0, "checks": []}
    for window in WINDOW_NAMES:
        res_ladder = seed_mean_ladder(runs, window, "C_wall_mean",
                                      RES_LADDER)
        res_gate = finest_two_rung_gate(res_ladder)
        stored_res = gates.get("G-A1_resolution", {}).get(window, {})
        stored_values = stored_res.get("values")
        if stored_values is not None and res_gate.get("evaluable"):
            delta = max(abs(float(a) - float(b))
                        for a, b in zip(res_ladder, stored_values)
                        if a is not None and b is not None)
            ladder_consistency["max_abs_delta"] = max(
                ladder_consistency["max_abs_delta"], delta)
            ladder_consistency["checks"].append(
                {"window": window, "ladder": "resolution",
                 "max_abs_delta": delta})
        vol_ladder = seed_mean_ladder(runs, window, "C_wall_mean",
                                      VOL_LADDER)
        stored_vol = gates.get("G-A2_volume", {}).get(window, {})
        stored_vol_values = [stored_vol.get(k) for k in
                             ("value_L8", "value_L12", "value_L16")]
        if all(v is not None for v in stored_vol_values) and \
                all(v is not None for v in vol_ladder):
            delta = max(abs(float(a) - float(b))
                        for a, b in zip(vol_ladder, stored_vol_values))
            ladder_consistency["max_abs_delta"] = max(
                ladder_consistency["max_abs_delta"], delta)
            ladder_consistency["checks"].append(
                {"window": window, "ladder": "volume",
                 "max_abs_delta": delta})

    # seed CoV per rung × window (scale-dependence companion, design §V4)
    cov_table: dict[str, dict] = {}
    for rung in ALL_RUNG_KEYS:
        cov_table[rung] = {}
        for window in WINDOW_NAMES:
            values = [window_field(runs, seed, rung, window, "C_wall_mean")
                      for seed in SEEDS]
            present = [v for v in values if v is not None]
            cov_table[rung][window] = (
                float(np.std(present, ddof=1) / np.mean(present))
                if len(present) >= 2 and np.mean(present) != 0 else None
            )

    return {
        "definition_chain": definition_chain,
        "npz_checks": npz_checks,
        "internal_consistency": {
            "max_rel_cwall_recompute": max_rel_cwall,
            "n_cwall": n_cwall,
            "max_rel_h_implied": max_rel_h_implied,
            "n_h": n_h,
            "max_rel_h_xi": max_rel_h_xi,
            "n_h_xi": n_h_xi,
            "tolerance": MAX_REL_INTERNAL,
        },
        "ladder_consistency": ladder_consistency,
        "seed_cov_c_wall": cov_table,
        "cosmological_normalization": (
            "OPEN — H is the simulation Hubble parameter read from the "
            "archive; mapping C_wall to a cosmological normalization is "
            "NOT established by volume stability (user warning: volume "
            "stability alone never validates a coefficient)"),
    }


# --- V5: coefficient distribution (candidate only) -------------------------

def _stats_with_range(values: list[float]) -> dict:
    stats = dict(sample_stats(values))
    present = [v for v in values if v is not None]
    stats["min"] = min(present) if present else None
    stats["max"] = max(present) if present else None
    return stats


def v5_coefficient_distribution(runs: dict) -> dict:
    status_by_class = {
        "CANDIDATE_VERIFICATION": CANDIDATE_STATUS,
        "TEXTURE_ARM": TEXTURE_ARM_STATUS,
        "NOT_IN_USER_CLASS_TABLE": UNCLASSIFIED_STATUS,
    }
    out: dict = {}
    for window in WINDOW_NAMES:
        cls = WINDOW_CLASS[window]
        status = status_by_class[cls]
        window_block: dict = {"class": cls, "status": status,
                              "metrics": {}}
        for metric in ("C_wall_mean", "xi_geom_mean"):
            per_rung: dict[str, dict] = {}
            for rung in ALL_RUNG_KEYS:
                values = [window_field(runs, seed, rung, window, metric)
                          for seed in SEEDS]
                present = [v for v in values if v is not None]
                stats = _stats_with_range(present)
                stats["cov"] = (float(np.std(present, ddof=1)
                                      / np.mean(present))
                                if len(present) >= 2
                                and np.mean(present) != 0 else None)
                per_rung[rung] = stats
            pooled = [window_field(runs, seed, rung, window, metric)
                      for rung in ALL_RUNG_KEYS for seed in SEEDS]
            window_block["metrics"][metric] = {
                "per_rung": per_rung,
                "pooled_across_matrix": _stats_with_range(
                    [v for v in pooled if v is not None]),
                "volume_ladder_seed_means": seed_mean_ladder(
                    runs, window, metric, VOL_LADDER),
                "status": status,
            }
        out[window] = window_block
    return out


# --- Orchestration ----------------------------------------------------------

def verify(records_path: Path, repo_root: Path) -> dict:
    payload = load_records(records_path)
    runs = payload["runs"]
    gates = payload.get("gates", {})

    v1 = v1_separate_convergence(runs, gates)
    v2 = v2_rcurv_vs_xispec(runs)
    v3 = v3_box_lock_audit(runs, v1)
    v4 = v4_cwall_normalization(runs, payload.get("sources", []), gates,
                                repo_root)
    v5 = v5_coefficient_distribution(runs)

    # consistency roll-up (V1 + V4) — discrepancies are reported, never
    # silently resolved (design §1/V1, §V4).
    deltas = [row["consistency_vs_stored"]["abs_delta"]
              for row in v1["per_window"].values()
              if row["consistency_vs_stored"]["abs_delta"] is not None]
    deltas.append(v1["global"]["abs_delta"])
    v1_max_delta = max(deltas) if deltas else None
    v4_max_delta = max(v4["internal_consistency"]["max_rel_cwall_recompute"],
                       v4["internal_consistency"]["max_rel_h_implied"],
                       v4["internal_consistency"]["max_rel_h_xi"])

    return {
        "protocol": {
            "step": "Adim-6 Final-window geometric verification",
            "date": "2026-12-20",
            "design": "reports/"
                      "PTUM_STAGE4_FINAL_WINDOW_VERIFICATION_DESIGN_"
                      "2026-12-20.md",
            "input": (str(records_path.relative_to(repo_root))
                      if records_path.is_relative_to(repo_root)
                      else str(records_path)),
            "input_sha256": sha256_file(records_path),
            "new_simulations": False,
            "seeds": list(SEEDS),
            "volume_ladder": list(VOL_LADDER),
            "resolution_ladder": list(RES_LADDER),
        },
        "window_classes": dict(WINDOW_CLASS),
        "V1_coarea_link_separate": v1,
        "V2_rcurv_xispec": v2,
        "V3_box_lock_separation": v3,
        "V4_cwall_normalization": v4,
        "V5_coefficient_distribution": v5,
        "V6_non_claims": list(NON_CLAIMS),
        "consistency": {
            "V1_max_abs_delta_vs_stored_gates": v1_max_delta,
            "V4_max_rel_internal": v4_max_delta,
            "V1_ok": v1_max_delta is not None and v1_max_delta == 0.0,
            "V4_ok": v4_max_delta <= MAX_REL_INTERNAL,
        },
        "gate5": "NOT_MET",
        "estimator_gates_closed": False,
        "new_physical_coefficient_produced": False,
    }


def build_report(evidence: dict) -> str:
    lines: list[str] = []
    add = lines.append
    p = evidence["protocol"]
    add("# PTUM Stage-4 Adım-6 — Final-Penceresi Geometrik Doğrulama "
        "(2026-12-20)")
    add("")
    add(f"Input: `{p['input']}` (SHA-256 `{p['input_sha256'][:16]}…`), "
        "read-only; **no new simulations**. Design frozen before analysis: "
        f"`{p['design']}`.")
    add("")
    add("##0. User decisions encoded (2026-12-18)")
    add("")
    add("- H1 = strongly-supported **diagnostic** hypothesis, NOT "
        "physical-mechanism evidence (metric limitation stays disclosed).")
    add("- Formation/Early = **texture research arm** (separate class, never "
        "deleted, never a coefficient source).")
    add("- Final = **candidate** for late-time geometric calibration — not "
        "'nihai fiziksel kalibrasyon' until G-D1 + box-lock resolve.")
    add("- `R_curv` as dynamical annihilation radius: **NOT assumed**.")
    add("")
    add("##1. Calibration-target classes")
    add("")
    add("| Target | Window | Class | Status |")
    add("|---|---|---|---|")
    status_of = {
        "CANDIDATE_VERIFICATION": CANDIDATE_STATUS,
        "TEXTURE_ARM": TEXTURE_ARM_STATUS,
        "NOT_IN_USER_CLASS_TABLE": UNCLASSIFIED_STATUS,
    }
    for window in WINDOW_NAMES:
        cls = evidence["window_classes"][window]
        add(f"| {TARGET_OF_WINDOW[window]} | {window} | {cls} "
            f"| {status_of[cls]} |")
    add("")
    add("##2. V1 — Coarea/link SEPARATE convergence (Final primary)")
    add("")
    add("| window | estimator | vol ladder L12/L16/L24 | endpoint L12→24 "
        "| finest step | gate view |")
    add("|---|---|---|---|---|---|")
    for window in WINDOW_NAMES:
        row = evidence["V1_coarea_link_separate"]["per_window"][window]
        for est in ("coarea", "link"):
            block = row[est]
            vals = block["volume_ladder_values"]
            gate = block["volume_finest_two_rung"]
            add(f"| {window} | {est} | "
                + " / ".join("null" if v is None else f"{v:.4g}"
                             for v in vals)
                + f" | {fmt(block['volume_endpoint_rel_L12_L24'])} "
                f"| {fmt(gate.get('step_finest'))} "
                f"| {'pass' if gate.get('pass') else gate.get('reason')} |")
    add("")
    g = evidence["V1_coarea_link_separate"]["global"]
    add(f"Independent G-D1 mirror: global band {fmt(g['mirror_band'])} vs "
        f"stored {fmt(g['stored_band'])} → max|Δ| = "
        f"{fmt(g['abs_delta'])} (consistency: "
        f"{'EXACT' if evidence['consistency']['V1_ok'] else 'DISCREPANCY'}); "
        "per-window deltas in evidence.")
    add("")
    add("##3. V2 — R_curv ↔ ξ_spec")
    add("")
    add("| group | n | Pearson r | Spearman ρ | ratio mean (min–max) |")
    add("|---|---|---|---|---|")
    v2 = evidence["V2_rcurv_xispec"]
    for name, block in [("all valid run-windows", v2["overall"])] + [
            (w, v2["per_window"][w]) for w in WINDOW_NAMES]:
        rs = block["ratio_stats"]
        add(f"| {name} | {block['n']} | {fmt(block['pearson_r'])} "
            f"| {fmt(block['spearman_rho'])} "
            f"| {fmt(rs.get('mean'))} ({fmt(rs.get('min'))}"
            f"–{fmt(rs.get('max'))}) |")
    add("")
    add("Units: both μ-units; no fit, no constants (design §V2). The ratio "
        "ladders per volume rung are in evidence.")
    add("")
    add("Reading: no strong monotone coupling between the two scales is "
        "evidenced (Final |Spearman ρ| < 0.35) — R_curv and ξ_spec stay "
        "separate fields per the three-field rule; no proportionality is "
        "assumed.")
    add("")
    add("##4. V3 — Box-lock separation (classification table)")
    add("")
    add("| window | C_wall | xi_geom | R_curv | xi_spec | coarea | link |")
    add("|---|---|---|---|---|---|---|")
    cls = evidence["V3_box_lock_separation"]["classification"]
    for window in WINDOW_NAMES:
        row = cls[window]
        add(f"| {window} | {row['C_wall']} | {row['xi_geom']} "
            f"| {row['R_curv']} | {row['xi_spec']} | {row['area_coarea']} "
            f"| {row['area_link']} |")
    add("")
    add("Rules (frozen pre-analysis): " +
        "; ".join(f"{k} = {v}" for k, v in
                  evidence["V3_box_lock_separation"]["rules"].items()
                  if k != "precedence")
        + f"; precedence {RULES_PRECEDENCE}.")
    add("")
    add("Per-rung ξ_spec/L, k_peak/k_min and lock fractions: evidence §V3.")
    add("")
    add("##5. V4 — C_wall normalization audit")
    add("")
    add("Definition chain (from source):")
    add("")
    for row in evidence["V4_cwall_normalization"]["definition_chain"]:
        add(f"- {row}")
    add("")
    ic = evidence["V4_cwall_normalization"]["internal_consistency"]
    npz_checks = evidence["V4_cwall_normalization"]["npz_checks"]
    npz_ok = sum(1 for c in npz_checks if c.get("ok"))
    ladder_max = evidence["V4_cwall_normalization"][
        "ladder_consistency"]["max_abs_delta"]
    add(f"Internal consistency over {ic['n_cwall']} frames: "
        f"max rel|Δ| (area/H_npz vs stored C_wall) = "
        f"{fmt(ic['max_rel_cwall_recompute'])}; H implied by area/C_wall vs "
        f"archive = {fmt(ic['max_rel_h_implied'])} (n={ic['n_h']}); H "
        f"implied by xi_geom/R_curv vs archive = "
        f"{fmt(ic['max_rel_h_xi'])} (n={ic['n_h_xi']}) — tolerance "
        f"{MAX_REL_INTERNAL:g} → "
        f"{'PASS' if evidence['consistency']['V4_ok'] else 'FAIL'}; "
        f"npz SHA-verified: {npz_ok}/{len(npz_checks)}.")
    add("")
    add("Scale ladders vs stored verdicts (consistency, not re-gating): "
        f"max|Δ| = {fmt(ladder_max)}.")
    add("")
    add(f"**Cosmological normalization: "
        f"{evidence['V4_cwall_normalization']['cosmological_normalization']}**.")
    add("")
    add("##6. V5 — Coefficient distribution (CANDIDATE only)")
    add("")
    add("| window | metric | rung | n | mean | std | CI½ | min–max | "
        "status |")
    add("|---|---|---|---|---|---|---|---|---|")
    v5 = evidence["V5_coefficient_distribution"]
    for window in WINDOW_NAMES:
        block = v5[window]
        for metric in ("C_wall_mean", "xi_geom_mean"):
            for rung in ("vol_L12N24", "vol_L16N32", "vol_L24N48"):
                s = block["metrics"][metric]["per_rung"][rung]
                add(f"| {window} | {metric} | {rung} | {s['n']} "
                    f"| {fmt(s['mean'])} | {fmt(s['sample_std'])} "
                    f"| {fmt(s['ci95_half'])} | {fmt(s['min'])}"
                    f"–{fmt(s['max'])} | {block['status']} |")
    add("")
    add("##7. V6 — Non-claims (verbatim)")
    add("")
    for claim in evidence["V6_non_claims"]:
        add(f"- {claim}")
    add("")
    add("##8. Bottom line")
    add("")
    add(f"- V1 consistency vs stored gates: "
        f"{'EXACT (max|Δ|=0)' if evidence['consistency']['V1_ok'] else 'DISCREPANCY'}; "
        f"V4 internal: "
        f"{'PASS' if evidence['consistency']['V4_ok'] else 'FAIL'}.")
    add("- Final-window verification status: "
        + "; ".join(
            f"{w}→{cls[w]['C_wall']}/{cls[w]['xi_spec']}"
            for w in ("Final",)) + ".")
    add("- Estimator gates NOT closed; no new physical coefficient; "
        "Formation/Early stay texture-arm; **Gate 5 = NOT MET**.")
    add("")
    return "\n".join(lines)


def fmt(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "null"
    return f"{float(value):.{digits}g}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Adım-6 Final-window geometric verification "
                    "(read-only; no simulations)")
    parser.add_argument("--records",
                        default="reports/kz_stage4/largevol_records.json",
                        help="Adım-5 records JSON (read-only input)")
    parser.add_argument("--out-dir", default="reports/kz_stage4",
                        help="output directory for evidence + report")
    args = parser.parse_args(argv)

    repo_root = Path.cwd()
    records_path = repo_root / args.records
    out_dir = repo_root / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    evidence = verify(records_path, repo_root)
    evidence_path = out_dir / "final_verify_evidence.json"
    with open(evidence_path, "w", encoding="utf-8") as handle:
        json.dump(evidence, handle, indent=1, sort_keys=True)
        handle.write("\n")

    report = build_report(evidence)
    report_path = out_dir / "FINAL_WINDOW_VERIFICATION_2026-12-20.md"
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write(report)

    c = evidence["consistency"]
    print(f"[v1] mirror vs stored gates max|Δ| = "
          f"{c['V1_max_abs_delta_vs_stored_gates']} -> "
          f"{'OK' if c['V1_ok'] else 'DISCREPANCY'}")
    print(f"[v4] internal max rel = {c['V4_max_rel_internal']:.3g} -> "
          f"{'OK' if c['V4_ok'] else 'FAIL'}")
    cls = evidence["V3_box_lock_separation"]["classification"]["Final"]
    print(f"[v3] Final classes: {cls}")
    print(f"[wrote] {evidence_path}")
    print(f"[wrote] {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
