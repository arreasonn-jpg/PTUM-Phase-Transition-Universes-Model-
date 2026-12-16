"""Tests for vacuum subtraction and cutoff convergence of the psi stress."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_lattice_subtraction import (
    analytic_stress_gev4,
    continuum_occupation_stress,
    cutoff_convergence_scan,
    gaussian_occupation,
    paired_ensemble_stress,
    psi_stress_gev4,
    thermal_occupation,
)
from ptum_task1_simulation import PTUMParameters, meff_sq_psi

PARAMS = PTUMParameters()
BOX = 8.0


def _occupation(n_cells: int, amplitude: float = 20.0, width: float = 1.0) -> np.ndarray:
    return gaussian_occupation(
        (n_cells,) * 3, BOX, amplitude=amplitude, width_over_mu=width
    )


def test_zero_occupation_subtraction_vanishes():
    """A state with no occupation must subtract to exactly zero.

    This is the null test of the whole scheme. If the pairing were wrong - if
    the two configurations did not share their random numbers, or if a term were
    evaluated at a different mass - the difference would not cancel, and every
    later number would inherit the offset.
    """
    result = paired_ensemble_stress(
        PARAMS, n_cells=8, occupation=0.0, n_realizations=2
    )
    assert result["subtracted"]["rho_GeV4"] == pytest.approx(0.0, abs=1e-30)
    assert result["subtracted"]["pressure_GeV4"] == pytest.approx(0.0, abs=1e-30)
    assert result["bare"]["rho_GeV4"] > 0.0


def test_pressure_has_the_canonical_sign_structure():
    """p = -rho for a static uniform field, p = rho for a gradient-only field.

    The two extremes fix the signs in T_ij without any fit: a pure potential has
    negative pressure, a pure gradient has positive pressure, and a canonical
    scalar cannot have either sign put in by hand once the energy is defined.
    """
    phi = 1.05 * PARAMS.Phi_c
    shape = (8, 8, 8)
    uniform = np.full(shape, 0.01 * PARAMS.psi_0)
    static = psi_stress_gev4(
        PARAMS, uniform, np.zeros(shape), BOX, phi_gev=phi
    )
    assert static["kinetic"] == 0.0 and static["gradient"] == 0.0
    assert static["pressure"] == pytest.approx(-static["total"])
    assert static["w"] == pytest.approx(-1.0)

    # A pure gradient with no potential is not reachable at eta>0, but the
    # relation p = kinetic - gradient/3 - V must still hold term by term.
    lattice = np.indices(shape).sum(axis=0)
    wave = 0.01 * PARAMS.psi_0 * np.cos(2.0 * np.pi * lattice / shape[0])
    moving = psi_stress_gev4(PARAMS, wave, np.full(shape, 1e-3), BOX, phi_gev=phi)
    expected = (
        moving["kinetic"]
        - moving["gradient"] / 3.0
        - moving["potential"]
        - moving["quartic"]
    )
    assert moving["pressure"] == pytest.approx(expected)


def test_bare_stress_matches_the_mode_sum():
    """The measured bare stress must equal the analytic mode sum.

    Two independent routes: a Gaussian realization on the lattice, and the mode
    sum written from the mode functions. Agreement means the sampling, the
    lattice gradient and the energy bookkeeping are consistent; it does not mean
    the number is physical, because the mode sum itself is cutoff-dominated.
    """
    phi = 1.05 * PARAMS.Phi_c
    occupation = _occupation(16)
    measured = paired_ensemble_stress(
        PARAMS, n_cells=16, occupation=occupation, n_realizations=24
    )
    analytic = analytic_stress_gev4(PARAMS, phi, occupation, BOX, discrete_gradient=True)
    ratio = measured["bare"]["rho_GeV4"] / analytic["total"]
    assert ratio == pytest.approx(1.0, abs=0.04)
    pressure_ratio = measured["bare"]["pressure_GeV4"] / analytic["pressure"]
    assert pressure_ratio == pytest.approx(1.0, abs=0.12)


def test_subtracted_quadratic_sector_matches_the_state_energy():
    """The subtracted quadratic energy is the state's energy, not the vacuum's."""
    phi = 1.05 * PARAMS.Phi_c
    occupation = _occupation(16)
    measured = paired_ensemble_stress(
        PARAMS, n_cells=16, occupation=occupation, n_realizations=24
    )
    vacuum = analytic_stress_gev4(
        PARAMS, phi, np.zeros((16,) * 3), BOX, discrete_gradient=True
    )
    excited = analytic_stress_gev4(
        PARAMS, phi, occupation, BOX, discrete_gradient=True
    )
    expected = (
        excited["kinetic"] - vacuum["kinetic"]
        + excited["gradient"] - vacuum["gradient"]
        + excited["potential"] - vacuum["potential"]
    )
    ratio = measured["subtracted"]["rho_GeV4"] / expected
    assert ratio == pytest.approx(1.0, abs=0.05)
    # and it is a small fraction of the bare number, so the subtraction matters
    assert measured["subtracted"]["rho_GeV4"] < 0.25 * measured["bare"]["rho_GeV4"]


@pytest.mark.parametrize(
    "phi_over_phi_c, expected_mass_over_mu",
    [(1.05, 2.27), (1.002, 0.45)],
)
def test_equation_of_state_is_measured_not_assumed(phi_over_phi_c, expected_mass_over_mu):
    """``w`` comes out of the ensemble and tracks the continuum value.

    Neither ``w = 1/3`` nor ``w = 0`` is inserted anywhere: the pressure is built
    from the same field pieces as the energy, and the value is then compared with
    an independent continuum integral of the same occupation. The massive case
    sits well below one third and the nearly massless case approaches it, which
    is what a canonical scalar must do and what a hard-coded number could not.
    """
    mu = float(PARAMS.mu)
    phi = phi_over_phi_c * PARAMS.Phi_c
    mass = float(np.sqrt(meff_sq_psi(phi, PARAMS))) / mu
    assert mass == pytest.approx(expected_mass_over_mu, abs=0.02)

    occupation = _occupation(24)
    measured = paired_ensemble_stress(
        PARAMS, n_cells=24, occupation=occupation, phi_over_phi_c=phi_over_phi_c,
        n_realizations=48,
    )
    continuum = continuum_occupation_stress(
        PARAMS, phi, amplitude=20.0, width_over_mu=1.0
    )
    assert measured["subtracted"]["w"] == pytest.approx(continuum["w"], abs=0.02)
    if expected_mass_over_mu < 0.5:
        assert measured["subtracted"]["w"] > 0.30
    else:
        assert measured["subtracted"]["w"] < 0.20


def test_cutoff_scan_separates_bare_growth_from_subtracted_convergence():
    """The central result: bare diverges, the quadratic sector converges.

    The bare column grows by more than an order of magnitude over the scan with
    a log slope approaching four, and the gradient part alone already has that
    slope, while the mass part only reaches two. The subtracted quadratic column
    moves toward the continuum integral at every refinement.
    """
    scan = cutoff_convergence_scan(
        PARAMS, grid_sizes=(8, 16, 24, 32), n_realizations=24
    )
    rows = scan["rows"]
    bare = [row["bare_rho_GeV4"] for row in rows]
    assert bare[-1] > 10.0 * bare[0]
    assert scan["bare_grows_with_cutoff"] is True
    assert scan["bare_log_slopes_vs_cutoff"][-1] > 3.5
    assert scan["bare_gradient_log_slopes"][-1] > 3.6
    # the mass term is quadratic in the cutoff, so a mass counterterm cannot
    # cancel the quartic gradient divergence
    assert 1.4 < scan["bare_mass_log_slopes"][-1] < 2.4
    assert scan["bare_mass_log_slopes"][-1] < scan["bare_gradient_log_slopes"][-1]

    deviations = scan["quadratic_deviation_from_continuum"]
    assert scan["quadratic_converges"] is True
    # within a few percent of the continuum integral at every cutoff, and the
    # deviation shrinks from the coarse end to the fine end (compared over two
    # grids because the half-percent level is Monte Carlo noise)
    assert max(deviations) < 0.05
    assert float(np.mean(deviations[-2:])) < 0.5 * float(np.mean(deviations[:2]))


def test_subtracted_quartic_keeps_growing_and_needs_its_own_counterterm():
    """Vacuum subtraction does not render ``<psi^4>`` finite.

    ``<psi^4> = 3 <psi^2>^2`` and ``<psi^2>`` is itself divergent, so the
    vacuum-subtracted quartic grows with the cutoff even though the quadratic
    sector has settled. That is the measured reason this module reports a
    subtracted diagnostic instead of a renormalized stress tensor.
    """
    scan = cutoff_convergence_scan(
        PARAMS, grid_sizes=(8, 16, 24, 32), n_realizations=24
    )
    quartic = [row["subtracted_quartic_GeV4"] for row in scan["rows"]]
    fractions = [row["quartic_fraction_of_total"] for row in scan["rows"]]
    assert scan["quartic_grows_with_cutoff"] is True
    assert scan["quartic_requires_counterterm"] is True
    assert quartic[-1] > 5.0 * quartic[0]
    assert fractions[-1] > 3.0 * fractions[0]
    assert scan["quartic_log_slopes"][-1] > 1.5
    # the total therefore does not settle, unlike the quadratic sector
    total = [row["subtracted_total_rho_GeV4"] for row in scan["rows"]]
    assert total[-1] > 1.05 * total[0]
    assert scan["renormalization"]["counterterms_applied"] is False
    assert scan["renormalization"]["continuum_limit_claimed"] is False


def test_thermal_occupation_is_positive_and_decreasing():
    """The Bose-Einstein profile used to check ``n_k >> 1`` behaves as stated."""
    phi = 1.05 * PARAMS.Phi_c
    mass = float(np.sqrt(meff_sq_psi(phi, PARAMS))) / float(PARAMS.mu)
    occupation = thermal_occupation(
        (16,) * 3, BOX, temperature_over_mu=1.0, mass_over_mu=mass
    )
    assert np.all(occupation >= 0.0)
    assert np.all(np.isfinite(occupation))
    assert occupation[0, 0, 0] == pytest.approx(1.0 / np.expm1(mass))
    # the corner of the FFT grid is the highest |k|, hence the smallest occupation
    assert occupation[0, 0, 8] < occupation[0, 0, 0]
    with pytest.raises(ValueError):
        thermal_occupation((16,) * 3, BOX, temperature_over_mu=0.0, mass_over_mu=mass)
