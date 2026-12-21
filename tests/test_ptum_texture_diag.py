"""Adım-5 texture diagnostics — characterization tests.

The texture measurements are DIAGNOSTIC ONLY (design 2026-12-20 §3, user
directive: never an acceptance gate). These tests pin the declared
definitions' behaviour on controlled fields — including the documented
R_wall limitation that the synthetic anchors exposed.
"""

from __future__ import annotations

import numpy as np

from ptum_stage4_geometry import synthetic_plane, synthetic_sphere
from ptum_stage4_texture_diag import (
    BOX,
    gradient_contrast,
    gradient_spectrum,
    texture_snapshot,
    wall_support_ratio,
)


def test_wall_support_ratio_is_normalized_and_bounded() -> None:
    n = 48
    field = synthetic_plane(n, box_over_mu=BOX)
    for ell in (1, 2, 3):
        value = wall_support_ratio(field, BOX / n, ell=ell, kappa=2.0)
        assert value is not None
        assert 0.0 <= value <= 1.0


def test_wall_support_ratio_is_amplitude_invariant() -> None:
    n = 48
    field = synthetic_sphere(n, 2.0, box_over_mu=BOX)
    base = wall_support_ratio(field, BOX / n, ell=2, kappa=2.0)
    scaled = wall_support_ratio(3.7 * field, BOX / n, ell=2, kappa=2.0)
    assert base is not None and scaled is not None
    assert abs(base - scaled) < 1e-9


def test_f_high_separates_texture_from_smooth_fields() -> None:
    """The working H1 axis: white noise carries ~all gradient energy above
    half-Nyquist; a smooth plane carries none."""
    n = 48
    dx = BOX / n
    rng = np.random.default_rng(1)
    noise = rng.standard_normal((n, n, n))
    plane = synthetic_plane(n, box_over_mu=BOX)
    f_noise = gradient_spectrum(noise, dx)["f_high"]
    f_plane = gradient_spectrum(plane, dx)["f_high"]
    assert f_noise is not None and f_plane is not None
    assert f_noise > 0.95
    assert f_plane < 0.01


def test_contrast_separates_plateau_walls_from_texture() -> None:
    """The other working H1 axis: a sharp two-phase slab has enormous
    p90/p50 contrast; white noise stays near half-Gaussian (~1.6)."""
    n = 48
    dx = BOX / n
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx
    base = np.tanh(np.sin(2.0 * np.pi * coordinate / BOX) / 0.15)
    slab = np.broadcast_to(base[:, None, None], (n, n, n)).copy()
    rng = np.random.default_rng(2)
    noise = rng.standard_normal((n, n, n))
    c_slab = gradient_contrast(slab, dx)["contrast_p90_p50"]
    c_noise = gradient_contrast(noise, dx)["contrast_p90_p50"]
    assert c_slab is not None and c_noise is not None
    assert c_slab > 50.0
    assert 1.0 < c_noise < 2.5


def test_r_wall_limitation_is_pinned_by_anchors() -> None:
    """DOCUMENTED LIMITATION (texture_diagnostics.json
    metric_limitations): R_wall(2,2) does NOT separate pure noise from a
    sharp slab — both score high. If a future definition change makes
    these anchors separate, this test fails on purpose: the definition
    must then be re-frozen in a dated addendum."""
    n = 48
    dx = BOX / n
    rng = np.random.default_rng(3)
    noise = rng.standard_normal((n, n, n))
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx
    base = np.tanh(np.sin(2.0 * np.pi * coordinate / BOX) / 0.15)
    slab = np.broadcast_to(base[:, None, None], (n, n, n)).copy()
    r_noise = wall_support_ratio(noise, dx, ell=2, kappa=2.0)
    r_slab = wall_support_ratio(slab, dx, ell=2, kappa=2.0)
    assert r_noise is not None and r_slab is not None
    # both high — the flaw the synthetic tests exposed
    assert r_noise > 0.85
    assert r_slab > 0.85


def test_texture_snapshot_has_all_three_measurement_families() -> None:
    n = 32
    field = synthetic_plane(n, box_over_mu=BOX)
    snap = texture_snapshot(field, BOX / n)
    assert "wall_support" in snap
    assert snap["wall_support_primary"] is not None
    assert snap["spectrum"]["f_high"] is not None
    assert snap["contrast"]["contrast_p90_p50"] is not None
    # sensitivity grid present:3 ell x3 kappa
    assert len(snap["wall_support"]) == 9
