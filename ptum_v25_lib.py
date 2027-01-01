#!/usr/bin/env python3
"""v2.5 — local quantum observables on a time-dependent background.

The v2.4 audit left four things open: the states it could construct were not Hadamard, the energy
channel had no number, and the two candidate resolutions (an infinite-order state, a covariant
point-splitting subtraction) were named but not built. This module supplies the machinery for v2.5:

* ``mode_data``       — the per-mode energy density, pressure and variance of an arbitrary state,
                        written in the ``x = a^{3/2} chi`` variable, together with the same quantities
                        for a finite-order adiabatic comparison state;
* ``observables``     — the point-split sums ``rho = int k^2 dk/(2 pi^2) (rho_state - rho_adiabatic)``
                        with an explicit subtraction order, a cutoff ladder and a tail estimate;
* ``conservation``    — the identity ``rho_dot + 3H(rho+p) = (1/2) mdot_eff^2 <chi^2>`` that replaces
                        naive conservation when the mass is time dependent, evaluated from
                        independently computed pieces;
* ``transfer``        — the source term that carries energy between the condensate and the field;
* ``exact_de_sitter`` — the closed-form de Sitter mode functions in arbitrary-precision arithmetic,
                        used as the one place where "exact" really means exact.

Conventions, stated once and used everywhere: signature ``(+,-,-,-)``, ``ds^2 = dt^2 - a^2 dx^2``,
``T_{mu nu} = d_mu chi d_nu chi - g_{mu nu} L`` with ``L = (1/2)(d chi)^2 - (1/2) m_eff^2 chi^2`` and
``m_eff^2 = m_chi^2 + 2 g phi(t)^2``. Then

    rho = T^{00} = (1/2) chi_dot^2 + (1/2) a^{-2} (grad chi)^2 + (1/2) m_eff^2 chi^2
    p   = (1/3) g^{ij} T_{ij} = (1/2) chi_dot^2 - (1/6) a^{-2} (grad chi)^2 - (1/2) m_eff^2 chi^2

so that a mode contributes

    rho_k = (1/2) a^{-3} [ |x_dot - (3/2) H x|^2 + omega_k^2 |x|^2 ]
    p_k   = a^{-3} [ (1/2) |x_dot - (3/2) H x|^2 - (1/6)(k^2/a^2 + 3 m_eff^2) |x|^2 ]
    <chi^2>_k = a^{-3} |x|^2

and the sums carry ``pref = 0.1/(2 pi^2)`` exactly as in v2.1-v2.4, so the numbers are comparable
with the earlier phases.
"""
from __future__ import annotations

import math
from pathlib import Path

import mpmath as mp
import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
import ptum_v23_lib as V
import ptum_v24_lib as W24
from ptum_v23_jets import Jet

ROOT = Path("validation/v2.5_local_quantum_observables")
RAW = ROOT / "raw"
BOUNDARIES = dict(C.BOUNDARIES) if isinstance(C.BOUNDARIES, dict) else {"boundaries": C.BOUNDARIES}


def record(k_max: float = 96.0, n_modes: int = 641, ic_order: int = 2, t_end: float = 16.0,
           ic_data: dict | None = None, rtol: float = 1e-10, n_points: int = 401) -> dict:
    """One coupled background + modes run on a chosen grid."""
    k = np.linspace(0.05, k_max, n_modes)
    cfg = dict(L.BASE)
    cfg["t_end_omega"] = t_end
    return L.integrate_modes(k, ic_order=ic_order, ic_data=ic_data, rtol=rtol,
                             n_output_points=n_points, **cfg)


def state_data(rec: dict, order: int | None, idx: int) -> dict:
    """Initial data of an adiabatic state of the requested order (``None`` = the producer's)."""
    i = idx % rec["t"].size
    t = rec["t"]
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](t[i]))
    a = A.v
    H = float((A.deriv() / A).v)
    k = rec["k"]
    W = np.empty(k.size)
    W1 = np.empty(k.size)
    for j, kk in enumerate(k):
        w = (V.omega_jet(float(kk), A, P, rec["m_chi"], rec["g"], gp) if order is None
             else V.w_orders(float(kk), A, P, rec["m_chi"], rec["g"], order, gp))
        W[j], W1[j] = w.v, w.deriv().v
    chi, chid = V.ic_from_reference(k, a, H, W, W1)
    return {"chi": chi, "chid": chid, "W": W, "W1": W1, "a": a, "H": H}


def adiabatic_parameter(k: np.ndarray, a: float, H: float, phi: float, phid: float,
                        meff2: float, g: float, gp: float) -> np.ndarray:
    """Per-mode adiabatic parameter ``eps1 = |omega_dot|/omega^2``.

    It decides where the adiabatic series can be used at all: the optimal truncation order is of order
    ``1/eps1``, so a subtraction at order n is only meaningful where ``eps1 < 1/n``. Below that the
    "adiabatic reference" is not a reference, and subtracting it would inject a spurious finite term.
    """
    f = (k / a) ** 2
    omega = np.sqrt(f + meff2)
    dmu = 4.0 * g * gp * phi * phid
    omega_dot = (-2.0 * H * f + dmu) / (2.0 * omega)
    return np.abs(omega_dot) / omega ** 2


def smooth_weight(eps1: np.ndarray, eps_c: float = 0.2, width: float = 0.5) -> np.ndarray:
    """Smooth switch: one where the adiabatic series is usable, zero where it is not."""
    return 0.5 * (1.0 - np.tanh((np.log(np.maximum(eps1, 1e-300)) - math.log(eps_c)) / width))


def mode_data(rec: dict, idx: int, order: int, eps_c: float | None = 0.2,
              width: float = 0.5) -> dict:
    """Per-mode rho, p and <chi^2> for the evolved state and for the comparison states.

    The subtraction is split into two pieces:

    * the leading (order-0) adiabatic piece is subtracted at every k. It is the vacuum energy
      ``omega/(2 a^3)`` per mode, which is what the cosmological-constant counterterm removes;
    * the higher-order corrections ``rho_a^(N) - rho_a^(0)`` are subtracted only where the adiabatic
      series is usable, i.e. where ``eps1 = |omega_dot|/omega^2`` is below ``eps_c``. The optimal
      truncation order is of order ``1/eps1``; subtracting a term beyond it would inject a spurious
      finite piece, which is exactly what a naive subtraction at all k does at low k.
    """
    i = idx % rec["t"].size
    t = rec["t"]
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](t[i]))
    a = A.v
    H = float((A.deriv() / A).v)
    k = rec["k"]
    x = rec["x"][:, i]
    xd = rec["x_dot"][:, i]
    pref = rec["phase_pref"]
    phi = P.v
    meff2 = rec["m_chi"] ** 2 + 2.0 * rec["g"] * gp * phi ** 2
    d = xd - 1.5 * H * x
    omega = np.sqrt((k / a) ** 2 + meff2)
    rho_s = 0.5 * a ** -3 * (np.abs(d) ** 2 + omega ** 2 * np.abs(x) ** 2)
    p_s = a ** -3 * (0.5 * np.abs(d) ** 2 - (k ** 2 / a ** 2 + 3.0 * meff2) * np.abs(x) ** 2 / 6.0)
    chi2_s = a ** -3 * np.abs(x) ** 2

    def comparison(order_requested: int) -> dict:
        Wv = np.empty(k.size)
        W1 = np.empty(k.size)
        for j, kk in enumerate(k):
            w = V.w_orders(float(kk), A, P, rec["m_chi"], rec["g"], order_requested, gp)
            Wv[j] = w.v
            W1[j] = w.deriv().v
        amp2 = 1.0 / (2.0 * Wv)
        dad = np.abs(-1j * Wv - W1 / (2.0 * Wv) - 1.5 * H) ** 2
        return {"W": Wv, "W1": W1, "amp2": amp2,
                "rho": 0.5 * a ** -3 * amp2 * (dad + omega ** 2),
                "p": a ** -3 * amp2 * (0.5 * dad - (k ** 2 / a ** 2 + 3.0 * meff2) / 6.0),
                "chi2": a ** -3 * amp2}

    c0 = comparison(0)
    cN = c0 if order == 0 else comparison(order)
    eps1 = adiabatic_parameter(k, a, H, phi, float(np.interp(t[i], t, rec["phid"])),
                               meff2, rec["g"], gp)
    weight = np.ones_like(k) if eps_c is None else smooth_weight(eps1, eps_c, width)
    d_rho = rho_s - c0["rho"] - weight * (cN["rho"] - c0["rho"])
    d_p = p_s - c0["p"] - weight * (cN["p"] - c0["p"])
    d_chi2 = chi2_s - c0["chi2"] - weight * (cN["chi2"] - c0["chi2"])

    def total(q):
        return float(pref * np.sum(rec["wk"] * k ** 2 * q))

    md = {"k": k, "wk": rec["wk"], "pref": pref, "t": float(t[i]), "a": float(a), "H": float(H),
          "phi": float(phi), "meff2": float(meff2), "omega": omega, "W": cN["W"],
          "eps1": eps1, "weight": weight,
          "rho_s": rho_s, "p_s": p_s, "chi2_s": chi2_s,
          "rho_a": cN["rho"], "p_a": cN["p"], "chi2_a": cN["chi2"],
          "rho_a0": c0["rho"], "p_a0": c0["p"], "chi2_a0": c0["chi2"],
          "d_rho": d_rho, "d_p": d_p, "d_chi2": d_chi2,
          "rho_ren": total(d_rho), "p_ren": total(d_p), "chi2_ren": total(d_chi2),
          "rho_unsub": total(rho_s), "chi2_unsub": total(chi2_s)}
    # cancellation factor: how many times larger the summand is than its difference. This is the
    # condition number of the point-split density and it decides whether a value is resolvable at all.
    def cond(src, sub, diff):
        num = abs(total(np.abs(src))) + abs(total(np.abs(sub)))
        den = abs(total(diff))
        return float(num / den) if den > 0 else float("inf")

    md["cond"] = {"rho": cond(rho_s, c0["rho"], d_rho), "p": cond(p_s, c0["p"], d_p),
                  "chi2": cond(chi2_s, c0["chi2"], d_chi2)}
    return md


def split_sum(md: dict, k_c: float, which: str = "rho") -> float:
    """IR/UV split prescription, used as a cross-check on the smooth switch.

    Below the split point the mode sum is finite and is kept unsubtracted; above it the adiabatic
    comparison is subtracted. Unlike the switch this one is not the physical prescription — the
    leading vacuum piece has to be removed at every k — so it is reported only as a diagnostic of how
    much the low-k treatment matters.
    """
    k = md["k"]
    src = {"rho": md["rho_s"], "p": md["p_s"], "chi2": md["chi2_s"]}[which]
    m_lo = k < k_c
    m_hi = ~m_lo
    val = float(np.sum(md["wk"][m_lo] * k[m_lo] ** 2 * src[m_lo]))
    val += float(np.sum(md["wk"][m_hi] * k[m_hi] ** 2 * (src[m_hi] - md[which + "_a"][m_hi])))
    return float(md["pref"] * val)


def observables(rec: dict, idx: int, order: int, k_cuts=(24.0, 48.0, 96.0),
                eps_c: float | None = 0.2) -> dict:
    """Point-split sums with a cutoff ladder over ``k_cuts`` and the smooth-window subtraction."""
    md = mode_data(rec, idx, order, eps_c=eps_c)
    k = md["k"]
    wk = md["wk"]
    lad = {}
    for cut in k_cuts:
        m = k <= cut
        lad[f"{cut:g}"] = {
            "rho": float(md["pref"] * np.sum(wk[m] * k[m] ** 2 * md["d_rho"][m])),
            "p": float(md["pref"] * np.sum(wk[m] * k[m] ** 2 * md["d_p"][m])),
            "chi2": float(md["pref"] * np.sum(wk[m] * k[m] ** 2 * md["d_chi2"][m]))}
    cuts = sorted(k_cuts)
    trend = {}
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        a_ = lad[f"{lo:g}"]
        b_ = lad[f"{hi:g}"]
        trend[f"{lo:g}->{hi:g}"] = {q: b_[q] - a_[q] for q in ("rho", "p", "chi2")}
    split = {f"{kc:g}": {"rho": split_sum(md, kc, "rho"), "p": split_sum(md, kc, "p"),
                         "chi2": split_sum(md, kc, "chi2")}
             for kc in (1.0, 2.0, 4.0, 8.0)}
    return {"t": md["t"], "a": md["a"], "H": md["H"], "meff2": md["meff2"],
            "ladder": lad, "increments": trend, "split": split, "cond": md["cond"],
            "rho_ren": md["rho_ren"], "p_ren": md["p_ren"], "chi2_ren": md["chi2_ren"],
            "rho_unsub": md["rho_unsub"], "chi2_unsub": md["chi2_unsub"],
            "eps1_median": float(np.median(md["eps1"])),
            "fraction_switched_off": float(np.mean(md["weight"] < 0.5)),
            "state": md}


def conservation(rec: dict, order: int, n_times: int = 41, k_cuts=(24.0, 48.0, 96.0),
                 eps_c: float | None = 0.2) -> dict:
    """Independent pieces of ``rho_dot + 3H(rho+p) = (1/2) meff2_dot <chi^2>``.

    Every piece is computed from its own mode sum; the time derivative is taken on the observable, not
    on the integrand, so an error in the algebra cannot cancel by construction.
    """
    t = rec["t"]
    idx = np.unique(np.linspace(0, t.size - 1, n_times).astype(int))
    rows = {"t": [], "rho": [], "p": [], "chi2": []}
    for i in idx:
        o = observables(rec, int(i), order, k_cuts=k_cuts, eps_c=eps_c)
        rows["t"].append(o["t"])
        rows["rho"].append(o["rho_ren"])
        rows["p"].append(o["p_ren"])
        rows["chi2"].append(o["chi2_ren"])
    for key in ("t", "rho", "p", "chi2"):
        rows[key] = np.array(rows[key])
    a = np.interp(rows["t"], t, rec["a"])
    H = np.interp(rows["t"], t, rec["H"])
    bg = L.background_scalars(rec)
    phi = np.interp(rows["t"], t, np.array([c[0] for c in bg["parr"]]))
    phid = np.interp(rows["t"], t, np.array([c[1] for c in bg["parr"]]))
    gp = np.array([float(rec["g_profile"](z)) for z in rows["t"]])
    meff2 = rec["m_chi"] ** 2 + 2.0 * rec["g"] * gp * phi ** 2
    meff2_dot = 4.0 * rec["g"] * gp * phi * phid
    rho_dot = np.gradient(rows["rho"], rows["t"])
    lhs = rho_dot + 3.0 * H * (rows["rho"] + rows["p"])
    source = 0.5 * meff2_dot * rows["chi2"]
    resid = lhs - source
    scale = max(np.max(np.abs(lhs)), 1e-300)
    return {"t": rows["t"].tolist(), "rho": rows["rho"].tolist(), "p": rows["p"].tolist(),
            "chi2": rows["chi2"].tolist(), "lhs": lhs.tolist(), "source": source.tolist(),
            "residual": resid.tolist(),
            "residual_max": float(np.max(np.abs(resid))),
            "lhs_max": float(np.max(np.abs(lhs))),
            "relative_residual": float(np.max(np.abs(resid)) / scale),
            "a": a.tolist(), "H": H.tolist(), "meff2": meff2.tolist(),
            "meff2_dot": meff2_dot.tolist()}


# --------------------------------------------------------------------------- #
# exact de Sitter model (arbitrary precision)
# --------------------------------------------------------------------------- #
# Model: a = e^{H s} with H = 1, and Omega^2(s) = K^2 e^{-2s} + c with a *constant* c. This is exactly
# the x-variable frequency of a free field in de Sitter with c = m^2 - (9/4) H^2, so the adiabatic
# series and the closed-form solution solve the same equation, which is what makes the comparison
# between them meaningful.
DS_H = 1.0


def ds_c(m: float, H: float = DS_H) -> float:
    """``c = m^2 - (9/4) H^2``: the constant part of ``Omega^2`` in the x variable."""
    return m ** 2 - 2.25 * H ** 2


def ds_omega_sq_series(K, c, n: int, s0=0.0, prec: bool = True):
    """Taylor coefficients of ``Omega^2(s) = K^2 e^{-2(s-s0)} + c`` about ``s0``.

    With ``prec=True`` the arithmetic is done in ``mpmath`` numbers, so the only floor left in the
    comparison is the working precision of the caller (``mp.mp.dps``), not double precision.
    """
    if prec:
        z, o = mp.mpf(0), mp.mpf(1)
        return W24.exp_neg_2s(n, z, o).scale(mp.mpf(K) ** 2) + W24.Series.const(mp.mpf(c), n, z, o)
    return W24.exp_neg_2s(n, 0.0, 1.0).scale(K ** 2) + W24.Series.const(c, n, 0.0, 1.0)


def exact_de_sitter(K, m, s, H: float = DS_H):
    """Closed-form positive-frequency solution of ``x'' + (K^2 e^{-2s} + c) x = 0``.

    With ``z = K e^{-s} / H`` and ``nu = sqrt(9/4 - m^2/H^2)`` the solutions are ``sqrt(z) H_nu^(1,2)(z)``;
    the positive-frequency one is ``sqrt(z) H_nu^(1)(z)`` for this sign convention: with
    ``z = K e^{-H s}/H`` we have ``dz/ds = -H z``, and ``H^(1)`` is the branch that gives a *negative*
    imaginary part for the positive-frequency solution. The returned solution is normalised so that
    ``x^* x' - x x'^* = -i`` (checked in the tests and in ``section_3_two_constructions``).
    """
    mp.mp.dps = 30
    K, m, H, s = mp.mpf(K), mp.mpf(m), mp.mpf(H), mp.mpf(s)
    nu = mp.sqrt(mp.mpf(9) / 4 - (m / H) ** 2)
    z = K * mp.e ** (-H * s) / H
    f = lambda zz: mp.sqrt(zz) * mp.hankel1(nu, zz)
    x = f(z)
    dxdz = mp.diff(f, z)
    xd = dxdz * (-z * H)                       # dz/ds = -z H
    w = mp.conj(x) * xd - x * mp.conj(xd)
    scale = 1 / mp.sqrt(-w / 1j)
    return x * scale, xd * scale


def exact_de_sitter_amplitude(K, m, s, H: float = DS_H):
    x, _ = exact_de_sitter(K, m, s, H)
    return abs(x)


def optimal_truncation(K, m, s: float = 0.0, c=None, n_orders: int = 16, n_terms: int = 90,
                       H: float = DS_H) -> dict:
    """Adiabatic partial sums in the same model, with the optimal truncation identified."""
    mp.mp.dps = 30
    if c is None:
        c = ds_c(m, H)
    om2 = ds_omega_sq_series(K, c, n_terms, s)
    ser = W24.adiabatic_series(om2, n_orders)
    vals = [q.c[0] for q in ser if q is not None]
    diffs = [abs(vals[i + 2] - vals[i]) for i in range(len(vals) - 2)]
    best = min(range(len(diffs)), key=lambda i: diffs[i]) if diffs else 0
    return {"W": vals, "best_order": 2 * best,
            "min_difference": diffs[best] if diffs else None, "W_opt": vals[best]}


def truncation_deficit(K, m, s: float = 0.0, c=None, n_orders: int = 16, H: float = DS_H) -> dict:
    """Amplitude deficit of each finite-order state against the exact solution."""
    opt = optimal_truncation(K, m, s=s, c=c, n_orders=n_orders, H=H)
    xa = exact_de_sitter_amplitude(K, m, s, H)
    out = {}
    for j, W in enumerate(opt["W"]):
        # |chi| = (1/(2 W))^{1/2} for the truncation; the exact amplitude is |x_exact|
        out[f"order_{2 * j}"] = float(mp.mpf(1) / (mp.sqrt(2 * W) * xa) - 1)
    out["optimal_order"] = opt["best_order"]
    out["optimal_deficit"] = float(mp.mpf(1) / (mp.sqrt(2 * opt["W_opt"]) * xa) - 1)
    return out


def write25(name: str, payload: dict) -> str:
    return C.write_json(ROOT / name, payload)


def raw25(name: str, payload: dict) -> str:
    return C.write_json(RAW / name, payload)
