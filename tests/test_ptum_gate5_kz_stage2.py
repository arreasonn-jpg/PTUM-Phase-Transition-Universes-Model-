"""Stage-2 rebuild tests: fingerprint policy, exploratory statistics,
successive changes, shared-mode birth probe, coarse-grained topology."""

import numpy as np
import pytest

from ptum_gate5_kz_stage2 import (
    SHARED_BIRTH_K,
    _aligned_time_index,
    _birth_shared_mode_powers,
    coarse_grained_topology_report,
    exploratory_stats,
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
