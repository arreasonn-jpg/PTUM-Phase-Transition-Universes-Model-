"""Tests for the assembled Gate 5 verdict, and for the biased solver it needs."""
from __future__ import annotations

import copy
import math

import numpy as np
import pytest

from ptum_bias_scan import invert_requirement
from ptum_explicit_breaking import explicit_breaking_audit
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
    tilt = float(requirement["minimum_vacuum_split_GeV4"]) / (2.0 * network["vev_GeV"])
    breaking = explicit_breaking_audit(params, epsilon=tilt)
    return {
        "network": network,
        "requirement": requirement,
        "bias_inversion": inversion,
        "counterterm": counterterm,
        "occupation": occupation,
        "breaking": breaking,
    }


def test_the_statuses_match_the_agreed_table(pieces):
    """Each criterion carries the status the review assigned to it.

    Three pass outright, two are provisional because the measurement is necessary
    but not sufficient, one is conditional, one is not validated, one fails, and
    the declared parameter is labelled as a declaration rather than evidence.
    """
    verdict = gate5_closure_verdict(**pieces)
    assert verdict["schema_version"] == 3
    statuses = {name: check["status"] for name, check in verdict["criteria"].items()}
    assert statuses == {
        "network_forms": "PASS",
        # Downgraded from PASS: the area slope is the expansion exponent, and the
        # network never coarsens. The correction is in ptum_network_diagnostics.
        "network_coarsens": "FAIL",
        "bias_bound_computed": "PASS",
        "conditional_analytic_disappearance_before_bbn": "CONDITIONAL",
        "quartic_normal_ordering": "PROVISIONAL_PASS",
        "energy_weighted_classicality": "PROVISIONAL_PASS",
        "wall_annihilation_under_bias": "NOT_VALIDATED",
        "sm_derived_bias": "FAIL",
        "explicit_z2_breaking_declared": "DECLARED",
    }
    coarsen_val = verdict["criteria"]["network_coarsens"]["value"]
    assert coarsen_val["sign_mask_frozen"] is True
    assert coarsen_val["wall_translation_detected"] is False
    assert coarsen_val["domain_count_first"] == coarsen_val["domain_count_last"] > 2
    assert coarsen_val["euler_characteristic_abs_drift"] == 0
    assert coarsen_val["spectrum_l1_drift"] == 0.0
    assert verdict["verdict"] == "NOT MET"
    assert verdict["closed"] is False
    assert set(verdict["blocking_criteria"]) == {
        "conditional_analytic_disappearance_before_bbn",
        "wall_annihilation_under_bias",
        "network_coarsens",
    }
    assert verdict["status_counts"]["PROVISIONAL_PASS"] == 2


def test_changing_the_claim_is_recorded_not_hidden(pieces):
    """The SM failure stops blocking only because the claim was weakened.

    Under the original gate text the derivation was the point, so the same object
    must still list it as blocking there, together with the declared parameter.
    """
    verdict = gate5_closure_verdict(**pieces)
    assert verdict["claim_changed"] is True
    assert verdict["criteria"]["sm_derived_bias"]["status"] == "FAIL"
    assert verdict["criteria"]["sm_derived_bias"]["blocks_current_claim"] is False
    assert verdict["criteria"]["sm_derived_bias"]["blocks_original_claim"] is True
    assert "sm_derived_bias" in verdict["blocking_criteria_under_original_claim"]
    assert "explicit_z2_breaking_declared" in verdict["blocking_criteria_under_original_claim"]
    assert "weakened" in verdict["summary"]


def test_an_annihilation_experiment_can_close_the_gate(pieces):
    """The verdict is not welded shut: supplying the missing experiment flips it.

    With the declared breaking and an experiment that watched a formed network
    vanish, nothing blocks the current claim. This is what the gate is waiting
    for, and the test fixes the shape of the evidence that would close it.
    """
    fabricated = copy.deepcopy(pieces)
    # The gate also needs a network that actually coarsens, since the measured one
    # does not: a negative area slope turned out to be 1/a dilution.
    diag = fabricated["network"]["coarsening_diagnostics"]
    diag["coarsening_detected"] = True
    diag["network_regime"] = "coarsening"
    diag["sign_structure_frozen"] = False
    diag["sign_mask_frozen"] = False
    diag["wall_translation_detected"] = False
    diag["topology"]["topology_changed"] = True
    verdict = gate5_closure_verdict(
        **fabricated,
        annihilation={
            "network_vanished": True,
            "method": "expanding box, bias switched on after formation",
            "bias_over_mu3": 1.6e-8,
            "required_bias_over_mu3": 1.6e-8,
            "evidence": "area density falls to zero after the ramp",
        },
    )
    assert verdict["criteria"]["wall_annihilation_under_bias"]["status"] == "PASS"
    assert verdict["blocking_criteria"] == []
    assert verdict["verdict"] == "MET"
    assert verdict["closed"] is True

    # Fail-closed guard: flipping coarsening_detected alone while frozen or
    # translating flags stay True must not pass network_coarsens.
    inconsistent_frozen = copy.deepcopy(pieces)
    inconsistent_frozen["network"]["coarsening_diagnostics"]["coarsening_detected"] = True
    inconsistent_frozen["network"]["coarsening_diagnostics"]["network_regime"] = "coarsening"
    blocked_frozen = gate5_closure_verdict(
        **inconsistent_frozen,
        annihilation={"network_vanished": True, "method": "supplied"},
    )
    assert blocked_frozen["criteria"]["network_coarsens"]["status"] == "FAIL"
    assert blocked_frozen["verdict"] == "NOT MET"

    inconsistent_translation = copy.deepcopy(fabricated)
    inconsistent_translation["network"]["coarsening_diagnostics"]["wall_translation_detected"] = True
    blocked_translation = gate5_closure_verdict(
        **inconsistent_translation,
        annihilation={"network_vanished": True, "method": "supplied"},
    )
    assert blocked_translation["criteria"]["network_coarsens"]["status"] == "FAIL"
    assert blocked_translation["verdict"] == "NOT MET"

    failing = gate5_closure_verdict(
        **fabricated, annihilation={"network_vanished": False}
    )
    assert failing["verdict"] == "NOT MET"
    # Without the coarsening correction the fabricated experiment alone is not
    # enough, which is the guard that the downgrade is load-bearing.
    uncorrected = copy.deepcopy(pieces)
    still_blocked = gate5_closure_verdict(
        **uncorrected,
        annihilation={"network_vanished": True, "method": "supplied"},
    )
    assert "network_coarsens" in still_blocked["blocking_criteria"]


def test_missing_measurements_never_pass():
    """An absent piece is reported as unsatisfied, not as a silent default."""
    verdict = gate5_closure_verdict(
        network=None, requirement=None, counterterm=None, occupation=None
    )
    assert verdict["verdict"] == "NOT MET"
    for name, check in verdict["criteria"].items():
        if name == "wall_annihilation_under_bias":
            continue
        assert check["status"] == "NOT_MEASURED"
        assert check["satisfied"] is False
    assert verdict["claim_changed"] is False


def test_the_conditional_disappearance_is_placed_relative_to_bbn(pieces):
    """The analytic statement sits dozens of e-folds above H_BBN and says so."""
    verdict = gate5_closure_verdict(**pieces)
    check = verdict["criteria"]["conditional_analytic_disappearance_before_bbn"]
    assert check["status"] == "CONDITIONAL"
    assert check["value"]["hubble_at_annihilation_GeV"] > 100.0
    assert check["value"]["efolds_before_bbn"] > 50.0
    assert "not simulated" in check["evidence"]
    assert check["value"]["source"].startswith("the declared tilt")


def test_the_classicality_check_uses_the_energy_share_not_the_mean(pieces):
    """The mean occupation is reported but the energy share decides."""
    verdict = gate5_closure_verdict(**pieces)
    check = verdict["criteria"]["energy_weighted_classicality"]
    assert check["status"] == "PROVISIONAL_PASS"
    assert check["value"]["energy_share_above_ten"] > 0.9
    assert check["value"]["median_occupation"] < 10.0
    assert check["value"]["uv_spectral_slope"] < -1.0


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
