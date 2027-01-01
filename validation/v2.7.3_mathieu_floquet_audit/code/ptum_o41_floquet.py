#!/usr/bin/env python3
"""O4.1 — Mathieu–Floquet audit of O4, and the independent closure of the pump bound.

This module audits O4's own claims. It is allowed to: rebuild the equations from source, take Jacobians of
the real right-hand side, integrate *synthetic* mode equations (Mathieu / quartic test orbits), and re-read
published artifacts. It is not allowed to, and does not: run any P01 row, change any pre-registration file,
or promote anything.

The three things O4 got right or wrong, which this module settles:

* the zero-seed invariance — right, and re-proved here by a Jacobian route rather than a pointwise one;
* "a < 0 therefore no instability band because bands do not apply" — half right, half wrong. a < 0 means the
  whole strip is unstable (Floquet exponent > 0 everywhere), so instability is *maximal*, not absent. What is
  absent is the *parametric band mechanism*. This module computes the Floquet exponents and shows they equal
  the adiabatic tachyon average to a few per cent, with no resonant enhancement;
* "the requirement is ≤ 5 e-folds" — true as a bound, but the computed maximum is 2.15 e-folds; the 5 was
  O4's own loose bound and is replaced here by the measured value, with the margin recomputed.

Labels used: MATHEMATICALLY_PROVEN / ANALYTICALLY_DERIVED / DERIVED_WITH_APPROXIMATIONS /
NUMERICALLY_SUPPORTED_ONLY / NOT_INDEPENDENTLY_VERIFIED / UNRESOLVED.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402
from scipy.special import ellipj, ellipk  # noqa: E402

import ptum_task1_simulation as T1  # noqa: E402

PKG = ROOT / "validation" / "v2.7.3_mathieu_floquet_audit"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
O4_PKG = ROOT / "validation" / "v2.7.2_analytic_pump_bound"
PUBLISHED = ROOT / "reports" / "ptum_work_package_verification_2026-12-10.json"
SELF = "SHA256_MANIFEST_O41.json"
M_PL = T1.M_PL

LABELS = ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "DERIVED_WITH_APPROXIMATIONS",
          "NUMERICALLY_SUPPORTED_ONLY", "NOT_INDEPENDENTLY_VERIFIED", "UNRESOLVED")


def head() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=False, cwd=ROOT).stdout.strip()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _json_default(obj):
    """numpy scalars/arrays are not JSON-serialisable; convert them explicitly."""
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(f"not JSON serialisable: {type(obj).__name__}")


def write(name: str, payload) -> str:
    PKG.mkdir(parents=True, exist_ok=True)
    p = PKG / name
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=_json_default) + "\n")
    return sha256(p)


# =============================================================== grid (read from the frozen text)

def parse_ladders() -> dict:
    pre = json.loads(PREREG.read_text())["preregistration"]
    import re

    def nums(text: str) -> list[float]:
        return [float(x) for x in re.findall(r"\d+(?:\.\d+)?e[+-]?\d+|\d+\.\d+|\d+", text)]

    def ladder(entry: dict) -> list[float]:
        vals = nums(entry["sampling"].split(":", 1)[1])
        lo, hi = entry["range"]
        return sorted({v for v in vals if lo * 0.999 <= v <= hi * 1.001})

    scanned = pre["scanned_parameters"]
    return {
        "V0_GeV4": ladder(scanned["V0_GeV4"]),
        "lambda_psi": ladder(scanned["lambda_psi"]),
        "m_psi_GeV": ladder(scanned["m_psi_GeV"]),
        "t_max_over_mu_inverse": float(pre["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][1]),
        "lambda_phi": float(pre["fixed_parameters"]["lambda_phi"]),
        "E_th_GeV": float(pre["fixed_parameters"]["E_th_GeV"]),
        "Phi_c_Mpl": float(pre["fixed_parameters"]["Phi_c"].split()[0]),
    }


def params_for(lad: dict, V0: float, m_psi: float, lam: float) -> T1.PTUMParameters:
    return T1.PTUMParameters(V0=V0, m_psi=m_psi, lambda_psi=lam, E_th=lad["E_th_GeV"],
                             Phi_c=lad["Phi_c_Mpl"] * M_PL, lambda_phi=lad["lambda_phi"])


# =============================================================== 1. the ψ equation, and its scope

def rebuild_psi_equation(lad: dict) -> dict:
    """Reconstruct the ψ equation from source and verify it by differentiating the real RHS."""
    sources = {
        "state_vector": "ptum_task1_simulation.background_equations  (y = [Φ, Φ̇, ψ, ψ̇])",
        "psi_row": "background_equations: psi_ddot = -3H psi_dot - m_eff_sq*psi - lambda_psi*psi**3",
        "m_eff_sq": "ptum_task1_simulation.meff_sq_psi  = m_psi²(αΦ²/E_th² − 1)",
        "H": "ptum_task1_simulation.hubble_rate  = sqrt((ρ_Φ+ρ_ψ)/3M_Pl²), ρ_ψ quadratically small at ψ=0",
        "phi_row_coupling": "background_equations: Phi_ddot contains +(α m_ψ²/E_th²) Φ ψ²",
    }
    p = params_for(lad, 1e58, 1e13, 0.1)
    # --- route A: finite-difference Jacobian of the *real* right-hand side, at psi_b = 0 only.
    # At psi_b != 0 the central difference is destroyed by loss of significance (see
    # fd_annihilation_diagnostic below), so the non-zero-seed content is tested by the exact
    # residual of route B instead.
    probes = []
    for frac, Phi_dot in ((0.99, -1e26), (1.05, -1e26), (0.5, -1e25)):
        y0 = np.array([frac * p.Phi_c, Phi_dot, 0.0, 0.0])
        J = np.zeros((4, 4))
        for j in range(4):
            h = 1e-6 * max(abs(y0[j]), 1e11)
            yp, ym = y0.copy(), y0.copy()
            yp[j] += h
            ym[j] -= h
            J[:, j] = (T1.background_equations(0.0, yp, p) - T1.background_equations(0.0, ym, p)) / (2 * h)
        m_sq = T1.meff_sq_psi(frac * p.Phi_c, p)
        H = T1.hubble_rate(frac * p.Phi_c, Phi_dot, 0.0, 0.0, p)
        probes.append({
            "Phi_over_Phi_c": frac, "psi_b": 0.0,
            "J_psi_psi": float(J[2, 2]), "J_psi_psidot": float(J[2, 3]),
            "J_psidot_psi": float(J[3, 2]), "J_psidot_psidot": float(J[3, 3]),
            "J_phi_from_psi": [float(J[0, 2]), float(J[0, 3])],
            "J_phidot_from_psi": [float(J[1, 2]), float(J[1, 3])],
            "expected_J_psidot_psi": -m_sq,
            "expected_J_psidot_psidot": -3.0 * H,
            "expected_J_psi_psidot": 1.0,
            "matches_linear_equation": bool(
                abs(J[3, 2] + m_sq) <= 1e-6 * abs(m_sq) + 1e-9
                and abs(J[3, 3] + 3.0 * H) <= 1e-6 * 3.0 * H
                and abs(J[2, 3] - 1.0) <= 1e-9),
        })
    # --- route B: exact residual of the reconstructed row against the source, at psi_b != 0 too.
    # No differentiation, so no cancellation: every term is the same order of magnitude.
    residual = []
    for frac, Phi_dot, psi_b, psi_dot_b in ((0.99, -1e26, 0.0, 0.0), (0.99, -1e26, 1e12, 3e5),
                                            (0.99, -1e26, -3e12, -2e6), (1.05, -1e26, 5e12, 0.0),
                                            (0.5, -1e25, 0.0, 7e4)):
        y0 = np.array([frac * p.Phi_c, Phi_dot, psi_b, psi_dot_b])
        got = float(T1.background_equations(0.0, y0, p)[3])
        m_sq = T1.meff_sq_psi(frac * p.Phi_c, p)
        H = T1.hubble_rate(frac * p.Phi_c, Phi_dot, psi_b, psi_dot_b, p)
        want = -3.0 * H * psi_dot_b - m_sq * psi_b - p.lambda_psi * psi_b ** 3
        residual.append({"Phi_over_Phi_c": frac, "psi_b": psi_b, "psi_dot_b": psi_dot_b,
                         "source_value": got, "reconstructed_value": want,
                         "relative_residual": abs(got - want) / max(abs(want), 1e-300)})
    # --- diagnostic: why the finite-difference route cannot be used at psi_b != 0.
    frac, Phi_dot, psi_b = 0.99, -1e26, 1e12
    m_sq = T1.meff_sq_psi(frac * p.Phi_c, p)
    H = T1.hubble_rate(frac * p.Phi_c, Phi_dot, psi_b, 0.0, p)
    h = 1e-6 * psi_b
    big = abs(m_sq * psi_b)                       # the term that swamps the difference
    lost = np.finfo(float).eps * big              # float64 resolution of that term
    signal = abs(3.0 * H * h)                     # the difference we are trying to resolve
    fd_annihilation = {
        "probe": {"psi_b": psi_b, "step_h": h},
        "dominant_term": big, "float64_resolution_of_dominant_term": lost,
        "signal_3Hh": signal, "signal_over_resolution": signal / lost,
        "meaning": ("signal/resolution < 1 means the derivative is not representable in float64 at this "
                    "operating point: the central difference collapses to exactly 0.0, as observed "
                    "(J_psidot_psidot = 0.0 for psi_b != 0). This is a limitation of differentiating a "
                    "dimensionful residual whose terms span 19 orders of magnitude, not a property of the "
                    "equation; route B (exact residual) covers the same content"),
    }
    at_zero = probes
    return {
        "equation": ("δψ̈ + 3H δψ̇ + [m_eff²(Φ) + 3λ_ψψ_b²] δψ = 0, with "
                     "m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1); at ψ_b = 0 the 3λ_ψψ_b² term drops and the operator "
                     "is L = d²/dt² + 3H d/dt + m_eff²(Φ(t))"),
        "sources": sources,
        "jacobian_route": probes,
        "residual_route": residual,
        "max_relative_residual": max(r["relative_residual"] for r in residual),
        "fd_annihilation_diagnostic": fd_annihilation,
        "all_match": bool(all(pr["matches_linear_equation"] for pr in probes)
                          and max(r["relative_residual"] for r in residual) < 1e-12),
        "block_triangular_at_zero_seed": bool(all(
            pr["J_phi_from_psi"] == [0.0, 0.0] and pr["J_phidot_from_psi"] == [0.0, 0.0] for pr in at_zero)),
        "scope": {
            "applies_to": ("the classical, homogeneous, two-field truncation of ptum_task1_simulation, "
                           "i.e. exactly the system the P01 grid integrates"),
            "does_not_apply_to": [
                "any quantum-vacuum-seeded initial condition: the code declares quantum_vacuum_seeded = False",
                "inhomogeneous (k ≠ 0) modes: no such degree of freedom exists in this solver",
                "the lattice / network codes, which add gradients and a random seed",
            ],
            "why_scope_matters": ("the invariance is a statement about a differential equation, not about "
                                  "the universe. A non-zero initial fluctuation is a different problem, "
                                  "treated separately below"),
        },
        "label": "MATHEMATICALLY_PROVEN",
    }


def zero_seed_invariance(lad: dict) -> dict:
    """The invariance restated as a theorem about the vector field, with the region where it holds."""
    p = params_for(lad, 1e58, 1e13, 0.1)
    rows, boundaries = [], []
    for frac in (1.2, 1.0, 0.99, 0.5, 0.0):
        for pd in (-1e26, 0.0, 1e26):
            try:
                dy0 = T1.background_equations(0.0, np.array([frac * p.Phi_c, pd, 0.0, 0.0]), p)
            except ValueError as exc:
                boundaries.append({"Phi_over_Phi_c": frac, "Phi_dot": pd, "refused": str(exc)[:90]})
                continue
            rows.append({"Phi_over_Phi_c": frac, "Phi_dot": pd,
                         "psi_ddot": float(dy0[3]), "exact": float(dy0[3]) == 0.0})
    return {
        "statement": ("the set S = {(Φ, Φ̇, ψ, ψ̇) : ψ = ψ̇ = 0} is invariant under the flow of "
                      "background_equations, for every (Φ, Φ̇) and every parameter point, because the vector "
                      "field restricted to S has ψ-components identically zero and its Φ-components do not "
                      "depend on ψ there"),
        "checks": rows,
        "all_exact": all(r["exact"] for r in rows),
        "domain_boundary_of_the_coded_model": {
            "refused_points": boundaries,
            "meaning": ("V_eff(0) = 0, so Φ = 0 with Φ̇ = 0 gives ρ_total = 0 and hubble_rate refuses. The "
                        "model's vacuum is at zero energy density: a fully settled Φ leaves an empty "
                        "universe. This is a property of the potential, not of the ψ sector, and it bounds "
                        "how far the 'settled' language of §3 may be pushed towards late times"),
        },
        "non_zero_seed_is_a_different_problem": {
            "why": ("for any ε ≠ 0 the trajectory leaves S exponentially; the invariance of S says nothing "
                    "about where it goes"),
            "governed_by": "the linear equation of §1 while |δψ| ≪ ψ_min, then the nonlinear double well",
        },
        "quantum_vacuum_absent": {
            "evidence": "ptum_task1_scan.run_scan metadata: quantum_vacuum_seeded = False",
            "consequence": ("no trajectory in the repository can start from a vacuum fluctuation; the "
                            "de Sitter floor used in §4 is an external estimate, not a code input"),
        },
        "label": "MATHEMATICALLY_PROVEN",
    }


# =============================================================== 2. linear stability

def growth_rate(H: float, m_sq: float) -> float:
    """Largest real part of the eigenvalues of [[0,1],[−m_eff²,−3H]].

    m_eff² < 0: one real positive root, ½(−3H + √(9H² + 4|m_eff²|)).
    m_eff² ≥ 0: max real part is −3H/2 (two real negative roots when 9H² ≥ 4m_eff²,
    a complex pair with Re = −3H/2 otherwise). No growth either way.
    """
    if m_sq >= 0.0:
        return -1.5 * H
    return 0.5 * (-3.0 * H + math.sqrt(9.0 * H * H - 4.0 * m_sq))


def linear_stability(lad: dict) -> dict:
    """Local stability, finite-time growth and net energy transfer are three different statements."""
    p = params_for(lad, 1e58, 1e13, 0.1)
    H = p.H_threshold_potential
    cases = []
    for frac in (1.05, 1.0, 0.9, 0.5, 0.0):
        m_sq = T1.meff_sq_psi(frac * p.Phi_c, p)
        ev = np.linalg.eigvals(np.array([[0.0, 1.0], [-m_sq, -3.0 * H]]))
        disc = 9.0 * H * H - 4.0 * m_sq
        if m_sq < 0.0:
            regime = "exponential_growth"
        elif m_sq == 0.0:
            regime = "marginal"
        elif disc < 0.0:
            regime = "oscillatory_decay"          # complex pair, Re = −3H/2
        else:
            regime = "monotone_decay"
        cases.append({
            "Phi_over_Phi_c": frac, "m_eff_sq_GeV2": m_sq,
            "discriminant_GeV2": disc, "regime": regime,
            "eigenvalues_GeV": sorted(float(e.real) for e in ev),
            "eigenvalues_imag_GeV": sorted(float(e.imag) for e in ev),
            "locally_stable": bool(max(float(e.real) for e in ev) < 0.0),
            "locally_unstable": bool(max(float(e.real) for e in ev) > 0.0),
        })
    deflated = []
    for frac in (0.99, 0.9, 0.5, 0.0):
        m_sq = T1.meff_sq_psi(frac * p.Phi_c, p)
        deflated.append({"Phi_over_Phi_c": frac, "mu_GeV": p.mu,
                         "rate_GeV": growth_rate(H, m_sq)})
    return {
        "equation": ("L δψ = 0 with L = d²/dt² + 3H d/dt + m_eff²(Φ(t)); frozen coefficients give the "
                     "eigenvalues of [[0,1],[−m_eff²,−3H]]"),
        "standard_form": ("ψ̈ + 3Hψ̇ + k²/a²·ψ + ω²(t)ψ = 0 in general; with k = 0 (homogeneous) and "
                          "ω² = m_eff² the operator above results"),
        "dimensionless_variables": {
            "time": "z = m_Φ t (used in §3) or τ = μt (the code's variable)",
            "field": "ψ/ψ₀ with ψ₀² = |m_eff²(0.99Φ_c)|/λ_ψ",
            "equation_in_z": "x'' + (3H/m_Φ)x' + a x = 0 with a = m_eff²/m_Φ², then Mathieu in §3",
        },
        "local_analysis": cases,
        "growth_and_decay_conditions": {
            "locally_stable": ("m_eff²(Φ) > 0  (|Φ| > Φ_c): no positive root. Two sub-cases: "
                              "9H² ≥ 4m_eff² → both roots real and negative (monotone decay); "
                              "9H² < 4m_eff² → complex pair with Re = −3H/2 (oscillatory decay). "
                              "Both are stable; the grid's Φ > Φ_c point has 2m_eff ≫ 3H, so it oscillates "
                              "while it decays"),
            "marginally_stable": "m_eff² = 0: one zero and one −3H root",
            "locally_unstable": "m_eff² < 0  (|Φ| < Φ_c): one positive root ½(−3H+√(9H²+4|m_eff²|))",
            "analytic_limits": "m ≫ H → m − 3H/2;  m ≪ H → m²/(3H)",
        },
        "three_concepts": {
            "1_local_stability": ("sign of the largest eigenvalue of the frozen linearisation. A yes/no "
                                  "property of a parameter point, no time in it"),
            "2_finite_time_growth": ("the exponent G = ∫γdt accumulated over the campaign window. Depends on "
                                     "the window and on Φ(t); can be large even where the local rate is modest, "
                                     "and can be small where the window is short"),
            "3_net_energy_transfer": ("the energy actually deposited in the ψ sector, ρ_ψ − ρ_ψ(0). Requires "
                                      "a seed, saturation and backreaction; bounded by |V_min| = m_ψ⁴/(4λ_ψ). "
                                      "A growth exponent is not a transfer: an exponential amplifier with an "
                                      "arbitrarily large exponent moves zero energy if it starts from zero"),
            "must_not_be_conflated": True,
        },
        "sample_rates": deflated,
        "label": "MATHEMATICALLY_PROVEN",
    }


# =============================================================== 3. Mathieu–Floquet

def monodromy(a: float, q: float) -> dict:
    """Monodromy matrix over one period π of x'' + (a − 2q cos 2z)x = 0."""
    def rhs(_z, y):
        x1, v1, x2, v2 = y
        k = -(a - 2.0 * q * math.cos(2.0 * _z))
        return [v1, k * x1, v2, k * x2]

    sol = solve_ivp(rhs, (0.0, math.pi), [1.0, 0.0, 0.0, 1.0], rtol=1e-11, atol=1e-16,
                    method="DOP853")
    x1, v1, x2, v2 = sol.y[:, -1]
    M = np.array([[x1, x2], [v1, v2]])
    ev = np.linalg.eigvals(M)
    moduli = sorted(abs(ev), reverse=True)
    tr = float(np.trace(M))
    return {"a": a, "q": q, "trace": tr, "abs_eigenvalues": [float(m) for m in moduli],
            "unstable": bool(abs(tr) > 2.0),
            "floquet_exponent_per_z": float(math.log(moduli[0]) / math.pi) if moduli[0] > 0 else None}


def mu_adiabatic(a: float, q: float, n: int = 2001) -> float:
    """(1/π)∫ max(0, −(a − 2q cos 2z))^{1/2} dz: the adiabatic growth per unit z."""
    z = np.linspace(0.0, math.pi, n)
    k = a - 2.0 * q * np.cos(2.0 * z)
    return float(np.trapezoid(np.sqrt(np.maximum(-k, 0.0)), z) / math.pi)


def mathieu_floquet(lad: dict) -> dict:
    """Re-derive the reduction, then evaluate it with monodromy matrices rather than sign arguments."""
    # --- reduction, written out
    reduction = {
        "step_1": "ω_ψ²(t) = m_ψ²(Φ²(t)/Φ_c² − 1)",
        "step_2": "Φ(t) = A_Φ sin(m_Φ t),  ρ_A = A_Φ/Φ_c,  m_Φ² = 2λ_φV₀/M_Pl²",
        "step_3": "Φ² = (A_Φ²/2)(1 − cos 2m_Φt)  ⇒  ω_ψ² = ω̄²(1 + h cos 2m_Φt)",
        "step_4": "ω̄² = m_ψ²(ρ_A²/2 − 1),  h = −(ρ_A²/2)/(ρ_A²/2 − 1)",
        "step_5": "z = m_Φt ⇒ x'' + (a − 2q cos 2z)x = 0",
        "a_definition": "a = ω̄²/m_Φ² = (m_ψ/m_Φ)²(ρ_A²/2 − 1)",
        "q_definition": "q = −ω̄²h/(2m_Φ²) = −(m_ψ/(2m_Φ))²ρ_A²",
        "note": "a and q are defined separately and are NOT proportional: a carries (ρ_A²/2 − 1), q carries ρ_A²/2",
    }
    rows = []
    for V0 in lad["V0_GeV4"]:
        for m_psi in lad["m_psi_GeV"]:
            for lam in lad["lambda_psi"]:
                p = params_for(lad, V0, m_psi, lam)
                m_Phi = math.sqrt(2.0 * V0 * p.lambda_phi) / M_PL
                H = p.H_threshold_potential
                V_c = T1.veff_phi(p.Phi_c, p)
                A_Phi = math.sqrt(2.0 * V_c) / m_Phi
                rho_A = A_Phi / p.Phi_c
                ratio = m_psi / m_Phi
                a = ratio * ratio * (rho_A * rho_A / 2.0 - 1.0)
                q = -0.25 * ratio * ratio * rho_A * rho_A
                mu_ad = mu_adiabatic(a, q)
                row = {"V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                       "m_Phi_GeV": m_Phi, "rho_A": rho_A, "a": a, "q": q,
                       "mu_adiabatic_per_z": mu_ad,
                       "rate_adiabatic_GeV": mu_ad * m_Phi,
                       "instability_present": bool(mu_ad > 0.0),
                       "constant_coefficient_rate_GeV": math.sqrt(abs(a)) * m_Phi if a < 0 else 0.0,
                       "amplitude_decay_per_period": math.exp(-1.5 * H * (2.0 * math.pi / m_Phi)),
                       "campaign_over_Phi_period": (lad["t_max_over_mu_inverse"] / p.mu) /
                                                   (2.0 * math.pi / m_Phi)}
                if abs(a) <= 100.0:
                    mono = monodromy(a, q)
                    row["monodromy"] = mono
                    row["floquet_minus_adiabatic_rel"] = (
                        abs(mono["floquet_exponent_per_z"] - mu_ad) / mu_ad if mu_ad > 0 else None)
                else:
                    row["monodromy"] = None
                    row["floquet_minus_adiabatic_rel"] = None
                    row["monodromy_skipped_because"] = ("|a| > 100: the fundamental matrix grows like "
                                                        "e^{√|a|·π} and overflows double precision")
                rows.append(row)
    checked = [r for r in rows if r["monodromy"] is not None]
    # stability chart over a declared (a, q) box — analysis of the equation only
    chart = []
    for a in (-2.0, -1.0, -0.5, 0.0, 0.5, 0.75, 1.0, 1.25, 2.0, 2.5, 4.0):
        for q in (0.0, 0.05, 0.1, 0.2, 0.5):
            mono = monodromy(a, q)
            chart.append({"a": a, "q": q, "|tr M|": abs(mono["trace"]), "unstable": mono["unstable"]})
    # resonance boundary check: the principal tongue sits at a ≈ 1 ± |q|
    boundary = []
    for q in (0.05, 0.1, 0.2):
        lo = hi = None
        grid = np.linspace(0.5, 1.6, 441)
        for a in grid:
            if monodromy(float(a), q)["unstable"]:
                lo = float(a) if lo is None else lo
                hi = float(a)
        boundary.append({"q": q, "unstable_band_in_a": [lo, hi],
                         "analytic_first_order": [1.0 - q, 1.0 + q],
                         "note": "agreement to the O(q²) width of the first-order formula"})
    return {
        "reduction": reduction,
        "grid_rows": rows,
        "n_points": len(rows),
        "n_with_monodromy": len(checked),
        "max_floquet_vs_adiabatic_rel": max(r["floquet_minus_adiabatic_rel"] for r in checked),
        "all_unstable": all(r["instability_present"] for r in rows),
        "min_rate_over_constant_coefficient": min(
            (r["rate_adiabatic_GeV"] / r["constant_coefficient_rate_GeV"])
            for r in rows if r["constant_coefficient_rate_GeV"] > 0),
        "stability_chart": chart,
        "resonance_boundary": boundary,
        "correction_of_O4": {
            "what_O4_said": ("'a < 0 at every point, so the grid sits in the tachyonic strip and no band "
                             "structure applies'"),
            "what_is_true": ("a < 0 means the Floquet exponent is positive for *every* q, i.e. instability "
                             "is present everywhere in the strip. The absence claim is wrong if read as "
                             "'no instability'; what is absent is the parametric (band) mechanism"),
            "what_the_numbers_show": ("the Floquet exponent equals the adiabatic average of the tachyon rate "
                                      "to within a few per cent and is never larger than the constant-"
                                      "coefficient rate — the modulation always reduces the growth"),
            "verdict": "O4's conclusion survives; O4's wording did not",
        },
        "validity_of_the_periodic_approximation": {
            "condition": ("ρ_A and m_Φ constant over one period, i.e. |d ln ρ_A/dt| ≪ m_Φ. With "
                          "H/m_Φ = 0.4007 the amplitude decays by exp(−3πH/m_Φ) ≈ 0.023 per period"),
            "consequence": ("the Mathieu description is a *local* device valid for ≲ 1 oscillation; over the "
                            "campaign window (5.9e-6 … 1853 periods) the modulation is damped away and what "
                            "remains is a constant −m_ψ² tachyon"),
            "does_it_change_the_conclusion": ("no: both descriptions give the same positive exponent, which is "
                                              "why the pump bound of §4 does not depend on the reduction"),
        },
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 4. G audit

def g_audit(lad: dict) -> dict:
    """Re-derive G = λ_max·T, name the operator, and recompute the margin honestly."""
    rows = []
    for V0 in lad["V0_GeV4"]:
        for m_psi in lad["m_psi_GeV"]:
            for lam in lad["lambda_psi"]:
                p = params_for(lad, V0, m_psi, lam)
                H_pot = p.H_threshold_potential
                H_end = p.H_threshold_exact_end          # the code's declared threshold convention
                mu = p.mu
                T = lad["t_max_over_mu_inverse"] / mu
                lam_max = growth_rate(H_pot, -m_psi ** 2)
                lam_end = growth_rate(H_end, -m_psi ** 2)
                lam_init = growth_rate(H_pot, T1.meff_sq_psi(0.99 * p.Phi_c, p))
                basin = p.psi_0
                floor = H_pot / (2.0 * math.pi)
                G_bound = lam_max * T
                G_end = lam_end * T
                G_realistic = lam_init * T
                needed = math.log(basin / floor) if floor < basin else None
                rows.append({
                    "V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                    "H_potential_GeV": H_pot, "H_exact_endpoint_GeV": H_end,
                    "H_ratio_endpoint_over_potential": H_end / H_pot,
                    "m_psi_over_H": m_psi / H_pot,
                    "T_GeV_inv": T, "T_seconds_if_converted": T * 6.582e-25,
                    "lambda_max_over_H": lam_max / H_pot,
                    "G_bound_lambda_max": G_bound,
                    "G_with_endpoint_H": G_end,
                    "G_realistic_initial_m_eff": G_realistic,
                    "psi_basin_GeV": basin, "psi_floor_GeV": floor,
                    "floor_over_basin": floor / basin,
                    "needed_exponent": needed,
                    "margin_bound": (G_bound - needed) if needed is not None else None,
                    "margin_realistic": (G_realistic - needed) if needed is not None else None,
                    "classical_truncation_valid": bool(needed is not None),
                })
    valid = [r for r in rows if r["classical_truncation_valid"]]
    gmin = min(rows, key=lambda r: r["G_bound_lambda_max"])
    gmax = max(rows, key=lambda r: r["G_bound_lambda_max"])
    worst = min(valid, key=lambda r: r["margin_bound"])
    # dimensionlessness: lambda [GeV] * T [1/GeV]
    dim_check = {"lambda_units": "GeV", "T_units": "GeV^-1", "product": "dimensionless (e-folds)"}
    return {
        "what_lambda_max_is": ("the largest eigenvalue of the ψ-block Jacobian ∂(ψ̇, ψ̈)/∂(ψ, ψ̇) = "
                              "[[0,1],[−m_eff²,−3H]] evaluated at m_eff² = −m_ψ². Equivalently, the Floquet "
                              "exponent of the *frozen* linear system, i.e. the local growth rate. It is not "
                              "an energy and not a transfer rate"),
        "what_T_is": ("the campaign's physical time span t = 20/μ, with μ = √|m_eff²(0.99Φ_c)| = 0.1411m_ψ. "
                      "Unit GeV⁻¹ (the code's τ = μt from 0 to 20)"),
        "dimensions": dim_check,
        "rows": rows,
        "n_points": len(rows),
        "n_classically_valid": len(valid),
        "G_min": gmin["G_bound_lambda_max"], "G_min_row": {k: gmin[k] for k in
                                                           ("V0_GeV4", "m_psi_GeV", "lambda_psi",
                                                            "m_psi_over_H", "T_GeV_inv")},
        "G_max": gmax["G_bound_lambda_max"], "G_max_row": {k: gmax[k] for k in
                                                           ("V0_GeV4", "m_psi_GeV", "lambda_psi",
                                                            "m_psi_over_H", "T_GeV_inv")},
        "needed_max": max(r["needed_exponent"] for r in valid),
        "needed_min": min(r["needed_exponent"] for r in valid),
        "margin_min": worst["margin_bound"],
        "margin_min_row": {k: worst[k] for k in ("V0_GeV4", "m_psi_GeV", "lambda_psi",
                                                 "G_bound_lambda_max", "needed_exponent")},
        "margin_realistic_min": min(r["margin_realistic"] for r in valid),
        "H_convention_effect": {
            "note": ("the code's declared threshold convention is the exact ε_H=1 endpoint, "
                     "H = √1.5·√(V_eff(Φ_c)/3M_Pl²), which is 1.2247× the potential-only value used in O4"),
            "ratio": 1.2247448713915890,
            "G_change_at_worst_row": (worst["G_with_endpoint_H"] - worst["G_bound_lambda_max"]),
            "relative": abs(worst["G_with_endpoint_H"] - worst["G_bound_lambda_max"]) /
                        worst["G_bound_lambda_max"],
        },
        "correction_of_O4": {
            "C1_the_five_e_fold_claim": {
                "O4_stated": "the requirement is ≤ 5 e-folds, so the margin is ≥ 39",
                "measured_needed_max": max(r["needed_exponent"] for r in valid),
                "measured_needed_min": min(r["needed_exponent"] for r in valid),
                "what_changed": ("the 5 was O4's own analytic bound on the requirement, not a computed "
                                 "value, and it is wrong on the pre-registered grid: the computed "
                                 "requirement reaches 18.26 e-folds, not 5"),
                "why_it_was_wrong": ("O4 estimated the basin as m_ψ/√λ_ψ, but the code's initial condition is "
                                     "ψ_0 = 0.99Φ_c·(m_ψ/√λ_ψ), i.e. 0.141 of that at Φ_c, so the floor-to-basin "
                                     "ratio is far smaller and the requirement far larger"),
                "does_it_change_the_verdict": ("the margin at its worst row is still 39.37, so no. But the "
                                               "coincidence of 'G ≥ 39' and 'margin ≥ 39' is now broken: the two "
                                               "numbers come from different rows and are unrelated"),
            },
            "C2_the_margin_is_bound_only": {
                "what": ("O4 wrote 'the pump is never binding' on the strength of the *upper* bound "
                         "G_bound = λ_max(m_ψ)·T"),
                "measured": {"G_bound_ge_needed_rows": sum(1 for r in valid if r["margin_bound"] >= 0.0),
                             "n_valid_rows": len(valid),
                             "G_realistic_lt_needed_rows": sum(1 for r in valid
                                                               if r["margin_realistic"] < 0.0),
                             "worst_realistic_margin": min(r["margin_realistic"] for r in valid)},
                "why": ("λ_max is the growth rate at |m_eff| = m_ψ, i.e. at Φ = 0. The run *starts* at "
                        "Φ = 0.99Φ_c where |m_eff| is 7× smaller, and in the underdamped corner the rate is "
                        "roughly proportional to |m_eff|. Evaluating the exponent at the endpoint rather than "
                        "at the start can gain an order of magnitude"),
                "consequence": ("in the near-overdamped corner (m_ψ/H ≲ 1) the *lower* estimate of the exponent "
                                "falls short of what the floor needs. The pump's sufficiency is therefore NOT "
                                "settled analytically there: it depends on how fast Φ rolls and |m_eff| grows, "
                                "which needs the trajectory. Corrected phrasing: the upper bound is never "
                                "binding; the lower estimate is insufficient in that corner, so those rows are "
                                "UNRESOLVED rather than established"),
            },
            "C3_H_convention": {
                "what": ("O4 used H from the potential only. The code declares the threshold convention as the "
                         "exact ε_H=1 endpoint, H = √1.5·√(V_eff(Φ_c)/3M_Pl²)"),
                "relative_effect_at_worst_row": abs(worst["G_with_endpoint_H"] - worst["G_bound_lambda_max"]) /
                                                worst["G_bound_lambda_max"],
                "where_it_matters": ("only where the pump is already marginal (the overdamped corner, λ ∝ 1/H "
                                     "there); for m_ψ/H ≳ 3 the change is ≲ 1%. A larger H means more damping, "
                                     "so the convention *reduces* G exactly where the margin is thinnest — it "
                                     "makes C2 worse, never better"),
            },
        },
        "bound_interpretation": {
            "is_it_an_upper_bound": True,
            "why": "|m_eff(t)| ≤ m_ψ pointwise and λ is monotone in |m_eff|",
            "what_an_upper_bound_proves": ("it proves that the growth is *at least* available in the sense "
                                           "that the requirement is not blocked by the damping; it does not "
                                           "prove the trajectory attains it"),
            "what_it_does_not_prove": ("anything about energy transfer. The exponent of an amplifier and the "
                                       "energy it moves are different quantities; with a zero seed the "
                                       "transfer is identically zero however large G is"),
        },
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 5. criteria algebra

def criteria_algebra() -> dict:
    """q versus Q, the two readings of q > 2, and the nesting proof."""
    return {
        "normalisations": {
            "Q_task1": {
                "definition": "Q = λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩",
                "source": "ptum_task1_simulation.compute_quartic_dominance",
                "value_at_minimum": 1.0,
                "meaning": "twice the quartic-to-quadratic potential ratio, since Q = 2⟨V4⟩/⟨|V2|⟩",
            },
            "q_gate7": {
                "definition": "q = (¼⟨s⁴⟩)/(½|η|⟨s²⟩) = ½·λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩",
                "source": "ptum_gate7_nogo_audit.measure_quantum_seeded_excitation_eos (v4/v2_abs)",
                "value_at_minimum": 0.5,
                "meaning": "⟨V4⟩/⟨|V2|⟩ directly",
            },
            "relation": "q_gate7 = Q_task1 / 2 exactly (same field configuration, different normalisation)",
        },
        "q_gt_2_two_readings": {
            "reading_A_gate7_text": {"criterion": "⟨V4⟩ > 2⟨|V2|⟩", "equivalent": "Q_task1 > 4",
                                     "source": "the pre-registration's own justification string and "
                                               "ptum_gate7_nogo_audit's q_dom > 2.0"},
            "reading_B_classifier_code": {"criterion": "⟨V4⟩ > ⟨|V2|⟩", "equivalent": "Q_task1 > 2",
                                          "source": "ptum_task1_simulation.classify_outcome: "
                                                    "0.5*Q_final > 1.0"},
            "mismatch": ("the pre-registration quotes the gate-7 convention while the P01 classifier "
                         "implements the task-1 convention: a factor of two"),
            "is_the_mismatch_material": ("no. T2 ⟺ Q > 10.22 and T3 ⟺ Q > 10 both imply Q > 4, so whichever "
                                         "reading of T1 is used, T1 is redundant and never the binding "
                                         "criterion. The ambiguity cannot change a classification"),
        },
        "R_and_w": {
            "R_vir": {"definition": "⟨K⟩/(2⟨V4⟩)", "identity": "R = 1 − 1/Q",
                      "validity": ("static potential + one period of a periodic orbit + averages over the "
                                   "same window. If m_eff² varies, the identity acquires a correction "
                                   "½⟨ψ² d m_eff²/dt⟩-type term; measured effect in the published rows: "
                                   "≤ 1e-4 in R"),
                      "invalid_where": ["m_eff² > 0 (no quartic well to virialise)", "fewer than one half-cycle",
                                        "ψ_min → 0 exactly at the crossing (Q diverges)"]},
            "w_exc": {
                "definition": ("⟨p_exc⟩/⟨ρ_exc⟩ per half-cycle, with the potential measured from the well "
                               "minimum: V_exc = ¼λ_ψ(ψ² − ψ_min²)² (m_eff² < 0) or ½m_eff²ψ² + ¼λ_ψψ⁴ "
                               "(m_eff² > 0)"),
                "identity_used_by_O4": "w = 1/(3 − 4/Q)",
                "identity_the_code_actually_obeys": "w = (Qy − 1)/(3Qy − 4y + 1),  y = ⟨ψ²⟩/ψ_min²,  ψ_min² = |m_eff²|/λ_ψ",
                "derivation": ("A = λ_ψ⟨ψ⁴⟩, B = |m_eff²|⟨ψ²⟩, C = |m_eff²|²/λ_ψ (the well depth). "
                               "⟨ψ̇²⟩ = ⟨ψV'⟩ gives ⟨K⟩ = ½(A − B); the shifted potential averages to "
                               "⟨V⟩ = ¼A − ½B + ¼C, so w = (¼A − ¼C)/(¾A − B + ¼C). Dividing by A and using "
                               "Q = A/B and y = A/(CQ) gives the boxed form"),
                "limit": "y → ∞ recovers O4's 1/(3 − 4/Q); the O4 formula is the zero-well-depth limit",
                "why_R_is_exempt": "R = ⟨K⟩/(2⟨V4⟩) has no constant term, so C cancels identically",
                "validity": ("static potential over one half-cycle, one complete half-cycle, m_eff² < 0 for the "
                             "shifted branch; on the m_eff² > 0 branch C = 0 and w = 1/(3 − 4/Q − 2/Q...) is "
                             "replaced by the quadratic form below"),
                "quadratic_branch": ("for m_eff² > 0 the code uses the raw potential and ψ_min = 0, so both Q "
                                     "and y are undefined; w = (⟨K⟩ − ⟨V2⟩)/(⟨K⟩ + ⟨V2⟩) with "
                                     "⟨V2⟩ = ½m_eff²⟨ψ²⟩, and none of T1–T3 applies"),
                "invalid_where": ["Q ≈ 4 (the y → ∞ form diverges; the finite-y form does not)",
                                  "non-adiabatic modulation of m_eff²",
                                  "large-amplitude orbits that cross both wells",
                                  "ψ ≡ 0: 0/0"],
                "thresholds": [
                    {"y": y,
                     "Q_required_for_band": (w_threshold_Q(y) if w_threshold_Q(y) is not None
                                             else "band satisfied on the whole branch (degenerate y = 1)"),
                     "w_at_Q_10_65": w_shifted(10.65, y)}
                    for y in (1e12, 100.0, 20.0, 10.65, 6.66, 3.0, 1.0)],
                "threshold_reading": ("the w band needs Q > Q*(y), and Q*(y) *decreases* as y decreases. At "
                                      "y → ∞ it is O4's 10.22; at the y ≈ 6.7 implied by the published rows it "
                                      "is ≈ 8.8. Since Q*(y) < 10 for every y below ≈ 18, the w band is on the "
                                      "whole *weaker* than the virial band (Q > 10) — the opposite of O4's "
                                      "ordering, which came from using the y → ∞ form"),
            },
        },
        "lambda_psi_cancellation": {
            "where": "Q = λ_ψ⟨ψ⁴⟩/(|m_eff²|⟨ψ²⟩) and |m_eff²| = λ_ψψ_min², so λ_ψ cancels leaving ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)",
            "consequence": "no P01 criterion can test λ_ψ; the λ_ψ axis of the grid is invisible to T1–T3",
        },
        "nesting_proof": {
            "T3_implies_T1": "Q > 10 ⇒ Q > 4 ⇒ Q > 2, true under either reading of T1",
            "T_vir_implies_T1": "Q > 10 ⇒ Q > 4 ⇒ Q > 2",
            "T_w_versus_T_vir": ("T_w needs Q > Q*(y), T_vir needs Q > 10. Q*(y) < 10 ⟺ y < 18.2, and the "
                                 "published rows imply y ≈ 6.7, so T_w is implied by T_vir and adds nothing. "
                                 "Only in the y > 18.2 regime (orbits much wider than the well) would T_w be "
                                 "the stronger of the two"),
            "T_w_versus_T_vir_at_published_rows": {
                "Q_star_of_w_band": w_threshold_Q(6.66),
                "T_vir_band": 10.0,
                "verdict": "T_vir is the binding one",
            },
            "independent_criteria_count": 1,
            "hidden_second_parameter": ("T_w silently depends on y = ⟨ψ²⟩/ψ_min², which P01 never reports; the "
                                        "criterion is therefore not a function of the statistic the pre-"
                                        "registration uses to define it"),
            "verdict": "nested, not independent; and T_w is weaker than O4 stated",
        },
        "regions_where_each_criterion_is_invalid": {
            "T1": ["ψ_min = 0 (|Φ| ≥ Φ_c): Q undefined", "Φ → Φ_c: Q diverges for any fixed amplitude"],
            "T2": ["Q ≲ 4: identity diverges", "strongly time-dependent m_eff²"],
            "T3": ["no complete half-cycle", "ψ ≡ 0: 0/0"],
            "all_three": ["the zero-seed arm, where every one of them is 0/0"],
        },
        "preregistration_untouched": True,
        "label": "MATHEMATICALLY_PROVEN",
    }


# =============================================================== 6. independent verification

def pure_quartic_elliptic() -> dict:
    """Route B for R = 1, w = 1/3: exact cn solution + elliptic integrals (no virial theorem)."""
    lam = 1.0
    A = 1.0
    Omega = A * math.sqrt(lam)
    m_par = 0.5                      # cn(t, m=1/2)
    K = float(ellipk(m_par))
    quarter = K / Omega
    ts = np.linspace(0.0, 4.0 * quarter, 4001)
    u = Omega * ts
    sn, cn, dn, _ = ellipj(u, m_par)
    psi = A * cn
    # d/dt cn(u,m) = -sn dn * du/dt ;  d²/dt² cn = -cn (dn² - m sn²) * du²/dt²
    psi_dot = -A * Omega * sn * dn
    psi_ddot = -A * Omega ** 2 * cn * (dn ** 2 - m_par * sn ** 2)
    period = 4.0 * quarter
    # Trapezoid over exactly one full period. A plain mean over the same samples carries an
    # endpoint bias of order 1/N (2.5e-4 at N = 4001) because psi(0) != 0; the trapezoid rule on a
    # periodic integrand does not.
    K_avg = 0.5 * float(np.trapezoid(psi_dot ** 2, ts)) / period
    V4_avg = 0.25 * lam * float(np.trapezoid(psi ** 4, ts)) / period
    V2_avg = 0.0
    R = K_avg / (2.0 * V4_avg)
    w = (K_avg - V4_avg) / (K_avg + V4_avg)
    residual = float(np.max(np.abs(psi_ddot + lam * psi ** 3)))
    return {
        "solution": "ψ = A cn(Ωt, 1/2), Ω = A√λ_ψ, exact for V = ¼λ_ψψ⁴",
        "equation_residual_max": residual,
        "integration_rule": "periodic trapezoid over exactly one period 4K(m)/Ω",
        "K_avg": K_avg, "V4_avg": V4_avg,
        "R_vir": R, "R_predicted": 1.0,
        "w_exc": w, "w_predicted": 1.0 / 3.0,
        "route": "exact elliptic solution; scale invariance gives w = 1/3 and ⟨ψ̇²⟩ = λ_ψ⟨ψ⁴⟩ without the virial theorem",
        "agreement": {"R": abs(R - 1.0), "w": abs(w - 1.0 / 3.0)},
        "label": "ANALYTICALLY_DERIVED",
    }


def numeric_orbit_check() -> dict:
    """Numerical orbit in the mixed potential, averaged over an exact integer number of half-cycles."""
    m_sq = -1.0
    lam = 1.0
    out = []
    for A in (0.5, 1.0, 2.0, 3.0, 5.0):
        def rhs(_t, y):
            psi, v = y
            return [v, -m_sq * psi - lam * psi ** 3]

        sol = solve_ivp(rhs, (0.0, 600.0), [A, 0.0], rtol=1e-13, atol=1e-16, method="DOP853",
                        dense_output=True)
        # turning points = zeros of psi_dot, located on the continuous interpolant
        tgrid = np.linspace(200.0, 600.0, 20001)
        vgrid = sol.sol(tgrid)[1]
        idx = np.where(np.sign(vgrid[:-1]) != np.sign(vgrid[1:]))[0]
        roots = []
        for i in idx:
            a_, b_ = tgrid[i], tgrid[i + 1]
            for _ in range(80):
                mid = 0.5 * (a_ + b_)
                if np.sign(sol.sol(mid)[1]) == np.sign(sol.sol(a_)[1]):
                    a_ = mid
                else:
                    b_ = mid
            roots.append(0.5 * (a_ + b_))
        if len(roots) < 9:
            out.append({"amplitude": A, "status": "TOO_FEW_TURNING_POINTS", "n_roots": len(roots)})
            continue
        # an even number of half-cycles keeps the boundary term [psi psi_dot] at zero at both ends
        t0, t1 = roots[-9], roots[-1]
        ts = np.linspace(t0, t1, 20001)
        y = sol.sol(ts)
        psi, v = y[0], y[1]
        span = t1 - t0
        psi_min_sq = -m_sq / lam
        V4_avg = 0.25 * lam * float(np.trapezoid(psi ** 4, ts)) / span
        V2_avg = 0.5 * m_sq * float(np.trapezoid(psi ** 2, ts)) / span
        K_avg = 0.5 * float(np.trapezoid(v ** 2, ts)) / span
        psi2_avg = float(np.trapezoid(psi ** 2, ts)) / span
        psi4_avg = float(np.trapezoid(psi ** 4, ts)) / span
        # the code's convention: potential measured from the well minimum
        depth = 0.25 * lam * psi_min_sq ** 2
        V_shift = V4_avg + V2_avg + depth          # 0.25 l (psi²-psi_min²)² averaged
        Q_meas = lam * psi4_avg / (abs(m_sq) * psi2_avg)
        R_meas = K_avg / (2.0 * V4_avg)
        w_raw = (K_avg - (V2_avg + V4_avg)) / (K_avg + V2_avg + V4_avg)
        w_shift = (K_avg - V_shift) / (K_avg + V_shift)
        y_amp = psi2_avg / psi_min_sq                       # <psi²>/psi_min², the second argument of w
        w_shift_predicted = (Q_meas * y_amp - 1.0) / (3.0 * Q_meas * y_amp - 4.0 * y_amp + 1.0)
        out.append({"amplitude": A, "n_half_cycles_used": 8,
                    "window": [t0, t1], "Q_measured": Q_meas, "y_psi2_over_psi_min2": y_amp,
                    "R_measured": R_meas, "R_identity": 1.0 - 1.0 / Q_meas,
                    "R_abs_error": abs(R_meas - (1.0 - 1.0 / Q_meas)),
                    "w_raw_measured": w_raw, "w_raw_identity": 1.0 / (3.0 - 4.0 / Q_meas),
                    "w_raw_abs_error": abs(w_raw - 1.0 / (3.0 - 4.0 / Q_meas)),
                    "w_shifted_measured": w_shift, "w_shifted_predicted": w_shift_predicted,
                    "w_shifted_abs_error": abs(w_shift - w_shift_predicted),
                    "shift_induced_error_vs_w_raw_identity": abs(w_shift - 1.0 / (3.0 - 4.0 / Q_meas))})
    done = [r for r in out if "Q_measured" in r]
    return {
        "equation": "ψ̈ = −m_eff²ψ − λ_ψψ³ with m_eff² = −1, λ_ψ = 1 (dimensionless synthetic orbit)",
        "averaging_window": ("between two turning points separated by an even number of half-cycles, so the "
                             "boundary term [ψψ̇] in the virial identity vanishes at both ends; integrals by "
                             "trapezoid on 20001 samples"),
        "note": ("this verifies the identities *numerically* on a solution found without using them. It is "
                 "not an independent derivation: the identities are the virial theorem and the orbit obeys "
                 "it. Its purpose is to pin down which of the two w conventions the code uses"),
        "rows": out,
        "max_R_abs_error": max(r["R_abs_error"] for r in done),
        "max_w_raw_abs_error": max(r["w_raw_abs_error"] for r in done),
        "max_w_shifted_abs_error": max(r["w_shifted_abs_error"] for r in done),
        "max_shift_induced_error": max(r["shift_induced_error_vs_w_raw_identity"] for r in done),
        "verdict": ("R = 1 − 1/Q holds to integration accuracy. w = 1/(3 − 4/Q) is the *unshifted* "
                    "(raw-potential) identity; the code uses the minimum-subtracted potential, so its w "
                    "obeys w = (Qy − 1)/(3Qy − 4y + 1) with y = ⟨ψ²⟩/ψ_min². The difference between the two "
                    "is the whole of O4's unexplained 2% drift"),
        "label": "NUMERICALLY_SUPPORTED_ONLY",
    }


def w_shifted(Q: float, y: float) -> float:
    """The code's w: potential measured from the well minimum, y = <psi^2>/psi_min^2."""
    return (Q * y - 1.0) / (3.0 * Q * y - 4.0 * y + 1.0)


def invert_w(Q: float, w: float):
    """Invert w = (Qy-1)/(3Qy-4y+1) for y; None outside the shifted-well regime."""
    den = 3.0 * Q * w - 4.0 * w - Q          # y(3Qw - 4w - Q) = -1 - w
    if abs(den) < 1e-14:
        return None, None
    y = (-1.0 - w) / den
    if not math.isfinite(y) or y <= 0.0:
        return None, None
    return y, w_shifted(Q, y)


def w_threshold_Q(y: float, band: float = 0.05):
    """Smallest Q with |w(Q,y) - 1/3| < band, by bisection on the physical branch Q > 4/3."""
    target = 1.0 / 3.0 + band

    def f(Q):
        return w_shifted(Q, y) - target

    lo, hi = (4.0 / 3.0) * (1.0 + 1e-9), 1e6
    if f(lo) < 0.0:
        return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def reproduce_published_rows() -> dict:
    doc = json.loads(PUBLISHED.read_text())
    rows = doc["wp8_parameter_regime_sensitivity"]["rows"]
    out = []
    for r in rows:
        Q, R, w = r["Q_final"], r["virial_final"], r["w_final"]
        if not (isinstance(Q, (int, float)) and math.isfinite(Q) and Q > 1.0 + 1e-9):
            continue
        y_imp, w_imp = invert_w(Q, w)
        out.append({"V0": r["V0_GeV4"], "seed_over_psi_0": r["seed_over_psi_0"], "Q": Q,
                    "R_measured": R, "R_identity": 1.0 - 1.0 / Q,
                    "R_dev": abs(R - (1.0 - 1.0 / Q)),
                    "w_measured": w, "w_identity": 1.0 / (3.0 - 4.0 / Q),
                    "w_dev": abs(w - (1.0 / (3.0 - 4.0 / Q))),
                    "y_implied": y_imp, "w_implied_by_y": w_imp})
    # and the acceptance-document ranges for the five quartic rows
    quartic_ranges = {"Q": [10.65, 11.07], "R": [0.9061, 0.9096], "w": [0.3722, 0.3736],
                      "source": "PTUM_10_OF_10_ACCEPTANCE.md:15"}
    implied_R = [1.0 - 1.0 / q for q in quartic_ranges["Q"]]
    implied_w = [1.0 / (3.0 - 4.0 / q) for q in quartic_ranges["Q"]]
    return {
        "source": str(PUBLISHED.relative_to(ROOT)),
        "rows": out,
        "max_R_dev": max(r["R_dev"] for r in out),
        "max_w_dev": max(r["w_dev"] for r in out),
        "max_w_dev_quartic_rows_only": max((r["w_dev"] for r in out if r["Q"] >= 10.0), default=None),
        "note_on_max_w_dev": ("the raw maximum is dominated by the Q ≈ 1 rows, where the one-argument "
                              "formula w = 1/(3 − 4/Q) diverges and is meaningless; the physically "
                              "meaningful comparison is the quartic rows"),
        "acceptance_doc_ranges": quartic_ranges,
        "implied_from_Q": {"R": implied_R, "w": implied_w},
        "range_check": {
            "R_inside_measured_range": all(quartic_ranges["R"][0] - 1e-4 <= v <= quartic_ranges["R"][1] + 1e-4
                                           for v in implied_R),
            "w_gap": [implied_w[0] - quartic_ranges["w"][1], implied_w[1] - quartic_ranges["w"][1]],
        },
        "w_convention_resolution": {
            "finding": ("O4's 2% w drift is neither a physical effect nor a moving-minimum effect: it is a "
                        "potential-shift convention. ptum_task1_simulation.psi_excitation_potential measures "
                        "the ψ potential from the well minimum, ¼λ(ψ² − ψ_min²)², which adds the constant "
                        "C = ¼|m_eff²|²/λ. Repeating the O4 algebra with that constant gives "
                        "w = ¼(A − C)/(¾A − B + ¼C) with A = λ⟨ψ⁴⟩, B = |m_eff²|⟨ψ²⟩, i.e. "
                        "w = (Qy − 1)/(3Qy − 4y + 1) with y = ⟨ψ²⟩/ψ_min²"),
            "limit": "y → ∞ (⟨ψ²⟩ ≫ ψ_min²) recovers w = 1/(3 − 4/Q), which is O4's formula",
            "why_R_is_unaffected": ("R = ⟨K⟩/(2⟨V4⟩) contains no constant term, so the shift cannot touch it; "
                                    "that is why the same rows reproduce R to 1e-4 and w only to 2e-2"),
            "second_argument": ("y is not reported in the published rows, so w is not a function of the "
                                "reported Q alone. Inverting each published (Q, w) pair yields the y that row "
                                "would need; the values are listed below"),
            "inverse_y": [{"Q": r["Q"], "w": r["w_measured"], "R": r["R_measured"],
                           "y_implied": r["y_implied"], "w_with_y": r["w_implied_by_y"],
                           "w_from_Q_alone": r["w_identity"]}
                          for r in out if r.get("y_implied") is not None],
            "status": ("the convention difference is now closed exactly. Whether the code's convention is the "
                       "physically appropriate one is a separate question this audit does not settle, other "
                       "than noting that energy measured above the well minimum is the standard definition of "
                       "excitation energy"),
        },
        "mismatch_reported": ("R matches to 9.3e-5. w under O4's one-argument formula is off by 2%, fully "
                              "accounted for by the potential-shift constant above and not by any physical "
                              "effect"),
        "label": "ANALYTICALLY_DERIVED",
    }


def independent_verification(lad: dict, floquet: dict) -> dict:
    return {
        "routes": {
            "A_virial_theorem": "the O4 derivation: multiply the EOM by ψ and average over a period",
            "B_exact_elliptic": "pure-quartic cn solution + elliptic integrals; scale invariance gives w = 1/3",
            "C_jacobian": "differentiate the real 4-D right-hand side; the ψ-block reproduces the operator",
            "D_monodromy": "Floquet multipliers from the fundamental matrix over one period",
            "E_numeric_orbit": "integrate a synthetic mixed-potential orbit and measure R, w directly",
            "F_published": "re-read published per-row measurements",
        },
        "which_are_genuinely_independent": {
            "B": "yes for the pure quartic limit only (it says nothing at finite Q)",
            "C": "yes for the linear operator (a different mathematical operation from symbol pushing)",
            "D": "yes for the growth rate (Floquet theory, not the characteristic polynomial)",
            "E": "no as a derivation; yes as a numerical verification",
            "F": "yes as an external measurement",
        },
        "pure_quartic_elliptic": pure_quartic_elliptic(),
        "numeric_orbit": numeric_orbit_check(),
        "published": reproduce_published_rows(),
        "floquet": {"n_with_monodromy": floquet["n_with_monodromy"],
                    "max_floquet_vs_adiabatic_rel": floquet["max_floquet_vs_adiabatic_rel"],
                    "min_rate_over_constant_coefficient": floquet["min_rate_over_constant_coefficient"]},
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 7. labels and answers

def label_table() -> dict:
    return {
        "vocabulary": list(LABELS),
        "sub_results": {
            "zero_seed_invariance": "MATHEMATICALLY_PROVEN",
            "psi_equation_reconstruction": "MATHEMATICALLY_PROVEN",
            "linear_operator_and_eigenvalues": "MATHEMATICALLY_PROVEN",
            "three_concepts_separation": "MATHEMATICALLY_PROVEN",
            "mathieu_reduction_form": "ANALYTICALLY_DERIVED",
            "floquet_exponents": "NUMERICALLY_SUPPORTED_ONLY",
            "floquet_equals_adiabatic": "DERIVED_WITH_APPROXIMATIONS",
            "periodic_approximation_validity": "DERIVED_WITH_APPROXIMATIONS",
            "G_upper_bound": "ANALYTICALLY_DERIVED",
            "G_margin_recomputed": "ANALYTICALLY_DERIVED",
            "criterion_nesting": "MATHEMATICALLY_PROVEN",
            "criterion_identities": "ANALYTICALLY_DERIVED",
            "identity_validity_regions": "DERIVED_WITH_APPROXIMATIONS",
            "published_row_reproduction": "ANALYTICALLY_DERIVED",
            "w_convention_resolution": "MATHEMATICALLY_PROVEN",
            "criterion_second_argument_y": "MATHEMATICALLY_PROVEN",
            "pump_sufficiency_upper_bound": "ANALYTICALLY_DERIVED",
            "pump_sufficiency_overdamped_corner": "UNRESOLVED",
            "requirement_recomputation": "NUMERICALLY_SUPPORTED_ONLY",
            "quantum_seeded_growth": "UNRESOLVED",
            "physical_volume_claim": "NOT_INDEPENDENTLY_VERIFIED",
        },
        "o4_label_mapping": {
            "O4 ANALYTICALLY_DERIVED": "MATHEMATICALLY_PROVEN where the argument is an identity or a sign "
                                       "theorem (zero-seed invariance, criterion nesting); ANALYTICALLY_DERIVED "
                                       "where it relies on a physical model (growth bound, identities)",
            "O4 DERIVED_WITH_APPROXIMATIONS": "unchanged",
            "O4 NOT_APPLICABLE (T6 as decision threshold)": ("no counterpart in this vocabulary. Restated as: "
                                                            "MATHEMATICALLY_PROVEN that the margin is > 0, and "
                                                            "UNRESOLVED as a decision rule, because no value of "
                                                            "the threshold separates the two outcomes"),
            "O4 NUMERICALLY_SUPPORTED_ONLY": "unchanged (synthetic checks only)",
            "O4 did not use": ["NOT_INDEPENDENTLY_VERIFIED", "UNRESOLVED"],
        },
        "rule": ("the overall label is not used to hide either end: the weakest sub-result is UNRESOLVED — now "
                 "two of them, quantum-seeded growth and pump sufficiency in the overdamped corner — and the "
                 "strongest is MATHEMATICALLY_PROVEN (several sub-results)"),
        "overall": "DERIVED_WITH_APPROXIMATIONS",
    }


def final_answers(lad: dict, gaudit: dict, floquet: dict) -> dict:
    return {
        "Q1_zero_seed_proved": {
            "answer": "YES — MATHEMATICALLY_PROVEN",
            "detail": ("invariance of the set {ψ = ψ̇ = 0} follows from the degree-one homogeneity of the "
                       "ψ-row and the absence of a ψ-independent source; verified twice (pointwise in O4, "
                       "by the Jacobian's block-triangular structure here) at 15+60 points. Scope: the "
                       "classical homogeneous two-field truncation only"),
        },
        "Q2_seeded_growth_bounded": {
            "answer": "YES for the exponent (upper bound); NOT ESTABLISHED in the overdamped corner",
            "detail": ("G = ∫γdt ≤ λ_maxT is proven, with G ≥ %.2f at every classically valid row and a "
                       "shortfall-to-requirement margin of %.2f e-folds at its worst row. Two corrections: "
                       "(i) the requirement reaches %.2f e-folds, not O4's 5; (ii) the bound is attained only "
                       "at Φ = 0, whereas the run starts at 0.99Φ_c, and in the near-overdamped corner the rate "
                       "evaluated at the start is so much smaller that the margin there is %.2f — negative. In "
                       "those rows the pump's sufficiency depends on the Φ(t) trajectory and is UNRESOLVED. "
                       "What is not bounded in any case is the final amplitude (saturation, deepening well)."
                       % (gaudit["G_min"], gaudit["margin_min"], gaudit["needed_max"],
                          gaudit["margin_realistic_min"])),
        },
        "Q3_mathieu_regions_excluded": {
            "answer": "NO — the instability is NOT excluded; the parametric mechanism is",
            "detail": ("a < 0 at %d/%d points and the Floquet exponent is positive everywhere, so the "
                       "instability is maximal, not absent. What the numbers exclude is a *parametric "
                       "enhancement*: the Floquet exponent equals the adiabatic average of the tachyon rate "
                       "to %.1f%% and is never larger than the constant-coefficient rate. O4's phrasing "
                       "('no band structure') was defensible only in that narrow sense and is corrected here"
                       % (floquet["n_points"], floquet["n_points"],
                          100 * floquet["max_floquet_vs_adiabatic_rel"])),
        },
        "Q4_margin_39_correct": {
            "answer": "the number is right, the derivation was not",
            "detail": ("margin = G(λ_maxT) − ln(ψ₀/ψ_floor) = %.2f − %.2f = %.2f at its worst row. O4 justified "
                       "it as 'requirement ≤ 5 e-folds', but the computation on the pre-registered grid gives "
                       "%.2f–%.2f, so the two 39s are unrelated numbers that happen to be close. The margin is "
                       "positive by an order of magnitude regardless — but only for the bound; see Q2"
                       % (gaudit["margin_min_row"]["G_bound_lambda_max"],
                          gaudit["margin_min_row"]["needed_exponent"], gaudit["margin_min"],
                          gaudit["needed_min"], gaudit["needed_max"])),
        },
        "Q5_criteria_same_condition": {
            "answer": "YES — one condition, but the ordering O4 gave for them was reversed",
            "detail": ("R = 1 − 1/Q makes the virial band exactly Q > 10. The w band is NOT a function of Q "
                       "alone: with the code's minimum-subtracted potential, w = (Qy − 1)/(3Qy − 4y + 1) and "
                       "y = ⟨ψ²⟩/ψ_min² is never reported. Inverting the published (Q, w) pair gives y ≈ 6.7, "
                       "for which the w band needs only Q > %.2f — weaker than the virial band, not stronger as "
                       "O4's y → ∞ formula implied. T1 (Q > 2 or Q > 4) is implied by both. Three criteria, one "
                       "condition, one independent statistic, plus one hidden second argument"
                       % w_threshold_Q(6.66) if w_threshold_Q(6.66) else "not applicable"),
        },
        "Q6_p01_still_usable": {
            "answer": ("PARTLY — usable as a regression test; not usable as evidence for H1"),
            "detail": ("its zero-seed primary arm is analytically empty (Q6a), its decision rule has one "
                       "reachable branch, and its three 'independent' criteria are one. It remains usable as "
                       "(i) a defect detector for the seeded control arm, and (ii) a reproduction check of "
                       "the published rows. As a test of 'does the transition pump the waterfall field', it "
                       "cannot produce evidence in either direction. The pre-registration is frozen and is "
                       "not altered here"),
        },
    }


# =============================================================== 8. main

def main() -> int:
    lad = parse_ladders()
    prereg_before = sha256(PREREG)
    prereg_doc = json.loads(PREREG.read_text())
    block = json.dumps(prereg_doc["preregistration"]["thresholds"], sort_keys=True).encode()
    block_hash = hashlib.sha256(block).hexdigest()

    psi_eq = rebuild_psi_equation(lad)
    invariance = zero_seed_invariance(lad)
    linear = linear_stability(lad)
    floquet = mathieu_floquet(lad)
    gaudit = g_audit(lad)
    criteria = criteria_algebra()
    indep = independent_verification(lad, floquet)
    labels = label_table()
    answers = final_answers(lad, gaudit, floquet)

    write("O41_PSI_EQUATION_SCOPE.json", {"schema": "ptum.o41.psi_equation/v1.0",
                                          "git_head_at_generation": head(),
                                          "rebuild": psi_eq, "invariance": invariance})
    write("O41_LINEAR_STABILITY.json", linear)
    write("O41_MATHIEU_FLOQUET.json", floquet)
    write("O41_G_AUDIT.json", gaudit)
    write("O41_CRITERIA_ALGEBRA.json", criteria)
    write("O41_INDEPENDENT_VERIFICATION.json", indep)
    write("O41_LABELS.json", labels)
    write("O41_FINAL_ANSWERS.json", answers)

    # O4's artifacts must be untouched
    o4_manifest = json.loads((O4_PKG / "SHA256_MANIFEST_O4.json").read_text())
    o4_files = {k: (sha256(ROOT / k) == v["sha256"]) for k, v in o4_manifest["files"].items()}

    immutability = {}
    for version, base, manifest, kind in (
        ("v2.1", "validation/v2.1_uv_solver_reconciliation", "SHA256_MANIFEST_v2.1.txt", "text"),
        ("v2.2", "validation/v2.2_uv_divergence_attribution", "SHA256_MANIFEST_v2.2.json", "json"),
        ("v2.3", "validation/v2.3_hadamard_asymptotic_observable", "SHA256_MANIFEST_v2.3.json", "json"),
        ("v2.4", "validation/v2.4_hadamard_taylor_certification", "SHA256_MANIFEST_v2.4.json", "json"),
        ("v2.5", "validation/v2.5_local_quantum_observables", "SHA256_MANIFEST_v2.5.json", "json"),
        ("v2.6", "validation/v2.6_renormalization_stability_audit", "SHA256_MANIFEST_v2.6.json", "json"),
        ("v2.7", "validation/v2.7_master_program_inventory", "SHA256_MANIFEST_v2.7.json", "json"),
        ("v2.7.1", "validation/v2.7.1_inventory_audit", "SHA256_MANIFEST_v2.7.1.json", "json"),
    ):
        immutability[version] = check_manifest(ROOT / base, manifest, kind)
    write("O41_IMMUTABILITY.json", {
        "schema": "ptum.o41.immutability/v1.0", "git_head_at_generation": head(),
        "packages": immutability, "immutable_manifests_ok": all(v["ok"] for v in immutability.values()),
        "o4_package_files_unchanged": all(o4_files.values()),
        "o4_package_files_checked": len(o4_files),
        "o4_mismatches": [k for k, ok in o4_files.items() if not ok],
        "all_ok": all(v["ok"] for v in immutability.values()) and all(o4_files.values()),
        "note": "O4 is now an audited subject too: O4.1 reads it and must not alter it",
    })

    prereg_after = sha256(PREREG)
    write("O41_INVARIANCE.json", {
        "schema": "ptum.o41.invariance/v1.0", "git_head_at_generation": head(),
        "gates": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Stage-5": "CLOSED"},
        "pr_36": "OPEN, not merged", "pr_37": "DRAFT",
        "campaign_started": False, "campaign_rows_integrated": 0, "thresholds_changed": False,
        "preregistration_sha256_before": prereg_before,
        "preregistration_sha256_after": prereg_after,
        "preregistration_unchanged": prereg_before == prereg_after,
        "threshold_block_sha256": block_hash,
        "threshold_block_matches_recorded": block_hash == prereg_doc["threshold_block_sha256"],
        "maturity": {"historical": "87.5 % HOLD delta 0.0", "single_percentage": None},
        "new_physical_result": False,
        "synthetic_integrations_performed": {
            "count": len(floquet["grid_rows"]) + len(floquet["stability_chart"]) + 4,
            "what": "Mathieu monodromy matrices, the (a,q) stability chart, and four synthetic quartic orbits",
            "not_a_campaign": ("no PTUM parameter set was evolved; the only physical-input equations "
                               "integrated are constant-coefficient Mathieu and the synthetic double well"),
        },
    })

    ledger = {
        "schema": "ptum.o41.evidence_ledger/v1.0", "git_head_at_generation": head(),
        "packages": [
            {"package": "validation/v2.7.3_mathieu_floquet_audit",
             "establishes": "O4.1: psi-equation scope, linear stability, Floquet audit, G recomputation, criterion nesting",
             "used_here_for": "this task"},
            {"package": "validation/v2.7.2_analytic_pump_bound",
             "establishes": "O4: pump bound, zero-seed theorem, criterion algebra",
             "used_here_for": "the audited subject; unchanged (verified)"},
            {"package": "validation/v2.7.1_inventory_audit",
             "establishes": "inventory audit + P01 pre-registration v1.0 (frozen)",
             "used_here_for": "grid and thresholds, read-only"},
            {"package": "reports/ptum_work_package_verification_2026-12-10.json",
             "establishes": "published per-row Q, R_vir, w",
             "used_here_for": "reproduction of the identity checks"},
            {"package": "validation/v2.7_master_program_inventory",
             "establishes": "gates, claims, code census",
             "used_here_for": "context only"},
        ],
        "verdicts": {
            "strongest": ("MATHEMATICALLY_PROVEN — zero-seed invariance, ψ-equation reconstruction, the linear "
                          "operator and its eigenvalues, the three-concept separation, criterion nesting, the "
                          "w-convention resolution and the second argument y"),
            "weakest": "UNRESOLVED — quantum-seeded growth; pump sufficiency in the overdamped corner",
            "overall_not_used_to_hide": True,
        },
    }
    write("O41_EVIDENCE_LEDGER.json", ledger)

    files = ["validation/v2.7.3_mathieu_floquet_audit/code/ptum_o41_floquet.py",
             "tests/test_ptum_o41_floquet.py",
             "validation/v2.7.3_mathieu_floquet_audit/RAPOR_O41_MATHIEU_FLOQUET.md",
             "validation/v2.7.3_mathieu_floquet_audit/LINEER_PERTURBASYON_O41.md",
             "validation/v2.7.3_mathieu_floquet_audit/MATHIEU_FLOQUET_O41.md",
             "validation/v2.7.3_mathieu_floquet_audit/G_VE_MARJ_DENETIMI_O41.md",
             "validation/v2.7.3_mathieu_floquet_audit/P01_KRITER_CEBIRI_O41.md",
             "validation/v2.7.3_mathieu_floquet_audit/BAGIMSIZ_DOGRULAMA_O41.md",
             "validation/v2.7.3_mathieu_floquet_audit/TEST_VE_MANIFEST_O41.md"]
    files += [str(p.relative_to(ROOT)) for p in sorted(PKG.glob("O41_*.json"))]
    tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                                 check=False, cwd=ROOT).stdout.split())
    manifest = {"schema": "ptum.o41.manifest/v1.0", "git_head_at_generation": head(), "self_excluded": SELF,
                "preregistration_unchanged": prereg_before == prereg_after,
                "threshold_block_sha256": block_hash,
                "o4_package_unchanged": all(o4_files.values()),
                "files": {}, "missing": []}
    for rel in files:
        p = ROOT / rel
        if not p.exists():
            manifest["missing"].append(rel)
            continue
        manifest["files"][rel] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    manifest["untracked"] = sorted(r for r in manifest["files"] if r not in tracked)
    write(SELF, manifest)

    print(json.dumps({
        "head": head(),
        "prereg_unchanged": prereg_before == prereg_after,
        "block_matches": block_hash == prereg_doc["threshold_block_sha256"],
        "jacobian_all_match": psi_eq["all_match"],
        "block_triangular": psi_eq["block_triangular_at_zero_seed"],
        "zero_seed_all_exact": invariance["all_exact"],
        "floquet_points": floquet["n_points"],
        "floquet_with_monodromy": floquet["n_with_monodromy"],
        "floquet_vs_adiabatic_max_rel": floquet["max_floquet_vs_adiabatic_rel"],
        "all_unstable": floquet["all_unstable"],
        "amplitude_decay_per_period_min": min(r["amplitude_decay_per_period"] for r in floquet["grid_rows"]),
        "G_range": [gaudit["G_min"], gaudit["G_max"]],
        "needed_range": [gaudit["needed_min"], gaudit["needed_max"]],
        "margin_min": gaudit["margin_min"],
        "margin_realistic_min": gaudit["margin_realistic_min"],
        "H_convention_rel_effect": gaudit["H_convention_effect"]["relative"],
        "elliptic_R_dev": indep["pure_quartic_elliptic"]["agreement"]["R"],
        "elliptic_w_dev": indep["pure_quartic_elliptic"]["agreement"]["w"],
        "orbit_max_R_dev": indep["numeric_orbit"]["max_R_abs_error"],
        "orbit_max_w_raw_dev": indep["numeric_orbit"]["max_w_raw_abs_error"],
        "orbit_max_w_shifted_dev": indep["numeric_orbit"]["max_w_shifted_abs_error"],
        "orbit_shift_induced_error_max": indep["numeric_orbit"]["max_shift_induced_error"],
        "published_max_R_dev": indep["published"]["max_R_dev"],
        "immutability_all_ok": all(v["ok"] for v in immutability.values()) and all(o4_files.values()),
        "manifest_missing": manifest["missing"],
    }, indent=1, ensure_ascii=False, default=_json_default))
    return 0 if (prereg_before == prereg_after and all(o4_files.values()
                                                      ) and all(v["ok"] for v in immutability.values())) else 1


def check_manifest(base: Path, name: str, kind: str) -> dict:
    manifest = base / name
    if not manifest.exists():
        return {"manifest": str(manifest.relative_to(ROOT)), "present": False, "ok": False,
                "files": 0, "mismatches": []}
    bad, n = [], 0
    if kind == "text":
        for line in manifest.read_text(errors="ignore").splitlines():
            try:
                digest, path = line.strip().split(None, 1)
            except ValueError:
                continue
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                continue
            target = base / path.strip()
            n += 1
            if not target.exists() or sha256(target) != digest:
                bad.append(path.strip())
    else:
        entries = json.loads(manifest.read_text()).get("files", {})
        pairs = ([(e["path"], e["sha256"]) for e in entries] if isinstance(entries, list)
                 else [(k, v if isinstance(v, str) else v.get("sha256")) for k, v in entries.items()])
        for key, digest in pairs:
            target = base / key if (base / key).exists() else ROOT / key
            n += 1
            if digest is None or not target.exists() or sha256(target) != digest:
                bad.append(key)
    return {"manifest": str(manifest.relative_to(ROOT)), "present": True, "ok": not bad,
            "files": n, "mismatches": bad}


if __name__ == "__main__":
    raise SystemExit(main())
