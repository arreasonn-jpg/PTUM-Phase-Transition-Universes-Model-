"""Tests for the normal-ordering counterterm that closes obstruction (a)."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_quartic_counterterm import normal_ordered_quartic, quartic_counterterm_scan
from ptum_task1_simulation import PTUMParameters

PARAMS = PTUMParameters(V0=1.0e64)


def test_normal_ordering_vanishes_on_the_vacuum_state():
    """``:s^4:`` has zero expectation on the state it is ordered against.

    For a zero-mean Gaussian with variance V the identity is
    ``<s^4> = 3 V^2``; substituting ``V = V_0`` into
    ``s^4 - 6 V_0 s^2 + 3 V_0^2`` must therefore give zero. This fixes the
    coefficients 6 and 3, which are the whole content of the counterterm.
    """
    rng = np.random.default_rng(7)
    v0 = 0.25
    field = rng.normal(0.0, np.sqrt(v0), size=200_000)
    assert np.mean(field**4) == pytest.approx(3.0 * v0**2, rel=0.03)
    ordered = normal_ordered_quartic(field, v0)
    assert abs(np.mean(ordered)) < 0.01 * 3.0 * v0**2

    with pytest.raises(ValueError):
        normal_ordered_quartic(field, -1.0)


@pytest.fixture(scope="module")
def scan():
    return quartic_counterterm_scan(PARAMS, n_realizations=16)


def test_paired_subtraction_still_diverges(scan):
    """The step-2 obstruction is reproduced: the paired quartic grows with 1/a.

    Without the counterterm the logarithm of the quartic rises with the cutoff
    with a slope of order one, which is what step 2 reported and what motivated
    this module.
    """
    assert scan["paired_slope_in_cutoff"] > 0.3
    values = [row["paired_quartic_over_lambda4"] for row in scan["rows"]]
    assert values == sorted(values)


def test_normal_ordering_stops_the_divergence(scan):
    """The normal-ordered quartic is flat in the cutoff while the paired one is not.

    The test is a comparison on the same ensembles, so it cannot pass by the
    counterterm simply being large: the slope must collapse and the residual
    spread must stay inside the stated tolerance.
    """
    assert abs(scan["normal_ordered_slope_in_cutoff"]) < 0.25
    assert scan["normal_ordered_residual_spread"] < 0.5
    assert scan["counterterm_closes_the_quartic"] is True
    assert abs(scan["paired_slope_in_cutoff"]) > 4.0 * abs(
        scan["normal_ordered_slope_in_cutoff"]
    )


def test_counterterm_is_grid_dependent_and_not_fitted(scan):
    """Both counterterms grow like 1/a^2, and neither is a free parameter.

    ``delta_lambda/lambda = -6 V_0`` and ``delta_m2 = -3 lambda V_0`` with the
    measured ``V_0``. On the coarsest grid the correction is modest; by 32^3 it
    exceeds the bare coupling, which is a warning that the quartic is a strongly
    cutoff-dependent operator on these lattices and is reported as such.
    """
    rows = scan["rows"]
    magnitudes = [abs(row["delta_lambda_over_lambda"]) for row in rows]
    assert magnitudes == sorted(magnitudes)
    assert magnitudes[-1] > 1.0
    assert rows[0]["delta_lambda_over_lambda"] == pytest.approx(
        -6.0 * rows[0]["vacuum_variance"], rel=1e-12
    )
    assert rows[0]["delta_mass_squared"] == pytest.approx(
        -3.0 * float(PARAMS.lambda_psi) * rows[0]["vacuum_variance"], rel=1e-12
    )
    assert scan["policy"]["counterterm_fitted"] is False
    assert scan["policy"]["two_loop_matching_done"] is False


def test_scan_validates_its_inputs():
    with pytest.raises(ValueError):
        quartic_counterterm_scan(PARAMS, grid_sizes=(16, 8, 32))
    with pytest.raises(ValueError):
        quartic_counterterm_scan(PARAMS, grid_sizes=(8, 16))
    with pytest.raises(ValueError):
        quartic_counterterm_scan(PARAMS, n_realizations=2)
