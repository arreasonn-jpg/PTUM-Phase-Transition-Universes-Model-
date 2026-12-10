"""Regression tests for the smooth-level-set coarea wall-area estimator."""

import numpy as np
import pytest

from ptum_lattice_waterfall import (
    COAREA_WALL_WIDTH_IN_CELLS,
    _wall_area_density_coarea_over_mu,
)


def _periodic_plane(n: int, box: float, *, oblique: bool) -> np.ndarray:
    coordinate = np.arange(n, dtype=float) * box / n
    if oblique:
        xx, yy, zz = np.meshgrid(
            coordinate, coordinate, coordinate, indexing="ij"
        )
        phase = xx + yy + zz
    else:
        phase = np.broadcast_to(
            coordinate[:, None, None], (n, n, n)
        )
    return np.sin(2.0 * np.pi * phase / box)


def test_coarea_wall_area_converges_for_axis_aligned_and_oblique_planes():
    box = 8.0
    sizes = (8, 16, 32, 64)
    for oblique, expected in (
        (False, 2.0 / box),
        (True, 2.0 * np.sqrt(3.0) / box),
    ):
        errors = []
        for n in sizes:
            measured = _wall_area_density_coarea_over_mu(
                _periodic_plane(n, box, oblique=oblique),
                box / n,
                1.0,
            )
            errors.append(abs(measured - expected) / expected)
        assert all(later < earlier for earlier, later in zip(errors, errors[1:]))
        assert errors[-1] < 0.02


def test_coarea_wall_area_is_amplitude_invariant_and_dilutes_as_inverse_scale_factor():
    box = 8.0
    n = 32
    field = _periodic_plane(n, box, oblique=True)
    base = _wall_area_density_coarea_over_mu(field, box / n, 1.0)
    rescaled_field = _wall_area_density_coarea_over_mu(
        7.0 * field, box / n, 1.0
    )
    expanded = _wall_area_density_coarea_over_mu(field, box / n, 2.0)

    assert COAREA_WALL_WIDTH_IN_CELLS == pytest.approx(1.0)
    assert rescaled_field == pytest.approx(base, rel=2.0e-13, abs=1.0e-14)
    assert expanded == pytest.approx(base / 2.0, rel=2.0e-13, abs=1.0e-14)
    assert _wall_area_density_coarea_over_mu(np.ones_like(field), box / n, 1.0) == 0.0
    assert _wall_area_density_coarea_over_mu(np.zeros_like(field), box / n, 1.0) == 0.0


@pytest.mark.parametrize("spacing", (0.0, -1.0, np.nan, np.inf))
def test_coarea_wall_area_rejects_invalid_spacing(spacing):
    with pytest.raises(ValueError, match="spacing"):
        _wall_area_density_coarea_over_mu(np.ones((4, 4, 4)), spacing, 1.0)


@pytest.mark.parametrize("width", (0.0, -1.0, np.nan, np.inf, True))
def test_coarea_wall_area_rejects_invalid_regularization_width(width):
    with pytest.raises(ValueError, match="width_in_cells"):
        _wall_area_density_coarea_over_mu(
            np.ones((4, 4, 4)), 1.0, 1.0, width_in_cells=width
        )
