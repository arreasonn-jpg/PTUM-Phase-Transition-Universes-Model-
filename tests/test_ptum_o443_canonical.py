"""O4.4.3 testleri — yalnızca yeni modülü (ptum_o443_canonical) ve bu paketin çıktılarını sınar.

Bu dosya:
  * ptum_task1_simulation ve ptum_o4* / O4.x paketlerinden hiçbir şey import etmez,
  * başka bir paketin modülüne bağımlı değildir (yalnızca salt-okunur JSON kopyalarına),
  * 31 saniyelik tam boru hattını çalıştırmaz; hızlı birimleri ve yazılmış JSON'ları sınar.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.9_o443_canonical_seed_closure"
sys.path.insert(0, str(PKG / "code"))

import ptum_o443_canonical as o443  # noqa: E402


# --------------------------------------------------------------------------- yardımcılar

def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------- 0. donmuş girdi ve kapsam

def test_sim_source_hash_is_the_pinned_value():
    assert _sha(o443.SIM_FILE) == o443.SIM_SHA256


def test_prereg_hash_is_the_pinned_value():
    assert _sha(o443.PREREG_FILE) == o443.PREREG_SHA256


def test_window_convention_is_twenty_mu_inverse():
    assert o443.T_WINDOW_MU_INVERSE == 20.0


def test_rho_norm_and_phi_offset():
    assert o443.RHO_NORM == 0.99
    assert o443.PHI_OFFSET == 0.01


def test_phi_c_over_m_pl():
    assert o443.PHI_C / o443.M_PL == pytest.approx(0.9862280831209068, rel=1e-15)


def test_all_six_labels_are_declared_in_order():
    assert list(o443.LABELS) == ["MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED",
                                "NUMERICALLY_REPRODUCED", "CONDITIONALLY_SUPPORTED",
                                "UNRESOLVED", "RETRACTED"]


def test_module_does_not_import_other_ptum_modules():
    tree = ast.parse((PKG / "code" / "ptum_o443_canonical.py").read_text(encoding="utf-8"))
    banned = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            banned += [a.name for a in node.names if a.name.startswith("ptum")]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").startswith("ptum"):
            banned.append(node.module)
    assert banned == []


def test_module_has_no_network_or_subprocess_calls():
    src = (PKG / "code" / "ptum_o443_canonical.py").read_text(encoding="utf-8")
    for token in ("urllib", "requests", "socket", "subprocess", "http://", "https://"):
        assert token not in src


def test_module_defines_all_required_sections():
    src = (PKG / "code" / "ptum_o443_canonical.py").read_text(encoding="utf-8")
    for fn in ("check_frozen_inputs", "phi_seed", "three_axes", "canonical_energy",
               "virial_validity", "nonlinear_boundary", "ledger", "answers", "invariance",
               "manifest", "main"):
        assert f"def {fn}(" in src


def test_readonly_inputs_are_twelve():
    files = sorted((PKG / "raw" / "readonly_input").glob("*.json"))
    assert len(files) == 12


# --------------------------------------------------------------- 1. ψ sektörü cebiri

def test_meff_sq_vanishes_exactly_at_phi_c():
    assert o443.meff_sq(o443.PHI_C, 1e13) == pytest.approx(0.0, abs=1e-3)


def test_meff_sq_sign_convention():
    m = 1e13
    assert o443.meff_sq(1.01 * o443.PHI_C, m) > 0.0
    assert o443.meff_sq(0.5 * o443.PHI_C, m) < 0.0


def test_psi_min_is_full_depth_scale():
    m, lam = 1e13, 0.01
    assert math.sqrt(m ** 2 / lam) == pytest.approx(1e14)


def test_control_seed_ratio_is_sqrt_one_minus_rho_squared():
    c = o443.control_psi_seed(1e13, 0.01, 1.0)
    assert c["psi_over_psi_min"] == pytest.approx(math.sqrt(1 - 0.99 ** 2), rel=1e-14)
    assert c["psi_0"] == pytest.approx(math.sqrt(c["mu"] ** 2 / 0.01), rel=1e-14)


def test_control_seed_scales_linearly_in_g():
    a = o443.control_psi_seed(1e13, 0.01, 1.0)
    b = o443.control_psi_seed(1e13, 0.01, 2.0)
    assert b["psi_0"] / a["psi_0"] == pytest.approx(2.0, rel=1e-14)


def test_zero_seed_control_gives_trivial_solution():
    c = o443.control_psi_seed(1e13, 0.01, 0.0)
    assert c["psi_0"] == 0.0 and c["psi_dot_0"] == 0.0


# --------------------------------------------------------------- 2. kanonik tohum

def test_canonical_seed_sits_at_one_plus_offset_times_phi_c():
    s = o443.phi_seed(1e63, "canonical")
    assert s["Phi_0"] / o443.PHI_C == pytest.approx(1.01, rel=1e-12)


def test_rest_seed_has_zero_initial_velocity():
    assert o443.phi_seed(1e63, "rest")["Phi_dot_0"] == 0.0


def test_canonical_seed_is_kinetic_potential_equality():
    s = o443.phi_seed(1e63, "canonical")
    assert 0.4 < s["kinetic_0"] / s["V_0"] < 0.6
    assert s["half_kinetic_over_V_0"] == pytest.approx(s["kinetic_0"] / s["V_0"])


def test_slowroll_seed_is_outside_its_own_validity_domain():
    s = o443.phi_seed(1e63, "slowroll")
    can = o443.phi_seed(1e63, "canonical")
    assert 0.6 < s["half_kinetic_over_V_0"] < 0.7
    assert s["half_kinetic_over_V_0"] > can["half_kinetic_over_V_0"]
    assert s["eps_H_0"] > 1.5


def test_canonical_seed_has_endpoint_eps_h_close_to_one():
    s = o443.phi_seed(1e63, "canonical")
    assert s["eps_H_0"] == pytest.approx(0.9884, abs=5e-4)


def test_three_seeds_share_the_same_field_value():
    r = _json("O443_SEED.json")["three_seeds_representative"]
    vals = [x["Phi_0"] for x in r]
    assert max(vals) / min(vals) == pytest.approx(1.0, rel=1e-13)


def test_eps_h_endpoint_is_minus_one_over_sqrt_three():
    e = _json("O443_SEED.json")["epsH_endpoint_check"]
    assert e["abs_deviation"] < 1e-9
    assert e["eps_H_at_Phi_c"] == pytest.approx(1.0, abs=1e-9)
    assert e["x_target_equals_Phi_c_over_M_Pl"] is True
    assert e["eps_V_criterion_excluded"] is True


def test_eps_v_criterion_point_is_far_from_phi_c():
    e = _json("O443_SEED.json")["epsH_endpoint_check"]
    assert e["x_from_epsilon_V_equals_1"] > 1.3


def test_canonical_definition_states_primary_and_control_arms():
    d = _json("O443_SEED.json")["canonical_definition"]
    assert "psi = 0" in d["psi_primary_arm"]
    assert "control_arm_seeded" in d["psi_control_arm"]


# --------------------------------------------------------------- 3. üç eksen

def test_axes_has_twenty_one_rows_numbered_zero_to_twenty():
    rows = _json("O443_AXES.json")["rows"]
    assert [r["row"] for r in rows] == list(range(21))


def test_axis_labels_are_from_closed_sets():
    a = _json("O443_AXES.json")
    for r in a["rows"]:
        assert r["A_background"] in ("VALID", "INVALID", "UNRESOLVED")
        assert r["B_linear_perturbation"] in ("GROWTH", "NO_GROWTH", "UNRESOLVED")
        assert r["C_energy_transfer"] in ("POSITIVE_NET_TRANSFER", "NEGATIVE_NET_TRANSFER",
                                          "NEGLIGIBLE_NET_TRANSFER", "SIGN_CHANGING",
                                          "UNRESOLVED")


def test_axis_counts_are_8_13_15_6():
    c = _json("O443_AXES.json")["counts"]
    assert c["A"]["VALID"] == 8 and c["A"]["INVALID"] == 13
    assert c["B"]["GROWTH"] == 15 and c["B"]["NO_GROWTH"] == 6


def test_physically_ready_rows_are_exactly_the_eight():
    a = _json("O443_AXES.json")
    assert a["physically_ready_rows"] == [0, 1, 6, 7, 8, 12, 13, 14]


def test_invalid_background_rows_never_get_a_physical_energy_label():
    for r in _json("O443_AXES.json")["rows"]:
        if r["A_background"] == "INVALID":
            assert r["C_energy_transfer"] == "UNRESOLVED"
            assert r["physical_interpretation_ready"] is False


def test_no_growth_rows_are_fifteen_to_twenty():
    a = _json("O443_AXES.json")
    assert a["no_growth_rows"] == [15, 16, 17, 18, 19, 20]


def test_axis_a_survives_canonical_phi_seed():
    a = _json("O443_AXES.json")
    assert a["axis_A_survives_canonical_seed"] is True
    assert a["axis_A_survival_definition"]


def test_rows_use_the_readonly_o441_evidence_untouched():
    a = _json("O443_AXES.json")
    src = _json("raw/readonly_input/O441_ROWS.json")
    ref = {r["row"]: r for r in src["rows"]}
    for r in a["rows"]:
        assert r["evidence"]["G_upper"] == ref[r["row"]]["G_upper_rigorous_new"]


# --------------------------------------------------------------- 4. enerji aktarımı

def test_primary_arm_has_undefined_transfer_ratio():
    p = _json("O443_ENERGY.json")["primary_arm"]
    assert p["Q_identically_zero"] is True
    assert p["I_Q"] == 0.0 and p["D"] == 0.0
    assert p["R_Q"] is None


def test_energy_window_ratio_is_twenty_point_two():
    s = _json("O443_ENERGY.json")["seed"]
    assert s["T_full_over_T_c"] == pytest.approx(20.22689690176726, rel=1e-10)


def test_energy_tc_reproduces_o442_value_exactly():
    c = _json("O443_ENERGY.json")["comparison_same_ic_only"]
    assert c["comparable"] is True
    assert c["relative_difference"] < 1e-9
    assert c["this_package"] == pytest.approx(c["o442_reported"], rel=1e-9)


def test_energy_transfer_sign_is_window_dependent():
    w = {x["window"]: x for x in _json("O443_ENERGY.json")["control_arm_windows"]}
    assert w["0.25 T_c"]["R_Q"] < -1.0
    assert w["0.5 T_c"]["R_Q"] < -1.0
    assert w["T_c"]["R_Q"] > 0.0


def test_window_definition_sensitivity_is_documented_and_large():
    s = _json("O443_ENERGY.json")["comparison_same_ic_only"]["window_definition_sensitivity"]
    assert s["ratio_alt_over_o44_convention"] > 5.0


def test_quartic_term_dominates_at_the_end_of_every_window():
    for x in _json("O443_ENERGY.json")["control_arm_windows"]:
        assert x["quartic_over_quadratic_max"] > 1.0


def test_energy_findings_record_the_linear_tan_caveat():
    f = _json("O443_ENERGY.json")["findings"]
    assert "R_Q" in f["linear_regime_caveat"]
    assert "guclu baglidir" in f["transfer_is_window_dependent"].lower() or \
           "GUCLU baglidir" in f["transfer_is_window_dependent"]


# --------------------------------------------------------------- 5. virial

def test_virial_has_four_conditions_and_none_passes_on_ptum():
    cond = _json("O443_VIRIAL.json")["canonical_background_checks"]["conditions"]
    assert len(cond) == 4
    assert all(c["passes"] is False for c in cond.values())


def test_virial_omega2_is_negative_at_the_seed():
    c = _json("O443_VIRIAL.json")["canonical_background_checks"]["conditions"]
    assert c["b_omega2_positive_and_large"]["omega2_over_H2_at_t0"] < 0.0
    assert c["b_omega2_positive_and_large"]["fraction_window_with_omega2_positive"] == 0.0


def test_virial_ptum_verdict_is_not_applicable():
    assert _json("O443_VIRIAL.json")["canonical_background_checks"]["verdict"] == "UYGULANAMAZ"


def test_virial_synthetic_agreement_is_within_one_and_a_half_percent():
    s = _json("O443_VIRIAL.json")["synthetic_check_where_1_to_4_percent_came_from"]
    assert [c["periods"] for c in s["checks"]] == [40, 80, 160]
    assert s["max_deviation"] < 0.015


def test_virial_synthetic_omega2_over_h2_is_large():
    s = _json("O443_VIRIAL.json")["synthetic_check_where_1_to_4_percent_came_from"]
    assert all(c["omega2_over_H2"] > 1e5 for c in s["checks"])


def test_virial_warns_that_no_forced_agreement_was_sought():
    v = _json("O443_VIRIAL.json")
    assert "zorlanmadi" in v["forced_agreement_warning"]


# --------------------------------------------------------------- 6. doğrusal olmayan sınır

def test_gnl_symbolic_matches_closed_form():
    g = _json("O443_NONLINEAR.json")["G_nl"]
    assert g["numeric"] == pytest.approx(-0.5 * math.log(1 - 0.99 ** 2), rel=1e-12)
    assert g["psi_0_over_psi_min"] == pytest.approx(math.sqrt(1 - 0.99 ** 2), rel=1e-14)


def test_gnl_is_unchanged_by_the_phi_seed():
    g = _json("O443_NONLINEAR.json")["G_nl"]
    assert g["unchanged_by_phi_seed"] is True
    assert g["canonical_seed_uses_the_same_psi_0"] is True


def test_three_boundary_definitions_are_declared():
    d = _json("O443_NONLINEAR.json")["boundary_definitions"]
    assert set(d) == {"D1_global_depth", "D2_local_psi_min", "D3_quartic_equals_quadratic"}


def test_measured_global_crossing_matches_analytic_gnl_within_two_percent():
    g = _json("O443_NONLINEAR.json")["G_nl"]["numeric"]
    for h in _json("O443_NONLINEAR.json")["handover_by_phi_seed"]:
        rel = abs(h["D1_global_depth"]["G"] - g) / g
        assert rel < 0.02


def test_seed_sits_at_ninety_nine_percent_of_the_local_threshold():
    for h in _json("O443_NONLINEAR.json")["handover_by_phi_seed"]:
        assert 0.98 < h["seed_position_at_t0"]["psi_0_over_psi_min_local_at_t0"] < 1.0
        assert h["seed_position_at_t0"]["quartic_over_quadratic_at_t0"] == \
            pytest.approx(0.49502, abs=1e-3)


def test_most_of_the_window_is_already_non_linear():
    for h in _json("O443_NONLINEAR.json")["handover_by_phi_seed"]:
        assert h["fraction_of_window_nonlinear"] > 0.9
        assert h["linear_description_valid_fraction"] < 0.05


def test_nonlinear_outcome_is_marked_unresolved():
    s = _json("O443_NONLINEAR.json")["three_separate_statements"]
    assert s["3_nonlinear_outcome"]["status"] == "BILINMIYOR"
    assert s["3_nonlinear_outcome"]["label"] == "UNRESOLVED"


def test_deep_region_crossing_happens_after_the_global_one():
    for h in _json("O443_NONLINEAR.json")["handover_by_phi_seed"]:
        assert h["D3_deep_region_crossing"]["t"] >= h["D1_global_depth"]["t"]


# --------------------------------------------------------------- 7. birleşik defter

def test_ledger_has_forty_five_claims_with_unique_ids():
    c = _json("O443_LEDGER.json")["claims"]
    assert len(c) == 45
    assert len({x["id"] for x in c}) == 45


def test_every_claim_carries_the_required_fields():
    need = {"id", "claim", "expr", "ic", "branch", "validity", "evidence", "indep",
            "status", "residual"}
    for x in _json("O443_LEDGER.json")["claims"]:
        assert need <= set(x)
        assert all(str(x[k]).strip() for k in need)


def test_ledger_labels_are_valid_and_counts_agree():
    l = _json("O443_LEDGER.json")
    assert set(l["label_counts"]) == set(o443.LABELS)
    assert sum(l["label_counts"].values()) == l["n_claims"] == 45


def test_retractions_are_preserved_not_reactivated():
    l = _json("O443_LEDGER.json")
    retracted = {c["id"] for c in l["claims"] if c["status"] == "RETRACTED"}
    assert {"O44-L18", "O44-L32", "O44-L37", "O43-L38", "O43-L39", "O43-L40",
            "O43-L41", "O43-L42"} == retracted
    assert l["reactivation_rule"]


def test_ledger_records_the_window_dependence_claim():
    ids = {c["id"] for c in _json("O443_LEDGER.json")["claims"]}
    assert "O44-L43" in ids and "O44-L44" in ids and "O44-L45" in ids


def test_ledger_gate_status_is_unchanged():
    g = _json("O443_LEDGER.json")["gate_status"]
    assert g["Gate 5"] == "NOT MET" and g["Gate 6"] == "NOT MET"
    assert g["Gate 8"] == "PARTIAL" and g["Gate 9"] == "NOT MET"


# --------------------------------------------------------------- 8. yanıtlar

def test_answers_has_seven_questions_all_labelled():
    q = _json("O443_ANSWERS.json")
    assert q["n_questions"] == 7
    for v in q["questions"].values():
        assert v["label"] in o443.LABELS
        assert len(v["answer"]) > 100


def test_answer_one_names_the_primary_arm_undefined_ratio():
    a = _json("O443_ANSWERS.json")["questions"]["1_canonical_transfer"]["answer"]
    assert "tanimsiz" in a and "0/0" in a


def test_answer_five_says_the_virial_formula_cannot_be_applied():
    a = _json("O443_ANSWERS.json")["questions"]["5_virial_regimes"]["answer"]
    assert "UYGULANAMAZ" in a


# --------------------------------------------------------------- 9. değişmezlik ve manifesto

def test_invariance_confirms_sources_untouched():
    i = _json("O443_INVARIANCE.json")
    assert i["sim_unchanged"] is True and i["prereg_unchanged"] is True
    assert i["readonly_inputs_match_frozen"] is True


def test_readonly_copies_match_the_frozen_hashes():
    f = _json("O443_FROZEN_INPUTS.json")["readonly_inputs"]
    for key, v in f.items():
        assert _sha(PKG / "raw" / "readonly_input" / key.split("/")[-1]) == v["sha256"]


def test_readonly_copies_match_the_repository_sources():
    f = _json("O443_FROZEN_INPUTS.json")["readonly_inputs"]
    for key, v in f.items():
        name = key.split("/")[-1]
        copy = PKG / "raw" / "readonly_input" / name
        src = ROOT / "validation" / key
        assert _sha(copy) == _sha(src) == v["sha256"], key


def test_manifest_lists_every_package_file_with_matching_hash():
    m = _json("SHA256_MANIFEST_O443.json")
    listed = {f["path"]: f["sha256"] for f in m["files"]}
    on_disk = {}
    for p in sorted(PKG.rglob("*")):
        if not p.is_file() or "__pycache__" in str(p):
            continue
        if p.name == "SHA256_MANIFEST_O443.json":
            continue
        on_disk[str(p.relative_to(ROOT))] = _sha(p)
    assert set(listed) == set(on_disk)
    assert all(listed[k] == on_disk[k] for k in listed)


def test_manifest_includes_nine_markdown_reports_and_ten_json_outputs():
    m = _json("SHA256_MANIFEST_O443.json")
    names = [Path(f["path"]).name for f in m["files"]]
    assert sum(n.endswith(".md") for n in names) == 9
    assert sum(n.startswith("O443_") and n.endswith(".json") for n in names) == 10


def test_main_records_scope_flags():
    m = _json("O443_MAIN.json")
    assert m["stage5_closed"] is True
    assert m["p01"] == "NOT STARTED"
    assert m["p01_v1_0_preserved"] is True and m["p01_v1_1_not_opened"] is True
    assert m["no_physical_validation"] is True and m["no_new_physics"] is True


# --------------------------------------------------------------- 10. raporlar

def test_all_nine_markdown_reports_exist_and_are_non_trivial():
    mds = sorted(PKG.glob("*.md"))
    assert len(mds) == 9
    for p in mds:
        assert p.stat().st_size > 2000, p.name


def test_reports_state_that_no_physical_validation_is_claimed():
    txt = " ".join(p.read_text(encoding="utf-8") for p in sorted(PKG.glob("*.md")))
    assert "fiziksel doğrulama" in txt
    assert "BAŞLAMADI" in txt
    assert "NOT MET" in txt


def test_ledger_report_lists_every_claim_id():
    txt = (PKG / "BIRLESIK_DEFTER_O443.md").read_text(encoding="utf-8")
    for c in _json("O443_LEDGER.json")["claims"]:
        assert f"`{c['id']}`" in txt


def test_report_has_no_unresolved_placeholders():
    txt = (PKG / "RAPOR_O443_KANONIK_TOHUM_KAPANISI.md").read_text(encoding="utf-8")
    for token in ("TODO", "TBD", "FIXME", "XXX", "{{", "}}"):
        assert token not in txt
