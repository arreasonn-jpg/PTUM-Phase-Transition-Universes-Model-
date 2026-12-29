#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q48 paketi icin salt-okunur koruma testleri.

Bu dosya HICBIR dosyayi yazmaz, modulu calistirmaz, onceki paketlere dokunmaz.
Amac: Q48 iddialarinin, kapsam sinirlarinin ve tutarliliginin korunmasi.
"""

from __future__ import annotations

import hashlib
import json
import re
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.14_q48_osm_renormalized_definition"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q48_renormalization.py"
MANIFEST = PKG / "Q48_SHA256_MANIFEST.txt"

SCHEMA = "ptum.q48/v1.0"
VERDICTS = {"FORMAL_OPERATOR_DEFINED", "RENORMALIZED_OPERATOR_DEFINED",
            "RENORMALIZATION_INCOMPLETE", "PHYSICAL_EXPECTATION_UNDEFINED",
            "OPERATOR_NOT_PHYSICALLY_SPECIFIED"}
MISSING_CLASSES = {"CANONICAL_THEORY_COMPLETION", "QUANTUM_STATE_DETERMINATION",
                   "SCHEME_AND_OPERATOR_BASIS", "THERMAL_COSMOLOGICAL_HISTORY",
                   "WILSON_COEFFICIENT_FIXING", "FUTURE_MODEL_EXTENSIONS"}

JSON_FILES = [
    "Q48_PROVENANCE.json", "Q48_SOURCE_MAP.json", "Q48_OPERATOR_DEFINITION.json",
    "Q48_RENORMALIZATION_MAP.json", "Q48_OPERATOR_MIXING_LEDGER.json",
    "Q48_SOURCE_TERM_RENORMALIZATION.json", "Q48_EXPECTATION_VALUE_REQUIREMENTS.json",
    "Q48_LEVELS.json", "Q48_RECONCILIATION.json", "Q48_MISSING_INPUTS.json",
    "Q48_INVARIANTS.json", "Q48_CLAIM_LEDGER.json", "Q48_COMPLETION.json",
    "Q48_NUMERIC_IDENTITIES.json", "Q48_MAIN.json",
]

MD_FILES = [
    "RAPOR_Q48_RENORMALIZED_OPERATOR.md",
    "KANONIK_OSM_OPERATOR_TANIMI_Q48.md",
    "OPERATOR_RENORMALIZASYONU_Q48.md",
    "KARISIM_DEFTERI_Q48.md",
    "PSI_KAYNAK_TERIMI_RENORMALIZASYONU_Q48.md",
    "VAKUM_VE_TERMAL_BEKLENTI_Q48.md",
    "Q47_KARAR_UZLASTIRMASI_Q48.md",
    "EKSIK_GIRDI_VE_SONRAKI_SORU_Q48.md",
]

CLOSING_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Formal operatör tanımı",
    "## Renormalize operatör durumu", "## Fiziksel beklenti değeri durumu",
    "## Q47 kararının güncel durumu", "## Sonraki araştırma sorusu",
    "## Mühendislik/nümerik doğrulama olgunluğu (%)",
]


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries() -> list[tuple[str, str]]:
    out = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, rel = line.split("  ", 1)
        out.append((digest.strip(), rel.strip()))
    return out


# --------------------------------------------------------------- 1. varlik

def test_package_and_files_exist():
    assert PKG.is_dir()
    for name in JSON_FILES:
        assert (PKG / name).is_file(), name
    for name in MD_FILES:
        assert (PKG / name).is_file(), name
    assert MODULE.is_file()
    assert MANIFEST.is_file()


def test_all_json_are_valid_and_tagged():
    for name in JSON_FILES:
        payload = load(name)
        assert payload.get("schema") == SCHEMA, name
        assert "generated_utc" in payload, name


# ------------------------------------------------------------- 2. manifest

def test_manifest_matches_disk_exactly():
    on_disk = {
        str(p.relative_to(ROOT))
        for p in PKG.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST.name
    }
    listed = {rel for _d, rel in manifest_entries()}
    assert listed == on_disk
    assert MANIFEST.name not in listed


def test_manifest_hashes_match():
    bad = [rel for digest, rel in manifest_entries() if sha256(ROOT / rel) != digest]
    assert bad == []


# ------------------------------------------------------------ 3. provenance

def test_provenance_fully_verified():
    prov = load("Q48_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["failing_checks"] == []
    assert prov["head_expected"] == "1b52630"
    assert prov["q47_commit"] == "1b52630"
    assert prov["q47_parent"] == "2011a29"


def test_provenance_prior_manifests():
    prov = load("Q48_PROVENANCE.json")
    for key, expected in (("o45_manifest", 34), ("o46_manifest", 19),
                          ("o47_manifest", 26), ("q47_manifest", 19)):
        entry = prov["checks"][key]
        assert entry["observed"] == expected
        assert entry["mismatches"] == 0
        assert entry["match"] is True


def test_provenance_frozen_hashes_and_clean_prior_packages():
    prov = load("Q48_PROVENANCE.json")
    assert prov["checks"]["tex_hash"]["match"] is True
    assert prov["checks"]["sim_hash"]["match"] is True
    assert prov["checks"]["prereg_hash"]["match"] is True
    assert prov["checks"]["prior_packages_untouched"]["match"] is True
    assert prov["checks"]["prior_packages_untouched"]["unexpected_lines"] == []


def test_prior_package_manifests_still_intact():
    checks = [
        (ROOT / "validation/v2.7.12_o47_z2_source_reconciliation/O47_SHA256_MANIFEST.txt", 26),
        (ROOT / "validation/v2.7.13_q47_cf_provenance/Q47_SHA256_MANIFEST.txt", 19),
    ]
    for path, expected in checks:
        entries = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            digest, rel = line.split("  ", 1)
            entries.append((digest.strip(), rel.strip()))
        assert len(entries) == expected, path.name
        assert [rel for d, rel in entries if sha256(ROOT / rel) != d] == []


# ----------------------------------------------------------- 4. kaynak haritasi

def test_source_map_anchors_all_resolve():
    smap = load("Q48_SOURCE_MAP.json")
    assert smap["n_entries"] == 37
    assert smap["all_tokens_ok"] is True
    assert smap["missing_tokens"] == []
    assert smap["purpose"].startswith("Q48")
    for entry in smap["entries"]:
        assert entry["file"] == "main.tex"
        assert 1 <= entry["line"] <= smap["tex_lines"]
        assert entry["tokens_ok"] is True
        for token in entry["required_tokens"]:
            assert token in entry["text"], (entry["id"], token)


def test_source_map_needles_unique_in_tex():
    lines = TEX.read_text(encoding="utf-8").splitlines()
    smap = load("Q48_SOURCE_MAP.json")
    seen = {}
    for entry in smap["entries"]:
        needle = entry["kind"]
        assert needle not in seen or seen[needle] == entry["line"]
        seen[needle] = entry["line"]
    # capa satirlari gercekten var ve bos degil
    for entry in smap["entries"]:
        assert lines[entry["line"] - 1].strip()


def test_key_anchor_lines_contain_expected_text():
    lines = TEX.read_text(encoding="utf-8").splitlines()
    expectations = {
        2157: "dimensionless flavour matrices",
        2181: "dimension-five fermion operator is odd",
        2255: r"U_{{\rm SM},Y}=",
        2356: r"[C_f]",
        2358: "dimension-five EFT interaction",
        2448: "quantum trace anomalies",
        5757: "not a completed renormalization prescription",
        5976: "need not be positive",
    }
    for line, token in expectations.items():
        assert token in lines[line - 1], (line, token)
    # operator tanimi 2149'da baslar, monomlar 2150-2156 araligindadir
    window = "\n".join(lines[2148:2156])
    assert r"\mathcal{O}_{\rm SM}={}&" in window
    for token in (r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R",
                  r"\bar L_L C_e H e_R", r"\mathrm{h.c.}"):
        assert token in window, token
    # MS-bar semasi 337-341 araliginda
    window = "\n".join(lines[336:341])
    assert "overline{\\rm MS}" in window
    assert r"\mu_R" in window


# ------------------------------------------------- 5. Level A: operator tanimi

def test_operator_definition_level_a_complete():
    op = load("Q48_OPERATOR_DEFINITION.json")
    assert op["level"] == "A"
    assert op["level_A_status"] == "TAMAM"
    assert op["n_monomials"] == 3
    assert op["includes_hc"] is True
    expr = op["expression"]
    for token in ("C_d", "C_u", "C_e", "h.c.", "Htilde", "Qbar", "Lbar"):
        assert token in expr
    assert op["source"].startswith("main.tex:")


def test_operator_definition_four_way_classification():
    op = load("Q48_OPERATOR_DEFINITION.json")
    four = op["four_way_classification"]
    assert set(four) == {"explicitly_defined_in_text", "used_but_not_fully_defined",
                         "generic_sm_structure", "ptum_specific_missing_physical_inputs"}
    for key, items in four.items():
        assert len(items) >= 2, key
        for item in items:
            assert item  # sozluk dolu


def test_operator_definition_flavour_size_not_assumed():
    op = load("Q48_OPERATOR_DEFINITION.json")
    flav = op["flavour_structure"]
    assert flav["size_stated_for_C"] is False
    assert flav["size_stated_for_Y"] is True
    assert flav["assumed_by_this_package"] is None
    assert "3x3" not in flav["textual"]


def test_operator_definition_hermiticity_and_normalisation():
    op = load("Q48_OPERATOR_DEFINITION.json")
    assert op["hermiticity"]["verified_numerically"] is True
    norm = op["coefficient_normalization"]
    assert "yok" in norm["extra_factors"]
    assert norm["dimension"]["total"] == 4


# --------------------------------------------- 6. Level B: renormalizasyon

def test_renormalization_map_requirements():
    ren = load("Q48_RENORMALIZATION_MAP.json")
    assert ren["level"] == "B"
    assert ren["canonical_dimension"] == 4
    assert ren["n_requirements"] == 12
    assert ren["n_missing"] == 9
    assert ren["n_satisfied"] == 3
    assert ren["level_B_status"] == "EKSIK"
    ids = [r["id"] for r in ren["requirements"]]
    assert ids == [f"R{i:02d}" for i in range(1, 13)]


def test_renormalization_map_no_numeric_coefficients():
    ren = load("Q48_RENORMALIZATION_MAP.json")
    assert ren["renormalization_formula"]["usable_in_this_package"] is False
    assert ren["renormalization_formula"]["no_numeric_assignment"] == {
        "Z_O": False, "Z_Oi": False, "gamma_O": False}
    assert ren["anomalous_dimension"]["status"] == "MISSING_INPUT"
    assert ren["scheme"]["for_O_SM"] == "MISSING_INPUT"
    # sema yalnizca skaler CW potansiyelinde kullanilir
    assert "MS-bar" in ren["scheme"]["used_in_text"]
    assert ren["scheme"]["source"].startswith("main.tex:")


def test_renormalization_map_basis_counting():
    ren = load("Q48_RENORMALIZATION_MAP.json")
    counting = ren["operator_basis_counting"]
    assert counting["n_complex_flavor_operators"] == 27
    assert counting["computed_in_text"] is False
    assert any("3" in a for a in counting["assumptions"])


# ----------------------------------------------------- 7. karisim defteri

def test_mixing_ledger_structure():
    mix = load("Q48_OPERATOR_MIXING_LEDGER.json")
    assert mix["n_basis_elements"] == 9
    assert [b["id"] for b in mix["basis"]] == [f"M{i:02d}" for i in range(1, 10)]
    assert mix["mandatory_mixing"] == ["M04"]
    assert mix["no_mixing_computed"] is True


def test_mixing_ledger_not_presented_as_result():
    mix = load("Q48_OPERATOR_MIXING_LEDGER.json")
    assert "VARSAYILAN SONUC DEGILDIR" in mix["purpose"]
    assert mix["not_assumed"]
    for element in mix["basis"]:
        assert element["computed_in_text"] is False
    assert len(mix["requirements_for_mixing"]) == 5


def test_mixing_ledger_flavour_gap_recorded():
    mix = load("Q48_OPERATOR_MIXING_LEDGER.json")
    gap = mix["textual_gap"]
    assert "4 kez" in gap
    assert "YOKTUR" in gap
    flav = mix["flavour_mixing_status"]
    assert "2186" in flav["sources"][2]
    assert flav["assumed_by_this_package"] is None


# --------------------------------------------- 8. psi kaynak terimi

def test_source_term_five_questions_answered():
    src = load("Q48_SOURCE_TERM_RENORMALIZATION.json")
    assert src["n_questions"] == 5
    assert len(src["answers"]) == 5
    assert src["expression"] == "L_int^R = -(psi_R/Lambda_R) [O_SM]_R(mu)"
    statuses = [a["status"] for a in src["answers"]]
    assert statuses.count("MISSING_INPUT") == 4
    assert statuses.count("KISMI") == 1
    assert src["n_missing"] == 4
    assert src["n_partial"] == 1


def test_source_term_answers_are_specific():
    src = load("Q48_SOURCE_TERM_RENORMALIZATION.json")
    joined = " ".join(a["answer"] for a in src["answers"])
    assert "Z_psi^{1/2}" in joined          # psi renorm etkisi
    assert "KOSMAZ" in joined               # Lambda EFT icinde kosmaz
    assert "HAYIR" in joined                # 5. sorunun yaniti
    assert len(src["consistency_requirements"]) == 5
    assert "URETILMEMISTIR" in src["not_computed"]


# ------------------------------------------ 9. beklenti degerleri (Level C)

def test_expectation_four_concepts():
    ev = load("Q48_EXPECTATION_VALUE_REQUIREMENTS.json")
    assert ev["n_concepts"] == 4
    assert [c["id"] for c in ev["concepts"]] == ["EV1", "EV2", "EV3", "EV4"]
    assert ev["level_C_status"] == "TANIMSIZ"
    assert "hicbir deger VARSAYILMAMISTIR" in ev["no_value_assumed"]


def test_expectation_statuses():
    ev = load("Q48_EXPECTATION_VALUE_REQUIREMENTS.json")
    by_id = {c["id"]: c for c in ev["concepts"]}
    assert by_id["EV1"]["status"] == "TANIMSIZ"
    assert by_id["EV2"]["status"] == "TANIMSIZ"
    assert by_id["EV3"]["status"].startswith("KISMI")
    assert by_id["EV4"]["status"].startswith("KISMI")


def test_expectation_thermal_difference_and_history():
    ev = load("Q48_EXPECTATION_VALUE_REQUIREMENTS.json")
    diff = ev["thermal_difference"]
    assert diff["expression"] == "Delta<O_SM>_R = <O_SM>_T,R - <O_SM>_0,R"
    assert "eps^(T)" in diff["written_form_in_text"]
    scheme = diff["scheme_discussion"]
    assert scheme["proven_in_text"] is False
    assert "ONDE GELEN" in scheme["reduces_scheme_dependence"]
    assert ev["ptum_history"]["thermal_history_defined"] is False
    assert ev["ptum_history"]["higgs_history_defined"] is False


def test_expectation_higgs_context_is_formal_only():
    ev = load("Q48_EXPECTATION_VALUE_REQUIREMENTS.json")
    higgs = ev["higgs_and_condensates"]
    assert higgs["v_h"]["defined"] is False
    assert higgs["ew_transition"]["defined"] is False
    assert higgs["fermion_condensate"]["defined"] == "KISMI"


# ------------------------------------------------------- 10. seviye ayrimi

def test_levels_are_separated():
    lev = load("Q48_LEVELS.json")
    assert [l["level"] for l in lev["levels"]] == ["A", "B", "C"]
    assert lev["summary"] == {"A": "TAMAM", "B": "EKSIK", "C": "TANIMSIZ"}
    for entry in lev["levels"]:
        assert entry["completed"] and entry["missing"]
    assert "HESAPLANABILIR oldugu anlamina GELMEZ" in lev["key_rule"]


# --------------------------------------------------- 11. Q47 uzlastirmasi

def test_q48_verdict_and_q47_unchanged():
    rec = load("Q48_RECONCILIATION.json")
    assert rec["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert rec["q48_verdict"] in VERDICTS
    assert rec["q47_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert rec["q47_verdict_changed"] is False
    assert set(rec["q48_verdict_options"]) == VERDICTS


def test_reconciliation_progression():
    rec = load("Q48_RECONCILIATION.json")
    prog = rec["progression"]
    assert prog["FORMAL_OPERATOR_DEFINED"]["achieved"] is True
    assert prog["RENORMALIZED_OPERATOR_DEFINED"]["achieved"] is False
    assert prog["RENORMALIZATION_INCOMPLETE"]["achieved"] is True
    assert len(rec["why_not_upgrade"]) >= 4
    assert "SUSPENDED_PENDING_PREREQUISITE" in rec["s1_status"]


def test_reconciliation_invariants():
    rec = load("Q48_RECONCILIATION.json")
    inv = rec["invariants_unchanged"]
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["pr_state"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["claims_prior"] == {"o45": 45, "o46": 25, "o47": 23, "q47": 24}


# ----------------------------------------------------- 12. eksik girdiler

def test_missing_inputs_counts_and_classes():
    mi = load("Q48_MISSING_INPUTS.json")
    assert mi["n_items"] == 14
    assert len(mi["items"]) == 14
    assert set(mi["class_counts"]) == MISSING_CLASSES
    assert mi["class_counts"] == {"CANONICAL_THEORY_COMPLETION": 2,
                                  "QUANTUM_STATE_DETERMINATION": 2,
                                  "SCHEME_AND_OPERATOR_BASIS": 3,
                                  "THERMAL_COSMOLOGICAL_HISTORY": 2,
                                  "WILSON_COEFFICIENT_FIXING": 3,
                                  "FUTURE_MODEL_EXTENSIONS": 2}
    for item in mi["items"]:
        assert item["class"] in MISSING_CLASSES
        assert item["input"] and item["why"] and item["decisiveness"]


def test_missing_inputs_next_question():
    mi = load("Q48_MISSING_INPUTS.json")
    nq = mi["next_question"]
    assert nq["name"] == "Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION"
    assert nq["candidates_considered"] == 3
    assert len(nq["deferred"]) == 2
    assert "Z_O" in mi["critical_first"][0] or "MI-05" in mi["critical_first"][0]


# ------------------------------------------------------- 13. kanit defteri

def test_claim_ledger_required_fields():
    led = load("Q48_CLAIM_LEDGER.json")
    assert led["n_claims"] == 26
    assert led["ids_unique"] is True
    required = set(led["required_fields"])
    assert required == {"id", "mathematical_expression", "source", "evidence_type",
                        "renormalization_assumption", "physical_scope", "uncertainty",
                        "decision_label"}
    for claim in led["claims"]:
        for field in required:
            value = claim[field]
            assert value not in (None, ""), (claim["id"], field)
        assert claim["decision_label_code"] in {"MP", "NR", "AD", "CS", "UNRESOLVED", "RETRACTED"}
        assert claim["source"]


def test_claim_ledger_labels_and_prior_counts():
    led = load("Q48_CLAIM_LEDGER.json")
    assert led["relation_to_prior"] == {"o45": 45, "o46": 25, "o47": 23, "q47": 24,
                                        "modified": False}
    counts = led["label_counts"]
    assert counts["MATHEMATICALLY_PROVEN"] >= 5
    assert counts["NUMERICALLY_REPRODUCED"] >= 3
    assert counts["RETRACTED"] == 0
    assert counts["UNRESOLVED"] == 0


def test_claim_ledger_has_no_mixing_result():
    led = load("Q48_CLAIM_LEDGER.json")
    for claim in led["claims"]:
        if claim["id"] == "Q48-L11":
            assert "ZORUNLUDUR" in claim["statement"]
            assert "hesaplanmadi" in claim["renormalization_assumption"].lower()
        text = claim["statement"].lower()
        assert "karisim katsayisi hesaplandi" not in text


# ----------------------------------------------------------- 14. degismezler

def test_invariants_no_numeric_assignment():
    inv = load("Q48_INVARIANTS.json")
    assert inv["numeric_assignments"] == 0
    audit = inv["numeric_assignment_audit"]
    assert set(audit) >= {"C_f", "Lambda", "<O_SM>", "Z_O", "Z_Oi", "gamma_O"}
    for symbol, entry in audit.items():
        assert entry["assigned"] is False, symbol
    for flag in ("no_simulation", "no_ode_solution", "no_parameter_scan", "no_new_physics",
                 "no_new_parameter_added", "no_new_source_term_added"):
        assert inv[flag] is True, flag


def test_invariants_frozen_anchors():
    inv = load("Q48_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["p01_v1_1_opened"] is False
    assert inv["p01_v1_0_hash_unchanged"] is True
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}


# ------------------------------------------------------------ 15. olgunluk

def test_completion_weights_and_percentage():
    comp = load("Q48_COMPLETION.json")
    assert abs(comp["weight_sum"] - 1.0) < 1e-9
    assert comp["engineering_maturity_pct"] == 90.0
    zero = [c for c in comp["components"] if c["score"] == 0.0]
    assert len(zero) == 2
    assert any("Z_O" in c["component"] for c in zero)
    assert any("beklenti" in c["component"].lower() for c in zero)
    assert "MUHENDISLIK" in comp["definition"] or "muh" in comp["definition"].lower()


def test_completion_percentage_is_engineering_only():
    comp = load("Q48_COMPLETION.json")
    assert "fiziksel gercekligine dair bir puan DEGILDIR" in comp["definition"]
    assert comp["warning"]
    assert comp["anchors_ok"] is True
    assert comp["n_anchors"] == 37


# -------------------------------------------------- 16. numerik kimlikler

def test_numeric_identities_pass():
    num = load("Q48_NUMERIC_IDENTITIES.json")
    assert num["n_checks"] == 6
    assert num["all_passed"] is True
    assert num["failing"] == []
    by_id = {c["id"]: c for c in num["checks"]}
    for key in ("N0", "N1", "N2", "N3"):
        assert by_id[key]["max_abs_diff"] <= by_id[key]["tolerance"]
    assert by_id["N5"]["ok"] is True
    assert by_id["N5"]["coefficient_dim"] == -1


def test_numeric_identities_chirality_no_factor_two():
    num = load("Q48_NUMERIC_IDENTITIES.json")
    by_id = {c["id"]: c for c in num["checks"]}
    assert "2 carpani YOKTUR" in by_id["N2"]["note"]
    assert by_id["N3"]["max_rel_diff"] <= by_id["N3"]["tolerance"]
    assert by_id["N4"]["limit_zero_at_z40"] is True
    assert by_id["N4"]["tail_decreasing"] is True
    assert "PTUM parametresi" in num["no_physics_input"]


# ------------------------------------------------------------- 17. MD'ler

def test_markdown_files_have_closing_headings():
    for name in MD_FILES:
        text = (PKG / name).read_text(encoding="utf-8")
        for heading in CLOSING_HEADINGS:
            assert heading in text, (name, heading)


def test_markdown_reports_turkish_and_verdict():
    rapor = (PKG / "RAPOR_Q48_RENORMALIZED_OPERATOR.md").read_text(encoding="utf-8")
    assert "RENORMALIZATION_INCOMPLETE" in rapor
    assert "OPERATOR_NOT_PHYSICALLY_SPECIFIED" in rapor
    assert any(ord(c) > 127 for c in rapor)  # Turkce karakterler korunmus
    uzlas = (PKG / "Q47_KARAR_UZLASTIRMASI_Q48.md").read_text(encoding="utf-8")
    assert "DEĞİŞMEDİ" in uzlas


def test_markdown_contains_required_sections():
    kanonik = (PKG / "KANONIK_OSM_OPERATOR_TANIMI_Q48.md").read_text(encoding="utf-8")
    assert "dimensionless flavour matrices" in kanonik
    assert "VARSAYMAZ" in kanonik
    psi = (PKG / "PSI_KAYNAK_TERIMI_RENORMALIZASYONU_Q48.md").read_text(encoding="utf-8")
    for i in range(1, 6):
        assert f"Soru {i} " in psi
    eksik = (PKG / "EKSIK_GIRDI_VE_SONRAKI_SORU_Q48.md").read_text(encoding="utf-8")
    assert "Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION" in eksik
    assert "MI-14" in eksik


# ---------------------------------------------------------- 18. ana ozet

def test_main_summary_consistency():
    main = load("Q48_MAIN.json")
    s = main["sections"]
    assert s["provenance"] == "TAM DOGRULANDI"
    assert s["anchors"] == 37
    assert s["monomials"] == 3
    assert s["renorm_requirements"] == 12
    assert s["renorm_missing"] == 9
    assert s["mixing_basis"] == 9
    assert s["source_questions"] == 5
    assert s["expectation_concepts"] == 4
    assert s["levels"] == {"A": "TAMAM", "B": "EKSIK", "C": "TANIMSIZ"}
    assert s["claims"] == 26
    assert s["missing_inputs"] == 14
    assert s["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert s["q47_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert s["numeric_checks"] == 6
    assert s["numeric_all_passed"] is True
    assert s["engineering_maturity_pct"] == 90.0
    assert main["q47_verdict_changed"] is False
    assert main["numeric_assignments"] == 0
    assert main["next_question"] == "Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION"


# ------------------------------------------------------------- 19. modul

def test_module_is_ascii_and_stdlib_only():
    source = MODULE.read_text(encoding="utf-8")
    bad = [i + 1 for i, line in enumerate(source.splitlines()) if any(ord(c) > 127 for c in line)]
    assert bad == []
    imports = set(re.findall(r"^(?:import|from)\s+([A-Za-z_][\w.]*)", source, re.M))
    allowed = {"__future__", "cmath", "datetime", "hashlib", "json", "math", "pathlib",
               "random", "subprocess", "sys"}
    assert imports <= allowed, imports - allowed


def test_module_supports_manifest_only_and_freezes_sha():
    source = MODULE.read_text(encoding="utf-8")
    assert '"--manifest-only"' in source
    assert "1b52630" in source
    assert "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa" in source
    assert "def main(" in source
    assert "raise SystemExit(main())" in source


def test_module_does_not_import_prior_packages():
    source = MODULE.read_text(encoding="utf-8")
    for name in ("v2.7.10_o45_scientific_closure", "v2.7.11_o46_psi_seed_admissibility",
                 "v2.7.12_o47_z2_source_reconciliation", "v2.7.13_q47_cf_provenance"):
        assert f"import {name}" not in source
        assert f"from {name}" not in source


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))
