#!/usr/bin/env python3
"""Gate 5 continuum bias & 2D Kibble-Zurek scaling diagnostics.

Provides two computationally tractable tests that bridge gaps left by uniform
3D PTUM lattice grids (which cannot fit both ``xi ~ 1/mu`` and
``1/H_dom ~ 10^10/mu`` on one grid or resolve ``eps = 1.57e-8 mu^3`` against
3D curvature tension):

1. ``run_1d_kink_bias_audit``: evolves a single 1D planar ``tanh(x/sqrt(2))``
   kink (zero curvature tension, ``dx = 0.025/mu``, 40 cells per kink width)
   under ``V(s) = -0.5 s^2 + 0.25 s^4 - sqrt(lambda_psi)*(eps/mu^3)*s`` and
   compares the PDE displacement directly against the exact relativistic
   thin-wall formula with ``sigma = 2 sqrt(2)/3`` all the way down to the
   cosmological value ``eps/mu^3 = 1.57e-8`` and up to ``v/c = 0.937``.
2. ``run_2d_kz_scaling_and_annihilation``: evolves a quantum-seed-like random
   field in 2D radiation-era FRW (conformal time ``eta``, ``a = eta/eta_0``)
   with kink-resolving spacing ``dx_c = 0.25/mu`` to measure the 2D scaling
   coefficient ``C_wall^(2D) = (L_phys/V_phys)/H_phys`` and demonstrate
   barrier-intact bias annihilation of a genuinely coarsening multi-domain
   network (``|eps|/eps_max <= 0.13``).

Scope boundary: neither test closes Gate 5. 1D planar kinks have no curvature
or multi-domain dynamics; 2D scaling differs from 3D by an O(1) geometric
factor; and 2-loop interacting time-dependent renormalization remains open.
"""
from __future__ import annotations

import math

import numpy as np

SIGMA_KINK_DIMENSIONLESS = 2.0 * math.sqrt(2.0) / 3.0
EPS_CUSP_DIMENSIONLESS = 2.0 / (3.0 * math.sqrt(3.0))


def run_1d_kink_bias_audit(
    *,
    eps_over_mu3_values: tuple[float, ...] = (
        0.0,
        -1.57e-8,
        1.57e-8,
        1.0e-6,
        1.0e-4,
        1.0e-2,
        5.0e-2,
        1.0e-1,
    ),
    lambda_psi: float = 0.1,
    n_grid: int = 4096,
    box_length: float = 102.4,
    dt: float = 0.01,
    t_end: float = 40.0,
) -> dict[str, object]:
    """Compare 1D planar kink PDE motion against exact relativistic thin-wall."""
    lam = float(lambda_psi)
    n = int(n_grid)
    L = float(box_length)
    dx = L / n
    x = np.linspace(-0.5 * L, 0.5 * L, n, endpoint=False)
    steps = int(round(float(t_end) / float(dt)))
    dt_f = float(t_end) / steps

    def acc(f: np.ndarray, eps_dim: float) -> np.ndarray:
        lap = np.empty_like(f)
        lap[1:-1] = (f[2:] - 2.0 * f[1:-1] + f[:-2]) / (dx * dx)
        lap[0] = (f[1] - f[0]) / (dx * dx)
        lap[-1] = (f[-2] - f[-1]) / (dx * dx)
        return lap + f - f**3 + eps_dim

    def kink_x(f: np.ndarray) -> float:
        idx = np.where((f[:-1] <= 0.0) & (f[1:] > 0.0))[0]
        if idx.size == 0:
            raise RuntimeError("kink exited the 1D simulation domain")
        j = int(idx[idx.size // 2])
        return float(x[j] + dx * (-f[j]) / (f[j + 1] - f[j]))

    rows: list[dict[str, float | None]] = []
    for eps_val in eps_over_mu3_values:
        ev = float(eps_val)
        eps_dim = math.sqrt(lam) * ev
        delta_v = 2.0 * eps_dim
        s = np.tanh(x / math.sqrt(2.0))
        v = np.zeros_like(s)
        x0 = kink_x(s)
        a = acc(s, eps_dim)
        for _ in range(steps):
            v += 0.5 * dt_f * a
            s += dt_f * v
            a = acc(s, eps_dim)
            v += 0.5 * dt_f * a
        dx_pde = kink_x(s) - x0
        if delta_v == 0.0:
            dx_tw = 0.0
            ratio = None
            v_end = 0.0
        else:
            dx_tw = -(SIGMA_KINK_DIMENSIONLESS / delta_v) * (
                math.sqrt(1.0 + (delta_v * t_end / SIGMA_KINK_DIMENSIONLESS) ** 2) - 1.0
            )
            u = delta_v * t_end / SIGMA_KINK_DIMENSIONLESS
            v_end = abs(u) / math.sqrt(1.0 + u * u)
            ratio = dx_pde / dx_tw
        rows.append(
            {
                "eps_over_mu3": ev,
                "eps_dim": eps_dim,
                "dx_pde": dx_pde,
                "dx_thin_wall": dx_tw,
                "ratio_pde_over_thin_wall": ratio,
                "v_end_over_c": v_end,
            }
        )

    nonzero_ratios = [
        abs(float(r["ratio_pde_over_thin_wall"]) - 1.0)
        for r in rows
        if r["ratio_pde_over_thin_wall"] is not None
    ]
    zero_drift = next((abs(float(r["dx_pde"])) for r in rows if r["eps_over_mu3"] == 0.0), 0.0)
    return {
        "schema": "ptum.gate5_1d_kink_bias_audit",
        "schema_version": 1,
        "dx_over_mu_inv": dx,
        "sigma_kink_dimensionless": SIGMA_KINK_DIMENSIONLESS,
        "zero_bias_abs_drift": zero_drift,
        "max_rel_error_vs_thin_wall": max(nonzero_ratios) if nonzero_ratios else 0.0,
        "rows": rows,
        "policy": {
            "planar_1d_zero_curvature_only": True,
            "cosmological_3d_network_proven": False,
            "gate5_met": False,
        },
    }


def run_2d_kz_scaling_and_annihilation(
    *,
    eps_dim: float = 0.0,
    seed: int = 42,
    n_grid: int = 128,
    dx_comoving: float = 0.5,
    eta_start: float = 15.0,
    eta_bias_on: float = 25.0,
    eta_end: float = 65.0,
    dt: float = 0.08,
) -> dict[str, object]:
    """Evolve a 2D radiation-era KZ wall network with optional barrier-intact bias."""
    n = int(n_grid)
    dx_c = float(dx_comoving)
    eta0 = float(eta_start)
    eta_on = float(eta_bias_on)
    eta1 = float(eta_end)
    steps = int(round((eta1 - eta0) / float(dt)))
    dt_c = (eta1 - eta0) / steps

    rng = np.random.default_rng(int(seed))
    s0 = rng.standard_normal((n, n))
    k1 = 2.0 * math.pi * np.fft.fftfreq(n, d=dx_c)
    kx, ky = np.meshgrid(k1, k1, indexing="ij")
    s = np.fft.ifft2(np.fft.fft2(s0) * np.exp(-0.5 * (kx**2 + ky**2))).real
    s *= 0.05 / float(np.std(s))
    v = np.zeros_like(s)

    def lap2(f: np.ndarray) -> np.ndarray:
        return (
            np.roll(f, 1, axis=0)
            + np.roll(f, -1, axis=0)
            + np.roll(f, 1, axis=1)
            + np.roll(f, -1, axis=1)
            - 4.0 * f
        ) / (dx_c * dx_c)

    history: list[dict[str, float]] = []
    eta = eta0
    eps_f = float(eps_dim)
    sample_stride = max(1, steps // 10)
    for step in range(steps + 1):
        a_now = eta / eta0
        if step % sample_stride == 0 or step == steps:
            cx = int(np.sum((s * np.roll(s, -1, axis=0)) < 0.0))
            cy = int(np.sum((s * np.roll(s, -1, axis=1)) < 0.0))
            area_phys = (math.pi / 4.0) * float(cx + cy) / (n * n * a_now * dx_c)
            c_2d = area_phys * (a_now * eta)
            f_pos = float(np.mean(s > 0.0))
            history.append(
                {
                    "eta": float(eta),
                    "a": float(a_now),
                    "area_density_phys": float(area_phys),
                    "c_wall_2d": float(c_2d),
                    "positive_fraction": f_pos,
                }
            )
        if step == steps:
            break
        eps_eff = (
            eps_f * 0.5 * (1.0 + math.tanh((eta - eta_on) / 1.0))
            if eps_f != 0.0
            else 0.0
        )
        acc_now = lap2(s) - (a_now * a_now) * (s**3 - s - eps_eff)
        dh = (1.0 / eta) * dt_c
        v = ((1.0 - dh) * v + dt_c * acc_now) / (1.0 + dh)
        s = s + dt_c * v
        eta += dt_c

    initial = history[0]
    final = history[-1]
    area_ratio = final["area_density_phys"] / max(initial["area_density_phys"], 1.0e-300)
    dominant_frac = max(final["positive_fraction"], 1.0 - final["positive_fraction"])
    return {
        "schema": "ptum.gate5_2d_kz_scaling",
        "schema_version": 1,
        "eps_dim": eps_f,
        "abs_eps_over_cusp": abs(eps_f) / EPS_CUSP_DIMENSIONLESS,
        "barrier_intact": abs(eps_f) < EPS_CUSP_DIMENSIONLESS,
        "seed": int(seed),
        "n_grid": n,
        "dx_comoving": dx_c,
        "c_wall_2d_initial": initial["c_wall_2d"],
        "c_wall_2d_final": final["c_wall_2d"],
        "area_density_initial": initial["area_density_phys"],
        "area_density_final": final["area_density_phys"],
        "area_reduction_factor": float(1.0 / max(area_ratio, 1.0e-300)),
        "positive_fraction_final": final["positive_fraction"],
        "dominant_vacuum_fraction_final": float(dominant_frac),
        "history": history,
        "policy": {
            "dimension": 2,
            "is_3d_continuum_c_wall": False,
            "gate5_met": False,
        },
    }
