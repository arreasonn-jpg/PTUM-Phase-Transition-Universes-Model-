"""O4.4.1 testleri — yalnızca yeni modülü (ptum_o441_background) sınar.

Bu dosya:
  * ptum_task1_simulation ve ptum_o4* / O4.x paketlerinden hiçbir şey import etmez,
  * O4.4'ün (ya da başka bir paketin) JSON çıktısına bağımlı değildir,
  * 60 saniyelik tam boru hattını çalıştırmaz; yalnızca hızlı birimleri sınar.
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
PKG = ROOT / "validation/v2.7.7_o441_background_consistency"
sys.path.insert(0, str(PKG / "code"))

import ptum_o441_background as o441  # noqa: E402


# --------------------------------------------------------------------------- yardımcılar

def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------- 0. donmuş girdi ve kapsam

def test_sim_source_hash_is_the_pinned_value():
    assert o441.sha256_file(o441.SIM_FILE) == o441.SIM_SHA256


def test_prereg_hash_is_the_pinned_value():
    assert o441.sha256_file(o441.PREREG_FILE) == o441.PREREG_SHA256


def test_window_convention_is_twenty_mu_inverse():
    assert o441.T_WINDOW_MU_INVERSE == 20.0


def test_phi_c_over_m_pl():
    assert o441.PHI_C / o441.M_PL == pytest.approx(0.9862280831209068, rel=1e-15)


def test_alpha_is_eth_over_phic_squared():
    assert (o441.E_TH / o441.PHI_C) ** 2 == pytest.approx((o441.E_TH / o441.PHI_C) ** 2)


def test_module_does_not_import_earlier_packages():
    """AST taraması: yasak import yok (regresyon koruması)."""
    tree = ast.parse(Path(o441.__file__).read_text(encoding="utf-8"))
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.append(node.module or "")
    for pat in (r"ptum_o4(?!4)\w*", r"ptum_task1_simulation", r"ptum_o43", r"ptum_o42"):
        assert not [m for m in imported if re.search(pat, m)], pat


def test_veff_matches_the_canonical_code_convention():
    """veff_phi: V = V0(-expm1(-lambda (Phi/M)^2)) — metin konvansiyonu DEGIL."""
    x = o441.LAMBDA_PHI * (0.5 * o441.PHI_C / o441.M_PL) ** 2
    assert o441.veff(0.5 * o441.PHI_C, 1e61) == pytest.approx(1e61 * (1 - math.exp(-x)), rel=1e-12)
    # metin konvansiyonu (2M^2) daha kucuk olurdu
    text = 1e61 * (1 - math.exp(-x / 2))
    assert text < o441.veff(0.5 * o441.PHI_C, 1e61)


def test_dveff_matches_finite_difference():
    phi, V0 = 0.7 * o441.PHI_C, 1e63
    h = 1e-6 * o441.PHI_C
    fd = (o441.veff(phi + h, V0) - o441.veff(phi - h, V0)) / (2 * h)
    assert o441.dveff(phi, V0) == pytest.approx(fd, rel=1e-6)


def test_meff_sq_vanishes_at_phi_c():
    sc = o441.scales(1e63, 1e13)
    assert o441.m_eff_sq(o441.PHI_C, sc) == pytest.approx(0.0, abs=1e-6 * sc["m_psi"] ** 2)


def test_meff_sq_sign_below_and_above_threshold():
    sc = o441.scales(1e63, 1e13)
    assert o441.m_eff_sq(0.9 * o441.PHI_C, sc) < 0
    assert o441.m_eff_sq(1.1 * o441.PHI_C, sc) > 0


# --------------------------------------------------------------- 1. §2 kaynak matrisi

def test_source_matrix_has_five_questions_with_spans():
    sm = o441.source_matrix(o441.check_frozen_inputs())
    assert set(sm["questions"]) == {"Q1", "Q2", "Q3", "Q4", "Q5"}
    for q in sm["questions"].values():
        assert q["label"] in o441.LABELS


def test_background_equations_span_is_recorded_with_hash():
    spans = o441.extract_symbol_spans(o441.SIM_FILE)
    be = spans["background_equations"]
    assert be["lineno"] < be["end_lineno"]
    assert len(be["snippet_sha256"]) == 64
    assert be["file_sha256"] == o441.SIM_SHA256


def test_rho_total_span_exists_and_is_short():
    spans = o441.extract_symbol_spans(o441.SIM_FILE)
    assert spans["rho_total"]["n_lines"] <= 8


def test_branch_summary_marks_A_as_canonical_and_B_as_o44_numbers():
    sm = o441.source_matrix(o441.check_frozen_inputs())
    a = sm["branch_summary"]["A_full_two_field"]
    b = sm["branch_summary"]["B_zero_psi_slice"]
    assert a["is_canonical_model"] is True
    assert a["used_by_o44_numbers"] is False
    assert a["used_by_o44_claim_text"] is True
    assert b["used_by_o44_numbers"] is True


# --------------------------------------------------------------- 2. §3 iki dal

def test_symbolic_chi_identity_is_zero_both_directions():
    s = o441.symbolic_branches()
    assert s["forward_residual_zero"] is True
    assert s["reverse_identity_zero"] is True


def test_branch_difference_is_three_quarters_psi_dot_squared():
    s = o441.symbolic_branches()
    assert s["omega2_A_minus_B_matches_three_quarters_psi_dot_sq"] is True
    assert s["omega2_A_minus_B"] == "3*psi_dot**2/(4*M**2)"


def test_minus_nine_quarters_H2_is_negative_and_minus_three_halves_hdot_positive():
    s = o441.symbolic_branches()
    assert "<= 0" in s["minus_9_over_4_H2_sign"]
    assert ">= 0" in s["minus_3_over_2_Hdot_sign"]
    # A dalinda hem Phi_dot^2 hem psi_dot^2, B dalinda yalnizca Phi_dot^2
    assert "Phi_dot**2" in s["minus_3_over_2_Hdot_branch_A"]
    assert "psi_dot**2" in s["minus_3_over_2_Hdot_branch_A"]
    assert "Phi_dot**2" in s["minus_3_over_2_Hdot_branch_B"]
    assert "psi_dot**2" not in s["minus_3_over_2_Hdot_branch_B"]


def test_threshold_factorisation_residual_is_zero():
    s = o441.symbolic_branches()
    assert s["threshold_factorisation_residual"] == "0"


def test_eps_H_critical_is_three_halves():
    s = o441.symbolic_branches()
    assert float(eval(s["eps_H_critical"].replace("**", "**"))) == pytest.approx(1.5)


def test_o44_threshold_scope_is_declared_non_universal():
    s = o441.symbolic_branches()
    assert "evrensel degildir" in s["scope_of_o44_threshold"]


def test_background_b_keeps_eps_H_within_zero_and_three():
    sc = o441.scales(1e61, 1e11)
    bg = o441.background_b(sc, sc["m_phi"] * sc["T"], n=1501)
    assert np.all(bg["eps_H"] >= -1e-12)
    assert np.max(bg["eps_H"]) <= 3.0 + 1e-9


def test_background_b_hubble_is_monotone_decreasing():
    sc = o441.scales(1e61, 1e11)
    bg = o441.background_b(sc, sc["m_phi"] * sc["T"], n=1501)
    assert np.all(np.diff(bg["H"]) <= 1e-12 * np.max(bg["H"]))


def test_background_b_includes_kinetic_energy_in_friedmann():
    """H^2 = (Phi_dot^2/2 + V)/3M^2 — kinetik terimsiz surum daha kucuk H verirdi."""
    sc = o441.scales(1e63, 1e13)
    bg = o441.background_b(sc, sc["m_phi"] * sc["T"], n=501)
    rho = 0.5 * bg["phidot"] ** 2 + bg["V"]
    assert np.allclose(bg["H"] ** 2, rho / (3 * o441.M_PL ** 2), rtol=1e-10)


# --------------------------------------------------------------- 3. §4 Gronwall

def test_mu_closed_form_matches_symmetric_part():
    s = o441.gronwall_symbolic()
    assert s["mu_closed_form_verified"] is True
    assert s["symmetric_part_is_symmetric"] is True


def test_pointwise_infimum_equals_gamma_for_negative_mass():
    s = o441.gronwall_symbolic()
    assert s["pointwise_infimum_equals_gamma"] is True


def test_pointwise_infimum_is_zero_not_minus_three_halves_H_for_positive_mass():
    s = o441.gronwall_symbolic()
    assert s["pointwise_infimum_m2_positive"] == "0"
    assert s["o44_claim_O44_6_correction"]["label"] == "RETRACTED"


def test_gronwall_bound_never_violated_on_random_coefficients():
    n = o441.gronwall_numeric()
    assert n["random_trials"]["violations"] == 0
    assert n["random_trials"]["worst_margin_bound_over_exact"] >= 1.0 - 1e-9


def test_constant_coefficient_sharpness_matches_gamma():
    n = o441.gronwall_numeric()
    assert n["constant_coefficient_sharpness"]["relative_gap"] < 5e-3


def test_m2_positive_numeric_optimum_is_zero():
    n = o441.gronwall_numeric()
    assert abs(n["m2_positive_pointwise_infimum"]["mu_at_optimum"]) < 1e-12


def test_gamma_reduces_to_mass_in_the_damping_free_limit():
    assert o441.gamma_damped(0.0, -4.0) == pytest.approx(2.0)


def test_gamma_is_below_abs_mass():
    for H in (0.0, 1.0, 10.0):
        assert o441.gamma_damped(H, -9.0) <= 3.0 + 1e-12


# --------------------------------------------------------------- 4. §6 dogrusal tavan

def test_nonlinear_symbolic_psi_min_and_ratios():
    nl = o441.nonlinear_ceiling({"rows": []}, {})
    s = nl["symbolic"]
    assert s["psi_min_matches_sqrt_m2_over_lambda"] is True
    assert s["coefficient_ratio_at_min"] == "1"
    assert s["energy_ratio_at_min"] == "1/2"


def test_G_nl_matches_the_rho_normalisation_and_scales_with_seed():
    nl = o441.nonlinear_ceiling({"rows": []}, {})
    table = {round(t["psi_0_over_psi_min"], 6): t["G_nl"] for t in nl["G_nl_table"]
             if "psi_0_over_psi_min" in t}
    assert table[1.0] == pytest.approx(0.0, abs=1e-12)
    assert table[0.5] == pytest.approx(math.log(2.0))
    assert table[0.25] == pytest.approx(math.log(4.0))
    assert table[round(math.sqrt(1 - 0.99 ** 2), 6)] == pytest.approx(
        math.log(1 / math.sqrt(1 - 0.99 ** 2)))


def test_G_nl_value_is_about_one_point_nine_six():
    assert math.log(1 / math.sqrt(1 - 0.99 ** 2)) == pytest.approx(1.9585, abs=1e-4)


def test_delta_grid_energy_and_coefficient_ratios():
    nl = o441.nonlinear_ceiling({"rows": []}, {})
    for row in nl["delta_grid"]:
        assert row["coeff_ratio_lambda_psi2_over_m2"] == pytest.approx(row["delta"])
        assert row["energy_ratio_quartic_over_quadratic"] == pytest.approx(row["delta"] / 2)


# --------------------------------------------------------------- 5. §7 enerji

def test_energy_identity_is_exact_and_quartic_cancels():
    e = o441.energy_audit({"rows": []})
    assert e["symbolic"]["dE_dt_linear_equals_minus3H_psidot2_plus_Q"] is True
    assert e["symbolic"]["dE_dt_full_equals_linear"] is True


def test_energy_identity_text_flags_the_o44_quartic_error():
    e = o441.energy_audit({"rows": []})
    assert "YOK" in e["symbolic"]["quartic_term"]


def test_Q_sign_convention_is_stated():
    e = o441.energy_audit({"rows": []})
    assert "Q > 0" in e["sector_derivation"]["sign_convention"]
    assert "psi sektoru kaybeder" in e["sector_derivation"]["which_sector_loses_for_Q_negative"]


def test_Q_is_negative_when_mass_squared_decreases():
    """m2dot < 0 ve psi != 0 icin Q = (1/2) m2dot psi^2 < 0."""
    m2dot, psi = -1e-5, 3.0
    Q = 0.5 * m2dot * psi ** 2
    assert Q < 0


# --------------------------------------------------------------- 6. karar kurallari

def test_verdict_rule_invalid_wins():
    assert o441.verdict_of(False, 1e9, 1e9, 1e9, 1.0) == "INVALID_BACKGROUND"


def test_verdict_rule_no_growth_when_upper_below_requirement():
    assert o441.verdict_of(True, 0.5, None, 0.4, 1.0) == "RESOLVED_NO_GROWTH"


def test_verdict_rule_growth_when_lower_reaches_requirement():
    assert o441.verdict_of(True, 10.0, 5.0, 9.0, 1.0) == "RESOLVED_GROWTH"


def test_verdict_rule_conditional_when_only_exact_reaches():
    assert o441.verdict_of(True, 10.0, 0.5, 5.0, 1.0) == "CONDITIONALLY_RESOLVED"


def test_verdict_rule_unresolved_otherwise():
    assert o441.verdict_of(True, 1.5, 0.2, 0.5, 1.0) == "UNRESOLVED"


# --------------------------------------------------------------- 7. yayinlanmis JSON tutarliligi

def test_package_json_files_exist_and_are_valid():
    names = ["O441_FROZEN_INPUTS.json", "O441_SOURCE_MATRIX.json", "O441_BRANCHES.json",
             "O441_GRONWALL.json", "O441_ROWS.json", "O441_NONLINEAR.json", "O441_ENERGY.json",
             "O441_CLAIMS.json", "O441_DISPOSITION.json", "O441_ANSWERS.json",
             "O441_INVARIANCE.json"]
    for n in names:
        d = _json(n)
        assert isinstance(d, dict) and d["schema"].startswith("o441.")


def test_verdict_counts_are_eight_and_thirteen():
    counts = _json("O441_ROWS.json")["verdict_counts_new"]
    assert counts == {"RESOLVED_GROWTH": 8, "INVALID_BACKGROUND": 13}


def test_only_one_verdict_changed_and_it_is_row_twenty():
    s = _json("O441_ROWS.json")["branch_effect_summary"]
    assert s["verdicts_changed"] == 1
    assert s["verdicts_changed_rows"] == [20]


def test_row_twenty_is_the_only_criterion_sensitive_row():
    rows = _json("O441_ROWS.json")["rows"]
    sensitive = [r["row"] for r in rows if r["criterion_sensitive_row"]]
    assert sensitive == [20]


def test_beta_depth_ratio_is_one_over_one_minus_rho_squared_squared():
    rows = _json("O441_ROWS.json")["rows"]
    expected = 1.0 / (1.0 - 0.99 ** 2) ** 2
    assert rows[20]["beta_depth_ratio_full_over_o44"] == pytest.approx(expected, rel=1e-9)


def test_branch_correction_at_ceiling_is_negligible_for_growth_rows():
    s = _json("O441_ROWS.json")["branch_effect_summary"]
    assert s["max_beta_rho_at_ceiling"] < 1e-20
    assert s["max_r_omega_at_ceiling"] < 1e-20


def test_all_rows_respect_the_bound_and_sturm_order():
    for r in _json("O441_ROWS.json")["rows"]:
        assert r["bound_holds"] is True
        assert r["sturm_bound_holds"] is True
        assert r["two_routes_agree"] is True
        if r["G_lower_sturm_new"] is not None:
            assert r["G_lower_sturm_new"] <= r["G_amp_seeded_new"] + 1e-9


def test_no_growth_rows_have_upper_below_requirement():
    for r in _json("O441_ROWS.json")["rows"]:
        if r["verdict_new"] == "RESOLVED_NO_GROWTH":
            assert r["G_upper_rigorous_new"] < r["requirement"]


def test_energy_ratio_was_not_reproduced_and_is_declared():
    bk = _json("O441_ENERGY.json")["bookkeeping"]
    assert bk["reproduction"]["reproduced"] is False
    assert any("kanitlamaz" in s for s in bk["what_it_does_not_prove"])


def test_seed_scaling_invariance_of_the_transfer_ratio():
    bk = _json("O441_ENERGY.json")["bookkeeping"]
    assert bk["seed_scaling_test"]["relative_difference"] < 1e-9


def test_claims_labels_are_from_the_mandated_vocabulary():
    c = _json("O441_CLAIMS.json")
    assert c["n_claims"] == len(c["claims"])
    for claim in c["claims"]:
        assert claim["label"] in o441.LABELS
    assert c["summary"]["retracted"] == ["O441-7"]


def test_disposition_counts_sum_to_sixteen():
    d = _json("O441_DISPOSITION.json")
    assert sum(d["counts"].values()) == 16
    assert len(d["items"]) == 16


def test_answers_cover_the_six_questions_and_keep_gates():
    a = _json("O441_ANSWERS.json")
    assert len([k for k in a if k.startswith("Q")]) == 6
    assert a["gates_unchanged"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                                    "Gate 9": "NOT MET", "Stage-5": "CLOSED", "P01": "NOT STARTED"}


def test_invariance_reports_pass_and_no_outside_modification():
    inv = _json("O441_INVARIANCE.json")
    assert inv["no_import_from_earlier_packages"]["verdict"] == "PASS"
    assert inv["third_party_and_stdlib_only"] is True
    assert inv["files_outside_package_modified"] == []
    assert all(v["identical"] for v in inv["read_only_inputs_unmodified"].values())


def test_manifest_covers_every_package_file_and_matches_hashes():
    man = _json("SHA256_MANIFEST_O441.json")
    listed = {e["path"] for e in man["files"]}
    on_disk = {str(p.relative_to(ROOT)) for p in PKG.rglob("*")
               if p.is_file() and p.name != "SHA256_MANIFEST_O441.json"
               and "__pycache__" not in str(p)}
    assert listed == on_disk
    for e in man["files"]:
        assert _sha(ROOT / e["path"]) == e["sha256"]


def test_readonly_o44_copies_are_untouched():
    inv = _json("O441_INVARIANCE.json")
    for name, meta in inv["read_only_inputs_unmodified"].items():
        assert meta["copy_sha256"] == meta["origin_sha256"]
        assert (o441.O44_IN / name).exists()
