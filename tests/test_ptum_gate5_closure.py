"""Tests for the assembled Gate 5 verdict, and for the biased solver it needs."""
from __future__ import annotations

import copy
import math

import numpy as np
import pytest

from ptum_bias_scan import invert_requirement
from ptum_gate5_closure import gate5_closure_verdict
from ptum_lattice_ensemble import seed_lattice_configuration
from ptum_postspinodal_occupation import (
    build_postspinodal_background,
    postspinodal_occupation,
)
from ptum_quartic_counterterm import quartic_counterterm_scan
from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall
from ptum_wall_network import bbn_bias_requirement, run_wall_network

K_VALUES = np.array([0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.5, 2.0])


@pytest.fixture(scope="module")
def pieces():
    params = PTUMParameters(V0=1.0e64)
    network = run_wall_network(
        params, n_cells=12, box_size_over_mu=8.0, tau_span=(0.0, 20.0),
        n_output_points=81,
    )
    requirement = bbn_bias_requirement(params, network)
    inversion = invert_requirement(
        requirement,
        vev=network["vev_GeV"],
        quartic_coupling=params.lambda_psi,
        natural_breaking_scale=network["vev_GeV"],
    )
    counterterm = quartic_counterterm_scan(params, n_realizations=16)
    background = build_postspinodal_background(
        PTUMParameters(V0=1.0e56), phi_over_phi_c=1.003
    )
    occupation = postspinodal_occupation(background, k_over_mu=K_VALUES)
    return {
        "network": network,
        "requirement": requirement,
        "bias_inversion": inversion,
        "counterterm": counterterm,
        "occupation": occupation,
    }


def test_six_of_seven_criteria_are_measured_and_pass(pieces):
    """The verdict is MET except for one criterion, and it is named.

    Formation, coarsening, the computed bound, the conditional disappearance, the
    counterterm and the classical occupation all pass. The bias-derivability
    criterion fails, so the gate stays NOT MET with a single blocking item rather
    than a vague list.
    """
    verdict = gate5_closure_verdict(**pieces)
    assert verdict["verdict"] == "NOT MET"
    assert verdict["closed"] is False
    assert verdict["blocking_criteria"] == ["bias_derivable_from_sm"]
    assert verdict["satisfied_count"] == 6
    assert verdict["criteria_count"] == 7
    for name in (
        "network_forms",
        "network_coarsens",
        "bias_bound_computed",
        "disappearance_before_bbn",
        "quartic_converges",
        "classical_occupation",
    ):
        assert verdict["criteria"][name]["satisfied"] is True
    assert verdict["maturity_unchanged"] is True


def test_the_verdict_flips_when_the_bias_becomes_derivable(pieces):
    """A fabricated successful bias flips the verdict to MET.

    This is the guard against a verdict function that cannot say anything but
    NOT MET: the only thing standing between the gate and MET is the operator
    inventory, so supplying a viable coefficient must close it.
    """
    fabricated = copy.deepcopy(pieces)
    fabricated["bias_inversion"]["sm_operators_can_supply_the_bias"] = True
    verdict = gate5_closure_verdict(**fabricated)
    assert verdict["verdict"] == "MET"
    assert verdict["closed"] is True
    assert verdict["blocking_criteria"] == []


def test_missing_measurements_never_pass(pieces):
    """An absent piece is reported as unsatisfied, not as a silent default."""
    verdict = gate5_closure_verdict(
        network=None, requirement=None, bias_inversion=None,
        counterterm=None, occupation=None,
    )
    assert verdict["verdict"] == "NOT MET"
    assert len(verdict["blocking_criteria"]) == 7
    for check in verdict["criteria"].values():
        assert check["satisfied"] is False
        assert check["evidence"] == "not measured"


def test_annihilation_is_placed_relative_to_bbn(pieces):
    """The conditional disappearance sits tens of e-folds above H_BBN."""
    verdict = gate5_closure_verdict(**pieces)
    annihilation = verdict["criteria"]["disappearance_before_bbn"]["value"]
    assert annihilation["hubble_at_annihilation_GeV"] > 100.0
    assert annihilation["efolds_before_bbn"] > 50.0
    assert verdict["conditional_items"] == ["disappearance_before_bbn"]
    assert "not simulated" in verdict["criteria"]["disappearance_before_bbn"]["evidence"]


def test_verdict_validates_its_thresholds(pieces):
    with pytest.raises(ValueError):
        gate5_closure_verdict(**pieces, minimum_efolds_before_bbn=0.0)
    with pytest.raises(ValueError):
        gate5_closure_verdict(**pieces, minimum_variance_jump=float("nan"))


def test_solver_accepts_a_time_dependent_bias():
    """The bias may be switched on after formation, and it then does something.

    A callable is evaluated at the current tau, so a network can form
    symmetrically and only then feel the tilt. The control run and the biased run
    must differ, and the difference must grow with the bias, otherwise the
    annihilation experiment would be measuring nothing.
    """
    params = PTUMParameters(V0=1.0e64)
    configuration = seed_lattice_configuration(
        params, n_cells=12, box_size_over_mu=8.0, rng=np.random.default_rng(11),
        phi_over_phi_c=1.05,
    )

    def run(bias):
        return run_twofield_lattice_waterfall(
            params,
            Phi_initial=configuration["Phi"],
            Phi_dot_initial=configuration["Phi_dot"],
            psi_initial=configuration["psi"],
            psi_dot_initial=configuration["psi_dot"],
            box_size_over_mu=8.0,
            tau_span=(0.0, 14.0),
            n_output_points=57,
            rtol=1.0e-7,
            atol=1.0e-9,
            max_rhs_evaluations=400_000,
            bias_over_mu3=bias,
        )

    control = run(0.0)
    ramped = run(lambda tau: 40.0 * 0.5 * (1.0 + math.tanh((tau - 6.0) / 0.25)))
    assert control["success"] is True and ramped["success"] is True
    control_mean = float(control["psi_mean"][-1])
    ramped_mean = float(ramped["psi_mean"][-1])
    # The bias moves the mean by a few per cent of psi_0 in this window, which is
    # the frozen-network regime: the walls are already formed and the wells hold
    # the field, so the response is slow. What matters is that it is real.
    assert abs(ramped_mean) > 5.0 * abs(control_mean)
    assert abs(ramped_mean) > 0.02 * float(params.psi_0)
    assert math.isfinite(float(ramped["max_abs_rhs_energy_balance_residual_relative"]))

    with pytest.raises(ValueError):
        run(lambda tau: float("nan"))
