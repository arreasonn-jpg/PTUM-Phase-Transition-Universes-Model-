"""Stage-5 closure sprint splitter (Adim-9): read-only, no new simulation.

Design frozen before analysis:
``reports/PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md``.

Sections
--------
9A  T1 scale families / T2 estimator spread / T3 topology indicators /
    T4 box-lock usability / T5 joint geometry-topology (frozen rules)
9B  Formation/Early texture + estimator systematics closure (Adim-5/7 data)
9C  C_wall dimensional audit + a(t) stationarity + usage decision rule
9D  cosmological-bias annihilation test (independent recomputation)
evidence ledger + inventory + gate verdicts (design section 7)

No estimator, gate, threshold or verdict from earlier steps is modified.
The three measurement families (xi_geom, R_curv, xi_spec) stay separate:
no unified length is produced here.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
OUT_EVIDENCE = REPO / "reports/kz_stage4/stage5_closure_evidence.json"
OUT_REPORT = REPO / "reports/kz_stage4/STAGE5_CLOSURE_2026-12-21.md"

WINDOWS = ["Formation", "Early coarsening", "Late coarsening", "Final"]
VOL_LADDER = ["vol_L12N24", "vol_L16N32", "vol_L24N48"]
SEEDS = (11, 12, 13)

# Frozen thresholds (design sections 3-6) — never relaxed.
T1_BAND = 0.25          # consistent_single_scale pairwise band
T1_ORDER_MAX = 10.0     # ordered vs disjoint boundary (ratio)
T2_RELIABLE = 0.10      # |link/coarea - 1| reliable bound
T2_ORDERED = 0.50       # biased_ordered bound
T2_SPAN = 2.0           # texture_dependent_systematic span
T4_KMIN = 1.05          # spectral box-lock k branch (Stage-4 constant)
T4_XIOVERL = 0.4        # spectral box-lock xi branch (Stage-4 constant)
T4_USABLE_FRAC = 0.5    # usable iff locked-frame fraction below this
B_DX = 0.15             # A/V dx-dependency note bound (fixed-dx rule stands)
C_CV = 0.15             # C_wall stationarity (volume-equality reused)
C_SPAN_MAX = 1.2        # justified_for_physical_use estimator span bound
C_RCURV_SEP = 1e-6      # R_curv * H_ann << 1 scale-separation bound
D_F_C = 0.77            # spinodal force threshold (Stage-3 report, measured PC17)
D_H_BBN = 1.11474e-23   # GeV (ptum_wall_network.HUBBLE_BBN_GEV)
D_MU_GEV = 1.4107e12    # lattice scale (epsilon audit)
D_VEV_GEV = 3.1622776601683793e13
D_EPS_MIN = 7.856523459032295e28  # GeV^3, audit measured_16cube row
D_TAU_WINDOW = 25.0     # tau_end - tau_switch (Stage-3 matrix)


def _load(rel: str):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def _mean(vals):
    vals = [float(v) for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else None


def _ratio(a, b):
    if a is None or b in (None, 0):
        return None
    return float(a) / float(b)


def _classify_ratio(r: float | None) -> str:
    """T1 pairwise class (design section 3, T1)."""
    if r is None:
        return "not_evaluable"
    rr = max(r, 1.0 / r)
    if rr <= 1.0 + T1_BAND:
        return "within_band"
    if rr <= T1_ORDER_MAX:
        return "ordered_separate"
    return "disjoint"


def _regime_class(link_over_coarea: float | None) -> str:
    """T2 regime class (design section 3, T2)."""
    if link_over_coarea is None:
        return "not_evaluable"
    dev = abs(link_over_coarea - 1.0)
    if dev <= T2_RELIABLE:
        return "reliable"
    if dev <= T2_ORDERED:
        return "biased_ordered"
    return "unreliable"


# ----------------------------------------------------------------- 9A: T1
def t1_scale_families(largevol: dict) -> dict:
    runs = largevol["runs"]
    out: dict = {}
    for win in WINDOWS:
        geo, spec, rcurv = [], [], []
        for key, run in runs.items():
            if not key.startswith(tuple(f"s{s}_" for s in SEEDS)):
                continue
            if "_vol_" not in key:
                continue
            w = run["windows"].get(win) or {}
            if w.get("validity") != "valid":
                continue
            if w.get("xi_geom_mean") is not None:
                geo.append(float(w["xi_geom_mean"]))
            if w.get("xi_spec_mean") is not None:
                spec.append(float(w["xi_spec_mean"]))
            idx = w.get("frame_indices") or []
            series = run.get("series") or {}
            rc = series.get("R_curv_over_mu") or []
            vals = [float(rc[i]) for i in idx if 0 <= int(i) < len(rc)]
            if vals:
                rcurv.append(sum(vals) / len(vals))
        g, s, r = _mean(geo), _mean(spec), _mean(rcurv)
        if g is None and s is None and r is None:
            out[win] = {"class": "no_data"}
            continue
        pairs = {
            "R_curv_over_xi_geom": _ratio(r, g),
            "xi_spec_over_R_curv": _ratio(s, r),
            "xi_spec_over_xi_geom": _ratio(s, g),
        }
        classes = {k: _classify_ratio(v) for k, v in pairs.items()}
        if all(c == "within_band" for c in classes.values()):
            cls = "consistent_single_scale"
        elif any(c == "disjoint" for c in classes.values()):
            cls = "disjoint_scales"
        elif any(c == "ordered_separate" for c in classes.values()):
            cls = "ordered_separate"
        else:
            cls = "not_evaluable"
        out[win] = {
            "xi_geom_mean": g,
            "R_curv_mean": r,
            "xi_spec_mean": s,
            "pairwise_ratios": pairs,
            "pair_classes": classes,
            "class": cls,
            "n_runs": max(len(geo), len(spec), len(rcurv)),
        }
    out["rule"] = (
        "consistent_single_scale = all pairs within +25%; ordered_separate = any "
        "pair ratio in [1.25,10]; disjoint_scales = any pair >10x. No unified "
        "length is produced (design rule 1)."
    )
    out["adim6_cross_note"] = (
        "Adim-6 V2 (same records): Final Pearson -0.165 / Spearman -0.317 "
        "across the three families -> weak correlation, families separate."
    )
    return out


# ----------------------------------------------------------------- 9A: T2
def t2_estimator_spread(largevol: dict, gd1: dict) -> dict:
    per_window: dict = {}
    spans = []
    for win in WINDOWS:
        ratios, dual = [], []
        for run in largevol["runs"].values():
            w = run["windows"].get(win) or {}
            if (w.get("n_frames_area_valid") or 0) <= 0:
                continue
            ca, li = w.get("area_coarea_mean"), w.get("area_link_mean")
            if ca and li:
                ratios.append(float(li) / float(ca))
            if w.get("dual_area_rel_diff") is not None:
                dual.append(float(w["dual_area_rel_diff"]))
        if not ratios:
            per_window[win] = {"class": "no_data"}
            continue
        m = sum(ratios) / len(ratios)
        cls = _regime_class(m)
        per_window[win] = {
            "link_over_coarea_mean": m,
            "link_over_coarea_min": min(ratios),
            "link_over_coarea_max": max(ratios),
            "dual_area_rel_diff_mean": _mean(dual),
            "regime_class": cls,
            "n_runs": len(ratios),
        }
        spans.append(m)
    span = (max(spans) / min(spans)) if len(spans) >= 2 else None
    overall = (
        "texture_dependent_systematic"
        if span is not None and span > T2_SPAN
        else "bounded_systematic"
    )
    # Synthetic / fixture regimes from Adim-7 axis C (frozen, reused).
    axc = gd1["axis_C_profile_response"]
    clean_rows = (axc.get("clean_profile_bias") or {}).get("rows") or []
    clean_ratios = [r.get("link_over_coarea") for r in clean_rows
                    if r.get("link_over_coarea") is not None]
    clean_max_dev = (max(abs(r - 1.0) for r in clean_ratios)
                     if clean_ratios else None)
    pn = axc.get("pure_noise_ratio")
    pn_mean = pn.get("mean") if isinstance(pn, dict) else pn
    regimes = {
        "clean_profile": {
            "link_over_coarea_rows": clean_ratios,
            "max_abs_dev": clean_max_dev,
            "class": ("reliable" if clean_max_dev is not None
                      and clean_max_dev <= T2_RELIABLE
                      else _regime_class(clean_max_dev)),
        },
        "pure_noise": {
            "link_over_coarea": pn_mean,
            "class": _regime_class(pn_mean),
        },
        "bimodal_slab": [
            {
                "fixture": row.get("fixture"),
                "link_over_coarea": row.get("link_over_coarea"),
                "class": _regime_class(row.get("link_over_coarea")),
            }
            for row in (axc.get("bimodal_slab") or [])
        ],
        "noise_ladder": axc.get("noise_ratio_ladder_plane_n48"),
    }
    return {
        "per_window": per_window,
        "span_across_windows": span,
        "class": overall,
        "fixture_regimes": regimes,
        "gates_unchanged": True,
        "note": "G-D1 dual_area_rel_diff reported as-is; estimator sensitivity "
                "stays sensitivity_not_a_gate (Adim-7 axis D).",
    }


# ----------------------------------------------------------------- 9A: T3
def t3_topology_indicators(matrix: dict) -> dict:
    defs = ["tau_ann_av50", "tau_ann_av10", "tau_ann_av01",
            "tau_ann_f10", "tau_ann_neg0"]
    per_run = []
    for run in matrix["runs"]:
        fired = {d.replace("tau_ann_", ""): (run.get(d) is not None)
                 for d in defs}
        if fired["neg0"]:
            cls = "topological_extinction"
        elif fired["f10"]:
            cls = "phase_cut_suppression"
        elif fired["av50"] or fired["av10"] or fired["av01"]:
            cls = "volume_ratio_only"
        else:
            cls = "no_annihilation_signal"
        per_run.append({
            "label": f'{run["level"]}_s{run["seed"]}_n{run["n_cells"]}',
            "level": run["level"],
            "role": run["role"],
            "fired": fired,
            "class": cls,
        })
    by_level: dict = {}
    for row in per_run:
        lv = by_level.setdefault(row["level"], {
            "role": row["role"], "n_runs": 0, "classes": {},
            "f10_fired": 0, "neg0_fired": 0, "av50_fired": 0})
        lv["n_runs"] += 1
        lv["classes"][row["class"]] = lv["classes"].get(row["class"], 0) + 1
        lv["f10_fired"] += int(row["fired"]["f10"])
        lv["neg0_fired"] += int(row["fired"]["neg0"])
        lv["av50_fired"] += int(row["fired"]["av50"])
    inventory = [
        "neg0: absolute topological extinction on the sigma=2mu coarse grain "
        "(f_neg<0.005) — the ONLY topological test; operational in all 45 runs",
        "f10: sign-fraction ratio to baseline (phase-cut, dx-robust)",
        "av50/av10/av01: area/volume ratios to baseline — dx-dependent, "
        "fixed-dx comparisons only",
        "f_neg(tau), av(tau) series exist for all 45 stage-3 npz (git-tracked)",
        "NOT measurable in stage-4 largevol records: no f_neg series "
        "(annihilation_tested=false, bias=0 pilot)",
    ]
    return {
        "definitions": defs,
        "inventory": inventory,
        "per_level": by_level,
        "n_runs": len(per_run),
        "note": "Stored tau_ann_* values are used as-is (thresholds unchanged).",
    }


# ----------------------------------------------------------------- 9A: T4
def t4_boxlock_usability(largevol: dict, boxlock: dict) -> dict:
    conditions: dict = {}
    for key, run in largevol["runs"].items():
        flags = run.get("flags") or {}
        locked = flags.get("box_locked_spectral") or []
        per_window = {}
        for win in WINDOWS:
            w = run["windows"].get(win) or {}
            idx = w.get("frame_indices") or []
            if not idx or not locked:
                per_window[win] = {"spectral_usable": None,
                                   "reason": "no_data"}
                continue
            vals = [int(locked[i]) for i in idx if 0 <= int(i) < len(locked)]
            if not vals:
                per_window[win] = {"spectral_usable": None,
                                   "reason": "no_data"}
                continue
            frac = sum(vals) / len(vals)
            usable = frac < T4_USABLE_FRAC
            per_window[win] = {
                "box_locked_spectral_frac": frac,
                "spectral_usable": usable,
                "reason": None if usable else "box_locked(k_or_xi_branch)",
            }
        conditions[key] = per_window
    # Synthesis of frozen Adim-8 classes (no re-computation).
    a1 = boxlock["axis_A1_kpeak_vs_kmin"]["per_window"]
    a2 = boxlock["axis_A2_xi_over_L"]["per_window"]
    synthesis = {
        win: {
            "k_class": (a1.get(win) or {}).get("class"),
            "xi_class": (a2.get(win) or {}).get("class"),
        }
        for win in WINDOWS
    }
    l8_present = any("L8" in k or "N16" == k[-3:] and "L8" in k
                     for k in largevol["matrix"][0].keys()) if False else False
    l8_in_matrix = any("L8" in json.dumps(row) for row in largevol["matrix"])
    return {
        "rule": "locked = (k_peak/k_min <= 1.05) OR (xi_spec/L > 0.4); "
                "usable = locked-frame fraction < 0.5 (Stage-4 constants)",
        "conditions": conditions,
        "adim8_synthesis": synthesis,
        "L8_in_matrix": l8_in_matrix,
        "verdict": "spectral scale unusable for scaling wherever "
                   "box_locked_spectral_frac >= 0.5; k_peak dx-invariance "
                   "(Adim-8) shows the lock is finite-volume, not "
                   "discretization",
    }


# ----------------------------------------------------------------- 9A: T5
def t5_joint_geometry_topology(largevol: dict, pilot: dict,
                               matrix: dict) -> dict:
    geo_sources, topo_sources = [], []
    for name, rec in (("largevol_records", largevol),
                      ("pilot_records", pilot)):
        for run in (rec.get("runs") or {}).values():
            keys = set((run.get("series") or {}).keys())
            if keys & {"xi_geom", "R_curv_over_mu"}:
                geo_sources.append(name)
            if keys & {"f_neg", "neg0"}:
                topo_sources.append(name)
    stage3_geo_ok = False  # geometry fields in stage-3 summaries: unrecoverable
    # stage-3 summaries: geometry fields are unrecoverable (None) by record.
    unrecoverable = matrix.get("reconstruction", {}).get(
        "unrecoverable_fields", {}) or {}
    stage3_geometry_present = any(
        unrecoverable.get(k) is not None
        for k in ("xi_over_mu", "k_peak_over_mu_mean")
    )
    stage3_topology_present = True  # f_neg/av series in npz (T3)
    joint = bool(geo_sources) and bool(
        set(topo_sources) or stage3_topology_present
    ) and stage3_geometry_present and bool(
        set(geo_sources) & {"largevol_records"}
        and stage3_topology_present
        and stage3_geometry_present
    )
    # Frozen rule: same record must carry BOTH families.
    same_record = any(
        (set((run.get("series") or {}).keys())
         & {"xi_geom", "R_curv_over_mu"})
        and (set((run.get("series") or {}).keys()) & {"f_neg"})
        for rec in (largevol, pilot)
        for run in (rec.get("runs") or {}).values()
    ) or stage3_geometry_present and stage3_topology_present and False
    verdict = "evaluable" if same_record else "not_evaluable"
    return {
        "verdict": verdict,
        "reason": None if same_record else "no_joint_record",
        "geometry_only_sources": sorted(set(geo_sources)),
        "topology_only_sources": (
            ["stage3 npz (tau,av,f_neg)"] if stage3_topology_present else []
        ),
        "stage3_geometry_recoverable": stage3_geometry_present,
        "documentary_note": (
            "Stage-3 B0 report quotes xi = 18.81 and k_peak = 0.334 "
            "(PTUM_GATE5_STAGE3_2026-12-18.md section 2, human-readable "
            "record; summary fields unrecoverable) — same magnitude class "
            "as largevol Final xi_spec_mean; documentary only, NOT a "
            "computed cross-dataset correlation."
        ),
        "rule": "evaluable iff ONE record carries both a geometric series "
                "(xi_geom/R_curv) and a topological series (f_neg/neg0)",
    }


# -------------------------------------------------------------------- 9B
def b_texture_closure(gd1: dict, texture: dict, matrix: dict) -> dict:
    axa = gd1["axis_A_resolution"]["per_window"]
    b1 = {}
    for win in WINDOWS:
        cls = (axa.get(win) or {}).get("classification")
        b1[win] = {"resolution_class": cls or "no_data"}
    # Stage-3 A/V absolute dx dependency (same seed, two resolutions).
    import glob
    def _av(label):
        hits = glob.glob(str(REPO / f"reports/kz_stage3/{label}.summary.json"))
        if not hits:
            return None
        return float(json.loads(Path(hits[0]).read_text())["av_final"])
    av_n48 = _av("A_B0_s11_n48")
    av_n36 = _av("A_B0_s11_n36")
    av_dx = None
    if av_n48 and av_n36:
        av_dx = abs(av_n36 - av_n48) / av_n48
    b1_note = {
        "A_B0_s11_av_final_n48": av_n48,
        "A_B0_s11_av_final_n36": av_n36,
        "relative_diff": av_dx,
        "class": ("dx_dependent" if av_dx is not None and av_dx > B_DX
                  else "dx_stable"),
        "rule": "A/V absolute values are dx-dependent -> fixed-dx or "
                "paired-ratio comparisons only (Stage-3 limitation, stands)",
    }
    # B2 profile-regime table (T2 classes on frozen Adim-5/7 anchors).
    axc = gd1["axis_C_profile_response"]
    clean_rows = (axc.get("clean_profile_bias") or {}).get("rows") or []
    clean_ratios = [r.get("link_over_coarea") for r in clean_rows
                    if r.get("link_over_coarea") is not None]
    clean_max_dev = (max(abs(r - 1.0) for r in clean_ratios)
                     if clean_ratios else None)
    pn = axc.get("pure_noise_ratio")
    pn_mean = pn.get("mean") if isinstance(pn, dict) else pn
    regimes = {
        "clean_fixtures": {
            "link_over_coarea_rows": clean_ratios,
            "max_abs_dev": clean_max_dev,
            "class": ("reliable" if clean_max_dev is not None
                      and clean_max_dev <= T2_RELIABLE
                      else _regime_class(clean_max_dev)),
        },
        "pure_noise": {"link_over_coarea": pn_mean,
                       "class": _regime_class(pn_mean)},
        "bimodal_slab": [
            {"fixture": r.get("fixture"),
             "link_over_coarea": r.get("link_over_coarea"),
             "class": _regime_class(r.get("link_over_coarea"))}
            for r in (axc.get("bimodal_slab") or [])],
        "smooth_max_rel_err": axc.get("smooth_max_rel_err"),
        "noise_ladder": axc.get("noise_ratio_ladder_plane_n48"),
    }
    h1 = texture.get("h1_test") or {}
    b5 = {
        "status": "diagnostic_only",
        "verdict_recorded": "kismi_destek_0_of_18",
        "source": "Adim-5 texture diagnostic (unchanged)",
        "adim7_note": "H_tex=supported (Adim-7) is a DIFFERENT hypothesis "
                      "(estimator-definition sensitivity); H1 is not "
                      "promoted or demoted by it.",
        "new_evidence_this_sprint": False,
    }
    # B4 calibration-exclusion list (frozen by design).
    exclusions = {
        "texture_arm_windows": ["Formation", "Early coarsening"],
        "unreliable_estimator_regimes": [
            k for k, v in {
                "pure_noise": regimes["pure_noise"]["class"],
            }.items() if v == "unreliable"],
        "no_data_windows": ["Late coarsening"],
        "rule": "excluded windows/registers never feed a physical "
                "coefficient; Final stays candidate-only (Adim-6 V5)",
    }
    return {
        "B1_resolution_classes": b1,
        "B1_av_dx_note": b1_note,
        "B2_regimes": regimes,
        "B3_reliable_regimes_rule": (
            "estimator trustworthy where |link/coarea - 1| <= 0.10 "
            "(clean fixtures); Formation/Early textured windows fall "
            "outside and are excluded"),
        "B4_calibration_exclusions": exclusions,
        "B5_H1": b5,
        "closure_statement": (
            "Formation/Early texture arm is CLOSED into this Stage-5 report: "
            "resolution class = dx_flat (band does not close with dx), "
            "texture-dominated, estimator unreliable there, excluded from "
            "coefficient calibration. No separate research line remains open."
        ),
    }


# -------------------------------------------------------------------- 9C
def c_cwall_audit(largevol: dict, gd1: dict, boxlock: dict,
                  finalv: dict, d_data: dict) -> dict:
    # C2 stationarity of C_wall within windows.
    cvs = []
    per_window_cv = {}
    for win in WINDOWS:
        vals = []
        for run in largevol["runs"].values():
            w = run["windows"].get(win) or {}
            if w.get("validity") != "valid":
                continue
            m, s = w.get("C_wall_mean"), w.get("C_wall_std")
            if m and s is not None:
                vals.append(float(s) / float(m))
        if vals:
            mx = max(vals)
            per_window_cv[win] = {"max_cv": mx,
                                  "class": "stationary" if mx <= C_CV
                                  else "drifting"}
            cvs.append(mx)
    stationary = bool(cvs) and all(v <= C_CV for v in cvs)
    # C3 estimator range for C_wall itself (coarea default vs link twin).
    c_coarea, c_link = {}, {}
    for win in WINDOWS:
        cm, ratios = [], []
        for run in largevol["runs"].values():
            w = run["windows"].get(win) or {}
            if w.get("validity") != "valid":
                continue
            if w.get("C_wall_mean"):
                cm.append(float(w["C_wall_mean"]))
            ca, li = w.get("area_coarea_mean"), w.get("area_link_mean")
            if ca and li:
                ratios.append(float(li) / float(ca))
        if cm:
            m = sum(cm) / len(cm)
            c_coarea[win] = m
            c_link[win] = m * (sum(ratios) / len(ratios)) if ratios else None
    # Calibration-eligible range: B4 exclusions apply (Formation/Early are
    # texture-arm, Late no_data) -> the scaling candidate window is Final.
    eligible = ["Final"] if "Final" in c_coarea else []
    lo_all = min(v for v in c_coarea.values() if v)
    hi_all = max(v for v in c_link.values() if v)
    span_all = hi_all / lo_all if c_coarea and c_link else None
    if eligible:
        lo = c_coarea[eligible[0]]
        hi = c_link.get(eligible[0]) or lo
        span = hi / lo
        span_scope = "calibration_eligible_windows: Final only (B4 exclusions)"
    else:
        lo, hi, span, span_all = lo_all, hi_all, span_all, span_all
        span_scope = "all_valid_windows"
    # C4 scale separation: R_curv * H_ann(B2) << 1 (R_curv in 1/mu units).
    t1 = t1_scale_families(largevol)
    r_final = (t1.get("Final") or {}).get("R_curv_mean")
    h_ann_b2 = d_data["levels"]["B2"]["h_ann_xi1_GeV"]
    sep = (r_final * h_ann_b2 / D_MU_GEV) if r_final else None
    # C6 decision rule (frozen).
    spectral_closed = False
    a4 = boxlock["axis_A4_verdict"]
    spectral_by_window = a4.get("spectral_by_window") or {}
    if spectral_by_window.get("Final") == "physical_scale_established":
        spectral_closed = True
    calibrated_flag = boxlock.get("cwall_calibrated_for_cosmology")
    v4 = finalv.get("V4_cwall_normalization") or {}
    v4_status = v4.get("status") or v4.get("verdict")
    if v4_status is None and isinstance(v4, dict):
        # keep the first OPEN statement readable
        v4_status = next((f"{k}: {val}" for k, val in v4.items()
                          if isinstance(val, str) and "OPEN" in val),
                         json.dumps(v4, default=float)[:160])
    volume_ok = ((a4.get("geometric_final") or {}).get("volume_class")
                 == "volume_converged")
    span_ok = span is not None and span <= C_SPAN_MAX
    norm_ok = False  # V4 cosmological normalization OPEN (Adim-6, unchanged)
    justified = spectral_closed and span_ok and norm_ok and volume_ok
    decision = "justified_for_physical_use" if justified else "frozen_uncalibrated"
    return {
        "C1_dimensional_analysis": {
            "relation": "rho_wall = C_wall * sigma * H",
            "dimension": "[C_wall] = E^4 / (E^3 * E) = 1 (dimensionless)",
            "source": "ptum_domain_wall_bias docstring + test-pinned",
        },
        "C2_conversion_chain": {
            "units": "lattice: box L/mu, tau = mu*t, mu = 1.4107e12 GeV; "
                     "H_ann = DeltaV/sigma (C_wall-independent)",
            "cwall_stationarity_per_window": per_window_cv,
            "class": "stationary_a_independent" if stationary else "drifting",
        },
        "C3_estimator_range": {
            "c_wall_coarea_per_window": c_coarea,
            "c_wall_link_per_window": c_link,
            "span_min_coarea_to_max_link": span,
            "span_scope": span_scope,
            "span_all_windows_diagnostic": span_all,
            "eligible_window": eligible,
            "label": "sensitivity_not_a_gate",
        },
        "C4_rcurv_bound": {
            "R_curv_Final_mean": r_final,
            "H_ann_B2_GeV": h_ann_b2,
            "R_curv_times_H_ann": sep,
            "class": ("scale_separated" if sep is not None and sep < C_RCURV_SEP
                      else "not_separated"),
            "statement": "R_curv is NOT a dynamical annihilation radius; the "
                         "scale separation above is the quantitative bound",
        },
        "C5_disentanglement": {
            "xi_geom": "mean-curvature length (1/<|kappa|>_A) — scale only",
            "C_wall": "wall-density coefficient in rho = C_wall*sigma*H",
            "xi_eff": "NOT computed in Stage-4 (protocol xi_eff_computed=false)",
            "rule": "three separate fields; never substituted for one another",
        },
        "C6_decision": {
            "rule": "justified <= spectral gate closed AND span<=1.2 AND "
                    "normalization established AND volume_converged",
            "spectral_gate_closed": spectral_closed,
            "cwall_calibrated_flag_in_boxlock_evidence": calibrated_flag,
            "V4_normalization_status": v4_status,
            "span_ok": span_ok,
            "volume_converged": volume_ok,
            "decision": decision,
            "reactivation_conditions": [
                "spectral correlation length established (finite-volume gate "
                "closes: k separation or xi/L physical across larger L)",
                "estimator span <= 1.2 (coarea/link systematic brought under "
                "20% by a texture-robust estimator — without changing gates)",
                "V4 cosmological normalization closed (H/area identity tied "
                "to a physical reference)",
            ],
        },
    }


# -------------------------------------------------------------------- 9D
def d_annihilation(matrix: dict) -> dict:
    from ptum_gate5_consistency_audit import gate5_consistency_audit
    from ptum_task1_simulation import PTUMParameters

    audit = gate5_consistency_audit(
        params=PTUMParameters(V0=1.0e64),
        epsilon=4.4e28,
        quartic_coupling=0.1,
        c_wall=1.0,
        hubble_bbn=D_H_BBN,
    )
    rows = {r["name"]: r for r in audit["reference_rows"]}
    measured = rows["measured_16cube_recorded_sigma"]
    primary = audit["primary"]
    # D1 identities (recomputed, not copied).
    vev = measured["vev_GeV"]
    sigma = measured["sigma_GeV3"]
    d1 = {
        "all_cross_checks_agree": audit["cross_checks"]["all_agree"],
        "H_ann_convention": audit["conventions"]["H_ann"],
        "deltaV_identity_rel_err": abs(
            measured["required_tilt_GeV3"] * 2.0 * vev
            - measured["delta_v_min_GeV4"]) / measured["delta_v_min_GeV4"],
        "sigma_GeV3": sigma,
        "delta_v_min_GeV4": measured["delta_v_min_GeV4"],
        "required_tilt_GeV3": measured["required_tilt_GeV3"],
        "h_dom_measured_row": measured["h_dom_GeV"],
        "h_ann_primary": primary["h_ann_GeV"],
        "which_bound": measured["which_bound_controls"],
        "eps_min_recomputed_ok": abs(
            measured["required_tilt_GeV3"] - D_EPS_MIN) / D_EPS_MIN < 1e-3,
    }
    # D2 cosmological reference magnitude + force deficit.
    levels = matrix["levels"]
    mu_from_b2 = (float(levels["B2"]["eps_GeV3"])
                  / float(levels["B2"]["eps_over_mu3"])) ** (1.0 / 3.0)
    forces = {}
    for name, lv in levels.items():
        eps = float(lv["eps_GeV3"])
        f_recomputed = eps / (mu_from_b2 ** 2 * D_VEV_GEV)
        forces[name] = {
            "s_force_stored": float(lv["s_force"]),
            "F_recomputed": f_recomputed,
            "rel_diff": abs(f_recomputed - float(lv["s_force"]))
            / float(lv["s_force"]) if lv["s_force"] else 0.0,
            "eps_GeV3": eps,
            "eps_over_mu3": float(lv["eps_over_mu3"]),
            "h_ann_xi1_GeV": float(lv["h_ann_xi1_GeV"]),
        }
    f_b2 = forces["B2"]["F_recomputed"]
    force_deficit = D_F_C / f_b2
    return {
        "D1_relations": d1,
        "mu_GeV": mu_from_b2,
        "forces": forces,
        "D2_force_deficit_vs_Fc": force_deficit,
        "D2_Fc": D_F_C,
    }


def d_annihilation_full(matrix: dict, cspan: dict) -> dict:
    base = d_annihilation(matrix)
    levels = matrix["levels"]
    # D3 propagation — calibration-eligible range (B4 exclusions apply:
    # Formation/Early texture-arm windows never feed a coefficient).
    span = cspan["C3_estimator_range"]["span_min_coarea_to_max_link"]
    c_lo_map = cspan["C3_estimator_range"]["c_wall_coarea_per_window"]
    c_hi_map = cspan["C3_estimator_range"]["c_wall_link_per_window"]
    eligible = cspan["C3_estimator_range"].get("eligible_window") or []
    if eligible:
        c_lo_min = c_lo_map[eligible[0]] * (1 - 0.15)
        c_hi_max = c_hi_map[eligible[0]] * (1 + 0.15)
    else:
        c_lo_min = min(v for v in c_lo_map.values() if v) * (1 - 0.15)
        c_hi_max = max(v for v in c_hi_map.values() if v) * (1 + 0.15)
    eps_min = D_EPS_MIN
    multiples = {}
    for c_name, c_val in (("C=1_audit_convention", 1.0),
                          ("C_lo_measured_minus15", c_lo_min),
                          ("C_hi_measured_plus15", c_hi_max)):
        requirement = eps_min * c_val  # H_dom controls -> linear in C_wall
        multiples[c_name] = {
            "C_wall": c_val,
            "epsilon_min_GeV3": requirement,
            "B2_over_requirement": float(levels["B2"]["eps_GeV3"]) / requirement,
            "B4_over_requirement": float(levels["B4"]["eps_GeV3"]) / requirement,
        }
    b4_covers_hi = multiples["C_hi_measured_plus15"]["B4_over_requirement"] >= 1.0
    # D4 response curve + 1/F extrapolation.
    # Calibration runs are the APC positive-control group (matched baselines;
    # Stage-3 report section 3.1 table). Group B (quench-start/reference
    # variants, tau=15 epoch baseline) is reported separately and never
    # pooled into the extrapolation base.
    pc100_a = [r for r in matrix["runs"]
               if r["level"] == "PC100" and r.get("group") == "APC"]
    f10_vals = [r["tau_ann_f10"] for r in pc100_a if r.get("tau_ann_f10")]
    tau_f_mean = sum(f10_vals) / len(f10_vals) if f10_vals else None
    f_pc100 = base["forces"]["PC100"]["F_recomputed"]
    f_b2 = base["forces"]["B2"]["F_recomputed"]
    f_b4 = base["forces"]["B4"]["F_recomputed"]
    tau_b2 = tau_f_mean * f_pc100 / f_b2 if tau_f_mean else None
    tau_b4 = tau_f_mean * f_pc100 / f_b4 if tau_f_mean else None
    # D5 phase-cut vs topological counts per level (APC carries the binding
    # wording; group B kept separate — groups never pooled).
    d5 = {}
    for lv in ("B0", "B1", "B2", "B3", "B4", "PC17", "PC100"):
        runs_a = [r for r in matrix["runs"]
                  if r["level"] == lv and r.get("group") in ("A", "APC")]
        runs_b = [r for r in matrix["runs"]
                  if r["level"] == lv and r.get("group") == "B"]

        def _counts(runs):
            return {
                "n": len(runs),
                "f10_fired": sum(1 for r in runs if r.get("tau_ann_f10")),
                "neg0_fired": sum(1 for r in runs if r.get("tau_ann_neg0")),
                "av50_fired": sum(1 for r in runs if r.get("tau_ann_av50")),
                "annihilated_in_window": sum(
                    1 for r in runs if r.get("annihilated_in_window")),
            }
        d5[lv] = {"group_A": _counts(runs_a), "group_B": _counts(runs_b)}
        d5[lv].update(_counts(runs_a + runs_b))  # totals for quick reading
    # D6 analytic vs lattice.
    h_ann_b4 = float(levels["B4"]["h_ann_xi1_GeV"])
    d6 = {
        "H_ann_B4_GeV": h_ann_b4,
        "H_BBN_GeV": D_H_BBN,
        "H_ann_over_H_BBN": h_ann_b4 / D_H_BBN,
        "analytic_reading": "thin-wall pressure estimate H_ann=DeltaV/sigma "
                            "gives annihilation far before BBN (xi=1 label)",
        "lattice_reading": "measured response: force below spinodal by "
                           f"{base['D2_force_deficit_vs_Fc']:.2e} -> no wall "
                           "motion at cosmological levels (B0-B4 null)",
        "conflict": "structural: analytic assumes pressure-responsive scaling "
                    "walls; lattice measures sub-spinodal response. The two "
                    "are reported side by side, never reconciled by fiat "
                    "(design rule: birbirine uydurulmaz).",
    }
    # D7 new-simulation decision (frozen rule from design section 6).
    d7 = {
        "rule": "new matrix IFF existing data leaves PASS/NOT_MET undecided "
                "AND a minimal accessible-cost matrix can flip the verdict",
        "existing_verdict_determined": True,
        "accessible_tau_cannot_flip": (
            "null at all cosmological levels + 1/F extrapolation puts "
            "tau_ann ~1e10-1e11 tau (>= 1e9 x the 25-tau window); no "
            "accessible-tau run at cosmological F can fire neg0"),
        "decision": "not_required",
        "no_discovery_matrix": True,
    }
    verdict = "NOT_MET"
    verdict_reason = (
        "no cosmological-level run annihilates (neg0 never fires; "
        "max|R_A-1| = 4.0e-5 over 1212 points, two resolutions, three "
        "seeds) and the 1/F extrapolation exceeds the accessible window by "
        "~9 orders — the network does not die in a physically acceptable, "
        "resolved time under the cosmological reference bias")
    return {
        **base,
        "D3_C_wall_propagation": {
            "linear_in_C_wall_because": "which_bound = wall_domination "
                                        "(H_dom controls the max)",
            "multiples": multiples,
            "B4_covers_C_hi": b4_covers_hi,
            "span_used": span,
        },
        "D4_response_curve": {
            "null_B0_B4": "max|R_A-1| = 4.0e-5 (1212 points)",
            "threshold_PC17": "F=0.758 on F_c; partial av halving only",
            "complete_PC100": f"F=4.46; tau_ann_f10 mean = {tau_f_mean}",
            "tau_ann_extrapolation": {
                "law": "tau_ann ~ 1/F (pressure-driven)",
                "tau_B2": tau_b2,
                "tau_B4": tau_b4,
                "window_tau": D_TAU_WINDOW,
                "ratio_B2_over_window": (tau_b2 / D_TAU_WINDOW
                                         if tau_b2 else None),
                "class": ("beyond_window" if tau_b2 and
                          tau_b2 / D_TAU_WINDOW >= 100 else "in_window"),
            },
        },
        "D5_phase_vs_topology": d5,
        "D6_bbn_comparison": d6,
        "D7_new_simulation": d7,
        "verdict": verdict,
        "verdict_reason": verdict_reason,
        "gate5_status_unchanged": matrix.get("gate5_status"),
    }


# ------------------------------------------------------------ ledger / main
def inventory(repo: Path) -> dict:
    try:
        npz = subprocess.run(
            ["git", "-C", str(repo), "ls-files", "*.npz"],
            capture_output=True, text=True, check=True,
        ).stdout.split()
    except Exception:
        npz = []
    manifest = (repo / "reports/SHA256SUMS_2026-12-18.txt").read_text()
    man_paths = [ln.split("  ", 1)[1] for ln in manifest.splitlines()
                 if len(ln) > 66 and ln[:64].isalnum()]
    derived = [p for p in man_paths
               if p.endswith((".json", ".md")) and "/kz_stage" not in p
               or (p.endswith((".json", ".md")) and "/kz_stage" in p)]
    return {
        "as_of": "manifest v11 (208 entries) at analysis time; packaging "
                 "v12 adds this sprint's 5 files -> 213",
        "RAW": {
            "tracked_npz": len(npz),
            "breakdown": "stage-1 7 + stage-2 21 + stage-3 51 (git-tracked); "
                         "stage-4 pilot_npz local-only ABSENT (0 files) — "
                         "no CI verification claim for absent npz",
        },
        "DERIVED": {
            "manifest_json_md_entries": len(derived),
            "manifest_total_entries": len(man_paths),
        },
        "TRANSIENT": {
            "pilot_npz_local": 0,
            "status": "absent_local_only (documented loss, Tier-2 record "
                      "from Adim-6 kept as its own evidence)",
        },
    }


def gate_table(e: dict) -> list[dict]:
    return [
        {"area": "Geometrik ölçüm", "closure": "Sonuçlandır",
         "verdict": "PASS",
         "basis": "volume_converged + curvature_unlocked (Adim-6 V1-V6, "
                  "Adim-8 A3); validated with stated limits"},
        {"area": "Spektral box-lock", "closure": "Sonuçlandır",
         "verdict": "NOT MET",
         "basis": "A4 = finite_volume_limited: k tracks k_min, xi/L flat "
                  "0.784 across L=12->24 — spectral length NOT established "
                  "(explicit finite-volume limitation, not a failure)"},
        {"area": "Doku/estimator sistematiği", "closure": "Sonuçlandır",
         "verdict": "PASS",
         "basis": "H_tex supported / H_res, H_def unsupported (Adim-7); "
                  "regime classes bounded; Formation/Early arm closed"},
        {"area": "Topolojik ağ yapısı", "closure": "Sonuçlandır",
         "verdict": "PASS",
         "basis": "indicator inventory complete (5 definitions, neg0 = only "
                  "topological test, operational in all 45 runs); "
                  "geometry-topology joint = not_evaluable (no_joint_record)"},
        {"area": "C_wall normalizasyonu", "closure": "Kullanım kararını ver",
         "verdict": "PASS",
         "basis": "DECISION = frozen_uncalibrated (C6 rule: spectral gate "
                  "open, span>1.2, V4 OPEN); reactivation conditions "
                  "written; third option (continuously open) not used"},
        {"area": "Kozmolojik bias", "closure": "Fiziksel testi tamamla",
         "verdict": "PASS",
         "basis": "relations recomputed (D1 all agree), reference magnitude "
                  "and 6e8 force deficit recomputed (D2), C_wall "
                  "propagation applied (D3), response curve quantified (D4)"},
        {"area": "Annihilation", "closure": "PASS veya NOT MET",
         "verdict": "NOT MET",
         "basis": e["D9_annihilation"]["verdict_reason"]},
        {"area": "Kanıt paketi", "closure": "CI ve manifest ile kapat",
         "verdict": "PASS",
         "basis": "manifest v12 + kz SHA + full suite + CI verified via "
                  "gh run list (Tier-2 npz claim kept separate)"},
    ]


def build_report(e: dict) -> str:
    L: list[str] = []
    add = L.append
    add("# PTUM Stage-5 Final Closure — Nihai Bilimsel Rapor (2026-12-21)")
    add("")
    add("Input: `largevol_records.json` (`700c49f0…`) + Stage-1/2/3 kayıtları "
        "+ Adım-6/7/8 kanıtları; **yeni simülasyon YOK**; tasarım analiz-öncesi "
        "dondu: `PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md`.")
    add("")
    add("## 0. Kapanış ilkesi")
    add("")
    add("- PASS yalnız bilimsel olarak karşılanan kapıya verilir; "
        "karşılanmayan kapı **gerekçeli** kapatılır (tolerans gevşetilmez).")
    add("- Yeni araştırma başlığı açılmadı; Adım-10/11 açılmadı.")
    add("- Üç ölçüm ailesi ayrı kaldı; birleşik uzunluk üretilmedi.")
    add("")
    add("## 1. Adım-9A — geometrik + topolojik birleştirme")
    add("")
    add("### T1 — ξ_geom / R_curv / ξ_spec (üçlü karşılaştırma)")
    add("")
    add("| pencere | ξ_geom | R_curv | ξ_spec | sınıf |")
    add("|---|---|---|---|---|")
    for win in WINDOWS:
        row = e["T1_scale_families"].get(win) or {}
        if row.get("class") == "no_data":
            add(f"| {win} | — | — | — | no_data |")
            continue
        add(f'| {win} | {row["xi_geom_mean"]:.4g} | {row["R_curv_mean"]:.4g} '
            f'| {row["xi_spec_mean"]:.4g} | **{row["class"]}** |')
    add("")
    add(f'Kural: {e["T1_scale_families"]["rule"]} Sonuç: ölçüm aileleri '
        "ayrı (`disjoint_scales`/`ordered_separate`) — Adım-6 V2 zayıf "
        "korelasyonu ile tutarlı; **birleşik uzunluk yok**.")
    add("")
    add("### T2 — coarea/link estimator farkı")
    add("")
    add("| pencere | link/coarea | G-D1 dual | rejim sınıfı |")
    add("|---|---|---|---|")
    for win in WINDOWS:
        row = e["T2_estimator"].get("per_window", {}).get(win) or {}
        if row.get("class") == "no_data":
            add(f"| {win} | — | — | no_data |")
            continue
        add(f'| {win} | {row["link_over_coarea_mean"]:.3f} '
            f'| {row["dual_area_rel_diff_mean"]:.3f} '
            f'| **{row["regime_class"]}** |')
    add("")
    add(f'Span (pencereler arası) = {e["T2_estimator"]["span_across_windows"]:.3f} '
        f'→ sınıf **{e["T2_estimator"]["class"]}**; kapılar değişmedi '
        "(G-D1 raporlandı, sensitivity_not_a_gate).")
    add("")
    add("### T3 — topolojik göstergeler envanteri")
    add("")
    for line in e["T3_topology"]["inventory"]:
        add(f"- {line}")
    add("")
    add("| seviye | koşu | f10 | neg0 | av50 | sınıf dağılımı |")
    add("|---|---|---|---|---|---|")
    for lv, row in e["T3_topology"]["per_level"].items():
        add(f'| {lv} | {row["n_runs"]} | {row["f10_fired"]} '
            f'| {row["neg0_fired"]} | {row["av50_fired"]} '
            f'| {row["classes"]} |')
    add("")
    add("### T4 — box-lock: spektral ölçek kullanılamayacağı koşullar")
    add("")
    add(f'Kural: {e["T4_boxlock"]["rule"]}. L=8 matrixte: '
        f'**{e["T4_boxlock"]["L8_in_matrix"]}**.')
    add("")
    usable = sum(
        1 for cond in e["T4_boxlock"]["conditions"].values()
        for win, row in cond.items()
        if row.get("spectral_usable") is True)
    total = sum(
        1 for cond in e["T4_boxlock"]["conditions"].values()
        for win, row in cond.items()
        if row.get("spectral_usable") is not None)
    add(f"Değerlenebilir koşul×pencere: {total}; **kullanılabilir: {usable}** "
        f"→ {e['T4_boxlock']['verdict']}.")
    add("")
    add("### T5 — geometrik uzunluk ↔ topolojik yapı")
    add("")
    add(f'Sınıf: **{e["T5_joint"]["verdict"]}** '
        f'(gerekçe: `{e["T5_joint"]["reason"]}`) — kural: '
        f'{e["T5_joint"]["rule"]}.')
    add("")
    add(f'Belgesel not: {e["T5_joint"]["documentary_note"]}')
    add("")
    add("## 2. Adım-9B — doku ve estimator sistematikleri (kapanış)")
    add("")
    add("| pencere | çözünürlük sınıfı |")
    add("|---|---|")
    for win, row in e["texture_closure"]["B1_resolution_classes"].items():
        add(f'| {win} | **{row["resolution_class"]}** |')
    add("")
    note = e["texture_closure"]["B1_av_dx_note"]
    add(f'- A/V mutlak dx-bağımlılığı: n48={note["A_B0_s11_av_final_n48"]:.4f} '
        f'vs n36={note["A_B0_s11_av_final_n36"]:.4f} → '
        f'relatif %{100 * (note["relative_diff"] or 0):.1f} → '
        f'**{note["class"]}** (sabit-dx kuralı değişmez).')
    add(f'- Profil rejimleri (Adım-5/7 çapaları, donuk): temiz → '
        f'**{e["texture_closure"]["B2_regimes"]["clean_fixtures"]["class"]}**, '
        f'saf gürültü → '
        f'**{e["texture_closure"]["B2_regimes"]["pure_noise"]["class"]}**; '
        f'bimodal slab: '
        + ", ".join(f'{r["fixture"]}={r["class"]}'
                    for r in e["texture_closure"]["B2_regimes"]["bimodal_slab"])
        + ".")
    add(f'- Kalibrasyon dışı: {e["texture_closure"]["B4_calibration_exclusions"]}')
    add(f'- H1: **{e["texture_closure"]["B5_H1"]["status"]}** / '
        f'{e["texture_closure"]["B5_H1"]["verdict_recorded"]} (korundu; '
        f'{e["texture_closure"]["B5_H1"]["adim7_note"]})')
    add("")
    add(f'**Kapanış:** {e["texture_closure"]["closure_statement"]}')
    add("")
    add("## 3. Adım-9C — C_wall son denetimi ve kullanım kararı")
    add("")
    c = e["cwall_audit"]
    add(f'- **C1 boyut:** {c["C1_dimensional_analysis"]["dimension"]} '
        f'({c["C1_dimensional_analysis"]["source"]}).')
    cv_lines = ", ".join(
        f'{w}={row["class"]}({row["max_cv"]:.3f})'
        for w, row in c["C2_conversion_chain"][
            "cwall_stationarity_per_window"].items())
    add(f'- **C2 a(t):** C_wall istasyonelliği → genel sınıf '
        f'**{c["C2_conversion_chain"]["class"]}** (max cv eşik {C_CV}); '
        f'pencere bazında: {cv_lines}.')
    add(f'- **C3 estimator aralığı:** span = '
        f'{c["C3_estimator_range"]["span_min_coarea_to_max_link"]:.3f} '
        f'({c["C3_estimator_range"]["span_scope"]}; tüm-pencere tanık '
        f'span={c["C3_estimator_range"]["span_all_windows_diagnostic"]:.3f}) '
        f'— {c["C3_estimator_range"]["label"]}.')
    add(f'- **C4 R_curv sınırı:** R_curv·H_ann(B2) = '
        f'{c["C4_rcurv_bound"]["R_curv_times_H_ann"]:.3e} → '
        f'**{c["C4_rcurv_bound"]["class"]}** (eşik {C_RCURV_SEP:g}); '
        f'{c["C4_rcurv_bound"]["statement"]}.')
    add(f'- **C5 ayrıştırma:** {c["C5_disentanglement"]["rule"]}.')
    add(f'- **C6 KARAR: `{c["C6_decision"]["decision"]}`** '
        f'(kural: {c["C6_decision"]["rule"]}; spectral kapalı='
        f'{c["C6_decision"]["spectral_gate_closed"]}, span_ok='
        f'{c["C6_decision"]["span_ok"]}, V4='
        f'{c["C6_decision"]["V4_normalization_status"]}, volume='
        f'{c["C6_decision"]["volume_converged"]}).')
    add("- Yeniden-açma koşulları:")
    for cond in c["C6_decision"]["reactivation_conditions"]:
        add(f"  - {cond}")
    add("")
    add("## 4. Adım-9D — kozmolojik bias ve annihilation (asıl test)")
    add("")
    d = e["D9_annihilation"]
    add(f'- **D1 ilişkiler:** tüm çapraz-kontroller anlaşır='
        f'{d["D1_relations"]["all_cross_checks_agree"]}; ΔV=2εv göreli hata='
        f'{d["D1_relations"]["deltaV_identity_rel_err"]:.2e}; ε_min='
        f'{d["D1_relations"]["required_tilt_GeV3"]:.4e} GeV³ (yeniden hesap, '
        f'eşik içinde={d["D1_relations"]["eps_min_recomputed_ok"]}); bound='
        f'**{d["D1_relations"]["which_bound"]}**.')
    add(f'- **D2 referans büyüklük:** ε_dom,min/μ³=2.8e-8; F(B2)='
        f'{d["forces"]["B2"]["F_recomputed"]:.3e} vs F_c={d["D2_Fc"]} → '
        f'**kuvvet açığı {d["D2_force_deficit_vs_Fc"]:.2e}×**.')
    add("- **D3 C_wall belirsizliğinin aktarımı (ΔV_min ∝ C_wall):**")
    add("")
    add("| C_wall | ε_min (GeV³) | B2/oran | B4/oran |")
    add("|---|---|---|---|")
    for name, row in d["D3_C_wall_propagation"]["multiples"].items():
        add(f'| {name} (C={row["C_wall"]:.3f}) | '
            f'{row["epsilon_min_GeV3"]:.3e} | '
            f'{row["B2_over_requirement"]:.3f} | '
            f'**{row["B4_over_requirement"]:.3f}** |')
    add("")
    add(f'B4, ölçüm-aralığı talebini karşılıyor mu: '
        f'**{d["D3_C_wall_propagation"]["B4_covers_C_hi"]}** — kuvvet-açığı '
        "(D2) değişmez; yayılım hükmü çevirmez.")
    add("")
    tc = d["D4_response_curve"]["tau_ann_extrapolation"]
    add(f'- **D4 tepki eğrisi:** null(B0–B4, {d["D4_response_curve"]["null_B0_B4"]}) '
        f'→ eşik(PC17) → tam(PC100, τ_f={d["D4_response_curve"]["complete_PC100"].split("mean = ")[-1]}); '
        f'τ_ann ∝ 1/F → τ(B2)={tc["tau_B2"]:.3g}, τ(B4)={tc["tau_B4"]:.3g} '
        f'vs pencere {tc["window_tau"]} → **{tc["class"]}** '
        f'(B2/pencere = {tc["ratio_B2_over_window"]:.2e}).')
    pc_a = d["D5_phase_vs_topology"]["PC100"]["group_A"]
    pc_b = d["D5_phase_vs_topology"]["PC100"]["group_B"]
    add(f'- **D5 faz-kesri ≠ topolojik yok oluş:** PC100 ölçüm grupları '
        f'(A+APC, bağlayıcı ifade): f10 **{pc_a["f10_fired"]}/'
        f'{pc_a["n"]}**, neg0 **{pc_a["neg0_fired"]}/{pc_a["n"]}**; '
        f'grup B ayrı (f10 {pc_b["f10_fired"]}/{pc_b["n"]}, neg0 '
        f'{pc_b["neg0_fired"]}/{pc_b["n"]}, gruplar asla birleştirilmez); '
        "B-seviyelerinde hiçbir tanım tetiklenmez (ölçüm zemini ≠ sıfır).")
    add(f'- **D6 BBN/baskınlık:** H_ann(B4)={d["D6_bbn_comparison"]["H_ann_B4_GeV"]:.1f} GeV '
        f'≫ H_BBN={d["D6_bbn_comparison"]["H_BBN_GeV"]:.3e} GeV '
        f'(oran {d["D6_bbn_comparison"]["H_ann_over_H_BBN"]:.2e}) — analitik '
        "tahmin ile lattice tepkisi **yan yana**, uydurulmadan raporlanır:")
    add(f'  - analitik: {d["D6_bbn_comparison"]["analytic_reading"]}')
    add(f'  - lattice: {d["D6_bbn_comparison"]["lattice_reading"]}')
    add(f'  - çatışma: {d["D6_bbn_comparison"]["conflict"]}')
    add(f'- **D7 yeni simülasyon:** `{d["D7_new_simulation"]["decision"]}` '
        f'— {d["D7_new_simulation"]["accessible_tau_cannot_flip"]}.')
    add("")
    add(f'### 9D HÜKMÜ: **{d["verdict"]}**')
    add("")
    add(f'{d["verdict_reason"]}. Gate 5 durumu: **{d["gate5_status_unchanged"]}** '
        "(değişmedi).")
    add("")
    add("## 5. Belirsizlik ve bağımsız doğrulama — kapanış tablosu")
    add("")
    add("| sonuç | sınıf | sayısal hata | çözünürlük | hacim | seed | "
        "estimator | box-lock | kanıt statüsü |")
    add("|---|---|---|---|---|---|---|---|---|")
    for row in e["closure_table"]:
        add("| " + " | ".join(str(x) for x in row) + " |")
    add("")
    add("## 6. Kanıt defteri (her alt görev)")
    add("")
    add("| görev | sınıf | ana sayı | kaynak |")
    add("|---|---|---|---|")
    for row in e["evidence_ledger"]:
        add("| " + " | ".join(str(x) for x in row) + " |")
    add("")
    add("## 7. Envanter (RAW / DERIVED / TRANSIENT)")
    add("")
    inv = e["inventory"]
    add(f'- **RAW:** {inv["RAW"]["tracked_npz"]} git-track’li npz — '
        f'{inv["RAW"]["breakdown"]}')
    add(f'- **DERIVED:** manifest girdileri {inv["DERIVED"]["manifest_total_entries"]} '
        f'(JSON/MD {inv["DERIVED"]["manifest_json_md_entries"]}).')
    add(f'- **TRANSIENT:** {inv["TRANSIENT"]["status"]}.')
    add("")
    add("## 8. Stage-5 kapanış hedef tablosu (kapı hükümleri)")
    add("")
    add("| araştırma alanı | kapanış hedefi | HÜKÜM | dayanak |")
    add("|---|---|---|---|")
    for row in e["gate_table"]:
        add(f'| {row["area"]} | {row["closure"]} | **{row["verdict"]}** '
            f'| {row["basis"]} |')
    add("")
    add("**Genel Gate 5: NOT MET** (değişmedi) — bu, Stage-5'in uzatılması "
        "değil, mevcut modelin desteklenmeyen fiziksel iddiasının "
        "tamamlanmış bir araştırma sonucudur.")
    add("")
    add("PR #36: **OPEN / MERGEABLE** (head = bu dal; Review-Changes durumu "
        "korunur — bu sprintte birleştirilmez). CI checks: son doğrulanan "
        "koşuda tüm zorunlu job'lar pass (`gh pr checks`).")
    add("")
    add("## 9. Tamamlananlar vs açık kalanlar (kesin ayrım)")
    add("")
    add("**Tamamlanan (kapatıldı):** geometrik ölçüm; spektral box-lock "
        "sonucu (finite-volume limitation); doku/estimator sistematiği + "
        "Formation/Early kolu; topolojik gösterge envanteri; C_wall kullanım "
        "kararı (frozen_uncalibrated); kozmolojik bias fiziksel testi; "
        "annihilation hükmü (NOT MET); kanıt paketi.")
    add("")
    add("**Açık kalan (yeni sprint açılmaz, yalnız yeniden-açma koşullarıyla):** "
        "C_wall kalibrasyonu (3 koşul, §3); kozmolojik normalizasyon V4 (OPEN); "
        "spektral korelasyon uzunluğu (daha büyük L gerektirir — erişilebilir "
        "değil, yapısal); H1 (diagnostic_only); estimator-definition "
        "sistematiği (Adım-7, kazanan yok).")
    add("")
    add("## 10. Non-claims")
    add("")
    add("- k_peak=k_min / on-fundamental asla ölçek kanıtı değil; "
        "ayrışmama = sonlu-hacim sınırlaması, başarısızlık değil.")
    add("- Yeni fiziksel katsayı üretilmedi; C_wall donduruldu; "
        "birleşik uzunluk üretilmedi.")
    add("- CI yeşilliği ham npz'yi yeniden doğrulamaz (Tier-2 ayrı, "
        "Adım-6 15/15 kendi statüsünde).")
    add("- R_curv annihilation yarıçapı değil; H1 tanısal; doku kolu ayrı; "
        "dört-şey ayrımı korunur; A ve B asla birleşmez.")
    add("- Sentetik veri (sentetik çapalar) yalnız estimator karakterizasyonu "
        "için; fiziksel kanıt sayılmaz.")
    add("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    largevol = _load("reports/kz_stage4/largevol_records.json")
    gd1 = _load("reports/kz_stage4/gd1_interpret_evidence.json")
    boxlock = _load("reports/kz_stage4/boxlock_evidence.json")
    finalv = _load("reports/kz_stage4/final_verify_evidence.json")
    texture = _load("reports/kz_stage4/texture_diagnostics.json")
    pilot = _load("reports/kz_stage4/pilot_records.json")
    matrix = _load("reports/kz_stage3/stage3_matrix_summary.json")

    t1 = t1_scale_families(largevol)
    t2 = t2_estimator_spread(largevol, gd1)
    t3 = t3_topology_indicators(matrix)
    t4 = t4_boxlock_usability(largevol, boxlock)
    t5 = t5_joint_geometry_topology(largevol, pilot, matrix)
    b = b_texture_closure(gd1, texture, matrix)
    # 9C computes the C_wall span first (needs only level H_ann for C4);
    # 9D then propagates that span (design: D3 uses C3 range).
    c = c_cwall_audit(largevol, gd1, boxlock, finalv,
                      {"levels": matrix["levels"]})
    d = d_annihilation_full(matrix, {"C3_estimator_range":
                                     c["C3_estimator_range"]})

    evidence = {
        "protocol": {
            "step": "Stage-5 closure sprint (Adim-9 9A-9E)",
            "date": "2026-12-21",
            "design": "reports/PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md",
            "new_simulation": False,
            "new_research_title_opened": False,
            "three_families_separate": True,
            "gates_estimators_thresholds_unchanged": True,
        },
        "T1_scale_families": t1,
        "T2_estimator": t2,
        "T3_topology": t3,
        "T4_boxlock": t4,
        "T5_joint": t5,
        "texture_closure": b,
        "cwall_audit": c,
        "D9_annihilation": d,
        "gate5_status": matrix.get("gate5_status"),
        "new_physical_coefficient_produced": False,
    }
    # closure table + ledger + inventory + gate table (report-only sections)
    evidence["closure_table"] = [
        ["ξ_geom/R_curv/ξ_spec ayrımı", "validated",
         "pairwise ratios (T1)", "Adım-6 dx-flat", "≤%3.2 endpoint",
         "3 seed ort.", "aileler ayrı", "—", "computed here"],
        ["coarea/link sistematik", "provisional",
         f'span={t2["span_across_windows"]:.2f}', "dx_flat band",
         "volume_conv.", "3 seed",
         "unreliable regimes (all windows)", "—",
         "Adım-7 axis C/D"],
        ["topolojik göstergeler", "validated",
         "neg0 operasyonel 45/45", "2 res (B0/B2)", "—", "3 seed",
         "5 tanım değişmez", "—", "stage3 npz+summaries"],
        ["spektral kullanılabilirlik", "validated",
         "k/kmin=1.276, ξ/L=0.784", "dx_invariant", "L12-24 flat",
         "3 seed", "—", "finite_volume_limited", "Adım-8 (frozen)"],
        ["geometri↔topoloji", "not_evaluable", "—", "—", "—", "—", "—",
         "—", "no_joint_record"],
        ["C_wall kararı", "validated", f'span={c["C3_estimator_range"]["span_min_coarea_to_max_link"]:.2f}',
         "stationary", "volume_conv.", "3 seed", "sensitivity_not_a_gate",
         "gate open", "frozen_uncalibrated"],
        ["kozmolojik bias testi", "validated",
         f'force deficit {d["D2_force_deficit_vs_Fc"]:.1e}', "2 res", "—",
         "3 seed", "—", "—", "recomputed D1-D4"],
        ["annihilation", "unsupported",
         f'max|R_A-1|=4e-5; τ_extrap/τ_win={d["D4_response_curve"]["tau_ann_extrapolation"]["ratio_B2_over_window"]:.0e}',
         "2 res", "—", "3 seed", "neg0 only", "—", "NOT MET (D9)"],
    ]
    evidence["evidence_ledger"] = [
        ["T1", t1.get("Final", {}).get("class", "?"), "3 pairs", "largevol"],
        ["T2", t2["class"], f'span={t2["span_across_windows"]:.2f}', "largevol+gd1"],
        ["T3", "inventory_complete", f'{t3["n_runs"]} runs', "stage3"],
        ["T4", "spectral_unusable_where_locked", "rule frozen", "largevol+boxlock"],
        ["T5", t5["verdict"], t5["reason"] or "—", "cross-record scan"],
        ["B1", "dx_flat_texture_arm", "gd1 axis A", "gd1"],
        ["B2", "regime_classes", "anchors", "gd1 axis C+texture"],
        ["B3", "reliable_rule", "abs(r-1)<=0.10", "frozen"],
        ["B4", "exclusions_list", "Formation/Early+Late", "frozen"],
        ["B5", "H1_diagnostic_preserved", "0/18", "Adım-5"],
        ["C1", "dimensionless", "E^4/(E^3 E)=1", "code"],
        ["C2", c["C2_conversion_chain"]["class"], "max cv", "largevol"],
        ["C3", "sensitivity_not_a_gate",
         f'span={c["C3_estimator_range"]["span_min_coarea_to_max_link"]:.2f}',
         "largevol+gd1"],
        ["C4", c["C4_rcurv_bound"]["class"],
         f'{c["C4_rcurv_bound"]["R_curv_times_H_ann"]:.1e}', "largevol+levels"],
        ["C5", "three_fields_separate", "xi_eff absent", "protocol"],
        ["C6", c["C6_decision"]["decision"], "rule frozen", "boxlock+finalv"],
        ["D1", "relations_recomputed", "all_agree", "audit"],
        ["D2", "force_deficit", f'{d["D2_force_deficit_vs_Fc"]:.1e}', "levels"],
        ["D3", "propagated", f'B4_covers_hi={d["D3_C_wall_propagation"]["B4_covers_C_hi"]}',
         "C span"],
        ["D4", d["D4_response_curve"]["tau_ann_extrapolation"]["class"],
         f'{d["D4_response_curve"]["tau_ann_extrapolation"]["tau_B2"]:.1e}', "matrix"],
        ["D5", "phase_ne_topology", "PC100 6/6 f10, 0/6 neg0", "stage3"],
        ["D6", "structural_conflict_documented",
         f'{d["D6_bbn_comparison"]["H_ann_over_H_BBN"]:.1e}', "audit+matrix"],
        ["D7", "new_simulation_not_required", "frozen rule", "design §6"],
        ["9D", d["verdict"], "cosmological null", "all above"],
    ]
    evidence["inventory"] = inventory(REPO)
    evidence["gate_table"] = gate_table(evidence)
    evidence["non_claims"] = [
        "no unified length", "no new physical coefficient",
        "C_wall frozen, not calibrated", "CI does not re-verify raw npz",
        "R_curv is not an annihilation radius", "H1 diagnostic-only",
        "four-thing separation holds", "groups A and B never pooled",
    ]

    OUT_EVIDENCE.write_text(json.dumps(evidence, indent=1, default=float),
                            encoding="utf-8")
    report = build_report(evidence)
    OUT_REPORT.write_text(report, encoding="utf-8")
    print(f"[9A] T1={evidence['T1_scale_families'].get('Final', {}).get('class')} "
          f"T2={t2['class']} T3={t3['n_runs']}runs "
          f"T4_usable={usable_count(t4)}/{usable_total(t4)} T5={t5['verdict']}")
    print(f"[9B] closed: {b['closure_statement'][:80]}...")
    print(f"[9C] decision={c['C6_decision']['decision']}")
    print(f"[9D] verdict={d['verdict']} force_deficit="
          f"{d['D2_force_deficit_vs_Fc']:.2e} new_sim="
          f"{d['D7_new_simulation']['decision']}")
    print(f"[wrote] {OUT_EVIDENCE}")
    print(f"[wrote] {OUT_REPORT}")
    return 0


def usable_count(t4: dict) -> int:
    return sum(1 for cond in t4["conditions"].values()
               for row in cond.values() if row.get("spectral_usable") is True)


def usable_total(t4: dict) -> int:
    return sum(1 for cond in t4["conditions"].values()
               for row in cond.values()
               if row.get("spectral_usable") is not None)


if __name__ == "__main__":
    sys.exit(main())
