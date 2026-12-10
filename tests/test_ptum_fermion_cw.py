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


def test_cw_is_invariant_under_independent_flavour_basis_rotations():
    rng = np.random.default_rng(20261205)

    def unitary():
        z = rng.normal(size=(3, 3)) + 1j*rng.normal(size=(3, 3))
        q, r = np.linalg.qr(z)
        phases = np.diag(r)
        return q @ np.diag(phases / np.abs(phases)).conj()

    mass = np.array([
        [1.8 + 0.2j, 0.2 - 0.1j, 0.05j],
        [0.1 + 0.04j, 1.2 - 0.3j, 0.12],
        [0.03, -0.08j, 0.7 + 0.1j],
    ])
    slope = np.array([
        [0.12, 0.03j, -0.02],
        [0.01j, -0.04, 0.05],
        [0.02, 0.01j, 0.07],
    ])
    left, right = unitary(), unitary()
    baseline = dirac_fermion_cw_msbar(mass, slope, 1.3, 3)
    rotated = dirac_fermion_cw_msbar(
        left @ mass @ right.conj().T,
        left @ slope @ right.conj().T,
        1.3,
        3,
    )
    assert rotated["potential"] == pytest.approx(
        baseline["potential"], rel=2e-13, abs=2e-13
    )
    assert rotated["dV_dpsi"] == pytest.approx(
        baseline["dV_dpsi"], rel=2e-13, abs=2e-13
    )


def test_explicit_renormalization_scale_derivative_matches_trace_identity():
    mass = np.array([[2.0 + 0.1j, 0.2], [0.05j, 1.1 - 0.2j]])
    slope = np.zeros_like(mass)
    mu = 1.6
    nc = 3
    step = 1e-5
    plus = dirac_fermion_cw_msbar(mass, slope, mu*np.exp(step), nc)["potential"]
    minus = dirac_fermion_cw_msbar(mass, slope, mu*np.exp(-step), nc)["potential"]
    numerical = (plus-minus)/(2*step)
    gram = mass.conj().T @ mass
    expected = nc/(8*math.pi**2) * float(np.trace(gram @ gram).real)
    assert numerical == pytest.approx(expected, rel=2e-9, abs=2e-10)
