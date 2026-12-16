"""Tests for the coarsening-versus-dilution diagnostic."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_network_diagnostics import coarsening_or_dilution
from ptum_network_scale_audit import run_scaled_network
from ptum_task1_simulation import PTUMParameters


@pytest.fixture(scope="module")
def rundata():
    return run_scaled_network(
        PTUMParameters(V0=1.0e64), tau_span=(0.0, 20.0), n_output_points=61
    )


def test_the_real_run_is_frozen_dilution_not_coarsening(rundata):
    """The correction to the step-5 reading, measured on the actual run.

    Three independent statements must agree: the comoving area is constant, the
    sign structure does not move, and the area slope is the expansion exponent
    with a minus sign. Any one of them alone is ambiguous; together they are not.
    """
    audit = coarsening_or_dilution(rundata)
    assert audit["network_regime"] == "frozen_superhorizon"
    assert audit["dilution_explains_area_history"] is True
    assert audit["sign_structure_frozen"] is True
    assert audit["coarsening_detected"] is False
    assert audit["c_wall_is_a_scaling_coefficient"] is False
    assert abs(audit["scaled_area_slope"]) < 0.02
    assert audit["slope_accounted_for_by_expansion"] is True
    assert audit["sign_structure_relative_drift"] < 1e-3
    assert audit["area_slope"] == pytest.approx(-audit["expansion_exponent"], abs=0.1)
    assert "dilutes as 1/a" in audit["interpretation"]


def _synthetic(*, coarsening: bool, n: int = 48, times: int = 8) -> dict:
    """Build a run-like dict with either growing domains or frozen ones.

    A frozen network keeps the same random field throughout and its area falls
    exactly as ``1/a``. A coarsening network replaces the field by a coarser one
    at each step and its area falls faster than ``1/a``.
    """
    rng = np.random.default_rng(4)
    tau = np.linspace(2.0, 12.0, times)
    scale_factor = tau**2
    psi = []
    # Cell counts that divide n exactly, so every upsampled field is n^3.
    cell_sequence = [8, 6, 4, 3, 2, 2, 2, 2]
    for index in range(times):
        cells = cell_sequence[index] if coarsening else 8
        base = rng.normal(size=(cells, cells, cells))
        step = n // cells
        field = np.repeat(np.repeat(np.repeat(base, step, 0), step, 1), step, 2)
        psi.append(field[:n, :n, :n])
    exponent = 1.6 if coarsening else 1.0
    area = 0.5 * scale_factor**-exponent
    return {
        "tau": tau,
        "scale_factor": scale_factor,
        "wall_area_density_over_mu": area,
        "psi": np.asarray(psi),
    }


def test_a_coarsening_history_is_not_mistaken_for_dilution():
    """The diagnostic can return the other answer, so it is not rigged.

    When the domains actually merge and the area falls faster than ``1/a``, the
    audit must say coarsening and must allow ``C_wall`` to be a scaling
    coefficient. Without this test the module would only prove that one run is
    frozen.
    """
    audit = coarsening_or_dilution(_synthetic(coarsening=True))
    assert audit["dilution_explains_area_history"] is False
    assert audit["sign_structure_frozen"] is False
    assert audit["coarsening_detected"] is True
    assert audit["network_regime"] == "coarsening"
    assert audit["c_wall_is_a_scaling_coefficient"] is True
    assert "not explained by expansion alone" in audit["interpretation"]


def test_the_diagnostic_validates_its_inputs(rundata):
    with pytest.raises(ValueError):
        coarsening_or_dilution(rundata, fit_from_fraction=1.0)
    with pytest.raises(ValueError):
        coarsening_or_dilution(rundata, frozen_tolerance=0.0)
    short = dict(rundata)
    short["tau"] = np.asarray(rundata["tau"])[:3]
    short["scale_factor"] = np.asarray(rundata["scale_factor"])[:3]
    short["wall_area_density_over_mu"] = np.asarray(
        rundata["wall_area_density_over_mu"]
    )[:3]
    short["psi"] = np.asarray(rundata["psi"])[:3]
    with pytest.raises(ValueError):
        coarsening_or_dilution(short)
