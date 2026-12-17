"""Tests for Gate 6 PTUM-matched Hartree relic contour & 3D preheating comparison."""
from __future__ import annotations

from ptum_gate6_preheating_3d import (
    run_3d_nonlinear_preheating_compare,
    run_ptum_matched_hartree_and_relic,
)


def test_ptum_matched_hartree_produces_energy_transfer_and_relic_contour() -> None:
    r60 = run_ptum_matched_hartree_and_relic(V0=1.0e60, g_dm=8.0, n_k=48, t_end_omega=20.0)
    assert r60["schema"] == "ptum.gate6_ptum_matched_hartree"
    assert float(r60["chi_energy_fraction_final"]) > 0.5
    assert float(r60["max_wronskian_error"]) < 1.0e-5
    assert len(r60["relic_contours"]) >= 3
    assert r60["policy"]["gate6_met"] is False


def test_3d_nonlinear_preheating_control_and_rescattering_suppression() -> None:
    zero = run_3d_nonlinear_preheating_compare(g_dm=0.0, n_grid=16, t_end=20.0, dt=0.05)
    # Velocity Verlet on the decoupled chi oscillator carries O(dt^2) energy oscillation (~1e-6).
    assert abs(float(zero["lattice_3d_f_chi_exc"])) < 1.0e-4
    assert abs(float(zero["lattice_3d_f_grad_phi_fragmented"])) < 1.0e-12
    assert zero["hartree_f_chi"] is None

    res = run_3d_nonlinear_preheating_compare(g_dm=0.80, n_grid=16, t_end=40.0, dt=0.04)
    assert abs(float(res["energy_drift_relative"])) < 5.0e-3
    assert float(res["lattice_3d_f_grad_phi_fragmented"]) > 0.01
    assert float(res["lattice_3d_f_chi_exc"]) < float(res["hartree_f_chi"])
    assert res["policy"]["gate6_met"] is False
