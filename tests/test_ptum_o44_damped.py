"""O4.4 testleri — yalnızca yeni modülü (ptum_o44_damped) sınar.

Bu dosya:
  * ptum_task1_simulation, ptum_o4*, O4.x paketlerinden hiçbir şey import etmez,
  * eski (dondurulmuş) test sayılarına bağımlı değildir,
  * 4 dakikalık tam boru hattını çalıştırmaz; yalnızca hızlı, tekrarlanabilir birimleri sınar.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.6_o44_damped_nonautonomous_audit"
sys.path.insert(0, str(PKG / "code"))

import ptum_o44_damped as o44  # noqa: E402


# --------------------------------------------------------------------- yardımcılar

def _manifest() -> dict:
    return json.loads((PKG / "SHA256_MANIFEST_O44.json").read_text())


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _const_traj(H: float, m2: float, T: float, n: int = 2001) -> dict:
    t = np.linspace(0.0, T, n)
    return {"t": t, "H": np.full(n, H), "m2": np.full(n, m2), "Hdot": np.zeros(n),
            "m_Phi": math.sqrt(abs(m2))}


# --------------------------------------------------------------------- 0. girdiler

def test_prereg_sha_matches_the_frozen_value():
    assert o44.frozen_inputs()["prereg_sha256"] == (
        "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d")


def test_threshold_block_sha_is_recorded():
    assert len(o44.frozen_inputs()["threshold_block_sha256"]) == 64


def test_grid_ladders_have_the_preregistered_lengths():
    inp = o44.frozen_inputs()
    assert len(inp["V0"]) == 5 and len(inp["m_psi"]) == 3 and len(inp["lambda_psi"]) == 3
    assert inp["lambda_psi"] == [0.01, 0.1, 1.0]


def test_window_convention_is_twenty_mu_inverse():
    assert o44.frozen_inputs()["t_max_over_mu_inverse"] == 20.0


def test_alpha_is_not_lambda_phi():
    """alpha = (E_th/Phi_c)^2 = 1.73e-5 but lambda_phi = 0.02: two different couplings."""
    inp = o44.frozen_inputs()
    alpha = (inp["E_th"] / inp["Phi_c"]) ** 2
    assert abs(alpha - 1.734e-5) / 1.734e-5 < 1e-2
    assert inp["lambda_phi"] == pytest.approx(0.02)


def test_phi_c_over_m_pl():
    inp = o44.frozen_inputs()
    assert inp["Phi_c"] / inp["M_Pl"] == pytest.approx(0.986228, abs=1e-5)


# --------------------------------------------------------------------- 1. model

def test_meff_sq_sign_at_the_two_endpoints():
    inp = o44.frozen_inputs()
    assert o44.meff_sq(inp["Phi_c"], 1e13, inp) == pytest.approx(0.0, abs=1e-6)
    assert o44.meff_sq(0.0, 1e13, inp) == pytest.approx(-1e26, rel=1e-12)
    assert o44.meff_sq(2.0 * inp["Phi_c"], 1e13, inp) > 0.0


def test_potential_derivative_matches_finite_difference():
    inp = o44.frozen_inputs()
    for phi in (0.3, 1.0, 1.7):
        x = phi * inp["Phi_c"]
        h = 1e-6 * inp["Phi_c"]
        num = (o44.potential(x + h, 1e58, inp) - o44.potential(x - h, 1e58, inp)) / (2 * h)
        assert o44.d_potential(x, 1e58, inp) == pytest.approx(num, rel=1e-5)


def test_text_convention_is_smaller_by_the_documented_ratio():
    inp = o44.frozen_inputs()
    assert o44.potential(inp["Phi_c"], 1e58, inp, "text") < o44.potential(inp["Phi_c"], 1e58, inp, "code")


def test_hubble_at_the_threshold():
    inp = o44.frozen_inputs()
    assert o44.hubble_of(inp["Phi_c"], 0.0, 1e58, inp) == pytest.approx(3.29097e9, rel=1e-5)


def test_hdot_is_never_positive():
    inp = o44.frozen_inputs()
    assert o44.hdot_of(1.0e18, inp) < 0.0
    assert o44.hdot_of(0.0, inp) == 0.0


# --------------------------------------------------------------------- 2. sembolik A

def test_damping_removal_identity_both_directions():
    out = o44.symbolic_damping_removal()
    assert out["forward_identity_holds"] is True
    assert out["reverse_identity_holds"] is True


def test_omega2_contains_the_three_terms():
    out = o44.symbolic_damping_removal()
    assert "m2(t)" in out["omega2"]
    assert "9*H(t)**2/4" in out["omega2"].replace("**2", "**2")
    assert "Derivative(H(t), t)" in out["omega2"]


def test_omega2_einstein_form_is_positive_in_the_kinetic_terms():
    out = o44.symbolic_damping_removal()
    e = out["omega2_einstein"]
    assert "Phi_dot**2" in e and "psi_dot**2" in e


def test_sign_table_covers_the_three_contributions():
    table = o44.symbolic_damping_removal()["sign_table"]
    assert len(table) == 3


def test_energy_identity_and_indefiniteness():
    out = o44.symbolic_energy_evolution()
    assert out["linear"].startswith("-3H psi_dot^2")
    assert "lam_psi psi^3 psi_dot" in out["with_quartic"]
    assert out["positive_definite"] is False
    assert "indefinite" in out["definiteness_counterexample"]


def test_log_norm_optimum_equals_gamma_and_stable_branch_is_zero():
    out = o44.symbolic_log_norm()
    assert out["optimum_equals_gamma_for_m2_negative"] is True
    assert out["stable_branch_gives_zero"] is True
    assert "int mu dt" in out["bound"]


def test_wronskian_identity():
    out = o44.symbolic_wronskian()
    assert out["identity_holds"] is True
    assert "H(t)" in out["wronskian_derivative"]


def test_numeric_damping_removal_on_two_analytic_backgrounds():
    out = o44.damping_removal_numeric(o44.frozen_inputs())
    assert out["all_ok"] is True
    assert len(out["cases"]) == 2
    for case in out["cases"]:
        assert case["max_relative_difference"] < 1e-8


# --------------------------------------------------------------------- 3. hız fonksiyonları

def test_rate_is_zero_on_the_stable_branch():
    assert o44.gamma_damped(1.0, 4.0) == 0.0
    assert o44.gamma_damped(1.0, 0.0) == 0.0


def test_rate_matches_the_closed_form():
    H, m2 = 1.0, -4.0
    closed = 0.5 * (-3.0 * H + math.sqrt(9.0 * H * H - 4.0 * m2))
    assert o44.gamma_damped(H, m2) == pytest.approx(closed, rel=1e-12)


def test_rate_is_monotone_decreasing_in_hubble():
    values = [o44.gamma_damped(H, -1.0) for H in (0.0, 0.1, 1.0, 10.0, 100.0)]
    assert all(values[i] < values[i - 1] for i in range(1, len(values)))
    assert values[-1] > 0.0


def test_rate_limits():
    assert o44.gamma_damped(0.0, -2.25) == pytest.approx(1.5, rel=1e-12)
    overdamped = o44.gamma_damped(1e6, -1.0)
    assert overdamped == pytest.approx(1.0 / (3e6), rel=1e-6)


def test_log_norm_at_the_optimum_k0_equals_gamma():
    for H in (0.0, 0.5, 3.0):
        for m2 in (-0.25, -4.0):
            k0 = math.sqrt(-m2)
            assert o44.log_norm_mu(H, m2, k0) == pytest.approx(o44.gamma_damped(H, m2), rel=1e-12)


def test_log_norm_zero_on_the_stable_branch():
    k0 = math.sqrt(4.0)
    assert o44.log_norm_mu(0.7, 4.0, k0) == pytest.approx(0.0, abs=1e-12)


def test_log_norm_discrete_minimum_converges_from_above():
    H, m2, T = 0.4, -1.3, 2.0
    tr = _const_traj(H, m2, T)
    values = [o44.growth_bounds(tr, n)["G_upper_rigorous"] for n in (21, 41, 81)]
    analytic = o44.gamma_damped(H, m2) * T
    assert values[0] >= values[1] >= values[2] >= analytic - 1e-12
    assert abs(values[2] - analytic) / analytic < 1e-3


def test_omega2_chi_assembly():
    H, hdot, m2 = 2.0, -3.0, -5.0
    assert o44.omega2_chi(H, hdot, m2) == pytest.approx(m2 - 1.5 * hdot - 2.25 * H * H, rel=1e-15)
    # the Hubble-squared term always lowers the frequency, the Hubble-slowdown term always raises it
    assert o44.omega2_chi(H, 0.0, 0.0) < o44.omega2_chi(0.0, 0.0, 0.0)
    assert o44.omega2_chi(0.0, -1.0, 0.0) > o44.omega2_chi(0.0, 0.0, 0.0)


# --------------------------------------------------------------------- 4. sabit katsayı çözümü

@pytest.mark.parametrize("H,m2", [(3.0, 4.0), (3.0, 1.0), (1.0, -4.0), (0.0, -4.0)])
def test_analytic_solution_is_reproduced_by_the_integrator(H, m2):
    ts, num, _ = o44._numeric_constant(H, m2, 1.0, 0.0, 2.0, 801)
    ana = o44.analytic_constant(H, m2, 1.0, 0.0, ts)
    assert np.max(np.abs(num - ana) / np.maximum(np.abs(ana), 1e-300)) < 1e-9


def test_analytic_unstable_branch_grows_at_gamma():
    H, m2, T = 1.0, -4.0, 3.0
    ana = o44.analytic_constant(H, m2, 1.0, 0.0, [T])
    assert math.log(float(ana[0])) < o44.gamma_damped(H, m2) * T + 1e-9


def test_synthetic_constant_systems_pass():
    for H, m2 in ((3.0, 4.0), (1.0, -4.0)):
        out = o44.synthetic_constant(H, m2, 2.0, "unit")
        assert out["ok"] is True and out["bound_not_violated"] is True
        assert out["note"].startswith("synthetic")


# --------------------------------------------------------------------- 5. temel matris

def test_fundamental_matrix_two_routes_and_bound():
    H, m2, T = 1.0, -4.0, 2.0
    tr = _const_traj(H, m2, T)
    gb = o44.growth_bounds(tr)
    fm = o44.fundamental_matrix(tr, k0_bound=math.sqrt(-m2))
    assert fm["agree"] is True
    assert fm["G_state_norm_W"] == pytest.approx(o44.gamma_damped(H, m2) * T, rel=1e-6)
    assert fm["G_state_norm_W"] <= gb["G_upper_rigorous"] + 1e-9
    assert fm["G_amp_seed_psi0"] <= fm["G_state_norm_W"] + 1e-9


def test_fundamental_matrix_stable_branch_does_not_grow():
    tr = _const_traj(3.0, 4.0, 1.0)
    fm = o44.fundamental_matrix(tr, k0_bound=2.0)
    assert fm["G_state_norm_W"] <= 1e-9


def test_seed_note_is_present():
    tr = _const_traj(1.0, -4.0, 0.5)
    assert "seed" in o44.fundamental_matrix(tr)["seed_note"]


# --------------------------------------------------------------------- 6. kapı nicelikleri

def test_gate_quantities_definitions():
    inp = o44.frozen_inputs()
    g = o44.gate_quantities(inp, 1e58, 1e13, 0.01)
    mu = math.sqrt(1e26 * (1.0 - 0.99 ** 2))
    assert g["mu_scale"] == pytest.approx(mu, rel=1e-12)
    assert g["window"] == pytest.approx(20.0 / mu, rel=1e-12)
    assert g["psi_0"] == pytest.approx(math.sqrt(1e26 * (1.0 - 0.99 ** 2) / 0.01), rel=1e-12)
    assert g["requirement"] == pytest.approx(math.log(g["psi_0"] / g["quantum_floor"]), rel=1e-12)


def test_gate_requirement_is_minus_infinity_when_the_seed_is_below_the_floor():
    inp = o44.frozen_inputs()
    assert o44.gate_quantities(inp, 1e64, 1e11, 1.0)["requirement"] == float("-inf")


def test_waterfall_threshold_is_window_independent():
    inp = o44.frozen_inputs()
    values = {o44.gate_quantities(inp, V0, m, lam)["requirement_to_nonlinear_minimum"]
              for V0 in (1e55, 1e61, 1e64) for m in (1e11, 1e15) for lam in (0.01, 1.0)}
    assert len(values) == 1
    assert values.pop() == pytest.approx(math.log(1.0 / math.sqrt(1.0 - 0.99 ** 2)), rel=1e-12)


def test_gate_requirement_decreases_with_lambda():
    inp = o44.frozen_inputs()
    reqs = [o44.gate_quantities(inp, 1e58, 1e13, lam)["requirement"] for lam in (0.01, 0.1, 1.0)]
    assert reqs[0] > reqs[1] > reqs[2]


def test_criterion_assessment_finds_no_rejectable_row():
    out = o44.criterion_assessment(o44.frozen_inputs())
    assert out["n_rows_total"] == 45
    assert out["n_valid"] == 38 and out["n_invalid"] == 7
    assert out["n_gate_says_insufficient"] == 0
    assert out["max_requirement"] < 20.0 < out["G_available_undamped_min"]


# --------------------------------------------------------------------- 7. sentetik kontroller

def test_damping_suppression_scan_is_monotone():
    out = o44.synthetic_negative_mass_scan([0.0, 0.5, 2.0, 20.0], 1.0, 1.0)
    assert out["monotone_suppression_with_H"] is True
    assert all(r["bound_not_violated"] for r in out["rows"])


def test_periodic_pumping_without_damping_matches_the_mathieu_order():
    out = o44.synthetic_periodic_with_damping(0.0, 1.0, 0.2, 2.0, 20)
    assert out["routes_agree"] is True
    assert out["bound_not_violated"] is True
    assert out["leading_order_relative_error"] < 5e-3


def test_periodic_pumping_is_destroyed_by_damping():
    out = o44.synthetic_periodic_with_damping(0.3, 1.0, 0.2, 2.0, 20)
    assert out["damping_over_pumping"] > 1.0
    assert out["G_state_expm"] < 0.0


def test_nonperiodic_quench_agrees_with_the_exact_product():
    out = o44.synthetic_nonperiodic_quench(1.0, 1.0, 0.3, 4.0)
    assert out["ok"] is True
    assert out["bound_not_violated"] is True
    assert 0.4 < out["m2_negative_fraction"] < 0.6


def test_synthetic_controls_are_labelled_as_synthetic():
    assert o44.SYNTHETIC_NOTE.startswith("synthetic")


# --------------------------------------------------------------------- 8. değişmezlik ve dokunulmazlık

def test_invariance_checks_pass():
    out = o44.invariance_checks(o44.frozen_inputs())
    assert out["all_ok"] is True
    assert out["time_rescaling"]["relative_change"] < 1e-12


def test_immutability_of_the_frozen_packages():
    out = o44.immutability()
    assert out["all_ok"] is True
    assert out["prereg"]["ok"] is True
    for key in ("validation/v2.7.2_analytic_pump_bound", "validation/v2.7.3_mathieu_floquet_audit",
                "validation/v2.7.4_energy_transfer_audit",
                "validation/v2.7.5_o43_independent_falsification"):
        assert out[key]["ok"] is True and out[key]["mismatches"] == []


# --------------------------------------------------------------------- 9. bağımsızlık

def test_module_does_not_import_the_older_audits():
    src = (PKG / "code/ptum_o44_damped.py").read_text()
    forbidden = re.compile(r"^\s*(import|from)\s+(ptum_task1_simulation|ptum_o4(?!4)\w*)",
                           re.MULTILINE)
    assert forbidden.search(src) is None
    for other in ("v2.7.2_analytic_pump_bound", "v2.7.3_mathieu_floquet_audit",
                  "v2.7.4_energy_transfer_audit", "v2.7.5_o43_independent_falsification"):
        assert f"import {other}" not in src
    assert "def reconciliation()" not in src


def test_this_test_file_imports_only_the_new_module():
    src = Path(__file__).read_text()
    forbidden = re.compile(r"^\s*(import|from)\s+(ptum_task1_simulation|ptum_o4(?!4)\w*)",
                           re.MULTILINE)
    assert forbidden.search(src) is None


# --------------------------------------------------------------------- 10. yapıtlar

def test_labels_are_the_declared_set():
    assert o44.LABELS == ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED",
                          "CONDITIONALLY_SUPPORTED", "UNRESOLVED", "RETRACTED")
    assert o44.ROW_VERDICTS == ("RESOLVED_GROWTH", "RESOLVED_NO_GROWTH", "CONDITIONALLY_RESOLVED",
                                "UNRESOLVED", "INVALID_BACKGROUND")


def test_manifest_lists_a_complete_package():
    manifest = _manifest()
    files = manifest["files"]
    assert len(files) >= 11
    for name in ("O44_A_DAMPING.json", "O44_METHODS.json", "O44_ENERGY.json", "O44_ROWS.json",
                 "O44_SYNTHETIC.json", "O44_CLAIMS.json", "O44_VERDICTS.json", "O44_HEADER.json",
                 "RAPOR_O44_SONUMLU_BUYUME.md"):
        assert any(f.endswith(name) for f in files), name


def test_every_listed_file_matches_its_digest():
    manifest = _manifest()
    for relpath, meta in manifest["files"].items():
        path = ROOT / relpath
        assert path.exists(), relpath
        assert _sha(path) == meta["sha256"], relpath


def test_row_table_covers_the_audited_geometries():
    rows = json.loads((PKG / "O44_ROWS.json").read_text())["rows"]
    primary = {(1e61, 1e11), (1e63, 1e11), (1e63, 1e13), (1e64, 1e11), (1e64, 1e13)}
    supplementary = {(1e55, 1e15), (1e58, 1e15)}
    seen_primary = {(r["V0"], r["m_psi"]) for r in rows if r["group"] == "primary_damping_dominated"}
    seen_sup = {(r["V0"], r["m_psi"]) for r in rows if r["group"] == "supplementary_adiabatic_only"}
    assert seen_primary == primary
    assert seen_sup == supplementary
    assert len(rows) == 21


def test_row_verdicts_are_declared_labels_and_sum_to_the_row_count():
    verdicts = json.loads((PKG / "O44_VERDICTS.json").read_text())
    counts = verdicts["row_verdicts"]
    assert set(counts) == set(o44.ROW_VERDICTS)
    assert sum(counts.values()) == 21


def test_claims_carry_only_declared_labels():
    claims = json.loads((PKG / "O44_CLAIMS.json").read_text())
    assert all(c["label"] in o44.LABELS for c in claims["claims"])
    assert claims["label_counts"]["RETRACTED"] == 0
    assert claims["label_counts"]["UNRESOLVED"] >= 1


def test_gates_and_prereg_invariants_are_recorded_unchanged():
    verdicts = json.loads((PKG / "O44_VERDICTS.json").read_text())
    gates = verdicts["gates"]
    assert gates["Gate 5"] == "NOT MET" and gates["Gate 6"] == "NOT MET"
    assert gates["Gate 8"] == "PARTIAL" and gates["Gate 9"] == "NOT MET"
    assert gates["Stage-5"] == "CLOSED" and gates["P01"] == "NOT STARTED"
    header = json.loads((PKG / "O44_HEADER.json").read_text())
    assert header["prereg_version"] == "1.0"


def test_energy_record_keeps_the_positive_norm_and_negative_energy_separate():
    energy = json.loads((PKG / "O44_ENERGY.json").read_text())
    assert "residual" in energy["energy_accounting_scaling"]
    assert energy["fraction_of_window_energy_negative"] > 0.8
    assert energy["Q_sign_is_background_only"].startswith("Q = (1/2)")
    assert "into psi" in energy["Q_rederivation"]["sign_convention"]


def test_every_row_respects_its_own_bounds():
    for row in json.loads((PKG / "O44_ROWS.json").read_text())["rows"]:
        assert row["bound_holds_vs_fundamental_matrix"] is True
        assert row["G_upper_rigorous"] >= row["G_exact_amplitude_seed_psi0"] - 1e-6
        if row["G_lower_sturm"] is not None:
            assert row["G_lower_sturm"] <= row["G_upper_rigorous"] + 1e-6
