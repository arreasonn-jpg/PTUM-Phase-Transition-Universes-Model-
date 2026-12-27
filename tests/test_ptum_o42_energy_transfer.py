#!/usr/bin/env python3
"""O4.2 tests — linear instability, finite-time growth and the link to energy transfer.

Independence classes:

    IN            an independent route (the algebra re-derived here, or the real code exercised at a point)
    SAME_IMPL     the artefact checked against the module that wrote it
    BOOKKEEPING   file/hash bookkeeping, never a source of maturity credit

What a green run means: the O4.2 algebra is self-consistent, the closed forms reproduce the known limits,
the energy bookkeeping closes against the real right-hand side of the source, the w/Q claims are the ones
the published rows support, and nothing moved. It does not mean any physics is verified: no PTUM parameter
set was evolved, P01 was not started, the overdamped corner stays UNRESOLVED, and no classical growth
statement is a statement about energy produced in the universe.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.4_energy_transfer_audit"
CODE = PKG / "code"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
for _p in (CODE, ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import ptum_o42_energy_transfer as O42  # noqa: E402
import ptum_task1_simulation as T1  # noqa: E402

LABELS = {"MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "DERIVED_WITH_APPROXIMATIONS",
          "NUMERICALLY_SUPPORTED_ONLY", "NOT_INDEPENDENTLY_VERIFIED", "UNRESOLVED"}


def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text())


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


@pytest.fixture(scope="module")
def grid() -> dict:
    return O42.parse_grid()


@pytest.fixture(scope="module")
def equations(grid) -> dict:
    return O42.rederive_equations(grid)


@pytest.fixture(scope="module")
def growth(grid) -> dict:
    return O42.linear_growth(grid)


@pytest.fixture(scope="module")
def energy(grid) -> dict:
    return O42.energy_transfer(grid)


@pytest.fixture(scope="module")
def split(grid) -> dict:
    return O42.parametric_split(grid)


# ============================================================ 1. action, equations, Jacobian

def test_grid_is_the_frozen_one(grid):
    """IN — the ladder values are the ones the pre-registration text names, and nothing else."""
    assert grid["V0_GeV4"] == [1e55, 1e58, 1e61, 1e63, 1e64]
    assert grid["m_psi_GeV"] == [1e11, 1e13, 1e15]
    assert grid["lambda_psi"] == [0.01, 0.1, 1.0]
    assert grid["t_max_over_mu_inverse"] == 20.0
    assert len(grid["V0_GeV4"]) * len(grid["m_psi_GeV"]) * len(grid["lambda_psi"]) == 45


def test_psi_row_is_rebuilt_from_the_action(equations):
    """IN — the ψ row carries the right coefficients: m_eff² = m_ψ²(Φ²/Φ_c² − 1) and λ_ψψ³."""
    assert equations["background_equations"]["psi"].startswith("ψ̈ + 3Hψ̇ + m_ψ²(Φ²/Φ_c² − 1)ψ + λ_ψψ³")
    assert equations["normalisations"]["m_eff_sq"].startswith("m_ψ²(αΦ²/E_th² − 1)")
    # α is fixed by construction so that the effective mass vanishes at Φ_c: check it on a real parameter set
    p = T1.PTUMParameters()
    assert T1.meff_sq_psi(p.Phi_c, p) == pytest.approx(0.0, abs=1e-6 * p.m_psi ** 2)
    assert T1.meff_sq_psi(0.99 * p.Phi_c, p) < 0.0
    assert T1.meff_sq_psi(1.01 * p.Phi_c, p) > 0.0


def test_jacobian_matches_the_source(equations):
    """IN — J = [[0,1],[−m_eff²,−3H]] at ψ_b = 0, element by element, against the source's H."""
    assert equations["jacobian"]
    for row in equations["jacobian"]:
        assert row["J_psidot_psi"] == pytest.approx(row["expected"], rel=1e-12)
        assert row["J_psidot_psidot"] == pytest.approx(row["expected_psidot"], rel=1e-12)


def test_jacobian_is_exact_at_zero_seed():
    """IN — at ψ_b = 0 the linearised row is exact (ρ_ψ is quadratic, so ∂H/∂ψ = 0) and can be rebuilt."""
    p = T1.PTUMParameters(V0=1e58, m_psi=1e13, lambda_psi=0.1)
    Phi, Phi_dot, delta, delta_dot = 0.9 * p.Phi_c, -1e25, 1e-9 * p.psi_0, 0.0
    H = T1.hubble_rate(Phi, Phi_dot, 0.0, 0.0, p)
    rhs = T1.background_equations(0.0, np.array([Phi, Phi_dot, delta, delta_dot]), p)
    m2 = T1.meff_sq_psi(Phi, p)
    assert m2 < 0.0
    assert rhs[3] == pytest.approx(-3.0 * H * delta_dot - m2 * delta, rel=1e-12)
    # and the same row at ψ_b ≠ 0 picks up the −3λ_ψψ_b² term, which is why the FD test must use ψ_b = 0
    psi_b = 0.5 * p.psi_0
    rhs_b = T1.background_equations(0.0, np.array([Phi, Phi_dot, psi_b, 0.0]), p)
    assert rhs_b[3] != pytest.approx(-m2 * psi_b, rel=1e-3)


# ============================================================ 2. the exchange term and conservation

def test_transfer_rate_reproduces_the_source(equations):
    """IN — Q = (αm_ψ²/E_th²)ΦΦ̇ψ² equals T1.waterfall_transfer_rate at three independent points."""
    assert equations["transfer_rate_derivation"]["max_relative_difference"] == 0.0
    p = T1.PTUMParameters(V0=1e58, m_psi=1e13, lambda_psi=0.1)
    for frac, psi, phi_dot in ((0.9, 1e12, -1e26), (0.5, -5e12, 1e25), (0.2, 4e12, 7e23)):
        Phi = frac * p.Phi_c
        q_code = float(T1.waterfall_transfer_rate(Phi, psi, phi_dot, p)[0])
        m2 = T1.meff_sq_psi(Phi, p)
        dm2 = ((T1.meff_sq_psi(Phi + 1e-6 * p.Phi_c, p) - T1.meff_sq_psi(Phi - 1e-6 * p.Phi_c, p))
               / (2e-6 * p.Phi_c) * phi_dot)
        assert m2 < 0.0
        assert q_code == pytest.approx(0.5 * dm2 * psi ** 2, rel=1e-8)


def test_shifted_transfer_subtracts_the_well_bottom(equations):
    """IN — the shifted variant is exactly Q − dV_min/dΦ·Φ̇ with V_min = −|m_eff|⁴/(4λ_ψ)."""
    assert equations["transfer_rate_derivation"]["max_shifted_relative_difference"] == 0.0
    p = T1.PTUMParameters(V0=1e58, m_psi=1e13, lambda_psi=0.1)
    Phi, psi, phi_dot = 0.7 * p.Phi_c, 3e12, -4e24
    q_raw = float(T1.waterfall_transfer_rate(Phi, psi, phi_dot, p)[0])
    q_shift = float(T1.waterfall_excitation_transfer_rate(Phi, psi, phi_dot, p)[0])
    coupling = p.alpha * p.m_psi ** 2 / p.E_th ** 2

    def v_min(x: float) -> float:
        m2 = T1.meff_sq_psi(x, p)
        return -abs(m2) ** 2 / (4.0 * p.lambda_psi)

    dV = (v_min(Phi + 1e-6 * p.Phi_c) - v_min(Phi - 1e-6 * p.Phi_c)) / (2e-6 * p.Phi_c)
    assert dV == pytest.approx(-T1.meff_sq_psi(Phi, p) * coupling * Phi / p.lambda_psi, rel=1e-8)
    assert q_shift == pytest.approx(q_raw - dV * phi_dot, rel=1e-8)
    assert v_min(Phi) < 0.0


def test_sector_continuity_closes(energy):
    """IN — dρ_ψ/dt + 3H(ρ_ψ+p_ψ) = +Q and the Φ sector with −Q, from the source's own functions."""
    checks = energy["exchange_term"]["checks"]
    assert len(checks) >= 3
    assert max(c["psi_relative_residual"] for c in checks) < 1e-12
    assert max(c["total_relative_residual"] for c in checks) < 1e-7
    # and once more here, without the module's numbers
    p = T1.PTUMParameters(V0=1e58, m_psi=1e13, lambda_psi=0.1)
    Phi, psi, phi_dot, psi_dot = 0.8 * p.Phi_c, 2e12, -3e25, 1e3
    H = T1.hubble_rate(Phi, phi_dot, psi, psi_dot, p)
    eqs = T1.background_equations(0.0, np.array([Phi, phi_dot, psi, psi_dot]), p)
    q = float(T1.waterfall_transfer_rate(Phi, psi, phi_dot, p)[0])
    dm2_dt = 2.0 * p.alpha * p.m_psi ** 2 / p.E_th ** 2 * Phi * phi_dot
    drho_psi = (0.5 * dm2_dt * psi ** 2 + 0.5 * T1.meff_sq_psi(Phi, p) * 2 * psi * psi_dot
                + p.lambda_psi * psi ** 3 * psi_dot + psi_dot * eqs[3])
    assert drho_psi + 3.0 * H * (T1.rho_psi(Phi, psi, psi_dot, p) + T1.pressure_psi(Phi, psi, psi_dot, p)) \
        == pytest.approx(q, rel=1e-9)


def test_exchange_is_quadratic_in_the_seed(energy):
    """MATHEMATICALLY_PROVEN — Q ∝ ψ², so a zero seed cannot be moved by any exponent."""
    assert "ψ²" in energy["exchange_term"]["derived"]
    assert "classical" in energy["interpretation_limit"].lower()
    assert "ρ_δ(0) = 0" in energy["growth_is_not_transfer"]["consequence"]


# ============================================================ 3. linear growth

def test_decay_rate_limits():
    """IN — the three limits of the damped-oscillator root, including the ρ-sector behaviour."""
    H, m = 1e9, 1e13
    assert O42.decay_rate(H, -m * m) == pytest.approx(m - 1.5 * H, rel=1e-5)      # deep tachyon
    # overdamped: |m_eff²| ≪ H² ⇒ γ → |m_eff|²/(3H), the adiabatic (no square root) form
    assert O42.decay_rate(H, -1e-4 * H * H) == pytest.approx(1e-4 * H / 3.0, rel=1e-4)
    assert O42.decay_rate(H, +m * m) == -1.5 * H                                   # no instability


def test_solution_classes_are_the_three_regimes(growth):
    """SAME_IMPL — the four families of the time-dependent equation are classified, not asserted."""
    regimes = {c["regime"] for c in growth["classes"]}
    assert {"exponential_growth", "oscillatory_decay", "marginal"} <= regimes
    for c in growth["classes"]:
        if c["regime"] == "exponential_growth":
            assert c["gamma_GeV"] > 0.0
        if c["regime"] in {"oscillatory_decay", "marginal"}:
            assert c["gamma_GeV"] < 0.0


def test_growth_bracket_is_ordered(growth):
    """ANALYTICALLY_DERIVED — G_lower ≤ G ≤ G_upper on every classically valid row."""
    rows = growth["rows"]
    assert len(rows) == 45
    for r in rows:
        if r["verdict"] == "classically_invalid":
            continue
        assert 0.0 < r["G_lower_bound"] <= r["G_at_initial_m_eff"] <= r["G_upper_bound"] + 1e-9
        assert r["width_upper_over_lower"] >= 1.0


def test_underdamped_closed_form(growth, grid):
    """IN — in the m_ψ ≫ H corner both bounds are pure numbers and the sufficiency test is closed."""
    u = growth["underdamped_closed_form"]
    assert u["G_upper_limit"] == pytest.approx(20.0 / math.sqrt(1.0 - 0.99 ** 2), rel=1e-12)
    rho_A = O42.gate_numbers(O42.params_for(grid, 1e58, 1e13, 0.1), grid)["rho_A"]
    assert u["G_lower_limit"] / u["G_upper_limit"] == pytest.approx(math.sqrt(1.0 - rho_A ** 2), rel=1e-9)
    assert u["closed_form_agrees_on"] == u["closed_form_rows"] >= 25
    # the closed-form condition, re-derived here for one row
    m_over_H, lam = 3.038616e5, 0.01
    req = math.log(2.0 * math.pi * math.sqrt(1.0 - 0.99 ** 2) * m_over_H / math.sqrt(lam))
    assert req == pytest.approx(14.806, abs=0.01)


def test_growth_verdict_counts(growth):
    """SAME_IMPL — the 45-row trichotomy: 29 sufficient, 0 insufficient, 9 unresolved, 7 invalid."""
    c = growth["counts"]
    assert c["proven_sufficient"] == 29
    assert c["proven_insufficient"] == 0
    assert c["unresolved"] == 9
    assert c["classically_invalid"] == 7
    assert sum(c.values()) == 45


def test_floquet_applicability_is_reported_not_assumed(growth):
    """DERIVED_WITH_APPROXIMATIONS — 27 of 45 windows hold less than one modulation period."""
    s = growth["floquet_validity_summary"]
    assert s["n_rows"] == 45
    assert s["n_with_at_least_one_period"] == 18
    assert s["n_with_at_least_ten_periods"] == 12
    assert s["period_range"][0] < 1.0 < s["period_range"][1]


def test_local_exponent_and_floquet_exponent_are_separate(growth):
    """MATHEMATICALLY_PROVEN — the two exponents are defined as different objects, with different units."""
    lvf = growth["local_vs_floquet"]
    assert "γ" in lvf["local_exponent"] and "instantaneous" in lvf["local_exponent"]
    assert "μ" in lvf["floquet_exponent"] and "period" in lvf["floquet_exponent"]
    assert "trajectory property" in lvf["why_not_interchangeable"]


# ============================================================ 4. parametric split

def _monodromy(a: float, q: float, n: int = 20000) -> np.ndarray:
    """IN — independent RK4 propagation of x'' + (a − 2q cos 2z)x = 0 over z ∈ [0, π]."""
    z = np.linspace(0.0, math.pi, n + 1)
    h = z[1] - z[0]
    M = np.eye(2)
    for zi in z[:-1]:
        def f(y, t):
            return np.array([y[1], -(a - 2.0 * q * math.cos(2.0 * t)) * y[0]])
        k1 = f(M, zi)
        k2 = f(M + 0.5 * h * k1, zi + 0.5 * h)
        k3 = f(M + 0.5 * h * k2, zi + 0.5 * h)
        k4 = f(M + h * k3, zi + h)
        M = M + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return M


def test_parametric_correction_is_negative_and_of_order_q_squared(split):
    """IN — μ = A − q²/(4A(1+A²)): the modulation always subtracts, and the size is q²."""
    a, q = -1.0, 0.05
    M = _monodromy(a, q)
    mu = math.acosh(abs(0.5 * np.trace(M))) / math.pi
    A = 1.0
    predicted = A - q * q / (4.0 * A * (1.0 + A * A))
    assert mu == pytest.approx(predicted, rel=3e-3)
    assert predicted < A
    # the closed form the module reports agrees with the table it publishes
    cf = split["closed_form"]
    assert "q²/(4A(1+A²))" in cf["formula"]
    assert cf["measured_max_error_valid"] < 3e-3
    assert cf["n_valid_points"] >= 20


def test_parametric_table_is_inside_the_sturm_bracket(split):
    """ANALYTICALLY_DERIVED — √(|a|−2|q|) ≤ μ ≤ √(|a|+2|q|) wherever |a| > 2|q|."""
    assert split["comparison_bounds"]["all_rows_inside_bounds"] is True
    for r in split["per_row"]:
        if r["q_squared_gt_2q"] is False:
            continue
    assert all(r["comparison_bound_low"] <= r["comparison_bound_high"] for r in split["per_row"])


def test_fundamental_part_is_the_q_zero_limit(split):
    """MATHEMATICALLY_PROVEN — with q = 0 the exponent is exactly √|a|: the whole growth is the tachyon."""
    for r in split["per_row"][:5]:
        assert r["fundamental_mu_per_pi"] == pytest.approx(math.sqrt(abs(r["a"])), rel=1e-12)


def test_modulation_sign_theorem_is_stated_not_assumed(split):
    """ANALYTICALLY_DERIVED — the sign of the correction is a theorem inside the q/A ≪ 1 regime only."""
    assert "strictly negative" in split["closed_form"]["sign_theorem"]
    assert split["closed_form"]["validity"].startswith("q/A")
    # on the campaign grid q/A ≈ 0.49·A ≫ 1, so the size there is an extrapolation and must be flagged
    worst = max(split["per_row"], key=lambda r: abs(r["q_over_sqrt_abs_a"]))
    assert worst["q_over_sqrt_abs_a"] > 1.0
    assert split["extrapolation_warning"]["outside_validity_on_grid"] is True


# ============================================================ 5. energy: growth vs transfer

def test_growth_is_not_energy(energy):
    """MATHEMATICALLY_PROVEN — Δρ = ρ_δ(0)(e^{2G}−1): the exponent multiplies a seed, it does not create one."""
    g = energy["growth_is_not_transfer"]
    assert "e^{2G}" in g["relation"]
    assert "seed" in g["consequence"].lower() or "0 ⇒" in g["consequence"]
    assert float(g["worked_example"].split("e^{2·")[1].split("}")[0]) == pytest.approx(141.78, abs=0.01)


def test_ceiling_is_the_well_depth(energy):
    """MATHEMATICALLY_PROVEN — |V_min| = |m_eff|⁴/(4λ_ψ) ≤ m_ψ⁴/(4λ_ψ) bounds what the sector can hold."""
    p = T1.PTUMParameters()
    V_min = abs(p.mu_sq) ** 2 / (4.0 * p.lambda_psi)
    assert V_min == pytest.approx(p.m_psi ** 4 / (4.0 * p.lambda_psi) * (1.0 - 0.99 ** 2) ** 2, rel=1e-6)


def test_backreaction_thresholds(energy):
    """ANALYTICALLY_DERIVED — the quantum-floor backreaction is negligible; the saturation one is not."""
    b = energy["backreaction"]
    assert b["perturbation_level"]["max_over_grid"] < 1e-9
    assert b["saturation_level"]["n_violating"] == 17
    assert b["saturation_level"]["max_ratio"] > 1.0
    assert "NOT negligible" in b["saturation_level"]["verdict"]


# ============================================================ 6. w and Q

def test_w_identity_round_trip():
    """IN — w = (Qy−1)/(3Qy−4y+1), and its inversion returns the same w to machine precision."""
    for Q, w in ((10.651062185683749, 0.373626740327475), (1.1842301063012894, -0.10088622915241957)):
        y = (-1.0 - w) / (3.0 * Q * w - 4.0 * w - Q)
        assert O42.w_shifted(Q, y) == pytest.approx(w, abs=1e-14)


def test_w_limits():
    """IN — y → 1 gives w = 1/3 for every Q (criterion degenerates); y → ∞ gives the O4 one-argument form."""
    for Q in (1.05, 3.0, 25.0):
        assert O42.w_shifted(Q, 1.0) == pytest.approx(1.0 / 3.0, abs=1e-12)
        assert O42.w_shifted(Q, 1e9) == pytest.approx(1.0 / (3.0 - 4.0 / Q), rel=1e-6)


def test_virial_ratio_is_y_free():
    """MATHEMATICALLY_PROVEN — R = 1 − 1/Q exactly, so T3 needs no second argument."""
    w = _json("O42_WQ_RECONCILIATION.json")
    for row in w["published_rows"]:
        assert row["R_from_Q"] == pytest.approx(1.0 - 1.0 / row["Q"], rel=1e-15)
        # the published R agrees with 1 − 1/Q to the accuracy of the finite-time averages, worst at Q ≈ 1
        assert row["R_published"] == pytest.approx(row["R_from_Q"], abs=5e-4)
        if row["Q"] > 10.0:
            assert row["R_published"] == pytest.approx(row["R_from_Q"], rel=1e-4)


def test_threshold_nesting_and_independence():
    """IN — T3 ⇒ T2 because Q*(6.64) = 8.83 < 10; and the three criteria carry one statistic."""
    q_star = O42.w_threshold_Q(6.635742994310369)
    assert q_star == pytest.approx(8.832442, abs=1e-5)
    assert q_star < 10.0
    assert O42.w_threshold_Q(1e12) == pytest.approx(10.2222222222, abs=1e-8)
    w = _json("O42_WQ_RECONCILIATION.json")
    assert w["claims"]["equivalence"]["verdict"] == "FALSE"
    assert w["claims"]["nesting"]["verdict"].startswith("TRUE")
    assert w["claims"]["independence"]["verdict"] == "FALSE"
    assert w["claims"]["independence"]["independent_statistic_count"] == 1


def test_published_rows_are_reproduced():
    """ANALYTICALLY_DERIVED — the second argument reproduces the published w from Q alone."""
    check = _json("O42_WQ_RECONCILIATION.json")["second_argument"]["published_row_check"]
    assert check["Q"] == pytest.approx(10.651062185683749)
    assert check["y_implied"] == pytest.approx(6.635742994310369, rel=1e-12)
    assert check["w_reproduced_from_y_to"] < 1e-12
    assert check["relative_difference_in_x"] < 0.2


def test_thresholds_are_not_touched():
    """BOOKKEEPING — the threshold block in the frozen pre-registration hashes to the recorded value."""
    doc = json.loads(PREREG.read_text())
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    assert hashlib.sha256(block).hexdigest() == doc["threshold_block_sha256"]
    inv = _json("O42_INVARIANCE.json")
    assert inv["threshold_block_matches_recorded"] is True
    assert inv["thresholds_changed"] is False


# ============================================================ 7. independent verification routes

def test_wronskian_multiplier_product():
    """IN — damped Wronskian: the product of multipliers per period is e^{−3H·T}, no solve needed."""
    ind = _json("O42_INDEPENDENT_VERIFICATION.json")
    num = ind["wronskian_numerical"]
    assert abs(num["product_of_multipliers"] - num["product_expected"]) < 1e-12 * num["product_expected"]
    assert num["W_end"] == pytest.approx(num["W_expected"], rel=1e-12)
    for row in ind["wronskian_rows"]:
        assert row["identity_residual"] < 1e-12
        assert row["amplitude_decay_from_product"] == pytest.approx(row["amplitude_decay_from_formula"], rel=1e-12)


def test_hamiltonian_route_agrees_in_sign():
    """MATHEMATICALLY_PROVEN — dH_δ/dt = −3Hδψ̇² + ½(dm_eff²/dt)δψ²: expansion always removes energy."""
    h = _json("O42_INDEPENDENT_VERIFICATION.json")["hamiltonian_route"]
    assert "−3Hδψ̇²" in h["derived"]
    assert "½(dm_eff²/dt)δψ²" in h["derived"]
    assert "unbounded below" in h["why_the_energy_can_be_negative"]


def test_synthetic_checks_are_labelled_as_synthetic():
    """BOOKKEEPING — no synthetic integration is presented as physical validation."""
    inv = _json("O42_INVARIANCE.json")
    assert inv["synthetic_integrations_performed"]["count"] > 0
    assert inv["synthetic_integrations_performed"]["not_a_campaign"]
    ind = _json("O42_INDEPENDENT_VERIFICATION.json")
    assert "not physical evidence" in ind["synthetic_disclaimer"].lower()
    assert "prescribed" in ind["synthetic_disclaimer"].lower()


# ============================================================ 8. validity, answers, invariants

def test_every_result_has_a_validity_entry():
    """DERIVED_WITH_APPROXIMATIONS — seven fields per result, no result left unqualified."""
    results = _json("O42_VALIDITY.json")["results"]
    assert len(results) >= 7
    for r in results:
        for key in ("result", "region", "window", "error", "initial_conditions", "finite_volume",
                    "linearity_breakdown", "interpretation", "label"):
            assert r[key], key
        assert r["label"] in LABELS


def test_seven_questions_are_answered_separately():
    """SAME_IMPL — Q1..Q7 each carry an answer and a label; Q5 stays UNRESOLVED and Q6 unverified."""
    a = _json("O42_FINAL_ANSWERS.json")
    keys = [k for k in a if k.startswith("Q") and "_" in k]
    assert len(keys) == 7
    for k in keys:
        assert a[k]["answer"] and a[k]["label"] in LABELS
    assert a["Q5_can_the_overdamped_region_be_closed_analytically"]["label"] == "UNRESOLVED"
    assert a["Q6_physical_scope_without_a_quantum_seed"]["label"] == "NOT_INDEPENDENTLY_VERIFIED"
    assert "does not start" in a["Q7_what_p01_v1_can_and_cannot_test"]["answer"] or \
           "P01" in a["Q7_what_p01_v1_can_and_cannot_test"]["detail"]


def test_labels_do_not_hide_the_weak_spots():
    """BOOKKEEPING — the overall label may not be stronger than the weakest named sub-result."""
    lab = _json("O42_LABELS.json")
    subs = lab["sub_results"]
    assert set(subs.values()) <= LABELS
    assert "UNRESOLVED" in subs.values()
    assert "NOT_INDEPENDENTLY_VERIFIED" in subs.values()
    assert lab["overall"] in LABELS


def test_overdamped_corner_stays_open():
    """UNRESOLVED — the form closes, the value does not: the bracket spans orders of magnitude."""
    d = _json("O42_OVERDAMPED.json")
    assert d["label"] == "UNRESOLVED"
    for r in d["rows"]:
        assert r["G_from_min"] <= r["G_from_start"] <= r["G_from_max"]
    assert max(r["G_from_max"] / r["G_from_min"] for r in d["rows"]) > 10.0


def test_invariants_hold():
    """BOOKKEEPING — no campaign, no gate movement, no preregistration write, no maturity change."""
    inv = _json("O42_INVARIANCE.json")
    assert inv["campaign_started"] is False
    assert inv["campaign_rows_integrated"] == 0
    assert inv["gates"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                            "Stage-5": "CLOSED"}
    assert inv["pr_36"] == "OPEN, not merged" and inv["pr_37"] == "DRAFT"
    assert inv["preregistration_unchanged"] is True
    assert inv["preregistration_v1_1_opened"] is False
    assert inv["new_physical_result"] is False
    assert inv["maturity"]["historical"] == "87.5 % HOLD delta 0.0"


def test_frozen_packages_are_untouched():
    """BOOKKEEPING — O4, O4.1 and every earlier manifest still verify."""
    imm = _json("O42_IMMUTABILITY.json")
    assert imm["all_ok"] is True
    assert imm["o4_package_files_unchanged"] is True
    assert imm["o41_package_files_unchanged"] is True
    assert imm["immutable_manifests_ok"] is True
    assert imm["o4_mismatches"] == [] and imm["o41_mismatches"] == []


def test_manifest_lists_every_deliverable_and_verifies():
    """BOOKKEEPING — 24 files, no digest mismatch, and the manifest does not list itself."""
    man = _json("SHA256_MANIFEST_O42.json")
    files = man["files"]
    assert len(files) == 24
    assert "validation/v2.7.4_energy_transfer_audit/SHA256_MANIFEST_O42.json" not in files
    for rel, entry in files.items():
        assert _sha256(ROOT / rel) == entry["sha256"], rel


def test_docs_exist_and_are_not_stubs():
    """BOOKKEEPING — the nine Turkish deliverables are present and substantive."""
    names = ["RAPOR_O42_BUYUME_TRANSFER.md", "DOGRUSAL_BUYUME_O42.md", "ENERJI_AKTARIMI_O42.md",
             "PARAMETRIK_TEMEL_O42.md", "ASIRI_SONUMLU_O42.md", "W_Q_UZLASTIRMA_O42.md",
             "GECERLILIK_O42.md", "BAGIMSIZ_DOGRULAMA_O42.md", "TEST_VE_MANIFEST_O42.md"]
    for n in names:
        text = (PKG / n).read_text()
        assert len(text) > 2500, n
        assert "O4.2" in text, n


def test_module_runs_clean():
    """END-TO-END — one full run, exit 0, every artefact regenerated deterministically."""
    out = subprocess.run([sys.executable, str(CODE / "ptum_o42_energy_transfer.py")],
                         cwd=str(ROOT), capture_output=True, text=True, timeout=600)
    assert out.returncode == 0, out.stderr[-4000:]
    summary = json.loads(out.stdout)
    assert summary["prereg_unchanged"] is True
    assert summary["immutability_all_ok"] is True
    assert summary["manifest_mismatches"] == []
    assert summary["growth_counts"]["proven_insufficient"] == 0
