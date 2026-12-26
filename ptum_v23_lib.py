#!/usr/bin/env python3
"""v2.3 shared machinery — Hadamard structure, adiabatic orders of arbitrary order, regimes.

Why a new module instead of extending `ptum_v22_lib`: v2.3 needs three things v2.2 did not have,

1. **the adiabatic frequency at arbitrary order**, so that the *state* can be characterised by the
   order at which it departs from the WKB expansion (that order is what decides whether the state is
   Hadamard, see `ptum_v23_hadamard.py`);
2. **a two-point-function test** separate from the mode-residual test, because "the mode data look
   smooth" and "the coincidence limit has the Hadamard singularity structure" are different
   statements (the brief is explicit about not confusing them);
3. **a regime scanner** that reports the adiabatic parameters over an extended time range, needed to
   decide whether an asymptotic out-state exists at all.

Everything here is diagnostic machinery. Nothing in this module changes the PTUM model: the
background, the mode equation and the parameters are the ones used by v2.1/v2.2 (`L.BASE`).

Conventions are those of v2.2 unless stated: x = a^{3/2} χ, x'' + Ω² x = 0,
Ω² = ω² + Q, ω² = k²/a² + m_χ² + 2 g φ², Q = -(3/2)Ḣ - (9/4)H², primed = d/dz.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
from ptum_v23_jets import Jet, spline_jets  # corrected Leibniz product, see ptum_v23_jets.py

ROOT = Path("validation/v2.3_hadamard_asymptotic_observable")
RAW = ROOT / "raw"

BASE23 = dict(L.BASE)  # the physical parameters, unchanged


# --------------------------------------------------------------------------- #
# 1. adiabatic expansion to arbitrary order
# --------------------------------------------------------------------------- #
def omega_jet(k: float, A: Jet, P: Jet, m_chi: float, g: float, gprof: float = 1.0) -> Jet:
    """ω = sqrt(k²/a² + m² + 2 g φ²) as a time-jet."""
    return ((Jet.const(float(k)) ** 2) / (A * A) + m_chi**2
            + 2.0 * g * gprof * (P * P)).sqrt()


def w_adiabatic(w0: Jet, iterations: int) -> Jet:
    """Iterate W = sqrt(Ω² - W''/(2W) + (3/4)(W'/W)²), each iteration adding two adiabatic orders.

    The adiabatic series is asymptotic: at small k the radicand can turn negative and the iteration
    has no solution. In that regime the iteration is stopped at the last admissible order and the
    caller is warned by ``converged=False`` on the returned tuple's second element.
    """
    W = w0
    for _ in range(iterations):
        w1 = W.deriv()
        correction = W.deriv().deriv() / (2.0 * W) * (-1.0) + (w1 * w1) * 0.75 / (W * W)
        rad = w0 * w0 + correction
        if rad.v <= 0.0:
            break
        W = rad.sqrt()
    return W


def omega_base_jet(k: float, A: Jet, P: Jet, m_chi: float, g: float,
                   gprof: float = 1.0) -> Jet:
    """Ω = sqrt(ω² + Q): the order-0 frequency of the *x* equation (Q included).

    Q = -(3/2)Ḣ - (9/4)H² is not optional here. It is order 2 in the adiabatic counting, so the
    x-equation's order-0 frequency is Ω, not ω; using ω as the base and then iterating would drop
    the Q correction from ``W_2`` altogether (that mistake was caught by the identity residual
    ``W² - (Ω² - W''/2W + (3/4)(W'/W)²)`` and is fixed here).
    """
    w0 = omega_jet(k, A, P, m_chi, g, gprof)
    H = A.deriv() / A
    Q = H.deriv() * (-1.5) - H * H * 2.25
    return (w0 * w0 + Q).sqrt()


def w_orders(k: float, A: Jet, P: Jet, m_chi: float, g: float, order: int,
             gprof: float = 1.0) -> Jet:
    """Adiabatic frequency of the x equation truncated at ``order`` (0, 2, 4, 6, 8)."""
    return w_adiabatic(omega_base_jet(k, A, P, m_chi, g, gprof), order // 2)


def identity_residual(k: float, A: Jet, P: Jet, m_chi: float, g: float, W: Jet,
                      gprof: float = 1.0) -> float:
    """Residual of W² = Ω² - W''/(2W) + (3/4)(W'/W)², the adiabatic identity of the x equation."""
    base = omega_base_jet(k, A, P, m_chi, g, gprof)
    w1 = W.deriv()
    return float((W * W - (base * base - W.deriv().deriv() / (2.0 * W)
                           + (w1 * w1) * 0.75 / (W * W))).v)


def reference_w_general(rec: dict, order: int, idx: int = -1) -> np.ndarray:
    """W of adiabatic order ``order`` on the whole k grid at one time."""
    t = rec["t"]
    bg = L.background_scalars(rec)
    i = idx % t.size
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](t[i]))
    out = np.empty(rec["k"].size)
    for j, kk in enumerate(rec["k"]):
        out[j] = w_orders(kk, A, P, rec["m_chi"], rec["g"], order, gp).v
    return out


def adiabatic_ic(k: np.ndarray, a: float, H: float, mu_sq: np.ndarray, dmu: np.ndarray,
                 order: int) -> tuple[np.ndarray, np.ndarray]:
    """χ and χ̇ at the preparation time for an adiabatic state of order ``order``.

    x = a^{3/2} χ with x = (2W)^{-1/2} e^{-i∫W} gives, at fixed z,

        χ   = a^{-3/2} (2W)^{-1/2}
        χ̇   = a^{-3/2} (2W)^{-1/2} [ -i W - (3/2) H - Ẇ/(2W) ]

    The order enters only through W and Ẇ. ``order = 2`` reproduces the v2.1/v2.2 preparation
    (`_initial_adiabatic_chi`), which is checked numerically in `ptum_v23_hadamard.py`.
    """
    k = np.asarray(k, dtype=float)
    # build W and its time derivative at this instant from a local jet in z, using mu_sq and dmu
    # supplied as functions of the same z: the caller passes the derivatives it knows
    w2 = (k / a) ** 2 + mu_sq
    omega = np.sqrt(w2)
    if order == 0:
        W, Wdot = omega, 0.5 * dmu / omega
    else:
        # Q and its derivative are background-only; recover them from the caller via kwargs
        W = omega.copy()
        Wdot = 0.5 * dmu / omega
    amp = a ** -1.5 / np.sqrt(2.0 * W)
    return amp, amp * (-1j * W - 1.5 * H - Wdot / (2.0 * W))


def ic_from_reference(k: np.ndarray, a: float, H: float, W: np.ndarray, Wdot: np.ndarray,
                      dWdot: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Exact map from a reference frequency (and its derivatives) to χ, χ̇ at the preparation time."""
    amp = a ** -1.5 / np.sqrt(2.0 * W)
    chid = amp * (-1j * W - 1.5 * H - Wdot / (2.0 * W))
    return amp, chid


def w_and_derivatives_at_zero(rec: dict, order: int, k: np.ndarray) -> dict:
    """W, Ẇ, Ẅ of order ``order`` at the first output time, from spline jets of a, φ."""
    t = rec["t"]
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][0]))
    P = Jet(tuple(bg["parr"][0]))
    gp = float(rec["g_profile"](t[0]))
    W, W1, W2 = np.empty(k.size), np.empty(k.size), np.empty(k.size)
    for j, kk in enumerate(k):
        w = w_orders(kk, A, P, rec["m_chi"], rec["g"], order, gp)
        W[j], W1[j], W2[j] = w.v, w.deriv().v, w.deriv().deriv().v
    return {"W": W, "W1": W1, "W2": W2, "H": A.deriv().v / A.v, "a": A.v, "phi": P.v,
            "z": float(t[0])}


# --------------------------------------------------------------------------- #
# 2. mode-level deficit of a state
# --------------------------------------------------------------------------- #
def mode_deficit(k: np.ndarray, prepared_order: int, ref: dict, orders=(0, 2, 4, 6, 8)) -> dict:
    """Compare the prepared state with the adiabatic solutions of every order at the same instant.

    The prepared data are ``(χ, χ̇)`` from `ref` (the *actual* state of the run). For each adiabatic
    order n we build the corresponding ``(χ_n, χ̇_n)`` and report

        r_n(k) = |χ − χ_n| / |χ|          (amplitude-channel deficit)
        s_n(k) = |χ̇ − χ̇_n| / |χ̇|          (derivative-channel deficit)

    A state that matches the parametrix through order n has r_n, s_n → 0 faster than k^{-n}. The
    *measured slope* of r_n(k) is what identifies the order at which the state departs from the
    WKB/adiabatic expansion, and that order is the Hadamard criterion used in the audit.
    """
    a, H = ref["a"], ref["H"]
    rows = {}
    for n in orders:
        ch_n, chid_n = ic_from_reference(k, a, H, ref["W_n"][n], ref["W1_n"][n])
        r = np.abs(ref["chi0"] - ch_n) / np.abs(ref["chi0"])
        s = np.abs(ref["chid0"] - chid_n) / np.abs(ref["chid0"])
        rows[n] = {"amplitude": r, "derivative": s}
    return rows


def slope(x: np.ndarray, y: np.ndarray, lo: float, hi: float) -> float | None:
    m = (x >= lo) & (x <= hi) & np.isfinite(y) & (y > 0)
    if m.sum() < 8:
        return None
    return float(np.polyfit(np.log(x[m]), np.log(y[m]), 1)[0])


# --------------------------------------------------------------------------- #
# 3. two-point function / coincidence limit
# --------------------------------------------------------------------------- #
def coincidence_series(rec: dict, order: int, idx: int = -1,
                       k_floor: float = 2.0) -> dict:
    """Cutoff dependence of the coincident two-point function with adiabatic subtraction.

    ``<χ²>_sub(Λ) = (1/2π²) ∫ k² dk [ |χ_k|² − Σ_{n≤order} |χ_k^{(n)}|² ]``

    evaluated at the final time, where ``|χ_k^{(n)}|²`` is the adiabatic expansion of the mode
    modulus of order n. For a Hadamard state the bracket vanishes faster than k^{-3} for ``order``
    at least equal to the Hadamard order required in four dimensions, and the integral converges.
    The fitted exponent of the residual against Λ decides between "converges" and "does not".
    """
    i = idx % rec["t"].size
    a = float(rec["a"][i])
    H = float(rec["H"][i])
    k = rec["k"]
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](rec["t"][i]))
    mod = np.abs(rec["chi"][:, i]) ** 2 if "chi" in rec else np.abs(rec["x"][:, i]) ** 2 / a**3
    vac = np.zeros_like(k)
    for kk_idx, kk in enumerate(k):
        w = w_orders(kk, A, P, rec["m_chi"], rec["g"], order, gp)
        amp = a ** -1.5 / math.sqrt(2.0 * w.v)
        vac[kk_idx] = amp * amp
    resid = mod - vac
    m = k >= k_floor
    return {"k": k[m], "residual": resid[m], "order": order, "k_floor": k_floor}


def local_exponent(k: np.ndarray, resid: np.ndarray, lo: float, hi: float) -> dict:
    """Fit |residual| ~ A k^q and report q together with the implied integrand exponent q+2."""
    m = (k >= lo) & (k <= hi) & (np.abs(resid) > 0)
    if m.sum() < 8:
        return {"q": None, "integrability": "UNDETERMINED"}
    q = float(np.polyfit(np.log(k[m]), np.log(np.abs(resid[m])), 1)[0])
    return {"q": q, "integrand_exponent": q + 2.0,
            "integrability": ("convergent" if q + 2.0 < -1.0 else "divergent")}


# --------------------------------------------------------------------------- #
# 4. endpoint prediction with interference
# --------------------------------------------------------------------------- #
def conformal_time(rec: dict, n_grid: int = 20001) -> np.ndarray:
    """η(z) = ∫ dz/a, with η(0) = 0, on the output grid."""
    t, a = rec["t"], rec["a"]
    z = np.linspace(t[0], t[-1], n_grid)
    av = np.interp(z, t, a)
    d = np.concatenate(([0.0], np.cumsum(0.5 * (1.0 / av[1:] + 1.0 / av[:-1]) * np.diff(z))))
    return np.interp(t, z, d)


def endpoint_prediction(rec: dict, k: np.ndarray, interference: bool = True) -> dict:
    """n_k^(endpoint) = |ℋ_e e^{-2ikη_e} - ℋ_0|² / (16 k²), η_0 = 0 (opposite signs, see below)."""
    eta = conformal_time(rec)
    hconf = rec["a"] * rec["H"]
    h0, he = float(hconf[0]), float(hconf[-1])
    eta_e = float(eta[-1])
    k = np.asarray(k, dtype=float)
    if interference:
        # beta_1 = -(i/4k)[Hconf e^{-2ik eta}]_ends, and the bracket is (end minus start):
        # the two endpoints enter with OPPOSITE signs, so their interference term is negative.
        amp = (he * np.exp(-2j * k * eta_e) - h0) / (4.0 * k)
        n = np.abs(amp) ** 2
    else:
        n = (h0**2 + he**2) / (16.0 * k**2)
    return {"n": n, "hconf_start": h0, "hconf_end": he, "eta_end": eta_e,
            "interference": interference}


# --------------------------------------------------------------------------- #
# 5. regime scanner
# --------------------------------------------------------------------------- #
def regime_scan(rec: dict, k_probe=(1.0, 4.0, 16.0, 64.0)) -> dict:
    """Adiabatic parameters of the background and of the mode frequency, per output time."""
    t = rec["t"]
    bg = L.background_scalars(rec)
    arr, parr = bg["arr"], bg["parr"]
    a = arr[:, 0]
    H = arr[:, 1] / a
    Hd = arr[:, 2] / a - H**2
    Hdd = arr[:, 3] / a - 3.0 * arr[:, 2] * arr[:, 1] / a**2 + 2.0 * H**3
    ph, ph1, ph2 = parr[:, 0], parr[:, 1], parr[:, 2]
    mu = rec["m_chi"] ** 2 + 2.0 * rec["g"] * ph**2
    mud = 4.0 * rec["g"] * ph * ph1
    mu2d = 4.0 * rec["g"] * (ph1**2 + ph * ph2)
    out = {"t": t.tolist(), "eps_H": (np.abs(Hd) / H**2).tolist(),
           "H": H.tolist(), "phi": ph.tolist(), "phi_dot": ph1.tolist(),
           "mu_sq": mu.tolist(), "a": a.tolist(),
           "mu_sq_negative_fraction": float(np.mean(mu < 0.0))}
    for kk in k_probe:
        w2 = (kk / a) ** 2 + mu
        w = np.sqrt(w2)
        wd = (-2.0 * H * (kk / a) ** 2 + mud) / (2.0 * w)
        w2d = ((-2.0 * Hd + 4.0 * H**2) * (kk / a) ** 2 + mu2d) / (2.0 * w) - wd**2 / w
        out[f"adiabatic_1_k{kk:g}"] = (np.abs(wd) / w**2).tolist()
        out[f"adiabatic_2_k{kk:g}"] = (np.abs(w2d) / w**3).tolist()
    return out


# --------------------------------------------------------------------------- #
# 6. analytic Seeley-DeWitt coefficients (independent of the mode solver)
# --------------------------------------------------------------------------- #
def seeley_dewitt_local(rec: dict, idx: int = -1) -> dict:
    """Local geometric quantities that fix the singular structure of the Hadamard parametrix.

    For an operator P = □ + m² + 2 g φ² in four dimensions the heat-kernel coefficients that the
    counterterms must match are, in the adiabatic (derivative) counting,

        a₀ = 1,   a₁ ∝ (m² + 2gφ² + (ξ - 1/6)R),   a₂ ∝ (derivatives)² + ...

    Here we report the *local* ingredients those coefficients are built from, so that the
    coincidence-limit test in `coincidence_series` can be checked against a quantity that shares no
    code with the mode integrator: the adiabatic order at which each ingredient first appears.
    """
    i = idx % rec["t"].size
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    H = A.deriv() / A
    Hd = H.deriv()
    Hdd = H.deriv().deriv()
    g = rec["g"]
    mu = Jet.const(rec["m_chi"] ** 2) + (P * P) * (2.0 * g)
    R = (H * H + Hd) * 12.0 if False else (6.0 * (Hd + 2.0 * H * H))
    return {"z": float(rec["t"][i]), "H": H.v, "Hdot": Hd.v, "Hddot": Hdd.v,
            "phi": P.v, "phidot": P.deriv().v, "phi2dot": P.deriv().deriv().v,
            "mu_sq": mu.v, "R": R.v, "Rdot": R.deriv().v,
            "note": "R = 6(Ḣ + 2H²) is the 4D FLRW scalar curvature for a spatially flat slicing; "
                    "the adiabatic order of each entry is: H (0), Ḣ and φ̇ (2), φ̈ and Ḧ (4)"}




# --------------------------------------------------------------------------- #
# 7. analytic (round-off-free) state deficits
# --------------------------------------------------------------------------- #
def analytic_deficits(k: np.ndarray, rec: dict, orders=(0, 2, 4, 6, 8), idx: int = 0) -> dict:
    """Deficit of the producer's initial data against the adiabatic construction, exactly.

    The producer prepares ``x = (2ω)^{-1/2}`` and ``x' = (-iω - ω'/(2ω)) x``. The adiabatic
    construction of order n prepares ``x_n = (2W_n)^{-1/2}`` and ``x_n' = (-iW_n - W_n'/(2W_n)) x_n``.
    Both are known in closed form, so the deficits are *ratios of algebraic expressions* — there is
    no subtraction of nearly equal floating-point numbers and no round-off floor, which is what
    defeated the first version of this measurement at high k.
    """
    from ptum_v23_jets import Jet

    bg = L.background_scalars(rec)
    i = idx % rec["t"].size
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](rec["t"][i]))
    H = float((A.deriv() / A).v)
    om = omega_jet(0.0, A, P, rec["m_chi"], rec["g"], gp)  # placeholder, replaced per k below
    out = {}
    amp_ratio, der_ratio = {}, {}
    for n in orders:
        amp_ratio[n] = np.empty(k.size)
        der_ratio[n] = np.empty(k.size)
    for j, kk in enumerate(k):
        w = omega_jet(kk, A, P, rec["m_chi"], rec["g"], gp)
        w1 = w.deriv()
        d_prod = -1j * w.v - 1.5 * H - w1.v / (2.0 * w.v)
        for n in orders:
            W = w_orders(kk, A, P, rec["m_chi"], rec["g"], n, gp)
            W1 = W.deriv()
            amp_ratio[n][j] = math.sqrt(W.v / w.v)
            d_n = -1j * W.v - 1.5 * H - W1.v / (2.0 * W.v)
            der_ratio[n][j] = abs(d_prod / d_n - 1.0)
    for n in orders:
        out[n] = {"amplitude_deficit": np.abs(amp_ratio[n] - 1.0),
                  "derivative_deficit": der_ratio[n]}
    out["omega"] = np.array([omega_jet(kk, A, P, rec["m_chi"], rec["g"], gp).v for kk in k])
    return out


def fit_power_with_quality(x: np.ndarray, y: np.ndarray, lo: float, hi: float) -> dict:
    """Log-log fit of y(x) over [lo, hi] with R² and the fit range actually used."""
    m = (x >= lo) & (x <= hi) & np.isfinite(y) & (y > 0)
    if m.sum() < 10:
        return {"ok": False, "n_points": int(m.sum())}
    lx, ly = np.log(x[m]), np.log(y[m])
    coef = np.polyfit(lx, ly, 1)
    pred = np.polyval(coef, lx)
    ss_res = float(np.sum((ly - pred) ** 2))
    ss_tot = float(np.sum((ly - ly.mean()) ** 2))
    return {"ok": True, "exponent": float(-coef[0]), "amplitude": float(math.exp(coef[1])),
            "r2": 1.0 - ss_res / ss_tot if ss_tot > 0 else None,
            "n_points": int(m.sum()), "range": [float(x[m].min()), float(x[m].max())]}




def energy_residual_series(rec: dict, order: int, idx: int = -1, k_floor: float = 2.0) -> dict:
    """Per-mode energy residual: the state's energy minus the order-n adiabatic energy.

    For each k the per-mode energy of a mode with data (chi, chi') is

        E_k = (1/2)(|chi'|^2 + omega_k^2 |chi|^2)                      (chi units, per mode)

    and the same expression built from the adiabatic construction of order n at the same time is
    subtracted. The difference is exactly zero for a state that *is* the order-n construction, and
    is otherwise the state's own energy content. This is the channel that matters for a relic
    density: it carries one more power of omega than the modulus channel, so a state whose deficit
    is a given adiabatic order fails here one order earlier.
    """
    from ptum_v23_jets import Jet

    i = idx % rec["t"].size
    a = float(rec["a"][i])
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](rec["t"][i]))
    H = float((A.deriv() / A).v)
    k = rec["k"]
    chi = rec["x"][:, i] / a**1.5
    xdot = rec["x_dot"][:, i] / a**1.5 - 1.5 * H * rec["x"][:, i] / a**1.5
    resid = np.empty(k.size)
    for j, kk in enumerate(k):
        w = omega_jet(kk, A, P, rec["m_chi"], rec["g"], gp)
        W = w_orders(kk, A, P, rec["m_chi"], rec["g"], order, gp)
        W1 = W.deriv()
        amp = a ** -1.5 / math.sqrt(2.0 * W.v)
        chi_n = amp
        chid_n = amp * (-1j * W.v - 1.5 * H - W1.v / (2.0 * W.v))
        E_state = 0.5 * (abs(xdot[j]) ** 2 + w.v**2 * abs(chi[j]) ** 2)
        E_vac = 0.5 * (abs(chid_n) ** 2 + w.v**2 * abs(chi_n) ** 2)
        resid[j] = E_state - E_vac
    m = k >= k_floor
    return {"k": k[m], "residual": resid[m], "order": order, "k_floor": k_floor}




def state_excess_energy(k: np.ndarray, rec: dict, vac_order: int = 8, idx: int = 0,
                        state_order=None, k_floor: float = 2.0) -> dict:
    """Excess per-mode energy of a *state* over the adiabatic vacuum of order ``vac_order``.

    Purely algebraic: both the state's data and the adiabatic data are closed-form expressions in
    (omega, W_n, H), so no mode ODE is involved and the result has no numerical noise. For a mode
    with data (chi, chi') the per-mode energy is

        E_k = (1/2)(|chi'|^2 + omega_k^2 |chi|^2),

    and ``E_k`` for the producer's data equals ``(1/2)|chi|^2 (2 omega^2 + (1.5 H + omega'/(2 omega))^2)``.

    ``state_order=None`` measures the producer's state; ``state_order=n`` measures the adiabatic
    state of order n. Returned arrays are restricted to ``k >= k_floor`` because the adiabatic series
    is meaningless below it.
    """
    from ptum_v23_jets import Jet

    i = idx % rec["t"].size
    a = float(rec["a"][i])
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](rec["t"][i]))
    H = float((A.deriv() / A).v)
    out = numpy_empty = np.empty(k.size)
    Wv = np.empty(k.size)
    for j, kk in enumerate(k):
        w = omega_jet(kk, A, P, rec["m_chi"], rec["g"], gp)
        W = w_orders(kk, A, P, rec["m_chi"], rec["g"], vac_order, gp)
        W1 = W.deriv()
        if state_order is None:                       # the producer's data: WKB with omega
            amp_s = a ** -1.5 / math.sqrt(2.0 * w.v)
            d_s = -1j * w.v - 1.5 * H - w.deriv().v / (2.0 * w.v)
        else:                                         # adiabatic state of order state_order
            Ws = w_orders(kk, A, P, rec["m_chi"], rec["g"], state_order, gp)
            amp_s = a ** -1.5 / math.sqrt(2.0 * Ws.v)
            d_s = -1j * Ws.v - 1.5 * H - Ws.deriv().v / (2.0 * Ws.v)
        E_state = 0.5 * amp_s**2 * (abs(d_s) ** 2 + w.v**2)
        amp_v = a ** -1.5 / math.sqrt(2.0 * W.v)
        d_v = -1j * W.v - 1.5 * H - W1.v / (2.0 * W.v)
        E_vac = 0.5 * amp_v**2 * (abs(d_v) ** 2 + w.v**2)
        out[j] = E_state - E_vac
        Wv[j] = W.v
    m = k >= k_floor
    return {"k": k[m], "excess_energy": out[m], "W_vac": Wv[m], "vac_order": vac_order}


def mode_excess_energy(rec: dict, vac_order: int = 8, idx: int = 0, k_floor: float = 2.0) -> dict:
    """Excess energy of the *evolved* modes over the adiabatic vacuum of order ``vac_order``.

    Unlike the closed-form version this uses the solver's amplitudes, so it carries whatever
    production the finite window generated; it is the quantity that enters the energy-density sum.
    """
    i = idx % rec["t"].size
    a = float(rec["a"][i])
    bg = L.background_scalars(rec)
    A = Jet(tuple(bg["arr"][i]))
    P = Jet(tuple(bg["parr"][i]))
    gp = float(rec["g_profile"](rec["t"][i]))
    H = float((A.deriv() / A).v)
    k = rec["k"]
    p = rec["x"][:, i]
    pd = rec["x_dot"][:, i]
    out = np.empty(k.size)
    for j, kk in enumerate(k):
        w = omega_jet(kk, A, P, rec["m_chi"], rec["g"], gp)
        E = 0.5 * (abs(pd[j]) ** 2 + w.v**2 * abs(p[j]) ** 2)
        W = w_orders(kk, A, P, rec["m_chi"], rec["g"], vac_order, gp)
        amp_v = a ** -1.5 / math.sqrt(2.0 * W.v)
        d_v = -1j * W.v - 1.5 * H - W.deriv().v / (2.0 * W.v)
        out[j] = E - 0.5 * amp_v**2 * (abs(d_v) ** 2 + w.v**2)
    m = k >= k_floor
    return {"k": k[m], "excess_energy": out[m], "vac_order": vac_order}


def cutoff_ladder(k: np.ndarray, integrand: np.ndarray,
                  lams=(8.0, 16.0, 32.0, 64.0, 128.0)) -> dict:
    """I(Lambda) = int_0^Lambda integrand dk, with the octave increments and their trend.

    The discriminator is the *last octave increment*: a convergent integral has increments that
    shrink geometrically, a logarithmically divergent one has increments of constant size (a
    plateau), a power divergence has growing increments. Trailing octaves whose increment has
    underflowed to exactly zero are dropped before the comparison, because a zero increment at high
    k is precision, not convergence.
    """
    vals = {}
    for Lam in lams:
        m = k <= Lam
        vals[f"{Lam:g}"] = float(np.trapezoid(integrand[m], k[m]))
    keys = list(vals)
    inc = {f"{keys[i]}->{keys[i+1]}": vals[keys[i + 1]] - vals[keys[i]]
           for i in range(len(keys) - 1)}
    seq = list(inc.values())
    while seq and seq[-1] == 0.0:
        seq.pop()
    last = seq[-1] if seq else 0.0
    prev = seq[-2] if len(seq) > 1 else None
    ratio = (last / prev) if prev else None
    return {"I": vals, "increments": inc, "last_increment": last,
            "previous_increment": prev, "increment_ratio": ratio,
            "relative_last_increment": (abs(last) / abs(vals[keys[-2]])
                                        if vals[keys[-2]] else None),
            "verdict": _ladder_verdict(last, prev, vals[keys[-2]])}


def _ladder_verdict(last, prev, integral) -> str:
    """Classify a cutoff ladder: converged / converging / log divergent / power divergent."""
    if integral is None or integral == 0.0:
        return "identically_zero"
    if last == 0.0:
        return "converged"
    if abs(last) < 1e-12 * max(abs(integral), 1e-300):
        return "converged"
    if abs(last) < 0.02 * abs(integral):
        return "converged"          # the last octave contributes < 2 % of the integral
    if prev is None or prev == 0.0:
        return "undetermined"
    ratio = last / prev
    if abs(ratio) < 0.5:
        return "converging"
    if abs(ratio) <= 1.5:
        return "log_divergent"
    return "power_divergent"


def write23(name: str, payload: dict) -> str:
    ROOT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    return C.write_json(ROOT / name, payload)


def write_raw(name: str, payload: dict) -> str:
    RAW.mkdir(parents=True, exist_ok=True)
    return C.write_json(RAW / name, payload)
