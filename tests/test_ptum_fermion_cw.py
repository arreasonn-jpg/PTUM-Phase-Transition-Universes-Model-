"""Regressions for the matrix-valued Dirac Coleman-Weinberg helper."""
import math

import numpy as np
import pytest

from ptum_fermion_cw import dirac_fermion_cw_msbar


def test_one_flavour_matches_scalar_msbar_formula_and_derivative():
    mass, slope, mu = 3.0, 0.4, 2.0
    result = dirac_fermion_cw_msbar([[mass]], [[slope]], mu, 3)
    expected_v = -3.0 / (16.0 * math.pi**2) * mass**4 * (
        math.log(mass**2 / mu**2) - 1.5
    )
    expected_dv = -3.0 / (4.0 * math.pi**2) * mass**3 * slope * (
        math.log(mass**2 / mu**2) - 1.0
    )
    assert result["potential"] == pytest.approx(expected_v, rel=1e-13)
    assert result["dV_dpsi"] == pytest.approx(expected_dv, rel=1e-13)


def test_complex_flavour_matrix_derivative_matches_finite_difference():
    mass = np.array([[2.1 + 0.2j, 0.3 - 0.1j],
                     [0.15 + 0.05j, 1.4 - 0.25j]])
    slope = np.array([[0.12 - 0.03j, 0.04 + 0.02j],
                      [-0.02 + 0.01j, 0.08 + 0.05j]])
    mu = 1.7
    analytic = dirac_fermion_cw_msbar(mass, slope, mu)["dV_dpsi"]
    step = 2e-6
    plus = dirac_fermion_cw_msbar(
        mass + step*slope, np.zeros_like(slope), mu
    )["potential"]
    minus = dirac_fermion_cw_msbar(
        mass - step*slope, np.zeros_like(slope), mu
    )["potential"]
    assert analytic == pytest.approx((plus-minus)/(2*step), rel=2e-8, abs=2e-10)


def test_zero_mass_eigenvalue_has_finite_continuous_limit():
    result = dirac_fermion_cw_msbar(
        [[2.0, 0.0], [0.0, 0.0]],
        [[0.1, 0.0], [0.0, 0.3]], 1.0
    )
    assert math.isfinite(result["potential"])
    assert math.isfinite(result["dV_dpsi"])
    assert result["eigenvalues_MdaggerM"] == pytest.approx([0.0, 4.0])


@pytest.mark.parametrize(
    "mass, slope, mu, nc",
    [
        ([[1.0, 0.0]], [[1.0]], 1.0, 1),
        ([[1.0]], [[1.0, 0.0]], 1.0, 1),
        ([[1.0]], [[1.0]], 0.0, 1),
        ([[1.0]], [[1.0]], 1.0, 0),
        ([[float("nan")]], [[1.0]], 1.0, 1),
    ],
)
def test_invalid_inputs_fail_closed(mass, slope, mu, nc):
    with pytest.raises(ValueError):
        dirac_fermion_cw_msbar(mass, slope, mu, nc)
