from types import SimpleNamespace

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from ptum_dense_output_audit import (
    audit_dense_solution,
    dense_interpolant_derivative,
)


_A = np.array(
    [
        [-0.3, 0.1, 0.0, 0.0],
        [0.0, -1.2, 0.05, 0.0],
        [0.0, 0.0, -0.7, 0.2],
        [0.0, 0.0, 0.0, -2.0],
    ],
    dtype=float,
)
_Y0 = np.array([1.0, 0.8, 0.6, 0.4], dtype=float)


def _rhs(_tau, y):
    return _A @ y


@pytest.mark.parametrize("method", ["DOP853", "Radau", "BDF"])
def test_dense_interpolant_analytic_derivative_matches_local_polynomial_fd(method):
    solution = solve_ivp(
        _rhs,
        (0.0, 2.0),
        _Y0,
        method=method,
        rtol=1.0e-10,
        atol=1.0e-12,
        dense_output=True,
    )
    assert solution.success

    errors = []
    for index, interpolant in enumerate(solution.sol.interpolants):
        left = float(solution.sol.ts[index])
        right = float(solution.sol.ts[index + 1])
        tau = 0.5 * (left + right)
        h = (right - left) * 1.0e-4
        analytic = dense_interpolant_derivative(interpolant, tau)
        values = [
            np.asarray(interpolant(tau - 2.0 * h)),
            np.asarray(interpolant(tau - h)),
            np.asarray(interpolant(tau + h)),
            np.asarray(interpolant(tau + 2.0 * h)),
        ]
        finite_difference = (
            values[0] - 8.0 * values[1] + 8.0 * values[2] - values[3]
        ) / (12.0 * h)
        scale = 1.0 + np.abs(analytic)
        errors.append(float(np.max(np.abs(analytic - finite_difference) / scale)))

    assert errors
    assert max(errors) < 1.0e-5


@pytest.mark.parametrize("method", ["DOP853", "Radau", "BDF"])
def test_dense_output_audit_reports_analytic_rhs_and_fd_comparisons(method):
    solution = solve_ivp(
        _rhs,
        (0.0, 2.0),
        _Y0,
        method=method,
        rtol=1.0e-9,
        atol=1.0e-11,
        dense_output=True,
    )
    result = audit_dense_solution(
        {"_dense_solution": solution.sol},
        SimpleNamespace(mu=1.0),
        lambda tau, y, _params: _rhs(tau, y),
        max_segments=64,
    )

    assert result["available"] is True
    assert result["classification"] == "NOT_INDEPENDENT"
    assert result["thresholds_applied"] is False
    assert result["evaluated_sample_count"] > 0
    assert result["scipy_version"]
    assert len(result["interpolant_classes_seen"]) == 1

    structural = result["structural_diagnostics"]
    assert structural["time_bin_count"] == 10
    assert structural["step_width_quantile_count"] == 5
    assert structural["by_interpolant_order"]
    assert structural["by_normalized_time_bin"]
    assert structural["by_step_width_quantile"]
    assert set(structural["top_symmetric_normalized_residual_samples"]) == {
        "Phi", "Phi_dot", "psi", "psi_dot"
    }

    for component in ("Phi", "Phi_dot", "psi", "psi_dot"):
        analytic = result["analytic_derivative_vs_rhs"][component]
        assert analytic["available"] is True
        assert analytic["symmetric_normalized_rms"] < 1.0e-5

        fine_key = "0.025_segment_width"
        fd_vs_analytic = result[
            "five_point_vs_analytic_derivative_by_stencil"
        ][fine_key][component]
        assert fd_vs_analytic["available"] is True
        assert fd_vs_analytic["symmetric_normalized_rms"] < 1.0e-5


def test_dense_derivative_rejects_unknown_interpolant_class():
    class UnknownInterpolant:
        pass

    with pytest.raises(TypeError, match="Unsupported SciPy dense interpolant"):
        dense_interpolant_derivative(UnknownInterpolant(), 0.5)


def test_bdf_structural_audit_exposes_interpolant_order_distribution():
    solution = solve_ivp(
        _rhs,
        (0.0, 2.0),
        _Y0,
        method="BDF",
        rtol=1.0e-7,
        atol=1.0e-9,
        dense_output=True,
    )
    assert solution.success
    result = audit_dense_solution(
        {"_dense_solution": solution.sol},
        SimpleNamespace(mu=1.0),
        lambda tau, y, _params: _rhs(tau, y),
        max_segments=128,
    )
    assert result["available"] is True
    structural = result["structural_diagnostics"]
    assert structural["interpolant_order_available"] is True
    distribution = structural["interpolant_order_distribution"]
    assert distribution
    assert all(int(order) >= 1 for order in distribution)
    assert sum(distribution.values()) == result["selected_interval_count"]
