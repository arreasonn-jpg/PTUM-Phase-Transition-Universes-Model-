#!/usr/bin/env python3
"""Proxy-fluid equation-of-state, sound-speed, and anisotropic-stress tools (Gate 7).

Per ``PTUM_PHYSICS_DECISIONS_2026-12-10.md`` D3, the proxy fluid is the ``psi``
quartic condensate and ``w = 1/3``, ``c_s^2 = 1/3``, ``sigma = 0`` are
**measurement targets**, not assumed results. Earlier homogeneous scans
(``ptum_task1_scan.py``) measured only ``w``, ``Q``, and virial ratio on
classical-seed trajectories and had no anisotropic-stress or sound-speed
measurement on the 3D lattice.

This module adds:

1. **Exact 3D spatial stress-tensor diagnostic** (``psi_stress_tensor_snapshot``
   and ``measure_lattice_proxy_fluid``): computes ``<T^i_j>`` directly from the
   3D expanding lattice fields ``(s, v, a)``, extracting isotropic pressure
   ``p_psi = (1/3) Tr <T^i_j>``, traceless anisotropic stress
   ``Pi^i_j = <T^i_j> - p_psi delta^i_j``, dimensionless scalar shear
   ``sigma_aniso = sqrt(3/2 Pi^i_j Pi^j_i) / <rho_psi>``, cycle-averaged
   ``<w> = <p_psi>/<rho_psi>``, adiabatic sound speed
   ``c_a^2 = (d<p>/dtau)/(d<rho>/dtau)``, virial ratio ``R_vir = <K>/(2<V_4>)``,
   and quartic dominance ``Q = <V_4>/<|V_2|>``.
2. **Amplitude-response sound speed** (``quartic_sound_speed_perturbation``):
   measures ``c_s^2 = Delta <p_psi> / Delta <rho_psi>`` across two slightly
   different initial condensate amplitudes on the same setup, independently
   testing the relativistic quartic limit ``c_s^2 = 1/3``.
3. **Homogeneous vs inhomogeneous quartic regime comparison**
   (``proxy_fluid_regime_audit``): contrasts pure quartic (target ``1/3``),
   pure quadratic (negative control, target ``0``), anisotropic gradient wave
   (negative control, target ``sigma_aniso > 0``), and the real PTUM two-field
   trajectory.

Gate 7 remains NOT MET: these are measurement tools only, and physical
realization from post-Gate-5 quantum-seeded dynamics is not established.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp

from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_twofield_lattice import (
    periodic_laplacian_and_gradient_energy,
    run_twofield_lattice_waterfall,
)


def psi_stress_tensor_snapshot(
    s: np.ndarray,
    v: np.ndarray,
    *,
    dx: float,
    scale_factor: float,
    eta: float | np.ndarray,
    bias_force: float = 0.0,
) -> dict[str, object]:
    """Compute dimensionless ``psi`` stress tensor ``<T^i_j>`` and ``sigma_aniso``.

    Uses forward differences for diagonal gradient terms (matching
    ``ptum_twofield_lattice.py`` energy/pressure identically) and central
    differences for off-diagonal shear components ``d_i s d_j s``.
    """
    field = np.asarray(s, dtype=float)
    vel = np.asarray(v, dtype=float)
    if field.ndim != 3 or vel.shape != field.shape:
        raise ValueError("s and v must be matching 3D arrays")
    inv_a2 = 1.0 / (float(scale_factor) ** 2)
    step = float(dx)
    if not math.isfinite(step) or step <= 0.0:
        raise ValueError("dx must be finite and positive")

    fwd_grads = [(np.roll(field, -1, axis=ax) - field) / step for ax in range(3)]
    cen_grads = [
        (np.roll(field, -1, axis=ax) - np.roll(field, 1, axis=ax)) / (2.0 * step)
        for ax in range(3)
    ]
    grad_sq_mean = float(sum(np.mean(g**2) for g in fwd_grads))
    kinetic_mean = float(0.5 * np.mean(vel**2))
    grad_energy_mean = float(0.5 * inv_a2 * grad_sq_mean)
    v2_mean = float(np.mean(0.5 * np.asarray(eta, dtype=float) * field**2))
    v4_mean = float(np.mean(0.25 * field**4))
    bias_mean = float(np.mean(-float(bias_force) * field))
    pot_mean = v2_mean + v4_mean + bias_mean

    rho_mean = kinetic_mean + grad_energy_mean + pot_mean
    # Isotropic part matching (-+++) canonical scalar T^i_j:
    # T^i_j = a^-2 d_i s d_j s + delta^i_j (0.5 v^2 - 0.5 a^-2 |grad s|^2 - V(s))
    p_base = kinetic_mean - grad_energy_mean - pot_mean
    t_ij = np.zeros((3, 3), dtype=float)
    for i in range(3):
        t_ij[i, i] = p_base + inv_a2 * float(np.mean(fwd_grads[i] ** 2))
        for j in range(i + 1, 3):
            shear = inv_a2 * float(np.mean(cen_grads[i] * cen_grads[j]))
            t_ij[i, j] = shear
            t_ij[j, i] = shear

    p_mean = float(np.trace(t_ij) / 3.0)
    pi_ij = t_ij - p_mean * np.eye(3)
    pi_norm = math.sqrt(1.5 * float(np.sum(pi_ij * pi_ij)))
    denom = max(abs(rho_mean), 1.0e-300)
    sigma_aniso = float(pi_norm / denom)
    w_inst = float(p_mean / denom) if rho_mean > 0.0 else float("nan")
    v2_abs = float(np.mean(0.5 * np.abs(np.asarray(eta, dtype=float)) * field**2))
    q_dom = float(v4_mean / v2_abs) if v2_abs > 0.0 else float("inf")
    return {
        "rho_psi": rho_mean,
        "pressure_psi": p_mean,
        "kinetic_psi": kinetic_mean,
        "gradient_psi": grad_energy_mean,
        "v2_psi": v2_mean,
        "v4_psi": v4_mean,
        "w_psi": w_inst,
        "T_ij": t_ij,
        "Pi_ij": pi_ij,
        "sigma_aniso": sigma_aniso,
        "quartic_dominance_Q": q_dom,
    }


def _cycle_average_windows(
    tau: np.ndarray,
    rho: np.ndarray,
    p: np.ndarray,
    kin: np.ndarray,
    v4: np.ndarray,
    sigma: np.ndarray,
    q_dom: np.ndarray,
    *,
    n_windows: int = 3,
) -> tuple[float, float, float, float, float, float]:
    """Compute late-time averaged ``w, c_a^2, sigma, R_vir, Q`` over windows."""
    n = tau.size
    if n < 6:
        raise ValueError("need at least 6 time samples for cycle-averaged diagnostics")
    edges = np.linspace(n // 4, n, int(n_windows) + 1, dtype=int)
    w_vals = []
    rho_w = []
    p_w = []
    for k in range(int(n_windows)):
        sl = slice(edges[k], edges[k + 1])
        r_m = float(np.mean(rho[sl]))
        p_m = float(np.mean(p[sl]))
        rho_w.append(r_m)
        p_w.append(p_m)
        w_vals.append(p_m / max(abs(r_m), 1.0e-300))

    late = slice(edges[0], edges[-1])
    w_avg = float(np.mean(p[late]) / max(abs(float(np.mean(rho[late]))), 1.0e-300))
    sigma_avg = float(np.mean(sigma[late]))
    r_vir = float(np.mean(kin[late]) / max(2.0 * float(np.mean(v4[late])), 1.0e-300))
    q_vals = q_dom[late]
    q_avg = float("inf") if np.any(np.isinf(q_vals)) else float(np.mean(q_vals))

    rho_arr = np.asarray(rho_w, dtype=float)
    p_arr = np.asarray(p_w, dtype=float)
    span_rho = float(np.max(rho_arr) - np.min(rho_arr))
    if span_rho > 1.0e-4 * max(float(np.max(np.abs(rho_arr))), 1.0e-300):
        # Linear slope of cycle-averaged <p> vs <rho> gives robust c_a^2.
        ca_sq = float(np.polyfit(rho_arr, p_arr, 1)[0])
    else:
        ca_sq = float("nan")
    return w_avg, ca_sq, sigma_avg, r_vir, q_avg, float(np.std(w_vals))


def _complete_cycle_slice(t: np.ndarray, psi: np.ndarray) -> slice:
    """Return a slice spanning complete oscillation periods from upward crossings."""
    up = np.flatnonzero((psi[:-1] <= 0.0) & (psi[1:] > 0.0))
    if up.size >= 3:
        return slice(int(up[0]), int(up[-1]))
    return slice(t.size // 4, t.size)


def measure_pure_oscillator_benchmark(
    *,
    mass_sq: float,
    quartic_lambda: float,
    amplitude: float,
    hubble: float = 0.0,
    t_end: float = 40.0,
    n_points: int = 801,
    rtol: float = 1.0e-9,
    atol: float = 1.0e-11,
) -> dict[str, object]:
    """Evolve a homogeneous scalar oscillator for quartic (1/3) vs quadratic (0) checks."""
    m2 = float(mass_sq)
    lam = float(quartic_lambda)
    amp = float(amplitude)
    h_const = float(hubble)

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        psi, psid = y
        return np.asarray([psid, -3.0 * h_const * psid - m2 * psi - lam * psi**3])

    t_eval = np.linspace(0.0, float(t_end), int(n_points))
    sol = solve_ivp(
        rhs,
        (0.0, float(t_end)),
        np.asarray([amp, 0.0]),
        t_eval=t_eval,
        method="DOP853",
        rtol=float(rtol),
        atol=float(atol),
    )
    if not sol.success:
        raise RuntimeError(f"oscillator benchmark failed: {sol.message}")
    psi = sol.y[0]
    psid = sol.y[1]
    kin = 0.5 * psid**2
    v2 = 0.5 * m2 * psi**2
    v4 = 0.25 * lam * psi**4
    rho = kin + v2 + v4
    p = kin - v2 - v4
    sigma = np.zeros_like(rho)
    q_dom = (
        np.full_like(rho, np.inf)
        if m2 == 0.0
        else v4 / np.maximum(np.abs(v2), 1.0e-300)
    )
    sl = _complete_cycle_slice(t_eval, psi)
    w_avg, ca_sq, sigma_avg, r_vir, q_avg, w_std = _cycle_average_windows(
        t_eval[sl], rho[sl], p[sl], kin[sl], v4[sl], sigma[sl], q_dom[sl], n_windows=4
    )
    if h_const == 0.0:
        # Trapezoidal integration over exact complete periods avoids endpoint bias.
        t_sl = t_eval[sl]
        dur = float(t_sl[-1] - t_sl[0])
        rho_mean = float(np.trapezoid(rho[sl], t_sl) / dur)
        p_mean = float(np.trapezoid(p[sl], t_sl) / dur)
        kin_mean = float(np.trapezoid(kin[sl], t_sl) / dur)
        v4_mean = float(np.trapezoid(v4[sl], t_sl) / dur)
        w_avg = p_mean / max(abs(rho_mean), 1.0e-300)
        r_vir = kin_mean / max(2.0 * v4_mean, 1.0e-300) if lam > 0.0 else float("nan")
    else:
        rho_mean = float(np.mean(rho[sl]))
        p_mean = float(np.mean(p[sl]))
    return {
        "mass_sq": m2,
        "quartic_lambda": lam,
        "amplitude": amp,
        "hubble": h_const,
        "rho_mean_late": rho_mean,
        "pressure_mean_late": p_mean,
        "w_cycle_avg": w_avg,
        "w_window_std": w_std,
        "c_a_sq": ca_sq,
        "sigma_aniso": sigma_avg,
        "virial_ratio_K_over_2V4": r_vir,
        "quartic_dominance_Q": q_avg,
    }


def quartic_sound_speed_perturbation(
    *,
    amplitude: float = 2.0,
    delta_fraction: float = 0.02,
    mass_sq: float = 0.0,
    quartic_lambda: float = 1.0,
    t_end: float = 40.0,
    n_points: int = 801,
) -> dict[str, float]:
    """Measure ``c_s^2 = Delta <p> / Delta <rho>`` between nearby amplitudes."""
    base = measure_pure_oscillator_benchmark(
        mass_sq=mass_sq,
        quartic_lambda=quartic_lambda,
        amplitude=amplitude,
        hubble=0.0,
        t_end=t_end,
        n_points=n_points,
    )
    pert = measure_pure_oscillator_benchmark(
        mass_sq=mass_sq,
        quartic_lambda=quartic_lambda,
        amplitude=amplitude * (1.0 + float(delta_fraction)),
        hubble=0.0,
        t_end=t_end,
        n_points=n_points,
    )
    drho = float(pert["rho_mean_late"]) - float(base["rho_mean_late"])
    dp = float(pert["pressure_mean_late"]) - float(base["pressure_mean_late"])
    cs_sq = dp / drho if abs(drho) > 1.0e-300 else float("nan")
    return {
        "c_s_sq": float(cs_sq),
        "w_base": float(base["w_cycle_avg"]),
        "w_pert": float(pert["w_cycle_avg"]),
        "delta_rho": drho,
        "delta_pressure": dp,
    }


def measure_lattice_proxy_fluid(
    result: dict[str, object],
    params: PTUMParameters,
    *,
    box_size_over_mu: float,
    bias_over_mu3: float = 0.0,
    n_windows: int = 3,
) -> dict[str, object]:
    """Extract ``w``, ``c_a^2``, ``sigma_aniso``, ``R_vir``, ``Q`` from a 3D lattice run."""
    tau = np.asarray(result["tau"], dtype=float)
    scale = np.asarray(result["scale_factor"], dtype=float)
    phi = np.asarray(result["Phi"], dtype=float)
    psi = np.asarray(result["psi"], dtype=float)
    psi_dot = np.asarray(result["psi_dot"], dtype=float)
    mu = float(params.mu)
    psi_scale = float(params.psi_0)
    dx = float(box_size_over_mu) / float(psi.shape[1])
    # Match ptum_twofield_lattice.py: bias_normalization = mu^3 / sqrt(lambda_psi)
    bias_force = float(bias_over_mu3) * math.sqrt(float(params.lambda_psi))

    n_t = tau.size
    rho_h = np.empty(n_t)
    p_h = np.empty(n_t)
    kin_h = np.empty(n_t)
    v4_h = np.empty(n_t)
    sigma_h = np.empty(n_t)
    q_h = np.empty(n_t)
    grad_frac_h = np.empty(n_t)

    for k in range(n_t):
        s_k = psi[k] / psi_scale
        v_k = psi_dot[k] / (mu * psi_scale)
        eta_k = np.asarray(meff_sq_psi(phi[k], params), dtype=float) / (mu**2)
        snap = psi_stress_tensor_snapshot(
            s_k, v_k, dx=dx, scale_factor=float(scale[k]), eta=eta_k, bias_force=bias_force
        )
        rho_h[k] = float(snap["rho_psi"])
        p_h[k] = float(snap["pressure_psi"])
        kin_h[k] = float(snap["kinetic_psi"])
        v4_h[k] = float(snap["v4_psi"])
        sigma_h[k] = float(snap["sigma_aniso"])
        q_h[k] = float(snap["quartic_dominance_Q"])
        grad_frac_h[k] = float(snap["gradient_psi"]) / max(abs(float(snap["rho_psi"])), 1.0e-300)

    w_avg, ca_sq, sigma_avg, r_vir, q_avg, w_std = _cycle_average_windows(
        tau, rho_h, p_h, kin_h, v4_h, sigma_h, q_h, n_windows=n_windows
    )
    sigma_max = float(np.max(sigma_h))
    # Strict D3 measurement targets (not assumed!).
    targets_met = bool(
        math.isfinite(w_avg)
        and abs(w_avg - 1.0 / 3.0) <= 0.05
        and math.isfinite(ca_sq)
        and abs(ca_sq - 1.0 / 3.0) <= 0.05
        and sigma_avg <= 0.05
        and q_avg >= 2.0
        and 0.8 <= r_vir <= 1.2
    )
    return {
        "schema": "ptum.proxy_fluid_diagnostics",
        "schema_version": 1,
        "w_cycle_avg": w_avg,
        "w_window_std": w_std,
        "c_a_sq": ca_sq,
        "sigma_aniso_mean_late": sigma_avg,
        "sigma_aniso_max": sigma_max,
        "virial_ratio_K_over_2V4": r_vir,
        "quartic_dominance_Q": q_avg,
        "gradient_energy_fraction_final": float(grad_frac_h[-1]),
        "proxy_fluid_targets_met": targets_met,
        "policy": {
            "w_cs2_sigma_are_targets_not_assumptions": True,
            "physical_ic_quartic_established": False,
            "gate5_closed": False,
            "cosmological_proxy_fluid_proven": False,
        },
    }


def run_perturbed_quartic_lattice_control(
    params: PTUMParameters | None = None,
    *,
    amplitude_over_psi0: float = 15.0,
    perturbation_fraction: float = 0.05,
    n_cells: int = 12,
    box_size_over_mu: float = 4.0,
    tau_span: tuple[float, float] = (0.0, 6.0),
    n_output_points: int = 61,
    seed: int = 11,
) -> dict[str, object]:
    """Run a 3D expanding PTUM lattice deep in the quartic regime as a tool control.

    Uses a manually imposed large amplitude ``psi = amplitude_over_psi0 * psi_0``
    plus isotropic Gaussian noise so ``Q >> 2``; this verifies the 3D stress
    tensor tool on the real two-field integrator without claiming physical
    initial conditions.
    """
    cfg = PTUMParameters(V0=1.0e56) if params is None else params
    rng = np.random.default_rng(int(seed))
    shape = (int(n_cells), int(n_cells), int(n_cells))
    amp_phys = float(amplitude_over_psi0) * float(cfg.psi_0)
    # Isotropic multi-mode perturbation (symmetric across x, y, z axes).
    noise = rng.normal(0.0, 1.0, size=shape)
    noise -= float(np.mean(noise))
    psi0 = amp_phys * (1.0 + float(perturbation_fraction) * noise)
    phi0 = np.full(shape, 0.99 * float(cfg.Phi_c), dtype=float)
    zero = np.zeros(shape, dtype=float)
    res = run_twofield_lattice_waterfall(
        cfg,
        Phi_initial=phi0,
        Phi_dot_initial=zero,
        psi_initial=psi0,
        psi_dot_initial=zero,
        box_size_over_mu=float(box_size_over_mu),
        tau_span=tau_span,
        n_output_points=int(n_output_points),
        rtol=1.0e-7,
        atol=1.0e-9,
        max_rhs_evaluations=200_000,
    )
    diag = measure_lattice_proxy_fluid(res, cfg, box_size_over_mu=float(box_size_over_mu))
    diag["manual_large_amplitude_control"] = True
    diag["amplitude_over_psi0"] = float(amplitude_over_psi0)
    diag["energy_balance_residual_relative"] = float(
        res["max_abs_rhs_energy_balance_residual_relative"]
    )
    return diag
