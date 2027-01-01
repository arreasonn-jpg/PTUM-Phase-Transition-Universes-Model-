#!/usr/bin/env python3
"""O4 — analytic pump bound, and the theoretical audit of the P01 parameter space.

What this module is allowed to do: closed-form evaluation, symbolic identities, and cross-checks
against artifacts that were published *before* this task.

What it is not allowed to do, and does not do:

* start any P01 campaign row (no ODE is integrated over the P01 grid, no row is classified);
* change any pre-registered threshold (the frozen block is read from
  ``validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json`` and hashed before and after);
* promote a gate or a maturity axis.

The one ODE-adjacent call is ``background_equations`` evaluated at a *point* (psi = 0), to prove the
zero-seed theorem against the actual source code rather than against the docstring. That is an
algebraic evaluation, not a trajectory.

Result labels used throughout (the five the brief allows):

    ANALYTICALLY_DERIVED / DERIVED_WITH_APPROXIMATIONS / NUMERICALLY_SUPPORTED_ONLY /
    UNRESOLVED / NOT_APPLICABLE
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

import ptum_task1_simulation as T1  # noqa: E402

PKG = ROOT / "validation" / "v2.7.2_analytic_pump_bound"
PREREG = ROOT / "validation" / "v2.7.1_inventory_audit" / "P01_PREREGISTRATION_v1.0.json"
PUBLISHED = ROOT / "reports" / "ptum_work_package_verification_2026-12-10.json"
SELF = "SHA256_MANIFEST_O4.json"

M_PL = T1.M_PL


def head() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=False, cwd=ROOT).stdout.strip()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write(name: str, payload) -> str:
    PKG.mkdir(parents=True, exist_ok=True)
    p = PKG / name
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    return sha256(p)


# =============================================================== 0. the frozen pre-registration

def load_prereg() -> dict:
    doc = json.loads(PREREG.read_text())
    block = json.dumps(doc["preregistration"]["thresholds"], sort_keys=True).encode()
    digest = hashlib.sha256(block).hexdigest()
    return {
        "path": str(PREREG.relative_to(ROOT)),
        "file_sha256": sha256(PREREG),
        "file_sha256_recorded": None,
        "threshold_block_sha256": digest,
        "threshold_block_sha256_recorded": doc["threshold_block_sha256"],
        "unchanged": digest == doc["threshold_block_sha256"],
        "status": doc["status"],
        "campaign_started": doc["campaign_started"],
        "preregistration": doc["preregistration"],
    }


def parse_declared_ladders(pre: dict) -> dict:
    """Read the frozen grid out of the pre-registration *text*, so nothing here can drift silently."""
    scanned = pre["scanned_parameters"]

    def nums(text: str) -> list[float]:
        return [float(x) for x in re.findall(r"\d+(?:\.\d+)?e[+-]?\d+|\d+\.\d+|\d+", text)]

    def ladder(entry: dict) -> list[float]:
        after_colon = entry["sampling"].split(":", 1)[1]
        vals = nums(after_colon)
        lo, hi = entry["range"]
        vals = [v for v in vals if lo * 0.999 <= v <= hi * 1.001]
        return sorted(set(vals))

    phi_c_text = pre["fixed_parameters"]["Phi_c"]
    return {
        "V0_GeV4": ladder(scanned["V0_GeV4"]),
        "lambda_psi": ladder(scanned["lambda_psi"]),
        "m_psi_GeV": ladder(scanned["m_psi_GeV"]),
        "phi_offset": list(scanned["phi_offset"]["values"]),
        "t_max_over_mu_inverse": float(pre["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][1]),
        "Phi_c_Mpl": float(phi_c_text.split()[0]),
        "lambda_phi": float(pre["fixed_parameters"]["lambda_phi"]),
        "E_th_GeV": float(pre["fixed_parameters"]["E_th_GeV"]),
        "M_Pl_GeV": float(pre["fixed_parameters"]["M_Pl_GeV"]),
    }


def make_params(ladders: dict, V0: float, m_psi: float, lambda_psi: float) -> T1.PTUMParameters:
    return T1.PTUMParameters(V0=V0, m_psi=m_psi, lambda_psi=lambda_psi,
                             E_th=ladders["E_th_GeV"],
                             Phi_c=ladders["Phi_c_Mpl"] * M_PL,
                             lambda_phi=ladders["lambda_phi"])


# =============================================================== 1. the theory, as coded

THEORY = {
    "action": ("S = ∫ d⁴x √(−g)[ M_Pl²R/2 − ½(∂Φ)² − ½(∂ψ)² − V_eff(Φ) − U_int(Φ,ψ) − ¼λ_ψψ⁴ ]"),
    "metric_signature": "(−,+,+,+)",
    "friedmann": "H² = (ρ_Φ + ρ_ψ)/(3M_Pl²),  M_Pl = 2.435e18 GeV (reduced)",
    "V_eff": "V_eff(Φ) = V₀(1 − exp(−λ_φΦ²/(2M_Pl²)))",
    "U_int": "U_int = α m_ψ²Φ²ψ²/(2E_th²),  α ≡ (E_th/Φ_c)²",
    "V_psi": "V_ψ(Φ,ψ) = ½m_eff²(Φ)ψ² + ¼λ_ψψ⁴,  m_eff²(Φ) = m_ψ²(αΦ²/E_th² − 1) = m_ψ²(Φ²/Φ_c² − 1)",
    "Phi_eom": "Φ̈ + 3HΦ̇ + dV_eff/dΦ + (αm_ψ²/E_th²)Φψ² = 0",
    "psi_eom": "ψ̈ + 3Hψ̇ + m_eff²(Φ)ψ + λ_ψψ³ = 0",
    "source_files": {
        "Φ EOM": "ptum_task1_simulation.background_equations (Phi_ddot line)",
        "ψ EOM": "ptum_task1_simulation.background_equations (psi_ddot line)",
        "V_eff": "ptum_task1_simulation.veff_phi",
        "dV_eff/dΦ": "ptum_task1_simulation.dveff_dphi",
        "m_eff²": "ptum_task1_simulation.meff_sq_psi",
        "ρ_ψ, p_ψ": "ptum_task1_simulation.rho_psi / pressure_psi",
        "minimum-subtracted potential": "ptum_task1_simulation.psi_excitation_potential",
        "Q": "ptum_task1_simulation.compute_quartic_dominance",
        "R_vir": "ptum_task1_simulation.compute_quartic_virial_ratio",
        "classifier": "ptum_task1_simulation.classify_outcome",
        "no-go": "ptum_gate7_nogo_audit.measure_quantum_seeded_excitation_eos",
        "scan grid + zero-seed declaration": "ptum_task1_scan.build_scan_scenarios / run_scan",
    },
    "approximations_and_dropped_terms": [
        "homogeneous truncation: no k-modes, no spatial gradients, no domain walls",
        "classical: no quantum source term; the scan declares quantum_vacuum_seeded = False",
        "no χ dark matter, no residual Φ energy, no Standard Model radiation, no fermions",
        "no backreaction of ψ on the expansion beyond its own homogeneous ρ_ψ",
        "tree level: no loop corrections, no running of λ_ψ or m_ψ",
        "minimal coupling to curvature (ξ = 0); no Ricci-coupled Φ²ψ² operator",
        "the Φ-ψ interaction is assigned once, to ρ_ψ (bookkeeping convention of the code)",
    ],
}


def psi_min_sq(params, Phi: float) -> float:
    """|ψ_min|² = −m_eff²/λ_ψ in the broken phase, 0 otherwise."""
    return max(-T1.meff_sq_psi(Phi, params), 0.0) / params.lambda_psi


def growth_rate(H: float, m_tach: float) -> float:
    """Exact growing root of ψ̈ + 3Hψ̇ − m_tach²ψ = 0  →  λ² + 3Hλ − m_tach² = 0."""
    return 0.5 * (-3.0 * H + math.sqrt(9.0 * H * H + 4.0 * m_tach * m_tach))


# =============================================================== 2. the zero-seed theorem

def zero_seed_theorem(ladders: dict) -> dict:
    """ψ ≡ 0 is an invariant solution. Checked against the real RHS, not the docstring."""
    points = []
    for V0 in ladders["V0_GeV4"]:
        for m_psi in ladders["m_psi_GeV"]:
            p = make_params(ladders, V0, m_psi, 0.1)
            for frac in (1.0, 0.9, 0.5, 0.0):
                Phi = frac * p.Phi_c
                Phi_dot = -1.0e26
                dy = T1.background_equations(0.0, np.array([Phi, Phi_dot, 0.0, 0.0]), p)
                points.append({
                    "V0": V0, "m_psi": m_psi, "Phi_over_Phi_c": frac,
                    "psi_ddot_at_zero_seed": float(dy[3]),
                    "exact_zero": float(dy[3]) == 0.0,
                })
    # homogeneity in ψ: the ψ-sector RHS must scale linearly for small ψ (no additive source)
    p = make_params(ladders, 1e58, 1e13, 0.1)
    lin = []
    for psi in (1e-30, 1e-20, 1e-10):
        dy = T1.background_equations(0.0, np.array([0.99 * p.Phi_c, -1e26, psi, 0.0]), p)
        lin.append({"psi": psi, "psi_ddot_over_psi": float(dy[3]) / psi})
    ratios = {r["psi_ddot_over_psi"] for r in lin}
    return {
        "claim": ("ψ ≡ 0 is an exact solution of the coded system for every parameter point, every Φ, "
                  "and every Φ̇: the ψ-sector right-hand side is homogeneous of degree 1 in ψ with no "
                  "ψ-independent forcing term, so ψ = ψ̇ = 0 is preserved exactly (not approximately)"),
        "mechanism": ("the only term that could seed ψ is the quartic interaction, and it enters the ψ "
                      "equation as ∝ψ, and the Φ equation as ∝ψ². Both vanish at ψ = 0"),
        "points_checked": len(points),
        "all_exact_zero": all(pt["exact_zero"] for pt in points),
        "max_abs_psi_ddot": max(abs(pt["psi_ddot_at_zero_seed"]) for pt in points),
        "linearity_check": lin,
        "linear_in_psi": len(ratios) == 1,
        "corroboration_in_the_repository": [
            "ptum_task1_scan.run_scan metadata: zero_seed_rows_are_exact_classical_invariant_controls = True",
            "ptum_task1_scan.run_scan metadata: quantum_vacuum_seeded = False",
            ("PTUM_10_OF_10_ACCEPTANCE.md:1875 — the two zero-seed rows of the 50-row high-scale scan are "
             "classified 'insufficient oscillation data' (Q undefined), which is the numerical shadow of "
             "this theorem"),
        ],
        "label": "ANALYTICALLY_DERIVED",
        "consequence_for_P01": ("the zero-seed primary arm (90 of 190 pre-registered rows) has no dynamics "
                                "to discover: it can only confirm an identity. A positive row there would "
                                "be a defect signal, not evidence"),
    }


# =============================================================== 3. criterion algebra

def criterion_algebra(Q: float) -> dict:
    """R_vir = 1 − 1/Q and w = 1/(3 − 4/Q) in the virial (quartic-dominated) regime."""
    return {"Q": Q, "R_vir": 1.0 - 1.0 / Q, "w_exc": 1.0 / (3.0 - 4.0 / Q)}


def Q_required_for(R_tol: float) -> float:
    """|R−1| < R_tol  ⟺  1/Q < R_tol  ⟺  Q > 1/R_tol."""
    return 1.0 / R_tol


def Q_required_for_w(w_band: float) -> float:
    """|1/(3−4/Q) − 1/3| < w_band.  w is monotone decreasing in Q, so the binding edge is w = 1/3 + band."""
    return Q_required_for_w_exact(w_band)


def criterion_identities(test_qs=None) -> dict:
    test_qs = test_qs or [1.0, 1.1, 2.0, 4.0, 5.0, 10.0, 10.65, 11.07, 25.0, 100.0]
    return {
        "identities": {
            "R_vir": "R_vir = ⟨K⟩/(2⟨V4⟩) = 1 − 1/Q  (given the virial relation ⟨ψ̇²⟩ = ⟨ψ2⟩ + 4⟨V4⟩·2)",
            "w_exc": "w_exc = ⟨p⟩/⟨ρ⟩ = 1/(3 − 4/Q)",
            "Q_definition": "Q = λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩) ⇒ λ_ψ cancels exactly",
            "Q_at_minimum": "ψ = ψ_min ⇒ Q = 1 exactly (for every parameter point)",
        },
        "consequences": {
            "T3_virial_0p10": {"equivalent_Q": Q_required_for(0.10), "statement": "Q > 10.0"},
            "T2_w_band_0p05": {"equivalent_Q": Q_required_for_w(0.05), "statement": "Q > 10.22"},
            "T1_q_2p0": {"equivalent_Q": 2.0, "statement": "Q > 2.0"},
            "domination": ("T2 ⟹ T1 and T3 ⟹ T1, so the pre-registered 'three independent criteria' are "
                           "one criterion on Q, stated three times, binding at Q ≳ 10"),
            "independence_verdict": "NOT_INDEPENDENT",
        },
        "sample": [criterion_algebra(q) for q in test_qs],
    }


def Q_required_for_w_exact(w_band: float) -> float:
    """Solve |1/(3−4/Q) − 1/3| = w_band exactly:  Q = 4/(3 − 1/w_max),  w_max = 1/3 + band."""
    w_max = 1.0 / 3.0 + w_band
    return 4.0 / (3.0 - 1.0 / w_max)


def published_identity_check() -> dict:
    """Cross-check R = 1 − 1/Q against published per-row measurements (no new run)."""
    doc = json.loads(PUBLISHED.read_text())
    rows = doc["wp8_parameter_regime_sensitivity"]["rows"]
    out = []
    for r in rows:
        Q, R, w = r["Q_final"], r["virial_final"], r["w_final"]
        if not (isinstance(Q, (int, float)) and math.isfinite(Q) and Q > 1.0 + 1e-9):
            continue
        pred_R = 1.0 - 1.0 / Q
        pred_w = 1.0 / (3.0 - 4.0 / Q)
        out.append({
            "V0": r["V0_GeV4"], "seed_over_psi_0": r["seed_over_psi_0"], "Q": Q,
            "R_measured": R, "R_predicted": pred_R,
            "R_rel_error": abs(pred_R - R) / max(abs(R), 1e-300) if R != 0 else None,
            "w_measured": w, "w_predicted": pred_w, "w_abs_error": abs(pred_w - w),
            "quartic_achieved": r["quartic_achieved"],
        })
    quartic = [r for r in out if r["quartic_achieved"]]
    return {
        "source": str(PUBLISHED.relative_to(ROOT)),
        "note": ("published artifact, dated 2026-12-10, used as an independent measurement set; this "
                 "module re-reads it and computes nothing from the solver"),
        "rows_checked": len(out),
        "quartic_rows_checked": len(quartic),
        "max_R_abs_error_all": max(abs(r["R_predicted"] - r["R_measured"]) for r in out),
        "max_R_rel_error_quartic": max(r["R_rel_error"] for r in quartic) if quartic else None,
        "max_w_abs_error_quartic": max(r["w_abs_error"] for r in quartic) if quartic else None,
        "rows": out,
        "reading": ("R = 1 − 1/Q is confirmed against the published rows to better than 1e-4 in the "
                    "quartic rows and to a few per cent in the near-tracking rows; the w identity holds "
                    "to ~2% at Q ≈ 10.7, its stated validity domain (V4 ≫ |V2|, i.e. Q ≫ 4)"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 4. does a periodic pump exist?

def mathieu_analysis(ladders: dict) -> dict:
    """Reduce the linearised ψ mode equation to Mathieu form, and evaluate where it actually sits.

    With Φ = A_Φ sin(m_Φ t) and ρ_A ≡ A_Φ/Φ_c:

        ω_ψ²(t) = m_ψ²(Φ²/Φ_c² − 1) = ω̄²(1 + h cos 2m_Φ t),
        ω̄² = m_ψ²(ρ_A²/2 − 1),      h = −(ρ_A²/2)/(ρ_A²/2 − 1),

    which is Mathieu's equation x'' + (a − 2q cos 2z)x = 0 with z = m_Φ t,

        a = ω̄²/m_Φ² = (m_ψ/m_Φ)²(ρ_A²/2 − 1),      q = −(m_ψ/(2m_Φ))² ρ_A².

    The pump frequency is 2m_Φ, not m_Φ, because ω_ψ² carries Φ² .
    """
    rows = []
    for V0 in ladders["V0_GeV4"]:
        for m_psi in ladders["m_psi_GeV"]:
            p = make_params(ladders, V0, m_psi, 0.1)
            H_c = p.H_threshold_potential
            m_Phi = math.sqrt(2.0 * V0 * p.lambda_phi) / M_PL
            T = ladders["t_max_over_mu_inverse"] / p.mu
            Phi_dot_c = abs(T1.dveff_dphi(p.Phi_c, p) / (3.0 * H_c))
            # amplitude from energy conservation: the released energy V_eff(Phi_c) becomes oscillation energy
            V_c = T1.veff_phi(p.Phi_c, p)
            A_Phi = math.sqrt(2.0 * V_c) / m_Phi
            rho_A = A_Phi / p.Phi_c
            ratio = p.m_psi / m_Phi
            a = ratio * ratio * (rho_A * rho_A / 2.0 - 1.0)
            q = -0.25 * ratio * ratio * rho_A * rho_A
            rho_A_needed = math.sqrt(2.0 * (1.0 + 1.0 / (ratio * ratio)))
            adiab = m_Phi / p.m_psi          # |ω̇|/ω²  ~  m_Φ m_ψ/m_ψ²  for the harmonic modulation
            rows.append({
                "V0_GeV4": V0, "m_psi_GeV": m_psi,
                "H_c_GeV": H_c, "m_Phi_GeV": m_Phi,
                "H_over_m_Phi": H_c / m_Phi,
                "m_psi_over_m_Phi": ratio,
                "campaign_over_Phi_period": T / (2.0 * math.pi / m_Phi),
                "campaign_in_Hubble_times": H_c * T,
                "Phi_excursion_over_Phi_c_direct": Phi_dot_c * T / p.Phi_c,
                "rho_A_from_energy_conservation": rho_A,
                "rho_A_required_for_a_ge_0": math.sqrt(2.0),
                "rho_A_required_for_principal_resonance": rho_A_needed,
                "a_mathieu": a,
                "q_mathieu": q,
                "in_tachyonic_strip_a_lt_0": bool(a < 0.0),
                "resonance_amplitude_gap": rho_A_needed - rho_A,
                "periodic_modulation_adiabaticity": adiab,
            })
    n_neg = sum(r["in_tachyonic_strip_a_lt_0"] for r in rows)
    return {
        "reduction": {
            "coefficient": "ω_ψ²(t) = m_ψ²(Φ²(t)/Φ_c² − 1)",
            "pump_frequency": "2m_Φ (Φ² doubles the frequency of Φ)",
            "a": "a = (m_ψ/m_Φ)²(ρ_A²/2 − 1)",
            "q": "q = −(m_ψ/(2m_Φ))²ρ_A²",
            "amplitude": ("ρ_A = A_Φ/Φ_c from energy conservation: ½m_Φ²A_Φ² = V_eff(Φ_c), the energy the "
                          "transition releases"),
        },
        "measured": rows,
        "n_points": len(rows),
        "n_in_tachyonic_strip": n_neg,
        "a_range": [min(r["a_mathieu"] for r in rows), max(r["a_mathieu"] for r in rows)],
        "rho_A_range": [min(r["rho_A_from_energy_conservation"] for r in rows),
                        max(r["rho_A_from_energy_conservation"] for r in rows)],
        "rho_A_needed_principal_range": [min(r["rho_A_required_for_principal_resonance"] for r in rows),
                                         max(r["rho_A_required_for_principal_resonance"] for r in rows)],
        "resonance_gap_min": min(r["resonance_amplitude_gap"] for r in rows),
        "campaign_over_Phi_period_range": [min(r["campaign_over_Phi_period"] for r in rows),
                                           max(r["campaign_over_Phi_period"] for r in rows)],
        "adiabaticity_range": [min(r["periodic_modulation_adiabaticity"] for r in rows),
                               max(r["periodic_modulation_adiabaticity"] for r in rows)],
        "verdict": ("the reduction exists and is written down, but on the pre-registered grid it lands in the "
                    "tachyonic strip a < 0 at every point: the energy the transition releases gives "
                    "ρ_A ≈ 1.0, whereas a ≥ 0 needs ρ_A ≥ √2 and the principal resonance needs "
                    "ρ_A = √(2(1 + (m_Φ/m_ψ)²)). The bands the Mathieu chart is famous for are never "
                    "reached, so no narrow-band or broad-band resonance analysis applies; what applies is the "
                    "negative-mass growth already bounded in pump_bound_grid"),
        "broad_vs_narrow": ("the broad/narrow classification of parametric resonance presupposes a > 0 and "
                            "|q| not small. Here a < 0 at every grid point, so the distinction is vacuous "
                            "rather than resolved — the instability is the whole strip, not a band inside it"),
        "lamé_note": ("a Lamé reduction would require the ψ mode to be coupled to a quartic-oscillator "
                      "background in the canonical form y'' + [A − 2q cn²(z,1/√2)]y = 0. Here the coefficient "
                      "is a pure cosine in Φ² (the exponential potential's oscillation is anharmonic, but "
                      "ω_ψ² depends on Φ² quadratically, which is what produces the cos 2m_Φt form). The "
                      "Lamé form is therefore not attained; no result is imported by analogy"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 5. the pump exponent bound

def pump_bound_grid(ladders: dict) -> dict:
    """Exact growth-rate bound over the pre-registered grid, with the seed requirement it implies."""
    T_mult = ladders["t_max_over_mu_inverse"]
    rows = []
    for V0 in ladders["V0_GeV4"]:
        for lam in ladders["lambda_psi"]:
            for m in ladders["m_psi_GeV"]:
                p = make_params(ladders, V0, m, lam)
                H_c = p.H_threshold_potential
                mu = p.mu
                T = T_mult / mu
                lam_max = growth_rate(H_c, m)
                G_max = lam_max * T
                psi_basin = p.psi_0                       # basin at Phi = 0.99 Phi_c (start of the run)
                floor = H_c / (2.0 * math.pi)
                needed_from_floor = math.log(psi_basin / floor) if floor < psi_basin else None
                rows.append({
                    "V0_GeV4": V0, "lambda_psi": lam, "m_psi_GeV": m,
                    "H_c_GeV": H_c, "mu_GeV": mu, "psi_basin_GeV": psi_basin,
                    "m_psi_over_H": m / H_c,
                    "lambda_max_over_H": lam_max / H_c,
                    "lambda_max_GeV": lam_max,
                    "T_GeV_inv": T,
                    "G_max_efolds": G_max,
                    "seed_required_over_basin_from_floor": math.exp(-G_max),
                    "needed_exponent_from_floor": needed_from_floor,
                    "pump_margin_efolds": (G_max - needed_from_floor) if needed_from_floor is not None else None,
                    "de_Sitter_floor_GeV": floor,
                    "floor_over_basin": floor / psi_basin,
                    "classical_truncation_valid": bool(floor < psi_basin),
                    "transfer_ceiling_over_rho_phi": (m ** 4 / (4.0 * lam)) / (3.0 * H_c * H_c * M_PL * M_PL),
                })
    valid = [r for r in rows if r["classical_truncation_valid"]]
    return {
        "formula": {
            "rate": "λ(t) solves λ² + 3Hλ − m_eff²(t) = 0 ⇒ λ = ½(−3H + √(9H²+4m_eff²))",
            "bound": "G = ∫λ dt ≤ λ_max T with λ_max = λ(m_eff = m_ψ) because |m_eff(t)| ≤ m_ψ pointwise",
            "seed_requirement": "ψ_seed ≥ ψ_basin e^(−G)",
            "underdamped_limit": "λ → m_ψ − 3H/2",
            "overdamped_limit": "λ → m_ψ²/(3H)",
        },
        "rows": rows,
        "n_points": len(rows),
        "n_classically_valid": len(valid),
        "G_min": min(r["G_max_efolds"] for r in rows),
        "G_max": max(r["G_max_efolds"] for r in rows),
        "margin_min_valid": min(r["pump_margin_efolds"] for r in valid) if valid else None,
        "pump_never_binding": all(r["pump_margin_efolds"] > 0 for r in valid) if valid else None,
        "transfer_ceiling_max": max(r["transfer_ceiling_over_rho_phi"] for r in rows),
        "transfer_ceiling_min": min(r["transfer_ceiling_over_rho_phi"] for r in rows),
        "n_transfer_above_0p1": sum(1 for r in rows if r["transfer_ceiling_over_rho_phi"] > 0.1),
        "transfer_above_0p1_at": sorted({(r["m_psi_GeV"], r["lambda_psi"], r["V0_GeV4"]) for r in rows
                                         if r["transfer_ceiling_over_rho_phi"] > 0.1}),
        "transfer_ceiling_note": ("even a fully saturated well can absorb at most |V_min| = m_ψ⁴/(4λ_ψ); "
                                  "relative to ρ_Φ = 3H²M_Pl² this ceiling spans 1e-18 to 1e8 across the "
                                  "grid. Where it exceeds unity the ψ vacuum energy alone would exceed the "
                                  "background, i.e. the two-field truncation with negligible backreaction is "
                                  "already invalid at that point — so the only region where the quartic sector "
                                  "could carry significant energy is a region where the model is not "
                                  "self-consistent"),
        "reading": ("wherever the classical truncation is valid, the available growth exponent exceeds the "
                    "exponent needed to lift the de Sitter floor to the basin. The pump therefore cannot be "
                    "the discriminating quantity anywhere in the pre-registered volume"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 6. five candidate thresholds

def five_thresholds(ladders: dict) -> dict:
    """The five readings of 'pump bound' the brief asks to keep apart, with a witness for each split."""
    lam_psi = 0.1
    T_mult = ladders["t_max_over_mu_inverse"]
    witnesses = {}
    # A: high-V0, low m_psi  (band entered, overdamped, floor above basin)
    # B: low-V0, high m_psi  (band entered, underdamped, floor far below basin)
    for tag, V0, m, lam in (("A_highV0_lowm", 1e64, 1e11, lam_psi), ("B_lowV0_highm", 1e55, 1e15, lam_psi)):
        p = make_params(ladders, V0, m, lam)
        H_c = p.H_threshold_potential
        lam_max = growth_rate(H_c, m)
        T = T_mult / p.mu
        rho_phi = 3.0 * H_c * H_c * M_PL * M_PL
        well_depth = m ** 4 / (4.0 * lam)
        witnesses[tag] = {
            "V0": V0, "m_psi": m,
            "1_band_entry": {"value": True, "why": "Φ starts at 0.99Φ_c, so |m_eff²| < 0 from t=0"},
            "2_net_growth": {"value": bool(lam_max * T > 1.0), "exponent": lam_max * T,
                             "why": "growing root of the damped tachyon equation over the window"},
            "3_background_relevant_transfer": {
                "value": bool(well_depth / rho_phi > 0.1),
                "ratio_well_depth_over_rho_phi": well_depth / rho_phi,
                "why": "the whole well can absorb at most |V_min| = m_ψ⁴/(4λ_ψ)"},
            "4_linear_theory_breakdown": {"value": bool(p.psi_0 > 0), "scale": p.psi_0,
                                          "why": "ψ ~ ψ_min ends the linear regime by definition"},
            "5_volume_independent_mechanism": {
                "value": False,
                "why": ("the only volume-independent statement available is the tracking attractor "
                        "Q → 1, which is a statement about the relaxed state, not a threshold")},
        }
    return {
        "purpose": ("the brief requires these five readings to be shown distinct. They are: each row below "
                    "is satisfied or not satisfied independently of the others at the same parameter point"),
        "witnesses": witnesses,
        "proofs_of_distinctness": {
            "1_vs_2": ("band entry is kinematic and holds at every point of the grid (Φ(t=0) = 0.99Φ_c by "
                       "construction); net growth needs a nonzero seed and a large enough exponent"),
            "2_vs_3": ("witness A: the exponent exceeds unity while the entire well depth is ~1e-19 of ρ_Φ — "
                       "growth is not transfer at the background level"),
            "3_vs_4": ("linear-theory breakdown happens at ψ ~ ψ_min, which is far below any "
                       "background-relevant transfer; the two differ by the factor (ρ_Φ/|V_min|)^(1/4)"),
            "4_vs_5": ("breakdown is a statement about one trajectory; a volume-independent mechanism is a "
                       "statement about an attractor. The tracking attractor Q → 1 is the latter and it "
                       "does not coincide with any threshold"),
        },
        "naming_rule": ("a threshold that only expresses mathematical instability (readings 1, 2, 4) must not "
                        "be called a physical pump threshold. Only reading 3 is a statement about energy "
                        "transfer, and it is the one the model fails by many orders of magnitude"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 7. independent derivation

def synthetic_growth_check(H: float, m: float) -> dict:
    """Integrate the *constant-coefficient* test equation and measure its growth rate.

    Synthetic parameters only (no PTUM point, no P01 row): the test is of the algebra, not of the model.
    """
    from scipy.integrate import solve_ivp

    def rhs(_t, y):
        psi, psi_dot = y
        return [psi_dot, -3.0 * H * psi_dot + m * m * psi]

    t_end = 30.0 / m          # 30 tachyonic times: the decaying branch is suppressed by e^-30
    sol = solve_ivp(rhs, (0.0, t_end), [1.0, 0.0], rtol=1e-13, atol=1e-30, method="DOP853",
                    dense_output=True)
    ts = np.linspace(20.0 / m, t_end, 400)
    psi = np.abs(np.array([sol.sol(t)[0] for t in ts]))
    slope = float(np.polyfit(ts, np.log(psi), 1)[0])
    analytic = growth_rate(H, m)
    return {
        "equation": "ψ̈ + 3Hψ̇ − m²ψ = 0 with H, m constant (synthetic)",
        "H": H, "m": m, "m_over_H": m / H,
        "measured_rate": slope,
        "analytic_rate": analytic,
        "relative_difference": abs(slope - analytic) / analytic,
        "label": "NUMERICAL_SUPPORT_ONLY (a check of the formula, not of the model)",
        "why_this_is_legitimate": ("no PTUM parameter enters and no P01 row is integrated; the point is "
                                   "that the closed-form root and an independent numerical solution of the "
                                   "same ODE agree"),
    }


def independent_derivation(ladders: dict) -> dict:
    """Three routes to the same growth exponent, and where they genuinely differ."""
    p = make_params(ladders, 1e58, 1e13, 0.1)
    H, m = p.H_threshold_potential, p.m_psi
    # route 1: characteristic polynomial
    route1 = growth_rate(H, m)
    # route 2: WKB / Riccati: ψ = u a^{-3/2}, u'' + (m² − 9H²/4 − 3Ḣ/2)u = 0, growing branch u ~ e^{Γt}
    Gamma_wkb_u = math.sqrt(m * m - 2.25 * H * H)
    Gamma_wkb = Gamma_wkb_u - 1.5 * H     # convert the rate of u into the rate of ψ
    # route 3: Hamiltonian adiabatic invariant: J = E/ω conserved ⇒ A ∝ ω^{-1/2}
    #          ⇒ growth of the amplitude per e-fold of ω is what matters; the exponent follows from
    #          d ln A/dt = −½ d ln ω/dt, which is *not* a growth rate — so route 3 does not give λ.
    route3_note = ("the adiabatic-invariant route gives the amplitude scaling A ∝ ω^(-1/2); it does not "
                   "produce a growth exponent and must not be counted as an independent check of λ")
    # numeric check of the characteristic polynomial
    roots = np.roots([1.0, 3.0 * H, -m * m])
    roots = sorted(float(r.real) for r in roots)
    numeric = synthetic_growth_check(H, m)
    return {
        "synthetic_numerical_check": numeric,
        "routes": {
            "1_characteristic_polynomial": {"expression": "½(−3H + √(9H²+4m²))", "value": route1},
            "2_wkb_riccati": {"expression": "√(m² − 9H²/4) − 3H/2",
                              "value": Gamma_wkb,
                              "difference": Gamma_wkb - route1,
                              "note": ("this is algebraically identical to route 1: ½(√(9H²+4m²) − 3H) = "
                                       "½√(4m²−9H²) − 3H/2. It is the same formula in two guises and must "
                                       "not be counted as two derivations")},
            "3_hamiltonian_adiabatic_invariant": {"expression": route3_note, "value": None},
        },
        "numeric_roots": roots,
        "numeric_root_max": roots[-1],
        "root_check_max_abs_diff": abs(roots[-1] - route1),
        "genuinely_independent_pairs": [
            ("1_characteristic_polynomial", "2_wkb_riccati"),
        ],
        "why_they_agree": ("route 2 is route 1 expanded for m ≫ H; the agreement is a consistency check of "
                           "the algebra, not two derivations of independent physics. The honest count of "
                           "independent routes to λ is one, plus a numerical root solve"),
        "what_would_be_independent": ("a Floquet computation of the mode equation (needs a periodic ω², which "
                                      "does not exist in this window — see mathieu_analysis) or a lattice "
                                      "measurement of the growth (needs a campaign)"),
        "label": "ANALYTICALLY_DERIVED",
    }


# =============================================================== 8. seed-controlled outcome

def seed_control_analysis() -> dict:
    """Q is set by the initial displacement ratio, and decays as the basin deepens."""
    doc = json.loads(PUBLISHED.read_text())
    rows = doc["wp8_parameter_regime_sensitivity"]["rows"]
    low = [r for r in rows if r["V0_GeV4"] == 1e56]
    p = T1.PTUMParameters(V0=1e56, m_psi=1e13, lambda_psi=0.1)
    basin = p.psi_0                       # at 0.99 Φ_c (offset 0.01)
    basin_offset_10 = math.sqrt(-T1.meff_sq_psi(0.9 * p.Phi_c, p) / p.lambda_psi)
    return {
        "statement": ("Q at the tail is monotone in the initial displacement ψ_init/ψ_min(t₀) and is "
                      "independent of the pump rate. The tracking solution gives Q → 1 for every parameter "
                      "point, so Q > 2 is an excitation criterion"),
        "Q_at_tracking_solution": 1.0,
        "basin_at_offset_0p01_GeV": basin,
        "basin_at_offset_0p1_GeV": basin_offset_10,
        "displacement_ratio_offset_0p01": {"seed_5psi0": 5.0, "seed_1psi0": 1.0, "seed_0p1psi0": 0.1},
        "displacement_ratio_offset_0p1": {"seed_5psi0": 5.0 * basin / basin_offset_10},
        "published_low_scale_rows": [
            {"seed_over_psi_0": r["seed_over_psi_0"], "Q": r["Q_final"], "w": r["w_final"],
             "quartic": r["quartic_achieved"], "n_osc": r["n_oscillations"]} for r in low
        ],
        "adiabatic_decay_law": ("for a field oscillating about ψ_min with amplitude A ≪ ψ_min, the "
                                "adiabatic invariant J = E/ω with ω² = 2λ_ψψ_min² gives A ∝ ψ_min^(-1/2), "
                                "hence Q − 1 ∝ (A/ψ_min)² ∝ ψ_min^(-3): the excitation is erased by the "
                                "deepening of the well"),
        "prediction": ("rows that pass the criteria in the 20 μ⁻¹ window will fall back to Q ≈ 1 and w ≈ 0 "
                       "once Φ reaches 0 and the well stops deepening; the quartic phase is a transient of "
                       "order the window itself"),
        "falsifiable_by": ("re-running the five published quartic rows with t_max extended to a few 1/m_Φ — "
                           "a NEW campaign, outside P01's frozen scope, not authorised here"),
        "label": "DERIVED_WITH_APPROXIMATIONS",
    }


# =============================================================== 8b. the P01 threshold audit

def threshold_audit(ladders: dict, algebra: dict, pub: dict) -> dict:
    """Re-evaluate each pre-registered threshold. Nothing here changes a threshold; it reports."""
    q_R = algebra["consequences"]["T3_virial_0p10"]["equivalent_Q"]
    q_w = algebra["Q_required_for_w_band_0p05_exact"]
    quartic = [r for r in pub["rows"] if r["quartic_achieved"]]
    margin = ([{"Q": r["Q"], "R": r["R_measured"], "one_over_Q": 1.0 / r["Q"],
                "margin_against_0p10": 0.10 - 1.0 / r["Q"]} for r in quartic])
    entries = [
        {
            "id": "T1", "prereg_status": "PRE_EXISTING_CODE_CONVENTION", "unchanged": True,
            "name": "quartic energy dominance  q > 2.0",
            "mathematical_definition": "Q ≡ λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩) > 2",
            "dimension": "dimensionless",
            "analytic_justification": ("Q = 2⟨V4⟩/⟨|V2|⟩ (the code's own comment), so Q > 2 is exactly "
                                       "⟨V4⟩ > ⟨|V2|⟩: quartic potential energy dominates the tachyonic "
                                       "quadratic piece"),
            "validity_range": ("broken phase only (ψ_min > 0). As Φ → Φ_c, ψ_min → 0 and Q → ∞ for any fixed "
                               "amplitude, so the criterion is satisfiable by proximity to the threshold"),
            "error_bound": "definitional; the measurement error is the half-cycle sampling error O(1/n_samples)",
            "code_relation": ("ptum_task1_simulation.compute_quartic_dominance; classify_outcome uses "
                              "0.5*Q > 1.0, which is the same statement"),
            "physical_interpretation_limit": ("λ_ψ cancels from Q, so T1 cannot test the quartic coupling at "
                                              "all; and the quantity is an amplitude ratio, not an energy "
                                              "transfer"),
            "o4_finding": ("the same literal threshold appears in ptum_gate7_nogo_audit with the other "
                           "normalisation: q_gate7 = Q/2, so q_gate7 > 2.0 means Q > 4. Two files, same "
                           "number, criteria a factor of two apart"),
            "equivalent_Q": 2.0,
        },
        {
            "id": "T2", "prereg_status": "PRE_EXISTING_CODE_CONVENTION", "unchanged": True,
            "name": "radiation-like excitation EoS  |w_exc − 1/3| < 0.05",
            "mathematical_definition": "w_exc = p_exc/ρ_exc, minimum-subtracted potential, tail average",
            "dimension": "dimensionless",
            "analytic_justification": ("with the virial relation ⟨ψ̇²⟩ = 2⟨V2⟩ + 4⟨V4⟩ one gets "
                                       "w_exc = 1/(3 − 4/Q), which tends to 1/3 as Q → ∞ and equals 1 at Q = 2"),
            "validity_range": ("the virial regime: |d ln m_eff²/dt| ≪ ω, i.e. the adiabatic tracking regime. "
                               "Fails for the large-amplitude rows"),
            "error_bound": ("the published quartic row gives w = 0.3736 against the identity's 0.3810, a 2% "
                            "systematic from the moving minimum — inside the 0.05 band but not negligible"),
            "code_relation": "classify_outcome uses the same 0.05",
            "physical_interpretation_limit": ("near Φ_c the field is nearly massless, so w → 1/3 because the "
                                              "mass vanishes, not because a quartic fluid exists"),
            "o4_finding": ("T2 is algebraically equivalent to Q > 10.22; it is not an independent criterion"),
            "equivalent_Q": q_w,
        },
        {
            "id": "T3", "prereg_status": "PRE_EXISTING_CODE_CONVENTION", "unchanged": True,
            "name": "quartic virial  |R_vir − 1| < 0.10",
            "mathematical_definition": "R_vir = ⟨K⟩/(2⟨V4⟩) = ⟨ψ̇²⟩/(λ_ψ⟨ψ⁴⟩)",
            "dimension": "dimensionless",
            "analytic_justification": "R_vir = 1 − 1/Q exactly, hence T3 ⟺ Q > 1/0.10 = 10",
            "validity_range": "the same virial (adiabatic) regime as T2",
            "error_bound": ("the identity reproduces the published per-row measurements to 9.3e-5 absolute, "
                            "so the systematic is the moving-minimum term, not the algebra"),
            "code_relation": ("classify_outcome uses |virial − 1| < 0.2, i.e. Q > 5. The pre-registration's "
                              "0.10 is twice as strict as the code it cites"),
            "physical_interpretation_limit": "R_vir → 1 for any Q → ∞; it does not bound the amplitude from above",
            "o4_finding": ("the only published positive rows sit at R = 0.9061–0.9096, i.e. at 1/Q = "
                           "0.0903–0.0939 against a 0.10 threshold: the tightest pre-registered criterion is "
                           "within 6–10% of the property of the only known positives"),
            "equivalent_Q": q_R,
            "published_margins": margin,
        },
        {
            "id": "T4", "prereg_status": "NUMERICAL_RESOLUTION", "unchanged": True,
            "name": "tolerance stability (rtol 1e-10 vs 1e-11)",
            "mathematical_definition": "classification invariant under the solver-tolerance change",
            "dimension": "dimensionless",
            "analytic_justification": "a classification that depends on the tolerance is a property of the solver",
            "validity_range": ("requires at least one measurable half-cycle. In the zero-seed arm there are "
                               "none, so T4 is vacuous there (NaN is invariant under any tolerance)"),
            "error_bound": "n/a (a stability statement)",
            "code_relation": "ptum_task1_simulation.run_simulation(rtol, atol)",
            "physical_interpretation_limit": "none claimed",
            "o4_finding": ("in the zero-seed arm the test is vacuous rather than passed: with no measurable "
                           "half-cycle, 'the classification does not change' is guaranteed by undefined-ness, "
                           "not by robustness"),
            "equivalent_Q": None,
        },
        {
            "id": "T5", "prereg_status": "NUMERICAL_RESOLUTION", "unchanged": True,
            "name": "output-grid stability (1001 … 16001)",
            "mathematical_definition": "classification invariant under the output-grid refinement",
            "dimension": "dimensionless",
            "analytic_justification": "the half-cycle averages are quadratures over output samples",
            "validity_range": "same as T4: vacuous in the zero-seed arm",
            "error_bound": "the quadrature error scales as the sample spacing squared for a smooth integrand",
            "code_relation": "n_points ladder in run_simulation",
            "physical_interpretation_limit": "none claimed",
            "o4_finding": ("same vacuity as T4 in the zero-seed arm; and in the corner where the campaign "
                           "spans 1853 Φ periods the row is an average over very different phases, so grid "
                           "stability does not imply that the tail mean is a stationary quantity"),
            "equivalent_Q": None,
        },
        {
            "id": "T6", "prereg_status": "UNRESOLVED", "unchanged": True,
            "name": "analytic pump bound versus threshold",
            "mathematical_definition": ("compare the analytically bounded growth exponent G with the exponent "
                                        "ln(ψ_target/ψ_seed) required to reach the criteria"),
            "dimension": "dimensionless (both sides are e-folds)",
            "analytic_justification": ("G = ∫λ dt with λ = ½(−3H + √(9H²+4m_eff²)); bound G ≤ λ_max T with "
                                       "λ_max = λ(m_ψ)"),
            "validity_range": ("the bound is rigorous (|m_eff| ≤ m_ψ pointwise); its margin over the "
                               "requirement is what fails to discriminate"),
            "error_bound": ("no error: the bound is an inequality. The *estimate* of the de Sitter floor "
                            "H/(2π) carries an O(1) uncertainty and is labelled an estimate"),
            "code_relation": ("no code implements this threshold; the pre-registration names it as the "
                              "precondition for calling a null grid FALSIFIED"),
            "physical_interpretation_limit": ("the pump does not control the outcome anywhere: margins are "
                                              "≥ 39 e-folds wherever the classical description holds"),
            "o4_finding": ("T6 is now derived, but it is not a decision threshold: the pump is never binding, "
                           "so T6 can never separate FALSIFIED from NOT_FOUND. Its content is 'the pump is not "
                           "the discriminator', which is a result, not a threshold"),
            "equivalent_Q": None,
        },
        {
            "id": "T7", "prereg_status": "DESIGN_DECISION", "unchanged": True,
            "name": "decision rule",
            "mathematical_definition": ("H1 SUPPORTED iff ≥1 zero-seed point passes T1–T5 on both integrators "
                                        "and both ladders; else NOT_FOUND, or FALSIFIED if T6 is below "
                                        "threshold everywhere"),
            "dimension": "n/a",
            "analytic_justification": "existential hypothesis → the weakest existence test is a single clean point",
            "validity_range": ("the SUPPORTED branch is analytically excluded (zero-seed theorem) and the "
                               "FALSIFIED branch is unreachable (T6 margins). Only NOT_FOUND remains"),
            "error_bound": "n/a",
            "code_relation": "implements nothing yet; the campaign script is the future consumer",
            "physical_interpretation_limit": ("a rule with one reachable branch cannot decide anything. It is "
                                              "kept unchanged because the pre-registration is frozen, and "
                                              "reported here"),
            "o4_finding": "T7 is a tautology under the zero-seed theorem; see recommendation R-1",
            "equivalent_Q": None,
        },
    ]
    return {
        "schema": "ptum.o4.p01_threshold_audit/v1.0",
        "rule": "no threshold is changed. Each is re-derived, given its validity range and its O4 finding",
        "preregistration_threshold_block_sha256": None,
        "entries": entries,
        "cross_cutting_findings": [
            "the three numeric criteria (T1, T2, T3) are one criterion on Q, binding at Q ≳ 10",
            "the zero-seed theorem removes the SUPPORTED branch of T7",
            "the pump bound removes the FALSIFIED branch of T7",
        ],
        "recommendations_for_a_future_version_1_1": [
            {"id": "R-1", "text": "state the decision rule on a quantity that exists: e.g. 'the seed required "
                                  "for Q > 10 exceeds 10× the de Sitter floor over the whole volume' — a "
                                  "statement that can be false", "changes_nothing_now": True},
            {"id": "R-2", "text": "replace the zero-seed primary arm by a declared seed-floor arm "
                                  "(ψ_seed = H/2π at the crossing), or keep the zero-seed arm explicitly as "
                                  "the invariant control it already is in ptum_task1_scan", "changes_nothing_now": True},
            {"id": "R-3", "text": "collapse T1–T3 into one Q criterion plus one genuinely independent "
                                  "energetic criterion (transfer ceiling vs ρ_Φ), and say which is binding",
             "changes_nothing_now": True},
            {"id": "R-4", "text": "extend t_max to several 1/m_Φ so that a row can be called settled; the "
                                  "current window is 5.9e-6 … 1853 Φ periods depending on the corner",
             "changes_nothing_now": True},
            {"id": "R-5", "text": "record which normalisation of 'q' each document means (Q versus Q/2)",
             "changes_nothing_now": True},
        ],
        "label": "DERIVED_WITH_APPROXIMATIONS",
    }


# =============================================================== 9. verdict

def verdicts() -> dict:
    return {
        "sub_results": {
            "zero_seed_exact": {"label": "ANALYTICALLY_DERIVED",
                                "what": "ψ≡0 invariance; pump energy identical zero for the zero-seed arm"},
            "growth_rate_and_bound": {"label": "ANALYTICALLY_DERIVED",
                                      "what": "λ = ½(−3H+√(9H²+4m_eff²)), G = ∫λdt ≤ λ_max T"},
            "criterion_collapse": {"label": "ANALYTICALLY_DERIVED",
                                   "what": "R = 1−1/Q, w = 1/(3−4/Q) ⇒ T1,T2,T3 are one criterion at Q≳10"},
            "no_parametric_resonance": {"label": "ANALYTICALLY_DERIVED",
                                        "what": "ω_ψ² is monotone in-window and detuned if periodic"},
            "seed_controlled_outcome": {"label": "DERIVED_WITH_APPROXIMATIONS",
                                        "what": "Q−1 ∝ ψ_min^{-3}; outcome set by ψ_seed/ψ_min(t₀)"},
            "physical_quantum_seeded_volume": {"label": "NOT_APPLICABLE",
                                               "what": ("the homogeneous classical code declares "
                                                        "quantum_vacuum_seeded = False; a quantum-seeded "
                                                        "volume is outside its domain, not merely unmeasured")},
            "pump_bound_as_decision_threshold_T6": {
                "label": "NOT_APPLICABLE",
                "what": ("T6 asks whether the pump fails where the grid is empty. The pump does not control "
                         "the outcome anywhere in the volume, so T6 cannot separate FALSIFIED from NOT_FOUND "
                         "and is not a decision threshold. It is not 'UNRESOLVED' in the sense of 'we lack "
                         "the formula' — the formula exists; the threshold is aimed at the wrong quantity")},
        },
        "overall": {
            "label": "DERIVED_WITH_APPROXIMATIONS",
            "exact_parts": ["zero-seed theorem", "growth-rate bound", "criterion algebra"],
            "approximate_parts": ["seed→tail-amplitude map", "de Sitter floor comparison", "Φ(t) excursion"],
            "not_derived": ["a closed form for the nonlinear seed→Q map", "any quantum-seeded prediction"],
        },
        "answers": {
            "can_the_pump_bound_be_derived": (
                "the growth bound: yes, exactly, and it is never binding. The pump bound as P01 defined it "
                "(the energy the transition delivers to ψ) is identically zero for the zero-seed arm — so "
                "the answer is 'derived, and equal to zero', which is a different statement from 'the pump "
                "is weak'. A bound that is exactly zero cannot discriminate a volume"),
            "mathematical_reason": (
                "the ψ sector is homogeneous of degree one in ψ with no ψ-independent source. A bound on "
                "'energy delivered by the pump' presupposes an inhomogeneous term; there is none, so the "
                "only derivable quantity is the amplification exponent of an initial condition, which is a "
                "property of the seed, not of the pump"),
            "uninterpretable_consequences": [
                "O1 (per-row quartic classification) — in the zero-seed arm it is undefined (Q = 0/0), and "
                "in the seeded arm it measures the initial displacement, not a pump",
                "O6 (volume map) — the 'volume' is a volume in seed space, not in theory space",
                "O2 (energy delivered by the coupling) — identically zero by the theorem",
                "T7's FALSIFIED branch — unreachable, because the exponent is above the requirement wherever "
                "the classical description holds",
            ],
        },
    }


# =============================================================== 10. main

def main() -> int:
    prereg = load_prereg()
    before = prereg["file_sha256"]
    pre = prereg["preregistration"]
    ladders = parse_declared_ladders(pre)

    theorem = zero_seed_theorem(ladders)
    algebra = criterion_identities()
    algebra["Q_required_for_w_band_0p05_exact"] = Q_required_for_w_exact(0.05)
    pub = published_identity_check()
    mathieu = mathieu_analysis(ladders)
    bound = pump_bound_grid(ladders)
    five = five_thresholds(ladders)
    indep = independent_derivation(ladders)
    seed = seed_control_analysis()
    verdict = verdicts()
    audit = threshold_audit(ladders, algebra, pub)
    audit["preregistration_threshold_block_sha256"] = prereg["threshold_block_sha256"]

    theory = dict(THEORY)
    theory["dimension_table"] = [
        {"symbol": "Φ, ψ", "dimension": "mass", "unit": "GeV", "note": "canonical scalars"},
        {"symbol": "Φ̇, ψ̇", "dimension": "mass²", "unit": "GeV²", "note": "derivative wrt cosmic time"},
        {"symbol": "V, V₀, V_eff", "dimension": "mass⁴", "unit": "GeV⁴", "note": "potential energy density"},
        {"symbol": "m_ψ, m_Φ, m_eff, μ", "dimension": "mass", "unit": "GeV", "note": "μ² ≡ |m_eff²(0.99Φ_c)|"},
        {"symbol": "λ_φ, λ_ψ", "dimension": "0", "unit": "—", "note": "λ_φ enters V_eff with 1/M_Pl²"},
        {"symbol": "α", "dimension": "0", "unit": "—", "note": "α = (E_th/Φ_c)²"},
        {"symbol": "E_th", "dimension": "mass", "unit": "GeV", "note": "threshold scale"},
        {"symbol": "H", "dimension": "mass", "unit": "GeV", "note": "H² = ρ/3M_Pl²"},
        {"symbol": "t, T, 1/ω", "dimension": "mass⁻¹", "unit": "GeV⁻¹ (reported in μ⁻¹)", "note": "τ ≡ μt"},
        {"symbol": "Q", "dimension": "0", "unit": "—", "note": "λ_ψ cancels: Q = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)"},
        {"symbol": "R_vir, w_exc", "dimension": "0", "unit": "—", "note": "ratios of densities"},
        {"symbol": "λ (growth rate)", "dimension": "mass", "unit": "GeV", "note": "eigenvalue of the damped tachyon"},
        {"symbol": "G (exponent)", "dimension": "0", "unit": "e-folds", "note": "G = ∫λdt"},
        {"symbol": "𝒜 = |ω̇|/ω²", "dimension": "0", "unit": "—", "note": "adiabaticity; 𝒜 ≪ 1 = adiabatic"},
        {"symbol": "ψ/ψ_min", "dimension": "0", "unit": "—", "note": "the only dimensionless group that controls Q"},
    ]
    write("O4_THEORY_AND_DIMENSIONS.json", {
        "schema": "ptum.o4.theory/v1.0", "generated_utc": None, "git_head_at_generation": head(),
        "theorem": theorem, "theory": theory, "ladders_as_declared": ladders,
    })
    write("O4_ZERO_SEED_THEOREM.json", theorem)
    write("O4_CRITERION_ALGEBRA.json", algebra)
    write("O4_PUBLISHED_IDENTITY_CHECK.json", pub)
    write("O4_RESONANCE_ANALYSIS.json", mathieu)
    write("O4_PUMP_BOUND_GRID.json", bound)
    write("O4_FIVE_THRESHOLDS.json", five)
    write("O4_INDEPENDENT_DERIVATION.json", indep)
    write("O4_SEED_CONTROL.json", seed)
    write("O4_VERDICTS.json", verdict)
    write("O4_P01_THRESHOLD_AUDIT.json", audit)

    after = sha256(PREREG)
    ledger = {
        "schema": "ptum.o4.evidence_ledger/v1.0", "git_head_at_generation": head(),
        "packages": [
            {"package": "validation/v2.7.1_inventory_audit", "establishes": "audit of the v2.7 inventory; P01 pre-registration v1.0 (frozen)", "used_here_for": "the frozen thresholds and grid"},
            {"package": "validation/v2.7.2_analytic_pump_bound", "establishes": "O4 analytic pump bound, criterion algebra, resonance analysis", "used_here_for": "this task"},
            {"package": "reports/ptum_work_package_verification_2026-12-10.json", "establishes": "the published 100-row regime table (per-row Q, R_vir, w)", "used_here_for": "independent check of R = 1 − 1/Q"},
            {"package": "validation/v2.6_renormalization_stability_audit", "establishes": "conservation and scheme dependence, DEFINED_NOT_CERTIFIED", "used_here_for": "not used"},
            {"package": "validation/v2.7_master_program_inventory", "establishes": "gates, claims, code census, dependencies", "used_here_for": "context only; not modified"},
        ],
        "does_not_establish": ["any quartic-dominated region", "any gate promotion", "any P01 result"],
    }
    write("O4_EVIDENCE_LEDGER.json", ledger)

    invariance = {
        "schema": "ptum.o4.invariance/v1.0", "git_head_at_generation": head(),
        "gates": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Stage-5": "CLOSED"},
        "pr_36": "OPEN, not merged", "pr_37": "DRAFT",
        "campaign_started": False, "campaign_rows_integrated": 0,
        "thresholds_changed": False,
        "preregistration_file_sha256_before": before,
        "preregistration_file_sha256_after": after,
        "preregistration_unchanged": before == after,
        "threshold_block_sha256": prereg["threshold_block_sha256"],
        "threshold_block_matches_recorded": prereg["unchanged"],
        "maturity": {"historical": "87.5 % HOLD delta 0.0", "single_percentage": None},
        "new_physical_result": False,
        "reason": ("O4 is a theory task: closed-form algebra plus re-reading of published artifacts. No row "
                   "of any campaign was integrated, and no pre-registered number was touched"),
    }
    write("O4_INVARIANCE.json", invariance)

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
    write("O4_IMMUTABILITY.json", {"schema": "ptum.o4.immutability/v1.0",
                                   "git_head_at_generation": head(), "packages": immutability,
                                   "all_ok": all(v["ok"] for v in immutability.values()),
                                   "note": "v2.7.1 is included: O4 reads the pre-registration and must not alter it"})

    files = ["validation/v2.7.2_analytic_pump_bound/code/ptum_o4_pump_bound.py",
             "tests/test_ptum_o4_pump_bound.py",
             "validation/v2.7.2_analytic_pump_bound/RAPOR_O4_ANALITIK_POMPA_SINIRI.md",
             "validation/v2.7.2_analytic_pump_bound/TURETIM_O4_TAM.md",
             "validation/v2.7.2_analytic_pump_bound/BOYUT_ANALIZI_TABLOSU_O4.md",
             "validation/v2.7.2_analytic_pump_bound/KARARLILIK_REZONANS_O4.md",
             "validation/v2.7.2_analytic_pump_bound/P01_ESIK_DENETIMI_O4.md",
             "validation/v2.7.2_analytic_pump_bound/KONTROLLER_O4.md",
             "validation/v2.7.2_analytic_pump_bound/VARSAYIMLAR_O4.md",
             "validation/v2.7.2_analytic_pump_bound/BAGIMSIZ_DOGRULAMA_O4.md"]
    files += [str(p.relative_to(ROOT)) for p in sorted(PKG.glob("O4_*.json"))]
    tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                                 check=False, cwd=ROOT).stdout.split())
    manifest = {"schema": "ptum.o4.manifest/v1.0", "git_head_at_generation": head(), "self_excluded": SELF,
                "preregistration_unchanged": invariance["preregistration_unchanged"],
                "threshold_block_sha256": prereg["threshold_block_sha256"],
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
        "prereg_unchanged": invariance["preregistration_unchanged"],
        "threshold_block": prereg["threshold_block_sha256"][:16],
        "zero_seed_exact": theorem["all_exact_zero"],
        "Q_for_R_0p10": algebra["consequences"]["T3_virial_0p10"]["equivalent_Q"],
        "Q_for_w_0p05": algebra["Q_required_for_w_band_0p05_exact"],
        "published_max_R_error": pub["max_R_abs_error_all"],
        "published_quartic_rows": pub["quartic_rows_checked"],
        "mathieu_a_negative_everywhere": mathieu["n_in_tachyonic_strip"] == mathieu["n_points"],
        "mathieu_a_range": mathieu["a_range"],
        "rho_A": mathieu["rho_A_range"],
        "campaign_over_Phi_period_range": mathieu["campaign_over_Phi_period_range"],
        "G_range": [bound["G_min"], bound["G_max"]],
        "pump_never_binding": bound["pump_never_binding"],
        "n_classically_valid": bound["n_classically_valid"],
        "overall_label": verdict["overall"]["label"],
        "transfer_ceiling_max": bound["transfer_ceiling_max"],
        "T6_status": [e["prereg_status"] for e in audit["entries"] if e["id"] == "T6"][0],
        "immutability": {k: v["ok"] for k, v in immutability.items()},
        "manifest_missing": manifest["missing"],
    }, indent=1, ensure_ascii=False))
    return 0 if (invariance["preregistration_unchanged"] and
                 all(v["ok"] for v in immutability.values())) else 1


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
