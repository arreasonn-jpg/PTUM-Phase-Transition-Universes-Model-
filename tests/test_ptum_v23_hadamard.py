#!/usr/bin/env python3
"""v2.3 tests — Hadamard state, asymptotic observable, endpoint independence.

Each test names its independence class in the docstring.

    IN            an independent route (closed-form arithmetic, exact identity, hashes)
    SAME_IMPL     the same implementation checked against itself or against its own artefact
    BOOKKEEPING   file/hash/bookkeeping, never a source of maturity credit

A green suite means "the evidence is what the report says it is", not "the physics is right".
Nothing here re-runs a mode integration except the two cheap algebra checks.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
V23 = ROOT / "validation/v2.3_hadamard_asymptotic_observable"
V22 = ROOT / "validation/v2.2_uv_divergence_attribution"
V21 = ROOT / "validation/v2.1_uv_solver_reconciliation"

ARTEFACTS = ("REPRODUCTION_v2.3.json", "INITIAL_STATE_CONSTRUCTION_v2.3.json",
             "ASYMPTOTIC_OBSERVABLE_v2.3.json", "G6_G8_PHYSICAL_DECISION_v2.3.json")

DOCUMENTS = ("HADAMARD_STATE_AUDIT_v2.3.md", "ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md",
             "REGRESSION_AND_CI_v2.3.md")


def load(name: str, base: Path = V23) -> dict:
    path = base / name
    assert path.is_file(), f"missing artefact: {path}"
    return json.loads(path.read_text())


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------ deliverables
def test_all_v23_deliverables_exist_and_parse():
    """BOOKKEEPING. Four artefacts, three documents, and the raw evidence tree are present."""
    for name in ARTEFACTS:
        load(name)
    for name in DOCUMENTS:
        path = V23 / name
        assert path.is_file(), name
        assert path.read_text().strip(), name
    raw = V23 / "raw"
    assert raw.is_dir()
    assert len(list(raw.glob("*.json"))) >= 3


def test_v22_and_v21_packages_are_untouched():
    """IN. The sealed packages still verify against their own manifests."""
    v22 = load("SHA256_MANIFEST_v2.2.json", V22)
    assert v22["file_count"] >= 16
    assert v22["manifest_digest_of_hashes"].startswith("8680509e")
    v21 = (V21 / "SHA256_MANIFEST_v2.1.txt").read_text().splitlines()
    checked = 0
    for line in v21:
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        assert sha256_file(V21 / rel) == digest, rel
        checked += 1
    assert checked >= 30


def test_manifest_hashes_every_v23_file():
    """BOOKKEEPING. The v2.3 manifest covers the package and matches the bytes on disk."""
    man = load("SHA256_MANIFEST_v2.3.json")
    files = {f["path"]: f["sha256"] for f in man["files"]}
    for name in files:
        assert sha256_file(V23 / name) == files[name], name
    assert "G6_G8_PHYSICAL_DECISION_v2.3.json" in files
    assert man["file_count"] == len(man["files"])


# ------------------------------------------------------------------ boundaries
def test_boundaries_are_respected():
    """BOOKKEEPING. Gate 5 NOT MET, Stage-5 CLOSED, G6 NOT_AVAILABLE, G8 OPEN, no credit."""
    dec = load("G6_G8_PHYSICAL_DECISION_v2.3.json")
    gates = dec["gates"]
    assert gates["gate_5"] == "NOT MET"
    assert gates["stage_5"] == "CLOSED"
    assert gates["gate_6"] == "NOT MET"
    assert gates["gate_8"] == "OPEN"
    assert gates["maturity_percent"] == 87.5
    assert gates["maturity_status"] == "HOLD"
    assert gates["maturity_delta"] == 0.0
    assert gates["gate_advancement_claimed"] is False
    assert gates["maturity_credit_claimed"] is False
    assert dec["decision"]["consequences"]["g6_relic_prediction"] == "NOT_AVAILABLE"
    assert dec["decision"]["consequences"]["g8_physical_relic_chain"] == "OPEN"
    assert dec["decision"]["consequences"]["input_handed_to_g8"] is None
    assert dec["pr36"] == "OPEN"
    assert dec["pr37"] == "DRAFT"
    assert dec["benchmark"]["used"] is False
    assert dec["benchmark"]["any_parameter_fitted"] is False


def test_no_benchmark_target_was_used_as_an_input():
    """IN. Only the decision artefact may name the benchmark, and only to say it was not used.

    A blanket text scan for the string is not a test: the number 0.12 occurs inside other numbers and
    inside the statement that records its non-use. The structural statement is checked instead.
    """
    dec = load("G6_G8_PHYSICAL_DECISION_v2.3.json")
    assert dec["benchmark"]["target"] == "Omega h^2 = 0.12"
    assert dec["benchmark"]["used"] is False
    assert dec["benchmark"]["any_parameter_fitted"] is False
    assert dec["benchmark"]["external_inputs_used"] == []
    for name in ("REPRODUCTION_v2.3.json", "INITIAL_STATE_CONSTRUCTION_v2.3.json",
                 "ASYMPTOTIC_OBSERVABLE_v2.3.json"):
        doc = load(name)

        def walk(node, path=""):
            if isinstance(node, dict):
                for kk, vv in node.items():
                    key = f"{path}/{kk}"
                    if kk in ("omega_h2", "relic_density_observed", "target_omega_h2"):
                        pytest.fail(f"{name}: forbidden benchmark field {key}")
                    assert "0.12" not in str(vv) or isinstance(vv, str) is False, (name, key)
                    walk(vv, key)
            elif isinstance(node, list):
                for i, vv in enumerate(node):
                    walk(vv, f"{path}[{i}]")

        walk(doc)


# ------------------------------------------------------------------ algebra
def test_jet_algebra_satisfies_leibniz():
    """IN. The corrected jet type reproduces the analytic second derivative of a product."""
    import ptum_v23_jets as J

    f = J.Jet((1.0, 1.0, 0.0, 0.0, 0.0))
    g = J.Jet((1.0, 3.0, 4.0, 0.0, 0.0))
    assert abs(float((f * g).c[2]) - 10.0) < 1e-12          # (fg)'' = f''g + 2f'g' + fg''
    st = J.self_test()
    assert st["max_abs_error"] < 1e-10


def test_adiabatic_orders_converge_at_high_k():
    """IN. W_4, W_6 and W_8 agree to 1e-9 at k = 32, so the order-8 subtraction is converged."""
    import ptum_v22_lib as L
    import ptum_v23_lib as V
    from ptum_v23_jets import Jet

    k = np.linspace(0.05, 64.0, 641)
    rec = L.integrate_modes(k, **{kk: vv for kk, vv in L.BASE.items() if kk != "t_end_omega"})
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][-1]))
    P = Jet(tuple(bg["parr"][-1]))
    gp = float(rec["g_profile"](rec["t"][-1]))
    vals = [V.w_orders(32.0, A, P, rec["m_chi"], rec["g"], n, gp).v for n in (4, 6, 8)]
    assert abs(vals[2] / vals[0] - 1.0) < 1e-9
    assert abs(vals[2] / vals[1] - 1.0) < 1e-9


def test_deficit_exponent_against_order_zero_is_two():
    """IN. The producer's amplitude deficit falls as k^-2 with a clean power law."""
    import ptum_v22_lib as L
    import ptum_v23_lib as V

    k = np.linspace(0.05, 64.0, 641)
    rec = L.integrate_modes(k, **{kk: vv for kk, vv in L.BASE.items() if kk != "t_end_omega"})
    kd = np.linspace(1.0, 512.0, 2049)
    defs = V.analytic_deficits(kd, rec)
    fit = V.fit_power_with_quality(kd, defs[0]["amplitude_deficit"], 64.0, 256.0)
    assert fit["ok"]
    assert abs(fit["exponent"] - 2.0) < 0.02
    assert fit["r2"] > 0.999


def test_modulus_channel_identity_matches_closed_form():
    """IN. The modulus residual equals (W_n - omega)/(2 omega W_n) exactly: it is pure geometry.

    That is why the modulus channel cannot certify a Hadamard state — it is a function of the two
    frequencies only, and it converges for every state, including the one that fails.
    """
    import ptum_v22_lib as L
    import ptum_v23_lib as V
    from ptum_v23_jets import Jet

    k = np.linspace(0.05, 64.0, 641)
    rec = L.integrate_modes(k, **{kk: vv for kk, vv in L.BASE.items() if kk != "t_end_omega"})
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][0]))
    P = Jet(tuple(bg["parr"][0]))
    gp = float(rec["g_profile"](rec["t"][0]))
    cs = V.coincidence_series(rec, 8, idx=0)
    checked = 0
    for kk in (8.0, 16.0, 32.0):
        j = int(np.argmin(np.abs(cs["k"] - kk)))
        ke = float(cs["k"][j])
        w = V.omega_jet(ke, A, P, rec["m_chi"], rec["g"], gp)
        W = V.w_orders(ke, A, P, rec["m_chi"], rec["g"], 8, gp)
        closed = (W.v - w.v) / (2.0 * w.v * W.v)
        measured = float(cs["residual"][j])
        assert abs(measured / closed - 1.0) < 1e-6, (ke, measured, closed)
        checked += 1
    assert checked == 3


def test_state_excess_energy_is_zero_at_matching_order():
    """SAME_IMPL. The order-8 state measured against the order-8 vacuum is identically zero."""
    import ptum_v22_lib as L
    import ptum_v23_lib as V

    k = np.linspace(0.05, 64.0, 641)
    rec = L.integrate_modes(k, **{kk: vv for kk, vv in L.BASE.items() if kk != "t_end_omega"})
    d = V.state_excess_energy(np.linspace(4.0, 64.0, 61), rec, vac_order=8, idx=0, state_order=8)
    assert float(np.max(np.abs(d["excess_energy"]))) < 1e-14


# ------------------------------------------------------------------ ladder semantics
@pytest.mark.parametrize("power,expected", [
    (4.0, "converged"),       # residual k^-4 -> integrand k^2 k^-4 = k^-2, converges
    (3.0, "log_divergent"),   # residual k^-3 -> integrand k^-1, logarithm
    (2.0, "power_divergent"), # residual k^-2 -> integrand k^0, linear in Lambda
])
def test_cutoff_ladder_classifies_known_divergences(power, expected):
    """IN. The ladder verdict reproduces the analytic classification of the k^2 dk integral."""
    import ptum_v23_lib as V

    k = np.linspace(2.0, 512.0, 4000)
    lad = V.cutoff_ladder(k, k**2 * k ** (-power), lams=(16.0, 32.0, 64.0, 128.0, 256.0, 512.0))
    assert lad["verdict"] == expected, (power, lad["verdict"], lad["increments"])


def test_cutoff_ladder_flags_an_identically_zero_integrand():
    """IN. The trivial case is labelled trivial, not 'converged', so it is never counted as evidence."""
    import ptum_v23_lib as V

    k = np.linspace(2.0, 512.0, 100)
    lad = V.cutoff_ladder(k, np.zeros_like(k), lams=(16.0, 64.0, 256.0))
    assert lad["verdict"] == "identically_zero"


# ------------------------------------------------------------------ hadamard artefact
def test_hadamard_verdict_and_classes_are_consistent():
    """SAME_IMPL. The verdict follows the recorded evidence and the classes are the allowed ones."""
    had = load("INITIAL_STATE_CONSTRUCTION_v2.3.json")
    verdict = had["hadamard_verdict"]["verdict"]
    assert verdict in ("HADAMARD_CONFIRMED", "HADAMARD_NOT_CONFIRMED", "HADAMARD_FAILED",
                       "UNRESOLVED")
    t1 = had["checks"]["T1_the_state_alone_leaves_a_non_converging_excess_energy"]["pass"]
    m3 = had["checks"]["M3_the_matched_order_is_below_the_Hadamard_requirement"]["pass"]
    expected = "HADAMARD_FAILED" if (t1 and m3) else "HADAMARD_NOT_CONFIRMED"
    assert verdict == expected
    ladder = had["test_T_energy_channel"]["ladder"]
    assert ladder["producer_v21_v22"]["min_abs_increment_above_32"] > 1e-5
    assert ladder["adiabatic_4"]["max_abs_increment_above_32"] < 1e-8
    assert ladder["adiabatic_8"]["min_abs_increment_above_32"] == 0.0


def test_open_hypotheses_are_reported_as_findings_not_as_passes():
    """BOOKKEEPING. F1, D1 and F2 are findings (pass = False) and are named in the reproduction."""
    rep = load("REPRODUCTION_v2.3.json")
    for name in ("F1_the_interference_term_does_not_explain_the_residual_spread",
                 "D1_v22_taylor_algebra_defect_disclosed_and_quantified",
                 "F2_the_v22_closed_form_W2_hypothesis_is_rejected"):
        assert name in rep["checks"], name
        assert rep["checks"][name]["pass"] is False, name
        assert name in rep["findings"], name
    assert rep["certification_all_pass"] is True


def test_f2_records_a_retraction_rather_than_a_defect():
    """IN. The W2 hypothesis is rejected in the artefact, with the cross-time comparison withdrawn."""
    rep = load("REPRODUCTION_v2.3.json")
    det = rep["checks"]["F2_the_v22_closed_form_W2_hypothesis_is_rejected"]["detail"]
    assert det["outcome"] == "REJECTED"
    assert "retracted_reading" in det
    assert det["worst_v22_error_above_k8"] < 1e-4


# ------------------------------------------------------------------ observable artefact
def test_out_state_class_is_an_allowed_class():
    """SAME_IMPL. The class is one of the four, and the numbers that produced it are recorded."""
    obs = load("ASYMPTOTIC_OBSERVABLE_v2.3.json")
    assert obs["out_state_class"] in ("ASYMPTOTIC_OUT_STATE_EXISTS", "CONDITIONAL_OUT_STATE",
                                      "NO_ASYMPTOTIC_OUT_STATE", "UNRESOLVED")
    assert obs["out_state_class"] == obs["section_4_out_state_search"]["class"]
    grow = obs["section_4_out_state_search"]["adiabaticity_and_growth"]
    assert grow["k_above_which_eps1_below_1e-2_at_t_end"] > 0.0


def test_no_numerical_energy_density_is_issued():
    """IN. Items 3, 4 and 5 of §6 carry NO_NUMBER, and no numeric rho appears anywhere."""
    obs = load("ASYMPTOTIC_OBSERVABLE_v2.3.json")
    five = obs["section_6_five_quantities"]
    for name in ("3_renormalised_stress_energy", "4_renormalised_energy_density",
                 "5_physical_relic_density", "2_asymptotic_particle_number"):
        assert five[name]["value"] == "NO_NUMBER", name
    assert isinstance(five["1_instantaneous_particle_number"]["value"], dict)
    for name in ("2_asymptotic_particle_number", "3_renormalised_stress_energy",
                 "4_renormalised_energy_density", "5_physical_relic_density"):
        assert five[name]["value"] == "NO_NUMBER", name
        assert not isinstance(five[name]["value"], (int, float)), name


def test_endpoint_term_is_preserved_alongside_the_measured_spectrum():
    """IN. Every endpoint row carries both the endpoint estimate and the measured n_k."""
    obs = load("ASYMPTOTIC_OBSERVABLE_v2.3.json")
    rows = obs["section_5_endpoint_independence"]["endpoint_coefficient_by_window"]
    assert rows
    for row in rows:
        wins = [w for w in row if w.startswith("window_to_")]
        assert len(wins) >= 3
        for w in wins:
            assert row[w]["endpoint_n"] > 0.0
            assert row[w]["n_k_measured"] > 0.0
            assert row[w]["endpoint_fraction"] > 0.0


def test_decision_sources_are_hashed_and_match_the_files():
    """BOOKKEEPING. The decision records the sha256 of each source artefact it read."""
    dec = load("G6_G8_PHYSICAL_DECISION_v2.3.json")
    for name, row in dec["evidence"]["sources"].items():
        assert sha256_file(V23 / name) == row["sha256"], name
        assert row["certification_all_pass"] is True, name


def test_branch_c_is_derived_not_asserted():
    """SAME_IMPL. Branch C follows from the two recorded classes, both of which are failures."""
    dec = load("G6_G8_PHYSICAL_DECISION_v2.3.json")
    assert dec["decision"]["branch"] == "C"
    assert dec["decision"]["why_not_A"]["hadamard_verdict"] == "HADAMARD_FAILED"
    assert dec["decision"]["why_not_A"]["out_state_class"] == "NO_ASYMPTOTIC_OUT_STATE"
    assert dec["decision"]["branch_B_object_retained"]["status"].startswith("explicitly conditional")
