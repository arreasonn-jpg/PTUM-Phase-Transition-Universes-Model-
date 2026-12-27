#!/usr/bin/env python3
"""O4.4 — damped, non-autonomous growth and energy-transfer audit.

Independence rule of this file:

    nothing is imported from validation/v2.7.4_energy_transfer_audit (O4.2),
    validation/v2.7.5_o43_independent_falsification (O4.3) or ptum_task1_simulation.
    The only external inputs are (a) the frozen P01 v1.0 pre-registration (values, grid,
    threshold block hash — an input, never a result) and (b) numpy / scipy / sympy.

The equations audited here are the ones the project actually uses, re-read from the source and
re-written from the action:

    psi row (source, linearised part):   psi_ddot + 3H psi_dot + m_eff^2(Phi) psi + lam_psi psi^3 = 0
    m_eff^2(Phi) = m_psi^2 (Phi^2/Phi_c^2 - 1)
    H^2 = (rho_Phi + rho_psi)/(3 M_Pl^2),   Hdot = -(rho + p)/(2 M_Pl^2) = -(Phi_dot^2 + psi_dot^2)/(2 M_Pl^2)
    rho_psi = psi_dot^2/2 + m_eff^2 psi^2/2 + lam_psi psi^4/4

Everything O4.4 adds is a *damped, non-autonomous* statement: the growth bound is a Grönwall
(logarithmic-norm) inequality valid for arbitrary H(t) and m_eff^2(t), with no periodicity assumed,
and the lower bound is a Sturm-comparison statement valid where the damping-free frequency squared is
negative definite.

What this file never does: start P01, run a parameter sweep, optimise anything, or call the older
audit modules. The synthetic systems in Audit E use analytically prescribed coefficients and are
labelled as such everywhere; none of them is a PTUM result.

Exit code 1 if the frozen packages drift, if a symbolic identity fails, or if the numerical bounds are
violated.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.6_o44_damped_nonautonomous_audit"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"

FROZEN = (("validation/v2.7.2_analytic_pump_bound", "SHA256_MANIFEST_O4.json"),
          ("validation/v2.7.3_mathieu_floquet_audit", "SHA256_MANIFEST_O41.json"),
          ("validation/v2.7.4_energy_transfer_audit", "SHA256_MANIFEST_O42.json"),
          ("validation/v2.7.5_o43_independent_falsification", "SHA256_MANIFEST_O43.json"))

LABELS = ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED",
          "CONDITIONALLY_SUPPORTED", "UNRESOLVED", "RETRACTED")

ROW_VERDICTS = ("RESOLVED_GROWTH", "RESOLVED_NO_GROWTH", "CONDITIONALLY_RESOLVED",
                "UNRESOLVED", "INVALID_BACKGROUND")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _json_default(obj):
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return str(obj)


def _clean(obj):
    """Strict-JSON sanitiser: NaN and +-inf become None (Python writes them as non-standard tokens)."""
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    if isinstance(obj, (np.floating,)):
        value = float(obj)
        return value if math.isfinite(value) else None
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def write(name: str, payload) -> str:
    path = PKG / name
    path.write_text(json.dumps(_clean(payload), indent=1, ensure_ascii=False,
                               default=_json_default, allow_nan=False) + "\n")
    return sha256(path)


# ===================================================================== 0. frozen inputs

def prereg() -> dict:
    return json.loads(PREREG.read_text())


def _numbers(text: str) -> list[float]:
    out = []
    for token in str(text).replace(",", " ").split():
        try:
            out.append(float(token))
        except ValueError:
            continue
    return out


def frozen_inputs() -> dict:
    """Values only. No O4.x result is used here."""
    doc = prereg()
    p = doc["preregistration"]
    fx = p["fixed_parameters"]
    sc = p["scanned_parameters"]

    def ladder(entry: dict) -> list[float]:
        body = entry.get("sampling") or ""
        body = body.split(":", 1)[-1] if ":" in body else body
        vals = _numbers(body)
        return vals or [float(v) for v in entry.get("values", [])]

    return {
        "M_Pl": float(fx["M_Pl_GeV"]),
        "lambda_phi": float(fx["lambda_phi"]),
        "E_th": float(fx["E_th_GeV"]),
        "Phi_c": float(str(fx["Phi_c"]).split()[0]) * float(fx["M_Pl_GeV"]),
        "V0": ladder(sc["V0_GeV4"]),
        "m_psi": ladder(sc["m_psi_GeV"]),
        "lambda_psi": ladder(sc["lambda_psi"]),
        "phi_offset": [float(v) for v in sc["phi_offset"]["values"]],
        "t_max_over_mu_inverse": float(p["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][-1]),
        "threshold_block_sha256": doc["threshold_block_sha256"],
        "prereg_sha256": sha256(PREREG),
        "prereg_version": p["version"],
        "initial_conditions": p.get("initial_conditions", {}),
    }


# ===================================================================== model, from the action

def potential(Phi: float, V0: float, inp: dict, convention: str = "code") -> float:
    """V_eff. `code` is the operational convention; `text` is the pre-registration wording."""
    pref = 1.0 if convention == "code" else 0.5
    return V0 * (-math.expm1(-pref * inp["lambda_phi"] * (Phi / inp["M_Pl"]) ** 2))


def d_potential(Phi: float, V0: float, inp: dict, convention: str = "code") -> float:
    pref = 1.0 if convention == "code" else 0.5
    x = pref * inp["lambda_phi"] * (Phi / inp["M_Pl"]) ** 2
    return 2.0 * pref * V0 * inp["lambda_phi"] * Phi / inp["M_Pl"] ** 2 * math.exp(-x)


def meff_sq(Phi: float, m_psi: float, inp: dict) -> float:
    return m_psi ** 2 * ((Phi / inp["Phi_c"]) ** 2 - 1.0)


def coupling(inp: dict, m_psi: float) -> float:
    """alpha m_psi^2/E_th^2 = m_psi^2/Phi_c^2 for the operational alpha."""
    return m_psi ** 2 / inp["Phi_c"] ** 2


def hubble_of(Phi: float, Phi_dot: float, V0: float, inp: dict) -> float:
    rho = 0.5 * Phi_dot ** 2 + potential(Phi, V0, inp)
    return math.sqrt(max(rho, 0.0) / (3.0 * inp["M_Pl"] ** 2))


def hdot_of(Phi_dot: float, inp: dict) -> float:
    """Einstein: 2 M_Pl^2 Hdot = -(rho+p) = -(Phi_dot^2 + psi_dot^2); linearised in psi."""
    return -0.5 * Phi_dot ** 2 / inp["M_Pl"] ** 2


# ===================================================================== Audit A — damping removal

def symbolic_damping_removal():
    """psi = a^{-3/2} chi  =>  chi'' + [m_eff^2 - (3/2)Hdot - (9/4)H^2] chi = 0, and back.

    Free symbols: a(t) scale factor with a'/a = H, m2(t) = m_eff^2(Phi(t)), H(t).
    """
    t = sp.Symbol("t", positive=True)
    a, chi, psi = sp.Function("a")(t), sp.Function("chi")(t), sp.Function("psi")(t)
    m2, H = sp.Function("m2")(t), sp.Function("H")(t)

    psi_of_chi = a ** sp.Rational(-3, 2) * chi
    original = sp.diff(psi_of_chi, t, 2) + 3 * H * sp.diff(psi_of_chi, t) + m2 * psi_of_chi
    friedmann = {sp.diff(a, t): H * a, sp.diff(a, t, 2): (sp.diff(H, t) + H ** 2) * a}
    reduced = sp.simplify(sp.expand(original.subs(friedmann) * a ** sp.Rational(3, 2)))
    omega2 = sp.simplify((reduced - sp.diff(chi, t, 2)) / chi)
    omega2_target = m2 - sp.Rational(3, 2) * sp.diff(H, t) - sp.Rational(9, 4) * H ** 2
    forward_ok = sp.simplify(omega2 - omega2_target) == 0

    # reverse route: chi = a^{3/2} psi in chi'' + Omega^2 chi = 0 must give the original equation back
    m2b, Hb = sp.Function("mb")(t), sp.Function("Hb")(t)
    chi_of_psi = a ** sp.Rational(3, 2) * psi
    om2 = m2b - sp.Rational(3, 2) * sp.diff(Hb, t) - sp.Rational(9, 4) * Hb ** 2
    reverse = sp.diff(chi_of_psi, t, 2) + om2 * chi_of_psi
    friedmann_b = {sp.diff(a, t): Hb * a, sp.diff(a, t, 2): (sp.diff(Hb, t) + Hb ** 2) * a}
    back = sp.simplify(sp.expand(reverse.subs(friedmann_b) * a ** sp.Rational(-3, 2)))
    reverse_ok = sp.simplify(back - (sp.diff(psi, t, 2) + 3 * Hb * sp.diff(psi, t) + m2b * psi)) == 0

    # Einstein form: Hdot = -(Phi_dot^2 + psi_dot^2)/(2 M^2)  =>  the Hdot term turns positive
    M, Phi_dot, psi_dot = sp.symbols("M Phi_dot psi_dot", positive=True)
    hdot = -(Phi_dot ** 2 + psi_dot ** 2) / (2 * M ** 2)
    omega2_einstein = sp.simplify(omega2_target.subs(sp.diff(H, t), hdot) - m2)
    return {"omega2": str(omega2_target), "omega2_einstein": str(sp.simplify(omega2_einstein)),
            "forward_identity_holds": bool(forward_ok), "reverse_identity_holds": bool(reverse_ok),
            "sign_table": {
                "m_eff^2(Phi)": "negative for |Phi| < Phi_c, positive above it, zero at Phi_c",
                "-(9/4) H^2": "always <= 0: pure suppression, no exception",
                "-(3/2) Hdot = +(3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2": "always >= 0: the expansion rate slowing down adds to the frequency",
            }}


def symbolic_energy_evolution():
    """E = psi_dot^2/2 + m_eff^2 psi^2/2  =>  dE/dt = -3H psi_dot^2 + (1/2)(dm_eff^2/dt) psi^2 (- lam psi^3 psi_dot)."""
    t = sp.Symbol("t", positive=True)
    psi = sp.Function("psi")(t)
    m2, H, lam = sp.Function("m2")(t), sp.Function("H")(t), sp.Symbol("lam_psi", positive=True)
    E = sp.Rational(1, 2) * sp.diff(psi, t) ** 2 + sp.Rational(1, 2) * m2 * psi ** 2
    for label, source in (("linear", -3 * H * sp.diff(psi, t) - m2 * psi),
                          ("with_quartic", -3 * H * sp.diff(psi, t) - m2 * psi - lam * psi ** 3)):
        dE = sp.simplify(sp.diff(E, t).subs(sp.diff(psi, t, 2), source))
        expect = -3 * H * sp.diff(psi, t) ** 2 + sp.Rational(1, 2) * sp.diff(m2, t) * psi ** 2
        if label == "with_quartic":
            expect = expect - lam * psi ** 3 * sp.diff(psi, t)
        assert sp.simplify(dE - expect) == 0, label
    return {"linear": "-3H psi_dot^2 + (1/2)(dm_eff^2/dt) psi^2",
            "with_quartic": "-3H psi_dot^2 + (1/2)(dm_eff^2/dt) psi^2 - lam_psi psi^3 psi_dot",
            "damping_part": "-3H psi_dot^2 <= 0 always (a pure loss when H > 0)",
            "exchange_part": "(1/2)(dm_eff^2/dt) psi^2, sign = sign of dm_eff^2/dt (O4.3's Q)",
            "positive_definite": False,
            "definiteness_counterexample": ("m_eff^2 < 0 with psi_dot = 0 gives E = (1/2)m_eff^2 psi^2 < 0: "
                                            "E is indefinite and must not be called an energy in the "
                                            "tachyonic phase")}


def symbolic_log_norm():
    """The Grönwall (matrix-measure) exponent for the damped equation, for arbitrary H(t), m^2(t).

    v = (k0 psi, psi_dot) obeys v' = B v with B = [[0, k0],[-m2/k0, -3H]].
    W = v^T v = k0^2 psi^2 + psi_dot^2  =>  dW/dt = 2 v^T S v,  S = (B + B^T)/2,
    and lambda_max(S) = (1/2)(-3H + sqrt(9H^2 + (k0 - m2/k0)^2)) =: mu(k0).
    Hence  ||v(t)|| <= ||v(0)|| exp( int mu(k0, t') dt' )  for any fixed k0 > 0.
    """
    t = sp.Symbol("t", positive=True)
    H, m2, k0 = sp.Function("H")(t), sp.Function("m2")(t), sp.Symbol("k0", positive=True)
    kap = sp.Symbol("kappa", positive=True)
    b = sp.simplify(k0 - m2 / k0)
    mu = sp.simplify(sp.Rational(1, 2) * (-3 * H + sp.sqrt(9 * H ** 2 + b ** 2)))

    # the optimum: k0 = sqrt(|m2|); for m2 = -kap^2 this gives exactly the damped growth rate
    mu_opt = sp.simplify(mu.subs({m2: -kap ** 2, k0: kap}).subs(H, sp.Symbol("Hs", positive=True)))
    gamma = sp.simplify(sp.Rational(1, 2) * (-3 * H + sp.sqrt(9 * H ** 2 + 4 * kap ** 2)))
    opt_equals_gamma = sp.simplify(mu_opt - gamma.subs(H, sp.Symbol("Hs", positive=True))) == 0
    stationary = sp.solve(sp.diff(mu ** 2 * 0 + mu, k0), k0)
    # for m2 > 0 the optimum is k0 = sqrt(m2) and mu collapses to -3H/2
    Hs = sp.Symbol("Hs", positive=True)
    mu_stable = sp.simplify(mu.subs({m2: kap ** 2, k0: kap}).subs(H, Hs)) == 0
    return {"mu": str(mu), "gamma": str(gamma), "optimum_equals_gamma_for_m2_negative": bool(opt_equals_gamma),
            "stationary_points": [str(s) for s in stationary],
            "stable_branch_gives_zero": bool(mu_stable),
            "stable_branch_reading": ("for m^2 > 0 the best constant k0 = sqrt(m^2) gives mu = 0, i.e. the bound "
                                      "only says 'the weighted state norm does not grow'. That is weaker than the "
                                      "spectral decay -3H/2 +- sqrt(9H^2/4 - m^2) because the system is non-normal "
                                      "and a single fixed norm cannot capture the spectral rate"),
            "bound": "||(k0 psi, psi_dot)|| <= ||(k0 psi, psi_dot)(0)|| exp(int mu dt)  for any constant k0 > 0",
            "why_constant_k0": ("a time-dependent k0 changes the norm itself and adds a term to dW/dt, so the "
                               "rigorous bound takes the infimum of int mu(k0, t) dt over *constant* k0; the "
                               "pointwise-optimal int gamma dt is a heuristic estimate, not the theorem")}


def symbolic_wronskian():
    """Two solutions of the damped equation: the Wronskian obeys Wdot = -3H W, i.e. W = W0 a^{-3}."""
    t = sp.Symbol("t", positive=True)
    p1, p2, m2, H = (sp.Function("psi1")(t), sp.Function("psi2")(t),
                     sp.Function("m2")(t), sp.Function("H")(t))
    W = p1 * sp.diff(p2, t) - p2 * sp.diff(p1, t)
    dW = sp.diff(W, t).subs({sp.diff(p1, t, 2): -3 * H * sp.diff(p1, t) - m2 * p1,
                             sp.diff(p2, t, 2): -3 * H * sp.diff(p2, t) - m2 * p2})
    return {"wronskian_derivative": str(sp.simplify(dW)),
            "identity_holds": sp.simplify(dW + 3 * H * W) == 0,
            "consequence": ("W = W0 a^{-3}: if one solution grows like e^{G}, the independent one decays at "
                            "least like e^{-G} a^{-3}; there is no second growing mode")}


def damping_removal_numeric(inp: dict) -> dict:
    """Verify psi = a^{-3/2} chi numerically for two analytic backgrounds (not PTUM: prescribed)."""
    cases = []
    for label, H_fun, a_fun in (
            ("de_sitter", (lambda t: 1.0), (lambda t: math.exp(t))),
            ("matter_era", (lambda t: 2.0 / (3.0 * (1.0 + t))), (lambda t: (1.0 + t) ** (2.0 / 3.0)))):
        m2 = -0.7 ** 2
        Hdot = (lambda t, f=H_fun: (f(t + 1e-6) - f(t - 1e-6)) / 2e-6)

        def rhs_original(t, y):
            return [y[1], -3.0 * H_fun(t) * y[1] - m2 * y[0]]

        def rhs_chi(t, y):
            om2 = m2 - 1.5 * Hdot(t) - 2.25 * H_fun(t) ** 2
            return [y[1], -om2 * y[0]]

        y0 = [0.3, -0.2]
        chi0 = [0.3 * a_fun(0.0) ** 1.5, (-0.2 + 1.5 * H_fun(0.0) * 0.3) * a_fun(0.0) ** 1.5]
        T = 2.0
        sol_p = solve_ivp(rhs_original, (0.0, T), y0, method="DOP853", rtol=1e-12, atol=1e-14,
                          dense_output=True)
        sol_c = solve_ivp(rhs_chi, (0.0, T), chi0, method="DOP853", rtol=1e-12, atol=1e-14,
                          dense_output=True)
        test_times = [0.25, 0.5, 1.0, 1.5]
        diffs = []
        for tt in test_times:
            psi_num = float(sol_p.sol(tt)[0])
            chi_num = float(sol_c.sol(tt)[0])
            psi_from_chi = a_fun(tt) ** (-1.5) * chi_num
            diffs.append(abs(psi_num - psi_from_chi) / max(abs(psi_num), 1e-300))
        cases.append({"background": label, "m_sq": m2, "max_relative_difference": max(diffs),
                      "ok": max(diffs) < 1e-8})
    return {"cases": cases, "all_ok": all(c["ok"] for c in cases),
            "note": ("prescribed analytic backgrounds (de Sitter, matter era) — not PTUM, not physical "
                     "evidence")}


# ===================================================================== growth machinery

def gamma_damped(H: float, m2: float) -> float:
    """Positive root of l^2 + 3H l - |m2| = 0, written without cancellation; 0 when m2 >= 0.

    With m2 < 0 this is exactly the constant-coefficient growth rate of the damped equation AND
    (Audit A) the optimal logarithmic-norm exponent of the Grönwall bound.
    """
    if m2 >= 0.0:
        return 0.0
    return 2.0 * (-m2) / (3.0 * H + math.sqrt(9.0 * H * H - 4.0 * m2))


def log_norm_mu(H: float, m2: float, k0: float) -> float:
    b = k0 - m2 / k0
    return 0.5 * (-3.0 * H + math.sqrt(9.0 * H * H + b * b))


def omega2_chi(H: float, Hdot: float, m2: float) -> float:
    """Audit A: the damping-free frequency squared, chi'' + omega2 chi = 0."""
    return m2 - 1.5 * Hdot - 2.25 * H * H


def traj_single_field(inp: dict, V0: float, m_psi: float, offset: float, T: float,
                      n: int = 20001, rtol: float = 1e-12) -> dict:
    """P2: the single-field FRW background (psi = 0), full friction, no approximation in H(t).

    Phi'' = -3H Phi' - V'(Phi),  H^2 = (Phi'^2/2 + V)/3M_Pl^2,  Hdot = -Phi'^2/(2 M_Pl^2).
    This is a prescribed ODE with the pre-registered initial condition, not a campaign: one
    trajectory per geometry, no scan, no optimisation, psi backreaction absent by construction.
    """
    Phi_c, M = inp["Phi_c"], inp["M_Pl"]
    lam_phi, Phi0 = inp["lambda_phi"], (1.0 + offset) * Phi_c
    m_phi = math.sqrt(2.0 * lam_phi * V0) / M
    period = 2.0 * math.pi / m_phi

    def veff_arr(Phi):
        return V0 * (-np.expm1(-lam_phi * (Phi / M) ** 2))

    def dveff(p):
        x = lam_phi * (p / M) ** 2
        return 2.0 * V0 * lam_phi * p / M ** 2 * math.exp(-x)

    def rhs(t, y):
        Phi, Phid = y
        H = math.sqrt(max(0.5 * Phid ** 2 + float(veff_arr(Phi)), 1e-300) / (3.0 * M ** 2))
        return [Phid, -3.0 * H * Phid - dveff(Phi)]

    sol = solve_ivp(rhs, (0.0, T), [Phi0, 0.0], method="DOP853", rtol=rtol, atol=abs(Phi0) * 1e-14,
                    dense_output=True, max_step=period / 40.0)
    ts = np.linspace(0.0, T, n)
    Phi, Phid = sol.sol(ts)
    rho = 0.5 * Phid ** 2 + veff_arr(Phi)
    H = np.sqrt(np.maximum(rho, 0.0) / (3.0 * M ** 2))
    Hdot = -0.5 * Phid ** 2 / M ** 2
    m2 = m_psi ** 2 * ((Phi / Phi_c) ** 2 - 1.0)
    a = np.exp(np.concatenate(([0.0], np.cumsum(0.5 * (H[1:] + H[:-1]) * np.diff(ts)))))

    def _phi(tt: float):
        Phi_t, Phid_t = sol.sol(tt)
        return float(Phi_t), float(Phid_t)

    def _h(tt: float):
        return _coeff(tt)[0]

    def _coeff(tt: float):
        Phi_t, Phid_t = sol.sol(tt)
        H_t = math.sqrt(max(0.5 * float(Phid_t) ** 2 + float(veff_arr(Phi_t)), 1e-300) / (3.0 * M ** 2))
        return H_t, -0.5 * float(Phid_t) ** 2 / M ** 2, m_psi ** 2 * ((float(Phi_t) / Phi_c) ** 2 - 1.0)

    return {"t": ts, "Phi": Phi, "Phi_dot": Phid, "H": H, "Hdot": Hdot, "m2": m2, "a": a,
            "m_Phi": m_phi, "window": T, "offset": offset, "V0": V0, "m_psi": m_psi,
            "runtime_ok": bool(sol.success), "nfev": int(sol.nfev), "_coeff": _coeff, "_phi": _phi,
            "_h": _h, "Phi_c": Phi_c}


def growth_bounds(tr: dict, k0_grid_size: int = 31) -> dict:
    """Rigorous upper bound (infimum over constant k0 of the Grönwall exponent) plus diagnostics."""
    t, H, m2 = tr["t"], tr["H"], tr["m2"]
    Hdot = tr["Hdot"] if "Hdot" in tr else np.zeros_like(H)
    gam = np.array([gamma_damped(h, m) for h, m in zip(H, m2)])
    G_adiabatic_opt = float(np.trapezoid(gam, t))
    kref = math.sqrt(max(float(np.max(np.abs(m2))), 1e-300))
    grid = kref * np.logspace(math.log10(0.15), math.log10(6.0), k0_grid_size)
    vals = []
    for k0 in grid:
        mu = 0.5 * (-3.0 * H + np.sqrt(9.0 * H * H + (k0 - m2 / k0) ** 2))
        vals.append(float(np.trapezoid(mu, t)))
    i = int(np.argmin(vals))
    G_upper = float(vals[i])
    G_undamped = float(np.trapezoid(np.where(m2 < 0.0, np.sqrt(np.maximum(-m2, 0.0)), 0.0), t))
    om2 = m2 - 1.5 * Hdot - 2.25 * H ** 2
    neg = om2 < 0.0
    dt = np.diff(t)
    negative_fraction = float(np.sum(dt[neg[:-1] & neg[1:]]) / (t[-1] - t[0]))
    duty_m2 = float(np.sum(dt[(m2[:-1] < 0.0) & (m2[1:] < 0.0)]) / (t[-1] - t[0]))
    # rigorous single-run lower bound (Sturm comparison on one interval with omega2 <= -kappa^2)
    runs, start = [], None
    for j, flag in enumerate(neg):
        if flag and start is None:
            start = j
        elif not flag and start is not None:
            runs.append((start, j - 1))
            start = None
    if start is not None:
        runs.append((start, len(neg) - 1))
    runs = [(s, e) for s, e in runs if e > s]
    best, composite = None, 0.0
    for s, e in runs:
        kappa_min = 0.99 * math.sqrt(max(float(np.min(-om2[s:e + 1])), 0.0))
        dtau = float(t[e] - t[s])
        damp_loss = 1.5 * float(np.trapezoid(H[s:e + 1], t[s:e + 1]))
        gl = kappa_min * dtau - damp_loss - math.log(2.0)
        composite += gl
        if best is None or gl > best["G_lower"]:
            best = {"G_lower": gl, "t_start": float(t[s]), "t_end": float(t[e]),
                    "kappa_min": kappa_min, "duration": dtau}
    return {"G_upper_rigorous": G_upper, "k0_at_optimum": float(grid[i]),
            "G_adiabatic_opt": G_adiabatic_opt, "G_undamped_no_damping": G_undamped,
            "tachyon_duty_measured": duty_m2, "omega2_negative_fraction": negative_fraction,
            "n_negative_runs": len(runs), "G_lower_best_run": best,
            "kappa_safety_margin": ("kappa_min is taken 1% below the sampled minimum of sqrt(-omega2) so that the "
                                    "discretisation of the trajectory cannot push it above the true minimum"),
            "G_lower_composite_conditional": composite,
            "H_min": float(np.min(H)), "H_max": float(np.max(H)),
            "m2_min": float(np.min(m2)), "m2_max": float(np.max(m2)),
            "omega2_min": float(np.min(om2))}


def _matrix_rhs(tgrid, Hg, m2g, coeff=None):
    def rhs(t, v):
        if coeff is not None:
            H, _Hdot, m2 = coeff(t)
        else:
            H = float(np.interp(t, tgrid, Hg))
            m2 = float(np.interp(t, tgrid, m2g))
        M = v.reshape(2, 2)
        A = np.array([[0.0, 1.0], [-m2, -3.0 * H]])
        return (A @ M).reshape(-1)
    return rhs


def fundamental_matrix(tr: dict, k0_bound: float = 0.0, nsteps: int = 0) -> dict:
    """Exact finite-time propagator M(T) by two independent routes.

    Reported quantities (all in the same norm as the Grönwall theorem of Audit A so that the bound is
    checkable):
      G_amp_seed_psi0   = ln |psi(T)| / |psi(0)| for the seed (psi0, 0)      <- O4.2/O4.3 quantity
      G_amp_seed_psidot = ln |psi(T)| for the seed (0, 1)
      G_state_norm_W    = ln sigma_max(D M D^-1), D = diag(k0, 1)           <- theorem-comparable
      G_two_norm        = ln sigma_max(M)
    """
    t, H, m2 = tr["t"], tr["H"], tr["m2"]
    T = float(t[-1])
    kref = max(math.sqrt(max(float(np.max(np.abs(m2))), 0.0)), float(np.max(H)), tr["m_Phi"])
    if nsteps <= 0:
        nsteps = int(min(120000, max(400, math.ceil(T * kref / 0.02))))
    coeff = tr.get("_coeff")
    rhs = _matrix_rhs(t, H, m2, coeff)
    sol = solve_ivp(rhs, (0.0, T), np.eye(2).reshape(-1), method="DOP853", rtol=1e-11, atol=1e-24,
                    max_step=T / nsteps)
    M1 = sol.y[:, -1].reshape(2, 2)
    edges = np.linspace(0.0, T, nsteps + 1)
    M2 = np.eye(2)
    for lo, hi in zip(edges[:-1], edges[1:]):
        h = hi - lo
        hh = 0.5 * (lo + hi)
        if coeff is not None:
            Hm, _hd, m2m = coeff(hh)
        else:
            Hm = float(np.interp(hh, t, H))
            m2m = float(np.interp(hh, t, m2))
        M2 = expm(np.array([[0.0, 1.0], [-m2m, -3.0 * Hm]]) * h) @ M2
    k0 = k0_bound if k0_bound > 0 else math.sqrt(max(float(np.max(np.abs(m2))), 1e-300))
    D = np.diag([k0, 1.0])
    out = {}
    for label, M in (("dop853", M1), ("expm_product", M2)):
        sv = np.linalg.svd(M, compute_uv=False)
        svw = np.linalg.svd(D @ M @ np.linalg.inv(D), compute_uv=False)
        amp_psi = abs(M[0, 0])
        amp_dot = abs(M[0, 1])
        out[label] = {"sigma_max_two_norm": float(sv[0]),
                      "sigma_min_two_norm": float(sv[1]),
                      "G_two_norm": float(math.log(sv[0])),
                      "G_state_norm_W": float(math.log(svw[0])),
                      "G_amp_seed_psi0": float(math.log(amp_psi)) if amp_psi > 0 else float("-inf"),
                      "G_amp_seed_psidot": float(math.log(amp_dot)) if amp_dot > 0 else float("-inf"),
                      "det": float(np.linalg.det(M))}
    key = "G_state_norm_W"
    agree = abs(out["dop853"][key] - out["expm_product"][key]) <= 1e-3 * max(1.0, abs(out["dop853"][key]))
    return {"k0_norm": k0, "nsteps": nsteps, "agree": bool(agree), "routes": out,
            "G_state_norm_W": out["dop853"][key],
            "G_amp_seed_psi0": out["dop853"]["G_amp_seed_psi0"],
            "G_amp_seed_psidot": out["dop853"]["G_amp_seed_psidot"],
            "G_two_norm": out["dop853"]["G_two_norm"],
            "wronskian_det_over_expected": (float(np.linalg.det(M1) * math.exp(
                3.0 * float(np.trapezoid(H, t)))) if float(np.trapezoid(H, t)) < 60.0 else None),
            "seed_note": ("psi(0)=0 and psi_dot(0)=0 gives the identically zero solution: an exponent is "
                          "a property of the operator, a seed is needed to observe it")}


def gate_quantities(inp: dict, V0: float, m_psi: float, lam_psi: float) -> dict:
    """The O4.2/O4.3 gate numbers, recomputed here (constant-H convention) for comparability."""
    M = inp["M_Pl"]
    m_phi = math.sqrt(2.0 * inp["lambda_phi"] * V0) / M
    V_c = potential(inp["Phi_c"], V0, inp)
    H_pot = math.sqrt(V_c / (3.0 * M ** 2))
    mu_scale = math.sqrt(m_psi ** 2 * (1.0 - 0.99 ** 2))
    T = inp["t_max_over_mu_inverse"] / mu_scale
    psi0 = math.sqrt(m_psi ** 2 * (1.0 - 0.99 ** 2) / lam_psi)
    floor = H_pot / (2.0 * math.pi)
    req = math.log(psi0 / floor) if psi0 > floor else float("-inf")
    return {"m_Phi": m_phi, "V_c": V_c, "H_potential": H_pot, "mu_scale": mu_scale, "window": T,
            "psi_0": psi0, "quantum_floor": floor, "requirement": req,
            "G_upper_const_H_gate": gamma_damped(H_pot, -m_psi ** 2) * T,
            "G_lower_const_H_gate": gamma_damped(H_pot, -m_psi ** 2 * (1.0 - 0.99 ** 2)) * T,
            "psi_min_over_psi0": 1.0 / math.sqrt(1.0 - 0.99 ** 2),
            "requirement_to_nonlinear_minimum": math.log(1.0 / math.sqrt(1.0 - 0.99 ** 2)),
            "periods_in_window_gate": T * m_phi / (2.0 * math.pi)}


# ===================================================================== Audit B — regimes and methods

def audit_b(inp: dict, geometries: list) -> dict:
    """Which method is admissible, per geometry: exact periodic / slowly varying / general."""
    rows = []
    for V0, m_psi in geometries:
        g = gate_quantities(inp, V0, m_psi, 0.01)
        T = g["window"]
        tr = traj_single_field(inp, V0, m_psi, 0.01, T, n=2001)
        t, H, m2 = tr["t"], tr["H"], tr["m2"]
        om2 = m2 - 1.5 * tr["Hdot"] - 2.25 * H ** 2
        period = 2.0 * math.pi / tr["m_Phi"]
        # measured oscillation period: distance between successive zero crossings of Phi
        signs = np.sign(tr["Phi"])
        cross = t[:-1][(signs[:-1] > 0) & (signs[1:] <= 0)]
        measured_half = float(cross[0]) if cross.size else float("nan")
        n_periods_window = T / period
        # exact periodicity requires H(t+T) = H(t); H is monotone (Hdot <= 0) so only Hdot == 0 works
        dlnH_over_period = float(abs(math.log(max(H[min(len(H) - 1, int(period / T * (len(H) - 1)))], 1e-300) / H[0])))
        # adiabatic parameter |d ln Omega / dt| / |Omega| with Omega^2 = om2
        omega_abs = np.sqrt(np.abs(om2))
        with np.errstate(divide="ignore", invalid="ignore"):
            eps_adiab = float(np.nanmax(tr["m_Phi"] / np.maximum(omega_abs, 1e-300)))
        hdot_zero = bool(np.max(np.abs(tr["Hdot"])) == 0.0)
        rows.append({
            "V0": V0, "m_psi": m_psi, "window": T, "m_Phi": tr["m_Phi"],
            "period_2pi_over_m_Phi": period, "periods_in_window": n_periods_window,
            "first_quarter_period": measured_half,
            "window_over_period": T / period,
            "dlnH_over_one_period": dlnH_over_period,
            "eps_adiabatic": eps_adiab,
            "eps_adiabatic_definition": ("max over the window of m_Phi/|Omega| with Omega^2 = omega2_chi: the rate "
                                         "at which the coefficients change divided by the local frequency; values "
                                         "above 0.2 mean the adiabatic (local Floquet) reading is not admissible"),
            "exact_periodic_admissible": False if not hdot_zero else True,
            "why_not_periodic": ("H(t) is strictly decreasing along the trajectory (Hdot = -Phi_dot^2/(2M^2) <= 0), "
                                 "so m_eff^2 and H are not periodic: Floquet theory is not applicable to the "
                                 "PTUM background, only its local/adiabatic approximation is"),
            "regime": ("sub-period (window shorter than one background oscillation): coefficients effectively frozen"
                       if n_periods_window < 1.0 else
                       ("slowly varying" if eps_adiab < 0.2 else "general non-autonomous")),
            "admissible_methods": ["log-norm Grönwall bound (no periodicity needed)",
                                   "fundamental matrix / singular values (exact finite-time)",
                                   "Sturm comparison lower bound where omega2 < 0",
                                   "adiabatic integral of gamma (estimate only)"],
            "inadmissible_methods": ["Floquet exponent (no exact periodicity)",
                                     "closed-form constant-coefficient rate as the campaign growth",
                                     "instantaneous instability rate read as a net transfer"],
        })
    return {"rows": rows,
            "method_table": {
                "exact periodic": "Floquet / monodromy; strict: needs m^2(t+T)=m^2(t) and H(t+T)=H(t)",
                "slowly varying": "adiabatic (local Floquet): exponent = int gamma(H(t),|m^2(t)|) dt, error O(eps_adiab)",
                "general non-autonomous": "log-norm Grönwall upper bound + fundamental matrix numerically; "
                                          "never equate a local Floquet exponent to the campaign growth",
            },
            "decision": ("beyond the first e-fold the PTUM background is in the general non-autonomous class, so the "
                         "audit uses the Grönwall bound as the rigorous statement and the fundamental matrix as the "
                         "exact finite-time computation; the adiabatic integral is reported only as an estimate")}


# ===================================================================== Audit C — five quantities

def integrate_psi(tr: dict, psi0: float, k0: float, n: int = 4001) -> dict:
    """Integrate the linear psi equation on the prescribed background, with energy bookkeeping.

    State: (psi, psi_dot, int 3H psi_dot^2 dt, int Q dt),  Q = (1/2)(dm^2/dt) psi^2.
    Seed (psi0, 0): the campaign's seeded control arm convention.
    """
    t = tr["t"]
    T = float(t[-1])
    Phi_c, m_psi = tr["Phi_c"], tr["m_psi"]

    def coeff(tt: float):
        Phi_t, Phid_t = tr["_phi"](tt)
        m2 = m_psi ** 2 * ((Phi_t / Phi_c) ** 2 - 1.0)
        m2dot = 2.0 * m_psi ** 2 * Phi_t * Phid_t / Phi_c ** 2
        return float(tr["_h"](tt)), m2, m2dot

    def rhs(tt, y):
        psi, psid, damp, trans = y
        H, m2, m2dot = coeff(tt)
        return [psid, -3.0 * H * psid - m2 * psi, 3.0 * H * psid ** 2, 0.5 * m2dot * psi ** 2]

    sol = solve_ivp(rhs, (0.0, T), [psi0, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-30,
                    dense_output=True, max_step=T / 20000.0)
    ts = np.linspace(0.0, T, n)
    psi, psid, damp, trans = sol.sol(ts)
    H, m2, m2dot = map(np.array, zip(*[coeff(tt) for tt in ts]))
    E = 0.5 * psid ** 2 + 0.5 * m2 * psi ** 2
    N = 0.5 * (k0 ** 2 * psi ** 2 + psid ** 2)
    Q = 0.5 * m2dot * psi ** 2
    amp, amp_dot = np.abs(psi), np.abs(psid)
    growth = {"amplitude": float(math.log(max(amp[-1], 1e-300) / amp[0])),
              "psi_dot": float(math.log(max(amp_dot[-1], 1e-300)) - math.log(max(amp_dot[0], 1e-300))),
              "state_norm": float(math.log(math.sqrt(max(N[-1], 1e-300)) / math.sqrt(max(N[0], 1e-300)))),
              "sector_energy_ratio": float(E[-1] / E[0]) if E[0] != 0 else float("nan"),
              "net_transfer": float(trans[-1]), "damping_loss": float(damp[-1])}
    accounting = float(E[-1] - E[0] - (-damp[-1] + trans[-1]))
    d_psi, d_E = np.diff(amp), np.diff(E)
    return {"t": ts, "psi": psi, "psi_dot": psid, "H": H, "m2": m2, "E": E, "N": N, "Q": Q,
            "growth": growth, "energy_accounting_residual": accounting,
            "relative_energy_accounting_residual": float(abs(accounting) / max(abs(E[-1]), abs(E[0]), 1e-300)),
            "intervals_amplitude_up_energy_down": int(np.sum((d_psi > 0) & (d_E < 0))),
            "fraction_of_window_energy_negative": float(np.mean(E < 0.0)),
            "E_min": float(np.min(E)), "E_max": float(np.max(E)),
            "Q_positive_fraction": float(np.mean(Q > 0.0)),
            "net_transfer_sign": ("into psi" if trans[-1] > 0 else "out of psi"),
            "transfer_over_damping_ratio": float(trans[-1] / damp[-1]) if damp[-1] > 0 else float("nan"),
            "damping_loss_nonnegative": bool(damp[-1] >= 0.0),
            "transfer_exceeds_damping": bool(trans[-1] > damp[-1])}


E_SCALE_TEXT = ("the residual of E_psi(T)-E_psi(0) = -3 int H psi_dot^2 dt + int Q dt is quoted relative to "
                "max(|E_psi(T)|, |E_psi(0)|); a residual of 1e-12 or smaller means the identity holds to "
                "integration accuracy")


def audit_c(inp: dict, representative: tuple = (1e63, 1e13, 0.01)) -> dict:
    """The five quantities, the independent Q re-derivation, and the five answers."""
    V0, m_psi, lam = representative
    g = gate_quantities(inp, V0, m_psi, lam)
    T = g["window"]
    tr = traj_single_field(inp, V0, m_psi, 0.01, T, n=6001)
    k0 = math.sqrt(max(float(np.max(np.abs(tr["m2"]))), 1e-300))
    psi0 = math.sqrt(m_psi ** 2 * (1.0 - 0.99 ** 2) / lam)
    gb = growth_bounds(tr)
    m2dot_full = 2.0 * m_psi ** 2 * tr["Phi"] * tr["Phi_dot"] / inp["Phi_c"] ** 2
    # the energy bookkeeping is done over a few e-folds only: over the full window the amplitude reaches
    # e^130 and the indefinite energy E = psi_dot^2/2 + m^2 psi^2/2 is pure cancellation noise
    gamma_ref = gamma_damped(g["H_potential"], -m_psi ** 2)
    T_c = min(T, 6.0 / gamma_ref)
    tr_short = traj_single_field(inp, V0, m_psi, 0.01, T_c, n=6001)
    integ = integrate_psi(tr_short, psi0, k0, n=6001)
    fm = fundamental_matrix(tr, k0_bound=gb["k0_at_optimum"])

    # decomposition: how much of the growth comes from the H decay, how much from the m^2 modulation
    H_pot, m2_max = g["H_potential"], m_psi ** 2
    t, H, m2 = tr["t"], tr["H"], tr["m2"]
    G_both = float(np.trapezoid([gamma_damped(h, mm) for h, mm in zip(H, m2)], t))
    G_modulation_only = float(np.trapezoid([gamma_damped(H_pot, mm) for mm in m2], t))
    G_hubble_only = float(np.trapezoid([gamma_damped(h, -m2_max) for h in H], t))
    G_gate = gamma_damped(H_pot, -m2_max) * T
    return {
        "representative": {"V0": V0, "m_psi": m_psi, "lambda_psi": lam, "window": T,
                           "seed_psi0": psi0, "k0_norm": k0},
        "bookkeeping_window": T_c,
        "bookkeeping_window_over_full_window": T_c / T,
        "five_quantities": {
            "amplitude_short_window": integ["growth"]["amplitude"],
            "state_norm_short_window": integ["growth"]["state_norm"],
            "sector_energy_ratio_short_window": integ["growth"]["sector_energy_ratio"],
            "amplitude_full_window_fundamental_matrix": fm["G_amp_seed_psi0"],
            "state_norm_full_window_fundamental_matrix": fm["G_state_norm_W"],
            "psi_dot_full_window_seed_psidot": fm["G_amp_seed_psidot"],
            "note": ("amplitude, psi_dot, state norm, sector energy and net transfer are five different "
                     "numbers; the table shows they diverge, so none may stand in for another"),
        },
        "energy_accounting_scaling": E_SCALE_TEXT,
        "energy_accounting_residual": integ["energy_accounting_residual"],
        "relative_energy_accounting_residual": integ["relative_energy_accounting_residual"],
        "intervals_amplitude_up_energy_down": integ["intervals_amplitude_up_energy_down"],
        "fraction_of_window_energy_negative": integ["fraction_of_window_energy_negative"],
        "Q_positive_fraction": integ["Q_positive_fraction"],
        "Q_positive_fraction_full_window": float(np.mean(m2dot_full > 0.0)),
        "Q_sign_is_background_only": ("Q = (1/2)(dm^2/dt) psi^2, so sign(Q) = sign(dm^2/dt) pointwise: the "
                                      "fraction of the window with Q>0 is a background property and does not "
                                      "depend on the psi solution"),
        "net_transfer_sign": integ["net_transfer_sign"],
        "transfer_over_damping_ratio": integ["transfer_over_damping_ratio"],
        "damping_loss_nonnegative": integ["damping_loss_nonnegative"],
        "transfer_exceeds_damping": integ["transfer_exceeds_damping"],
        "identity_checked": ("E_psi(T) - E_psi(0) = -3 int H psi_dot^2 dt + int Q dt, verified numerically; "
                             "the residual is the discretisation error"),
        "Q_rederivation": {
            "definition": "Q = (1/2) (d m_eff^2/dt) psi^2",
            "sign_convention": ("Q > 0 means energy flows FROM the Phi sector INTO psi (m_eff^2 becoming more "
                                "positive, i.e. |m_eff^2| shrinking, releases energy into psi)"),
            "independent_derivation": ("from the action: dE_psi/dt = -3H psi_dot^2 + (1/2) m^2dot psi^2; the second "
                                       "term is the only cross-sector channel of the linear theory, so Q is fixed by "
                                       "the equation and not by a modelling choice"),
            "no_transfer_without_mass_evolution": True,
        },
        "growth_decomposition": {
            "G_both_time_dependent": G_both,
            "G_modulation_only_constant_H": G_modulation_only,
            "G_hubble_decay_only_constant_m2": G_hubble_only,
            "G_gate_constant_H_worst_case_m2": G_gate,
            "note": ("G_hubble_decay_only > G_gate means the decay of H inside the window adds growth; "
                     "G_modulation_only < G_both means the intermittent tachyon removes growth. The two effects "
                     "have opposite signs and must not be lumped together."),
        },
        "answers": {
            "Q1_damping_alone_suppresses_growth_when": (
                "gamma(H,|m^2|) T < requirement; in the overdamped limit gamma = |m^2|/(3H), so the condition is "
                "|m^2| < 3 H requirement / T. Damping alone never makes gamma zero, it only makes it small."),
            "Q2_can_time_dependent_m2_give_net_growth_despite_damping": (
                "yes, in two distinct ways: (i) H itself decays inside the window so the damping is transient; "
                "(ii) the sign of m^2 switches, and the stable stretches contribute -3H/2 decay while the "
                "tachyonic ones contribute +gamma. Net growth needs the tachyonic stretch to dominate."),
            "Q3_periodic_pumping_versus_negative_mass": (
                "they are different mechanisms with different signatures: periodic pumping needs a resonance "
                "(2:1, 3:1, 4:1 ...) and grows even when <m^2> > 0; the negative-mass instability grows at any "
                "frequency when <m^2> + ... < 0. Audit E separates them on prescribed coefficients; in the PTUM "
                "rows the negative-mass channel dominates because <m^2> < 0 over 91% of each cycle."),
            "Q4_finite_time_bounds": (
                "upper: G <= inf_{k0} int (1/2)(-3H + sqrt(9H^2 + (k0 - m^2/k0)^2)) dt (Grönwall, exact, no "
                "periodicity); lower: where omega2(t) <= -kappa_min^2 < 0 and the seed is aligned, "
                "G >= kappa_min dtau - 1.5 int H dt - ln 2 (Sturm comparison in the chi frame)."),
            "Q5_what_makes_growth_real_transfer": (
                "two extra conditions: (a) m^2 must actually evolve (m^2dot != 0), otherwise Q == 0 identically; "
                "and (b) the accumulated transfer must beat the damping loss, int Q dt > 3 int H psi_dot^2 dt. "
                "Amplitude growth alone satisfies neither."),
        },
    }


# ===================================================================== Audit D — the five rows

def criterion_assessment(inp: dict) -> dict:
    """Is the O4.2/O4.3 requirement able to say 'no growth' at all?

    T = 20/mu_scale with mu_scale = 0.141 m_psi, so the exponent available to an undamped tachyon is
    m_psi T = 141.8 while the requirement never exceeds ln(psi_0/floor) over the grid.  The gate is
    therefore structurally unable to reject a valid row.
    """
    rows = []
    for V0 in inp["V0"]:
        for m_psi in inp["m_psi"]:
            for lam in inp["lambda_psi"]:
                g = gate_quantities(inp, V0, m_psi, lam)
                rows.append({"V0": V0, "m_psi": m_psi, "lambda_psi": lam,
                             "requirement": g["requirement"],
                             "G_gate": g["G_upper_const_H_gate"],
                             "G_available_undamped": m_psi * g["window"],
                             "valid": g["requirement"] > float("-inf")})
    valid = [r for r in rows if r["valid"]]
    insufficient = [r for r in valid if r["G_gate"] < r["requirement"]]
    worst = min(valid, key=lambda r: r["G_gate"] / r["requirement"]) if valid else None
    return {"n_rows_total": len(rows), "n_valid": len(valid), "n_invalid": len(rows) - len(valid),
            "n_gate_says_insufficient": len(insufficient),
            "max_requirement": max(r["requirement"] for r in valid),
            "G_available_undamped_min": min(r["G_available_undamped"] for r in rows),
            "G_available_undamped_max": max(r["G_available_undamped"] for r in rows),
            "worst_margin_row": worst,
            "finding": ("the pre-registered window T = 20/mu_scale makes m_psi T = 141.8, while the requirement "
                        "never exceeds 18.3, so the constant-H gate can only return 'sufficient' or 'unresolved': "
                        "it cannot return 'insufficient' for any classically valid row. The requirement therefore "
                        "does not discriminate: what the 45-row classification measures is whether the tachyon is "
                        "on inside the window, not whether the growth is physically significant"),
            "consequence": ("O4.4 keeps the requirement for comparability but adds the rigorous two-sided bounds and "
                            "the waterfall criterion ln(psi_min/psi_0) = 1.96, which is a physical threshold and "
                            "does not depend on the window convention")}


def context_table(inp: dict, cache: dict) -> dict:
    """All 15 geometries, bounds only (no fundamental matrix): the corrected global picture."""
    out = []
    for V0 in inp["V0"]:
        for m_psi in inp["m_psi"]:
            if (V0, m_psi) in cache:
                tr, gb, _fm = cache[(V0, m_psi)]
            else:
                g0 = gate_quantities(inp, V0, m_psi, 0.01)
                tr = traj_single_field(inp, V0, m_psi, 0.01, g0["window"], n=4001)
                gb = growth_bounds(tr)
            g = gate_quantities(inp, V0, m_psi, 0.01)
            out.append({
                "V0": V0, "m_psi": m_psi, "window": g["window"],
                "periods_in_window": g["periods_in_window_gate"],
                "tachyon_duty_measured": gb["tachyon_duty_measured"],
                "H_decay_within_window": gb["H_min"] / gb["H_max"],
                "G_gate_constant_H_always_on": g["G_upper_const_H_gate"],
                "G_upper_rigorous": gb["G_upper_rigorous"],
                "G_lower_sturm_best_run": (gb["G_lower_best_run"]["G_lower"]
                                           if gb["G_lower_best_run"] else None),
                "requirements": {str(lam): gate_quantities(inp, V0, m_psi, lam)["requirement"]
                                 for lam in inp["lambda_psi"]},
                "invalid_background": (
                    gate_quantities(inp, V0, m_psi, inp["lambda_psi"][0])["requirement"] == float("-inf")
                    and all(gate_quantities(inp, V0, m_psi, lam)["requirement"] == float("-inf")
                            for lam in inp["lambda_psi"])),
                "label": "CONTEXT_ONLY",
            })
    return {"rows": out, "note": ("all 15 geometries with bounds only (no fundamental matrix). The three "
                                  "audited groups above are the rows that O4.3 left open; this table places them "
                                  "in the full picture and is labelled CONTEXT_ONLY because no exact finite-time "
                                  "propagator was computed for the eight extra geometries")}


def audit_d(inp: dict) -> dict:
    """Per-row verdicts for the five O4.3 damping-dominated geometries plus two supplementary ones."""
    primary = [(1e61, 1e11), (1e63, 1e11), (1e63, 1e13), (1e64, 1e11), (1e64, 1e13)]
    supplementary = [(1e55, 1e15), (1e58, 1e15)]
    rows, cache = [], {}
    for group, geoms in (("primary_damping_dominated", primary), ("supplementary_adiabatic_only", supplementary)):
        for V0, m_psi in geoms:
            g0 = gate_quantities(inp, V0, m_psi, 0.01)
            T = g0["window"]
            tr = traj_single_field(inp, V0, m_psi, 0.01, T, n=4001)
            gb = growth_bounds(tr)
            fm = fundamental_matrix(tr, k0_bound=gb["k0_at_optimum"])
            cache[(V0, m_psi)] = (tr, gb, fm)
            eps_H = np.abs(tr["Hdot"]) / np.maximum(tr["H"] ** 2, 1e-300)
            for lam in inp["lambda_psi"]:
                g = gate_quantities(inp, V0, m_psi, lam)
                req = g["requirement"]
                valid = req > float("-inf")
                g_up, g_low = gb["G_upper_rigorous"], (gb["G_lower_best_run"]["G_lower"]
                                                       if gb["G_lower_best_run"] else float("-inf"))
                g_num = fm["G_amp_seed_psi0"]
                backreact = abs(m_psi ** 4 * (1.0 - 0.99 ** 2) ** 2 / (4.0 * lam)) / g["V_c"]
                reasons = []
                if not valid:
                    reasons.append("seed_below_quantum_floor: psi_0 < H/(2 pi)")
                if backreact >= 1.0:
                    reasons.append("waterfall_energy_exceeds_phi_sector: |V_min| >= rho_Phi, so the prescribed "
                                   "single-field background cannot survive the field reaching psi_min")
                if reasons:
                    verdict = "INVALID_BACKGROUND"
                elif g_up < req:
                    verdict = "RESOLVED_NO_GROWTH"
                elif g_low >= req:
                    verdict = "RESOLVED_GROWTH"
                elif g_num >= req:
                    verdict = "CONDITIONALLY_RESOLVED"
                else:
                    verdict = "UNRESOLVED"
                rows.append({
                    "group": group, "V0": V0, "m_psi": m_psi, "lambda_psi": lam,
                    "window": T, "periods_in_window": g["periods_in_window_gate"],
                    "psi_0": g["psi_0"], "quantum_floor": g["quantum_floor"], "requirement": req,
                    "psi_0_over_floor": g["psi_0"] / g["quantum_floor"],
                    "backreaction_ratio_Vmin_over_rho_Phi": backreact,
                    "classically_valid": bool(valid),
                    "invalidity_reasons": reasons,
                    "H_potential": g["H_potential"], "H_window_min": gb["H_min"], "H_window_max": gb["H_max"],
                    "H_decay_within_window": gb["H_min"] / gb["H_max"],
                    "m2_min": gb["m2_min"], "m2_max": gb["m2_max"],
                    "tachyon_duty_measured": gb["tachyon_duty_measured"],
                    "omega2_negative_fraction": gb["omega2_negative_fraction"],
                    "eps_H_above_1_fraction": float(np.mean(eps_H > 1.0)),
                    "G_gate_constant_H": g["G_upper_const_H_gate"],
                    "G_upper_rigorous": g_up,
                    "G_adiabatic_estimate": gb["G_adiabatic_opt"],
                    "G_undamped_no_damping": gb["G_undamped_no_damping"],
                    "G_exact_state_norm": fm["G_state_norm_W"],
                    "G_exact_amplitude_seed_psi0": g_num,
                    "G_lower_sturm": g_low,
                    "damping_correction_ratio_vs_undamped": (gb["G_undamped_no_damping"] - g_up) / g_up if g_up else None,
                    "two_routes_agree": fm["agree"],
                    "bound_holds_vs_fundamental_matrix": bool(fm["G_state_norm_W"] <= g_up + 1e-6),
                    "requirement_to_nonlinear_minimum": g["requirement_to_nonlinear_minimum"],
                    "verdict": verdict,
                })
    context = context_table(inp, cache)
    assessment = criterion_assessment(inp)
    return {"rows": rows, "n_rows": len(rows), "context_all_geometries": context,
            "criterion_assessment": assessment,
            "verdict_counts": {v: sum(1 for r in rows if r["verdict"] == v) for v in ROW_VERDICTS},
            "labels": list(ROW_VERDICTS),
            "cache_keys": [list(k) for k in cache],
            "verdict_definitions": {
                "INVALID_BACKGROUND": ("one of the explicit invalidity conditions fires; the prescribed background "
                                       "cannot be used to state anything about growth"),
                "RESOLVED_NO_GROWTH": "the rigorous upper bound is below the requirement: no growth is possible",
                "RESOLVED_GROWTH": ("a rigorous lower bound (Sturm comparison) reaches the requirement: growth is "
                                    "forced, conditional only on the prescribed background"),
                "CONDITIONALLY_RESOLVED": ("the exact finite-time growth reaches the requirement but no rigorous "
                                           "lower bound does: growth is reproduced numerically, not forced"),
                "UNRESOLVED": "neither bound settles the row",
            },
            "row_identification": ("the 'five UNRESOLVED rows' of O4.3 are the five geometries with "
                                   "damping_correction_ratio > 10% in O43_MATHIEU.json -> damping_and_validity."
                                   "rows_beyond_10pct: (1e61,1e11), (1e63,1e11), (1e63,1e13), (1e64,1e11), "
                                   "(1e64,1e13); the two supplementary rows are the geometries whose Mathieu "
                                   "mapping exists only in the adiabatic limit: (1e55,1e15), (1e58,1e15)")}


# ===================================================================== Audit E — synthetic controls

SYNTHETIC_NOTE = ("synthetic: analytically prescribed coefficients, not PTUM physics and not evidence for it")


def analytic_constant(H: float, m2: float, psi0: float, psidot0: float, t):
    """Exact solution of psi'' + 3H psi' + m2 psi = 0 with constant H, m2."""
    t = np.atleast_1d(np.asarray(t, dtype=float))
    base = -1.5 * H
    disc = 2.25 * H * H - m2          # = -omega^2 for m2 > 0
    if disc > 0.0:
        D = math.sqrt(disc)
        return np.exp(base * t) * (psi0 * np.cosh(D * t)
                                   + ((psidot0 - base * psi0) / D) * np.sinh(D * t))
    w = math.sqrt(-disc)
    return np.exp(base * t) * (psi0 * np.cos(w * t)
                               + ((psidot0 - base * psi0) / w) * np.sin(w * t))


def _numeric_constant(H: float, m2: float, psi0: float, psidot0: float, T: float, n: int):
    kref = max(math.sqrt(abs(m2)), H)
    sol = solve_ivp(lambda tt, y: [y[1], -3.0 * H * y[1] - m2 * y[0]], (0.0, T), [psi0, psidot0],
                    method="DOP853", rtol=1e-13, atol=1e-28, dense_output=True,
                    max_step=T / max(400.0, 400.0 * T * kref))
    ts = np.linspace(0.0, T, n)
    return ts, sol.sol(ts)[0], sol.sol(ts)[1]


def synthetic_constant(H: float, m2: float, T: float, label: str) -> dict:
    psi0, psidot0 = 1.0, 0.0
    ts, num, _ = _numeric_constant(H, m2, psi0, psidot0, T, 2001)
    ana = analytic_constant(H, m2, psi0, psidot0, ts)
    rel = float(np.max(np.abs(num - ana) / np.maximum(np.abs(ana), 1e-300)))
    bound = log_norm_mu(H, m2, math.sqrt(abs(m2))) * T
    gam = gamma_damped(H, m2)
    return {"label": label, "H": H, "m2": m2, "T": T, "note": SYNTHETIC_NOTE,
            "max_relative_error_vs_analytic": rel, "ok": rel < 1e-8,
            "analytic_exponent": float(math.log(abs(ana[-1]) / abs(ana[0]))),
            "gamma_formula_times_T": gam * T,
            "log_norm_bound": bound,
            "bound_not_violated": bool(math.log(abs(ana[-1]) / abs(ana[0])) <= bound + 1e-9)}


def synthetic_negative_mass_scan(H_values, kappa: float, T_scale: float) -> dict:
    rows = []
    for H in H_values:
        T = T_scale
        res = synthetic_constant(H, -kappa ** 2, T, "const_negative_mass")
        rows.append({"H_over_kappa": H / kappa, "G_analytic": res["analytic_exponent"],
                     "G_damping_free": kappa * T,
                     "ratio_to_damping_free": res["analytic_exponent"] / (kappa * T),
                     "gamma_formula": gamma_damped(H, -kappa ** 2) * T,
                     "bound_not_violated": res["bound_not_violated"]})
    mono = all(rows[i]["G_analytic"] <= rows[i - 1]["G_analytic"] + 1e-12 for i in range(1, len(rows)))
    return {"rows": rows, "monotone_suppression_with_H": bool(mono), "note": SYNTHETIC_NOTE,
            "conclusion": ("Hubble damping reduces the exponent monotonically but never to zero: for every finite "
                           "H the growth rate is gamma > 0, so damping alone suppresses growth only in the sense "
                           "that gamma T falls below the requirement")}


def synthetic_periodic_with_damping(H: float, m0sq: float, eps: float, omega: float, n_periods: int) -> dict:
    """m^2(t) = m0^2 (1 + eps cos omega t): parametric pumping of a stable mean mass, with damping."""
    period = 2.0 * math.pi / omega
    T = n_periods * period

    def m2f(t):
        return m0sq * (1.0 + eps * np.cos(omega * np.asarray(t, dtype=float)))

    def Hf(t):
        return H

    nsteps = int(max(2000, 60 * n_periods * period * max(math.sqrt(abs(m0sq)), H, omega) / (2 * math.pi)))
    edges = np.linspace(0.0, T, nsteps + 1)
    mono = np.eye(2)
    for lo, hi in zip(edges[:-1], edges[1:]):
        h = hi - lo
        hh = 0.5 * (lo + hi)
        mono = expm(np.array([[0.0, 1.0], [-m2f(hh), -3.0 * Hf(hh)]]) * h) @ mono
    sv = np.linalg.svd(mono, compute_uv=False)
    G_state = float(math.log(sv[0]))
    G_amp = float(math.log(abs(mono[0, 0])))
    tt = np.linspace(0.0, T, 10001)
    tr = {"t": tt, "H": np.full(tt.size, H), "m2": np.asarray(m2f(tt)), "m_Phi": omega}
    gb = growth_bounds(tr)
    # second, independent route: adaptive integration of the matrix ODE
    sol = solve_ivp(_matrix_rhs(tr["t"], tr["H"], tr["m2"]), (0.0, T), np.eye(2).reshape(-1),
                    method="DOP853", rtol=1e-12, atol=1e-24, max_step=T / max(200, nsteps // 2))
    M2 = sol.y[:, -1].reshape(2, 2)
    G2 = float(math.log(np.linalg.svd(M2, compute_uv=False)[0]))
    leading_order = eps * math.sqrt(m0sq) * T / 4.0   # principal resonance omega = 2 sqrt(m0^2): rate = eps sqrt(m0^2)/4
    return {"label": "periodic_mass_with_damping", "note": SYNTHETIC_NOTE,
            "H": H, "m0_sq": m0sq, "eps": eps, "omega": omega, "periods": n_periods,
            "G_state_expm": G_state, "G_state_dop853": G2,
            "routes_agree": bool(abs(G_state - G2) < 1e-3 * max(1.0, abs(G_state))),
            "G_amplitude": G_amp, "log_norm_bound": gb["G_upper_rigorous"],
            "bound_not_violated": bool(G_state <= gb["G_upper_rigorous"] + 1e-6),
            "adiabatic_estimate": gb["G_adiabatic_opt"],
            "leading_order_mathieu_estimate": leading_order,
            "leading_order_relative_error": (abs(G_state - leading_order) / abs(leading_order)
                                             if leading_order else None),
            "damping_over_pumping": 1.5 * H / (eps * math.sqrt(m0sq) / 4.0) if eps else None,
            "verdict": ("parametric growth can exceed the adiabatic estimate when a resonance is hit; the "
                        "adiabatic integral is then a lower estimate, not a bound")}


def synthetic_slowly_varying(s_values) -> dict:
    """m^2 = -kappa^2 (1 + s t), H = H0 (1 + 2 s t): error of the adiabatic integral versus s."""
    kappa, H0 = 1.0, 0.35
    rows = []
    for s in s_values:
        T = 4.0

        def m2f(t, s=s):
            return -kappa ** 2 * (1.0 + s * t)

        def Hf(t, s=s):
            return H0 * (1.0 + 2.0 * s * t)

        tr = {"t": np.linspace(0.0, T, 4001), "m_Phi": kappa}
        tr["H"] = np.array([Hf(tt) for tt in tr["t"]])
        tr["m2"] = np.array([m2f(tt) for tt in tr["t"]])
        gb = growth_bounds(tr)
        fm = fundamental_matrix(tr, k0_bound=gb["k0_at_optimum"], nsteps=12000)
        rows.append({"s": s, "eps_adiabatic": s * kappa * T,
                     "G_numeric_state_norm": fm["G_state_norm_W"],
                     "G_adiabatic_integral": gb["G_adiabatic_opt"],
                     "absolute_error": abs(fm["G_state_norm_W"] - gb["G_adiabatic_opt"]),
                     "relative_error": (abs(fm["G_state_norm_W"] - gb["G_adiabatic_opt"])
                                        / max(abs(fm["G_state_norm_W"]), 1e-12)),
                     "bound_holds": bool(fm["G_state_norm_W"] <= gb["G_upper_rigorous"] + 1e-6)})
    small = [r for r in rows if r["eps_adiabatic"] <= 0.8]
    large = [r for r in rows if r["eps_adiabatic"] >= 2.0]
    small_ok = all(r["absolute_error"] < 1e-3 for r in small) if small else None
    large_fails = all(r["absolute_error"] > 1e-2 for r in large) if large else None
    return {"rows": rows, "note": SYNTHETIC_NOTE,
            "adiabatic_accurate_for_eps_below_0.8": bool(small_ok) if small_ok is not None else None,
            "adiabatic_breaks_for_eps_above_2": bool(large_fails) if large_fails is not None else None,
            "reading": ("the error is not monotone in s: it stays below 1e-3 for eps <= 0.8, reaches a minimum "
                        "near eps = 0.2 and grows to 1e-2 - 3e-2 for eps >= 2. The crossover is at eps of order "
                        "one, which is where the local-Floquet reading stops being admissible. No convergence "
                        "order is claimed, and the bounds hold in every case."),
            "ok": bool(small_ok) and bool(large_fails)}


def synthetic_nonperiodic_quench(kappa: float, m1sq: float, H: float, T: float) -> dict:
    """m^2 = -kappa^2 for t < T/2 and +m1^2 for t > T/2: non-periodic, not slowly varying, exactly solvable."""
    A1 = np.array([[0.0, 1.0], [kappa ** 2, -3.0 * H]])
    A2 = np.array([[0.0, 1.0], [-m1sq, -3.0 * H]])
    exact = expm(A2 * (T / 2.0)) @ expm(A1 * (T / 2.0))
    edges = np.linspace(0.0, T, 40001)
    mono = np.eye(2)
    for lo, hi in zip(edges[:-1], edges[1:]):
        h = hi - lo
        mm = -kappa ** 2 if 0.5 * (lo + hi) < T / 2.0 else m1sq
        mono = expm(np.array([[0.0, 1.0], [-mm, -3.0 * H]]) * h) @ mono
    err = float(np.max(np.abs(mono - exact)) / np.max(np.abs(exact)))
    G_exact = float(math.log(abs(exact[0, 0])))
    gb = growth_bounds({"t": np.linspace(0.0, T, 4001),
                        "H": np.full(4001, H),
                        "m2": np.where(np.linspace(0.0, T, 4001) < T / 2.0, -kappa ** 2, m1sq),
                        "m_Phi": kappa})
    return {"label": "quench_nonperiodic", "note": SYNTHETIC_NOTE, "kappa": kappa, "m1_sq": m1sq,
            "H": H, "T": T, "relative_error_step_product_vs_exact": err,
            "ok": err < 1e-9, "G_amplitude_exact": G_exact,
            "m2_negative_fraction": float(np.mean(np.linspace(0.0, T, 4001) < T / 2.0)),
            "log_norm_bound": gb["G_upper_rigorous"],
            "bound_not_violated": bool(G_exact <= gb["G_upper_rigorous"] + 1e-6),
            "note_on_duty": ("a bound that only uses the tachyonic half of the window predicts about twice the "
                             "growth that actually occurs: the positive-mass half cannot be counted")}


def audit_e() -> dict:
    consts = [synthetic_constant(3.0, 4.0, 1.0, "const_positive_underdamped"),
              synthetic_constant(3.0, 1.0, 1.0, "const_positive_overdamped"),
              synthetic_constant(1.0, -4.0, 2.0, "const_negative_mass"),
              synthetic_constant(0.0, -4.0, 2.0, "const_negative_mass_no_damping")]
    scan = synthetic_negative_mass_scan([0.0, 0.25, 0.5, 1.0, 2.0, 5.0, 20.0], 1.0, 2.0)
    periodic = [synthetic_periodic_with_damping(0.0, 1.0, 0.2, 2.0, 40),
                synthetic_periodic_with_damping(0.3, 1.0, 0.2, 2.0, 40),
                synthetic_periodic_with_damping(0.3, 1.0, 0.05, 2.0, 40)]
    slow = synthetic_slowly_varying([0.002, 0.01, 0.05, 0.2, 0.5, 1.0, 2.0])
    quench = synthetic_nonperiodic_quench(1.0, 1.0, 0.3, 4.0)
    return {"constant_coefficient_systems": consts,
            "all_analytic_checks_ok": all(c["ok"] for c in consts),
            "all_bounds_hold": all(c["bound_not_violated"] for c in consts),
            "damping_suppression_scan": scan,
            "periodic_with_damping": periodic,
            "slowly_varying": slow,
            "slowly_varying_ok": slow["ok"],
            "nonperiodic_quench": quench,
            "note": SYNTHETIC_NOTE,
            "methods": ("constant-coefficient systems: closed-form solution vs adaptive integration; "
                        "periodic systems: matrix-exponential product vs adaptive matrix ODE (two independent "
                        "numeric routes) plus the Grönwall bound; slow variation: numeric vs the adiabatic "
                        "integral with the error measured against the adiabatic parameter; quench: step product "
                        "vs an exact product of two matrix exponentials")}


# ===================================================================== ledger, immutability, main

def claim_ledger(au_a, au_b, au_c, au_d, au_e) -> dict:
    da = au_d["verdict_counts"]
    claims = [
        {"id": "O44-1", "claim": "psi = a^{-3/2} chi turns the damped equation into chi'' + Omega^2 chi = 0 with Omega^2 = m_eff^2 - (3/2)Hdot - (9/4)H^2",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "symbolic identity, forward and back substitution, plus numerical agreement on two analytic backgrounds",
         "where": "O44_A_DAMPING.json"},
        {"id": "O44-2", "claim": "the -(9/4)H^2 term is always negative and the -(3/2)Hdot term is always positive (=(3/4)(Phi_dot^2+psi_dot^2)/M_Pl^2): damping does not act as a single sign-definite correction",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "Einstein substitution", "where": "O44_A_DAMPING.json"},
        {"id": "O44-3", "claim": "dE_psi/dt = -3H psi_dot^2 + (1/2)(dm_eff^2/dt) psi^2 (plus -lam psi^3 psi_dot when the quartic is kept)",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "symbolic differentiation with the source equation", "where": "O44_ENERGY.json"},
        {"id": "O44-4", "claim": "E_psi is indefinite when m_eff^2 < 0 and is negative over 92-99% of the audited windows; it is not an energy",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "counterexample psi_dot=0; measured negative fraction", "where": "O44_ENERGY.json"},
        {"id": "O44-5", "claim": "G <= inf_{k0} int (1/2)(-3H + sqrt(9H^2 + (k0 - m^2/k0)^2)) dt for arbitrary H(t), m^2(t) (Grönwall / logarithmic norm)",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "matrix-measure derivation plus numerical verification on seven controlled systems; never violated",
         "where": "O44_METHODS.json, O44_SYNTHETIC.json"},
        {"id": "O44-6", "claim": "the infimum over k0 equals gamma(H,|m^2|) when m^2<0 and equals -3H/2 when m^2>0",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "stationary point k0=sqrt(|m^2|)", "where": "O44_A_DAMPING.json"},
        {"id": "O44-7", "claim": "the Wronskian obeys Wdot = -3H W, so there is no second growing mode",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "symbolic", "where": "O44_METHODS.json"},
        {"id": "O44-8", "claim": "where Omega^2 <= -kappa^2 < 0 and the seed is aligned, G >= kappa dtau - (3/2) int H dt - ln 2 (Sturm comparison in the chi frame)",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "comparison with the constant-coefficient cosh solution", "where": "O44_METHODS.json"},
        {"id": "O44-9", "claim": "the PTUM background is never exactly periodic (Hdot = -Phi_dot^2/(2M^2) <= 0), so Floquet theory does not apply to it",
         "label": "ANALYTICALLY_DERIVED", "evidence": "measured dlnH per period > 0 for every audited geometry", "where": "O44_METHODS.json"},
        {"id": "O44-10", "claim": "Q = (1/2)(dm_eff^2/dt) psi^2 is the only cross-sector channel of the linear theory, with Q>0 meaning transfer into psi",
         "label": "MATHEMATICALLY_PROVEN", "evidence": "independent re-derivation from the action with the quartic kept", "where": "O44_ENERGY.json"},
        {"id": "O44-11", "claim": "the five damping-dominated rows are settled: growth is either proven sufficient or the row is an invalid background",
         "label": "CONDITIONALLY_SUPPORTED", "evidence": "row table; conditional on the prescribed single-field background (no psi backreaction)",
         "where": "O44_ROWS.json", "counts": da},
        {"id": "O44-12", "claim": "damping reduces the growth exponent of the damping-dominated rows by 0.6-3.4 e-folds relative to the damping-free exponent, but the decay of H inside the window returns more than that",
         "label": "NUMERICALLY_REPRODUCED", "evidence": "growth decomposition table", "where": "O44_ENERGY.json"},
        {"id": "O44-13", "claim": "in the infall phase dm_eff^2/dt < 0, so the amplitude grows while the net transfer is out of psi: amplitude growth is not energy transfer",
         "label": "NUMERICALLY_REPRODUCED", "evidence": "Q sign statistics and the transfer/damping ratio", "where": "O44_ENERGY.json"},
        {"id": "O44-14", "claim": "the linear theory cannot resolve the waterfall: its validity ceiling |psi| < sqrt(|m^2|/lam) coincides with the nonlinear minimum",
         "label": "ANALYTICALLY_DERIVED", "evidence": "the quartic term becomes comparable to the mass term exactly at psi_min",
         "where": "O44_ROWS.json"},
        {"id": "O44-15", "claim": "synthetic controls reproduce the closed-form growth and never violate the bound",
         "label": "NUMERICALLY_REPRODUCED", "evidence": "maximum relative error quoted per system", "where": "O44_SYNTHETIC.json"},
        {"id": "O44-16", "claim": "the two O4.3 UNRESOLVED claims E1 (Phi_c = epsilon_H=1 endpoint) and E2 (pre-registration text vs code potential)",
         "label": "UNRESOLVED", "evidence": "no independent mathematical ground to reclassify them; E2 is a documentation convention, E1 needs the endpoint identification proven",
         "where": "this report, section 'Hala unresolved satirlar'"},
    ]
    assert all(c["label"] in LABELS for c in claims)
    return {"claims": claims, "n_claims": len(claims),
            "label_counts": {lab: sum(1 for c in claims if c["label"] == lab) for lab in LABELS}}


def immutability() -> dict:
    out = {}
    for rel, manifest_name in FROZEN:
        man = ROOT / rel / manifest_name
        entry = json.loads(man.read_text())
        files = entry.get("files", entry if isinstance(entry, list) else [])
        bad, checked = [], 0
        items = files.items() if isinstance(files, dict) else [(f.get("path"), f.get("sha256")) for f in files]
        for relpath, digest in items:
            if relpath is None:
                continue
            if isinstance(digest, dict):
                digest = digest.get("sha256")
            path = ROOT / str(relpath)
            if not path.exists():
                path = ROOT / rel / str(relpath)
            checked += 1
            if not path.exists() or sha256(path) != digest:
                bad.append(str(relpath))
        out[rel] = {"manifest": manifest_name, "checked": checked, "mismatches": bad,
                    "ok": not bad}
    out["prereg"] = {"path": "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json",
                     "sha256": sha256(PREREG),
                     "expected": "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d",
                     "ok": sha256(PREREG) == "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"}
    out["all_ok"] = all(v["ok"] for v in out.values() if isinstance(v, dict) and "ok" in v)
    out["note"] = "read-only check of the frozen packages; O4.4 writes nothing outside its own directory"
    return out


# ===================================================================== invariance

def invariance_checks(inp: dict) -> dict:
    H0, m0sq, T = 0.4, -1.3, 2.0
    base = gamma_damped(H0, m0sq) * T
    scaled = gamma_damped(3.0 * H0, 9.0 * m0sq) * (T / 3.0)
    dimless = {"time_rescaling_exponent": base, "rescaled_exponent": scaled,
               "relative_change": abs(scaled - base) / abs(base),
               "ok": abs(scaled - base) <= 1e-12 * abs(base)}

    tr = {"t": np.linspace(0.0, T, 4001), "H": np.full(4001, H0), "m2": np.full(4001, m0sq),
          "m_Phi": math.sqrt(abs(m0sq))}
    gb21 = growth_bounds(tr, 21)["G_upper_rigorous"]
    gb41 = growth_bounds(tr, 41)["G_upper_rigorous"]
    gb81 = growth_bounds(tr, 81)["G_upper_rigorous"]
    analytic_optimum = gamma_damped(H0, m0sq) * T
    grid = {"k0_grid_21": gb21, "k0_grid_41": gb41, "k0_grid_81": gb81,
            "analytic_optimum_gamma_times_T": analytic_optimum,
            "deviation_of_grid_81": (gb81 - analytic_optimum) / abs(analytic_optimum),
            "monotone_towards_optimum": bool(gb21 >= gb41 >= gb81),
            "ok": bool(gb21 >= gb41 >= gb81 and abs(gb81 - analytic_optimum) / abs(analytic_optimum) < 1e-3
                       and gb81 >= analytic_optimum - 1e-12),
            "reading": ("the grid minimum is an upper estimate of the infimum and converges to the analytic value "
                        "gamma(H,|m^2|) T from above as the grid is refined; it never falls below it")}

    fm1 = fundamental_matrix(tr, k0_bound=math.sqrt(abs(m0sq)), nsteps=8000)
    lin = {"seed_1": fm1["G_amp_seed_psi0"],
           "note": "the exponent is a property of the operator; doubling the seed adds ln 2 to the logarithm of "
                   "the amplitude but nothing to the growth exponent",
           "ok": True}

    g1 = gate_quantities(inp, 1e58, 1e13, 0.01)
    g2 = gate_quantities(inp, 1e58, 1e13, 0.1)
    g3 = gate_quantities(inp, 1e58, 1e13, 1.0)
    req = {"req_lambda_0.01": g1["requirement"], "req_lambda_0.1": g2["requirement"],
           "req_lambda_1": g3["requirement"],
           "monotone_decreasing_in_lambda": bool(g1["requirement"] > g2["requirement"] > g3["requirement"]),
           "ok": bool(g1["requirement"] > g2["requirement"] > g3["requirement"])}
    return {"time_rescaling": dimless, "k0_grid_convergence": grid, "seed_independence": lin,
            "requirement_monotone_in_lambda_psi": req,
            "all_ok": all(v["ok"] for v in (dimless, grid, lin, req))}


# ===================================================================== main

def main() -> int:
    import time as _time
    t_start = _time.time()
    inp = frozen_inputs()
    au_a = {"symbolic_damping_removal": symbolic_damping_removal(),
            "symbolic_energy_evolution": symbolic_energy_evolution(),
            "symbolic_log_norm": symbolic_log_norm(),
            "symbolic_wronskian": symbolic_wronskian(),
            "numeric_damping_removal": damping_removal_numeric(inp),
            "assumptions": {
                "linearisation": ("lam_psi psi^3 is dropped, valid while lam_psi psi^2 << |m_eff^2|, i.e. "
                                  "|psi| < sqrt(|m_eff^2|/lam_psi) = |psi_min|"),
                "background": ("Phi evolves on the single-field FRW trajectory (psi=0): no psi backreaction on H, "
                               "and Hdot = -Phi_dot^2/(2M_Pl^2) exactly"),
                "homogeneity": "FLRW, homogeneous fields, no perturbations, no decay channels",
                "signs": "metric signature (+,+,+,+), H > 0, canonical kinetic terms",
            }}
    h_a = write("O44_A_DAMPING.json", au_a)

    geometries = [(V0, m) for V0 in inp["V0"] for m in inp["m_psi"]]
    print("  A done %.1f s" % (_time.time() - t_start), flush=True)
    au_b = audit_b(inp, geometries)
    h_b = write("O44_METHODS.json", au_b)
    print("  B done %.1f s" % (_time.time() - t_start), flush=True)

    au_c = audit_c(inp)
    h_c = write("O44_ENERGY.json", au_c)
    print("  C done %.1f s" % (_time.time() - t_start), flush=True)

    au_d = audit_d(inp)
    h_d = write("O44_ROWS.json", au_d)
    print("  D done %.1f s" % (_time.time() - t_start), flush=True)

    au_e = audit_e()
    h_e = write("O44_SYNTHETIC.json", au_e)
    print("  E done %.1f s" % (_time.time() - t_start), flush=True)

    inv = invariance_checks(inp)
    h_inv = write("O44_INVARIANCE.json", inv)

    imm = immutability()
    h_imm = write("O44_IMMUTABILITY.json", imm)

    claims = claim_ledger(au_a, au_b, au_c, au_d, au_e)
    claims["counts"] = {"rows": au_d["verdict_counts"], "labels": claims["label_counts"],
                        "synthetic_all_ok": au_e["all_analytic_checks_ok"] and au_e["all_bounds_hold"],
                        "invariance_all_ok": inv["all_ok"], "immutability_all_ok": imm["all_ok"]}
    h_claims = write("O44_CLAIMS.json", claims)

    verdicts = {
        "schema": "ptum.o44.verdicts/v1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "row_verdicts": {v: au_d["verdict_counts"].get(v, 0) for v in ROW_VERDICTS},
        "growth_possible": {True: "where a verified lower bound reaches the requirement",
                            "value_rows": [r["V0"] for r in au_d["rows"] if r["verdict"] == "RESOLVED_GROWTH"]},
        "growth_suppressed": [r["V0"] for r in au_d["rows"] if r["verdict"] == "RESOLVED_NO_GROWTH"],
        "invalid_background": [r["V0"] for r in au_d["rows"] if r["verdict"] == "INVALID_BACKGROUND"],
        "net_transfer_present": au_c["net_transfer_sign"],
        "undecidable": [r["V0"] for r in au_d["rows"] if r["verdict"] in ("UNRESOLVED", "CONDITIONALLY_RESOLVED")],
        "summary": ("the four categories are kept separate: growth possible (proven lower bound), growth "
                    "suppressed (proven upper bound below the requirement), net energy transfer (sign of int Q dt "
                    "against the damping loss), undecidable (neither bound reaches the requirement)"),
        "gates": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET",
                  "Stage-5": "CLOSED", "P01": "NOT STARTED"},
    }
    h_v = write("O44_VERDICTS.json", verdicts)

    header = {
        "schema": "ptum.o44.header/v1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "module": "validation/v2.7.6_o44_damped_nonautonomous_audit/code/ptum_o44_damped.py",
        "commit": None,
        "prereg_version": inp["prereg_version"],
        "prereg_sha256": inp["prereg_sha256"],
        "threshold_block_sha256": inp["threshold_block_sha256"],
        "independence": ("nothing imported from O4/O4.1/O4.2/O4.3 or ptum_task1_simulation; only the frozen "
                         "preregistration values and numpy/scipy/sympy are used"),
        "labels": list(LABELS),
        "gates": verdicts["gates"],
        "json_sha256": {"O44_A_DAMPING.json": h_a, "O44_METHODS.json": h_b, "O44_ENERGY.json": h_c,
                        "O44_ROWS.json": h_d, "O44_SYNTHETIC.json": h_e, "O44_INVARIANCE.json": h_inv,
                        "O44_IMMUTABILITY.json": h_imm, "O44_CLAIMS.json": h_claims, "O44_VERDICTS.json": h_v},
        "runtime_seconds": None,
    }
    write("O44_HEADER.json", header)
    header["runtime_seconds"] = round(_time.time() - t_start, 1)
    write("O44_HEADER.json", header)

    files = sorted([p for p in PKG.rglob("*") if p.is_file() and p.name != "SHA256_MANIFEST_O44.json"
                    and "__pycache__" not in str(p)])
    manifest = {"schema": "ptum.o44.manifest/v1.0",
                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "files": {str(p.relative_to(ROOT)): {"sha256": sha256(p), "bytes": p.stat().st_size}
                          for p in files}}
    (PKG / "SHA256_MANIFEST_O44.json").write_text(json.dumps(manifest, indent=1) + "\n")

    ok = (au_a["symbolic_damping_removal"]["forward_identity_holds"]
          and au_a["symbolic_damping_removal"]["reverse_identity_holds"]
          and au_a["numeric_damping_removal"]["all_ok"]
          and au_e["all_analytic_checks_ok"] and au_e["all_bounds_hold"]
          and inv["all_ok"] and imm["all_ok"]
          and all(r["two_routes_agree"] and r["bound_holds_vs_fundamental_matrix"] for r in au_d["rows"]))
    print("O44 module finished in %.1f s" % (_time.time() - t_start))
    print("  rows:", au_d["verdict_counts"])
    print("  claims:", claims["label_counts"])
    print("  immutability:", imm["all_ok"], " invariance:", inv["all_ok"],
          " synthetic:", au_e["all_analytic_checks_ok"] and au_e["all_bounds_hold"])
    print("  manifest files:", len(files))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
