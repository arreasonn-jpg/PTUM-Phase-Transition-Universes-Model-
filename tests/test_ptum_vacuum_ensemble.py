"""Tests for the Gaussian vacuum ensemble (Gate 5, decision D1.4).

The ensemble is the bridge between the quantum vacuum and the nonlinear lattice.
If it is wrong, every downstream Gate 5 statement inherits the error silently, so
these tests check the two-point functions directly rather than trusting the
construction code.
"""

import numpy as np
import pytest

from ptum_vacuum_ensemble import (
    expected_vacuum_variance,
    fft_wavenumbers,
    free_field_vacuum_modes,
    measured_cross_spectrum,
    measured_power_spectrum,
    occupation_number,
    realize_vacuum_ensemble,
    vacuum_wronskian,
    wronskian_defect,
)

BOX = 8.0
SHAPE = (8, 8, 8)
MASS = 1.0


def _free_vacuum(k):
    u, u_dot, _ = free_field_vacuum_modes(k, MASS)
    return u, u_dot


def _ensemble_arrays(realizations=400, seed=20261210):
    rng = np.random.default_rng(seed)
    u, u_dot = _free_vacuum(fft_wavenumbers(SHAPE, BOX)[3])
    fields = []
    rates = []
    for _ in range(realizations):
        psi, psi_dot = realize_vacuum_ensemble(
            SHAPE, BOX, lambda k: u, lambda k: u_dot, rng
        )
        fields.append(psi)
        rates.append(psi_dot)
    return np.asarray(fields), np.asarray(rates)


def test_wavenumber_grid_matches_fft_ordering():
    kx, ky, kz, magnitude = fft_wavenumbers(SHAPE, BOX)
    assert magnitude.shape == SHAPE
    assert magnitude[0, 0, 0] == 0.0
    # Lowest non-zero mode of a box of side 8 is 2 pi / 8.
    assert np.isclose(magnitude[1, 0, 0], 2.0 * np.pi / BOX)


def test_free_field_vacuum_satisfies_the_wronskian_convention():
    k = fft_wavenumbers(SHAPE, BOX)[3]
    u, u_dot, omega = free_field_vacuum_modes(k, MASS)
    assert wronskian_defect(u, u_dot) < 1.0e-12

    wronskian = vacuum_wronskian(u, u_dot)
    nonzero = k > 0.0
    assert np.allclose(wronskian[nonzero], 1j, rtol=0.0, atol=1.0e-12)

    # The adiabatic vacuum has zero occupation number by construction.
    numbers = occupation_number(u, u_dot, np.where(omega > 0, omega, 1.0))
    assert np.max(np.abs(numbers[nonzero])) < 1.0e-12


def test_ensemble_does_not_seed_from_a_misnormalised_basis():
    k = fft_wavenumbers(SHAPE, BOX)[3]
    u, u_dot, _ = free_field_vacuum_modes(k, MASS)
    rng = np.random.default_rng(1)
    with pytest.raises(ValueError, match="normalized"):
        realize_vacuum_ensemble(SHAPE, BOX, lambda _k: 3.0 * u, lambda _k: 3.0 * u_dot, rng)


def test_realized_field_and_momentum_are_real():
    rng = np.random.default_rng(7)
    u, u_dot = _free_vacuum(fft_wavenumbers(SHAPE, BOX)[3])
    psi, psi_dot = realize_vacuum_ensemble(SHAPE, BOX, lambda k: u, lambda k: u_dot, rng)
    assert psi.shape == SHAPE
    assert np.max(np.abs(psi.imag if np.iscomplexobj(psi) else 0.0)) == 0.0
    assert np.max(np.abs(psi_dot.imag if np.iscomplexobj(psi_dot) else 0.0)) == 0.0
    assert np.all(np.isfinite(psi)) and np.all(np.isfinite(psi_dot))


def test_ensemble_reproduces_the_per_mode_power_spectrum():
    fields, _ = _ensemble_arrays()
    expected = np.abs(_free_vacuum(fft_wavenumbers(SHAPE, BOX)[3])[0]) ** 2

    measured = np.mean(
        np.asarray([measured_power_spectrum(f, BOX) for f in fields]), axis=0
    )
    realizations = fields.shape[0]
    # Relative standard error of a |complex Gaussian|^2 mean is 1/sqrt(N).
    tolerance = 5.0 / np.sqrt(realizations)
    relative = np.abs(measured - expected) / expected
    assert np.max(relative) < tolerance, float(np.max(relative))


def test_ensemble_reproduces_the_field_momentum_cross_correlation():
    """The squeezed-state correlation must survive; independent noise would lose it."""
    rng = np.random.default_rng(11)
    k = fft_wavenumbers(SHAPE, BOX)[3]
    omega = np.sqrt(k**2 + MASS**2)
    gamma = 1.0  # non-adiabatic admixture, Wronskian-preserving
    u = 1.0 / np.sqrt(2.0 * omega)
    u_dot = (gamma - 1j * omega) * u

    assert wronskian_defect(u, u_dot) < 1.0e-12
    # The state now carries particles, and Re(u u_dot^*) = gamma |u|^2 > 0.
    zero_mode_free = omega > 0.0
    numbers = occupation_number(u, u_dot, np.where(zero_mode_free, omega, 1.0))
    assert np.max(numbers[zero_mode_free]) == pytest.approx(gamma**2 / (4.0 * MASS**2), rel=1e-2)

    expected_cross = np.real(u * np.conj(u_dot))
    realizations = 400
    accumulated = np.zeros(SHAPE)
    for _ in range(realizations):
        psi, psi_dot = realize_vacuum_ensemble(
            SHAPE, BOX, lambda _k: u, lambda _k: u_dot, rng
        )
        accumulated += measured_cross_spectrum(psi, psi_dot, BOX)

    measured = accumulated / realizations
    # Agreement is checked over every mode; the estimator is never allowed to
    # drift away from Re(u u_dot^*) by more than a few standard errors.
    scale = np.abs(u) * np.abs(u_dot)
    standard_error = scale / np.sqrt(realizations)
    assert np.max(np.abs(measured - expected_cross)) < 6.0 * float(np.max(standard_error))

    # And the correlation must be *detectable* where the physics lives: the
    # infrared modes that drive the tachyonic band. A construction that dropped
    # the correlation would report zero here, which is excluded at > 3 sigma.
    infrared = zero_mode_free & (omega <= 2.0)
    assert np.all(expected_cross[infrared] > 3.0 * standard_error[infrared])


def test_ensemble_mean_of_field_squared_matches_the_analytic_variance():
    fields, _ = _ensemble_arrays(realizations=400)
    expected = expected_vacuum_variance(
        lambda k: _free_vacuum(k)[0], BOX, SHAPE
    )
    measured = float(np.mean(np.mean(fields**2, axis=(1, 2, 3))))
    relative = abs(measured - expected) / expected
    assert relative < 5.0 / np.sqrt(fields.shape[0]), (measured, expected)


def test_vacuum_variance_grows_with_the_cutoff():
    """The unsubtracted vacuum energy diverges; subtraction is not optional."""
    coarse = expected_vacuum_variance(lambda k: _free_vacuum(k)[0], BOX, (8, 8, 8))
    fine = expected_vacuum_variance(lambda k: _free_vacuum(k)[0], BOX, (16, 16, 16))
    assert fine > coarse > 0.0


def test_power_spectrum_estimator_is_unbiased_and_converges_as_one_over_root_n():
    u, _ = _free_vacuum(fft_wavenumbers(SHAPE, BOX)[3])
    expected = np.abs(u) ** 2
    mode = (1, 0, 0)

    def mean_error(realizations, seed):
        rng = np.random.default_rng(seed)
        values = [
            measured_power_spectrum(
                realize_vacuum_ensemble(
                    SHAPE, BOX, lambda k: u, lambda k: _free_vacuum(k)[1], rng
                )[0],
                BOX,
            )[mode]
            for _ in range(realizations)
        ]
        return abs(float(np.mean(values)) - expected[mode]) / expected[mode]

    coarse = np.mean([mean_error(200, seed) for seed in (1, 2, 3, 4)])
    fine = np.mean([mean_error(800, seed) for seed in (1, 2, 3, 4)])
    # Absolute quality matters more than the noisy ratio: both means must sit
    # inside a few standard errors of the truth (1/sqrt(N) each), and more
    # samples must be at least as accurate as fewer.
    assert coarse < 5.0 / np.sqrt(200.0), coarse
    assert fine < 5.0 / np.sqrt(800.0), fine
    assert fine < coarse, (coarse, fine)


def test_ensemble_shares_the_mode_solver_wronskian_convention():
    """Cross-module lock: the ensemble must accept the real solver's mode functions.

    The Wronskian convention (``u u_dot^* - c.c. = i``) is what ties the quantum
    vacuum to the classical ensemble. This test takes mode functions from the
    actual expanding-background solver, not from the free-field helper, so a
    future change to either side fails here instead of silently rescaling the
    ensemble.
    """
    from ptum_floquet import integrate_expanding_mode

    tau = np.linspace(0.0, 0.5, 101)
    scale_factor = np.exp(0.02 * tau)
    hubble = np.full_like(tau, 0.02)
    phi_res = np.zeros_like(tau)

    k_axes = fft_wavenumbers(SHAPE, BOX)
    radii = np.unique(np.round(k_axes[3], 12))
    # Solve one mode per distinct radius; the solver is slow relative to the FFT.
    modes = {
        float(radius): integrate_expanding_mode(
            tau, scale_factor, hubble, phi_res,
            k_comoving=float(radius), m_chi=MASS, g_dm=0.0,
            rtol=1.0e-11, atol=1.0e-14,
        )
        for radius in radii
    }

    lookup_u = {rank: mode["chi"][0] for rank, mode in modes.items()}
    lookup_dot = {rank: mode["chi_dot"][0] for rank, mode in modes.items()}
    rounded = np.round(k_axes[3], 12)
    u_grid = np.vectorize(lambda value: lookup_u[float(value)])(rounded)
    u_dot_grid = np.vectorize(lambda value: lookup_dot[float(value)])(rounded)

    # The solver's own normalization must already satisfy the demanded convention.
    assert wronskian_defect(u_grid, u_dot_grid) < 1.0e-10

    rng = np.random.default_rng(2026)
    realizations = 120
    accumulated = np.zeros(SHAPE)
    for _ in range(realizations):
        psi, psi_dot = realize_vacuum_ensemble(
            SHAPE, BOX, u_grid, u_dot_grid, rng
        )
        accumulated += measured_cross_spectrum(psi, psi_dot, BOX)

    measured = accumulated / realizations
    expected_cross = np.real(u_grid * np.conj(u_dot_grid))
    standard_error = np.abs(u_grid) * np.abs(u_dot_grid) / np.sqrt(realizations)
    assert np.max(np.abs(measured - expected_cross)) < 6.0 * float(np.max(standard_error))

    # And the seeded state is close to the vacuum: small occupation numbers.
    omega = np.sqrt(rounded**2 + MASS**2)
    numbers = occupation_number(u_grid, u_dot_grid, np.where(omega > 0, omega, 1.0))
    assert np.max(numbers) < 1.0e-2, float(np.max(numbers))


def test_vacuum_wronskian_rejects_inconsistent_shapes():
    with pytest.raises(ValueError, match="identical shapes"):
        vacuum_wronskian(np.ones(4, dtype=complex), np.ones(5, dtype=complex))
