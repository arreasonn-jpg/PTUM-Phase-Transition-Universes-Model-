#!/usr/bin/env python3
"""Gate 7 excitation-EOS audit & structural double-well bound.

Quantifies why the unmodified PTUM real-``psi`` double-well potential
``V(psi) = -(1/2) mu^2 psi^2 + (1/4) lambda_psi psi^4`` cannot generate a
quantum-vacuum-seeded quartic ``w = 1/3`` proxy fluid:

* ``ptum_proxy_fluid.psi_stress_tensor_snapshot`` reports raw ``w_raw = p/|rho|``
  without subtracting the negative broken-minimum energy ``V_min = -eta^2/4``,
  causing a static broken-phase vacuum to appear as ``w_raw ~ +1.0``.
* Subtracting the instantaneous broken-minimum offset gives the physical
  excitation energy density ``rho_exc = K + G + V_exc`` and equation of state
  ``w_exc = p_exc / rho_exc`` (matching ``ptum_task1_simulation.py``).
* On the quantum-vacuum-seeded 3D lattice, after crossing ``Phi_c`` the field
  relaxes into ``s = +-sqrt(|eta|)`` where ``V4(s_min)/|V2(s_min)| = 1/2``
  (``Q -> 0.500`` exactly), cold oscillations around the quadratic well scale
  as ``w -> 0``, and domain walls carry ``w = -2/3`` — yielding
  ``w_exc in [-2/3, 0]``, never ``+1/3``.

Gate 7 therefore remains NOT MET unless the model itself is modified (e.g.,
thermalization into relativistic radiation or a genuinely quartic-dominated
sector with negligible mass term).
"""
from __future__ import annotations

import math

import numpy as np

from ptum_network_scale_audit import run_scaled_network
from ptum_task1_simulation import PTUMParameters, meff_sq_psi


def measure_quantum_seeded_excitation_eos(
    *,
    V0: float = 1.0e60,
    m_psi: float = 1.0e13,
    lambda_psi: float = 0.1,
    n_cells: int = 16,
    box_size_over_mu: float = 12.0,
    tau_end: float = 40.0,
    seed: int = 11,
) -> dict[str, object]:
    """Measure true minimum-subtracted ``w_exc`` on a quantum-seeded 3D lattice."""
    params = PTUMParameters(
        V0=float(V0), m_psi=float(m_psi), lambda_psi=float(lambda_psi)
    )
    res = run_scaled_network(
        params,
        n_cells=int(n_cells),
        box_size_over_mu=float(box_size_over_mu),
        tau_span=(0.0, float(tau_end)),
        n_output_points=41,
        seed=int(seed),
    )
    s = np.asarray(res["psi"][-1], dtype=float) / params.psi_0
    v = np.asarray(res["psi_dot"][-1], dtype=float) / (params.mu * params.psi_0)
    a = float(res["scale_factor"][-1])
    phi = np.asarray(res["Phi"][-1], dtype=float)
    dx = float(box_size_over_mu) / int(n_cells)

    eta = meff_sq_psi(phi, params) / (params.mu**2)
    kin = float(0.5 * np.mean(v**2))
    grad = float(
        0.5
        / (a**2)
        * sum(np.mean(((np.roll(s, -1, ax) - s) / dx) ** 2) for ax in range(3))
    )
    v_raw = float(np.mean(0.5 * eta * s**2 + 0.25 * s**4))
    v_min = float(np.mean(np.where(eta < 0.0, -0.25 * eta**2, 0.0)))
    v_exc = v_raw - v_min
    rho_raw = kin + grad + v_raw
    p_raw = kin - (1.0 / 3.0) * grad - v_raw
    rho_exc = kin + grad + v_exc
    p_exc = kin - (1.0 / 3.0) * grad - v_exc
    v4 = float(0.25 * np.mean(s**4))
    v2_abs = float(0.5 * np.mean(np.abs(eta) * s**2))
    q_dom = v4 / max(v2_abs, 1.0e-300)
    s_min = np.sqrt(np.maximum(-eta, 0.0))
    d_rms = float(math.sqrt(float(np.mean((np.abs(s) - s_min) ** 2))))
    s_rms = float(math.sqrt(float(np.mean(s**2))))
    w_raw = p_raw / max(abs(rho_raw), 1.0e-300)
    w_exc = p_exc / max(rho_exc, 1.0e-300)
    crossed_into_broken_phase = bool(float(np.mean(eta)) < 0.0)
    quartic_radiation_reached = bool(
        crossed_into_broken_phase and q_dom > 2.0 and abs(w_exc - 1.0 / 3.0) < 0.05
    )

    return {
        "schema": "ptum.gate7_excitation_eos_audit",
        "schema_version": 1,
        "V0_GeV4": float(V0),
        "m_psi_GeV": float(m_psi),
        "lambda_psi": float(lambda_psi),
        "damping_ratio": float(params.damping_ratio),
        "tau_end": float(tau_end),
        "eta_mean_final": float(np.mean(eta)),
        "crossed_into_broken_phase": crossed_into_broken_phase,
        "s_rms_final": s_rms,
        "excitation_rms_from_minimum": d_rms,
        "kinetic_final": kin,
        "gradient_final": grad,
        "v_exc_final": v_exc,
        "w_raw_final": float(w_raw),
        "w_exc_final": float(w_exc),
        "quartic_dominance_Q_final": float(q_dom),
        "quartic_radiation_reached": quartic_radiation_reached,
        "policy": {
            "double_well_min_Q_is_0p5": True,
            "broken_phase_w_exc_lies_in_wall_to_matter_band": bool(
                crossed_into_broken_phase and -2.0 / 3.0 - 0.05 <= w_exc <= 0.05
            ),
            "gate7_met": False,
        },
    }
