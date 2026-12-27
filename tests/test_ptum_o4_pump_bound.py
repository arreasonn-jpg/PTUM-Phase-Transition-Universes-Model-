#!/usr/bin/env python3
"""O4 tests — the analytic pump bound and the P01 parameter-space audit.

Independence classes:

    IN            an independent route (algebra re-derived here, or the real code exercised at a point)
    SAME_IMPL     the artifact checked against the module that wrote it
    BOOKKEEPING   file/hash bookkeeping, never a source of maturity credit

What a green run means: the algebra in `ptum_o4_pump_bound.py` is self-consistent, the identities hold, the
zero-seed theorem holds against the real right-hand side, and nothing moved. It does not mean any physics
is verified, and P01 remains DESIGNED_NOT_RUN.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "validation/v2.7.2_analytic_pump_bound/code"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
PKG = ROOT / "validation/v2.7.2_analytic_pump_bound"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import ptum_o4_pump_bound as O4  # noqa: E402
import ptum_task1_simulation as T1  # noqa: E402


def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text())


def _prereg() -> dict:
    return json.loads(PREREG.read_text())["preregistration"]


# ---------------------------------------------------------------- IN: the theorem

def test_zero_seed_is_an_exact_solution_of_the_real_rhs():
    """IN — the theorem is checked against ptum_task1_simulation, not against a docstring."""
    doc = _json("O4_ZERO_SEED_THEOREM.json")
    assert doc["all_exact_zero"] is True
    assert doc["points_checked"] >= 60
    assert doc["max_abs_psi_ddot"] == 0.0
    assert doc["label"] == "ANALYTICALLY_DERIVED"


def test_zero_seed_rhs_is_homogeneous_of_degree_one_in_psi():
    """IN — a scale-invariant RHS/ψ ratio is what makes the zero solution special rather than approximate."""
    p = T1.PTUMParameters()
    ratios = []
    for psi in (1e-25, 1e-15, 1e-5):
        dy = T1.background_equations(0.0, np.array([0.99 * p.Phi_c, -1e26, psi, 0.0]), p)
        ratios.append(float(dy[3]) / psi)
    assert max(ratios) - min(ratios) <= 1e-12 * abs(max(ratios)) + 1e-30


def test_phi_equation_also_vanishes_at_zero_seed():
    """IN — the interaction enters Φ as ∝ψ², so the whole system, not just one row, is invariant."""
    p = T1.PTUMParameters()
    dy0 = T1.background_equations(0.0, np.array([0.99 * p.Phi_c, -1e26, 0.0, 0.0]), p)
    dyn = T1.background_equations(0.0, np.array([0.99 * p.Phi_c, -1e26, 1e-8, 0.0]), p)
    assert float(dy0[1]) == pytest.approx(float(dyn[1]), rel=1e-12)


# ---------------------------------------------------------------- IN: the algebra

def test_growth_rate_is_the_root_of_the_characteristic_polynomial():
    """IN — numeric roots of the damped tachyon polynomial, for several (H, m)."""
    for H, m in ((1.0, 10.0), (1.0, 0.3), (1.0, 3.0), (3.29e9, 1e13)):
        roots = np.roots([1.0, 3.0 * H, -m * m])
        expected = max(float(r.real) for r in roots)
        assert O4.growth_rate(H, m) == pytest.approx(expected, rel=1e-12)


def test_growth_rate_limits():
    """IN — underdamped → m − 3H/2; overdamped → m²/(3H)."""
    m, H = 1.0, 1e-3
    assert O4.growth_rate(H, m) == pytest.approx(m - 1.5 * H, rel=1e-4)
    m, H = 1.0, 1e3
    assert O4.growth_rate(H, m) == pytest.approx(m * m / (3 * H), rel=1e-4)


def test_wkb_route_is_algebraically_identical_not_independent():
    """IN — the honest-count test: route 2 must reproduce route 1 to floating point."""
    doc = _json("O4_INDEPENDENT_DERIVATION.json")
    diff = doc["routes"]["2_wkb_riccati"]["difference"]
    value = doc["routes"]["1_characteristic_polynomial"]["value"]
    assert abs(diff) / value < 1e-5
    assert doc["genuinely_independent_pairs"] == [["1_characteristic_polynomial", "2_wkb_riccati"]]
    assert doc["synthetic_numerical_check"]["relative_difference"] < 1e-12
    assert doc["routes"]["3_hamiltonian_adiabatic_invariant"]["value"] is None


def test_criterion_identities_hold_algebraically():
    """IN — R = 1 − 1/Q and w = 1/(3 − 4/Q), verified by direct construction of the virial relations."""
    for Q in (2.0, 5.0, 10.0, 25.0):
        V4 = 1.0
        V2 = -2.0 * V4 / Q        # |V2|/V4 = 2/Q (the code's normalisation)
        K = V2 + 2.0 * V4         # virial relation
        R = K / (2.0 * V4)
        w = (K - (V2 + V4)) / (K + (V2 + V4))
        assert R == pytest.approx(1.0 - 1.0 / Q, rel=1e-12)
        assert w == pytest.approx(1.0 / (3.0 - 4.0 / Q), rel=1e-12)


def test_threshold_equivalents_are_the_documented_numbers():
    doc = _json("O4_CRITERION_ALGEBRA.json")
    assert doc["consequences"]["T3_virial_0p10"]["equivalent_Q"] == pytest.approx(10.0)
    assert doc["consequences"]["T2_w_band_0p05"]["equivalent_Q"] == pytest.approx(4.0 * 23.0 / 9.0, rel=1e-12)
    assert doc["consequences"]["independence_verdict"] == "NOT_INDEPENDENT"


def test_Q_is_independent_of_lambda_psi():
    """IN — λ_ψ cancels from Q by construction (D9)."""
    for lam in (0.01, 0.1, 1.0):
        p = T1.PTUMParameters(lambda_psi=lam)
        m_sq = T1.meff_sq_psi(0.99 * p.Phi_c, p)
        psi_min_sq = -m_sq / p.lambda_psi
        psi = math.sqrt(psi_min_sq)
        Q = (p.lambda_psi * psi ** 4) / (abs(m_sq) * psi ** 2)
        assert Q == pytest.approx(1.0, rel=1e-12)


def test_tracking_value_is_Q_equals_one_at_every_parameter_point():
    doc = _json("O4_PUMP_BOUND_GRID.json")
    assert doc["n_points"] == 45
    # Q = 1 at ψ = ψ_min, checked on the grid's parameter points
    ladders = _json("O4_THEORY_AND_DIMENSIONS.json")["ladders_as_declared"]
    for V0 in ladders["V0_GeV4"]:
        for m in ladders["m_psi_GeV"]:
            p = O4.make_params(ladders, V0, m, 0.1)
            m_sq = T1.meff_sq_psi(0.99 * p.Phi_c, p)
            psi = math.sqrt(-m_sq / p.lambda_psi)
            assert (p.lambda_psi * psi ** 4) / (abs(m_sq) * psi ** 2) == pytest.approx(1.0, rel=1e-12)


# ---------------------------------------------------------------- IN: resonance

def test_mathieu_lands_in_the_tachyonic_strip_everywhere():
    doc = _json("O4_RESONANCE_ANALYSIS.json")
    assert doc["n_in_tachyonic_strip"] == doc["n_points"]
    assert doc["a_range"][1] < 0.0
    # the amplitude the transition provides is below √2 at every point
    lo, hi = doc["rho_A_range"]
    assert lo == pytest.approx(hi, rel=1e-9)          # V0-independent by construction
    assert hi < math.sqrt(2.0)
    assert doc["resonance_gap_min"] > 0.4


def test_rho_A_is_v0_independent():
    """IN — both V_eff(Φ_c) and m_Φ scale as √V₀, so ρ_A must not depend on V₀."""
    ladders = _json("O4_THEORY_AND_DIMENSIONS.json")["ladders_as_declared"]
    vals = []
    for V0 in ladders["V0_GeV4"]:
        p = O4.make_params(ladders, V0, 1e13, 0.1)
        m_Phi = math.sqrt(2.0 * V0 * p.lambda_phi) / O4.M_PL
        A = math.sqrt(2.0 * T1.veff_phi(p.Phi_c, p)) / m_Phi
        vals.append(A / p.Phi_c)
    assert max(vals) - min(vals) < 1e-12
    # and H_c/m_Φ is V0-independent too
    ratios = []
    for V0 in ladders["V0_GeV4"]:
        p = O4.make_params(ladders, V0, 1e13, 0.1)
        ratios.append(p.H_threshold_potential / (math.sqrt(2.0 * V0 * p.lambda_phi) / O4.M_PL))
    assert max(ratios) - min(ratios) < 1e-12


# ---------------------------------------------------------------- IN: the pump bound

def test_pump_bound_is_never_binding_where_the_classical_truncation_holds():
    doc = _json("O4_PUMP_BOUND_GRID.json")
    assert doc["pump_never_binding"] is True
    assert doc["margin_min_valid"] > 10.0
    assert 1.0 < doc["G_min"] < doc["G_max"] < 1e3
    assert 0 < doc["n_classically_valid"] <= doc["n_points"]


def test_transfer_ceiling_shows_the_sector_cannot_be_energetically_relevant():
    doc = _json("O4_PUMP_BOUND_GRID.json")
    assert doc["transfer_ceiling_min"] < 1e-15
    # where the ceiling exceeds unity the truncation itself is invalid
    assert doc["n_transfer_above_0p1"] > 0
    assert all(m >= 1e13 for m, _lam, _V0 in doc["transfer_above_0p1_at"])


def test_five_readings_are_shown_distinct_by_witnesses():
    doc = _json("O4_FIVE_THRESHOLDS.json")
    a = doc["witnesses"]["A_highV0_lowm"]
    b = doc["witnesses"]["B_lowV0_highm"]
    # growth without transfer, at the same point
    assert a["2_net_growth"]["value"] is True
    assert a["3_background_relevant_transfer"]["value"] is False
    # transfer only where the well depth exceeds the background (an inconsistent point)
    assert b["3_background_relevant_transfer"]["value"] is True
    assert b["3_background_relevant_transfer"]["ratio_well_depth_over_rho_phi"] > 1.0
    # no reading 5 anywhere
    assert a["5_volume_independent_mechanism"]["value"] is False
    assert b["5_volume_independent_mechanism"]["value"] is False


# ---------------------------------------------------------------- SAME_IMPL: threshold audit

def test_threshold_audit_covers_all_seven_without_changing_any():
    doc = _json("O4_P01_THRESHOLD_AUDIT.json")
    ids = [e["id"] for e in doc["entries"]]
    assert ids == ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]
    prereg_status = {t["name"]: t["status"] for t in _prereg()["thresholds"]}
    for e in doc["entries"]:
        assert e["unchanged"] is True
        for field in ("mathematical_definition", "dimension", "analytic_justification", "validity_range",
                      "error_bound", "code_relation", "physical_interpretation_limit", "o4_finding"):
            assert e[field], (e["id"], field)
    # T6 keeps its UNRESOLVED status; O4 explains why it cannot decide
    t6 = next(e for e in doc["entries"] if e["id"] == "T6")
    assert t6["prereg_status"] == "UNRESOLVED"
    assert "not a decision threshold" in t6["o4_finding"]
    assert prereg_status["pump_bound_vs_threshold"] == "UNRESOLVED"
    assert len(doc["recommendations_for_a_future_version_1_1"]) >= 5


def test_the_preregistration_thresholds_are_byte_identical():
    """BOOKKEEPING — O4 must not touch what it audits."""
    doc = json.loads(PREREG.read_text())
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    assert hashlib.sha256(block).hexdigest() == doc["threshold_block_sha256"]
    inv = _json("O4_INVARIANCE.json")
    assert inv["preregistration_unchanged"] is True
    assert inv["threshold_block_matches_recorded"] is True
    assert inv["thresholds_changed"] is False
    assert inv["campaign_started"] is False
    assert inv["campaign_rows_integrated"] == 0


def test_published_identity_check_reads_a_pre_existing_artifact():
    doc = _json("O4_PUBLISHED_IDENTITY_CHECK.json")
    assert doc["source"] == "reports/ptum_work_package_verification_2026-12-10.json"
    assert doc["rows_checked"] >= 8
    assert doc["max_R_abs_error_all"] < 1e-3
    assert doc["max_w_abs_error_quartic"] < 0.02


def test_verdicts_are_labelled_from_the_allowed_vocabulary():
    doc = _json("O4_VERDICTS.json")
    allowed = {"ANALYTICALLY_DERIVED", "DERIVED_WITH_APPROXIMATIONS", "NUMERICALLY_SUPPORTED_ONLY",
               "UNRESOLVED", "NOT_APPLICABLE"}
    for key, sub in doc["sub_results"].items():
        assert sub["label"] in allowed, key
        assert sub["what"].strip(), key
    assert doc["overall"]["label"] in allowed
    answers = doc["answers"]
    assert answers["can_the_pump_bound_be_derived"].strip()
    assert answers["mathematical_reason"].strip()
    assert len(answers["uninterpretable_consequences"]) >= 3


# ---------------------------------------------------------------- BOOKKEEPING

def test_nothing_moved():
    inv = _json("O4_INVARIANCE.json")
    assert inv["gates"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                            "Stage-5": "CLOSED"}
    assert inv["pr_36"] == "OPEN, not merged"
    assert inv["pr_37"] == "DRAFT"
    assert inv["maturity"]["historical"] == "87.5 % HOLD delta 0.0"
    assert inv["maturity"]["single_percentage"] is None
    assert inv["new_physical_result"] is False


def test_manifest_and_immutability():
    man = _json("SHA256_MANIFEST_O4.json")
    assert man["self_excluded"] == "SHA256_MANIFEST_O4.json"
    assert "SHA256_MANIFEST_O4.json" not in man["files"]
    assert man["missing"] == []
    assert man["preregistration_unchanged"] is True
    imm = _json("O4_IMMUTABILITY.json")
    assert imm["all_ok"] is True
    assert set(imm["packages"]) == {"v2.1", "v2.2", "v2.3", "v2.4", "v2.5", "v2.6", "v2.7", "v2.7.1"}


def test_declared_ladders_match_the_frozen_preregistration_text():
    """BOOKKEEPING/IN — the grid this module evaluates is the grid the pre-registration declares."""
    ladders = O4.parse_declared_ladders(_prereg())
    assert ladders["V0_GeV4"] == [1e55, 1e58, 1e61, 1e63, 1e64]
    assert ladders["lambda_psi"] == [0.01, 0.1, 1.0]
    assert ladders["m_psi_GeV"] == [1e11, 1e13, 1e15]
    assert ladders["phi_offset"] == [0.01, 0.1]
    assert ladders["t_max_over_mu_inverse"] == 20.0
    assert ladders["lambda_phi"] == 0.02
    assert ladders["E_th_GeV"] == 1e16
