"""Q47 — eslesme, operator ve kaynak kokeni denetimi testleri (salt-okunur).

Bu testler yalnizca paketin kendi kanit dosyalarini denetler. Simulasyon, ODE
cozumu veya parametre taramasi baslatmazlar; git cagirmazlar (sig CI
checkout'unda da ayni sonucu verirler).
"""

import hashlib
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.13_q47_cf_provenance"
O47 = ROOT / "validation/v2.7.12_o47_z2_source_reconciliation"
O46 = ROOT / "validation/v2.7.11_o46_psi_seed_admissibility"
O45 = ROOT / "validation/v2.7.10_o45_scientific_closure"
MANIFEST = PKG / "Q47_SHA256_MANIFEST.txt"

REQUIRED_MD = [
    "RAPOR_Q47_CF_PROVENANCE.md",
    "OPERATOR_KATSAYI_ZINCIRI_Q47.md",
    "STANDARD_MODEL_BEKLENTI_DEGERI_Q47.md",
    "KAYNAK_TERIMI_TURETIMI_Q47.md",
    "FIZIKSEL_DURUM_MATRISI_Q47.md",
    "O46_O47_KARAR_UZLASTIRMASI_Q47.md",
]
REQUIRED_JSON = [
    "Q47_COUPLING_LEDGER.json",
    "Q47_OPERATOR_MAP.json",
    "Q47_SOURCE_TERM.json",
    "Q47_PHYSICAL_CASE_MATRIX.json",
]
EXTRA_JSON = [
    "Q47_SOURCE_MAP.json",
    "Q47_PROVENANCE.json",
    "Q47_RECONCILIATION.json",
    "Q47_RESEARCH_DECISION.json",
    "Q47_INVARIANTS.json",
    "Q47_CLAIM_LEDGER.json",
    "Q47_COMPLETION.json",
    "Q47_MAIN.json",
]
CLOSING_HEADINGS = [
    "Tamamlananlar",
    "Kalanlar",
    "Kaynak teriminin durumu",
    "M0/M1/M2 kararları",
    "Eksik fiziksel girdiler",
    "Bir sonraki araştırma sorusu",
    "Mühendislik/nümerik doğrulama olgunluğu",
]
FINAL_VERDICTS = {
    "SOURCE_ABSENT",
    "SOURCE_PRESENT_BUT_UNQUANTIFIED",
    "SOURCE_QUANTIFIABLE",
    "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
}
CASE_COLUMNS = [
    "psi_source_term",
    "psi0_invariance",
    "classical_homogeneous_seed",
    "quantum_expectation_value",
    "physical_predictability",
    "missing_inputs",
]
ALLOWED_LABELS = {
    "MATHEMATICALLY_PROVEN",
    "NUMERICALLY_REPRODUCED",
    "ANALYTICALLY_DERIVED",
    "CONDITIONALLY_SUPPORTED",
    "UNRESOLVED",
    "RETRACTED",
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(text: str) -> str:
    for sub, plain in (("\u2080", "0"), ("\u2081", "1"), ("\u2082", "2"), ("\u2083", "3")):
        text = text.replace(sub, plain)
    return text


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def txt_manifest(path: pathlib.Path) -> dict:
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        h, rel = ln.split("  ", 1)
        out[rel.strip()] = h.strip()
    return out


# ------------------------------------------------------------------- varlik


@pytest.mark.parametrize("name", REQUIRED_MD)
def test_required_reports_exist(name):
    p = PKG / name
    assert p.is_file(), f"eksik rapor: {name}"
    assert p.stat().st_size > 1500


@pytest.mark.parametrize("name", REQUIRED_JSON + EXTRA_JSON)
def test_required_jsons_exist(name):
    assert (PKG / name).is_file(), f"eksik JSON: {name}"


def test_manifest_exists_and_has_no_self_entry():
    assert MANIFEST.is_file()
    text = MANIFEST.read_text(encoding="utf-8")
    assert "Q47_SHA256_MANIFEST.txt" not in text
    assert "__pycache__" not in text


def test_manifest_matches_package_files():
    entries = txt_manifest(MANIFEST)
    on_disk = {
        str(p.relative_to(ROOT)).replace("\\", "/")
        for p in PKG.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST.name
    }
    assert set(entries) == on_disk
    bad = [r for r, h in entries.items() if sha256_file(ROOT / r) != h]
    assert not bad, f"hash uyusmazligi: {bad}"


def test_manifest_declares_file_count():
    text = MANIFEST.read_text(encoding="utf-8")
    m = re.search(r"# dosya sayisi: (\d+)", text)
    assert m
    n_listed = len([ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")])
    assert int(m.group(1)) == n_listed


# -------------------------------------------------------------------- modul


def test_module_is_stdlib_only_and_not_a_simulation():
    src = (PKG / "code/ptum_q47_provenance.py").read_text(encoding="utf-8")
    for forbidden in ("import numpy", "import scipy", "from scipy", "solve_ivp", "import sympy", "import mpmath"):
        assert forbidden not in src, f"yasakli bagimlilik: {forbidden}"
    assert "def main(" in src
    assert 'if __name__ == "__main__":' in src


# ---------------------------------------------------------- kaynak haritasi


def test_source_map_entries_all_token_verified():
    d = load("Q47_SOURCE_MAP.json")
    assert d["n_entries"] == 31
    assert d["all_tokens_ok"] is True
    assert d["missing_tokens"] == []
    assert d["tex_sha256"].startswith("0d326d5e")


def test_source_map_spans_inside_main_tex():
    d = load("Q47_SOURCE_MAP.json")
    lines = (ROOT / "main.tex").read_text(encoding="utf-8").splitlines()
    for e in d["entries"]:
        start, stop = e["span"]
        assert 1 <= start <= e["line"] <= stop <= len(lines)
        assert lines[e["span"][0] - 1] == e["text"].splitlines()[0]


def test_source_map_key_anchors():
    k = load("Q47_SOURCE_MAP.json")["key_lines"]
    tex = (ROOT / "main.tex").read_text(encoding="utf-8").splitlines()
    assert r"\mathcal{L}_{\rm rh}" in tex[k["reheating_lagrangian"] - 1]
    assert r"\mathcal{O}_{\rm SM}={}&" in tex[k["operator_definition"] - 1]
    assert r"dimensionless flavour matrices" in tex[k["wilson_definition"] - 1]
    assert r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0." in tex[k["writer_psi_full_eom"] - 1]


# ------------------------------------------------------- katsayi zinciri


def test_coupling_ledger_has_thirteen_entries():
    d = load("Q47_COUPLING_LEDGER.json")
    assert d["n_entries"] == 13
    ids = [e["id"] for e in d["entries"]]
    assert ids == [f"Q47-C{i:02d}" for i in range(1, 14)]


def test_coupling_ledger_no_numeric_values():
    d = load("Q47_COUPLING_LEDGER.json")
    assert d["n_with_numeric_value"] == 0
    assert d["n_unspecified"] == 12
    for e in d["entries"]:
        if e["id"] != "Q47-C11":
            assert e["canonical_value"] is None
            assert e["status"] == "UNSPECIFIED"
        assert e["source_lines"], e["id"]
        assert isinstance(e["dimension"], int)


def test_coupling_dimensions_match_text():
    d = {e["id"]: e for e in load("Q47_COUPLING_LEDGER.json")["entries"]}
    assert d["Q47-C01"]["dimension"] == 0   # C_d
    assert d["Q47-C04"]["dimension"] == 0   # C_f
    assert d["Q47-C06"]["dimension"] == 1   # Lambda
    assert d["Q47-C07"]["dimension"] == -1  # C_f / Lambda
    assert d["Q47-C08"]["dimension"] == 0   # y^S
    assert d["Q47-C12"]["dimension"] == 1   # v_H
    assert d["Q47-C13"]["dimension"] == 0   # g_psiH


def test_coupling_ledger_same_coefficient_check():
    d = load("Q47_COUPLING_LEDGER.json")["same_coefficient_check"]
    assert d["answer"] == "HAYIR"
    assert d["assumed_equality"] is False
    assert len(d["evidence"]) >= 4


def test_coupling_ledger_normalization_has_no_extra_factors():
    d = load("Q47_COUPLING_LEDGER.json")["normalization"]
    assert "U_Y = psi O_SM / Lambda" in d["U_Y"]
    assert "yok" in d["extra_factors"].lower()


def test_coupling_ledger_does_not_assume_3x3_for_C():
    d = {e["id"]: e for e in load("Q47_COUPLING_LEDGER.json")["entries"]}
    assert "metin boyut sayisini vermez" in d["Q47-C01"]["matrix_shape"]
    assert "3x3" in d["Q47-C11"]["matrix_shape"]


# ---------------------------------------------------------- operator haritasi


def test_operator_map_structure():
    d = load("Q47_OPERATOR_MAP.json")
    op = d["operator"]
    assert op["n_monomials"] == 3
    assert op["includes_hc"] is True
    assert op["dimension"] == 4
    assert op["in_action"] is True
    assert op["active_in_homogeneous_code"] is False
    assert op["renormalizable"] is False
    assert len(op["components"]) == 4


def test_operator_map_five_expectation_concepts():
    d = load("Q47_OPERATOR_MAP.json")
    assert d["n_expectation_concepts"] == 5
    ids = [e["id"] for e in d["expectation_values"]]
    assert ids == ["E1", "E2", "E3", "E4", "E5"]
    for e in d["expectation_values"]:
        assert e["status"] in {"DEFINED", "PARTIALLY_DEFINED", "NOT_DEFINED",
                               "DEFINED_AS_ZERO_BY_ASSUMPTION"}
        assert e["why"]
        assert e["source_lines"]
    assert sum(d["status_counts"].values()) == 5


def test_operator_map_expectation_statuses_are_conservative():
    d = {e["id"]: e for e in load("Q47_OPERATOR_MAP.json")["expectation_values"]}
    assert d["E1"]["status"] == "NOT_DEFINED"
    assert d["E2"]["status"] == "PARTIALLY_DEFINED"
    assert d["E3"]["status"] == "NOT_DEFINED"
    assert d["E4"]["status"] == "NOT_DEFINED"
    assert d["E5"]["status"] == "DEFINED_AS_ZERO_BY_ASSUMPTION"


def test_operator_map_does_not_assume_vev():
    d = load("Q47_OPERATOR_MAP.json")
    assert "VARSAYILMAMISTIR" in d["not_assumed"]


# ------------------------------------------------------------ kaynak terimi


def test_source_term_ten_steps():
    d = load("Q47_SOURCE_TERM.json")
    assert d["n_steps"] == 10
    assert [s["step"] for s in d["steps"]] == list(range(1, 11))
    assert d["source_term"]["expression"] == "<O_SM>/Lambda"
    assert d["source_term"]["sign_in_eom"] == "+"
    assert d["source_term"]["dimension"] == 3


def test_source_term_checks_present_and_consistent():
    c = load("Q47_SOURCE_TERM.json")["checks"]
    assert set(c) == {"sign", "dimension", "normalization", "time_dependence",
                      "at_psi_zero", "written_full_eom"}
    assert c["sign"]["numeric_identity"] is True
    assert c["dimension"]["consistent"] is True
    assert c["normalization"]["consistent"] is True
    assert c["time_dependence"]["status"] == "MISSING_INPUT"


def test_source_term_sign_probes_are_exact():
    probes = load("Q47_SOURCE_TERM.json")["checks"]["sign"]["probes"]
    assert len(probes) == 3
    for p in probes:
        assert p["abs_diff"] < 1e-12
        assert p["identity_holds"] is True
        assert p["eps_from_J"] == pytest.approx(-p["J_psi"])


def test_source_term_written_full_eom_matches_derivation():
    c = load("Q47_SOURCE_TERM.json")["checks"]["written_full_eom"]
    assert c["matches_derivation"] is True
    assert "Box psi" in c["expression"]
    assert "O_SM/Lambda" in c["expression"]
    assert "2100" in c["source"]


def test_source_term_identity_with_written_formula():
    d = load("Q47_SOURCE_TERM.json")["identity_with_written_formula"]
    assert d["verified"] is True
    assert d["max_abs_diff"] < 1e-12
    assert "AYNI" in d["statement"]


def test_source_term_thermal_sign_law():
    d = load("Q47_SOURCE_TERM.json")["thermal_sign_law"]
    assert d["all_positive"] is True
    assert len(d["math_probe_scan"]) == 3
    assert "POZITIFTIR" in d["statement"]
    assert "sign(" in d["statement"]
    assert "KEYFI" in d["note"]


def test_source_term_renormalization_and_mixing_are_missing_input():
    d = load("Q47_SOURCE_TERM.json")
    assert d["renormalization"]["status"] == "MISSING_INPUT"
    assert d["operator_mixing"]["status"] == "MISSING_INPUT"
    assert d["operator_mixing"]["found"] is False


def test_source_term_produces_no_number():
    d = load("Q47_SOURCE_TERM.json")["no_number_produced"]
    assert d["true"] is True
    assert "SAYISAL" in d["statement"]


# -------------------------------------------------------- fiziksel matris


def test_case_matrix_four_cases_six_columns():
    d = load("Q47_PHYSICAL_CASE_MATRIX.json")
    assert d["n_cases"] == 4
    assert [c["id"] for c in d["cases"]] == ["F1", "F2", "F3", "F4"]
    assert d["columns"] == CASE_COLUMNS
    for c in d["cases"]:
        for col in CASE_COLUMNS:
            assert c[col], f"{c['id']} / {col} bos"


def test_case_matrix_labels_and_written_state():
    d = load("Q47_PHYSICAL_CASE_MATRIX.json")
    assert d["written_state"] == "F4"
    for c in d["cases"]:
        assert c["label_if_this_case"] in FINAL_VERDICTS
    by = {c["id"]: c for c in d["cases"]}
    assert by["F1"]["label_if_this_case"] == "SOURCE_ABSENT"
    assert by["F2"]["label_if_this_case"] == "SOURCE_ABSENT"
    assert by["F3"]["label_if_this_case"] == "SOURCE_PRESENT_BUT_UNQUANTIFIED"
    assert by["F4"]["label_if_this_case"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"


def test_case_matrix_f3_has_seed_and_f1_does_not():
    by = {c["id"]: c for c in load("Q47_PHYSICAL_CASE_MATRIX.json")["cases"]}
    assert by["F1"]["classical_homogeneous_seed"] == "YOK"
    assert "VAR" in by["F3"]["classical_homogeneous_seed"]
    assert "KORUNUR" in by["F1"]["psi0_invariance"]
    assert "KAYBOLUR" in by["F3"]["psi0_invariance"]


# ------------------------------------------------------------- karar


def test_reconciliation_single_final_verdict():
    d = load("Q47_RECONCILIATION.json")
    assert d["final_verdict"] in FINAL_VERDICTS
    assert d["final_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert len(d["final_verdict_options"]) == 4


def test_reconciliation_keeps_prior_verdicts():
    d = load("Q47_RECONCILIATION.json")
    assert d["o46_verdict"] == "NOT_ADMISSIBLE_IN_CURRENT_MODEL"
    assert d["o46_verdict_changed"] is False
    assert d["o47_verdict"] == "CONDITIONAL_ON_Cf"
    assert d["o47_verdict_changed"] is False


def test_reconciliation_rejects_other_three_options():
    d = load("Q47_RECONCILIATION.json")
    rejected = {r["option"] for r in d["rejected_options"]}
    assert rejected == FINAL_VERDICTS - {d["final_verdict"]}


def test_reconciliation_invariants_unchanged():
    d = load("Q47_RECONCILIATION.json")["invariants_unchanged"]
    assert d["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert d["stage_5"] == "CLOSED"
    assert d["p01"] == "NOT STARTED"
    assert d["pr_state"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert (d["o45_claims"], d["o46_claims"], d["o47_claims"]) == (45, 25, 23)


def test_reconciliation_no_impossibility_claim():
    d = load("Q47_RECONCILIATION.json")
    assert "DEGILDIR" in d["no_impossibility_claim"]
    assert "SUSPENDED_PENDING_PREREQUISITE" in d["s1_status"]


# ------------------------------------------------------- arastirma karari


def test_research_decision_answer_and_no_magnitude():
    d = load("Q47_RESEARCH_DECISION.json")
    assert d["magnitude_estimation_attempted"] is False
    assert "HESAPLANABILIR DEGIL" in d["answer"]
    assert "KOSULLU" in d["answer"]


def test_research_decision_ranked_inputs():
    d = load("Q47_RESEARCH_DECISION.json")
    assert d["n_inputs"] == 6
    ranks = [r["rank"] for r in d["ranked_missing_inputs"]]
    assert ranks == [1, 2, 3, 4, 5, 6]
    assert d["classification_counts"] == {"MODEL_EXTENSION": 3, "CANONICAL_COMPLETION": 3}
    for r in d["ranked_missing_inputs"]:
        assert r["classification"] in {"MODEL_EXTENSION", "CANONICAL_COMPLETION"}


def test_research_decision_next_question():
    d = load("Q47_RESEARCH_DECISION.json")["next_question"]
    assert d["name"] == "Q48-OSM-RENORMALIZED-DEFINITION"
    assert d["candidates_considered"] == 3
    assert len(d["deferred"]) == 2


# --------------------------------------------------------------- defter


def test_ledger_claim_count_and_ids():
    d = load("Q47_CLAIM_LEDGER.json")
    assert d["n_claims"] == 24
    assert d["ids_unique"] is True
    assert [c["id"] for c in d["claims"]] == [f"Q47-L{i:02d}" for i in range(1, 25)]


def test_ledger_labels_closed_set():
    d = load("Q47_CLAIM_LEDGER.json")
    assert {c["label"] for c in d["claims"]} <= ALLOWED_LABELS
    assert sum(d["label_counts"].values()) == d["n_claims"]


def test_ledger_prior_claims_unchanged():
    rel = load("Q47_CLAIM_LEDGER.json")["relation_to_prior"]
    assert rel == {"o45_n_claims": 45, "o46_n_claims": 25, "o47_n_claims": 23, "modified": False}


def test_ledger_claims_have_sources_and_scope():
    for c in load("Q47_CLAIM_LEDGER.json")["claims"]:
        assert c["source"], c["id"]
        assert c["arm_scope"] in {"PRIMARY", "CONTROL", "BOTH", "DENKLEM_DUZEYI"}
        assert c["limitations"] is not None


# ------------------------------------------------------------ invariantlar


def test_invariants_freeze_statuses():
    d = load("Q47_INVARIANTS.json")
    assert d["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert d["gate_status_changed"] is False
    assert d["stage_5"] == "CLOSED" and d["stage_5_changed"] is False
    assert d["p01"] == "NOT STARTED" and d["p01_v1_1_opened"] is False
    assert d["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    for flag in ("no_simulation", "no_ode_solution", "no_parameter_scan", "no_new_physics",
                 "no_new_parameter_added", "no_new_source_term_added",
                 "magnitude_estimation_attempted"):
        assert d[flag] is False if flag == "magnitude_estimation_attempted" else True


def test_invariants_p01_hash():
    d = load("Q47_INVARIANTS.json")
    p01 = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
    assert sha256_file(p01) == d["p01_v1_0_hash"]
    assert d["p01_v1_0_hash_unchanged"] is True


def test_provenance_records_prior_commits():
    d = load("Q47_PROVENANCE.json")
    assert d["o47_commit"] == "2011a29"
    assert d["o47_parent"] == "cf8186d"
    assert d["checks"]["o47_manifest"]["observed"] == 26
    assert d["checks"]["o46_manifest"]["observed"] == 19
    assert d["checks"]["o45_manifest"]["observed"] == 34
    assert d["failing_checks"] == []
    assert "TAM DOGRULANDI" in d["verdict"]


def test_prior_packages_untouched():
    o47 = txt_manifest(O47 / "O47_SHA256_MANIFEST.txt")
    assert len(o47) == 26
    assert not [r for r, h in o47.items() if sha256_file(ROOT / r) != h]
    o46 = txt_manifest(O46 / "O46_SHA256_MANIFEST.txt")
    assert len(o46) == 19
    assert not [r for r, h in o46.items() if sha256_file(ROOT / r) != h]
    o45 = json.loads((O45 / "SHA256_MANIFEST_O45.json").read_text(encoding="utf-8"))
    assert len(o45["files"]) == 34
    assert not [f["path"] for f in o45["files"] if sha256_file(ROOT / f["path"]) != f["sha256"]]


# ------------------------------------------------------------- olgunluk


def test_completion_is_engineering_only():
    d = load("Q47_COMPLETION.json")
    assert d["engineering_maturity_pct"] == 93.0
    assert d["weight_sum"] == pytest.approx(1.0)
    assert "MUHENDISLIK" in d["definition"]
    assert "DEGILDIR" in d["definition"]
    scores = {c["component"]: c["score"] for c in d["components"]}
    assert min(scores.values()) == 0.0


def test_main_json_summary_consistent():
    d = load("Q47_MAIN.json")
    s = d["sections"]
    assert s["anchors"] == 31
    assert s["couplings"] == 13
    assert s["couplings_with_numeric_value"] == 0
    assert s["expectation_concepts"] == 5
    assert s["source_steps"] == 10
    assert s["physical_cases"] == 4
    assert s["claims"] == 24
    assert s["final_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert s["missing_inputs"] == 6
    assert s["engineering_maturity_pct"] == 93.0
    assert d["o46_verdict_changed"] is False and d["o47_verdict_changed"] is False
    assert d["magnitude_estimation_attempted"] is False
    assert d["manifest"]["mismatches"] == 0


# --------------------------------------------------------------- raporlar


@pytest.mark.parametrize("name", REQUIRED_MD)
def test_reports_end_with_required_headings(name):
    tail = norm((PKG / name).read_text(encoding="utf-8")[-5000:])
    for heading in CLOSING_HEADINGS:
        assert heading in tail, f"{name}: eksik kapanis basligi -> {heading}"
    assert "%93.0" in tail
    assert "değildir" in tail.lower() or "degildir" in tail.lower()


@pytest.mark.parametrize("name", REQUIRED_MD)
def test_reports_have_no_placeholders(name):
    text = (PKG / name).read_text(encoding="utf-8")
    for token in ("TODO", "TBD", "FIXME", "lorem", "XXX", "???", "{{", "}}"):
        assert token not in text, f"{name}: yer tutucu -> {token}"


def test_main_report_covers_research_question():
    text = (PKG / "RAPOR_Q47_CF_PROVENANCE.md").read_text(encoding="utf-8")
    for needle in ("J_ψ", "⟨O_SM⟩/Λ", "C_f/Λ", "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
                   "F4", "Q48-OSM-RENORMALIZED-DEFINITION", "93.0"):
        assert needle in text, needle


def test_operator_chain_report_covers_same_coefficient_check():
    text = (PKG / "OPERATOR_KATSAYI_ZINCIRI_Q47.md").read_text(encoding="utf-8")
    assert "C_f" in text and "1/Λ" in text
    assert "HAYIR" in text
    assert "0 / 13" in text


def test_source_report_states_written_eom():
    text = (PKG / "KAYNAK_TERIMI_TURETIMI_Q47.md").read_text(encoding="utf-8")
    assert "eq:psi_full_reheating_eom" in text
    assert "2100" in text
    assert "0.0" in text


def test_decision_report_lists_all_four_verdicts():
    text = (PKG / "O46_O47_KARAR_UZLASTIRMASI_Q47.md").read_text(encoding="utf-8")
    for v in FINAL_VERDICTS:
        assert v in text, v
