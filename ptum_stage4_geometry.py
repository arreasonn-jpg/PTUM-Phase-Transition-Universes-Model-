"""Stage-4 geometric measurement: wall area, discrete curvature, coefficients.

Design (frozen, code-independent definitions):
    reports/PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md

Estimator (frozen):
    n      = grad(psi) / |grad(psi)|          (periodic central differences)
    kappa  = div(n)                           (Laplace/sum convention:
                                               sphere -> 2/R, cylinder -> 1/R)
    <|kappa|>_A = sum(w |kappa|) / sum(w)     (w = the SAME Gaussian coarea
                                               weights the area uses — one
                                               discretization for A and R)
    R_curv = 1 / <|kappa|>_A                  (null + flag when the mean
                                               curvature is below resolution —
                                               a plane is never "infinity")

    xi_geom = H * R_curv      (curvature geometry only)
    C_wall  = A / H           (area density only)

Scientific boundary (binding — see design §5/§6):
    <|kappa|>_A is the network's MEAN ABSOLUTE CURVATURE SCALE. It does not by
    itself establish a dynamical annihilation pressure or an effective
    curvature radius: geometric means and dynamic effective coefficients can
    differ (saddles, mixed-sign curvature, local wall motion). ``xi_eff`` is
    derived only from measured annihilation behaviour and is never written,
    stored, or averaged together with the fields this module returns; the
    registry separation is enforced by tests.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ptum_lattice_waterfall import (
    COAREA_WALL_WIDTH_IN_CELLS,
    _wall_area_density_over_mu,
)

# Declared a-priori thresholds (design §1.8, §2) — never tuned toward data.
SPECTRAL_KPEAK_KMIN_TOL = 1.05
SPECTRAL_XI_OVER_L_MAX = 0.4
CURVATURE_R_OVER_L_MAX = 0.25
KAPPA_NULL_IF_KAPPA_TIMES_DX_LE = 1.0e-6

# Field registry (design §6): what this module owns — and, by exclusion, what
# it must never contain.
STAGE4_GEOMETRY_FIELDS = (
    "area_density_over_mu",
    "area_density_link_over_mu",
    "kappa_abs_area_mean",
    "kappa_signed_area_mean",
    "kappa_rms_area",
    "R_curv_over_mu",
    "xi_geom",
    "C_wall",
)

WINDOW_NAMES = ("W_birth", "W_form", "W_coarse", "W_late")


def _validate_field(field: np.ndarray, dx: float, scale_factor: float) -> np.ndarray:
    values = np.asarray(field, dtype=float)
    if values.ndim != 3 or not np.all(np.isfinite(values)):
        raise ValueError("geometry field must be a finite three-dimensional array")
    if not np.isfinite(dx) or dx <= 0.0:
        raise ValueError("geometry lattice spacing must be finite and positive")
    if not np.isfinite(scale_factor) or scale_factor <= 0.0:
        raise ValueError("geometry scale factor must be finite and positive")
    return values


def _gradients(values: np.ndarray, dx: float) -> tuple[np.ndarray, ...]:
    return tuple(
        (np.roll(values, -1, axis=ax) - np.roll(values, 1, axis=ax)) / (2.0 * dx)
        for ax in range(3)
    )


def coarea_weights(
    values: np.ndarray, dx: float, *, width_in_cells: float = COAREA_WALL_WIDTH_IN_CELLS
) -> np.ndarray:
    """Gaussian coarea density w(x) — identical math to the area estimator.

    sum(w) / (n_cells * scale_factor) equals
    ``_wall_area_density_coarea_over_mu`` (asserted in tests), so the area and
    the curvature average share one discretization by construction.
    """
    width = float(width_in_cells)
    if not np.isfinite(width) or width <= 0.0:
        raise ValueError("coarea width_in_cells must be finite and positive")
    gradients = _gradients(values, dx)
    gradient_norm = np.sqrt(
        gradients[0] ** 2 + gradients[1] ** 2 + gradients[2] ** 2
    )
    # Local field-space width eps(x) = width*dx*|grad psi| enters the scaled
    # field only; the prefactor 1/(sqrt(pi)*width*dx) is global — identical to
    # _wall_area_density_coarea_over_mu (amplitude invariance depends on it).
    local_width = width * dx * gradient_norm
    valid = local_width > 0.0
    weights = np.zeros_like(values)
    scaled = values[valid] / local_width[valid]
    weights[valid] = np.exp(-(scaled ** 2)) / (np.sqrt(np.pi) * width * dx)
    return weights


def curvature_kappa(values: np.ndarray, dx: float) -> np.ndarray:
    """kappa = div(n), n = grad psi / |grad psi| (0 where |grad psi| = 0)."""
    gradients = _gradients(values, dx)
    gradient_norm = np.sqrt(
        gradients[0] ** 2 + gradients[1] ** 2 + gradients[2] ** 2
    )
    valid = gradient_norm > 0.0
    safe_norm = np.where(valid, gradient_norm, 1.0)
    normals = [np.where(valid, g / safe_norm, 0.0) for g in gradients]
    return sum(
        (np.roll(normals[ax], -1, axis=ax) - np.roll(normals[ax], 1, axis=ax))
        / (2.0 * dx)
        for ax in range(3)
    )


def spectral_box_lock_flag(
    k_peak_over_mu: float | None,
    k_min_over_mu: float | None,
    xi_spec_over_mu: float | None,
    box_over_mu: float,
) -> bool:
    """Design §1.8: the spectral scale sits on the fundamental shell or the
    box comparable to the measured scale — box-lock, never scaling."""
    if (
        k_peak_over_mu is not None
        and k_min_over_mu is not None
        and k_min_over_mu > 0.0
        and k_peak_over_mu <= SPECTRAL_KPEAK_KMIN_TOL * k_min_over_mu
    ):
        return True
    if (
        xi_spec_over_mu is not None
        and box_over_mu > 0.0
        and xi_spec_over_mu > SPECTRAL_XI_OVER_L_MAX * box_over_mu
    ):
        return True
    return False


def geometry_snapshot(
    field: np.ndarray,
    *,
    dx: float,
    scale_factor: float,
    box_over_mu: float,
    H_over_mu: float | None,
    k_peak_over_mu: float | None = None,
    k_min_over_mu: float | None = None,
    xi_spec_over_mu: float | None = None,
    width_in_cells: float = COAREA_WALL_WIDTH_IN_CELLS,
) -> dict[str, Any]:
    """One-snapshot geometric record (design §1/§2).

    Null policy: a snapshot with no zero level set is ``single_phase``; a
    level set whose mean absolute curvature is below the declared numerical
    floor (a plane) is ``curvature_below_resolution`` — ``R_curv``,
    ``xi_geom`` are null in both cases, never infinite.
    """
    values = _validate_field(field, dx, scale_factor)
    box = float(box_over_mu)
    if not np.isfinite(box) or box <= 0.0:
        raise ValueError("box_over_mu must be finite and positive")

    has_negative = bool(np.any(values < 0.0))
    has_nonnegative = bool(np.any(values >= 0.0))
    single_phase = not (has_negative and has_nonnegative)

    out: dict[str, Any] = {
        "single_phase": single_phase,
        "curvature_below_resolution": False,
        "no_hubble": False,
        "box_locked_curvature": False,
        "box_locked_spectral": spectral_box_lock_flag(
            k_peak_over_mu, k_min_over_mu, xi_spec_over_mu, box
        ),
        "area_density_over_mu": 0.0,
        "area_density_link_over_mu": 0.0,
        "kappa_abs_area_mean": None,
        "kappa_signed_area_mean": None,
        "kappa_rms_area": None,
        "R_curv_over_mu": None,
        "xi_geom": None,
        "C_wall": None,
    }

    if single_phase:
        return out

    weights = coarea_weights(values, dx, width_in_cells=width_in_cells)
    weight_sum = float(np.sum(weights))
    if weight_sum <= 0.0:
        out["single_phase"] = True
        return out

    out["area_density_over_mu"] = float(np.sum(weights) / (values.size * scale_factor))
    out["area_density_link_over_mu"] = float(
        _wall_area_density_over_mu(values, dx, scale_factor)
    )

    kappa = curvature_kappa(values, dx)
    kappa_abs_mean = float(np.sum(weights * np.abs(kappa)) / weight_sum)
    out["kappa_abs_area_mean"] = kappa_abs_mean
    out["kappa_signed_area_mean"] = float(np.sum(weights * kappa) / weight_sum)
    out["kappa_rms_area"] = float(
        np.sqrt(np.sum(weights * kappa ** 2) / weight_sum)
    )

    if kappa_abs_mean * dx <= KAPPA_NULL_IF_KAPPA_TIMES_DX_LE:
        out["curvature_below_resolution"] = True
    else:
        out["R_curv_over_mu"] = 1.0 / kappa_abs_mean
        out["box_locked_curvature"] = (
            out["R_curv_over_mu"] > CURVATURE_R_OVER_L_MAX * box
        )

    hubble = None if H_over_mu is None else float(H_over_mu)
    if hubble is None or not np.isfinite(hubble) or hubble <= 0.0:
        out["no_hubble"] = True
    else:
        out["C_wall"] = out["area_density_over_mu"] / hubble
        if out["R_curv_over_mu"] is not None:
            out["xi_geom"] = hubble * out["R_curv_over_mu"]

    return out


def synthetic_plane(n: int, *, box_over_mu: float = 8.0, oblique: bool = False) -> np.ndarray:
    """Periodic synthetic plane (T1 fixture, single source for tests+evidence).

    psi = sin(2*pi*phase/L): the zero set is flat (two walls per box — a
    periodic scalar field must alternate normal signs), gradient direction is
    constant along each wall so the exact curvature is zero.
    """
    box = float(box_over_mu)
    coordinate = np.arange(n, dtype=float) * box / n
    if oblique:
        xx, yy, zz = np.meshgrid(coordinate, coordinate, coordinate, indexing="ij")
        phase = xx + yy + zz
    else:
        phase = np.broadcast_to(coordinate[:, None, None], (n, n, n))
    return np.sin(2.0 * np.pi * phase / box)


def synthetic_sphere(n: int, radius: float, *, box_over_mu: float = 8.0) -> np.ndarray:
    """Cell-centred sphere psi = |x - c| - R (T2/T4 fixtures)."""
    box = float(box_over_mu)
    dx = box / n
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx - box / 2.0
    xx, yy, zz = np.meshgrid(coordinate, coordinate, coordinate, indexing="ij")
    return np.sqrt(xx ** 2 + yy ** 2 + zz ** 2) - float(radius)


def synthetic_cylinder(n: int, radius: float, *, box_over_mu: float = 8.0) -> np.ndarray:
    """Cell-centred cylinder along x, psi = sqrt(y^2+z^2) - R (T3/T7 fixtures)."""
    box = float(box_over_mu)
    dx = box / n
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx - box / 2.0
    yy, zz = np.meshgrid(coordinate, coordinate, indexing="ij")
    radial = np.sqrt(yy ** 2 + zz ** 2) - float(radius)
    return np.broadcast_to(radial, (n, n, n)).copy()


def window_mask(
    tau: np.ndarray,
    name: str,
    *,
    tau_c: float | None = None,
    tau_form: float | None = None,
    output_step: float = 0.25,
) -> np.ndarray:
    """Design §1.7 windows on a tau grid. W_coarse is all-False when the
    declared guard tau_form + 8 <= 16 fails (window unavailable, not silent)."""
    if name not in WINDOW_NAMES:
        raise ValueError(f"unknown window {name!r}; expected one of {WINDOW_NAMES}")
    times = np.asarray(tau, dtype=float)
    if name == "W_birth":
        if tau_c is None:
            raise ValueError("W_birth requires tau_c")
        lo = float(tau_c) + 0.5 * float(output_step)
        hi = float(tau_c) + 2.25
    elif name == "W_form":
        if tau_form is None:
            raise ValueError("W_form requires tau_form")
        lo, hi = float(tau_form), float(tau_form) + 2.0
    elif name == "W_coarse":
        if tau_form is None:
            raise ValueError("W_coarse requires tau_form")
        if float(tau_form) + 8.0 > 16.0:
            return np.zeros(times.shape, dtype=bool)
        lo, hi = float(tau_form) + 4.0, float(tau_form) + 8.0
    else:  # W_late
        lo, hi = 16.0, 20.0
    return (times >= lo) & (times <= hi)
