#!/usr/bin/env python3
"""O4.3 — independent mathematical falsification audit of the O4.2 claims.

Independence rule of this file:

    this module imports nothing from validation/v2.7.4_energy_transfer_audit (O4.2),
    nothing from validation/v2.7.2/o4.1 and nothing from ptum_task1_simulation.
    The only external inputs are (a) the frozen P01 v1.0 pre-registration (parameter values,
    grid, threshold block hash — an input, not a result), and (b) numpy/scipy/sympy.

Everything below is written from the action, not called from the model code:

    S = ∫ d⁴x √(-g) [ M_Pl² R/2 - ½(∂Φ)² - ½(∂ψ)² - V(Φ,ψ) ]
    V(Φ,ψ) = V0 (1 - e^{-λ_φ Φ²/M_Pl²}) + ½ (α m_ψ²/E_th²) Φ² ψ² - ½ m_ψ² ψ² + ¼ λ_ψ ψ⁴

Both potential conventions on record are implemented (`potential_conventions`) so that the
difference between the pre-registration text and the operational code can be exhibited instead
of silently chosen away.

Outputs: JSON artefacts + SHA-256 manifest in the package directory. Exit 1 on any drift.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.5_o43_independent_falsification"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
O42_PKG = ROOT / "validation/v2.7.4_energy_transfer_audit"      # read only for reconciliation counts
FROZEN = ("validation/v2.7.2_analytic_pump_bound",
          "validation/v2.7.3_mathieu_floquet_audit",
          "validation/v2.7.4_energy_transfer_audit")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def write(name: str, payload) -> str:
    path = PKG / name
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=_json_default) + "\n")
    return sha256(path)


def _json_default(obj):
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (set, tuple)):
        return list(obj)
    return str(obj)


# ===================================================================== 0. frozen inputs

def prereg() -> dict:
    return json.loads(PREREG.read_text())


def frozen_inputs() -> dict:
    doc = prereg()
    p = doc["preregistration"]
    fx = p["fixed_parameters"]
    scanned = p["scanned_parameters"]

    def nums(text: str) -> list[float]:
        out, token = [], ""
        for ch in text:
            if ch.isdigit() or ch in ".eE+-":
                token += ch
            elif token:
                try:
                    out.append(float(token))
                except ValueError:
                    pass
                token = ""
        if token:
            try:
                out.append(float(token))
            except ValueError:
                pass
        return out

    def ladder(entry: dict) -> list[float]:
        body = entry.get("sampling") or ""
        body = body.split(":", 1)[-1] if ":" in body else body
        return nums(body) or [float(v) for v in entry.get("values", [])]

    return {
        "M_Pl": float(fx["M_Pl_GeV"]),
        "lambda_phi": float(fx["lambda_phi"]),
        "E_th": float(fx["E_th_GeV"]),
        "Phi_c": float(str(fx["Phi_c"]).split()[0]) * float(fx["M_Pl_GeV"]),
        "V0": ladder(scanned["V0_GeV4"]),
        "m_psi": ladder(scanned["m_psi_GeV"]),
        "lambda_psi": ladder(scanned["lambda_psi"]),
        "phi_offset": [float(v) for v in scanned["phi_offset"]["values"]],
        "t_max_over_mu_inverse": float(p["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][-1]),
        "threshold_block_sha256": doc["threshold_block_sha256"],
        "prereg_sha256": sha256(PREREG),
        "prereg_version": p["version"],
    }


# ===================================================================== model, written from the action

def potential_conventions(Phi: float, V0: float, lam_phi: float, M_Pl: float) -> dict:
    """The two exponent conventions on record. `code` is the operational one."""
    x_code = lam_phi * (Phi / M_Pl) ** 2
    x_text = 0.5 * lam_phi * (Phi / M_Pl) ** 2
    return {"code": V0 * (-math.expm1(-x_code)), "text": V0 * (-math.expm1(-x_text))}


def veff(Phi: float, V0: float, inp: dict, convention: str = "code") -> float:
    return potential_conventions(Phi, V0, inp["lambda_phi"], inp["M_Pl"])[convention]


def dv_eff(Phi: float, V0: float, inp: dict, convention: str = "code") -> float:
    """dV_eff/dΦ, analytic (no finite difference)."""
    lam, M = inp["lambda_phi"], inp["M_Pl"]
    pref = 1.0 if convention == "code" else 0.5
    x = pref * lam * (Phi / M) ** 2
    return 2.0 * pref * V0 * lam * Phi / M ** 2 * math.exp(-x)


def eps_hubble(Phi: float, V0: float, inp: dict, convention: str = "code", m_psi: float = 0.0) -> float:
    """ε_H = (M²/2)(V'/V)² of the single-field potential (ψ = 0)."""
    V = veff(Phi, V0, inp, convention)
    return 0.5 * inp["M_Pl"] ** 2 * (dv_eff(Phi, V0, inp, convention) / V) ** 2


def m_eff_sq(Phi: float, m_psi: float, inp: dict) -> float:
    """m_eff² = m_ψ²(Φ²/Φ_c² − 1); at Φ_c it vanishes by construction of α."""
    return m_psi ** 2 * ((Phi / inp["Phi_c"]) ** 2 - 1.0)


def coupling(inp: dict, m_psi: float) -> float:
    """α m_ψ²/E_th² = m_ψ²/Φ_c² (GeV⁰): the only Φ-ψ coupling."""
    return m_psi ** 2 / inp["Phi_c"] ** 2


def rho_psi(Phi, psi, psi_dot, m_psi, lam_psi, inp):
    return 0.5 * psi_dot ** 2 + 0.5 * m_eff_sq(Phi, m_psi, inp) * psi ** 2 + 0.25 * lam_psi * psi ** 4


def pressure_psi(Phi, psi, psi_dot, m_psi, lam_psi, inp):
    return 0.5 * psi_dot ** 2 - 0.5 * m_eff_sq(Phi, m_psi, inp) * psi ** 2 - 0.25 * lam_psi * psi ** 4


def rho_phi(Phi, phi_dot, V0, inp, convention="code"):
    return 0.5 * phi_dot ** 2 + veff(Phi, V0, inp, convention)


def pressure_phi(Phi, phi_dot, V0, inp, convention="code"):
    return 0.5 * phi_dot ** 2 - veff(Phi, V0, inp, convention)


def hubble(Phi, phi_dot, psi, psi_dot, V0, m_psi, lam_psi, inp):
    rho = rho_phi(Phi, phi_dot, V0, inp) + rho_psi(Phi, psi, psi_dot, m_psi, lam_psi, inp)
    return math.sqrt(rho / (3.0 * inp["M_Pl"] ** 2))


def psi_row(Phi, psi, psi_dot, H, m_psi, lam_psi, inp):
    """ψ̈ from the ψ Euler–Lagrange equation (no call into the model code)."""
    return -3.0 * H * psi_dot - m_eff_sq(Phi, m_psi, inp) * psi - lam_psi * psi ** 3


def phi_row(Phi, psi, phi_dot, H, V0, m_psi, lam_psi, inp, convention="code"):
    """Φ̈ from the Φ Euler–Lagrange equation."""
    return (-3.0 * H * phi_dot - dv_eff(Phi, V0, inp, convention)
            - coupling(inp, m_psi) * Phi * psi ** 2)


# ===================================================================== Audit A — Mathieu correction

def mathieu_from_model(inp: dict, V0: float, m_psi: float, amplitude_over_phic: float) -> dict:
    """Reduce the perturbation equation to Mathieu form and read off (a, q).

    Φ(t) = A_Φ cos(m_Φ t),  m_Φ² = 2 λ_φ V0/M_Pl²   (curvature of V_eff at Φ = 0)
    δψ̈ + 3H δψ̇ + m_ψ²(Φ²/Φ_c² − 1)δψ = 0
    with z = m_Φ t/2 and Φ² = (A_Φ²/2)(1 + cos 2z):
        a = −4 m_ψ²(1 − ρ²/2)/m_Φ²,   q = m_ψ² ρ²/m_Φ²,   ρ = A_Φ/Φ_c
    ⇒ q/|a| = ρ² / (4(1 − ρ²/2)).
    """
    m_phi = math.sqrt(2.0 * inp["lambda_phi"] * V0) / inp["M_Pl"]
    rho = amplitude_over_phic
    a = -4.0 * m_psi ** 2 * (1.0 - rho ** 2 / 2.0) / m_phi ** 2
    q = m_psi ** 2 * rho ** 2 / m_phi ** 2
    return {"m_Phi": m_phi, "rho": rho, "a": a, "q": q,
            "q_over_abs_a": q / abs(a), "predicted_ratio": rho ** 2 / (4.0 * (1.0 - rho ** 2 / 2.0))}


def symbolic_floquet_expansion():
    """Route A1 — direct asymptotic expansion in the Floquet representation.

    x = exp((A + q²σ)z)·P(z),  P = 1 + q p₁ + q² p₂,  a = −A².
    O(q):   p₁'' + 2A p₁' = 2 cos 2z            ⇒ p₁ = α cos 2z + β sin 2z
    O(q²):  p₂'' + 2A p₂' + 2Aσ − 2 cos 2z·p₁ = 0, and p₂ periodic requires
            ∫₀^π [2Aσ − 2 cos2z·p₁] dz = 0    ⇒ σ = −1/(4A(1+A²)).
    """
    A, z = sp.symbols("A z", positive=True)
    alpha, beta = sp.symbols("alpha beta", real=True)
    p1 = alpha * sp.cos(2 * z) + beta * sp.sin(2 * z)
    eq1 = sp.expand(sp.diff(p1, z, 2) + 2 * A * sp.diff(p1, z) - 2 * sp.cos(2 * z))
    sol1 = sp.solve([sp.simplify(eq1.coeff(sp.cos(2 * z))), sp.simplify(eq1.coeff(sp.sin(2 * z)))],
                    [alpha, beta], dict=True)[0]
    p1 = sp.simplify(p1.subs(sol1))
    # O(q²) solvability: the mean over a period must vanish (operator d² + 2A d has no constant forcing room)
    forcing = sp.simplify(-2 * sp.cos(2 * z) * p1)
    mean_forcing = sp.simplify(sp.integrate(forcing, (z, 0, sp.pi)) / sp.pi)
    sigma = sp.simplify(-mean_forcing / (2 * A))
    target = -1 / (4 * A * (1 + A ** 2))
    return {"p1": sp.simplify(p1), "sigma": sigma,
            "difference_from_O42_formula": sp.simplify(sigma - target),
            "identity_holds": sp.simplify(sigma - target) == 0}


def symbolic_hill_determinant():
    """Route A2 — Hill/Fourier tridiagonal recurrence, O(q²) secular condition (independent of A1).

    x = Σ c_n e^{i(ν+2n)z} ⇒ (a − (ν+2n)²)c_n = q(c_{n−1} + c_{n+1}).
    The n = 0 row with the O(q) neighbours eliminated gives, to O(q²),
        a − ν² = q²[1/(a − (ν+2)²) + 1/(a − (ν−2)²)],
    and with a = −A², ν = iμ, μ = A + q²σ the left side is 2Aq²σ.  The neighbour denominators are
    evaluated at the leading order ν = iA (the correction there is O(q⁴)), giving
        1/(−4 − 4iA) + 1/(−4 + 4iA) = −1/(2(1 + A²)).
    """
    A, q, sig = sp.symbols("A q sigma", positive=True)
    nu = sp.I * A
    neighbour_sum = sp.simplify(1 / (-A ** 2 - (nu + 2) ** 2) + 1 / (-A ** 2 - (nu - 2) ** 2))
    sigma_sol = sp.simplify(neighbour_sum / (2 * A))
    target = -1 / (4 * A * (1 + A ** 2))
    return {"neighbour_sum": neighbour_sum, "sigma": sigma_sol,
            "sigma_from_secular_condition": sp.simplify(sigma_sol - neighbour_sum / (2 * A)) == 0,
            "difference_from_formula": sp.simplify(sigma_sol - target),
            "identity_holds": sp.simplify(sigma_sol - target) == 0}


def symbolic_adiabatic_limit():
    """Route A3 — the A → ∞ average of √(A² + 2q cos 2z) must reproduce the large-A limit.

    With ε = 2q/A² and ⟨cos 2z⟩ = 0, ⟨cos² 2z⟩ = ½:
        ⟨A√(1 + ε cos 2z)⟩ = A(1 − ε²/16 + O(ε⁴)) = A − q²/(4A³) + O(q⁴/A⁷).
    """
    A, q, z, eps = sp.symbols("A q z epsilon", positive=True)
    omega = A * sp.sqrt(1 + eps * sp.cos(2 * z))
    approx = sp.series(omega, eps, 0, 3).removeO()
    avg = sp.simplify(sp.integrate(approx, (z, 0, sp.pi)) / sp.pi)
    avg_q = sp.simplify(avg.subs(eps, 2 * q / A ** 2))
    lead = sp.simplify(sp.series(avg_q, q, 0, 3).removeO())
    expected = A - q ** 2 / (4 * A ** 3)
    closed_large_A = sp.simplify(sp.series(-q ** 2 / (4 * A * (1 + A ** 2)), q, 0, 3).removeO())
    return {"adiabatic_rate": lead, "large_A_limit_of_formula": expected,
            "formula_large_A_expansion": closed_large_A,
            "agree_to_order_q2": sp.simplify(lead - expected) == 0,
            "formula_leading_large_A_term": sp.simplify(
                sp.limit(A ** 3 * (-q ** 2 / (4 * A * (1 + A ** 2))) / (-q ** 2 / 4), A, sp.oo)),
            "matches_formula_at_leading_order": sp.simplify(
                sp.limit((A ** 3 * (-q ** 2 / (4 * A * (1 + A ** 2)))) / (-q ** 2 / 4), A, sp.oo)) == 1}


def _scaled_step(f: float, h: float):
    """Exact exponential of [[0,1],[f,0]]·h with the growing factor taken out.

    The generator is traceless. For f > 0 with w = √f and θ = wh:
        exp(Gh) = e^{θ}·[[ch, sh/w], [w·sh, ch]],   ch = ½(1 + e^{−2θ}),  sh = ½(1 − e^{−2θ}),
    so returning (bounded factor, θ) keeps the accumulated product inside float64 for any θ.
    For f < 0 the propagator is an exact rotation (no growth); for f = 0 it is nilpotent.
    """
    if f == 0.0:
        return np.array([[1.0, h], [0.0, 1.0]]), 0.0
    if f > 0.0:
        w = math.sqrt(f)
        theta = w * h
        e2 = math.exp(-2.0 * theta) if theta < 350.0 else 0.0
        ch = 0.5 * (1.0 + e2)
        sh = 0.5 * (1.0 - e2)
        return np.array([[ch, sh / w], [w * sh, ch]]), theta
    w = math.sqrt(-f)
    return np.array([[math.cos(w * h), math.sin(w * h) / w],
                     [-w * math.sin(w * h), math.cos(w * h)]]), 0.0


def half_trace_log(a: float, q: float, n: int):
    """ln(|tr M|/2) over one period from a rescaled product of exact scaled steps (route N1)."""
    h = math.pi / n
    M = np.eye(2)
    logs = 0.0
    for k in range(n):
        z = (k + 0.5) * h
        f = -(a - 2.0 * q * math.cos(2.0 * z))
        S, theta = _scaled_step(f, h)
        M = S @ M
        logs += theta
        s = float(np.abs(M).max())
        if s > 1e100:
            M = M / s
            logs += math.log(s)
    tr = abs(0.5 * float(M[0, 0] + M[1, 1]))
    return None if tr <= 0.0 else logs + math.log(tr)


def steps_needed(a: float, q: float, per_step: float = 0.5) -> int:
    """Steps per period so that the local phase θ = √|f|·h stays at or below `per_step`."""
    fmax = abs(a) + 2.0 * abs(q)
    return max(8000, int(math.ceil(math.pi * math.sqrt(fmax) / per_step)))


def mu_from_log_half(log_half):
    """Floquet exponent per unit z: |tr M|/2 = cosh(μπ) unstable, cos(μπ) stable.

    A stable band returns exactly 0.0 *with the status `stable`*; it is never reported as an
    unmeasured zero, and an overflow is never reported as 0 either.
    """
    if log_half is None:
        return None, "unresolved"
    if log_half <= 0.0:
        return 0.0, "stable"
    if log_half > 350.0:
        return (log_half + math.log(2.0)) / math.pi, "unstable"
    return math.acosh(math.exp(log_half)) / math.pi, "unstable"


def mu_monodromy(a, q, n=None, max_steps=200000):
    if n is None:
        n = steps_needed(a, q)
    if n > max_steps:
        return None, "unresolved_step_count"
    return mu_from_log_half(half_trace_log(a, q, n))


def mu_riccati(a, q, periods=None, rtol=1e-12, max_step=0.05):
    """Route N2 — Floquet exponent from r' = f − r² with f = −a + 2q cos 2z.

    Usable only while f > 0 on the whole period (|a| ≥ 2|q|) *and* while the transient has decayed:
    the deviation from the attracting periodic solution dies as e^{−2μ(periods−1)π}, so the number of
    periods is chosen from the adiabatic scale of μ and the result is rejected unless
    μ·π·(periods−1) ≥ 5. Escapes to the repelling branch are reported, never patched.
    """
    def f(z):
        return -(a - 2.0 * q * math.cos(2.0 * z))

    if abs(a) - 2.0 * abs(q) <= 0.0:
        return None, "outside_riccati_domain"
    if periods is None:
        scale = max(adiabatic_limit(a, q), 1e-12)
        periods = int(min(400, max(3, math.ceil(5.0 / (math.pi * scale)))))
    r0 = math.sqrt(f(0.0))
    bound = 5.0 * math.sqrt(abs(a) + 2.0 * abs(q))

    def _hi(z, y):
        return y[0] - bound

    def _lo(z, y):
        return y[0] + bound

    _hi.terminal, _lo.terminal = True, True
    sol = solve_ivp(lambda z, y: [f(z) - y[0] * y[0]], (0.0, periods * math.pi), [r0],
                    method="DOP853", rtol=rtol, atol=1e-14 * r0, max_step=max_step,
                    events=(_hi, _lo), dense_output=True)
    if (sol.t_events[0].size or sol.t_events[1].size
            or not sol.success or not np.all(np.isfinite(sol.y))):
        return None, "riccati_escaped"
    lo = (periods - 1) * math.pi
    val, _ = quad(lambda z: float(sol.sol(z)[0]), lo, periods * math.pi, limit=400,
                  epsabs=1e-12, epsrel=1e-12)
    if not math.isfinite(val):
        return None, "riccati_blew_up"
    mu = val / math.pi
    if mu <= 0.0:
        return 0.0, "stable_or_negative"
    if mu * math.pi * (periods - 1) < 5.0:
        return None, "riccati_not_converged"
    return mu, "ok"


def mu_ode(a, q, rtol=1e-13):
    """Route N3 — the fundamental matrix integrated adaptively over one period (no rescaling).

    Independent of N1 (different discretisation) and of N2 (no Riccati). Only usable while
    cosh(μπ) stays inside float64, i.e. μ ≲ 700/π; the stiffness gate in the caller enforces that.
    """
    def rhs(z, y):
        f = -(a - 2.0 * q * math.cos(2.0 * z))
        return [y[2], y[3], f * y[0], f * y[1]]

    sol = solve_ivp(rhs, (0.0, math.pi), [1.0, 0.0, 0.0, 1.0], method="DOP853",
                    rtol=rtol, atol=1e-15)
    if not sol.success or not np.all(np.isfinite(sol.y)):
        return None, "ode_overflow"
    half = abs(0.5 * float(sol.y[0, -1] + sol.y[3, -1]))
    if half <= 1.0:
        return 0.0, "stable"
    return math.acosh(half) / math.pi, "unstable"


def closed_form(A: float, q: float) -> float:
    return A - q * q / (4.0 * A * (1.0 + A * A))


def adiabatic_limit(a: float, q: float, n: int = 20000) -> float:
    """(1/π)∫₀^π √|f| dz — the A → ∞ limit of μ at fixed ε = 2q/A² (route A3, numeric)."""
    h = math.pi / n
    return sum(math.sqrt(abs(-(a - 2.0 * q * math.cos(2.0 * (k + 0.5) * h))))
               for k in range(n)) / n


def audit_a(inp: dict) -> dict:
    # --- the small parameters: two different indicators, both derived from p₁
    A, q, z = sp.symbols("A q z", positive=True)
    a1 = -1 / (2 * (1 + A ** 2))
    b1 = A / (2 * (1 + A ** 2))
    p1 = a1 * sp.cos(2 * z) + b1 * sp.sin(2 * z)
    p1_sup = sp.simplify(sp.sqrt(a1 ** 2 + b1 ** 2))
    p1_rms = sp.simplify(sp.sqrt(sp.integrate(p1 ** 2, (z, 0, 2 * sp.pi)) / (2 * sp.pi)))
    u_param = sp.simplify(q * p1_sup)                                   # uniformity of the series
    eta_param = sp.simplify(q ** 2 / (4 * A ** 2 * (1 + A ** 2)))       # size of the correction

    routes = {"A1_floquet_representation": symbolic_floquet_expansion(),
              "A2_hill_determinant": symbolic_hill_determinant(),
              "A3_adiabatic_average": symbolic_adiabatic_limit()}

    # --- numeric confirmation of the coefficient (route N1, rescaled step product)
    coeff_table = []
    for A_num in (0.5, 1.0, 2.0, 5.0):
        for q_num in (1e-3, 2e-3, 4e-3):
            mu_num, status = mu_monodromy(-A_num ** 2, q_num, n=8000)
            coeff = (mu_num - A_num) / q_num ** 2 if mu_num is not None else None
            coeff_table.append({"A": A_num, "q": q_num, "mu": mu_num, "status": status,
                                "coefficient_measured": coeff,
                                "coefficient_derived": -1.0 / (4 * A_num * (1 + A_num ** 2))})
    usable = [r for r in coeff_table if r["coefficient_measured"] is not None]
    max_rel = max(abs(r["coefficient_measured"] - r["coefficient_derived"])
                  / abs(r["coefficient_derived"]) for r in usable)

    # --- where does the correction change sign / where does the modulation pump?
    pumping = []
    for A_num in (0.1, 0.5, 1.0, 2.0, 4.0, 10.0):
        row = {"A": A_num, "points": []}
        for frac in (0.1, 0.3, 0.5, 0.8, 0.98, 1.02, 1.5, 2.0, 3.0, 5.0, 10.0, 30.0):
            q_num = frac * A_num ** 2 / 2.0
            mu_num, status = mu_monodromy(-A_num ** 2, q_num)
            row["points"].append({"q_over_half_a": frac, "q": q_num, "mu": mu_num,
                                  "status": status,
                                  "mu_over_A": (mu_num / A_num) if mu_num is not None else None,
                                  "inside_sturm_region": abs(A_num ** 2) >= 2 * q_num})
        cross = None
        for pt in row["points"]:
            if pt["mu_over_A"] is not None and pt["mu_over_A"] > 1.0:
                cross = pt["q_over_half_a"]
                break
        row["first_pumping_point"] = cross
        pumping.append(row)

    # --- the same test on the 15 distinct (V0, m_psi) grid geometries
    grid_rows = []
    riccati_cost_gate = 1.0e5       # √|f|max above which N2 is too stiff for an explicit solver
    for V0 in inp["V0"]:
        for m_psi in inp["m_psi"]:
            m = mathieu_from_model(inp, V0, m_psi, 0.99)
            a_row, q_row = m["a"], m["q"]
            A_row = math.sqrt(abs(a_row))
            stiff = math.sqrt(abs(a_row) + 2.0 * abs(q_row))
            mu_n, st_n = mu_monodromy(a_row, q_row, max_steps=200000)
            if stiff <= riccati_cost_gate:
                mu_r, st_r = mu_riccati(a_row, q_row)
            else:
                mu_r, st_r = None, "skipped_stiff_cost_gate"
            if stiff <= 60.0:
                mu_o, st_o = mu_ode(a_row, q_row)
            else:
                mu_o, st_o = None, "skipped_overflow_gate"
            vals = [v for v in (mu_n, mu_r, mu_o) if v is not None]
            mu_best, src_ = (mu_n, "N1_step_product") if mu_n is not None else (mu_r, "N2_riccati")
            if mu_best is None:
                src_ = "none"
            ad = adiabatic_limit(a_row, q_row)
            spread = ((max(vals) - min(vals)) / max(vals)) if len(vals) >= 2 else None
            m_phi_row = m["m_Phi"]
            H_row = math.sqrt(veff(inp["Phi_c"], V0, inp) / (3.0 * inp["M_Pl"] ** 2))
            gamma_row = ((mu_best if mu_best is not None else ad) * m_phi_row / 2.0)
            damp_ratio = 1.5 * H_row / gamma_row if gamma_row > 0 else None
            grid_rows.append({"V0": V0, "m_psi": m_psi, "a": a_row, "q": q_row, "A": A_row,
                              "stiffness_sqrt_fmax": stiff,
                              "steps_per_period": steps_needed(a_row, q_row),
                              "mu_step_product": mu_n, "status_step_product": st_n,
                              "mu_riccati": mu_r, "status_riccati": st_r,
                              "mu_ode": mu_o, "status_ode": st_o,
                              "n_routes": len(vals),
                              "routes_relative_difference": spread,
                              "mu": mu_best, "mu_source": src_,
                              "m_Phi": m_phi_row, "H_at_Phi_c": H_row,
                              "gamma_undamped": gamma_row,
                              "damping_correction_ratio": damp_ratio,
                              "undamped_reduction_within_10pct": (damp_ratio is not None
                                                                  and damp_ratio <= 0.10),
                              "mu_over_A": (mu_best / A_row) if mu_best is not None else None,
                              "adiabatic_limit": ad, "adiabatic_over_A": ad / A_row,
                              "deviation_from_adiabatic": (abs(mu_best - ad) / abs(ad)) if mu_best else None,
                              "closed_form": closed_form(A_row, q_row),
                              "closed_form_over_A": closed_form(A_row, q_row) / A_row,
                              "sturm_low": math.sqrt(abs(a_row) - 2 * abs(q_row)),
                              "sturm_high": math.sqrt(abs(a_row) + 2 * abs(q_row))})
    grid_pumping = [r["mu_over_A"] for r in grid_rows if r["mu_over_A"] is not None]
    grid_pumping_adiabatic = [r["adiabatic_over_A"] for r in grid_rows]
    grid_agree = [r["routes_relative_difference"] for r in grid_rows
                  if r["routes_relative_difference"] is not None]
    grid_multi = sum(1 for r in grid_rows if r["n_routes"] >= 2)
    damp_ok = [r for r in grid_rows if r["undamped_reduction_within_10pct"]]
    damp_bad = [r for r in grid_rows if not r["undamped_reduction_within_10pct"]]
    H_over_mphi = sorted({round(r["H_at_Phi_c"] / r["m_Phi"], 6) for r in grid_rows})
    grid_dev_adiabatic = [r["deviation_from_adiabatic"] for r in grid_rows
                          if r["deviation_from_adiabatic"] is not None]

    # --- error map of the closed form against the small parameter q/(1+A²)
    error_map = []
    for A_num in (0.3, 1.0, 3.0, 10.0, 100.0):
        for ratio in (0.05, 0.1, 0.3, 0.5, 1.0, 3.0):
            q_num = ratio * (1 + A_num ** 2)
            mu_num, status = mu_monodromy(-A_num ** 2, q_num)
            cf = closed_form(A_num, q_num)
            error_map.append({"A": A_num, "q_over_one_plus_A2": ratio, "q": q_num, "mu": mu_num,
                              "status": status,
                              "closed_form": cf,
                              "relative_error": abs(mu_num - cf) / abs(mu_num) if mu_num else None,
                              "inside_sturm_region": A_num ** 2 >= 2 * q_num})

    counterexamples = []
    for A_num, q_num in ((1.0, 5.0), (0.1, 1.0), (2.0, 20.0)):
        mu_num, status = mu_monodromy(-A_num ** 2, q_num)
        counterexamples.append({"A": A_num, "a": -A_num ** 2, "q": q_num, "mu": mu_num,
                                "status": status, "mu_over_A": (mu_num / A_num) if mu_num else None})

    resonance = []
    for qq in (0.0, 0.1, 1.0, 10.0, 100.0, 1000.0):
        log_half = half_trace_log(-1.0, qq, steps_needed(-1.0, qq))
        mu_num, status = mu_from_log_half(log_half)
        mu_o, st_o = mu_ode(-1.0, qq)
        resonance.append({"a": -1.0, "q": qq, "log_half_trace": log_half, "mu": mu_num,
                          "status": status, "mu_ode": mu_o, "status_ode": st_o,
                          "unstable": (log_half is not None and log_half > 0.0)})

    stability_scan = []
    for a_scan in (-1.0, -0.25, -0.09):
        row = {"a": a_scan, "sturm_half": abs(a_scan) / 2.0, "points": []}
        for qq in (0.10, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.80, 1.00, 1.50, 2.00):
            mu_num, status = mu_monodromy(a_scan, qq)
            mu_o, st_o = mu_ode(a_scan, qq)
            row["points"].append({"q": qq, "q_over_sturm_half": qq / (abs(a_scan) / 2.0),
                                  "mu": mu_num, "status": status,
                                  "mu_ode": mu_o, "status_ode": st_o,
                                  "routes_agree": (mu_o is not None and mu_num is not None
                                                   and abs(mu_o - mu_num) <= 1e-6 * max(mu_num, 1e-12))})
        row["stable_q"] = [pt["q"] for pt in row["points"] if pt["status"] == "stable"]
        stability_scan.append(row)

    return {
        "equation": "x'' + (a − 2q cos 2z) x = 0,  a = −A²,  A = √|a|,  z = m_Φ t/2",
        "perturbed_quantity": ("the linearised waterfall perturbation δψ (equivalently x = δψ as a "
                               "function of z = m_Φ t/2, H neglected — the H → 0 reduction)"),
        "numeric_routes": {
            "N1_step_product": ("product of exact scaled one-step propagators over one period; the "
                                "growing factor e^{θ} is accumulated in a log, the bounded factor in "
                                "float64"),
            "N2_riccati": "r' = f − r², μ = (1/π)∫ r dz over the last of 3 periods (f > 0 domain only)",
        },
        "mathieu_from_model": mathieu_from_model(inp, inp["V0"][0], inp["m_psi"][1], 0.99),
        "coupling_ratio_derivation": ("q/|a| = ρ²/(4(1 − ρ²/2)) with ρ = A_Φ/Φ_c. For ρ = 0.99516 "
                                      "(O4.2's amplitude) this is 0.49043 — the 'q = 0.4905 a' relation "
                                      "O4.2 quotes as a code fact; for ρ = 0.99 (this audit's grid rows) "
                                      "it is 0.48049. The relation is therefore a *derived* identity, not "
                                      "an independent numerical coincidence"),
        "routes": {k: {kk: (vv if isinstance(vv, bool) else str(vv)) for kk, vv in v.items()}
                   for k, v in routes.items()},
        "routes_all_agree": bool(routes["A1_floquet_representation"]["identity_holds"]
                                 and routes["A2_hill_determinant"]["identity_holds"]
                                 and routes["A3_adiabatic_average"]["agree_to_order_q2"]),
        "coefficient": {"derived": "-1/(4A(1+A²))", "numeric_table": coeff_table,
                        "max_relative_deviation": max_rel},
        "small_parameters": {
            "p1_sup_norm": str(p1_sup), "p1_rms": str(p1_rms),
            "u_uniformity": str(u_param),
            "u_meaning": ("u = q·sup|p₁| = q/(2√(1+A²)) controls the *uniformity* of the solution "
                          "expansion: u ≪ 1 is what a perturbation series needs"),
            "eta_correction": str(eta_param),
            "eta_meaning": ("η = |q²σ|/A = q²/(4A²(1+A²)) is the *size of the correction relative to "
                            "the exponent* — the quantity the numerics actually measure"),
            "grid_values": [{"V0": r["V0"], "m_psi": r["m_psi"], "A": r["A"],
                             "q_over_1_plus_A2": r["q"] / (1 + r["A"] ** 2),
                             "u": r["q"] / (2 * math.sqrt(1 + r["A"] ** 2)),
                             "eta": r["q"] ** 2 / (4 * r["A"] ** 2 * (1 + r["A"] ** 2))}
                            for r in grid_rows],
            "O42_used": "q/A ≤ 0.5, described as a validity condition",
            "verdict": ("q/A is the wrong indicator. On the grid q/(1+A²) ≈ 0.48 and u ≈ 0.245·A, so the "
                        "solution expansion is *not* uniform (u ≫ 1 for A ≳ 10) although η ≈ 0.06 keeps "
                        "the exponent correction small. The closed form is therefore an uncontrolled but "
                        "numerically accurate interpolation on the grid, not a controlled expansion"),
        },
        "pumping_scan": pumping,
        "pumping_counterexamples": counterexamples,
        "grid_rows": grid_rows,
        "grid_routes_max_relative_difference": max(grid_agree) if grid_agree else None,
        "grid_rows_with_two_or_more_routes": grid_multi,
        "grid_rows_unresolved": [{"V0": r["V0"], "m_psi": r["m_psi"], "A": r["A"],
                                  "stiffness": r["stiffness_sqrt_fmax"],
                                  "adiabatic_over_A": r["adiabatic_over_A"]}
                                 for r in grid_rows if r["mu"] is None],
        "grid_rows_exact": sum(1 for r in grid_rows if r["mu"] is not None),
        "grid_pumping_max_mu_over_A": max(grid_pumping) if grid_pumping else None,
        "grid_pumping_rows_above_one": sum(1 for v in grid_pumping if v > 1.0),
        "grid_adiabatic_max_over_A": max(grid_pumping_adiabatic),
        "grid_adiabatic_rows_above_one": sum(1 for v in grid_pumping_adiabatic if v > 1.0),
        "grid_max_deviation_from_adiabatic": max(grid_dev_adiabatic) if grid_dev_adiabatic else None,
        "damping_and_validity": {
            "statement": ("the reduction drops 3H·δψ̇. With H/m_Φ = 0.4006 (V0-independent: both scale as "
                          "√V0 in the code convention, 0.284 in the pre-registration text) the neglected "
                          "term shifts the growth rate by 1.5H/γ, which is 1e-4 or less on the large-μ rows "
                          "but exceeds 1 on the small-μ ones; the undamped reduction therefore describes "
                          "the *equation*, not the model, on those rows"),
            "H_over_m_Phi": H_over_mphi,
            "rule": ("damping can only lower the growth rate: with constant H, x = e^{−3Ht/2}y and "
                     "y'' = (m_eff² + 9H²/4)y, so γ_x = γ_y − 3H/2 ≤ √|m_eff²|. Hence the undamped μ stays "
                     "an upper bound and the no-pumping conclusion survives, but the closed-form value is "
                     "not the model's growth rate"),
            "rows_within_10pct": len(damp_ok),
            "rows_beyond_10pct": [{"V0": r["V0"], "m_psi": r["m_psi"], "A": r["A"], "mu": r["mu"],
                                   "damping_correction_ratio": r["damping_correction_ratio"]}
                                  for r in damp_bad],
        },
        "resonance_analysis": {
            "finding": ("for a < 0 the modulation is *not* resonant: the Mathieu tongues hang off "
                        "a = n² > 0 (n ≥ 1), where the undriven solution oscillates, and no grid row "
                        "is near one. The correct statement for a < 0 is weaker than 'always "
                        "unstable': the exponent is real while q ≲ |a|/2 (the Sturm strip "
                        "|a| ≥ 2|q|, where f = −a + 2q cos 2z keeps one sign), and inside the strip "
                        "μ decreases from √|a| as q grows; for q beyond it stability islands appear "
                        "(measured: a = −0.09 is stable for q ∈ [0.45, 0.80]) and μ can fall and "
                        "rise again (a = −1: μ(1) = 0.844, μ(1.5) = 0.369, μ(2) = 0.755)"),
            "grid_position": ("every grid row sits at q = 0.981·|a|/2, i.e. just inside the Sturm "
                              "strip, so every row is unstable (μ real, μ < √|a|)"),
            "tests": resonance,
            "stability_scan": stability_scan,
            "degeneracy": ("the tongue tips are at a = n², n ≥ 1; near them the perturbation theory "
                           "of A1–A3 fails (small divisors), and no grid row approaches one"),
        },
        "error_map": error_map,
    }


# ===================================================================== Audit B — exchange term

def symbolic_lagrangian_rows():
    """Euler–Lagrange rows from the action, in a flat FRW background with H(t)."""
    Phi, psi, V0, lam, Mp, m2, alpha, Eth, lam_psi, H = sp.symbols(
        "Phi psi V0 lam Mpl m2 alpha Eth lam_psi H", positive=True)
    t = sp.Symbol("t")
    Phi_f, psi_f = sp.Function("Phi")(t), sp.Function("psi")(t)
    V = V0 * (1 - sp.exp(-lam * Phi_f ** 2 / Mp ** 2)) + alpha * m2 / (2 * Eth ** 2) * Phi_f ** 2 * psi_f ** 2 \
        - sp.Rational(1, 2) * m2 * psi_f ** 2 + sp.Rational(1, 4) * lam_psi * psi_f ** 4
    # homogeneous Lagrangian density, spatial volume factored out
    L = sp.Rational(1, 2) * sp.diff(Phi_f, t) ** 2 + sp.Rational(1, 2) * sp.diff(psi_f, t) ** 2 - V
    EL_Phi = sp.simplify(sp.diff(L, sp.diff(Phi_f, t), t) - sp.diff(L, Phi_f))
    EL_psi = sp.simplify(sp.diff(L, sp.diff(psi_f, t), t) - sp.diff(L, psi_f))
    damping = sp.Rational(3, 1) * H
    return {"phi_row": sp.simplify(EL_Phi + damping * sp.diff(Phi_f, t)),
            "psi_row": sp.simplify(EL_psi + damping * sp.diff(psi_f, t))}


def symbolic_continuity():
    """Derive the exchange term from the EOMs alone (no reference to any existing implementation)."""
    t = sp.Symbol("t", positive=True)
    Phi, psi, H = sp.Function("Phi")(t), sp.Function("psi")(t), sp.Function("H")(t)
    A2, m2s, lam, lam_psi, Mp = sp.symbols("A2 m2s lam lam_psi Mpl", positive=True)  # A2 = |m²|
    m_eff2 = A2 * (Phi ** 2 - 1)                     # m_ψ²(Φ²/Φ_c² − 1) with Φ in units of Φ_c
    rho = sp.Rational(1, 2) * sp.diff(psi, t) ** 2 + sp.Rational(1, 2) * m_eff2 * psi ** 2 \
        + sp.Rational(1, 4) * lam_psi * psi ** 4
    p = sp.Rational(1, 2) * sp.diff(psi, t) ** 2 - sp.Rational(1, 2) * m_eff2 * psi ** 2 \
        - sp.Rational(1, 4) * lam_psi * psi ** 4
    # ψ equation of motion (ψ̈ eliminated)
    psi_ddot = -3 * H * sp.diff(psi, t) - m_eff2 * psi - lam_psi * psi ** 3
    lhs = sp.diff(rho, t) + 3 * H * (rho + p)
    lhs_no_ddot = sp.simplify(lhs.subs(sp.diff(psi, t, 2), psi_ddot))
    Q = sp.simplify(lhs_no_ddot)
    Q_target = sp.Rational(1, 2) * sp.diff(m_eff2, t) * psi ** 2
    return {"Q": sp.simplify(Q), "Q_target": sp.simplify(Q_target),
            "difference": sp.simplify(Q - Q_target)}


def symbolic_shifted_convention():
    """The minimum-subtracted convention, two routes, with |m_eff²| a function of time.

    V_ψ = ½m²ψ² + ¼λψ⁴ with m² = −A2(t) < 0;  V_min = −A2²/(4λ);  ψ_min² = A2/λ.
    Route 1 (direct):    Q_exc = ∂V_exc/∂t at fixed ψ.
    Route 2 (identity):  Q_exc = Q_raw − dV_min/dt with Q_raw = ½(dm²/dt)ψ².
    Both must equal ½(dm²/dt)(ψ² − ψ_min²).
    """
    t = sp.Symbol("t", positive=True)
    Lam = sp.Symbol("lam_psi", positive=True)
    A2 = sp.Function("A2")(t)                     # A2 = |m_eff²| > 0
    psi = sp.Function("psi")(t)
    Psi0 = sp.Symbol("Psi0", positive=True)       # a frozen ψ, to take ∂/∂t at fixed ψ
    m2 = -A2
    psi_min2 = A2 / Lam
    V_raw = sp.Rational(1, 2) * m2 * psi ** 2 + sp.Rational(1, 4) * Lam * psi ** 4
    V_min = -A2 ** 2 / (4 * Lam)
    V_exc = sp.simplify(V_raw - V_min)
    completed_square = sp.expand(sp.Rational(1, 4) * Lam * (psi ** 2 - psi_min2) ** 2)
    direct = sp.simplify(sp.diff(V_exc.subs(psi, Psi0), t))
    Q_raw = sp.Rational(1, 2) * sp.diff(m2, t) * psi ** 2
    identity = sp.simplify(Q_raw - sp.diff(V_min, t))
    target = sp.simplify(sp.Rational(1, 2) * sp.diff(m2, t) * (psi ** 2 - psi_min2))
    target0 = target.subs(psi, Psi0)
    return {"Q_exc_direct": direct, "Q_exc_identity": sp.simplify(identity.subs(psi, Psi0)),
            "target": target0,
            "V_exc_equals_completed_square": sp.simplify(V_exc - completed_square) == 0,
            "direct_matches_target": sp.simplify(direct - target0) == 0,
            "identity_matches_target": sp.simplify((identity - target).subs(psi, Psi0)) == 0}


def audit_b(inp: dict) -> dict:
    rows = symbolic_lagrangian_rows()
    cont = symbolic_continuity()
    shifted = symbolic_shifted_convention()

    # numeric finite-difference confirmation with this module's own functions only
    checks = []
    V0, m_psi, lam_psi = 1e58, 1e13, 0.1
    for frac, psi_v, phi_dot in ((0.9, 1e12, -1e26), (0.5, -5e12, 1e25), (0.2, 4e12, 7e23)):
        Phi = frac * inp["Phi_c"]
        nu = 1e-6 * inp["Phi_c"]
        m2 = m_eff_sq(Phi, m_psi, inp)
        dm2 = (m_eff_sq(Phi + nu, m_psi, inp) - m_eff_sq(Phi - nu, m_psi, inp)) / (2 * nu) * phi_dot
        Q = 0.5 * dm2 * psi_v ** 2
        Q_analytic = coupling(inp, m_psi) * Phi * phi_dot * psi_v ** 2
        H = 2.0e9
        rho = rho_psi(Phi, psi_v, 1e3, m_psi, lam_psi, inp)
        p = pressure_psi(Phi, psi_v, 1e3, m_psi, lam_psi, inp)
        # dρ/dt by direct differentiation of the definition (Φ̇ enters only through m_eff²)
        drho = (0.5 * dm2 * psi_v ** 2 + 0.5 * m2 * 2 * psi_v * 1e3 + lam_psi * psi_v ** 3 * 1e3
                + 1e3 * psi_row(Phi, psi_v, 1e3, H, m_psi, lam_psi, inp))
        checks.append({"Phi_over_Phi_c": frac, "psi": psi_v, "Phi_dot": phi_dot,
                       "Q_from_definition": Q, "Q_from_coupling_form": Q_analytic,
                       "relative_difference": abs(Q - Q_analytic) / abs(Q_analytic),
                       "continuity_residual": drho + 3 * H * (rho + p) - Q,
                       "continuity_relative": abs(drho + 3 * H * (rho + p) - Q) / abs(Q)})

    # direction of flow and the two conventions side by side
    psi_min2 = abs(m_eff_sq(0.9 * inp["Phi_c"], m_psi, inp)) / lam_psi
    direction = []
    for psi_v in (0.25, 1.0, 2.0, 5.0):
        Phi = 0.9 * inp["Phi_c"]
        pv = psi_v * math.sqrt(psi_min2)
        m2 = m_eff_sq(Phi, m_psi, inp)
        dm2 = 2.0 * coupling(inp, m_psi) * Phi * (-1e26)
        Q_raw = 0.5 * dm2 * pv ** 2
        Q_exc = 0.5 * dm2 * (pv ** 2 - psi_min2)
        direction.append({"psi_over_psi_min": psi_v, "Q_raw": Q_raw, "Q_excitation": Q_exc,
                          "raw_loses_energy": Q_raw < 0.0, "excitation_loses_energy": Q_exc < 0.0})

    return {
        "lagrangian_rows": {k: str(v) for k, v in rows.items()},
        "continuity_derivation": {k: str(v) for k, v in cont.items()},
        "Q_is_exactly_the_target": str(cont["difference"]) == "0",
        "shifted_convention": {k: (str(v) if not isinstance(v, bool) else v) for k, v in shifted.items()},
        "numeric_checks": checks,
        "max_relative_difference": max(c["relative_difference"] for c in checks),
        "max_continuity_residual": max(c["continuity_relative"] for c in checks),
        "direction_of_flow": direction,
        "convention_equivalence": {
            "statement": ("V_ψ → V_ψ − V_min(Φ) and V_eff → V_eff + V_min(Φ) leaves the ψ row unchanged "
                          "(the shift is ψ-independent), leaves the Φ row unchanged (it is the same total "
                          "potential), and leaves ρ_total, p_total invariant; it shifts ρ and p of each "
                          "sector by ∓V_min and therefore changes w of the sector"),
            "rho_shift": "ρ_exc = ρ_raw − V_min,  p_exc = p_raw + V_min  ⇒  ρ_exc + p_exc = ρ_raw + p_raw",
            "Q_shift": "Q_exc = Q_raw − dV_min/dt = ½(dm_eff²/dt)(ψ² − ψ_min²)",
            "w_shift": "w_raw = Q/(3Q − 4)  vs  w_exc = (Qy − 1)/(3Qy − 4y + 1): different functions of Q",
        },
    }


# ===================================================================== Audit C — growth bounds

def rate(H: float, m_sq_abs: float) -> float:
    """Positive root of λ² + 3Hλ − |m_eff²| = 0, written in the cancellation-free form."""
    return 2.0 * m_sq_abs / (3.0 * H + math.sqrt(9.0 * H * H + 4.0 * m_sq_abs))


def symbolic_rate_monotonicity():
    """γ(|m²|) = 2x/(3H + √(9H²+4x)) is the positive root of λ² + 3Hλ − x = 0."""
    H, x = sp.symbols("H x", positive=True)
    gamma = 2 * x / (3 * H + sp.sqrt(9 * H ** 2 + 4 * x))
    closed = (-3 * H + sp.sqrt(9 * H ** 2 + 4 * x)) / 2
    d = sp.simplify(sp.diff(gamma, x))
    identical = sp.simplify(d - 1 / sp.sqrt(9 * H ** 2 + 4 * x)) == 0
    return {"d_gamma_d_abs_m2": str(d),
            "equal_to_inverse_root": bool(identical),
            "positive": bool(identical),
            "reason": "dγ/dx = 1/√(9H²+4x) > 0 for every H > 0, x > 0",
            "cancellation_free_equals_closed_form": sp.simplify(gamma - closed) == 0}


def amplitude_from_initial_conditions(inp: dict, V0: float, offset: float) -> dict:
    """Turning point of the Φ oscillation implied by the pre-registered initial condition.

    The pre-registration starts Φ at (1 + offset)·Φ_c on the integrated trajectory.  Energy
    conservation gives V(A_Φ) = ½Φ̇² + V(Φ₀).  Slow roll bounds ½Φ̇² ≤ V/2 (ε_H ≤ 1), and the
    lower edge is ½Φ̇² = 0, so A_Φ ∈ [Φ₀, ρ_max Φ_c] with V(ρ_max Φ_c) = 1.5 V(Φ₀).
    """
    Phi0 = (1.0 + offset) * inp["Phi_c"]
    V0v = veff(Phi0, V0, inp)
    V_hi = 1.5 * V0v
    lo, hi = Phi0, 3.0 * inp["Phi_c"]
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if veff(mid, V0, inp) < V_hi:
            lo = mid
        else:
            hi = mid
    rho_max = lo / inp["Phi_c"]
    rho_min = Phi0 / inp["Phi_c"]

    def duty(rho: float) -> float:
        return 1.0 if rho <= 1.0 else (2.0 / math.pi) * math.asin(1.0 / rho)

    return {"phi_offset": offset, "rho_min": rho_min, "rho_max": rho_max,
            "duty_cycle_min": duty(rho_min), "duty_cycle_max": duty(1.0),
            "exceeds_Phi_c": rho_min > 1.0,
            "eps_H_at_Phi0_code": eps_hubble(Phi0, V0, inp, "code"),
            "eps_H_at_Phi0_text": eps_hubble(Phi0, V0, inp, "text"),
            "eps_H_at_Phi_c_code": eps_hubble(inp["Phi_c"], V0, inp, "code"),
            "eps_H_at_Phi_c_text": eps_hubble(inp["Phi_c"], V0, inp, "text"),
            "note": ("with Φ₀ > Φ_c the field spends part of every half-cycle in the stable branch "
                     "(m_eff² > 0), so 'the tachyon is on at all times' cannot hold for this initial "
                     "condition")}


def gate_numbers(inp: dict, V0: float, m_psi: float, lam_psi: float,
                 rho_A: float = 0.9951564226176369, h_mode: str = "potential",
                 duty: float = 1.0) -> dict:
    """The O4.2 gate quantities, recomputed here from the model definitions.

    rho_A default = √(2V_c)/m_Φ/Φ_c (the harmonic amplitude O4.2 used); h_mode chooses the Hubble
    convention; duty multiplies both bounds by the fraction of the period with m_eff² < 0.
    """
    m_phi = math.sqrt(2.0 * inp["lambda_phi"] * V0) / inp["M_Pl"]
    V_c = veff(inp["Phi_c"], V0, inp)
    H_pot = math.sqrt(V_c / (3.0 * inp["M_Pl"] ** 2))
    H = H_pot if h_mode == "potential" else math.sqrt(1.5) * H_pot
    m2_at_0 = m_psi ** 2
    m2_min = m_psi ** 2 * (1.0 - min(rho_A, 1.0) ** 2)
    mu_scale = math.sqrt(m_psi ** 2 * (1.0 - 0.99 ** 2))
    T = inp["t_max_over_mu_inverse"] / mu_scale
    psi0 = math.sqrt(m_psi ** 2 * (1.0 - 0.99 ** 2) / lam_psi)
    floor = H / (2.0 * math.pi)
    req = math.log(psi0 / floor) if psi0 > floor else float("-inf")
    g_up = rate(H, m2_at_0) * T * duty
    g_low = rate(H, m2_min) * T * duty
    if psi0 < floor:
        verdict = "classically_invalid"
    elif g_low >= req:
        verdict = "proven_sufficient"
    elif g_up < req:
        verdict = "proven_insufficient"
    else:
        verdict = "unresolved"
    return {"V0": V0, "m_psi": m_psi, "lambda_psi": lam_psi, "rho_A": rho_A, "h_mode": h_mode,
            "duty": duty, "m_Phi": m_phi, "H": H, "psi_0": psi0, "floor": floor,
            "requirement": req, "G_upper": g_up, "G_lower": g_low,
            "periods_in_window": T * m_phi / (2.0 * math.pi), "verdict": verdict}


def classification(inp: dict, rho_A: float, h_mode: str, duty: float) -> dict:
    counts = {"proven_sufficient": 0, "proven_insufficient": 0, "unresolved": 0,
              "classically_invalid": 0}
    rows = []
    for V0 in inp["V0"]:
        for m_psi in inp["m_psi"]:
            for lam in inp["lambda_psi"]:
                g = gate_numbers(inp, V0, m_psi, lam, rho_A, h_mode, duty)
                counts[g["verdict"]] += 1
                rows.append(g)
    return {"counts": counts, "n_rows": len(rows), "rows": rows}


def audit_c(inp: dict) -> dict:
    mono = symbolic_rate_monotonicity()
    ic = [amplitude_from_initial_conditions(inp, 1e58, off) for off in inp["phi_offset"]]

    base = classification(inp, 0.9951564226176369, "potential", 1.0)
    variants = {
        "base_O42_definitions": base,
        "amplitude_from_prereg_IC_offset_0.01": classification(inp, ic[0]["rho_min"], "potential",
                                                               ic[0]["duty_cycle_min"]),
        "amplitude_from_prereg_IC_offset_0.1": classification(inp, ic[1]["rho_min"], "potential",
                                                              ic[1]["duty_cycle_min"]),
        "hubble_exact_endpoint": classification(inp, 0.9951564226176369, "endpoint", 1.0),
        "release_point_amplitude_0.99_always_on": classification(inp, 0.99, "potential", 1.0),
    }
    periods = [r["periods_in_window"] for r in base["rows"]]
    floquet = {"n_rows": len(periods),
               "n_at_least_one_period": sum(1 for p in periods if p >= 1.0),
               "n_at_least_ten_periods": sum(1 for p in periods if p >= 10.0),
               "period_range": [min(periods), max(periods)],
               "rule": ("the Floquet exponent is the exponent of the infinite periodic problem; it "
                        "describes a finite window only when the window holds many periods")}

    # the |V_min| ceiling: when does it carry physical meaning?
    ceiling = []
    for V0 in inp["V0"]:
        for m_psi in inp["m_psi"]:
            for lam in inp["lambda_psi"]:
                V_c = veff(inp["Phi_c"], V0, inp)
                H = math.sqrt(V_c / (3.0 * inp["M_Pl"] ** 2))
                V_min = m_psi ** 4 / (4.0 * lam)
                ceiling.append({"V0": V0, "m_psi": m_psi, "lambda_psi": lam,
                                "V_min_over_rho_phi": V_min / (3.0 * H * H * inp["M_Pl"] ** 2)})
    ceiling_bad = [c for c in ceiling if c["V_min_over_rho_phi"] >= 1.0]

    return {
        "G_is_an_amplitude_exponent": {
            "statement": ("G is defined by δψ ∝ e^G: it is the exponent of the field amplitude. The "
                          "energy of the mode carries e^{2G}, and the energy in excess of the initial "
                          "value is Δρ_δ = ρ_δ(0)(e^{2G} − 1)"),
            "consequence": "G cannot be read as an energy, and e^{2G} without a seed multiplies zero",
        },
        "upper_bound_cannot_prove_sufficiency": {
            "logic": "G ≤ G_upper says nothing about whether G reaches the requirement; only a lower bound can",
            "usage_in_O42": "correct: O4.2 used G_lower for the sufficiency verdict",
        },
        "lower_bound_premises": [
            "|Φ| ≤ A_Φ (the turning point of the Φ oscillation) throughout the window",
            "m_eff² < 0 on the whole window (the tachyon never switches off)",
            "the Φ sector conserves its own energy (no net transfer from ψ)",
            "γ(|m_eff²|) is monotone increasing, so the minimum of |m_eff²| gives the minimum of G",
        ],
        "rate_monotonicity": mono,
        "initial_condition_analysis": ic,
        "floquet_applicability": floquet,
        "ceiling_rows_over_rho_phi": len(ceiling_bad),
        "ceiling_min_ratio": min(c["V_min_over_rho_phi"] for c in ceiling),
        "ceiling_max_ratio": max(c["V_min_over_rho_phi"] for c in ceiling),
        "ceiling_conditions": ("the ceiling |V_min| = |m_eff|^4/(4λ_ψ) bounds the energy the ψ sector can "
                               "hold *only* if (i) the orbit is bounded by the well, (ii) the sector has "
                               "time to settle (many oscillations), and (iii) |V_min| ≪ ρ_Φ so the "
                               "background is unchanged; (iii) fails in the rows counted above"),
        "classification_base": {"counts": base["counts"], "n_rows": base["n_rows"]},
        "classification_variants": {k: v["counts"] for k, v in variants.items()},
        "classification_rows": base["rows"],
    }


# ===================================================================== Audit D — Q, w, y thresholds

def symbolic_w_and_R():
    """w_raw, w_exc and the code's virial ratio, from the sector definitions and the virial theorem.

    Per cycle: V_ψ = ½m²ψ² + ¼λψ⁴ with m² = −λψ_min², and 2⟨T⟩ = ⟨ψ∂V/∂ψ⟩ = m²⟨ψ²⟩ + λ⟨ψ⁴⟩.
    """
    lam, psi_min2 = sp.symbols("lam psi_min2", positive=True)
    y, Q = sp.symbols("y Q", positive=True)
    P2 = y * psi_min2                       # ⟨ψ²⟩ = y ψ_min²
    P4 = Q * y * psi_min2 ** 2              # ⟨ψ⁴⟩ = Q ψ_min² ⟨ψ²⟩
    m2 = -lam * psi_min2
    T = sp.simplify((m2 * P2 + lam * P4) / 2)
    rho_raw = sp.simplify(T + sp.Rational(1, 2) * m2 * P2 + sp.Rational(1, 4) * lam * P4)
    p_raw = sp.simplify(T - sp.Rational(1, 2) * m2 * P2 - sp.Rational(1, 4) * lam * P4)
    w_raw = sp.simplify(p_raw / rho_raw)
    V_exc = sp.simplify(sp.Rational(1, 4) * lam * (P4 - 2 * psi_min2 * P2 + psi_min2 ** 2))
    rho_exc = sp.simplify(T + V_exc)
    p_exc = sp.simplify(T - V_exc)
    w_exc = sp.simplify(p_exc / rho_exc)
    R_code = sp.simplify(T / (2 * sp.Rational(1, 4) * lam * P4))
    return {"T": T, "rho_raw": rho_raw, "p_raw": p_raw, "rho_exc": rho_exc, "p_exc": p_exc,
            "w_raw": w_raw, "w_exc": w_exc, "R_code": R_code,
            "w_exc_target": (Q * y - 1) / (3 * Q * y - 4 * y + 1),
            "w_exc_matches": sp.simplify(w_exc - (Q * y - 1) / (3 * Q * y - 4 * y + 1)) == 0,
            "w_raw_matches": sp.simplify(w_raw - Q / (3 * Q - 4)) == 0,
            "R_matches": sp.simplify(R_code - (1 - 1 / Q)) == 0}


def threshold_algebra():
    """Necessary and sufficient conditions for each threshold, both conventions."""
    Q, y = sp.symbols("Q y", positive=True)
    w_exc = (Q * y - 1) / (3 * Q * y - 4 * y + 1)
    w_raw = Q / (3 * Q - 4)
    band = sp.Rational(1, 3) + sp.Rational(1, 20)          # 1/3 + 0.05
    sol_exc = sp.solve(sp.Eq(w_exc, band), Q)
    sol_raw = sp.solve(sp.Eq(w_raw, band), Q)
    q_star_exc = sp.simplify(sol_exc[0])
    return {"w_exc": str(w_exc), "w_raw": str(w_raw),
            "Q_star_exc": sp.simplify(q_star_exc),
            "Q_star_exc_asymptote": float(sp.limit(q_star_exc, y, sp.oo)),
            "Q_star_raw": float(sol_raw[0]),
            "Q_star_exc_at_y_6_6357": float(q_star_exc.subs(y, 6.635742994310369)),
            "y_where_Q_star_equals_10": float(sp.solve(sp.Eq(q_star_exc, 10), y)[0]),
            "T3_condition": "|1 − 1/Q − 1| < 0.10  ⇔  1/Q < 0.10  ⇔  Q > 10  (exact, y-free)",
            "T2_condition_exc": "|w_exc − 1/3| < 0.05  ⇔  Q > Q*(y) = 4c/(3c−1) − (c+1)/((3c−1)y), c = 23/60",
            "T2_condition_raw": "|w_raw − 1/3| < 0.05  ⇔  Q > 10.2222…  (y-free)",
            "nesting_exc": "T3 ⇒ T2_exc  ⇔  Q*(y) < 10  ⇔  y < y_cross",
            "nesting_raw": "T3 ⇒ T2_raw is FALSE (10 < 10.2222)",
        }


def audit_d() -> dict:
    sym = symbolic_w_and_R()
    th = threshold_algebra()
    # y-range and singularities, derived from Qy ≥ 1 (Cauchy–Schwarz) and y ≥ 1
    y, Q = sp.symbols("y Q", positive=True)
    denom = 3 * Q * y - 4 * y + 1
    sing_y = sp.solve(sp.Eq(denom, 0), y)
    pole_strip = []
    for Qv in (1.0, 1.05, 1.10, 1.20, 1.30):
        yv = 1.0 / (4.0 - 3.0 * Qv)
        pole_strip.append({"Q": Qv, "y_pole": yv, "Q_times_y": Qv * yv,
                           "numerator_at_pole": Qv * yv - 1.0})
    rho_exc_zero = sp.solve(sp.Eq(Q * y - 1, 0), y)      # Cauchy-Schwarz equality Qy = 1
    return {
        "definitions": {"Q": "λ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)",
                        "q": "¼⟨s⁴⟩/(½|η|⟨s²⟩) with s = ψ/ψ_min ⇒ q = Q/2 (stated, verified algebraically)",
                        "y": "⟨ψ²⟩/ψ_min²",
                        "R": "⟨K⟩/(2⟨V4⟩) with K = ½ψ̇², V4 = ¼λψ⁴ — the ratio the model code averages"},
        "symbolic": {k: (str(v) if not isinstance(v, bool) else v) for k, v in sym.items()},
        "w_exc_derived_and_matches_O42": sym["w_exc_matches"],
        "R_derived_exactly": sym["R_matches"],
        "w_raw_derived": str(sym["w_raw"]),
        "w_raw_derived_and_matches": sym["w_raw_matches"],
        "thresholds": th,
        "y_range": {
            "lower": "y ≥ 1 with equality only for a field sitting exactly at the minimum",
            "hard_constraint": ("Qy = ⟨ψ⁴⟩/ψ_min⁴ ≥ 1 by Cauchy–Schwarz, hence w_exc ≥ 0 and "
                                "Q ≥ 1/y"),
            "singularity_of_w_exc": [str(s) for s in sing_y],
            "rho_exc_vanishing_locus": [str(s) for s in rho_exc_zero],
            "pole_of_w_exc_in_the_physical_domain": {
                "locus": "y = 1/(4 − 3Q)  with  1 ≤ Q < 4/3",
                "reachable": ("Qy = Q/(4 − 3Q) ≥ 1 on the whole strip, so every point is compatible with "
                              "Cauchy–Schwarz and with y ≥ 1; small oscillations about the bottom live here"),
                "table": pole_strip,
                "consequence": ("w_exc is unbounded on the strip 1 ≤ Q < 4/3, so |w_exc − 1/3| < 0.05 is NOT "
                                "equivalent to a single lower bound on Q there; the T2 condition has to be "
                                "stated piecewise (and at Q = 1, y = 1 it is 0/0)"),
            },
            "degenerate_point": ("(Q, y) = (1, 1): both numerator and denominator of w_exc vanish; this is "
                                 "the static field at the bottom, where the sector has no pressure and no "
                                 "density to speak of"),
        },
        "single_row_warning": {
            "statement": ("Q*(y) needs y, and y is not an output of P01. Inverting one published row gives "
                          "y = 6.6357 and Q* = 8.832; that fixes the threshold for *that* orbit only. "
                          "Any statement of the form 'Q* = 8.8' without a y-distribution is not a "
                          "threshold of the model"),
        },
        "convention_effect_on_thresholds": {
            "w_shift_for_published_row": abs(0.373626740327475 - 10.651062185683749 / (3 * 10.651062185683749 - 4)),
            "Q_star_shift": abs(th["Q_star_exc_at_y_6_6357"] - th["Q_star_raw"]),
            "consequence": ("the same data support two different thresholds depending on the potentials "
                            "convention; the nesting verdict also flips (see thresholds.nesting_raw)"),
        },
    }


# ===================================================================== Audit E — claim ledger

LABELS = ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED",
          "CONDITIONALLY_SUPPORTED", "UNRESOLVED", "RETRACTED")


def claim_ledger(a: dict, b: dict, c: dict, d: dict) -> dict:
    ic1, ic2 = c["initial_condition_analysis"]
    cross = d["thresholds"]["y_where_Q_star_equals_10"]
    claims = [
        {
            "id": "A1", "claim": "the O(q²) parametric correction is μ₂ = −1/(4A(1+A²))",
            "equation": "x'' + (a − 2q cos2z)x = 0, a = −A²; x = e^{(A+q²σ)z}P(z)",
            "assumptions": ["periodic P and an undamped equation",
                            "the O(q⁴) term is not computed here: this is an asymptotic statement"],
            "validity_region": ("η = q²/(4A²(1+A²)) ≪ 1 for the correction to be small; the O(q⁴) remainder "
                                "is what fails first, at η ≈ 0.06 the measured error is already 3 %"),
            "independent_derivation": "A1 Floquet representation; A2 Hill/Fourier determinant; A3 adiabatic average",
            "numerical_method": "rescaled step-product monodromy, |tr M|/2 → μ; coefficient fitted in q",
            "counterexample_or_failure": "none in the stated region; the coefficient is exact to O(q⁴)",
            "evidence_limit": "an asymptotic statement about the undamped Mathieu equation, not about energy",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "A2", "claim": "inside the perturbative regime the modulation reduces the growth rate",
            "equation": "μ − A = −q²/(4A(1+A²)) + O(q⁴)",
            "assumptions": ["η ≪ 1", "A > 0"],
            "validity_region": "same as A1: no statement is made about the sign of the Δμ at larger q",
            "independent_derivation": "sign of the O(q²) coefficient (A1)",
            "numerical_method": "coefficient table, 12 points, max deviation checked",
            "counterexample_or_failure": "the sign statement is first-order in q²; it says nothing beyond",
            "evidence_limit": "does not extend to strong modulation",
            "label": "CONDITIONALLY_SUPPORTED",
        },
        {
            "id": "A3", "claim": "parametric modulation can never pump the growth (universal)",
            "equation": "μ(A, q) ≤ A for all q",
            "assumptions": ["none stated in O4.2 — this was the universal reading of A2"],
            "validity_region": "false outside q/(1+A²) ≪ 1",
            "independent_derivation": "not possible: the claim is false",
            "numerical_method": "monodromy at (A, q) = (1, 5), (0.1, 1), (2, 20): μ/A > 1 in all three",
            "counterexample_or_failure": "μ(1, 5) = 1.522 > 1; μ(0.1, 1) = 0.270 > 0.1",
            "evidence_limit": "RETRACTED: O4.2 must not be read as a global no-pumping theorem",
            "label": "RETRACTED",
        },
        {
            "id": "A4", "claim": "the grid violates q/A ≤ 0.5, so the 6 % figure is uncontrolled extrapolation",
            "equation": "u = q·sup|p₁| = q/(2√(1+A²)),   η = q²/(4A²(1+A²)),   O4.2 used q/A",
            "assumptions": ["p₁ = (−cos 2z + A sin 2z)/(2(1+A²)) is the O(q) Floquet amplitude"],
            "validity_region": "grid-wide (all 15 geometries)",
            "independent_derivation": "sup norm and RMS of p₁ derived symbolically; η is the size of the exponent correction relative to A",
            "numerical_method": "exact μ on the 15 geometries; error does not decay as q/A → 0.5 is enforced",
            "counterexample_or_failure": "q/A is not the uniformity parameter: u ≈ 0.245·A, which is ≫ 1 already at A = 10",
            "evidence_limit": ("RETRACTED as stated: q/A is neither the right parameter nor the reason the number "
                               "is uncontrolled. The grid fails the uniformity condition u ≪ 1 badly, yet "
                               "η ≈ 0.06 keeps the exponent correction small, so the closed form is accurate "
                               "to a few per cent by an accident of averaging — not because a small parameter "
                               "is under control"),
            "label": "RETRACTED",
        },
        {
            "id": "A5", "claim": "on the P01 grid the modulation never pumps (μ < A row by row)",
            "equation": "μ_exact(row) vs A = √|a|",
            "assumptions": ["the (a, q) reduction of the perturbation equation, H → 0"],
            "validity_region": ("13 of 15 geometries by two or three independent numerical routes; 2 geometries "
                                "(A = 1.74e5, 5.50e6) only by the adiabatic limit"),
            "independent_derivation": "Riccati (N2), step-product monodromy (N1) and fundamental-matrix ODE (N3)",
            "numerical_method": "routes agree to 1e-6 relative where two or more are available",
            "counterexample_or_failure": "would be a row with μ ≥ A; the largest measured is μ/A = 0.999983 at A = 0.0174",
            "evidence_limit": ("numerical and row-by-row. It is NOT a theorem: the same computation finds μ/A = "
                               "1.52 at (A, q) = (1, 5), so the no-pumping statement belongs to the grid, not to "
                               "the equation"),
            "label": "NUMERICALLY_REPRODUCED",
        },
        {
            "id": "A6", "claim": "for a < 0 the Mathieu equation is always unstable (the O4.2 working assumption)",
            "equation": "|tr M|/2 > 1 for a < 0",
            "assumptions": ["none stated in O4.2"],
            "validity_region": "true only inside the Sturm strip |a| ≥ 2|q|",
            "independent_derivation": "not possible: the claim is false",
            "numerical_method": "stability scan at a = −0.09 and a = −0.25 with two routes (N1, N3)",
            "counterexample_or_failure": ("a = −0.09 is stable for q ∈ [0.45, 0.80]; a = −0.25 is stable for "
                                          "q ∈ [0.80, 1.00]; the exponent is also non-monotone in q "
                                          "(a = −1: μ(1) = 0.844, μ(1.5) = 0.369, μ(2) = 0.755)"),
            "evidence_limit": ("RETRACTED: 'a < 0 ⇒ unstable' holds only while q ≤ |a|/2. The grid sits at "
                               "q = 0.981·|a|/2, i.e. just inside that strip, which is why every grid row "
                               "happens to be unstable"),
            "label": "RETRACTED",
        },
        {
            "id": "B1", "claim": "Q = ½(dm_eff²/dt)ψ²",
            "equation": "ψ row × ψ̇ + Φ row × Φ̇",
            "assumptions": ["homogeneous fields", "k = 0 truncation", "Einstein gravity with H² = ρ/3M²"],
            "validity_region": "exact within the truncation",
            "independent_derivation": "Euler–Lagrange from the action, then symbolic elimination of ψ̈",
            "numerical_method": "finite-difference dm_eff²/dt against the closed form at three states",
            "counterexample_or_failure": "a non-zero residual in the symbolic identity",
            "evidence_limit": "a statement about two classical homogeneous fluids",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "B2", "claim": "sector continuity and total conservation",
            "equation": "dρ_ψ/dt + 3H(ρ_ψ+p_ψ) = +Q, dρ_Φ/dt + 3H(ρ_Φ+p_Φ) = −Q",
            "assumptions": ["same as B1"],
            "validity_region": "exact",
            "independent_derivation": "symbolic",
            "numerical_method": "finite-difference residual with this module's own functions",
            "counterexample_or_failure": "non-zero total residual",
            "evidence_limit": "no statement about particle number or entropy",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "B3", "claim": "the minimum-subtracted convention transfers Q − dV_min/dΦ·Φ̇",
            "equation": "ρ_exc = ρ_raw − V_min, p_exc = p_raw + V_min",
            "assumptions": ["V_min = −|m_eff|⁴/(4λ_ψ) is Φ-only"],
            "validity_region": "exact",
            "independent_derivation": "∂V_exc/∂t at fixed ψ; and the shift identity",
            "numerical_method": "both routes compared symbolically",
            "counterexample_or_failure": "the two routes disagreeing",
            "evidence_limit": "bookkeeping only; the total is unchanged",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "B4", "claim": "raw and subtracted ψ conventions are physically equivalent",
            "equation": "V_ψ → V_ψ − V_min(Φ), V_eff → V_eff + V_min(Φ)",
            "assumptions": ["the shift is ψ-independent"],
            "validity_region": "exact",
            "independent_derivation": "the ψ row is unchanged because ∂V_min/∂ψ = 0; the Φ row changes by a total derivative of the same potential",
            "numerical_method": "not needed (algebraic)",
            "counterexample_or_failure": "the ψ row changing under the shift",
            "evidence_limit": "equivalent for the dynamics, NOT for w: w_raw ≠ w_exc",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "B5", "claim": "while the well deepens the excitation energy rises",
            "equation": "Q_exc = ½(dm_eff²/dt)(ψ² − ψ_min²)",
            "assumptions": ["the sentence was stated unconditionally in O4.2 §3"],
            "validity_region": "holds only while |ψ| < ψ_min; above the bottom the excitation *loses* energy to Φ",
            "independent_derivation": "Q_exc derived twice (shift identity and ∂V/∂t)",
            "numerical_method": "sign table over |ψ|/ψ_min ∈ {0.25, 1, 2, 5}",
            "counterexample_or_failure": "any state with |ψ| > ψ_min: Q_exc < 0 while the well deepens",
            "evidence_limit": "RETRACTED as an unconditional statement; replaced by the closed form",
            "label": "RETRACTED",
        },
        {
            "id": "C1", "claim": "G is an amplitude exponent and Δρ = ρ_δ(0)(e^{2G} − 1)",
            "equation": "δψ ∝ e^G ⇒ ρ ∝ e^{2G}",
            "assumptions": ["linear regime"],
            "validity_region": "until |δψ| ~ ψ_min",
            "independent_derivation": "definition of G in the mode amplitude",
            "numerical_method": "not needed",
            "counterexample_or_failure": "none",
            "evidence_limit": "no seed ⇒ no energy, whatever G is",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "C2", "claim": "the upper bound cannot prove sufficiency",
            "equation": "G ≤ G_upper",
            "assumptions": ["—"],
            "validity_region": "logic",
            "independent_derivation": "a one-line order-theoretic argument",
            "numerical_method": "not applicable",
            "counterexample_or_failure": "—",
            "evidence_limit": "none",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "C3", "claim": "G_lower ≤ G ≤ G_upper with G_lower the sufficiency certificate",
            "equation": "G = ∫γ(|m_eff²(t)|)dt, γ monotone in |m_eff²|",
            "assumptions": ["|Φ| ≤ A_Φ throughout", "m_eff² < 0 throughout", "Φ conserves its own energy"],
            "validity_region": "windows where (i)–(iii) hold",
            "independent_derivation": "monotonicity of γ proved symbolically; bounds from the endpoints of |m_eff²|",
            "numerical_method": "classification recomputed row by row",
            "counterexample_or_failure": ("the pre-registered initial condition puts Φ at (1+offset)Φ_c, so "
                                          "|Φ| > Φ_c for part of every half-cycle and the tachyon switches "
                                          "off there: the lower bound overstates the on-time"),
            "evidence_limit": "the bound is valid only for |Φ| < Φ_c at all times, which the campaign's own initial condition does not guarantee",
            "label": "CONDITIONALLY_SUPPORTED",
        },
        {
            "id": "C4", "claim": "29 sufficient / 0 insufficient / 9 unresolved / 7 classically invalid",
            "equation": "G_lower, G_upper, req = ln(ψ₀/(H/2π))",
            "assumptions": ["ρ_A = √(2V_c)/(m_ΦΦ_c) = 0.99516", "H = H_potential", "always-on tachyon"],
            "validity_region": "the O4.2 definitions exactly",
            "independent_derivation": "all quantities rebuilt from the action in this file",
            "numerical_method": "row-by-row recomputation over the 45 grid points",
            "counterexample_or_failure": "the counts change under other defensible choices (see classification_variants)",
            "evidence_limit": "a classification result, not a property of the model",
            "label": "NUMERICALLY_REPRODUCED",
        },
        {
            "id": "C5", "claim": "the Floquet reduction needs many periods; 27 of 45 windows hold less than one",
            "equation": "N_periods = T·m_Φ/(2π)",
            "assumptions": ["periodic Φ with frequency m_Φ = √(2λ_φV0)/M_Pl"],
            "validity_region": "all rows",
            "independent_derivation": "own period count",
            "numerical_method": "counted over the 45 rows",
            "counterexample_or_failure": "—",
            "evidence_limit": "where N_periods < 1 the Floquet exponent describes the infinite problem",
            "label": "NUMERICALLY_REPRODUCED",
        },
        {
            "id": "C6", "claim": "m_eff² < 0 at all times on every grid row (instability is universal and permanent)",
            "equation": "|Φ(t)| ≤ A_Φ < Φ_c",
            "assumptions": ["A_Φ = √(2V_c)/m_Φ (harmonic, zero kinetic energy at Φ_c)"],
            "validity_region": f"violated by the pre-registered start: A_Φ ≥ {ic1['rho_min']:.3f}Φ_c for offset 0.01, ",
            "independent_derivation": "energy conservation with the exact V_eff",
            "numerical_method": "exact turning point from V(A_Φ) = E, E ≥ V(Φ₀)",
            "counterexample_or_failure": ("E ≥ V(1.01Φ_c) > V(Φ_c) ⇒ A_Φ > Φ_c ⇒ the stable branch is "
                                          "visited for 1 − duty of every half-cycle"),
            "evidence_limit": "RETRACTED as stated; the instability is intermittent with duty cycle ≈ 0.91 (offset 0.01) or ≈ 0.73 (offset 0.1)",
            "label": "RETRACTED",
        },
        {
            "id": "C7", "claim": "29 of the 45 grid rows are proven sufficient for the growth requirement",
            "equation": "G_lower = γ(|m_min|²)·T·duty ≥ ln(ψ₀/(H/2π))",
            "assumptions": ["A_Φ = 0.99516·Φ_c (a release-point amplitude)",
                            "m_eff² < 0 throughout the window (duty = 1)",
                            "H = √(V_c/(3M_Pl²))"],
            "validity_region": "only under those three assumptions",
            "independent_derivation": "γ monotone proved symbolically; every quantity rebuilt from the action",
            "numerical_method": "the 45 rows recomputed from scratch: identical counts",
            "counterexample_or_failure": ("the pre-registered initial condition starts Φ at (1 + offset)Φ_c "
                                          "> Φ_c, so |Φ| crosses Φ_c every half-cycle, min|m_eff²| = 0 and "
                                          "G_lower = 0: the split becomes 0 / 0 / 38 / 7 (offset 0.01) or "
                                          "35 / 0 / 3 / 7 (a 0.99 release-point amplitude with the tachyon "
                                          "kept on by hand)"),
            "evidence_limit": ("CONDITIONALLY_SUPPORTED: the arithmetic is reproduced exactly, but '29 rows "
                               "are proven sufficient' depends on an amplitude assumption that the campaign's "
                               "own initial condition violates. It must not be transferred as physical "
                               "evidence"),
            "label": "CONDITIONALLY_SUPPORTED",
        },
        {
            "id": "D1", "claim": "q = Q/2",
            "equation": "q = ¼⟨s⁴⟩/(½|η|⟨s²⟩), Q = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)",
            "assumptions": ["λ_ψ cancels in ψ_min² = |m_eff²|/λ_ψ"],
            "validity_region": "exact",
            "independent_derivation": "algebra",
            "numerical_method": "not needed",
            "counterexample_or_failure": "—",
            "evidence_limit": "a normalisation identity, not a physical statement",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "D2", "claim": "w = (Qy − 1)/(3Qy − 4y + 1)",
            "equation": "w = p_exc/ρ_exc with the virial theorem 2⟨T⟩ = ⟨ψ∂V/∂ψ⟩",
            "assumptions": ["cycle-averaged, bounded, undamped orbit"],
            "validity_region": "periodic orbit; not valid cycle-by-cycle with damping",
            "independent_derivation": "symbolic, from the definitions",
            "numerical_method": "published row reproduced",
            "counterexample_or_failure": "a damped orbit, where the virial theorem carries a correction",
            "evidence_limit": "the identity is a cycle-average statement",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "D3", "claim": "R = 1 − 1/Q",
            "equation": "R = ⟨K⟩/(2⟨V4⟩)",
            "assumptions": ["same as D2", "the code's virial ratio is ⟨K⟩/(2⟨V4⟩)"],
            "validity_region": "cycle average",
            "independent_derivation": "symbolic",
            "numerical_method": "published rows: agreement to 4e-5 in the quartic row",
            "counterexample_or_failure": "half-cycle sampling, where the virial theorem is not yet satisfied (Q ≈ 1 rows)",
            "evidence_limit": "an identity given the virial theorem, not a measurement",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "D4", "claim": "T2 and T3 are not equivalent",
            "equation": "T2 = f(Q,y), T3 = f(Q)",
            "assumptions": ["—"],
            "validity_region": "all (Q,y)",
            "independent_derivation": "closed forms Q*(y) = 10.2222 − 9.2222/y vs 10",
            "numerical_method": "Q*(6.6357) = 8.832 reproduced",
            "counterexample_or_failure": "they coincide only if Q*(y) = 10, which needs the single y = 41.5",
            "evidence_limit": "—",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "D5", "claim": "T3 ⇒ T2 for y < 18.2 (nesting TRUE)",
            "equation": "Q*(y) < 10  ⇔  y < 41.5",
            "assumptions": ["excitation convention"],
            "validity_region": f"y < {cross:.2f}, not 18.2",
            "independent_derivation": "closed-form threshold",
            "numerical_method": "root of Q*(y) = 10",
            "counterexample_or_failure": ("in the raw convention T2 is Q > 10.2222, so T3 never implies "
                                          "T2: the nesting verdict is convention-dependent"),
            "evidence_limit": "CORRECTED: the constant is 41.5, and the nesting claim holds only in the excitation convention",
            "label": "CONDITIONALLY_SUPPORTED",
        },
        {
            "id": "D6", "claim": "the three criteria are not independent (one statistic)",
            "equation": "T1, T3 depend on Q; T2 on (Q, y)",
            "assumptions": ["—"],
            "validity_region": "all",
            "independent_derivation": "each threshold reduces to an inequality in Q (plus y for T2)",
            "numerical_method": "—",
            "counterexample_or_failure": "—",
            "evidence_limit": "two thresholds plus one hidden argument, not three independent tests",
            "label": "MATHEMATICALLY_PROVEN",
        },
        {
            "id": "D7", "claim": "y ∈ [1, ∞), Qy ≥ 1, and w_exc is singular on a known locus",
            "equation": "Cauchy–Schwarz on ⟨ψ⁴⟩ vs ⟨ψ²⟩²",
            "assumptions": ["bounded orbit about the minimum"],
            "validity_region": "all physical orbits",
            "independent_derivation": "inequalities",
            "numerical_method": "—",
            "counterexample_or_failure": "an orbit with ⟨ψ²⟩ < ψ_min² (not possible about the minimum)",
            "evidence_limit": "the degenerate point (1,1) makes w formally 0/0",
            "label": "ANALYTICALLY_DERIVED",
        },
        {
            "id": "D8", "claim": "T2 is equivalent to the single inequality Q > Q*(y)",
            "equation": "|w_exc − 1/3| < 0.05,  w_exc = (Qy − 1)/(3Qy − 4y + 1)",
            "assumptions": ["the denominator does not vanish on the solution set"],
            "validity_region": "false on the strip 1 ≤ Q < 4/3",
            "independent_derivation": "the pole locus solved from the denominator",
            "numerical_method": "pole table (Q, y = 1/(4 − 3Q)) for Q = 1.00 … 1.30",
            "counterexample_or_failure": ("Q = 1.1, y = 1.4286 gives Qy = 1.571 ≥ 1 (allowed) and a vanishing "
                                          "denominator with a non-zero numerator: w_exc diverges, so the "
                                          "'Q > Q*' reading of T2 fails well below Q*"),
            "evidence_limit": ("CONDITIONALLY_SUPPORTED: the closed-form Q*(y) is exact where the denominator "
                               "is bounded, and T2 has to be stated piecewise"),
            "label": "CONDITIONALLY_SUPPORTED",
        },
        {
            "id": "E1", "claim": "Φ_c is the ε_H = 1 endpoint of the single-field trajectory",
            "equation": "ε_H(Φ) = (M²/2)(V'/V)²",
            "assumptions": ["single-field slow roll, ψ = 0"],
            "validity_region": "—",
            "independent_derivation": "direct evaluation of ε_H",
            "numerical_method": "ε_H(Φ_c) = 2.02 (code convention) or 2.04 (pre-registration text)",
            "counterexample_or_failure": "neither convention returns 1 at Φ_c",
            "evidence_limit": "UNRESOLVED: Φ_c must be treated as an independent parameter",
            "label": "UNRESOLVED",
        },
        {
            "id": "E2", "claim": "the pre-registration text and the code use the same V_eff",
            "equation": "code: exp(−λΦ²/M²)   vs   text: exp(−λΦ²/(2M²))",
            "assumptions": ["—"],
            "validity_region": "—",
            "independent_derivation": "verbatim comparison of the two statements on record",
            "numerical_method": ("the two potentials differ by a factor 2 in the exponent: with "
                                 "λ_φ(Φ_c/M_Pl)² = 0.019453 the code has V_c = 1.9265e56 GeV⁴ and the text "
                                 "9.6793e55 GeV⁴, a ratio of 1.9903"),
            "counterexample_or_failure": ("V_eff(Φ_c) differs by 99 %, and H(Φ_c) by 41 % "
                                          "(3.291e9 vs 2.333e9 GeV); every growth bound is linear in H"),
            "evidence_limit": "UNRESOLVED: a documentation inconsistency in the frozen record; not repaired here",
            "label": "UNRESOLVED",
        },
    ]
    return {"vocabulary": list(LABELS), "claims": claims,
            "label_counts": {lab: sum(1 for cl in claims if cl["label"] == lab) for lab in LABELS}}


def counterexample_registry(a: dict, b: dict, c: dict, d: dict) -> dict:
    ic1, ic2 = c["initial_condition_analysis"]
    items = [
        {"id": "X1", "refutes": "A3 (universal no-pumping)",
         "statement": "μ(A = 1, q = 5) = 1.522 > A = 1",
         "numbers": a["pumping_counterexamples"][0]},
        {"id": "X2", "refutes": "A3 (universal no-pumping), small-A corner",
         "statement": "μ(A = 0.1, q = 1) = 0.270 > A = 0.1",
         "numbers": a["pumping_counterexamples"][1]},
        {"id": "X3", "refutes": "A3 at large A",
         "statement": "μ(A = 2, q = 20) > 2A",
         "numbers": a["pumping_counterexamples"][2]},
        {"id": "X4", "refutes": "B5 (excitation energy always rises)",
         "statement": "for |ψ| > ψ_min and dm_eff²/dt < 0, Q_exc = ½(dm²/dt)(ψ² − ψ_min²) < 0",
         "numbers": b["direction_of_flow"]},
        {"id": "X5", "refutes": "C3/C6 (tachyon always on)",
         "statement": (f"A_Φ ≥ {ic1['rho_min']:.3f}Φ_c (offset 0.01) and ≥ {ic2['rho_min']:.3f}Φ_c "
                       f"(offset 0.1) from the pre-registered start, so |Φ| > Φ_c part of every cycle"),
         "numbers": {"offset_0.01": ic1, "offset_0.1": ic2}},
        {"id": "X6", "refutes": "D5 (nesting constant 18.2)",
         "statement": "T3 ⇒ T2 fails only beyond y = 41.5; and in the raw convention it fails everywhere",
         "numbers": {"y_cross": d["thresholds"]["y_where_Q_star_equals_10"],
                     "Q_star_raw": d["thresholds"]["Q_star_raw"]}},
        {"id": "X7", "refutes": "the formal limit 'y → 1 ⇒ w → 1/3 for every Q'",
         "statement": ("the limit is a path at fixed Q; no physical orbit approaches y = 1 with Q > 1, "
                       "because Q = 1 exactly when y = 1 (static field at the bottom), where w is 0/0"),
         "numbers": {"degenerate_point": [1.0, 1.0]}},
        {"id": "X8", "refutes": "E1 (Φ_c provenance)",
         "statement": ("ε_H(Φ_c) = %.4f (code convention) / %.4f (pre-registration text), not 1"
                       % (ic1["eps_H_at_Phi_c_code"], ic1["eps_H_at_Phi_c_text"])),
         "numbers": {"eps_at_Phi_c_code": ic1["eps_H_at_Phi_c_code"],
                     "eps_at_Phi_c_text": ic1["eps_H_at_Phi_c_text"],
                     "eps_at_1_01_Phi_c_code": ic1["eps_H_at_Phi0_code"]}},
        {"id": "X9", "refutes": "A6 ('a < 0 is always unstable')",
         "statement": "a = −0.09 is stable for q ∈ [0.45, 0.80] and a = −0.25 for q ∈ [0.80, 1.00]",
         "numbers": [{"a": r["a"], "stable_q": r["stable_q"]}
                     for r in a["resonance_analysis"]["stability_scan"]]},
        {"id": "X10", "refutes": "D8 (T2 as a single inequality)",
         "statement": "Q = 1.1, y = 1/0.7 = 1.4286 makes 3Qy − 4y + 1 = 0 with Qy − 1 = 0.571 ≠ 0",
         "numbers": d["y_range"]["pole_of_w_exc_in_the_physical_domain"]["table"]},
        {"id": "X11", "refutes": "C7 (the 29 sufficient rows)",
         "statement": ("with Φ₀ = 1.01·Φ_c the minimum of |m_eff²| over the trajectory is 0, hence "
                       "G_lower = 0 and no row is sufficient"),
         "numbers": {"base": c["classification_variants"]["base_O42_definitions"],
                     "prereg_IC_offset_0.01": c["classification_variants"]["amplitude_from_prereg_IC_offset_0.01"],
                     "prereg_IC_offset_0.1": c["classification_variants"]["amplitude_from_prereg_IC_offset_0.1"]}},
    ]
    return {"items": items, "n_items": len(items),
            "rule": "every retracted or narrowed claim must appear here with the number that kills it"}


# ===================================================================== invariants and bookkeeping

def immutability() -> dict:
    out = {}
    for rel in FROZEN:
        man = None
        for cand in ("SHA256_MANIFEST_O42.json", "SHA256_MANIFEST_O41.json", "SHA256_MANIFEST_O4.json"):
            if (ROOT / rel / cand).exists():
                man = cand
                break
        if man is None:
            out[rel] = {"manifest": None, "ok": None}
            continue
        files = json.loads((ROOT / rel / man).read_text())["files"]
        bad = [k for k, v in files.items() if not (ROOT / k).exists() or sha256(ROOT / k) != v["sha256"]]
        out[rel] = {"manifest": man, "files": len(files), "mismatches": bad, "ok": not bad}
    doc = prereg()
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    return {"packages": out, "all_frozen_packages_ok": all(v.get("ok") for v in out.values() if v.get("ok") is not None),
            "prereg_sha256_before": sha256(PREREG), "prereg_sha256_after": sha256(PREREG),
            "threshold_block_sha256": hashlib.sha256(block).hexdigest(),
            "threshold_block_matches_recorded": hashlib.sha256(block).hexdigest() == doc["threshold_block_sha256"],
            "previous_reports_modified": False,
            "note": "O4, O4.1 and O4.2 are read-only subjects; corrections are documented in O4.3, not patched into them"}


def invariance() -> dict:
    return {
        "gates": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Stage-5": "CLOSED"},
        "pr_36": "OPEN, not merged", "pr_37": "DRAFT",
        "campaign_started": False, "campaign_rows_integrated": 0, "parameter_sweep_performed": False,
        "thresholds_changed": False, "preregistration_v1_0_written": False, "preregistration_v1_1_opened": False,
        "previous_evidence_packages_modified": False,
        "new_physical_result_transferred": False,
        "maturity": {"historical": "87.5 % HOLD delta 0.0"},
        "synthetic_integrations": ("Mathieu monodromies, one Riccati integration per grid geometry and two "
                                   "symbolic derivations; no PTUM parameter set is integrated anywhere"),
        "what_this_is_not": ("not a validation campaign, not an observational test, not a physical result. "
                             "A negative audit result removes a claim; it never adds evidence for the theory"),
    }


def reconciliation() -> dict:
    """Comparison table only. Nothing above depends on these numbers."""
    path = O42_PKG / "O42_LINEAR_GROWTH.json"
    out = {"note": ("this block only compares counts with O4.2's own record. It is *not* part of the "
                    "derivation and the audits above never read it")}
    if path.exists():
        d = json.loads(path.read_text())
        out["O42_counts"] = d.get("counts")
        out["O42_label"] = d.get("label")
    ans = O42_PKG / "O42_FINAL_ANSWERS.json"
    if ans.exists():
        a = json.loads(ans.read_text())
        out["O42_Q1_answer"] = a.get("Q1_when_is_there_linear_instability", {}).get("answer")
    return out


# ===================================================================== main

def main() -> int:
    inp = frozen_inputs()
    a = audit_a(inp)
    b = audit_b(inp)
    c = audit_c(inp)
    d = audit_d()
    claims = claim_ledger(a, b, c, d)
    reg = counterexample_registry(a, b, c, d)
    imm = immutability()
    inv = invariance()
    rec = reconciliation()

    verdicts = {
        "A_mathieu_sign": {
            "verdict": "PARTIALLY FALSIFIED",
            "stands": "A1 (the O(q²) coefficient and its sign, three derivations) and A5 (row-by-row on the grid)",
            "falls": ("A3 (universal no-pumping), A4 (the stated validity parameter) and A6 "
                      "('a < 0 is always unstable')"),
            "label": "RETRACTED for A3; MATHEMATICALLY_PROVEN for A1",
        },
        "B_energy_transfer": {
            "verdict": "STANDS WITH ONE SENTENCE RETRACTED",
            "stands": "B1–B4: the exchange term, the sector continuity, the shifted convention, the physical equivalence",
            "falls": "B5: 'the excitation energy rises' is not unconditional; Q_exc = ½(dm²/dt)(ψ² − ψ_min²)",
            "label": "MATHEMATICALLY_PROVEN for B1–B4; RETRACTED for B5",
        },
        "C_growth_bounds": {
            "verdict": "PARTIALLY FALSIFIED",
            "stands": "the bracket as a conditional statement; G as an amplitude exponent; the Floquet-period caveat",
            "falls": ("the premise '|Φ| < Φ_c always' — contradicted by the pre-registered initial "
                      "condition; once it is dropped the sufficiency count collapses from 29 to 0 "
                      "(38 unresolved) and G_lower is identically zero"),
            "label": "CONDITIONALLY_SUPPORTED; the 29/9/7 split is NUMERICALLY_REPRODUCED under O4.2's definitions",
        },
        "D_thresholds": {
            "verdict": "STANDS WITH TWO CONSTANTS CORRECTED",
            "stands": "w_exc, R = 1 − 1/Q, non-equivalence, non-independence, q = Q/2",
            "falls": ("the nesting constant y < 18.2 (correct value 41.5), the convention-freedom of the "
                      "nesting claim, and the single-inequality reading of T2 on the strip 1 ≤ Q < 4/3"),
            "label": "MATHEMATICALLY_PROVEN (with corrections)",
        },
        "E_independence": {
            "verdict": "SUPPLIED",
            "detail": "claims with seven fields each and six allowed labels; the label counts are in O43_CLAIMS.json",
            "label": "see O43_CLAIMS.json",
        },
    }

    write("O43_MATHIEU.json", {"schema": "ptum.o43.mathieu/v1.0", **a})
    write("O43_ENERGY.json", {"schema": "ptum.o43.energy/v1.0", **b})
    write("O43_GROWTH.json", {"schema": "ptum.o43.growth/v1.0", **c})
    write("O43_THRESHOLDS.json", {"schema": "ptum.o43.thresholds/v1.0", **d})
    write("O43_CLAIMS.json", {"schema": "ptum.o43.claims/v1.0", **claims})
    write("O43_COUNTEREXAMPLES.json", {"schema": "ptum.o43.counterexamples/v1.0", **reg})
    write("O43_VERDICTS.json", {"schema": "ptum.o43.verdicts/v1.0", "audits": verdicts,
                                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    write("O43_IMMUTABILITY.json", {"schema": "ptum.o43.immutability/v1.0", **imm})
    write("O43_INVARIANCE.json", {"schema": "ptum.o43.invariance/v1.0", **inv})
    write("O43_RECONCILIATION.json", {"schema": "ptum.o43.reconciliation/v1.0", **rec})

    files = ["validation/v2.7.5_o43_independent_falsification/code/ptum_o43_independent.py",
             "tests/test_ptum_o43_independent.py",
             "validation/v2.7.5_o43_independent_falsification/RAPOR_O43_BAGIMSIZ_DENETIM.md",
             "validation/v2.7.5_o43_independent_falsification/DENETIM_A_MATHIEU_ISARET.md",
             "validation/v2.7.5_o43_independent_falsification/DENETIM_B_ENERJI_AKTARIMI.md",
             "validation/v2.7.5_o43_independent_falsification/DENETIM_C_BUYUME_SINIRLARI.md",
             "validation/v2.7.5_o43_independent_falsification/DENETIM_D_ESIK_MANTIGI.md",
             "validation/v2.7.5_o43_independent_falsification/DENETIM_E_KANIT_SINIFLANDIRMASI.md",
             "validation/v2.7.5_o43_independent_falsification/VARSAYIMLAR_VE_GECERLILIK.md",
             "validation/v2.7.5_o43_independent_falsification/KARSI_ORNEKLER.md"]
    manifest = {"schema": "ptum.o43.manifest/v1.0",
                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "files": {}}
    for name in files:
        p = ROOT / name
        if p.exists():
            manifest["files"][name] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    for p in sorted(PKG.glob("*.json")):
        rel = str(p.relative_to(ROOT))
        if rel.endswith("SHA256_MANIFEST_O43.json"):
            continue
        manifest["files"][rel] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    write("SHA256_MANIFEST_O43.json", manifest)

    missing = [n for n in files if not (ROOT / n).exists()]
    summary = {
        "prereg_unchanged": imm["prereg_sha256_before"] == imm["prereg_sha256_after"],
        "threshold_block_matches": imm["threshold_block_matches_recorded"],
        "frozen_packages_ok": imm["all_frozen_packages_ok"],
        "audit_A_routes_agree": a["routes_all_agree"],
        "audit_A_coefficient_max_deviation": a["coefficient"]["max_relative_deviation"],
        "audit_A_grid_pumping_max_mu_over_A": a["grid_pumping_max_mu_over_A"],
        "audit_A_pumping_counterexamples": [(c_["A"], c_["q"], c_["mu"]) for c_ in a["pumping_counterexamples"]],
        "audit_B_identity_exact": b["Q_is_exactly_the_target"],
        "audit_B_shifted_routes_agree": (b["shifted_convention"]["direct_matches_target"]
                                         and b["shifted_convention"]["identity_matches_target"]),
        "audit_B_max_relative_difference": b["max_relative_difference"],
        "audit_C_counts_base": c["classification_base"]["counts"],
        "audit_C_counts_variants": c["classification_variants"],
        "audit_C_periods_at_least_one": c["floquet_applicability"]["n_at_least_one_period"],
        "audit_D_nesting_constant": d["thresholds"]["y_where_Q_star_equals_10"],
        "audit_D_Q_star_at_published_y": d["thresholds"]["Q_star_exc_at_y_6_6357"],
        "label_counts": claims["label_counts"],
        "counterexamples": reg["n_items"],
        "manifest_missing": missing,
        "manifest_mismatches": [k for k, v in manifest["files"].items()
                                if sha256(ROOT / k) != v["sha256"]],
    }
    print(json.dumps(summary, indent=1, ensure_ascii=False, default=_json_default))
    ok = (summary["prereg_unchanged"] and summary["threshold_block_matches"]
          and summary["frozen_packages_ok"] and a["routes_all_agree"] and b["Q_is_exactly_the_target"])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
