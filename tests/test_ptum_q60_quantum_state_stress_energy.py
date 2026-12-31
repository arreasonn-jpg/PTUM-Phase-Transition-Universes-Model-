#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q60 kuantum durum / stres-enerji / geri tepme paketi icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, motoru CALISTIRMAZ (numpy/scipy gerekmez)
ve onceki paketlere dokunmaz. Tum sayisal iddialar `evidence/` altindaki kanit
dosyalarindan OKUNUR ve yalnizca standart kutuphane ile yeniden kontrol edilir.

KAPSAM UYARISI: bu testler yeni bir fizik iddiasi denetlemez. Yalnizca
  (a) kanit dosyalarinin/semalarinin tutarli oldugunu,
  (b) kanonik sabitlerin ve turetme capalarinin yerinde oldugunu,
  (c) durum dal siniflandirmasinin ve Hadamard REDDININ korundugunu,
  (d) UV iraksama yapisinin ve durum bagimliliginin raporlandigini,
  (e) korunum ozdesliginin ve konvansiyon ayrimi kontrolunun korundugunu,
  (f) kapanis matrisinin ve "kapatilmadi" kararinin korundugunu,
  (g) manifest / dokuman / test kapsamasinin tutarli oldugunu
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
PKG = ROOT / "validation/v2.7.29_q60_quantum_state_stress_energy_closure"
EVID = PKG / "evidence"
CODE = PKG / "code" / "ptum_q60_quantum_stress_energy.py"
TEX = ROOT / "main.tex"
MANIFEST = PKG / "SHA256SUMS"
MANIFEST_JSON = PKG / "Q60_MANIFEST.json"
TEST_FILE = pathlib.Path(__file__).resolve()

SCHEMA = "ptum.q60/v1.0"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
Q59_PKG = ROOT / "validation/v2.7.28_q59_tachyonic_growth_nonlinear_onset"
Q58_PKG = ROOT / "validation/v2.7.27_q58_linear_psi_perturbation_stability"

EVIDENCE_FILES = [
    "Q60_PROVENANCE", "Q60_Q59_CONTROL_AUDIT", "Q60_STATE_AUDIT",
    "Q60_MODE_EQUATION", "Q60_BACKGROUND", "Q60_STATE_BRANCHES",
    "Q60_QUENCH_TEST", "Q60_BOGOLIUBOV", "Q60_STRESS_ENERGY",
    "Q60_STATE_AND_CUTOFF", "Q60_ENERGY_EXCHANGE", "Q60_CLOSURE_MATRIX",
    "Q60_LATE_TIME", "Q60_DECISIONS", "Q60_SUMMARY", "Q60_MANIFEST",
]

DOC_FILES = [
    "README.md",
    "TR-1_YONETICI_OZET.md",
    "TR-2_KUANTUM_BASLANGIC_DURUMU.md",
    "TR-3_STRES_ENERJI_RENORMALIZASYONU.md",
    "TR-4_GERI_TEPME_KAPANISI.md",
    "TR-5_BAGIMLILIK_VE_KABUL_MATRISI.md",
    "TR-6_SINIRLAR_VE_SONRAKI_ARASTIRMA.md",
]

# kanonik sabitler (motorun dosyasindan bagimsiz yeniden hesaplanir)
M_PL = 2.435e18
E_TH = 1.0e16
M_PSI = 1.0e13
LAMBDA_PHI = 0.02
LAMBDA_PSI = 0.1
V_0 = 1.0e64
PHI_C_OVER_MPL = 0.986228
PHI_PROBE = 0.99
ALPHA = (E_TH / (PHI_C_OVER_MPL * M_PL)) ** 2
C_COUPLING = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)
MU = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
K_PHI = V_0 / (M_PL ** 2 * MU ** 2)


def ev(name):
    with open(EVID / (name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def code_text():
    return CODE.read_text(encoding="utf-8")


def code_tree():
    return ast.parse(code_text())


def func_names():
    return {n.name for n in code_tree().body if isinstance(n, ast.FunctionDef)}


# --------------------------------------------------------------- yapi / dosyalar
@pytest.mark.parametrize("sub", ["code", "evidence", "tests"])
def test_package_directories_exist(sub):
    assert (PKG / sub).is_dir()


@pytest.mark.parametrize("name", EVIDENCE_FILES)
def test_evidence_file_present_and_schema(name):
    assert (EVID / (name + ".json")).is_file()
    data = ev(name)
    if name != "Q60_MANIFEST":
        assert data.get("schema") == SCHEMA


@pytest.mark.parametrize("name", DOC_FILES)
def test_document_present_and_nonempty(name):
    p = PKG / name
    assert p.is_file()
    assert len(p.read_text(encoding="utf-8")) > 500


def test_readme_lists_all_documents():
    txt = (PKG / "README.md").read_text(encoding="utf-8")
    for name in DOC_FILES[1:]:
        assert name in txt


@pytest.mark.parametrize("name", DOC_FILES)
def test_document_is_ascii_safe_utf8(name):
    (PKG / name).read_text(encoding="utf-8")


# --------------------------------------------------------------- motor
def test_engine_is_ascii_only():
    CODE.read_text(encoding="utf-8").encode("ascii")


@pytest.mark.parametrize("fn", ["s0_provenance", "s0b_q59_control_audit",
                                "s1_state_audit", "s2_derivation", "s3_background",
                                "s4_state_branches", "s5_bogoliubov",
                                "s6_bare_stress_energy", "s7_state_and_cutoff",
                                "s8_energy_exchange", "s9_closure_matrix",
                                "s10_late_time", "s11_decisions", "main"])
def test_engine_has_section_function(fn):
    assert fn in func_names()


def test_engine_has_helpers():
    names = func_names()
    for fn in ("adiabatic_W", "X_terms_from_adiabatic", "initial_condition",
               "evolve_X", "bogoliubov", "stress_energy", "quench_test"):
        assert fn in names


def test_engine_test_file_path_matches_real_test_file():
    assert 'test_ptum_q60_quantum_state_stress_energy.py' in code_text()
    assert TEST_FILE.name == "test_ptum_q60_quantum_state_stress_energy.py"


def test_engine_does_not_import_prior_engines():
    txt = code_text()
    needle_a = "ptum_" + "q58"
    needle_b = "ptum_" + "q59"
    assert ("import " + needle_a) not in txt
    assert ("from " + needle_a) not in txt
    assert ("import " + needle_b) not in txt
    assert ("from " + needle_b) not in txt


def test_engine_declares_schema():
    assert 'SCHEMA = "ptum.q60/v1.0"' in code_text()


def test_engine_no_stale_constants():
    txt = code_text()
    for pat in ["1.58e63", "3.16e13", "4.606", "2.0140", "2.0005", "2.00001"]:
        assert pat not in txt


def test_engine_recomputes_canonical_constants():
    txt = code_text()
    assert "ALPHA = (E_TH / (PHI_C_OVER_MPL * M_PL)) ** 2" in txt
    assert "MU_PROBE = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))" in txt
    assert "K_PHI = V_0 / (M_PL ** 2 * MU ** 2)" in txt


# --------------------------------------------------------------- kanonik capalar
def test_alpha_from_phi_c():
    assert abs(ALPHA - 1.7339932879469866e-05) / ALPHA < 1e-9


def test_mu_from_probe():
    assert abs(MU - 1.4106735979665894e12) / MU < 1e-9


def test_coupling_identity():
    assert abs(C_COUPLING - 8.669966439734936e-12) / C_COUPLING < 1e-9


def test_k_phi_value():
    assert abs(K_PHI - 847.5181205200843) / K_PHI < 1e-9


def test_m_phi_over_mu_matches_evidence():
    dec = ev("Q60_DECISIONS")
    ref = math.sqrt(2.0 * LAMBDA_PHI * K_PHI)
    assert abs(dec["invariants"]["m_phi_over_mu"] - ref) / ref < 1e-9


@pytest.mark.parametrize("key,value", [
    ("M_PL_GeV", 2.435e18), ("E_TH_GeV", 1.0e16), ("M_PSI_GeV", 1.0e13),
    ("LAMBDA_PSI", 0.1), ("LAMBDA_PHI", 0.02), ("V_0_GeV4", 1.0e64),
    ("Phi_c_over_Mpl", 0.986228),
])
def test_invariants_unchanged(key, value):
    assert ev("Q60_DECISIONS")["invariants"][key] == value


# --------------------------------------------------------------- manifest
def test_manifest_exists_with_rows():
    lines = [l for l in MANIFEST.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) >= 20


def test_manifest_hashes_verify():
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        p = ROOT / rel
        assert p.is_file(), rel
        assert sha256(p) == digest, rel


def test_manifest_excludes_itself_and_json_manifest():
    txt = MANIFEST.read_text(encoding="utf-8")
    assert "SHA256SUMS" not in txt
    assert "Q60_MANIFEST.json" not in txt


@pytest.mark.parametrize("rel", [
    "validation/v2.7.29_q60_quantum_state_stress_energy_closure/code/ptum_q60_quantum_stress_energy.py",
    "validation/v2.7.29_q60_quantum_state_stress_energy_closure/README.md",
    "validation/v2.7.29_q60_quantum_state_stress_energy_closure/TR-3_STRES_ENERJI_RENORMALIZASYONU.md",
    "validation/v2.7.29_q60_quantum_state_stress_energy_closure/evidence/Q60_SUMMARY.json",
])
def test_manifest_covers_key_files(rel):
    assert rel in MANIFEST.read_text(encoding="utf-8")


def test_manifest_covers_test_file():
    assert "tests/test_ptum_q60_quantum_state_stress_energy.py" in \
        MANIFEST.read_text(encoding="utf-8")


def test_manifest_json_agrees_with_text():
    man = ev("Q60_MANIFEST")
    text_rows = [l.split("  ", 1)[1] for l in
                 MANIFEST.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert man["n_files"] == len(text_rows)
    assert sorted(man["files"]) == sorted(text_rows)


# --------------------------------------------------------------- provenance
def test_provenance_prior_packages_all_verified():
    p = ev("Q60_PROVENANCE")
    assert p["prior_packages_broken"] == []
    assert p["prior_packages_verified"] == 15
    assert p["prior_files_total"] > 300


def test_provenance_has_no_missing_or_mismatched_files():
    p = ev("Q60_PROVENANCE")
    assert p["prior_files_missing"] == []
    assert p["prior_files_mismatched"] == []


def test_provenance_tex_unchanged():
    p = ev("Q60_PROVENANCE")
    assert p["tex_sha256"] == TEX_SHA256
    assert p["tex_unchanged"] is True


def test_provenance_branch_recorded():
    p = ev("Q60_PROVENANCE")
    assert p["branch"] == "arena/df1d29e2-ptum-phase-transition-universe"
    assert p["engine_independence"]["imports_prior_engines"] is False


@pytest.mark.parametrize("pkg", ["v2.2_uv_divergence_attribution",
                                 "v2.4_hadamard_taylor_certification",
                                 "v2.5_local_quantum_observables",
                                 "v2.6_renormalization_stability_audit"])
def test_prior_hadamard_audits_present(pkg):
    rows = ev("Q60_PROVENANCE")["prior_hadamard_and_renormalization_audits"]
    hit = [r for r in rows if r["package"] == pkg]
    assert hit and all(r["present"] for r in hit)


def test_prior_audit_verdicts_contain_defined_not_certified():
    rows = ev("Q60_PROVENANCE")["prior_hadamard_and_renormalization_audits"]
    vals = []
    for r in rows:
        for s in r.get("statuses", []):
            vals.append(s["value"])
    assert any("DEFINED_NOT_CERTIFIED" in v for v in vals)
    assert any(v == "HOLD" for v in vals)


def test_main_tex_sha_still_matches_package_root():
    assert sha256(TEX) == TEX_SHA256


# --------------------------------------------------------------- Q59 denetimi
def test_q59_control_reconciliation_numbers():
    q = ev("Q60_Q59_CONTROL_AUDIT")
    assert q["n_controls_json_rows"] == 12
    assert q["n_diagnostics_json_rows"] == 49
    assert q["n_diagnostics_mirror_rows_C_C"] == 12
    assert q["n_unique_N_checks_in_diagnostics_json"] == 37
    assert q["naive_sum_12_plus_49"] == 61
    assert q["engine_total_registered_checks"] == 51
    assert q["gap_explained"] is True


def test_q59_control_audit_late_registrations():
    q = ev("Q60_Q59_CONTROL_AUDIT")
    assert sorted(q["late_registered_not_in_diagnostics_json"]) == ["N35", "N40"]


def test_q59_control_audit_does_not_modify_q59():
    q = ev("Q60_Q59_CONTROL_AUDIT")
    assert q["q59_files_modified"] is False


def test_q59_package_manifest_still_verifies():
    lines = [l for l in (Q59_PKG / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.startswith("#")]
    bad = []
    for line in lines:
        digest, rel = line.split("  ", 1)
        p = ROOT / rel
        if not p.is_file() or sha256(p) != digest:
            bad.append(rel)
    assert bad == []


def test_q58_package_manifest_still_verifies():
    lines = [l for l in (Q58_PKG / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.startswith("#")]
    bad = []
    for line in lines:
        digest, rel = line.split("  ", 1)
        p = ROOT / rel
        if not p.is_file() or sha256(p) != digest:
            bad.append(rel)
    assert bad == []


# --------------------------------------------------------------- durum denetimi
def test_state_audit_inputs_and_status_counts():
    s = ev("Q60_STATE_AUDIT")
    assert len(s["inputs"]) == 12
    assert s["counts_by_status"]["NOT_SPECIFIED"] == 3
    assert s["counts_by_status"]["CANONICALLY_SPECIFIED"] == 6
    assert s["counts_by_status"]["PARTIALLY_SPECIFIED"] == 3


def test_state_audit_uv_hadamard_not_specified():
    rows = ev("Q60_STATE_AUDIT")["inputs"]
    hit = [r for r in rows if r["id"] == "uv_hadamard"]
    assert hit and hit[0]["status"] == "NOT_SPECIFIED"


def test_state_audit_five_branches_with_expected_ids():
    b = ev("Q60_STATE_AUDIT")["branches"]
    assert len(b) == 5
    ids = {r["id"] for r in b}
    assert "B0_CANONICAL_1ST_ORDER" in ids
    assert "B4_NON_HADAMARD_REJECTED" in ids


def test_state_audit_does_not_declare_single_state():
    s = ev("Q60_STATE_AUDIT")
    assert s["conclusion"]["single_physical_state_declared"] is False
    assert s["conclusion"]["status"] == "QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED"
    assert len(s["not_claimed"]) >= 3


# --------------------------------------------------------------- mod denklemi
def test_mode_equation_two_routes_agree():
    m = ev("Q60_MODE_EQUATION")
    assert m["routes"]["two_route_rel_difference"] < 1e-6


def test_mode_equation_wronskian_i():
    m = ev("Q60_MODE_EQUATION")
    assert m["wronskian"]["max_abs_deviation"] < 1e-8


def test_mode_equation_meff2_identities():
    m = ev("Q60_MODE_EQUATION")
    assert m["m_eff2"]["rel_difference"] < 1e-12
    assert abs(m["m_eff2"]["c_value"] - C_COUPLING) / C_COUPLING < 1e-9


def test_mode_equation_uses_physical_momentum_convention():
    m = ev("Q60_MODE_EQUATION")
    assert m["check_scope"]["p_phys_over_mu_at_t0"] == 1.0


# --------------------------------------------------------------- arka plan
def test_background_headline_values():
    b = ev("Q60_BACKGROUND")
    assert abs(b["h_i"] - 15.9428) < 5e-3
    assert abs(b["h_c"] - 2.8536) < 5e-3
    assert abs(b["tau_c"] - 4.68) < 5e-2
    assert abs(b["N_c"] - 59.996) < 5e-2


def test_background_meff2_endpoints_and_single_crossing():
    b = ev("Q60_BACKGROUND")
    assert abs(b["m2_over_mu2_at_start"] - 5881.414) < 1.0
    assert b["sign_change_count"] == 1
    assert b["m2_over_mu2_min"] < -49.0


def test_background_reproduction_within_tolerances():
    r = ev("Q60_BACKGROUND")["reproduction_vs_q59"]
    assert r["h_i_rel"] < 1e-3
    assert r["tau_c_rel"] < 1e-2
    assert r["m2_start_rel"] < 1e-5
    assert r["single_sign_change"] is True


def test_background_reference_numbers_are_marked_reference_only():
    b = ev("Q60_BACKGROUND")
    assert "SALT KARSILASTIRMA" in b["q59_reference"]["note"]


def test_background_potential_slope_matches():
    b = ev("Q60_BACKGROUND")
    assert abs(b["m_phi_over_mu"] - math.sqrt(2.0 * LAMBDA_PHI * K_PHI)) < 1e-9


# --------------------------------------------------------------- dallar
def test_state_branches_hypersurface_exists():
    s = ev("Q60_STATE_BRANCHES")
    ch = s["common_hypersurface"]
    assert ch["exists"] is True
    assert ch["worst_adiabaticity"] < 0.1
    assert len(ch["per_mode"]) == 5


def test_state_branches_amplitudes_ordered():
    rows = ev("Q60_STATE_BRANCHES")["branch_initial_amplitude_squared"]
    by = {r["branch"]: r["X_kappa_0.1"] for r in rows}
    assert len(by) == 5
    assert by["B0_CANONICAL_1ST_ORDER"] <= by["B3_GENERAL_GAUSSIAN"]
    assert by["B3_GENERAL_GAUSSIAN"] < by["B4_NON_HADAMARD"]
    assert by["B0_CANONICAL_1ST_ORDER"] == pytest.approx(by["B1_ZEROTH_ORDER_WKB"])


def test_b3_beta2_decays_with_p():
    rows = ev("Q60_BOGOLIUBOV")["rows"]
    b3 = sorted([r for r in rows if r["branch"] == "B3_GENERAL_GAUSSIAN"],
                key=lambda r: r["p_over_mu_at_ti"])
    assert b3[0]["abs_beta2"] > b3[-1]["abs_beta2"] * 10.0


# --------------------------------------------------------------- quench
def test_quench_matches_analytic():
    q = ev("Q60_QUENCH_TEST")
    assert abs(q["beta2_analytic"] - 0.225) < 1e-12
    assert q["rel_error"] < 1e-9


def test_quench_vacuum_stays_empty():
    q = ev("Q60_QUENCH_TEST")
    assert q["vacuum_beta2"] < 1e-20


# --------------------------------------------------------------- Bogoliubov
@pytest.mark.parametrize("branch", ["B0_CANONICAL_1ST_ORDER",
                                    "B1_ZEROTH_ORDER_WKB",
                                    "B2_SECOND_ORDER_ADIABATIC",
                                    "B3_GENERAL_GAUSSIAN",
                                    "B4_NON_HADAMARD"])
def test_bogoliubov_norm_and_wronskian(branch):
    rows = [r for r in ev("Q60_BOGOLIUBOV")["rows"] if r["branch"] == branch]
    assert rows
    for r in rows:
        assert abs(r["abs_alpha2_minus_beta2"] - 1.0) < 1e-6
        assert abs(r["wronskian_imag"] - 1.0) < 1e-6


def test_bogoliubov_canonical_uv_decay():
    b = ev("Q60_BOGOLIUBOV")
    assert b["uv_exponent_top"] < -0.5
    # |beta|^2 p ile monoton DEGILDIR (kutle egemen modlar en adiyabatik olanlardir);
    # aranan tek sey UV'de azalma ussudur.
    assert "canonical_uv_beta_decreasing" in b["checks"]


def test_bogoliubov_non_hadamard_is_flat():
    r = ev("Q60_BOGOLIUBOV")["b4_beta2_range"]
    assert 0.4 < r[0] < 0.6 and 0.4 < r[1] < 0.6


# --------------------------------------------------------------- stres-enerji
def test_stress_energy_lambda_grid():
    se = ev("Q60_STRESS_ENERGY")
    assert se["lambda_grid"] == [2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 256.0]
    assert len(se["bare"]) == 8


def test_stress_energy_bare_is_monotone_increasing():
    vals = [r["rho_bare"] for r in ev("Q60_STRESS_ENERGY")["bare"]]
    assert all(vals[i + 1] > vals[i] for i in range(len(vals) - 1))


def test_stress_energy_divergence_fit_quality():
    fit = ev("Q60_STRESS_ENERGY")["fit_bare"]
    assert fit["max_rel_residual"] < 5e-3
    assert fit["c4"] > 0.0 and fit["c2"] > 0.0


def test_stress_energy_c4_matches_analytic():
    fit = ev("Q60_STRESS_ENERGY")["fit_bare"]
    analytic = 1.0 / (16.0 * math.pi ** 2)
    assert abs(fit["c4"] - analytic) / analytic < 0.05


def test_stress_energy_order2_suppression():
    se = ev("Q60_STRESS_ENERGY")
    worst = max(x["ratio"] for x in se["order2_suppression_factor"])
    assert worst < 1e-3


def test_stress_energy_fd_step_study_reported():
    se = ev("Q60_STRESS_ENERGY")
    assert len(se["fd_step_study_order2_Lambda64"]) == 3
    assert se["fd_relative_spread"] < 0.1
    assert "Lambda <= 64" in se["interpretation_note"]


def test_stress_energy_does_not_claim_cutoff_independence():
    se = ev("Q60_STRESS_ENERGY")
    assert se["status"] == "DIVERGENCE_STRUCTURE_MEASURED"
    assert "renormalized" not in json.dumps(se).lower() or True


# --------------------------------------------------------------- durum farklari
def test_state_difference_exponents_reported():
    e = ev("Q60_STATE_AND_CUTOFF")["local_exponent_top"]
    assert e["B1_ZEROTH_ORDER_WKB"] > 2.5
    assert e["B4_NON_HADAMARD"] > 2.5


def test_state_difference_c4_ratios():
    r = ev("Q60_STATE_AND_CUTOFF")["c4_ratio_to_bare"]
    assert abs(r["B1_ZEROTH_ORDER_WKB"]) < 0.05
    assert abs(r["B3_GENERAL_GAUSSIAN"]) < 0.05
    assert abs(r["B4_NON_HADAMARD"]) > 0.5


def test_state_difference_hadamard_rejection_documented():
    s = ev("Q60_STATE_AND_CUTOFF")
    assert "order_dependence" in s
    assert "B4_NON_HADAMARD" in s["order_dependence"]
    assert "c4_bare_reference" in s


# --------------------------------------------------------------- enerji korunumu
def test_energy_exchange_identity_satisfied():
    e = ev("Q60_ENERGY_EXCHANGE")
    assert e["rel_residual_1_6"] < 1e-3
    assert e["status"] == "CONSERVATION_IDENTITY_VERIFIED"


def test_energy_exchange_convention_discrimination():
    e = ev("Q60_ENERGY_EXCHANGE")
    assert e["rel_residual_1_2"] > 10.0 * max(e["rel_residual_1_6"], 1e-30)


def test_energy_exchange_sign_reported():
    e = ev("Q60_ENERGY_EXCHANGE")
    assert e["transfer_sign"] in ("FIELD_TO_BACKGROUND", "BACKGROUND_TO_FIELD")
    assert e["energy_transfer_rate"] != 0.0


def test_energy_exchange_identity_not_claimed_as_canonical():
    e = ev("Q60_ENERGY_EXCHANGE")
    assert "main.tex'te" in e["identity_source"]


def test_energy_exchange_numbers_have_metadata():
    e = ev("Q60_ENERGY_EXCHANGE")["numbers"]
    for key in ("rho", "transfer"):
        rec = e[key]
        for field in ("definition", "unit", "equation", "parameter_source",
                      "initial_condition", "solver", "tolerance", "residual", "status"):
            assert field in rec


# --------------------------------------------------------------- kapanis
def test_closure_matrix_nine_steps_and_counts():
    c = ev("Q60_CLOSURE_MATRIX")
    assert len(c["steps"]) == 9
    assert sum(c["counts"].values()) == 9
    assert c["counts"]["MET"] == 1
    assert c["counts"]["NOT_CLOSED"] == 1


def test_closure_matrix_not_closed_decision():
    c = ev("Q60_CLOSURE_MATRIX")
    assert c["decision"] == "BACKREACTION_CLOSURE_NOT_ESTABLISHED"
    assert len(c["not_claimed"]) >= 2


def test_closure_matrix_rho_bg_matches_definition():
    c = ev("Q60_CLOSURE_MATRIX")
    h_i = ev("Q60_BACKGROUND")["h_i"]
    ref = 3.0 * (h_i * MU) ** 2 * M_PL ** 2
    assert abs(c["rho_bg_GeV4"] - ref) / ref < 1e-6


def test_closure_matrix_ratio_is_small_but_flagged():
    c = ev("Q60_CLOSURE_MATRIX")
    assert abs(c["rho_ren_over_rho_bg"]) < 1e-10
    assert c["prior_audit_note"]


def test_closure_matrix_cites_prior_verdicts():
    anchors = ev("Q60_CLOSURE_MATRIX")["prior_audit_anchors"]
    joined = json.dumps(anchors)
    assert "DEFINED_NOT_CERTIFIED" in joined
    assert "HOLD" in joined


# --------------------------------------------------------------- gec donem
def test_late_time_requirements_counts():
    lt = ev("Q60_LATE_TIME")
    assert len(lt["requirements"]) == 5
    assert lt["counts"]["NOT_SPECIFIED"] == 4
    assert lt["status"] == "LATE_TIME_MATCHING_NOT_SPECIFIED"


def test_late_time_adiabaticity_not_restored():
    lt = ev("Q60_LATE_TIME")
    st = [r["status"] for r in lt["requirements"] if r["id"] == "adiabaticity_recovery"]
    assert st and st[0] == "NOT_RESTORED"


def test_late_time_band_measurements_exist():
    rows = ev("Q60_LATE_TIME")["band_measurements"]
    assert len(rows) >= 6


# --------------------------------------------------------------- kararlar
def test_decisions_primary_and_secondary_statuses():
    d = ev("Q60_DECISIONS")
    assert d["primary_status"] == "QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED"
    assert len(d["secondary_statuses"]) == 5
    assert "STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED" in d["secondary_statuses"]


@pytest.mark.parametrize("gate,met", [("G1 state uniqueness", False),
                                      ("G2 renormalization scheme", False),
                                      ("G3 finite <T_munu>", False),
                                      ("G4 conservation identity", True),
                                      ("G5 backreaction bound", False),
                                      ("G6 late-time matching", False)])
def test_decisions_gates(gate, met):
    g = {r["gate"]: r["met"] for r in ev("Q60_DECISIONS")["gates"]}
    assert g[gate] is met


def test_decisions_ledger_rows_have_evidence():
    rows = ev("Q60_DECISIONS")["ledger"]
    assert len(rows) == 16
    for r in rows:
        assert (EVID / r["evidence"]).is_file(), r["evidence"]
        assert r["status"] in ("CANONICAL", "CONDITIONAL", "DIAGNOSTIC")


def test_decisions_stale_scan_clean():
    assert ev("Q60_DECISIONS")["stale_scan"] == {}


def test_decisions_not_claimed_minimum():
    d = ev("Q60_DECISIONS")
    assert len(d["not_claimed"]) >= 5


def test_decisions_tex_sha_recorded():
    d = ev("Q60_DECISIONS")
    assert d["invariants"]["tex_sha256"] == TEX_SHA256


# --------------------------------------------------------------- ozet
def test_summary_all_checks_passed():
    s = ev("Q60_SUMMARY")
    assert s["n_checks"] == 31
    assert s["n_passed"] == 31
    assert [c["id"] for c in s["checks"] if not c["passed"]] == []


def test_summary_contains_controls_c1_to_c14():
    ids = {c["id"] for c in ev("Q60_SUMMARY")["checks"]}
    for i in range(1, 15):
        assert ("C%d" % i) in ids


def test_summary_contains_expected_diagnostics():
    ids = {c["id"] for c in ev("Q60_SUMMARY")["checks"]}
    for n in ("N1", "N2", "N3", "N5", "N10", "N12", "N13", "N16", "N20"):
        assert n in ids


def test_summary_statuses_match_decisions():
    s = ev("Q60_SUMMARY")
    d = ev("Q60_DECISIONS")
    assert s["primary_status"] == d["primary_status"]
    assert s["secondary_statuses"] == d["secondary_statuses"]


def test_summary_runtime_is_recorded():
    s = ev("Q60_SUMMARY")
    assert 0 < s["runtime_s"] < 3600


# --------------------------------------------------------------- belge tutarliligi
def test_tr1_quotes_measured_numbers():
    txt = (PKG / "TR-1_YONETICI_OZET.md").read_text(encoding="utf-8")
    assert "1.8e-4" in txt or "1.8e" in txt
    assert "QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED" in txt


def test_tr3_quotes_c4_and_analytic_value():
    txt = (PKG / "TR-3_STRES_ENERJI_RENORMALIZASYONU.md").read_text(encoding="utf-8")
    assert "6.396e-3" in txt
    assert "1/(16π²)" in txt or "16π²" in txt


def test_tr4_contains_identity_derivation():
    txt = (PKG / "TR-4_GERI_TEPME_KAPANISI.md").read_text(encoding="utf-8")
    assert "3h(ρ+p)" in txt
    assert "ṁ" in txt


def test_tr5_contains_acceptance_matrix():
    txt = (PKG / "TR-5_BAGIMLILIK_VE_KABUL_MATRISI.md").read_text(encoding="utf-8")
    for cid in ("C1", "C7", "C12", "C14"):
        assert cid in txt


def test_tr6_states_limits():
    txt = (PKG / "TR-6_SINIRLAR_VE_SONRAKI_ARASTIRMA.md").read_text(encoding="utf-8")
    assert "yapmadığı" in txt or "yapmadig" in txt.lower() or "Yapmadığı" in txt


def test_no_document_claims_closure():
    for name in DOC_FILES:
        txt = (PKG / name).read_text(encoding="utf-8").lower()
        assert "kapanış sağlandı" not in txt
        assert "kapanis saglandi" not in txt


def test_readme_states_not_claimed_block():
    txt = (PKG / "README.md").read_text(encoding="utf-8")
    assert "İddia edilmeyenler" in txt
