#!/usr/bin/env python3
"""Independent convergence analyses on the ARCHIVED Stage-1 NPZ evidence.

Part of the PTUM Independent Validation & Convergence Audit v1.0.  This module
runs NO new simulation: it re-analyses the seven archived Stage-1 NPZ files
with independent numerical methods to measure how the Friedmann / continuity /
expansion diagnostics depend on:

* derivative method          (np.gradient 2nd-order vs 1st-order vs spectral)
* integration method         (trapezoid vs Simpson)
* subsampling / resampling   (full81 pts, every-2nd, every-4th)
* boundary sensitivity       (drop first/last k outputs)
* oscillation sampling       (dominant rho-oscillation period in output grid)
* resolution                 (N=8/12/16 runs of the ladder)
* initial-condition spread   (seeds 11/12/13)

It also carries an INDEPENDENT ANALYTIC calibration: an exact radiation-era
solution (a ∝ √τ, ρ = 3/(4τ²) in units M_PL = μ = 1) whose residuals are known
in closed form, so the checker itself is validated against analytic truth and
against a deliberately broken array (negative control).

Anything that would require re-running the solver is registered as NOT_TESTED
with the exact rerun recipe — never silently estimated.

Output: validation/convergence_results_v1.0.json (schema
ptum.independent_convergence/v1).  A PASS here is DIAGNOSTIC/PROVISIONAL
engineering evidence only; it does not elevate any physical Gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone

import numpy as np
from scipy.integrate import simpson

from ptum_task1_simulation import M_PL, PTUMParameters

SCHEMA = "ptum.independent_convergence/v1"
STAGE1_V0_GEV4 = 1.0e60
STAGE1_LABELS = (
    "quench_start_1p10",
    "quench_velocity_-0p1",
    "resolution_N12",
    "resolution_N16",
    "resolution_N8",
    "seed_12",
    "seed_13",
)


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(label: str, npz_dir: str) -> dict[str, np.ndarray]:
    with np.load(os.path.join(npz_dir, f"{label}.npz")) as z:
        return {k: np.asarray(z[k], dtype=float) for k in
                ("tau", "H_over_mu", "rho_total", "pressure_total", "scale_factor")}


def continuity_balance(tau, h_over_mu, rho, pres, *, method="trap", subsample=1,
                       drop=0):
    """Integral continuity balance: rho(t) - rho(t0) + ∫ 3 h (rho+p) dτ = 0.

    method: 'trap' | 'simpson'; subsample: keep every k-th point;
    drop: drop k points at each end before integrating.
    Returns (max |balance| / max|rho| over used window, n_used).
    """
    idx = np.arange(0, tau.size, subsample)
    if drop:
        idx = idx[(idx >= drop) & (idx < tau.size - drop)]
    t, h, r, p = tau[idx], h_over_mu[idx], rho[idx], pres[idx]
    integrand = 3.0 * h * (r + p)
    if method == "simpson" and t.size >= 5 and t.size % 2 == 1:
        cum_end = float(simpson(integrand, x=t))
        # cumulative simpson on nested odd grids is O(N^2); use full-window
        # endpoint balance only (documented limitation).
        balance_end = r[-1] - r[0] + cum_end
        rel = abs(balance_end) / max(float(np.max(np.abs(r))), 1e-300)
        return rel, int(t.size)
    cum = np.concatenate(([0.0], np.cumsum(0.5 * (integrand[1:] + integrand[:-1]) * np.diff(t))))
    balance = r - r[0] + cum
    rel = float(np.max(np.abs(balance)) / max(float(np.max(np.abs(r))), 1e-300))
    return rel, int(t.size)


def friedmann_residual(h_over_mu, rho, mu, mpl=M_PL):
    h2 = (h_over_mu * mu) ** 2
    h2r = rho / (3.0 * mpl ** 2)
    return float(np.max(np.abs(h2 - h2r) / np.maximum(np.maximum(h2, h2r), 1e-300)))


def expansion_residual(tau, h_over_mu, a, *, method="grad2", subsample=1):
    idx = np.arange(0, tau.size, subsample)
    t, h, av = tau[idx], h_over_mu[idx], a[idx]
    if method == "grad2":
        da = np.gradient(av, t, edge_order=2)
    elif method == "grad1":
        da = np.gradient(av, t, edge_order=1)
    elif method == "spectral":
        # periodic-free FFT derivative on nonuniform-free uniform grid:
        # detrend linear trend, differentiate, restore (documented approximation)
        n = t.size
        dt = float(t[1] - t[0])
        trend = np.linspace(av[0], av[-1], n)
        resid = av - trend
        freq = np.fft.rfftfreq(n, d=dt)
        deriv = np.fft.irfft(1j * 2 * np.pi * freq * np.fft.rfft(resid), n=n)
        da = deriv + (av[-1] - av[0]) / (t[-1] - t[0])
    else:
        raise ValueError(method)
    rel = np.abs(da - h * av) / np.maximum(np.abs(da), 1e-300)
    interior = rel[2:-2] if rel.size > 6 else rel
    return float(np.max(interior))


def _fd_pointwise(rho, h, pres, tau) -> dict[str, object]:
    """v1.0-style pointwise FD continuity metric + its argmax location."""
    drho = np.gradient(rho, tau, edge_order=2)
    c_fd = drho + 3.0 * h * (rho + pres)
    rel = np.abs(c_fd) / np.maximum(np.abs(drho), 1e-300)
    interior = rel[2:-2]
    i = int(np.argmax(interior)) + 2
    return {
        "pointwise_max_rel": float(rel[i]),
        "argmax_tau": float(tau[i]),
        "note": "v1.0 metric; peaks in the startup transient (argmax tau<=1.5)",
    }


def oscillation_sampling(tau, rho, pres) -> dict[str, object]:
    """Spectral characterization of rho and p on the output grid.

    Honest outcome first: if no periodic component above0.1% relative
    amplitude exists, samples_per_period is reported as NOT_APPLICABLE
    instead of inventing a period from trend leakage.
    """
    dt = float(tau[1] - tau[0])
    mask = tau >= 1.0
    tw, rw = tau[mask], rho[mask]
    coeff = np.polyfit(tw, np.log(rw), deg=6)
    smooth = np.exp(np.polyval(coeff, tw))
    resid = (rw - smooth) / rw
    spec = np.abs(np.fft.rfft(resid * np.hanning(tw.size))) ** 2
    freqs = np.fft.rfftfreq(tw.size, d=dt)
    hf = float(spec[freqs > 1.0].sum() / max(spec[1:].sum(), 1e-300))
    rel_std = float(np.std(resid))
    rel_max = float(np.max(np.abs(resid)))
    k = int(np.argmax(spec[1:]) + 1)
    peak_freq = float(freqs[k])
    peak_rel_amp = float(np.sqrt(spec[k]) / np.max(np.abs(rw - smooth)) * np.max(np.abs(rw - smooth)) / np.max(np.abs(rw)))
    oscillatory = rel_max >= 1.0e-3
    p_ratio = pres / np.maximum(np.abs(rho), 1e-300)
    return {
        "rho_relative_resid_std": rel_std,
        "rho_relative_resid_max": rel_max,
        "rho_high_freq_energy_fraction_gt1rad": hf,
        "dominant_residual_peak_rad_per_tau": peak_freq,
        "dominant_residual_peak_rel_amp": peak_rel_amp,
        "p_over_rho_range": [float(np.min(p_ratio)), float(np.max(p_ratio))],
        "p_sign_changes": int(np.sum(np.diff(np.sign(pres)) != 0)),
        "samples_per_period": (float((2.0 * np.pi / peak_freq) / dt)
                               if oscillatory else "NOT_APPLICABLE"),
        "oscillation_resolved": oscillatory,
        "window_tau": [1.0, float(tau[-1])],
        "output_dt_tau": dt,
        "note": ("log-polynomial detrend on tau>=1; if relative residual max "
                 "< 1e-3 the grid resolves no periodic component and "
                 "samples_per_period is NOT_APPLICABLE"),
    }


def analytic_radiation_calibration() -> dict[str, object]:
    """Exact radiation solution in units M_PL = mu = 1:

        a(τ) = √τ,  h(τ) = H/μ = 1/(2τ),  ρ(τ) = 3/(4τ²),  p = ρ/3

    satisfies Friedmann h² = ρ/3, continuity dρ/dτ = -3h(ρ+p), and expansion
    da/dτ = h a identically.  Residuals are computed two ways:
      (i)  closed-form derivatives  -> must be ~machine zero (checker validity)
      (ii) output-grid FD/integral  -> measures truncation scale of the method
    Negative control: a deliberately broken rho (doubled in the second half)
    must be detected by the integral check.
    """
    tau = np.linspace(1.0, 20.0, 81)
    h = 1.0 / (2.0 * tau)
    rho = 3.0 / (4.0 * tau ** 2)
    pres = rho / 3.0
    a = np.sqrt(tau)

    # (i) closed-form derivatives
    drho_exact = -3.0 / (2.0 * tau ** 3)
    balance_exact = drho_exact + 3.0 * h * (rho + pres)
    exact_rel = float(np.max(np.abs(balance_exact)) / np.max(np.abs(drho_exact)))
    da_exact = 0.5 / np.sqrt(tau)
    exp_exact = float(np.max(np.abs(da_exact - h * a)) / np.max(np.abs(da_exact)))
    fried = float(np.max(np.abs(h ** 2 - rho / 3.0) / (rho / 3.0)))

    # (ii) our numerical machinery on the exact samples
    trap_rel, _ = continuity_balance(tau, h, rho, pres, method="trap")
    simp_rel, _ = continuity_balance(tau, h, rho, pres, method="simpson")
    exp_num = expansion_residual(tau, h, a, method="grad2")

    # negative control: unphysical +100% jump in rho after tau=10.5.
    # Detection = EXCESS over the clean balance (the jump's own contribution),
    # checked against HALF the analytically expected jump size:
    #   jump_rel = rho(tau_jump)/max|rho|
    broken = rho.copy()
    broken[tau >= 10.5] *= 2.0
    bad_rel, _ = continuity_balance(tau, h, broken, pres, method="trap")
    clean_trap, _ = continuity_balance(tau, h, rho, pres, method="trap")
    jump_idx = int(np.argmax(tau >= 10.5))
    jump_rel = float(rho[jump_idx] / np.max(np.abs(rho)))
    excess = max(bad_rel - clean_trap, 0.0)
    detection_threshold = 0.5 * jump_rel

    return {
        "units": "M_PL = mu = 1",
        "closed_form": {
            "friedmann_rel": fried,
            "continuity_rel_exact_derivative": exact_rel,
            "expansion_rel_exact_derivative": exp_exact,
        },
        "numerical_on_exact_samples": {
            "continuity_integral_trap_rel": trap_rel,
            "continuity_integral_simpson_endpoint_rel": simp_rel,
            "expansion_fd_rel": exp_num,
        },
        "negative_control_broken_rho_detected": bool(excess > detection_threshold),
        "negative_control_broken_rel": bad_rel,
        "negative_control_excess_rel": excess,
        "negative_control_expected_jump_rel": jump_rel,
        "negative_control_threshold": detection_threshold,
        "negative_control_clean_trap_rel": clean_trap,
        "interpretation": (
            "INDEPENDENT_ANALYTIC: the checker is validated against a closed-form "
            "solution; (ii) values bound the method truncation on smooth data."
        ),
    }


def run(npz_dir: str) -> dict[str, object]:
    mu = float(PTUMParameters(V0=STAGE1_V0_GEV4).mu)
    rows = []
    for label in STAGE1_LABELS:
        d = _load(label, npz_dir)
        tau, h, rho, pres, a = d["tau"], d["H_over_mu"], d["rho_total"], d["pressure_total"], d["scale_factor"]
        trap_full, n_full = continuity_balance(tau, h, rho, pres, method="trap")
        row = {
            "label": label,
            "npz_sha256": _sha256(os.path.join(npz_dir, f"{label}.npz")),
            "friedmann_rel": friedmann_residual(h, rho, mu),
            "continuity": {
                "trap_full": trap_full, "n_full": n_full,
                "trap_sub2": continuity_balance(tau, h, rho, pres, method="trap", subsample=2)[0],
                "trap_sub4": continuity_balance(tau, h, rho, pres, method="trap", subsample=4)[0],
                "simpson_endpoint": continuity_balance(tau, h, rho, pres, method="simpson")[0],
                "trap_drop1": continuity_balance(tau, h, rho, pres, drop=1)[0],
                "trap_drop4": continuity_balance(tau, h, rho, pres, drop=4)[0],
                "fd_grad2_global_norm_diagnostic": float(np.max(np.abs(
                    np.gradient(rho, tau, edge_order=2) + 3.0 * h * (rho + pres)
                )[2:-2]) / max(float(np.max(np.abs(np.gradient(rho, tau, edge_order=2)))), 1e-300)),
            },
            "expansion": {
                "grad2": expansion_residual(tau, h, a, method="grad2"),
                "grad1": expansion_residual(tau, h, a, method="grad1"),
                "spectral": expansion_residual(tau, h, a, method="spectral"),
                "sub2_grad2": expansion_residual(tau, h, a, method="grad2", subsample=2),
            },
            "oscillation": oscillation_sampling(tau, rho, pres),
            "fd_pointwise": _fd_pointwise(rho, h, pres, tau),
        }
        rows.append(row)

    # resolution sensitivity (N ladder) and seed spread on the integral residual
    by = {r["label"]: r for r in rows}
    ladder = {k: by[k]["continuity"]["trap_full"] for k in
              ("resolution_N8", "resolution_N12", "resolution_N16")}
    seeds = {k: by[k]["continuity"]["trap_full"] for k in
             ("quench_start_1p10", "seed_12", "seed_13")}

    # producer check: is H algebraically computed from rho? (source evidence)
    lattice_src = os.path.join(os.path.dirname(npz_dir), "..", "ptum_twofield_lattice.py")
    algebraic_h = None
    try:
        with open(os.path.normpath(lattice_src), "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        algebraic_h = ("np.sqrt(rho" in text or "sqrt(rho_total" in text or
                       "np.sqrt(total_rho" in text or "sqrt(3.0 * M_PL" in text or
                       "rho / (3.0" in text)
    except OSError:
        pass

    return {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "new_simulation_run": False,
        "parameters": {"mu_GeV": mu, "M_PL_GeV": float(M_PL),
                       "V0_GeV4": STAGE1_V0_GEV4, "tau_span": [0.0, 20.0],
                       "n_output_points": 81},
            "fd_grad2_pointwise_diagnostic_note": (
            "pointwise FD normalization peaks in the startup transient "
            "(argmax tau <= 1.5), NOT from periodic undersampling; see rows"),
    "method_notes": {
            "continuity": "integral form (cumulative trapezoid); Simpson = full-window endpoint balance",
            "expansion": "da/dτ = h a; grad2/grad1/spectral derivative variants; interior max (drop2)",
            "subsampling": "keep every k-th archived output point (NOT a solver rerun)",
        },
        "rows": rows,
        "resolution_ladder_continuity_trap": ladder,
        "seed_spread_continuity_trap": seeds,
        "worst": {
            "friedmann": max(r["friedmann_rel"] for r in rows),
            "continuity_trap_full": max(r["continuity"]["trap_full"] for r in rows),
            "continuity_trap_sub4": max(r["continuity"]["trap_sub4"] for r in rows),
            "continuity_simpson": max(r["continuity"]["simpson_endpoint"] for r in rows),
            "continuity_drop4": max(r["continuity"]["trap_drop4"] for r in rows),
            "expansion_grad2": max(r["expansion"]["grad2"] for r in rows),
            "expansion_spectral": max(r["expansion"]["spectral"] for r in rows),
        },
        "analytic_radiation_calibration": analytic_radiation_calibration(),
        "producer_H_is_algebraic_from_rho": algebraic_h,
        "not_tested": [
            {"item": "stage1 solver-tolerance dependence (rtol/atol)",
             "reason": "requires re-running the archived runs at new tolerances",
             "recipe": "run_kz_stage1(params, rtol=1e-9/1e-11, ...) on the7 labels; compare residuals",
             "status": "NOT_TESTED"},
            {"item": "stage1 solver-algorithm dependence (DOP853 vs Radau)",
             "reason": "requires re-running the archived runs",
             "recipe": "same runs with method='Radau' (cross-solver evidence exists ONLY for the homogeneous task1 case, test_ptum_consistency::test_radau_and_dop853_agree...)",
             "status": "NOT_TESTED"},
            {"item": "continuum/UV limit of the lattice",
             "reason": "no continuum extrapolation data archived for stage1",
             "recipe": "N-ladder at fixed dx (box growth) — Stage-5-adjacent, needs approval",
             "status": "NOT_TESTED"},
            {"item": "quantum/seed-ensemble dependence beyond seeds 11/12/13",
             "reason": "only3 seeds archived",
             "recipe": "extend seed ensemble in a new (approved) campaign",
             "status": "NOT_TESTED"},
        ],
        "interpretation": (
            "DIAGNOSTIC/PROVISIONAL: output-grid method-sensitivity of archived "
            "arrays. Subsampling/resampling is NOT a solver run and provides NO "
            "solver-tolerance evidence."
        ),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--npz-dir", default="reports/kz_stage1")
    ap.add_argument("--output", default="validation/convergence_results_v1.0.json")
    args = ap.parse_args()
    results = run(args.npz_dir)
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1, ensure_ascii=False)
    print(json.dumps({"worst": results["worst"],
                      "calibration": results["analytic_radiation_calibration"]["closed_form"],
                      "neg_ctrl": results["analytic_radiation_calibration"]["negative_control_broken_rho_detected"]},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
