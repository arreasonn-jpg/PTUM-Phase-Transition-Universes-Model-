"""Stage-3 tests: the three code-level verification points (tau_switch
continuation, bias application/conversion, matched-IC copying), the
user's control-role separation, and the ≥3 τ_ann definitions.

Empirical probe results (B0–B4 null over 25τ, PC100 annihilation,
16–42% cross-history A/V spread) are documented in the module
docstring and plan §3.2; this suite re-derives only the cheap,
deterministic parts."""

import argparse
import json
from pathlib import Path

import numpy as np
import pytest

from ptum_gate5_kz_stage3 import (
    BIAS_LEVELS, EPS_DOM_MIN, GATE5_STATUS, LEVEL_ROLES, POSITIVE_CONTROL,
    annihilation_times, delta_v, eps_to_bias_over_mu3,
    h_ann_reference, level_eps, level_table, load_source_snapshot,
    make_source_snapshot, paired_r_a, run_arm, run_quench_arm,
    save_source_snapshot, snapshot_hash, stage3_matrix,
    validate_stage3_checkpoint,
)
from ptum_gate5_kz_stage1 import kz_initial_conditions
from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall


# ------------------------------------------------- point (2): bias conversions
def test_level_conversions_match_audit():
    """eps_dom,min -> bias_over_mu3, DeltaV = 2 eps vev, H_ann linear."""
    assert level_eps("B0") == 0.0
    assert level_eps("B2") == pytest.approx(EPS_DOM_MIN, rel=1e-12)
    # DeltaV = 2 eps vev reproduces the audit's measured minimum to its
    # internal 0.11% spread (delta_v_min = sigma*h_dom there, required_tilt
    # = measured J_min — the two round differently)
    assert delta_v(EPS_DOM_MIN) == pytest.approx(4.963257761343127e42, rel=2e-3)
    eps = level_eps("B4")
    assert eps_to_bias_over_mu3(eps) == pytest.approx(
        10.0 * EPS_DOM_MIN / 1410673597966.5815**3, rel=1e-12)
    assert h_ann_reference(level_eps("B2")) == pytest.approx(
        2.0 * h_ann_reference(level_eps("B1")), rel=1e-12)
    assert h_ann_reference(level_eps("B3")) == pytest.approx(
        4.0 * h_ann_reference(level_eps("B1")), rel=1e-12)
    assert h_ann_reference(EPS_DOM_MIN) == pytest.approx(528.2, rel=1e-2)
    assert level_eps("PC100") / EPS_DOM_MIN > 1e9
    table = level_table()
    assert set(table) == set(BIAS_LEVELS) | set(POSITIVE_CONTROL)
    assert table["B0"]["s_force"] == 0.0


def test_bias_force_formula():
    """s-unit force = eps/(mu^2 psi_0) — the module's bias_force path."""
    eps = level_eps("B4")
    force = eps / (1410673597966.5815**2 * 31622776601683.793)
    assert force == pytest.approx(1.248e-8, rel=1e-2)
    # spinodal threshold F_c ~ 0.77: PC100 above, cosmological far below
    assert level_eps("PC100") / (1410673597966.5815**2 * 31622776601683.793) > 1.0
    assert level_eps("B4") / (1410673597966.5815**2 * 31622776601683.793) < 1e-6


# ------------------------------------- user decision: control-role separation
def test_level_roles_separation():
    """PC17 = threshold control (measure, never assume); PC100 = mechanism
    positive control; B0-B4 = cosmological regime; Gate 5 NOT_MET."""
    for level in BIAS_LEVELS:
        assert LEVEL_ROLES[level] == "cosmological_bias_regime"
    assert LEVEL_ROLES["PC17"] == "spinodal_threshold_control"
    assert LEVEL_ROLES["PC100"] == "mechanism_positive_control"
    assert GATE5_STATUS == "NOT_MET"
    table = level_table()
    assert table["PC17"]["role"] == "spinodal_threshold_control"
    assert table["PC100"]["role"] == "mechanism_positive_control"
    assert table["B4"]["role"] == "cosmological_bias_regime"


def test_matrix_ladder_unpacking_reference_rung(monkeypatch, tmp_path):
    """Guard against (box, n_cells) tuple-swap: the reference rung must
    run n_cells=48 in box=24 (dx=0.5), never n_cells=24."""
    calls: list[tuple] = []

    def fake_source(params, n_cells, box_over_mu, seed, tau_switch=15.0):
        calls.append(("source", int(n_cells), float(box_over_mu), int(seed)))
        return {"Phi": np.zeros(4), "Phi_dot": np.zeros(4),
                "psi": np.zeros(4), "psi_dot": np.zeros(4),
                "tau_switch": float(tau_switch), "seed": int(seed),
                "n_cells": int(n_cells), "box_over_mu": float(box_over_mu),
                "fingerprint": "fp", "av_switch": 0.1}

    def fake_arm(snap, level, *, tau_end=40.0, group="A"):
        calls.append(("arm", snap["n_cells"], snap["box_over_mu"], level, group))
        return {"group": group, "level": level, "role": LEVEL_ROLES[level],
                "seed": snap["seed"], "n_cells": snap["n_cells"],
                "box_over_mu": snap["box_over_mu"], "dx": 0.5,
                "eps_GeV3": 0.0, "eps_over_mu3": 0.0, "delta_v_GeV4": 0.0,
                "h_ann_xi1_GeV": 0.0, "tau_switch": 15.0, "tau_end": 40.0,
                "av_final": 0.1, "f_neg_final": 0.5,
                "continuity_resid_max": 0.0, "continuity_resid_integrated": 0.0,
                "rhs_balance_resid_max": 0.0, "phi_bound_max": 1.0,
                "barrier_ratio_max": 0.0, "barrier_intact": True,
                "success": True, "source_fingerprint": snap["fingerprint"],
                "method": "stub", "xi_over_mu": None,
                "k_peak_over_mu_mean": None, "k_peak_over_mu_last": None,
                "scale_report_available": False, "gate5_status": "NOT_MET",
                "tau_ann_av50": None, "tau_ann_av10": None,
                "tau_ann_av01": None, "tau_ann_f10": None,
                "tau_ann_neg0": None, "annihilated_in_window": False,
                "_tau": np.arange(3.0), "_av": np.ones(3), "_f": np.full(3, 0.5)}

    monkeypatch.setattr("ptum_gate5_kz_stage3.make_source_snapshot", fake_source)
    monkeypatch.setattr("ptum_gate5_kz_stage3.run_arm", fake_arm)
    args = argparse.Namespace(output_dir=str(tmp_path), groups="A",
                              seeds="11", reference_only=True)
    stage3_matrix(args)
    sources = [c for c in calls if c[0] == "source"]
    arms = [c for c in calls if c[0] == "arm"]
    assert sources == [("source", 48, 24.0, 11)]        # dx = 0.5 reference
    assert len(arms) == 5                               # full scan at reference
    assert {a[3] for a in arms} == set(BIAS_LEVELS)
    # summary written and merged cleanly
    summary = json.loads((tmp_path / "stage3_matrix_summary.json").read_text())
    assert summary["gate5_status"] == "NOT_MET"
    assert len(summary["runs"]) == 5


def test_unknown_group_rejected_before_any_run():
    args = argparse.Namespace(output_dir="/tmp/stage3_should_not_run",
                              groups="X", seeds=None, reference_only=True)
    with pytest.raises(SystemExit):
        stage3_matrix(args)


# ------------------------------------------------- point (3): matched ICs
def test_snapshot_hash_and_roundtrip(tmp_path):
    """Same source -> byte-identical phase space; save/load preserves it."""
    params = PTUMParameters(V0=1.0e60)
    snap = make_source_snapshot(params, n_cells=8, box_over_mu=16.0, seed=11,
                                tau_switch=2.0)
    h1 = snapshot_hash(snap)
    snap2 = {k: (np.array(snap[k]) if isinstance(snap[k], np.ndarray) else snap[k])
             for k in snap}
    assert snapshot_hash(snap2) == h1
    path = tmp_path / "source.npz"
    save_source_snapshot(snap, path)
    loaded = load_source_snapshot(path)
    assert snapshot_hash(loaded) == h1
    assert loaded["fingerprint"] == snap["fingerprint"]
    assert loaded["tau_switch"] == snap["tau_switch"]
    assert snap["fingerprint"] != ""


def test_paired_arms_deterministic_and_bias_sensitive():
    """Same snapshot twice -> identical A/V; PC100 must differ from B0
    (proves the bias entry reaches the dynamics)."""
    params = PTUMParameters(V0=1.0e60)
    snap = make_source_snapshot(params, n_cells=8, box_over_mu=16.0, seed=11,
                                tau_switch=2.0)
    b0_a = run_arm(snap, "B0", tau_end=6.0)
    b0_b = run_arm(snap, "B0", tau_end=6.0)
    np.testing.assert_array_equal(b0_a["_av"], b0_b["_av"])
    assert b0_a["source_fingerprint"] == b0_b["source_fingerprint"] == snap["fingerprint"]
    pc = run_arm(snap, "PC100", tau_end=6.0)
    assert pc["f_neg_final"] < b0_a["f_neg_final"] - 1e-3
    assert pc["eps_over_mu3"] == pytest.approx(100.0, rel=1e-12)
    assert pc["role"] == "mechanism_positive_control"
    assert pc["gate5_status"] == "NOT_MET"


# ------------------------------------------------- point (1): tau_switch
def test_continuation_matches_direct_for_bulk_observables():
    """Phi continuation vs monolithic run: rtol-level agreement; sign
    fraction agrees post-formation.  (A/V across histories is NOT bounded —
    probe measured 16–42% — hence the paired design.)"""
    params = PTUMParameters(V0=1.0e60)
    ic = kz_initial_conditions(params, n_cells=8, box_size_over_mu=16.0, seed=11)
    direct = run_twofield_lattice_waterfall(
        params, Phi_initial=ic["Phi"], Phi_dot_initial=ic["Phi_dot"],
        psi_initial=ic["psi"], psi_dot_initial=ic["psi_dot"],
        box_size_over_mu=16.0, tau_span=(0.0, 20.0), n_output_points=81,
        rtol=1e-7, atol=1e-9, bias_over_mu3=0.0)
    snap = make_source_snapshot(params, n_cells=8, box_over_mu=16.0, seed=11,
                                tau_switch=15.0)
    cont = run_twofield_lattice_waterfall(
        params, Phi_initial=snap["Phi"], Phi_dot_initial=snap["Phi_dot"],
        psi_initial=snap["psi"], psi_dot_initial=snap["psi_dot"],
        box_size_over_mu=16.0, tau_span=(15.0, 20.0), n_output_points=21,
        rtol=1e-7, atol=1e-9, bias_over_mu3=0.0)
    phi_rel = float(np.max(np.abs(np.asarray(cont["Phi"])[-1] - np.asarray(direct["Phi"])[-1]))
                    / np.max(np.abs(np.asarray(direct["Phi"])[-1])))
    f_direct = float(np.mean(np.asarray(direct["psi"])[-1] < 0))
    f_cont = float(np.mean(np.asarray(cont["psi"])[-1] < 0))
    assert phi_rel < 1e-4, phi_rel
    assert abs(f_direct - f_cont) < 0.01, (f_direct, f_cont)


def test_quench_arm_runs():
    params = PTUMParameters(V0=1.0e60)
    arm = run_quench_arm(params, n_cells=8, box_over_mu=16.0, seed=11,
                         level="B0", tau_end=4.0)
    assert arm["success"]
    assert arm["group"] == "B"
    assert arm["tau_switch"] == 0.0
    assert arm["source_fingerprint"] == "from_quench"
    assert arm["role"] == "cosmological_bias_regime"


# ------------------------------------------------- annihilation metrics (≥3)
def test_annihilation_times_three_definitions():
    tau = np.arange(0.0, 21.0, 0.25)
    av = np.full_like(tau, 0.5)
    av[tau > 10.0] = 0.04          # below 10% of baseline at tau=10.25
    f = np.full_like(tau, 0.5)
    f[tau > 8.0] = 0.001           # sign fraction below 10% at tau=8.25
    neg_tau = tau[::4]
    neg = np.where(neg_tau > 10.0, 0, 2).astype(float)
    m = annihilation_times(tau, av, f, neg_tau, neg, av_switch_index=0)
    assert m["tau_ann_av50"] == pytest.approx(10.25)
    assert m["tau_ann_av10"] == pytest.approx(10.25)
    assert m["tau_ann_f10"] == pytest.approx(8.25)   # independent definition
    assert m["annihilated_in_window"] is True
    assert m["tau_ann_neg0"] is not None
    # no annihilation -> None on every definition
    m2 = annihilation_times(tau, np.full_like(tau, 0.5), np.full_like(tau, 0.5),
                            neg_tau, np.full_like(neg, 2.0), av_switch_index=0)
    assert m2["tau_ann_av50"] is None
    assert m2["tau_ann_f10"] is None
    assert m2["annihilated_in_window"] is False


def test_paired_r_a_is_one_for_b0_pair():
    base = {"group": "A", "level": "B0", "seed": 11, "n_cells": 8,
            "_tau": np.arange(3.0), "_av": np.array([1.0, 2.0, 3.0])}
    other = {"group": "A", "level": "B2", "seed": 11, "n_cells": 8,
             "_tau": np.arange(3.0), "_av": np.array([1.0, 2.0, 3.0])}
    out = paired_r_a([base, other])
    assert list(out) == ["B2_s11_n8"]
    np.testing.assert_allclose(out["B2_s11_n8"]["r_a"], [1.0, 1.0, 1.0])


# ------------------------------------- Patch 2: post-baseline tau_ann
def test_annihilation_post_baseline_ignores_pre_baseline_crossing():
    """A B-group-style run already coarsened BEFORE its tau=15 baseline:
    pre-baseline crossings must not be reported as annihilation."""
    tau = np.arange(0.0, 21.0, 0.25)
    baseline = int(np.argmin(np.abs(tau - 15.0)))       # tau=15 epoch
    av = np.full_like(tau, 0.5)
    av[(tau >= 2.0) & (tau < 15.0)] = 0.01  # pre-baseline coarsening dip
    av[baseline] = 0.5                     # baseline epoch value
    f = np.full_like(tau, 0.5)
    f[tau < 15.0] = 0.001                  # pre-baseline sign collapse
    neg_tau = tau[::4]
    neg = np.where(neg_tau < 15.0, 0, 2).astype(float)
    m = annihilation_times(tau, av, f, neg_tau, neg,
                           av_switch_index=baseline)
    # old whole-array scan would report the pre-tau15 dip/collapse
    assert m["tau_ann_av50"] is None      # post-baseline av never halves
    assert m["tau_ann_f10"] is None       # post-baseline f never crosses
    assert m["tau_ann_neg0"] is None      # pre-baseline neg0 ignored
    assert m["annihilated_in_window"] is False
    # control: baseline at 0 (A-group) keeps the same data's crossings
    m0 = annihilation_times(tau, av, f, neg_tau, neg, av_switch_index=0)
    assert m0["tau_ann_av50"] == pytest.approx(2.0)
    assert m0["tau_ann_neg0"] == pytest.approx(0.0)


def test_neg0_requires_simultaneous_conditions():
    """neg0 = first epoch with BOTH zero coarse components AND f<0.005;
    an early zero-component epoch with high f must not fire it."""
    tau = np.arange(0.0, 21.0, 0.25)
    neg_tau = tau[::4]
    neg = np.where(neg_tau >= 12.0, 0, 2).astype(float)  # zeros from tau12
    f = np.where(tau < 16.0, 0.6, 0.001)                # f collapses at16
    m = annihilation_times(tau, np.full_like(tau, 0.5), f,
                           neg_tau, neg, av_switch_index=0)
    assert m["tau_ann_neg0"] == pytest.approx(16.0)      # first BOTH-true
    assert m["annihilated_in_window"] is True
    # same zeros but f never below 0.005 -> no neg0 at all
    f_high = np.full_like(tau, 0.6)
    m2 = annihilation_times(tau, np.full_like(tau, 0.5), f_high,
                            neg_tau, neg, av_switch_index=0)
    assert m2["tau_ann_neg0"] is None
    assert m2["annihilated_in_window"] is False


# ------------------------------------- Patch 4: A->APC->B checkpoint gate
def _full_a_rows(seeds=(11, 12, 13)):
    rows = []
    for seed in seeds:
        for level in BIAS_LEVELS:                     # reference rung n48
            rows.append({"group": "A", "level": level, "seed": seed,
                         "n_cells": 48, "success": True,
                         "continuity_resid_max": 1e-12,
                         "rhs_balance_resid_max": 1e-12})
        for level in ("B0", "B2"):                    # extra res rung n36
            rows.append({"group": "A", "level": level, "seed": seed,
                         "n_cells": 36, "success": True,
                         "continuity_resid_max": 1e-12,
                         "rhs_balance_resid_max": 1e-12})
    return rows


def test_checkpoint_gate_rejects_incomplete_a_before_apc():
    """Negative test: missing A rows must block APC."""
    for existing in (None, {"runs": []}, {"runs": _full_a_rows()[:5]}):
        errors = validate_stage3_checkpoint(existing, "APC", (11, 12, 13), False)
        assert errors and "missing prior checkpoint" in errors[0]


def test_checkpoint_gate_rejects_missing_apc_before_b():
    """Negative test: complete A but no APC rows must block B."""
    errors = validate_stage3_checkpoint({"runs": _full_a_rows()}, "B",
                                        (11, 12, 13), False)
    assert errors and "missing prior checkpoint" in errors[0]
    assert any("APC" in e for e in errors)


def test_checkpoint_gate_rejects_failed_or_dirty_prior_run():
    """Negative test: a prior run with success=False or a residual above
    1e-8 must fail closed even when the key set is complete."""
    rows = _full_a_rows()
    rows[0] = dict(rows[0], success=False)
    errors = validate_stage3_checkpoint({"runs": rows}, "APC", (11, 12, 13), False)
    assert any("success=False" in e for e in errors)
    rows = _full_a_rows()
    rows[3] = dict(rows[3], continuity_resid_max=1e-6)
    errors = validate_stage3_checkpoint({"runs": rows}, "APC", (11, 12, 13), False)
    assert any("continuity_resid_max" in e for e in errors)
    # complete + clean -> gate passes
    assert validate_stage3_checkpoint({"runs": _full_a_rows()}, "APC",
                                      (11, 12, 13), False) == []


def test_single_group_per_invocation_enforced():
    """--groups A,APC,B must be rejected before any run happens."""
    args = argparse.Namespace(output_dir="/tmp/stage3_single_group_gate",
                              groups="A,APC,B", seeds=None, reference_only=True)
    with pytest.raises(SystemExit, match="exactly one group"):
        stage3_matrix(args)


# --------- Offline recovery vs experiment checkpoint separation (2026-12-19)
def _rebuilt_style(rows):
    """Shape of OFFLINE-REBUILT rows (recovery matrix §3 provenance): every
    L field omitted at its natural path; ``success`` kept from O(report).
    These rows are the recovery record — never an experiment checkpoint."""
    l_fields = ("continuity_resid_max", "continuity_resid_integrated",
                "rhs_balance_resid_max")
    return [{k: v for k, v in r.items() if k not in l_fields} for r in rows]


def _full_apc_rows(seeds=(11, 12, 13)):
    rows = []
    for seed in seeds:
        for n_cells in (48, 36):
            for level in ("PC17", "PC100"):
                rows.append({"group": "APC", "level": level, "seed": seed,
                             "n_cells": n_cells, "success": True,
                             "continuity_resid_max": 1e-12,
                             "rhs_balance_resid_max": 1e-12})
    return rows


def test_offline_rebuilt_a_rows_do_not_authorize_apc():
    """Recovery separation: rebuilt A rows (residuals = class L, absent)
    must never satisfy the A->APC experiment checkpoint — the gate fails
    closed on the missing residuals, not on missing rows."""
    errors = validate_stage3_checkpoint(
        {"runs": _rebuilt_style(_full_a_rows())}, "APC", (11, 12, 13), False)
    assert errors, "offline-rebuilt rows must never authorize APC"
    assert not any("missing prior checkpoint" in e for e in errors)
    assert any("continuity_resid_max" in e for e in errors)
    assert any("rhs_balance_resid_max" in e for e in errors)


def test_offline_rebuilt_rows_do_not_authorize_b():
    """Same separation for rebuilt A+APC rows before B."""
    runs = _rebuilt_style(_full_a_rows()) + _rebuilt_style(_full_apc_rows())
    errors = validate_stage3_checkpoint({"runs": runs}, "B", (11, 12, 13), False)
    assert errors
    assert not any("missing prior checkpoint" in e for e in errors)
    assert any("continuity_resid_max" in e for e in errors)


def test_real_rebuilt_stage3_matrix_never_authorizes():
    """Artifact-pinned: the tracked rebuilt stage3_matrix_summary.json, when
    present, must fail the checkpoint for APC and B — rows exist, cleanliness
    does not. Absent artifacts must fail closed as well."""
    path = Path("reports/kz_stage3/stage3_matrix_summary.json")
    if not path.exists():
        for group in ("APC", "B"):
            errors = validate_stage3_checkpoint(None, group, (11, 12, 13), False)
            assert errors and "missing prior checkpoint" in errors[0]
        return
    existing = json.loads(path.read_text())
    for group in ("APC", "B"):
        errors = validate_stage3_checkpoint(existing, group, (11, 12, 13), False)
        assert errors, f"rebuilt matrix must never authorize {group}"
        assert not any("missing prior checkpoint" in e for e in errors)
        assert any("resid" in e for e in errors)
