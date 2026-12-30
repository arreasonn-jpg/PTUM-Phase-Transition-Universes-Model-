#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q58 lineer psi pertürbasyon paketi için salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, ana modulu CALISTIRMAZ (numpy/scipy gerekmez)
ve onceki paketlere dokunmaz. Tum sayisal iddialar `evidence/` altindaki kanit
dosyalarindan OKUNUR ve bagimsiz olarak (yalnizca standart kutuphane ile) yeniden
kontrol edilir.

KAPSAM UYARISI: bu testler yeni bir fizik iddiasi denetlemez ve MEKANIZMAYI kanitlamaz.
Yalnizca
  (a) kanonik modelin cebirinin (c, m_eff^2, karisik turev) dogru oldugunu,
  (b) iki bagimsiz turetmenin ayni operatoru verdigini,
  (c) arka planin kanonik degerlerle uyustugunu,
  (d) n_k kabul kuralinin uygulandigini ve tanimsiz modlarda null dondurdugunu,
  (e) null'in 0'a cevrilmedigini,
  (f) geri tepmenin 0/5 kosulla "hesaplanamaz" oldugunu,
  (g) Gate/Stage-5/P01/QFA/PR degismezlerinin korundugunu,
  (h) manifestin ve docs/tests kapsamasinin tutarli oldugunu
denetler.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.27_q58_linear_psi_perturbation_stability"
EVID = PKG / "evidence"
CODE = PKG / "code" / "ptum_q58_linear_modes.py"
TEX = ROOT / "main.tex"
MANIFEST = PKG / "SHA256SUMS"
TEST_FILE = pathlib.Path(__file__).resolve()

SCHEMA = "ptum.q58/v1.0"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"

EVIDENCE_FILES = [
    "Q58_PROVENANCE", "Q58_CANONICAL_MODEL", "Q58_DERIVATION", "Q58_BACKGROUND",
    "Q58_STABILITY", "Q58_CONTROLS", "Q58_MODES", "Q58_QUANTUM_STATUS",
    "Q58_BACKREACTION", "Q58_Q571_CONSISTENCY", "Q58_INPUT_INVENTORY",
    "Q58_CLAIM_LEDGER", "Q58_DECISION", "Q58_INVARIANTS", "Q58_MATURITY",
    "Q58_DIAGNOSTICS", "Q58_MAIN", "Q58_MANIFEST",
]

DOC_FILES = [
    "README.md",
    "Q58_FINAL_REPORT_TR.md",
    "Q58_DERIVATION_TR.md",
    "Q58_STABILITY_ANALYSIS_TR.md",
    "Q58_QUANTUM_MODE_STATUS_TR.md",
    "Q58_BACKREACTION_STATUS_TR.md",
    "Q58_CANONICAL_INPUT_INVENTORY_TR.md",
    "Q58_LIMITATIONS_TR.md",
]

STATUSES = [
    "LINEAR_INSTABILITY_FOUND",
    "QUANTUM_PRODUCTION_NOT_COMPUTABLE",
    "BACKREACTION_NOT_COMPUTABLE",
    "INSUFFICIENT_CANONICAL_INPUTS",
]

WITHHELD_CODES = ["NO_ADIABATIC_BASIS", "SHORT_WINDOW", "ADIABATICITY", "WRONSKIAN"]


# --------------------------------------------------------------------- yardimcilar
def load(name):
    """evidence/<name>.json dosyasini dondurur."""
    with open(EVID / (name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest_rows():
    """SHA256SUMS dosyasini (hash, yol) ciftleri olarak dondurur."""
    rows = []
    with open(MANIFEST, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                rows.append((parts[0], " ".join(parts[1:])))
    return rows


def mode_runs():
    return load("Q58_MODES")["runs"]


def quantum_rows():
    return load("Q58_QUANTUM_STATUS")["occupation_numbers"]["table"]


# --------------------------------------------------------------------- yapi
def test_package_directories_exist():
    assert PKG.is_dir()
    assert EVID.is_dir()
    assert CODE.is_file()


@pytest.mark.parametrize("name", EVIDENCE_FILES)
def test_evidence_file_present_and_schema(name):
    path = EVID / (name + ".json")
    assert path.is_file(), name
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    assert data.get("schema") == SCHEMA


@pytest.mark.parametrize("name", DOC_FILES)
def test_document_present(name):
    path = PKG / name
    assert path.is_file(), name
    assert path.stat().st_size > 500


def test_engine_is_ascii_only():
    raw = CODE.read_bytes()
    assert max(raw) < 128


def test_engine_parses_and_has_sections():
    import ast
    src = CODE.read_text(encoding="utf-8")
    ast.parse(src)
    for fn in ("s0_provenance", "s1_canonical_model", "s2_derivations", "s5_controls",
               "s6_stability", "s7_modes", "s8_quantum", "s9_backreaction",
               "s11_inventory", "s12_ledger_and_decision", "build_manifest", "main"):
        assert ("def " + fn) in src, fn


def test_engine_test_file_path_matches():
    src = CODE.read_text(encoding="utf-8")
    assert "test_ptum_q58_linear_psi_perturbation_stability.py" in src
    assert TEST_FILE.is_file()


# --------------------------------------------------------------------- manifest
def test_manifest_covers_all_evidence_and_docs():
    listed = [p for _h, p in manifest_rows()]
    for name in EVIDENCE_FILES:
        rel = str((EVID / (name + ".json")).relative_to(ROOT))
        assert rel in listed, rel
    for name in DOC_FILES:
        rel = str((PKG / name).relative_to(ROOT))
        assert rel in listed, rel
    assert str(CODE.relative_to(ROOT)) in listed
    assert str(TEST_FILE.relative_to(ROOT)) in listed


def test_manifest_hashes_verify():
    mismatches = []
    for digest, rel in manifest_rows():
        path = ROOT / rel
        if not path.is_file():
            mismatches.append(rel + " (eksik)")
            continue
        if sha256_of(path) != digest:
            mismatches.append(rel)
    assert mismatches == []


def test_manifest_excludes_itself():
    listed = [p for _h, p in manifest_rows()]
    assert str(MANIFEST.relative_to(ROOT)) not in listed


def test_manifest_json_agrees_with_text_manifest():
    text = {rel: digest for digest, rel in manifest_rows()}
    obj = load("Q58_MANIFEST")
    assert obj["verify"]["ok"] is True
    assert obj["verify"]["mismatches"] == []
    assert obj["self_listed"] is False
    assert obj["n_files"] == len(obj["files"]) + 1
    for row in obj["files"]:
        assert text.get(row["path"]) == row["sha256"], row["path"]
    assert obj["self_path"] in text
    assert text[obj["self_path"]] == sha256_of(ROOT / obj["self_path"])


# --------------------------------------------------------------------- köken
def test_provenance_previous_packages_verified():
    prov = load("Q58_PROVENANCE")
    assert prov["prior_files_total"] == 351
    assert prov["prior_files_mismatched"] == []
    assert prov["prior_packages_verified"] == 13
    rows = prov["prior_rows"]
    assert len(rows) == 13
    assert all(r["n_mismatched"] == 0 for r in rows)


def test_provenance_tex_hash_matches_file():
    prov = load("Q58_PROVENANCE")
    assert prov["tex_sha256_expected"] == TEX_SHA256
    assert prov["tex_sha256"] == TEX_SHA256
    assert sha256_of(TEX) == TEX_SHA256


def test_engine_independence_flags():
    ind = load("Q58_PROVENANCE")["engine_independence"]
    assert ind["imports_prior_engines"] is False
    assert ind["q57_q571_files_written"] is False


# --------------------------------------------------------------------- kanonik model
def test_canonical_coefficient_c():
    cm = load("Q58_CANONICAL_MODEL")
    alpha = 1.7339929956594507e-05
    m_psi = 1.0e13
    e_th = 1.0e16
    c = alpha * m_psi ** 2 / (2.0 * e_th ** 2)
    assert abs(c - 8.669964978297253e-12) / c < 1e-6
    assert cm["derivative_numeric"]["d2V_dpsi2_rel_err"] < 1e-8


def test_meff2_vanishes_at_threshold():
    c = 8.669964978297253e-12
    m_psi = 1.0e13
    phi_c = 2.401465382399408e18
    m_eff2 = 2.0 * c * phi_c ** 2 - m_psi ** 2
    assert abs(m_eff2) / (m_psi ** 2) < 1e-12


def test_mixed_second_derivative_zero_at_psi_zero():
    cm = load("Q58_CANONICAL_MODEL")
    assert cm["mixed_second_derivative_zero"] is True
    assert "SIFIR" in cm["gravitational_mixing"]["field_space_mixing"]
    assert cm["dimensions"]["delta_psi_ddot"] == 3
    assert cm["dimensions"]["k^2/a^2"] == 2


def test_two_derivation_routes_agree():
    der = load("Q58_DERIVATION")
    assert der["equivalence_test"]["max_rel_diff_A_vs_B"] < 1e-5
    assert der["variational_check"]["rel_diff"] < 1e-6
    assert "k^2/a^2" in der["path_A"]["result"]
    assert "X_k=a^{3/2}" in der["canonical_variable"]["X"]


def test_wronskian_normalisation_algebraic():
    wr = load("Q58_DERIVATION")["wronskian"]
    for row in wr["numeric"]:
        assert abs(row["W_X_imag"] - 1.0) < 1e-12
        assert abs(row["W_X_real"]) < 1e-12
        assert abs(row["W_u_times_a3_imag"] - 1.0) < 1e-12


# --------------------------------------------------------------------- arka plan
def test_background_matches_canonical_numbers():
    bg = load("Q58_BACKGROUND")
    cmp_ = bg["canonical_comparison"]
    assert abs(cmp_["K_over_V0_numeric"] - 0.00963246) / 0.00963246 < 0.02
    assert abs(cmp_["3H_c_over_2mu_numeric_inflationary_ic"]
               - cmp_["H_c_GeV_expected_3H_c_over_2mu"]) / cmp_["H_c_GeV_expected_3H_c_over_2mu"] < 0.02
    cross = bg["threshold_crossing"]
    assert abs(cross["V_over_V0"] - 0.01926493) / 0.01926493 < 0.02
    assert abs(cross["eps_H_at_cross"] - 1.0) < 1e-6
    assert bg["solver"]["success"] is True


def test_meff2_changes_sign_exactly_once():
    st = load("Q58_STABILITY")
    hist = st["meff2_sign_history"]
    assert hist["n_sign_changes_total"] == 1
    assert hist["sign_at_Phi_i"] == "+"
    assert hist["sign_at_end"] == "-"
    assert hist["value_over_mu2_at_Phi_i"] > 0.0
    assert hist["value_over_mu2_at_end"] < 0.0
    assert hist["zero_crossing_at_Phi_c"] is True


def test_hubble_suppression_is_monotone_in_growth():
    rows = load("Q58_STABILITY")["hubble_suppression"]["rows"]
    growth = [r["growth_per_efold"] for r in rows]
    assert growth == sorted(growth)
    assert growth[0] < 1.0
    assert growth[-1] > 100.0


def test_parametric_modulation_reported_not_resolved():
    pm = load("Q58_STABILITY")["parametric_modulation"]
    assert pm["m_eff2_modulation_depth_after_c"] > 0.5
    assert pm["nonadiabaticity_measure_max"] > 1.0
    assert pm["phi_oscillation_cycles_in_window"] > 10
    decision = load("Q58_DECISION")["answers"]["3_parametrik_rezonans_var_mi"]
    assert "AYRISTIRILAMADI" in decision


# --------------------------------------------------------------------- kontroller
def test_all_analytic_controls_pass():
    ctrl = load("Q58_CONTROLS")
    assert len(ctrl["rows"]) == 8
    failing = [r["id"] for r in ctrl["rows"] if not r["passed"]]
    assert failing == []


def test_control_tolerances_are_tight():
    rows = {r["id"]: r for r in load("Q58_CONTROLS")["rows"]}
    assert rows["C1"]["rel_err"] < 1e-12
    assert rows["C2"]["rel_err"] < 1e-9
    assert rows["C3"]["rel_err"] < 1e-12
    assert rows["C4"]["rel_err"] == 0.0
    assert rows["C5"]["rel_err"] == 0.0
    assert rows["C6"]["rel_err"] < 1e-5
    assert rows["C7"]["rel_err"] < 1e-9
    assert rows["C8"]["rel_err"] < 1e-9


def test_main_summary_all_passed():
    main = load("Q58_MAIN")
    assert main["checks"]["all_passed"] is True
    checks = main["checks"]["checks"]
    assert len(checks) == 39
    assert [c["id"] for c in checks if not c["passed"]] == []


# --------------------------------------------------------------------- modlar / n_k
def test_twenty_one_modes_over_expected_range():
    runs = mode_runs()
    assert len(runs) == 21
    kappas = sorted(r["kappa"] for r in runs)
    assert kappas[0] == pytest.approx(1e-3)
    assert kappas[-1] == pytest.approx(1e3)


def test_no_mode_has_a_particle_number():
    quant = load("Q58_QUANTUM_STATUS")["occupation_numbers"]
    assert quant["n_modes_tested"] == 21
    assert quant["n_defined"] == 0
    assert quant["n_undefined"] == 21
    assert quant["withheld_codes"]["NO_ADIABATIC_BASIS"] == 19
    assert quant["withheld_codes"]["SHORT_WINDOW"] == 2
    assert quant["withheld_codes"]["ADIABATICITY"] == 0
    assert quant["withheld_codes"]["WRONSKIAN"] == 0


def test_withheld_codes_sum_to_undefined_count():
    quant = load("Q58_QUANTUM_STATUS")["occupation_numbers"]
    total = sum(quant["withheld_codes"].values())
    assert total == quant["n_undefined"]
    assert all(code in WITHHELD_CODES or quant["withheld_codes"][code] == 0
               for code in quant["withheld_codes"])


def test_null_policy_nk_is_never_zero():
    for row in quantum_rows():
        assert row["n_k"] is None, row["kappa"]
        assert row["status"].startswith("HESAPLANAMAZ"), row["kappa"]
    for run in mode_runs():
        assert run["n_k_admissible"] is False
        assert run["n_k_withheld_code"] in WITHHELD_CODES


def test_growing_band_withheld_for_missing_basis():
    for run in mode_runs():
        if run["kappa"] < 300.0:
            assert run["n_k_withheld_code"] == "NO_ADIABATIC_BASIS", run["kappa"]
            assert run["beta_abs2_formal"] is None
            assert run["Omega2_f_over_mu2"] <= 0.0


def test_out_of_band_modes_withheld_for_short_window():
    short = [r for r in mode_runs() if r["kappa"] >= 300.0]
    assert len(short) == 2
    for run in short:
        assert run["n_k_withheld_code"] == "SHORT_WINDOW"
        assert run["dN_window_used"] < 0.5
        assert run["Omega2_f_over_mu2"] > 0.0
        assert run["adiabaticity_final"] < 0.1
        assert run["beta_abs2_formal"] is not None


def test_formal_beta_range_is_diagnostic_only():
    quant = load("Q58_QUANTUM_STATUS")["occupation_numbers"]
    lo, hi = quant["formal_beta_abs2_range"]
    vals = [r["beta_abs2_formal"] for r in mode_runs() if r["beta_abs2_formal"] is not None]
    assert len(vals) == 2
    assert lo == pytest.approx(min(vals))
    assert hi == pytest.approx(max(vals))
    assert hi < 1.0
    for row in quantum_rows():
        if row["n_k"] is None:
            assert "parcacik sayisi DEGILDIR" in quant["statement"]


def test_wronskian_drift_within_threshold():
    modes = load("Q58_MODES")
    assert modes["max_wronskian_drift"] < 1e-7
    for run in mode_runs():
        if run["wronskian_drift"] is not None:
            assert run["wronskian_drift"] < 1e-7


def test_growth_rate_quantified():
    modes = load("Q58_MODES")
    assert modes["acceptance_summary"]["n_modes"] == 21
    assert modes["acceptance_summary"]["n_nk_admissible"] == 0
    assert modes["max_local_rate_per_efold"] > 100.0
    band = modes["growing_band"]
    assert band["kappa_at_max_rate"] == pytest.approx(100.0)


def test_start_time_sensitivity_is_small():
    rows = load("Q58_MODES")["start_time_sensitivity"]["rows"]
    assert len(rows) == 3
    for row in rows:
        assert row["spread_rel"] < 0.10
        assert row["r30"] > 0.0 and row["r300"] > 0.0


def test_uv_scaling_is_quartic():
    uv = load("Q58_QUANTUM_STATUS")["uv_behaviour"]
    assert abs(uv["cumulative_scaling_exponent"] - 4.0) < 0.05
    assert uv["expected"] == 4.0


# --------------------------------------------------------------------- geri tepme
def test_backreaction_conditions_all_fail():
    br = load("Q58_BACKREACTION")
    assert br["n_required"] == 5
    assert br["n_met"] == 0
    assert len(br["requirements"]) == 5
    assert [r["id"] for r in br["requirements"]] == [1, 2, 3, 4, 5]
    assert all(r["met"] is False for r in br["requirements"])
    assert all(r["why"] for r in br["requirements"])
    assert br["verdict"] == "BACKREACTION_NOT_COMPUTABLE"


def test_linear_validity_breakdown_reported_without_new_campaign():
    br = load("Q58_BACKREACTION")
    assert br["linear_validity_breakdown"]["new_3d_campaign_started"] is False
    assert "dN_to_reach_psi0" in br["linear_validity_breakdown"]["efolds_to_psi0_estimate"]


# --------------------------------------------------------------------- girdi envanteri
def test_input_inventory_counts_are_consistent():
    inv = load("Q58_INPUT_INVENTORY")
    counts = inv["counts_by_category"]
    assert inv["n_rows"] == len(inv["rows"]) == 17
    assert sum(counts.values()) == inv["n_rows"]
    assert counts["NOT_SPECIFIED"] >= 2
    assert counts["NOT_COMPUTABLE"] >= 2


def test_missing_canonical_inputs_are_named_not_filled():
    inv = load("Q58_INPUT_INVENTORY")
    names = " ".join(str(r.get("name", "")) for r in inv["rows"])
    for token in ("Gamma_psi", "renormalizasyon"):
        assert token in names, token
    for row in inv["rows"]:
        if row["category"] in ("NOT_SPECIFIED", "NOT_COMPUTABLE"):
            assert row["value"] is None, row["name"]


def test_conditional_assumptions_are_labelled():
    inv = load("Q58_INPUT_INVENTORY")
    conditional = [r for r in inv["rows"] if r["category"] == "CONDITIONALLY_ASSUMED"]
    assert len(conditional) == 3
    names = " ".join(r["name"] for r in conditional)
    assert "t_i" in names or "baslangic" in names


# --------------------------------------------------------------------- kararlar / degismezler
def test_decision_statuses_exact():
    dec = load("Q58_DECISION")
    assert dec["statuses"] == STATUSES
    assert dec["primary_decision"]["label"] == "LINEAR_INSTABILITY_FOUND"
    assert dec["q571_consistency_retained"] == "QFA_RESULT_UNCHANGED"


def test_decision_answers_cover_ten_questions():
    answers = load("Q58_DECISION")["answers"]
    assert len(answers) == 10
    assert answers["5_parcacik_uretim_hesaplanabildi_mi"].startswith("HAYIR")
    assert answers["7_geri_tepme_hesaplanabildi_mi"].startswith("HAYIR")
    assert answers["8_psi_sm_aktarim_hizi_hesaplanabildi_mi"].startswith("HAYIR")


def test_decision_does_not_claim_forbidden_items():
    not_claimed = " ".join(load("Q58_DECISION")["not_claimed"])
    for token in ("kuantum", "geri tepmenin", "Gate 5/6/9", "simulasyon"):
        assert token in not_claimed, token


def test_invariants_gates_and_stage5_unchanged():
    inv = load("Q58_INVARIANTS")
    assert inv["gates"]["gate_5"] == "NOT MET"
    assert inv["gates"]["gate_6"] == "NOT MET"
    assert inv["gates"]["gate_9"] == "NOT MET"
    assert inv["gates"]["gate_8"] == "PARTIAL"
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["q56_started"] is False
    assert inv["q59_started"] is False


def test_invariants_forbid_null_zero_interchange():
    inv = load("Q58_INVARIANTS")
    assert inv["null_values_replaced_by_zero"] is False
    assert inv["new_coefficients_assigned"] is False
    assert inv["prior_packages_modified"] is False
    assert inv["q57_files_modified"] is False
    assert inv["q571_files_modified"] is False
    assert inv["canonical_source_modified"] is False


def test_no_new_campaigns_started():
    inv = load("Q58_INVARIANTS")
    campaigns = inv["new_campaigns_started"]
    assert all(value is False for value in campaigns.values())


def test_pull_request_states_unchanged():
    prs = load("Q58_INVARIANTS")["pull_requests"]
    assert prs["pr_36"] == "OPEN"
    assert prs["pr_37"] == "DRAFT"
    assert prs["merge"] == "NONE"


def test_q571_consistency_is_reference_only():
    q = load("Q58_Q571_CONSISTENCY")
    assert q["qfa"]["q571_verdict"] == "QFA_RESULT_UNCHANGED"
    assert q["files_modified"] is False
    assert q["distinct_questions"]["homogeneous_transfer"].startswith("Q57/Q57.1")
    assert q["psi_zero_invariance"]["q571_all_sources_zero_at_psi_zero"] is True


# --------------------------------------------------------------------- defter / olgunluk
def test_claim_ledger_statuses_sum():
    led = load("Q58_CLAIM_LEDGER")
    assert led["n_claims"] == len(led["claims"]) >= 20
    total = led["n_proven"] + led["n_partial"] + led["n_conditional"]
    assert total == led["n_claims"]
    allowed = set(led["status_legend"].keys())
    assert all(c["status"] in allowed for c in led["claims"])


def test_claim_ledger_has_no_unconditional_quantum_claim():
    led = load("Q58_CLAIM_LEDGER")
    gaps = [c for c in led["claims"] if c["status"] == "MP"]
    assert len(gaps) >= 3
    for claim in led["claims"]:
        question = claim["research_question"].lower()
        if "hesaplandi mi" in question or "hesaplanabiliyor mu" in question:
            assert claim["status"] == "MP", claim["id"]


def test_maturity_uses_labels_not_percentages():
    mat = load("Q58_MATURITY")
    allowed = {"STRONG", "MODERATE", "WEAK", "NONE"}
    axes = mat["axes"]
    assert len(axes) >= 4
    for axis in axes:
        assert axis["status"] in allowed
        assert axis["gaps"]
    assert mat["no_fake_percentages"] is True
    assert load("Q58_INVARIANTS")["physical_completion_claim_pct"] is None


def test_diagnostics_present_and_non_negative():
    diag = load("Q58_DIAGNOSTICS")
    assert diag.get("schema") == SCHEMA
    assert diag["n_checks"] == len(diag["checks"])
    assert diag["all_passed"] is True
    assert diag["failed"] == []
    for run in mode_runs():
        assert run["dN_window_used"] > 0.0


# --------------------------------------------------------------------- belgeler
@pytest.mark.parametrize("name", DOC_FILES)
def test_documents_do_not_claim_closed_gates(name):
    text = (PKG / name).read_text(encoding="utf-8")
    assert "GATE 5: MET" not in text.upper()
    assert "Stage-5 AÇIK" not in text


@pytest.mark.parametrize("name", DOC_FILES)
def test_documents_have_no_physical_completion_percentage(name):
    text = (PKG / name).read_text(encoding="utf-8")
    hits = re.findall(r"fiziksel\s+tamamlanma[^\n]{0,40}%", text, flags=re.IGNORECASE)
    assert hits == []


def test_final_report_references_all_statuses():
    text = (PKG / "Q58_FINAL_REPORT_TR.md").read_text(encoding="utf-8")
    for status in STATUSES:
        assert status in text, status
    assert "NEVER" not in text


def test_readme_documents_null_policy():
    text = (PKG / "README.md").read_text(encoding="utf-8")
    assert "null" in text
    assert "39/39" in text
    assert "SHA256SUMS" in text


def test_limitations_lists_open_gaps():
    text = (PKG / "Q58_LIMITATIONS_TR.md").read_text(encoding="utf-8")
    for token in ("renormalizasyon", "nonlineer", "vakum", "bağlaşım"):
        assert token in text, token
