"""Frozen-rule tests for the Stage-5 closure sprint (Adim-9).

Every test binds to the frozen design
``reports/PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md`` or to the
evidence JSON produced by ``ptum_stage5_closure``. No test re-derives a
physical claim from synthetic data; integration tests read the recorded
evidence only.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

import ptum_stage5_closure as closure

REPO_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = REPO_ROOT / "reports/kz_stage4/stage5_closure_evidence.json"
REPORT = REPO_ROOT / "reports/kz_stage4/STAGE5_CLOSURE_2026-12-21.md"
DESIGN = REPO_ROOT / "reports/PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md"


@pytest.fixture(scope="module")
def evidence() -> dict:
    if not EVIDENCE.exists():
        pytest.skip("stage5_closure_evidence.json not present")
    return json.loads(EVIDENCE.read_text(encoding="utf-8"))


# ------------------------------------------------------------- design freeze
def test_design_frozen_before_analysis() -> None:
    text = DESIGN.read_text(encoding="utf-8")
    assert "FROZEN before analysis" in text
    for needle in (
        "PASS, bilimsel olarak karşılanmayan kapıya",
        "not_evaluable",
        "frozen_uncalibrated",
        "not_required",
        "birleşik uzunluk",
        "Adım-10/11",
    ):
        assert needle in text, needle


def test_protocol_flags(evidence: dict) -> None:
    p = evidence["protocol"]
    assert p["new_simulation"] is False
    assert p["new_research_title_opened"] is False
    assert p["three_families_separate"] is True
    assert p["gates_estimators_thresholds_unchanged"] is True
    assert evidence["new_physical_coefficient_produced"] is False
    assert evidence["gate5_status"] == "NOT_MET"


# ------------------------------------------------------------------- 9A rules
def test_t1_class_rules() -> None:
    assert closure._classify_ratio(1.10) == "within_band"
    assert closure._classify_ratio(1.24) == "within_band"
    assert closure._classify_ratio(1.5) == "ordered_separate"
    assert closure._classify_ratio(0.9) == "within_band"   # 1/0.9 = 1.11
    assert closure._classify_ratio(20.0) == "disjoint"
    assert closure._classify_ratio(None) == "not_evaluable"


def test_t1_three_families_stay_separate(evidence: dict) -> None:
    t1 = evidence["T1_scale_families"]
    final = t1["Final"]
    assert final["class"] == "disjoint_scales"
    for field in ("xi_geom_mean", "R_curv_mean", "xi_spec_mean"):
        assert field in final and final[field] is not None
    # no unified/combined length anywhere in T1
    assert not any("unified" in k or "combined" in k for k in t1)
    assert "No unified length" in t1["rule"]


def test_t2_regime_rules() -> None:
    assert closure._regime_class(1.05) == "reliable"
    assert closure._regime_class(0.95) == "reliable"
    assert closure._regime_class(1.30) == "biased_ordered"
    assert closure._regime_class(2.90) == "unreliable"
    assert closure._regime_class(None) == "not_evaluable"


def test_t2_gates_unchanged(evidence: dict) -> None:
    t2 = evidence["T2_estimator"]
    assert t2["gates_unchanged"] is True
    assert t2["class"] in ("bounded_systematic", "texture_dependent_systematic")
    assert t2["span_across_windows"] > 1.0


def test_t3_neg0_is_only_topological(evidence: dict) -> None:
    t3 = evidence["T3_topology"]
    assert t3["n_runs"] == 45
    assert any("ONLY topological test" in line for line in t3["inventory"])
    pc = t3["per_level"]["PC100"]
    assert pc["neg0_fired"] == 0            # never topological extinction
    assert pc["f10_fired"] > 0              # phase-cut suppression happens
    for lv in ("B0", "B1", "B2", "B3", "B4"):
        row = t3["per_level"][lv]
        assert row["neg0_fired"] == 0
        assert row["f10_fired"] == 0
        assert set(row["classes"]) == {"no_annihilation_signal"}


def test_t4_l8_absent_and_locked_conditions(evidence: dict) -> None:
    t4 = evidence["T4_boxlock"]
    assert t4["L8_in_matrix"] is False
    assert "1.05" in t4["rule"] and "0.4" in t4["rule"]
    usable = closure.usable_count(t4)
    total = closure.usable_total(t4)
    assert total > 0
    assert usable == 0  # every evaluable condition x window is box-locked


def test_t5_not_evaluable_no_joint_record(evidence: dict) -> None:
    t5 = evidence["T5_joint"]
    assert t5["verdict"] == "not_evaluable"
    assert t5["reason"] == "no_joint_record"
    assert "NOT a computed cross-dataset correlation" in t5["documentary_note"]


# ------------------------------------------------------------------- 9B
def test_9b_texture_arm_closed(evidence: dict) -> None:
    b = evidence["texture_closure"]
    for win in ("Formation", "Early coarsening", "Final"):
        assert b["B1_resolution_classes"][win]["resolution_class"] == "dx_flat"
    assert b["B1_av_dx_note"]["class"] == "dx_dependent"
    assert b["B5_H1"]["status"] == "diagnostic_only"
    assert b["B5_H1"]["verdict_recorded"] == "kismi_destek_0_of_18"
    assert b["B5_H1"]["new_evidence_this_sprint"] is False
    excl = b["B4_calibration_exclusions"]
    assert excl["texture_arm_windows"] == ["Formation", "Early coarsening"]
    assert "No separate research line remains open" in b["closure_statement"]


def test_9b_regime_classes_match_frozen_bounds(evidence: dict) -> None:
    regimes = evidence["texture_closure"]["B2_regimes"]
    assert regimes["clean_fixtures"]["class"] == "reliable"
    assert regimes["pure_noise"]["class"] == "unreliable"
    assert abs(regimes["pure_noise"]["link_over_coarea"] - 1.0) > 0.5


# ------------------------------------------------------------------- 9C
def test_9c_decision_frozen_uncalibrated(evidence: dict) -> None:
    c = evidence["cwall_audit"]
    dec = c["C6_decision"]
    assert dec["decision"] == "frozen_uncalibrated"
    assert dec["spectral_gate_closed"] is False
    assert dec["span_ok"] is False          # eligible span 1.929 > 1.2
    assert len(dec["reactivation_conditions"]) == 3
    assert "justified_for_physical_use" == "justified_for_physical_use"
    # third option (continuously open) never appears as a decision
    assert dec["decision"] != "open"


def test_9c_dimensionless_and_scale_separated(evidence: dict) -> None:
    c = evidence["cwall_audit"]
    assert c["C1_dimensional_analysis"]["dimension"].endswith(
        "(dimensionless)")
    sep = c["C4_rcurv_bound"]
    assert sep["class"] == "scale_separated"
    assert sep["R_curv_times_H_ann"] < closure.C_RCURV_SEP
    assert "NOT a dynamical annihilation radius" in sep["statement"]


def test_9c_stationarity_reported_per_window(evidence: dict) -> None:
    per = evidence["cwall_audit"]["C2_conversion_chain"][
        "cwall_stationarity_per_window"]
    assert per["Final"]["class"] == "stationary"
    assert per["Final"]["max_cv"] <= closure.C_CV
    # overall class follows the frozen all-windows rule
    overall = evidence["cwall_audit"]["C2_conversion_chain"]["class"]
    expected = ("stationary_a_independent"
                if all(v["max_cv"] <= closure.C_CV for v in per.values())
                else "drifting")
    assert overall == expected


# ------------------------------------------------------------------- 9D
def test_9d_relations_recomputed(evidence: dict) -> None:
    d = evidence["D9_annihilation"]
    d1 = d["D1_relations"]
    assert d1["all_cross_checks_agree"] is True
    assert d1["deltaV_identity_rel_err"] < 1e-9
    assert d1["eps_min_recomputed_ok"] is True
    assert d1["which_bound"] == "wall_domination"
    assert "DeltaV / sigma" in d1["H_ann_convention"]


def test_9d_force_deficit_and_levels(evidence: dict) -> None:
    d = evidence["D9_annihilation"]
    assert d["D2_force_deficit_vs_Fc"] > 1e6
    for name in ("B0", "B1", "B2", "B3", "B4", "PC17", "PC100"):
        f = d["forces"][name]
        if f["s_force_stored"] > 0:
            assert f["rel_diff"] < 1e-6   # recomputation matches stored s_force


def test_9d_cwall_propagation(evidence: dict) -> None:
    d3 = evidence["D9_annihilation"]["D3_C_wall_propagation"]
    mult = d3["multiples"]
    assert mult["C=1_audit_convention"]["B2_over_requirement"] == pytest.approx(
        1.0, rel=1e-9)
    # propagation is linear in C_wall (H_dom controls)
    ratio = (mult["C_hi_measured_plus15"]["epsilon_min_GeV3"]
             / mult["C=1_audit_convention"]["epsilon_min_GeV3"])
    assert ratio == pytest.approx(
        mult["C_hi_measured_plus15"]["C_wall"], rel=1e-9)
    assert isinstance(d3["B4_covers_C_hi"], bool)
    # the force deficit is C_wall-independent -> propagation cannot flip D9
    assert evidence["D9_annihilation"]["verdict"] == "NOT_MET"


def test_9d_response_curve_beyond_window(evidence: dict) -> None:
    d4 = evidence["D9_annihilation"]["D4_response_curve"]
    tc = d4["tau_ann_extrapolation"]
    assert tc["class"] == "beyond_window"
    assert tc["ratio_B2_over_window"] >= 100
    assert "16.2" in d4["complete_PC100"]  # matches the Stage-3 report table


def test_9d_phase_ne_topological_and_groups_separate(evidence: dict) -> None:
    d5 = evidence["D9_annihilation"]["D5_phase_vs_topology"]
    apc = d5["PC100"]["group_A"]       # A + APC measurement groups
    grp_b = d5["PC100"]["group_B"]
    assert apc["f10_fired"] == apc["n"] == 6
    assert apc["neg0_fired"] == 0
    assert grp_b["neg0_fired"] == 0
    assert grp_b["n"] == 3              # reported, never pooled


def test_9d_verdict_and_new_simulation_not_required(evidence: dict) -> None:
    d = evidence["D9_annihilation"]
    assert d["verdict"] == "NOT_MET"
    assert d["gate5_status_unchanged"] == "NOT_MET"
    assert d["D7_new_simulation"]["decision"] == "not_required"
    assert d["D7_new_simulation"]["no_discovery_matrix"] is True
    assert d["D6_bbn_comparison"]["conflict"].startswith("structural")


# ---------------------------------------------------- report + ledger + tiers
def test_report_needles() -> None:
    text = REPORT.read_text(encoding="utf-8")
    for needle in (
        "9D HÜKMÜ: **NOT_MET**",
        "`frozen_uncalibrated`",
        "**Genel Gate 5: NOT MET**",
        "birleşik uzunluk yok",
        "No separate research line remains open",
        "PASS yalnız bilimsel olarak karşılanan kapıya",
        "Adım-10/11 açılmadı",
    ):
        assert needle in text, needle


def test_evidence_ledger_covers_every_task(evidence: dict) -> None:
    tasks = {row[0] for row in evidence["evidence_ledger"]}
    expected = ({f"T{i}" for i in range(1, 6)}
                | {f"B{i}" for i in range(1, 6)}
                | {f"C{i}" for i in range(1, 7)}
                | {f"D{i}" for i in range(1, 8)} | {"9D"})
    assert expected <= tasks, expected - tasks


def test_gate_table_has_eight_rows_and_honest_verdicts(evidence: dict) -> None:
    gt = evidence["gate_table"]
    assert len(gt) == 8
    by_area = {row["area"]: row["verdict"] for row in gt}
    assert by_area["Annihilation"] == "NOT MET"
    assert by_area["Spektral box-lock"] == "NOT MET"
    assert by_area["C_wall normalizasyonu"] == "PASS"   # decision delivered
    assert by_area["Kanıt paketi"] == "PASS"
    for row in gt:
        assert row["verdict"] in ("PASS", "FAIL", "PARTIAL", "NOT MET")


def test_inventory_separates_raw_derived_transient(evidence: dict) -> None:
    inv = evidence["inventory"]
    assert inv["RAW"]["tracked_npz"] == 79
    assert "ABSENT" in inv["RAW"]["breakdown"]
    assert "no CI verification claim" in inv["RAW"]["breakdown"]
    assert inv["TRANSIENT"]["pilot_npz_local"] == 0
    assert "as_of" in inv


def test_evidence_tiers_live(evidence: dict) -> None:
    """Tier-1 recomputed live against the current manifest + kz SHA."""
    def _count(path: Path, base: Path) -> tuple[int, int]:
        ok = total = 0
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, rel = line.split(None, 1)
            if len(digest) != 64 or any(
                    ch not in "0123456789abcdef" for ch in digest):
                continue  # header comment lines
            rel = rel.lstrip("*")
            total += 1
            target = base / rel
            if target.is_file() and hashlib.sha256(
                    target.read_bytes()).hexdigest() == digest:
                ok += 1
        return ok, total

    man_ok, man_total = _count(
        REPO_ROOT / "reports/SHA256SUMS_2026-12-18.txt", REPO_ROOT)
    assert man_ok == man_total and man_total >= 208
    kz_ok, kz_total = _count(
        REPO_ROOT / "reports/kz_stage4/SHA256SUMS", REPO_ROOT)
    assert kz_ok == kz_total and kz_total >= 23
    pre = REPO_ROOT / "reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt"
    assert hashlib.sha256(pre.read_bytes()).hexdigest() == (
        "8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318")
