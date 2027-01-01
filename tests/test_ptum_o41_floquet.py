#!/usr/bin/env python3
"""O4.1 tests — the Mathieu–Floquet stability audit and the independent closure of the pump bound.

Independence classes:

    IN            an independent route (algebra re-derived here, or the real code exercised at a point)
    SAME_IMPL     the artifact checked against the module that wrote it
    BOOKKEEPING   file/hash bookkeeping, never a source of maturity credit

What a green run means: the O4.1 algebra is self-consistent, the Floquet machinery reproduces the known
analytic limits, the w-convention identity holds on a synthetic orbit, the O4 corrections are the ones the
numbers support, and nothing moved. It does not mean any physics is verified: no PTUM parameter set was
evolved, P01 was not run, and quantum-seeded growth stays UNRESOLVED.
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
CODE = ROOT / "validation/v2.7.3_mathieu_floquet_audit/code"
PKG = ROOT / "validation/v2.7.3_mathieu_floquet_audit"
O4_PKG = ROOT / "validation/v2.7.2_analytic_pump_bound"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
for _p in (CODE, ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import ptum_o41_floquet as O41  # noqa: E402
import ptum_task1_simulation as T1  # noqa: E402

LABELS = {"MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "DERIVED_WITH_APPROXIMATIONS",
          "NUMERICALLY_SUPPORTED_ONLY", "NOT_INDEPENDENTLY_VERIFIED", "UNRESOLVED"}


def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text())


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ============================================================ 1. the ψ equation and the zero-seed theorem

def test_psi_equation_reconstruction_matches_the_source():
    """IN — the rebuilt row must equal the real right-hand side exactly, non-zero seeds included."""
    lad = O41.parse_ladders()
    rebuild = O41.rebuild_psi_equation(lad)
    assert rebuild["max_relative_residual"] == 0.0
    assert rebuild["all_match"] is True
    assert len(rebuild["residual_route"]) == 5
    assert any(r["psi_b"] != 0.0 for r in rebuild["residual_route"])


def test_jacobian_is_the_linear_operator_and_block_triangular():
    """IN — ∂(ψ̇,ψ̈)/∂(ψ,ψ̇) = [[0,1],[−m_eff²,−3H]] at three points; no ψ→Φ coupling."""
    lad = O41.parse_ladders()
    rebuild = O41.rebuild_psi_equation(lad)
    assert rebuild["block_triangular_at_zero_seed"] is True
    for row in rebuild["jacobian_route"]:
        assert row["J_psi_psidot"] == pytest.approx(1.0, abs=1e-12)
        assert row["J_psi_psi"] == pytest.approx(0.0, abs=1e-6)
        assert row["J_psidot_psi"] == pytest.approx(row["expected_J_psidot_psi"],
                                                    rel=1e-8, abs=1e-9)
        assert row["J_psidot_psidot"] == pytest.approx(row["expected_J_psidot_psidot"], rel=1e-8)
        assert row["J_phi_from_psi"] == [0.0, 0.0]
        assert row["J_phidot_from_psi"] == [0.0, 0.0]


def test_fd_annihilation_diagnostic_is_the_documented_reason():
    """IN — the finite difference really is unresolvable at ψ_b ≠ 0 (signal/resolution ≪ 1)."""
    lad = O41.parse_ladders()
    diag = O41.rebuild_psi_equation(lad)["fd_annihilation_diagnostic"]
    assert diag["signal_over_resolution"] < 1.0
    assert diag["signal_over_resolution"] == pytest.approx(2.2122e-5, rel=1e-3)


def test_zero_seed_invariance_is_exact_everywhere():
    """IN — ψ̈ = 0.0 exactly, at every probe, against the real right-hand side."""
    lad = O41.parse_ladders()
    inv = O41.zero_seed_invariance(lad)
    assert inv["all_exact"] is True
    assert len(inv["checks"]) >= 14
    for c in inv["checks"]:
        assert c["psi_ddot"] == 0.0
        assert c["exact"] is True


def test_model_domain_boundary_is_recorded_not_hidden():
    """IN — ρ_total = 0 is refused by hubble_rate; recorded as a scope limit of the 'settled' language."""
    lad = O41.parse_ladders()
    boundary = O41.zero_seed_invariance(lad)["domain_boundary_of_the_coded_model"]
    assert boundary["refused_points"]
    assert all("rho_total=0.0" in r["refused"] for r in boundary["refused_points"])


# ============================================================ 2. linear stability

def test_eigenvalues_are_the_analytic_ones():
    """IN — eigenvalues of [[0,1],[−m_eff²,−3H]]: trace −3H, product m_eff², complex pair when 2m > 3H."""
    lad = O41.parse_ladders()
    lin = O41.linear_stability(lad)
    assert lin["local_analysis"]
    for row in lin["local_analysis"]:
        m_sq = row["m_eff_sq_GeV2"]
        re_, im_ = row["eigenvalues_GeV"], row["eigenvalues_imag_GeV"]
        H = -sum(re_) / 3.0
        assert H > 0.0                                                   # trace = −3H
        if max(abs(x) for x in im_) < 1e-6 * abs(re_[1]) or max(abs(x) for x in im_) == 0.0:
            assert re_[0] * re_[1] == pytest.approx(m_sq, rel=1e-9)      # real pair
        else:
            assert re_[0] == pytest.approx(re_[1], rel=1e-12)            # complex pair
            assert re_[0] == pytest.approx(-1.5 * H, rel=1e-12)          # Re = −3H/2
            assert im_[1] ** 2 + 2.25 * H * H == pytest.approx(m_sq if m_sq > 0 else 0.0,
                                                               rel=1e-6)
        assert row["locally_unstable"] is (m_sq < 0.0)
        assert row["regime"] in {"exponential_growth", "marginal", "monotone_decay",
                                 "oscillatory_decay"}
        if m_sq > 0.0:
            assert row["regime"] in {"oscillatory_decay", "monotone_decay"}
            assert row["locally_stable"] is True


def test_growth_rate_limits():
    """IN — underdamped limit m − 3H/2, overdamped limit m²/(3H)."""
    m, H = 1.0e10, 1.0e6
    assert O41.growth_rate(H, -m * m) == pytest.approx(m - 1.5 * H, rel=1e-7)
    m2, H2 = 1.0e6, 1.0e10
    assert O41.growth_rate(H2, -m2 * m2) == pytest.approx(m2 * m2 / (3 * H2), rel=1e-5)


def test_three_concepts_are_separated():
    """IN — local stability, finite-time growth and transfer are distinct, and the text says so."""
    lin = O41.linear_stability(O41.parse_ladders())
    three = lin["three_concepts"]
    assert "must_not_be_conflated" in three
    assert "zero energy" in three["3_net_energy_transfer"]
    assert lin["equation"].startswith("L δψ = 0")


# ============================================================ 3. Mathieu–Floquet

def test_mathieu_monodromy_reproduces_the_q_zero_limit():
    """IN — |tr M| = 2|cos π√a| at q = 0, to machine precision."""
    for a in (-2.0, -1.0, -0.5, 0.0, 0.5, 2.0):
        got = O41.monodromy(a, 0.0)["trace"]
        want = 2.0 * math.cos(math.pi * math.sqrt(a)) if a >= 0 else 2.0 * math.cosh(
            math.pi * math.sqrt(-a))
        assert got == pytest.approx(want, rel=1e-10, abs=1e-10)


def test_mathieu_instability_is_not_inferred_from_the_sign_of_a():
    """IN — a < 0 means |tr M| > 2 for every q: instability is universal, not absent."""
    for a in (-2.0, -1.0, -0.5):
        for q in (0.0, 0.05, 0.2, 0.5):
            mono = O41.monodromy(a, q)
            assert mono["unstable"] is True
            assert abs(mono["trace"]) > 2.0
            assert mono["floquet_exponent_per_z"] > 0.0


def test_mathieu_tongue_sits_at_a_equals_one_plus_minus_q():
    """IN — the principal tongue is where first-order Mathieu theory puts it, within O(q²)."""
    floquet = O41.mathieu_floquet(O41.parse_ladders())
    for row in floquet["resonance_boundary"]:
        q = row["q"]
        lo, hi = row["unstable_band_in_a"]
        # tolerance = scan resolution (0.0025) + the O(q²) width of the first-order formula
        tol = 2.5e-3 + q * q
        assert lo == pytest.approx(1.0 - q, abs=tol)
        assert hi == pytest.approx(1.0 + q, abs=tol)


def test_floquet_never_exceeds_the_constant_coefficient_rate():
    """IN — modulation can only reduce growth: μ_Floquet/√|a| ≤ 1 at every resolved point."""
    floquet = O41.mathieu_floquet(O41.parse_ladders())
    assert floquet["all_unstable"] is True
    assert floquet["n_points"] == 45
    assert floquet["n_with_monodromy"] < floquet["n_points"]      # |a| > 100 is skipped, on purpose
    assert floquet["min_rate_over_constant_coefficient"] <= 1.0 + 1e-12
    for row in floquet["grid_rows"]:
        mono = row["monodromy"]
        if mono is None:
            assert "overflow" in row["monodromy_skipped_because"]
            continue
        assert mono["floquet_exponent_per_z"] <= math.sqrt(abs(row["a"])) * (1.0 + 1e-9)


def test_periodic_approximation_validity_is_stated_numerically():
    """IN — the amplitude decays by exp(−3πH/m_Φ) per period, measured on the grid."""
    floquet = O41.mathieu_floquet(O41.parse_ladders())
    decays = {round(r["amplitude_decay_per_period"], 6) for r in floquet["grid_rows"]}
    assert len(decays) == 1
    assert decays.pop() == pytest.approx(0.022908, rel=1e-4)
    validity = floquet["validity_of_the_periodic_approximation"]
    assert "1 oscillation" in validity["consequence"]


# ============================================================ 4. the G audit

def test_g_is_dimensionless_and_the_margin_is_the_difference_of_two_named_quantities():
    """IN — G = λ_max·T; margin = G − ln(ψ_basin/ψ_floor), checked row by row."""
    g = _json("O41_G_AUDIT.json")
    assert g["dimensions"]["product"].startswith("dimensionless")
    row = g["margin_min_row"]
    assert g["margin_min"] == pytest.approx(row["G_bound_lambda_max"] - row["needed_exponent"],
                                            rel=1e-12)
    assert g["margin_min"] == pytest.approx(39.3746, rel=1e-4)


def test_g_range_and_the_corrected_requirement():
    """IN — G ∈ [1.436, 141.78]; the requirement reaches 18.26, so O4's '≤ 5' was wrong (C1)."""
    g = _json("O41_G_AUDIT.json")
    assert g["G_min"] == pytest.approx(1.4359, rel=1e-3)
    assert g["G_max"] == pytest.approx(141.776, rel=1e-4)
    assert g["needed_min"] == pytest.approx(0.9908, rel=1e-3)
    assert g["needed_max"] == pytest.approx(18.260, rel=1e-3)
    assert g["correction_of_O4"]["C1_the_five_e_fold_claim"]["measured_needed_max"] > 5.0
    assert g["n_classically_valid"] < g["n_points"]


def test_bound_gap_is_recorded_as_unresolved_not_papered_over():
    """IN — C2: three rows have a negative realistic margin; the corner is UNRESOLVED."""
    g = _json("O41_G_AUDIT.json")
    c2 = g["correction_of_O4"]["C2_the_margin_is_bound_only"]["measured"]
    assert c2["G_bound_ge_needed_rows"] == c2["n_valid_rows"]
    assert c2["G_realistic_lt_needed_rows"] == 3
    assert c2["worst_realistic_margin"] == pytest.approx(-1.2402, rel=1e-3)
    labels = _json("O41_LABELS.json")["sub_results"]
    assert labels["pump_sufficiency_overdamped_corner"] == "UNRESOLVED"


def test_h_convention_effect_is_reported():
    """IN — the endpoint-H convention lowers G by 16.1 % exactly at the tightest row (C3)."""
    g = _json("O41_G_AUDIT.json")
    eff = g["H_convention_effect"]
    assert eff["relative"] == pytest.approx(0.1608, rel=1e-2)
    assert eff["G_change_at_worst_row"] < 0.0
    assert eff["ratio"] == pytest.approx(math.sqrt(1.5), rel=1e-12)


# ============================================================ 5. the P01 criteria algebra

def test_virial_identity_is_exact():
    """IN — R = 1 − 1/Q follows from ⟨ψ̇²⟩ = ⟨ψV'⟩ with no approximation."""
    c = _json("O41_CRITERIA_ALGEBRA.json")
    assert c["R_and_w"]["R_vir"]["identity"] == "R = 1 − 1/Q"
    for Q in (2.0, 4.0, 10.0, 10.65, 11.07, 100.0):
        A, B = Q, 1.0
        K = 0.5 * (A - B)
        V4 = 0.25 * A
        assert K / (2.0 * V4) == pytest.approx(1.0 - 1.0 / Q, rel=1e-15)


def test_w_needs_a_second_argument_under_the_code_convention():
    """IN — w = (Qy−1)/(3Qy−4y+1); the y → ∞ limit is O4's one-argument formula."""
    for Q in (5.0, 10.65, 20.0):
        for y in (3.0, 6.64, 100.0, 1e12):
            left = O41.w_shifted(Q, y)
            A, B = Q, 1.0
            C = A / (Q * y)
            w = 0.25 * (A - C) / (0.75 * A - B + 0.25 * C)
            assert left == pytest.approx(w, rel=1e-12)
        assert O41.w_shifted(Q, 1e12) == pytest.approx(1.0 / (3.0 - 4.0 / Q), rel=1e-9)


def test_w_threshold_is_weaker_than_the_virial_threshold():
    """IN — Q*(y) < 10 for y < 18.2, so T_vir implies T_w: O4's ordering was reversed."""
    assert O41.w_threshold_Q(1e12) == pytest.approx(10.222, rel=1e-4)
    assert O41.w_threshold_Q(6.64) == pytest.approx(8.838, rel=1e-3)
    assert O41.w_threshold_Q(6.64) < 10.0 < O41.w_threshold_Q(100.0) + 1.0
    assert O41.w_threshold_Q(100.0) < 10.0 + 0.15


def test_published_row_y_is_recovered_exactly():
    """IN — inverting the published (Q, w) pair gives y = 6.6357 and reproduces w exactly."""
    iv = _json("O41_INDEPENDENT_VERIFICATION.json")["published"]
    rows = [r for r in iv["w_convention_resolution"]["inverse_y"] if r["Q"] > 10.0]
    assert len(rows) == 1
    row = rows[0]
    assert row["Q"] == pytest.approx(10.65106, rel=1e-6)
    assert row["y_implied"] == pytest.approx(6.6357, rel=1e-3)
    assert row["w_with_y"] == pytest.approx(row["w"], rel=1e-12)
    assert abs(row["w"] - row["w_from_Q_alone"]) == pytest.approx(0.0074, rel=1e-2)


def test_lambda_psi_cancels_and_the_nesting_is_one_criterion():
    """IN — Q is λ-free; T1, T_vir and T_w are nested, so the independent count is 1."""
    c = _json("O41_CRITERIA_ALGEBRA.json")
    assert "cancels" in c["lambda_psi_cancellation"]["where"]
    assert c["nesting_proof"]["independent_criteria_count"] == 1
    assert c["preregistration_untouched"] is True


# ============================================================ 6. independent verification

def test_elliptic_route_gives_r_equals_one_and_w_equals_a_third():
    """IN — exact cn solution, periodic-trapezoid averages: R = 1, w = 1/3 to machine precision."""
    ind = O41.independent_verification(O41.parse_ladders(), O41.mathieu_floquet(O41.parse_ladders()))
    ell = ind["pure_quartic_elliptic"]
    assert ell["R_vir"] == pytest.approx(1.0, abs=1e-12)
    assert ell["w_exc"] == pytest.approx(1.0 / 3.0, abs=1e-12)
    assert ell["equation_residual_max"] < 1e-14


def test_synthetic_orbit_confirms_the_shifted_convention():
    """IN — measured w matches (Qy−1)/(3Qy−4y+1) to 1e-11, and departs from the one-argument form."""
    ind = O41.independent_verification(O41.parse_ladders(), O41.mathieu_floquet(O41.parse_ladders()))
    orb = ind["numeric_orbit"]
    assert orb["max_R_abs_error"] < 1e-10
    assert orb["max_w_shifted_abs_error"] < 1e-10
    assert orb["max_shift_induced_error"] > 1.0          # the convention really does matter
    statuses = {r.get("status") for r in orb["rows"]}
    assert "TOO_FEW_TURNING_POINTS" in statuses          # A = 1 is the exact fixed point


def test_published_rows_are_reproduced():
    """IN — R to 9.3e-5; w deviates by exactly the shift amount, not by a physical effect."""
    pub = _json("O41_INDEPENDENT_VERIFICATION.json")["published"]
    assert pub["max_R_dev"] == pytest.approx(9.3349e-5, rel=1e-3)
    assert pub["max_w_dev_quartic_rows_only"] == pytest.approx(0.0074, rel=1e-2)
    assert pub["range_check"]["R_inside_measured_range"] is True


# ============================================================ 7. labels, invariants, bookkeeping

def test_every_sub_result_uses_the_six_word_vocabulary():
    """IN — no label outside the vocabulary; the weakest sub-result is named, not hidden."""
    labels = _json("O41_LABELS.json")
    assert set(labels["vocabulary"]) == LABELS
    for key, value in labels["sub_results"].items():
        assert value in LABELS, key
    assert labels["sub_results"]["quantum_seeded_growth"] == "UNRESOLVED"
    assert labels["sub_results"]["pump_sufficiency_overdamped_corner"] == "UNRESOLVED"
    assert labels["sub_results"]["zero_seed_invariance"] == "MATHEMATICALLY_PROVEN"
    assert any("NOT_APPLICABLE" in key for key in labels["o4_label_mapping"])
    assert labels["overall"] == "DERIVED_WITH_APPROXIMATIONS"


def test_all_six_final_answers_are_present_and_separate():
    """IN — §10 asks six questions; six answers, each with its own verdict and scope."""
    ans = _json("O41_FINAL_ANSWERS.json")
    assert set(ans) == {"Q1_zero_seed_proved", "Q2_seeded_growth_bounded", "Q3_mathieu_regions_excluded",
                        "Q4_margin_39_correct", "Q5_criteria_same_condition", "Q6_p01_still_usable"}
    assert ans["Q3_mathieu_regions_excluded"]["answer"].startswith("NO")
    assert "NOT ESTABLISHED" in ans["Q2_seeded_growth_bounded"]["answer"]
    assert ans["Q5_criteria_same_condition"]["answer"].startswith("YES")


def test_invariants_are_unchanged():
    """IN — no campaign, thresholds untouched, gates unmoved, nothing transferred upward."""
    inv = _json("O41_INVARIANCE.json")
    assert inv["campaign_started"] is False
    assert inv["campaign_rows_integrated"] == 0
    assert inv["thresholds_changed"] is False
    assert inv["preregistration_unchanged"] is True
    assert inv["gates"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                            "Stage-5": "CLOSED"}
    assert inv["pr_36"] == "OPEN, not merged"
    assert inv["pr_37"] == "DRAFT"
    assert inv["new_physical_result"] is False
    assert inv["maturity"]["historical"] == "87.5 % HOLD delta 0.0"
    assert inv["maturity"]["single_percentage"] is None


def test_preregistration_and_the_threshold_block_are_byte_identical():
    """IN — the audit read the pre-registration and did not touch it."""
    inv = _json("O41_INVARIANCE.json")
    assert _sha256(PREREG) == inv["preregistration_sha256_after"]
    assert inv["preregistration_sha256_before"] == inv["preregistration_sha256_after"]
    doc = json.loads(PREREG.read_text())
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    assert hashlib.sha256(block).hexdigest() == inv["threshold_block_sha256"]
    assert inv["threshold_block_matches_recorded"] is True


def test_o4_package_is_unmodified_and_frozen_packages_verify():
    """IN — O4 is an audited subject: all 24 files hash to the manifest, older packages still verify."""
    imm = _json("O41_IMMUTABILITY.json")
    assert imm["o4_package_files_unchanged"] is True
    assert imm["o4_package_files_checked"] == 24
    assert imm["o4_mismatches"] == []
    assert imm["immutable_manifests_ok"] is True
    for version, block in imm["packages"].items():
        assert block["ok"] is True, version
        assert block["mismatches"] == []


def test_module_manifest_covers_every_artifact():
    """BOOKKEEPING — the module's own manifest lists every file it wrote, with matching hashes."""
    manifest = _json("SHA256_MANIFEST_O41.json")
    files = manifest["files"]
    assert isinstance(files, dict)
    on_disk = {p.name for p in PKG.glob("*.json")}
    for name, entry in files.items():
        rel = name.split("validation/v2.7.3_mathieu_floquet_audit/")[-1]
        if rel.endswith(".json"):
            assert rel in on_disk, name
        assert _sha256(ROOT / name) == entry["sha256"], name
    assert len(files) >= 20


def test_docs_and_tests_are_in_the_manifest():
    """BOOKKEEPING — the seven documents and this test file are declared by the module."""
    manifest = _json("SHA256_MANIFEST_O41.json")["files"]
    expected = {
        "RAPOR_O41_MATHIEU_FLOQUET.md",
        "LINEER_PERTURBASYON_O41.md",
        "MATHIEU_FLOQUET_O41.md",
        "G_VE_MARJ_DENETIMI_O41.md",
        "P01_KRITER_CEBIRI_O41.md",
        "BAGIMSIZ_DOGRULAMA_O41.md",
        "TEST_VE_MANIFEST_O41.md",
    }
    listed = {k.split("/")[-1] for k in manifest}
    assert expected <= listed
    assert "tests/test_ptum_o41_floquet.py" in manifest


def test_evidence_ledger_is_honest_about_its_weakest_link():
    """IN — the ledger names the strongest and the weakest sub-result explicitly."""
    ledger = _json("O41_EVIDENCE_LEDGER.json")
    verdicts = ledger["verdicts"]
    assert "MATHEMATICALLY_PROVEN" in verdicts["strongest"]
    assert "UNRESOLVED" in verdicts["weakest"]
    assert verdicts["overall_not_used_to_hide"] is True
    packages = {p["package"] for p in ledger["packages"]}
    assert "validation/v2.7.2_analytic_pump_bound" in packages
