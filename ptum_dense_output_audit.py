"""Analytic derivative audits for SciPy solve_ivp dense interpolants.

This module compares the derivative encoded by each solver's local dense
interpolant with the production dimensionless RHS and with a five-point
finite-difference estimate. It is a numerical consistency diagnostic, not an
independent physical validation.
"""

from __future__ import annotations

import numpy as np
import scipy
from scipy.integrate._ivp.rk import Dop853DenseOutput, RkDenseOutput
from scipy.integrate._ivp.radau import RadauDenseOutput
from scipy.integrate._ivp.bdf import BdfDenseOutput


_COMPONENT_NAMES = ("Phi", "Phi_dot", "psi", "psi_dot")
_H_FRACTIONS = (0.10, 0.05, 0.025)
_SAMPLE_FRACTIONS = (0.25, 0.50, 0.75)
_RELATIVE_FLOOR = 1.0e-12


def dense_interpolant_derivative(interpolant, tau):
    """Return dy/dtau from the exact polynomial representation of a SciPy
    dense-output interpolant.

    Supported classes are explicitly enumerated. Unknown implementations fail
    closed instead of silently applying an incompatible polynomial formula.
    """
    tau = float(tau)

    if isinstance(interpolant, Dop853DenseOutput):
        h = float(interpolant.h)
        if not np.isfinite(h) or h == 0.0:
            raise ValueError("Invalid DOP853 dense-output interval width")
        x = (tau - float(interpolant.t_old)) / h
        value = np.zeros_like(interpolant.y_old, dtype=float)
        derivative_x = np.zeros_like(interpolant.y_old, dtype=float)
        for index, coefficient in enumerate(reversed(interpolant.F)):
            value = value + np.asarray(coefficient, dtype=float)
            if index % 2 == 0:
                derivative_x = derivative_x * x + value
                value = value * x
            else:
                derivative_x = derivative_x * (1.0 - x) - value
                value = value * (1.0 - x)
        derivative = derivative_x / h

    elif isinstance(interpolant, RkDenseOutput):
        h = float(interpolant.h)
        if not np.isfinite(h) or h == 0.0:
            raise ValueError("Invalid RK dense-output interval width")
        x = (tau - float(interpolant.t_old)) / h
        powers = np.power(x, np.arange(interpolant.order + 1, dtype=int))
        factors = (np.arange(interpolant.order + 1, dtype=float) + 1.0) * powers
        derivative = np.asarray(interpolant.Q, dtype=float) @ factors

    elif isinstance(interpolant, RadauDenseOutput):
        h = float(interpolant.h)
        if not np.isfinite(h) or h == 0.0:
            raise ValueError("Invalid Radau dense-output interval width")
        x = (tau - float(interpolant.t_old)) / h
        powers = np.power(x, np.arange(interpolant.order + 1, dtype=int))
        factors = (np.arange(interpolant.order + 1, dtype=float) + 1.0) * powers
        derivative = (np.asarray(interpolant.Q, dtype=float) @ factors) / h

    elif isinstance(interpolant, BdfDenseOutput):
        order = int(interpolant.order)
        t_shift = np.asarray(interpolant.t_shift, dtype=float)
        denom = np.asarray(interpolant.denom, dtype=float)
        coefficients = np.asarray(interpolant.D, dtype=float)
        if (
            order < 1
            or t_shift.shape != (order,)
            or denom.shape != (order,)
            or coefficients.ndim != 2
            or coefficients.shape[0] < order + 1
            or np.any(~np.isfinite(denom))
            or np.any(denom == 0.0)
        ):
            raise ValueError("Invalid BDF dense-output polynomial coefficients")

        x = (tau - t_shift) / denom
        product_derivatives = np.zeros(order, dtype=float)
        for k in range(1, order + 1):
            total = 0.0
            for m in range(k):
                term = 1.0 / denom[m]
                for j in range(k):
                    if j != m:
                        term *= x[j]
                total += term
            product_derivatives[k - 1] = total
        derivative = coefficients[1:order + 1].T @ product_derivatives

    else:
        raise TypeError(
            "Unsupported SciPy dense interpolant class: "
            f"{type(interpolant).__module__}.{type(interpolant).__name__}"
        )

    derivative = np.asarray(derivative, dtype=float)
    if derivative.ndim != 1 or not np.all(np.isfinite(derivative)):
        raise FloatingPointError("Dense interpolant derivative is non-finite")
    return derivative



def _stable_rms(values):
    """Overflow-resistant RMS."""
    values = np.asarray(values, dtype=float)

    if values.size == 0:
        return 0.0

    if not np.all(np.isfinite(values)):
        raise FloatingPointError("Non-finite RMS input")

    scale = float(np.max(np.abs(values)))

    if scale == 0.0:
        return 0.0

    return float(scale * np.sqrt(np.mean((values / scale) ** 2)))


def _metrics(residual, lhs, rhs):
    residual = np.asarray(residual, dtype=float)
    lhs = np.asarray(lhs, dtype=float)
    rhs = np.asarray(rhs, dtype=float)

    if residual.size == 0:
        return {"available": False, "sample_count": 0}

    if residual.shape != lhs.shape or residual.shape != rhs.shape:
        raise ValueError("Metric array shapes do not match")

    if not (
        np.all(np.isfinite(residual))
        and np.all(np.isfinite(lhs))
        and np.all(np.isfinite(rhs))
    ):
        raise FloatingPointError("Non-finite dense-output metric input")

    absolute = np.abs(residual)

    symmetric_scale = np.maximum(
        np.maximum(np.abs(lhs), np.abs(rhs)),
        _RELATIVE_FLOOR
    )

    symmetric = absolute / symmetric_scale

    # RHS sifira cok yakinsa goreli hata anlamsiz hale gelir.
    # Bu ornekleri acikca disliyoruz.
    local_magnitude = np.maximum(np.abs(lhs), np.abs(rhs))

    rhs_threshold = np.maximum(
        _RELATIVE_FLOOR,
        64.0 * np.finfo(float).eps * local_magnitude
    )

    rhs_valid = np.abs(rhs) > rhs_threshold
    rhs_relative = absolute[rhs_valid] / np.abs(rhs[rhs_valid])

    return {
        "available": True,
        "sample_count": int(residual.size),

        "absolute_rms": _stable_rms(residual),
        "absolute_max": float(np.max(absolute)),

        "symmetric_normalized_rms": _stable_rms(symmetric),
        "symmetric_normalized_max": float(np.max(symmetric)),

        "rhs_relative_rms": (
            _stable_rms(rhs_relative)
            if rhs_relative.size else None
        ),

        "rhs_relative_max": (
            float(np.max(rhs_relative))
            if rhs_relative.size else None
        ),

        "rhs_relative_valid_count": int(np.count_nonzero(rhs_valid)),
        "rhs_relative_excluded_count": int(
            rhs_valid.size - np.count_nonzero(rhs_valid)
        ),

        "rhs_relative_threshold_min": float(np.min(rhs_threshold)),

        "rhs_relative_threshold_policy": (
            "abs(rhs) > max(_RELATIVE_FLOOR, "
            "64*machine_epsilon*max(abs(lhs),abs(rhs)))"
        ),
    }



def audit_dense_startup_intervals(
    dense, params, rhs_function, first_n_intervals=20
):
    """High-resolution, one-sided audit of the first accepted intervals.

    Each local interpolant is differentiated at both endpoints and at several
    interior fractions. Endpoint derivatives are evaluated from that interval's
    own polynomial, so adjacent intervals are not accidentally mixed by
    OdeSolution's interval-selection convention.
    """
    mesh = np.asarray(getattr(dense, "ts", None), dtype=float)
    interpolants = getattr(dense, "interpolants", None)
    if (
        mesh.ndim != 1 or mesh.size < 2 or interpolants is None
        or len(interpolants) != mesh.size - 1
        or not np.all(np.isfinite(mesh))
        or np.any(np.diff(mesh) <= 0.0)
    ):
        return {"available": False, "reason": "Invalid dense solution structure"}

    count = min(max(0, int(first_n_intervals)), mesh.size - 1)
    fractions = (0.0, 0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 1.0)
    records = []
    endpoint_records = {"left": [], "right": []}
    by_fraction_records = {f"{fraction:.2f}": [] for fraction in fractions}

    for interval_index in range(count):
        left = float(mesh[interval_index])
        right = float(mesh[interval_index + 1])
        width = right - left
        interpolant = interpolants[interval_index]
        order = getattr(interpolant, "order", None)
        try:
            order = int(order) if order is not None else None
        except (TypeError, ValueError, OverflowError):
            order = None

        for fraction in fractions:
            tau = left + fraction * width
            state = np.asarray(interpolant(tau), dtype=float)
            derivative = dense_interpolant_derivative(interpolant, tau)
            rhs = np.asarray(rhs_function(float(tau), state, params), dtype=float)
            if (
                state.shape != (4,) or derivative.shape != (4,) or rhs.shape != (4,)
                or not np.all(np.isfinite(state))
                or not np.all(np.isfinite(derivative))
                or not np.all(np.isfinite(rhs))
            ):
                continue
            residual = derivative - rhs
            record = {
                "interval_index": int(interval_index),
                "tau": float(tau),
                "fraction": float(fraction),
                "width": float(width),
                "order": order,
                "residual": residual,
                "derivative": derivative,
                "rhs": rhs,
            }
            records.append(record)
            by_fraction_records[f"{fraction:.2f}"].append(record)
            if fraction == 0.0:
                endpoint_records["left"].append(record)
            elif fraction == 1.0:
                endpoint_records["right"].append(record)

    def summarize(group):
        result = {}
        for j, name in enumerate(_COMPONENT_NAMES):
            residual = np.asarray([r["residual"][j] for r in group], dtype=float)
            derivative = np.asarray([r["derivative"][j] for r in group], dtype=float)
            rhs = np.asarray([r["rhs"][j] for r in group], dtype=float)
            result[name] = _metrics(residual, derivative, rhs)
        return result

    by_fraction = {
        key: {
            "sample_count": len(group),
            "components": summarize(group),
        }
        for key, group in by_fraction_records.items() if group
    }

    per_interval = []
    for interval_index in range(count):
        group = [r for r in records if r["interval_index"] == interval_index]
        if not group:
            continue
        per_interval.append({
            "interval_index": int(interval_index),
            "order": group[0]["order"],
            "step_width": group[0]["width"],
            "sample_count": len(group),
            "components": summarize(group),
        })

    return {
        "available": bool(records),
        "method": (
            "Direct differentiation of each local interpolant, including "
            "one-sided left/right endpoint evaluations"
        ),
        "requested_first_interval_count": int(first_n_intervals),
        "audited_first_interval_count": int(count),
        "sample_fractions": list(fractions),
        "sample_count": int(len(records)),
        "endpoint_one_sided": {
            side: {
                "sample_count": len(group),
                "components": summarize(group),
            }
            for side, group in endpoint_records.items()
        },
        "by_segment_fraction": by_fraction,
        "per_interval": per_interval,
    }

def audit_dense_solution(row, params, rhs_function, max_segments=4096):
    """Compare analytic dense-polynomial derivatives, five-point FD, and RHS.

    ``rhs_function`` must have the signature ``rhs_function(tau, y, params)``.
    The same accepted intervals and interior sample locations are used for all
    three derivative/residual comparisons.
    """
    dense = row.get("_dense_solution")
    if not callable(dense):
        return {"available": False, "classification": "WARN",
                "reason": "Missing callable _dense_solution"}

    mesh = np.asarray(getattr(dense, "ts", None), dtype=float)
    interpolants = getattr(dense, "interpolants", None)
    if (
        mesh.ndim != 1 or mesh.size < 2
        or not np.all(np.isfinite(mesh))
        or np.any(np.diff(mesh) <= 0.0)
        or interpolants is None
        or len(interpolants) != mesh.size - 1
    ):
        return {"available": False, "classification": "FAIL",
                "reason": "Invalid OdeSolution mesh/interpolant structure"}

    mu = float(params.mu)
    if not np.isfinite(mu) or mu <= 0.0:
        return {"available": False, "classification": "FAIL",
                "reason": "Invalid dimensionless time scale mu"}

    n_intervals = mesh.size - 1
    n_selected = min(n_intervals, int(max_segments))
    if n_selected < 1:
        return {"available": False, "classification": "WARN",
                "reason": "No accepted solver intervals"}
    selected = np.unique(np.linspace(0, n_intervals - 1, n_selected, dtype=int))
    startup_diagnostics = audit_dense_startup_intervals(
        dense, params, rhs_function, first_n_intervals=20
    )

    analytic_data = {name: {"residual": [], "rhs": [], "derivative": []}
                     for name in _COMPONENT_NAMES}
    fd_data = {
        hf: {name: {"residual": [], "rhs": [], "derivative": [],
                    "analytic": [], "difference": []}
             for name in _COMPONENT_NAMES}
        for hf in _H_FRACTIONS
    }

    evaluated_points = 0
    skipped_analytic_samples = 0
    skipped_stencil_evaluations = 0
    class_names = set()
    structural_records = []
    interval_metadata = {}

    try:
        for interval_index in selected:
            left = float(mesh[interval_index])
            right = float(mesh[interval_index + 1])
            width = right - left
            interpolant = interpolants[int(interval_index)]
            class_names.add(type(interpolant).__name__)
            raw_order = getattr(interpolant, "order", None)
            try:
                polynomial_order = int(raw_order) if raw_order is not None else None
            except (TypeError, ValueError, OverflowError):
                polynomial_order = None
            interval_metadata[int(interval_index)] = {
                "width": float(width),
                "order": polynomial_order,
            }
            if not np.isfinite(width) or width <= 0.0:
                skipped_analytic_samples += len(_SAMPLE_FRACTIONS)
                continue

            for fraction in _SAMPLE_FRACTIONS:
                tau = left + fraction * width
                center = np.asarray(interpolant(tau), dtype=float)
                analytic = dense_interpolant_derivative(interpolant, tau)
                rhs = np.asarray(rhs_function(float(tau), center, params), dtype=float)
                if (
                    center.shape != (4,) or analytic.shape != (4,) or rhs.shape != (4,)
                    or not np.all(np.isfinite(center))
                    or not np.all(np.isfinite(analytic))
                    or not np.all(np.isfinite(rhs))
                ):
                    skipped_analytic_samples += 1
                    continue

                for j, name in enumerate(_COMPONENT_NAMES):
                    bucket = analytic_data[name]
                    bucket["residual"].append(float(analytic[j] - rhs[j]))
                    bucket["rhs"].append(float(rhs[j]))
                    bucket["derivative"].append(float(analytic[j]))

                structural_records.append({
                    "interval_index": int(interval_index),
                    "tau": float(tau),
                    "fraction": float(fraction),
                    "width": float(width),
                    "order": polynomial_order,
                    "residual": np.asarray(analytic - rhs, dtype=float),
                    "rhs": np.asarray(rhs, dtype=float),
                    "derivative": np.asarray(analytic, dtype=float),
                })

                for hf in _H_FRACTIONS:
                    h = hf * width
                    if not (left < tau - 2.0*h and tau + 2.0*h < right):
                        skipped_stencil_evaluations += 1
                        continue
                    points = [
                        np.asarray(interpolant(tau - 2.0*h), dtype=float),
                        np.asarray(interpolant(tau - h), dtype=float),
                        np.asarray(interpolant(tau + h), dtype=float),
                        np.asarray(interpolant(tau + 2.0*h), dtype=float),
                    ]
                    if any(p.shape != (4,) or not np.all(np.isfinite(p)) for p in points):
                        skipped_stencil_evaluations += 1
                        continue
                    fd = (points[0] - 8.0*points[1] + 8.0*points[2] - points[3]) / (12.0*h)
                    for j, name in enumerate(_COMPONENT_NAMES):
                        bucket = fd_data[hf][name]
                        bucket["residual"].append(float(fd[j] - rhs[j]))
                        bucket["rhs"].append(float(rhs[j]))
                        bucket["derivative"].append(float(fd[j]))
                        bucket["analytic"].append(float(analytic[j]))
                        bucket["difference"].append(float(fd[j] - analytic[j]))
                evaluated_points += 1
    except Exception as exc:
        return {"available": False, "classification": "WARN",
                "reason": "Analytic dense derivative audit raised an exception",
                "error": repr(exc), "evaluated_sample_count": evaluated_points,
                "skipped_analytic_sample_count": skipped_analytic_samples,
                "skipped_stencil_evaluation_count": skipped_stencil_evaluations,
                "interpolant_classes_seen": sorted(class_names)}

    if evaluated_points == 0:
        return {"available": False, "classification": "WARN",
                "reason": "No valid analytic dense derivative samples",
                "selected_interval_count": int(len(selected)),
                "skipped_analytic_sample_count": int(skipped_analytic_samples),
                "skipped_stencil_evaluation_count": int(skipped_stencil_evaluations)}

    analytic_metrics = {}
    for name in _COMPONENT_NAMES:
        data = analytic_data[name]
        analytic_metrics[name] = _metrics(
            np.asarray(data["residual"]),
            np.asarray(data["derivative"]),
            np.asarray(data["rhs"]),
        )

    def summarize_records(records):
        component_summary = {}
        for component_index, component_name in enumerate(_COMPONENT_NAMES):
            residual_values = np.asarray(
                [record["residual"][component_index] for record in records],
                dtype=float,
            )
            rhs_values = np.asarray(
                [record["rhs"][component_index] for record in records],
                dtype=float,
            )
            derivative_values = np.asarray(
                [record["derivative"][component_index] for record in records],
                dtype=float,
            )
            component_summary[component_name] = _metrics(
                residual_values, derivative_values, rhs_values
            )
        return component_summary

    # Structural grouping keeps the original global metrics intact while
    # exposing whether residuals cluster by BDF order, time, or step size.
    by_order_records = {}
    by_time_records = {index: [] for index in range(10)}
    t_start = float(mesh[0])
    t_span = float(mesh[-1] - mesh[0])
    for record in structural_records:
        order_key = (
            str(record["order"])
            if record["order"] is not None else "not_exposed"
        )
        by_order_records.setdefault(order_key, []).append(record)
        normalized_time = (
            (record["tau"] - t_start) / t_span if t_span > 0.0 else 0.0
        )
        time_bin = min(9, max(0, int(normalized_time * 10.0)))
        by_time_records[time_bin].append(record)

    by_order = {}
    for order_key, records in sorted(
        by_order_records.items(),
        key=lambda item: (item[0] == "not_exposed", item[0]),
    ):
        widths = [interval_metadata[r["interval_index"]]["width"] for r in records]
        by_order[order_key] = {
            "sample_count": int(len(records)),
            "interval_count": int(len({r["interval_index"] for r in records})),
            "step_width_min": float(np.min(widths)),
            "step_width_median": float(np.median(widths)),
            "step_width_max": float(np.max(widths)),
            "components": summarize_records(records),
        }

    by_time = {}
    for time_bin, records in by_time_records.items():
        if not records:
            continue
        by_time[str(time_bin)] = {
            "normalized_time_start": float(time_bin / 10.0),
            "normalized_time_end": float((time_bin + 1) / 10.0),
            "sample_count": int(len(records)),
            "interval_count": int(len({r["interval_index"] for r in records})),
            "components": summarize_records(records),
        }

    sorted_intervals = sorted(
        interval_metadata.items(), key=lambda item: item[1]["width"]
    )
    interval_quantile = {}
    quantile_groups = np.array_split(np.arange(len(sorted_intervals)), 5)
    for quantile_index, positions in enumerate(quantile_groups, start=1):
        if len(positions) == 0:
            continue
        interval_ids = {
            sorted_intervals[int(position)][0] for position in positions
        }
        records = [
            record for record in structural_records
            if record["interval_index"] in interval_ids
        ]
        widths = [interval_metadata[i]["width"] for i in interval_ids]
        interval_quantile[f"Q{quantile_index}"] = {
            "interval_count": int(len(interval_ids)),
            "sample_count": int(len(records)),
            "step_width_min": float(np.min(widths)),
            "step_width_median": float(np.median(widths)),
            "step_width_max": float(np.max(widths)),
            "components": summarize_records(records),
        }

    top_residual_samples = {}
    for component_index, component_name in enumerate(_COMPONENT_NAMES):
        ranked = []
        for record in structural_records:
            residual_value = float(record["residual"][component_index])
            rhs_value = float(record["rhs"][component_index])
            derivative_value = float(record["derivative"][component_index])
            scale = max(abs(rhs_value), abs(derivative_value), _RELATIVE_FLOOR)
            ranked.append({
                "interval_index": record["interval_index"],
                "tau": record["tau"],
                "segment_fraction": record["fraction"],
                "step_width": record["width"],
                "interpolant_order": record["order"],
                "signed_residual": residual_value,
                "absolute_residual": abs(residual_value),
                "symmetric_normalized_residual": abs(residual_value) / scale,
                "rhs": rhs_value,
                "analytic_derivative": derivative_value,
            })
        top_residual_samples[component_name] = sorted(
            ranked,
            key=lambda item: item["symmetric_normalized_residual"],
            reverse=True,
        )[:10]

    structural_diagnostics = {
        "sampling_basis": "same analytic sample points as global analytic metrics",
        "time_bin_count": 10,
        "step_width_quantile_count": 5,
        "interpolant_order_available": any(
            metadata["order"] is not None for metadata in interval_metadata.values()
        ),
        "interpolant_order_distribution": {
            key: value["interval_count"] for key, value in by_order.items()
        },
        "by_interpolant_order": by_order,
        "by_normalized_time_bin": by_time,
        "by_step_width_quantile": interval_quantile,
        "top_symmetric_normalized_residual_samples": top_residual_samples,
    }

    fd_metrics = {}
    fd_analytic_metrics = {}
    for hf in _H_FRACTIONS:
        key = f"{hf:.3f}_segment_width"
        fd_metrics[key] = {}
        fd_analytic_metrics[key] = {}
        for name in _COMPONENT_NAMES:
            data = fd_data[hf][name]
            fd_metrics[key][name] = _metrics(
                np.asarray(data["residual"]),
                np.asarray(data["derivative"]),
                np.asarray(data["rhs"]),
            )
            fd_analytic_metrics[key][name] = _metrics(
                np.asarray(data["difference"]),
                np.asarray(data["derivative"]),
                np.asarray(data["analytic"]),
            )

    return {
        "available": True,
        "classification": "NOT_INDEPENDENT",
        "interpretation": (
            "Analytic derivative of the SciPy dense interpolant compared with "
            "the production dimensionless RHS and five-point finite difference. "
            "This is a numerical consistency audit, not independent physical validation."
        ),
        "thresholds_applied": False,
        "scipy_version": scipy.__version__,
        "interpolant_classes_seen": sorted(class_names),
        "time_variable": "tau=mu*t",
        "state_variables": ["Phi/Phi_c", "Phi_dot/(mu*Phi_c)",
                            "psi/psi_0", "psi_dot/(mu*psi_0)"],
        "accepted_interval_count": int(n_intervals),
        "selected_interval_count": int(len(selected)),
        "evaluated_sample_count": int(evaluated_points),
        "skipped_analytic_sample_count": int(skipped_analytic_samples),
        "skipped_stencil_evaluation_count": int(skipped_stencil_evaluations),
        "sample_fractions_of_segment": list(_SAMPLE_FRACTIONS),
        "analytic_derivative_vs_rhs": analytic_metrics,
        "structural_diagnostics": structural_diagnostics,
        "startup_first_20_intervals": startup_diagnostics,
        "five_point_derivative_vs_rhs_by_stencil": fd_metrics,
        "five_point_vs_analytic_derivative_by_stencil": fd_analytic_metrics,
    }


def dense_energy_derivative_point(
    dense,
    tau: float,
    params,
    state_scales,
    energy_gradient_fn,
    rhs_physical_fn,
) -> dict[str, float]:
    """Evaluate exact physical-time and tau-time energy derivatives from a
    SciPy dense interpolant at ``tau = mu * t``.

    Because the solver integrates ``tau = mu * t`` and scaled state
    ``y_scaled = y_physical / state_scales``, the chain rule requires the
    explicit Jacobian factor ``mu * state_scales``:

        dy_physical / dt = mu * state_scales * (dy_scaled / dtau)
        drho / dt        = grad_y(rho) . (dy_physical / dt) = mu * (drho / dtau)

    Comparing ``drho / dtau`` directly against a physical-time expansion rate
    ``-3 H (rho + p)`` omits ``mu`` and introduces an artificial unit mismatch.
    """
    tau_val = float(tau)
    mu = float(params.mu)
    if not np.isfinite(mu) or mu <= 0.0:
        raise ValueError("Invalid dimensionless time scale mu")
    scales = np.asarray(state_scales, dtype=float)
    if scales.shape != (4,) or not np.all(np.isfinite(scales)) or np.any(scales <= 0.0):
        raise ValueError("Invalid physical state scales")

    mesh = np.asarray(dense.ts, dtype=float)
    interpolants = dense.interpolants
    if tau_val < float(mesh[0]) or tau_val > float(mesh[-1]):
        raise ValueError("Requested tau is outside the dense-output span")
    interval_index = int(np.searchsorted(mesh, tau_val, side="right") - 1)
    interval_index = max(0, min(interval_index, len(interpolants) - 1))
    interpolant = interpolants[interval_index]

    y_scaled = np.asarray(interpolant(tau_val), dtype=float)
    dy_dtau_scaled = dense_interpolant_derivative(interpolant, tau_val)

    y_physical = y_scaled * scales
    dy_dtau_physical = dy_dtau_scaled * scales
    dy_dt_physical = mu * dy_dtau_physical

    grad_rho = np.asarray(energy_gradient_fn(y_physical, params), dtype=float)
    rhs_physical = np.asarray(
        rhs_physical_fn(tau_val / mu, y_physical, params), dtype=float
    )
    if grad_rho.shape != (4,) or rhs_physical.shape != (4,):
        raise ValueError("Energy gradient and physical RHS must have shape (4,)")

    drho_dtau_dense = float(grad_rho @ dy_dtau_physical)
    drho_dt_dense = float(mu * drho_dtau_dense)
    drho_dt_rhs = float(grad_rho @ rhs_physical)
    drho_dtau_rhs = float(drho_dt_rhs / mu)

    denom = max(abs(drho_dt_rhs), abs(drho_dt_dense), _RELATIVE_FLOOR)
    interpolant_defect_rel = abs(drho_dt_dense - drho_dt_rhs) / abs(drho_dt_rhs)
    interpolant_defect_sym = abs(drho_dt_dense - drho_dt_rhs) / (
        abs(drho_dt_dense) + abs(drho_dt_rhs)
    )

    return {
        "interval_index": int(interval_index),
        "tau": tau_val,
        "t_GeV_inv": float(tau_val / mu),
        "mu_GeV": mu,
        "drho_dtau_dense_GeV4": drho_dtau_dense,
        "drho_dt_dense_GeV5": drho_dt_dense,
        "drho_dtau_rhs_GeV4": drho_dtau_rhs,
        "drho_dt_rhs_GeV5": drho_dt_rhs,
        "interpolant_defect_GeV5": float(drho_dt_dense - drho_dt_rhs),
        "interpolant_defect_rhs_relative": float(interpolant_defect_rel),
        "interpolant_defect_symmetric_relative": float(interpolant_defect_sym),
        "scale_GeV5": float(denom),
    }


def sampled_time_normalized_energy_derivative(
    energy: np.ndarray,
    tau: np.ndarray,
    mu: float,
    *,
    stencil_order: int = 2,
) -> dict[str, np.ndarray]:
    """Compute both ``dE/dtau`` and properly converted ``dE/dt = mu * dE/dtau``
    on a uniform ``tau = mu * t`` grid.

    ``stencil_order=2`` uses second-order central differences (FD3, matching
    ``np.gradient(..., edge_order=2)``); ``stencil_order=4`` uses the interior
    five-point fourth-order central stencil (FD5) with second-order boundaries.
    """
    energy_arr = np.asarray(energy, dtype=float)
    tau_arr = np.asarray(tau, dtype=float)
    mu_val = float(mu)
    if (
        energy_arr.ndim != 1
        or tau_arr.ndim != 1
        or energy_arr.shape != tau_arr.shape
        or energy_arr.size < 5
    ):
        raise ValueError("energy and tau must be matching 1D arrays of length >= 5")
    if not np.isfinite(mu_val) or mu_val <= 0.0:
        raise ValueError("mu must be finite and positive")

    dtau_steps = np.diff(tau_arr)
    if np.any(dtau_steps <= 0.0) or not np.all(np.isfinite(dtau_steps)):
        raise ValueError("tau must be strictly increasing and finite")

    if stencil_order == 2:
        dtau_median = float(np.median(dtau_steps))
        span = float(tau_arr[-1] - tau_arr[0])
        if np.max(np.abs(dtau_steps - dtau_median)) <= max(
            1.0e-9 * dtau_median, 64.0 * np.finfo(float).eps * span
        ):
            dtau_uniform = span / float(tau_arr.size - 1)
            dE_dtau = np.gradient(energy_arr, dtau_uniform, edge_order=2)
        else:
            dE_dtau = np.gradient(energy_arr, tau_arr, edge_order=2)
    elif stencil_order == 4:
        dtau_median = float(np.median(dtau_steps))
        span = float(tau_arr[-1] - tau_arr[0])
        tol = max(1.0e-9 * dtau_median, 64.0 * np.finfo(float).eps * span)
        if np.max(np.abs(dtau_steps - dtau_median)) > tol:
            raise ValueError("stencil_order=4 requires a uniform tau grid")
        dtau = span / float(tau_arr.size - 1)
        dE_dtau = np.gradient(energy_arr, dtau, edge_order=2)
        dE_dtau[2:-2] = (
            energy_arr[:-4]
            - 8.0 * energy_arr[1:-3]
            + 8.0 * energy_arr[3:-1]
            - energy_arr[4:]
        ) / (12.0 * dtau)
    else:
        raise ValueError("stencil_order must be 2 or 4")

    dE_dt = mu_val * dE_dtau
    return {
        "tau": tau_arr,
        "t_GeV_inv": tau_arr / mu_val,
        "dE_dtau": dE_dtau,
        "dE_dt": dE_dt,
    }

