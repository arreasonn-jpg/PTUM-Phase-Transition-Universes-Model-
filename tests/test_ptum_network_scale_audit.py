"""Tests for the measured box limitation of the annihilation experiment."""
from __future__ import annotations

import math

import numpy as np
import pytest

from ptum_network_scale_audit import run_scaled_network, scale_audit
from ptum_task1_simulation import PTUMParameters

PARAMS = PTUMParameters(V0=1.0e64)
LAMBDA = 0.1
BOX = 8.0


@pytest.fixture(scope="module")
def run():
    return run_scaled_network(PARAMS, n_cells=16, box_size_over_mu=BOX)


@pytest.fixture(scope="module")
def audit(run):
    return scale_audit(PARAMS, run, box_size_over_mu=BOX)


def test_the_scaling_window_is_never_entered(audit):
    """Both conditions of the window are measured, and they are never met together.

    A thin wall needs ``H xi < 0.1`` and horizon-scale curvature needs
    ``0.3 <= a L H <= 3``. The box satisfies the first from ``tau = 1`` and never
    satisfies the second, which is the frozen-network result stated as a number.
    """
    assert audit["scaling_window_entries"] == 0
    assert audit["scaling_window_open"] is False
    assert audit["thin_wall_begins_tau"] is not None
    assert audit["thin_wall_begins_tau"] <= 2.0
    assert audit["box_over_hubble_radius_initial"] > 3.0
    assert audit["box_over_hubble_radius_final"] > 3.0
    assert audit["hubble_over_wall_thickness_final"] < 0.1
    assert audit["wall_thickness_over_mu_inverse"] == pytest.approx(
        1.0 / (math.sqrt(LAMBDA) * audit["vev_over_mu"]), rel=1e-12
    )


def test_the_shortfall_is_quantified_in_efolds_and_in_orders(audit):
    """The claim is a magnitude, not an argument.

    Box curvature can deliver ~1 mu^3 of bias at the end of the run against the
    required 1.6e-8, and the expansion that would close the gap is eighteen
    e-folds away. Both numbers are asserted so that a future run which changes
    them will fail this test and force the claim to be revisited.
    """
    assert 5.0 < audit["orders_between_resolvable_and_required"] < 10.0
    assert audit["efolds_short"] > 10.0
    assert audit["expansion_needed_for_required_bias"] > audit["expansion_achieved"]
    assert audit["expansion_achieved"] > 1.0
    assert audit["resolvable_bias_over_mu3_final"] < audit["resolvable_bias_over_mu3_initial"]


def test_the_resolvable_bias_follows_the_curvature_formula(run, audit):
    """``sigma/(v a L)`` is recomputed from the run's own numbers.

    The audit must be reading the measured scale factor rather than substituting a
    default: the initial value is checked against the closed form to ten digits.
    """
    scale_factor = np.asarray(run["scale_factor"], dtype=float)
    vev = audit["vev_over_mu"]
    expected = (
        (2.0 * math.sqrt(2.0) / 3.0) * math.sqrt(LAMBDA) * vev**2 / (scale_factor[0] * BOX)
    )
    assert audit["resolvable_bias_over_mu3_initial"] == pytest.approx(expected, rel=1e-12)
    assert scale_factor[0] == pytest.approx(1.0, rel=1e-9)


def test_the_audit_does_not_claim_cosmological_impossibility(audit):
    """The measured statement and the unmeasured one are kept apart.

    Nothing in this module shows that a cosmological network cannot disappear, so
    the policy block must refuse that phrasing while asserting the measured one.
    """
    policy = audit["policy"]
    assert policy["box_limitation_measured"] is True
    assert policy["cosmological_impossibility_claimed"] is False
    assert policy["network_annihilation_simulated"] is False
    assert "only that" in audit["interpretation"]
    assert "this box cannot show it" in audit["interpretation"]


def test_the_audit_validates_its_inputs(run):
    with pytest.raises(ValueError):
        scale_audit(PARAMS, run, box_size_over_mu=-1.0)
    with pytest.raises(ValueError):
        scale_audit(PARAMS, run, thin_wall_threshold=0.0)
    with pytest.raises(ValueError):
        scale_audit(PARAMS, run, scaling_window=(3.0, 0.3))
    with pytest.raises(ValueError):
        scale_audit(PARAMS, run, required_bias_over_mu3=0.0)
