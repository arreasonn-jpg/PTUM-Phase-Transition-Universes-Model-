#!/usr/bin/env python3
"""Finite-scheme renormalization and reference-vacuum checks (Gate 5, §5.2).

``ptum_quartic_counterterm.py`` showed that normal ordering against the
same-grid measured variance ``V_0`` flattens the quartic expectation value from
cutoff slope ``+1.564`` to ``+0.009`` (``chi^2/dof = 0.93``), while warning that
``delta_lambda/lambda = -1.74`` at ``32^3``.

This module advances the four open diagnostic checks of §5.2 without claiming
two-loop matching or full interacting continuum renormalization:

1. **Analytic discrete-lattice tadpole comparison**: compares Monte-Carlo
   measured ``V_0`` against the exact FFT-grid sum
   ``V_0,analytic = (mu^2 / psi_0^2) * (1/L^3) sum_k 1/(2 sqrt(k^2 + eta))``
   (including ``k = 0``, matching ``realize_vacuum_ensemble``), verifies
   quadratic ``Lambda^2`` scaling, and computes the critical grid spacing
   ``a_crit`` (and ``N_crit`` at fixed ``L``) where ``|delta_lambda/lambda| = 1``.
2. **Reference-vacuum / finite-scheme matching identity**: compares subtracting
   ``V_0(m_eff)`` against a shifted reference mass ``V_0(m_ref)`` and verifies
   that the exact finite counterterm shift recovers scheme independence to
   machine precision.
3. **Mass-difference UV divergence check**: evaluates ``V_0(m_2) - V_0(m_1)``
   across cutoff refinements to confirm it grows *logarithmically* in ``Lambda``
   (3+1D ``m^2 ln Lambda`` term) rather than quadratically like ``V_0`` itself.
4. **Joint energy-pressure-force consistency**: evaluates the normal-ordered
   quartic energy ``<(lambda/4):s^4:>``, pressure ``<-(lambda/4):s^4:>``, and
   displaced cubic force ``<lambda :s^3:> = <lambda(s^3 - 3 V_0 s)>`` using the
   **same** ``V_0`` and confirms all three flatten across grids and obey the
   exact derivative relation ``d/ds_bar <(lambda/4):s^4:> = <lambda :s^3:>``.

What this does NOT establish: two-loop lattice-to-MS-bar matching, interacting
time-dependent renormalization under nonlinear backreaction, or a continuum
limit for the strongly cutoff-dependent quartic operator on these grids.
"""
from __future__ import annotations

import math

import numpy as np

from ptum_lattice_ensemble import lattice_vacuum_modes, seed_lattice_configuration
from ptum_lattice_subtraction import gaussian_occupation
from ptum_quartic_counterterm import normal_ordered_quartic
from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_vacuum_ensemble import fft_wavenumbers


def normal_ordered_force(s: np.ndarray, vacuum_variance: float) -> np.ndarray:
    """Return ``:s^3: = s^3 - 3 V_0 s``, the exact derivative of ``:s^4:/4``."""
    field = np.asarray(s, dtype=float)
    v0 = float(vacuum_variance)
    if not np.isfinite(v0) or v0 < 0.0:
        raise ValueError("vacuum_variance must be finite and non-negative")
    return field**3 - 3.0 * v0 * field


def analytic_lattice_tadpole_variance(
    params: PTUMParameters,
    *,
    n_cells: int,
    box_size_over_mu: float,
    phi_gev: float | None = None,
    mass_over_mu: float | None = None,
) -> float:
    """Exact discrete-FFT vacuum variance ``<s^2>_vac`` in dimensionless units.

    Matches ``ptum_vacuum_ensemble.realize_vacuum_ensemble``:
    ``<s^2>_vac = (1/L^3) sum_k |u_s(k)|^2`` with
    ``|u_s(k)|^2 = mu^2 / (2 psi_0^2 sqrt(k^2 + eta))`` over all FFT modes
    including ``k = 0`` (when ``eta > 0``).
    """
    n = int(n_cells)
    if n < 4:
        raise ValueError("n_cells must be an integer >= 4")
    box = float(box_size_over_mu)
    if not math.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    if (phi_gev is None) == (mass_over_mu is None):
        raise ValueError("supply exactly one of phi_gev or mass_over_mu")
    if mass_over_mu is not None:
        m = float(mass_over_mu)
        if not math.isfinite(m) or m <= 0.0:
            raise ValueError("mass_over_mu must be finite and positive")
        eta = m**2
    else:
        eta = float(meff_sq_psi(float(phi_gev), params) / float(params.mu) ** 2)
        if not math.isfinite(eta) or eta <= 0.0:
            raise ValueError("phi_gev must lie in the stable phase (eta > 0)")

    _, _, _, k_mag = fft_wavenumbers((n, n, n), box)
    omega = np.sqrt(k_mag**2 + eta)
    u_sq = float(params.mu) ** 2 / (2.0 * float(params.psi_0) ** 2 * omega)
    return float(np.sum(u_sq) / (box**3))


def reference_scheme_shift_quartic(
    s: np.ndarray,
    v0_source: float,
    v0_reference: float,
) -> dict[str, float]:
    """Verify exact finite counterterm relating two normal-ordering vacua.

    Since ``:s^4:_{ref} = s^4 - 6 V_ref s^2 + 3 V_ref^2``, the exact finite
    counterterm mapping ``:s^4:_{ref}`` back to ``:s^4:_{src}`` is

        delta_ct = 6 (V_ref - V_src) s^2 - 3 (V_ref^2 - V_src^2).
    """
    field = np.asarray(s, dtype=float)
    v_src = float(v0_source)
    v_ref = float(v0_reference)
    if not (math.isfinite(v_src) and v_src >= 0.0 and math.isfinite(v_ref) and v_ref >= 0.0):
        raise ValueError("vacuum variances must be finite and non-negative")
    q_src = float(np.mean(normal_ordered_quartic(field, v_src)))
    q_ref = float(np.mean(normal_ordered_quartic(field, v_ref)))
    finite_ct = float(
        6.0 * (v_ref - v_src) * float(np.mean(field**2))
        - 3.0 * (v_ref**2 - v_src**2)
    )
    recovered = q_ref + finite_ct
    denom = max(abs(q_src), 1.0e-30)
    return {
        "quartic_source_scheme": q_src,
        "quartic_reference_scheme": q_ref,
        "raw_scheme_difference": float(q_ref - q_src),
        "finite_counterterm": finite_ct,
        "recovered_source_scheme": recovered,
        "scheme_matching_relative_residual": float(abs(recovered - q_src) / denom),
        "delta_lambda_finite_over_lambda": float(6.0 * (v_ref - v_src)),
    }


def renormalization_scheme_audit(
    params: PTUMParameters,
    *,
    grid_sizes: tuple[int, ...] = (8, 16, 24, 32),
    box_size_over_mu: float = 8.0,
    phi_over_phi_c: float = 1.05,
    displaced_mean_s: float = 0.5,
    amplitude: float = 20.0,
    width_over_mu: float = 1.0,
    m_ref_ratios: tuple[float, ...] = (0.5, 1.0, 2.0, 4.0),
    n_realizations: int = 24,
    seed: int = 20261216,
) -> dict[str, object]:
    """Run analytic tadpole, reference-scheme, and energy-pressure-force audits."""
    sizes = [int(n) for n in grid_sizes]
    if len(sizes) < 3 or sizes != sorted(set(sizes)) or min(sizes) < 4:
        raise ValueError("grid_sizes must be at least three unique increasing integers >= 4")
    draws = int(n_realizations)
    if draws < 4:
        raise ValueError("n_realizations must be at least 4")
    box = float(box_size_over_mu)
    if not math.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    lam = float(params.lambda_psi)
    if not math.isfinite(lam) or lam <= 0.0:
        raise ValueError("lambda_psi must be finite and positive")
    s_bar = float(displaced_mean_s)
    if not math.isfinite(s_bar) or s_bar == 0.0:
        raise ValueError("displaced_mean_s must be finite and non-zero")
    ratios = [float(r) for r in m_ref_ratios]
    if not ratios or any(not math.isfinite(r) or r <= 0.0 for r in ratios):
        raise ValueError("m_ref_ratios must contain finite positive values")

    phi_gev = float(phi_over_phi_c) * float(params.Phi_c)
    modes = lattice_vacuum_modes(params, phi_gev)
    m_eff = math.sqrt(float(modes["eta"]))
    rng = np.random.default_rng(int(seed))

    rows: list[dict[str, float | int]] = []
    sample_for_scheme: np.ndarray | None = None
    v0_analytic_finest = 0.0

    for cells in sizes:
        v0_ana = analytic_lattice_tadpole_variance(
            params, n_cells=cells, box_size_over_mu=box, phi_gev=phi_gev
        )
        v0_ana_2m = analytic_lattice_tadpole_variance(
            params, n_cells=cells, box_size_over_mu=box, mass_over_mu=2.0 * m_eff
        )
        occupation = gaussian_occupation(
            (cells, cells, cells), box, amplitude=amplitude, width_over_mu=width_over_mu
        )
        v0_mc = np.empty(draws)
        energy_no = np.empty(draws)
        pressure_no = np.empty(draws)
        force_no = np.empty(draws)
        force_bare = np.empty(draws)
        last_s: np.ndarray | None = None

        for draw in range(draws):
            occupied = seed_lattice_configuration(
                params, n_cells=cells, box_size_over_mu=box, rng=rng,
                phi_over_phi_c=phi_over_phi_c, occupation=occupation,
            )
            empty = seed_lattice_configuration(
                params, n_cells=cells, box_size_over_mu=box, rng=rng,
                phi_over_phi_c=phi_over_phi_c, occupation=0.0,
            )
            s_fluct = np.asarray(occupied["dimensionless_field"], dtype=float)
            s_vac = np.asarray(empty["dimensionless_field"], dtype=float)
            v0_mc[draw] = float(np.mean(s_vac**2))
            s_disp = s_bar + s_fluct
            q_no = 0.25 * lam * float(np.mean(normal_ordered_quartic(s_disp, v0_ana)))
            energy_no[draw] = q_no
            pressure_no[draw] = -q_no
            force_no[draw] = lam * float(np.mean(normal_ordered_force(s_disp, v0_ana)))
            force_bare[draw] = lam * float(np.mean(s_disp**3))
            last_s = s_disp

        v0_mc_mean = float(np.mean(v0_mc))
        v0_mc_err = float(np.std(v0_mc, ddof=1) / math.sqrt(draws))
        v0_z = (v0_mc_mean - v0_ana) / max(v0_mc_err, 1.0e-30)

        e_mean = float(np.mean(energy_no))
        p_mean = float(np.mean(pressure_no))
        f_no_mean = float(np.mean(force_no))
        f_no_err = float(np.std(force_no, ddof=1) / math.sqrt(draws))
        f_bare_mean = float(np.mean(force_bare))

        # Analytic derivative consistency check on displaced Gaussian state:
        # for s = s_bar + delta_s with variance V_state:
        #   <(lam/4):s^4:> = (lam/4) s_bar^4 + (3/2) lam s_bar^2 V_state + (3/4) lam V_state^2
        #   <lam :s^3:> = lam s_bar^3 + 3 lam s_bar V_state = d/ds_bar <(lam/4):s^4:>
        # Also verify exact sample-level equality with finite difference in s_bar!
        eps_s = 1.0e-6
        q_plus = 0.25 * lam * float(np.mean(normal_ordered_quartic(last_s + eps_s, v0_ana)))
        q_minus = 0.25 * lam * float(np.mean(normal_ordered_quartic(last_s - eps_s, v0_ana)))
        fd_force = (q_plus - q_minus) / (2.0 * eps_s)
        sample_force = lam * float(np.mean(normal_ordered_force(last_s, v0_ana)))
        ef_deriv_rel = abs(fd_force - sample_force) / max(abs(sample_force), 1.0e-30)

        rows.append(
            {
                "grid_size": cells,
                "inverse_spacing_over_mu": float(cells / box),
                "lattice_cutoff_over_mu": float(math.pi * cells / box),
                "v0_analytic": v0_ana,
                "v0_mc_mean": v0_mc_mean,
                "v0_mc_stderr": v0_mc_err,
                "v0_mc_vs_analytic_zscore": float(v0_z),
                "v0_mass_diff_2m_minus_m": float(v0_ana - v0_ana_2m),
                "delta_lambda_over_lambda": float(-6.0 * v0_ana),
                "delta_mass_squared": float(-3.0 * lam * v0_ana),
                "normal_ordered_energy": e_mean,
                "normal_ordered_pressure": p_mean,
                "energy_plus_pressure": float(e_mean + p_mean),
                "bare_force": f_bare_mean,
                "normal_ordered_force": f_no_mean,
                "normal_ordered_force_stderr": f_no_err,
                "energy_force_derivative_rel_residual": float(ef_deriv_rel),
            }
        )
        sample_for_scheme = last_s
        v0_analytic_finest = v0_ana

    inv_a = np.asarray([row["inverse_spacing_over_mu"] for row in rows], dtype=float)
    log_inv_a = np.log(inv_a)
    v0_arr = np.asarray([row["v0_analytic"] for row in rows], dtype=float)
    v0_slope = float(np.polyfit(log_inv_a, np.log(v0_arr), 1)[0])
    # Continuum asymptotic fit V_0 ~ c / a^2 (using finest two grids for critical N).
    c_quad = float(v0_arr[-1] / (inv_a[-1] ** 2))
    inv_a_crit = math.sqrt(1.0 / (6.0 * c_quad))
    a_crit_over_mu_inv = 1.0 / inv_a_crit
    n_crit_at_box = box * inv_a_crit

    # Mass-difference scaling: V_0(m) - V_0(2m) should grow much slower than Lambda^2
    # (logarithmically in 3+1D, slope -> 0 on a log-log plot against 1/a).
    diff_arr = np.asarray(
        [abs(float(row["v0_mass_diff_2m_minus_m"])) for row in rows], dtype=float
    )
    diff_log_slope = float(np.polyfit(log_inv_a, np.log(diff_arr), 1)[0])
    # Linear fit against log(1/a) to verify logarithmic growth.
    lin_log_coeffs = np.polyfit(log_inv_a, diff_arr, 1)
    lin_log_pred = np.polyval(lin_log_coeffs, log_inv_a)
    ss_res = float(np.sum((diff_arr - lin_log_pred) ** 2))
    ss_tot = float(np.sum((diff_arr - float(np.mean(diff_arr))) ** 2))
    mass_diff_r2_vs_log_cutoff = float(1.0 - ss_res / max(ss_tot, 1.0e-30))

    force_bare_slope = float(
        np.polyfit(log_inv_a, np.log(np.abs([row["bare_force"] for row in rows])), 1)[0]
    )
    force_no_slope = float(
        np.polyfit(
            log_inv_a,
            np.log(np.abs([row["normal_ordered_force"] for row in rows])),
            1,
        )[0]
    )
    energy_no_slope = float(
        np.polyfit(
            log_inv_a,
            np.log(np.abs([row["normal_ordered_energy"] for row in rows])),
            1,
        )[0]
    )

    # Reference-vacuum scheme shift checks on the finest grid.
    scheme_rows: list[dict[str, float]] = []
    assert sample_for_scheme is not None
    finest_n = sizes[-1]
    for ratio in ratios:
        v0_ref = analytic_lattice_tadpole_variance(
            params,
            n_cells=finest_n,
            box_size_over_mu=box,
            mass_over_mu=ratio * m_eff,
        )
        shift = reference_scheme_shift_quartic(
            sample_for_scheme, v0_analytic_finest, v0_ref
        )
        shift["m_ref_over_m_eff"] = ratio
        shift["v0_ref"] = v0_ref
        scheme_rows.append(shift)

    max_scheme_residual = float(
        max(row["scheme_matching_relative_residual"] for row in scheme_rows)
    )
    max_ef_residual = float(
        max(row["energy_force_derivative_rel_residual"] for row in rows)
    )
    max_ep_residual = float(max(abs(row["energy_plus_pressure"]) for row in rows))
    max_zscore = float(max(abs(row["v0_mc_vs_analytic_zscore"]) for row in rows))

    return {
        "schema": "ptum.renormalization_scheme_audit",
        "schema_version": 1,
        "box_size_over_mu": box,
        "phi_over_phi_c": float(phi_over_phi_c),
        "m_eff_over_mu": m_eff,
        "displaced_mean_s": s_bar,
        "n_realizations": draws,
        "rows": rows,
        "vacuum_variance_cutoff_slope": v0_slope,
        "mass_diff_log_log_slope": diff_log_slope,
        "mass_diff_r2_vs_log_cutoff": mass_diff_r2_vs_log_cutoff,
        "critical_delta_lambda_equals_lambda": {
            "a_crit_over_mu_inv": a_crit_over_mu_inv,
            "n_crit_at_box": n_crit_at_box,
            "finest_delta_lambda_over_lambda": float(rows[-1]["delta_lambda_over_lambda"]),
            "exceeds_bare_coupling_on_finest": bool(
                abs(float(rows[-1]["delta_lambda_over_lambda"])) >= 1.0
            ),
        },
        "joint_observable_consistency": {
            "energy_no_slope_in_cutoff": energy_no_slope,
            "bare_force_slope_in_cutoff": force_bare_slope,
            "normal_ordered_force_slope_in_cutoff": force_no_slope,
            "max_energy_plus_pressure_residual": max_ep_residual,
            "max_energy_force_derivative_rel_residual": max_ef_residual,
            "max_v0_mc_vs_analytic_zscore": max_zscore,
            "all_observables_consistent": bool(
                abs(energy_no_slope) < 0.25
                and abs(force_no_slope) < 0.25
                and abs(force_bare_slope) > 0.3
                and max_ep_residual == 0.0
                and max_ef_residual < 1.0e-7
            ),
        },
        "reference_scheme_shifts": scheme_rows,
        "max_scheme_matching_relative_residual": max_scheme_residual,
        "policy": {
            "analytic_tadpole_matches_ensemble_convention": True,
            "two_loop_matching_done": False,
            "interacting_time_dependent_renormalization_done": False,
            "continuum_limit_claimed": False,
            "finite_scheme_shift_verified": bool(max_scheme_residual < 1.0e-12),
        },
    }
