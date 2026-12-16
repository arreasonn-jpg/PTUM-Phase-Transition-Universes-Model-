#!/usr/bin/env python3
"""Seed the two-field lattice with the quantum vacuum ensemble (Gate 5, D1.4).

This module is the join between ``ptum_vacuum_ensemble`` (quantum two-point
functions) and ``ptum_twofield_lattice`` (classical nonlinear evolution). It
exists because the join is where a units slip would hide: the lattice evolves
the dimensionless field ``s = psi / psi_0`` in ``tau = mu t``, so the physical
canonical normalization ``u u'^* - u' u^* = i`` becomes

    s s'^* - s' s^* = i / (mu psi_0^2)

for the lattice's own variables. Seeding with the physical ``i`` instead would
mis-scale the whole ensemble by ``(mu psi_0^2)^2`` without any error surfacing.
``lattice_vacuum_modes`` returns the correct target together with the mode
functions, and a test converts back to physical units to confirm the round trip.

What this module does: generates initial field configurations in GeV from the
vacuum covariance, and reports the field-level energy of a configuration so the
lattice's own accounting can be checked against it. It performs no evolution of
its own and applies no renormalization.
"""
from __future__ import annotations

import numpy as np

from ptum_lattice_waterfall import periodic_laplacian_and_gradient_energy
from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_vacuum_ensemble import (
    expected_vacuum_energy_density,
    fft_wavenumbers,
    realize_vacuum_ensemble,
)


def lattice_vacuum_modes(params: PTUMParameters, phi_gev: float) -> dict[str, object]:
    """Return vacuum mode functions in the lattice's own (tau, s) variables.

    ``omega_s = sqrt(k^2 + eta)`` with ``eta = m_eff^2(Phi) / mu^2`` and ``k`` in
    units of mu. The field is ``s = psi/psi_0`` and the amplitude is

        |u_s|^2 = mu^2 / (2 psi_0^2 omega_s),

    so that the lattice-normalized energy ``mu^2 psi_0^2 <eps_s>`` reproduces the
    physical ``<rho> = (1/V_phys) sum omega_phys/2``.

    The wavenumbers here are *dimensionless* (in units of mu), so the discrete
    sum ``(1/V) sum_k`` equals ``mu^-3`` times the physical ``int d^3k/(2 pi)^3``.
    That factor is what fixes the amplitude above and places the Wronskian target
    of the lattice variables at ``i mu^2 / psi_0^2`` rather than the physical
    ``i / (mu psi_0^2)``. Getting this wrong mis-scales the ensemble by a power
    of ``mu psi_0``; ``analytic_vacuum_psi_energy_gev4`` exists to catch exactly
    that, and did.

    The stable phase is required: ``eta > 0``. In the tachyonic phase the
    adiabatic vacuum is not defined at that instant, which is the physical reason
    the ensemble must be seeded before the crossing.
    """
    mu = float(params.mu)
    psi_scale = float(params.psi_0)
    phi = float(phi_gev)
    if not np.isfinite(phi):
        raise ValueError("phi_gev must be finite")

    eta = float(meff_sq_psi(phi, params) / mu**2)
    if not np.isfinite(eta) or eta <= 0.0:
        raise ValueError(
            "the lattice vacuum must be seeded in the stable phase (eta > 0); "
            f"got eta = {eta:.6g}"
        )

    # |u_s|^2 = mu^2 / (2 psi_0^2 omega_s) with dimensionless k
    normalization = 2.0 * psi_scale**2 / mu**2

    def omega(k):
        return np.sqrt(np.asarray(k, dtype=float) ** 2 + eta)

    def mode_function(k):
        return 1.0 / np.sqrt(normalization * omega(k))

    def mode_derivative(k):
        return -1j * omega(k) * mode_function(k)

    return {
        "eta": eta,
        "omega": omega,
        "mode_function": mode_function,
        "mode_derivative": mode_derivative,
        "wronskian_target": 1j * mu**2 / psi_scale**2,
        "mu_GeV": mu,
        "psi_0_GeV": psi_scale,
    }


def seed_lattice_configuration(
    params: PTUMParameters,
    *,
    n_cells: int,
    box_size_over_mu: float,
    rng: np.random.Generator,
    phi_over_phi_c: float = 1.05,
    phi_dot_over_mu_phi_c: float = 0.0,
    occupation: float | np.ndarray = 0.0,
    enforce_wronskian_tolerance: float | None = 1.0e-6,
) -> dict[str, object]:
    """Draw one vacuum-seeded configuration in the units the lattice expects.

    Returns ``Phi``, ``Phi_dot``, ``psi`` and ``psi_dot`` arrays in GeV (and
    GeV/mu respectively), all spatially uniform except ``psi``, plus the mode
    data used to build them.
    """
    modes = lattice_vacuum_modes(params, phi_over_phi_c * params.Phi_c)
    shape = (int(n_cells), int(n_cells), int(n_cells))

    s, s_dot = realize_vacuum_ensemble(
        shape,
        float(box_size_over_mu),
        modes["mode_function"],
        modes["mode_derivative"],
        rng,
        occupation=occupation,
        wronskian_target=modes["wronskian_target"],
        enforce_wronskian_tolerance=enforce_wronskian_tolerance,
    )

    mu = float(params.mu)
    return {
        "Phi": np.full(shape, phi_over_phi_c * params.Phi_c),
        "Phi_dot": np.full(shape, phi_dot_over_mu_phi_c * mu * params.Phi_c),
        "psi": float(params.psi_0) * s,
        "psi_dot": mu * float(params.psi_0) * s_dot,
        "modes": modes,
        "dimensionless_field": s,
        "dimensionless_field_dot": s_dot,
    }


def psi_energy_density_gev4(
    params: PTUMParameters,
    psi: np.ndarray,
    psi_dot: np.ndarray,
    box_size_over_mu: float,
    *,
    phi_gev: float,
    scale_factor: float = 1.0,
) -> dict[str, float]:
    """Return the field-level psi energy density of one configuration, in GeV^4.

    Uses the lattice's own discrete gradient operator so the number can be
    compared term by term with what the evolution reports.
    """
    mu = float(params.mu)
    psi_scale = float(params.psi_0)
    values = np.asarray(psi, dtype=float)
    rates = np.asarray(psi_dot, dtype=float)
    if values.shape != rates.shape or values.ndim != 3:
        raise ValueError("psi and psi_dot must be aligned three-dimensional arrays")

    # The mass is set by the background fuel field, not by the waterfall field:
    # a vacuum realization of psi has zero mean, so evaluating m_eff at the mean
    # would silently return the zero-background (tachyonic) mass.
    eta = float(meff_sq_psi(float(phi_gev), params) / mu**2)
    expansion = float(scale_factor)
    if not np.isfinite(expansion) or expansion <= 0.0:
        raise ValueError("scale_factor must be finite and positive")

    s = values / psi_scale
    s_dot = rates / (mu * psi_scale)
    _, gradient_norm_squared = periodic_laplacian_and_gradient_energy(
        s, float(box_size_over_mu) / values.shape[0]
    )
    energy_scale = mu**2 * psi_scale**2

    kinetic = 0.5 * float(np.mean(s_dot**2)) * energy_scale
    gradient = (
        0.5 * float(np.mean(gradient_norm_squared)) / expansion**2 * energy_scale
    )
    potential = 0.5 * eta * float(np.mean(s**2)) * energy_scale
    quartic = 0.25 * float(np.mean(s**4)) * energy_scale
    return {
        "kinetic": kinetic,
        "gradient": gradient,
        "potential": potential,
        "quartic": quartic,
        "total": kinetic + gradient + potential + quartic,
    }


def analytic_vacuum_psi_energy_gev4(
    params: PTUMParameters,
    phi_gev: float,
    n_cells: int,
    box_size_over_mu: float,
    *,
    discrete_gradient: bool = False,
) -> dict[str, float]:
    """Analytic vacuum energy density of psi in GeV^4, written from physics.

    ``<rho> = (1/V_phys) sum_k omega_phys/2`` with ``omega_phys = mu sqrt(k^2+eta)``
    and ``V_phys = (L/mu)^3``. This is an independent route to the same number the
    seeded ensemble must reproduce, so a units slip on either side shows up as a
    mismatch rather than cancelling.
    """
    modes = lattice_vacuum_modes(params, phi_gev)
    mu = float(params.mu)
    dimensionless = expected_vacuum_energy_density(
        np.sqrt(modes["eta"]),
        (n_cells,) * 3,
        float(box_size_over_mu),
        discrete_gradient=discrete_gradient,
    )
    return {name: mu**4 * value for name, value in dimensionless.items()}
