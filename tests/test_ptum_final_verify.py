"""Adım-6 Final-window geometric verification — tests.

Pure-function coverage of the verification math (ladders, correlations,
frozen classification precedence, status labels, non-claims) plus a light
integration run against the COMMITTED Adım-5 records (read-only, no
simulations — ~1–3 s). See
reports/PTUM_STAGE4_FINAL_WINDOW_VERIFICATION_DESIGN_2026-12-20.md
(frozen before analysis).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ptum_stage4_final_verify import (
    CANDIDATE_STATUS,
    NON_CLAIMS,
    TEXTURE_ARM_STATUS,
    UNCLASSIFIED_STATUS,
    WINDOW_CLASS,
    _endpoint,
    _rank,
    build_report,
    classify_quantity,
    pearson,
    seed_mean_ladder,
    spearman,
    verify,
    v5_coefficient_distribution,
    window_series_mean,
)
from ptum_stage4_largevol_pilot import WINDOW_NAMES
from ptum_stage4_pilot import SEEDS, run_label

RECORDS = Path("reports/kz_stage4/largevol_records.json")
REPO_ROOT = Path(__file__).resolve().parent.parent


# --- synthetic helpers ------------------------------------------------------

def _synth_runs(missing: set[tuple[int, str]] | None = None) -> dict:
    """Minimal runs dict: 3 seeds × one rung × four windows."""
    missing = missing or set()
    runs: dict = {}
    for seed in SEEDS:
        windows: dict = {}
        for window in WINDOW_NAMES:
            if (seed, window) in missing:
                windows[window] = {"validity": "null", "C_wall_mean": None}
                continue
            base = 4.0 + 0.1 * seed
            windows[window] = {
                "validity": "valid",
                "C_wall_mean": base,
                "area_coarea_mean": base / 4.0,
                "area_link_mean": base / 2.0,
                "dual_area_rel_diff": 1.0,
                "xi_spec_mean": 12.0,
                "k_peak_mean": 0.5,
                "box_locked_spectral_frac": 0.0,
                "box_locked_curvature_frac": 0.0,
                "curvature_below_resolution_frac": 0.0,
                "xi_geom_mean": 0.02,
                "frame_indices": [0, 1, 2],
            }
        runs[run_label(seed, "vol_L12N24")] = {
            "windows": windows,
            "series": {"R_curv_over_mu": [1.0, None, 3.0]},
        }
    return runs


# --- V-ladder / series helpers ---------------------------------------------

def test_seed_mean_ladder_complete_case() -> None:
    runs = _synth_runs(missing={(13, "Final")})
    ladder = seed_mean_ladder(runs, "Final", "C_wall_mean",
                              ("vol_L12N24",))
    # seed 13 missing → complete-case ⇒ None (never a mixed seed set)
    assert ladder == [None]
    ladder_ok = seed_mean_ladder(runs, "Formation", "C_wall_mean",
                                 ("vol_L12N24",))
    # base = 4.0 + 0.1*seed → 5.1, 5.2, 5.3
    assert ladder_ok[0] == pytest.approx((5.1 + 5.2 + 5.3) / 3.0)


def test_window_series_mean_skips_none() -> None:
    runs = _synth_runs()
    value = window_series_mean(runs[run_label(11, "vol_L12N24")],
                               "Final", "R_curv_over_mu")
    assert value == pytest.approx(2.0)  # (1.0 + 3.0) / 2


def test_endpoint_none_safe() -> None:
    assert _endpoint([None, 1.0, 2.0]) is None
    assert _endpoint([1.0, 1.5, None]) is None
    # endpoint uses only the ends (middle rung may be incomplete):
    # rel = |last − first| / |first|
    assert _endpoint([2.0, None, 3.0]) == pytest.approx(0.5)
    assert _endpoint([2.0, 2.5, 3.0]) == pytest.approx(0.5)


# --- correlations -----------------------------------------------------------

def test_rank_average_ties() -> None:
    assert _rank([10.0, 20.0, 20.0, 30.0]) == [1.0, 2.5, 2.5, 4.0]


def test_spearman_direction() -> None:
    x = [1.0, 2.0, 3.0, 4.0]
    assert spearman(x, x) == pytest.approx(1.0)
    assert spearman(x, list(reversed(x))) == pytest.approx(-1.0)
    assert pearson(x, x) == pytest.approx(1.0)
    assert spearman(x, x[:3]) is None  # length mismatch → None


# --- frozen classification precedence --------------------------------------

def test_classify_precedence() -> None:
    # no_data beats everything (Late coarsening is the no-frame window)
    assert classify_quantity(
        "Late coarsening", xi_over_L=5.0, spectral_frac=1.0,
        curvature_frac=1.0, below_res_frac=1.0, volume_endpoint_rel=0.0,
        resolution_step=0.0, resolution_evaluable=True) == "no_data"
    # texture_arm beats box signals (Formation/Early stay texture arm)
    assert classify_quantity(
        "Formation", xi_over_L=5.0, spectral_frac=1.0, curvature_frac=1.0,
        below_res_frac=0.0, volume_endpoint_rel=0.0, resolution_step=0.0,
        resolution_evaluable=True) == "texture_arm"
    # unresolved before box_locked
    assert classify_quantity(
        "Final", xi_over_L=None, spectral_frac=None, curvature_frac=None,
        below_res_frac=0.6, volume_endpoint_rel=0.0, resolution_step=0.0,
        resolution_evaluable=True) == "unresolved"
    # box_locked before volume_converged
    assert classify_quantity(
        "Final", xi_over_L=0.9, spectral_frac=0.9, curvature_frac=None,
        below_res_frac=0.0, volume_endpoint_rel=0.0, resolution_step=0.0,
        resolution_evaluable=True) == "box_locked"
    # volume_converged when the endpoint passes
    assert classify_quantity(
        "Final", xi_over_L=None, spectral_frac=0.0, curvature_frac=0.0,
        below_res_frac=0.0, volume_endpoint_rel=0.10, resolution_step=0.0,
        resolution_evaluable=True) == "volume_converged"
    # resolution_open when the resolution step fails
    assert classify_quantity(
        "Final", xi_over_L=None, spectral_frac=0.0, curvature_frac=0.0,
        below_res_frac=0.0, volume_endpoint_rel=0.30, resolution_step=0.20,
        resolution_evaluable=True) == "resolution_open"
    # not evaluable resolution ⇒ resolution_open (design rule)
    assert classify_quantity(
        "Final", xi_over_L=None, spectral_frac=0.0, curvature_frac=0.0,
        below_res_frac=0.0, volume_endpoint_rel=None, resolution_step=None,
        resolution_evaluable=False) == "resolution_open"


# --- V5 status labels -------------------------------------------------------

def test_v5_status_labels() -> None:
    out = v5_coefficient_distribution(_synth_runs())
    assert out["Final"]["status"] == CANDIDATE_STATUS
    assert out["Formation"]["status"] == TEXTURE_ARM_STATUS
    assert out["Early coarsening"]["status"] == TEXTURE_ARM_STATUS
    assert out["Late coarsening"]["status"] == UNCLASSIFIED_STATUS
    for window in WINDOW_NAMES:
        for metric in ("C_wall_mean", "xi_geom_mean"):
            assert out[window]["metrics"][metric]["status"] == \
                out[window]["status"]


# --- non-claims -------------------------------------------------------------

def test_non_claims_cover_user_decisions() -> None:
    assert len(NON_CLAIMS) == 5
    blob = " ".join(NON_CLAIMS).lower()
    for keyword in ("annihilation", "distribution", "candidate",
                    "diagnostic", "gate 5 = not met"):
        assert keyword in blob


# --- integration against the committed records (read-only) ------------------

@pytest.fixture(scope="module")
def real_evidence() -> dict:
    if not RECORDS.exists():
        pytest.skip("largevol_records.json not present")
    return verify((REPO_ROOT / RECORDS).resolve(), REPO_ROOT)


def test_v1_mirror_exact_vs_stored_gates(real_evidence: dict) -> None:
    assert real_evidence["consistency"]["V1_ok"] is True
    v1 = real_evidence["V1_coarea_link_separate"]
    assert v1["global"]["abs_delta"] == 0.0
    for row in v1["per_window"].values():
        delta = row["consistency_vs_stored"]["abs_delta"]
        assert delta in (0.0, None)


def test_v4_internal_consistency(real_evidence: dict) -> None:
    v4 = real_evidence["V4_cwall_normalization"]
    assert len(v4["npz_checks"]) == 15
    ok = [c for c in v4["npz_checks"] if c.get("ok")]
    missing = [c for c in v4["npz_checks"]
               if c.get("reason") == "npz_missing_local_only"]
    if missing:
        # CI-like checkout: archives are LOCAL ONLY (gitignored) — recorded
        # as missing, never crashed; full internal checks need the archives.
        assert not ok, "partial npz presence must not mix with missing"
        assert all(c.get("reason") == "npz_missing_local_only"
                   for c in missing)
        assert v4["internal_consistency"]["n_cwall"] == 0
    else:
        assert real_evidence["consistency"]["V4_ok"] is True
        assert len(ok) == 15
        assert v4["internal_consistency"]["max_rel_cwall_recompute"] <= 1e-12
    assert "OPEN" in v4["cosmological_normalization"]


def test_final_classification(real_evidence: dict) -> None:
    cls = real_evidence["V3_box_lock_separation"]["classification"]
    assert cls["Final"]["xi_spec"] == "box_locked"
    for quantity in ("C_wall", "xi_geom", "R_curv",
                     "area_coarea", "area_link"):
        assert cls["Final"][quantity] == "volume_converged"
    assert all(cls["Formation"][q] == "texture_arm"
               for q in cls["Formation"])
    assert all(cls["Late coarsening"][q] == "no_data"
               for q in cls["Late coarsening"])


def test_no_new_coefficient_and_gate5(real_evidence: dict) -> None:
    assert real_evidence["gate5"] == "NOT_MET"
    assert real_evidence["estimator_gates_closed"] is False
    assert real_evidence["new_physical_coefficient_produced"] is False
    assert real_evidence["protocol"]["new_simulations"] is False
    final = real_evidence["V5_coefficient_distribution"]["Final"]
    assert final["status"] == CANDIDATE_STATUS
    for metric in ("C_wall_mean", "xi_geom_mean"):
        for stats in final["metrics"][metric]["per_rung"].values():
            assert stats["n"] == 3  # descriptive n=3, no pooling claims


def test_report_carries_non_claims(real_evidence: dict) -> None:
    text = build_report(real_evidence)
    assert "Gate 5 = NOT MET" in text
    assert "candidate_not_calibrated" in text
    assert "NOT assumed" in text
    assert "no new simulations" in text
    assert "texture research arm" in text


def test_window_classes_frozen() -> None:
    assert WINDOW_CLASS["Final"] == "CANDIDATE_VERIFICATION"
    assert WINDOW_CLASS["Formation"] == "TEXTURE_ARM"
    assert WINDOW_CLASS["Early coarsening"] == "TEXTURE_ARM"
    assert WINDOW_CLASS["Late coarsening"] == "NOT_IN_USER_CLASS_TABLE"
