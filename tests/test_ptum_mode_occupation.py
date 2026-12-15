"""Tests for the tachyonic mode-occupation history (Gate 5, step 3)."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_mode_occupation import (
    dispersion_sensitivity,
    lattice_occupation_history,
    occupation_history,
    spinodal_band,
    verify_lattice_against_quantum,
)
from ptum_task1_simulation import PTUMParameters
from ptum_waterfall_modes import build_waterfall_background


@pytest.fixture(scope="module")
def shallow_background():
    """A background whose spinodal band fits inside a modest lattice box.

    ``V0 = 1e56`` with ``start_fraction = 0.01`` keeps the fuel field near
    ``Phi_c``, so the tachyonic effective mass reaches about ``-0.64 mu^2``
    instead of the ``-50 mu^2`` that a deep roll produces. The band edge then
    stays below ``1 mu``, which a 32/mu box can resolve.
    """
    return build_waterfall_background(
        PTUMParameters(V0=1.0e56),
        start_fraction=0.01,
        t_end_mu=40.0,
        n_points=1201,
    )


@pytest.fixture(scope="module")
def shallow_history(shallow_background):
    return occupation_history(
        shallow_background, k_over_mu=(0.1, 0.3, 0.6, 1.0, 2.0), output_points=120
    )


def test_spinodal_band_opens_at_the_threshold(shallow_background):
    """The band opens where the effective mass changes sign, and stays open.

    ``m_eff^2(Phi_c) = 0`` and ``m_eff^2`` falls monotonically below it, so the
    band edge can only grow once the fuel field crosses. That the background
    never returns to a stable phase is not an accident of the parameters: the
    psi = 0 trajectory runs to ``m_eff^2 = -50.25 mu^2``.
    """
    band = spinodal_band(shallow_background)
    assert band["fraction_of_window_spinodal"] > 0.2
    assert band["max_band_edge_over_mu"] > 0.5
    assert band["returns_to_stable_phase"] is False
    crossing = float(shallow_background["threshold_crossing_tau"])
    assert abs(band["spinodal_onset_tau"] - crossing) < 0.5
    # the edge is monotone once open: the mass only deepens
    edge = band["band_edge_over_mu"]
    open_part = edge[edge > 0.0]
    assert np.all(np.diff(open_part) >= -1.0e-9)


def test_occupation_is_undefined_inside_the_spinodal_band(shallow_history):
    """``n_k`` exists only where ``Omega^2 > 0``, and is not filled in elsewhere.

    Filling a NaN with a plausible number here would manufacture the very
    ``n_k >> 1`` claim D1.4 asks to be demonstrated, so the undefined entries
    stay NaN and the classicality flag stays false.
    """
    defined = shallow_history["defined"]
    occupation = shallow_history["n_k"]
    assert np.all(np.isnan(occupation[~defined]))
    assert np.all(np.isfinite(occupation[defined]))
    # the last output time is deep inside the spinodal phase for every mode
    assert shallow_history["classicality"]["established"] is False
    assert "post-transition" in shallow_history["classicality"]["reason"]
    # and the last *defined* values are O(1) at most, not >> 1
    assert np.nanmax(shallow_history["last_defined_n_k"]) < 10.0


def test_measured_growth_matches_the_analytic_spinodal_exponent(shallow_history):
    """``log|X|`` growth equals ``int sqrt(-Omega^2) dtau`` over the band.

    The analytic exponent is a WKB statement about the same frequency history
    the ODE integrates, so agreement checks the mode integration against an
    independent closed-form route. Modes that barely enter the band have a small
    exponent and a comparatively large relative error, so the test uses the ones
    that do.
    """
    k_values = np.asarray(shallow_history["k_over_mu"])
    measured = np.asarray(shallow_history["log_amplitude_growth"])
    analytic = np.asarray(shallow_history["analytic_growth_exponent"])
    deep = k_values <= 0.6
    assert np.all(analytic[deep] > 2.0)
    assert np.allclose(measured[deep], analytic[deep], rtol=0.25)


def test_low_wavenumbers_are_amplified_most(shallow_history):
    """Squeezing is largest at the smallest ``k``, as a spinodal band requires."""
    growth = np.asarray(shallow_history["amplitude_growth"])
    assert np.all(np.diff(growth) < 0.0)
    assert growth[0] > 1.0e3
    assert growth[-1] < 1.5


def test_wronskian_is_preserved_mode_by_mode(shallow_history):
    """Every mode keeps its canonical normalization to integrator tolerance."""
    assert shallow_history["wronskian_valid"] is True
    assert np.max(shallow_history["wronskian_relative_error"]) < 1.0e-6


def test_lattice_and_quantum_solve_the_same_linear_problem(shallow_background):
    """Two code paths, one equation: agreement to integrator precision.

    The comparison feeds the quantum integrator ``sqrt(lambda_k)``, so both
    sides carry the same dispersion. What is being tested is the transport of
    the linear problem - the canonical variables, the initial adiabatic
    condition and the frequency history - not the nonlinear regime.
    """
    check = verify_lattice_against_quantum(
        shallow_background, n_cells=10, box_size_over_mu=32.0, mode_stride=3,
        output_points=100,
    )
    assert check["checked_modes"] >= 6
    assert check["max_relative_difference"] < 1.0e-6
    assert check["wronskian_relative_defect"] < 1.0e-6


def test_finite_difference_dispersion_decides_growth_within_a_band(shallow_background):
    """Modes of one ``|k|`` grow by different amounts because of the lattice.

    ``lambda_k`` varies with direction and departs from ``k^2`` as ``k`` rises,
    so a band near the edge amplifies modes by up to ``e^3`` different factors at
    the same wavenumber magnitude. That bounds how sharply a lattice run can
    resolve the band edge, and it is the same ultraviolet limitation that made
    the vacuum energy grid-dependent in step 1.
    """
    lattice = lattice_occupation_history(
        shallow_background, n_cells=10, box_size_over_mu=32.0, output_points=100
    )
    sensitivity = dispersion_sensitivity(lattice)
    assert sensitivity["max_log_growth_spread"] > 1.0
    assert lattice["wronskian_valid"] is True
    assert lattice["band_coverage_fraction"] == 1.0
    ratios = np.asarray(lattice["discrete_dispersion_ratio"])
    assert len(ratios) == 10**3
    assert np.all(ratios <= 1.0 + 1.0e-12)
    assert np.min(ratios) < 0.5


def test_a_deeper_roll_widens_the_band_by_orders_of_magnitude():
    """The same machinery on a deeper background: the band edge is far larger.

    ``V0 = 1e64`` lets the fuel field fall to ``m_eff^2 = -50 mu^2`` within a
    fraction of a ``mu``-time, so the band edge reaches several ``mu``. Reporting
    both backgrounds is the honest statement: the numbers are properties of the
    background trajectory, not of the theory alone.
    """
    deep = build_waterfall_background(
        PTUMParameters(V0=1.0e64),
        start_fraction=0.05,
        t_end_mu=1.0,
        n_points=601,
    )
    band = spinodal_band(deep)
    assert band["max_band_edge_over_mu"] > 5.0
    assert band["returns_to_stable_phase"] is False
    assert band["spinodal_onset_tau"] < 0.1
