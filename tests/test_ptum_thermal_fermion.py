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
