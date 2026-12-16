#!/usr/bin/env python3
"""Gaussian vacuum ensemble for a real scalar field (Gate 5, decision D1.4).

This module is the first piece of the classical-statistical program fixed in
``PTUM_PHYSICS_DECISIONS_2026-12-10.md`` (D1.4): the initial state is derived from
the quantum vacuum, and the nonlinear evolution is then carried by an ensemble of
classical realizations.

What is reproduced, exactly
---------------------------
For a real scalar field on a periodic box of volume ``V`` the physical mode
functions ``u_k = psi_k`` of the linear solver (``ptum_floquet.integrate_expanding_mode``)
obey the Wronskian convention

    u_k u_dot_k^* - u_dot_k u_k^* = i.

The quantum vacuum's *symmetrized* two-point functions are

    <|psi_k|^2> = |u_k|^2,
    <|psi_dot_k|^2> = |u_dot_k|^2,
    Re<psi_k psi_dot_k^*> = Re(u_k u_dot_k^*).

The ensemble generated here reproduces all three, per mode, with the field and
its momentum exactly real on the lattice. The construction is a two-stage
Gaussian: a hermitian-symmetric amplitude for ``psi``, and a correlated
amplitude for ``psi_dot`` built from it plus an independent hermitian field, so
that the cross-correlation is ``rho = Re(u u_dot^*)/(|u||u_dot|)``.

What is *not* reproduced, and cannot be
---------------------------------------
The antisymmetric part of the two-point function - the commutator, i.e. the
Wronskian itself - is not carried by any classical ensemble. That is the
definition of the classical-statistical approximation, not a defect of this
implementation. ``wronskian_defect`` reports how far the supplied mode functions
are from the convention, so a caller can refuse to seed from an inconsistent
basis.

Mode-diagonal ("random phase") ensembles additionally drop the anomalous
correlator ``<psi_k psi_-k>`` that any real classical field necessarily carries.
That correlator does not enter energy density, pressure or particle number; it
is the standard, documented price of the approximation.

This module generates initial conditions only. It performs no evolution, no
vacuum subtraction and no renormalization.
"""
from __future__ import annotations

from typing import Callable

import numpy as np

WRONSKIAN_TARGET = 1j


def fft_wavenumbers(shape: tuple[int, int, int], box_size: float):
    """Return the three wavenumber axes and the magnitude on the FFT grid.

    The grid matches ``numpy.fft`` ordering, so ``k[i,j,l]`` is the momentum
    carried by ``fftn(field)[i,j,l]``. Units are inverse of ``box_size``.
    """
    shape = tuple(int(n) for n in shape)
    if len(shape) != 3 or min(shape) < 4:
        raise ValueError("shape must be a 3-tuple with at least four cells per axis")
    if len(set(shape)) != 1:
        raise ValueError("shape must be cubic")
    box = float(box_size)
    if not np.isfinite(box) or box <= 0.0:
        raise ValueError("box_size must be finite and positive")

    axes = [
        np.fft.fftfreq(n, d=box / n) * 2.0 * np.pi
        for n in shape
    ]
    magnitude = np.sqrt(
        axes[0][:, None, None] ** 2
        + axes[1][None, :, None] ** 2
        + axes[2][None, None, :] ** 2
    )
    return axes[0], axes[1], axes[2], magnitude


def vacuum_wronskian(mode_function, mode_derivative):
    """Return ``u u_dot^* - u_dot u^*``; it equals ``i`` in physical units.

    For a rescaled field ``s = psi / psi_0`` evolved in ``tau = mu t`` the same
    physical normalization requires ``i / (mu psi_0^2)``; pass that value as the
    target where the mode functions are not in physical units.
    """
    u = np.asarray(mode_function, dtype=complex)
    u_dot = np.asarray(mode_derivative, dtype=complex)
    if u.shape != u_dot.shape:
        raise ValueError("mode function and derivative must have identical shapes")
    if not (np.all(np.isfinite(u)) and np.all(np.isfinite(u_dot))):
        raise ValueError("mode functions must be finite")
    return u * np.conj(u_dot) - u_dot * np.conj(u)


def wronskian_defect(
    mode_function, mode_derivative, target=WRONSKIAN_TARGET
) -> float:
    """Largest relative departure of the Wronskian from ``i`` over all modes.

    Zero means the mode functions are normalized in the convention this module
    assumes. A caller seeding an ensemble should reject anything well above
    round-off.
    """
    wronskian = vacuum_wronskian(mode_function, mode_derivative)
    reference = np.asarray(target, dtype=complex)
    return float(np.max(np.abs(wronskian - reference)) / np.max(np.abs(reference)))


def occupation_number(mode_function, mode_derivative, frequency):
    """Return ``n_k = (|u_dot|^2/omega + omega |u|^2)/2 - 1/2``.

    ``frequency`` must be the instantaneous physical frequency ``omega_k`` of
    the mode. For the adiabatic vacuum this returns zero to round-off, which is
    the check that the basis and the normalization agree.
    """
    u = np.asarray(mode_function, dtype=complex)
    u_dot = np.asarray(mode_derivative, dtype=complex)
    omega = np.asarray(frequency, dtype=float)
    if not np.all(omega > 0.0) or not np.all(np.isfinite(omega)):
        raise ValueError("frequency must be finite and strictly positive")
    if u.shape != omega.shape:
        raise ValueError("frequency must be broadcast to the mode-function shape")
    return 0.5 * (np.abs(u_dot) ** 2 / omega + omega * np.abs(u) ** 2) - 0.5


def free_field_vacuum_modes(wavenumber, mass):
    """Adiabatic vacuum mode functions for a free field, ``u = 1/sqrt(2 omega)``."""
    k = np.asarray(wavenumber, dtype=float)
    m = float(mass)
    if not np.isfinite(m) or m < 0.0:
        raise ValueError("mass must be finite and non-negative")
    omega = np.sqrt(k**2 + m**2)
    if np.any(omega <= 0.0):
        raise ValueError("frequency must be positive for every mode")
    u = 1.0 / np.sqrt(2.0 * omega)
    u_dot = -1j * omega * u
    return u, u_dot, omega


def _hermitian_gaussian(rng, shape, variance_scale=1.0):
    """Complex Gaussian array with ``a_-k = conj(a_k)`` and ``<|a_k|^2> = 1``.

    Built by symmetrizing an iid complex Gaussian; the ``1/sqrt(2)`` factors keep
    the per-mode variance at unity even for the self-conjugate Nyquist modes.
    """
    real = rng.normal(scale=1.0 / np.sqrt(2.0), size=shape)
    imag = rng.normal(scale=1.0 / np.sqrt(2.0), size=shape)
    raw = real + 1j * imag
    reversed_k = np.conj(np.roll(np.flip(raw, axis=(0, 1, 2)), 1, axis=(0, 1, 2)))
    amplitude = (raw + reversed_k) / np.sqrt(2.0)
    return amplitude * np.sqrt(variance_scale)


def realize_vacuum_ensemble(
    shape: tuple[int, int, int],
    box_size: float,
    mode_function: Callable[[np.ndarray], np.ndarray] | np.ndarray,
    mode_derivative: Callable[[np.ndarray], np.ndarray] | np.ndarray,
    rng: np.random.Generator,
    *,
    occupation: float | np.ndarray = 0.0,
    wronskian_target=WRONSKIAN_TARGET,
    enforce_wronskian_tolerance: float | None = 1.0e-6,
):
    """Draw one real field and its real momentum with the vacuum covariance.

    ``mode_function`` may be a callable of the wavenumber magnitude or an array
    already laid out on the FFT grid. The returned ``(psi, psi_dot)`` are real
    arrays with

        <|psi_k|^2> = V |u_k|^2,  <|psi_dot_k|^2> = V |u_dot_k|^2,
        Re<psi_k psi_dot_k^*> = V Re(u_k u_dot_k^*),

    where ``V = box_size**3`` and ``psi_k`` is the unnormalized FFT coefficient
    ``fftn(psi)[k]``.

    ``occupation`` seeds a number-diagonal state with mean occupation ``n_k``
    instead of the vacuum: the amplitudes are scaled by ``sqrt(2 n_k + 1)``,
    which leaves the Wronskian of the basis untouched (it is a property of the
    mode functions, not of the state) and turns the measured occupation number
    into ``n_k``. This is the knob needed to test the ``n_k >> 1`` validity
    condition of D1.4.

    The Wronskian of the supplied modes is checked by default: seeding from mode
    functions that are not normalized in the ``u u_dot^* - c.c. = i`` convention
    silently wrong-scales the whole ensemble, so an inconsistent basis raises.
    """
    if not isinstance(rng, np.random.Generator):
        raise ValueError("rng must be a numpy Generator")

    k_axes = fft_wavenumbers(shape, box_size)
    magnitude = k_axes[3]

    def _evaluate(mode, name):
        values = mode(magnitude) if callable(mode) else np.asarray(mode)
        values = np.broadcast_to(np.asarray(values, dtype=complex), magnitude.shape)
        if not np.all(np.isfinite(values)):
            raise ValueError(f"{name} must be finite on the whole FFT grid")
        return np.array(values, dtype=complex)

    u = _evaluate(mode_function, "mode_function")
    u_dot = _evaluate(mode_derivative, "mode_derivative")

    if enforce_wronskian_tolerance is not None:
        defect = wronskian_defect(u, u_dot, wronskian_target)
        if defect > enforce_wronskian_tolerance:
            raise ValueError(
                "mode functions are not normalized to u u_dot^* - u_dot u^* = i: "
                f"max defect {defect:.6g} exceeds {enforce_wronskian_tolerance:.6g}"
            )

    volume = float(box_size) ** 3
    cell_volume = volume / int(np.prod(shape))

    amplitude_u = np.abs(u)
    amplitude_dot = np.abs(u_dot)

    # Correlation of the *symmetrized* two-point function, per mode.
    with np.errstate(invalid="ignore", divide="ignore"):
        correlation = np.real(u * np.conj(u_dot)) / (amplitude_u * amplitude_dot)
    correlation = np.where(
        np.isfinite(correlation), np.clip(correlation, -1.0, 1.0), 0.0
    )

    occupation_values = np.broadcast_to(
        np.asarray(occupation, dtype=float), magnitude.shape
    )
    if np.any(occupation_values < 0.0) or not np.all(np.isfinite(occupation_values)):
        raise ValueError("occupation must be finite and non-negative")
    occupation_factor = np.sqrt(2.0 * occupation_values + 1.0)

    noise_psi = _hermitian_gaussian(rng, tuple(int(n) for n in shape))
    noise_independent = _hermitian_gaussian(rng, tuple(int(n) for n in shape))

    # Hermitian-symmetric amplitudes with <|A_k|^2> = V |u_k|^2 and likewise for
    # the momentum; the second is correlated with the first by `correlation`.
    coefficient_psi = np.sqrt(volume) * amplitude_u * occupation_factor
    coefficient_dot = np.sqrt(volume) * amplitude_dot * occupation_factor

    field_k = coefficient_psi * noise_psi
    momentum_k = (
        correlation * coefficient_dot * noise_psi
        + np.sqrt(np.maximum(1.0 - correlation**2, 0.0))
        * coefficient_dot
        * noise_independent
    )

    # psi(x) = (1/V) sum_k A_k e^{ikx}  and  ifftn(A) = (1/G) sum_k A_k e^{ikx},
    # so psi = ifftn(A) / cell_volume.
    psi = np.fft.ifftn(field_k).real / cell_volume
    psi_dot = np.fft.ifftn(momentum_k).real / cell_volume
    return psi, psi_dot


def measured_power_spectrum(field: np.ndarray, box_size: float) -> np.ndarray:
    """Return ``|A_k|^2 / V``, the per-mode power, on the FFT grid.

    This is ``|A_k|^2 / V`` with ``A_k`` the unnormalized FFT coefficient, so its
    volume-weighted sum ``(1/V) sum_k P_k`` equals ``mean(field**2)``.
    """
    values = np.asarray(field, dtype=float)
    if values.ndim != 3:
        raise ValueError("field must be three-dimensional")
    volume = float(box_size) ** 3
    n_cells = values.size
    coefficient = np.fft.fftn(values) * volume / n_cells
    return np.abs(coefficient) ** 2 / volume


def measured_cross_spectrum(field, momentum, box_size: float) -> np.ndarray:
    """Return ``Re(A_k B_k^*) / V`` for a field and its momentum."""
    values = np.asarray(field, dtype=float)
    rates = np.asarray(momentum, dtype=float)
    if values.shape != rates.shape or values.ndim != 3:
        raise ValueError("field and momentum must be three-dimensional and aligned")
    volume = float(box_size) ** 3
    n_cells = values.size
    scale = volume / n_cells
    return np.real(np.fft.fftn(values) * np.conj(np.fft.fftn(rates))) * scale / volume


def expected_vacuum_variance(mode_function, box_size: float, shape) -> float:
    """Return ``(1/V) sum_k |u_k|^2``, the analytic ``<mean(psi^2)>``.

    This is UV divergent by construction as the cutoff rises - which is exactly
    why vacuum subtraction is required before any physical energy density is
    quoted.
    """
    k_axes = fft_wavenumbers(shape, box_size)
    magnitude = k_axes[3]
    values = mode_function(magnitude) if callable(mode_function) else np.asarray(mode_function)
    values = np.broadcast_to(np.asarray(values, dtype=complex), magnitude.shape)
    volume = float(box_size) ** 3
    return float(np.sum(np.abs(values) ** 2) / volume)


def expected_vacuum_energy_density(
    mass: float, shape, box_size: float, *, discrete_gradient: bool = False
) -> dict:
    """Return the free-field vacuum energy density, split into its three parts.

    For the adiabatic vacuum ``u = 1/sqrt(2 omega)``,

        <rho> = (1/V) sum_k omega_k / 2
              = kinetic + gradient + mass,

    with each term shown separately. All three diverge as the cutoff rises: the
    kinetic and gradient parts quartically, the mass part quadratically. That is
    why a mass counterterm alone cannot remove the vacuum energy, and why any
    physical number requires subtraction before it is quoted.

    With ``discrete_gradient=True`` the gradient term uses the eigenvalue of the
    same periodic central-difference Laplacian the lattice evolves,

        k_disc^2 = sum_i 4 sin^2(k_i dx / 2) / dx^2,

    instead of the continuum ``k^2``. This matters: the vacuum energy is
    UV-dominated, so the continuum sum exceeds what a finite-difference lattice
    can represent by a large, slowly converging margin (measured on this
    repository: 0.870, 0.838, 0.823 of the continuum value at 8^3, 16^3, 32^3).
    """
    m = float(mass)
    if not np.isfinite(m) or m < 0.0:
        raise ValueError("mass must be finite and non-negative")
    volume = float(box_size) ** 3
    if not np.isfinite(volume) or volume <= 0.0:
        raise ValueError("box_size must be finite and positive")

    kx, ky, kz, magnitude = fft_wavenumbers(shape, box_size)
    omega = np.sqrt(magnitude**2 + m**2)
    nonzero = omega > 0.0
    u = np.zeros_like(omega)
    u[nonzero] = 1.0 / np.sqrt(2.0 * omega[nonzero])
    u_dot = -1j * omega * u

    kinetic = float(np.sum(0.5 * np.abs(u_dot) ** 2) / volume)
    if discrete_gradient:
        spacing = float(box_size) / int(shape[0])
        laplacian_eigenvalue = (
            4.0 * np.sin(kx * spacing / 2.0) ** 2 / spacing**2
            + 4.0 * np.sin(ky * spacing / 2.0) ** 2 / spacing**2
            + 4.0 * np.sin(kz * spacing / 2.0) ** 2 / spacing**2
        )
        gradient = float(
            np.sum(0.5 * laplacian_eigenvalue * np.abs(u) ** 2) / volume
        )
    else:
        gradient = float(np.sum(0.5 * magnitude**2 * np.abs(u) ** 2) / volume)
    potential = float(np.sum(0.5 * m**2 * np.abs(u) ** 2) / volume)
    return {
        "kinetic": kinetic,
        "gradient": gradient,
        "potential": potential,
        "total": kinetic + gradient + potential,
    }


def mode_occupation_numbers(field, momentum, box_size: float, frequency) -> np.ndarray:
    """Return ``n_k`` for each mode of a real field realization.

    ``n_k = (|psi_dot_k|^2/omega_k + omega_k |psi_k|^2)/2 - 1/2`` with the
    per-mode amplitudes read off the FFT, so ``<n_k> = 0`` for the vacuum
    ensemble and ``<n_k> = n`` for a state seeded with occupation ``n``.

    The classical-statistical approximation is valid where ``n_k >> 1``; this is
    the diagnostic that has to be tracked through the tachyonic phase (D1.4).
    """
    values = np.asarray(field, dtype=float)
    rates = np.asarray(momentum, dtype=float)
    if values.shape != rates.shape or values.ndim != 3:
        raise ValueError("field and momentum must be three-dimensional and aligned")
    omega = np.asarray(frequency, dtype=float)
    if omega.shape != values.shape:
        raise ValueError("frequency must be supplied on the same grid")
    if np.any(omega[omega > 0.0] <= 0.0) or not np.all(np.isfinite(omega)):
        raise ValueError("frequency must be finite")

    volume = float(box_size) ** 3
    n_cells = values.size
    amplitude = np.fft.fftn(values) * volume / n_cells
    rate = np.fft.fftn(rates) * volume / n_cells

    safe_omega = np.where(omega > 0.0, omega, 1.0)
    numbers = 0.5 * (np.abs(rate) ** 2 / safe_omega + safe_omega * np.abs(amplitude) ** 2) - 0.5
    return np.where(omega > 0.0, numbers, np.nan)
