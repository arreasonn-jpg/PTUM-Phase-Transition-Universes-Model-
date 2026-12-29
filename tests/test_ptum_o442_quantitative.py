"""O4.4.2 testleri — yalnızca yeni modülü (ptum_o442_quantitative) sınar.

Bu dosya:
  * ptum_task1_simulation, ptum_inflation_background ve ptum_o4* / O4.x paketlerinden hiçbir
    şey import etmez,
  * başka bir paketin JSON çıktısına bağımlı değildir (yalnızca bu paketin kendi çıktılarına),
  * 170 saniyelik tam boru hattını çalıştırmaz; yalnızca hızlı birimleri ve yazılmış JSON'ları sınar.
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
PKG = ROOT / "validation/v2.7.8_o442_quantitative_closure"
sys.path.insert(0, str(PKG / "code"))

import ptum_o442_quantitative as o442  # noqa: E402


# --------------------------------------------------------------------------- yardımcılar

def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------- 0. donmuş girdi ve kapsam

def test_sim_source_hash_is_the_pinned_value():
    assert o442.sha256_file(o442.SIM_FILE) == o442.SIM_SHA256


def test_prereg_hash_is_the_pinned_value():
    assert o442.sha256_file(o442.PREREG_FILE) == o442.PREREG_SHA256


def test_window_convention_is_twenty_mu_inverse():
    assert o442.T_WINDOW_MU_INVERSE == 20.0


def test_rho_norm_is_0_99():
    assert o442.RHO_NORM == 0.99


def test_phi_c_over_m_pl():
    assert o442.PHI_C / o442.M_PL == pytest.approx(0.9862280831209068, rel=1e-15)


def test_all_six_labels_are_declared_in_order():
    assert o442.LABELS == ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED",
                           "NUMERICALLY_REPRODUCED", "CONDITIONALLY_SUPPORTED",
                           "UNRESOLVED", "RETRACTED")


def _imported_modules(path: Path) -> list:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
    return names


def test_module_does_not_import_earlier_packages():
    forbidden = re.compile(r"ptum_o4(?!4\w*2)|ptum_task1_simulation|ptum_inflation_background"
                           r"|ptum_o441|ptum_o44_damped")
    for mod in _imported_modules(PKG / "code" / "ptum_o442_quantitative.py"):
        assert not forbidden.search(mod), f"yasak import: {mod}"


def test_module_does_not_import_ptum_o44_family_at_all():
    mods = _imported_modules(PKG / "code" / "ptum_o442_quantitative.py")
    assert not any(m.startswith("ptum_o") for m in mods), mods


def test_readonly_inputs_are_present_and_ten():
    files = sorted((PKG / "raw" / "readonly_input").glob("*.json"))
    assert len(files) == 10


def test_readonly_inputs_hashes_match_frozen_record():
    frozen = _json("O442_FROZEN_INPUTS.json")["readonly_inputs"]
    for key, rec in frozen.items():
        name = key.split("/")[-1]
        assert _sha(PKG / "raw" / "readonly_input" / name) == rec["sha256"], key


def test_invariance_confirms_sources_untouched():
    inv = _json("O442_INVARIANCE.json")
    assert inv["sim_unchanged"] is True
    assert inv["prereg_unchanged"] is True
    assert inv["readonly_inputs_match_frozen"] is True


# ------------------------------------------------------------------- 1. kaynak tanımları

def test_meff_sq_vanishes_exactly_at_phi_c():
    assert o442.meff_sq(o442.PHI_C, 1.0e13) == pytest.approx(0.0, abs=1e-300)


def test_meff_sq_sign_convention():
    assert o442.meff_sq(1.01 * o442.PHI_C, 1e13) > 0.0
    assert o442.meff_sq(0.99 * o442.PHI_C, 1e13) < 0.0


def test_veff_is_zero_at_origin_and_positive_elsewhere():
    assert o442.veff(0.0) == 0.0
    assert o442.veff(0.5 * o442.PHI_C) > 0.0


def test_dveff_matches_numerical_derivative():
    p = 0.7 * o442.PHI_C
    h = 1e-9 * o442.PHI_C
    num = (o442.veff(p + h) - o442.veff(p - h)) / (2 * h)
    assert o442.dveff(p) == pytest.approx(num, rel=1e-6)


def test_psi_min_and_depth_relation():
    m2 = -4.0e26
    lam = 0.1
    u = o442.psi_min_of(m2, lam)
    assert o442.psi_potential(u, m2, lam) == pytest.approx(-m2 * m2 / (4 * lam), rel=1e-12)


def test_depth_full_is_quartic_scale():
    assert o442.depth_full(1e13, 0.01) == pytest.approx(1e52 / 0.04)


# ----------------------------------------------------------------------------- 2. §2

def test_diagonal_closed_form_matches_general_weight_formula():
    H, m2, k0 = 0.31, -2.2, 1.4
    D = np.diag([k0, 1.0])
    assert float(o442.mu_weight(H, m2, D)) == pytest.approx(float(o442.mu_diag(H, m2, k0)),
                                                            rel=1e-12)


def test_spectral_abscissa_matches_eigenvalues_three_regimes():
    for H, m2 in ((0.25, -1.5), (0.25, 0.25), (0.25, 2.0), (1.0, 0.0), (2.0, 3.0)):
        A = np.array([[0.0, 1.0], [-m2, -3.0 * H]])
        expected = float(np.max(np.linalg.eigvals(A).real))
        assert float(o442.spectral_abscissa(H, m2)) == pytest.approx(expected, rel=1e-12)


def test_mu_never_below_spectral_abscissa_for_random_weights():
    rng = np.random.default_rng(7)
    H, m2 = 0.4, -0.9
    alpha = float(o442.spectral_abscissa(H, m2))
    for _ in range(200):
        D = np.array([[math.exp(rng.normal()), rng.normal()], [0.0, math.exp(rng.normal())]])
        if abs(np.linalg.det(D)) < 1e-10:
            continue
        assert float(o442.mu_weight(H, m2, D)) >= alpha - 1e-12


def test_eigenbasis_weight_achieves_alpha_in_all_regimes():
    for H, m2 in ((0.25, -1.5), (0.25, 0.25), (0.25, 2.0)):
        D = o442.eigenbasis_weight(H, m2)
        assert float(o442.mu_weight(H, m2, D)) == pytest.approx(
            float(o442.spectral_abscissa(H, m2)), abs=1e-10)


def test_diagonal_family_is_zero_for_positive_mass_but_alpha_is_negative():
    H, m2 = 0.25, 0.25
    assert float(o442.mu_diag(H, m2, math.sqrt(m2))) == pytest.approx(0.0, abs=1e-15)
    assert float(o442.spectral_abscissa(H, m2)) < 0.0


def test_diagonal_family_equals_gamma_for_negative_mass():
    H, m2 = 0.25, -1.5
    gamma = -1.5 * H + 0.5 * math.sqrt(9 * H * H + 4 * abs(m2))
    assert float(o442.mu_diag(H, m2, math.sqrt(abs(m2)))) == pytest.approx(gamma, rel=1e-14)


def test_minus_three_halves_H_is_correct_in_oscillatory_regime():
    H, m2 = 0.25, 2.0
    assert float(o442.spectral_abscissa(H, m2)) == pytest.approx(-1.5 * H, rel=1e-15)


def test_gronwall_json_labels_and_sets():
    gro = _json("O442_GRONWALL_SETS.json")
    assert set(gro["sets"]) == {"A_diagonal_constant", "B_all_constant_pd",
                                "C_time_varying", "D_ptum_trajectory"}
    for rec in gro["numeric_constant_coefficient"]:
        assert rec["random_weights_below_alpha"] == 0


def test_gronwall_json_eigenbasis_reproduces_alpha():
    gro = _json("O442_GRONWALL_SETS.json")
    for rec in gro["numeric_constant_coefficient"]:
        assert rec["setB_eigenbasis_minus_alpha"] == pytest.approx(0.0, abs=1e-9)


def test_set_C_log_norm_is_zero():
    sc = _json("O442_GRONWALL_SETS.json")["set_C_numeric"]
    assert sc["mu_max_abs"] == pytest.approx(0.0, abs=1e-12)
    assert sc["integral_mu_C"] == pytest.approx(0.0, abs=1e-12)


def test_set_D_cannot_reach_theoretical_floor():
    sd = _json("O442_GRONWALL_SETS.json")["ptum_set_D"]
    assert sd["setB_integral"] > sd["integral_alpha_floor"]
    assert sd["setB_minus_floor"] > 0.0
    assert sd["setB_integral"] < sd["setA_integral"]


def test_exact_growth_is_far_below_the_gronwall_bound():
    sd = _json("O442_GRONWALL_SETS.json")["ptum_set_D"]
    assert sd["exact_growth_from_fundamental_matrix"] < 0.5 * sd["integral_alpha_floor"]


# ----------------------------------------------------------------------------- 3. §3

def test_2525_factor_is_exactly_inverse_square_of_one_minus_rho_squared():
    alg = _json("O442_BACKREACTION.json")["algebra"]
    assert alg["equals_1_minus_rho2_inverse_squared"] is True
    assert alg["D_full_over_D_ref_numeric"] == pytest.approx((1 - 0.99 ** 2) ** -2, rel=1e-12)


def test_depth_ratio_uses_real_depths_not_a_mass_proxy():
    alg = _json("O442_BACKREACTION.json")["algebra"]
    assert "GERCEK bir derinlik oranidir" in alg["what_the_factor_is"]
    assert "degildir" in alg["what_it_is_not"]


def test_can_it_be_applied_to_beta_is_answered_in_conclusions():
    concl = _json("O442_BACKREACTION.json")["conclusions"]
    assert "CARPILMAZ" in concl["can_it_be_applied_to_beta"]


def test_row20_beta_ref_reproduces_o44_value():
    row20 = _json("O442_BACKREACTION.json")["row20"]
    assert row20["corrected_beta_at_reference_point"] == pytest.approx(0.5139, rel=1e-3)
    assert row20["corrected_beta_asymptotic"] == pytest.approx(1297.69, rel=1e-3)


def test_row20_is_invalid_at_seeding():
    row20 = _json("O442_BACKREACTION.json")["row20"]
    assert row20["corrected_beta_at_seed"] > 1.0
    assert row20["final_classification"] == "INVALID_BACKGROUND_SEED"
    assert row20["final_label"] == "NUMERICALLY_REPRODUCED"


def test_row20_depth_ratio_is_2525():
    row20 = _json("O442_BACKREACTION.json")["row20"]
    assert row20["depth_ratio"] == pytest.approx(2525.18875785964, rel=1e-11)
    assert row20["corrected_max_depth"] / row20["corrected_depth_at_reference_point"] == \
        pytest.approx(row20["depth_ratio"], rel=1e-12)


def test_combined_verdicts_reproduce_o441_counts():
    thr = _json("O442_BACKREACTION.json")["threshold"]
    assert thr["combined_reproduces_o441_counts"] is True
    assert sum(v for k, v in thr["combined_verdict_counts"].items() if k != "VALID") == 13
    assert thr["combined_verdict_counts"]["VALID"] == 8


def test_invalid_rows_split_into_two_distinct_mechanisms():
    thr = _json("O442_BACKREACTION.json")["threshold"]
    assert thr["combined_verdict_counts"]["INVALID_BACKGROUND_SEED_BELOW_FLOOR"] == 7
    assert thr["combined_verdict_counts"]["INVALID_BACKGROUND_SEED_ENERGY"] == 6


def test_backreaction_criterion_is_sufficient_not_necessary():
    thr = _json("O442_BACKREACTION.json")["threshold"]
    assert "YETERLI" in thr["why_condition"]


def test_beta_at_seed_equals_rho_psi_over_rho_phi_at_zero():
    bg = o442.background(1e58, 1e15, "rest", 1e-15, n=101)
    mu = math.sqrt(1e30 * (1 - 0.99 ** 2))
    psi0 = mu / 1.0
    U = o442.psi_potential(psi0, float(bg["m2"][0]), 1.0)
    rho_psi = 0.5 * (mu * psi0) ** 2 + U
    assert rho_psi / float(bg["rho"][0]) == pytest.approx(2.529, rel=0.05)


# ----------------------------------------------------------------------------- 4. §4

def test_psi_solution_is_linear_in_seed_amplitude():
    bg = o442.background(1e63, 1e13, "rest", 2e-13, n=801)
    a = o442.psi_solution(bg, 1.0, 1.0, steps=200)
    b = o442.psi_solution(bg, 2.0, 2.0, steps=200)
    assert np.allclose(b["psi"], 2.0 * a["psi"], rtol=1e-8, atol=0)
    assert np.allclose(b["psidot"], 2.0 * a["psidot"], rtol=1e-8, atol=0)


def test_q_diagnostics_splits_match_net():
    bg = o442.background(1e63, 1e13, "rest", 7.01e-13, n=801)
    mu = math.sqrt(1e26 * (1 - 0.99 ** 2))
    psi0 = mu / math.sqrt(0.01)
    sol = o442.psi_solution(bg, psi0, mu * psi0, steps=200)
    d = o442.q_diagnostics(bg, sol["psi"], sol["psidot"])
    assert d["I_Q_positive"] + d["I_Q_negative"] == pytest.approx(d["I_Q_net"], rel=1e-10)
    assert d["I_Q_absolute"] >= abs(d["I_Q_net"])
    assert d["R_Q"] == pytest.approx(d["I_Q_net"] / d["D_hubble"], rel=1e-12)


def test_energy_json_three_seeds_same_window():
    sm = _json("O442_ENERGY_TRANSFER.json")["same_window_resolution"]
    assert sm["R_Q_rest"] < 0.0 < sm["R_Q_slowroll"]
    assert sm["rest_vs_o44_agreement"] < 0.01
    assert sm["slowroll_vs_o441_agreement"] < 1e-5


def test_energy_json_o44_positive_fraction_reproduced():
    sm = _json("O442_ENERGY_TRANSFER.json")["same_window_resolution"]
    assert sm["o44_Q_positive_fraction_T_c"] == 0.0
    assert sm["o442_Q_positive_fraction_rest_T_c"] == 0.0
    assert sm["o442_Q_positive_fraction_rest_full"] == pytest.approx(
        sm["o44_Q_positive_fraction_full"], rel=1e-3)


def test_energy_convergence_is_tight():
    cv = _json("O442_ENERGY_TRANSFER.json")["convergence_rest_T_c"]
    vals = [c["R_Q"] for c in cv]
    assert max(vals) - min(vals) < 1e-5


def test_independent_quadrature_agrees_with_trapezoid():
    iq = _json("O442_ENERGY_TRANSFER.json")["independent_quadrature"]
    assert iq["agree"] is True
    assert iq["relative_difference_R_Q"] < 1e-6


def test_virial_formula_reproduces_synthetic_oscillator():
    v = _json("O442_ENERGY_TRANSFER.json")["virial"]
    assert v["max_deviation"] < 0.02
    assert v["label"] == "MATHEMATICALLY_PROVEN"


def test_virial_formula_is_inapplicable_when_omega2_negative():
    e = _json("O442_ENERGY_TRANSFER.json")
    for rec in e["by_init"].values():
        assert rec["omega2_over_H2_at_0"] < 0.0
        assert rec["periods_in_T_c"] == 0.0


def test_phi_dot_scan_changes_sign():
    scan = _json("O442_ENERGY_TRANSFER.json")["phi_dot_scan"]
    assert scan[0]["R_Q"] < 0.0
    assert scan[-1]["R_Q"] > 0.0
    assert scan[0]["a"] == 0.0 and scan[-1]["a"] == 1.0


def test_window_scan_shows_sign_changes():
    win = _json("O442_ENERGY_TRANSFER.json")["window_scan_rest"]
    signs = {np.sign(w["R_Q"]) for w in win}
    assert signs == {-1.0, 1.0}


def test_t_full_over_t_c_is_about_twenty():
    d = _json("O442_ENERGY_TRANSFER.json")["definitions"]
    assert d["window_T_full"] / d["window_T_c"] == pytest.approx(20.2, abs=0.1)


def test_energy_json_documents_endpoints_units_and_sign():
    d = _json("O442_ENERGY_TRANSFER.json")["definitions"]
    for key in ("Q", "D", "I_Q", "R_Q", "sign_convention", "normalisation", "sampling",
                "window_T_c", "window_T_full"):
        assert key in d


def test_linear_regime_is_documented_as_marginal():
    e = _json("O442_ENERGY_TRANSFER.json")
    for rec in e["by_init"].values():
        assert rec["quartic_over_quadratic_max_T_c"] > 1.0
        assert "lineer" in rec["linear_regime_marginal_note"]


# ----------------------------------------------------------------------------- 5. §5

def test_init_sensitivity_all_stable():
    s = _json("O442_INIT_SENSITIVITY.json")
    assert s["all_stable"] is True
    assert s["max_spread"] < 2.0


def test_attractor_seed_is_well_conditioned():
    st = o442.attractor_state(1.01 * o442.PHI_C, 1e63)
    assert st["epsilon_H"] == pytest.approx(1.0, abs=0.05)
    assert 0.3 < 0.5 * st["Phi_dot"] ** 2 / o442.veff(st["Phi"], 1e63) < 1.0


def test_rest_seed_has_zero_velocity():
    st = o442.init_state("rest", 1e63)
    assert st["Phi_dot"] == 0.0


def test_slowroll_seed_velocity_is_minus_vprime_over_3H():
    st = o442.init_state("slowroll", 1e63)
    H = math.sqrt(o442.veff(st["Phi"], 1e63) / (3 * o442.M_PL ** 2))
    assert st["Phi_dot"] == pytest.approx(-o442.dveff(st["Phi"], 1e63) / (3 * H), rel=1e-12)


# ------------------------------------------------------------------------ 6. iddialar

def test_claims_all_have_exactly_one_label():
    c = _json("O442_CLAIMS.json")
    for claim in c["claims"]:
        assert claim["label"] in o442.LABELS
    assert len(c["claims"]) == 16


def test_claim_label_counts_sum_to_sixteen():
    c = _json("O442_CLAIMS.json")
    assert sum(c["label_counts"].values()) == 16
    assert c["label_counts"]["UNRESOLVED"] == 0
    assert c["label_counts"]["RETRACTED"] == 1


def test_answers_cover_seven_questions():
    a = _json("O442_ANSWERS.json")["questions"]
    assert len(a) == 7
    for q in a.values():
        assert q["label"] in o442.LABELS
        assert q["answer"]


def test_answers_state_the_three_key_conclusions():
    a = _json("O442_ANSWERS.json")["questions"]
    assert "Set A" in a["1_which_set_is_zero"]["answer"]
    assert "2525.19" in a["3_does_2525_change_ratio"]["answer"]
    assert "ILK HIZI" in a["5_source_of_discrepancy"]["answer"].upper()


def test_o441_refinements_cover_four_items():
    c = _json("O442_CLAIMS.json")
    assert len(c["o441_refinements"]) == 4
    ids = [r["o441_id"] for r in c["o441_refinements"]]
    assert any("O441-6" in i for i in ids)
    assert any("O441-7" in i for i in ids)


def test_gate_statuses_unchanged_in_claims_doc():
    g = _json("O442_CLAIMS.json")["gate_status_unchanged"]
    assert g == {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                 "Gate 9": "NOT MET"}


def test_main_declares_no_physical_validation():
    m = _json("O442_MAIN.json")
    assert m["no_physical_validation"] is True
    assert m["no_new_physics"] is True
    assert m["stage5_closed"] is True
    assert m["p01"] == "NOT STARTED"


# ------------------------------------------------------------------------ 7. manifesto

def test_manifest_lists_every_package_file_except_itself():
    man = _json("SHA256_MANIFEST_O442.json")
    listed = {rec["path"] for rec in man["files"]}
    on_disk = {str(p.relative_to(ROOT)) for p in PKG.rglob("*")
               if p.is_file() and "__pycache__" not in str(p)
               and p.name != "SHA256_MANIFEST_O442.json"}
    assert listed == on_disk, sorted(on_disk ^ listed)


def test_manifest_hashes_are_correct():
    man = _json("SHA256_MANIFEST_O442.json")
    for rec in man["files"]:
        assert _sha(ROOT / rec["path"]) == rec["sha256"], rec["path"]


def test_all_json_outputs_have_schema_and_timestamp():
    for path in sorted(PKG.glob("O442_*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert "schema" in doc, path.name
        assert doc["schema"].startswith("o442."), path.name
        assert "generated_utc" in doc, path.name


def test_expected_json_files_exist():
    names = {p.name for p in PKG.glob("O442_*.json")}
    for expected in ("O442_FROZEN_INPUTS.json", "O442_GRONWALL_SETS.json",
                     "O442_BACKREACTION.json", "O442_ENERGY_TRANSFER.json",
                     "O442_INIT_SENSITIVITY.json", "O442_CLAIMS.json", "O442_ANSWERS.json",
                     "O442_INVARIANCE.json", "O442_MAIN.json"):
        assert expected in names, expected


def test_all_reports_are_present():
    for md in ("RAPOR_O442_KANTITATIF_KAPANIS.md", "GRONWALL_OPTIMIZASYON_O442.md",
               "GERI_TEPKI_2525_O442.md", "SATIR20_GERI_TEPKI_O442.md",
               "ENERJI_AKTARIMI_RAW_O442.md", "UYUSMAZLIK_ANALIZI_O442.md",
               "VARSAYIMLAR_VE_GECERLILIK_O442.md", "KARAR_TABLOSU_O442.md"):
        assert (PKG / md).is_file(), md
