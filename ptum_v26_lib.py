#!/usr/bin/env python3
"""v2.6 — renormalisation stability, conservation and scheme dependence.

The v2.5 package defined the renormalised stress tensor but could not certify it: the point-split sum is
a difference of two large mode sums, the window threshold was justified only by the first adiabatic
parameter, and the conservation residual came out at order unity without being decomposed. v2.6 does three
things to that machinery, and nothing else:

* an **independent implementation** of the same sums (``v26`` below) which reuses the *background* record
  and the *mode functions* of the production run but not its subtraction code, its window code or its sum
  code. Independence is thereby limited to those three parts and is stated as such;
* a **second window criterion** (``convergence``) which uses the measured convergence of the adiabatic
  series at each mode instead of the single parameter ``eps1``. The v2.5 criterion cannot see the
  interpolation noise that made W_2 and W_4 meaningless at low k, because that noise does not move eps1;
* an **algebraic decomposition of the conservation residual** into a piece that depends only on the
  adiabatic reference (a scheme term, computable without the state) and a piece that depends on the state
  (a numerical term). The point is to answer the v2.5 question "the residual is not one thing" with a
  number for each part.

Conventions are v2.5's, quoted rather than redefined: ``(+,-,-,-)``, ``ds^2 = dt^2 - a^2 dx^2``,
``rho_k = (1/2) a^{-3}[|x_dot - (3/2)H x|^2 + omega^2 |x|^2]``,
``p_k = a^{-3}[(1/2)|x_dot - (3/2)H x|^2 - (k^2/a^2 + 3 meff2)|x|^2/6]``, ``<chi^2>_k = a^{-3}|x|^2``,
``pref = 0.1/(2 pi^2)``.

Written in Turkish only where the reader is Turkish; the machine-readable keys are English and stable.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
import ptum_v23_lib as V
from ptum_v23_jets import Jet

ROOT = Path("validation/v2.6_renormalization_stability_audit")
RAW = ROOT / "raw"
BOUNDARIES = dict(C.BOUNDARIES) if isinstance(C.BOUNDARIES, dict) else {"boundaries": C.BOUNDARIES}

# the v2.5 reference configuration, reproduced exactly so that the two phases are comparable
K_MIN, K_MAX, N_MODES = 0.05, 96.0, 961
T_END, N_POINTS = 16.0, 401
EPS_C, WIDTH = 0.2, 0.5
RTOL = 1e-10
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0)


def write26(name: str, payload: dict) -> str:
    return C.write_json(ROOT / name, payload)


def raw26(name: str, payload: dict) -> str:
    return C.write_json(RAW / name, payload)


def raw_npz(name: str, **arrays) -> str:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / name
    np.savez_compressed(path, **arrays)
    return C.sha256_file(path)


# --------------------------------------------------------------------------- #
# the background: the same one v2.5 used, so that only the recipe moves
# --------------------------------------------------------------------------- #
def background_reference(n_modes: int = 321, k_max: float = 32.0) -> dict:
    """The v2.5 prescribed background: one coupled run, then the modes are solved on top of it."""
    cfg = dict(L.BASE)
    cfg.pop("t_end_omega", None)
    rec = L.integrate_modes(np.linspace(0.05, k_max, n_modes), ic_order=2, **cfg)
    return {"t": rec["t"], "a": rec["a"], "phi": rec["phi"], "phid": rec["phid"], "H": rec["H"]}


def modes_on(bg: dict, k_min: float = K_MIN, k_max: float = K_MAX, n_modes: int = N_MODES,
             ic_order: int = 2, rtol: float = RTOL, n_points: int = N_POINTS,
             ic_data: dict | None = None) -> dict:
    k = np.linspace(k_min, k_max, n_modes)
    kw = {"modes_only_background": bg, "n_output_points": n_points, "rtol": rtol}
    if ic_data is None:
        return L.integrate_modes(k, ic_order=ic_order, **kw)
    return L.integrate_modes(k, ic_order=ic_order, ic_data=ic_data, **kw)


# --------------------------------------------------------------------------- #
# windows
# --------------------------------------------------------------------------- #
def eps1_window(eps1: np.ndarray, eps_c: float = EPS_C, width: float = WIDTH) -> np.ndarray:
    """v2.5's criterion, re-implemented here so that v2.6 has its own copy to test."""
    return 0.5 * (1.0 - np.tanh((np.log(np.maximum(eps1, 1e-300)) - math.log(eps_c)) / width))


def convergence_window(ratios: np.ndarray, r_c: float = 0.5, width: float = 0.5) -> np.ndarray:
    """Second criterion: the series must *measurably* converge, order by order.

    ``ratios`` is ``|W_N - W_{N-2}| / W_N`` for the highest pair of orders used. If the last correction
    relative to the value is below ``r_c`` the reference is a reference; if it is above, the series has
    stopped converging and the "adiabatic" state is not one.
    """
    rr = np.maximum(ratios, 1e-300)
    return 0.5 * (1.0 - np.tanh((np.log(rr) - math.log(r_c)) / width))


# --------------------------------------------------------------------------- #
# per-mode data, written independently of ptum_v25_lib
# --------------------------------------------------------------------------- #
def per_mode(rec: dict, idx: int, order: int = 4, eps_c: float = EPS_C, width: float = WIDTH,
             window: str = "eps1", r_c: float = 0.5) -> dict:
    i = int(idx) % rec["t"].size
    t = rec["t"]
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](t[i]))
    a = float(A.v)
    H = float((A.deriv() / A).v)
    k = rec["k"]
    x = rec["x"][:, i]
    xd = rec["x_dot"][:, i]
    phi = float(P.v)
    phid = float(np.interp(t[i], t, rec["phid"]))
    meff2 = rec["m_chi"] ** 2 + 2.0 * rec["g"] * gp * phi ** 2
    d = xd - 1.5 * H * x
    f = (k / a) ** 2
    omega = np.sqrt(f + meff2)

    rho_s = 0.5 * a ** -3 * (np.abs(d) ** 2 + omega ** 2 * np.abs(x) ** 2)
    p_s = a ** -3 * (0.5 * np.abs(d) ** 2 - (f + 3.0 * meff2) * np.abs(x) ** 2 / 6.0)
    chi2_s = a ** -3 * np.abs(x) ** 2

    def reference(order_n: int) -> dict:
        W = np.empty(k.size)
        W1 = np.empty(k.size)
        for j, kk in enumerate(k):
            w = V.w_orders(float(kk), A, P, rec["m_chi"], rec["g"], order_n, gp)
            W[j] = w.v
            W1[j] = w.deriv().v
        amp2 = 1.0 / (2.0 * W)
        dad = np.abs(-1j * W - W1 / (2.0 * W) - 1.5 * H) ** 2
        return {"W": W, "W1": W1, "amp2": amp2,
                "rho": 0.5 * a ** -3 * amp2 * (dad + omega ** 2),
                "p": a ** -3 * amp2 * (0.5 * dad - (f + 3.0 * meff2) / 6.0),
                "chi2": a ** -3 * amp2}

    ref0 = reference(0)
    refN = ref0 if order == 0 else reference(order)

    # the two window criteria
    dmu = 4.0 * rec["g"] * gp * phi * phid
    omega_dot = (-2.0 * H * f + dmu) / (2.0 * omega)
    eps1 = np.abs(omega_dot) / omega ** 2
    if window == "eps1" or order == 0:
        w = eps1_window(eps1, eps_c, width)
        criterion = "eps1"
    else:
        prev = reference(max(order - 2, 0))
        ratios = np.abs(refN["W"] - prev["W"]) / np.maximum(np.abs(refN["W"]), 1e-300)
        w = convergence_window(ratios, r_c, width)
        criterion = "convergence"

    d_rho = rho_s - ref0["rho"] - w * (refN["rho"] - ref0["rho"])
    d_p = p_s - ref0["p"] - w * (refN["p"] - ref0["p"])
    d_chi2 = chi2_s - ref0["chi2"] - w * (refN["chi2"] - ref0["chi2"])

    pref = rec["phase_pref"]
    wk = rec["wk"]

    def total(q, mask=None):
        if mask is None:
            return float(pref * np.sum(wk * k ** 2 * q))
        return float(pref * np.sum(wk[mask] * k[mask] ** 2 * q[mask]))

    def cond(src, sub, diff):
        num = abs(total(np.abs(src))) + abs(total(np.abs(sub)))
        den = abs(total(diff))
        return float(num / den) if den > 0 else float("inf")

    # diagnostics of the scheme itself
    mass_N = total(w * (refN["rho"] - ref0["rho"]))
    mass_all = total(refN["rho"] - ref0["rho"])
    window_mass = (abs(mass_all) - abs(mass_N)) / abs(mass_all) if mass_all else 0.0
    inside = w > 0.5
    return {
        "t": float(t[i]), "a": a, "H": H, "phi": phi, "meff2": meff2,
        "k": k, "wk": wk, "pref": pref, "omega": omega, "eps1": eps1,
        "W": refN["W"], "weight": w, "criterion": criterion,
        "rho_s": rho_s, "p_s": p_s, "chi2_s": chi2_s,
        "rho_a0": ref0["rho"], "p_a0": ref0["p"], "chi2_a0": ref0["chi2"],
        "rho_aN": refN["rho"], "p_aN": refN["p"], "chi2_aN": refN["chi2"],
        "d_rho": d_rho, "d_p": d_p, "d_chi2": d_chi2,
        "rho_ren": total(d_rho), "p_ren": total(d_p), "chi2_ren": total(d_chi2),
        "rho_unsub": total(rho_s),
        "cond": {"rho": cond(rho_s, ref0["rho"], d_rho),
                 "p": cond(p_s, ref0["p"], d_p),
                 "chi2": cond(chi2_s, ref0["chi2"], d_chi2)},
        "window_mass_fraction": float(window_mass),
        "subtraction_share": float(abs(mass_N) / abs(total(d_rho))) if total(d_rho) else None,
        "valid_k_range": ([float(k[inside].min()), float(k[inside].max())] if inside.any()
                          else [None, None]),
        "fraction_outside_window": float(np.mean(~inside)),
    }


def observables(rec: dict, idx: int, order: int = 4, k_cuts=(24.0, 48.0, 96.0),
                eps_c: float = EPS_C, width: float = WIDTH, window: str = "eps1",
                r_c: float = 0.5) -> dict:
    md = per_mode(rec, idx, order, eps_c, width, window, r_c)
    k, wk, pref = md["k"], md["wk"], md["pref"]
    ladder = {}
    for cut in k_cuts:
        m = k <= cut
        ladder[f"{cut:g}"] = {
            "rho": float(pref * np.sum(wk[m] * k[m] ** 2 * md["d_rho"][m])),
            "p": float(pref * np.sum(wk[m] * k[m] ** 2 * md["d_p"][m])),
            "chi2": float(pref * np.sum(wk[m] * k[m] ** 2 * md["d_chi2"][m]))}
    cuts = sorted(k_cuts)
    increments = {f"{lo:g}->{hi:g}": {q: ladder[f"{hi:g}"][q] - ladder[f"{lo:g}"][q]
                                      for q in ("rho", "p", "chi2")}
                  for lo, hi in zip(cuts[:-1], cuts[1:])}
    return {"t": md["t"], "a": md["a"], "H": md["H"], "rho_ren": md["rho_ren"],
            "p_ren": md["p_ren"], "chi2_ren": md["chi2_ren"],
            "cond": md["cond"], "ladder": ladder, "increments": increments,
            "window_mass_fraction": md["window_mass_fraction"],
            "subtraction_share": md["subtraction_share"],
            "valid_k_range": md["valid_k_range"],
            "fraction_outside_window": md["fraction_outside_window"],
            "criterion": md["criterion"], "state": md}


# --------------------------------------------------------------------------- #
# conservation: measured residual and its algebraic decomposition
# --------------------------------------------------------------------------- #
def analytic_state_defect(rec: dict, idx: int) -> dict:
    """Per-mode ``rho_dot + 3H(rho+p) - (1/2) meff2_dot chi2`` with the time derivative taken from the
    equation of motion instead of a finite difference.

    In the ``x = a^{3/2} chi`` variable the mode equation is

        x'' = (1.5 H_dot + 2.25 H^2 - omega^2) x

    (the friction term is absorbed by the rescaling), so ``rho_dot`` is available in closed form and the
    identity can be tested at the accuracy of the integrator rather than at the accuracy of the output grid.
    This is the only form in which the identity can be tested at high k: a finite difference over an output
    step aliases the 2 omega oscillation of every mode with omega dt > 1.
    """
    from ptum_v23_jets import Jet as _Jet
    md = per_mode(rec, idx, 0)
    i = int(idx) % rec["t"].size
    t = rec["t"]
    k, a, H, mu2 = md["k"], md["a"], md["H"], md["meff2"]
    f = (k / a) ** 2
    om2 = f + mu2
    x = rec["x"][:, i]
    xd = rec["x_dot"][:, i]
    A = _Jet(tuple(L.background_scalars(rec)["arr"][i]))
    Hd = float((A.deriv().deriv() / A - (A.deriv() / A) * (A.deriv() / A)).v)
    xdd = (1.5 * Hd + 2.25 * H ** 2 - om2) * x
    phid = float(np.interp(t[i], t, rec["phid"]))
    mudot = 4.0 * rec["g"] * md["phi"] * phid
    om2dot = -2.0 * H * f + mudot
    d = xd - 1.5 * H * x
    ddot = xdd - 1.5 * Hd * x - 1.5 * H * xd
    d2 = np.abs(d) ** 2
    d2dot = 2.0 * np.real(np.conj(d) * ddot)
    x2 = np.abs(x) ** 2
    x2dot = 2.0 * np.real(np.conj(x) * xd)
    rho = 0.5 * a ** -3 * (d2 + om2 * x2)
    rho_dot = 0.5 * (-3.0 * H * a ** -3 * (d2 + om2 * x2)
                     + a ** -3 * (d2dot + om2dot * x2 + om2 * x2dot))
    p = a ** -3 * (0.5 * d2 - (f + 3.0 * mu2) * x2 / 6.0)
    p_dot = (-3.0 * H * a ** -3 * (0.5 * d2 - (f + 3.0 * mu2) * x2 / 6.0)
             + a ** -3 * (0.5 * d2dot - ((-2.0 * H * f + 3.0 * mudot) * x2
                                         + (f + 3.0 * mu2) * x2dot) / 6.0))
    chi2 = a ** -3 * x2
    chi2_dot = -3.0 * H * a ** -3 * x2 + a ** -3 * x2dot
    defect = rho_dot + 3.0 * H * (rho + p) - 0.5 * mudot * chi2
    natural = om2 / (2.0 * a ** 3)
    return {"t": md["t"], "defect": defect, "natural": natural,
            "weighted_sum": float(md["pref"] * np.sum(md["wk"] * k ** 2 * defect)),
            "max_relative_to_natural": float(np.max(np.abs(defect) / natural))}


def conservation(rec: dict, order: int = 4, n_times: int = 81, k_cuts=(96.0,),
                 eps_c: float = EPS_C, width: float = WIDTH, window: str = "eps1",
                 r_c: float = 0.5) -> dict:
    """Measure ``rho_dot + 3H(rho+p) - (1/2) meff2_dot <chi^2>`` and split it exactly.

    With ``Delta_X = X_aN - X_a0`` and the window ``w(t,k)``,

        rho_ren = int k^2 [ rho_s - rho_a0 - w Delta_rho ]

    so, using the same discrete operators on both sides,

        residual   = -S_ref - S_window + numerical ,
        S_ref      = int k^2 { [rho_dot_a0 + 3H(rho_a0+p_a0) - (1/2) meff2_dot chi2_a0]
                               + w [Delta_rho_dot + 3H Delta(rho+p) - (1/2) meff2_dot Delta_chi2] } ,
        S_window   = int k^2 w_dot Delta_rho .

    ``S_ref`` and ``S_window`` are properties of the subtraction: they contain no state. ``numerical`` is
    what is left after the two scheme terms are removed; in exact arithmetic it is zero, so it measures the
    integration and differentiation error of the identity, not a physical non-conservation.
    """
    t = rec["t"]
    idx = np.unique(np.linspace(0, t.size - 1, int(n_times)).astype(int))
    times, w_list, deltas, ref0 = [], [], [], []
    rho_list, p_list, chi2_list = [], [], []
    for i in idx:
        md = per_mode(rec, int(i), order, eps_c=eps_c, width=width, window=window, r_c=r_c)
        times.append(md["t"])
        rho_list.append(md["rho_ren"])
        p_list.append(md["p_ren"])
        chi2_list.append(md["chi2_ren"])
        w_list.append(md["weight"])
        deltas.append({"rho": md["rho_aN"] - md["rho_a0"],
                       "p": md["p_aN"] - md["p_a0"],
                       "chi2": md["chi2_aN"] - md["chi2_a0"]})
        ref0.append({"rho": md["rho_a0"], "p": md["p_a0"], "chi2": md["chi2_a0"]})
    times = np.asarray(times)
    k, wk, pref = rec["k"], rec["wk"], float(rec["phase_pref"])
    kfac = wk[None, :] * k[None, :] ** 2

    rho = np.asarray(rho_list)
    p = np.asarray(p_list)
    chi2 = np.asarray(chi2_list)

    H = np.asarray([float(np.interp(z, t, rec["H"])) for z in times])
    a = np.asarray([float(np.interp(z, t, rec["a"])) for z in times])
    bg = L.background_scalars(rec)
    phi = np.interp(times, t, np.asarray([c[0] for c in bg["parr"]]))
    phid = np.interp(times, t, np.asarray([c[1] for c in bg["parr"]]))
    gp = np.asarray([float(rec["g_profile"](z)) for z in times])
    meff2_dot = 4.0 * rec["g"] * gp * phi * phid

    state_defect = [analytic_state_defect(rec, int(i)) for i in idx]
    state_identity = np.asarray([d["weighted_sum"] for d in state_defect])
    state_identity_max = float(max(d["max_relative_to_natural"] for d in state_defect))
    rho_dot = np.gradient(rho, times)
    lhs = rho_dot + 3.0 * H * (rho + p)
    source = 0.5 * meff2_dot * chi2
    residual = lhs - source

    wmat = np.asarray(w_list)
    r0_rho = np.asarray([r["rho"] for r in ref0])
    r0_p = np.asarray([r["p"] for r in ref0])
    r0_chi2 = np.asarray([r["chi2"] for r in ref0])
    d_rho = np.asarray([d["rho"] for d in deltas])
    d_p = np.asarray([d["p"] for d in deltas])
    d_chi2 = np.asarray([d["chi2"] for d in deltas])

    r0_defect_k = (np.gradient(r0_rho, times, axis=0)
                   + 3.0 * H[:, None] * (r0_rho + r0_p)
                   - 0.5 * meff2_dot[:, None] * r0_chi2)
    win_defect_k = (np.gradient(d_rho, times, axis=0)
                    + 3.0 * H[:, None] * (d_rho + d_p)
                    - 0.5 * meff2_dot[:, None] * d_chi2)
    w_dot = np.gradient(wmat, times, axis=0)
    S_ref = pref * np.sum(kfac * (r0_defect_k + wmat * win_defect_k), axis=1)
    S_window = pref * np.sum(kfac * w_dot * d_rho, axis=1)
    numerical = residual + S_ref + S_window
    scale = max(float(np.max(np.abs(lhs))), 1e-300)
    return {
        "t": times.tolist(), "rho": rho.tolist(), "p": p.tolist(), "chi2": chi2.tolist(),
        "H": H.tolist(), "a": a.tolist(), "lhs": lhs.tolist(), "source": source.tolist(),
        "residual": residual.tolist(), "S_ref": S_ref.tolist(), "S_window": S_window.tolist(),
        "numerical": numerical.tolist(), "meff2_dot": meff2_dot.tolist(),
        "residual_max": float(np.max(np.abs(residual))),
        "S_ref_max": float(np.max(np.abs(S_ref))),
        "S_window_max": float(np.max(np.abs(S_window))),
        "numerical_max": float(np.max(np.abs(numerical))),
        "lhs_max": scale,
        "relative_residual": float(np.max(np.abs(residual)) / scale),
        "relative_S_ref": float(np.max(np.abs(S_ref)) / scale),
        "relative_S_window": float(np.max(np.abs(S_window)) / scale),
        "relative_numerical": float(np.max(np.abs(numerical)) / scale),
        "numerical_share_of_residual": (float(np.max(np.abs(numerical)))
                                        / max(float(np.max(np.abs(residual))), 1e-300)),
        "state_identity_weighted": state_identity.tolist(),
        "state_identity_max_relative": state_identity_max,
        "state_identity_weighted_max": float(np.max(np.abs(state_identity))),
        "residual_predicted": (-(S_ref + S_window)).tolist(),
        "residual_predicted_max": float(np.max(np.abs(S_ref + S_window))),
        "residual_fd_vs_predicted": float(np.max(np.abs(residual + S_ref + S_window))),
        "fd_aliasing_share": (float(np.max(np.abs(residual + S_ref + S_window)))
                              / max(float(np.max(np.abs(S_ref + S_window))), 1e-300)),
        "relative_predicted": float(np.max(np.abs(S_ref + S_window)) / scale),
        "n_times": int(n_times),
    }


# --------------------------------------------------------------------------- #
# independent route: conformal time, a different integrator, an analytic order-0 reference
# --------------------------------------------------------------------------- #
def independent_modes(bg: dict, n_points: int = 401, ic_from: dict | None = None) -> dict:
    """Second route to the *same* mode functions, in the ``chi`` variable and with a different integrator.

    Differences from the production route, stated so that the independence is not oversold:

    * the integrated variable is ``chi`` itself (production integrates ``x = a^{3/2} chi``), so the friction
      term is ``3H`` here and absent there — a different equation, not a rescaling of the same one;
    * the integrator is ``LSODA`` (variable-order Adams/BDF switch) rather than ``DOP853``;
    * the initial data are converted from the production record, so the comparison isolates the integrator
      and the subtraction rather than the initial state.

    Shared and *not* independent: the background record, the definition of ``omega``, the summation weights.
    """
    from scipy.integrate import solve_ivp

    assert ic_from is not None, "the second route must start from the production initial data"
    k = np.asarray(ic_from["k"], dtype=float)
    n = k.size
    t = np.linspace(0.0, float(bg["t"][-1]), int(n_points))
    a_of_t = lambda z: float(np.interp(z, bg["t"], bg["a"]))
    H_of_t = lambda z: float(np.interp(z, bg["t"], bg["H"]))
    phi_of_t = lambda z: float(np.interp(z, bg["t"], bg["phi"]))
    a0, H0 = a_of_t(0.0), H_of_t(0.0)
    x0 = np.asarray(ic_from["x"][:, 0], dtype=complex)
    xd0 = np.asarray(ic_from["x_dot"][:, 0], dtype=complex)
    chi0 = a0 ** -1.5 * x0
    chid0 = a0 ** -1.5 * (xd0 - 1.5 * H0 * x0)

    def rhs(z, y):
        a = a_of_t(z)
        H = H_of_t(z)
        mu2 = 0.01 + 2.0 * 4.0 * phi_of_t(z) ** 2
        chi = y[:n] + 1j * y[n:2 * n]
        chid = y[2 * n:3 * n] + 1j * y[3 * n:]
        dd = -3.0 * H * chid - (k ** 2 / a ** 2 + mu2) * chi
        return np.concatenate((chid.real, chid.imag, dd.real, dd.imag))

    y0 = np.concatenate((chi0.real, chi0.imag, chid0.real, chid0.imag))
    sol = solve_ivp(rhs, (t[0], t[-1]), y0, t_eval=t, method="LSODA", rtol=1e-11, atol=1e-15)
    if not sol.success:
        raise RuntimeError(sol.message)
    chi = sol.y[:n] + 1j * sol.y[n:2 * n]
    chid = sol.y[2 * n:3 * n] + 1j * sol.y[3 * n:]
    a_grid = np.array([a_of_t(z) for z in t])
    H_grid = np.array([H_of_t(z) for z in t])
    x = chi * a_grid[None, :] ** 1.5
    x_dot = (chid + 1.5 * H_grid[None, :] * chi) * a_grid[None, :] ** 1.5
    return {"t": t, "a": a_grid, "H": H_grid,
            "phi": np.array([phi_of_t(z) for z in t]), "k": k, "x": x, "x_dot": x_dot,
            "route": "chi_lsoda"}


def analytic_order0_rho(k: np.ndarray, a: float, H: float, meff2: float, meff2_dot: float,
                        pref: float, wk: np.ndarray, x: np.ndarray, x_dot: np.ndarray) -> dict:
    """Order-0 subtraction written out by hand, without the jet recursion.

    ``W0 = omega``, ``W0_dot = omega_dot``, ``amp^2 = 1/(2 omega)`` and
    ``|d|^2 = |x_dot - 1.5 H x|^2``; with ``omega_dot = (-2H (k/a)^2 + dmu/dt)/(2 omega)`` this is the
    same quantity the production code computes at order 0, reached by a different expression.
    """
    f = (k / a) ** 2
    omega = np.sqrt(f + meff2)
    omega_dot = (-2.0 * H * f + meff2_dot) / (2.0 * omega)
    d = x_dot - 1.5 * H * x
    rho_s = 0.5 * a ** -3 * (np.abs(d) ** 2 + omega ** 2 * np.abs(x) ** 2)
    # order-0 reference: W = omega, and its derivative is *not* used at order 0 except through the phase
    amp2 = 1.0 / (2.0 * omega)
    # omega_dot from d(omega^2)/dt = -2H f + meff2_dot; the order-0 reference carries
    # omega_dot/(2 omega), exactly as in production, but written here without the jet recursion
    dad0 = np.abs(-1j * omega - omega_dot / (2.0 * omega) - 1.5 * H) ** 2
    rho_a0 = 0.5 * a ** -3 * amp2 * (dad0 + omega ** 2)
    p_a0 = a ** -3 * amp2 * (0.5 * dad0 - (f + 3.0 * meff2) / 6.0)
    chi2_a0 = a ** -3 * amp2
    return {"rho_ren": float(pref * np.sum(wk * k ** 2 * (rho_s - rho_a0))),
            "p_ren": float(pref * np.sum(wk * k ** 2 * (a ** -3 * (0.5 * np.abs(d) ** 2
                                                                   - (f + 3.0 * meff2)
                                                                   * np.abs(x) ** 2 / 6.0) - p_a0))),
            "chi2_ren": float(pref * np.sum(wk * k ** 2 * (a ** -3 * np.abs(x) ** 2 - chi2_a0)))}
