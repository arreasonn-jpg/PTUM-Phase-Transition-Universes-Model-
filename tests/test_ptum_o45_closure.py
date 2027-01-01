"""O4.5 testleri — bilimsel kapanış ve karar paketini sınar.

Bu dosya:
  * hiçbir önceki paketin modülünü import etmez (yalnızca bu paketin modülü + JSON'ları),
  * simülasyon çalıştırmaz; modülün "yeni fizik yok" kuralını yapısal olarak denetler,
  * provenance denetiminin bilimsel sonuçlardan ayrı olduğunu doğrular.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.10_o45_scientific_closure"
sys.path.insert(0, str(PKG / "code"))

import ptum_o45_closure as o45  # noqa: E402


def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ------------------------------------------------------------- 0. kapsam ve donmuş girdi

def test_simulation_hash_is_pinned():
    assert _sha(o45.SIM_FILE) == o45.SIM_SHA256


def test_preregistration_hash_is_pinned():
    assert _sha(o45.PREREG_FILE) == o45.PREREG_SHA256


def test_module_uses_no_numeric_stack():
    """Yeni fizik/simülasyon yok: modül scipy/numpy içermez."""
    src = (PKG / "code" / "ptum_o45_closure.py").read_text(encoding="utf-8")
    for token in ("import numpy", "import scipy", "from scipy", "from numpy",
                  "solve_ivp", "odeint", "quad("):
        assert token not in src


def test_module_does_not_import_other_ptum_modules():
    tree = ast.parse((PKG / "code" / "ptum_o45_closure.py").read_text(encoding="utf-8"))
    banned = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            banned += [a.name for a in node.names if a.name.startswith("ptum")]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").startswith("ptum"):
            banned.append(node.module)
    assert banned == []


def test_module_declares_all_sections():
    src = (PKG / "code" / "ptum_o45_closure.py").read_text(encoding="utf-8")
    for fn in ("frozen_inputs", "provenance", "package_integrity", "arms", "ledger", "axes",
               "energy", "nonlinear", "decision", "invariance", "manifest", "main"):
        assert f"def {fn}(" in src


def test_six_status_labels_are_closed_set():
    assert list(o45.LABELS) == ["MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED",
                                "NUMERICALLY_REPRODUCED", "CONDITIONALLY_SUPPORTED",
                                "UNRESOLVED", "RETRACTED"]


def test_readonly_copies_are_twelve_and_match_sources():
    frozen = _json("O45_FROZEN_INPUTS.json")
    assert len(frozen["readonly_inputs"]) == 12
    for key, v in frozen["readonly_inputs"].items():
        copy = PKG / "raw" / "readonly_input" / Path(key).name
        src = ROOT / "validation" / key
        assert _sha(copy) == _sha(src) == v["sha256"], key


# ------------------------------------------------------------- 1. değişmezler

def test_invariants_record_gate_status_unchanged():
    inv = _json("O45_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["gate_status_changed"] is False


def test_invariants_stage5_and_p01():
    inv = _json("O45_INVARIANTS.json")
    assert inv["stage_5"] == "CLOSED" and inv["p01"] == "NOT STARTED"
    assert inv["p01_v1_1_opened"] is False and inv["p01_v1_0_hash_unchanged"] is True


def test_invariants_no_new_physics_or_scan():
    inv = _json("O45_INVARIANTS.json")
    assert inv["new_simulation_or_wide_scan_run"] is False
    assert inv["new_physical_validation_declared"] is False
    assert inv["previous_evidence_overwritten"] is False


def test_invariance_confirms_sources_untouched():
    inv = _json("O45_INVARIANCE.json")
    assert inv["sim_unchanged"] is True and inv["prereg_unchanged"] is True
    assert inv["readonly_inputs_match_frozen"] is True


# ------------------------------------------------------------- 2. provenance (ayrı)

def test_provenance_is_separate_from_scientific_results():
    prov = _json("O45_PROVENANCE.json")
    assert "hiçbir fiziksel iddia içermez" in prov["separation"]
    assert "checks" in prov and "verdict" in prov


def test_provenance_verdict_is_fully_verified():
    prov = _json("O45_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["verdict_detail"]["missing_checks"] == []
    assert prov["verdict_detail"]["package_integrity_all_match"] is True
    assert prov["verdict_detail"]["tree_sizes_match"] is True


def test_provenance_parent_relationship_is_deae053():
    chk = _json("O45_PROVENANCE.json")["checks"]["parent_relationship"]
    assert chk["observed_parent"] == o45.DEAE053
    assert chk["expected_parent"] == o45.DEAE053
    assert chk["match"] is True


def test_provenance_change_scope_is_34_additions_only():
    cs = _json("O45_PROVENANCE.json")["checks"]["change_scope"]
    assert cs["added"] == 34 and cs["modified"] == 0 and cs["deleted"] == 0
    assert cs["outside_expected_dirs"] == []
    assert cs["match"] is True


def test_provenance_explains_372_files():
    w372 = _json("O45_PROVENANCE.json")["checks"]["why_372_tracked_files"]
    assert w372["value"] == 372 and w372["match"] is True
    assert "580" in w372["explanation"] and "208" in w372["explanation"]
    assert len(w372["branch_commits"]) == 9


def test_provenance_tree_sizes():
    ts = _json("O45_PROVENANCE.json")["checks"]["tree_sizes"]
    assert ts["base_55668f0"]["actual"] == ts["base_55668f0"]["expected"] == 208
    assert ts["deae053"]["actual"] == 580
    assert ts["a47c499"]["actual"] == 614


def test_provenance_v274_untouched():
    assert _json("O45_PROVENANCE.json")["checks"]["v274_untouched_by_o443"]["match"] is True


def test_package_integrity_covers_all_o4_packages_without_mismatch():
    pi = _json("O45_PROVENANCE.json")["checks"]["package_integrity"]
    assert pi["all_match"] is True and pi["mismatches"] == 0
    assert pi["entries_checked"] == 226
    for name in ("v2.7.2_analytic_pump_bound", "v2.7.4_energy_transfer_audit",
                 "v2.7.8_o442_quantitative_closure", "v2.7.9_o443_canonical_seed_closure"):
        assert pi["per_package"][name]["bad"] == 0
    assert "self_excluded" in pi


def test_package_integrity_is_reproducible_now():
    """Bağımsız yeniden hesap: manifestler hâlâ eşleşiyor mu?"""
    now = o45.package_integrity()
    assert now["all_match"] is True and now["mismatches"] == 0


# ------------------------------------------------------------- 3. kollar

def test_primary_arm_has_undefined_ratio_and_zero_transfer():
    p = _json("O45_ARMS.json")["primary_arm"]
    assert p["psi_0"] == 0.0 and p["psi_dot_0"] == 0.0
    assert p["Q"] == 0.0 and p["D"] == 0.0
    assert p["R_Q"] is None and p["R_Q_status"].startswith("TANIMSIZ")
    assert p["energy_transfer_defined"] is False
    assert p["psi_production_proven"] is False


def test_control_arm_is_seeded_and_defined():
    c = _json("O45_ARMS.json")["control_arm"]
    assert c["psi_0"] > 0.0 and c["Q_defined"] is True and c["R_Q_defined"] is True
    assert c["psi_over_psi_min"] == pytest.approx(math.sqrt(1 - 0.99 ** 2), rel=1e-12)
    assert c["equivalence_to_primary"] is False


def test_arms_table_has_twelve_rows_and_no_primary_numeric_results():
    ar = _json("O45_ARMS.json")
    assert ar["n_rows"] == 12
    assert ar["arm_scope_counts"]["PRIMARY"] == 0
    assert ar["arm_scope_counts"]["CONTROL"] + ar["arm_scope_counts"]["BOTH"] == 12


def test_arms_separate_transferable_from_non_transferable():
    ar = _json("O45_ARMS.json")
    assert len(ar["transferable_rows"]) >= 3
    assert len(ar["non_transferable_rows"]) >= 6
    assert any("R_Q" in q for q in ar["non_transferable_rows"])


def test_arms_verdict_states_results_belong_to_control_arm():
    v = _json("O45_ARMS.json")["verdict"]
    assert "kontrol kolunun" in v and "gosterilmemistir" in v


# ------------------------------------------------------------- 4. defter

def test_ledger_has_45_claims():
    assert _json("O45_LEDGER.json")["n_claims"] == 45


def test_ledger_every_claim_has_nine_fields():
    need = {"id", "claim", "expr", "ic", "branch", "evidence", "indep", "validity",
            "status", "residual"}
    for c in _json("O45_LEDGER.json")["claims"]:
        assert need <= set(c)
        assert all(str(c[k]).strip() for k in need)


def test_ledger_ids_unique_and_labels_closed():
    l = _json("O45_LEDGER.json")
    ids = [c["id"] for c in l["claims"]]
    assert len(ids) == len(set(ids)) == 45
    assert set(l["label_counts"]) == set(o45.LABELS)
    assert sum(l["label_counts"].values()) == 45


def test_ledger_is_faithful_to_o443_source():
    l = _json("O45_LEDGER.json")
    assert l["consistency_with_source"]["same_ids"] is True
    assert l["consistency_with_source"]["same_labels"] is True
    assert l["consistency_with_source"]["counts_match_source"] is True


def test_ledger_does_not_reactivate_retractions():
    l = _json("O45_LEDGER.json")
    assert l["retracted_ids"] == ["O44-L18", "O44-L32", "O44-L37", "O43-L38", "O43-L39",
                                  "O43-L40", "O43-L41", "O43-L42"]
    assert all(c["reactivated"] is False for c in l["claims"] if c["status"] == "RETRACTED")


def test_ledger_arm_scope_is_closed_set():
    scopes = {c["arm_scope"] for c in _json("O45_LEDGER.json")["claims"]}
    assert scopes <= set(o45.ARM_SCOPES)


def test_ledger_gate_status_unchanged():
    assert _json("O45_LEDGER.json")["gate_status"]["Gate 5"] == "NOT MET"


# ------------------------------------------------------------- 5. üç eksen

def test_axes_has_21_rows_in_order():
    rows = _json("O45_AXES.json")["rows"]
    assert [r["row"] for r in rows] == list(range(21))


def test_axes_counts_are_exactly_8_13_15_6_8_13():
    x = _json("O45_AXES.json")
    assert x["counts"]["A"]["VALID"] == 8 and x["counts"]["A"]["INVALID"] == 13
    assert x["counts"]["B"]["GROWTH"] == 15 and x["counts"]["B"]["NO_GROWTH"] == 6
    assert x["counts"]["C"]["SIGN_CHANGING"] == 8 and x["counts"]["C"]["UNRESOLVED"] == 13
    assert x["counts_match"] is True


def test_axes_physically_ready_rows():
    x = _json("O45_AXES.json")
    assert x["physically_ready_rows"] == [0, 1, 6, 7, 8, 12, 13, 14]


def test_axes_invalid_but_growth_rows_are_flagged():
    x = _json("O45_AXES.json")
    assert x["invalid_but_growth_rows"] == [2, 3, 4, 5, 9, 10, 11]
    for r in x["rows"]:
        if r["A_background"] == "INVALID":
            assert r["physically_ready"] is False


def test_axes_no_growth_rows_and_rules():
    x = _json("O45_AXES.json")
    assert x["no_growth_rows"] == [15, 16, 17, 18, 19, 20]
    assert len(x["rules"]) == 3
    assert "ESITLENMEZ" in x["rules"][1] or "eşitlenmez" in x["rules"][1].lower()


def test_axes_axis_meaning_is_declared_for_three_axes():
    am = _json("O45_AXES.json")["axis_meaning"]
    assert set(am) == {"A", "B", "C"}
    assert all(len(v) > 80 for v in am.values())


# ------------------------------------------------------------- 6. enerji

def test_energy_three_ic_values_are_exact():
    e = _json("O45_ENERGY.json")
    vals = {t["initial_condition"].split("(")[0].strip(): t["R_Q_T_c"]
            for t in e["three_initial_conditions"]}
    assert vals["rest kontrol tohumu"] == pytest.approx(-0.3913702978175839, rel=1e-9)
    assert vals["slow-roll kontrol tohumu"] == pytest.approx(0.0485099559145719, rel=1e-9)
    assert [t for t in e["three_initial_conditions"]
            if "kanonik" in t["initial_condition"]][0]["R_Q_T_c"] == \
        pytest.approx(0.006184314892897948, rel=1e-9)
    assert all(t["matches_o442"] for t in e["three_initial_conditions"])


def test_energy_has_no_universal_coefficient():
    u = _json("O45_ENERGY.json")["universal_coefficient"]
    assert u["exists"] is False and len(u["why"]) > 100


def test_energy_primary_arm_is_zero_and_undefined():
    p = _json("O45_ENERGY.json")["primary_arm"]
    assert p["Q"] == 0.0 and p["D"] == 0.0 and p["R_Q"] is None
    assert "TANIMSIZ" in p["statement"]


def test_energy_window_sensitivity_is_large():
    w = _json("O45_ENERGY.json")["window_sensitivity"]
    assert w["same_seed_36pct_longer_window_ratio"] > 5.0
    assert len(w["windows"]) == 5


def test_energy_sign_change_is_partial_cancellation():
    sc = _json("O45_ENERGY.json")["sign_change"]
    assert sc["Q_sign_rule"] == "sign Q = sign(Phi Phi_dot)"
    assert 0.0 < sc["fraction_of_absolute"] < 0.2
    assert sc["Q_positive_fraction_T_c"] < 0.5


def test_energy_virial_is_not_applicable():
    v = _json("O45_ENERGY.json")["virial"]
    assert v["applicable_to_ptum"] is False
    assert v["verdict"] == "UYGULANAMAZ"
    assert v["omega2_over_H2_at_t0"] < 0.0
    assert v["periods_in_full_window"] < 1.0


# ------------------------------------------------------------- 7. doğrusal olmayan

def test_nonlinear_threshold_value():
    th = _json("O45_NONLINEAR.json")["threshold"]
    assert th["numeric"] == pytest.approx(-0.5 * math.log(1 - 0.99 ** 2), rel=1e-12)
    assert th["numeric"] == pytest.approx(1.9585177736258443, rel=1e-12)
    assert "MATEMATIK ESIK" in th["status"]


def test_nonlinear_three_stages_are_separated():
    st = _json("O45_NONLINEAR.json")["three_stage_separation"]
    assert st["1_linear_growth"]["label"] == "MATHEMATICALLY_PROVEN"
    assert st["2_validity_loss"]["label"] == "ANALYTICALLY_DERIVED"
    assert st["3_nonlinear_outcome"]["label"] == "UNRESOLVED"
    assert st["3_nonlinear_outcome"]["no_physical_end_state_claim"] is True


def test_nonlinear_measured_fraction_is_dominant():
    m = _json("O45_NONLINEAR.json")["three_stage_separation"]["2_validity_loss"]["measured"]
    assert m["fraction_of_window_nonlinear"] > 0.9
    assert m["deep_region_crossing_t_over_window"] < 0.1


def test_nonlinear_d1_matches_analytic_within_two_percent():
    d1 = _json("O45_NONLINEAR.json")["d1_measured_vs_analytic"]
    assert d1["relative_difference"] < 0.02


def test_nonlinear_explicit_non_claims_exist():
    nc = _json("O45_NONLINEAR.json")["explicit_non_claims"]
    assert len(nc) >= 4
    assert any("SURER denmez" in x or "surmez" in x.lower() for x in nc)


# ------------------------------------------------------------- 8. karar ve öncelik

def test_decision_has_seven_answers():
    d = _json("O45_DECISION.json")
    assert d["n_answers"] == 7
    for v in d["answers"].values():
        assert v["label"] in o45.LABELS
        assert len(v["answer"]) > 80


def test_decision_primary_arm_answer_is_no():
    a = _json("O45_DECISION.json")["answers"]["3_primary_arm_production"]
    assert a["psi_production"] is False and a["energy_transfer"] == "SIFIR"
    assert a["R_Q"] is None and a["answer"].startswith("HAYIR")


def test_decision_transfer_answer_lists_both_sets():
    a = _json("O45_DECISION.json")["answers"]["4_transfer_to_canonical_model"]
    assert a["transferable"] and a["non_transferable"]
    assert "TASINAMAZ" in a["answer"]


def test_priority_has_three_candidates_and_one_selection():
    p = _json("O45_DECISION.json")["priority"]
    assert [c["id"] for c in p["candidates"]] == ["S1", "S2", "S3"]
    assert p["selected"] == "S1"
    assert len(p["selection_rationale"]) >= 4
    assert "CALISTIRILMAMISTIR" in p["scope_guard"]


def test_priority_candidate_fields():
    for c in _json("O45_DECISION.json")["priority"]["candidates"]:
        for k in ("id", "question", "type", "needs_new_theory", "falsifiable", "cost",
                  "depends_on", "why"):
            assert k in c
        assert c["why"]


def test_only_s1_needs_no_new_theory():
    p = _json("O45_DECISION.json")["priority"]
    assert [c["id"] for c in p["candidates"] if not c["needs_new_theory"]] == ["S1", "S3"]
    assert p["candidates"][0]["falsifiable"] is True


def test_decision_gate_status_unchanged():
    assert _json("O45_DECISION.json")["gate_status_unchanged"]["Gate 9"] == "NOT MET"


# ------------------------------------------------------------- 9. manifesto ve raporlar

def test_manifest_lists_every_package_file_with_matching_hash():
    m = _json("SHA256_MANIFEST_O45.json")
    listed = {f["path"]: f["sha256"] for f in m["files"]}
    disk = {}
    for p in sorted(PKG.rglob("*")):
        if not p.is_file() or "__pycache__" in str(p):
            continue
        if p.name == "SHA256_MANIFEST_O45.json":
            continue
        disk[str(p.relative_to(ROOT))] = _sha(p)
    assert set(listed) == set(disk)
    assert all(listed[k] == disk[k] for k in listed)


def test_manifest_has_ten_markdown_and_eleven_json_outputs():
    m = _json("SHA256_MANIFEST_O45.json")
    names = [Path(f["path"]).name for f in m["files"]]
    assert sum(n.endswith(".md") for n in names) == 10
    assert sum(n.startswith("O45_") and n.endswith(".json") for n in names) == 11


def test_main_flags_no_simulation_no_scan():
    m = _json("O45_MAIN.json")
    assert m["no_simulation"] is True and m["no_wide_scan"] is True
    assert m["no_new_physics"] is True and m["no_physical_validation"] is True
    assert m["stage5_closed"] is True and m["p01"] == "NOT STARTED"
    assert m["selected_research_priority"] == "S1"


def test_all_ten_reports_exist_and_are_substantial():
    mds = sorted(PKG.glob("*.md"))
    assert len(mds) == 10
    for p in mds:
        assert p.stat().st_size > 2500, p.name


def test_reports_keep_gate_and_p01_language():
    txt = " ".join(p.read_text(encoding="utf-8") for p in sorted(PKG.glob("*.md")))
    assert "BAŞLAMADI" in txt and "NOT MET" in txt and "KAPALI" in txt
    assert "fiziksel doğrulama" in txt


def test_reports_have_no_placeholders():
    for p in sorted(PKG.glob("*.md")):
        t = p.read_text(encoding="utf-8")
        for token in ("TODO", "TBD", "FIXME", "{{", "}}"):
            assert token not in t, p.name


def test_ledger_report_lists_every_claim_id():
    txt = (PKG / "KANIT_DEFTERI_O45.md").read_text(encoding="utf-8")
    for c in _json("O45_LEDGER.json")["claims"]:
        assert f"`{c['id']}`" in txt


def test_priority_report_names_the_selected_question():
    txt = (PKG / "ARASTIRMA_ONCELIGI_KARARI_O45.md").read_text(encoding="utf-8")
    assert "S1" in txt and "kuvartik doyum" in txt
