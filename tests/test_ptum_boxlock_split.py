"""Adım-8 box-lock / finite-volume split — tests.

Pure-function coverage of the frozen decision rules (design §2) plus a
records-only integration run (npz-free by construction — CI-safe). See
reports/PTUM_STAGE4_BOXLOCK_SPLIT_DESIGN_2026-12-21.md.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ptum_stage4_boxlock_split import (
    NON_CLAIMS,
    SEPARATING_MIN_RATIO,
    TRACKS_MAX_RATIO,
    XI_BOX_MAX_RATIO,
    XI_PHYSICAL_MAX,
    build_report,
    classify_kpeak,
    classify_spectral,
    classify_xi_over_l,
    verify,
)

RECORDS = Path("reports/kz_stage4/largevol_records.json")
REPO_ROOT = Path(__file__).resolve().parent.parent


# --- frozen classification rules -------------------------------------------

def test_classify_kpeak_rules() -> None:
    # constant across volumes → tracks the box (never scaling evidence)
    assert classify_kpeak([1.276, 1.276, 1.276]) == "tracks_fundamental"
    assert classify_kpeak([1.0, 1.1, 1.2]) == "tracks_fundamental"
    # physical signature: ratio doubles with L (ratio ∝ L)
    assert classify_kpeak([1.0, 1.5, 2.0]) == "separating"
    assert classify_kpeak([1.0, 1.4, SEPARATING_MIN_RATIO]) == \
        "separating"
    # in between → inconclusive (NOT failure language)
    assert classify_kpeak([1.0, 1.4, 1.6]) == "inconclusive"
    assert classify_kpeak([None, 1.3, 1.4]) == "not_evaluable"
    assert classify_kpeak([1.3, 1.4, None]) == "not_evaluable"
    # boundary constants are frozen
    assert TRACKS_MAX_RATIO == 1.25


def test_classify_xi_over_l_rules() -> None:
    # flat ratio → ξ grows with the box (box-scaled)
    assert classify_xi_over_l([0.784, 0.784, 0.784]) == "box_scaled"
    assert classify_xi_over_l([0.5, 0.55, 0.6]) == "box_scaled"
    # ~1/L falloff → physical (exact constancy of ξ gives 0.5 at L24/L12)
    assert classify_xi_over_l([0.784, 0.588, 0.392]) == "physical"
    # in between → inconclusive (max/min > 1.25 but L24 > 0.75×L12)
    assert classify_xi_over_l([0.9, 0.75, 0.68]) == "inconclusive"
    assert classify_xi_over_l([None, 0.7, 0.7]) == "not_evaluable"
    assert XI_BOX_MAX_RATIO == 1.25
    assert XI_PHYSICAL_MAX == 0.75


def test_classify_spectral_matrix() -> None:
    assert classify_spectral("tracks_fundamental", "box_scaled") == \
        "finite_volume_limited"
    assert classify_spectral("separating", "physical") == \
        "physical_scale_established"
    assert classify_spectral("tracks_fundamental", "physical") == "mixed"
    assert classify_spectral("inconclusive", "box_scaled") == "mixed"
    assert classify_spectral("not_evaluable", "box_scaled") == \
        "not_evaluable"
    assert classify_spectral("tracks_fundamental", "not_evaluable") == \
        "not_evaluable"


# --- integration against committed records (npz-free by design) ------------

@pytest.fixture(scope="module")
def real_evidence() -> dict:
    if not RECORDS.exists():
        pytest.skip("largevol_records.json not present")
    return verify((REPO_ROOT / RECORDS).resolve(), REPO_ROOT)


def test_final_spectral_finite_volume_limited(real_evidence: dict) -> None:
    a1 = real_evidence["axis_A1_kpeak_vs_kmin"]["per_window"]["Final"]
    a2 = real_evidence["axis_A2_xi_over_L"]["per_window"]["Final"]
    assert a1["classification"] == "tracks_fundamental"
    assert a2["classification"] == "box_scaled"
    # k_peak/k_min constant across L=12→24 (observed: 1.276 each)
    ratios = list(a1["k_peak_over_kmin_by_volume"].values())
    assert max(ratios) / min(ratios) == pytest.approx(1.0, abs=1e-6)
    # lock comes from the ξ>0.4·L branch, NOT the k-branch
    for rung, branch in a1["branch_attribution"].items():
        assert branch == "xi_branch", rung
    assert a1["locked_all_volumes"] is True
    assert a2["classification"] == "box_scaled"


def test_l8_excluded_everywhere(real_evidence: dict) -> None:
    p = real_evidence["protocol"]
    assert p["l8_excluded"] is True
    assert p["volume_ladder"] == ["vol_L12N24", "vol_L16N32",
                                  "vol_L24N48"]
    for axis in ("axis_A1_kpeak_vs_kmin", "axis_A2_xi_over_L",
                 "axis_A3_geometric_side"):
        blob = json_dumps(real_evidence[axis])
        assert "_L8N" not in blob   # no L=8 rung anywhere


def json_dumps(obj: object) -> str:
    import json
    return json.dumps(obj)


def test_geometric_side_and_continuity(real_evidence: dict) -> None:
    a3 = real_evidence["axis_A3_geometric_side"]
    final = a3["per_window"]["Final"]
    assert final["volume_class"] == "volume_converged"
    assert final["curvature_unlocked"] is True
    cont = a3["continuity_vs_adim6"]
    assert cont["available"] is True
    assert cont["max_abs_delta"] == 0.0   # SHA-style continuity vs Adım-6


def test_kpeak_dx_invariance(real_evidence: dict) -> None:
    dx = real_evidence["axis_A1_kpeak_vs_kmin"]["per_window"]["Final"][
        "k_peak_dx_invariance"]
    assert dx["classification"] == "dx_invariant"
    assert dx["max_rel_dev"] is not None
    assert dx["max_rel_dev"] <= 0.01


def test_verdict_and_answer(real_evidence: dict) -> None:
    a4 = real_evidence["axis_A4_verdict"]
    assert a4["spectral_by_window"]["Final"] == "finite_volume_limited"
    assert a4["spectral_by_window"]["Late coarsening"] == "no_data"
    assert a4["geometric_final"]["established"] is True
    answer = a4["research_question_answer"]
    assert "established at fixed physical scale" in answer
    assert "finite-volume limitation" in answer


def test_standing_non_claims(real_evidence: dict) -> None:
    assert real_evidence["gate5"] == "NOT_MET"
    assert real_evidence["protocol"]["new_simulations"] is False
    assert real_evidence["new_physical_coefficient_produced"] is False
    assert real_evidence["cwall_calibrated_for_cosmology"] is False
    assert real_evidence["non_claims"] == list(NON_CLAIMS)
    blob = " ".join(NON_CLAIMS).lower()
    for keyword in ("never scaling evidence", "finite-volume limitation",
                    "never a failure", "uncalibrated", "gate 5 = not met"):
        assert keyword in blob


def test_evidence_tiers(real_evidence: dict) -> None:
    tiers = real_evidence["evidence_tiers"]
    t1 = tiers["tier1_committed_integrity"]
    assert t1["kz_sha256sums"]["ok"] == t1["kz_sha256sums"]["total"]
    assert t1["manifest"]["ok"] == t1["manifest"]["total"]
    assert t1["pre_loss_unchanged"] is True
    t2 = tiers["tier2_local_raw_npz"]
    assert t2["adim6_recorded_sha256_ok"] == 15   # Tier-2 status kept
    assert "does NOT re-verify raw npz" in t2["note"]


def test_report_carries_bindings(real_evidence: dict) -> None:
    text = build_report(real_evidence)
    for needle in ("NEVER scaling evidence", "finite-volume limitation",
                   "NOT a failure", "Gate 5 = NOT MET", "L=8",
                   "tracks_fundamental", "volume_converged"):
        assert needle in text
