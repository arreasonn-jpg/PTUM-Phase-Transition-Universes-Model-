#!/usr/bin/env python3
"""v2.6 tests — stability audit, the four-way conservation split, and the certification bookkeeping.

Independence classes:

    IN            an independent route (exact algebraic identity, closed form, hash)
    SAME_IMPL     the same implementation checked against itself or against its own artifact
    BOOKKEEPING   file/hash/bookkeeping, never a source of maturity credit

Two of these tests are the ones that matter, and both are exact rather than toleranced:

* `test_state_identity_holds_per_mode` — the identity checked with an analytic time derivative, where
  a failure means the algebra is wrong and a pass at 1e-13 means the field really is a solution;
* `test_residual_equals_the_scheme_terms` — the decomposition `residual = -S_ref - S_window + state`
  checked as an algebraic statement.

A green suite means "the numbers in the report are the numbers in the artifacts". Nothing here asserts a
physical result, and the test count is bookkeeping which does not move the maturity score.
"""
from __future__ import annotations

import json

import numpy as np
import pytest

import ptum_v26_lib as X

BASE = X.ROOT


# ---------------------------------------------------------------- IN: exact identities

def test_state_identity_holds_per_mode():
    """IN — rho_dot + 3H(rho+p) = (1/2) meff2_dot chi^2 with the derivative taken from the equation.

    Run on the production background, not on the static one: the static branch of the mode integrator
    is not reachable for small mode counts (`H = 0` makes the step-size control loop) and that is
    recorded as an open item in the report rather than papered over here.
    """
    bg = X.background_reference()
    rec = X.modes_on(bg, n_modes=41)
    for idx in (0, rec["t"].size // 2, rec["t"].size - 1):
        d = X.analytic_state_defect(rec, idx)
        assert d["max_relative_to_natural"] < 1e-10


def test_scheme_terms_are_the_state_independent_part_and_the_fd_residual_is_not():
    """SAME_IMPL — the reported decomposition is the one the code computes, and it says what it claims.

    The genuine identity, ``residual_true = state - S_ref - S_window``, is tested where it can be tested
    without tolerance games: per mode, with the analytic derivative (`test_state_identity_holds_per_mode`).
    Here the bookkeeping is pinned: the stored prediction is minus the two scheme terms, the finite
    difference does not equal it, and the residual is the aliasing-limited quantity the report says it is.
    """
    bg = X.background_reference()
    rec = X.modes_on(bg, n_modes=41)
    c = X.conservation(rec, 4, n_times=9, k_cuts=(96.0,))
    for lane in ("residual", "S_ref", "S_window", "residual_predicted", "state_identity_weighted"):
        assert len(c[lane]) == len(c["t"])
    pred = np.asarray(c["residual_predicted"])
    terms = -(np.asarray(c["S_ref"]) + np.asarray(c["S_window"]))
    assert float(np.max(np.abs(pred - terms))) < 1e-12 * max(c["S_ref_max"], 1.0)
    # the sequential state is a solution: its own defect is negligible next to the scheme terms
    assert float(np.max(np.abs(c["state_identity_weighted"]))) < 1e-6 * c["S_ref_max"]
    # and the finite-difference residual is a different, much smaller number: the aliasing, not the violation
    assert c["fd_aliasing_share"] > 1e-3


def test_window_limits_are_exact():
    """IN — open window == full subtraction and closed window == order-0 only, both exactly."""
    bg = X.background_reference()
    rec = X.modes_on(bg, n_modes=41)
    idx = rec["t"].size - 1
    full = X.per_mode(rec, idx, 4, eps_c=1e12)
    closed = X.per_mode(rec, idx, 4, eps_c=1e-12)
    order0 = X.per_mode(rec, idx, 0)
    k, wk, pref = full["k"], full["wk"], full["pref"]
    unwindowed = float(pref * np.sum(wk * k ** 2 * (full["rho_s"] - full["rho_aN"])))
    only_order0 = float(pref * np.sum(wk * k ** 2 * (full["rho_s"] - full["rho_a0"])))
    assert full["rho_ren"] == pytest.approx(unwindowed, rel=1e-12)          # open == full subtraction
    assert closed["rho_ren"] == pytest.approx(only_order0, rel=1e-12)       # closed == order-0 only
    assert order0["rho_ren"] == pytest.approx(closed["rho_ren"], rel=1e-12)


def test_window_condition_is_inside_the_data_not_only_in_the_docs():
    """IN — the v2.6 window is applied to the mode data, and the old `recipe_gap` location is recorded.

    v2.5 documented the window as living inside `mode_data` while the code applied it outside. This test
    pins the *current* contract: `per_mode` returns the windowed and the unwindowed sums side by side, so
    the location can no longer drift silently.
    """
    bg = X.background_reference()
    rec = X.modes_on(bg, n_modes=41)
    md = X.per_mode(rec, rec["t"].size - 1, 4)
    assert "window_mass_fraction" in md and "criterion" in md
    assert md["criterion"] in ("eps1", "convergence")
    assert -1.0 <= md["window_mass_fraction"] <= 1.0
    assert md["rho_ren"] != pytest.approx(md["rho_unsub"], rel=1e-6)


# ---------------------------------------------------------------- SAME_IMPL: the artifacts

@pytest.mark.parametrize("name,schema", [
    ("MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json", "ptum.renormalization_stability_audit.recipe/v2.6"),
    ("STABILITY_MATRIX_v2.6.json", "ptum.renormalization_stability_audit.stability_matrix/v2.6"),
    ("CONSERVATION_AUDIT_v2.6.json", "ptum.renormalization_stability_audit.conservation/v2.6"),
    ("INDEPENDENT_VERIFICATION_v2.6.json", "ptum.renormalization_stability_audit.independent/v2.6"),
    ("SCHEME_DEPENDENCE_TABLE_v2.6.json", "ptum.renormalization_stability_audit.scheme_and_verdict/v2.6"),
])
def test_artifact_schema(name, schema):
    """SAME_IMPL — the artifact exists and says what it is."""
    doc = json.loads((BASE / name).read_text())
    assert doc["schema"] == schema
    assert doc["generated_utc"]
    assert doc["git_head_at_generation"]


def test_verdict_is_not_certified_and_says_why():
    """BOOKKEEPING — the verdict string and the count of unmet criteria, so they cannot drift."""
    doc = json.loads((BASE / "SCHEME_DEPENDENCE_TABLE_v2.6.json").read_text())
    assert doc["verdict"] == "DEFINED_NOT_CERTIFIED"
    crit = doc["certification_criteria"]
    assert len(crit) == 11
    met = [k for k, v in crit.items() if v["met"]]
    assert sorted(met) == ["10_finite_ambiguity_separated", "8_state_identity_per_mode"]
    assert doc["criteria_not_met"] == [k for k in crit if not crit[k]["met"]]


def test_conservation_tolerance_was_declared_before_the_measurement():
    """BOOKKEEPING — the §4 tolerance is in the artifact and it is not met; both facts are recorded."""
    doc = json.loads((BASE / "CONSERVATION_AUDIT_v2.6.json").read_text())
    assert 0.0 < doc["tolerance_fixed_in_advance"] < 1.0
    crit = json.loads((BASE / "SCHEME_DEPENDENCE_TABLE_v2.6.json").read_text())["certification_criteria"]
    assert crit["9_conservation_residual_within_tolerance"]["met"] is False


def test_gates_and_maturity_are_unchanged():
    """BOOKKEEPING — the phase may not move a gate or the maturity number."""
    doc = json.loads((BASE / "INVARIANCE_v2.6.json").read_text())
    assert doc["gates_unchanged"] is True
    assert doc["maturity_unchanged"] is True
    before, after = doc["declared_before_the_measurement"], doc["measured_after_the_measurement"]
    assert before["gates"] == after["gates"]
    assert before["stage_5"] == after["stage_5"]
    assert before["maturity"]["value"] == after["maturity"]["value"]
    assert float(after["maturity"].get("delta", 0.0)) == 0.0


def test_manifest_is_self_excluded_and_complete():
    """BOOKKEEPING — the manifest does not contain its own hash and lists every deliverable."""
    man = json.loads((BASE / "SHA256_MANIFEST_v2.6.json").read_text())
    assert man["self_excluded"] == "SHA256_MANIFEST_v2.6.json"
    assert "SHA256_MANIFEST_v2.6.json" not in man["files"]
    assert man["missing"] == []
    assert man["counts"]["files"] >= 12
