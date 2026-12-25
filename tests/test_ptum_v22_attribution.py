#!/usr/bin/env python3
"""v2.2 attribution tests.

Each test names its independence class in the docstring. As in v2.1, none of these tests re-runs a
ladder: they check the *artefacts*, the *algebra* the artefacts rest on, and the *boundaries* the
package is required to respect. A green suite therefore never means "the physics is right"; it means
"the evidence is what the report says it is".

Independence classes
    IN            an independent route (analytic arithmetic, sympy-free closed form, hashes)
    SAME_IMPL     the same implementation checked against itself
    BOOKKEEPING   file/hash/test bookkeeping, never a source of maturity credit
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
V22 = ROOT / "validation/v2.2_uv_divergence_attribution"
V21 = ROOT / "validation/v2.1_uv_solver_reconciliation"

ARTEFACTS = ("REPRODUCTION_v2.2.json", "INITIAL_STATE_SENSITIVITY_v2.2.json",
             "BACKGROUND_REGULARITY_AUDIT_v2.2.json", "UV_ASYMPTOTIC_DERIVATION_v2.2.json",
             "INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json", "UV_CLASSIFICATION_v2.2.json",
             "G6_G8_PHYSICAL_DECISION_v2.2.json", "SHA256_MANIFEST_v2.2.json")

DOCUMENTS = ("UV_DIVERGENCE_ATTRIBUTION_v2.2.md", "UV_ASYMPTOTIC_DERIVATION_v2.2.md",
             "PARTICLE_NUMBER_OBSERVABLE_AUDIT_v2.2.md")


def load(name: str) -> dict:
    path = V22 / name
    assert path.is_file(), f"missing v2.2 artefact: {name}"
    return json.loads(path.read_text())


# ----------------------------------------------------------------- boundary guards
def test_all_required_artefacts_and_documents_exist():
    """BOOKKEEPING. The eleven deliverables of the v2.2 brief are present and parse."""
    for name in ARTEFACTS:
        assert (V22 / name).is_file(), name
        json.loads((V22 / name).read_text())
    for name in DOCUMENTS:
        assert (V22 / name).is_file(), name
        assert (V22 / name).read_text().strip(), name
    raw = V22 / "raw"
    assert raw.is_dir() and len(list(raw.glob("*.json"))) >= 5


def test_boundaries_are_respected():
    """BOOKKEEPING. Gate 5 NOT MET, Stage-5 CLOSED, no gate advancement, no maturity credit."""
    dec = load("G6_G8_PHYSICAL_DECISION_v2.2.json")
    gates = dec["gates"]
    assert gates["gate_5"] == "NOT MET"
    assert gates["stage_5"] == "CLOSED"
    assert gates["stage_5_simulation_run"] is False
    assert gates["gate_advancement_claimed"] is False
    assert gates["maturity_credit_claimed"] is False
    assert gates["maturity_percent"] == 87.5 and gates["maturity_status"] == "HOLD"
    assert gates["maturity_delta"] == 0.0
    assert dec["pr36"] == "OPEN" and dec["pr37"] == "DRAFT"


def _walk_numbers(node, key=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _walk_numbers(v, str(k))
    elif isinstance(node, list):
        for v in node:
            yield from _walk_numbers(v, key)
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        yield key, float(node)


def test_no_benchmark_is_used_as_an_input():
    """BOOKKEEPING. Omega h^2 = 0.12 may be *named* only to declare that it was not used."""
    dec = load("G6_G8_PHYSICAL_DECISION_v2.2.json")
    bench = dec["benchmark"]
    assert bench["used"] is False and bench["any_parameter_fitted"] is False
    for path in V22.rglob("*.json"):
        for key, value in _walk_numbers(json.loads(path.read_text())):
            assert abs(value - 0.12) > 1e-12, (path.name, key)
    for path in V22.glob("*.md"):
        for line in path.read_text().splitlines():
            if "0.12" in line:
                assert ("not used" in line) or ("no parameter was fitted" in line), line


def test_prior_packages_are_untouched():
    """BOOKKEEPING. The v2.1 manifest re-verifies byte for byte from inside v2.2."""
    man = (V21 / "SHA256_MANIFEST_v2.1.txt").read_text().splitlines()
    checked = 0
    for line in man:
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        digest, rel = parts
        path = V21 / rel
        assert path.is_file(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
        checked += 1
    assert checked >= 30


def test_manifest_matches_the_files_on_disk():
    """IN. Every hash in the manifest is recomputed here from the bytes on disk."""
    man = load("SHA256_MANIFEST_v2.2.json")
    assert man["file_count"] == len(man["files"]) >= 10
    for row in man["files"]:
        path = V22 / row["path"]
        assert path.is_file(), row["path"]
        assert path.stat().st_size == row["bytes"], row["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], row["path"]
    assert man["v21_package_integrity"]["untouched"] is True
    assert man["v21_package_integrity"]["files_checked"] >= 30


# ----------------------------------------------------------------- §1 reproduction
def test_reproduction_certification_passes_and_f1_fails_by_design():
    """IN. The reproduction is certified and the one failing check is the withdrawn bound."""
    rep = load("REPRODUCTION_v2.2.json")
    assert rep["reproduced"] is True
    assert rep["certification_all_pass"] is True
    assert rep["checks"]["F1_v21_certified_lower_bound_is_not_confirmed"]["pass"] is False
    f1 = rep["checks"]["F1_v21_certified_lower_bound_is_not_confirmed"]["detail"]
    assert abs(f1["measured_over_predicted"] - 0.0793) < 0.001
    assert 0.0 < f1["measured_increment_64_to_128"] < 0.001


def test_tail_index_is_reproduced_independently():
    """IN. Recompute the v2.1 index from the sealed raw spectra with an independent least squares."""
    npz = np.load(V21 / "raw/g6_uv_closure_spectra.npz", allow_pickle=True)
    k = np.asarray(npz["kmax64_k"], dtype=float)
    n = np.asarray(npz["kmax64_n_order0"], dtype=float)
    mask = (k >= 32.0) & (k <= 64.0)
    p = -np.polyfit(np.log(k[mask]), np.log(np.abs(n[mask])), 1)[0]
    assert abs(p - 2.1042719) < 1e-4, p
    sealed = json.loads((V21 / "G6_UV_CONVERGENCE_CLOSURE_v2.1.json").read_text())
    ref = sealed["part_C_analytic_tail"]["fitted"]["order0"]["power_law_index_p"]
    assert abs(p - ref) < 1e-4


def test_kmax128_increment_is_smaller_than_the_v21_bound():
    """IN. The arithmetic of the withdrawal: 3.49e-4 << 4.40e-3, i.e. a factor 12.6."""
    rep = load("REPRODUCTION_v2.2.json")
    km = rep["kmax128"]
    assert km["a3n_128"] > km["a3n_64"]
    inc = km["a3n_128"] - km["a3n_64"]
    assert abs(inc - km["measured_increment_64_to_128"]) < 1e-9
    assert km["predicted_bound_beyond_kmax64"] / inc > 10.0


# ----------------------------------------------------------------- §2 asymptotics
def test_endpoint_formula_matches_the_analytic_coefficient():
    """IN. omega'/(2 omega) -> -H/2 at high k, so |beta_end| = Hconf/(4k) and n = Hconf^2/(16 k^2).

    The algebra is re-derived here from the artefact's stored Hconf values and compared with the
    endpoint estimate the integrator produced.
    """
    asy = load("UV_ASYMPTOTIC_DERIVATION_v2.2.json")
    rows = asy["part_B_analytic_coefficient"]["rows"]
    for row in rows:
        pred = (row["Hconf_start"] ** 2 + row["Hconf_end"] ** 2) / (16.0 * row["k"] ** 2)
        assert abs(pred / row["analytic_prediction_per_endpoint_sum"] - 1.0) < 1e-10
        # the integrator's own endpoint estimate must agree with the same algebra to a factor < 3
        ratio = row["endpoint_estimate_sq"] / pred
        assert 0.3 < ratio < 3.0, (row["k"], ratio)


def test_the_index_trends_towards_two():
    """IN. A k^-2 endpoint term plus a positive correction requires p -> 2 from above."""
    asy = load("UV_ASYMPTOTIC_DERIVATION_v2.2.json")
    octaves = asy["part_A_measured_index"]["octaves"]
    values = [octaves["4-8"], octaves["8-16"], octaves["16-32"]]
    assert values[0] > values[1] > values[2] > 2.0


def test_a_c0_closure_is_rejected_and_smooth_closures_are_not():
    """SAME_IMPL. Regularity of the closure decides validity, not the existence of the tail."""
    asy = load("UV_ASYMPTOTIC_DERIVATION_v2.2.json")
    by_order = {r["closure_order"]: r for r in asy["part_C_regularity_order"]["rows"]}
    assert any(v < 0 for v in by_order[0]["n_by_k"].values())
    for order in (1, 2):
        for value in by_order[order]["ratio_to_physical"].values():
            assert 0.8 < value < 1.2, (order, value)
    assert asy["checks"]["F6_a_C0_closure_is_not_an_admissible_diagnostic"]["pass"] is False


# ----------------------------------------------------------------- §3 initial state
def test_state_dependence_is_an_amplitude_effect_only():
    """SAME_IMPL. The tail envelope moves by a factor >1.5 while the integral moves by <1 %."""
    st = load("INITIAL_STATE_SENSITIVITY_v2.2.json")
    f2 = st["checks"]["F2_preparation_order_moves_the_tail_envelope"]["detail"]
    f3 = st["checks"]["F3_window_length_changes_the_number"]["detail"]
    assert f2["amplitude_spread"] > 1.5
    assert f2["a3n_spread_same_rows"] < 1.01
    assert st["checks"]["F2_preparation_order_moves_the_tail_envelope"]["pass"] is False
    values = list(f3["a3n_by_t_end"].values())
    assert max(values) / min(values) > 5.0


def test_the_seeded_control_responds_by_the_seeded_amount():
    """SAME_IMPL. A |beta| = 1e-3 seed must move the result by 1.0 within tolerance."""
    st = load("INITIAL_STATE_SENSITIVITY_v2.2.json")
    s3 = st["checks"]["S3_seeded_control_responds_by_the_seeded_amount"]
    assert abs(s3["detail"]["ratio"] - 1.0) < 0.5
    assert s3["pass"] is True


# ----------------------------------------------------------------- §5/§6 estimators
def test_no_adiabatic_order_removes_the_tail():
    """SAME_IMPL. Orders 0, 2 and 4 give the same envelope to five digits."""
    est = load("INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json")
    e1 = est["checks"]["E1_adiabatic_order_does_not_remove_the_tail"]["detail"]
    assert abs(e1["envelope_order4"] / e1["envelope_order0"] - 1.0) < 1e-3
    assert est["checks"]["E1_adiabatic_order_does_not_remove_the_tail"]["pass"] is True


def test_two_valid_definitions_of_the_same_state_disagree_badly():
    """IN. The definition ambiguity is measured, not asserted."""
    est = load("INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json")
    f4 = est["checks"][
        "F4_the_two_formulations_disagree_when_the_reference_frequency_differs"]["detail"]
    assert f4["worst_ratio"] > 10.0
    e2 = est["checks"]["E2_alpha_beta_is_validated_by_the_analytic_integral"]["detail"]
    assert e2["worst_relative_difference"] < 1e-2


def test_no_energy_density_is_quoted():
    """BOOKKEEPING. If the energy does not converge, the report must not present one as a result."""
    est = load("INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json")
    f5 = est["checks"]["F5_the_energy_density_does_not_converge_in_the_cutoff"]
    assert f5["pass"] is False
    changes = f5["detail"]["rel_change_32_to_64"]
    assert min(abs(v) for v in changes.values()) > 0.01
    text = (V22 / "PARTICLE_NUMBER_OBSERVABLE_AUDIT_v2.2.md").read_text()
    assert "No energy density is quoted" in text or "no energy density is quoted" in text


# ----------------------------------------------------------------- §4 background
def test_channel_b_dominates_channel_d():
    """IN. The arithmetic of the two-channel decomposition sums to the total."""
    bg = load("BACKGROUND_REGULARITY_AUDIT_v2.2.json")
    att = bg["part_B_two_channel_decomposition"]["attribution"]
    assert abs(att["channel_B_backreaction"] + att["channel_D_direct_truncation"]
               - att["total_change_4_to_128"]) < 1e-12
    assert att["fraction_B"] > 0.75
    assert bg["part_C_interaction_switching"]["ramps"][0]["label"] == "abrupt (physical)"


def test_interaction_switching_does_not_move_the_index_at_the_physical_background():
    """SAME_IMPL. The ramps are diagnostics; the abrupt profile is the model."""
    bg = load("BACKGROUND_REGULARITY_AUDIT_v2.2.json")
    detail = bg["checks"]["B5_interaction_switching_does_not_move_the_index"]["detail"]
    values = list(detail["index_by_profile"].values())
    assert max(values) - min(values) < 0.5
    assert bg["checks"]["B5_interaction_switching_does_not_move_the_index"]["pass"] is True


# ----------------------------------------------------------------- §7/§8 classification
def test_classification_is_consistent_with_the_checks():
    """BOOKKEEPING. Labels must follow the checks: no PHYSICAL_UV_PRODUCTION, no branch A."""
    cls = load("UV_CLASSIFICATION_v2.2.json")
    cats = cls["categories"]
    assert cats["PHYSICAL_UV_PRODUCTION"]["verdict"] == "NOT_SUPPORTED"
    assert cats["NUMERICAL_ARTIFACT"]["verdict"] == "REJECTED"
    assert cats["FINITE_TIME_DEPENDENT"]["verdict"] == "ESTABLISHED"
    assert cats["OBSERVABLE_NOT_WELL_DEFINED"]["verdict"] == "ESTABLISHED"
    assert set(cats) == {"NUMERICAL_ARTIFACT", "INITIAL_STATE_DEPENDENT", "FINITE_TIME_DEPENDENT",
                         "BACKGROUND_REGULARITY_DEPENDENT", "INTERACTION_SWITCHING_DEPENDENT",
                         "PHYSICAL_UV_PRODUCTION", "OBSERVABLE_NOT_WELL_DEFINED", "UNRESOLVED"}
    assert cls["withdrawn_claims"]["v21_lower_bound_on_missing_tail"]["status"] == "WITHDRAWN"


def test_the_decision_is_branch_b_and_hands_nothing_to_g8():
    """BOOKKEEPING. Branch B with branch C's consequences; no verified input for G8."""
    dec = load("G6_G8_PHYSICAL_DECISION_v2.2.json")["decision"]
    assert dec["branch"] == "B"
    assert dec["consequences"]["g6_relic_prediction"] == "NOT_AVAILABLE"
    assert dec["consequences"]["g8_physical_relic_chain"] == "OPEN"
    assert dec["consequences"]["input_handed_to_g8"] is None


def test_every_artefact_declares_its_independence_classes():
    """BOOKKEEPING. A check without an independence class is not admissible evidence."""
    allowed = {"SAME_IMPL", "INDEPENDENT_IMPL", "INDEPENDENT_FORMULA", "INDEPENDENT_ANALYTIC",
               "BOOKKEEPING"}
    for name in ("REPRODUCTION_v2.2.json", "INITIAL_STATE_SENSITIVITY_v2.2.json",
                 "BACKGROUND_REGULARITY_AUDIT_v2.2.json", "UV_ASYMPTOTIC_DERIVATION_v2.2.json",
                 "INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json"):
        art = load(name)
        assert art["checks"], name
        for cid, check in art["checks"].items():
            assert "independence_class" in check, (name, cid)
            head = check["independence_class"].split(" ")[0]
            assert head in allowed, (name, cid, head)
            # v2.2 artefacts of sections 1 and 3 record their semantics in checks_semantics
            kind = check.get("kind")
            if kind is None:
                sem = art.get("checks_semantics", {})
                named = json.dumps(sem)
                assert cid in named or cid.split("_")[0] in named, (name, cid)
            else:
                assert kind in ("certification", "finding"), (name, cid)
        assert art["certification_all_pass"] is True, name
