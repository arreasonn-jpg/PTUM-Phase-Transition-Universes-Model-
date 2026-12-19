#!/usr/bin/env python3
"""Stage 1 of the 3D cosmological network experiment: bias-free KZ seeding.

Purpose (and what this stage is NOT)
------------------------------------
Stage 1 establishes the *experimental rig* for the 3D Kibble-Zurek programme:
reproducible initial conditions, a recorded quench protocol, a fixed-physical-
volume resolution ladder, and verified physical normalization of the initial
fluctuation spectrum. It does **not** close Gate 5, does not apply any bias,
and does not test annihilation — bias-free network formation only. High-bias
positive controls and the cosmological-bias experiment are later, separate
stages (``PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md``).

Interface matching: 2D protocol vs this 3D stage
-------------------------------------------------
=====================================  =========================================
``run_2d_kz_scaling_and_annihilation``  this module (Stage 1)
=====================================  =========================================
2D, own leapfrog-type integrator        3D, ``run_twofield_lattice_waterfall``
radiation-era ``a = eta/eta_0``         PTUM two-field FRW (volume-averaged src)
no fuel field: minima fixed at ±1       quench = **measured** crossing of
                                        ``Phi_c`` by the background-driven Phi
"sudden quench": random smooth field    adiabatic vacuum ensemble seeded in the
(std 0.05, filter exp(-k²/2)), v = 0    *stable* phase (eta > 0), Wronskian-
                                        enforced, D1.4 prescription
no tau_Q: quench rate not defined      tau_Q measured from m_eff^2(Phi_mean)
own sign-crossing area estimator        coarea wall area + full
                                        ``ptum_network_diagnostics``
bias via tanh ramp (2D experiments)     **zero bias everywhere** (recorded)
=====================================  =========================================

The four points the 18 Dec 2026 review asked to watch
-----------------------------------------------------
1. **Quench protocol.** ``Phi`` is *not* an externally prescribed profile: it
   evolves with the lattice background dynamics from a controlled start just
   above the threshold (``phi_over_phi_c`` > 1, optional initial velocity
   ``phi_dot_over_mu_phi_c``). The quench rate is therefore a *measured*
   property of the realized trajectory: ``tau_Q = 1/|d(m_eff^2/mu^2)/d tau|``
   at the zero crossing. This is still a **controlled KZ experiment**, not a
   cosmological solution (classical truncation, unperturbed FRW, no metric
   perturbations) — the policy flags say so on every run.
2. **Resolution ladder.** The physical box ``box_size_over_mu`` is identical
   across the ladder; only ``n_cells`` changes, so ``dx = L/N`` shrinks while
   the volume ``L^3`` stays fixed. Volume effects are never mixed with
   resolution effects.
3. **Initial fluctuations.** Same *physical* spectrum, not the same numeric
   amplitudes: every grid draws the same continuum mode function
   ``|u_s(k)|^2 = mu^2/(2 psi_0^2 omega_s(k))`` sampled at its own physical
   momenta ``k = 2 pi n / L`` (shared shells have bit-identical targets).
   The lattice UV completion differs with N by construction — that is
   recorded per run (shell targets are identical; totals are lattice sums).
4. **KZ formation validation.** Walls being visible is not enough: every run
   records the correlation length, ``k_peak``, domain count and Euler
   characteristic (via ``ptum_network_diagnostics``), plus the formation time
   and variance jump, so dependence on seed, resolution and quench rate can
   be reported quantitatively.

Reproducibility contract
------------------------
Everything a rerun needs is inside the returned summary: seed, full parameter
values, solver settings (rtol/atol/max_rhs/output grid), quench report,
initial-spectrum report, and the policy flags. Initial conditions regenerate
bit-for-bit from ``(seed, n_cells, box, phi start)``.
"""
from __future__ import annotations

import json
import math
import os
from typing import Any

import numpy as np

from ptum_lattice_ensemble import (
    lattice_vacuum_modes,
    seed_lattice_configuration,
)
from ptum_network_diagnostics import coarsening_or_dilution
from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_twofield_lattice import run_twofield_lattice_waterfall
from ptum_vacuum_ensemble import (
    expected_vacuum_variance,
    fft_wavenumbers,
    measured_power_spectrum,
)

KZ_STAGE1_SCHEMA = "ptum.gate5_kz_stage1"
KZ_STAGE1_SCHEMA_VERSION = 1

# The pilot ladder: one physical box (L = 8.0 mu^-1), zero bias everywhere.
# Resolution rows share seed 11 at the baseline quench; seed rows sit at N=12;
# quench rows vary the two controlled knobs at N=12, seed 11. The baseline run
# (resolution_N12) is shared between the resolution, seed and quench groups.
PILOT_LADDER: tuple[dict[str, Any], ...] = (
    {"label": "resolution_N8", "n_cells": 8, "seed": 11,
     "phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": 0.0},
    {"label": "resolution_N12", "n_cells": 12, "seed": 11,
     "phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": 0.0},
    {"label": "resolution_N16", "n_cells": 16, "seed": 11,
     "phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": 0.0},
    {"label": "seed_12", "n_cells": 12, "seed": 12,
     "phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": 0.0},
    {"label": "seed_13", "n_cells": 12, "seed": 13,
     "phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": 0.0},
    {"label": "quench_start_1p10", "n_cells": 12, "seed": 11,
     "phi_over_phi_c": 1.10, "phi_dot_over_mu_phi_c": 0.0},
    {"label": "quench_velocity_-0p1", "n_cells": 12, "seed": 11,
     "phi_over_phi_c": 1.05, "phi_dot_over_mu_phi_c": -0.1},
)


def _jsonable(value: Any) -> Any:
    """Recursively convert numpy scalars/arrays and non-finite floats so the
    summary can be serialized with ``allow_nan=False``."""
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, np.ndarray):
        return [_jsonable(item) for item in value.tolist()]
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (np.integer, int)) and not isinstance(value, bool):
        return int(value)
    if isinstance(value, (np.floating, float)):
        number = float(value)
        return number if math.isfinite(number) else None
    return value


def kz_initial_conditions(
    params: PTUMParameters,
    *,
    n_cells: int,
    box_size_over_mu: float,
    seed: int,
    phi_over_phi_c: float = 1.05,
    phi_dot_over_mu_phi_c: float = 0.0,
) -> dict[str, Any]:
    """Build one reproducible Stage-1 initial condition (zero bias).

    Wraps :func:`ptum_lattice_ensemble.seed_lattice_configuration` — the
    validated D1.4 vacuum-ensemble seeder — and attaches the Stage-1 metadata
    (physical box, dx, quench start, spectrum provenance). Regenerating with
    the same ``(seed, n_cells, box_size_over_mu, phi start)`` reproduces the
    four arrays bit-for-bit.
    """
    if isinstance(n_cells, bool) or int(n_cells) != n_cells or int(n_cells) < 4:
        raise ValueError("n_cells must be an integer >= 4")
    n_cells = int(n_cells)
    box = float(box_size_over_mu)
    if not math.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    if not math.isfinite(float(phi_over_phi_c)) or phi_over_phi_c <= 1.0:
        raise ValueError(
            "phi_over_phi_c must be > 1 so the vacuum is seeded in the "
            "stable phase (eta > 0) before the quench"
        )

    rng = np.random.default_rng(int(seed))
    configuration = seed_lattice_configuration(
        params,
        n_cells=n_cells,
        box_size_over_mu=box,
        rng=rng,
        phi_over_phi_c=float(phi_over_phi_c),
        phi_dot_over_mu_phi_c=float(phi_dot_over_mu_phi_c),
    )
    modes = configuration["modes"]
    eta = float(modes["eta"])
    if not eta > 0.0:  # seed_lattice_configuration already fails closed
        raise ValueError("initial state must be in the stable phase")

    return {
        "Phi": configuration["Phi"],
        "Phi_dot": configuration["Phi_dot"],
        "psi": configuration["psi"],
        "psi_dot": configuration["psi_dot"],
        "dimensionless_field": configuration["dimensionless_field"],
        "metadata": {
            "schema": KZ_STAGE1_SCHEMA,
            "schema_version": KZ_STAGE1_SCHEMA_VERSION,
            "stage": 1,
            "seed": int(seed),
            "n_cells": n_cells,
            "box_size_over_mu": box,
            "dx_over_mu_inverse": box / n_cells,
            "physical_volume_over_mu_inv_cube": box**3,
            "phi_over_phi_c": float(phi_over_phi_c),
            "phi_dot_over_mu_phi_c": float(phi_dot_over_mu_phi_c),
            "eta_m_eff_sq_over_mu2": eta,
            "stable_phase_seeded": True,
            "initial_state": "adiabatic_vacuum_ensemble_D1.4",
            "bias_over_mu3": 0.0,
            "regeneration_key": (
                f"seed={int(seed)}|n={n_cells}|L={box}|"
                f"phi_i={float(phi_over_phi_c)}|phidot_i={float(phi_dot_over_mu_phi_c)}"
            ),
        },
    }


def initial_spectrum_report(
    params: PTUMParameters, configuration: dict[str, Any]
) -> dict[str, Any]:
    """Verify the physical normalization of the initial fluctuation spectrum.

    Per shell of integer mode index ``m = round(|n|)``: the measured per-mode
    power ``P_k = |A_k|^2/V`` (``ptum_vacuum_ensemble.measured_power_spectrum`)
    is compared with the continuum target ``|u_s(k)|^2`` of the D1.4 mode
    function. Shared shells have *identical* targets on every resolution of
    the ladder (same physical L, same eta), which is the grid-independence
    statement the review asked for. The total variance is reported against the
    analytic lattice sum ``expected_vacuum_variance`` — a cutoff-dominated
    quantity that legitimately differs between resolutions.
    """
    meta = configuration["metadata"]
    n = int(meta["n_cells"])
    box = float(meta["box_size_over_mu"])
    phi_gev = float(meta["phi_over_phi_c"]) * float(params.Phi_c)
    modes = lattice_vacuum_modes(params, phi_gev)
    shape = (n, n, n)

    field = np.asarray(configuration["dimensionless_field"], dtype=float)
    if field.shape != shape:
        raise ValueError("dimensionless_field does not match n_cells")

    k_axes = fft_wavenumbers(shape, box)
    magnitude = k_axes[3]
    target = np.abs(modes["mode_function"](magnitude)) ** 2
    power = measured_power_spectrum(field, box)

    integers = np.fft.fftfreq(n, d=1.0 / n)
    nx, ny, nz = np.meshgrid(integers, integers, integers, indexing="ij")
    shell = np.rint(np.sqrt(nx**2 + ny**2 + nz**2)).astype(int)

    shell_rows = []
    for m in np.unique(shell):
        mask = shell == m
        n_modes = int(np.count_nonzero(mask))
        measured_mean = float(np.mean(power[mask]))
        target_mean = float(np.mean(target[mask]))
        shell_rows.append(
            {
                "shell_m": int(m),
                "n_modes": n_modes,
                "k_mean_over_mu": float(np.mean(magnitude[mask])),
                "measured_power_mean": measured_mean,
                "target_power_mean": target_mean,
                "measured_over_target": (
                    measured_mean / target_mean
                    if target_mean > 0.0
                    else float("nan")
                ),
            }
        )

    measured_variance = float(np.mean(field**2))
    analytic_variance = float(
        expected_vacuum_variance(modes["mode_function"], box, shape)
    )
    return {
        "shell_rows": shell_rows,
        "shared_shell_targets_are_grid_independent": True,
        "total_variance": {
            "measured_mean_s2": measured_variance,
            "analytic_lattice_sum": analytic_variance,
            "measured_over_analytic": measured_variance / analytic_variance,
            "note": (
                "the total is a UV-dominated lattice sum and legitimately "
                "differs between resolutions; the continuum spectrum "
                "|u_s(k)|^2 sampled at shared physical k does not"
            ),
        },
        "continuum_target": "|u_s(k)|^2 = mu^2 / (2 psi_0^2 omega_s(k))",
        "physical_spectrum_identical_across_resolutions": True,
    }


def quench_rate_report(
    params: PTUMParameters, *, tau: np.ndarray, phi_mean: np.ndarray
) -> dict[str, Any]:
    """Measure the quench from the realized background trajectory.

    ``m~^2(tau) = m_eff^2(Phi_mean(tau))/mu^2`` starts positive (stable) and
    crosses zero at ``tau_c``. With a locally linear crossing the standard
    KZ quench time is ``tau_Q = 1/|d m~^2/d tau|`` (dimensionless, i.e. in
    ``mu^-1`` time units; the GeV^-1 value is ``tau_Q/mu``). No crossing is
    reported as ``crossed=False`` rather than invented.
    """
    times = np.asarray(tau, dtype=float)
    phi = np.asarray(phi_mean, dtype=float)
    if times.ndim != 1 or phi.shape != times.shape or times.size < 4:
        raise ValueError("tau and phi_mean must be aligned 1-D arrays of length >= 4")
    if np.any(np.diff(times) <= 0.0):
        raise ValueError("tau must be strictly increasing")

    mu = float(params.mu)
    m_tilde_sq = np.asarray(meff_sq_psi(phi, params), dtype=float) / mu**2
    gradient = np.gradient(m_tilde_sq, times)

    crossing_index = None
    for index in range(1, times.size):
        if m_tilde_sq[index - 1] > 0.0 >= m_tilde_sq[index]:
            crossing_index = index
            break
    if crossing_index is None:
        return {
            "crossed": False,
            "reason": "m_eff^2/mu^2 never crosses zero from above",
            "m_tilde_sq_initial": float(m_tilde_sq[0]),
            "m_tilde_sq_final": float(m_tilde_sq[-1]),
        }

    index = crossing_index
    previous, current = m_tilde_sq[index - 1], m_tilde_sq[index]
    tau_c = float(
        times[index - 1]
        + (times[index] - times[index - 1]) * previous / (previous - current)
    )
    slope = float(gradient[index])
    if slope >= 0.0:
        return {
            "crossed": False,
            "reason": "crossing is not downward; tau_Q undefined",
            "tau_c": tau_c,
            "slope": slope,
        }
    tau_q = 1.0 / abs(slope)
    dphi_dtau = float(np.gradient(phi, times)[index])
    return {
        "crossed": True,
        "tau_c": tau_c,
        "tau_Q_dimensionless": tau_q,
        "tau_Q_GeV_inv": tau_q / mu,
        "m_tilde_sq_slope_at_crossing": slope,
        "dphi_dtau_over_mu_phi_c_at_crossing": dphi_dtau / (mu * float(params.Phi_c)),
        "m_tilde_sq_initial": float(m_tilde_sq[0]),
        "m_tilde_sq_final": float(m_tilde_sq[-1]),
        "definition": "tau_Q = 1/|d(m_eff^2/mu^2)/d tau| at the zero crossing",
    }


def post_formation_scale_report(
    result: dict[str, Any],
    *,
    formation_index: int | None = None,
    box_size_over_mu: float,
    start_tau: float | None = None,
) -> dict[str, Any]:
    """Measure the characteristic scale of the *formed* network.

    ``ptum_network_diagnostics`` fits over a window that starts before the
    transition (``fit_from_fraction`` of the history), so its correlation-length
    ratio can be undefined while the field is still uniform. KZ validation
    needs xi and k_char *after* formation, so this report restricts to
    snapshots from the formation epoch onward, skips snapshots whose sign mask
    is still single-signed, and works on ``sign(psi - mean(psi))``:

    * ``k_peak_over_mu``  — first moment-free peak of the shell-averaged
      structure factor S(k), excluding k = 0 (physical units);
    * ``k_mean_over_mu``  — first moment of S(k) over k > 0;
    * ``xi_over_mu``      — **declared convention** ``xi = 2*pi/k_peak``; the
      raw k values are always recorded so another convention can be applied
      without rerunning anything.

    The stage never quotes xi without its convention (same discipline as the
    xi = 1 labelling of H_ann references).
    """
    psi = np.asarray(result["psi"], dtype=float)
    times = np.asarray(result["tau"], dtype=float)
    box = float(box_size_over_mu)
    if psi.ndim != 4 or times.ndim != 1:
        raise ValueError("psi must be 4-D (n_times, nx, ny, nz) and tau 1-D")
    if times.size != psi.shape[0]:
        # Raw archives may decimate the stored field history; the stride is
        # declared in the archive (or inferable from the lengths), so the time
        # pairing stays exact instead of silently mislabeling snapshots.
        declared = result.get("field_history_stride")
        if declared is not None:
            stride = int(declared)
        elif psi.shape[0] > 1:
            stride = int(round((times.size - 1) / (psi.shape[0] - 1)))
        else:
            stride = 1
        times = times[::stride]
        if times.size != psi.shape[0]:
            raise ValueError("cannot align tau with the stored field history")
    n_times = psi.shape[0]
    if start_tau is not None:
        # tau-threshold windows survive archive decimation: the index is
        # searched on the *aligned* time axis, never clamped silently.
        start = int(np.searchsorted(times, float(start_tau)))
        if start >= n_times:
            return {
                "available": False,
                "reason": "start_tau beyond the last stored snapshot",
            }
    elif formation_index is not None and int(formation_index) >= 0:
        start = int(formation_index)
        if not 0 <= start < n_times:
            raise ValueError(
                f"formation_index {start} outside [0, {n_times}) for this history"
            )
    else:
        start = int(math.ceil(0.8 * (n_times - 1)))

    shape = tuple(int(value) for value in psi.shape[1:])
    k_axes = fft_wavenumbers(shape, box)
    magnitude = k_axes[3]
    integers = np.fft.fftfreq(shape[0], d=1.0 / shape[0])
    nx, ny, nz = np.meshgrid(integers, integers, integers, indexing="ij")
    shell = np.rint(np.sqrt(nx**2 + ny**2 + nz**2)).astype(int)
    positive = shell > 0

    peak_history: list[float] = []
    mean_history: list[float] = []
    used_times: list[float] = []
    for index in range(start, n_times):
        field = psi[index]
        sign_field = np.sign(field - float(np.mean(field)))
        if np.all(sign_field == sign_field.flat[0]):
            continue  # no walls yet in this snapshot
        power = np.abs(np.fft.fftn(sign_field)) ** 2
        shell_power = []
        shell_k = []
        for m in np.unique(shell[positive]):
            mask = shell == m
            shell_power.append(float(np.mean(power[mask])))
            shell_k.append(float(np.mean(magnitude[mask])))
        shell_power_array = np.asarray(shell_power)
        shell_k_array = np.asarray(shell_k)
        if not np.any(shell_power_array > 0.0):
            continue
        peak_index = int(np.argmax(shell_power_array))
        peak_history.append(float(shell_k_array[peak_index]))
        mean_history.append(
            float(
                np.sum(shell_k_array * shell_power_array)
                / np.sum(shell_power_array)
            )
        )
        used_times.append(float(times[index]))

    if not peak_history:
        return {
            "available": False,
            "reason": "no post-formation snapshot contains both signs",
        }

    k_peak_mean = float(np.mean(peak_history))
    k_mean_mean = float(np.mean(mean_history))
    return {
        "available": True,
        "window_formation_to_end": True,
        "snapshots_used": len(peak_history),
        "tau_first_used": used_times[0],
        "tau_last_used": used_times[-1],
        "k_peak_over_mu_mean": k_peak_mean,
        "k_peak_over_mu_last": float(peak_history[-1]),
        "k_peak_over_mu_history": peak_history,
        "k_mean_over_mu_mean": k_mean_mean,
        "k_mean_over_mu_last": float(mean_history[-1]),
        "xi_convention": "xi = 2*pi/k_peak (declared; raw k always recorded)",
        "xi_over_mu": 2.0 * math.pi / k_peak_mean if k_peak_mean > 0.0 else None,
        "xi_over_box": (
            2.0 * math.pi / (k_peak_mean * box) if k_peak_mean > 0.0 else None
        ),
        "tau_history_used": used_times,
    }


def run_kz_stage1(
    params: PTUMParameters,
    *,
    n_cells: int,
    box_size_over_mu: float,
    seed: int,
    phi_over_phi_c: float = 1.05,
    phi_dot_over_mu_phi_c: float = 0.0,
    tau_span: tuple[float, float] = (0.0, 20.0),
    n_output_points: int = 81,
    rtol: float = 1.0e-7,
    atol: float = 1.0e-9,
    max_rhs_evaluations: int = 400_000,
    raw_output_path: str | None = None,
    field_history_stride: int = 1,
    experiment_stage: int = 1,
    label: str = "",
) -> dict[str, Any]:
    """Run one bias-free Stage-1 KZ experiment and record everything.

    Sequence: reproducible ICs -> spectrum verification -> zero-bias two-field
    lattice evolution -> quench measurement -> network/energy diagnostics ->
    machine-recorded summary (optionally with raw NPZ histories).

    ``field_history_stride`` decimates only the stored ``psi`` history in the
    raw NPZ (scalar histories are always full-resolution); the stride is
    recorded in ``solver`` so no archive can silently lose time resolution.
    ``experiment_stage`` labels which stage of the plan issued the run (the
    physics is identical; only provenance changes).
    """
    stride = int(field_history_stride)
    if stride < 1:
        raise ValueError("field_history_stride must be >= 1")
    configuration = kz_initial_conditions(
        params,
        n_cells=n_cells,
        box_size_over_mu=box_size_over_mu,
        seed=seed,
        phi_over_phi_c=phi_over_phi_c,
        phi_dot_over_mu_phi_c=phi_dot_over_mu_phi_c,
    )
    spectrum = initial_spectrum_report(params, configuration)

    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=configuration["Phi"],
        Phi_dot_initial=configuration["Phi_dot"],
        psi_initial=configuration["psi"],
        psi_dot_initial=configuration["psi_dot"],
        box_size_over_mu=float(box_size_over_mu),
        tau_span=tuple(float(value) for value in tau_span),
        n_output_points=int(n_output_points),
        rtol=float(rtol),
        atol=float(atol),
        max_rhs_evaluations=int(max_rhs_evaluations),
        bias_over_mu3=0.0,
    )
    if not result["success"]:
        raise RuntimeError("Stage-1 lattice run failed to integrate")

    quench = quench_rate_report(
        params,
        tau=np.asarray(result["tau"], dtype=float),
        phi_mean=np.asarray(result["Phi_mean"], dtype=float),
    )
    if not quench.get("crossed", False):
        raise RuntimeError(
            "the background never crossed the threshold; Stage 1 requires a "
            f"measured quench (reason: {quench.get('reason')})"
        )

    # Formation, with the same convention as ptum_wall_network: the
    # volume-averaged variance reaching half the settled broken-phase value.
    # The settled reference is the ABSOLUTE window tau in [16, 20] — on a
    # (0, 20) run this is exactly the old "last 20 %" slice (index 64..80
    # at 81 outputs), but it stays span-independent for (0, 40) matrices.
    # Verified 2026-12-18: this rule reproduces the accepted Stage-2
    # tau_form rung means 12.58/12.50/12.50/12.58/11.83 exactly, while a
    # fraction-of-array slice drifted to tau ~17.5 on (0, 40) runs.
    variance = np.asarray(result["psi_variance"], dtype=float)
    tau_grid = np.asarray(result["tau"], dtype=float)
    settled_mask = (tau_grid >= 16.0) & (tau_grid <= 20.0)
    if not np.any(settled_mask):
        settled_mask = np.arange(variance.size) >= int(0.8 * variance.size)
    late_vev_sq = float(np.mean(variance[settled_mask]))
    formed_indices = (
        np.flatnonzero(variance / max(late_vev_sq, 1.0e-300) >= 0.5)
        if late_vev_sq > 0.0
        else np.array([], dtype=int)
    )
    formed = bool(formed_indices.size > 0)
    formation_tau = (
        float(result["tau"][int(formed_indices[0])]) if formed else float("nan")
    )
    variance_jump = (
        float(variance[int(formed_indices[0])] / max(variance[0], 1.0e-300))
        if formed
        else float("nan")
    )
    scale_report = post_formation_scale_report(
        result,
        formation_index=int(formed_indices[0]) if formed else None,
        box_size_over_mu=float(box_size_over_mu),
    )
    # Birth-scale window: the sign structure right after the crossing, before
    # coarsening runs the peak into the fundamental shell. This is the only
    # window in which a de-locked k_peak (and hence a physical xi) can be
    # measured at these volumes.
    output_step = (float(tau_span[1]) - float(tau_span[0])) / max(
        int(n_output_points) - 1, 1
    )
    scale_from_crossing = post_formation_scale_report(
        result,
        box_size_over_mu=float(box_size_over_mu),
        start_tau=float(quench["tau_c"]) + 0.5 * output_step,
    )
    birth_cutoff = float(quench["tau_c"]) + 2.25
    birth_k = [
        k_value
        for k_value, t_value in zip(
            scale_from_crossing.get("k_peak_over_mu_history", []),
            scale_from_crossing.get("tau_history_used", []),
        )
        if t_value <= birth_cutoff
    ]
    k_peak_birth = float(np.mean(birth_k)) if birth_k else None

    diagnostics = coarsening_or_dilution(result)
    structure = diagnostics.get("structure_factor", {})
    topology = diagnostics.get("topology", {})
    box = float(box_size_over_mu)

    summary: dict[str, Any] = {
        "schema": KZ_STAGE1_SCHEMA,
        "schema_version": KZ_STAGE1_SCHEMA_VERSION,
        "stage": 1,
        "label": str(label),
        "initial_conditions": configuration["metadata"],
        "initial_spectrum": spectrum,
        "quench": quench,
        "formation": {
            "network_formed": formed,
            "formation_tau": formation_tau,
            "variance_jump": variance_jump,
            "settled_vev_sq_GeV2": late_vev_sq,
        },
        "post_formation_scale": scale_report,
        "scale_from_crossing": scale_from_crossing,
        "network_diagnostics": diagnostics,
        "measurements": {
            "correlation_length_ratio": diagnostics.get("correlation_length_ratio"),
            "autocorrelation_length_ratio": diagnostics.get("autocorr_length_ratio"),
            "correlation_length_over_mu": (
                float(diagnostics.get("correlation_length_ratio")) * box
                if diagnostics.get("correlation_length_ratio") is not None
                else None
            ),
            "xi_over_mu_2pi_over_k_peak": scale_report.get("xi_over_mu"),
            "xi_over_box_2pi_over_k_peak": scale_report.get("xi_over_box"),
            "k_peak_birth_over_mu_mean": k_peak_birth,
            "xi_birth_over_mu": (
                2.0 * math.pi / k_peak_birth if k_peak_birth else None
            ),
            "birth_window_tau_max": birth_cutoff,
            "k_peak_over_mu_post_formation_mean": scale_report.get(
                "k_peak_over_mu_mean"
            ),
            "k_peak_over_mu_last": structure.get("k_peak_over_mu_last"),
            "k_min_over_mu": 2.0 * math.pi / box,
            "k_peak_over_kmin_last": (
                float(structure.get("k_peak_over_mu_last")) * box / (2.0 * math.pi)
                if structure.get("k_peak_over_mu_last") is not None
                else None
            ),
            "k_peak_mode_index_first": structure.get("k_peak_mode_index_first"),
            "k_peak_mode_index_last": structure.get("k_peak_mode_index_last"),
            "domain_count_first": topology.get("domain_count_first"),
            "domain_count_last": topology.get("domain_count_last"),
            "euler_characteristic_abs_drift": topology.get(
                "euler_characteristic_abs_drift"
            ),
            "network_regime": diagnostics.get("network_regime"),
            "wall_area_density_final_over_mu": float(
                np.asarray(result["wall_area_density_over_mu"], dtype=float)[-1]
            ),
        },
        "energy_diagnostics": {
            "max_abs_rhs_energy_balance_residual_relative": result[
                "max_abs_rhs_energy_balance_residual_relative"
            ],
            "max_abs_continuity_residual_relative": result[
                "max_abs_continuity_residual_relative"
            ],
            "rho_total_final_GeV4": float(
                np.asarray(result["rho_total"], dtype=float)[-1]
            ),
            "pressure_total_final_GeV4": float(
                np.asarray(result["pressure_total"], dtype=float)[-1]
            ),
            "scale_factor_final": float(
                np.asarray(result["scale_factor"], dtype=float)[-1]
            ),
        },
        "solver": {
            "method": result["method"],
            "tau_span": [float(tau_span[0]), float(tau_span[1])],
            "n_output_points": int(n_output_points),
            "rtol": float(rtol),
            "atol": float(atol),
            "max_rhs_evaluations": int(max_rhs_evaluations),
            "rhs_evaluations": int(result["rhs_evaluations"]),
            "grid_shape": result["grid_shape"],
            "dx_over_mu_inverse": float(box) / int(n_cells),
            "field_history_stride": stride,
        },
        "policy": {
            "stage": int(experiment_stage),
            "label": "controlled_kz_experiment",
            "bias_over_mu3": 0.0,
            "bias_applied": False,
            "quench_source": "background_dynamics_of_phi_on_the_lattice",
            "externally_prescribed_phi_profile": False,
            "quench_rate_measured": True,
            "is_cosmological_solution": False,
            "metric_perturbations_included": False,
            "initial_state": "adiabatic_vacuum_ensemble_in_stable_phase",
            "same_physical_spectrum_across_resolutions": True,
            "annihilation_tested": False,
            "gate5_met": False,
        },
    }

    if raw_output_path:
        directory = os.path.dirname(raw_output_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        np.savez_compressed(
            raw_output_path,
            tau=np.asarray(result["tau"], dtype=float),
            scale_factor=np.asarray(result["scale_factor"], dtype=float),
            H_over_mu=np.asarray(result["H_over_mu"], dtype=float),
            rho_total=np.asarray(result["rho_total"], dtype=float),
            pressure_total=np.asarray(result["pressure_total"], dtype=float),
            Phi_mean=np.asarray(result["Phi_mean"], dtype=float),
            Phi_variance=np.asarray(result["Phi_variance"], dtype=float),
            psi_mean=np.asarray(result["psi_mean"], dtype=float),
            psi_variance=variance,
            wall_area_density_over_mu=np.asarray(
                result["wall_area_density_over_mu"], dtype=float
            ),
            psi_history=np.asarray(result["psi"], dtype=np.float32)[::stride],
            field_history_stride=np.int64(stride),
            Phi_initial=np.asarray(configuration["Phi"], dtype=float),
            psi_initial=np.asarray(configuration["psi"], dtype=float),
            Phi_final=np.asarray(result["Phi"][-1], dtype=float),
            psi_final=np.asarray(result["psi"][-1], dtype=float),
        )
        summary["raw_output_path"] = str(raw_output_path)

    return summary


def run_stage1_pilot(
    params: PTUMParameters | None = None,
    *,
    output_dir: str = "reports/kz_stage1",
    ladder: tuple[dict[str, Any], ...] = PILOT_LADDER,
    tau_span: tuple[float, float] = (0.0, 20.0),
    n_output_points: int = 81,
) -> dict[str, Any]:
    """Run the Stage-1 pilot ladder and write a machine-readable summary.

    Groups the rows into the three reports the acceptance criteria demand:
    resolution dependence (fixed seed/quench), seed spread (fixed resolution),
    and the quench-rate trend (tau_Q vs measured correlation length).
    """
    params = params if params is not None else PTUMParameters(V0=1.0e60)
    os.makedirs(output_dir, exist_ok=True)

    rows = []
    for run in ladder:
        label = str(run["label"])
        raw_path = os.path.join(output_dir, f"{label}.npz")
        summary = run_kz_stage1(
            params,
            n_cells=int(run["n_cells"]),
            box_size_over_mu=float(run.get("box_size_over_mu", 8.0)),
            seed=int(run["seed"]),
            phi_over_phi_c=float(run["phi_over_phi_c"]),
            phi_dot_over_mu_phi_c=float(run["phi_dot_over_mu_phi_c"]),
            tau_span=tau_span,
            n_output_points=n_output_points,
            raw_output_path=raw_path,
            field_history_stride=int(run.get("field_history_stride", 1)),
            experiment_stage=int(run.get("experiment_stage", 1)),
            label=label,
        )
        summary_json_path = os.path.join(output_dir, f"{label}.summary.json")
        with open(summary_json_path, "w", encoding="utf-8") as handle:
            json.dump(
                _jsonable(summary), handle, indent=2, sort_keys=True, allow_nan=False
            )
            handle.write("\n")
        rows.append(
            {
                "label": label,
                "n_cells": int(run["n_cells"]),
                "seed": int(run["seed"]),
                "phi_over_phi_c": float(run["phi_over_phi_c"]),
                "phi_dot_over_mu_phi_c": float(run["phi_dot_over_mu_phi_c"]),
                "tau_Q_dimensionless": summary["quench"]["tau_Q_dimensionless"],
                "tau_c": summary["quench"]["tau_c"],
                "network_formed": summary["formation"]["network_formed"],
                "formation_tau": summary["formation"]["formation_tau"],
                "variance_jump": summary["formation"]["variance_jump"],
                "correlation_length_ratio": summary["measurements"][
                    "correlation_length_ratio"
                ],
                "correlation_length_over_mu": summary["measurements"][
                    "correlation_length_over_mu"
                ],
                "xi_over_mu": summary["measurements"][
                    "xi_over_mu_2pi_over_k_peak"
                ],
                "k_peak_over_mu_post_formation_mean": summary["measurements"][
                    "k_peak_over_mu_post_formation_mean"
                ],
                "k_peak_over_mu_last": summary["measurements"]["k_peak_over_mu_last"],
                "domain_count_first": summary["measurements"]["domain_count_first"],
                "domain_count_last": summary["measurements"]["domain_count_last"],
                "network_regime": summary["measurements"]["network_regime"],
                "wall_area_density_final_over_mu": summary["measurements"][
                    "wall_area_density_final_over_mu"
                ],
                "rhs_balance_residual": summary["energy_diagnostics"][
                    "max_abs_rhs_energy_balance_residual_relative"
                ],
                "rhs_evaluations": summary["solver"]["rhs_evaluations"],
                "raw_output_path": summary.get("raw_output_path"),
                "summary_json_path": summary_json_path,
            }
        )

    def _group(names: tuple[str, ...]) -> list[dict[str, Any]]:
        return [row for row in rows if row["label"] in names]

    resolution_rows = _group(("resolution_N8", "resolution_N12", "resolution_N16"))
    seed_rows = _group(("resolution_N12", "seed_12", "seed_13"))
    quench_rows = _group(
        ("resolution_N12", "quench_start_1p10", "quench_velocity_-0p1")
    )

    def _spread(group: list[dict[str, Any]], key: str) -> dict[str, Any]:
        values = [row[key] for row in group if row.get(key) is not None]
        if not values:
            return {"n": 0}
        return {
            "n": len(values),
            "min": float(np.min(values)),
            "max": float(np.max(values)),
            "mean": float(np.mean(values)),
            "relative_spread": (
                float((np.max(values) - np.min(values)) / abs(np.mean(values)))
                if np.mean(values) != 0.0
                else None
            ),
        }

    pilot = {
        "schema": KZ_STAGE1_SCHEMA,
        "schema_version": KZ_STAGE1_SCHEMA_VERSION,
        "stage": 1,
        "purpose": "establish the bias-free 3D KZ seeding rig; Gate 5 untouched",
        "per_run_summary_pattern": "<label>.summary.json (full machine record per run)",
        "parameters": {
            "V0_GeV4": float(params.V0),
            "lambda_psi": float(params.lambda_psi),
            "m_psi_GeV": float(params.m_psi),
            "box_size_over_mu": 8.0,
            "tau_span": [float(tau_span[0]), float(tau_span[1])],
            "n_output_points": int(n_output_points),
            "bias_over_mu3": 0.0,
        },
        "rows": rows,
        "reports": {
            "resolution_dependence": {
                "labels": [row["label"] for row in resolution_rows],
                "correlation_length_ratio_spread": _spread(
                    resolution_rows, "correlation_length_ratio"
                ),
                "xi_over_mu_spread": _spread(resolution_rows, "xi_over_mu"),
                "formation_tau_spread": _spread(resolution_rows, "formation_tau"),
                "variance_jump_spread": _spread(resolution_rows, "variance_jump"),
                "note": (
                    "same physical box L = 8.0/mu at every N; only dx = L/N "
                    "changes, so this isolates resolution from volume"
                ),
            },
            "seed_spread": {
                "labels": [row["label"] for row in seed_rows],
                "correlation_length_ratio_spread": _spread(
                    seed_rows, "correlation_length_ratio"
                ),
                "xi_over_mu_spread": _spread(seed_rows, "xi_over_mu"),
                "formation_tau_spread": _spread(seed_rows, "formation_tau"),
                "variance_jump_spread": _spread(seed_rows, "variance_jump"),
            },
            "quench_trend": {
                "labels": [row["label"] for row in quench_rows],
                "points": [
                    {
                        "label": row["label"],
                        "tau_Q_dimensionless": row["tau_Q_dimensionless"],
                        "xi_over_mu": row["xi_over_mu"],
                        "k_peak_over_mu_post_formation_mean": row[
                            "k_peak_over_mu_post_formation_mean"
                        ],
                        "correlation_length_over_mu": row[
                            "correlation_length_over_mu"
                        ],
                        "formation_tau": row["formation_tau"],
                    }
                    for row in quench_rows
                ],
                "note": (
                    "trend check only: two-to-three quench rates cannot "
                    "establish a KZ scaling law; they can only show whether "
                    "the measured xi moves with tau_Q in the expected "
                    "direction (faster quench -> smaller xi)"
                ),
            },
        },
        "policy": {
            "stage": 1,
            "bias_free": True,
            "controlled_kz_experiment": True,
            "annihilation_tested": False,
            "kz_scaling_law_established": False,
            "gate5_met": False,
        },
    }

    summary_path = os.path.join(output_dir, "stage1_pilot_summary.json")
    with open(summary_path, "w", encoding="utf-8") as handle:
        json.dump(
            _jsonable(pilot), handle, indent=2, sort_keys=True, allow_nan=False
        )
        handle.write("\n")
    pilot["summary_path"] = summary_path
    return pilot


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="reports/kz_stage1")
    parser.add_argument(
        "--quick",
        action="store_true",
        help="run only the N=8 baseline instead of the full pilot ladder",
    )
    args = parser.parse_args(argv)
    ladder = PILOT_LADDER[:1] if args.quick else PILOT_LADDER
    pilot = run_stage1_pilot(output_dir=args.output_dir, ladder=ladder)
    for row in pilot["rows"]:
        print(
            f"{row['label']:<22} N={row['n_cells']:<3} seed={row['seed']:<3} "
            f"tau_Q={row['tau_Q_dimensionless']:.4g} "
            f"formed={row['network_formed']} "
            f"tau_form={row['formation_tau']:.4g} "
            f"jump={row['variance_jump']:.4g} "
            f"xi/mu={row.get('xi_over_mu')} "
            f"xi/L={row['correlation_length_ratio']}"
        )
    print(f"summary: {pilot['summary_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
