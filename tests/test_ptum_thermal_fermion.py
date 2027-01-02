import math

import numpy as np
import pytest

from ptum_thermal_fermion import (
    thermal_fermion_dV_dfield,
    thermal_fermion_free_energy,
)


def test_massless_dirac_free_energy_has_correct_four_degree_limit():
    result = thermal_fermion_free_energy([[0.0]], 2.5, colour_multiplicity=1)
    expected = -(7.0 * math.pi**2 / 180.0) * 2.5**4
    assert result == pytest.approx(expected, rel=2e-9)


def test_colour_and_flavour_multiplicities_are_linear():
    one = thermal_fermion_free_energy(np.diag([0.0, 1.0]), 3.0, 1)
    two_colours = thermal_fermion_free_energy(np.diag([0.0, 1.0]), 3.0, 2)
    two_flavours = thermal_fermion_free_energy(np.zeros((2, 2)), 3.0, 1)
    one_flavour = thermal_fermion_free_energy([[0.0]], 3.0, 1)
    assert two_colours == pytest.approx(2.0 * one)
    assert two_flavours == pytest.approx(2.0 * one_flavour)


def test_thermal_free_energy_is_flavour_basis_invariant():
    matrix = np.array([[1.0, 0.2j], [0.1, 2.0]], dtype=complex)
    left, _ = np.linalg.qr(np.array([[1.0, 1.0j], [2.0j, 1.0]], dtype=complex))
    right, _ = np.linalg.qr(np.array([[1.0j, 2.0], [1.0, 1.0]], dtype=complex))
    rotated = left @ matrix @ right.conj().T
    assert thermal_fermion_free_energy(matrix, 4.0, 3) == pytest.approx(
        thermal_fermion_free_energy(rotated, 4.0, 3), rel=2e-11, abs=1e-11
    )


def test_thermal_force_matches_field_finite_difference():
    temperature = 2.0
    mass = 0.7
    slope = 0.4
    matrix = np.array([[mass]], dtype=complex)
    derivative = np.array([[slope]], dtype=complex)
    analytic = thermal_fermion_dV_dfield(matrix, derivative, temperature, 3)
    step = 1e-5
    plus = thermal_fermion_free_energy([[mass + slope * step]], temperature, 3)
    minus = thermal_fermion_free_energy([[mass - slope * step]], temperature, 3)
    numeric = (plus - minus) / (2.0 * step)
    assert analytic == pytest.approx(numeric, rel=2e-7, abs=1e-9)


def test_zero_temperature_limit_is_zero():
    assert thermal_fermion_free_energy([[1.2]], 0.0, 3) == 0.0
    assert thermal_fermion_dV_dfield([[1.2]], [[0.5]], 0.0, 3) == 0.0


@pytest.mark.parametrize(
    "matrix,temperature,nc",
    [
        ([[1.0, 2.0]], 1.0, 1),
        ([[float("nan")]], 1.0, 1),
        ([[1.0]], -1.0, 1),
        ([[1.0]], 1.0, 0),
        ([[1.0]], 1.0, True),
    ],
)
def test_thermal_free_energy_rejects_invalid_inputs(matrix, temperature, nc):
    with pytest.raises(ValueError):
        thermal_fermion_free_energy(matrix, temperature, nc)


def test_thermal_force_rejects_derivative_shape_mismatch():
    with pytest.raises(ValueError):
        thermal_fermion_dV_dfield([[1.0]], [[1.0, 0.0]], 1.0)


def test_chiral_yukawa_wilson_mass_matrix_and_derivative():
    from ptum_thermal_fermion import chiral_yukawa_mass_matrix

    yukawa = np.array([[0.2, 0.03j], [0.01, 0.4]], dtype=complex)
    wilson = np.array([[0.5, 0.0], [0.02j, -0.1]], dtype=complex)
    higgs_vev, psi, cutoff = 246.0, 12.0, 1.0e6
    mass, derivative = chiral_yukawa_mass_matrix(yukawa, wilson, higgs_vev, psi, cutoff)
    expected = higgs_vev / math.sqrt(2.0) * (yukawa + psi / cutoff * wilson)
    expected_derivative = higgs_vev / (math.sqrt(2.0) * cutoff) * wilson
    assert mass == pytest.approx(expected)
    assert derivative == pytest.approx(expected_derivative)


def test_chiral_mass_matrix_zero_higgs_limit_and_linear_psi_derivative():
    from ptum_thermal_fermion import chiral_yukawa_mass_matrix

    y = np.eye(2, dtype=complex)
    c = np.array([[0.2, 0.1], [0.0, -0.3]], dtype=complex)
    zero_mass, zero_derivative = chiral_yukawa_mass_matrix(y, c, 0.0, 5.0, 100.0)
    assert np.all(zero_mass == 0.0)
    assert np.all(zero_derivative == 0.0)
    m0, _ = chiral_yukawa_mass_matrix(y, c, 100.0, 0.0, 1000.0)
    m1, dm = chiral_yukawa_mass_matrix(y, c, 100.0, 1.0, 1000.0)
    assert m1 - m0 == pytest.approx(dm)


def test_chiral_mass_matrix_rejects_invalid_scales_and_shapes():
    from ptum_thermal_fermion import chiral_yukawa_mass_matrix

    with pytest.raises(ValueError):
        chiral_yukawa_mass_matrix([[1.0]], [[1.0, 0.0]], 246.0, 0.0, 1e6)
    with pytest.raises(ValueError):
        chiral_yukawa_mass_matrix([[1.0]], [[1.0]], 246.0, 0.0, 0.0)
    with pytest.raises(ValueError):
        chiral_yukawa_mass_matrix([[1.0]], [[1.0]], -1.0, 0.0, 1e6)
    with pytest.raises(ValueError):
        chiral_yukawa_mass_matrix([[1.0]], [[1.0]], 246.0, float("nan"), 1e6)


def test_chiral_mass_matrix_thermal_force_matches_full_psi_difference():
    from ptum_thermal_fermion import chiral_yukawa_mass_matrix

    y = np.array([[0.3, 0.02j], [0.01, 0.6]], dtype=complex)
    c = np.array([[0.2, 0.03], [0.0, -0.1]], dtype=complex)
    h, psi, cutoff, temperature = 174.0, 2.0e3, 2.0e6, 120.0
    mass, derivative = chiral_yukawa_mass_matrix(y, c, h, psi, cutoff)
    analytic = thermal_fermion_dV_dfield(mass, derivative, temperature, 3)
    step = 0.1
    plus, _ = chiral_yukawa_mass_matrix(y, c, h, psi + step, cutoff)
    minus, _ = chiral_yukawa_mass_matrix(y, c, h, psi - step, cutoff)
    numeric = (
        thermal_fermion_free_energy(plus, temperature, 3)
        - thermal_fermion_free_energy(minus, temperature, 3)
    ) / (2.0 * step)
    assert analytic == pytest.approx(numeric, rel=3e-7, abs=1e-12)

def test_thermal_force_is_invariant_under_both_flavour_basis_rotations():
    from ptum_thermal_fermion import thermal_fermion_dV_dfield

    mass = np.array([[0.8, 0.2j], [0.1, 1.1]], dtype=complex)
    derivative = np.array([[0.3, 0.05], [-0.02j, -0.1]], dtype=complex)
    left, _ = np.linalg.qr(
        np.array([[1.0, 0.4j], [0.3j, 1.0]], dtype=complex)
    )
    right, _ = np.linalg.qr(
        np.array([[0.2j, 1.0], [1.0, 0.3]], dtype=complex)
    )

    original = thermal_fermion_dV_dfield(mass, derivative, 1.7, 3)
    rotated = thermal_fermion_dV_dfield(
        left @ mass @ right.conj().T,
        left @ derivative @ right.conj().T,
        1.7,
        3,
    )
    assert rotated == pytest.approx(original, rel=2e-11, abs=1e-12)


def test_thermal_force_degenerate_singular_values_matches_directional_difference():
    from ptum_thermal_fermion import thermal_fermion_dV_dfield

    # M^dagger M has an exactly degenerate spectrum. The trace derivative
    # must not depend on a choice of eigenvectors inside this eigenspace.
    mass = 0.9 * np.eye(2, dtype=complex)
    derivative = np.array([[0.2, 0.1j], [0.1j, -0.15]], dtype=complex)
    temperature = 1.3
    analytic = thermal_fermion_dV_dfield(mass, derivative, temperature, 3)
    step = 2.0e-5
    plus = thermal_fermion_free_energy(mass + step * derivative, temperature, 3)
    minus = thermal_fermion_free_energy(mass - step * derivative, temperature, 3)
    numeric = (plus - minus) / (2.0 * step)
    assert analytic == pytest.approx(numeric, rel=3e-7, abs=1e-10)

