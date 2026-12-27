#!/usr/bin/env python3
"""O4.3 tests — the independent falsification audit's own code, and nothing else.

Independence classes:

    IN            an independent route written here (recomputed in the test itself)
    SELF          the package's own artefact checked against the package (consistency only)
    BOOKKEEPING   file/hash bookkeeping, never a source of credit

What a green run means: the O4.3 module's algebra is self-consistent, its numerical routes agree with
each other and with closed forms derived in this file, its *status tags* never turn an unresolved or a
stable band into a silent zero, the retraction ledger is complete, and the frozen packages did not move.

What it does **not** mean: no part of PTUM is validated. No PTUM parameter set is evolved, P01 was not
started, the two unresolved grid geometries stay unresolved, and nothing here is physical evidence.

The O4.3 test file deliberately does not freeze the number of older tests and does not import any O4.x
module: `test_ptum_o43_independent.py` exercises `ptum_o43_independent` only.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.5_o43_independent_falsification"
CODE = PKG / "code"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

import ptum_o43_independent as O43  # noqa: E402

REQUIRED_FIELDS = ("equation", "assumptions", "validity_region", "independent_derivation",
                   "numerical_method", "counterexample_or_failure", "evidence_limit", "label")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def inp():
    return O43.frozen_inputs()


@pytest.fixture(scope="module")
def energy(inp):
    return O43.audit_b(inp)


@pytest.fixture(scope="module")
def growth(inp):
    return O43.audit_c(inp)


@pytest.fixture(scope="module")
def thresholds():
    return O43.audit_d()


@pytest.fixture(scope="module")
def ledger(inp, energy, growth, thresholds):
    a_min = {"pumping_counterexamples": [{"A": 1.0, "q": 5.0, "mu": 1.5, "mu_over_A": 1.5},
                                        {"A": 0.1, "q": 1.0, "mu": 0.27, "mu_over_A": 2.7},
                                        {"A": 2.0, "q": 20.0, "mu": 2.8, "mu_over_A": 1.4}],
             "resonance_analysis": {"stability_scan": [{"a": -0.09, "stable_q": [0.45]}]},
             "routes_all_agree": True,
             "coefficient": {"max_relative_deviation": 1e-5},
             "grid_pumping_max_mu_over_A": 0.99}
    return O43.claim_ledger(a_min, energy, growth, thresholds)


# --------------------------------------------------------------- frozen inputs (IN + BOOKKEEPING)

def test_preregistration_is_the_expected_one(inp):
    assert sha256(PREREG) == inp["prereg_sha256"]
    assert inp["prereg_version"].startswith("1.0")


def test_threshold_block_hash_still_matches():
    doc = O43.prereg()
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    assert hashlib.sha256(block).hexdigest() == doc["threshold_block_sha256"]


def test_grid_shapes(inp):
    assert inp["V0"] == [1e55, 1e58, 1e61, 1e63, 1e64]
    assert inp["m_psi"] == [1e11, 1e13, 1e15]
    assert inp["lambda_psi"] == [0.01, 0.1, 1.0]
    assert len(inp["phi_offset"]) == 2


def test_derived_constants(inp):
    assert inp["M_Pl"] == pytest.approx(2.435e18)
    assert inp["Phi_c"] / inp["M_Pl"] == pytest.approx(0.9862280831, rel=1e-9)
    assert (inp["E_th"] / inp["Phi_c"]) ** 2 == pytest.approx(1.7339929957e-05, rel=1e-9)


# --------------------------------------------------------------- model from the action (IN)

def test_potential_conventions_differ_by_a_factor_two_in_the_exponent(inp):
    Phi = inp["Phi_c"]
    c = O43.potential_conventions(Phi, 1e58, inp["lambda_phi"], inp["M_Pl"])
    x_code = inp["lambda_phi"] * (Phi / inp["M_Pl"]) ** 2
    assert c["code"] == pytest.approx(1e58 * (1.0 - math.exp(-x_code)), rel=1e-12)
    assert c["text"] == pytest.approx(1e58 * (1.0 - math.exp(-0.5 * x_code)), rel=1e-12)
    assert c["code"] / c["text"] == pytest.approx(1.990321, rel=1e-5)


def test_dv_eff_is_the_analytic_derivative(inp):
    Phi, h = 0.8 * inp["Phi_c"], 1e12
    for conv in ("code", "text"):
        fd = (O43.veff(Phi + h, 1e58, inp, conv) - O43.veff(Phi - h, 1e58, inp, conv)) / (2 * h)
        assert O43.dv_eff(Phi, 1e58, inp, conv) == pytest.approx(fd, rel=1e-9)


def test_m_eff_sq_vanishes_at_Phi_c(inp):
    assert O43.m_eff_sq(inp["Phi_c"], 1e13, inp) == pytest.approx(0.0, abs=1e-8)
    assert O43.m_eff_sq(0.5 * inp["Phi_c"], 1e13, inp) < 0.0
    assert O43.m_eff_sq(2.0 * inp["Phi_c"], 1e13, inp) > 0.0


def test_eps_hubble_at_Phi_c_is_not_one(inp):
    eps_code = O43.eps_hubble(inp["Phi_c"], 1e58, inp, "code")
    eps_text = O43.eps_hubble(inp["Phi_c"], 1e58, inp, "text")
    assert eps_code == pytest.approx(2.016569879, rel=1e-8)
    assert eps_text == pytest.approx(2.036327820, rel=1e-8)
    assert abs(eps_code - 1.0) > 0.5 and abs(eps_text - 1.0) > 0.5


# --------------------------------------------------------------- Mathieu reduction (IN)

def test_mathieu_from_model_and_the_ratio_identity(inp):
    d = O43.mathieu_from_model(inp, 1e58, 1e13, 0.99)
    m_phi = math.sqrt(2 * inp["lambda_phi"] * 1e58) / inp["M_Pl"]
    a = -4 * 1e26 * (1 - 0.99 ** 2 / 2) / m_phi ** 2
    q = 1e26 * 0.99 ** 2 / m_phi ** 2
    assert d["a"] == pytest.approx(a, rel=1e-12)
    assert d["q"] == pytest.approx(q, rel=1e-12)
    assert d["a"] < 0.0 and d["q"] > 0.0
    assert d["q_over_abs_a"] == pytest.approx(d["predicted_ratio"], rel=1e-12)


def test_ratio_identity_values():
    for rho, expected in ((0.99, 0.480488), (0.99516, 0.490436)):
        got = rho ** 2 / (4 * (1 - rho ** 2 / 2))
        assert got == pytest.approx(expected, rel=1e-4)


# --------------------------------------------------------------- symbolic routes (IN)

def test_three_symbolic_routes_reproduce_the_same_coefficient():
    a1 = O43.symbolic_floquet_expansion()
    a2 = O43.symbolic_hill_determinant()
    a3 = O43.symbolic_adiabatic_limit()
    assert a1["identity_holds"] is True
    assert a2["identity_holds"] is True
    assert a3["agree_to_order_q2"] is True
    assert a1["sigma"] == a2["sigma"]


def test_coefficient_against_a_closed_form_written_here():
    for A, q in ((0.7, 0.01), (3.0, 0.02)):
        mu, status = O43.mu_monodromy(-A * A, q, n=16000)
        assert status in ("unstable", "stable")
        closed = A - q * q / (4 * A * (1 + A * A))
        # the O(q^4) remainder is ~ q^4/A^3, i.e. a few 1e-9 here: that is the tolerance, not noise
        assert mu == pytest.approx(closed, abs=1e-8)
        assert (mu - A) / q ** 2 == pytest.approx(-1.0 / (4 * A * (1 + A * A)), rel=1e-4)


# --------------------------------------------------------------- numerics (IN)

def test_scaled_step_is_the_exact_step_exponential():
    for f in (3.0, -3.0, 0.0, 1e6):
        for h in (1e-3, 0.05):
            S, theta = O43._scaled_step(f, h)
            G = np.array([[0.0, 1.0], [f, 0.0]])
            assert np.allclose(math.exp(theta) * S, expm(G * h), rtol=1e-11, atol=1e-11)


def test_three_numeric_routes_agree_inside_the_sturm_strip():
    a, q = -1.0, 0.4                      # |a| - 2|q| = 0.2 > 0: the Riccati route is defined here
    mu_n, st_n = O43.mu_monodromy(a, q)
    mu_r, st_r = O43.mu_riccati(a, q)
    mu_o, st_o = O43.mu_ode(a, q)
    assert st_n == st_o == "unstable"
    assert st_r == "ok"
    assert mu_n == pytest.approx(mu_o, rel=1e-8)
    assert mu_n == pytest.approx(mu_r, rel=1e-6)
    assert mu_n == pytest.approx(0.9794, rel=1e-3)


def test_riccati_route_refuses_to_leave_its_domain():
    mu_r, status = O43.mu_riccati(-1.0, 1.0)          # f = -a + 2q cos 2z changes sign here
    assert (mu_r, status) == (None, "outside_riccati_domain")


def test_stable_band_is_reported_as_stable_not_as_zero():
    mu_n, st_n = O43.mu_monodromy(-0.09, 0.60)
    mu_o, st_o = O43.mu_ode(-0.09, 0.60)
    assert (mu_n, st_n) == (0.0, "stable")
    assert (mu_o, st_o) == (0.0, "stable")


def test_unresolved_is_never_a_silent_zero():
    assert O43.mu_from_log_half(None) == (None, "unresolved")
    assert O43.mu_from_log_half(-0.3) == (0.0, "stable")
    assert O43.mu_from_log_half(0.0) == (0.0, "stable")
    mu, status = O43.mu_from_log_half(math.log(math.cosh(0.7 * math.pi)))
    assert status == "unstable"
    assert mu == pytest.approx(0.7, rel=1e-12)
    mu_big, status_big = O43.mu_from_log_half(400.0)
    assert status_big == "unstable"
    assert mu_big == pytest.approx((400.0 + math.log(2.0)) / math.pi, rel=1e-12)


def test_step_count_grows_with_the_stiffness():
    assert O43.steps_needed(-1.0, 0.1) == 8000
    assert O43.steps_needed(-1e8, 1e7) > O43.steps_needed(-1e4, 1e3)


def test_pumping_counterexample_survives_two_routes():
    """The retraction of A3 rests on this point: μ > A is real, not an artefact of one method."""
    mu_n, _ = O43.mu_monodromy(-1.0, 5.0)
    mu_o, _ = O43.mu_ode(-1.0, 5.0)
    assert mu_n / 1.0 > 1.0
    assert mu_n == pytest.approx(mu_o, rel=1e-7)


def test_adiabatic_limit_beats_the_sturm_value(inp):
    a, q = -1.0, 0.5
    ad = O43.adiabatic_limit(a, q, n=40000)
    assert 0.0 < ad < 1.0
    assert O43.adiabatic_limit(-100.0, 50.0) < 10.0


# --------------------------------------------------------------- energy transfer (IN via sympy)

def test_continuity_derivation_is_exact(energy):
    assert energy["Q_is_exactly_the_target"] is True
    assert energy["continuity_derivation"]["difference"] == "0"


def test_shifted_convention_two_routes_agree(energy):
    sh = energy["shifted_convention"]
    assert sh["V_exc_equals_completed_square"] is True
    assert sh["direct_matches_target"] is True
    assert sh["identity_matches_target"] is True


def test_finite_difference_checks_are_tight(energy):
    assert energy["max_relative_difference"] < 1e-9
    assert energy["max_continuity_residual"] < 1e-12


def test_excitation_flow_reverses_above_the_minimum(energy):
    rows = {r["psi_over_psi_min"]: r for r in energy["direction_of_flow"]}
    assert all(r["raw_loses_energy"] for r in rows.values())
    assert rows[0.25]["excitation_loses_energy"] is False
    assert rows[2.0]["excitation_loses_energy"] is True
    assert rows[5.0]["excitation_loses_energy"] is True


# --------------------------------------------------------------- growth bounds (IN)

def test_rate_monotonicity_is_proved(growth):
    mono = growth["rate_monotonicity"]
    assert mono["positive"] is True
    assert mono["equal_to_inverse_root"] is True
    assert mono["cancellation_free_equals_closed_form"] is True


def test_rate_matches_its_limits():
    H, x = 1.0, 1e8
    assert O43.rate(H, x) == pytest.approx(math.sqrt(x) - 1.5 * H, rel=1e-6)
    assert O43.rate(H, 0.0) == 0.0
    assert O43.rate(H, x) < math.sqrt(x)


def test_initial_condition_analysis_supports_the_retraction(growth):
    for row in growth["initial_condition_analysis"]:
        assert row["exceeds_Phi_c"] is True
        assert row["rho_min"] > 1.0
        assert 0.0 < row["duty_cycle_min"] < 1.0
        assert row["eps_H_at_Phi_c_code"] == pytest.approx(2.016569879, rel=1e-8)


def test_classification_base_reproduces_29_0_9_7(growth):
    assert growth["classification_base"]["counts"] == {"proven_sufficient": 29,
                                                       "proven_insufficient": 0,
                                                       "unresolved": 9,
                                                       "classically_invalid": 7}


def test_classification_collapses_under_the_preregistered_start(growth):
    v = growth["classification_variants"]
    assert v["amplitude_from_prereg_IC_offset_0.01"]["proven_sufficient"] == 0
    assert v["amplitude_from_prereg_IC_offset_0.01"]["unresolved"] == 38
    assert v["amplitude_from_prereg_IC_offset_0.1"]["proven_sufficient"] == 0
    assert v["release_point_amplitude_0.99_always_on"]["proven_sufficient"] == 35


def test_floquet_applicability_counts(growth):
    f = growth["floquet_applicability"]
    assert f["n_rows"] == 45
    assert f["n_at_least_one_period"] == 18
    assert f["n_at_least_ten_periods"] == 12
    assert f["n_rows"] - f["n_at_least_one_period"] == 27


def test_gate_lower_bound_is_zero_when_the_tachyon_switches_off(inp):
    g = O43.gate_numbers(inp, 1e58, 1e13, 0.1, rho_A=1.01, duty=0.910341098228958)
    assert g["G_lower"] == pytest.approx(0.0, abs=1e-12)
    assert g["verdict"] == "unresolved"


def test_ceiling_conditions_are_recorded(growth):
    assert 1 <= growth["ceiling_rows_over_rho_phi"] <= 45
    assert growth["ceiling_min_ratio"] < 1.0 < growth["ceiling_max_ratio"]


# --------------------------------------------------------------- thresholds (IN)

def test_w_and_R_derivations_hold(thresholds):
    sym = thresholds["symbolic"]
    assert sym["w_exc_matches"] is True
    assert sym["w_raw_matches"] is True
    assert sym["R_matches"] is True
    assert thresholds["R_derived_exactly"] is True


def test_threshold_algebra_constants(thresholds):
    t = thresholds["thresholds"]
    assert t["Q_star_raw"] == pytest.approx(92 / 9, rel=1e-12)
    assert t["Q_star_exc_asymptote"] == pytest.approx(92 / 9, rel=1e-12)
    assert t["y_where_Q_star_equals_10"] == pytest.approx(41.5, rel=1e-12)
    assert t["Q_star_exc_at_y_6_6357"] == pytest.approx(8.832442324156617, rel=1e-12)


def test_Q_star_closed_form_written_here():
    for y in (1.0, 2.0, 6.635742994310369, 41.5, 100.0):
        assert (92 * y - 83) / (9 * y) == pytest.approx(10.2222222222222 - 9.2222222222222 / y, rel=1e-12)


def test_w_exc_pole_is_inside_the_physical_domain(thresholds):
    pole = thresholds["y_range"]["pole_of_w_exc_in_the_physical_domain"]
    assert pole["reachable"].startswith("Qy")
    for row in pole["table"]:
        Q, y = row["Q"], row["y_pole"]
        assert 3 * Q * y - 4 * y + 1 == pytest.approx(0.0, abs=1e-12)
        assert Q * y >= 1.0


def test_w_exc_numerator_and_denominator_at_the_pole():
    Q, y = 1.2, 2.5
    assert Q * y - 1 == pytest.approx(2.0)
    assert 3 * Q * y - 4 * y + 1 == pytest.approx(0.0)


# --------------------------------------------------------------- evidence ledger (SELF)

def test_every_claim_has_the_seven_fields_and_one_label(ledger):
    assert ledger["vocabulary"] == list(O43.LABELS)
    ids = [c["id"] for c in ledger["claims"]]
    assert len(ids) == len(set(ids))
    for claim in ledger["claims"]:
        for field in REQUIRED_FIELDS:
            assert field in claim, (claim["id"], field)
        assert claim["label"] in O43.LABELS
        if field in ("assumptions",):
            assert isinstance(claim["assumptions"], list)


def test_label_counts_add_up(ledger):
    counts = ledger["label_counts"]
    assert sum(counts.values()) == len(ledger["claims"])
    for label, n in counts.items():
        assert n == sum(1 for c in ledger["claims"] if c["label"] == label)


def test_the_five_retractions_are_the_expected_ones(ledger):
    retracted = {c["id"] for c in ledger["claims"] if c["label"] == "RETRACTED"}
    assert retracted == {"A3", "A4", "A6", "B5", "C6"}


def test_unresolved_items_are_kept_unresolved(ledger):
    unresolved = {c["id"] for c in ledger["claims"] if c["label"] == "UNRESOLVED"}
    assert unresolved == {"E1", "E2"}


# --------------------------------------------------------------- artefacts (SELF + BOOKKEEPING)

def test_json_artefacts_exist_and_parse():
    names = ["O43_MATHIEU.json", "O43_ENERGY.json", "O43_GROWTH.json", "O43_THRESHOLDS.json",
             "O43_CLAIMS.json", "O43_COUNTEREXAMPLES.json", "O43_VERDICTS.json",
             "O43_IMMUTABILITY.json", "O43_INVARIANCE.json", "O43_RECONCILIATION.json",
             "SHA256_MANIFEST_O43.json"]
    for name in names:
        payload = json.loads((PKG / name).read_text())
        assert isinstance(payload, dict)
        assert payload["schema"].startswith("ptum.o43.")


def test_manifest_covers_this_package_and_verifies():
    manifest = json.loads((PKG / "SHA256_MANIFEST_O43.json").read_text())
    files = manifest["files"]
    assert "validation/v2.7.5_o43_independent_falsification/code/ptum_o43_independent.py" in files
    assert "tests/test_ptum_o43_independent.py" in files
    assert not any(k.endswith("SHA256_MANIFEST_O43.json") for k in files)
    for name, meta in files.items():
        path = ROOT / name
        assert path.exists(), name
        assert sha256(path) == meta["sha256"], name


def test_immutability_of_the_frozen_packages():
    payload = O43.immutability()
    assert payload["all_frozen_packages_ok"] is True
    assert payload["prereg_sha256_before"] == payload["prereg_sha256_after"]
    assert payload["threshold_block_matches_recorded"] is True
    for rel, block in payload["packages"].items():
        assert block["ok"] is True, rel
        assert block["mismatches"] == []


def test_invariance_block_holds_the_line():
    inv = O43.invariance()
    assert inv["gates"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                            "Gate 8": "PARTIAL", "Stage-5": "CLOSED"}
    assert inv["pr_36"].startswith("OPEN")
    assert inv["pr_37"] == "DRAFT"
    assert inv["campaign_started"] is False
    assert inv["campaign_rows_integrated"] == 0
    assert inv["parameter_sweep_performed"] is False
    assert inv["preregistration_v1_1_opened"] is False
    assert inv["new_physical_result_transferred"] is False


def test_the_module_does_not_import_the_older_packages():
    import re

    src = (CODE / "ptum_o43_independent.py").read_text()
    pattern = re.compile(r"^\s*(?:import|from)\s+(?:ptum_task1_simulation|ptum_o4\w*)", re.MULTILINE)
    assert pattern.findall(src) == []
    # the O4.2 path appears only in the docstring, the read-only constant and the frozen-package tuple
    assert src.count("v2.7.4_energy_transfer_audit") == 3
    body = src[src.index("def reconciliation()"):src.index("def main() -> int:")]
    # every use of the O4.2 path sits inside reconciliation(), plus the module-level definition
    assert src.count("O42_PKG") == body.count("O42_PKG") + 1


def test_reconciliation_is_only_a_comparison_block():
    payload = json.loads((PKG / "O43_RECONCILIATION.json").read_text())
    assert payload["note"].startswith("this block only compares")
    assert set(payload["O42_counts"]) == {"proven_sufficient", "proven_insufficient",
                                          "unresolved", "classically_invalid"}
