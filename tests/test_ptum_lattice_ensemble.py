"""Tests for seeding the two-field lattice from the quantum vacuum ensemble.

The join between the quantum two-point functions and the lattice's own variables
is where a units slip hides most easily: the lattice evolves ``s = psi/psi_0`` in
``tau = mu t``, and its wavenumbers are dimensionless. These tests pin the
conversion from both sides - against the physical Wronskian on one side and
against an independently written energy formula on the other.
"""

import numpy as np
import pytest

from ptum_lattice_ensemble import (
    analytic_vacuum_psi_energy_gev4,
    lattice_vacuum_modes,
    psi_energy_density_gev4,
    seed_lattice_configuration,
)
from ptum_task1_simulation import PTUMParameters
from ptum_vacuum_ensemble import fft_wavenumbers, wronskian_defect

BOX = 8.0
PHI_OVER_PHI_C = 1.05  # stable phase, eta > 0


def _parameters():
    return PTUMParameters(V0=1.0e56)


def test_lattice_unit_modes_round_trip_to_the_physical_wronskian():
    """i mu^2/psi_0^2 in lattice variables must be i in physical units."""
    params = _parameters()
    modes = lattice_vacuum_modes(params, PHI_OVER_PHI_C * params.Phi_c)
    k = fft_wavenumbers((8, 8, 8), BOX)[3]
    u = modes["mode_function"](k)
    u_dot = modes["mode_derivative"](k)

    assert wronskian_defect(u, u_dot, modes["wronskian_target"]) < 1.0e-12

    # W_s * psi_0^2 / mu^2 is the physical Wronskian and must equal i.
    physical = (
        (u * np.conj(u_dot) - u_dot * np.conj(u))
        * params.psi_0**2
        / params.mu**2
    )
    nonzero = k > 0.0
    assert np.allclose(physical[nonzero], 1j, rtol=0.0, atol=1.0e-10)


def test_seeding_refuses_the_tachyonic_phase():
    """The adiabatic vacuum is undefined below Phi_c; seeding must refuse."""
    params = _parameters()
    with pytest.raises(ValueError, match="stable phase"):
        lattice_vacuum_modes(params, 0.95 * params.Phi_c)


def test_seeded_kinetic_and_potential_match_the_continuum_formula():
    """These two terms do not involve the gradient operator, so the comparison is exact."""
    params = _parameters()
    phi = PHI_OVER_PHI_C * params.Phi_c
    rng = np.random.default_rng(11)
    realizations = 200
    accumulated = np.zeros(4)
    for _ in range(realizations):
        configuration = seed_lattice_configuration(
            params, n_cells=8, box_size_over_mu=BOX, rng=rng
        )
        energy = psi_energy_density_gev4(
            params,
            configuration["psi"],
            configuration["psi_dot"],
            BOX,
            phi_gev=phi,
        )
        accumulated += np.array(
            [energy["kinetic"], energy["gradient"], energy["potential"], energy["quartic"]]
        )
    measured = accumulated / realizations
    analytic = analytic_vacuum_psi_energy_gev4(params, phi, 8, BOX)

    assert abs(measured[0] - analytic["kinetic"]) / analytic["kinetic"] < 2.0e-2
    assert abs(measured[2] - analytic["potential"]) / analytic["potential"] < 2.0e-2
    # The quartic term is a Gaussian average and stays far below the quadratic ones.
    assert measured[3] < 1.0e-2 * measured[0]


def test_total_energy_matches_the_discrete_vacuum_sum():
    """With the lattice's own gradient eigenvalue the total must match."""
    params = _parameters()
    phi = PHI_OVER_PHI_C * params.Phi_c
    rng = np.random.default_rng(12)
    realizations = 200
    total = 0.0
    for _ in range(realizations):
        configuration = seed_lattice_configuration(
            params, n_cells=8, box_size_over_mu=BOX, rng=rng
        )
        total += psi_energy_density_gev4(
            params,
            configuration["psi"],
            configuration["psi_dot"],
            BOX,
            phi_gev=phi,
        )["total"]
    measured = total / realizations
    expected = analytic_vacuum_psi_energy_gev4(
        params, phi, 8, BOX, discrete_gradient=True
    )["total"]
    assert abs(measured - expected) / expected < 2.0e-2, (measured, expected)


def test_vacuum_energy_is_cutoff_dominated_and_grid_dependent():
    """Why subtraction is compulsory: the continuum sum is not what a grid holds."""
    params = _parameters()
    phi = PHI_OVER_PHI_C * params.Phi_c
    continuum = analytic_vacuum_psi_energy_gev4(params, phi, 8, BOX)["total"]
    discrete = analytic_vacuum_psi_energy_gev4(
        params, phi, 8, BOX, discrete_gradient=True
    )["total"]
    assert continuum > 1.1 * discrete

    # Refining the grid at *fixed physical box* makes the deficit worse, not
    # better: extra modes land in the ultraviolet, where the discrete gradient
    # eigenvalue 4 sin^2(k dx/2)/dx^2 saturates while the continuum k^2 does
    # not. The lattice can never hold the continuum vacuum energy, which is the
    # concrete reason every quoted energy needs subtraction.
    coarse = analytic_vacuum_psi_energy_gev4(params, phi, 8, BOX)["total"] / (
        analytic_vacuum_psi_energy_gev4(params, phi, 8, BOX, discrete_gradient=True)["total"]
    )
    fine = analytic_vacuum_psi_energy_gev4(params, phi, 16, BOX)["total"] / (
        analytic_vacuum_psi_energy_gev4(params, phi, 16, BOX, discrete_gradient=True)["total"]
    )
    assert fine > coarse > 1.1, (coarse, fine)


def test_seeding_is_reproducible_from_a_seed():
    params = _parameters()
    first = seed_lattice_configuration(
        params, n_cells=4, box_size_over_mu=BOX, rng=np.random.default_rng(99)
    )
    second = seed_lattice_configuration(
        params, n_cells=4, box_size_over_mu=BOX, rng=np.random.default_rng(99)
    )
    assert np.array_equal(first["psi"], second["psi"])
    assert np.array_equal(first["psi_dot"], second["psi_dot"])
