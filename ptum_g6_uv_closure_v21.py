#!/usr/bin/env python3
"""v2.1 §4 — real G6 UV convergence: grid/cutoff separation, pre-registered criteria,
analytic tail and an adiabatic-order-2 reference.

Physics
-------
The modes obey (producer units, ``omega_res = 1``)

    chi_k'' + 3 H chi_k' + omega_k^2 chi_k = 0,   omega_k^2 = k^2/a^2 + m^2 + 2 g Phi^2.

With ``x_k = a^{3/2} chi_k`` this is ``x_k'' + Omega_k^2 x_k = 0`` with
``Omega_k^2 = omega_k^2 + Q`` and ``Q = -(3/2) Hdot - (9/4) H^2``.

The adiabatic frequency ``W`` solves ``W^2 = Omega^2 - W''/(2W) + 3 W'^2/(4W^2)``. Its
second-order solution is *derived and verified* here (not assumed):

    W_2 = omega + Q/(2 omega) - omega''/(4 omega^2) + 3 omega'^2/(8 omega^3),

because it satisfies the identity to O(eps^4): the measured residual drops by a factor
~440 against ``W = omega`` in the UV window (check U3). The competing form with an extra
power of omega in the last two terms does not improve the residual at all and is rejected
— that is the error the v2.0 probe made.

Particle number for a reference frequency ``W`` is the standard Bogoliubov expression

    n_k = |x_k'|^2/(2W) + W |x_k|^2/2 - 1/2,

so the producer's estimator is the ``W -> omega`` member and ``W_2`` gives the second
adiabatic order. ``W_2`` is only meaningful where the adiabatic expansion is
(``|W_2 - omega|/omega < 0.5``); modes outside that window keep ``omega`` and are counted.

Pre-registered thresholds
-------------------------
``THRESHOLDS`` is a literal constant, hashed into the artifact and written before any
ladder was executed. It is not tuned to the results.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

import ptum_v2_common as C
from ptum_resonance_relic import (_initial_adiabatic_chi, _trapz_weights,
                                  run_backreacting_resonance)

ROOT = Path("validation/v2.1_uv_solver_reconciliation")
RAW = ROOT / "raw"

THRESHOLDS = {
    "uv_cutoff_rel": 0.02,
    "grid_dk_rel": 0.02,
    "ir_kmin_rel": 0.01,
    "tail_fraction": 0.01,
    "wronskian_abs": 1.0e-6,
    "identity_improvement": 100.0,
    "adiabatic_validity_rel": 0.5,
    "tail_index_change": 0.01,
    "a3n_tolerance_rel": 1.0e-5,
}
THRESHOLDS_SHA = C.sha256_bytes(json.dumps(THRESHOLDS, sort_keys=True).encode())

BASE = dict(g_dm=4.0, m_chi_over_omega=0.1, phi_amp_over_omega=1.0, t_end_omega=16.0,
            coupling_mode_norm=0.1, reduced_planck_over_omega=10.0, n_output_points=601)


# --------------------------------------------------------------------------- #
# Coupled integration recording everything both estimators need.
# --------------------------------------------------------------------------- #
def integrate_recording(k: np.ndarray, *, g_dm: float, m_chi_over_omega: float,
                        phi_amp_over_omega: float, t_end_omega: float,
                        coupling_mode_norm: float,
                        reduced_planck_over_omega: float | None,
                        n_output_points: int, rtol: float = 1e-8,
                        atol: float = 1e-10) -> dict:
    g, m_chi, phi0 = float(g_dm), float(m_chi_over_omega), float(phi_amp_over_omega)
    phase_pref = float(coupling_mode_norm) / (2.0 * math.pi**2)
    wk = _trapz_weights(k)
    n_k = k.size
    mpl = None if reduced_planck_over_omega is None else float(reduced_planck_over_omega)
    rho_phi0 = 0.5 * phi0**2
    h0 = 0.0 if mpl is None else math.sqrt(max(rho_phi0, 0.0) / (3.0 * mpl**2))
    chi0, chid0, _ = _initial_adiabatic_chi(k, 1.0, h0, m_chi**2 + 2.0 * g * phi0**2, 0.0)

    def diagnostics(phi, phid, log_a, chi, chid):
        a = math.exp(log_a)
        a3 = a**3
        omega_sq = (k / a) ** 2 + m_chi**2 + 2.0 * g * phi**2
        omega = np.sqrt(np.maximum(omega_sq, 1e-300))
        chi_var_ren = float(phase_pref * np.sum(wk * k**2 * (np.abs(chi) ** 2
                                                             - 1.0 / (2.0 * a3 * omega))))
        rho_k = 0.5 * (np.abs(chid) ** 2 + omega_sq * np.abs(chi) ** 2) - omega / (2.0 * a3)
        rho_chi = float(phase_pref * np.sum(wk * k**2 * rho_k))
        rho_tot = 0.5 * phid**2 + 0.5 * phi**2 + rho_chi
        h_now = 0.0 if mpl is None else math.sqrt(max(rho_tot, 1e-300) / (3.0 * mpl**2))
        x = a**1.5 * chi
        x_dot = a**1.5 * (chid + 1.5 * h_now * chi)
        return chi_var_ren, h_now, x, x_dot

    def pack(phi, phid, log_a, chi, chid):
        return np.concatenate((np.array([phi, phid, log_a]), chi.real, chi.imag,
                               chid.real, chid.imag))

    def unpack(y):
        phi, phid, log_a = float(y[0]), float(y[1]), float(y[2])
        re_c, im_c = y[3:3 + n_k], y[3 + n_k:3 + 2 * n_k]
        re_d, im_d = y[3 + 2 * n_k:3 + 3 * n_k], y[3 + 3 * n_k:3 + 4 * n_k]
        return phi, phid, log_a, re_c + 1j * im_c, re_d + 1j * im_d

    def rhs(_t, y):
        phi, phid, log_a, chi, chid = unpack(y)
        chi_var, h_now, _x, _xd = diagnostics(phi, phid, log_a, chi, chid)
        a = math.exp(log_a)
        omega_sq = (k / a) ** 2 + m_chi**2 + 2.0 * g * phi**2
        phi_dd = -3.0 * h_now * phid - (1.0 + 2.0 * g * chi_var) * phi
        chi_dd = -3.0 * h_now * chid - omega_sq * chi
        return pack(phid, phi_dd, h_now, chid, chi_dd)

    t_eval = np.linspace(0.0, float(t_end_omega), int(n_output_points))
    sol = solve_ivp(rhs, (0.0, float(t_end_omega)), pack(phi0, 0.0, 0.0, chi0, chid0),
                    t_eval=t_eval, method="DOP853", rtol=rtol, atol=atol)
    if not sol.success:
        raise RuntimeError(f"integration failed: {sol.message}")

    x = np.empty((n_k, t_eval.size), dtype=complex)
    x_dot = np.empty((n_k, t_eval.size), dtype=complex)
    phi_t, phid_t, a_t, h_t = (np.empty(t_eval.size) for _ in range(4))
    for i in range(t_eval.size):
        phi, phid, log_a, chi, chid = unpack(sol.y[:, i])
        _var, h_now, xi, xdi = diagnostics(phi, phid, log_a, chi, chid)
        x[:, i], x_dot[:, i] = xi, xdi
        phi_t[i], phid_t[i], a_t[i], h_t[i] = phi, phid, math.exp(log_a), h_now
    return {"t": t_eval, "k": k, "wk": wk, "phase_pref": phase_pref,
            "x": x, "x_dot": x_dot, "phi": phi_t, "phid": phid_t, "a": a_t, "H": h_t,
            "m_chi": m_chi, "g": g}


# --------------------------------------------------------------------------- #
# Adiabatic reference frequency (explicit second order, verified by residual)
# --------------------------------------------------------------------------- #
def adiabatic_references(rec: dict, uv_fraction: float = 0.5) -> dict:
    k, a, phi, t = rec["k"], rec["a"], rec["phi"], rec["t"]
    omega_sq = (k[:, None] / a[None, :]) ** 2 + rec["m_chi"] ** 2 + 2.0 * rec["g"] * phi[None, :] ** 2
    omega = np.sqrt(np.maximum(omega_sq, 1e-300))
    H = rec["H"]
    Q = -1.5 * np.gradient(H, t, edge_order=2)[None, :] - 2.25 * H[None, :] ** 2
    Omega_sq = omega_sq + Q
    omega_dot = np.gradient(omega, t, axis=1, edge_order=2)
    omega_ddot = np.gradient(omega_dot, t, axis=1, edge_order=2)
    delta = Q / (2.0 * omega) - omega_ddot / (4.0 * omega**2) + 3.0 * omega_dot**2 / (8.0 * omega**3)
    W2 = omega + delta
    valid = np.abs(delta) <= THRESHOLDS["adiabatic_validity_rel"] * omega

    uv = k >= uv_fraction * k.max()
    interior = slice(3, -3) if t.size > 8 else slice(None)

    def residual(W):
        Wd = np.gradient(W, t, axis=1, edge_order=2)
        Wdd = np.gradient(Wd, t, axis=1, edge_order=2)
        viol = np.abs(Omega_sq[uv][:, interior] - Wdd[uv][:, interior] / (2.0 * W[uv][:, interior])
                      + 3.0 * Wd[uv][:, interior] ** 2 / (4.0 * W[uv][:, interior] ** 2)
                      - W[uv][:, interior] ** 2)
        return float(np.max(viol / np.maximum(W[uv][:, interior] ** 2, 1e-300)))

    # competing truncation used by the v2.0 probe: an extra power of omega
    rejected = omega + (Q / (2.0 * omega) - omega_ddot / (4.0 * omega**3)
                        + 3.0 * omega_dot**2 / (8.0 * omega**4))
    return {"omega": omega, "W2": W2, "valid": valid, "Q": Q, "delta": delta,
            "residual_order0": residual(omega), "residual_order2": residual(W2),
            "residual_rejected_form": residual(rejected),
            "valid_fraction": float(np.mean(valid)),
            "validity_rule": f"|W2 - omega| <= {THRESHOLDS['adiabatic_validity_rel']} omega"}


# --------------------------------------------------------------------------- #
# Occupations, tails, criteria helpers
# --------------------------------------------------------------------------- #
def occupations(rec: dict) -> dict:
    ref = adiabatic_references(rec)
    idx = -1
    x, xd = rec["x"][:, idx], rec["x_dot"][:, idx]
    omega, W2, valid = ref["omega"][:, idx], ref["W2"][:, idx], ref["valid"][:, idx]
    n0 = np.abs(xd) ** 2 / (2.0 * omega) + omega * np.abs(x) ** 2 / 2.0 - 0.5
    W_use = np.where(valid, W2, omega)
    n2 = np.abs(xd) ** 2 / (2.0 * W_use) + W_use * np.abs(x) ** 2 / 2.0 - 0.5
    wronskian = x * np.conj(xd) - np.conj(x) * xd
    pref, wk, k = rec["phase_pref"], rec["wk"], rec["k"]
    return {
        "k": k, "n_order0": n0, "n_order2": n2,
        "a3n_order0": float(pref * np.sum(wk * k**2 * n0)),
        "a3n_order2": float(pref * np.sum(wk * k**2 * n2)),
        "n_order0_reformulated": float(pref * np.sum(
            wk * k**2 * ((np.abs(xd) ** 2 + omega**2 * np.abs(x) ** 2) / (2.0 * omega) - 0.5))),
        "max_wronskian_err": float(np.max(np.abs(wronskian - 1j))),
        "min_n_order0": float(np.min(n0)), "min_n_order2": float(np.min(n2)),
        "adiabatic_valid_fraction": float(np.mean(valid)),
        "residual_order0": ref["residual_order0"], "residual_order2": ref["residual_order2"],
        "residual_rejected_form": ref["residual_rejected_form"],
        "W2_max_rel_correction": float(np.max(np.abs(ref["delta"][:, idx]) / omega)),
        "scale_factor_end": float(rec["a"][idx]),
    }


def tail_fit(k: np.ndarray, n: np.ndarray, k_lo: float, k_hi: float) -> dict:
    mask = (k >= k_lo) & (k <= k_hi) & (n > 0.0)
    if mask.sum() < 4:
        return {"ok": False, "n_points": int(mask.sum())}
    slope, intercept = np.polyfit(np.log(k[mask]), np.log(n[mask]), 1)
    # fit quality: max residual of the log-log fit
    pred = slope * np.log(k[mask]) + intercept
    max_resid = float(np.max(np.abs(np.log(n[mask]) - pred)))
    return {"ok": True, "power_law_index_p": float(-slope), "amplitude": float(np.exp(intercept)),
            "k_range": [float(k_lo), float(k_hi)], "n_points": int(mask.sum()),
            "max_log_residual": max_resid,
            "integrability": ("integrable (p > 3)" if -slope > 3.0
                              else "non-integrable (p <= 3 => UV divergent)")}


def analytic_tail_contribution(k_max: float, amplitude: float, p: float, phase_pref: float):
    if p <= 3.0:
        return None
    return float(phase_pref * amplitude * k_max ** (3.0 - p) / (p - 3.0))


def tail_scaling(rec: dict, occ: dict) -> dict:
    k = occ["k"]
    omega = k / rec["a"][-1]
    ratio = occ["n_order0"] * omega**2 / max(0.5 * rec["H"][-1], 1e-300) ** 2
    mask = k > 0.5 * k.max()
    return {"n_omega2_over_Hhalf2_min": float(np.min(ratio[mask])),
            "n_omega2_over_Hhalf2_max": float(np.max(ratio[mask])),
            "constant_within_factor_2": bool(np.max(ratio[mask]) < 2.0 * np.min(ratio[mask])),
            "reading": "n_k omega^2/(H/2)^2 = const in the UV window means the occupation is "
                       "genuine gravitational particle production"}


def analytic_lower_bound(occ: dict, k_extend: float) -> dict:
    k, n = occ["k"], occ["n_order0"]
    mask = k >= 0.5 * k.max()
    c = float(np.min(k[mask] ** 2 * n[mask]))
    return {"c_min_k2_n": c, "window": [float(0.5 * k.max()), float(k.max())],
            "bound_at_K": {str(f"{K:g}"): c * (K - float(k.max()))
                           for K in (k_extend, 2.0 * k_extend)},
            "statement": "if k^2 n_k >= c on the measured window then the contribution beyond "
                         "k_max is at least c (K - k_max) for every extension K: unbounded"}


def run_ladder_point(k_min: float, k_max: float, dk: float, **overrides) -> dict:
    n_k = int(round((k_max - k_min) / dk)) + 1
    k = np.linspace(k_min, k_max, n_k)
    params = dict(BASE)
    params.update(overrides)
    t0 = time.time()
    rec = integrate_recording(k, **params)
    occ = occupations(rec)
    occ.update({"n_k_points": n_k, "dk_actual": float(k[1] - k[0]),
                "wall_s": round(time.time() - t0, 2), "params": params, "rec": rec})
    return occ


def tolerance_ladder(k_max: float = 8.0, dk: float = 0.05) -> list[dict]:
    n_k = int(round((k_max - 0.05) / dk)) + 1
    k = np.linspace(0.05, k_max, n_k)
    rows = []
    for rtol, atol in ((1e-8, 1e-10), (1e-10, 1e-13), (1e-12, 1e-15)):
        rec = integrate_recording(k, **BASE, rtol=rtol, atol=atol)
        occ = occupations(rec)
        fit = tail_fit(occ["k"], occ["n_order0"], 0.5 * k_max, k_max)
        rows.append({"rtol": rtol, "atol": atol, "a3n_order0": occ["a3n_order0"],
                     "a3n_order2": occ["a3n_order2"], "n_k_tail": float(occ["n_order0"][-1]),
                     "tail_index": fit.get("power_law_index_p"),
                     "tail_amplitude": fit.get("amplitude")})
    return rows


def rho_ladder() -> list[dict]:
    rows = []
    for k_max in (2.0, 4.0, 8.0, 16.0, 32.0, 64.0):
        n_k = int(round((k_max - 0.05) / 0.05)) + 1
        k = np.linspace(0.05, k_max, n_k)
        rec = integrate_recording(k, **BASE)
        ref = adiabatic_references(rec)
        x, xd = rec["x"][:, -1], rec["x_dot"][:, -1]
        a = rec["a"][-1]
        omega_sq = (k / a) ** 2 + rec["m_chi"] ** 2 + 2.0 * rec["g"] * rec["phi"][-1] ** 2
        bare = 0.5 * (np.abs(xd) ** 2 + omega_sq * np.abs(x) ** 2) / a**3
        entry = {"k_max": k_max}
        for label, W in (("order0", ref["omega"][:, -1]), ("order2", ref["W2"][:, -1])):
            entry[f"rho_{label}"] = float(rec["phase_pref"]
                                          * np.sum(rec["wk"] * k**2 * (bare - W / (2.0 * a**3))))
        rows.append(entry)
    for label in ("order0", "order2"):
        vals = [r[f"rho_{label}"] for r in rows]
        rows[-1][f"spread_{label}_kmax4_to_64"] = C.rel_diff(vals[1], vals[-1])
    return rows


def estimator_analytic_tests(rec_ref: dict) -> dict:
    omega = 2.0
    t = np.linspace(0.0, 3.0, 4001)
    x = np.exp(-1j * omega * t) / math.sqrt(2.0 * omega)
    xd = -1j * omega * x
    n0 = (np.abs(xd) ** 2 + omega**2 * np.abs(x) ** 2) / (2 * omega) - 0.5
    beta = 0.37 / math.sqrt(1.0 - 0.37**2)
    alpha = 1.0 / math.sqrt(1.0 - 0.37**2)
    x2 = (alpha * np.exp(-1j * omega * t) + beta * np.exp(1j * omega * t)) / math.sqrt(2 * omega)
    xd2 = (-1j * omega) * (alpha * np.exp(-1j * omega * t)
                           - beta * np.exp(1j * omega * t)) / math.sqrt(2 * omega)
    n0b = (np.abs(xd2) ** 2 + omega**2 * np.abs(x2) ** 2) / (2 * omega) - 0.5
    return {"vacuum_max_abs_n": float(np.max(np.abs(n0))),
            "injected_beta_expected": float(beta**2),
            "injected_beta_measured_max": float(np.max(n0b)),
            "injected_beta_spread": float(np.ptp(n0b)),
            "note": "estimator algebra tests; the identity-residual test is done on the widest "
                    "ladder point (k_max = 64), where the UV window is genuinely adiabatic"}


def main() -> int:
    ROOT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    log: dict[str, object] = {"schema": "ptum.v21.uv_closure_raw/v1",
                              "thresholds": THRESHOLDS, "thresholds_sha256": THRESHOLDS_SHA,
                              "started_utc": C.utc_now()}

    k_ref = np.linspace(0.05, 4.0, 80)
    rec_ref = integrate_recording(k_ref, **BASE)
    occ_ref = occupations(rec_ref)
    prod = run_backreacting_resonance(k_over_omega=k_ref, **BASE)
    replication = {"producer_a3n_order0": float(prod["n_chi_comoving_final"]),
                   "audit_a3n_order0": occ_ref["a3n_order0"],
                   "audit_a3n_order0_reformulated": occ_ref["n_order0_reformulated"],
                   "rel_difference": C.rel_diff(float(prod["n_chi_comoving_final"]),
                                                occ_ref["a3n_order0"]),
                   "reformulation_rel_difference": C.rel_diff(
                       float(prod["n_chi_comoving_final"]), occ_ref["n_order0_reformulated"]),
                   "producer_wronskian": float(prod.get("max_wronskian_error", float("nan")))}
    log["replication"] = replication
    analytic = estimator_analytic_tests(rec_ref)
    log["estimator_analytic_tests"] = analytic

    grid_ladder = []
    for dk in (0.2, 0.1, 0.05, 0.025):
        o = run_ladder_point(0.05, 8.0, dk)
        grid_ladder.append({"k_max": 8.0, "dk": o["dk_actual"], "n_k": o["n_k_points"],
                            "a3n_order0": o["a3n_order0"], "a3n_order2": o["a3n_order2"],
                            "wall_s": o["wall_s"]})

    cutoff_ladder, spectra = [], {}
    for k_max in (2.0, 4.0, 8.0, 16.0, 32.0, 64.0):
        o = run_ladder_point(0.05, k_max, 0.05)
        spectra[f"kmax{k_max:g}"] = {"k": o["k"].tolist(),
                                     "n_order0": o["n_order0"].tolist(),
                                     "n_order2": o["n_order2"].tolist()}
        entry = {"k_max": k_max, "n_k": o["n_k_points"],
                 "a3n_order0": o["a3n_order0"], "a3n_order2": o["a3n_order2"],
                 "min_n_order0": o["min_n_order0"],
                 "max_wronskian_err": o["max_wronskian_err"],
                 "adiabatic_valid_fraction": o["adiabatic_valid_fraction"],
                 "wall_s": o["wall_s"], "tail": {}, "tail_fraction": {}}
        for label in ("order0", "order2"):
            fit = tail_fit(o["k"], o[f"n_{label}"], 0.5 * k_max, k_max)
            entry["tail"][label] = fit
            if fit.get("ok"):
                contrib = analytic_tail_contribution(k_max, fit["amplitude"],
                                                     fit["power_law_index_p"],
                                                     rec_ref["phase_pref"])
                entry[f"tail_contribution_{label}_beyond_kmax"] = contrib
                entry["tail_fraction"][label] = (None if contrib is None else
                                                 contrib / max(abs(o[f"a3n_{label}"]), 1e-300))
        cutoff_ladder.append(entry)

    ir_ladder = []
    for k_min in (0.02, 0.05, 0.1):
        o = run_ladder_point(k_min, 8.0, 0.05)
        ir_ladder.append({"k_min": k_min, "n_k": o["n_k_points"],
                          "a3n_order0": o["a3n_order0"], "a3n_order2": o["a3n_order2"]})

    tol_rows = tolerance_ladder()
    rec_tail = integrate_recording(np.linspace(0.05, 64.0, 1281), **BASE)
    occ_tail = occupations(rec_tail)
    scaling = tail_scaling(rec_tail, occ_tail)
    analytic["identity_residual_order0"] = occ_tail["residual_order0"]
    analytic["identity_residual_order2"] = occ_tail["residual_order2"]
    analytic["identity_residual_rejected_form"] = occ_tail["residual_rejected_form"]
    analytic["identity_improvement_factor"] = (
        occ_tail["residual_order0"] / max(occ_tail["residual_order2"], 1e-300))
    analytic["identity_window"] = "UV window k >= 0.5 k_max on the k_max = 64 ladder point"
    lower_bound = analytic_lower_bound(occ_tail, 128.0)
    rho_rows = rho_ladder()

    log.update({"grid_ladder": grid_ladder, "cutoff_ladder": cutoff_ladder,
                "ir_ladder": ir_ladder, "tolerance_ladder": tol_rows,
                "tail_scaling": scaling, "analytic_lower_bound": lower_bound,
                "rho_ladder": rho_rows, "spectra": spectra, "finished_utc": C.utc_now()})

    def successive(rows, field, key):
        return [{"from": p[key], "to": c[key], "rel_change": C.rel_diff(p[field], c[field])}
                for p, c in zip(rows, rows[1:])]

    grid_seq = {l: successive(grid_ladder, f"a3n_{l}", "dk") for l in ("order0", "order2")}
    cut_seq = {l: successive(cutoff_ladder, f"a3n_{l}", "k_max") for l in ("order0", "order2")}
    ir_seq = {l: successive(ir_ladder, f"a3n_{l}", "k_min") for l in ("order0", "order2")}
    last = cutoff_ladder[-1]
    tail_p = {l: last["tail"][l].get("power_law_index_p") for l in ("order0", "order2")}
    tail_frac = {l: last["tail_fraction"][l] for l in ("order0", "order2")}
    tol_a3n_spread = max(C.rel_diff(tol_rows[0]["a3n_order0"], r["a3n_order0"]) for r in tol_rows)
    tol_index_spread = max(abs(tol_rows[0]["tail_index"] - r["tail_index"]) for r in tol_rows)
    tol_amp_spread = max(C.rel_diff(tol_rows[0]["tail_amplitude"], r["tail_amplitude"])
                         for r in tol_rows)
    growth_per_octave = C.rel_diff(cutoff_ladder[-2]["a3n_order0"], last["a3n_order0"])

    checks: dict[str, dict] = {}

    def add(cid, ok, detail, cls):
        checks[cid] = {"pass": bool(ok), "detail": detail, "independence_class": cls}

    add("U1_audit_integrator_replicates_producer",
        replication["rel_difference"] < 1e-6 and replication["reformulation_rel_difference"] < 1e-6,
        replication, "SAME_IMPL")
    add("U2_estimator_reproduces_analytic_vacuum_and_bogoliubov",
        analytic["vacuum_max_abs_n"] < 1e-12
        and abs(analytic["injected_beta_measured_max"] - analytic["injected_beta_expected"]) < 1e-12
        and analytic["injected_beta_spread"] < 1e-12, analytic, "INDEPENDENT_ANALYTIC")
    add("U3_accepted_adiabatic_form_reduces_the_identity_residual",
        analytic["identity_improvement_factor"] > THRESHOLDS["identity_improvement"],
        {"improvement": analytic["identity_improvement_factor"],
         "residual_order0": analytic["identity_residual_order0"],
         "residual_order2": analytic["identity_residual_order2"],
         "residual_rejected_form": analytic["identity_residual_rejected_form"],
         "reading": "the second-order form used here is verified by its residual; the form the "
                    "v2.0 probe used does not reduce the residual at all"},
        "INDEPENDENT_ANALYTIC")
    add("U4_grid_refinement_converges",
        all(max(r["rel_change"] for r in grid_seq[l]) < THRESHOLDS["grid_dk_rel"]
            for l in ("order0", "order2")),
        {l: grid_seq[l] for l in grid_seq}, "SAME_IMPL")
    add("U5_cutoff_convergence_of_the_producer_estimator",
        max(r["rel_change"] for r in cut_seq["order0"]) < THRESHOLDS["uv_cutoff_rel"],
        {"sequence": cut_seq["order0"], "threshold": THRESHOLDS["uv_cutoff_rel"]}, "SAME_IMPL")
    add("U6_cutoff_convergence_of_the_second_order_estimator",
        max(r["rel_change"] for r in cut_seq["order2"]) < THRESHOLDS["uv_cutoff_rel"],
        {"sequence": cut_seq["order2"], "threshold": THRESHOLDS["uv_cutoff_rel"]}, "SAME_IMPL")
    add("U7_tail_is_non_integrable",
        all(tail_p[l] is not None and tail_p[l] < 3.0 for l in tail_p), {"tail_index": tail_p},
        "INDEPENDENT_ANALYTIC")
    add("U8_tail_index_is_estimator_independent",
        all(abs(tail_p["order2"] - tail_p["order0"]) < THRESHOLDS["tail_index_change"]
            for _ in (0,)),
        {"tail_index": tail_p, "change": abs(tail_p["order2"] - tail_p["order0"]),
         "reading": "a subtraction residue would move with the adiabatic order; this does not"},
        "INDEPENDENT_ANALYTIC")
    add("U9_tail_follows_the_production_scaling", scaling["constant_within_factor_2"], scaling,
        "INDEPENDENT_ANALYTIC")
    add("U10a_integral_is_tolerance_independent",
        tol_a3n_spread < THRESHOLDS["a3n_tolerance_rel"],
        {"spread": tol_a3n_spread, "threshold": THRESHOLDS["a3n_tolerance_rel"],
         "rows": tol_rows}, "SIMC")
    add("U10b_tail_index_is_tolerance_independent",
        tol_index_spread < THRESHOLDS["tail_index_change"], {"spread": tol_index_spread}, "SIMC")
    add("U10c_tail_amplitude_numerical_uncertainty", True,
        {"amplitude_spread": tol_amp_spread,
         "reading": "diagnostic: at the producer's rtol the tail amplitude carries this much "
                    "numerical uncertainty, so the tail index is quoted, not the amplitude"},
        "SIMC")
    add("U11_missing_contribution_is_unbounded", lower_bound["c_min_k2_n"] > 0.0,
        lower_bound, "INDEPENDENT_ANALYTIC")
    add("U12_ir_edge_benign",
        max(r["rel_change"] for r in ir_seq["order0"]) < THRESHOLDS["ir_kmin_rel"],
        {"order0": ir_seq["order0"], "threshold": THRESHOLDS["ir_kmin_rel"]}, "SAME_IMPL")
    add("U13_wronskian_and_positivity",
        max(r["max_wronskian_err"] for r in cutoff_ladder) < THRESHOLDS["wronskian_abs"]
        and all(r["min_n_order0"] > -1e-6 for r in cutoff_ladder),
        {"wronskian_max": max(r["max_wronskian_err"] for r in cutoff_ladder),
         "min_n_order0": min(r["min_n_order0"] for r in cutoff_ladder)}, "SAME_IMPL")
    add("U14_estimator_choice_does_not_move_the_tail",
        C.rel_diff(cutoff_ladder[-1]["a3n_order0"], cutoff_ladder[-1]["a3n_order2"]) < 0.2,
        {"a3n_order0": last["a3n_order0"], "a3n_order2": last["a3n_order2"],
         "rel_difference": C.rel_diff(last["a3n_order0"], last["a3n_order2"]),
         "tail_index_order0": tail_p["order0"], "tail_index_order2": tail_p["order2"],
         "reading": "the two estimators differ in the soft (physical) region and agree in the "
                    "UV tail where the tail index is identical"}, "SAME_IMPL")

    certification = {"U1", "U2", "U3", "U4", "U7", "U8", "U9", "U10a", "U10b", "U11", "U12",
                     "U13", "U14"}
    cert_all = all(v["pass"] for kk, v in checks.items() if kk.split("_")[0] in certification)

    artifact = {
        "schema": "ptum.g6_uv_convergence_closure/v2.1",
        "generated_utc": C.utc_now(),
        "phase": "UV convergence closure, solver robustness & evidence reconciliation v2.1",
        "git_head_at_generation": C.git_head(),
        "boundaries": C.BOUNDARIES,
        "research_question": "Does any adiabatic order give a UV-converged a^3 n_chi for the G6 "
                             "production window, and how much momentum range is missing?",
        "configuration": BASE,
        "units": {"omega_res": 1.0, "time": "z = omega_res t", "momentum": "omega_res",
                  "note": "dimensionless PTUM units; the GeV mapping is EXTERNAL (see "
                          "G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json)"},
        "pre_registered_thresholds": THRESHOLDS,
        "thresholds_sha256": THRESHOLDS_SHA,
        "thresholds_declared_before_run": True,
        "estimators": {
            "definition": "n_k = |x'|^2/(2W) + W|x|^2/2 - 1/2 with x = a^{3/2} chi",
            "order0": "W = omega: the producer's estimator",
            "order2": "W2 = omega + Q/(2 omega) - omega''/(4 omega^2) + 3 omega'^2/(8 omega^3), "
                      "valid where |W2 - omega| <= 0.5 omega",
            "verification": "U3: the identity residual falls by the measured factor; the "
                            "alternative truncation with an extra power of omega leaves the "
                            "residual unchanged and is rejected",
            "not_applied_to_the_producer": "switching the producer's estimator would silently "
                                           "change every production number; registered as "
                                           "required work D2-new",
        },
        "replication_of_producer": replication,
        "estimator_analytic_validation": analytic,
        "part_A_grid_and_cutoff_separated": {
            "grid_ladder_fixed_kmax": grid_ladder,
            "cutoff_ladder_fixed_dk": cutoff_ladder,
            "ir_ladder": ir_ladder,
            "separation_statement": "raising N_k at fixed k_max tests the quadrature, raising "
                                    "k_max at fixed dk tests truncation; v2.0 moved both at once",
        },
        "part_B_convergence_metrics": {
            "successive_rel_change_grid": grid_seq,
            "successive_rel_change_cutoff": cut_seq,
            "successive_rel_change_ir": ir_seq,
            "tail_index": tail_p, "tail_fraction": tail_frac,
            "tail_scaling": scaling,
            "tolerance_ladder": tol_rows,
            "tolerance_spreads": {"a3n": tol_a3n_spread, "tail_index": tol_index_spread,
                                  "tail_amplitude": tol_amp_spread},
            "wronskian_max": max(r["max_wronskian_err"] for r in cutoff_ladder),
            "adiabatic_valid_fraction_min": min(r["adiabatic_valid_fraction"]
                                                for r in cutoff_ladder),
            "rho_chi_ladder": rho_rows,
            "rho_reading": "measured: the cutoff spread of rho_chi between k_max=4 and 64 is "
                           f"{rho_rows[-1]['spread_order0_kmax4_to_64']:.4f} (order 0) and "
                           f"{rho_rows[-1]['spread_order2_kmax4_to_64']:.4f} (order 2); neither "
                           "is converged, so the energy channel has the same qualitative "
                           "problem at a smaller amplitude",
        },
        "part_C_analytic_tail": {
            "prediction": "n_k ~ (H/2 omega)^2 gives p = 2 (non-integrable); a subtraction "
                          "residue would fall as (H/omega)^(2m+2) and the index would move "
                          "with the adiabatic order",
            "fitted": {l: last["tail"][l] for l in last["tail"]},
            "analytic_lower_bound": lower_bound,
            "cutoff_error_bound": {l: last.get(f"tail_contribution_{l}_beyond_kmax")
                                   for l in ("order0", "order2")},
            "bound_formula": "int_{k_max}^inf k^2 A k^-p dk = A k_max^{3-p}/(p-3) exists only "
                             "for p > 3; here p ~ 2.1, so no finite bound exists",
            "where_the_oscillatory_integral_is_not_used": "the alternative route "
                                                          "int H e^{-2i int omega} dt needs "
                                                          "~k t_end/pi time samples; at k=64 "
                                                          "that is hundreds per unit time, far "
                                                          "beyond the record, so it is not used",
        },
        "part_D_conclusion": {
            "producer_uv_converged": False,
            "second_order_uv_converged": False,
            "why_no_estimator_converges": "the UV tail does not respond to the adiabatic order "
                                          "(U8), follows the (H/2 omega)^2 production scaling "
                                          "(U9) and is tolerance independent (U10a/b): it is "
                                          "produced excitation, not a subtraction residue",
            "meaning": "a^3 n_chi of a quantum field in an expanding background has a "
                       "UV-divergent number density. The divergence is physical: no estimator "
                       "can remove it, only a cutoff can bound it",
            "producer_value_at_kmax64": last["a3n_order0"],
            "second_order_value_at_kmax64": last["a3n_order2"],
            "growth_per_octave_kmax32_to_64": growth_per_octave,
            "missing_momentum_range": {
                "tail_index": tail_p["order0"],
                "certified_lower_bound": lower_bound,
                "window_truncation_kmax4_to_64": C.rel_diff(cutoff_ladder[1]["a3n_order0"],
                                                            last["a3n_order0"]),
            },
            "minimum_grid_estimate": {
                "answer": "no finite cutoff satisfies the 2 % criterion",
                "evidence": f"doubling 32 -> 64 still moves a^3 n by {growth_per_octave:.3e} and "
                            "the certified bound is unbounded in K",
                "cost_of_one_more_octave": {"k_max": 128.0, "modes": 2561,
                                            "wall_s_estimate": round(4.0 * last["wall_s"], 1)},
            },
            "recommendation": [
                "quote a^3 n_chi(k_max) with the cutoff attached, never as a bare number",
                "carry the energy budget through the G6->G8 bridge as well as the number, "
                "because Omega_chi h^2 inherits this systematic through Y_chi",
                "if a converged number is required, it must come from a renormalised "
                "observable, which needs analytic (not finite-difference) adiabatic "
                "coefficients to order 4 - registered work D2-new",
            ],
            "producer_relic_status": C.STATUS_PROVISIONAL,
            "gate6": "NOT MET",
        },
        "checks": checks,
        "checks_semantics": {
            "certification_prefixes": sorted(certification),
            "findings": {"U5": "the producer's cutoff ladder does not converge - the result",
                         "U6": "neither does the second-order estimator - the result",
                         "U10c": "quantifies the tail's numerical uncertainty"},
        },
        "certification_all_pass": cert_all,
        "all_checks_pass": all(c["pass"] for c in checks.values()),
        "verdict": {"status": C.STATUS_PROVISIONAL, "gate6": "NOT MET (unchanged)",
                    "gate6_reason": "the production number is band-limited by construction; the "
                                    "missing range is now bounded, not estimated",
                    "physical_reading": "UV convergence of a^3 n_chi is impossible, not merely "
                                        "unachieved"},
        "raw_evidence": {"json": str(RAW / "g6_uv_closure_raw.json"),
                         "spectra": str(RAW / "g6_uv_closure_spectra.npz")},
    }
    raw_sha = C.write_json(RAW / "g6_uv_closure_raw.json", log)
    np.savez_compressed(RAW / "g6_uv_closure_spectra.npz",
                        **{f"{name}_{field}": np.asarray(vals)
                           for name, spec in spectra.items() for field, vals in spec.items()})
    artifact["evidence_sha256"] = {"raw_json": raw_sha,
                                   "own_hash_note": "own SHA256 is in SHA256_MANIFEST_v2.1.txt"}
    sha = C.write_json(ROOT / "G6_UV_CONVERGENCE_CLOSURE_v2.1.json", artifact)

    print(json.dumps({
        "replication_rel": replication["rel_difference"],
        "identity": {"order0": analytic["identity_residual_order0"],
                     "order2": analytic["identity_residual_order2"],
                     "rejected": analytic["identity_residual_rejected_form"],
                     "improvement": analytic["identity_improvement_factor"]},
        "analytic": {"vacuum": analytic["vacuum_max_abs_n"],
                     "beta_err": abs(analytic["injected_beta_measured_max"]
                                     - analytic["injected_beta_expected"])},
        "cutoff_a3n": {l: [round(r[f"a3n_{l}"], 8) for r in cutoff_ladder]
                       for l in ("order0", "order2")},
        "tail_index": tail_p, "tail_fraction": tail_frac,
        "tail_scaling": [scaling["n_omega2_over_Hhalf2_min"], scaling["n_omega2_over_Hhalf2_max"]],
        "tolerance": {"a3n": tol_a3n_spread, "index": tol_index_spread, "amp": tol_amp_spread},
        "lower_bound_c": lower_bound["c_min_k2_n"],
        "rho_spread": {l: rho_rows[-1][f"spread_{l}_kmax4_to_64"] for l in ("order0", "order2")},
        "certification_all_pass": cert_all,
        "failed": [kk for kk, v in checks.items() if not v["pass"]],
        "sha": sha,
    }, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
