"""O4.7 — Z2-kirici operator ve kanonik kaynak mutabakati testleri.

Bu testler yalnizca paketin kendi kanit dosyalarini denetler. Hicbir simulasyon,
ODE cozumu veya parametre taramasi baslatmazlar. Modul git cagirmaz; bu nedenle
sig (shallow) CI checkout'unda da ayni sonucu verirler.
"""

import hashlib
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.12_o47_z2_source_reconciliation"
RAW = PKG / "raw"
MANIFEST = PKG / "O47_SHA256_MANIFEST.txt"

REQUIRED_MD = [
    "RAPOR_O47_Z2_SOURCE_RECONCILIATION.md",
    "BOYUT5_OPERATOR_DERIVATION_O47.md",
    "Z2_VE_DEGISMEZ_ALT_UZAY_O47.md",
    "UC_MODEL_DURUMU_MATRISI_O47.md",
    "O46_KARAR_YENIDEN_DEGERLENDIRME_O47.md",
    "CI_TEST_KAPSAM_DENETIMI_O47.md",
]
REQUIRED_JSON = [
    "O47_OPERATOR_DERIVATION.json",
    "O47_MODEL_CASE_MATRIX.json",
    "O47_CI_TEST_ACCOUNTING.json",
    "O47_CLAIM_LEDGER.json",
]
EXTRA_JSON = [
    "O47_OPERATOR_SOURCE_MAP.json",
    "O47_OPERATOR_ANATOMY.json",
    "O47_CONCEPT_SEPARATION.json",
    "O47_DECISION_REVIEW.json",
    "O47_PROVENANCE.json",
    "O47_INVARIANTS.json",
    "O47_COMPLETION.json",
    "O47_NEXT_QUESTION.json",
    "O47_MAIN.json",
]
CLOSING_HEADINGS = [
    "Tamamlananlar",
    "Kalanlar",
    "Z2 simetrisi kararı",
    "ψ = 0 değişmezliği kararı",
    "O4.6 kararının durumu",
    "CI test kapsamı",
    "Sonraki bilimsel araştırma sorusu",
    "Mühendislik/nümerik doğrulama olgunluğu",
]
ALLOWED_LABELS = {
    "MATHEMATICALLY_PROVEN",
    "NUMERICALLY_REPRODUCED",
    "ANALYTICALLY_DERIVED",
    "CONDITIONALLY_SUPPORTED",
    "UNRESOLVED",
    "RETRACTED",
}
CASE_COLUMNS = [
    "z2_status",
    "source_at_psi_zero",
    "homogeneous_invariance",
    "full_classical_invariance",
    "physical_seed_production",
    "effect_on_o46",
]


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(text: str) -> str:
    """Alt-simge karakterlerini ASCII'ye indirger (Z2 <-> Z₂)."""
    for sub, plain in (("\u2080", "0"), ("\u2081", "1"), ("\u2082", "2"), ("\u2083", "3"),
                       ("\u2084", "4"), ("\u2085", "5")):
        text = text.replace(sub, plain)
    return text


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ §varlik


@pytest.mark.parametrize("name", REQUIRED_MD)
def test_required_reports_exist(name):
    p = PKG / name
    assert p.is_file(), f"eksik rapor: {name}"
    assert p.stat().st_size > 1500, f"{name} cok kisa"


@pytest.mark.parametrize("name", REQUIRED_JSON)
def test_required_jsons_exist(name):
    assert (PKG / name).is_file(), f"eksik JSON: {name}"


@pytest.mark.parametrize("name", EXTRA_JSON)
def test_supporting_jsons_exist(name):
    assert (PKG / name).is_file()


def test_manifest_exists_and_has_no_self_entry():
    assert MANIFEST.is_file()
    text = MANIFEST.read_text(encoding="utf-8")
    assert "O47_SHA256_MANIFEST.txt" not in text, "manifest kendisini listeliyor"
    assert "__pycache__" not in text


def test_manifest_matches_package_files():
    entries = {}
    for ln in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        h, rel = ln.split("  ", 1)
        entries[rel.strip()] = h.strip()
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
    assert m, "manifest dosya sayisi basligi yok"
    n_listed = len([ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")])
    assert int(m.group(1)) == n_listed


# ------------------------------------------------------------------ §modul


def test_module_is_stdlib_only_and_not_a_simulation():
    src = (PKG / "code/ptum_o47_reconciliation.py").read_text(encoding="utf-8")
    for forbidden in ("import numpy", "import scipy", "from scipy", "solve_ivp", "import sympy", "import mpmath"):
        assert forbidden not in src, f"yasakli bagimlilik: {forbidden}"
    assert "import subprocess" in src  # yalnizca git durumu icin


def test_module_has_main_entrypoint():
    src = (PKG / "code/ptum_o47_reconciliation.py").read_text(encoding="utf-8")
    assert "def main(" in src
    assert 'if __name__ == "__main__":' in src


# --------------------------------------------------------- §operator haritasi


def test_operator_source_map_entries_all_token_verified():
    m = load("O47_OPERATOR_SOURCE_MAP.json")
    assert m["n_entries"] == 19
    assert m["all_tokens_ok"] is True
    assert m["missing_tokens"] == []
    assert m["tex_sha256"].startswith("0d326d5e")


def test_operator_source_map_spans_are_inside_main_tex():
    m = load("O47_OPERATOR_SOURCE_MAP.json")
    n_lines = len((ROOT / "main.tex").read_text(encoding="utf-8").splitlines())
    for e in m["entries"]:
        assert e["file"] == "main.tex"
        start, stop = e["span"]
        assert 1 <= start <= e["line"] <= stop <= n_lines
        assert e["tokens_ok"] is True


def test_operator_source_map_anchors_are_real_lines():
    lines = (ROOT / "main.tex").read_text(encoding="utf-8").splitlines()
    m = load("O47_OPERATOR_SOURCE_MAP.json")
    for e in m["entries"]:
        assert lines[e["line"] - 1].strip() != ""
        assert e["text"].splitlines()[0] == lines[e["span"][0] - 1]


def test_operator_definition_is_quoted_verbatim():
    m = load("O47_OPERATOR_SOURCE_MAP.json")
    by_kind = {e["kind"]: e for e in m["entries"]}
    op = by_kind["operator_definition"]["text"]
    assert r"\bar Q_L C_d H d_R" in op
    assert r"\bar Q_L C_u\widetilde H u_R" in op
    assert r"\bar L_L C_e H e_R" in op
    assert r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}" in op


def test_operator_anatomy_dimension_and_psi_power():
    a = load("O47_OPERATOR_ANATOMY.json")
    assert a["operator"]["field_powers"]["psi"] == 0
    assert a["operator"]["field_powers"]["derivatives"] == 0
    assert a["operator"]["dimension"]["total"] == 5
    assert a["lagrangian"]["psi_power"]["dim5_term"] == 1
    assert a["lagrangian"]["psi_power"]["higgs_portal_term"] == 2


def test_operator_anatomy_coefficients_are_unfixed():
    a = load("O47_OPERATOR_ANATOMY.json")
    assert a["wilson_coefficients"]["canonical_value"] is None
    assert a["wilson_coefficients"]["values"] == "VERILMEMIS"
    assert a["cutoff"]["value"] == "VERILMEMIS"
    assert "boyutsuz" in a["wilson_coefficients"]["dimension"]


def test_operator_anatomy_parity_and_activity():
    a = load("O47_OPERATOR_ANATOMY.json")
    assert "ISARET DEGISTIRIR" in a["psi_parity"]["verdict"]
    assert a["effective_in_action"]["present_in_manuscript_action"] is True
    assert a["effective_in_action"]["in_scalar_sector_L0"] is False
    assert len(a["when_operator_vanishes"]["conditions"]) >= 4


# ------------------------------------------------------------- §EL turetimi


def test_el_derivation_has_eight_steps():
    d = load("O47_OPERATOR_DERIVATION.json")
    assert [s["step"] for s in d["steps"]] == list(range(1, 9))
    assert all(s["statement"] for s in d["steps"])


def test_el_sign_check_is_consistent():
    d = load("O47_OPERATOR_DERIVATION.json")["sign_check"]
    assert d["consistent"] is True
    assert d["max_abs_diff"] < 1e-9
    for c in d["cases"]:
        assert c["abs_diff"] < 1e-9
        assert c["dL_dpsi_expected"] == pytest.approx(-c["A"] / 3.0)
        assert c["eom_source_term"] == pytest.approx(c["A"] / 3.0)


def test_el_source_term_is_psi_independent():
    d = load("O47_OPERATOR_DERIVATION.json")
    assert d["source_term"]["expression"] == "<O_SM>/Lambda"
    assert "YOK" in d["source_term"]["psi_dependence"]


def test_el_five_questions_are_answered_separately():
    ev = load("O47_OPERATOR_DERIVATION.json")["evaluations"]
    assert sorted(ev) == sorted([
        "1_at_psi_zero", "2_homogeneous_background", "3_spatially_varying_Phi",
        "4_linear_psi_source", "5_z2_broken_but_psi0_invariant",
    ])
    for item in ev.values():
        assert item["answer"] and item["math"]
    assert "SFIR DEGIL" in ev["1_at_psi_zero"]["answer"]
    assert "SFIR DEGIL" in ev["2_homogeneous_background"]["answer"]
    assert "BAGIMSIZ" in ev["3_spatially_varying_Phi"]["answer"]
    assert "EVET" in ev["4_linear_psi_source"]["answer"]
    assert ev["5_z2_broken_but_psi0_invariant"]["answer"].startswith("HAYIR")


def test_el_polynomial_view_is_odd_free_with_degree_zero_source():
    pv = load("O47_OPERATOR_DERIVATION.json")["polynomial_view"]
    assert pv["odd_in_psi"] is False
    assert pv["source_exists"] is True
    assert pv["degree_zero_terms"] == ["<O_SM>/Lambda"]


def test_el_dimension_check_and_no_number_produced():
    d = load("O47_OPERATOR_DERIVATION.json")
    assert d["dimension_check"]["tadpole_term"].rstrip().endswith("= 4  -> Lagrangian boyutu ile uyumlu")
    assert d["no_number_produced"]["true"] is True


# ------------------------------------------------------------- §kavram ayrimi


def test_concept_separation_has_three_concepts():
    d = load("O47_CONCEPT_SEPARATION.json")
    ids = [c["id"] for c in d["concepts"]]
    assert ids == ["C1_SYMMETRY", "C2_NO_SOURCE", "C3_INVARIANT_SUBSPACE"]
    assert set(d["verdict"]) == {"M0", "M1", "M2"}


def test_concept_separation_records_ode_pde_caveat():
    d = load("O47_CONCEPT_SEPARATION.json")
    assert "PDE" in d["ode_pde_caveat"]
    assert "SUNULMAZ" in d["ode_pde_caveat"]
    assert len(d["regularity_requirements"]) >= 3


# --------------------------------------------------------- §model durumlari


def test_model_case_matrix_has_three_cases_and_six_columns():
    d = load("O47_MODEL_CASE_MATRIX.json")
    assert d["n_cases"] == 3
    assert [c["id"] for c in d["cases"]] == ["M0", "M1", "M2"]
    assert d["columns"] == CASE_COLUMNS
    for c in d["cases"]:
        for col in CASE_COLUMNS:
            assert c[col], f"{c['id']} / {col} bos"


def test_model_case_matrix_m2_lists_five_missing_inputs():
    d = load("O47_MODEL_CASE_MATRIX.json")
    m2 = [c for c in d["cases"] if c["id"] == "M2"][0]
    assert len(m2["missing_inputs"]) == 5
    assert {m["status"] for m in m2["missing_inputs"]} == {"MISSING_INPUT"}


def test_model_case_matrix_m0_has_no_source_and_m1_has_one():
    d = load("O47_MODEL_CASE_MATRIX.json")
    by = {c["id"]: c for c in d["cases"]}
    assert by["M0"]["source_at_psi_zero"].startswith("YOK")
    assert "<O_SM>/Lambda" in by["M1"]["source_at_psi_zero"]
    assert by["M0"]["is_canonical_o46_scope"] is True
    assert by["M1"]["is_canonical_o46_scope"] is False


# ------------------------------------------------------------- §karar


def test_decision_review_single_allowed_verdict():
    d = load("O47_DECISION_REVIEW.json")
    assert d["verdict"] == "CONDITIONAL_ON_Cf"
    assert d["verdict"] in d["allowed_verdicts"]
    assert set(d["allowed_verdicts"]) == {
        "CONFIRMED_NOT_ADMISSIBLE",
        "CONFIRMED_NOT_ADMISSIBLE_WITH_SYMMETRY_BREAKING",
        "CONDITIONAL_ON_Cf",
        "REQUIRES_MODEL_SPECIFICATION",
        "RETRACTED",
    }


def test_decision_review_keeps_o46_package_untouched():
    d = load("O47_DECISION_REVIEW.json")
    assert d["scope_correction"]["o46_package_modified"] is False
    assert "O47-L12" in d["scope_correction"]["where_recorded"]


def test_decision_review_gate_status_unchanged():
    d = load("O47_DECISION_REVIEW.json")
    assert d["gate_status_unchanged"] == {
        "Gate 5": "NOT MET",
        "Gate 6": "NOT MET",
        "Gate 8": "PARTIAL",
        "Gate 9": "NOT MET",
    }


def test_decision_review_s1_remains_suspended():
    d = load("O47_DECISION_REVIEW.json")
    assert "SUSPENDED_PENDING_PREREQUISITE" in d["s1_status"]
    assert "DEGISMEZ" in d["s1_status"]


def test_decision_review_no_impossibility_claim():
    d = load("O47_DECISION_REVIEW.json")
    joined = " ".join(d["not_a_claim"]).lower()
    assert "degildir" in joined
    assert "varsayilmamistir" in joined


# --------------------------------------------------------------- §CI


def test_ci_accounting_job_counts():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    snap = d["run_snapshot"]
    assert snap["run_id"] == 52529033253
    assert snap["n_jobs"] == 12
    assert snap["n_success"] == 8
    assert snap["n_skipped"] == 4
    assert snap["n_success"] + snap["n_skipped"] == snap["n_jobs"]
    assert snap["conclusion"] == "success"


def test_ci_accounting_regression_job_is_unconditional():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    assert d["workflow"]["python_regression_always_runs"] is True
    assert "python-regression" in d["workflow"]["always_run_jobs"]
    assert d["workflow"]["pytest_commands"] == ["python -m pytest -q tests"]
    assert d["workflow"]["collection_root"].startswith("tests/")


def test_ci_accounting_attribution_is_job_level():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    txt = d["summary_attribution"]["8_pass_4_skip"]
    assert "JOB" in txt and "TEST" in txt
    loc = d["summary_attribution"]["1186_passed_1_skipped"]
    assert "YEREL" in loc and "ALINAMAMISTIR" in loc


def test_ci_accounting_test_file_count():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    f = d["o46_test_file"]
    assert f["n_test_functions"] == 67
    assert f["matches"] is True
    assert f["in_collection_root"] is True


def test_ci_accounting_declares_missing_direct_log_evidence():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    assert d["direct_log_evidence"]["available"] is False
    assert "EOF" in d["direct_log_evidence"]["attempted"] or "log" in d["direct_log_evidence"]["attempted"]
    assert d["evidence_grade"]["test_level_pass_counts"].startswith("KANITLANMADI")


def test_ci_accounting_timing_is_untrusted():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    t = d["timing_integrity"]
    assert t["consistent"] is False
    assert t["no_duration_claim"] is True
    assert len(t["observations"]) >= 3


def test_ci_accounting_single_test_level_skip():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    assert len(d["test_level_skips"]) == 1
    skip = d["test_level_skips"][0]
    assert "PTUM.zip" in skip["reason"]
    assert skip["source"].endswith(":6182")
    assert len(d["job_level_skips"]) == 4


def test_ci_accounting_second_run_strengthens_execution_evidence():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    s = d["secondary_run_snapshot"]
    assert s["run_id"] == 52533227027
    assert s["head_sha"] == "cf8186d"
    assert s["n_success"] == 8 and s["n_skipped"] == 4
    assert s["python_regression_duration_s"] == 411
    assert 0.5 < s["duration_ratio"] < 2.0
    assert d["evidence_grade"]["full_suite_execution_in_ci"].startswith("GUVCLU DOLAYLI")


def test_ci_accounting_records_api_surface_disagreement():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    assert "check-run" in d["api_surface_disagreement"]["preferred_surface"]
    assert "KULLANILMAZ" in d["api_surface_disagreement"]["consequence"]
    assert d["timing_integrity"]["no_duration_claim"] is True


def test_ci_accounting_claims_are_graded():
    d = load("O47_CI_TEST_ACCOUNTING.json")
    for key in ("o46_tests_collected_by_ci_command", "o46_tests_passed_in_ci", "o46_exact_count_in_ci"):
        assert d["claims_status"][key]["status"] in {"DOLAYLI KANIT", "KANITLANMADI"}


# --------------------------------------------------------------- §defter


def test_ledger_claim_count_and_ids():
    d = load("O47_CLAIM_LEDGER.json")
    assert d["n_claims"] == 23
    assert d["ids_unique"] is True
    ids = [c["id"] for c in d["claims"]]
    assert ids == [f"O47-L{i:02d}" for i in range(1, 24)]


def test_ledger_labels_are_from_closed_set():
    d = load("O47_CLAIM_LEDGER.json")
    labels = {c["label"] for c in d["claims"]}
    assert labels <= ALLOWED_LABELS
    assert sum(d["label_counts"].values()) == d["n_claims"]


def test_ledger_does_not_modify_prior_ledgers():
    d = load("O47_CLAIM_LEDGER.json")
    rel = d["relation_to_prior"]
    assert rel["o45_n_claims"] == 45
    assert rel["o46_n_claims"] == 25
    assert rel["modified"] is False


def test_ledger_every_claim_has_source_and_scope():
    d = load("O47_CLAIM_LEDGER.json")
    for c in d["claims"]:
        assert c["source"], c["id"]
        assert c["arm_scope"] in {"PRIMARY", "CONTROL", "BOTH", "DENKLEM_DUZEYI"}
        assert c["limitations"] is not None


# --------------------------------------------------------------- §invariant


def test_invariants_json_freezes_statuses():
    d = load("O47_INVARIANTS.json")
    assert d["gate_status"] == {
        "Gate 5": "NOT MET",
        "Gate 6": "NOT MET",
        "Gate 8": "PARTIAL",
        "Gate 9": "NOT MET",
    }
    assert d["stage_5"] == "CLOSED"
    assert d["p01"] == "NOT STARTED"
    assert d["p01_v1_1_opened"] is False
    assert d["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    for flag in ("no_simulation", "no_ode_solution", "no_parameter_scan", "no_new_physics",
                 "no_new_parameter_added", "no_new_source_term_added"):
        assert d[flag] is True, flag


def test_invariants_hashes_are_pinned():
    d = load("O47_INVARIANTS.json")
    assert sha256_file(ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json") == d["p01_v1_0_hash"]


def test_prior_packages_are_untouched():
    o45 = load("../v2.7.10_o45_scientific_closure/SHA256_MANIFEST_O45.json") if False else json.loads(
        (ROOT / "validation/v2.7.10_o45_scientific_closure/SHA256_MANIFEST_O45.json").read_text(encoding="utf-8"))
    bad45 = [f["path"] for f in o45["files"] if sha256_file(ROOT / f["path"]) != f["sha256"]]
    assert not bad45
    txt = (ROOT / "validation/v2.7.11_o46_psi_seed_admissibility/O46_SHA256_MANIFEST.txt").read_text(encoding="utf-8")
    entries = [ln.split("  ", 1) for ln in txt.splitlines() if ln.strip() and not ln.startswith("#")]
    assert len(entries) == 19
    bad46 = [rel for h, rel in entries if sha256_file(ROOT / rel) != h]
    assert not bad46


def test_provenance_records_o46_commit_and_parent():
    d = load("O47_PROVENANCE.json")
    assert d["o46_commit"] == "2d19580"
    assert d["o46_parent"] == "909f72e"
    assert d["checks"]["o46_change_scope"]["added"] == 21
    assert d["checks"]["o46_manifest"]["observed"] == 19
    assert d["checks"]["o45_manifest"]["observed"] == 34
    assert d["failing_checks"] == []
    assert "TAM DOGRULANDI" in d["verdict"]


# ------------------------------------------------------------ §raporlar


@pytest.mark.parametrize("name", REQUIRED_MD)
def test_reports_end_with_required_headings(name):
    text = (PKG / name).read_text(encoding="utf-8")
    tail = norm(text[-6000:])
    for heading in CLOSING_HEADINGS:
        assert heading in tail, f"{name}: kapanis basligi eksik -> {heading}"
    assert "%89.5" in tail
    assert "teori" in tail.lower()


@pytest.mark.parametrize("name", REQUIRED_MD)
def test_reports_have_no_placeholders(name):
    text = (PKG / name).read_text(encoding="utf-8")
    for token in ("TODO", "TBD", "FIXME", "lorem", "XXX", "???", "{{", "}}"):
        assert token not in text, f"{name}: yer tutucu -> {token}"


def test_main_report_covers_required_sections():
    text = (PKG / "RAPOR_O47_Z2_SOURCE_RECONCILIATION.md").read_text(encoding="utf-8")
    for needle in ("O_SM", "Euler", "M0", "M1", "M2", "CONDITIONAL_ON_Cf", "Q47-CF-PROVENANCE", "89.5"):
        assert needle in text, needle


def test_ci_report_states_log_gap_and_local_scope():
    text = (PKG / "CI_TEST_KAPSAM_DENETIMI_O47.md").read_text(encoding="utf-8")
    assert "EOF" in text
    assert "yerel" in text.lower()
    assert "8 pass / 4 skip" in text
    assert "1186" in text


def test_decision_report_lists_all_labels():
    text = (PKG / "O46_KARAR_YENIDEN_DEGERLENDIRME_O47.md").read_text(encoding="utf-8")
    for label in ("CONFIRMED_NOT_ADMISSIBLE", "CONFIRMED_NOT_ADMISSIBLE_WITH_SYMMETRY_BREAKING",
                  "CONDITIONAL_ON_Cf", "REQUIRES_MODEL_SPECIFICATION", "RETRACTED"):
        assert label in text, label


# ----------------------------------------------------- §olgunluk ve sonraki soru


def test_completion_is_engineering_only():
    d = load("O47_COMPLETION.json")
    assert d["engineering_maturity_pct"] == 89.5
    assert d["weight_sum"] == pytest.approx(1.0)
    assert "MUHENDISLIK" in d["definition"]
    assert "DEGILDIR" in d["definition"]
    assert d["missing_input_count"] == 5


def test_next_question_has_single_selection():
    d = load("O47_NEXT_QUESTION.json")
    assert len(d["candidates"]) == 3
    assert d["selected"]["id"] == "Q47-CAND-1"
    assert d["selected"]["name"] == "Q47-CF-PROVENANCE"
    assert len(d["selected"]["prerequisites"]) == 5
    assert d["o46_next_question_unchanged"] == "Q46-PSI-SEED-DERIVATION"
    assert d["s1_remains_suspended"] is True


def test_main_json_summary_is_consistent():
    d = load("O47_MAIN.json")
    s = d["sections"]
    assert s["operator_entries"] == 19
    assert s["claims"] == 23
    assert s["model_cases"] == 3
    assert s["ci_jobs"] == 12
    assert s["ci_direct_log_evidence"] is False
    assert s["o46_review"] == "CONDITIONAL_ON_Cf"
    assert d["o46_verdict"] == "NOT_ADMISSIBLE_IN_CURRENT_MODEL"
    assert d["next_question"] == "Q47-CF-PROVENANCE"
    assert d["manifest"]["mismatches"] == 0


def test_raw_evidence_files_exist():
    for name in ("gh_run_52529033253.json", "gh_pr37_checks.json", "gh_pr36_state.json", "ci_log_fetch_error.txt"):
        assert (RAW / name).is_file(), name
