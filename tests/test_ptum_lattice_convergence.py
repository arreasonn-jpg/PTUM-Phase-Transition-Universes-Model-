"""Focused regression tests for the memory-bounded classical lattice audit path."""

from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice_convergence import (
    SPATIAL_GRID_SIZES,
    SPATIAL_OUTPUT_POINTS,
    SPATIAL_RECORD_INTERNAL_STEPS,
    _run_case,
)


def test_spatial_ladder_keeps_declared_grid_and_bounded_output_storage():
    assert SPATIAL_GRID_SIZES == (8, 12, 16, 24, 32, 48, 64, 96, 128, 160, 192)
    assert SPATIAL_OUTPUT_POINTS == 5
    assert SPATIAL_RECORD_INTERNAL_STEPS is False


def test_spatial_profile_uses_t_eval_path_without_retaining_dense_history():
    profile = _run_case(
        PTUMParameters(V0=1.0e56),
        grid_size=4,
        box_size_over_mu=8.0,
        phase_seed=None,
        rtol=1.0e-9,
        atol=1.0e-11,
        max_step=0.0025,
        n_output_points=SPATIAL_OUTPUT_POINTS,
        mode_period_over_mu=4.0,
        tau_end=0.0025,
        max_rhs_evaluations=2000,
        record_internal_steps=SPATIAL_RECORD_INTERNAL_STEPS,
    )

    assert profile["record_internal_steps"] is False
    assert profile["accepted_step_count"] is None
    assert profile["max_accepted_step_over_mu"] is None
    assert all(len(history) == SPATIAL_OUTPUT_POINTS for history in profile["_histories"].values())
