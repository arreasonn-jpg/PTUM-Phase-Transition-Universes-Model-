"""Tests for Gate 9 MCMC convergence and Cobaya-chain posterior verifier."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from ptum_mcmc_convergence import (
    evaluate_mcmc_chains,
    load_cobaya_chain_file,
    split_gelman_rubin,
)


def test_converged_independent_chains_pass_and_reproduce_reference() -> None:
    rng = np.random.default_rng(42)
    chains_dn = [np.abs(rng.normal(0.0, 0.16, size=2000)) for _ in range(4)]
    chains_h0 = [rng.normal(67.4, 0.5, size=2000) for _ in range(4)]
    weights = [rng.integers(1, 5, size=2000).astype(float) for _ in range(4)]
    report = evaluate_mcmc_chains(
        {"DeltaN_eff": chains_dn, "H0": chains_h0},
        weights=weights,
        reference_summary={"H0": {"mean": 67.4, "std": 0.5}},
    )
    assert report["schema"] == "ptum.mcmc_convergence_report"
    assert report["converged"] is True
    assert report["max_split_r_hat_minus_1"] < 0.02
    assert report["min_ess_total"] >= 400.0
    assert report["reference_reproduced"] is True
    assert 0.28 < report["parameters"]["DeltaN_eff"]["upper_limit_95"] < 0.35
    # Policy never claims Gate 9 met without real observational rerun.
    assert report["policy"]["actual_planck_chains_present"] is False
    assert report["policy"]["independent_observational_rerun_done"] is False
    assert report["policy"]["gate9_met"] is False


def test_unconverged_offset_chains_fail_strict_gate() -> None:
    rng = np.random.default_rng(7)
    bad = [rng.normal(loc=0.5 * i, scale=0.2, size=500) for i in range(4)]
    report = evaluate_mcmc_chains({"omega_c": bad})
    assert report["converged"] is False
    assert report["max_split_r_hat_minus_1"] > 0.2
    assert report["parameters"]["omega_c"]["converged"] is False

    with pytest.raises(ValueError, match="at least two"):
        split_gelman_rubin([bad[0]])


def test_load_cobaya_chain_file_parses_weights_and_strips_burn_in(tmp_path: Path) -> None:
    rng = np.random.default_rng(123)
    chain_file = tmp_path / "ptum_1.txt"
    lines = ["# weight minuslogpost DeltaN H0"]
    for _ in range(200):
        w = float(rng.integers(1, 4))
        dn = abs(float(rng.normal(0.0, 0.16)))
        h0 = float(rng.normal(67.5, 0.6))
        lines.append(f"{w:.1f} 100.0 {dn:.6f} {h0:.6f}")
    chain_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    w_arr, params = load_cobaya_chain_file(chain_file, burn_in_fraction=0.25)
    assert w_arr.size == 150
    assert set(params.keys()) == {"DeltaN", "H0"}
    assert math.isclose(float(np.mean(params["H0"])), 67.5, abs_tol=0.25)
