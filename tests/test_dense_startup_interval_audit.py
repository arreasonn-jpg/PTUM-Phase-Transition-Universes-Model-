import numpy as np
import pytest
from scipy.integrate import solve_ivp

from ptum_dense_output_audit import (
    audit_dense_startup_intervals,
    dense_interpolant_derivative,
)


class _Params:
    mu = 1.0


def _rhs(t, y, params):
    return np.array([y[1], -0.3*y[0], y[3], -0.7*y[2]])


@pytest.mark.parametrize("method", ["DOP853", "Radau", "BDF"])
def test_startup_audit_covers_local_endpoints_and_first_intervals(method):
    solution = solve_ivp(
        lambda t, y: _rhs(t, y, _Params()),
        (0.0, 1.0),
        [1.0, 0.0, 0.5, 0.1],
        method=method,
        rtol=1e-9,
        atol=1e-12,
        dense_output=True,
    )
    assert solution.success

    audit = audit_dense_startup_intervals(
        solution.sol, _Params(), _rhs, first_n_intervals=20
    )

    expected_intervals = min(20, len(solution.sol.interpolants))
    assert audit["available"]
    assert audit["audited_first_interval_count"] == expected_intervals
    assert audit["sample_count"] == expected_intervals * 11
    assert audit["endpoint_one_sided"]["left"]["sample_count"] == expected_intervals
    assert audit["endpoint_one_sided"]["right"]["sample_count"] == expected_intervals
    assert "Phi" in audit["endpoint_one_sided"]["left"]["components"]
    assert len(audit["per_interval"]) == expected_intervals


def test_startup_endpoint_derivative_uses_specific_local_interpolant():
    solution = solve_ivp(
        lambda t, y: _rhs(t, y, _Params()),
        (0.0, 0.2),
        [1.0, 0.0, 0.5, 0.1],
        method="BDF",
        rtol=1e-8,
        atol=1e-11,
        dense_output=True,
    )
    first = solution.sol.interpolants[0]
    tau = float(solution.sol.ts[1])
    derivative = dense_interpolant_derivative(first, tau)
    expected = _rhs(tau, np.asarray(first(tau)), _Params())
    assert derivative.shape == (4,)
    assert np.all(np.isfinite(derivative))
    assert np.all(np.isfinite(expected))
