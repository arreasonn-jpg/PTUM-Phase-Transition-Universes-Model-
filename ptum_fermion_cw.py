"""MS-bar one-loop fermion determinant for supplied Dirac mass matrices.

This is a fermion-only, constant-background contribution. It is not a
renormalized real-time stress tensor, a complete SM effective potential,
or a PTUM prediction until the mass matrices, Higgs background, matching
conditions, and EFT counterterms are specified.
"""
import math

import numpy as np


def dirac_fermion_cw_msbar(mass_matrix, dmass_dpsi, mu_ren, color_multiplicity=1):
    """Return V1 and dV1/dpsi for Dirac fermions in the MS-bar scheme.

    V1 = -Nc/(16*pi**2) Tr[B**2 (log(B/mu_ren**2) - 3/2)],
    B = M^dagger M.

    dV1/dpsi = -Nc/(4*pi**2) Re Tr[
        B (log(B/mu_ren**2) - I) M^dagger (dM/dpsi)
    ].

    Zero eigenvalues use the continuous limits x**2 log(x) -> 0 and
    x log(x) -> 0. Inputs use one consistent mass unit; psi uses the
    same unit system as dmass_dpsi. Nc counts identical color copies.
    """
    if isinstance(color_multiplicity, bool) or not isinstance(color_multiplicity, int):
        raise ValueError("color_multiplicity must be a positive integer")
    if color_multiplicity < 1:
        raise ValueError("color_multiplicity must be a positive integer")
    if not math.isfinite(float(mu_ren)) or float(mu_ren) <= 0.0:
        raise ValueError("mu_ren must be finite and positive")

    mass = np.asarray(mass_matrix, dtype=np.complex128)
    derivative = np.asarray(dmass_dpsi, dtype=np.complex128)
    if mass.ndim != 2 or mass.shape[0] != mass.shape[1]:
        raise ValueError("mass_matrix must be square")
    if derivative.shape != mass.shape:
        raise ValueError("dmass_dpsi must have the same shape as mass_matrix")
    if not np.all(np.isfinite(mass)) or not np.all(np.isfinite(derivative)):
        raise ValueError("mass inputs must be finite")

    gram = mass.conj().T @ mass
    eigenvalues, eigenvectors = np.linalg.eigh(gram)
    scale = max(float(np.max(np.abs(eigenvalues))), np.finfo(float).tiny)
    negative_tolerance = 64.0 * np.finfo(float).eps * scale
    if float(np.min(eigenvalues)) < -negative_tolerance:
        raise ValueError("M^dagger M is not positive semidefinite")
    eigenvalues = np.maximum(eigenvalues, 0.0)

    positive = eigenvalues > 0.0
    log_ratio = np.zeros_like(eigenvalues)
    log_ratio[positive] = np.log(eigenvalues[positive] / float(mu_ren) ** 2)

    potential_terms = np.zeros_like(eigenvalues)
    potential_terms[positive] = eigenvalues[positive] ** 2 * (
        log_ratio[positive] - 1.5
    )
    derivative_weights = np.zeros_like(eigenvalues)
    derivative_weights[positive] = eigenvalues[positive] * (
        log_ratio[positive] - 1.0
    )

    insertion = mass.conj().T @ derivative
    insertion_eigenbasis = eigenvectors.conj().T @ insertion @ eigenvectors
    trace_derivative = float(np.real(np.dot(
        derivative_weights, np.diag(insertion_eigenbasis)
    )))

    prefactor = float(color_multiplicity) / (16.0 * math.pi ** 2)
    return {
        "potential": -prefactor * float(np.sum(potential_terms)),
        "dV_dpsi": -4.0 * prefactor * trace_derivative,
        "eigenvalues_MdaggerM": eigenvalues.tolist(),
        "scheme": "MSbar",
        "loop_content": "Dirac fermions only",
        "color_multiplicity": color_multiplicity,
    }
