"""Finite-temperature one-loop Dirac-fermion free energy for supplied mass matrices.

This is a thermal (not vacuum Coleman-Weinberg) determinant. The mass matrix,
colour multiplicity, and field derivative are caller supplied; no PTUM Wilson
coefficient or Standard Model mass texture is inferred here.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad


def _validated_mass_matrix(mass_matrix):
    matrix = np.asarray(mass_matrix, dtype=np.complex128)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1] or matrix.shape[0] == 0:
        raise ValueError("mass_matrix must be a non-empty square matrix")
    if not np.all(np.isfinite(matrix)):
        raise ValueError("mass_matrix must contain only finite values")
    return matrix


def _validated_colour(colour_multiplicity):
    if (isinstance(colour_multiplicity, bool)
            or not isinstance(colour_multiplicity, int)
            or colour_multiplicity < 1):
        raise ValueError("colour_multiplicity must be a positive integer")
    return colour_multiplicity


def _thermal_integrals(y):
    """Return I(y)=int x^2 log(1+exp(-sqrt(x^2+y^2))) dx and its slope kernel."""
    y = float(y)

    def occupation_integrand(x):
        energy = math.hypot(x, y)
        if energy == 0.0:
            return 0.0
        fermi = math.exp(-energy) / (1.0 + math.exp(-energy))
        return x * x * fermi / energy

    def free_integrand(x):
        energy = math.hypot(x, y)
        return x * x * float(np.logaddexp(0.0, -energy))

    integral, error = quad(free_integrand, 0.0, np.inf, epsabs=2e-11, epsrel=2e-10, limit=250)
    derivative_integral, derivative_error = quad(
        occupation_integrand, 0.0, np.inf, epsabs=2e-11, epsrel=2e-10, limit=250
    )
    if not all(math.isfinite(v) for v in (integral, error, derivative_integral, derivative_error)):
        raise ArithmeticError("thermal Fermi integrals did not converge to finite values")
    return integral, derivative_integral


def _mass_squared_spectrum(matrix):
    hermitian = matrix.conj().T @ matrix
    eigenvalues, eigenvectors = np.linalg.eigh(hermitian)
    scale = max(1.0, float(np.max(np.abs(eigenvalues))))
    if float(np.min(eigenvalues)) < -1e-12 * scale:
        raise ArithmeticError("M^dagger M is not positive semidefinite within roundoff")
    return np.maximum(eigenvalues, 0.0), eigenvectors


def thermal_fermion_free_energy(mass_matrix, temperature, colour_multiplicity=1):
    """Thermal free-energy density for Dirac flavours with masses from M.

    Uses four spin/particle degrees of freedom per Dirac flavour and colour.
    The result is -2 N_c T^4/pi^2 sum_i I(m_i/T), in natural units.
    """
    matrix = _validated_mass_matrix(mass_matrix)
    nc = _validated_colour(colour_multiplicity)
    if isinstance(temperature, bool) or not math.isfinite(float(temperature)) or float(temperature) < 0:
        raise ValueError("temperature must be finite and non-negative")
    temperature = float(temperature)
    if temperature == 0.0:
        return 0.0
    masses2, _ = _mass_squared_spectrum(matrix)
    prefactor = -2.0 * nc * temperature**4 / math.pi**2
    total = sum(_thermal_integrals(math.sqrt(float(value)) / temperature)[0] for value in masses2)
    return prefactor * total


def thermal_fermion_dV_dfield(
    mass_matrix, mass_matrix_derivative, temperature, colour_multiplicity=1
):
    """Derivative of thermal free energy for a real background field.

    M' = dM/dfield is supplied by the caller. The trace derivative is evaluated
    in the eigenbasis of M^dagger M, so eigenvector derivatives are not needed;
    the expression remains valid for degenerate singular values.
    """
    matrix = _validated_mass_matrix(mass_matrix)
    derivative = np.asarray(mass_matrix_derivative, dtype=np.complex128)
    if derivative.shape != matrix.shape or not np.all(np.isfinite(derivative)):
        raise ValueError("mass_matrix_derivative must be finite and match mass_matrix shape")
    nc = _validated_colour(colour_multiplicity)
    if isinstance(temperature, bool) or not math.isfinite(float(temperature)) or float(temperature) < 0:
        raise ValueError("temperature must be finite and non-negative")
    temperature = float(temperature)
    if temperature == 0.0:
        return 0.0

    masses2, eigenvectors = _mass_squared_spectrum(matrix)
    b_derivative = derivative.conj().T @ matrix + matrix.conj().T @ derivative
    projected = eigenvectors.conj().T @ b_derivative @ eigenvectors
    diagonal_derivatives = np.real(np.diag(projected))
    total = 0.0
    for mass2, dmass2 in zip(masses2, diagonal_derivatives):
        _, occupation_integral = _thermal_integrals(math.sqrt(float(mass2)) / temperature)
        # dF/d(m^2) = N_c T^2/pi^2 * integral[x^2/(E(exp(E)+1)) dx].
        total += float(dmass2) * nc * temperature**2 / math.pi**2 * occupation_integral
    return float(total)


def chiral_yukawa_mass_matrix(yukawa_matrix, wilson_matrix, higgs_vev, psi, cutoff):
    """Build M_f(psi)=h/sqrt(2)[Y_f+(psi/Lambda)C_f] and dM_f/dpsi.

    Natural units are assumed: h, psi and cutoff must use the same mass unit.
    Y_f and C_f are dimensionless flavour matrices. This is a chiral-SM
    Yukawa/Wilson parameterization, not a vector-like Dirac interaction.
    The caller supplies the matrices; no physical texture is inferred.
    """
    yukawa = _validated_mass_matrix(yukawa_matrix)
    wilson = _validated_mass_matrix(wilson_matrix)
    if wilson.shape != yukawa.shape:
        raise ValueError("wilson_matrix must match yukawa_matrix shape")
    scalars = (higgs_vev, psi, cutoff)
    if any(isinstance(value, bool) or not math.isfinite(float(value)) for value in scalars):
        raise ValueError("higgs_vev, psi and cutoff must be finite real scalars")
    higgs_vev, psi, cutoff = map(float, scalars)
    if higgs_vev < 0.0:
        raise ValueError("higgs_vev must be non-negative")
    if cutoff <= 0.0:
        raise ValueError("cutoff must be strictly positive")
    factor = higgs_vev / math.sqrt(2.0)
    mass_matrix = factor * (yukawa + (psi / cutoff) * wilson)
    mass_derivative = factor * wilson / cutoff
    if not np.all(np.isfinite(mass_matrix)) or not np.all(np.isfinite(mass_derivative)):
        raise ArithmeticError("constructed chiral mass matrix overflowed")
    return mass_matrix, mass_derivative
