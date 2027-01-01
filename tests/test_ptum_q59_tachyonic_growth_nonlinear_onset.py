#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q59 tachyonic buyume paketi icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, motoru CALISTIRMAZ (numpy/scipy gerekmez)
ve onceki paketlere dokunmaz. Tum sayisal iddialar `evidence/` altindaki kanit
dosyalarindan OKUNUR ve yalnizca standart kutuphane ile yeniden kontrol edilir.

KAPSAM UYARISI: bu testler yeni bir fizik iddiasi denetlemez ve MEKANIZMAYI
kanitlamaz. Yalnizca
  (a) kanit dosyalarinin/semalarinin tutarli oldugunu,
  (b) metrik ayrimi (anlik / birikimli / genlik / guc) korundugunu,
  (c) `null` degerlerin 0'a cevrilmedigini,
  (d) tachyonic harita ile amplifikasyon sayilarinin birbiriyle tutarli oldugunu,
  (e) parametrik rezonans kararinin olumsuz kaldigini,
  (f) lineer gecerlilik ve enerji kontrollerinin sinirlarini asmadigini,
  (g) kuantum/geri tepme bosluklarinin korundugunu,
  (h) Gate/Stage-5/P01/QFA/PR degismezlerinin korundugunu,
  (i) manifestin ve docs/tests kapsamasinin tutarli oldugunu
denetler.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.28_q59_tachyonic_growth_nonlinear_onset"
EVID = PKG / "evidence"
CODE = PKG / "code" / "ptum_q59_tachyonic_growth.py"
TEX = ROOT / "main.tex"
MANIFEST = PKG / "SHA256SUMS"
TEST_FILE = pathlib.Path(__file__).resolve()

SCHEMA = "ptum.q59/v1.0"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
Q58_PKG = ROOT / "validation/v2.7.27_q58_linear_psi_perturbation_stability"

EVIDENCE_FILES = [
    "Q59_PROVENANCE", "Q59_BACKGROUND", "Q59_METRICS", "Q59_Q58_RECHECK",
    "Q59_TACHYONIC_MAP", "Q59_AMPLIFICATION", "Q59_FRICTION", "Q59_SCALE_MAPPING",
    "Q59_PARAMETRIC_AUDIT", "Q59_NONLINEAR_CRITERION", "Q59_INITIAL_AMPLITUDE",
    "Q59_ONSET", "Q59_ENERGY_CHECKS", "Q59_QUANTUM_LIMITS", "Q59_CONTROLS",
    "Q59_DIAGNOSTICS", "Q59_CLAIM_LEDGER", "Q59_INPUT_INVENTORY", "Q59_INVARIANTS",
    "Q59_MATURITY", "Q59_DECISION", "Q59_MAIN", "Q59_MANIFEST",
]

DOC_FILES = [
    "README.md",
    "Q59_FINAL_REPORT_TR.md",
    "Q59_TACHYONIC_GROWTH_TR.md",
    "Q59_INTEGRATED_AMPLIFICATION_TR.md",
    "Q59_PARAMETRIC_RESONANCE_AUDIT_TR.md",
    "Q59_NONLINEAR_ONSET_TR.md",
    "Q59_INITIAL_AMPLITUDE_STATUS_TR.md",
    "Q59_QUANTUM_AND_BACKREACTION_LIMITS_TR.md",
    "Q59_CANONICAL_INPUT_INVENTORY_TR.md",
    "Q59_LIMITATIONS_TR.md",
]

STATUSES = [
    "TACHYONIC_GROWTH_REPRODUCED",
    "FINITE_TIME_AMPLIFICATION_QUANTIFIED",
    "PARAMETRIC_RESONANCE_NOT_ESTABLISHED",
    "INITIAL_AMPLITUDE_NOT_SPECIFIED",
    "QUANTUM_PRODUCTION_NOT_COMPUTABLE",
    "BACKREACTION_NOT_COMPUTABLE",
    "INSUFFICIENT_CANONICAL_INPUTS",
]

ALLOWED_CLAIM_STATUS = ["VALIDATED", "PROVISIONAL", "CONDITIONAL", "DIAGNOSTIC"]

METRIC_FIELDS = [
    "gamma_inst", "gamma_analytic_tachyonic", "gamma_X_inst",
    "cumulative_exponent", "amplitude_growth_factor", "power_growth_factor",
    "hubble_dilution", "instability_window",
]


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


def map_rows():
    return load("Q59_TACHYONIC_MAP")["rows"]


def band_rows():
    return [r for r in map_rows() if r["band_present"]]


def amp_rows():
    return load("Q59_AMPLIFICATION")["per_mode"]


def control_rows():
    return load("Q59_CONTROLS")["rows"]


def diag_checks():
    return load("Q59_DIAGNOSTICS")["checks"]


def no_value(value):
    """None mi? (null -> 0 donusumunu engellemek icin tek kapi)."""
    return value is None


# --------------------------------------------------------------------- yapi
def test_package_directories_exist():
    assert PKG.is_dir()
    assert EVID.is_dir()
    assert CODE.is_file()
    assert TEST_FILE.is_file()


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
    src = CODE.read_text(encoding="utf-8")
    ast.parse(src)
    for fn in ("s0_provenance", "s1b_background_character", "s3_q58_recheck",
               "s4_tachyonic_map", "s5_amplification", "s6_friction", "s7_scale_mapping",
               "s8_parametric_audit", "s9_nonlinear_criterion", "s10_initial_amplitude",
               "s11_toy_ode", "s11b_energy_checks", "s12_quantum_limits", "s13_controls",
               "s14_ledger_and_decision", "build_manifest", "main"):
        assert ("def " + fn) in src, fn


def test_engine_does_not_import_q58_engine():
    src = CODE.read_text(encoding="utf-8")
    assert "import" in src
    for line in src.splitlines():
        stripped = line.strip()
        if stripped.startswith("import ") or stripped.startswith("from "):
            assert "ptum_q58" not in stripped, stripped
    assert "ptum_q58_linear_modes" not in src


def test_engine_test_file_path_matches():
    src = CODE.read_text(encoding="utf-8")
    assert "test_ptum_q59_tachyonic_growth_nonlinear_onset.py" in src


# --------------------------------------------------------------------- manifest
def test_manifest_exists_and_rows():
    assert MANIFEST.is_file()
    assert len(manifest_rows()) >= 30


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


def test_manifest_covers_evidence_docs_code_and_test():
    listed = [p for _h, p in manifest_rows()]
    for name in EVIDENCE_FILES:
        rel = str((EVID / (name + ".json")).relative_to(ROOT))
        assert rel in listed, rel
    for name in DOC_FILES:
        rel = str((PKG / name).relative_to(ROOT))
        assert rel in listed, rel
    assert str(CODE.relative_to(ROOT)) in listed
    assert str(TEST_FILE.relative_to(ROOT)) in listed


def test_manifest_json_agrees_with_text_manifest():
    text = {rel: digest for digest, rel in manifest_rows()}
    obj = load("Q59_MANIFEST")
    assert obj["verify"]["ok"] is True
    assert obj["verify"]["mismatches"] == []
    assert obj["self_listed"] is False
    assert obj["n_files"] == len(obj["files"]) + 1
    for row in obj["files"]:
        assert text.get(row["path"]) == row["sha256"], row["path"]


# --------------------------------------------------------------------- kok en
def test_provenance_previous_packages_verified():
    prov = load("Q59_PROVENANCE")
    assert prov["prior_packages_verified"] == 14
    assert prov["prior_files_total"] == 379
    assert prov["prior_files_mismatched"] == []
    assert prov["prior_packages_broken"] == []


def test_provenance_branch_and_head_recorded():
    prov = load("Q59_PROVENANCE")
    assert prov["branch"].startswith("arena/")
    assert len(prov["head_short"]) == 7


def test_tex_sha_unchanged():
    prov = load("Q59_PROVENANCE")
    assert prov["tex_sha256_expected"] == TEX_SHA256
    assert prov["tex_sha256"] == TEX_SHA256
    assert prov["tex_unchanged"] is True


def test_q58_read_only_and_not_imported():
    prov = load("Q59_PROVENANCE")
    assert prov["q58_read_only"] is True
    assert prov["q58_engine_imported"] is False
    assert prov["engine_independence"]["imports_prior_engines"] is False
    assert prov["engine_independence"]["writes_outside_package"] is False


def test_pull_request_states():
    prov = load("Q59_PROVENANCE")
    assert prov["pull_requests"]["pr_36"] == "OPEN"
    assert prov["pull_requests"]["pr_37"] == "DRAFT"
    assert prov["pull_requests"]["merge"] == "NONE"


def test_q58_package_files_untouched_by_q59():
    """Q58 paketinin motor dosyasi hala mevcut ve Q59 paketinden bagimsiz."""
    assert (Q58_PKG / "code" / "ptum_q58_linear_modes.py").is_file()
    assert "v2.7.27_q58" not in str(PKG)


# --------------------------------------------------------------------- degismezler
def test_invariants_gates_unchanged():
    inv = load("Q59_INVARIANTS")
    assert inv["gates"]["gate_5"] == "NOT MET"
    assert inv["gates"]["gate_6"] == "NOT MET"
    assert inv["gates"]["gate_9"] == "NOT MET"
    assert inv["gates"]["gate_8"] == "PARTIAL"
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"


def test_invariants_no_new_campaigns():
    inv = load("Q59_INVARIANTS")
    assert inv["new_campaigns_started"]["3d_lattice"] is False
    assert inv["new_campaigns_started"]["stage_5"] is False
    assert inv["new_campaigns_started"]["waterfall"] is False
    assert inv["q56_started"] is False
    assert inv["q60_started"] is False


def test_invariants_null_and_zero_not_confused():
    inv = load("Q59_INVARIANTS")
    assert inv["null_replaced_by_zero"] is False
    assert inv["n_k_zero_not_used"] is True
    assert inv["particle_number"] == "null (hesaplanamaz)"
    assert inv["physical_completion_claim_pct"] is None


def test_invariants_no_new_coefficients_and_qfa():
    inv = load("Q59_INVARIANTS")
    assert inv["new_coefficients_assigned"] is False
    assert inv["qfa"] == "QFA_RESULT_UNCHANGED"
    assert inv["q58_modified"] is False
    assert inv["prior_packages_modified"] is False


# --------------------------------------------------------------------- arka plan
def test_background_key_numbers():
    bg = load("Q59_BACKGROUND")
    assert bg["tau_c"] == pytest.approx(4.700410342975702, rel=1e-12)
    assert bg["N_c"] == pytest.approx(60.32734288749917, rel=1e-12)
    assert bg["dN_total"] == pytest.approx(64.06906549000708, rel=1e-12)


def test_background_meff2_sign_history():
    bg = load("Q59_BACKGROUND")
    m = bg["meff2_after_crossing"]
    assert m["n_sign_changes"] == 1
    assert m["min_over_mu2"] == pytest.approx(-50.25125628140598, rel=1e-9)
    assert m["max_over_mu2"] > 0.0
    assert m["modulation_depth"] == pytest.approx(1.003365607434775, rel=1e-9)


def test_background_is_non_periodic():
    bg = load("Q59_BACKGROUND")
    assert bg["periodicity_verdict"] == "NON_PERIODIC"
    assert bg["oscillation"]["half_period_rel_drift_first_to_last"] > 1e-3
    assert bg["oscillation"]["amplitude_ratio_last_over_first"] < 0.05


def test_background_hubble_drifts():
    bg = load("Q59_BACKGROUND")
    h = bg["H_over_mu_at"]
    values = [h["0.0"], h["1.0"], h["2.0"], h["3.0"], h["3.5"]]
    assert values == sorted(values, reverse=True)


# --------------------------------------------------------------------- Q58 kontrol
def test_q58_meff2_reproduced():
    r = load("Q59_Q58_RECHECK")["meff2_endpoints"]
    assert r["reproduced"] is True
    assert r["rel_diff_Phi_i"] == 0.0
    assert r["rel_diff_end"] < 1e-6


def test_q58_sign_change_count_reproduced():
    r = load("Q59_Q58_RECHECK")["sign_changes"]
    assert r["q58"] == 1
    assert r["q59"] == 1
    assert r["reproduced"] is True


def test_q58_rate_metric_reproduced_within_two_percent():
    r = load("Q59_Q58_RECHECK")["max_rate_kappa_100"]
    assert r["reproduced"] is True
    assert r["rel_diff"] < 2e-2
    assert r["q58_reported"] == pytest.approx(163.66630406823617, rel=1e-9)
    assert r["q59_recomputed_same_metric"] == pytest.approx(162.6838571912976, rel=1e-9)


def test_q58_rate_metric_is_truncated_local():
    r = load("Q59_Q58_RECHECK")["max_rate_kappa_100"]
    assert r["q59_truncated_window_dN"] < r["q59_start_dN"] + 64.1
    metrics = load("Q59_METRICS")["q58_metric_identified"]
    assert metrics["classification"].startswith("TRUNCATED_LOCAL_INSTANTANEOUS_RATE")


def test_nk_undefined_all_modes():
    r = load("Q59_Q58_RECHECK")["particle_number_status"]
    assert r["n_k_computable"] is False
    assert len(r["per_mode"]) == 21
    assert all(row["n_k_definable_by_criterion"] is False for row in r["per_mode"])


def test_backreaction_still_zero_of_five():
    r = load("Q59_Q58_RECHECK")["backreaction"]
    assert r["q58_n_met"] == 0
    assert r["q58_n_required"] == 5
    assert r["q59_n_met"] == 0
    assert r["retained"] is True


def test_missing_q58_last_efold_metric_not_claimed():
    r = load("Q59_Q58_RECHECK")["last_efold_rate_kappa_1"]
    assert r["q58_reported"] != pytest.approx(r["q59_recomputed"], rel=1e-2)


# --------------------------------------------------------------------- metrik ayrimi
@pytest.mark.parametrize("field", METRIC_FIELDS)
def test_metric_definitions_present(field):
    defs = load("Q59_METRICS")["definitions"]
    assert field in defs
    assert defs[field]["formula"]
    assert defs[field]["type"]


def test_metric_definitions_keep_instantaneous_and_cumulative_apart():
    defs = load("Q59_METRICS")["definitions"]
    assert defs["gamma_inst"]["type"].startswith("INSTANTANEOUS")
    assert defs["cumulative_exponent"]["type"].startswith("CUMULATIVE")
    assert defs["amplitude_growth_factor"]["type"].startswith("CUMULATIVE")
    assert defs["power_growth_factor"]["type"].startswith("CUMULATIVE")


def test_metric_separation_policy_stated():
    obj = load("Q59_METRICS")
    assert obj["separation_policy"]
    assert "HER ZAMAN" in obj["separation_policy"]


def test_sqrt_negative_omega2_not_used_as_rate():
    """Hicbir tanimda fiziksel hiz olarak sqrt(-omega^2) verilmemeli."""
    defs = load("Q59_METRICS")["definitions"]
    bad = [k for k, v in defs.items()
           if "sqrt(-" in v["formula"].replace(" ", "")
           and not v["type"].startswith("INSTANTANEOUS (analitik")]
    assert bad == []


# --------------------------------------------------------------------- tachyonic harita
def test_map_covers_21_modes():
    obj = load("Q59_TACHYONIC_MAP")
    assert obj["n_modes"] == 21
    assert len(obj["rows"]) == 21


def test_map_band_modes_count():
    obj = load("Q59_TACHYONIC_MAP")
    assert obj["n_band_modes"] == 19
    assert len(band_rows()) == 19


def test_map_kappa_crit_between_100_and_300():
    kc = load("Q59_TACHYONIC_MAP")["kappa_crit"]
    assert 100.0 < kc < 300.0
    assert kc == pytest.approx(298.92578125, rel=1e-9)


def test_map_kappa_300_has_no_band():
    rows = [r for r in map_rows() if r["kappa"] == 300.0]
    assert len(rows) == 1
    assert rows[0]["band_present"] is False
    assert rows[0]["w2_min_over_mu2"] > 0.0


def test_map_kappa_1000_has_no_measurable_window():
    rows = [r for r in map_rows() if r["kappa"] == 1000.0]
    assert len(rows) == 1
    row = rows[0]
    assert row["status"] == "NO_MEASURABLE_WINDOW"
    assert no_value(row["Gcal_total"])
    assert no_value(row["w2_min_over_mu2"])
    assert row["Gcal_total"] != 0.0


@pytest.mark.parametrize("row", band_rows(), ids=lambda r: "k%g" % r["kappa"])
def test_band_row_is_internally_consistent(row):
    assert row["w2_min_over_mu2"] < 0.0
    assert row["band_duration_dN"] > 0.0
    assert row["dN_band_hi"] > row["dN_band_lo"]
    assert row["Gcal_in_band"] > 0.0


@pytest.mark.parametrize("row", band_rows(), ids=lambda r: "k%g" % r["kappa"])
def test_band_row_total_is_sum_of_parts(row):
    total = row["Gcal_pre_band"] + row["Gcal_in_band"] + row["Gcal_post_band"]
    assert total == pytest.approx(row["Gcal_total"], abs=1e-6)


@pytest.mark.parametrize("row", band_rows(), ids=lambda r: "k%g" % r["kappa"])
def test_band_row_log10_matches_exponent(row):
    assert row["log10_amplitude_growth"] == pytest.approx(
        row["Gcal_total"] / math.log(10.0), rel=1e-9)


def test_map_band_duration_decreases_with_kappa():
    rows = [r for r in band_rows() if r["kappa"] in (0.001, 1.0, 100.0)]
    assert len(rows) == 3
    durs = [r["band_duration_dN"] for r in rows]
    assert durs[0] > durs[1] > durs[2]


def test_map_min_omega2_approaches_negative_bare_mass():
    rows = [r for r in band_rows() if r["kappa"] <= 1.0]
    assert all(abs(r["w2_min_over_mu2"] + 50.2512) < 1e-2 for r in rows)


def test_scale_mapping_kappa100():
    s = load("Q59_SCALE_MAPPING")["kappa_100_answer"]
    assert s["k_over_aH"] == pytest.approx(34.99909289911566, rel=1e-9)
    assert s["wavelength_m"] > 0.0


def test_scale_mapping_flags_missing_ac():
    s = load("Q59_SCALE_MAPPING")
    assert "NOT_SPECIFIED_IN_CANONICAL_SOURCE" in s["canonical_limitation"]


# --------------------------------------------------------------------- amplifikasyon
def test_amplification_summary_counts():
    s = load("Q59_AMPLIFICATION")["summary"]
    assert s["n_band_modes"] == 19
    assert s["n_modes_total"] == 21
    assert s["n_no_band_modes"] == 1
    assert s["n_no_measurable_window_modes"] == 1


def test_amplification_window_sensitivity_is_monotone():
    rows = load("Q59_AMPLIFICATION")["window_end_sensitivity_kappa_1"]
    ends = [r["window_end_dN"] for r in rows]
    gcal = [r["Gcal_total"] for r in rows]
    assert ends == sorted(ends)
    assert gcal == sorted(gcal)


def test_amplification_early_exponent_is_negative():
    rows = load("Q59_AMPLIFICATION")["window_end_sensitivity_kappa_1"]
    assert rows[0]["Gcal_total"] < 0.0


def test_amplification_null_amplitude_above_double_range():
    for row in amp_rows():
        if row["G_amp"] is None:
            assert row["Gcal_total"] > 690.0
            assert row["log10_G_amp"] > 299.0


def test_amplification_power_is_double_exponent():
    for row in amp_rows():
        assert row["log10_G_pow"] == pytest.approx(2.0 * row["log10_G_amp"], rel=1e-9)


def test_amplification_canonical_window_below_total():
    for row in amp_rows():
        assert row["Gcal_at_canonical_window_end"] <= row["Gcal_total"] + 1e-9


def test_friction_reduces_growth_but_not_to_zero():
    rows = load("Q59_FRICTION")["rows"]
    assert rows
    for row in rows:
        assert row["Gcal_without_friction"] > row["Gcal_with_friction"] > 0.0
        assert 1.0 < row["friction_suppression_factor"] < 1.5


# --------------------------------------------------------------------- parametrik
def test_parametric_decision_is_negative():
    obj = load("Q59_PARAMETRIC_AUDIT")
    assert obj["decision"] == "PARAMETRIC_RESONANCE_NOT_ESTABLISHED"
    assert obj["background_periodicity"]["verdict"] == "NON_PERIODIC"


def test_parametric_offband_has_no_excess_growth():
    probe = load("Q59_PARAMETRIC_AUDIT")["offband_resonance_probe"]
    assert probe
    for _kappa, row in probe.items():
        assert row["excess_over_adiabatic"] <= 1e-3


def test_parametric_modulation_share_is_small():
    share = load("Q59_PARAMETRIC_AUDIT")["modulation_share_of_growth"]
    assert share
    assert all(abs(v) < 1e-2 for v in share.values())


def test_parametric_monodromy_drift_reported():
    obj = load("Q59_PARAMETRIC_AUDIT")
    drift = obj["monodromy_drift_between_periods"]
    assert drift["1.0"] > 1e-3
    assert drift["300.0"] > 0.1


def test_parametric_no_bands_fabricated():
    obj = load("Q59_PARAMETRIC_AUDIT")
    text = json.dumps(obj).lower()
    assert "floquet_bands_resolved" not in text


# --------------------------------------------------------------------- nonlineer
def test_potential_matches_canonical_source():
    pot = load("Q59_NONLINEAR_CRITERION")["potential"]
    assert pot["rel_err_d2"] < 1e-5
    assert pot["rel_err_d4"] < 1e-2
    assert pot["canonical_vs_coded_m_eff2_rel_diff"] < 1e-12


def test_potential_quartic_coefficient_is_six_lambda():
    pot = load("Q59_NONLINEAR_CRITERION")["potential"]
    assert pot["fourth_derivative_analytic"] == pytest.approx(0.6, rel=1e-12)


def test_linear_validity_amplitudes_scale_as_sqrt_rnl():
    amp = load("Q59_NONLINEAR_CRITERION")["linear_validity_amplitudes_GeV"]
    assert amp["1.0"] / amp["0.1"] == pytest.approx(math.sqrt(10.0), rel=1e-3)
    assert amp["0.1"] / amp["0.01"] == pytest.approx(math.sqrt(10.0), rel=1e-3)


def test_psi_nl_profile_plateaus():
    prof = load("Q59_NONLINEAR_CRITERION")["psi_nl_profile"]
    late = [r["psi_nl_GeV"] for r in prof if r["dN"] >= 0.5]
    assert max(late) / min(late) < 1.05


def test_interaction_ratio_decays_after_threshold():
    inter = load("Q59_NONLINEAR_CRITERION")["interaction_term_ratio"]
    assert inter[0]["ratio_2cPhi2_over_abs_meff2"] > 1.0
    assert inter[-1]["ratio_2cPhi2_over_abs_meff2"] < 1e-3
    assert inter[-1]["two_c_Phi2_over_mu2"] > 0.0


def test_interaction_ratio_identity_holds():
    for row in load("Q59_NONLINEAR_CRITERION")["interaction_term_ratio"]:
        left = row["m_eff2_over_mu2"] + 50.251256
        assert row["two_c_Phi2_over_mu2"] == pytest.approx(left, abs=1e-5)


def test_criterion_flags_uninterpretable_region():
    crit = load("Q59_NONLINEAR_CRITERION")["criterion"]
    assert "YORUMLANAMAZ" in crit["caveat"]


def test_onset_verdict():
    assert load("Q59_NONLINEAR_CRITERION")["verdict"] == "LINEAR_VALIDITY_LIMIT_DEFINED"


def test_toy_ode_is_conditional_and_saturates():
    obj = load("Q59_ONSET")
    assert obj["status"] == "CONDITIONAL_DIAGNOSTIC_NOT_CANONICAL"
    assert obj["rows"]["nonlinear"]["max_abs_psi_GeV"] < obj["rows"]["linear"]["max_abs_psi_GeV"]
    assert obj["not_claimed"]


# --------------------------------------------------------------------- enerji
def test_energy_ratios_below_one():
    rows = load("Q59_ENERGY_CHECKS")["rows"]
    assert rows
    assert all(r["abs_ratio_psi_over_background"] < 1.0 for r in rows)


def test_energy_scaling_is_quadratic_and_quartic():
    obj = load("Q59_ENERGY_CHECKS")
    assert obj["quadratic_scaling_ratio_2x"] == pytest.approx(4.0, rel=1e-9)
    assert obj["quartic_scaling_ratio_2x"] == pytest.approx(16.0, rel=1e-9)


def test_energy_quartic_over_quadratic_is_half():
    for row in load("Q59_ENERGY_CHECKS")["rows"]:
        assert row["quartic_over_quadratic"] == pytest.approx(0.5, rel=1e-9)


def test_energy_inventory_not_a_conservation_claim():
    obj = load("Q59_ENERGY_CHECKS")
    assert len(obj["em_conservation_inventory"]) == 7
    assert obj["em_conservation_status"].startswith("NOT_CHECKED")


# --------------------------------------------------------------------- baslangic genligi
def test_initial_amplitude_not_specified():
    obj = load("Q59_INITIAL_AMPLITUDE")
    assert obj["verdict"] == "INITIAL_AMPLITUDE_NOT_SPECIFIED"
    assert obj["canonical_initial_amplitude"]["status"] == "INITIAL_AMPLITUDE_NOT_SPECIFIED"
    assert obj["canonical_initial_amplitude"]["text_hits_amplitude_psi"] == []


def test_initial_amplitude_cases_all_conditional():
    obj = load("Q59_INITIAL_AMPLITUDE")
    cases = obj["conditional_cases"]
    assert len(cases) == 8
    assert all(c["status"] == "CONDITIONALLY_REACHES_NONLINEAR_THRESHOLD" for c in cases)
    assert obj["statuses"]["reaches"] == 8
    assert obj["statuses"]["does_not_reach"] == 0


def test_initial_amplitude_onset_is_amplitude_insensitive():
    cases = load("Q59_INITIAL_AMPLITUDE")["conditional_cases"]
    onsets = [c["onset"]["dN"] for c in cases]
    assert max(onsets) - min(onsets) < 1.0


def test_initial_amplitude_rms_weighting_is_declared_choice():
    rms = load("Q59_INITIAL_AMPLITUDE")["rms_band_definition"]
    assert rms["weighting_is_a_choice"] is True
    assert rms["n_modes_in_band"] == 19


def test_initial_amplitude_q57_seed_not_used_as_canonical():
    text = load("Q59_INITIAL_AMPLITUDE")["canonical_initial_amplitude"]["q57_seed_note"]
    assert "KANONIK" in text or "klasik" in text.lower()


# --------------------------------------------------------------------- kuantum
def test_quantum_particle_number_undefined():
    q = load("Q59_QUANTUM_LIMITS")
    assert q["particle_number"]["n_defined"] == 0
    assert q["particle_number"]["n_undefined"] == 21


def test_quantum_beta_is_diagnostic_only():
    q = load("Q59_QUANTUM_LIMITS")
    assert q["formal_beta"]["status"] == "DIAGNOSTIC_ONLY"
    assert "PARCACIK SAYISI degildir" in q["formal_beta"]["values"]["note"]


def test_quantum_beta_normalization_ok():
    info = load("Q59_Q58_RECHECK")["formal_beta_abs2"]["q59_recomputed"]["300.0"]["info"]
    assert info["wronskian_normalization_ok"] is True
    assert info["abs_alpha2_minus_beta2"] == pytest.approx(1.0, rel=1e-6)


def test_quantum_beta_null_for_no_window_mode():
    rec = load("Q59_Q58_RECHECK")["formal_beta_abs2"]["q59_recomputed"]["1000.0"]
    assert no_value(rec["value"])
    assert "NO_MEASURABLE_WINDOW" in rec["reason"]


def test_backreaction_not_computable_and_renormalization_gap():
    q = load("Q59_QUANTUM_LIMITS")
    assert q["backreaction"]["status"] == "BACKREACTION_NOT_COMPUTABLE"
    assert q["backreaction"]["n_met"] == 0
    assert q["renormalization"]["status"] == "NOT_COMPUTED"
    assert "INCOMPLETE" in q["q48_q55_status"]


def test_conventions_not_mixed():
    conv = load("Q59_QUANTUM_LIMITS")["conventions"]
    assert "KARISTIRILMADI" in conv["q571_A_B"]
    assert "KANITI DEGILDIR" in conv["q57_B_not_quantum"]


# --------------------------------------------------------------------- kontroller
def test_controls_all_passed():
    obj = load("Q59_CONTROLS")
    assert obj["n_checks"] == 12
    assert obj["n_passed"] == 12
    assert obj["all_passed"] is True


def test_controls_have_analytic_and_numeric_pairs():
    for row in control_rows():
        assert row["id"].startswith("C")
        assert row["passed"] is True
        assert "case" in row


def test_controls_cover_required_cases():
    ids = {row["id"] for row in control_rows()}
    assert "C5" in ids   # integral consistency
    assert "C6" in ids   # two integrators
    assert "C7" in ids   # convergence
    assert "C8" in ids   # kappa neighbour


def test_diagnostics_all_passed():
    obj = load("Q59_DIAGNOSTICS")
    assert obj["failed"] == []
    assert obj["n_checks"] == obj["n_passed"]
    assert obj["n_checks"] >= 45


def test_diagnostics_cover_independence_and_tex():
    ids = {c["id"] for c in diag_checks()}
    for cid in ("N1", "N2", "N3", "N6"):
        assert cid in ids


# --------------------------------------------------------------------- karar
def test_decision_primary_statuses():
    d = load("Q59_DECISION")
    expected = sorted(STATUSES + ["NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED"])
    assert sorted(d["statuses"]) == expected
    assert d["primary_decision"]["label"] == "TACHYONIC_GROWTH_REPRODUCED"


def test_decision_secondary_statuses():
    sec = load("Q59_DECISION")["secondary"]
    assert sec["parametric"] == "PARAMETRIC_RESONANCE_NOT_ESTABLISHED"
    assert sec["initial_amplitude"] == "INITIAL_AMPLITUDE_NOT_SPECIFIED"
    assert sec["quantum"] == "QUANTUM_PRODUCTION_NOT_COMPUTABLE"
    assert sec["backreaction"] == "BACKREACTION_NOT_COMPUTABLE"
    assert sec["nonlinear"] == "NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED"


def test_decision_has_twelve_answers():
    answers = load("Q59_DECISION")["answers"]
    assert len(answers) == 12
    keys = " ".join(sorted(answers))
    for token in ("1_", "6_", "12_"):
        assert token in keys


def test_decision_gates_unchanged_and_not_claimed():
    d = load("Q59_DECISION")
    assert d["gates_effect"]["gate_5"] == "NOT MET"
    assert d["gates_effect"]["stage_5"] == "CLOSED"
    joined = " ".join(d["not_claimed"]).lower()
    assert "gate 5/6/9" in joined


def test_decision_energy_check_does_not_claim_backreaction():
    e = load("Q59_DECISION")["energy_check"]
    assert e["status"] == "CONDITIONAL_DIAGNOSTIC"
    assert "geri tepme" in e["not_claimed"]


# --------------------------------------------------------------------- defter / envanter
def test_claim_ledger_complete():
    obj = load("Q59_CLAIM_LEDGER")
    assert obj["n_claims"] == 21
    assert len(obj["claims"]) == obj["n_claims"]
    assert sum(obj["counts"].values()) == obj["n_claims"]


@pytest.mark.parametrize("idx", range(21))
def test_claim_ledger_row_fields(idx):
    claim = load("Q59_CLAIM_LEDGER")["claims"][idx]
    assert claim["status"] in ALLOWED_CLAIM_STATUS
    for key in ("research_question", "canonical_source", "parameters_units",
                "analytic_derivation", "solver_integrator", "initial_conditions",
                "raw_evidence", "numerical_closure", "physical_interpretation",
                "limitations", "section", "status"):
        assert key in claim, key
    assert (EVID / (claim["raw_evidence"] + ".json")).is_file()


def test_input_inventory_categories():
    obj = load("Q59_INPUT_INVENTORY")
    assert obj["n_rows"] == 16
    counts = obj["counts_by_category"]
    assert counts["NOT_SPECIFIED"] == 3
    assert counts["NOT_COMPUTABLE"] == 2
    assert "DOLDURULMAZ" in obj["policy"]


def test_input_inventory_missing_values_are_null():
    rows = load("Q59_INPUT_INVENTORY")["rows"]
    for row in rows:
        if row["category"] in ("NOT_SPECIFIED", "NOT_COMPUTABLE"):
            assert no_value(row["value"]), row["name"]
            assert row["value"] != 0.0


def test_maturity_has_no_fake_percentages():
    obj = load("Q59_MATURITY")
    assert obj["no_fake_percentages"] is True
    for axis in obj["axes"]:
        assert axis["status"] in ("STRONG", "MODERATE", "WEAK", "NONE")


def test_main_key_numbers_snapshot():
    key = load("Q59_MAIN")["key_numbers"]
    assert key["n_band_modes"] == 19
    assert key["kappa_crit"] == pytest.approx(298.92578125, rel=1e-9)
    assert key["parametric_decision"] == "PARAMETRIC_RESONANCE_NOT_ESTABLISHED"
    assert key["n_controls_passed"] == "12/12"


# --------------------------------------------------------------------- dokumanlar
def test_final_report_has_required_sections():
    text = (PKG / "Q59_FINAL_REPORT_TR.md").read_text(encoding="utf-8")
    for token in ("Tamamlananlar", "Kalanlar", "Nihai karar", "Sonraki ara"):
        assert token in text, token


def test_docs_do_not_claim_gate_met():
    for name in DOC_FILES:
        text = (PKG / name).read_text(encoding="utf-8")
        assert "Gate 5 = MET" not in text
        assert "Gate 9 = MET" not in text
        cleaned = text.replace("PARAMETRIC_RESONANCE_NOT_ESTABLISHED", "")
        assert "PARAMETRIC_RESONANCE_ESTABLISHED" not in cleaned


def test_docs_state_quantum_gap():
    text = (PKG / "Q59_QUANTUM_AND_BACKREACTION_LIMITS_TR.md").read_text(encoding="utf-8")
    assert "0/21" in text
    assert "0/5" in text


def test_readme_lists_all_docs():
    text = (PKG / "README.md").read_text(encoding="utf-8")
    for name in DOC_FILES:
        if name == "README.md":
            continue
        assert name in text, name
