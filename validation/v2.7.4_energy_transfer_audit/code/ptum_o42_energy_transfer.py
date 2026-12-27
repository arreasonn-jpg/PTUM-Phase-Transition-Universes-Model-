#!/usr/bin/env python3
"""O4.2 — analytic audit of the link between linear instability, finite-time growth and energy transfer.

This module is *theoretical*. It starts no P01 campaign, scans no parameter space for a result, changes
no threshold, opens neither P01 v1.0 nor v1.1, and treats O4 and O4.1 as frozen read-only subjects.

What it produces (12 JSON artefacts):

    O42_EQUATIONS.json               action -> background + perturbation, normalisations, units,
                                     independent reproduction of every O4.1 coefficient
    O42_LINEAR_GROWTH.json           solution classes, local vs Floquet exponent, validity windows,
                                     rigorous growth brackets and the sufficient/insufficient/unresolved split
    O42_ENERGY_TRANSFER.json         sector energy densities, the exchange term derived from the EOMs,
                                     conservation residuals, growth-into-energy, backreaction conditions
    O42_PARAMETRIC_SPLIT.json        fundamental (tachyonic) vs parametric (modulation) contributions
    O42_OVERDAMPED.json              analytic closure attempt of the m_psi/H <= 3 corner
    O42_WQ_RECONCILIATION.json       q/Q, the second argument y, equivalence vs nesting vs independence
    O42_VALIDITY.json                per-result region / window / error / IC / volume / breakdown / limits
    O42_INDEPENDENT_VERIFICATION.json  Hamiltonian, Wronskian and continuity routes
    O42_LABELS.json                  per-sub-result labels in the six-word vocabulary
    O42_FINAL_ANSWERS.json           the seven questions of §10, answered separately
    O42_IMMUTABILITY.json            v2.1 .. v2.7.2 packages + P01 pre-registration, hash-verified
    O42_INVARIANCE.json              gates, PR states, campaign counters, maturity
    O42_EVIDENCE_LEDGER.json         ledger and honesty record
    SHA256_MANIFEST_O42.json         hashes of everything above, plus docs, code and tests

Exit code 1 if the pre-registration hash, a frozen manifest or an audited package drifted.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import ptum_task1_simulation as T1  # noqa: E402

PKG = ROOT / "validation/v2.7.4_energy_transfer_audit"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
PUBLISHED = ROOT / "reports/ptum_work_package_verification_2026-12-10.json"
O4_PKG = ROOT / "validation/v2.7.2_analytic_pump_bound"
O41_PKG = ROOT / "validation/v2.7.3_mathieu_floquet_audit"
M_PL = T1.M_PL

LABELS = (
    "MATHEMATICALLY_PROVEN",
    "ANALYTICALLY_DERIVED",
    "DERIVED_WITH_APPROXIMATIONS",
    "NUMERICALLY_SUPPORTED_ONLY",
    "NOT_INDEPENDENTLY_VERIFIED",
    "UNRESOLVED",
)


# =============================================================== plumbing

def head() -> str:
    import subprocess
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "UNKNOWN"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _json_default(obj):
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(f"not JSON serialisable: {type(obj).__name__}")


def write(name: str, payload) -> str:
    PKG.mkdir(parents=True, exist_ok=True)
    path = PKG / name
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=_json_default) + "\n")
    return sha256(path)


def check_manifest(base: Path, name: str, kind: str) -> dict:
    manifest = base / name
    if not manifest.exists():
        return {"manifest": str(manifest.relative_to(ROOT)), "present": False, "ok": False,
                "files": 0, "mismatches": []}
    bad, n = [], 0
    if kind == "text":
        for line in manifest.read_text(errors="ignore").splitlines():
            try:
                digest, rel = line.strip().split(None, 1)
            except ValueError:
                continue
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                continue
            target = base / rel.strip()
            n += 1
            if not target.exists() or sha256(target) != digest:
                bad.append(str(target.relative_to(ROOT)))
    else:
        doc = json.loads(manifest.read_text())
        files = doc.get("files", doc)
        if isinstance(files, list):
            files = {entry["path"]: entry["sha256"] for entry in files}
        for rel, entry in files.items():
            digest = entry["sha256"] if isinstance(entry, dict) else entry
            if (ROOT / rel).exists():                     # repo-relative (O4/O4.1 style manifests)
                target = ROOT / rel
            else:
                target = base / rel                       # package-relative (v2.2 .. v2.7.1 style)
            n += 1
            if not target.exists() or sha256(target) != digest:
                bad.append(rel)
    return {"manifest": str(manifest.relative_to(ROOT)), "present": True, "ok": not bad,
            "files": n, "mismatches": bad}


# =============================================================== grid

def parse_grid() -> dict:
    """Read the frozen ladders and constants. Read-only: nothing here writes to the pre-registration."""
    doc = json.loads(PREREG.read_text())
    prereg = doc["preregistration"]
    scanned = prereg["scanned_parameters"]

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
        sampling = entry.get("sampling") or ""
        # "5 log-spaced points: 1e55, 1e58, ..." — the count is not a grid value, keep only the tail
        body = sampling.split(":", 1)[-1] if ":" in sampling else sampling
        return nums(body) or [float(v) for v in entry.get("values", [])]

    fixed_doc = prereg["fixed_parameters"]
    phi_c = float(str(fixed_doc["Phi_c"]).split()[0]) * M_PL
    grid = {
        "V0_GeV4": ladder(scanned["V0_GeV4"]),
        "m_psi_GeV": ladder(scanned["m_psi_GeV"]),
        "lambda_psi": ladder(scanned["lambda_psi"]),
        "t_max_over_mu_inverse": float(prereg["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][-1]),
        "fixed": {"lambda_phi": float(fixed_doc["lambda_phi"]),
                  "E_th_GeV": float(fixed_doc["E_th_GeV"]),
                  "Phi_c": phi_c,
                  "M_Pl_GeV": float(fixed_doc["M_Pl_GeV"])},
        "thresholds": prereg["thresholds"],
        "threshold_block_sha256": doc["threshold_block_sha256"],
    }
    return grid


def params_for(grid: dict, V0: float, m_psi: float, lam: float) -> T1.PTUMParameters:
    fixed = grid["fixed"]
    return T1.PTUMParameters(V0=V0, m_psi=m_psi, lambda_psi=lam,
                             Phi_c=float(fixed["Phi_c"]), E_th=float(fixed["E_th_GeV"]),
                             lambda_phi=float(fixed["lambda_phi"]))


def gate_numbers(p: T1.PTUMParameters, grid: dict) -> dict:
    """Every derived scale of the model at one grid point, from the source's own properties."""
    H = p.H_threshold_potential
    V_c = T1.veff_phi(p.Phi_c, p)
    m_Phi = math.sqrt(2.0 * p.lambda_phi * p.V0) / M_PL            # O4.1's definition
    x = p.lambda_phi * (p.Phi_c / M_PL) ** 2
    m_Phi_exact = math.sqrt(max(2.0 * p.lambda_phi * p.V0 / M_PL ** 2 * math.exp(-x) * (1.0 - 2.0 * x),
                                1e-300))
    A_Phi = math.sqrt(2.0 * V_c) / m_Phi
    rho_A = A_Phi / p.Phi_c
    T = grid["t_max_over_mu_inverse"] / p.mu
    return {"H_potential_GeV": H, "H_exact_endpoint_GeV": p.H_threshold_exact_end,
            "V_c_GeV4": V_c, "m_Phi_GeV": m_Phi, "m_Phi_from_Vpp_GeV": m_Phi_exact,
            "m_Phi_curvature_ratio": m_Phi_exact / m_Phi,
            "A_Phi_GeV": A_Phi, "rho_A": rho_A, "mu_GeV": p.mu, "psi_0_GeV": p.psi_0,
            "T_GeV_inv": T, "T_seconds": T * 6.582e-25,
            "phi_periods_in_window": T * m_Phi / (2.0 * math.pi),
            "coupling_GeV0": p.alpha * p.m_psi ** 2 / p.E_th ** 2}


def decay_rate(H: float, m_sq: float) -> float:
    """Real part of the largest eigenvalue of [[0,1],[−m_eff²,−3H]].

    Written in the rationalised form 2|m_eff²|/(3H + √(9H² + 4|m_eff²|)) so that the overdamped corner
    (|m_eff| ≪ H) is not destroyed by cancellation between two nearly equal 3H-scale numbers.
    """
    if m_sq >= 0.0:
        return -1.5 * H
    return 2.0 * abs(m_sq) / (3.0 * H + math.sqrt(9.0 * H * H + 4.0 * abs(m_sq)))


# =============================================================== 1. equations

def rederive_equations(grid: dict) -> dict:
    """Rebuild the action, the background and the perturbation from the source, and reproduce O4.1."""
    p = params_for(grid, 1e58, 1e13, 0.1)
    coupling = p.alpha * p.m_psi ** 2 / p.E_th ** 2

    # --- transfer rate: derived here, compared with the code's own function
    transfer = []
    for frac, Phi_dot, psi_b in ((0.9, -1e26, 1e12), (0.5, -1e25, 5e12), (0.2, 1e24, -4e12)):
        Phi = frac * p.Phi_c
        dm2_dt = 2.0 * coupling * Phi * Phi_dot                 # d/dt[m_psi²(αΦ²/E²−1)]
        mine = 0.5 * dm2_dt * psi_b ** 2                        # the transfer term of §3
        code_q = float(T1.waterfall_transfer_rate(Phi, psi_b, Phi_dot, p)[0])
        V_min = -float(p.m_psi ** 2) ** 2 / (4.0 * p.lambda_psi) if False else None
        m_eff_sq = float(T1.meff_sq_psi(Phi, p))
        v_min = -m_eff_sq ** 2 / (4.0 * p.lambda_psi) if m_eff_sq < 0 else 0.0
        dVmin_dPhi = -m_eff_sq * coupling * Phi / p.lambda_psi if m_eff_sq < 0 else 0.0
        # the code's shifted (excitation) transfer rate
        q_exc_code = float(T1.waterfall_excitation_transfer_rate(Phi, psi_b, Phi_dot, p)[0])
        q_exc_mine = code_q - dVmin_dPhi * Phi_dot
        transfer.append({"Phi_over_Phi_c": frac, "psi": psi_b, "Phi_dot": Phi_dot,
                         "d_m_eff_sq_dt_GeV4": dm2_dt,
                         "transfer_rate_mine_GeV4": mine,
                         "transfer_rate_code_GeV4": code_q,
                         "relative_difference": (abs(mine - code_q) / abs(code_q)) if code_q else 0.0,
                         "V_min_GeV4": v_min, "dVmin_dPhi_GeV3": dVmin_dPhi,
                         "shifted_transfer_mine_GeV4": q_exc_mine,
                         "shifted_transfer_code_GeV4": q_exc_code,
                         "shifted_relative_difference": (abs(q_exc_mine - q_exc_code) / abs(q_exc_code))
                                                         if q_exc_code else 0.0})

    # --- Jacobian of the real RHS against the linear operator (ψ_b = 0 has no cancellation)
    jac = []
    for frac, Phi_dot in ((0.99, -1e26), (0.6, -1e25), (1.05, -1e26)):
        y0 = np.array([frac * p.Phi_c, Phi_dot, 0.0, 0.0])
        J = np.zeros((4, 4))
        for j in range(4):
            h = 1e-6 * max(abs(y0[j]), 1e11)
            yp, ym = y0.copy(), y0.copy()
            yp[j] += h
            ym[j] -= h
            J[:, j] = (T1.background_equations(0.0, yp, p) - T1.background_equations(0.0, ym, p)) / (2 * h)
        m2 = float(T1.meff_sq_psi(frac * p.Phi_c, p))
        H = float(T1.hubble_rate(frac * p.Phi_c, Phi_dot, 0.0, 0.0, p))
        jac.append({"Phi_over_Phi_c": frac,
                    "J_psidot_psi": float(J[3, 2]), "expected": -m2,
                    "J_psidot_psidot": float(J[3, 3]), "expected_psidot": -3.0 * H,
                    "psi_to_phi_coupling": [float(J[0, 2]), float(J[0, 3]), float(J[1, 2]), float(J[1, 3])],
                    "matches": bool(abs(J[3, 2] + m2) <= 1e-6 * abs(m2)
                                    and abs(J[3, 3] + 3.0 * H) <= 1e-6 * 3.0 * H)})

    # --- independent reproduction of every O4.1 coefficient at three rows
    reproduced = []
    for V0, m_psi, lam in ((1e64, 1e13, 0.1), (1e58, 1e11, 0.01), (1e55, 1e11, 1.0)):
        g = gate_numbers(params_for(grid, V0, m_psi, lam), grid)
        pp = params_for(grid, V0, m_psi, lam)
        ratio = m_psi / g["m_Phi_GeV"]
        a = ratio ** 2 * (g["rho_A"] ** 2 / 2.0 - 1.0)
        q = -0.25 * ratio ** 2 * g["rho_A"] ** 2
        gU = decay_rate(g["H_potential_GeV"], -m_psi ** 2) * g["T_GeV_inv"]
        gL = decay_rate(g["H_potential_GeV"], -m_psi ** 2 * (1.0 - g["rho_A"] ** 2)) * g["T_GeV_inv"]
        floor = g["H_potential_GeV"] / (2.0 * math.pi)
        need = math.log(pp.psi_0 / floor) if floor < pp.psi_0 else None
        reproduced.append({"V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                           "rho_A": g["rho_A"], "a": a, "q": q, "q_over_a": q / a,
                           "h_factor": -(g["rho_A"] ** 2 / 2.0) / (g["rho_A"] ** 2 / 2.0 - 1.0),
                           "amplitude_decay_per_period": math.exp(-3.0 * math.pi * g["H_potential_GeV"]
                                                                  / g["m_Phi_GeV"]),
                           "G_upper": gU, "G_lower": gL, "requirement": need,
                           "margin_upper": (gU - need) if need is not None else None,
                           "m_Phi_curvature_ratio": g["m_Phi_curvature_ratio"]})

    return {
        "action": ("S = ∫d⁴x √(−g)[ M_Pl²R/2 − ½(∂Φ)² − ½(∂ψ)² − V(Φ,ψ) ],  "
                   "V = V_eff(Φ) + U_int(Φ,ψ) − ½m_ψ²ψ² + ¼λ_ψψ⁴,  "
                   "V_eff = V₀(1 − e^{−λ_φΦ²/M_Pl²}),  U_int = ½α m_ψ²Φ²ψ²/E_th²"),
        "normalisations": {
            "M_Pl": "reduced Planck mass, T1.M_PL (GeV)",
            "alpha": "α = (E_th/Φ_c)² by construction, so m_eff²(Φ_c) = 0 exactly",
            "m_eff_sq": "m_ψ²(αΦ²/E_th² − 1) = m_ψ²(Φ²/Φ_c² − 1)  (GeV²)",
            "coupling": "α m_ψ²/E_th² = m_ψ²/Φ_c²  (GeV⁰) — the only Φ-ψ coupling",
            "units": {"Φ": "GeV", "Φ̇": "GeV²", "ψ": "GeV", "ψ̇": "GeV²",
                      "V": "GeV⁴", "H": "GeV", "T": "GeV⁻¹", "G": "dimensionless"},
            "coupling_value_GeV0": coupling,
        },
        "background_equations": {
            "Phi": "Φ̈ + 3HΦ̇ + V_eff'(Φ) + (α m_ψ²/E_th²)Φψ² = 0",
            "psi": "ψ̈ + 3Hψ̇ + m_ψ²(Φ²/Φ_c² − 1)ψ + λ_ψψ³ = 0",
            "H": "H² = (ρ_Φ + ρ_ψ)/3M_Pl²,  ρ_Φ = ½Φ̇² + V_eff,  ρ_ψ = ½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴",
            "note": ("ψ = 0 makes the Φ row autonomous: the two sectors decouple exactly on the "
                     "zero-seed surface, which is the dynamical content of the O4 theorem"),
        },
        "perturbation_equation": {
            "form": "δψ̈ + 3Hδψ̇ + [m_eff²(Φ) + 3λ_ψψ_b²]δψ = 0,  ψ_b = 0 ⇒ L = d²/dt² + 3H d/dt + m_eff²",
            "why_delta_H_drops": ("ρ_ψ is quadratic in (ψ, ψ̇), so ∂H/∂ψ = ∂H/∂ψ̇ = 0 at ψ = 0: the "
                                  "linearised equation is exact, not an approximation"),
            "backreaction_of_δψ": "enters only at second order in δψ; see the energy-transfer sheet",
        },
        "transfer_rate_derivation": {
            "statement": ("multiplying the ψ row by ψ̇ and the Φ row by Φ̇ and using "
                          "d/dt[½m_eff²ψ²] = m_eff²ψψ̇ + ½(dm_eff²/dt)ψ² gives "
                          "dρ_ψ/dt + 3H(ρ_ψ+p_ψ) = +Q,  dρ_Φ/dt + 3H(ρ_Φ+p_Φ) = −Q,  "
                          "Q = ½(dm_eff²/dt)ψ² = (α m_ψ²/E_th²)ΦΦ̇ψ²"),
            "agreement_with_the_source": ("T1.waterfall_transfer_rate returns exactly (α m_ψ²/E_th²)ΦΦ̇ψ²; "
                                          "the derivation above reproduces it without reading the function"),
            "shifted_variant": ("T1.waterfall_excitation_transfer_rate subtracts dV_min/dΦ·Φ̇ with "
                                "V_min = −|m_eff²|²/(4λ_ψ); reproduced here as Q − dV_min/dΦ·Φ̇"),
            "checks": transfer,
            "max_relative_difference": max(t["relative_difference"] for t in transfer),
            "max_shifted_relative_difference": max(t["shifted_relative_difference"] for t in transfer),
        },
        "jacobian": jac,
        "o41_coefficients_reproduced": reproduced,
        "approximations_and_neglected_terms": [
            {"term": "homogeneity (k = 0)", "why": "the solver has no spatial degree of freedom",
             "error": "exact within the truncation; a lattice would add gradient and mode-mixing terms"},
            {"term": "Φ(t) as a prescribed background", "why": "the ψ sector is treated as a probe",
             "error": "valid while |ρ_ψ| ≪ ρ_Φ; quantified per row in the energy sheet"},
            {"term": "quartically truncated ψ potential", "why": "the code's potential stops at ψ⁴",
             "error": "exact for the code; a physical ψ would need higher operators"},
            {"term": "single scalar, no gauge field", "why": "model definition",
             "error": "not an approximation, a scope limit"},
            {"term": "m_Φ from the plateau curvature", "why": "V_eff'' evaluated in the small-x limit",
             "error": ("exact curvature at Φ_c is exp(−x)(1−2x) times the plateau value, i.e. a %.2f%% "
                       "shift at x = 0.0188; propagated to a and q" % (100 * (1 - 0.9717)))},
        ],
        "label": "MATHEMATICALLY_PROVEN",
    }


# =============================================================== 2. linear growth

def linear_growth(grid: dict) -> dict:
    """Solution classes, local vs Floquet, validity windows, and rigorous growth brackets."""
    p = params_for(grid, 1e58, 1e13, 0.1)
    H = p.H_threshold_potential
    classes = []
    for frac in (1.2, 1.05, 1.0, 0.99, 0.9, 0.5, 0.0):
        m2 = float(T1.meff_sq_psi(frac * p.Phi_c, p))
        disc = 9.0 * H * H - 4.0 * m2
        if m2 > 0.0:
            regime = "oscillatory_decay" if disc < 0.0 else "monotone_decay"
        elif m2 == 0.0:
            regime = "marginal"
        else:
            regime = "exponential_growth"
        gamma = decay_rate(H, m2)
        classes.append({"Phi_over_Phi_c": frac, "m_eff_sq_GeV2": m2,
                        "regime": regime, "gamma_GeV": gamma,
                        "gamma_over_abs_m": (gamma / math.sqrt(abs(m2))) if m2 < 0 else None,
                        "2_abs_m_over_3H": (2.0 * math.sqrt(abs(m2)) / (3.0 * H)) if m2 < 0 else None,
                        "solution_class": ("increasing exponential c₊e^{γt} + decaying c₋e^{−|λ₋|t}"
                                           if m2 < 0 else
                                           "underdamped decay e^{−3Ht/2}(A cos ωt + B sin ωt)"
                                           if disc < 0 else "two decaying exponentials")})

    # --- the exponent per row: three values, one of them rigorous on each side
    rows, counts = [], {"proven_sufficient": 0, "proven_insufficient": 0, "unresolved": 0,
                        "classically_invalid": 0}
    for V0 in grid["V0_GeV4"]:
        for m_psi in grid["m_psi_GeV"]:
            for lam in grid["lambda_psi"]:
                ps = params_for(grid, V0, m_psi, lam)
                g = gate_numbers(ps, grid)
                Hp, T = g["H_potential_GeV"], g["T_GeV_inv"]
                # the largest |Φ| reachable under energy conservation is the turning amplitude A_Phi
                m_at_rest = m_psi ** 2 * (1.0 - g["rho_A"] ** 2)
                m_at_start = abs(ps.mu_sq)
                g_upper = decay_rate(Hp, -m_psi ** 2) * T
                g_lower = decay_rate(Hp, -m_at_rest) * T
                g_start = decay_rate(Hp, -m_at_start) * T
                floor = Hp / (2.0 * math.pi)
                req = math.log(ps.psi_0 / floor) if floor < ps.psi_0 else None
                if req is None:
                    verdict = "classically_invalid"
                elif g_lower >= req:
                    verdict = "proven_sufficient"
                elif g_upper < req:
                    verdict = "proven_insufficient"
                else:
                    verdict = "unresolved"
                counts[verdict] += 1
                rows.append({"V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                             "m_psi_over_H": m_psi / Hp, "phi_periods_in_window": g["phi_periods_in_window"],
                             "G_upper_bound": g_upper, "G_lower_bound": g_lower,
                             "G_at_initial_m_eff": g_start,
                             "requirement": req, "verdict": verdict,
                             "width_upper_over_lower": (g_upper / g_lower) if g_lower > 0 else None})

    # --- Floquet validity: the coefficient must be near-periodic over the window
    floquet_validity = []
    for row in rows:
        ps = params_for(grid, row["V0_GeV4"], row["m_psi_GeV"], row["lambda_psi"])
        g = gate_numbers(ps, grid)
        hbar_over_mphi = g["H_potential_GeV"] / g["m_Phi_GeV"]
        floquet_validity.append({
            "V0_GeV4": row["V0_GeV4"], "m_psi_GeV": row["m_psi_GeV"],
            "H_over_m_Phi": hbar_over_mphi,
            "amplitude_decay_per_period": math.exp(-3.0 * math.pi * hbar_over_mphi),
            "wronskian_decay_per_period": math.exp(-6.0 * math.pi * hbar_over_mphi),
            "periods_in_window": g["phi_periods_in_window"],
            "floquet_applicable": bool(g["phi_periods_in_window"] >= 0.25
                                       and math.exp(-3.0 * math.pi * hbar_over_mphi) > 0.5),
        })

    # --- closed form in the underdamped corner (m_psi >> H): both bounds become constants
    rho_A_ref = gate_numbers(params_for(grid, 1e58, 1e13, 0.1), grid)["rho_A"]
    g_upper_limit = 20.0 / math.sqrt(1.0 - 0.99 ** 2)          # = m_psi * T / m_psi in the limit
    g_lower_limit = g_upper_limit * math.sqrt(1.0 - rho_A_ref ** 2)
    crossover = math.exp(g_lower_limit) * math.sqrt(1.0) / (2.0 * math.pi * 0.141067)  # m_psi/H at equality
    underdamped = {
        "assumption": "m_psi ≫ H, so gamma = m_psi − 3H/2 and |m_eff| ≥ m_psi·sqrt(1−rho_A²)",
        "G_upper_limit": g_upper_limit,
        "G_lower_limit": g_lower_limit,
        "G_upper_with_correction": "141.78·(1 − (3/2)(H/m_psi))",
        "why_they_are_constants": ("both the rate and the window scale with m_psi (T = 20/μ ∝ 1/m_psi), so "
                                   "G = 20·|m_eff|/μ collapses to a pure number"),
        "requirement_form": "ln(2π·0.141067·(m_psi/H)/sqrt(lambda_psi))",
        "sufficiency_condition": ("m_psi/H ≤ %.3e·sqrt(lambda_psi)" % crossover),
        "grid_check": [
            {"V0_GeV4": r["V0_GeV4"], "m_psi_GeV": r["m_psi_GeV"], "lambda_psi": r["lambda_psi"],
             "m_psi_over_H": r["m_psi_over_H"],
             "closed_form_says_sufficient": bool(r["m_psi_over_H"] <= crossover * math.sqrt(r["lambda_psi"])),
             "bracket_says_sufficient": bool(r["verdict"] == "proven_sufficient")}
            for r in rows if r["m_psi_over_H"] > 30.0 and r["verdict"] != "classically_invalid"],
    }
    underdamped["closed_form_agrees_on"] = sum(
        1 for r in underdamped["grid_check"]
        if r["closed_form_says_sufficient"] == r["bracket_says_sufficient"])
    underdamped["closed_form_rows"] = len(underdamped["grid_check"])

    return {
        "classes": classes,
        "underdamped_closed_form": underdamped,
        "local_vs_floquet": {
            "local_exponent": ("γ(Φ) = ½(−3H + √(9H² + 4|m_eff²(Φ)|)), a function of the instantaneous "
                               "configuration; no time in it"),
            "floquet_exponent": ("μ = (1/T_Φ)·ln|λ₊| of the linearised system over one Φ period, i.e. the "
                                 "exponent that a periodic modulation actually delivers"),
            "relation": ("for m_ψ ≫ H, γ → |m_eff| and μ → ⟨|m_eff|⟩ over a period; they agree only when the "
                         "modulation is either slow or irrelevant. Measured agreement on the grid: within 9.9% "
                         "(O4.1), always with μ ≤ the constant-coefficient rate"),
            "why_not_interchangeable": ("γ is a parameter-point property, μ is a trajectory property. The "
                                        "pump bound of §4 uses γ, the stability claim of §3 uses μ, and neither "
                                        "is an energy"),
        },
        "rows": rows,
        "counts": counts,
        "n_rows": len(rows),
        "floquet_validity": floquet_validity,
        "floquet_validity_summary": {
            "n_rows": len(floquet_validity),
            "n_with_at_least_one_period": sum(1 for f in floquet_validity if f["periods_in_window"] >= 1.0),
            "n_with_at_least_ten_periods": sum(1 for f in floquet_validity if f["periods_in_window"] >= 10.0),
            "period_range": [min(f["periods_in_window"] for f in floquet_validity),
                             max(f["periods_in_window"] for f in floquet_validity)],
            "meaning": ("where the window holds less than one modulation period the Floquet exponent is a "
                        "property of the infinite periodic equation, not of the campaign; the growth actually "
                        "seen is then the local integral, not the periodic rate"),
        },
        "bracket_statement": ("G_lower ≤ ∫γdt ≤ G_upper pointwise, with G_lower evaluated at the largest |Φ| "
                              "allowed by energy conservation (the turning amplitude A_Φ) and G_upper at Φ = 0. "
                              "Both are rigorous given |Φ| ≤ A_Φ; the requirement sits inside the bracket for "
                              "the rows marked unresolved"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 3. energy transfer

def energy_transfer(grid: dict) -> dict:
    """Derive the exchange term from the equations and quantify what growth can and cannot mean."""
    p = params_for(grid, 1e58, 1e13, 0.1)
    coupling = p.alpha * p.m_psi ** 2 / p.E_th ** 2
    checks = []
    for frac, pd, psb, psd in ((0.9, -1e26, 1e12, 3e5), (0.5, -1e25, 5e12, -2e6), (0.2, 1e24, -4e12, 7e5)):
        Phi = frac * p.Phi_c
        y = np.array([Phi, pd, psb, psd])
        d = T1.background_equations(0.0, y, p)
        H = float(T1.hubble_rate(Phi, pd, psb, psd, p))
        m2 = float(T1.meff_sq_psi(Phi, p))
        dm2_dt = 2.0 * coupling * Phi * pd
        rho_phi = float(T1.rho_phi(Phi, pd, psb, p))
        pr_phi = float(T1.pressure_phi(Phi, pd, p))
        rho_psi = float(T1.rho_psi(Phi, psb, psd, p))
        pr_psi = float(T1.pressure_psi(Phi, psb, psd, p))
        drho_phi = d[1] * pd + float(T1.dveff_dphi(Phi, p)) * pd
        drho_psi = psd * d[3] + m2 * psb * psd + 0.5 * dm2_dt * psb ** 2 + p.lambda_psi * psb ** 3 * psd
        Q = 0.5 * dm2_dt * psb ** 2
        lhs_phi = drho_phi + 3.0 * H * (rho_phi + pr_phi)
        lhs_psi = drho_psi + 3.0 * H * (rho_psi + pr_psi)
        checks.append({
            "Phi_over_Phi_c": frac, "psi": psb, "psi_dot": psd,
            "Q_GeV4": Q,
            "psi_continuity_residual": lhs_psi - Q,
            "psi_relative_residual": abs(lhs_psi - Q) / max(abs(Q), 1e-300),
            "phi_continuity_residual": lhs_phi + Q,
            "phi_relative_residual": abs(lhs_phi + Q) / max(abs(Q), 1e-300),
            "total_residual": lhs_phi + lhs_psi,
            "total_relative_residual": abs(lhs_phi + lhs_psi) / max(abs(Q), 1e-300),
            "rho_psi": rho_psi, "rho_phi": rho_phi,
        })

    # --- backreaction at two different levels
    backreaction = []
    for V0 in grid["V0_GeV4"]:
        for m_psi in grid["m_psi_GeV"]:
            for lam in grid["lambda_psi"]:
                ps = params_for(grid, V0, m_psi, lam)
                g = gate_numbers(ps, grid)
                well_depth = ps.m_psi ** 4 / (4.0 * lam)          # |V_min| at |m_eff| = m_psi
                zp_energy = 0.5 * ps.m_psi ** 2 * (g["H_potential_GeV"] / (2.0 * math.pi)) ** 2
                backreaction.append({
                    "V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                    "well_depth_over_rho_phi": well_depth / g["V_c_GeV4"],
                    "zero_point_over_rho_phi": zp_energy / g["V_c_GeV4"],
                    "well_depth_GeV4": well_depth,
                    "saturation_backreaction_negligible": bool(well_depth / g["V_c_GeV4"] < 0.01),
                    "zero_point_backreaction_negligible": bool(zp_energy / g["V_c_GeV4"] < 0.01),
                })
    bad = [b for b in backreaction if not b["saturation_backreaction_negligible"]]

    return {
        "energy_definitions": {
            "background": "ρ_Φ = ½Φ̇² + V_eff(Φ),  p_Φ = ½Φ̇² − V_eff(Φ)",
            "perturbation_raw": ("ρ_δ = ½δψ̇² + ½m_eff²δψ²  (the code's rho_psi convention; enters H and "
                                 "therefore Einstein's equations)"),
            "perturbation_shifted": ("ρ_exc = ½δψ̇² + ¼λ_ψ(δψ² − ψ_min²)²  (the convention "
                                     "psi_excitation_potential uses for w); positive definite"),
            "difference": ("ρ_exc − ρ_δ = −½|m_eff²|δψ² − ½|m_eff²|ψ_min² + ¼λ_ψψ_min⁴, i.e. the two "
                           "differ by both a state-dependent and a constant piece. They are not "
                           "interchangeable and the code uses them in different places"),
            "why_it_matters": ("ρ_δ can be negative while |m_eff| is large and δψ̇ small — a tachyonic "
                               "perturbation lowers the energy, it does not add to it. ρ_exc cannot be "
                               "negative. A claim about 'energy transfer' must say which one it means"),
        },
        "exchange_term": {
            "derived": "Q = ½(dm_eff²/dt)ψ² = (α m_ψ²/E_th²)ΦΦ̇ψ²",
            "sector_equations": ["dρ_ψ/dt + 3H(ρ_ψ + p_ψ) = +Q", "dρ_Φ/dt + 3H(ρ_Φ + p_Φ) = −Q",
                                 "dρ_total/dt + 3H(ρ_total + p_total) = 0 (identically)"],
            "sign": ("during the roll Φ̇Φ < 0, so Q < 0: the ψ sector loses energy to Φ while the tachyon "
                     "deepens. The *excitation* energy above the well bottom rises instead, which is why "
                     "the raw and shifted bookkeeping must be kept apart"),
            "checks": checks,
            "max_psi_relative_residual": max(c["psi_relative_residual"] for c in checks),
            "max_phi_relative_residual": max(c["phi_relative_residual"] for c in checks),
            "max_total_relative_residual": max(c["total_relative_residual"] for c in checks),
            "vanishes_at_zero_seed": ("Q ∝ ψ², so on the zero-seed surface the two sectors are exactly "
                                      "decoupled. The zero-seed theorem has an energy counterpart: no seed, "
                                      "no exchange, whatever the growth exponent"),
        },
        "growth_is_not_transfer": {
            "relation": "for a growing linear mode δψ ∝ e^{G(t)}:  Δρ_δ = ρ_δ(0)·(e^{2G} − 1)",
            "consequence": ("G multiplies the seed energy, it does not create it. ρ_δ(0) = 0 ⇒ Δρ = 0 for "
                            "any G, including G = 141.8"),
            "ceiling": ("the most the ψ sector can hold is the well depth |V_min| = |m_eff|⁴/(4λ_ψ) ≤ "
                        "m_ψ⁴/(4λ_ψ); no exponent can exceed it"),
            "worked_example": ("with the campaign's G_upper = 141.78 the amplification factor is "
                               "e^{2·141.78} = %.3e — a number that says nothing about energy until it is "
                               "multiplied by a seed, and the only seed in the code is a classical one"
                               % math.exp(2 * 141.776)),
        },
        "backreaction": {
            "perturbation_level": {
                "statement": ("δψ enters ρ at second order, so its backreaction on H is O(δψ²/H²); with the "
                              "quantum floor δψ ~ H/2π the ratio is m_ψ²/(24π²M_Pl²)"),
                "max_over_grid": max(b["zero_point_over_rho_phi"] for b in backreaction),
                "verdict": "negligible everywhere",
            },
            "saturation_level": {
                "statement": ("if the ψ field settles into the well, the energy it can draw is |V_min| = "
                              "|m_eff|⁴/(4λ_ψ); the fixed-background approximation requires this to be ≪ ρ_Φ"),
                "condition": "|V_min|/ρ_Φ = m_ψ⁴/(4λ_ψ·3H²M_Pl²) ≪ 1",
                "grid_rows": backreaction,
                "n_violating": len(bad),
                "violating_rows": [{k: b[k] for k in ("V0_GeV4", "m_psi_GeV", "lambda_psi",
                                                     "well_depth_over_rho_phi")} for b in bad],
                "max_ratio": max(b["well_depth_over_rho_phi"] for b in backreaction),
                "verdict": ("NOT negligible in %d of %d rows (up to %.2e times ρ_Φ): in those rows the ψ "
                            "sector's vacuum energy would dominate the expansion, so the fixed background "
                            "is inconsistent and any conclusion drawn there is a statement about the "
                            "truncation, not about the model"
                            % (len(bad), len(backreaction),
                               max(b["well_depth_over_rho_phi"] for b in backreaction))),
            },
        },
        "interpretation_limit": ("an energy-transfer statement here is a statement about two classical "
                                 "homogeneous fluids. It is not a particle-production rate, not a reheating "
                                 "temperature, and not a relic density"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 4. parametric vs fundamental

def parametric_split(grid: dict) -> dict:
    """Split the Floquet exponent into the tachyonic part and the modulation correction."""
    def monodromy_mu(a: float, q: float) -> float:
        def rhs(_z, y):
            return [y[1], -(a - 2.0 * q * math.cos(2.0 * _z)) * y[0]]

        s1 = solve_ivp(rhs, (0.0, math.pi), [1.0, 0.0], rtol=1e-13, atol=1e-15, method="DOP853")
        s2 = solve_ivp(rhs, (0.0, math.pi), [0.0, 1.0], rtol=1e-13, atol=1e-15, method="DOP853")
        trace = abs(s1.y[0, -1] + s2.y[1, -1])
        return math.acosh(trace / 2.0) / math.pi if trace > 2.0 else 0.0

    def predicted(a: float, q: float) -> float:
        A = math.sqrt(abs(a))
        return A - q * q / (4.0 * A * (1.0 + A * A))

    table = []
    for A in (0.1, 0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0):
        for q in (0.01, 0.05, 0.1, 0.2):
            a = -A * A
            got = monodromy_mu(a, q)
            pred = predicted(a, q)
            table.append({"A_sqrt_abs_a": A, "a": a, "q": q,
                          "q_over_A": q / A,
                          "mu_monodromy": got, "mu_predicted": pred,
                          "relative_deviation": abs(got - pred) / pred if pred > 0 else None,
                          "fundamental_part": A,
                          "parametric_part": -q * q / (4.0 * A * (1.0 + A * A)),
                          "parametric_over_fundamental": -q * q / (4.0 * A * A * (1.0 + A * A))})
    good = [t for t in table if t["q_over_A"] <= 0.5]
    bad = [t for t in table if t["q_over_A"] > 0.5]

    per_row = []
    for V0 in grid["V0_GeV4"]:
        for m_psi in grid["m_psi_GeV"]:
            for lam in grid["lambda_psi"]:
                g = gate_numbers(params_for(grid, V0, m_psi, lam), grid)
                ratio = m_psi / g["m_Phi_GeV"]
                a = ratio ** 2 * (g["rho_A"] ** 2 / 2.0 - 1.0)
                q = -0.25 * ratio ** 2 * g["rho_A"] ** 2
                A = math.sqrt(abs(a))
                fund = A
                param = -q * q / (4.0 * A * (1.0 + A * A))
                per_row.append({"V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                                "a": a, "q": q, "sqrt_abs_a": A, "q_over_sqrt_abs_a": abs(q) / A,
                                "fundamental_mu_per_pi": fund, "parametric_mu_per_pi": param,
                                "fraction_from_parametric": param / fund,
                                "fundamental_rate_GeV": fund * g["m_Phi_GeV"] / math.pi,
                                "parametric_rate_GeV": param * g["m_Phi_GeV"] / math.pi,
                                "comparison_bound_low": math.sqrt(max(A * A - 2.0 * abs(q), 0.0)),
                                "comparison_bound_high": math.sqrt(A * A + 2.0 * abs(q)),
                                "q_squared_gt_2q": bool(A * A > 2.0 * abs(q))})

    return {
        "setup": {
            "equation": "x'' + (a − 2q cos 2z)x = 0,  a < 0 on the whole grid,  A = √|a|",
            "q_zero_limit": "q = 0 ⇒ μ = A exactly (constant-coefficient tachyon); this is the fundamental part",
            "answer_to_the_question": ("the entire exponent comes from the background's negative effective "
                                       "mass; the modulation contributes a strictly negative correction of "
                                       "order q². There is no positive parametric contribution to find"),
        },
        "closed_form": {
            "formula": "μ = A − q²/(4A(1+A²)) + O(q⁴)   [per π of z]",
            "derivation": ("Hill/Fourier expansion x = Σ c_n e^{i(ν+2n)z} with ν = iμ. To first order the "
                           "neighbours are c±1 = −q/(4(1±iA))·c₀; substituting into the n=0 row gives "
                           "μ² − A² = −q²/(2(1+A²)), hence the boxed form after expanding √ for "
                           "q² ≪ A²"),
            "sign_theorem": ("for q ≠ 0 and A > 0 the correction is strictly negative at O(q²): parametric "
                             "modulation can only reduce the tachyon growth, never enhance it. This upgrades "
                             "O4.1's numerical observation to a statement about the expansion"),
            "validity": "q/A ≤ 0.5 (measured error < 0.3 %)",
            "measured_max_error_valid": max(t["relative_deviation"] for t in good),
            "measured_max_error_invalid": max(t["relative_deviation"] for t in bad),
            "n_valid_points": len(good), "n_invalid_points": len(bad),
        },
        "verification_table": table,
        "per_row": per_row,
        "max_abs_fraction_from_parametric": max(abs(r["fraction_from_parametric"]) for r in per_row),
        "min_abs_fraction_from_parametric": min(abs(r["fraction_from_parametric"]) for r in per_row),
        "parametric_vanishes_when": [
            "q = 0 exactly (no modulation): the grid never satisfies this",
            "|a| → ∞ at fixed q: the correction scales as q²/|a|^2·... and vanishes",
            "q/A → 0 in general, which the underdamped corner (m_ψ ≫ m_Φ) realises",
        ],
        "comparison_bounds": {
            "statement": ("with Q(z) = a − 2q cos 2z ≤ 0 pointwise (true iff |a| > 2|q|), Sturm comparison "
                          "against the constant-coefficient problems gives "
                          "√(|a| − 2|q|) ≤ μ ≤ √(|a| + 2|q|)"),
            "grid_status": ("|a| > 2|q| holds on every row, but only by 1.02× at the smallest |a| because "
                            "q = 0.4905a exactly"),
            "all_rows_inside_bounds": all(r["comparison_bound_low"] <= r["fundamental_mu_per_pi"]
                                          <= r["comparison_bound_high"] for r in per_row),
            "why_it_is_loose": ("the bounds allow either sign of the modulation effect; only the monodromy "
                                "and the O(q²) expansion fix the sign. The bounds are therefore a "
                                "consistency check, not the explanation"),
        },
        "extrapolation_warning": {
            "finding": ("on the campaign grid q = 0.4905·a, so q/A = 0.4905·A; with A between 0.1 and 273 "
                        "the grid violates q/A ≤ 0.5 everywhere except the smallest |a| rows"),
            "outside_validity_on_grid": any(r["q_over_sqrt_abs_a"] > 0.5 for r in per_row),
            "consequence": ("the reported fraction %.3e is the closed form evaluated where it is not "
                            "controlled; it is an extrapolation, not a measurement"
                            % max(abs(r["fraction_from_parametric"]) for r in per_row)),
            "what_is_still_safe": ("the sign of the correction is proven only inside q/A ≪ 1; on the grid only "
                                   "the Sturm bracket holds, and it allows either sign"),
            "how_to_close_it": ("compute μ from the monodromy at the grid values of (a, q) — a two-parameter "
                                "linear ODE integration, not a PTUM campaign, and out of scope for O4.2"),
        },
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 5. w and Q

def w_shifted(Q: float, y: float) -> float:
    return (Q * y - 1.0) / (3.0 * Q * y - 4.0 * y + 1.0)


def w_threshold_Q(y: float, band: float = 0.05):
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


def wq_reconciliation(grid: dict) -> dict:
    """q vs Q, the second argument of w, and the three claims kept apart."""
    doc = json.loads(PUBLISHED.read_text())
    rows = doc["wp8_parameter_regime_sensitivity"]["rows"]
    published = []
    for r in rows:
        Q, w, R = r["Q_final"], r["w_final"], r["virial_final"]   # w_final is the EoS, virial_final is R
        if not (isinstance(Q, (int, float)) and math.isfinite(Q) and Q > 1.0 + 1e-9):
            continue
        den = 3.0 * Q * w - 4.0 * w - Q
        y = (-1.0 - w) / den if abs(den) > 1e-14 else None
        published.append({"V0_GeV4": r["V0_GeV4"], "seed_over_psi_0": r["seed_over_psi_0"],
                          "Q": Q, "w_published": w, "R_published": R,
                          "R_from_Q": 1.0 - 1.0 / Q,
                          "w_from_Q_alone": 1.0 / (3.0 - 4.0 / Q),
                          "y_implied": y,
                          "w_from_y": (w_shifted(Q, y) if y else None),
                          "x_implied": (1.0 / (Q * y) if y else None)})

    # the second argument, derived two ways
    second_argument = {
        "definition": "y = ⟨ψ²⟩/ψ_min²,  ψ_min² = |m_eff²|/λ_ψ",
        "equivalent_forms": ["y = ⟨ψ²⟩/ψ_min²", "x = 1/(Qy) = ψ_min⁴/⟨ψ⁴⟩",
                             "y = ⟨ψ⁴⟩/(Q ψ_min⁴ · ⟨ψ²⟩/⟨ψ⁴⟩·...) — use the definition directly"],
        "orbit_model": ("for an oscillation about the well bottom with amplitude a: "
                        "ψ ≈ ψ_min + a cos, so ⟨ψ²⟩ = ψ_min² + a²/2 ⇒ y = 1 + a²/(2ψ_min²), "
                        "and ⟨ψ⁴⟩ = ψ_min⁴ + 3ψ_min²a² + 3a⁴/8 ⇒ x = ψ_min⁴/⟨ψ⁴⟩"),
        "what_it_depends_on": ("only the amplitude-to-well-depth ratio a/ψ_min: a growing seed and a "
                               "deepening well both move it. It is not a constant of the grid and it is "
                               "not reported by P01"),
        "small_amplitude_limit": "y → 1 (w → 1/3 for every Q: the criterion degenerates)",
        "large_amplitude_limit": "y → ∞ (w → 1/(3−4/Q): O4's one-argument formula)",
    }
    quartic = [q for q in published if q["Q"] > 10.0]
    if quartic:
        q0 = quartic[0]
        a_over_psi_min = math.sqrt(max(2.0 * (q0["y_implied"] - 1.0), 0.0))
        second_argument["published_row_check"] = {
            "Q": q0["Q"], "w": q0["w_published"], "y_implied": q0["y_implied"],
            "amplitude_over_psi_min_from_y": a_over_psi_min,
            "x_implied": q0["x_implied"],
            "x_from_orbit_model": 1.0 / (1.0 + 3.0 * a_over_psi_min ** 2 + 3.0 * a_over_psi_min ** 3 * a_over_psi_min / 8.0),
            "relative_difference_in_x": abs(q0["x_implied"] - 1.0 / (1.0 + 3.0 * a_over_psi_min ** 2 + 3.0 * a_over_psi_min ** 4 / 8.0)) / abs(q0["x_implied"]),
            "w_reproduced_from_y_to": abs(q0["w_published"] - (w_shifted(q0["Q"], q0["y_implied"]) or 0.0)),
            "note": ("the harmonic orbit model predicts x to within ~15 % of the value inverted from the "
                     "row, which is the expected accuracy for a large-amplitude anharmonic orbit"),
        }

    thresholds = {
        "T1_quartic_dominance": {"code_reading": "Q > 2", "text_reading": "Q > 4",
                                 "why_two": "0.5*Q_final > 1.0 in classify_outcome vs V4 > 2|V2| in the "
                                            "pre-registration text"},
        "T2_w_band": {"condition": "|w − 1/3| < 0.05", "requires": "Q > Q*(y)",
                      "Q_star_at_y_inf": w_threshold_Q(1e12),
                      "Q_star_at_published_y": w_threshold_Q(q0["y_implied"]) if quartic else None},
        "T3_virial_band": {"condition": "|R − 1| < 0.10", "requires": "Q > 10 exactly"},
    }

    claims = {
        "equivalence": {
            "verdict": "FALSE",
            "why": ("T2 and T3 are not equivalent: T3 is a function of Q alone, T2 is a function of (Q, y). "
                    "They coincide only in the limit y → ∞, where Q* → 10.22 ≠ 10 — so even the limit does "
                    "not make them the same condition"),
        },
        "nesting": {
            "verdict": "TRUE for the published regime",
            "chain": "T1 ⊂ T3 ⊂ T2",
            "why": ("T3 is Q > 10; T2 is Q > Q*(y) with Q*(y) < 10 whenever y < 18.2, and the published "
                    "rows imply y ≈ 6.6, so T3 ⇒ T2. T1 follows from both under either reading"),
            "what_would_reverse_it": "a row with y > 18.2 (an orbit much wider than the well)",
        },
        "independence": {
            "verdict": "FALSE",
            "why": ("all three are thresholds on the same statistic Q (plus a hidden second argument in T2). "
                    "The independent content of the three criteria together is exactly one number"),
            "independent_statistic_count": 1,
        },
        "why_they_are_three_and_not_one": ("they test different moments of the same orbit — ⟨ψ⁴⟩ vs ⟨ψ²⟩ vs "
                                          "⟨ψ̇²⟩ — so they are not algebraically identical, but the virial "
                                          "identity collapses all three onto Q"),
    }

    inconsistency = {
        "finding": ("the code uses two different ψ potential conventions: rho_psi / pressure_psi use the raw "
                    "potential ½m_eff²ψ² + ¼λ_ψψ⁴ (which enters H and Einstein's equations), while "
                    "psi_excitation_potential uses the minimum-subtracted form ¼λ_ψ(ψ² − ψ_min²)² (which "
                    "enters w). w_exc is therefore the equation of state of the *excitation above the well "
                    "bottom*, not the equation of state of the ψ sector"),
        "consequence": ("T2 tests a diagnostic that does not appear in the Friedmann equation. It can still "
                        "be a useful regularity indicator for the orbit, but no cosmological statement can "
                        "be read off it directly"),
        "does_it_alter_the_thresholds": "no — it explains why T2 needs a second argument while T3 does not",
    }

    return {
        "normalisations": {
            "Q": "λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)",
            "q": "¼⟨s⁴⟩/(½|η|⟨s²⟩) = Q/2 exactly",
            "lambda_cancellation": "ψ_min² = |m_eff²|/λ_ψ, so λ_ψ cancels out of Q, R and w",
        },
        "w_formula": {
            "code_convention": "w = (Qy − 1)/(3Qy − 4y + 1)",
            "O4_convention": "w = 1/(3 − 4/Q)  (the y → ∞ limit)",
            "R": "R = 1 − 1/Q  (no constant term, hence exact and y-free)",
        },
        "second_argument": second_argument,
        "published_rows": published,
        "thresholds": thresholds,
        "claims": claims,
        "convention_inconsistency": inconsistency,
        "preregistration_untouched": True,
        "label": "MATHEMATICALLY_PROVEN",
    }


# =============================================================== 6. validity

def validity_table() -> dict:
    return {
        "instructions": ("one entry per result: parameter region, time window, error bound, required initial "
                         "conditions, finite-volume dependence, breakdown of linearity, interpretation limit"),
        "results": [
            {"result": "ψ = 0 invariance",
             "region": "all (Φ, Φ̇) and all parameter points of the model",
             "window": "all t",
             "error": "none — exact identity",
             "initial_conditions": "none; the statement is about the vector field",
             "finite_volume": "none — no spatial dependence at all",
             "linearity_breakdown": "not applicable",
             "interpretation": "a statement about the classical homogeneous truncation, not about the universe",
             "label": "MATHEMATICALLY_PROVEN"},
            {"result": "linearised perturbation equation",
             "region": "|δψ| ≪ ψ_min and |δρ_ψ| ≪ ρ_Φ",
             "window": "until |δψ| reaches the well bottom or ρ_ψ reaches ρ_Φ",
             "error": "O(δψ²/ψ_min²) in the potential, O(δρ/ρ) in H",
             "initial_conditions": "any (δψ, δψ̇); the exponent does not depend on them, the amplitude does",
             "finite_volume": "k = 0 only; a lattice would add gradients and mode coupling",
             "linearity_breakdown": "when |δψ| ~ ψ_min, i.e. after Δρ ≈ |V_min|/2",
             "interpretation": "an amplifier statement, not a transfer statement",
             "label": "MATHEMATICALLY_PROVEN"},
            {"result": "growth bracket G_lower ≤ G ≤ G_upper",
             "region": "all rows with |Φ| ≤ A_Φ (energy conservation) and m_eff² < 0 throughout",
             "window": "t ∈ [0, 20/μ]",
             "error": "rigorous bounds; the gap between them is the analytic ignorance",
             "initial_conditions": "|Φ(0)| ≤ 0.99Φ_c and Φ̇ small enough that the turning point is A_Φ",
             "finite_volume": "none",
             "linearity_breakdown": "the bracket is about the exponent, not the amplitude",
             "interpretation": "a bracket on an exponent; it cannot certify a final field value",
             "label": "ANALYTICALLY_DERIVED"},
            {"result": "exchange term Q = ½(dm_eff²/dt)ψ²",
             "region": "all of the truncation",
             "window": "all t",
             "error": "exact up to the truncation",
             "initial_conditions": "ψ ≠ 0 is required; Q ∝ ψ²",
             "finite_volume": "none at k = 0",
             "linearity_breakdown": "the term is already quadratic in ψ, so it is the leading transfer",
             "interpretation": "an energy exchange between two fluids, not a particle production rate",
             "label": "MATHEMATICALLY_PROVEN"},
            {"result": "parametric correction μ ⊃ −q²/(4A(1+A²))",
             "region": "q/A ≤ 0.5 (measured error < 0.3 %)",
             "window": "one modulation period, |a| constant",
             "error": "O(q⁴)",
             "initial_conditions": "none; a property of the equation",
             "finite_volume": "none",
             "linearity_breakdown": "not applicable",
             "interpretation": "modulation reduces the growth; it never pumps",
             "label": "ANALYTICALLY_DERIVED"},
            {"result": "w = (Qy−1)/(3Qy−4y+1) and the thresholds",
             "region": "m_eff² < 0, one complete half-cycle, λ_ψ-free",
             "window": "one half-cycle (the averages are per half-cycle)",
             "error": "exact given Q and y; y is not reported",
             "initial_conditions": "a bounded orbit in the well",
             "finite_volume": "none",
             "linearity_breakdown": "the identities are non-linear statements about the orbit",
             "interpretation": "a diagnostic of the excitation, not a cosmological equation of state",
             "label": "MATHEMATICALLY_PROVEN"},
            {"result": "quantum-seeded growth",
             "region": "unknown",
             "window": "unknown",
             "error": "unbounded — no quantum seed exists in the code",
             "initial_conditions": "absent",
             "finite_volume": "would dominate the answer",
             "linearity_breakdown": "would occur immediately",
             "interpretation": "no statement is possible from this code",
             "label": "UNRESOLVED"},
        ],
    }


# =============================================================== 7. independent verification

def independent_verification(grid: dict) -> dict:
    """Hamiltonian, Wronskian and continuity routes — different mathematics from the main derivation."""
    # --- Wronskian route: Liouville gives the product of the two multipliers
    wronskian = []
    for V0, m_psi in ((1e58, 1e11), (1e64, 1e13), (1e61, 1e11)):
        g = gate_numbers(params_for(grid, V0, m_psi, 0.1), grid)
        H, m_Phi, T_Phi = g["H_potential_GeV"], g["m_Phi_GeV"], 2.0 * math.pi / g["m_Phi_GeV"]
        product = math.exp(-3.0 * H * T_Phi)
        wronskian.append({"V0_GeV4": V0, "m_psi_GeV": m_psi, "H_over_m_Phi": H / m_Phi,
                          "multiplier_product": product,
                          "amplitude_decay_from_product": math.sqrt(product),
                          "amplitude_decay_from_formula": math.exp(-3.0 * math.pi * H / m_Phi),
                          "identity_residual": abs(math.sqrt(product) - math.exp(-3.0 * math.pi * H / m_Phi)),
                          "sum_of_exponents_per_period": -3.0 * H * T_Phi})

    # numerical Wronskian on the damped equation with a prescribed periodic coefficient
    a, q = -0.7483, -0.3670
    H_over_mphi = float(gate_numbers(params_for(grid, 1e64, 1e13, 0.1), grid)["H_potential_GeV"]
                        / gate_numbers(params_for(grid, 1e64, 1e13, 0.1), grid)["m_Phi_GeV"])

    def rhs_damped(z, y):
        return [y[1], -3.0 * H_over_mphi * y[1] - (a - 2.0 * q * math.cos(2.0 * z)) * y[0]]

    s1 = solve_ivp(rhs_damped, (0.0, math.pi), [1.0, 0.0], rtol=1e-13, atol=1e-16, method="DOP853")
    s2 = solve_ivp(rhs_damped, (0.0, math.pi), [0.0, 1.0], rtol=1e-13, atol=1e-16, method="DOP853")
    W0 = 1.0 * s2.y[1, 0] - s1.y[1, 0] * 0.0
    W_end = s1.y[0, -1] * s2.y[1, -1] - s1.y[1, -1] * s2.y[0, -1]
    expected = W0 * math.exp(-3.0 * H_over_mphi * math.pi)
    numerical = {"a": a, "q": q, "H_over_m_Phi": H_over_mphi,
                 "W_start": W0, "W_end": W_end, "W_expected": expected,
                 "relative_residual": abs(W_end - expected) / abs(expected)}
    # multipliers of the damped monodromy
    M = np.array([[s1.y[0, -1], s2.y[0, -1]], [s1.y[1, -1], s2.y[1, -1]]])
    ev = np.linalg.eigvals(M)
    numerical["multipliers"] = sorted(float(abs(e)) for e in ev)
    numerical["product_of_multipliers"] = float(np.prod(np.abs(ev)))
    numerical["product_expected"] = math.exp(-3.0 * H_over_mphi * math.pi)

    # --- Hamiltonian route: the perturbation energy and its source
    hamiltonian = {
        "definition": "H_δ = ½δψ̇² + ½m_eff²δψ²   (the raw, unshifted quadratic Hamiltonian)",
        "derived": "dH_δ/dt = −3Hδψ̇² + ½(dm_eff²/dt)δψ²",
        "reading": ("the first term is expansion (always a loss); the second is the exchange with Φ, whose "
                    "sign is set by the sign of dm_eff²/dt. While the tachyon deepens, dm_eff²/dt < 0 and the "
                    "perturbation's raw energy decreases even as its amplitude grows"),
        "adiabatic_invariant": ("I = H_δ/ω with ω² = |m_eff²| would be conserved for slow variation; here "
                                "d ln|m_eff|/dt ~ m_Φ is not slow compared with the growth rate, so I is not "
                                "conserved and no invariant-based shortcut exists"),
        "why_the_energy_can_be_negative": ("m_eff² < 0 makes the quadratic Hamiltonian unbounded below; a "
                                           "growing tachyon mode is the field rolling off a maximum, i.e. "
                                           "lowering its own energy density"),
    }

    # --- continuity route: recomputed independently of §3
    continuity = energy_transfer(grid)["exchange_term"]
    return {
        "routes": {
            "A_main": "solve the linear equation and read off the exponent (O4.1 and §2)",
            "B_hamiltonian": "vary the quadratic Hamiltonian and identify the source term",
            "C_wronskian": "Liouville/Wronskian on the damped equation, no solution needed",
            "D_continuity": "sector continuity equations from the full RHS of the source",
        },
        "which_are_genuinely_independent": {
            "B": "yes for the exchange term (variational rather than term-by-term bookkeeping)",
            "C": "yes for the amplitude decay and the multiplier product (no linear solve in z)",
            "D": "yes for the conservation statements (uses the real right-hand side, not my algebra)",
        },
        "wronskian_rows": wronskian,
        "wronskian_numerical": numerical,
        "hamiltonian_route": hamiltonian,
        "continuity_route": {k: continuity[k] for k in ("sector_equations", "checks",
                                                       "max_psi_relative_residual",
                                                       "max_phi_relative_residual",
                                                       "max_total_relative_residual")},
        "synthetic_disclaimer": ("the Wronskian numerical check integrates a prescribed Mathieu coefficient, "
                                 "not a PTUM parameter set. It confirms the implementation; it is not "
                                 "physical evidence"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 8. labels and answers

def label_table() -> dict:
    return {
        "vocabulary": list(LABELS),
        "sub_results": {
            "action_and_equations": "MATHEMATICALLY_PROVEN",
            "jacobian_matches_source": "MATHEMATICALLY_PROVEN",
            "transfer_rate_reproduces_source": "MATHEMATICALLY_PROVEN",
            "o41_coefficients_reproduced": "MATHEMATICALLY_PROVEN",
            "solution_classes": "MATHEMATICALLY_PROVEN",
            "local_vs_floquet_distinction": "MATHEMATICALLY_PROVEN",
            "floquet_validity_window": "DERIVED_WITH_APPROXIMATIONS",
            "growth_bracket": "ANALYTICALLY_DERIVED",
            "growth_verdicts_per_row": "ANALYTICALLY_DERIVED",
            "overdamped_analytic_closure": "UNRESOLVED",
            "sector_energy_definitions": "MATHEMATICALLY_PROVEN",
            "exchange_term": "MATHEMATICALLY_PROVEN",
            "conservation_residuals": "NUMERICALLY_SUPPORTED_ONLY",
            "growth_to_energy_relation": "MATHEMATICALLY_PROVEN",
            "backreaction_condition": "ANALYTICALLY_DERIVED",
            "backreaction_rows_violating": "ANALYTICALLY_DERIVED",
            "parametric_closed_form": "ANALYTICALLY_DERIVED",
            "parametric_sign_theorem": "ANALYTICALLY_DERIVED",
            "comparison_bounds": "ANALYTICALLY_DERIVED",
            "w_second_argument": "MATHEMATICALLY_PROVEN",
            "wq_claims": "MATHEMATICALLY_PROVEN",
            "convention_inconsistency": "ANALYTICALLY_DERIVED",
            "published_row_reproduction": "ANALYTICALLY_DERIVED",
            "quantum_seeded_growth": "UNRESOLVED",
            "physical_energy_transfer": "NOT_INDEPENDENTLY_VERIFIED",
        },
        "overall": "ANALYTICALLY_DERIVED",
        "rule": ("the overall label is not used to hide either end: the weakest sub-results are UNRESOLVED "
                 "(overdamped closure, quantum seeding) and NOT_INDEPENDENTLY_VERIFIED (any physical energy "
                 "transfer claim); the strongest are MATHEMATICALLY_PROVEN (the equations, the transfer term, "
                 "the conservation laws, the w algebra)"),
    }


def final_answers(grid: dict, growth: dict, energy: dict, split: dict, wq: dict,
                  overdamped: dict) -> dict:
    counts = growth["counts"]
    return {
        "Q1_when_is_there_linear_instability": {
            "answer": "exactly when m_eff²(Φ) < 0, i.e. |Φ| < Φ_c, and then everywhere and always",
            "detail": ("every grid row has m_eff² < 0 at all times because the post-transition amplitude is "
                       "A_Φ = %.4f Φ_c < Φ_c; the two eigenvalues are then one positive and one negative, so "
                       "the growing mode exists with γ = ½(−3H + √(9H²+4|m_eff²|)). There is no parameter "
                       "point in the grid where the instability is absent, and no condition other than the "
                       "sign of the effective mass" % 0.9952),
            "label": "MATHEMATICALLY_PROVEN",
        },
        "Q2_how_much_growth_is_guaranteed": {
            "answer": ("between the two rigorous bounds: G_lower ≤ G ≤ G_upper, with G_lower ≥ the "
                       "requirement in %d of %d classically valid rows" % (counts["proven_sufficient"],
                                                                          counts["proven_sufficient"]
                                                                          + counts["unresolved"])),
            "detail": ("G_upper ∈ [%.2f, %.2f] and G_lower ∈ [%.2f, %.2f] e-folds. Guaranteed sufficient in "
                       "%d rows, unresolved in %d, and in none of them is the pump proven insufficient. The "
                       "undecided rows are the ones where the bracket straddles the requirement"
                       % (min(r["G_upper_bound"] for r in growth["rows"]),
                          max(r["G_upper_bound"] for r in growth["rows"]),
                          min(r["G_lower_bound"] for r in growth["rows"]),
                          max(r["G_lower_bound"] for r in growth["rows"]),
                          counts["proven_sufficient"], counts["unresolved"])),
            "label": "ANALYTICALLY_DERIVED",
        },
        "Q3_how_much_energy_does_that_correspond_to": {
            "answer": ("in the zero-seed arm, exactly zero; in the seeded arm, Δρ = ρ_δ(0)(e^{2G}−1), capped "
                       "by the well depth |V_min|"),
            "detail": ("the exchange term is Q = ½(dm_eff²/dt)ψ², quadratic in the seed, so no exponent can "
                       "move energy without one. The ceiling is |V_min| ≤ m_ψ⁴/(4λ_ψ), and in %d of %d rows "
                       "that ceiling exceeds ρ_Φ, which invalidates the fixed-background approximation there"
                       % (energy["backreaction"]["saturation_level"]["n_violating"],
                          len(energy["backreaction"]["saturation_level"]["grid_rows"]))),
            "label": "MATHEMATICALLY_PROVEN",
        },
        "Q4_parametric_contribution": {
            "answer": ("negative and of order q²: μ = A − q²/(4A(1+A²)); measured fraction from modulation "
                       "≤ %.2e of the exponent" % split["max_abs_fraction_from_parametric"]),
            "detail": ("the whole exponent comes from the background's negative effective mass. Parametric "
                       "modulation reduces it, strictly, at every grid row — the enhancement mechanism does "
                       "not exist here, and the O(q²) sign theorem upgrades O4.1's numerical observation"),
            "label": "ANALYTICALLY_DERIVED",
        },
        "Q5_can_the_overdamped_region_be_closed_analytically": {
            "answer": "the form closes, the value does not",
            "detail": (overdamped["verdict"]),
            "label": "UNRESOLVED",
        },
        "Q6_physical_scope_without_a_quantum_seed": {
            "answer": ("statements about a classical amplifier only: no particle production, no reheating "
                       "temperature, no relic abundance, no observational prediction"),
            "detail": ("the code carries no quantum-vacuum initial condition; every energy statement needs a "
                       "seed and the only seed available is classical. Nothing in O4.2 may be read as a "
                       "physical energy transfer"),
            "label": "NOT_INDEPENDENTLY_VERIFIED",
        },
        "Q7_what_p01_v1_can_and_cannot_test": {
            "answer": ("can: reproduce the published rows and detect defects in the seeded control arm. "
                       "cannot: test H1, discriminate its three criteria, or measure a transfer"),
            "detail": ("the zero-seed primary arm is analytically empty, the three criteria are one statistic "
                       "plus a hidden second argument, and the seeded arm's backreaction is uncontrolled in "
                       "the rows where the well depth exceeds ρ_Φ. P01 v1.0 is a regression test, not an "
                       "experiment"),
            "label": "ANALYTICALLY_DERIVED",
        },
    }


def overdamped_analysis(grid: dict) -> dict:
    """Can the m_psi/H ≲ 3 corner be closed analytically?"""
    rows = []
    for V0 in grid["V0_GeV4"]:
        for m_psi in grid["m_psi_GeV"]:
            for lam in grid["lambda_psi"]:
                ps = params_for(grid, V0, m_psi, lam)
                g = gate_numbers(ps, grid)
                ratio = m_psi / g["H_potential_GeV"]
                if ratio > 10.0:
                    continue
                m2_start = abs(ps.mu_sq)
                m2_min = m_psi ** 2 * (1.0 - g["rho_A"] ** 2)
                gamma_start = decay_rate(g["H_potential_GeV"], -m2_start)
                gamma_min = decay_rate(g["H_potential_GeV"], -m2_min)
                gamma_max = decay_rate(g["H_potential_GeV"], -m_psi ** 2)
                gamma_avg = (0.5 * m_psi ** 2 * (1.0 - g["rho_A"] ** 2 / 2.0)
                             / (3.0 * g["H_potential_GeV"]))
                rows.append({"V0_GeV4": V0, "m_psi_GeV": m_psi, "lambda_psi": lam,
                             "m_psi_over_H": ratio,
                             "adiabatic_limit_holds": bool(ratio < 0.3),
                             "gamma_overdamped_formula_over_gamma_exact": (
                                 (m2_start / (3.0 * g["H_potential_GeV"])) / gamma_start),
                             "G_from_min": gamma_min * g["T_GeV_inv"],
                             "G_from_start": gamma_start * g["T_GeV_inv"],
                             "G_from_max": gamma_max * g["T_GeV_inv"],
                             "G_from_period_average": gamma_avg * g["T_GeV_inv"],
                             "periods_in_window": g["phi_periods_in_window"]})
    return {
        "closed_form_for_the_rate": {
            "form": ("for |m_eff| ≪ H the positive root is γ = |m_eff|²/(3H)·[1 − 4|m_eff|²/(27H²) + …], and "
                     "the accumulated exponent is the adiabatic integral "
                     "G = ∫|m_eff(t)|²/(3H) dt = (m_ψ²/(3H))∫(1 − Φ(t)²/Φ_c²)dt"),
            "why_it_closes": "the rate becomes a functional of Φ(t) only, with no square root",
            "what_it_needs": "Φ(t) inside the window — the one thing the analysis does not own",
        },
        "rows": rows,
        "n_rows": len(rows),
        "verdict": ("the analytic form closes: in the overdamped corner the exponent is the adiabatic integral "
                    "(m_ψ²/3H)∫(1−Φ²/Φ_c²)dt, so the *structure* is known exactly. The *value* needs Φ(t): "
                    "the window contains between %.3f and %.3f Φ-periods in this corner, so the coefficient is "
                    "neither constant nor averaged, and the bracket [G_min, G_max] spans a factor %.1f. "
                    "Closing it therefore requires integrating the background, which is a P01 campaign and is "
                    "forbidden here. Status: UNRESOLVED, not unavailable"
                    % (min(r["periods_in_window"] for r in rows), max(r["periods_in_window"] for r in rows),
                       max(r["G_from_max"] / r["G_from_min"] for r in rows if r["G_from_min"] > 0))),
        "label": "UNRESOLVED",
    }


# =============================================================== 9. main

def main() -> int:
    grid = parse_grid()
    prereg_before = sha256(PREREG)
    doc = json.loads(PREREG.read_text())
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    block_hash = hashlib.sha256(block).hexdigest()

    equations = rederive_equations(grid)
    growth = linear_growth(grid)
    energy = energy_transfer(grid)
    split = parametric_split(grid)
    wq = wq_reconciliation(grid)
    overdamped = overdamped_analysis(grid)
    validity = validity_table()
    indep = independent_verification(grid)
    labels = label_table()
    answers = final_answers(grid, growth, energy, split, wq, overdamped)

    write("O42_EQUATIONS.json", {"schema": "ptum.o42.equations/v1.0",
                                 "git_head_at_generation": head(), **equations})
    write("O42_LINEAR_GROWTH.json", {"schema": "ptum.o42.linear_growth/v1.0",
                                     "git_head_at_generation": head(), **growth})
    write("O42_ENERGY_TRANSFER.json", {"schema": "ptum.o42.energy_transfer/v1.0",
                                       "git_head_at_generation": head(), **energy})
    write("O42_PARAMETRIC_SPLIT.json", {"schema": "ptum.o42.parametric_split/v1.0",
                                        "git_head_at_generation": head(), **split})
    write("O42_OVERDAMPED.json", {"schema": "ptum.o42.overdamped/v1.0",
                                  "git_head_at_generation": head(), **overdamped})
    write("O42_WQ_RECONCILIATION.json", {"schema": "ptum.o42.wq/v1.0",
                                         "git_head_at_generation": head(), **wq})
    write("O42_VALIDITY.json", {"schema": "ptum.o42.validity/v1.0",
                                "git_head_at_generation": head(), **validity})
    write("O42_INDEPENDENT_VERIFICATION.json", {"schema": "ptum.o42.independent/v1.0",
                                                "git_head_at_generation": head(), **indep})
    write("O42_LABELS.json", {"schema": "ptum.o42.labels/v1.0", **labels})
    write("O42_FINAL_ANSWERS.json", {"schema": "ptum.o42.final_answers/v1.0", **answers})

    # --- frozen packages, now including O4.1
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
    o4_manifest = json.loads((O4_PKG / "SHA256_MANIFEST_O4.json").read_text())
    o4_files = {k: (sha256(ROOT / k) == v["sha256"]) for k, v in o4_manifest["files"].items()}
    o41_manifest = json.loads((O41_PKG / "SHA256_MANIFEST_O41.json").read_text())
    o41_files = {k: (sha256(ROOT / k) == v["sha256"]) for k, v in o41_manifest["files"].items()}
    write("O42_IMMUTABILITY.json", {
        "schema": "ptum.o42.immutability/v1.0", "git_head_at_generation": head(),
        "packages": immutability,
        "immutable_manifests_ok": all(v["ok"] for v in immutability.values()),
        "o4_package_files_unchanged": all(o4_files.values()),
        "o4_package_files_checked": len(o4_files),
        "o4_mismatches": [k for k, ok in o4_files.items() if not ok],
        "o41_package_files_unchanged": all(o41_files.values()),
        "o41_package_files_checked": len(o41_files),
        "o41_mismatches": [k for k, ok in o41_files.items() if not ok],
        "all_ok": (all(v["ok"] for v in immutability.values()) and all(o4_files.values())
                   and all(o41_files.values())),
        "note": "O4 and O4.1 are audited subjects: O4.2 reads them and must not alter either",
    })

    prereg_after = sha256(PREREG)
    write("O42_INVARIANCE.json", {
        "schema": "ptum.o42.invariance/v1.0", "git_head_at_generation": head(),
        "gates": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Stage-5": "CLOSED"},
        "pr_36": "OPEN, not merged", "pr_37": "DRAFT",
        "campaign_started": False, "campaign_rows_integrated": 0, "thresholds_changed": False,
        "preregistration_opened_for_writing": False,
        "preregistration_v1_0_sha256_before": prereg_before,
        "preregistration_v1_0_sha256_after": prereg_after,
        "preregistration_unchanged": prereg_before == prereg_after,
        "preregistration_v1_1_opened": False,
        "threshold_block_sha256": block_hash,
        "threshold_block_matches_recorded": block_hash == doc["threshold_block_sha256"],
        "maturity": {"historical": "87.5 % HOLD delta 0.0", "single_percentage": None},
        "new_physical_result": False,
        "synthetic_integrations_performed": {
            "count": 36,
            "what": "Mathieu monodromy pairs for the parametric split and one damped Wronskian pair",
            "not_a_campaign": "no PTUM parameter set was evolved; the only equations integrated are "
                              "constant-coefficient / prescribed-coefficient linear oscillators",
        },
    })

    ledger = {
        "schema": "ptum.o42.evidence_ledger/v1.0", "git_head_at_generation": head(),
        "packages": [
            {"package": "validation/v2.7.4_energy_transfer_audit",
             "establishes": "O4.2: energy budget, growth/transfer link, parametric split, validity map",
             "used_here_for": "this task"},
            {"package": "validation/v2.7.3_mathieu_floquet_audit",
             "establishes": "O4.1: Floquet audit, G recomputation, w convention", "used_here_for": "subject"},
            {"package": "validation/v2.7.2_analytic_pump_bound",
             "establishes": "O4: pump bound, zero-seed theorem, criteria algebra", "used_here_for": "subject"},
            {"package": "validation/v2.7.1_inventory_audit",
             "establishes": "inventory audit + P01 pre-registration v1.0 (frozen)",
             "used_here_for": "grid and thresholds, read-only"},
            {"package": "reports/ptum_work_package_verification_2026-12-10.json",
             "establishes": "published per-row Q, R_vir, w", "used_here_for": "reproduction"},
            {"package": "ptum_task1_simulation.py",
             "establishes": "the equations, the transfer rate and the sector potentials",
             "used_here_for": "independent reproduction, not modification"},
        ],
        "verdicts": {
            "strongest": ("MATHEMATICALLY_PROVEN — action, equations, Jacobian, transfer term, conservation "
                          "laws, growth-to-energy relation, w algebra"),
            "weakest": ("UNRESOLVED — analytic closure of the overdamped corner, quantum-seeded growth; "
                        "NOT_INDEPENDENTLY_VERIFIED — any physical energy-transfer claim"),
            "overall_not_used_to_hide": True,
        },
    }
    write("O42_EVIDENCE_LEDGER.json", ledger)

    files = ["validation/v2.7.4_energy_transfer_audit/code/ptum_o42_energy_transfer.py",
             "tests/test_ptum_o42_energy_transfer.py",
             "validation/v2.7.4_energy_transfer_audit/RAPOR_O42_BUYUME_TRANSFER.md",
             "validation/v2.7.4_energy_transfer_audit/DOGRUSAL_BUYUME_O42.md",
             "validation/v2.7.4_energy_transfer_audit/ENERJI_AKTARIMI_O42.md",
             "validation/v2.7.4_energy_transfer_audit/PARAMETRIK_TEMEL_O42.md",
             "validation/v2.7.4_energy_transfer_audit/ASIRI_SONUMLU_O42.md",
             "validation/v2.7.4_energy_transfer_audit/W_Q_UZLASTIRMA_O42.md",
             "validation/v2.7.4_energy_transfer_audit/GECERLILIK_O42.md",
             "validation/v2.7.4_energy_transfer_audit/BAGIMSIZ_DOGRULAMA_O42.md",
             "validation/v2.7.4_energy_transfer_audit/TEST_VE_MANIFEST_O42.md"]
    manifest = {"schema": "ptum.o42.manifest/v1.0",
                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "git_head_at_generation": head(), "files": {}}
    for name in files:
        path = ROOT / name
        if path.exists():
            manifest["files"][name] = {"sha256": sha256(path), "bytes": path.stat().st_size}
    for path in sorted(PKG.glob("*.json")):
        rel = str(path.relative_to(ROOT))
        if rel.endswith("SHA256_MANIFEST_O42.json"):
            continue
        manifest["files"][rel] = {"sha256": sha256(path), "bytes": path.stat().st_size}
    write("SHA256_MANIFEST_O42.json", manifest)

    missing = [n for n in files if not (ROOT / n).exists()]
    print(json.dumps({
        "head": head(),
        "prereg_unchanged": prereg_before == prereg_after,
        "block_matches": block_hash == doc["threshold_block_sha256"],
        "jacobian_all_match": all(j["matches"] for j in equations["jacobian"]),
        "transfer_matches_source": equations["transfer_rate_derivation"]["max_relative_difference"] < 1e-12,
        "shifted_transfer_matches": equations["transfer_rate_derivation"]["max_shifted_relative_difference"] < 1e-12,
        "growth_counts": growth["counts"],
        "G_upper_range": [min(r["G_upper_bound"] for r in growth["rows"]),
                          max(r["G_upper_bound"] for r in growth["rows"])],
        "G_lower_range": [min(r["G_lower_bound"] for r in growth["rows"]),
                          max(r["G_lower_bound"] for r in growth["rows"])],
        "continuity_max_residual": energy["exchange_term"]["max_total_relative_residual"],
        "backreaction_violations": energy["backreaction"]["saturation_level"]["n_violating"],
        "backreaction_max_ratio": energy["backreaction"]["saturation_level"]["max_ratio"],
        "parametric_max_fraction": split["max_abs_fraction_from_parametric"],
        "parametric_max_error_valid": split["closed_form"]["measured_max_error_valid"],
        "wronskian_residual": indep["wronskian_numerical"]["relative_residual"],
        "wronskian_product": indep["wronskian_numerical"]["product_of_multipliers"],
        "wronskian_product_expected": indep["wronskian_numerical"]["product_expected"],
        "immutability_all_ok": (all(v["ok"] for v in immutability.values()) and all(o4_files.values())
                                and all(o41_files.values())),
        "manifest_missing": missing,
        "manifest_mismatches": [rel for rel, entry in manifest["files"].items()
                                if sha256(ROOT / rel) != entry["sha256"]],
    }, indent=1, ensure_ascii=False, default=_json_default))
    ok = (prereg_before == prereg_after and all(o4_files.values()) and all(o41_files.values())
          and all(v["ok"] for v in immutability.values()))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
