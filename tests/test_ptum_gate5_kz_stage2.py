"""Stage-2 rebuild tests: fingerprint policy, exploratory statistics,
successive changes, shared-mode birth probe, coarse-grained topology."""

import numpy as np
import pytest

from ptum_gate5_kz_stage2 import (
    SHARED_BIRTH_K,
    _aligned_time_index,
    _birth_shared_mode_powers,
    _history_value_at_tau,
    _stage2_run_identity,
    _validate_stage2_resume,
    coarse_grained_topology_report,
    exploratory_stats,
    is_fundamental_shell,
    protocol_fingerprint,
    run_rung_label,
    successive_relative_changes,
)


def _summary(**over):
    base = {
        "parameters": {"V0_GeV4": 1e60, "tau_span": [0.0, 40.0],
                       "rtol": 1e-7, "atol": 1e-9, "bias_over_mu3": 0.0},
        "solver": {"method": "periodic_3d_two_real_scalar_classical_lattice"},
        "policy": {"label": "controlled_kz_experiment", "bias_applied": False,
                   "quench_source": "background_dynamics_of_phi_on_the_lattice"},
    }
    base.update(over)
    return base


def test_protocol_fingerprint_excludes_intended_variables():
    """seed/box/n_cells/label changes must NOT change the fingerprint;
    protocol changes (rtol) MUST."""
    fp = protocol_fingerprint(_summary())
    assert fp == protocol_fingerprint(_summary(
        solver={"method": "periodic_3d_two_real_scalar_classical_lattice",
                "n_cells": 48, "box": 24.0}))
    assert fp == protocol_fingerprint(_summary(label="other_label"))
    assert fp != protocol_fingerprint(
        _summary(parameters={"V0_GeV4": 1e60, "tau_span": [0.0, 40.0],
                             "rtol": 1e-6, "atol": 1e-9, "bias_over_mu3": 0.0}))


def test_exploratory_stats_three_seed_label():
    stats = exploratory_stats([1.0, 2.0, 3.0])
    assert stats["n"] == 3
    assert stats["mean"] == pytest.approx(2.0)
    assert stats["std"] == pytest.approx(1.0)
    assert stats["median"] == pytest.approx(2.0)
    lo, hi = stats["bootstrap_ci95"]
    assert lo <= 2.0 <= hi
    empty = exploratory_stats([None, float("nan")])
    assert empty["n"] == 0 and empty["mean"] is None


def test_successive_relative_changes():
    out = successive_relative_changes([100.0, 90.0, None, 72.0])
    assert out[0] is None
    assert out[1] == pytest.approx(-0.10)
    assert out[2] is None
    assert out[3] == pytest.approx(-0.20)   # prev stayed 90


def test_birth_shared_mode_power_probe():
    n, box = 16, 16.0
    tau = np.arange(0.0, 21.0, 0.25)
    stride = 8
    # two-slab sign structure along x (periodic -> 2 domains)
    x = np.arange(n)
    field = np.sin(4.0 * np.pi * x / n)[:, None, None] * np.ones((1, n, n))
    hist = np.stack([field.astype(np.float32)] * (tau.size // stride + 1))
    npz = {"tau": tau, "field_history_stride": stride, "psi_history": hist}
    probe = _birth_shared_mode_powers(npz, n, box)
    assert probe["k"] == SHARED_BIRTH_K
    assert probe["shell_modes"] > 0
    assert probe["shell_power_mean"] > 0.0
    with pytest.raises(ValueError):
        _aligned_time_index(tau, 7.7)   # off-grid target


def test_coarse_grained_topology_two_slabs(tmp_path):
    n, box, seed = 16, 16.0, 13
    label = run_rung_label(box, n, seed)
    tau = np.arange(0.0, 40.25, 0.25)
    x = np.arange(n)
    field = np.sin(4.0 * np.pi * x / n)[:, None, None] * np.ones((1, n, n))
    stride = 8
    hist = np.stack([field.astype(np.float32)] * (tau.size // stride + 1))
    np.savez(
        tmp_path / f"{label}.npz",
        tau=tau, field_history_stride=np.int64(stride), psi_history=hist,
    )
    report = coarse_grained_topology_report(
        str(tmp_path), ladder=((box, n),), seeds=(seed,))
    rung = report["rungs"][f"L{box:g}N{n}"]
    assert rung["domains_mean"] == 2.0     # two positive slabs, sigma=2/mu
    assert rung["sigma_over_mu"] == 2.0
    assert rung["successive_domains_change"] is None


# ------------------------------------------------- mode-index lock rule
def test_kp_lock_uses_mode_index_rule():
    """Accepted birth-lock census (13/21) = round(k6/k_min)==1 on the
    SHELL-MEAN k_peak at tau=6; exact-float against k_min never fires."""
    k_min = 2.0 * np.pi / 16.0             # L=16 fundamental grid mode
    k6 = 0.5011399387461052                # winning shell-mean |k| (m=1)
    summary = {"scale_from_crossing": {
        "tau_history_used": [4.0, 6.0, 8.0],
        "k_peak_over_mu_history": [0.785, k6, k6],
    }}
    v = _history_value_at_tau(summary, "k_peak_over_mu_history", 6.0)
    assert v == pytest.approx(k6)
    # the pre-fix exact-float rule can never fire on a shell-mean value
    assert abs(k6 - k_min) > 1e-9
    assert is_fundamental_shell(v, k_min) is True
    # a higher shell (m>=2) is NOT the fundamental lock
    assert is_fundamental_shell(1.6 * k6, k_min) is False
    # explicit tau matching: off-grid target -> None, never a silent pick
    assert _history_value_at_tau(summary, "k_peak_over_mu_history", 5.0) is None
    assert is_fundamental_shell(None, k_min) is False
    assert is_fundamental_shell(k6, None) is False


# ------------------------------------------------- fail-closed resume
def _resume_fixture(tmp_path, **identity_over):
    npz_path = tmp_path / "L24N48_s11.npz"
    np.savez(npz_path, tau=np.arange(3.0), av=np.zeros(3))
    summary = _summary()
    summary["protocol_fingerprint"] = protocol_fingerprint(summary)
    identity = _stage2_run_identity(
        summary, str(npz_path), box=24.0, n_cells=48, seed=11)
    identity.update(identity_over)
    return summary, identity, str(npz_path)


def test_resume_accepts_matching_identity(tmp_path):
    summary, identity, npz_path = _resume_fixture(tmp_path)
    assert _validate_stage2_resume(
        summary, identity, box=24.0, n_cells=48, seed=11,
        npz_path=npz_path) == []


def test_resume_rejects_missing_identity(tmp_path):
    """A pre-identity archive must fail closed, never resume silently."""
    summary, _identity, npz_path = _resume_fixture(tmp_path)
    errors = _validate_stage2_resume(
        summary, None, box=24.0, n_cells=48, seed=11, npz_path=npz_path)
    assert errors and "stage2_run_identity" in errors[0]


def test_resume_rejects_corrupt_npz_hash(tmp_path):
    summary, identity, npz_path = _resume_fixture(
        tmp_path, raw_npz_sha256="0" * 64)
    errors = _validate_stage2_resume(
        summary, identity, box=24.0, n_cells=48, seed=11, npz_path=npz_path)
    assert any("sha256 mismatch" in e for e in errors)


def test_resume_rejects_wrong_seed_box_and_protocol(tmp_path):
    summary, identity, npz_path = _resume_fixture(tmp_path)
    errors = _validate_stage2_resume(
        summary, identity, box=24.0, n_cells=48, seed=13,  # wrong seed
        npz_path=npz_path)
    assert any("seed" in e for e in errors)
    errors = _validate_stage2_resume(
        summary, identity, box=16.0, n_cells=48, seed=11,  # wrong box
        npz_path=npz_path)
    assert any("box" in e for e in errors)
    # protocol drift: identity fingerprint no longer matches the summary
    bad = dict(identity, protocol_fingerprint="deadbeef")
    errors = _validate_stage2_resume(
        summary, bad, box=24.0, n_cells=48, seed=11, npz_path=npz_path)
    assert any("protocol_fingerprint" in e for e in errors)
