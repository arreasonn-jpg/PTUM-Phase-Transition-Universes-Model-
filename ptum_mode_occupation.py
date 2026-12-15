#!/usr/bin/env python3
"""Track the mode occupation through the tachyonic crossing (Gate 5, D1.4).

Step 3 of the Gate 5 lattice programme. Steps 1 and 2 fixed the static side: the
field can be seeded from the quantum vacuum ensemble on a lattice, and
subtraction turns the cutoff-dominated stress into a diagnostic for the quadratic
sector. Neither says *when* the classical-statistical approximation is usable,
which is what D1.4 asks for, because that method rests on ``n_k >> 1``.

This module measures what can be measured and refuses to claim the rest.

What it computes
----------------
On the same background, two integrations of the same linear mode problem:

* the quantum mode functions, per wavenumber, through
  :func:`ptum_waterfall_modes.integrate_waterfall_mode`, and
* the entire lattice mode set at once, with the lattice dispersion
  ``lambda_k = 4 sum_i sin^2(k_i dx/2)/dx^2`` in place of ``k^2``.

Neither is an independent theory: for a free field the equations are diagonal in
momentum. Agreement at low ``k`` confirms that the seeding, the canonical
variables and the Wronskian bookkeeping describe one problem. Disagreement at
high ``k`` measures what the lattice misses of the band, which is the lattice
statement of the ultraviolet problem found in step 1.

Why ``n_k`` is not the summary statistic here
---------------------------------------------
The occupation is the adiabatic one,

    n_k = (|X_dot|^2 + Omega^2 |X|^2) / (2 Omega) - 1/2,
    X = a^{3/2} psi_k,
    Omega^2 = k^2/a^2 + m_eff^2 - 3 Hdot/2 - 9 H^2/4.

It exists only where ``Omega^2 > 0``. In PTUM's waterfall the effective mass
crosses zero *at* the threshold, ``m_eff^2(Phi_c) = 0``, and then goes to
``-50.25 mu^2`` as ``Phi -> 0``, so essentially every mode enters the spinodal
band almost immediately and the adiabatic basis ceases to exist. Measured on
these backgrounds the last defined occupation is below 0.01: the stable phase
produces no particles, and the spinodal phase has no particle basis to count in.

The consequence is stated plainly rather than papered over: ``n_k >> 1`` **cannot
be established on a psi = 0 background**. It has to be evaluated after the field
has relaxed into the new vacuum, against the post-transition adiabatic basis,
which requires a self-consistent psi background. That is the step-4 nonlinear
lattice run, and until it is done the classical-statistical validity condition
is an assumption in this repository, not a result.

What is reported instead
------------------------
The squeezing amplitude ``|X|/|X_0|``, which is well defined throughout, its
logarithmic growth rate, the spinodal band edge ``a sqrt(|m_eff^2|)``, and the
analytic growth exponent ``int sqrt(-Omega^2) dtau`` over the spinodal window.
These are the quantities a post-transition occupation would be built from, and
they are reported with their own explicit caveat that the return to a stable
phase is outside this calculation.
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline

from ptum_vacuum_ensemble import fft_wavenumbers
from ptum_waterfall_modes import integrate_waterfall_mode


def _background_splines(background: dict[str, object]):
    """Return splines of the background and the canonical frequency pieces."""
    tau = np.asarray(background["tau"], dtype=float)
    scale_factor = np.asarray(background["scale_factor"], dtype=float)
    mass_sq = np.asarray(background["effective_mass_sq_over_mu2"], dtype=float)
    if tau.ndim != 1 or tau.size < 3 or np.any(np.diff(tau) <= 0.0):
        raise ValueError("background tau must be a one-dimensional increasing array")
    if scale_factor.shape != tau.shape or mass_sq.shape != tau.shape:
        raise ValueError("background arrays must share a shape")
    if np.any(scale_factor <= 0.0) or not np.all(np.isfinite(scale_factor)):
        raise ValueError("background scale factor must be finite and positive")

    log_a_spline = CubicSpline(tau, np.log(scale_factor), extrapolate=False)
    mass_sq_spline = CubicSpline(tau, mass_sq, extrapolate=False)

    def hubble(time: float) -> float:
        return float(log_a_spline.derivative()(time))

    def hubble_dot(time: float) -> float:
        return float(log_a_spline.derivative(2)(time))

    def canonical_mass_sq(time: float) -> float:
        """Return ``eta - 3 Hdot/2 - 9 H^2/4``: the k-independent part of Omega^2."""
        return (
            float(mass_sq_spline(time))
            - 1.5 * hubble_dot(time)
            - 2.25 * hubble(time) ** 2
        )

    return {
        "tau": tau,
        "log_a_spline": log_a_spline,
        "mass_sq_spline": mass_sq_spline,
        "hubble": hubble,
        "hubble_dot": hubble_dot,
        "canonical_mass_sq": canonical_mass_sq,
    }


def spinodal_band(background: dict[str, object]) -> dict[str, object]:
    """Return the spinodal band edge as a function of time.

    A comoving mode is unstable when ``k^2/a^2 + Omega_mass^2 < 0``, so the edge
    is ``k_c(tau) = a sqrt(-Omega_mass^2)`` wherever that is real. The maximum
    growth rate of the band is ``sqrt(|Omega_mass^2|)``, which is the quantity a
    Floquet or WKB estimate would compare against.
    """
    parts = _background_splines(background)
    tau = parts["tau"]
    log_a = parts["log_a_spline"]
    band_edge = np.zeros_like(tau)
    growth_rate = np.zeros_like(tau)
    for index, time in enumerate(tau):
        mass_term = parts["canonical_mass_sq"](float(time))
        if mass_term < 0.0:
            band_edge[index] = float(np.exp(log_a(float(time)))) * np.sqrt(-mass_term)
            growth_rate[index] = np.sqrt(-mass_term)
    unstable = band_edge > 0.0
    onset = float(tau[np.argmax(unstable)]) if np.any(unstable) else float("nan")
    return {
        "tau": tau,
        "band_edge_over_mu": band_edge,
        "max_growth_rate_over_mu": growth_rate,
        "spinodal_onset_tau": onset,
        "max_band_edge_over_mu": float(np.max(band_edge)),
        "fraction_of_window_spinodal": float(np.mean(unstable)),
        "returns_to_stable_phase": bool(not unstable[-1]),
        "interpretation": (
            "The band edge grows while the fuel field rolls away from Phi_c. "
            "If it never returns to zero by the end of the window the "
            "background ends inside the spinodal phase: no final adiabatic "
            "vacuum exists, and a post-transition occupation number cannot be "
            "defined on this background."
        ),
    }


def _mode_summary(tau, mode_value, mode_rate, frequency_sq) -> dict[str, object]:
    """Return the occupation history and the squeezing amplitude of one mode."""
    values = np.asarray(mode_value, dtype=complex)
    rates = np.asarray(mode_rate, dtype=complex)
    frequency_sq = np.asarray(frequency_sq, dtype=float)
    times = np.asarray(tau, dtype=float)
    if not (values.shape == rates.shape == frequency_sq.shape == times.shape):
        raise ValueError("mode arrays and times must share a shape")

    real = frequency_sq > 0.0
    omega = np.full(times.shape, np.nan)
    occupation = np.full(times.shape, np.nan)
    if np.any(real):
        omega[real] = np.sqrt(frequency_sq[real])
        occupation[real] = (
            np.abs(rates[real]) ** 2 + frequency_sq[real] * np.abs(values[real]) ** 2
        ) / (2.0 * omega[real]) - 0.5

    amplitude = np.abs(values)
    amplitude_growth = float(amplitude[-1] / amplitude[0])
    unstable = frequency_sq < 0.0
    growth_rate = float("nan")
    if np.count_nonzero(unstable) >= 5:
        window = np.log(amplitude[unstable])
        if np.all(np.isfinite(window)):
            growth_rate = float(np.polyfit(times[unstable], window, 1)[0])
    analytic_exponent = (
        float(np.trapezoid(np.sqrt(-frequency_sq[unstable]), times[unstable]))
        if np.any(unstable)
        else 0.0
    )
    defined_indices = np.flatnonzero(real)
    return {
        "n_k": occupation,
        "omega": omega,
        "defined": real,
        "amplitude_growth": amplitude_growth,
        "log_amplitude_growth": float(np.log(amplitude_growth)),
        "measured_growth_rate_over_mu": growth_rate,
        "analytic_growth_exponent": analytic_exponent,
        "spinodal_onset_index": (
            int(np.argmax(unstable)) if np.any(unstable) else -1
        ),
        "last_defined_n_k": (
            float(occupation[defined_indices[-1]]) if defined_indices.size else float("nan")
        ),
        "last_defined_tau": (
            float(times[defined_indices[-1]]) if defined_indices.size else float("nan")
        ),
    }


def occupation_history(
    background: dict[str, object],
    *,
    k_over_mu: tuple[float, ...] | list[float] | np.ndarray,
    output_points: int | None = None,
    **mode_kwargs,
) -> dict[str, object]:
    """Return the occupation history and squeezing of a set of wavenumbers.

    ``output_points`` decimates what is reported; the integration always runs on
    the full background grid, so decimation never changes the solution.
    """
    parts = _background_splines(background)
    tau = parts["tau"]
    stride = 1
    if output_points is not None:
        count = int(output_points)
        if count < 4:
            raise ValueError("output_points must be at least 4")
        stride = max(1, tau.size // count)
    k_values = np.asarray(tuple(k_over_mu), dtype=float)
    if k_values.ndim != 1 or k_values.size == 0:
        raise ValueError("k_over_mu must be a non-empty one-dimensional sequence")
    if not np.all(np.isfinite(k_values)) or np.any(k_values < 0.0):
        raise ValueError("k_over_mu must be finite and non-negative")

    summaries = []
    for k in k_values:
        mode = integrate_waterfall_mode(
            background, k_over_mu=float(k), **mode_kwargs
        )
        summary = _mode_summary(
            mode["t"],
            mode["canonical_mode"],
            mode["canonical_mode_dot"],
            mode["canonical_frequency_sq"],
        )
        summary["wronskian_relative_error"] = float(mode["wronskian_relative_error"])
        summary["wronskian_valid"] = bool(mode["wronskian_valid"])
        summaries.append(summary)

    n_k = np.asarray([item["n_k"] for item in summaries])
    defined = np.asarray([item["defined"] for item in summaries])
    amplitude_growth = np.asarray([item["amplitude_growth"] for item in summaries])
    measured_rates = np.asarray(
        [item["measured_growth_rate_over_mu"] for item in summaries]
    )
    analytic_exponents = np.asarray(
        [item["analytic_growth_exponent"] for item in summaries]
    )
    last_defined = np.asarray([item["last_defined_n_k"] for item in summaries])

    band = spinodal_band(background)
    defined_at_end = np.sum(defined[:, -1])
    established = bool(
        defined_at_end > 0
        and float(np.nanmax(n_k[:, -1])) >= 1.0
    )
    return {
        "tau": tau,
        "output_stride": stride,
        "tau_output": tau[::stride],
        "k_over_mu": k_values,
        "n_k": n_k[:, ::stride],
        "defined": defined[:, ::stride],
        "amplitude_growth": amplitude_growth,
        "log_amplitude_growth": np.log(amplitude_growth),
        "measured_growth_rate_over_mu": measured_rates,
        "analytic_growth_exponent": analytic_exponents,
        "last_defined_n_k": last_defined,
        "last_defined_tau": np.asarray(
            [item["last_defined_tau"] for item in summaries]
        ),
        "wronskian_relative_error": np.asarray(
            [item["wronskian_relative_error"] for item in summaries]
        ),
        "wronskian_valid": bool(
            all(item["wronskian_valid"] for item in summaries)
        ),
        "spinodal_band": band,
        "classicality": {
            "established": established,
            "max_final_defined_n_k": (
                float(np.nanmax(n_k[:, -1])) if defined_at_end else float("nan")
            ),
            "modes_defined_at_end": int(defined_at_end),
            "modes_tracked": int(k_values.size),
            "reason": (
                "The adiabatic occupation is defined only while Omega^2 > 0. "
                "The background ends inside the spinodal phase, so no final "
                "occupation exists here and n_k >> 1 is not demonstrated. It "
                "must be evaluated against the post-transition vacuum after the "
                "field relaxes, which needs a self-consistent psi background."
            ),
        },
        "method": "per_mode_quantum_linear",
        "nonlinear_effects_included": False,
        "backreaction_included": False,
    }


def lattice_occupation_history(
    background: dict[str, object],
    *,
    n_cells: int,
    box_size_over_mu: float,
    output_points: int = 201,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-12,
    wronskian_tolerance: float = 1.0e-6,
) -> dict[str, object]:
    """Evolve the whole lattice mode set through the crossing in one pass.

    Every mode obeys ``X'' = -Omega^2(tau) X`` with the lattice eigenvalue in
    place of ``k^2``. Nothing couples the modes, so this is the same linear
    problem as the per-mode quantum integration; solving it as a vector system is
    what makes a full three-dimensional mode set affordable and lets the
    Wronskian of every mode be checked at once.
    """
    cells = int(n_cells)
    if cells < 4:
        raise ValueError("n_cells must be at least 4")
    box = float(box_size_over_mu)
    if not np.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    count = int(output_points)
    if count < 4:
        raise ValueError("output_points must be at least 4")

    parts = _background_splines(background)
    tau = parts["tau"]
    log_a_spline = parts["log_a_spline"]

    kx, ky, kz, magnitude = fft_wavenumbers((cells, cells, cells), box)
    spacing = box / cells
    eigenvalue = (
        4.0 * np.sin(kx[:, None, None] * spacing / 2.0) ** 2 / spacing**2
        + 4.0 * np.sin(ky[None, :, None] * spacing / 2.0) ** 2 / spacing**2
        + 4.0 * np.sin(kz[None, None, :] * spacing / 2.0) ** 2 / spacing**2
    )
    lambda_flat = eigenvalue.ravel()
    magnitude_flat = magnitude.ravel()

    def frequency_sq(time: float) -> np.ndarray:
        scale = float(np.exp(log_a_spline(time)))
        return lambda_flat / scale**2 + parts["canonical_mass_sq"](time)

    initial_sq = frequency_sq(float(tau[0]))
    if np.any(initial_sq <= 0.0):
        raise ValueError(
            "initial lattice frequencies must be real and positive; "
            f"minimum {float(np.min(initial_sq)):.6g}"
        )
    step = 1.0e-6 * max(1.0, float(tau[-1] - tau[0]))
    derivative_sq = (frequency_sq(float(tau[0]) + step) - initial_sq) / step
    omega0 = np.sqrt(initial_sq)
    omega_dot0 = derivative_sq / (2.0 * omega0)

    size = lambda_flat.size
    mode0 = 1.0 / np.sqrt(2.0 * omega0)
    rate0 = (-1j * omega0 - 0.5 * omega_dot0 / omega0) * mode0
    state0 = np.concatenate([mode0, rate0])

    stride = max(1, tau.size // count)
    output_tau = tau[::stride]
    if not np.isclose(output_tau[-1], tau[-1]):
        output_tau = np.append(output_tau, tau[-1])

    def rhs(time: float, state: np.ndarray) -> np.ndarray:
        return np.concatenate(
            [state[size:], -frequency_sq(time) * state[:size]]
        )

    solution = solve_ivp(
        rhs,
        (float(tau[0]), float(tau[-1])),
        state0,
        t_eval=output_tau,
        method="DOP853",
        rtol=rtol,
        atol=atol,
    )
    if not solution.success:
        raise RuntimeError(f"lattice mode integration failed: {solution.message}")

    values = solution.y[:size]
    rates = solution.y[size:]
    frequency_sq_history = np.asarray([frequency_sq(t) for t in output_tau])
    real = frequency_sq_history > 0.0
    omega_history = np.full(frequency_sq_history.shape, np.nan)
    omega_history[real] = np.sqrt(frequency_sq_history[real])
    n_k_history = np.full(frequency_sq_history.shape, np.nan)
    n_k_history[real] = (
        np.abs(rates.T[real]) ** 2
        + frequency_sq_history[real] * np.abs(values.T[real]) ** 2
    ) / (2.0 * omega_history[real]) - 0.5

    wronskian = values * np.conjugate(rates) - np.conjugate(values) * rates
    reference = float(np.mean(np.abs(wronskian[:, 0])))
    wronskian_defect = float(
        np.max(np.abs(wronskian[:, -1] - wronskian[:, 0])) / reference
    )
    amplitude_growth = np.abs(values[:, -1]) / np.abs(values[:, 0])

    # The zero mode is its own continuum limit: lambda_k/k^2 -> 1 as k -> 0, so
    # the ratio is set to 1 there rather than left as 0/0.
    with np.errstate(invalid="ignore", divide="ignore"):
        dispersion_ratio = np.where(
            magnitude_flat > 0.0, eigenvalue.ravel() / magnitude_flat**2, 1.0
        )
    band = spinodal_band(background)
    resolved_edge = float(np.max(np.abs(magnitude_flat)))
    return {
        "tau_output": output_tau,
        "k_over_mu": magnitude_flat,
        "n_k": n_k_history,
        "defined": real,
        "amplitude_growth": amplitude_growth,
        "amplitude_growth_grid": amplitude_growth.reshape(cells, cells, cells),
        "wronskian_relative_defect": wronskian_defect,
        "wronskian_valid": bool(wronskian_defect <= wronskian_tolerance),
        "discrete_dispersion_ratio": dispersion_ratio,
        "nyquist_over_mu": resolved_edge,
        "band_coverage_fraction": (
            float(np.mean(resolved_edge >= band["band_edge_over_mu"]))
        ),
        "spinodal_band": band,
        "classicality": {
            "established": False,
            "modes_defined_at_end": int(np.sum(real[-1])),
            "reason": (
                "Same limitation as the per-mode calculation: the lattice "
                "background ends inside the spinodal phase, so no final "
                "adiabatic occupation exists. The squeezing amplitude is "
                "reported instead."
            ),
        },
        "method": "full_lattice_mode_set_linear",
        "nonlinear_effects_included": False,
        "backreaction_included": False,
    }


def verify_lattice_against_quantum(
    background: dict[str, object],
    *,
    n_cells: int,
    box_size_over_mu: float,
    mode_stride: int = 7,
    output_points: int = 120,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-12,
    **mode_kwargs,
) -> dict[str, object]:
    """Check that the lattice pass and the per-mode pass solve the same problem.

    Comparing at equal ``|k|`` does not do this: a lattice mode with a given
    ``|k|`` carries the eigenvalue ``lambda_k``, which differs from ``k^2`` by a
    direction-dependent amount, and near the band edge the growth rate is
    exponentially sensitive to that difference. Such a comparison measures the
    dispersion, not the implementation.

    So the check feeds the quantum integrator the *effective* wavenumber
    ``sqrt(lambda_k)``. Then both sides solve the identical equation and any
    difference is bookkeeping or integrator error. Agreement to a tight
    tolerance is what licenses calling the lattice pass a faithful transport of
    the same linear problem; the dispersion question is left to
    :func:`dispersion_sensitivity`, where it belongs.
    """
    lattice = lattice_occupation_history(
        background,
        n_cells=n_cells,
        box_size_over_mu=box_size_over_mu,
        output_points=output_points,
        rtol=rtol,
        atol=atol,
    )
    cells = int(n_cells)
    ratio = np.asarray(lattice["discrete_dispersion_ratio"], dtype=float).reshape(
        cells, cells, cells
    )
    wavenumber = np.asarray(lattice["k_over_mu"], dtype=float).reshape(
        cells, cells, cells
    )
    lattice_growth = np.asarray(lattice["amplitude_growth"], dtype=float).reshape(
        cells, cells, cells
    )

    indices = []
    for axis in range(3):
        for step in range(1, cells // 2, max(1, int(mode_stride))):
            index = [0, 0, 0]
            index[axis] = step
            indices.append(tuple(index))
    # a few off-axis modes so the check is not purely one-dimensional
    indices.extend(
        [
            (1, 1, 0),
            (1, 1, 1),
            (2, 1, 1),
            (2, 2, 1),
        ]
    )
    indices = [index for index in dict.fromkeys(indices) if all(i < cells for i in index)]

    effective = [float(np.sqrt(wavenumber[index] ** 2 * ratio[index]))
                 for index in indices]
    quantum = occupation_history(
        background, k_over_mu=effective, output_points=output_points, **mode_kwargs
    )
    rows = []
    for position, index in enumerate(indices):
        lattice_value = float(lattice_growth[index])
        quantum_value = float(quantum["amplitude_growth"][position])
        rows.append(
            {
                "lattice_index": list(index),
                "k_over_mu": float(wavenumber[index]),
                "effective_wavenumber_over_mu": effective[position],
                "discrete_dispersion_ratio": float(ratio[index]),
                "lattice_amplitude_growth": lattice_value,
                "quantum_amplitude_growth": quantum_value,
                "relative_difference": (
                    abs(lattice_value - quantum_value) / quantum_value
                    if quantum_value > 0.0
                    else float("nan")
                ),
            }
        )
    differences = [
        row["relative_difference"] for row in rows if np.isfinite(row["relative_difference"])
    ]
    return {
        "rows": rows,
        "checked_modes": len(rows),
        "max_relative_difference": float(np.max(differences)) if differences else float("nan"),
        "wronskian_relative_defect": float(lattice["wronskian_relative_defect"]),
        "interpretation": (
            "Both sides solve X'' = -Omega^2 X with the same dispersion and the "
            "same first-order adiabatic initial condition, so this is a "
            "code-to-code check of the linear problem, not a test of the "
            "nonlinear regime."
        ),
    }


def dispersion_sensitivity(
    lattice: dict[str, object],
    *,
    bin_width_over_mu: float = 0.4,
) -> dict[str, object]:
    """Report how much the growth spread at fixed ``|k|`` comes from dispersion.

    Near the band edge the spinodal growth rate ``sqrt(|Omega^2| - lambda_k/a^2)``
    changes quickly with ``lambda_k`` while ``|k|`` barely changes, so modes of
    one wavenumber magnitude can grow by orders of magnitude different amounts.
    That is a property of the finite-difference dispersion, not noise, and it
    bounds how sharply a lattice calculation can resolve a band edge.
    """
    width = float(bin_width_over_mu)
    if not np.isfinite(width) or width <= 0.0:
        raise ValueError("bin_width_over_mu must be finite and positive")
    k_values = np.asarray(lattice["k_over_mu"], dtype=float)
    growth = np.asarray(lattice["amplitude_growth"], dtype=float)
    ratio = np.asarray(lattice["discrete_dispersion_ratio"], dtype=float)
    log_growth = np.log(np.maximum(growth, np.finfo(float).tiny))

    edges = np.arange(0.0, float(np.max(k_values)) + width, width)
    bins = []
    for lower, upper in zip(edges[:-1], edges[1:]):
        inside = (k_values >= lower) & (k_values < upper)
        if not np.any(inside):
            continue
        bins.append(
            {
                "k_band_over_mu": [float(lower), float(upper)],
                "mode_count": int(np.sum(inside)),
                "dispersion_ratio_min": float(np.min(ratio[inside])),
                "dispersion_ratio_max": float(np.max(ratio[inside])),
                "log_growth_min": float(np.min(log_growth[inside])),
                "log_growth_max": float(np.max(log_growth[inside])),
                "log_growth_spread": float(
                    np.max(log_growth[inside]) - np.min(log_growth[inside])
                ),
            }
        )
    return {
        "bins": bins,
        "max_log_growth_spread": (
            float(max(item["log_growth_spread"] for item in bins)) if bins else float("nan")
        ),
        "bin_width_over_mu": width,
        "interpretation": (
            "A spread in log growth within one |k| band means the finite-"
            "difference dispersion, not the physical wavenumber, is deciding "
            "how much those modes are amplified. Bands where the spread is "
            "large cannot be used to quote a mode-by-mode result."
        ),
    }
