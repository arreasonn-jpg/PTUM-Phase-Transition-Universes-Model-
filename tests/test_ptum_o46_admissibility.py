"""O4.6 testleri — kanonik psi tohumu kabul edilebilirligi denetimini sinar.

Bu dosya:
  * hicbir onceki paketin modulunu import etmez,
  * ODE cozmez / simulasyon calistirmaz (modulun "yeni fizik yok" kuralini yapisal olarak denetler),
  * kaynak denklem capalarinin ve siniflandirma mantiginin dogrulugunu test eder.
"""
from __future__ import annotations

import ast
import hashlib
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.11_o46_psi_seed_admissibility"
O45 = ROOT / "validation/v2.7.10_o45_scientific_closure"
MOD = PKG / "code" / "ptum_o46_admissibility.py"
sys.path.insert(0, str(MOD.parent))

import ptum_o46_admissibility as o46  # noqa: E402


def _j(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def _sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# --------------------------------------------------------------- 0. kapsam sinirlari

def test_tex_hash_is_pinned():
    assert _sha(o46.TEX) == o46.TEX_SHA256


def test_sim_and_prereg_hashes_are_pinned():
    assert _sha(o46.SIM) == o46.SIM_SHA256
    assert _sha(o46.P01) == o46.PREREG_SHA256


def test_module_uses_no_numeric_stack():
    src = MOD.read_text(encoding="utf-8")
    for token in ("import numpy", "import scipy", "from scipy", "from numpy",
                  "solve_ivp", "odeint", "quad(", "np."):
        assert token not in src


def test_module_solves_no_ode_and_runs_no_scan():
    inv = _j("O46_INVARIANTS.json")
    assert inv["ode_solved"] is False
    assert inv["simulation_run"] is False
    assert inv["parameter_scan_run"] is False
    assert inv["stage_5_campaign_run"] is False


def test_module_declares_all_sections():
    src = MOD.read_text(encoding="utf-8")
    for fn in ("provenance", "source_map", "parity_probe", "term_audit", "mechanisms",
               "arm_scope_matrix", "invariants", "ledger", "completion", "manifest", "main"):
        assert f"def {fn}(" in src


def test_module_imports_nothing_from_other_ptum_modules():
    tree = ast.parse(MOD.read_text(encoding="utf-8"))
    banned = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            banned += [a.name for a in node.names if a.name.startswith("ptum") and "o46" not in a.name]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").startswith("ptum"):
            banned.append(node.module)
    assert banned == []


def test_mechanism_labels_are_closed_set():
    assert set(o46.MECH_LABELS) == {
        "PRESENT_IN_CANONICAL_MODEL", "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
        "REQUIRES_MODEL_EXTENSION", "NOT_A_SOURCE_MECHANISM", "UNRESOLVED"}
    assert len(o46.MECH_LABELS) == 5


def test_s1_verdict_vocabulary_is_exactly_three():
    assert o46.S1_VERDICTS == ("READY", "CONDITIONAL", "NOT_ADMISSIBLE_IN_CURRENT_MODEL")


# ------------------------------------------------------------------ 1. kaynak haritasi

def test_source_map_has_28_unique_anchors():
    s = _j("O46_SOURCE_EQUATION_MAP.json")
    assert s["n_entries"] == 28 == len(s["entries"])
    assert s["all_tokens_ok"] is True and s["missing_tokens"] == []
    ids = [e["id"] for e in s["entries"]]
    assert len(set(ids)) == 28
    lines = [e["line"] for e in s["entries"]]
    assert len(set(lines)) >= 24  # capalar buyuk olcude farkli satirlarda


def test_source_map_lines_are_inside_main_tex():
    s = _j("O46_SOURCE_EQUATION_MAP.json")
    n = s["tex_lines"]
    for e in s["entries"]:
        assert 1 <= e["span"][0] <= e["line"] <= e["span"][1] <= n, e["id"]


def test_source_map_spans_are_verbatim_from_the_tex():
    lines = (ROOT / "main.tex").read_text(encoding="utf-8").splitlines()
    for e in _j("O46_SOURCE_EQUATION_MAP.json")["entries"]:
        a, b = e["span"]
        assert e["text"] == "\n".join(lines[a - 1:b]), e["id"]


def test_key_line_numbers_are_the_expected_ones():
    k = _j("O46_SOURCE_EQUATION_MAP.json")["key_lines"]
    assert k["action"] == 446
    assert k["Z2_symmetry"] == 1087
    assert k["lattice_psi_eom"] == 5178
    assert k["lattice_Phi_eom"] == 5182
    assert k["eom_psi_homogeneous"] == 422
    assert k["zero_field_exact_solution"] == 720


def test_source_map_has_the_five_required_categories():
    kinds = set(_j("O46_SOURCE_EQUATION_MAP.json")["equation_kinds_present"])
    for need in ("action", "eom_psi_homogeneous", "mode_equation", "lattice_psi_eom",
                 "Z2_symmetry", "explicit_bias", "thermal_linear_source"):
        assert need in kinds


# --------------------------------------------------- 2. terim paritesi ve altyapi

def test_term_audit_covers_five_equations_and_all_pass():
    s = _j("O46_SOURCE_EQUATION_MAP.json")
    audits = [e for e in s["entries"] if e.get("term_audit")]
    assert len(audits) == 5
    assert all(e["term_audit"]["pass"] for e in audits)


def test_psi_equations_have_no_field_free_term():
    s = {e["kind"]: e for e in _j("O46_SOURCE_EQUATION_MAP.json")["entries"]}
    for kind in ("eom_psi_homogeneous", "eom_psi_double_well", "lattice_psi_eom"):
        a = s[kind]["term_audit"]
        assert a["n_terms_without_field"] == 0, kind
        assert a["all_psi_terms_odd"] is True, kind


def test_phi_equations_have_only_even_psi_terms():
    s = {e["kind"]: e for e in _j("O46_SOURCE_EQUATION_MAP.json")["entries"]}
    for kind in ("eom_Phi_homogeneous", "lattice_Phi_eom"):
        a = s[kind]["term_audit"]
        assert a["all_psi_terms_even"] is True, kind
        assert a["n_terms_without_field"] == 3, kind


def test_coefficient_symbols_do_not_count_as_field_powers():
    # m_psi^2 bir katsayi semboludur; psi alani sayilmamalidir
    assert o46.field_exponents(r"m_\psi^2") == []
    assert o46.field_exponents(r"\lambda_\psi") == []
    assert o46.field_exponents(r"m_\psi^2\psi") == [1]
    assert o46.field_exponents(r"\lambda_\psi\psi^3") == [3]
    assert o46.field_exponents(r"\Phi\psi^2") == [2]


def test_split_terms_respects_nesting():
    terms = o46.split_terms(r"\ddot\psi+3H\dot\psi-m_\psi^2\!\left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right)\psi")
    assert len(terms) == 3


def test_no_term_is_a_constant_source_in_psi_equation():
    body = r"\ddot\psi+3H\dot\psi-\mu^2\psi+\lambda_\psi\psi^3"
    a = o46.term_audit(body)
    assert a["n_terms_without_field"] == 0
    assert a["all_psi_terms_odd"] is True


def test_a_linear_bias_would_be_detected_as_a_source():
    # epsilon_bias terimi eklenirse denetim ONAY vermemeli (negatif kontrol)
    body = r"\ddot\psi+3H\dot\psi-\mu^2\psi+\lambda_\psi\psi^3-\epsilon_{\rm bias}"
    a = o46.term_audit(body)
    assert a["n_terms_without_field"] == 1
    assert o46.audit_pass(a, "psi_odd") is False


def test_parity_probe_residuals_are_exactly_zero():
    q = _j("O46_PARITY_PROBE.json")
    assert q["max_asymmetry_residual"] == 0.0
    assert q["f_at_psi_zero_max"] == 0.0
    assert q["gradient_at_psi_zero"] == 0.0
    assert q["phi_source_at_psi_zero"] == 0.0
    assert q["phi_cross_at_psi_zero"] == 0.0
    assert q["all_zero_residuals_exact"] is True


def test_parity_probe_declares_invariant_subspace_not_special_solution():
    q = _j("O46_PARITY_PROBE.json")
    assert q["is_special_solution_only"] is False
    assert "DEGISMEZ ALTUZAY" in q["verdict"]
    assert len(q["invariant_subspace_argument"]) == 5
    assert "ODE cozumu" in q["scope_note"]


# ------------------------------------------------------- 3. mekanizma siniflandirmasi

def test_mechanisms_cover_thirteen_entries_and_closed_labels():
    k = _j("O46_MECHANISMS.json")
    assert k["n_mechanisms"] == 13
    assert [m["id"] for m in k["mechanisms"]] == [
        "A1", "A2", "A3", "B1", "B2", "C1", "C2", "C3", "C4", "D1", "D2", "E1", "E2"]
    assert sum(k["counts"].values()) == 13
    assert set(k["counts"]) == set(o46.MECH_LABELS)


def test_no_mechanism_is_a_source_inside_the_canonical_model():
    k = _j("O46_MECHANISMS.json")
    assert k["counts"]["PRESENT_IN_CANONICAL_MODEL"] == 0
    assert k["aggregate"]["present_in_canonical_model_as_source"] == 0


def test_instability_is_present_but_only_an_amplifier():
    k = _j("O46_MECHANISMS.json")
    b2 = [m for m in k["mechanisms"] if m["id"] == "B2"][0]
    assert b2["presence"] == "IN_MODEL"
    assert b2["role"] == "AMPLIFIER"
    assert b2["label"] == "NOT_A_SOURCE_MECHANISM"
    assert k["aggregate"]["instability_present_in_model"] is True
    assert k["aggregate"]["amplifiers_only"] == ["B2", "C3"]


def test_model_extension_routes_are_marked():
    k = _j("O46_MECHANISMS.json")
    assert k["aggregate"]["extension_routes"] == ["D2", "E2"]
    for mid in ("D2", "E2"):
        m = [x for x in k["mechanisms"] if x["id"] == mid][0]
        assert m["label"] == "REQUIRES_MODEL_EXTENSION"
        assert m["presence"] == "NOT_IN_MODEL"


def test_quantum_variance_is_never_marked_as_present_source():
    k = _j("O46_MECHANISMS.json")
    for mid in ("C1", "C2", "C4"):
        m = [x for x in k["mechanisms"] if x["id"] == mid][0]
        assert m["role"] != "BOTH"
        assert m["presence"] == "NOT_IN_MODEL"


def test_thermal_route_is_conditional_in_eft():
    k = _j("O46_MECHANISMS.json")
    e1 = [m for m in k["mechanisms"] if m["id"] == "E1"][0]
    assert e1["presence"] == "CONDITIONAL_IN_EFT"
    assert "OLMADIGINI" in e1["finding"]


def test_every_mechanism_has_evidence_limitations_and_finding():
    for m in _j("O46_MECHANISMS.json")["mechanisms"]:
        assert m["evidence"] and m["limitations"] and m["finding"]
        assert m["role"] in o46.MECH_ROLES
        assert m["presence"] in ("IN_MODEL", "PARTIAL_IN_MODEL", "CONDITIONAL_IN_EFT", "NOT_IN_MODEL")


# ------------------------------------------------------------- 4. kol kapsam matrisi

def test_arm_scope_checks_all_pass():
    a = _j("O46_ARM_SCOPE.json")
    assert a["all_checks_pass"] is True
    assert all(a["checks"].values())
    assert len(a["checks"]) == 9


def test_control_arm_values_match_frozen_o45():
    a = _j("O46_ARM_SCOPE.json")
    o45 = json.loads((O45 / "O45_ARMS.json").read_text(encoding="utf-8"))
    assert a["source_frozen_values"]["control_R_Q_T_c"] == o45["control_arm"]["R_Q_T_c"]
    assert abs(a["source_frozen_values"]["control_psi_over_psi_min"]
               - o45["control_arm"]["psi_over_psi_min"]) < 1e-18
    assert o45["primary_arm"]["R_Q"] is None


def test_arm_matrix_keeps_primary_and_control_separate():
    a = _j("O46_ARM_SCOPE.json")
    items = {r["item"]: r for r in a["rows"]}
    assert items["Q"]["primary"] == 0.0
    assert items["D"]["primary"] == 0.0
    assert "TANIMSIZ" in items["R_Q(T_c)"]["primary"]
    assert items["fiziksel esdegerlik"]["control"] == "KANITLANMAMIS"
    assert len(a["rules"]) == 4


# ------------------------------------------------------------------ 5. S1 karari

def test_s1_verdict_is_not_admissible_in_current_model():
    d = _j("O46_S1_ONKOSUL.json")
    assert d["verdict"] == "NOT_ADMISSIBLE_IN_CURRENT_MODEL"
    assert d["verdict"] in o46.S1_VERDICTS
    assert set(d["allowed_verdicts"]) == set(o46.S1_VERDICTS)


def test_s1_is_suspended_and_not_presented_as_validated_continuation():
    d = _j("O46_S1_ONKOSUL.json")
    assert d["s1_status_after_decision"] == "SUSPENDED_PENDING_PREREQUISITE"
    assert "dogrulanmis devami" in d["must_not_be_presented_as"]


def test_s1_rationale_chain_links_to_existing_claims():
    d = _j("O46_S1_ONKOSUL.json")
    ids = {c["id"] for c in _j("O46_ADMISSIBILITY_LEDGER.json")["claims"]}
    assert len(d["rationale"]) == 6
    for r in d["rationale"]:
        assert r["support"] and set(r["support"]) <= ids
    assert set(d["evidence_chain"]) <= ids


def test_s1_conditional_routes_are_three_and_explicit():
    d = _j("O46_S1_ONKOSUL.json")
    assert [c["id"] for c in d["what_would_make_it_conditional"]] == [
        "A-QUANTUM-VARIANCE", "B-EXPLICIT-BIAS", "C-ENVIRONMENTAL"]
    for c in d["what_would_make_it_conditional"]:
        assert c["missing"] and c["type"]


def test_s1_decision_declares_what_it_is_not():
    d = _j("O46_S1_ONKOSUL.json")
    assert len(d["not_a_claim"]) == 4
    assert any("olanaksizlik" in x for x in d["not_a_claim"])
    assert any("yoklugunu iddia ETMEZ" in x for x in d["not_a_claim"])


# --------------------------------------------------------- 6. sonraki arastirma sorusu

def test_next_question_text_and_id():
    n = _j("O46_NEXT_QUESTION.json")
    assert n["id"] == "Q46-PSI-SEED-DERIVATION"
    for phrase in ("kanonik eylem", "kuantum varyansi", "klasik etkin tohum", "kontrollu yaklasim"):
        assert phrase in n["question"]
    assert n["relation_to_S1"].startswith("PREREQUISITE")


def test_next_question_inputs_mark_missing_ones():
    n = _j("O46_NEXT_QUESTION.json")
    assert len(n["inputs"]) == 10
    statuses = [i["status"] for i in n["inputs"]]
    assert statuses.count("MISSING_INPUT") == 6
    assert statuses.count("PRESENT") == 3
    assert n["inputs_missing"] == 6
    missing = [i for i in n["inputs"] if i["status"] == "MISSING_INPUT"]
    assert all(i["item"] for i in missing)


def test_next_question_forbids_predefined_result_and_separates_extension():
    n = _j("O46_NEXT_QUESTION.json")
    assert "onceden belirlenmeyecektir" in n["predefined_result_guard"]
    assert n["model_extension_branch"]["id"] == "Q46X-MODEL-EXTENSION"
    assert "AYRI GELECEK ARASTIRMA KOLU" in n["model_extension_branch"]["status"]


def test_next_question_is_falsifiable():
    n = _j("O46_NEXT_QUESTION.json")
    assert len(n["falsifiability"]) >= 2
    assert len(n["required_method_choices"]) == 4


# ---------------------------------------------------------------------- 7. defter

def test_ledger_has_25_claims_with_unique_ids():
    l = _j("O46_ADMISSIBILITY_LEDGER.json")
    assert l["n_claims"] == 25
    ids = [c["id"] for c in l["claims"]]
    assert len(set(ids)) == 25
    assert ids[0] == "O46-L01" and ids[-1] == "O46-L25"
    assert l["ids_unique"] is True


def test_every_claim_has_the_eight_required_fields():
    need = {"id", "statement", "source", "arm_scope", "evidence", "assumptions",
            "limitations", "label"}
    for c in _j("O46_ADMISSIBILITY_LEDGER.json")["claims"]:
        assert need <= set(c), c["id"]
        assert all(str(c[k]).strip() for k in need), c["id"]
        assert c["arm_scope"] in o46.ARM_SCOPES
        assert c["label"] in o46.LABELS


def test_ledger_labels_and_scope_counts_are_consistent():
    l = _j("O46_ADMISSIBILITY_LEDGER.json")
    assert sum(l["label_counts"].values()) == 25
    assert sum(l["scope_of_claims"].values()) == 25
    assert l["source_mechanisms_in_canonical_model"] == 0


def test_ledger_claims_cite_main_tex_or_a_frozen_json():
    l = _j("O46_ADMISSIBILITY_LEDGER.json")
    for c in l["claims"]:
        assert ("main.tex" in c["source"]) or ("validation/" in c["source"]) or ("bu paket" in c["source"])


def test_o45_ledger_is_untouched():
    o45 = json.loads((O45 / "O45_LEDGER.json").read_text(encoding="utf-8"))
    assert o45["n_claims"] == 45
    man = json.loads((O45 / "SHA256_MANIFEST_O45.json").read_text(encoding="utf-8"))
    entry = [f for f in man["files"] if f["path"].endswith("O45_LEDGER.json")][0]
    assert _sha(O45 / "O45_LEDGER.json") == entry["sha256"]


# ------------------------------------------------------- 8. invariantlar ve provenance

def test_invariants_gates_and_boundaries_unchanged():
    inv = _j("O46_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED" and inv["p01"] == "NOT STARTED"
    assert inv["p01_v1_0_hash_unchanged"] is True and inv["p01_v1_1_opened"] is False
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}


def test_invariants_no_previous_evidence_overwritten():
    inv = _j("O46_INVARIANTS.json")
    assert inv["previous_evidence_overwritten"] is False
    assert inv["prior_packages_read_only"] is True
    assert inv["o45_claims_modified"] is False
    assert inv["new_physics_introduced"] is False


def test_provenance_verdict_is_full_verification():
    p = _j("O46_PROVENANCE.json")
    assert p["verdict"] == "TAM DOGRULANDI"
    assert p["failing_checks"] == []
    assert len(p["decisive_checks"]) == 9


def test_provenance_confirms_o45_commit_and_scope():
    p = _j("O46_PROVENANCE.json")
    assert p["o45_commit"] == o46.O45_COMMIT
    assert p["checks"]["o45_parent_is_a443"]["match"] is True
    assert p["checks"]["o45_change_scope"]["added"] == 36
    assert p["checks"]["o45_change_scope"]["modified"] == 0
    assert p["checks"]["o45_change_scope"]["deleted"] == 0
    assert p["checks"]["o45_manifest_hashes"]["mismatches"] == 0


def test_provenance_excludes_its_own_package_from_dirty_scan():
    p = _j("O46_PROVENANCE.json")
    assert p["checks"]["o4_o45_packages_untouched"]["unexpected_lines"] == []
    assert "v2.7.11" not in json.dumps(p["checks"]["o4_o45_packages_untouched"])


def test_provenance_is_documented_as_separate():
    p = _j("O46_PROVENANCE.json")
    assert "HICBIR fiziksel iddia icermez" in p["separation"]


# --------------------------------------------------------------- 9. olgunluk olcutu

def test_completion_percentage_is_engineering_only():
    c = _j("O46_COMPLETION.json")
    assert c["engineering_maturity_pct"] == 87.0
    assert c["physical_input_completeness_pct"] == 35.0
    assert "DEGILDIR" in c["definition"]
    assert c["missing_input_count"] == 6
    assert len(c["components"]) == 5
    assert abs(sum(x["weight"] for x in c["components"]) - 1.0) < 1e-9


def test_completion_matches_component_scores():
    c = _j("O46_COMPLETION.json")
    eng = sum(x["score"] * x["weight"] for x in c["components"])
    assert round(100 * eng, 1) == c["engineering_maturity_pct"]


# ------------------------------------------------------------- 10. main ve manifest

def test_main_summary_fields():
    m = _j("O46_MAIN.json")
    assert m["no_simulation"] is True and m["no_ode_solution"] is True
    assert m["no_wide_scan"] is True and m["no_new_physics"] is True
    assert m["s1_verdict"] == "NOT_ADMISSIBLE_IN_CURRENT_MODEL"
    assert m["next_research_question"] == "Q46-PSI-SEED-DERIVATION"
    assert m["next_question_is_prerequisite_of_s1"] is True
    assert m["sections"]["source_map_entries"] == 28
    assert m["sections"]["claims"] == 25


def test_manifest_txt_lists_every_package_file():
    p = PKG / o46.MANIFEST_NAME
    assert p.exists() and p.name.endswith(".txt")
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    disk = sorted(str(x.relative_to(ROOT)) for x in PKG.rglob("*")
                  if x.is_file() and "__pycache__" not in x.parts and x.name != o46.MANIFEST_NAME)
    listed = sorted(ln.split("  ", 1)[1] for ln in lines)
    assert listed == disk
    for ln in lines:
        h, rel = ln.split("  ", 1)
        assert _sha(ROOT / rel) == h, rel


def test_manifest_verification_object_in_main():
    m = _j("O46_MAIN.json")["manifest"]
    assert m["all_match"] is True and m["mismatches"] == 0 and m["n_entries"] == len(
        [1 for x in PKG.rglob("*") if x.is_file() and "__pycache__" not in x.parts
         and x.name != o46.MANIFEST_NAME])


# ------------------------------------------------------------------- 11. raporlar

def test_seven_reports_exist_and_are_substantial():
    mds = sorted(PKG.glob("*.md"))
    assert len(mds) == 7
    for p in mds:
        assert p.stat().st_size > 3000, p.name


def test_reports_have_no_placeholders():
    for p in sorted(PKG.glob("*.md")):
        t = p.read_text(encoding="utf-8")
        for token in ("TODO", "TBD", "FIXME", "lorem ipsum"):
            assert token not in t, p.name


def test_main_report_has_the_five_completion_headings():
    t = (PKG / "RAPOR_O46_PSI_SEED_ADMISSIBILITY.md").read_text(encoding="utf-8")
    for head in ("### Tamamlananlar", "### Kalanlar", "### S1 önkoşul kararı",
                 "### Bir sonraki araştırma sorusu", "### Mühendislik/nümerik doğrulama olgunluğu"):
        assert head in t


def test_main_report_states_boundaries():
    t = (PKG / "RAPOR_O46_PSI_SEED_ADMISSIBILITY.md").read_text(encoding="utf-8")
    assert "NOT MET" in t and "KAPALI" in t and "BAŞLAMADI" in t
    assert "NOT_ADMISSIBLE_IN_CURRENT_MODEL" in t
    assert "fiziksel doğrulama değildir" in t


def test_equation_report_cites_line_numbers_and_answers_the_key_question():
    t = (PKG / "KANONIK_EYLEM_VE_KAYNAK_DENETIMI_O46.md").read_text(encoding="utf-8")
    for ref in ("main.tex:418", "main.tex:5175", "main.tex:1085", "main.tex:445"):
        assert ref in t
    assert "Değişmez bir altuzaydır" in t


def test_quantum_report_separates_mean_and_variance():
    t = (PKG / "KUANTUM_VAKUM_VE_KLASIK_TOHUM_AYRIMI_O46.md").read_text(encoding="utf-8")
    assert "⟨ψ⟩" in t and "⟨ψ²⟩" in t
    assert "MISSING_INPUT" in t
    assert "yasaklanan çıkarımlar" in t.lower()


def test_s1_report_states_the_verdict_and_conditional_routes():
    t = (PKG / "S1_ONKOSUL_KARARI_O46.md").read_text(encoding="utf-8")
    assert "NOT_ADMISSIBLE_IN_CURRENT_MODEL" in t
    assert "SUSPENDED_PENDING_PREREQUISITE" in t
    assert "A-QUANTUM-VARIANCE" in t and "C-ENVIRONMENTAL" in t


def test_next_question_report_lists_all_inputs():
    t = (PKG / "SONRAKI_ARASTIRMA_SORUSU_O46.md").read_text(encoding="utf-8")
    for i in ("I1", "I5", "I10"):
        assert f"`{i}`" in t
    assert t.count("MISSING_INPUT") >= 6
    assert "Q46-PSI-SEED-DERIVATION" in t


def test_arm_scope_report_keeps_the_two_arms_apart():
    t = (PKG / "BIRINCIL_KONTROL_KOLU_KAPSAM_MATRISI_O46.md").read_text(encoding="utf-8")
    assert "Birincil kanonik kol" in t and "Pertürbasyon kontrol kolu" in t
    assert "KANITLANMAMIS" in t
    assert "0/0" in t


def test_provenance_report_is_separate_from_science():
    t = (PKG / "PROVENANCE_DENETIMI_O46.md").read_text(encoding="utf-8")
    assert "bilimsel sonuç içermez" in t
    assert "TAM DOGRULANDI" in t
    assert "36 ekleme / 0 değişiklik / 0 silme" in t
