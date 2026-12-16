"""Tests for the post-spinodal background and its occupation (Gate 5, step 4)."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_postspinodal_occupation import (
    build_postspinodal_background,
    postspinodal_occupation,
)
from ptum_task1_simulation import PTUMParameters

PARAMS = PTUMParameters(V0=1.0e56)
K_VALUES = np.array([0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.5, 2.0])
FEW_K = np.array([0.1, 0.3, 0.6, 1.0])


@pytest.fixture(scope="module")
def background():
    return build_postspinodal_background(PARAMS, phi_over_phi_c=1.003)


@pytest.fixture(scope="module")
def occupation(background):
    return postspinodal_occupation(background, k_over_mu=K_VALUES)


def test_background_rolls_into_the_broken_phase(background):
    """psi leaves the unstable point and the fluctuation mass ends up positive.

    The homogeneous system is the only place where a post-transition vacuum
    exists at all: on the psi = 0 background of step 3 the effective mass stays
    negative forever, which is why no occupation could be defined there.
    """
    assert background["psi_reaches_broken_phase"] is True
    assert background["numerics"]["solver_success"] is True
    assert background["numerics"]["max_continuity_residual_relative"] < 1.0e-10
    mass_sq = np.asarray(background["fluctuation_mass_sq_over_mu2"])
    assert mass_sq[0] > 0.0
    assert mass_sq[-1] > 0.0
    assert np.min(mass_sq) < 0.0
    minimum = np.asarray(background["psi_minimum_over_psi0"])
    assert 1.2 < minimum[-1] < 2.4
    assert background["policy"]["psi_seed_sets_timing_only"] is True
    assert background["mode_background"]["mass_definition"] == (
        "fluctuation_about_psi_bar"
    )


def test_occupation_exists_only_where_the_frequency_is_real(occupation):
    """Before closure the occupation is NaN; at closure every mode has one."""
    defined = np.asarray(occupation["defined_history"])
    assert np.any(~defined)
    closure_tau = occupation["closure_tau"]
    times = np.asarray(occupation["tau_output"])
    index = int(np.argmin(np.abs(times - closure_tau)))
    assert np.all(defined[:, index])
    assert occupation["spinodal_onset_tau"] < closure_tau


def test_initial_occupation_is_small_but_reported(occupation):
    """The start point is not perfectly adiabatic, and the size is quoted.

    The background starts close to the threshold, where the frequency changes
    comparatively fast, so the initial state is only approximately the adiabatic
    vacuum. The resulting offset is many orders below the final occupation, but
    it is reported rather than assumed zero.
    """
    assert 0.0 < occupation["initial_n_k_max"] < 5.0e-2
    assert np.max(occupation["n_k_at_closure"]) > 1.0e3 * occupation["initial_n_k_max"]


def test_low_k_band_reaches_a_large_occupation(occupation):
    """``n_k >> 1`` now holds, on a bounded band, for the first time."""
    k_values = np.asarray(occupation["k_over_mu"])
    n_k = np.asarray(occupation["n_k_at_closure"])
    at_03 = float(n_k[np.argmin(np.abs(k_values - 0.3))])
    assert at_03 > 1.0e3
    assert occupation["classicality"]["established"] is True
    assert occupation["band_edge_over_mu"] >= 0.45
    assert occupation["band_edge_100x_over_mu"] is not None
    # high-k modes stay unoccupied: the condition is not claimed everywhere
    assert n_k[-1] < 1.0e-2
    assert np.all(np.diff(n_k[k_values >= 0.45]) < 0.0)


def test_energy_budget_keeps_the_linear_result_self_consistent(occupation):
    """The amplified modes carry a negligible share of the total energy.

    Without this the occupation would be an artefact: a large ``n_k`` that also
    carried a large energy would mean the background should have responded and
    the linear treatment would be invalid.
    """
    fraction = occupation["mode_energy_fraction_at_closure"]
    assert 0.0 < fraction < 1.0e-2
    assert occupation["classicality"]["energy_stays_small"] is True


def test_late_time_values_are_flagged_as_a_homogeneity_artifact(occupation):
    """Evolving past closure measures the approximation, not the transition.

    The homogeneous ``psi_bar`` oscillates through the unstable point, re-opens
    the band twice per period and keeps amplifying. The module says so instead of
    quoting the last number it computed.
    """
    artifact = occupation["late_time_artifact"]
    assert artifact["present"] is True
    assert artifact["growth_after_closure"] > 100.0
    assert "fragments" in artifact["reason"]
    assert occupation["nonlinear_effects_included"] is False


def test_occupation_magnitude_is_exponentially_sensitive(background, occupation):
    """A 0.2% change in the start point moves ``n_k`` by more than 10x.

    The inequality ``n_k >> 1`` survives; the number does not. This is why the
    module reports a band and a verdict rather than a spectrum.
    """
    other_background = build_postspinodal_background(PARAMS, phi_over_phi_c=1.001)
    other = postspinodal_occupation(other_background, k_over_mu=FEW_K)
    reference = postspinodal_occupation(background, k_over_mu=FEW_K)
    ratio = float(other["n_k_at_closure"][1] / reference["n_k_at_closure"][1])
    assert ratio > 10.0
    assert other["n_k_at_closure"][1] > 1.0e3
    assert reference["n_k_at_closure"][1] > 1.0e3


def test_closure_values_do_not_depend_on_the_integration_length(background, occupation):
    """Closure is a property of the trajectory, not of how long it is followed."""
    short = build_postspinodal_background(
        PARAMS, phi_over_phi_c=1.003, tau_end_mu=40.0, n_points=601
    )
    short_occupation = postspinodal_occupation(short, k_over_mu=FEW_K)
    reference = postspinodal_occupation(background, k_over_mu=FEW_K)
    assert abs(short_occupation["closure_tau"] - reference["closure_tau"]) < 1.0
    ratio = float(
        short_occupation["n_k_at_closure"][1] / reference["n_k_at_closure"][1]
    )
    assert 0.5 < ratio < 2.0


def test_energy_weighted_occupation_is_the_classicality_statistic(occupation):
    """The modes that carry the energy are the ones the criterion must judge.

    The number-weighted mean counts every tracked mode equally, including the
    high-k ones where the occupation is tiny and irrelevant. Weighting by the
    same ``k^2 omega`` the energy integral uses gives the occupation of the modes
    that actually matter, and its reciprocal is the classical-statistical error.
    """
    weighted = occupation["occupation_energy_weighted_at_closure"]
    number = occupation["occupation_number_weighted_at_closure"]
    assert weighted >= 10.0
    assert weighted < number
    assert occupation["classicality"]["energy_weighted_at_least_ten"] is True
    assert occupation["classicality"]["energy_weighted_at_least_hundred"] is False
    assert occupation["classicality"]["energy_weighted_relative_error"] == pytest.approx(
        1.0 / weighted, rel=1e-12
    )
    assert 0.0 < occupation["band_fraction_with_n_at_least_one"] <= 1.0


def test_occupation_distribution_reports_energy_shares(occupation):
    """A mean is not a distribution: the energy share above a threshold is.

    The measured claim is that the modes carrying the energy are classical, which
    is a statement about where the energy sits, not about the average occupation.
    The percentiles are ordered, the shares are nested, and the UV spectral slope
    is strongly negative so the high-k modes contribute nothing after subtraction.
    """
    distribution = occupation["occupation_distribution"]
    at_closure = distribution["at_closure"]
    assert at_closure["defined"] is True
    shares = at_closure["energy_share_above"]
    assert shares["n_gt_10"] > 0.9
    assert shares["n_gt_1"] >= shares["n_gt_10"] >= shares["n_gt_100"]
    assert at_closure["median"] < occupation["occupation_number_weighted_at_closure"]
    assert at_closure["spectral_slope_uv"] < -1.0

    percentiles = at_closure["percentiles"]
    ordered = [percentiles[key] for key in ("p10", "p25", "p50", "p75", "p90")]
    assert ordered == sorted(ordered)
    assert percentiles["p50"] == pytest.approx(at_closure["median"])

    stability = distribution["time_stability"]
    assert len(stability) >= 2
    assert all(entry["defined"] for entry in stability)
    assert stability[0]["tau_over_mu"] == pytest.approx(occupation["closure_tau"])
    assert distribution["ir_cutoff_over_mu"] == pytest.approx(float(np.min(occupation["k_over_mu"])))
