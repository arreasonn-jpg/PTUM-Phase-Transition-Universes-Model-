"""T1–T7 synthetic-geometry contract for the Stage-4 measurement module.

These tests are the software half of acceptance chain step 1 (design:
reports/PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md). They use
ONLY synthetic fields — no cosmological run, no experiment matrix — so the
estimator's software validation can never be confused with physical-network
evidence.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from ptum_lattice_waterfall import _wall_area_density_coarea_over_mu
from ptum_stage4_geometry import (
    CURVATURE_R_OVER_L_MAX,
    KAPPA_NULL_IF_KAPPA_TIMES_DX_LE,
    STAGE4_GEOMETRY_FIELDS,
    WINDOW_NAMES,
    coarea_weights,
    geometry_snapshot,
    spectral_box_lock_flag,
    window_mask,
)

BOX = 8.0
H_FIX = 0.02


def _snapshot(field: np.ndarray, n: int, **kwargs) -> dict:
    dx = BOX / n
    kwargs.setdefault("scale_factor", 1.0)
    kwargs.setdefault("box_over_mu", BOX)
    kwargs.setdefault("H_over_mu", H_FIX)
    return geometry_snapshot(field, dx=dx, **kwargs)


def _plane(n: int, *, oblique: bool) -> np.ndarray:
    coordinate = np.arange(n, dtype=float) * BOX / n
    if oblique:
        xx, yy, zz = np.meshgrid(coordinate, coordinate, coordinate, indexing="ij")
        phase = xx + yy + zz
    else:
        phase = np.broadcast_to(coordinate[:, None, None], (n, n, n))
    return np.sin(2.0 * np.pi * phase / BOX)


def _sphere(n: int, radius: float) -> np.ndarray:
    dx = BOX / n
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx - BOX / 2.0
    xx, yy, zz = np.meshgrid(coordinate, coordinate, coordinate, indexing="ij")
    return np.sqrt(xx ** 2 + yy ** 2 + zz ** 2) - radius


def _cylinder(n: int, radius: float) -> np.ndarray:
    dx = BOX / n
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx - BOX / 2.0
    yy, zz = np.meshgrid(coordinate, coordinate, indexing="ij")
    radial = np.sqrt(yy ** 2 + zz ** 2) - radius
    return np.broadcast_to(radial, (n, n, n)).copy()


# --------------------------------------------------------------------------
# T1 — plane: area converges, curvature -> 0 recorded as NULL (never inf)
# --------------------------------------------------------------------------

def test_t1_plane_area_converges_and_zero_curvature_is_null():
    sizes = (8, 16, 32, 64)
    for oblique, expected in ((False, 2.0 / BOX), (True, 2.0 * np.sqrt(3.0) / BOX)):
        errors = []
        coarse_kappa = []
        snaps = {}
        for n in sizes:
            field = _plane(n, oblique=oblique)
            snap = _snapshot(field, n)
            snaps[n] = snap
            # weights chain identical to the standing coarea estimator
            assert snap["area_density_over_mu"] == pytest.approx(
                _wall_area_density_coarea_over_mu(field, BOX / n, 1.0), rel=1e-12
            )
            errors.append(abs(snap["area_density_over_mu"] - expected) / expected)
            coarse_kappa.append(snap["kappa_abs_area_mean"] * (BOX / n))
            assert snap["xi_geom"] is None or snap["R_curv_over_mu"] is not None
        assert all(later < earlier for earlier, later in zip(errors, errors[1:]))
        assert errors[-1] < 0.02
        # Plane nuance (design T1): kappa -> 0 must become a null/boundary
        # state, never an infinite radius. Guaranteed at RESOLVED sizes
        # (N >= 32); N = 8 carries a known coarse-grid artifact of the
        # two-opposite-walls periodic construction (opposite normals must
        # transition inside one box), so only the approach to the null state
        # is asserted there.
        for n in (32, 64):
            snap = snaps[n]
            assert snap["R_curv_over_mu"] is None, n
            assert snap["curvature_below_resolution"] is True, n
            assert snap["kappa_abs_area_mean"] * (BOX / n) <= (
                KAPPA_NULL_IF_KAPPA_TIMES_DX_LE
            ), n
            assert snap["box_locked_curvature"] is False, n
        assert coarse_kappa[1] <= 1.0e-5  # N=16 already at the null floor
        assert coarse_kappa[1] < coarse_kappa[0]


# --------------------------------------------------------------------------
# T2 — sphere: R_curv = R/2 (Laplace pressure radius), error decreasing
# --------------------------------------------------------------------------

def test_t2_sphere_gives_pressure_radius_over_two():
    radius = BOX / 8.0
    errors = []
    for n in (16, 32, 64):
        snap = _snapshot(_sphere(n, radius), n)
        assert snap["single_phase"] is False
        assert snap["R_curv_over_mu"] is not None
        errors.append(abs(snap["R_curv_over_mu"] - radius / 2.0) / (radius / 2.0))
    assert all(later < earlier for earlier, later in zip(errors, errors[1:]))
    assert errors[-1] <= 0.05  # design T2 gate; prototype measured 0.78 %


# --------------------------------------------------------------------------
# T3 — cylinder: R_curv = R
# --------------------------------------------------------------------------

def test_t3_cylinder_gives_radius():
    radius = 1.0
    for n in (32, 64):
        snap = _snapshot(_cylinder(n, radius), n)
        assert snap["R_curv_over_mu"] is not None
        assert abs(snap["R_curv_over_mu"] - radius) / radius <= 0.05
        assert snap["box_locked_curvature"] is False


# --------------------------------------------------------------------------
# T4 — amplitude invariance; sign flip keeps |curvature| statistics
# --------------------------------------------------------------------------

def test_t4_amplitude_invariance():
    field = _sphere(64, BOX / 8.0)
    base = _snapshot(field, 64)
    for factor in (1.0e-3, 1.0e3):
        scaled = _snapshot(factor * field, 64)
        assert scaled["area_density_over_mu"] == pytest.approx(
            base["area_density_over_mu"], rel=1e-6
        )
        assert scaled["R_curv_over_mu"] == pytest.approx(
            base["R_curv_over_mu"], rel=1e-6
        )


def test_sign_flip_preserves_absolute_curvature_geometry():
    field = _sphere(64, BOX / 8.0)
    base = _snapshot(field, 64)
    flipped = _snapshot(-field, 64)
    assert flipped["area_density_over_mu"] == pytest.approx(
        base["area_density_over_mu"], rel=1e-12
    )
    assert flipped["R_curv_over_mu"] == pytest.approx(
        base["R_curv_over_mu"], rel=1e-12
    )
    # the signed mean flips with the normal; the absolute mean must not
    assert flipped["kappa_signed_area_mean"] == pytest.approx(
        -base["kappa_signed_area_mean"], rel=1e-9, abs=1e-15
    )


def test_integer_translation_preserves_geometry():
    field = _sphere(64, BOX / 8.0)
    base = _snapshot(field, 64)
    moved = _snapshot(np.roll(field, (2, 3, 1), axis=(0, 1, 2)), 64)
    assert moved["area_density_over_mu"] == pytest.approx(
        base["area_density_over_mu"], rel=1e-9
    )
    assert moved["R_curv_over_mu"] == pytest.approx(
        base["R_curv_over_mu"], rel=1e-9
    )


# --------------------------------------------------------------------------
# T5 — dilution: frozen comoving field, a -> 2a: A halved, C_wall halved
# --------------------------------------------------------------------------

def test_t5_dilution_scales_area_and_cwall_as_inverse_a():
    field = _sphere(64, BOX / 8.0)
    a1 = _snapshot(field, 64, scale_factor=1.0)
    a2 = _snapshot(field, 64, scale_factor=2.0)
    assert a2["area_density_over_mu"] == pytest.approx(
        0.5 * a1["area_density_over_mu"], rel=1e-6
    )
    assert a2["C_wall"] == pytest.approx(0.5 * a1["C_wall"], rel=1e-6)
    # geometry itself is comoving: R_curv and xi_geom do not dilute
    assert a2["R_curv_over_mu"] == pytest.approx(a1["R_curv_over_mu"], rel=1e-12)
    assert a2["xi_geom"] == pytest.approx(a1["xi_geom"], rel=1e-12)


# --------------------------------------------------------------------------
# T6 — field registry: geometry never owns xi_eff; annihilation never owns
# xi_geom (source-level separation, mirroring the Stage-3 separation tests)
# --------------------------------------------------------------------------

def test_t6_field_registry_is_separated():
    root = Path(__file__).resolve().parents[1]
    geometry_src = (root / "ptum_stage4_geometry.py").read_text()
    annihilation_src = (root / "ptum_wall_annihilation.py").read_text()

    assert '"xi_eff"' not in geometry_src
    assert "'xi_eff'" not in geometry_src
    assert "xi_geom" not in annihilation_src
    assert "stage4_geometry" not in annihilation_src
    assert "xi_eff" not in STAGE4_GEOMETRY_FIELDS
    assert "xi_geom" in STAGE4_GEOMETRY_FIELDS
    assert "C_wall" in STAGE4_GEOMETRY_FIELDS
    # geometry outputs come from one snapshot dict with disjoint keys
    snap = _snapshot(_sphere(16, BOX / 8.0), 16)
    assert set(snap).isdisjoint({"xi_eff"})
    assert set(STAGE4_GEOMETRY_FIELDS) <= set(snap)


# --------------------------------------------------------------------------
# T7 — box-lock flags fire and keep values; spectral flags as declared
# --------------------------------------------------------------------------

def test_t7_box_lock_flags():
    # curvature lock: radius comparable to the box (R = 2.5 > L/4 = 2)
    locked = _snapshot(_cylinder(32, 2.5), 32)
    assert locked["R_curv_over_mu"] is not None
    assert locked["R_curv_over_mu"] > CURVATURE_R_OVER_L_MAX * BOX
    assert locked["box_locked_curvature"] is True

    # spectral lock: peak on the fundamental shell
    assert spectral_box_lock_flag(1.0, 1.0, None, BOX) is True
    assert spectral_box_lock_flag(1.05, 1.0, None, BOX) is True
    assert spectral_box_lock_flag(2.0, 1.0, None, BOX) is False
    # spectral lock: xi_spec comparable to the box
    assert spectral_box_lock_flag(2.0, 1.0, 0.41 * BOX, BOX) is True
    assert spectral_box_lock_flag(2.0, 1.0, 0.30 * BOX, BOX) is False
    snap = _snapshot(_sphere(16, BOX / 8.0), 16, k_peak_over_mu=1.0, k_min_over_mu=1.0)
    assert snap["box_locked_spectral"] is True
    # a flagged row keeps its values (excluded from aggregates, not erased)
    assert snap["R_curv_over_mu"] is not None


# --------------------------------------------------------------------------
# Guards: single phase, missing Hubble, windows, validation
# --------------------------------------------------------------------------

def test_single_phase_and_missing_hubble_are_null_states():
    uniform = np.ones((16, 16, 16))
    snap = _snapshot(uniform, 16)
    assert snap["single_phase"] is True
    assert snap["area_density_over_mu"] == 0.0
    assert snap["R_curv_over_mu"] is None
    assert snap["xi_geom"] is None
    assert snap["C_wall"] is None

    no_h = _snapshot(_sphere(16, BOX / 8.0), 16, H_over_mu=0.0)
    assert no_h["no_hubble"] is True
    assert no_h["C_wall"] is None
    assert no_h["xi_geom"] is None
    assert no_h["R_curv_over_mu"] is not None  # geometry still recorded


def test_windows_are_disjoint_and_guarded():
    tau = np.arange(0.0, 20.0 + 0.25, 0.25)
    tau_c, tau_form = 5.758, 8.0
    masks = {
        name: window_mask(tau, name, tau_c=tau_c, tau_form=tau_form)
        for name in WINDOW_NAMES
    }
    assert set(masks) == set(WINDOW_NAMES)
    names = list(WINDOW_NAMES)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            overlap = int(np.count_nonzero(masks[names[i]] & masks[names[j]]))
            assert overlap <= 1  # at most a shared boundary grid point
    assert masks["W_late"].any() and masks["W_birth"].any()
    # guard: tau_form + 8 > 16 -> W_coarse unavailable (all-False), not silent
    assert not window_mask(tau, "W_coarse", tau_form=13.75).any()
    with pytest.raises(ValueError):
        window_mask(tau, "W_nope")
    with pytest.raises(ValueError):
        window_mask(tau, "W_birth")


def test_snapshot_validation_rejects_bad_inputs():
    field = _sphere(8, BOX / 8.0)
    with pytest.raises(ValueError):
        geometry_snapshot(field, dx=-0.1, scale_factor=1.0, box_over_mu=BOX,
                          H_over_mu=H_FIX)
    with pytest.raises(ValueError):
        geometry_snapshot(field, dx=BOX / 8, scale_factor=0.0, box_over_mu=BOX,
                          H_over_mu=H_FIX)
    with pytest.raises(ValueError):
        geometry_snapshot(np.ones((4, 4)), dx=0.5, scale_factor=1.0,
                          box_over_mu=BOX, H_over_mu=H_FIX)
