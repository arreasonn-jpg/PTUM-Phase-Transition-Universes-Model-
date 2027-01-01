#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q51 birlesmis dim-5 baz ve bir-ilmek on kosullari icin salt-okunur testler.

Bu dosya HICBIR dosyayi yazmaz, modulu CALISTIRMAZ ve onceki paketlere dokunmaz.

KAPSAM UYARISI: bu testler operator UZAYININ, secim kurallarinin ve konvansiyonlarin
tutarliligini denetler; katsayilari, anormal boyutlari veya fiziksel gerceklesmeyi KANITLAMAZ.
"""

from __future__ import annotations

import hashlib
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.18_q51_combined_dim5_basis_prerequisites"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q51_combined_basis.py"
MANIFEST = PKG / "Q51_SHA256_MANIFEST.txt"
Q501 = ROOT / "validation/v2.7.17_q501_gauge_invariant_basis_correction"

SCHEMA = "ptum.q51/v1.0"
VERDICTS = {"COMBINED_BASIS_CLOSED", "COMBINED_BASIS_PARTIAL", "CROSS_SECTOR_MIXING_POSSIBLE",
            "CROSS_SECTOR_MIXING_COMPUTED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"}
LABELS = {"FORBIDDEN_BY_EXACT_SYMMETRY", "FORBIDDEN_BY_GAUGE_REPRESENTATION",
          "POSSIBLE_BY_SYMMETRY", "DIAGRAM_REQUIRED", "NOT_CLASSIFIABLE_FROM_CANONICAL_INPUTS"}
EXT = "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS"

JSON_FILES = [
    "Q51_PROVENANCE.json", "Q51_SOURCE_MAP.json", "Q51_FERMIONIC_INVENTORY.json",
    "Q51_BOSONIC_INVENTORY.json", "Q51_OUT_OF_SCOPE.json", "Q51_BLOCK_AUDIT.json",
    "Q51_DIAGRAM_FEASIBILITY.json", "Q51_CLOSURE_LADDER.json", "Q51_SCHEME_REQUIREMENTS.json",
    "Q51_Z_GAMMA_CONVENTIONS.json", "Q51_PRIOR_LINK.json", "Q51_NUMERIC_IDENTITIES.json",
    "Q51_VERDICT.json", "Q51_INVARIANTS.json", "Q51_CLAIM_LEDGER.json",
    "Q51_COMPLETION.json", "Q51_MAIN.json",
]

MD_FILES = [
    "RAPOR.md", "BIRLESMIS_DIM5_OPERATOR_BAZI.md", "FERMIYONIK_BOSONIK_KARISIM_DENETIMI.md",
    "BIR_ILMEK_DIYAGRAM_FIZIBILITESI.md", "FLAVOUR_VE_GAUGE_SECIM_KURALLARI.md",
    "RENORMALIZASYON_SEMASI_VE_EKSIK_GIRDILER.md", "Q48_Q49_Q50_Q501_UZLASTIRMASI.md",
    "PROVENANS_VE_DEGISMEZLER_Q51.md",
]

NINE_HEADINGS = [
    "## 1. Araştırma sorusu", "## 2. Kullanılan kaynaklar", "## 3. Matematiksel yöntem",
    "## 4. Sonuçlar", "## 5. Doğrulama", "## 6. Fiziksel yorum",
    "## 7. Sınırlamalar", "## 8. Karar", "## 9. Sonraki araştırma sorusu",
]

FINAL_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Bilimsel karar",
    "## Mühendislik/nümerik olgunluk (%)", "## Fiziksel tamamlanma (%)",
    "## Q52 için önerilen araştırma sorusu",
]

BASIS9 = {"A1", "G1", "G2", "W1", "W2", "B1", "B2", "M1", "M2"}


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- 1. dosya / sema
def test_package_files_exist():
    for name in JSON_FILES + MD_FILES:
        assert (PKG / name).is_file(), name


def test_json_schema():
    for name in JSON_FILES:
        assert load(name)["schema"] == SCHEMA, name


def test_main_summary():
    s = load("Q51_MAIN.json")["sections"]
    assert s["verdict"] == "COMBINED_BASIS_PARTIAL"
    assert s["block_diagonal"] is True
    assert s["q501_reason_status"] == "INSUFFICIENT_MISATTRIBUTED"
    assert s["n_pairings"] == 9
    assert s["cross_block_possible"] == 0
    assert s["fermionic_species"] == 3
    assert s["fermionic_complex_entries"] == 27
    assert s["fermionic_conditional"] is True
    assert s["bosonic_operators"] == 9
    assert s["combined_declared"] is None
    assert s["naive_sum"] == 36
    assert s["missing_inputs"] == 14
    assert s["missing_inputs_fully_specified"] == 0
    assert s["cross_diagrams"] == 0
    assert s["checks_passed"] is True
    assert s["anchors"] == 25
    assert s["absence_all_zero"] is True


# ---------------------------------------------------------------- 2. karar
def test_verdict_label():
    v = load("Q51_VERDICT.json")
    assert v["verdict"] in VERDICTS
    assert v["verdict"] == "COMBINED_BASIS_PARTIAL"
    assert set(v["verdict_options"]) == VERDICTS


def test_verdict_sub_decisions():
    sub = load("Q51_VERDICT.json")["sub_decisions"]
    assert sub["block_diagonality"]["decision"] == "CONFIRMED_REASON_CORRECTED"
    assert sub["block_diagonality"]["rule"] == "R7"
    assert sub["cross_sector_mixing"]["decision"] == "FORBIDDEN_ALL_PAIRINGS"
    assert sub["cross_sector_mixing"]["possible_pairs"] == 0
    assert sub["cross_sector_mixing"]["computed_pairs"] == 0
    assert sub["fermionic_block"]["decision"] == "CONDITIONAL_FLAVOUR"
    assert sub["bosonic_block"]["decision"] == "INHERITED_FROM_Q501"
    assert sub["renormalization"]["decision"] == "NOT_COMPUTED"
    assert sub["renormalization"]["entries_computed"] == 0
    assert sub["combined_basis_size"]["declared"] is None
    assert sub["combined_basis_size"]["naive_sum"] == 36


def test_verdict_no_numbers():
    v = load("Q51_VERDICT.json")
    for key, val in v["no_numeric_assignment"].items():
        assert val is False, key
    assert v["scope_of_verdict"]
    assert "YOKTUR" in v["scope_of_verdict"]


def test_prior_verdicts_unchanged():
    v = load("Q51_VERDICT.json")
    assert v["q47_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert v["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert v["q49_verdict"] == "SYMBOLIC_STRUCTURE_ONLY"
    assert v["q50_verdict"] == "COMPLETE_BOSONIC_DIM5_BASIS"
    assert v["q501_verdict"] == "Q50_BASIS_CORRECTED"
    for key in ("q47_verdict_updated", "q48_verdict_updated", "q49_verdict_updated",
                "q50_verdict_updated", "q501_verdict_updated"):
        assert v[key] is False, key


# ---------------------------------------------------------------- 3. provenans
def test_provenance_verified():
    p = load("Q51_PROVENANCE.json")
    assert p["verdict"] == "TAM DOGRULANDI"
    assert p["failing_checks"] == []
    assert p["read_only_policy"]


def test_provenance_commits():
    c = load("Q51_PROVENANCE.json")["checks"]
    assert c["q501_head_present"]["expected"] == "515ba28"
    assert c["q50_head_present"]["expected"] == "1a4179c"
    assert c["q50_base_present"]["expected"] == "329acaf"
    assert c["q49_commit_present"]["expected"] == "00d3a4f"
    assert c["q501_parent_is_q50_fix"]["observed"] == "1a4179c"
    for key in ("q501_head_present", "q50_head_present", "q50_base_present", "q49_commit_present"):
        assert c[key]["is_ancestor_of_head"] is True, key


def test_provenance_scope_and_manifests():
    c = load("Q51_PROVENANCE.json")["checks"]
    assert c["q501_change_scope"]["expected"] == [22, 0, 0]
    assert c["q50_change_scope"]["expected"] == [24, 0, 0]
    for key, n in (("q501_manifest", 21), ("q50_manifest", 23), ("q49_manifest", 26),
                   ("q48_manifest", 24), ("q47_manifest", 19), ("o47_manifest", 26),
                   ("o46_manifest", 19), ("o45_manifest", 34)):
        assert c[key]["observed"] == n, key
        assert c[key]["mismatches"] == 0, key


def test_provenance_hashes():
    c = load("Q51_PROVENANCE.json")["checks"]
    for key in ("tex_hash", "sim_hash", "prereg_hash"):
        assert c[key]["match"] is True, key
    assert sha256(TEX) == c["tex_hash"]["expected"]
    assert sha256(ROOT / "ptum_task1_simulation.py") == c["sim_hash"]["expected"]


def test_provenance_prior_packages_untouched():
    c = load("Q51_PROVENANCE.json")["checks"]
    assert c["prior_packages_untouched"]["match"] is True
    assert c["prior_packages_untouched"]["unexpected_lines"] == []


# ---------------------------------------------------------------- 4. kaynak haritasi
def test_source_map_anchors():
    m = load("Q51_SOURCE_MAP.json")
    assert m["n_entries"] == 25
    assert m["all_tokens_ok"] is True
    assert m["missing_tokens"] == []
    ids = [e["id"] for e in m["entries"]]
    assert len(set(ids)) == 25
    assert all(i.startswith("Q51-S") for i in ids)


def test_source_map_lines_in_tex():
    m = load("Q51_SOURCE_MAP.json")
    lines = TEX.read_text(encoding="utf-8", errors="replace").splitlines()
    for e in m["entries"]:
        lo, hi = e["span"]
        assert 1 <= lo <= e["line"] <= hi <= len(lines), e["id"]
        assert e["text"] and e["required_tokens"]
    assert m["tex_sha256"] == sha256(TEX)


def test_source_map_key_lines():
    key = load("Q51_SOURCE_MAP.json")["key_lines"]
    assert key["psi_sm_operator"] == 2149
    assert key["three_generations"] == 2196
    assert key["yukawa_3x3"] == 2260
    assert key["flavour_textures_unspecified"] == 2185
    assert key["fermion_operator_odd_in_psi"] == 2181


def test_absence_scan_zero():
    m = load("Q51_SOURCE_MAP.json")
    assert m["absence_all_zero"] is True
    assert len(m["absence_scan"]) == 14
    for a in m["absence_scan"]:
        assert a["count"] == 0, a["pattern"]


def test_scheme_vocabulary_scoped():
    v = load("Q51_SOURCE_MAP.json")["scheme_vocabulary"]
    assert v["present"] is True
    assert v["lines"]["cw_msbar"] == 320
    assert v["lines"]["heat_kernel_regulator"] == 5532
    assert v["lines"]["no_eft_inputs_selected"] == 5857
    assert "YALNIZCA" in v["scope"]
    assert "SECILMEMISTIR" in v["not_scope"]


# ---------------------------------------------------------------- 5. fermiyonik envanter
def test_fermionic_species():
    f = load("Q51_FERMIONIC_INVENTORY.json")
    assert f["n_species"] == 3
    ids = [r["id"] for r in f["species"]]
    assert ids == ["F_d", "F_u", "F_e"]
    assert f["source_set"] == "A_fermionic"


def test_fermionic_dimension():
    for r in load("Q51_FERMIONIC_INVENTORY.json")["species"]:
        assert r["dim"] == 5, r["id"]
        assert r["dim_no_psi"] + r["psi_power"] == 5, r["id"]
        assert r["dim_ok"] is True, r["id"]


def test_fermionic_hypercharge():
    for r in load("Q51_FERMIONIC_INVENTORY.json")["species"]:
        assert abs(r["y_sum"]) < 1e-12, r["id"]
        assert r["u1_neutral"] is True, r["id"]


def test_fermionic_gauge_singlets():
    species = load("Q51_FERMIONIC_INVENTORY.json")["species"]
    by = {r["id"]: r for r in species}
    assert "3bar x 3" in by["F_d"]["su3"]
    assert "3bar x 3" in by["F_u"]["su3"]
    assert "1 x 1" in by["F_e"]["su3"]
    for r in species:
        assert "2 x 2" in r["su2"] and "epsilon" in r["su2"], r["id"]


def test_fermionic_hermiticity():
    for r in load("Q51_FERMIONIC_INVENTORY.json")["species"]:
        assert r["hermitian_only_with_hc"] is True
        assert r["hc"]


def test_fermionic_cp_components():
    f = load("Q51_FERMIONIC_INVENTORY.json")
    assert f["all_cp_components_stated"] is True
    for r in f["species"]:
        assert "c^S" in r["cp_even_component"]
        assert "c^P" in r["cp_odd_component"]
        assert "gamma_5" in r["cp_odd_component"]


def test_fermionic_z2_odd():
    f = load("Q51_FERMIONIC_INVENTORY.json")
    assert f["all_z2_odd"] is True
    assert "2181" in f["canonical_statement_of_oddness"]


def test_fermionic_counting_conditional():
    f = load("Q51_FERMIONIC_INVENTORY.json")
    assert f["n_complex_flavour_entries"] == 27
    assert f["n_real_parameters"] == 54
    assert f["n_complex_entries_conditional"] is True
    fa = f["flavour_assumption"]
    assert fa["three_generations_stated"] is True
    assert fa["Y_dimension_stated"]
    assert fa["C_dimension_stated"] is False
    assert fa["texture_choice_stated"] is False
    assert fa["conditional_counting"] is True


def test_fermionic_no_ibp_no_eom():
    f = load("Q51_FERMIONIC_INVENTORY.json")
    assert "0 adim" in f["ibp_note"]
    assert "boyut >= 6" in f["eom_note"]
    assert f["no_coefficient_claimed"] is True


# ---------------------------------------------------------------- 6. bosonik envanter
def test_bosonic_inventory_matches_q501():
    b = load("Q51_BOSONIC_INVENTORY.json")
    assert b["n_operators"] == 9
    assert b["consistency_with_q501"] is True
    assert {r["id"] for r in b["operators"]} == BASIS9
    assert b["reused_not_recomputed"] is True
    assert b["q501_independent_basis"] == 9
    assert len(b["q501_removed"]) == 2


def test_bosonic_cross_check_against_q501_package():
    q = json.loads((Q501 / "Q50_1_REDUCTION.json").read_text(encoding="utf-8"))
    b = load("Q51_BOSONIC_INVENTORY.json")
    assert set(q["lists"]["physically_independent"]) == {r["id"] for r in b["operators"]}


def test_bosonic_properties():
    for r in load("Q51_BOSONIC_INVENTORY.json")["operators"]:
        assert r["dim"] == 5, r["id"]
        assert r["gauge_singlet"] is True, r["id"]
        assert r["lorentz_scalar"] is True, r["id"]
        assert r["z2"] == "odd", r["id"]
        assert r["fermion_fields"] == 0, r["id"]
        assert r["psi_power"] % 2 == 1, r["id"]


def test_bosonic_class_grouping():
    b = load("Q51_BOSONIC_INVENTORY.json")
    assert b["higgs_potential_type"] == ["A1"]
    assert len(b["gauge_field_strength_type"]) == 6
    assert b["multi_psi_type"] == ["M1", "M2"]


# ---------------------------------------------------------------- 7. kapsam disi
def test_out_of_scope_registry():
    o = load("Q51_OUT_OF_SCOPE.json")
    assert o["n_items"] == 6
    assert o["in_scope_false_all"] is True
    ids = [i["id"] for i in o["items"]]
    assert ids == ["C1", "C2", "C3", "C4", "C5", "C6"]
    for item in o["items"]:
        assert item["sensitivity"] in ("STRUCTURAL", "HIGH", "MEDIUM", "LOW")
        assert item["would_change"]


def test_out_of_scope_dim7_registered():
    o = load("Q51_OUT_OF_SCOPE.json")
    c2 = [i for i in o["items"] if i["id"] == "C2"][0]
    assert c2["dimension"] == 7
    assert any("tau^I" in e for e in c2["examples"])
    assert c2["sensitivity"] == "HIGH"


# ---------------------------------------------------------------- 8. blok denetimi
def test_selection_rules():
    b = load("Q51_BLOCK_AUDIT.json")
    rules = {r["id"]: r for r in b["selection_rules"]}
    assert set(rules) == {f"R{i}" for i in range(1, 8)}
    assert rules["R7"]["forbids"] is True
    for rid in ("R1", "R2", "R3", "R4", "R5", "R6"):
        assert rules[rid]["forbids"] is False, rid
    assert b["n_rules_forbidding"] == 1
    assert b["only_rule_forbidding"] == "R7"


def test_mod2_parity_is_not_the_reason():
    b = load("Q51_BLOCK_AUDIT.json")
    r2 = [r for r in b["selection_rules"] if r["id"] == "R2"][0]
    assert r2["fermionic_value"] == 1
    assert r2["bosonic_value"] == 1
    assert "YASAKLAMAZ" in r2["why"]
    s = b["q501_reason_status"]
    assert s["status"] == "INSUFFICIENT_MISATTRIBUTED"
    assert s["conclusion_preserved"] is True


def test_all_pairings_forbidden():
    b = load("Q51_BLOCK_AUDIT.json")
    assert b["n_pairings"] == 9
    assert b["all_pairings_forbidden"] is True
    assert b["cross_block_possible_count"] == 0
    for p in b["pairings"]:
        assert p["decision"] == EXT, p["id"]
        assert p["rules_forbidding"] == ["R7"], p["id"]
        assert p["external_fermion_legs"] == {"fermionic": 2, "bosonic": 0}
        assert p["diagram_exists"] is False
        assert p["coefficient_status"].startswith("HESAPLANMADI")


def test_requested_pairings_present():
    b = load("Q51_BLOCK_AUDIT.json")
    pairs = {(p["fermionic"], p["bosonic"]) for p in b["pairings"]}
    assert ("F_d", "A1") in pairs
    assert ("F_u", "A1") in pairs
    assert ("F_e", "A1") in pairs
    assert ("F_d", "psiHH_dim3") in pairs
    assert ("F_d", "G1") in pairs and ("F_u", "W1") in pairs and ("F_e", "B1") in pairs
    assert ("F_all_CP_odd", "G2+W2+B2") in pairs
    assert ("F_d", "M2") in pairs


def test_decision_vocabulary_extension_declared():
    b = load("Q51_BLOCK_AUDIT.json")
    assert set(b["decision_labels_requested"]) == LABELS
    ext = b["decision_label_extension"]
    assert ext["label"] == EXT
    assert ext["vocabulary_extended"] is True
    assert "hicbiri" in ext["justification"]
    for p in b["pairings"]:
        assert p["decision_is_extension"] is True
        assert p["forbidden_by_exact_symmetry"] is False


def test_in_block_pairings_possible():
    b = load("Q51_BLOCK_AUDIT.json")
    assert b["in_block_possible_count"] == 2
    for p in b["in_block_pairings"]:
        assert p["coefficient"] == "HESAPLANMADI"


# ---------------------------------------------------------------- 9. diyagramlar
def test_diagram_classes_registered():
    d = load("Q51_DIAGRAM_FEASIBILITY.json")
    assert d["n_classes"] == 7
    ids = [c["id"] for c in d["classes"]]
    assert ids == [f"D{i}" for i in range(1, 8)]
    for c in d["classes"]:
        for field in ("vertices", "internal_lines", "loop_order", "external_structure",
                      "gauge_contraction", "flavour_structure", "divergence_possible",
                      "missing_inputs"):
            assert field in c, (c["id"], field)


def test_no_cross_diagram():
    d = load("Q51_DIAGRAM_FEASIBILITY.json")
    assert d["n_cross_with_diagram"] == 0
    assert d["n_computable_now"] == 0
    cross = [c for c in d["classes"] if c["sector"] == "capraz"]
    assert len(cross) == 1
    assert cross[0]["exists"] is False
    assert "YOK" in cross[0]["vertices"][0]


def test_diagram_no_numbers():
    d = load("Q51_DIAGRAM_FEASIBILITY.json")
    assert d["no_number_invented"] is True
    assert d["no_yukawa_number"] is True
    assert d["no_anomalous_dimension_number"] is True
    for c in d["classes"]:
        assert c["coefficient_produced"] is False, c["id"]


def test_diagram_divergence_counts():
    d = load("Q51_DIAGRAM_FEASIBILITY.json")
    assert d["n_divergence_possible"] == 5
    d4 = [c for c in d["classes"] if c["id"] == "D4"][0]
    assert d4["loop_order"] == 2


# ---------------------------------------------------------------- 10. kapanis merdiveni
def test_closure_ladder_levels():
    l = load("Q51_CLOSURE_LADDER.json")
    assert l["n_levels"] == 6
    lv = {x["id"]: x for x in l["levels"]}
    assert lv["L0"]["fermionic"] == 27 and lv["L0"]["bosonic"] == 13
    assert lv["L2"]["bosonic"] == 12
    assert lv["L3"]["bosonic"] == 9
    assert lv["L5"]["fermionic"] is None and lv["L5"]["bosonic"] is None
    assert lv["L4"]["bosonic"] == 9
    assert "<=" in str(lv["L4"]["fermionic"])


def test_combined_basis_not_declared():
    l = load("Q51_CLOSURE_LADDER.json")
    assert l["combined_declared"] is False
    assert l["combined_declared_size"] is None
    assert len(l["why_no_declaration"]) == 4
    assert "36" in l["naive_sum_warning"]


def test_no_eom_cross_sector():
    l = load("Q51_CLOSURE_LADDER.json")
    e = l["eom_cross_sector"]
    assert e["exists"] is False
    assert e["status"] == "EXCLUDED_BY_DIMENSION_COUNTING"
    assert l["cross_block_transformations"] == 0


def test_vev_reduction_registered():
    l = load("Q51_CLOSURE_LADDER.json")
    v = l["vev_reduction"]
    assert v["exists"] is True
    assert v["dim4_structures"] == 6
    assert "2160" in v["source"]


# ---------------------------------------------------------------- 11. sema
def test_scheme_matrix():
    s = load("Q51_SCHEME_REQUIREMENTS.json")
    assert s["n_items"] == 14
    assert s["n_fully_specified"] == 0
    assert s["status_counts"] == {"NOT_SPECIFIED": 8, "PARTIALLY_SPECIFIED": 6}
    assert s["no_value_assigned"] is True
    items = {i["id"]: i for i in s["items"]}
    assert items["S01"]["status"] == "PARTIALLY_SPECIFIED"
    assert items["S02"]["status"] == "PARTIALLY_SPECIFIED"
    assert items["S04"]["status"] == "NOT_SPECIFIED"
    assert items["S06"]["status"] == "NOT_SPECIFIED"
    assert items["S13"]["status"] == "NOT_SPECIFIED"


def test_scheme_sources_are_real_lines():
    s = load("Q51_SCHEME_REQUIREMENTS.json")
    for i in s["items"]:
        if i["source"]:
            assert "main.tex" in i["source"], i["id"]


# ---------------------------------------------------------------- 12. Z / gamma
def test_z_gamma_conventions():
    z = load("Q51_Z_GAMMA_CONVENTIONS.json")
    c = z["conventions"]
    assert "Z_{ij}" in c["bare_vs_ren"]
    assert c["gamma_definition"]
    assert "C_j^{ren}=C_i^{bare}Z_{ij}" == c["wilson_relation"]
    assert "gamma^{T}C" in c["rg_equation"]
    assert c["alternative_convention"]
    assert z["identity_check"]["ok"] is True
    assert z["identity_check"]["max_abs_dev_gamma"] < 1e-6
    assert z["rg_sign_check"]["ok"] is True
    assert z["rg_sign_check"]["alternative_ok"] is True


def test_z_gamma_separations():
    z = load("Q51_Z_GAMMA_CONVENTIONS.json")
    sep = z["separations"]
    for key in ("field_anomalous_dimensions", "composite_operator_anomalous_dimensions",
                "wilson_beta_functions", "lambda_flow", "renormalized_physical_source"):
        assert sep[key]["computed"] is False, key
    assert sep["composite_operator_anomalous_dimensions"]["entries_computed"] == 0
    assert z["no_numeric_assignment"] is True


# ---------------------------------------------------------------- 13. numerik kimlikler
def test_numeric_identities_all_pass():
    n = load("Q51_NUMERIC_IDENTITIES.json")
    assert n["all_passed"] is True
    assert n["failing"] == []
    assert n["n_checks"] == 20
    ids = [c["id"] for c in n["checks"]]
    assert ids == [f"N{i}" for i in range(20)]


def test_decisive_checks_content():
    n = {c["id"]: c for c in load("Q51_NUMERIC_IDENTITIES.json")["checks"]}
    assert n["N4"]["values"] == {"fermionic": 1, "bosonic": 1}
    assert n["N5"]["values"]["n_forbidden"] == 9
    assert n["N15"]["values"]["declared"] is None
    assert n["N16"]["values"] == {"NOT_SPECIFIED": 8, "PARTIALLY_SPECIFIED": 6}
    assert n["N17"]["values"]["cross_with_diagram"] == 0
    assert n["N18"]["ok"] is True


# ---------------------------------------------------------------- 14. degismezler
def test_invariants_frozen():
    inv = load("Q51_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["p01_v1_1_opened"] is False
    assert inv["s1_status"] == "SUSPENDED_PENDING_PREREQUISITE"
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["block_diagonal"] is True
    assert inv["cross_sector_mixing_possible"] is False
    assert inv["combined_basis_declared"] is False


def test_invariants_no_numbers():
    inv = load("Q51_INVARIANTS.json")
    assert inv["numeric_assignments"] == 0
    for key, val in inv["numeric_assignment_audit"].items():
        assert val["assigned"] is False, key
    for key in ("no_invented_coefficient", "no_invented_yukawa_number",
                "no_anomalous_dimension_number", "no_new_parameter_added",
                "no_new_operator_added_to_lagrangian", "no_new_physics",
                "no_simulation", "no_parameter_scan", "prior_packages_read_only"):
        assert inv[key] is True, key


# ---------------------------------------------------------------- 15. iddia defteri / olgunluk
def test_claim_ledger():
    led = load("Q51_CLAIM_LEDGER.json")
    assert led["n_claims"] == 35
    assert led["ids_unique"] is True
    ids = [c["id"] for c in led["claims"]]
    assert len(set(ids)) == 35
    assert sum(led["label_counts"].values()) == 35
    for c in led["claims"]:
        assert c["evidence"], c["id"]


def test_completion_maturity():
    c = load("Q51_COMPLETION.json")
    assert c["engineering_maturity_pct"] == 93.0
    assert c["physics_completion_pct"] == 0.0
    assert abs(c["weight_sum"] - 1.0) < 1e-9
    scores = {x["component"]: x["score"] for x in c["components"]}
    zero = [k for k, v in scores.items() if v == 0.0]
    assert len(zero) == 1
    assert "anormal boyut" in zero[0]
    assert c["n_anchors"] == 25
    assert "YAPILMADIGINI" in c["warning"]


# ---------------------------------------------------------------- 16. manifest / ascii
def test_manifest_verifies():
    lines = [ln for ln in MANIFEST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    assert len(lines) == 27
    for ln in lines:
        digest, rel = ln.split(None, 1)
        path = ROOT / rel.strip()
        assert path.is_file(), rel
        assert sha256(path) == digest, rel
        assert path != MANIFEST
    rels = {ln.split(None, 1)[1].strip() for ln in lines}
    assert "tests/test_ptum_q51_combined_dim5_basis.py" in rels


def test_q501_manifest_still_verifies():
    src = Q501 / "Q50_1_SHA256_MANIFEST.txt"
    lines = [ln for ln in src.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    assert len(lines) == 21
    for ln in lines:
        digest, rel = ln.split(None, 1)
        assert sha256(ROOT / rel.strip()) == digest, rel


def test_module_ascii_only():
    MODULE.read_text(encoding="utf-8").encode("ascii")


def test_module_does_not_import_prior_modules():
    src = MODULE.read_text(encoding="utf-8")
    assert "importlib" not in src
    assert "v2.7.17_q501_gauge_invariant_basis_correction/code" not in src


# ---------------------------------------------------------------- 17. MD raporlari
@pytest.mark.parametrize("name", MD_FILES)
def test_md_headings(name: str):
    text = (PKG / name).read_text(encoding="utf-8")
    for head in NINE_HEADINGS + FINAL_HEADINGS:
        assert head in text, (name, head)


@pytest.mark.parametrize("name", MD_FILES)
def test_md_states_verdict(name: str):
    text = (PKG / name).read_text(encoding="utf-8")
    assert "COMBINED_BASIS_PARTIAL" in text
    assert "%0.0" in text


def test_rapor_contains_central_finding():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    assert "INSUFFICIENT_MISATTRIBUTED" in text
    assert "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS" in text
    assert "36" in text
    assert "ilan edilmedi" in text.lower()
