"""Tests for proxy-fluid w, c_s^2, c_a^2, sigma_aniso, and 3D lattice controls (Gate 7)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from ptum_proxy_fluid import (
    measure_pure_oscillator_benchmark,
    psi_stress_tensor_snapshot,
    quartic_sound_speed_perturbation,
    run_perturbed_quartic_lattice_control,
)


def test_pure_quartic_vs_quadratic_and_sound_speed() -> None:
    quartic = measure_pure_oscillator_benchmark(
        mass_sq=0.0, quartic_lambda=1.0, amplitude=2.0, hubble=0.0, t_end=60.0, n_points=2401
    )
    quadratic = measure_pure_oscillator_benchmark(
        mass_sq=1.0, quartic_lambda=0.0, amplitude=1.0, hubble=0.0, t_end=60.0, n_points=2401
    )
    cs = quartic_sound_speed_perturbation(
        amplitude=2.0, delta_fraction=0.02, t_end=60.0, n_points=2401
    )
    # Quartic target: w = 1/3, virial = 1, sigma = 0; H=0 returns NaN for c_a^2 (not noise).
    assert math.isclose(float(quartic["w_cycle_avg"]), 1.0 / 3.0, abs_tol=2.0e-3)
    assert math.isclose(float(quartic["virial_ratio_K_over_2V4"]), 1.0, abs_tol=5.0e-3)
    assert float(quartic["sigma_aniso"]) == 0.0
    assert math.isnan(float(quartic["c_a_sq"]))

    # Quadratic negative control: w = 0.
    assert math.isclose(float(quadratic["w_cycle_avg"]), 0.0, abs_tol=2.0e-3)
    assert math.isnan(float(quadratic["virial_ratio_K_over_2V4"]))

    # Amplitude-perturbation sound speed c_s^2 = Delta<p>/Delta<rho> = 1/3.
    assert math.isclose(float(cs["c_s_sq"]), 1.0 / 3.0, abs_tol=5.0e-3)


def test_anisotropic_plane_wave_negative_control() -> None:
    # Single-axis plane wave has exact sigma_aniso = 2 * rho_grad / rho.
    n = 16
    box = 4.0
    dx = box / n
    coords = np.linspace(0.0, box, n, endpoint=False)
    x, _y, _z = np.meshgrid(coords, coords, coords, indexing="ij")
    wave = np.cos(2.0 * math.pi * x / box)
    snap = psi_stress_tensor_snapshot(
        wave, np.zeros_like(wave), dx=dx, scale_factor=1.0, eta=0.0
    )
    expected = 2.0 * float(snap["gradient_psi"]) / float(snap["rho_psi"])
    assert math.isclose(float(snap["sigma_aniso"]), expected, rel_tol=1.0e-12)
    assert float(snap["sigma_aniso"]) > 1.5

    # Diagonal isotropic constant field has zero anisotropic stress.
    const = np.full((8, 8, 8), 1.5)
    snap_iso = psi_stress_tensor_snapshot(
        const, np.zeros_like(const), dx=0.5, scale_factor=1.0, eta=0.0
    )
    assert float(snap_iso["sigma_aniso"]) == 0.0
    assert math.isclose(float(snap_iso["w_psi"]), -1.0, rel_tol=1.0e-12)

    with pytest.raises(ValueError, match="3D arrays"):
        psi_stress_tensor_snapshot(np.zeros((4, 4)), np.zeros((4, 4)), dx=1.0, scale_factor=1.0, eta=0.0)


def test_real_3d_expanding_lattice_quartic_control() -> None:
    lat = run_perturbed_quartic_lattice_control(
        n_cells=8, tau_span=(0.0, 5.0), n_output_points=101
    )
    assert lat["schema"] == "ptum.proxy_fluid_diagnostics"
    assert lat["proxy_fluid_targets_met"] is True
    assert math.isclose(float(lat["w_cycle_avg"]), 1.0 / 3.0, abs_tol=0.03)
    assert math.isclose(float(lat["c_a_sq"]), 1.0 / 3.0, abs_tol=0.03)
    assert float(lat["sigma_aniso_mean_late"]) < 1.0e-2
    assert float(lat["quartic_dominance_Q"]) > 20.0
    assert 0.9 <= float(lat["virial_ratio_K_over_2V4"]) <= 1.1
    assert lat["energy_balance_residual_relative"] < 1.0e-12
    assert lat["policy"]["w_cs2_sigma_are_targets_not_assumptions"] is True
    assert lat["policy"]["physical_ic_quartic_established"] is False
    assert lat["policy"]["gate5_closed"] is False
    assert lat["policy"]["cosmological_proxy_fluid_proven"] is False
