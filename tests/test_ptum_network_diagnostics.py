"""Tests for the 3D coarsening, dilution, and wall-translation diagnostics."""
from __future__ import annotations

import numpy as np
import pytest

from ptum_network_diagnostics import (
    _periodic_component_stats,
    _periodic_cubical_euler_characteristic,
    coarsening_or_dilution,
    summarize_coarsening_ensemble,
)
from ptum_network_scale_audit import run_scaled_network
from ptum_task1_simulation import PTUMParameters


@pytest.fixture(scope="module")
def rundata():
    return run_scaled_network(
        PTUMParameters(V0=1.0e64), tau_span=(0.0, 20.0), n_output_points=61
    )


def test_the_real_run_is_frozen_dilution_not_coarsening(rundata):
    """All independent 3D diagnostics agree the real run is frozen dilution."""
    audit = coarsening_or_dilution(rundata)
    assert audit["schema_version"] == 2
    assert audit["network_regime"] == "frozen_superhorizon"
    assert audit["dilution_explains_area_history"] is True
    assert audit["sign_structure_frozen"] is True
    assert audit["sign_mask_frozen"] is True
    assert audit["wall_translation_detected"] is False
    assert audit["coarsening_detected"] is False
    assert audit["c_wall_is_a_scaling_coefficient"] is False
    assert abs(audit["scaled_area_slope"]) < 0.02
    assert audit["slope_accounted_for_by_expansion"] is True
    assert audit["sign_structure_relative_drift"] < 1e-3
    assert audit["sign_mask_hamming_max"] == 0.0
    assert audit["raw_sign_mask_hamming_max"] == 0.0
    assert audit["area_slope"] == pytest.approx(-audit["expansion_exponent"], abs=0.1)

    topo = audit["topology"]
    assert topo["domain_count_first"] == topo["domain_count_last"] > 2
    assert topo["domain_count_relative_drift"] == 0.0
    assert topo["euler_characteristic_abs_drift"] == 0
    assert topo["topology_changed"] is False

    spec = audit["structure_factor"]
    assert spec["spectrum_l1_drift"] == 0.0
    assert spec["spectrum_changed"] is False
    assert spec["k_peak_mode_index_first"] == spec["k_peak_mode_index_last"]
    assert spec["k_mean_relative_change"] == 0.0
    assert spec["correlation_length_ratio"] == pytest.approx(1.0)
    assert spec["autocorr_length_ratio"] == pytest.approx(1.0)
    assert spec["k_peak_over_mu_first"] is not None
    assert "dilutes as 1/a" in audit["interpretation"]


def test_multiple_seeds_reproduce_frozen_3d_topology():
    """The frozen 3D topology is not a single-seed accident."""
    params = PTUMParameters(V0=1.0e64)
    diagnostics = [
        coarsening_or_dilution(
            run_scaled_network(
                params,
                n_cells=12,
                box_size_over_mu=8.0,
                tau_span=(0.0, 20.0),
                n_output_points=41,
                seed=seed,
            )
        )
        for seed in (11, 23, 37, 42)
    ]
    summary = summarize_coarsening_ensemble(diagnostics)
    assert summary["seed_count"] == 4
    assert summary["all_frozen_superhorizon"] is True
    assert summary["any_coarsening_detected"] is False
    assert summary["max_sign_mask_hamming"] == 0.0
    assert summary["max_domain_count_relative_drift"] == 0.0
    assert summary["max_euler_characteristic_abs_drift"] == 0
    assert summary["max_spectrum_l1_drift"] == 0.0
    assert summary["max_abs_scaled_area_slope"] < 0.05


def test_periodic_topology_primitives_and_shift_invariance():
    """Verify exact periodic 6-connectivity and cubical Euler characteristic."""
    n = 8
    empty = np.zeros((n, n, n), dtype=bool)
    full = np.ones((n, n, n), dtype=bool)
    assert _periodic_component_stats(empty) == (0, 0)
    assert _periodic_component_stats(full) == (1, n**3)
    assert _periodic_cubical_euler_characteristic(empty) == 0
    assert _periodic_cubical_euler_characteristic(full) == 0

    # Single isolated voxel (3-ball): 1 component, chi = 1.
    single = empty.copy()
    single[0, 0, 0] = True
    assert _periodic_component_stats(single) == (1, 1)
    assert _periodic_cubical_euler_characteristic(single) == 1

    # Single cavity (T^3 \ B^3): 1 component, chi = 1.
    assert _periodic_component_stats(~single) == (1, n**3 - 1)
    assert _periodic_cubical_euler_characteristic(~single) == 1

    # Wrapping slab (T^2 x I): 1 periodic component, chi = 0.
    slab = empty.copy()
    slab[0:2, :, :] = True
    assert _periodic_component_stats(slab) == (1, 2 * n * n)
    assert _periodic_cubical_euler_characteristic(slab) == 0

    # Two disjoint 2x2x2 cubes (chi = 2) vs corner-touching pair (chi = 1).
    disjoint = empty.copy()
    disjoint[0:2, 0:2, 0:2] = True
    disjoint[4:6, 4:6, 4:6] = True
    assert _periodic_component_stats(disjoint) == (2, 8)
    assert _periodic_cubical_euler_characteristic(disjoint) == 2

    touching = empty.copy()
    touching[1:3, 1:3, 1:3] = True
    touching[3:5, 3:5, 3:5] = True
    assert _periodic_component_stats(touching) == (2, 8)
    assert _periodic_cubical_euler_characteristic(touching) == 1

    # Arbitrary periodic translation preserves both primitives identically.
    shifted = np.roll(disjoint, shift=(-3, 5, 2), axis=(0, 1, 2))
    assert _periodic_component_stats(shifted) == (2, 8)
    assert _periodic_cubical_euler_characteristic(shifted) == 2


def _synthetic(
    *,
    mode: str,
    n: int = 48,
    times: int = 8,
) -> dict:
    """Build synthetic expanding-box histories for positive and negative controls."""
    rng = np.random.default_rng(4)
    tau = np.linspace(2.0, 12.0, times)
    scale_factor = tau**2
    psi = []
    coarsen_seq = [8, 6, 4, 3, 2, 2, 2, 2]
    fragment_seq = [2, 2, 3, 4, 6, 8, 8, 8]
    base_frozen = rng.normal(size=(8, 8, 8))
    step_frozen = n // 8
    frozen_field = np.repeat(
        np.repeat(np.repeat(base_frozen, step_frozen, 0), step_frozen, 1),
        step_frozen,
        2,
    )
    for index in range(times):
        if mode == "coarsening":
            cells = coarsen_seq[index]
            base = rng.normal(size=(cells, cells, cells))
            step = n // cells
            field = np.repeat(np.repeat(np.repeat(base, step, 0), step, 1), step, 2)
        elif mode == "fragmenting":
            cells = fragment_seq[index]
            base = rng.normal(size=(cells, cells, cells))
            step = n // cells
            field = np.repeat(np.repeat(np.repeat(base, step, 0), step, 1), step, 2)
        elif mode == "translation":
            field = np.roll(frozen_field, shift=index * 3, axis=0)
        else:
            field = frozen_field.copy()
        psi.append(field[:n, :n, :n])

    if mode == "coarsening":
        exponent = 1.6
    elif mode == "fragmenting":
        exponent = 0.5
    elif mode == "frozen_fake_area_drop":
        exponent = 1.6
    else:
        exponent = 1.0
    area = 0.5 * scale_factor**-exponent
    return {
        "tau": tau,
        "scale_factor": scale_factor,
        "wall_area_density_over_mu": area,
        "psi": np.asarray(psi),
        "box_size_over_mu": 8.0,
    }


def test_a_coarsening_history_is_not_mistaken_for_dilution():
    """Positive control: percolating random coarsening passes spectral/Euler checks.

    A symmetric p=0.5 random field on a 3D torus sits above the 3D site
    percolation threshold, so its connected-component count reflects a sponge
    plus rare islands rather than domain size. Spectral drift, correlation
    lengths, crossing fraction, and Euler characteristic cleanly identify it as
    coarsening.
    """
    audit = coarsening_or_dilution(_synthetic(mode="coarsening"))
    assert audit["dilution_explains_area_history"] is False
    assert audit["sign_structure_frozen"] is False
    assert audit["sign_mask_frozen"] is False
    assert audit["wall_translation_detected"] is False
    assert audit["coarsening_detected"] is True
    assert audit["network_regime"] == "coarsening"
    assert audit["c_wall_is_a_scaling_coefficient"] is True
    assert audit["sign_mask_hamming_max"] > 0.1
    assert audit["topology"]["topology_changed"] is True
    assert audit["topology"]["euler_characteristic_abs_drift"] > 0
    assert audit["structure_factor"]["spectrum_changed"] is True
    assert audit["structure_factor"]["k_mean_relative_change"] < -0.1
    assert audit["structure_factor"]["correlation_length_ratio"] > 1.2
    assert audit["structure_factor"]["autocorr_length_ratio"] > 1.2
    assert "not explained by expansion alone" in audit["interpretation"]


def test_domain_merging_coarsening_drops_count_and_k_peak():
    """Positive control: periodic 3D domain lattice shrinking in wavenumber."""
    n = 48
    coords = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    x, y, z = np.meshgrid(coords, coords, coords, indexing="ij")
    modes = [4, 4, 4, 3, 2, 2, 1, 1]
    tau = np.linspace(2.0, 12.0, len(modes))
    scale_factor = tau**2
    psi = np.asarray(
        [np.cos(m * x + 0.123) * np.cos(m * y + 0.234) * np.cos(m * z + 0.345) for m in modes]
    )
    area = 0.5 * scale_factor**-1.6
    audit = coarsening_or_dilution(
        {
            "tau": tau,
            "scale_factor": scale_factor,
            "wall_area_density_over_mu": area,
            "psi": psi,
            "box_size_over_mu": 8.0,
        }
    )
    assert audit["network_regime"] == "coarsening"
    assert audit["coarsening_detected"] is True
    assert audit["c_wall_is_a_scaling_coefficient"] is True
    assert audit["topology"]["domain_count_last"] < audit["topology"]["domain_count_first"]
    assert audit["structure_factor"]["k_peak_mode_index_last"] < (
        audit["structure_factor"]["k_peak_mode_index_first"]
    )
    assert audit["structure_factor"]["k_mean_relative_change"] < -0.5
    assert audit["structure_factor"]["correlation_length_ratio"] > 2.0
    assert audit["structure_factor"]["autocorr_length_ratio"] > 2.0


def test_rigid_wall_translation_is_separated_from_frozen_and_coarsening():
    """Negative control: moving walls with 1/a dilution are not coarsening."""
    audit = coarsening_or_dilution(_synthetic(mode="translation"))
    assert audit["network_regime"] == "translating_wall_motion"
    assert audit["wall_translation_detected"] is True
    assert audit["sign_mask_frozen"] is False
    assert audit["sign_mask_hamming_max"] > 0.1
    assert audit["sign_structure_frozen"] is True
    assert audit["sign_structure_relative_drift"] == 0.0
    assert audit["topology"]["topology_changed"] is False
    assert audit["topology"]["domain_count_relative_drift"] == 0.0
    assert audit["topology"]["euler_characteristic_abs_drift"] == 0
    assert audit["structure_factor"]["spectrum_l1_drift"] < 1e-12
    assert audit["structure_factor"]["correlation_length_ratio"] == pytest.approx(1.0)
    assert audit["structure_factor"]["autocorr_length_ratio"] == pytest.approx(1.0)
    assert audit["coarsening_detected"] is False
    assert audit["c_wall_is_a_scaling_coefficient"] is False


def test_frozen_topology_with_falling_area_is_never_classified_as_coarsening():
    """Negative control: artificial area drop without field evolution fails."""
    audit = coarsening_or_dilution(_synthetic(mode="frozen_fake_area_drop"))
    assert audit["dilution_explains_area_history"] is False
    assert audit["sign_structure_frozen"] is True
    assert audit["topology"]["topology_changed"] is False
    assert audit["coarsening_detected"] is False
    assert audit["network_regime"] == "undetermined"
    assert audit["c_wall_is_a_scaling_coefficient"] is False


def test_fragmenting_network_is_not_classified_as_coarsening():
    """Negative control: growing domain count and rising A*a is not coarsening."""
    audit = coarsening_or_dilution(_synthetic(mode="fragmenting"))
    assert audit["coarsening_detected"] is False
    assert audit["network_regime"] == "undetermined"
    assert audit["c_wall_is_a_scaling_coefficient"] is False
    assert audit["topology"]["domain_count_last"] > audit["topology"]["domain_count_first"]


def test_euler_and_hamming_catch_topology_change_blind_to_crossing_drift():
    """Counter-example: identical mean crossing fraction, changed 3D topology."""
    n = 12
    disjoint = -np.ones((n, n, n), dtype=float)
    disjoint[1:3, 1:3, 1:3] = 1.0
    disjoint[6:8, 6:8, 6:8] = 1.0

    touching = -np.ones((n, n, n), dtype=float)
    touching[1:3, 1:3, 1:3] = 1.0
    touching[3:5, 3:5, 3:5] = 1.0

    tau = np.linspace(2.0, 10.0, 8)
    scale_factor = tau**2
    area = 0.5 * scale_factor**-1.0
    psi = np.asarray([disjoint] * 4 + [touching] * 4)
    audit = coarsening_or_dilution(
        {
            "tau": tau,
            "scale_factor": scale_factor,
            "wall_area_density_over_mu": area,
            "psi": psi,
        }
    )
    # The old scalar crossing_drift diagnostic is completely blind here.
    assert audit["sign_structure_relative_drift"] == 0.0
    # The new 3D diagnostics detect the change immediately.
    assert audit["sign_mask_hamming_max"] > 0.0
    assert audit["topology"]["euler_characteristic_plus_first"] == 2
    assert audit["topology"]["euler_characteristic_plus_last"] == 1
    assert audit["topology"]["euler_characteristic_abs_drift"] == 1
    assert audit["topology"]["topology_changed"] is True
    assert audit["structure_factor"]["spectrum_l1_drift"] > 0.0
    assert audit["sign_structure_frozen"] is False
    assert audit["coarsening_detected"] is False
    assert audit["network_regime"] == "undetermined"


def test_the_diagnostic_validates_its_inputs(rundata):
    with pytest.raises(ValueError):
        coarsening_or_dilution(rundata, fit_from_fraction=1.0)
    with pytest.raises(ValueError):
        coarsening_or_dilution(rundata, frozen_tolerance=0.0)
    with pytest.raises(ValueError):
        coarsening_or_dilution(rundata, topology_tolerance=-1.0)
    with pytest.raises(ValueError):
        coarsening_or_dilution(rundata, spectrum_tolerance=float("nan"))
    with pytest.raises(ValueError):
        summarize_coarsening_ensemble([])
    short = dict(rundata)
    short["tau"] = np.asarray(rundata["tau"])[:3]
    short["scale_factor"] = np.asarray(rundata["scale_factor"])[:3]
    short["wall_area_density_over_mu"] = np.asarray(
        rundata["wall_area_density_over_mu"]
    )[:3]
    short["psi"] = np.asarray(rundata["psi"])[:3]
    with pytest.raises(ValueError):
        coarsening_or_dilution(short)
    bad_shape = dict(rundata)
    bad_shape["psi"] = np.asarray(rundata["psi"])[:, :, :, 0]
    with pytest.raises(ValueError):
        coarsening_or_dilution(bad_shape)
