#!/usr/bin/env python3
"""Shared machinery for the v2.2 UV-divergence attribution package.

Definitions live here once so that the artifact-producing scripts cannot drift apart:

* ``integrate_modes`` — the coupled condensate + mode integration (same equations as the
  producer, re-implemented here so v2.1 evidence is never touched). Options that are *not* part
  of the physical model (``g_profile``, ``reset_at``, ``ic_data``) exist only for the declared
  diagnostics of §3/§4 and are labelled as such in the artifacts.
* ``reference_w0_w2`` / ``reference_w4`` — adiabatic frequencies of order 0/2 (closed form,
  vectorised) and order 4 (Taylor algebra in ``ptum_v22_jets``).
* ``fit_power`` / ``local_slopes`` — the fitting used for every spectral index in v2.2. It is
  deliberately a different implementation from the v2.1 fitter (degree-1 polyfit *plus* a
  Theil-Sen median slope that is robust against the interference wiggles in n_k).
* ``beta_first_order`` — the first-order perturbative Bogoliubov amplitude, an analytic route
  that shares no code with the mode integration.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import make_interp_spline

import ptum_v2_common as C
from ptum_resonance_relic import _initial_adiabatic_chi, _trapz_weights, run_backreacting_resonance
from ptum_v22_jets import Jet, spline_jets

ROOT = Path("validation/v2.2_uv_divergence_attribution")
RAW = ROOT / "raw"

BASE = dict(g_dm=4.0, m_chi_over_omega=0.1, phi_amp_over_omega=1.0, t_end_omega=16.0,
            coupling_mode_norm=0.1, reduced_planck_over_omega=10.0)


# --------------------------------------------------------------------------- #
# Coupled background + modes
# --------------------------------------------------------------------------- #
def integrate_modes(k: np.ndarray, *, g_dm: float = 4.0, m_chi_over_omega: float = 0.1,
                    phi_amp_over_omega: float = 1.0, t_end_omega: float = 16.0,
                    coupling_mode_norm: float = 0.1, reduced_planck_over_omega: float = 10.0,
                    n_output_points: int = 601, rtol: float = 1e-9, atol: float = 1e-12,
                    ic_order: int = 2, ic_data: dict | None = None, g_profile=None,
                    reset_at: float | None = None, modes_only_background=None,
                    no_backreaction: bool = False) -> dict:
    """Integrate the condensate together with every mode ``k``.

    ``modes_only_background`` (dict with arrays ``t, a, phi, phid, H``) integrates the modes in a
    *prescribed* background with no backreaction. That is a diagnostic switch used by the
    background-regularity audit and never by the physical runs.
    """
    k = np.asarray(k, dtype=float)
    n_modes = k.size
    g, m_chi, phi0 = float(g_dm), float(m_chi_over_omega), float(phi_amp_over_omega)
    pref = float(coupling_mode_norm) / (2.0 * math.pi**2)
    wk = _trapz_weights(k)
    mpl = None if reduced_planck_over_omega is None else float(reduced_planck_over_omega)
    h0 = 0.0 if mpl is None else math.sqrt(max(0.5 * phi0**2, 0.0) / (3.0 * mpl**2))
    gfun = g_profile or (lambda z: 1.0)

    def seed(z, phi, phid, log_a, rho_chi, h_override: float | None = None):
        a = math.exp(log_a)
        h_now = 0.0 if mpl is None else math.sqrt(max(0.5 * phid**2 + 0.5 * phi**2 + rho_chi,
                                                     0.0) / (3.0 * mpl**2))
        if h_override is not None:
            h_now = float(h_override)
        mu_sq = m_chi**2 + 2.0 * g * gfun(z) * phi**2
        dmu = 4.0 * g * gfun(z) * phi * phid
        if ic_data is not None:
            return np.asarray(ic_data["chi"]), np.asarray(ic_data["chid"])
        if ic_order == 0:
            omega = np.sqrt((k / a) ** 2 + mu_sq)
            amp = (a ** -1.5) / np.sqrt(2.0 * omega)
            return amp, amp * (-1j * omega - 1.5 * h_now)
        return _initial_adiabatic_chi(k, a, h_now, mu_sq, dmu)[:2]

    def unpack(y):
        phi, phid, log_a = float(y[0]), float(y[1]), float(y[2])
        re_c, im_c = y[3:3 + n_modes], y[3 + n_modes:3 + 2 * n_modes]
        re_d, im_d = y[3 + 2 * n_modes:3 + 3 * n_modes], y[3 + 3 * n_modes:3 + 4 * n_modes]
        return phi, phid, log_a, re_c + 1j * im_c, re_d + 1j * im_d

    def diagnostics(phi, phid, log_a, chi, chid, z):
        a = math.exp(log_a)
        gp = gfun(z)
        omega_sq = (k / a) ** 2 + m_chi**2 + 2.0 * g * gp * phi**2
        omega = np.sqrt(np.maximum(omega_sq, 1e-300))
        # the backreaction source is the *renormalised* variance, exactly as in the producer:
        # the vacuum piece 1/(2 a^3 omega) is subtracted mode by mode
        chi_var = float(pref * np.sum(wk * k**2 * (np.abs(chi) ** 2 - 1.0 / (2.0 * a**3 * omega))))
        if no_backreaction:
            chi_var = 0.0
        rho_k = 0.5 * (np.abs(chid) ** 2 + omega_sq * np.abs(chi) ** 2) - omega / (2.0 * a**3)
        rho_chi = float(pref * np.sum(wk * k**2 * rho_k))
        rho_tot = 0.5 * phid**2 + 0.5 * phi**2 + rho_chi
        h_now = 0.0 if mpl is None else math.sqrt(max(rho_tot, 1e-300) / (3.0 * mpl**2))
        x = a**1.5 * chi
        x_dot = a**1.5 * (chid + 1.5 * h_now * chi)
        return chi_var, rho_chi, omega_sq, h_now, x, x_dot

    def pack(phi, phid, log_a, chi, chid):
        return np.concatenate((np.array([phi, phid, log_a]), chi.real, chi.imag,
                               chid.real, chid.imag))

    def rhs(z, y):
        phi, phid, log_a, chi, chid = unpack(y)
        chi_var, _r, omega_sq, h_now, _x, _xd = diagnostics(phi, phid, log_a, chi, chid, z)
        phi_dd = -3.0 * h_now * phid - (1.0 + 2.0 * g * gfun(z) * chi_var) * phi
        return pack(phid, phi_dd, h_now, chid, -3.0 * h_now * chid - omega_sq * chi)

    t_eval = np.linspace(0.0, float(t_end_omega), int(n_output_points))

    if modes_only_background is not None:
        bg = modes_only_background
        sa = make_interp_spline(bg["t"], bg["a"], k=5)
        sp = make_interp_spline(bg["t"], bg["phi"], k=5)
        spd = make_interp_spline(bg["t"], bg["phid"], k=5)
        sh = make_interp_spline(bg["t"], bg["H"], k=5)

        def rhs_bg(z, y):
            a = float(sa(z))
            phi = float(sp(z))
            h_now = float(sh(z))
            cr, ci = y[:n_modes], y[n_modes:2 * n_modes]
            dr, di = y[2 * n_modes:3 * n_modes], y[3 * n_modes:]
            omega_sq = (k / a) ** 2 + m_chi**2 + 2.0 * g * gfun(z) * phi**2
            return np.concatenate((dr, di,
                                   -3.0 * h_now * dr - omega_sq * cr,
                                   -3.0 * h_now * di - omega_sq * ci))

        chi0, chid0 = seed(0.0, float(sp(0.0)), float(spd(0.0)), math.log(float(sa(0.0))), 0.0,
                           h_override=float(sh(0.0)))
        y0 = np.concatenate((chi0.real, chi0.imag, chid0.real, chid0.imag))
        sol = solve_ivp(rhs_bg, (t_eval[0], t_eval[-1]), y0, t_eval=t_eval, method="DOP853",
                        rtol=rtol, atol=atol)
        if not sol.success:
            raise RuntimeError(sol.message)
        cr, ci = sol.y[:n_modes], sol.y[n_modes:2 * n_modes]
        dr, di = sol.y[2 * n_modes:3 * n_modes], sol.y[3 * n_modes:]
        chi = cr + 1j * ci
        chid = dr + 1j * di
        a_t = sa(t_eval)
        h_t = sh(t_eval)
        return {"t": t_eval, "k": k, "wk": wk, "phase_pref": pref,
                "x": a_t[None, :] ** 1.5 * chi,
                "x_dot": a_t[None, :] ** 1.5 * (chid + 1.5 * h_t[None, :] * chi),
                "chi_dot": chid,
                "phi": sp(t_eval), "phid": spd(t_eval), "a": a_t, "H": h_t,
                "rho_chi": np.zeros(t_eval.size), "m_chi": m_chi, "g": g,
                "g_profile": gfun, "ic_order": ic_order, "reset_at": None,
                "prescribed_background": True, "no_backreaction": True}

    chi0, chid0 = seed(0.0, phi0, 0.0, 0.0, 0.0)
    sol = solve_ivp(rhs, (0.0, float(t_end_omega)), pack(phi0, 0.0, 0.0, chi0, chid0),
                    t_eval=t_eval, method="DOP853", rtol=rtol, atol=atol)
    if not sol.success:
        raise RuntimeError(sol.message)

    def harvest(sol_obj, idx_map):
        x = np.empty((n_modes, len(idx_map)), dtype=complex)
        xd = np.empty_like(x)
        phi_t = np.empty(len(idx_map))
        phid_t = np.empty(len(idx_map))
        a_t = np.empty(len(idx_map))
        h_t = np.empty(len(idx_map))
        rho_t = np.empty(len(idx_map))
        for j, i in enumerate(idx_map):
            phi, phid, log_a, chi, chid = unpack(sol_obj.y[:, j])
            _cv, rchi, _osq, h_now, xi, xdi = diagnostics(phi, phid, log_a, chi, chid, t_eval[i])
            x[:, j], xd[:, j] = xi, xdi
            phi_t[j], phid_t[j], a_t[j] = phi, phid, math.exp(log_a)
            h_t[j], rho_t[j] = h_now, rchi
        return x, xd, phi_t, phid_t, a_t, h_t, rho_t

    idx_all = list(range(t_eval.size))
    x, xd, phi_t, phid_t, a_t, h_t, rho_t = harvest(sol, idx_all)

    if reset_at is not None:
        i0 = int(np.argmin(np.abs(t_eval - reset_at)))
        chi_r, chid_r = seed(t_eval[i0], phi_t[i0], phid_t[i0], math.log(a_t[i0]), 0.0,
                             h_override=h_t[i0])
        sol2 = solve_ivp(rhs, (t_eval[i0], float(t_end_omega)),
                         pack(phi_t[i0], phid_t[i0], math.log(a_t[i0]), chi_r, chid_r),
                         t_eval=t_eval[i0:], method="DOP853", rtol=rtol, atol=atol)
        if not sol2.success:
            raise RuntimeError(sol2.message)
        xs, xds, pt, pdt, at, ht, rt = harvest(sol2, idx_all[i0:])
        x[:, i0:], xd[:, i0:] = xs, xds
        phi_t[i0:], phid_t[i0:], a_t[i0:], h_t[i0:], rho_t[i0:] = pt, pdt, at, ht, rt

    return {"t": t_eval, "k": k, "wk": wk, "phase_pref": pref, "x": x, "x_dot": xd,
            "phi": phi_t, "phid": phid_t, "a": a_t, "H": h_t, "rho_chi": rho_t,
            "m_chi": m_chi, "g": g, "g_profile": gfun, "ic_order": ic_order,
            "reset_at": reset_at, "prescribed_background": False,
            "no_backreaction": no_backreaction}


# --------------------------------------------------------------------------- #
# Adiabatic references
# --------------------------------------------------------------------------- #
def background_scalars(rec: dict) -> dict:
    """a, phi and their derivatives (to fourth order) on the output grid, from quintic splines."""
    t = rec["t"]
    aj = spline_jets(t, t, rec["a"])
    pj = spline_jets(t, t, rec["phi"])
    return {"a": [j.c for j in aj], "phi": [j.c for j in pj],
            "arr": np.array([j.c for j in aj]), "parr": np.array([j.c for j in pj])}


def _h_derivs(a_c) -> list[float]:
    """H and its first three derivatives from the Taylor coefficients of a (H = a'/a)."""
    A = Jet(tuple(a_c))
    H = A.deriv() / A
    return [H.v, H.deriv().v, H.deriv().deriv().v, H.deriv().deriv().deriv().v]


def reference_w0_w2(rec: dict) -> dict:
    """Closed-form, vectorised W of adiabatic order 0 and 2 on the whole (k, t) grid."""
    t, k = rec["t"], rec["k"]
    bg = background_scalars(rec)
    gp = np.array([float(rec["g_profile"](z)) for z in t])
    m2, g = rec["m_chi"] ** 2, rec["g"]
    a = bg["arr"][:, 0]
    a1, a2 = bg["arr"][:, 1], bg["arr"][:, 2]
    ph = bg["parr"][:, 0]
    ph1, ph2 = bg["parr"][:, 1], bg["parr"][:, 2]
    H = a1 / a
    Hd = np.array([_h_derivs(c)[1] for c in bg["a"]])
    Q = -1.5 * Hd - 2.25 * H**2
    f = (k[:, None] / a[None, :]) ** 2
    mu = m2 + 2.0 * g * gp * ph**2
    w2 = f + mu
    w = np.sqrt(w2)
    s1 = -2.0 * H * f + 4.0 * g * gp * ph * ph1
    s2 = (-2.0 * Hd + 4.0 * H**2) * f + 4.0 * g * gp * (ph1**2 + ph * ph2)
    w1 = s1 / (2.0 * w)
    w2dd = (s2 - 2.0 * w1**2) / (2.0 * w)
    delta = Q[None, :] / (2.0 * w) - w2dd / (4.0 * w**2) + 3.0 * w1**2 / (8.0 * w**3)
    return {"omega": w, "W0": w, "W2": w + delta, "delta": delta, "Q": Q, "omega_sq": w2}


def reference_w4(rec: dict, k_subset: np.ndarray | None = None) -> dict:
    """W of adiabatic order 4 via a fourth-order Taylor algebra (needs four background derivatives)."""
    t = rec["t"]
    ks = rec["k"] if k_subset is None else np.asarray(k_subset, dtype=float)
    bg = background_scalars(rec)
    out = np.empty((ks.size, t.size))
    resid = {"order0": [], "order2": [], "order4": []}
    m2, g = rec["m_chi"] ** 2, rec["g"]
    for i, z in enumerate(t):
        gp = float(rec["g_profile"](z))
        A = Jet(tuple(bg["arr"][i]))
        P = Jet(tuple(bg["parr"][i]))
        H = A.deriv() / A
        Q = H.deriv() * (-1.5) - H * H * 2.25
        for j, kk in enumerate(ks):
            w = ((Jet.const(float(kk)) ** 2) / (A * A) + m2 + 2.0 * g * gp * (P * P)).sqrt()
            w1 = w.deriv()
            ac = Q / (2.0 * w) - w1.deriv() / (4.0 * w * w) + (w1 * w1) * 3.0 / (8.0 * w * w * w)
            a1, a2 = ac.deriv(), ac.deriv().deriv()
            d4 = (-(ac * ac) / (2.0 * w) + w1.deriv() * ac / (4.0 * w * w * w)
                  - a2 / (4.0 * w * w) + (a1 * w1) * 3.0 / (4.0 * w * w * w)
                  - (ac * w1 * w1) * 3.0 / (4.0 * w * w * w * w))
            out[j, i] = (w + ac + d4).v
            if j in (0, ks.size // 2, ks.size - 1):
                om2 = w * w + Q
                for name, W in (("order0", w), ("order2", w + ac), ("order4", w + ac + d4)):
                    W1 = W.deriv()
                    rhs = om2 - W1.deriv() / (2.0 * W) + (W1 * W1) * 3.0 / (4.0 * W * W)
                    resid[name].append(abs((W * W - rhs).v) / W.v**2)
    return {"W4": out, "k_subset": ks, "identity_residuals": {kk: (float(np.max(v)) if v else None)
                                                              for kk, v in resid.items()}}


def reference_w4_final(rec: dict, idx: int = -1) -> np.ndarray:
    """Order-4 adiabatic frequency on the full k grid at a single time (the final one by default)."""
    t = rec["t"]
    bg = background_scalars(rec)
    i = idx % t.size
    z = t[i]
    gp = float(rec["g_profile"](z))
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    H = A.deriv() / A
    Q = H.deriv() * (-1.5) - H * H * 2.25
    m2, g = rec["m_chi"] ** 2, rec["g"]
    out = np.empty(rec["k"].size)
    for j, kk in enumerate(rec["k"]):
        w = ((Jet.const(float(kk)) ** 2) / (A * A) + m2 + 2.0 * g * gp * (P * P)).sqrt()
        w1 = w.deriv()
        ac = Q / (2.0 * w) - w1.deriv() / (4.0 * w * w) + (w1 * w1) * 3.0 / (8.0 * w * w * w)
        a1, a2 = ac.deriv(), ac.deriv().deriv()
        d4 = (-(ac * ac) / (2.0 * w) + w1.deriv() * ac / (4.0 * w * w * w)
              - a2 / (4.0 * w * w) + (a1 * w1) * 3.0 / (4.0 * w * w * w)
              - (ac * w1 * w1) * 3.0 / (4.0 * w * w * w * w))
        out[j] = (w + ac + d4).v
    return out


def occupations_w_final(rec: dict, w_final: np.ndarray) -> np.ndarray:
    x, xd = rec["x"][:, -1], rec["x_dot"][:, -1]
    return np.abs(xd) ** 2 / (2.0 * w_final) + w_final * np.abs(x) ** 2 / 2.0 - 0.5


def rho_chi_w_final(rec: dict, w_final: np.ndarray) -> float:
    a = rec["a"][-1]
    k, wk, pref = rec["k"], rec["wk"], rec["phase_pref"]
    x, xd = rec["x"][:, -1], rec["x_dot"][:, -1]
    omega_sq = (k / a) ** 2 + rec["m_chi"] ** 2 + 2.0 * rec["g"] * rec["phi"][-1] ** 2
    bare = 0.5 * (np.abs(xd) ** 2 + omega_sq * np.abs(x) ** 2) / a**3
    return float(pref * np.sum(wk * k**2 * (bare - w_final / (2.0 * a**3))))


def occupations(rec: dict, W: np.ndarray, idx: int = -1) -> np.ndarray:
    w = W[:, idx]
    x, xd = rec["x"][:, idx], rec["x_dot"][:, idx]
    return np.abs(xd) ** 2 / (2.0 * w) + w * np.abs(x) ** 2 / 2.0 - 0.5


def a3n(rec: dict, n: np.ndarray) -> float:
    k, wk, pref = rec["k"], rec["wk"], rec["phase_pref"]
    return float(pref * np.sum(wk * k**2 * n))


def rho_chi_from(rec: dict, W: np.ndarray, idx: int = -1) -> float:
    """Bare energy sum minus the adiabatic subtraction defined by W, per unit volume."""
    a = rec["a"][idx]
    k, wk, pref = rec["k"], rec["wk"], rec["phase_pref"]
    x, xd = rec["x"][:, idx], rec["x_dot"][:, idx]
    omega_sq = (k / a) ** 2 + rec["m_chi"] ** 2 + 2.0 * rec["g"] * rec["phi"][idx] ** 2
    bare = 0.5 * (np.abs(xd) ** 2 + omega_sq * np.abs(x) ** 2) / a**3
    return float(pref * np.sum(wk * k**2 * (bare - W[:, idx] / (2.0 * a**3))))


# --------------------------------------------------------------------------- #
# Fitting
# --------------------------------------------------------------------------- #
def fit_power(k: np.ndarray, n: np.ndarray, lo: float, hi: float) -> dict:
    m = (k >= lo) & (k <= hi) & (n > 0)
    if m.sum() < 8:
        return {"ok": False, "n_points": int(m.sum())}
    x, y = np.log(k[m]), np.log(n[m])
    slope, intercept = np.polyfit(x, y, 1)
    i1, i2 = np.triu_indices(x.size, 1)
    slope_ts = float(np.median((y[i2] - y[i1]) / (x[i2] - x[i1])))
    resid = y - (slope * x + intercept)
    return {"ok": True, "power_law_index_p": float(-slope),
            "power_law_index_p_theil_sen": float(-slope_ts),
            "amplitude": float(np.exp(intercept)), "window": [float(lo), float(hi)],
            "n_points": int(m.sum()), "max_log_residual": float(np.max(np.abs(resid))),
            "rms_log_residual": float(np.sqrt(np.mean(resid**2))),
            "integrability": ("integrable (p > 3)" if -slope > 3.0
                              else "non-integrable (p <= 3): the mode sum diverges")}


def local_slopes(k: np.ndarray, n: np.ndarray, edges) -> list[dict]:
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        fit = fit_power(k, n, lo, hi)
        if fit.get("ok"):
            rows.append({"window": [float(lo), float(hi)],
                         "p": fit["power_law_index_p"],
                         "p_theil_sen": fit["power_law_index_p_theil_sen"]})
    return rows


# --------------------------------------------------------------------------- #
# Analytic route: first-order perturbative Bogoliubov amplitude
# --------------------------------------------------------------------------- #
def background_splines(rec: dict):
    t = rec["t"]
    return (make_interp_spline(t, rec["a"], k=5), make_interp_spline(t, rec["phi"], k=5))


def beta_first_order(rec: dict, k: float, n_grid: int = 300_001) -> dict:
    """|beta_1|^2 = |int (omega'/2omega) exp(-2i theta) dz|^2, theta' = omega."""
    sa, sp = background_splines(rec)
    t = rec["t"]
    z = np.linspace(t[0], t[-1], n_grid)
    A, Ap = sa(z), sa(z, 1)
    P, Pp = sp(z), sp(z, 1)
    H = Ap / A
    w = np.sqrt((k / A) ** 2 + rec["m_chi"] ** 2 + 2.0 * rec["g"] * P**2)
    w2p = -2.0 * H * (k / A) ** 2 + 4.0 * rec["g"] * P * Pp
    amp = w2p / (4.0 * w**2)
    theta = np.concatenate(([0.0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(z))))
    integral = np.trapezoid(amp * np.exp(-2j * theta), z)
    b0 = amp[0] / (-2j * w[0])
    b1 = amp[-1] / (-2j * w[-1]) * np.exp(-2j * theta[-1])
    return {"k": float(k), "beta1_sq_integral": float(abs(integral) ** 2),
            "endpoint_estimate_sq": float(abs(b0) ** 2 + abs(b1) ** 2),
            "endpoint_start_sq": float(abs(b0) ** 2), "endpoint_end_sq": float(abs(b1) ** 2),
            "omega_start": float(w[0]), "omega_end": float(w[-1]),
            "H_start": float(H[0]), "H_end": float(H[-1]),
            "amplitude_start": float(amp[0]), "amplitude_end": float(amp[-1]),
            "n_grid": n_grid}


def endpoint_envelope(rec: dict, k_array: np.ndarray) -> np.ndarray:
    a0, ae = rec["a"][0], rec["a"][-1]
    h0, he = rec["H"][0], rec["H"][-1]
    m2, g = rec["m_chi"] ** 2, rec["g"]
    w0 = np.sqrt((k_array / a0) ** 2 + m2 + 2.0 * g * rec["phi"][0] ** 2)
    we = np.sqrt((k_array / ae) ** 2 + m2 + 2.0 * g * rec["phi"][-1] ** 2)
    return ((h0 / w0) ** 2 + (he / we) ** 2) / 16.0


def producer_crosscheck(k: np.ndarray, **params) -> dict:
    prod = run_backreacting_resonance(k_over_omega=k, **params)
    return {"producer_a3n": float(prod["n_chi_comoving_final"]),
            "producer_wronskian": float(prod.get("max_wronskian_error", float("nan")))}


def write(path: Path, payload: dict) -> str:
    return C.write_json(path, payload)
