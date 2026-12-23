"""Adım-7 G-D1 interpretation — tests.

Pure-function coverage of the frozen classification rules (design §1) plus
a records-only integration run. The integration is CI-safe BY CONSTRUCTION:
it never requires the local-only pilot_npz archives (Tier 2 surfaces the
Adım-6 committed 15/15 record instead). See
reports/PTUM_STAGE4_GD1_INTERPRETATION_DESIGN_2026-12-21.md.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ptum_stage4_gd1_interpret import (
    CLEAN_BIAS_MIN,
    DX_CLOSING_MAX,
    NON_CLAIMS,
    ORDER_CONCORDANT_MIN,
    TEX_COUPLED_MIN,
    TEX_N_MIN,
    axis_d_cwall_impact,
    build_report,
    classify_dx,
    classify_ordering,
    classify_texture,
    rung_of,
    verify,
)

RECORDS = Path("reports/kz_stage4/largevol_records.json")
REPO_ROOT = Path(__file__).resolve().parent.parent


# --- frozen classification rules -------------------------------------------

def test_classify_dx_rules() -> None:
    assert classify_dx(2.0, 1.0) == "dx_closing"      # r = 0.5 boundary
    assert classify_dx(2.0, 0.4) == "dx_closing"
    assert classify_dx(1.0, 1.5) == "dx_flat"
    assert classify_dx(1.0, 1.99) == "dx_flat"
    assert classify_dx(1.0, 3.0) == "dx_growing"
    assert classify_dx(None, 1.0) == "not_evaluable"
    assert classify_dx(1.0, None) == "not_evaluable"
    assert classify_dx(0.0, 1.0) == "not_evaluable"


def test_classify_texture_rules() -> None:
    assert classify_texture([0.80], 27) == "texture_coupled"
    assert classify_texture([-0.75], 27) == "texture_coupled"  # |ρ|
    assert classify_texture([0.50], 27) == "weak"
    assert classify_texture([TEX_COUPLED_MIN - 0.01], 27) == "weak"
    assert classify_texture([0.20], 27) == "not_texture_coupled"
    assert classify_texture([0.90], TEX_N_MIN - 1) == "not_evaluable"
    assert classify_texture([None], 27) == "not_evaluable"


def test_classify_ordering_rules() -> None:
    assert classify_ordering(ORDER_CONCORDANT_MIN, 15) == \
        "ordering_concordant"
    assert classify_ordering(ORDER_CONCORDANT_MIN - 1, 15) == \
        "ordering_not_concordant"
    assert classify_ordering(0, 0) == "not_evaluable"


def test_rung_of() -> None:
    assert rung_of("s13_vol_L24N48") == "vol_L24N48"
    assert rung_of("s11_res_L16N64") == "res_L16N64"


# --- Axis D: per-frame twin identity (synthetic, no npz) -------------------

def _synth_runs(gap_factor: float) -> dict:
    """One rung, three seeds, Final window: link = gap_factor × coarea."""
    runs: dict = {}
    for seed in (11, 12, 13):
        runs[f"s{seed}_vol_L16N32"] = {
            "windows": {
                "Final": {"validity": "valid", "frame_indices": [0, 1],
                          "C_wall_mean": 4.0},
            },
            "series": {
                "area_density_over_mu": [0.1, 0.2],
                "area_density_link_over_mu": [0.1 * gap_factor,
                                              0.2 * gap_factor],
                "C_wall": [4.0, 4.0],
            },
        }
    return runs


def test_axis_d_identity_link_twin() -> None:
    out = axis_d_cwall_impact(_synth_runs(gap_factor=2.0))
    row = out["per_window"]["Final"]["per_rung"]["vol_L16N32"]
    assert row["C_wall_coarea"] == pytest.approx(4.0)
    assert row["C_wall_link"] == pytest.approx(8.0)   # H cancels exactly
    assert row["link_over_coarea"] == pytest.approx(2.0)
    assert row["rel_gap"] == pytest.approx(1.0)
    # counterfactual labeled, never a gate
    cf = out["per_window"]["Final"]["counterfactual_link_based"]
    assert cf["label"] == "sensitivity_not_a_gate"
    assert out["gates_unchanged"] is True


def test_axis_d_missing_seed_is_none() -> None:
    runs = _synth_runs(gap_factor=2.0)
    del runs["s13_vol_L16N32"]           # incomplete seed set
    out = axis_d_cwall_impact(runs)
    assert out["per_window"]["Final"]["per_rung"]["vol_L16N32"] is None


# --- integration against committed records (npz-free by design) ------------

@pytest.fixture(scope="module")
def real_evidence() -> dict:
    if not RECORDS.exists():
        pytest.skip("largevol_records.json not present")
    return verify((REPO_ROOT / RECORDS).resolve(), REPO_ROOT)


def test_axis_a_mirror_exact(real_evidence: dict) -> None:
    a = real_evidence["axis_A_resolution"]
    assert a["consistency_max_abs_delta"] == 0.0
    for row in a["per_window"].values():
        for check in a["consistency_vs_stored_band_by_rung"].values():
            assert check["abs_delta"] in (0.0, None)
        assert row["classification"] in (
            "dx_closing", "dx_flat", "dx_growing", "no_data",
            "not_evaluable")


def test_axis_b_fixed_resolution_cells(real_evidence: dict) -> None:
    b = real_evidence["axis_B_texture"]
    assert b["n_cells"] == 27              # 9 dx=0.5 runs × 3 windows
    assert b["classification"] in (
        "texture_coupled", "weak", "not_texture_coupled",
        "not_evaluable")
    assert b["ordering"]["evaluated"] <= 15


def test_axis_c_reused_not_rerun(real_evidence: dict) -> None:
    c = real_evidence["axis_C_profile_response"]
    assert c["reused_not_rerun"] is True
    assert set(c["source"]) == {"estimator_diag_evidence_sha256",
                                "geometry_evidence_sha256"}
    assert isinstance(c["clean_profile_bias"]["present"], bool)
    assert CLEAN_BIAS_MIN == 0.10          # frozen, not tuned


def test_axis_e_frozen_signatures(real_evidence: dict) -> None:
    e = real_evidence["axis_E_separation_matrix"]
    verdicts = {r["hypothesis"]: r["verdict"] for r in e["rows"]}
    assert set(verdicts) == {"H_res", "H_tex", "H_def"}
    for verdict in verdicts.values():
        assert verdict in ("supported", "weak", "unsupported",
                           "not_evaluable")
    # committed data is frozen — record the observed separation
    assert verdicts == {"H_res": "unsupported", "H_tex": "supported",
                        "H_def": "unsupported"}


def test_evidence_tiers(real_evidence: dict) -> None:
    tiers = real_evidence["evidence_tiers"]
    t1 = tiers["tier1_committed_integrity"]
    assert t1["kz_sha256sums"]["ok"] == t1["kz_sha256sums"]["total"]
    assert t1["manifest"]["ok"] == t1["manifest"]["total"]
    assert t1["manifest"]["total"] >= 198
    assert t1["pre_loss_unchanged"] is True
    t2 = tiers["tier2_local_raw_npz"]
    # the 15/15 local SHA claim keeps its OWN status (Adım-6 record)
    assert t2["adim6_recorded_sha256_ok"] == 15
    assert t2["adim6_recorded_total"] == 15
    assert t2["status"] in ("verified_local", "absent_local_only",
                            "partial_local")
    assert "does NOT re-verify raw npz" in t2["note"]


def test_standing_non_claims(real_evidence: dict) -> None:
    assert real_evidence["gate5"] == "NOT_MET"
    assert real_evidence["protocol"]["new_simulations"] is False
    assert real_evidence["protocol"]["estimators_changed"] is False
    assert real_evidence["protocol"]["gates_changed"] is False
    assert real_evidence["winner_declared_between_estimators"] is False
    assert real_evidence["new_physical_coefficient_produced"] is False
    assert real_evidence["non_claims"] == list(NON_CLAIMS)
    blob = " ".join(NON_CLAIMS).lower()
    for keyword in ("zero-forcing", "winner", "ci success",
                    "annihilation", "gate 5 = not met"):
        assert keyword in blob


def test_report_carries_bindings(real_evidence: dict) -> None:
    text = build_report(real_evidence)
    final_cls = real_evidence["axis_A_resolution"]["per_window"]["Final"][
        "classification"]
    for needle in ("Gate 5 = NOT MET", "sensitivity_not_a_gate",
                   "does NOT re-verify raw npz", "no winner",
                   "texture-activated", "no new simulation matrix",
                   final_cls):
        assert needle in text
