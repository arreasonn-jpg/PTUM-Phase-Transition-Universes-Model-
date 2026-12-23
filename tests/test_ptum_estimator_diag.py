"""Adım-4 estimator reconciliation — characterization tests.

These pin the OBSERVED diagnostic behaviour of the two frozen estimators
(no estimator code is under test here — both are imported read-only):
they are regression guards for ptum_stage4_estimator_diag, not scientific
acceptance thresholds (the design's gates are untouched by Adım-4).
"""

from __future__ import annotations

import numpy as np

from ptum_stage4_estimator_diag import (
    BOX,
    both_estimators,
    check_amplitude_invariance,
    orientation_field,
    rel_err,
    row_seed,
    sweep_bimodal_slab,
    sweep_clean_resolution,
    sweep_pure_noise_limit,
)
from ptum_stage4_geometry import synthetic_plane, synthetic_sphere


def test_link_is_exact_on_smooth_axis_plane() -> None:
    n = 48
    field = synthetic_plane(n, box_over_mu=BOX)
    link, _ = both_estimators(field, BOX / n)
    assert rel_err(link, 2.0 / BOX) < 1e-9


def test_link_correction_removes_orientation_factor() -> None:
    """E4: the |grad|2/|grad|1 weight kills the leading L1 overcount —
    every smooth orientation at n=48 stays under0.1% link error."""
    rows = [
        r for r in sweep_clean_resolution()
        if r["n"] == 48 and r["fixture"].startswith("plane")
    ]
    assert rows
    for row in rows:
        assert row["link_rel_err"] < 1e-3, row


def test_both_estimators_agree_with_sphere_truth_on_smooth_field() -> None:
    n = 48
    field = synthetic_sphere(n, 2.0, box_over_mu=BOX)
    truth = 4.0 * np.pi * 4.0 / BOX ** 3
    link, coarea = both_estimators(field, BOX / n)
    assert rel_err(link, truth) < 0.02
    assert rel_err(coarea, truth) < 0.01


def test_pure_noise_ratio_brackets_the_pilot_formation_window() -> None:
    """The texture-dominated limit sits just above the pilot's Formation
    ratios (mean2.97, max3.07) — the mechanism E3 documents."""
    rows = sweep_pure_noise_limit()
    assert len(rows) == 9
    for row in rows:
        assert 3.25 < row["link_over_coarea"] < 3.40, row


def test_bimodal_slab_exposes_declared_validity_domains() -> None:
    """Link is exact on the discontinuous wall; coarea undercounts it
    (its docstring declares it is not a discontinuous-field oracle);
    with bulk noise the two agree."""
    rows = sweep_bimodal_slab()
    clean = [r for r in rows if r["fixture"] == "slab_clean"]
    noisy = [r for r in rows if r["fixture"] == "slab_noise"]
    for row in clean:
        assert row["link_rel_err"] < 1e-3, row
        assert 0.15 < row["coarea_rel_err"] < 0.45, row
    for row in noisy:
        assert 0.9 < row["link_over_coarea"] < 1.15, row


def test_both_estimators_are_amplitude_invariant() -> None:
    result = check_amplitude_invariance()
    assert result["link_abs_delta"] == 0.0
    assert result["coarea_abs_delta"] < 1e-12


def test_orientation_truth_formula_is_exact() -> None:
    m = (3, 2, 1)
    n = 32
    field = orientation_field(m, n, BOX)
    truth = 2.0 * float(np.linalg.norm(m)) / BOX
    link, _ = both_estimators(field, BOX / n)
    assert rel_err(link, truth) < 1e-3
    # the fixture really is the declared wave
    assert field.shape == (n, n, n)


def test_row_seed_is_stable_and_distinct() -> None:
    assert row_seed("noise", "plane_axis", 48, 2.0) == row_seed(
        "noise", "plane_axis", 48, 2.0
    )
    assert row_seed("noise", "plane_axis", 48, 2.0) != row_seed(
        "noise", "plane_axis", 48, 3.0
    )
