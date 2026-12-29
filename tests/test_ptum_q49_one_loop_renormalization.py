#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q49 paketi icin salt-okunur koruma testleri.

Bu dosya HICBIR dosyayi yazmaz, modulu calistirmaz, onceki paketlere dokunmaz.

KAPSAM UYARISI: bu testler fiziksel tek-ilmek hesabinin DOGRULUGUNU kanitlamaz. Yalnizca
(i) operator boyutlarini, (ii) gauge/Lorentz siniflandirmasini, (iii) kaynak ifadelerinin
tutarliligini, (iv) sembolik matrislerin boyutlarini, (v) RG konvansiyonlarinin cebirsel
tutarliligini ve (vi) kapsam sinirlarinin (sayisal atama yasagi) korundugunu denetler.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q49_one_loop.py"
MANIFEST = PKG / "Q49_SHA256_MANIFEST.txt"

SCHEMA = "ptum.q49/v1.0"
VERDICTS = {"ONE_LOOP_RENORMALIZATION_COMPLETED", "PARTIAL_ONE_LOOP_RESULT",
            "SYMBOLIC_STRUCTURE_ONLY", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"}
STATUSES = {"AVAILABLE", "PARTIAL", "MISSING_INPUT", "NOT_APPLICABLE"}

JSON_FILES = [
    "Q49_PROVENANCE.json", "Q49_SOURCE_MAP.json", "Q49_INPUT_AVAILABILITY.json",
    "Q49_OPERATOR_BASIS.json", "Q49_CLOSURE.json", "Q49_COUNTERTERM_LEDGER.json",
    "Q49_Z_MATRIX.json", "Q49_ANOMALOUS_DIMENSION.json", "Q49_WILSON_RG_FLOW.json",
    "Q49_PSI_SOURCE_RG.json", "Q49_NUMERIC_IDENTITIES.json", "Q49_VERDICT.json",
    "Q49_INVARIANTS.json", "Q49_CLAIM_LEDGER.json", "Q49_COMPLETION.json", "Q49_MAIN.json",
]

MD_FILES = [
    "RAPOR_Q49_ONE_LOOP_RENORMALIZATION.md",
    "OPERATOR_BAZI_VE_KARISIM_Q49.md",
    "TEK_ILMEK_KARSITERIMLERI_Q49.md",
    "ANORMAL_BOYUT_MATRISI_Q49.md",
    "WILSON_KATSAYISI_RG_AKISI_Q49.md",
    "PSI_KAYNAK_TERIMI_RG_TUTARLILIGI_Q49.md",
    "Q48_KARAR_UZLASTIRMASI_Q49.md",
    "PROVENANS_VE_DEGISMEZLER_Q49.md",
]

CLOSING_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Operatör bazının durumu",
    "## Tek-ilmek hesabının durumu", "## Anormal boyut matrisi",
    "## Wilson katsayısı RG akışı", "## Q48 kararının güncel durumu",
    "## Sonraki araştırma sorusu", "## Mühendislik/nümerik doğrulama olgunluğu (%)",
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


# ------------------------------------------------------------- 1. varlik

def test_package_files_exist():
    assert PKG.is_dir()
    for name in JSON_FILES:
        assert (PKG / name).is_file(), name
    for name in MD_FILES:
        assert (PKG / name).is_file(), name
    assert MODULE.is_file()
    assert MANIFEST.is_file()


def test_all_json_valid_and_tagged():
    for name in JSON_FILES:
        payload = load(name)
        assert payload.get("schema") == SCHEMA, name
        assert "generated_utc" in payload, name


def test_manifest_matches_disk_and_hashes():
    on_disk = {str(p.relative_to(ROOT)) for p in PKG.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST.name}
    # manifest kapsami: paket dosyalari + bu test dosyasi (kendini listelemez)
    on_disk.add(str(pathlib.Path(__file__).resolve().relative_to(ROOT)))
    listed = {rel for _d, rel in manifest_entries()}
    assert str(MODULE.relative_to(ROOT)) in listed
    assert listed == on_disk
    assert [rel for d, rel in manifest_entries() if sha256(ROOT / rel) != d] == []


# --------------------------------------------------------- 2. provenance

def test_provenance_fully_verified():
    prov = load("Q49_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["failing_checks"] == []
    assert prov["q48_commit"] == "cecf650"
    assert prov["q48_parent"] == "1b52630"


def test_provenance_prior_packages_read_only():
    prov = load("Q49_PROVENANCE.json")
    assert prov["checks"]["prior_packages_untouched"]["match"] is True
    assert prov["checks"]["prior_packages_untouched"]["unexpected_lines"] == []
    for key, expected in (("o45_manifest", 34), ("o46_manifest", 19), ("o47_manifest", 26),
                          ("q47_manifest", 19), ("q48_manifest", 24)):
        entry = prov["checks"][key]
        assert entry["observed"] == expected, key
        assert entry["mismatches"] == 0, key


def test_provenance_frozen_hashes_and_q48_scope():
    prov = load("Q49_PROVENANCE.json")
    for key in ("tex_hash", "sim_hash", "prereg_hash"):
        assert prov["checks"][key]["match"] is True, key
    assert prov["checks"]["q48_change_scope"]["match"] is True
    assert prov["checks"]["q48_verdict_recorded"]["observed"] == "RENORMALIZATION_INCOMPLETE"
    assert prov["checks"]["q48_q47_verdict_unchanged"]["match"] is True


def test_separation_of_provenance_report():
    prov = load("Q49_PROVENANCE.json")
    note = prov["separation_note"]
    assert "yalnizca depo duzeyi dogrulama" in note
    assert "fiziksel iddia" in note
    assert (PKG / "PROVENANS_VE_DEGISMEZLER_Q49.md").is_file()


# ------------------------------------------------------ 3. kaynak haritasi

def test_source_map_anchors():
    smap = load("Q49_SOURCE_MAP.json")
    assert smap["n_entries"] == 44
    assert smap["all_tokens_ok"] is True
    assert smap["missing_tokens"] == []
    for entry in smap["entries"]:
        assert entry["file"] == "main.tex"
        assert 1 <= entry["line"] <= smap["tex_lines"]
        for token in entry["required_tokens"]:
            assert token in entry["text"], (entry["id"], token)


def test_absence_scan_all_zero():
    smap = load("Q49_SOURCE_MAP.json")
    assert smap["absence_all_zero"] is True
    assert len(smap["absence_scan"]) == 15
    for item in smap["absence_scan"]:
        assert item["count"] == 0, item["pattern"]
        assert item["absent"] is True


def test_gauge_inputs_present_in_source():
    """Etkilesimler VAR (sembolik): D_mu, alan siddeti, gauge kinetik terim."""
    lines = TEX.read_text(encoding="utf-8").splitlines()
    smap = load("Q49_SOURCE_MAP.json")
    K = smap["key_lines"]
    assert r"-i g_s G_\mu^A T^A" in lines[K["spinor_derivative"] - 1]
    assert r"D_\mu H" in "\n".join(lines[K["higgs_covariant"] - 3:K["higgs_covariant"]])
    window = "\n".join(lines[K["field_strength"] - 1:K["field_strength"] + 4])
    assert r"G_{\mu\nu}^A" in window and r"W_{\mu\nu}^I" in window and r"B_{\mu\nu}" in window
    sm_window = "\n".join(lines[K["sm_lagrangian"] - 1:K["sm_lagrangian"] + 8])
    assert r"-\frac14G_{\mu\nu}^AG_A^{\mu\nu}" in sm_window


def test_dimension_statement_matches_manuscript():
    """Metin [U_Y]=4 ve 'dimension-five EFT interaction' ifadelerini birlikte kullanir."""
    lines = TEX.read_text(encoding="utf-8").splitlines()
    smap = load("Q49_SOURCE_MAP.json")
    K = smap["key_lines"]
    dim_block = "\n".join(lines[K["dimension_table"] - 12:K["dimension_table"] + 3])
    assert "[U_Y]" in dim_block and "=4" in dim_block
    assert r"[\psi]=[H]=1" in dim_block or r"[\psi]" in dim_block
    assert "dimension-five EFT interaction" in "\n".join(
        lines[K["dimension_statement"] - 1:K["dimension_statement"] + 3])


# --------------------------------------------------- 4. girdi mevcudiyeti

def test_input_availability_counts():
    avail = load("Q49_INPUT_AVAILABILITY.json")
    assert avail["n_items"] == 24
    assert len(avail["items"]) == 24
    assert set(avail["status_counts"]) == STATUSES
    assert avail["status_counts"] == {"AVAILABLE": 8, "PARTIAL": 4,
                                      "MISSING_INPUT": 11, "NOT_APPLICABLE": 1}


def test_input_availability_blockers_are_missing_or_partial():
    avail = load("Q49_INPUT_AVAILABILITY.json")
    by_id = {i["id"]: i for i in avail["items"]}
    assert len(avail["critical_blockers"]) == 6
    for bid in avail["critical_blockers"]:
        assert by_id[bid]["status"] in {"MISSING_INPUT", "PARTIAL"}, bid
    # gauge-fixing ve propagator gercekten yok
    assert by_id["IN-10"]["status"] == "MISSING_INPUT"
    assert by_id["IN-11"]["status"] == "MISSING_INPUT"
    assert by_id["IN-13"]["status"] == "MISSING_INPUT"
    assert by_id["IN-22"]["status"] == "NOT_APPLICABLE"


def test_input_availability_maps_q48_missing_inputs():
    avail = load("Q49_INPUT_AVAILABILITY.json")
    mapping = avail["q48_mi_mapping"]
    for key in ("MI-05", "MI-06", "MI-10", "MI-11"):
        assert key in mapping
    assert len(mapping["new_blockers"]) == 4
    for item in avail["items"]:
        assert item["status"] in STATUSES
        assert item["role"] and item["consequence"]


# ---------------------------------------------- 5. operator bazisi ve boyut

def test_operator_basis_three_operators_dimension_four():
    basis = load("Q49_OPERATOR_BASIS.json")
    assert basis["n_operators"] == 3
    assert [o["id"] for o in basis["operators"]] == ["O_d", "O_u", "O_e"]
    assert basis["add_hc"] is True
    for op in basis["operators"]:
        assert op["dimension"] == 4
        assert "skaler" in op["lorentz"]
        assert op["hermitian_conjugate"]
        assert "Hermitik" in op["hermiticity"]
        assert op["source"].startswith("main.tex:")


def test_operator_gauge_classification_consistency():
    """U(1) toplamlari ve SU(2)/SU(3) yapilari metindeki temsillerle tutarli olmali."""
    basis = load("Q49_OPERATOR_BASIS.json")
    sums = {"O_d": 0.0, "O_u": 0.0, "O_e": 0.0}
    Y = {"Q_L": 1 / 6, "u_R": 2 / 3, "d_R": -1 / 3, "L_L": -0.5, "e_R": -1.0, "H": 0.5}
    sums["O_d"] = -Y["Q_L"] + Y["H"] + Y["d_R"]
    sums["O_u"] = -Y["Q_L"] - Y["H"] + Y["u_R"]      # Htilde hiperyuku -1/2
    sums["O_e"] = -Y["L_L"] + Y["H"] + Y["e_R"]
    for key, val in sums.items():
        assert abs(val) < 1e-12, key
    by_id = {o["id"]: o for o in basis["operators"]}
    for key in sums:
        assert "= 0" in by_id[key]["gauge_u1"]
    assert "3bar" in by_id["O_d"]["gauge_su3"] or "3bar" in by_id["O_u"]["gauge_su3"]
    assert "singlet" in by_id["O_e"]["gauge_su3"]


def test_operator_basis_lorentz_two_structures():
    basis = load("Q49_OPERATOR_BASIS.json")
    lor = basis["lorentz_structure_analysis"]
    assert lor["independent_scalar_structures"] == 2
    assert "gamma5" in lor["statement"]
    assert "sigma" in lor["statement"]


def test_flavour_counting_is_flagged_as_structural():
    basis = load("Q49_OPERATOR_BASIS.json")
    flav = basis["flavour_counting"]
    assert flav["size_of_C_stated_in_text"] is False
    assert flav["total_complex_operators"] == 27
    assert flav["complex_operators_per_species"] == 9
    assert "YAPISAL" in flav["note"]


def test_additional_classes_cover_required_topics():
    basis = load("Q49_OPERATOR_BASIS.json")
    ids = [c["id"] for c in basis["additional_classes"]]
    assert ids == ["A01", "A02", "A03", "A04", "A05", "A06"]
    by_id = {c["id"]: c for c in basis["additional_classes"]}
    assert by_id["A01"]["same_quantum_numbers"] is True           # U_SM,Y karisimi
    assert by_id["A02"]["dimension"] == 4                          # EOM
    assert by_id["A03"]["dimension"] == 4                          # toplam turev
    assert by_id["A04"]["mixing_structural"].startswith("kuantum")
    assert by_id["A05"]["dimension"] == 5                          # psi'li karsiterimler
    for cls in basis["additional_classes"]:
        assert cls["coefficient_computed"] is False


# ----------------------------------------------------------- 6. kapanis

def test_closure_five_levels():
    clo = load("Q49_CLOSURE.json")
    levels = {l["id"]: l for l in clo["levels"]}
    assert set(levels) == {"CL1", "CL2", "CL3", "CL4", "CL5"}
    assert levels["CL1"]["verdict"] == "CLOSED"
    assert levels["CL2"]["verdict"] == "MANDATORY_MIXING_STRUCTURAL"
    assert levels["CL3"]["verdict"] == "BASIS_NOT_REDUCED"
    assert levels["CL4"]["verdict"] == "NOT_APPLICABLE"
    assert levels["CL5"]["verdict"] == "NOT_CLOSED"
    for lvl in clo["levels"]:
        assert lvl["argument"] and lvl["caveat"]


def test_closure_summary_and_missing_classes():
    clo = load("Q49_CLOSURE.json")
    assert clo["closure_summary"] == {"dim4_fermionic": "CLOSED",
                                      "yukawa_block": "MANDATORY_MIXING_STRUCTURAL",
                                      "eom_derivative": "BASIS_NOT_REDUCED",
                                      "lower_dim": "NOT_APPLICABLE",
                                      "dim5_physical": "NOT_CLOSED"}
    assert clo["n_missing_operator_classes"] == 6
    ops = [m["operator"] for m in clo["missing_operator_classes"]]
    assert len(ops) == 6
    assert all(m["dimension"] == 5 for m in clo["missing_operator_classes"])
    assert all(m["psi_parity"] == "odd" for m in clo["missing_operator_classes"])
    assert all(m["in_manuscript"] is False for m in clo["missing_operator_classes"])
    assert "SIFIRDAN FARKLI" in clo["key_statement"]


# ------------------------------------------------ 7. karsiterim defteri

def test_counterterm_ledger_twelve_classes():
    ctl = load("Q49_COUNTERTERM_LEDGER.json")
    assert ctl["n_diagram_classes"] == 12
    assert len(ctl["diagrams"]) == 12
    assert [d["id"] for d in ctl["diagrams"]] == [f"D{i:02d}" for i in range(1, 13)]


def test_counterterm_ledger_nothing_computed():
    ctl = load("Q49_COUNTERTERM_LEDGER.json")
    assert ctl["n_computed"] == 0
    assert ctl["n_not_computable"] == 10
    assert ctl["n_not_applicable"] == 2
    assert ctl["numeric_assignment"] == 0
    for d in ctl["diagrams"]:
        assert d["status"] in {"NOT_COMPUTABLE_FROM_CANONICAL_INPUTS", "NOT_APPLICABLE"}
        assert d["divergence"] and d["basis_counterpart"]
        assert isinstance(d["missing"], list) and d["missing"]


def test_counterterm_ledger_documented_fields():
    ctl = load("Q49_COUNTERTERM_LEDGER.json")
    for d in ctl["diagrams"]:
        assert d["external"] and d["class"]
        assert isinstance(d["vertices"], list) and d["vertices"]
        assert isinstance(d["internal"], list) and d["internal"]
        assert d["gauge_factor"] and d["flavour_factor"]
    conv = ctl["convention"]
    assert conv["stated_in_manuscript"] is False
    assert "Z_ij" in conv["operator_renormalization"]


def test_counterterm_ledger_psi_classes_hit_missing_basis():
    ctl = load("Q49_COUNTERTERM_LEDGER.json")
    by_id = {d["id"]: d for d in ctl["diagrams"]}
    assert "MOC-2" in by_id["D08"]["basis_counterpart"] or "MOC-3" in by_id["D08"]["basis_counterpart"]
    assert "MOC-1" in by_id["D09"]["basis_counterpart"]


# ------------------------------------------------- 8. Z matrisi / anormal boyut

def test_z_matrix_symbolic_dimensions():
    zmat = load("Q49_Z_MATRIX.json")
    assert zmat["computed"] is False
    assert zmat["matrix_shape"] == [27, 27]
    n = zmat["matrix_shape"][0]
    assert n == 27 == 3 * 3 * 3
    assert zmat["matrix_shape"][1] == n
    assert zmat["entries_total"] == n * n == 729
    assert zmat["entries_computed"] == 0
    assert zmat["no_numeric_assignment"] == {"Z_O": False, "Z_Oi": False}


def test_z_matrix_structure_and_reasons():
    zmat = load("Q49_Z_MATRIX.json")
    assert "Z_Q^{1/2}" in zmat["structure"]["multiplicative_part"]
    assert zmat["structure"]["field_factors_available"] is False
    assert zmat["structure"]["mixing_coefficients_available"] is False
    assert len(zmat["why_not_computed"]) == 5
    for key in ("diagonal", "offdiagonal"):
        assert zmat["symbolic_entries"][key]["value"] is None


def test_anomalous_dimension_not_computed():
    adm = load("Q49_ANOMALOUS_DIMENSION.json")
    assert adm["computed_for_operator"] is False
    assert adm["no_numeric_assignment"] == {"gamma_O": False, "gamma_f": False, "beta": False}
    assert adm["matrix_status"]["entries_computed"] == 0
    assert adm["separations"]["composite_anomalous_dimension"]["gamma_O"] is None


def test_anomalous_dimension_conventions_are_explicit():
    conv = load("Q49_ANOMALOUS_DIMENSION.json")["conventions"]
    assert conv["anomalous_dimension"].startswith("gamma_O := -mu d/dmu ln Z_O")
    assert conv["rg_equation"] == "mu d/dmu O_R = -gamma_O O_R"
    assert conv["stated_in_manuscript"] is False
    assert "transpoz" in conv["transpose_convention"]


def test_ms_pole_identity_algebra_is_consistent():
    """gamma_O := -mu d ln Z/dmu konvansiyonunda: gamma_O^(1) = +2 z1, z2 = z1(z1+b0)/2."""
    ident = load("Q49_ANOMALOUS_DIMENSION.json")["ms_pole_identity"]
    z1 = ident["inputs"]["z1"]
    b0 = ident["inputs"]["b0"]
    assert ident["check_passed"] is True
    assert abs(ident["z2_required"] - z1 * (z1 + b0) / 2.0) < 1e-12
    # yanlis z2 kutbu birakir -> ozdeslik bos degil
    assert abs(ident["gamma_Z_g4_pole_with_arbitrary_z2"]) > 1e-6
    assert abs(ident["gamma_Z_g4_pole_with_required_z2"]) < 1e-12
    # sonlu kisim: gamma_Z = -2 z1  ->  gamma_O = +2 z1
    assert abs(ident["gamma_Z_finite_g2"] + 2 * z1) < 1e-12
    assert abs(ident["gamma_O_finite_g2"] - 2 * z1) < 1e-12
    assert "+2 z1" in ident["interpretation"]


# ------------------------------------------------- 9. Wilson RG tutarliligi

def test_wilson_flow_symbolic_only():
    wrg = load("Q49_WILSON_RG_FLOW.json")
    assert wrg["computed"] is False
    assert wrg["no_numeric_assignment"] is True
    assert wrg["values_assigned"] == {"C_f": None, "Lambda": None, "gamma_O": None}
    eq = wrg["symbolic_equations"]
    assert "C_f(mu) gamma_O(mu)" in eq["wilson_flow"]
    assert "mu d/dmu Lambda = 0" in eq["lambda_role"]
    assert len(eq["required_beta_functions"]) == 4


def test_wilson_flow_algebraic_check_passed():
    wrg = load("Q49_WILSON_RG_FLOW.json")
    chk = wrg["algebraic_check"]
    assert chk["passed"] is True
    assert chk["max_residual"] < 1e-10
    assert chk["matrix_size"] == 3
    assert "komut etmeyen" in wrg["consistency_argument"] or "C gamma Z" in wrg["consistency_argument"]
    scheme = wrg["scheme_dependence"]
    assert scheme["scheme_dependent_intermediate"]
    assert scheme["scheme_independent_physical"]


# ------------------------------------------- 10. psi kaynak terimi

def test_psi_source_five_questions():
    psi = load("Q49_PSI_SOURCE_RG.json")
    assert psi["n_questions"] == 5
    assert len(psi["answers"]) == 5
    assert psi["status_counts"] == {"MISSING_INPUT": 4, "SYMBOLIC_ONLY": 1}
    joined = " ".join(a["answer"] for a in psi["answers"])
    assert "Z_psi^{1/2}" in joined
    assert "HAYIR" in joined
    assert "gamma_O" in joined


def test_psi_source_distinguishes_gamma_from_expectation():
    psi = load("Q49_PSI_SOURCE_RG.json")
    assert "OTOMATIK OLARAK VERMEZ" in psi["key_statement"]
    assert psi["q48_link"]["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert "5." in psi["answers"][4]["q"]


# ----------------------------------------------------- 11. karar / degismezler

def test_verdict_label_and_options():
    ver = load("Q49_VERDICT.json")
    assert ver["verdict"] == "SYMBOLIC_STRUCTURE_ONLY"
    assert ver["verdict"] in VERDICTS
    assert set(ver["verdict_options"]) == VERDICTS
    assert set(ver["why_not_others"]) == VERDICTS - {"SYMBOLIC_STRUCTURE_ONLY"}
    assert ver["q48_verdict_updated"] is False
    assert ver["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert ver["q47_verdict_changed"] is False


def test_verdict_decisions_all_six():
    dec = load("Q49_VERDICT.json")["decisions"]
    for key in ("operator_basis_closure", "Z_O", "Z_Oi", "gamma_O",
                "wilson_rg_flow", "physical_source_expectation"):
        assert key in dec, key
    assert dec["Z_O"]["value"] is None
    assert dec["Z_Oi"]["value"] is None
    assert dec["gamma_O"]["value"] is None
    assert dec["wilson_rg_flow"]["decision"] == "SYMBOLIC_ONLY"
    assert dec["physical_source_expectation"]["decision"] == "UNDEFINED"
    assert dec["operator_basis_closure"]["decision"] == "PARTIAL"


def test_invariants_frozen_and_no_numeric_assignment():
    inv = load("Q49_INVARIANTS.json")
    assert inv["numeric_assignments"] == 0
    for sym, entry in inv["numeric_assignment_audit"].items():
        assert entry["assigned"] is False, sym
    assert len(inv["numeric_assignment_audit"]) == 14
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["p01_v1_1_opened"] is False
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["q47_verdict_changed"] is False
    assert inv["q48_verdict_updated"] is False
    assert inv["s1_status"] == "SUSPENDED_PENDING_PREREQUISITE"
    for flag in ("no_simulation", "no_ode_solution", "no_parameter_scan", "no_new_physics",
                 "no_new_parameter_added", "no_new_source_term_added", "no_invented_coefficient"):
        assert inv[flag] is True, flag


# ------------------------------------------------------ 12. kanit defteri

def test_claim_ledger_fields_and_labels():
    led = load("Q49_CLAIM_LEDGER.json")
    assert led["n_claims"] == 28
    assert led["ids_unique"] is True
    required = {"id", "mathematical_expression", "source", "evidence_type",
                "renormalization_assumption", "physical_scope", "uncertainty", "decision_label"}
    for claim in led["claims"]:
        for field in required:
            assert claim[field] not in (None, ""), (claim["id"], field)
        assert claim["decision_label_code"] in {"MP", "NR", "AD", "CS", "AF"}
        assert claim["source"]
    assert led["relation_to_prior"] == {"o45": 45, "o46": 25, "o47": 23, "q47": 24,
                                        "q48": 26, "modified": False}
    assert led["label_counts"]["NUMERICALLY_REPRODUCED"] >= 4
    assert led["label_counts"]["ABSENCE_EVIDENCE"] >= 1
    assert led["label_counts"]["RETRACTED"] == 0


def test_claim_ledger_has_scope_claims():
    led = load("Q49_CLAIM_LEDGER.json")
    by_id = {c["id"]: c for c in led["claims"]}
    assert "SAYISAL deger YOK" in by_id["Q49-L16"]["statement"]
    assert "TEK-ILMEK HESABI DEGILDIR" in by_id["Q49-L27"]["statement"]
    assert "KAPALI DEGIL" in by_id["Q49-L11"]["statement"]


# ------------------------------------------------ 13. numerik/cebirsel

def test_numeric_checks_all_pass():
    num = load("Q49_NUMERIC_IDENTITIES.json")
    assert num["n_checks"] == 9
    assert num["all_passed"] is True
    assert num["failing"] == []
    by_id = {c["id"]: c for c in num["checks"]}


def test_group_theory_values():
    num = load("Q49_NUMERIC_IDENTITIES.json")
    by_id = {c["id"]: c for c in num["checks"]}
    assert abs(by_id["N0"]["CF"] - 4.0 / 3.0) < 1e-12
    assert by_id["N0"]["max_abs_diff"] <= by_id["N0"]["tolerance"]
    assert by_id["N1"]["max_abs_diff"] <= by_id["N1"]["tolerance"]
    assert abs(by_id["N2"]["ratio"] + 0.75) < 1e-12
    assert by_id["N3"]["ok"] is True
    assert by_id["N3"]["psi_O_SM_dim"] == 5
    assert by_id["N3"]["U_Y_dim"] == 4
    assert by_id["N3"]["coeff_dim"] == -1
    assert by_id["N4"]["n_scalar_bilinears"] == 2
    assert by_id["N5"]["ok"] is True
    assert by_id["N6"]["max_abs_diff"] <= by_id["N6"]["tolerance"]


def test_numeric_checks_declare_their_limits():
    num = load("Q49_NUMERIC_IDENTITIES.json")
    assert "DOGRULUGUNU kanitlamaz" in num["explicit_limit"]
    assert "ILMEK HESABI DEGIL" in num["purpose"]


# ------------------------------------------------------------ 14. olgunluk

def test_completion_weights_and_percentages():
    comp = load("Q49_COMPLETION.json")
    assert abs(comp["weight_sum"] - 1.0) < 1e-9
    assert comp["engineering_maturity_pct"] == 88.0
    assert comp["physics_completion_pct"] == 0.0
    zero = [c for c in comp["components"] if c["score"] == 0.0]
    assert len(zero) == 2
    assert any("tek-ilmek" in c["component"].lower() for c in zero)
    assert "OLCMEZ" in comp["definition"]
    assert comp["anchors_ok"] is True


# ----------------------------------------------------------- 15. MD'ler

def test_markdown_closing_headings():
    for name in MD_FILES:
        text = (PKG / name).read_text(encoding="utf-8")
        for heading in CLOSING_HEADINGS:
            assert heading in text, (name, heading)


def test_markdown_report_content():
    rapor = (PKG / "RAPOR_Q49_ONE_LOOP_RENORMALIZATION.md").read_text(encoding="utf-8")
    assert "SYMBOLIC_STRUCTURE_ONLY" in rapor
    assert "RENORMALIZATION_INCOMPLETE" in rapor
    assert "OPERATOR_NOT_PHYSICALLY_SPECIFIED" in rapor
    assert any(ord(c) > 127 for c in rapor)          # Turkce karakterler korunmus
    uzlas = (PKG / "Q48_KARAR_UZLASTIRMASI_Q49.md").read_text(encoding="utf-8")
    assert "DEĞİŞMEDİ" in uzlas
    psi = (PKG / "PSI_KAYNAK_TERIMI_RG_TUTARLILIGI_Q49.md").read_text(encoding="utf-8")
    for i in range(1, 6):
        assert f"### {i}." in psi
    kars = (PKG / "TEK_ILMEK_KARSITERIMLERI_Q49.md").read_text(encoding="utf-8")
    assert "NOT_COMPUTABLE" in kars


# ------------------------------------------------------------ 16. main ozet

def test_main_summary_consistency():
    main = load("Q49_MAIN.json")
    s = main["sections"]
    assert s["provenance"] == "TAM DOGRULANDI"
    assert s["anchors"] == 44
    assert s["absence_all_zero"] is True
    assert s["input_items"] == 24
    assert s["operators"] == 3
    assert s["missing_operator_classes"] == 6
    assert s["counterterm_classes"] == 12
    assert s["counterterm_computed"] == 0
    assert s["z_entries_computed"] == 0
    assert s["z_shape"] == [27, 27]
    assert s["gamma_O_computed"] is False
    assert s["claims"] == 28
    assert s["verdict"] == "SYMBOLIC_STRUCTURE_ONLY"
    assert s["q48_verdict_updated"] is False
    assert s["engineering_maturity_pct"] == 88.0
    assert s["physics_completion_pct"] == 0.0
    assert main["next_question"] == "Q50-PSI-DIM5-BOSONIC-BASIS"
    assert main["numeric_assignments"] == 0
    assert main["manifest"]["mismatches"] == 0


# --------------------------------------------------------------- 17. modul

def test_module_ascii_stdlib_and_guards():
    src = MODULE.read_text(encoding="utf-8")
    assert [i + 1 for i, l in enumerate(src.splitlines())
            if any(ord(c) > 127 for c in l)] == []
    imports = set(re.findall(r"^(?:import|from)\s+([A-Za-z_][\w.]*)", src, re.M))
    allowed = {"__future__", "cmath", "datetime", "hashlib", "json", "math", "pathlib",
               "random", "subprocess", "sys"}
    assert imports <= allowed, imports - allowed
    assert '"--manifest-only"' in src
    assert "cecf650" in src
    assert "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa" in src
    for name in ("v2.7.10_o45_scientific_closure", "v2.7.11_o46_psi_seed_admissibility",
                 "v2.7.12_o47_z2_source_reconciliation", "v2.7.13_q47_cf_provenance",
                 "v2.7.14_q48_osm_renormalized_definition"):
        assert f"import {name}" not in src and f"from {name}" not in src


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))
