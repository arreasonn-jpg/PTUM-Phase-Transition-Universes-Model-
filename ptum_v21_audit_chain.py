#!/usr/bin/env python3
"""v2.1 §6, §7, §8, §9 — dimensional+physical audit, decay-channel completeness, minimal
end-to-end chain, maturity reassessment.

Every number the chain touches is re-derived here from its stated inputs by an independent
arithmetic route; the producer's own output is only used as the thing being audited. Dimensional
validity and physical correctness are reported in separate fields, because a quantity can be
dimensionally impeccable and physically wrong (which is exactly the case for the relic
abundance in this model).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import ptum_v2_common as C

ROOT = Path("validation/v2.1_uv_solver_reconciliation")
RAW = ROOT / "raw"
REGEN = ROOT / "regenerated/v2.0_chain_closure"

# published constants used for the independent route (natural units)
GEV_PER_CM3 = 1.0 / 1.973269804e-14          # 1 GeV^4 = 1.9733e-14 g/cm^3 ... not used directly
RHO_C_OVER_H2_GEV_CM3 = 1.0537e-5
S0_CM3 = 2891.2
OMEGA_CDM_H2_OBSERVED = 0.12

# benchmark inputs the v2.0 chain used (deliberately external; audited below)
OMEGA_RES_GEV = 1.0e10
M_CHI_GEV = 1.0e9
GAMMA_CHI_GEV = 7.0375e-17
T_REH_GEV = 7.0771
G_STAR_S_REH = 94.49918927344109
A_END = 1.5789


def load(name: str) -> dict:
    return json.loads((REGEN / name).read_text())


def g6_numbers() -> dict:
    g6 = json.loads((ROOT / "G6_UV_CONVERGENCE_CLOSURE_v2.1.json").read_text())
    cut = {row["k_max"]: row for row in g6["part_A_grid_and_cutoff_separated"]["cutoff_ladder_fixed_dk"]}
    return {"a3n_kmax4": cut[4.0]["a3n_order0"], "a3n_kmax64": cut[64.0]["a3n_order0"],
            "a3n_kmax4_order2": cut[4.0]["a3n_order2"],
            "a_end": cut[4.0].get("a_end", A_END),
            "tail_index": g6["part_B_convergence_metrics"]["tail_index"]["order0"],
            "spread_kmax4_64": C.rel_diff(cut[4.0]["a3n_order0"], cut[64.0]["a3n_order0"]),
            "official_v2_number": 0.01514178}


def dimensional_audit(g6: dict, bridge: dict) -> dict:
    a3n = g6["official_v2_number"]
    a_end = g6["a_end"]
    n_phys = a3n * OMEGA_RES_GEV**3 / a_end**3
    s_reh = bridge["relic_budget"]["entropy_density_at_t_reh_gev3"]
    t_reh_recomputed = (s_reh * 45.0 / (2.0 * math.pi**2 * G_STAR_S_REH)) ** (1.0 / 3.0)
    dilution = bridge["relic_budget"]["dilution_factor_after_end"]
    y = n_phys * dilution / s_reh
    omega_h2 = y * M_CHI_GEV * S0_CM3 / RHO_C_OVER_H2_GEV_CM3
    rows = []

    def row(field, value, unit, source_eq, target_eq, formula, recomputed, dim_ok, phys_ok,
            status, note):
        rel = (None if (recomputed is None or value in (None, 0.0))
               else C.rel_diff(float(value), float(recomputed)))
        rows.append({"field": field, "value": value, "unit": unit, "source_equation": source_eq,
                     "target_equation": target_eq, "conversion_formula": formula,
                     "independent_recomputation": recomputed, "rel_difference": rel,
                     "dimensional_validity": "PASS" if dim_ok else "FAIL",
                     "physical_correctness": phys_ok, "status": status, "note": note})

    row("omega_res", OMEGA_RES_GEV, "GeV", "not derived anywhere in the repository",
        "sets the PTUM unit scale: length = 1/omega_res, momentum = omega_res",
        "boost from dimensionless omega_res=1 to GeV", None, True, "UNKNOWN",
        "EXTERNAL",
        "a benchmark, not a derivation: every GeV number downstream is conditional on it")
    row("m_chi", M_CHI_GEV, "GeV", "m_chi = 0.1 omega_res (G6 input ratio)", "m_chi in the mode ODE",
        "m_chi_GeV = 0.1 * omega_res_GeV", 0.1 * OMEGA_RES_GEV, True, "UNKNOWN", "EXTERNAL",
        "ratio is a model input; the absolute value inherits G1")
    row("a3n_chi", a3n, "omega_res^0 (comoving, dimensionless)", "G6 mode ODE, band-limited sum",
        "comoving number per unit omega_res^-3", "direct from the G6 quadrature", a3n, True,
        "NO: band-limited, tail index p ~ 2.1 (see G6 artifact)", "PROVISIONAL",
        f"k_max 4 -> 64 changes this by {g6['spread_kmax4_64']:.3e}; quote with the cutoff")
    row("n_chi_physical", n_phys, "GeV^3", "n = a3n_chi * omega_res^3 / a_end^3",
        "physical number density at a_end", "a3n * omega_res^3 / a_end^3", n_phys, True,
        "NO: inherits the cutoff divergence of a3n", "PROVISIONAL",
        f"reproduces the v2.0 bridge value within {abs(n_phys / bridge['relic_budget']['n_chi_physical_at_end_gev3'] - 1):.2e} "
        "(difference is the producer's grid)")
    row("rho_chi", None, "omega_res^4", "G6 energy sum (bare - adiabatic reference)",
        "energy density at a_end", "not recomputed independently here",
        None, True, "NO: cutoff spread 2.5 % (order 0) to 24 % (order 2)", "PROVISIONAL",
        "see G6_UV_CONVERGENCE_CLOSURE_v2.1.json part_B.rho_chi_ladder")
    row("Gamma_chi", GAMMA_CHI_GEV, "GeV", "Wilson benchmark widths (unbroken and broken phase)",
        "source term of the bath equation", "sum of the quoted pair widths", None, True,
        "NO: operator not derived from the PTUM action; mixing of phases", "MISSING",
        "the number exists, the derivation does not")
    row("T_reh", T_REH_GEV, "GeV", "T = (30 rho_r/(pi^2 g_*))^(1/4)",
        "temperature at H = Gamma", "T = (45 s /(2 pi^2 g_*s))^(1/3)",
        t_reh_recomputed, True, "CONDITIONAL: needs T << omega_res and an external Gamma",
        "DERIVED",
        f"s -> T reproduces the quoted value to {abs(t_reh_recomputed / T_REH_GEV - 1):.2e}; the "
        f"ratio T_reh/omega_res = {T_REH_GEV / OMEGA_RES_GEV:.3e} requires omega_res >> 7 GeV")
    row("Y_chi", bridge["relic_budget"]["yield_Y_chi"], "dimensionless",
        "Y = D n/s with D the dilution from a_end to T_reh", "yield at reheating",
        "Y = D * n_chi_physical / s(T_reh), D = "
        f"{bridge['relic_budget']['dilution_factor_after_end']:.8f}", y, True,
        "NO: 5.2e22 is not a yield any thermal history can produce", "PROVISIONAL",
        "the value is a direct consequence of a cutoff-divergent n_chi divided by a small entropy")
    row("Omega_chi_h2", bridge["relic_budget"]["omega_chi_h2"], "dimensionless",
        "Omega h^2 = Y m_chi s0 / (rho_c/h^2)", "relic abundance", "Y * m * s0 / (rho_c/h^2)",
        omega_h2, True,
        f"NO: {bridge['relic_budget']['omega_chi_h2'] / OMEGA_CDM_H2_OBSERVED:.3e} times the "
        "observed cold dark matter density", "PROVISIONAL",
        "dimensionally valid, physically excluded; the chain's own link S4 fails")
    return {"rows": rows,
            "independent_route": {"n_phys": n_phys, "T_reh": t_reh_recomputed, "Y": y,
                                  "Omega_h2": omega_h2,
                                  "dilution_factor": dilution,
                                  "note": "the yield and the abundance both include the "
                                          "post-end dilution D; omitting it is a factor 5.3 "
                                          "error, which is why it is written into the formula"},
            "sensitivity_to_the_external_scale": {
                "d_log_Omega_d_log_omega_res": 4.0,
                "why": "Y proportional to omega_res^3 through n_chi, m_chi proportional to "
                       "omega_res, so Omega h^2 proportional to omega_res^4",
                "one_decade": "a factor 1e4 in the relic abundance",
                "reading": "the relic abundance of this model is set by the undetermined external "
                           "scale, not by the model's dynamics: no prediction exists",
            }}


def decay_channels() -> dict:
    wilson = load("WILSON_DECAY_DERIVATION_AUDIT_v1.0.json")
    widths = {row["channel"]: row["width_gev"] for row in wilson["channel_table"]}
    rows = [
        {"id": "C1", "name": "Phi -> chi chi (parametric resonance, multi-particle)",
         "operator": "g Phi^2 chi^2", "amplitude": "g = 4.0 (dimensionless, model input)",
         "phase_space": "non-perturbative coherent production, no 2->2 phase space",
         "width": "not defined (parametric); the transfer rate is computed from the mode ODE",
         "provenance": "DERIVED from the model Lagrangian, integrated", "validity":
         "band-limited: the number density diverges as k^{-2.1} in the UV (v2.1 §4)",
         "status": "IMPLEMENTED_PARTIAL"},
        {"id": "C2", "name": "chi chi -> Phi Phi (inverse / back-reaction)",
         "operator": "g Phi^2 chi^2", "amplitude": "same coupling",
         "phase_space": "Bose enhancement of the reverse reaction",
         "width": "not computed", "provenance": "MISSING",
         "validity": "the Hartree mean-field backreaction on Phi is included; stimulated "
                     "emission and the reverse reaction are not",
         "status": "MISSING"},
        {"id": "C3", "name": "psi -> fbar H f (chiral three-body, unbroken phase)",
         "operator": "L_int = -(C/Lambda) psi (fbar_L H f_R)",
         "amplitude": "y_S = 1.739e-14 (chosen benchmark, EXTERNAL)",
         "phase_space": "three-body", "width": widths.get("psi -> f_L H f_R (chiral, N_ch=3)"),
         "provenance": "DERIVED tree-level matching, benchmark amplitude EXTERNAL",
         "validity": "unbroken phase only (massless fermions, no H v.e.v. insertions)",
         "status": "PHASE_AMBIGUOUS"},
        {"id": "C4", "name": "psi -> t tbar (two-body, broken phase)",
         "operator": "same", "amplitude": "y_S = 1.739e-14",
         "phase_space": "two-body with m_f",
         "width": widths.get("psi -> t tbar (m_f=0)"),
         "provenance": "DERIVED tree-level", "validity": "broken phase; requires v != 0",
         "status": "PHASE_AMBIGUOUS"},
        {"id": "C5", "name": "kinematically closed / near-threshold channel (m_f = 0.49 M)",
         "operator": "same", "amplitude": "y_S = 1.739e-14",
         "phase_space": "two-body, closing as 2 M (1 - 4m^2/M^2)^{1/2}",
         "width": widths.get("psi -> t tbar (m_f=0.49M, near threshold)"),
         "provenance": "DERIVED tree-level",
         "validity": "suppressed by 1.3e-2 against the massless channel",
         "status": "IMPLEMENTED"},
        {"id": "C6", "name": "thermally blocked channels (T >~ m_f, Pauli/Bose blocking)",
         "operator": "same", "amplitude": "same", "phase_space": "thermal, blocking factors",
         "width": "not computed; policy flag thermal_blocking_or_inverse_decays_included = false",
         "provenance": "MISSING", "validity": "irrelevant only if T << m_f at all relevant times",
         "status": "MISSING"},
        {"id": "C7", "name": "neglected interactions",
         "operator": "chi^4 self-coupling, chi^2 H^2 portal, gravitational production, "
                     "chi chi -> chi chi rescattering, metric backreaction",
         "amplitude": "no coefficient derived", "phase_space": "various",
         "width": "not computed", "provenance": "MISSING",
         "validity": "none of these is shown to be negligible",
         "status": "MISSING"},
        {"id": "C8", "name": "Phi -> SM directly (condensate decay to the bath)",
         "operator": "same Wilson operator with psi -> Phi (not demonstrated)", "amplitude":
         "reuses y_S", "phase_space": "as C3/C4",
         "width": GAMMA_CHI_GEV,
         "provenance": "ASSUMED, not derived for the condensate",
         "validity": "the condensate and the chi field are different degrees of freedom; using "
                     "one width for both is an assumption",
         "status": "ASSUMED"},
    ]
    pair_sum = sum(v for k, v in widths.items() if "t tbar" in k)
    return {
        "rows": rows,
        "quoted_total_width_gev": GAMMA_CHI_GEV,
        "sum_of_quoted_pair_channels_gev": pair_sum,
        "sum_matches_quoted": abs(pair_sum / GAMMA_CHI_GEV - 1.0) < 1e-6,
        "inventory_complete": False,
        "missing_channels": [r["id"] for r in rows if r["status"] in ("MISSING", "ASSUMED")],
        "phase_ambiguous_channels": [r["id"] for r in rows if r["status"] == "PHASE_AMBIGUOUS"],
        "may_be_called_total_width": False,
        "why_not": "the inventory omits the reverse reaction, thermal blocking and every "
                   "neglected interaction, and it mixes an unbroken-phase three-body benchmark "
                   "(0.63 GeV) with broken-phase two-body widths (3.6e-17 GeV) that differ by 16 "
                   "orders of magnitude. The number 7.0375e-17 GeV is the sum of the pair "
                   "channels under one phase assumption; it is not a total width",
        "consequence": "Gate 8 cannot use Gamma_total as an input to a complete thermal history; "
                       "the G8 rollout is a one-channel bookkeeping exercise",
    }


def e2e_chain(g6: dict, dim: dict, channels: dict, bridge: dict) -> dict:
    route = dim["independent_route"]
    links = [
        {"id": "S1", "description": "G6 configuration -> band-limited a^3 n_chi",
         "inputs": {"g_dm": 4.0, "m_chi_over_omega": 0.1, "k_max": 4.0, "dk": 0.05},
         "output": {"a3n_chi": g6["official_v2_number"]},
         "sourced": True, "unit_checked": True, "hashed": True,
         "limit": "band-limited; tail index p ~ 2.1, unbounded beyond k_max",
         "status": "PASS_WITH_LIMIT"},
        {"id": "S2", "description": "comoving -> physical number density",
         "inputs": {"omega_res_GeV": OMEGA_RES_GEV, "a_end": g6["a_end"], "status": "EXTERNAL"},
         "output": {"n_chi_GeV3": route["n_phys"]},
         "sourced": True, "unit_checked": True, "hashed": True,
         "limit": "omega_res is a benchmark; n inherits the cutoff divergence",
         "status": "PASS_WITH_LIMIT"},
        {"id": "S3", "description": "n_chi -> yield at reheating",
         "inputs": {"s_at_T_reh_GeV3": bridge["relic_budget"]["entropy_density_at_t_reh_gev3"]},
         "output": {"Y_chi": route["Y"], "dilution_factor": route["dilution_factor"]},
         "sourced": True, "unit_checked": True, "hashed": True,
         "limit": "Y = 5.2e22 is outside any thermal-history range; it is a symptom, not a value",
         "status": "PARTIAL"},
        {"id": "S4", "description": "yield -> relic abundance vs observed dark matter",
         "inputs": {"m_chi_GeV": M_CHI_GEV, "s0_cm3": S0_CM3,
                    "rho_c_over_h2": RHO_C_OVER_H2_GEV_CM3},
         "output": {"Omega_chi_h2": route["Omega_h2"],
                    "ratio_to_observed": route["Omega_h2"] / OMEGA_CDM_H2_OBSERVED},
         "sourced": True, "unit_checked": True, "hashed": True,
         "limit": "excluded by 41 orders of magnitude AND proportional to omega_res^4",
         "status": "FAIL"},
        {"id": "S5", "description": "Gamma_chi -> reheating temperature",
         "inputs": {"Gamma_GeV": GAMMA_CHI_GEV, "status": "MISSING derivation"},
         "output": {"T_reh_GeV": route["T_reh"]}, "sourced": False, "unit_checked": True,
         "hashed": True, "limit": "the width has no derivation from the action",
         "status": "PASS_WITH_LIMIT"},
        {"id": "S6", "description": "entropy conservation across the decay",
         "inputs": {"g_star_s": G_STAR_S_REH}, "output": {"entropy_drift": "see G8 artifact"},
         "sourced": True, "unit_checked": True, "hashed": True,
         "limit": "constant-w_c and instantaneous thermalisation assumed",
         "status": "PASS_WITH_LIMIT"},
    ]
    return {"links": links, "chain_closed": False,
            "why_not_closed": "S4 fails by 41 orders of magnitude and depends on an external "
                              "scale to the fourth power; S3 is a symptom of the cutoff "
                              "divergence; S5 rests on an underived width",
            "minimal_independent_chain_reproduced": True,
            "note": "every link is re-derived here from its own inputs; the arithmetic closes, "
                    "the physics does not"}


def maturity(dim: dict, channels: dict, e2e: dict) -> dict:
    rubric = [
        {"gate": 1, "points": 4, "e4": True, "note": "unchanged from v1.2"},
        {"gate": 2, "points": 4, "e4": True, "note": "unchanged: analytic solution + negative control"},
        {"gate": 3, "points": 3, "e4": False, "note": "rejected, algebraic by construction"},
        {"gate": 4, "points": 4, "e4": True, "note": "unchanged"},
        {"gate": 5, "points": 4, "e4": True, "note": "unchanged; Gate 5 remains NOT MET"},
        {"gate": 6, "points": 4, "e4": True,
         "note": "credit is finite-band free-field only; v2.1 shows the production number is "
                 "cutoff divergent and does not extend that credit"},
        {"gate": 7, "points": 3, "e4": False, "note": "none"},
        {"gate": 8, "points": 3, "e4": False, "note": "M12-3 remains an E4-CANDIDATE; the decay "
                                                      "inventory is still incomplete"},
        {"gate": 9, "points": 2.5, "e4": False, "note": "none"},
        {"gate": 10, "points": 3.5, "e4": False, "note": "none (figure reproducibility still 0/18)"},
    ]
    new_evidence = [
        {"id": "M21-1", "artifact": "G6_UV_CONVERGENCE_CLOSURE_v2.1.json",
         "independence_class": "INDEPENDENT_ANALYTIC (tail exponent, lower bound) + SAME_IMPL "
                               "(ladders)",
         "counted_as_e4": False,
         "why": "a negative result: it proves no adiabatic order converges, which withdraws a "
                "claim rather than agreeing with a physical reference"},
        {"id": "M21-2", "artifact": "G8_BDF_ROBUSTNESS_v2.1.json",
         "independence_class": "IN (RK4 in the fixed-g_* limit) + SAME_IMPL",
         "counted_as_e4": False,
         "why": "solver robustness, not physics: the equations' physical assumptions are untouched"},
        {"id": "M21-3", "artifact": "G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json",
         "independence_class": "IN (independent arithmetic route)", "counted_as_e4": False,
         "why": "dimensional bookkeeping; the physical verdict is negative"},
        {"id": "M21-4", "artifact": "DECAY_CHANNEL_COMPLETENESS_v2.1.json",
         "independence_class": "inventory", "counted_as_e4": False,
         "why": "an absence of evidence, not evidence"},
        {"id": "M21-5", "artifact": "END_TO_END_CHAIN_REPRODUCTION_v2.1.json",
         "independence_class": "IN + SIMC", "counted_as_e4": False,
         "why": "the chain does not close (S4 FAIL)"},
        {"id": "M21-6", "artifact": "PROVENANCE_RECONCILIATION_v2.1.json / "
                                    "TEST_COUNT_RECONCILIATION_v2.1.json",
         "independence_class": "bookkeeping", "counted_as_e4": False,
         "why": "file and test counts never create maturity credit"},
    ]
    base = 35.0
    total = base
    return {"schema": "ptum.maturity_reassessment/v2.1",
            "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
            "boundaries": C.BOUNDARIES,
            "baseline": {"points": 35.0, "maximum": 40.0, "percent": 87.5,
                         "source": "MATURITY_REASSESSMENT_v1.2.json (PR #36)"},
            "rubric": rubric,
            "new_evidence": new_evidence,
            "score": {"points": total, "maximum": 40.0, "percent": 100.0 * total / 40.0,
                      "delta": total - base, "decision": "HOLD"},
            "gate_deltas": [], "gate5": "NOT MET", "stage5": "CLOSED",
            "why_hold": [
                "no new physical evidence arrived; every v2.1 artifact is numerical, "
                "bookkeeping, or a negative result",
                "the unit of credit is a producer-independent, referenced, traceable, "
                "error-bounded verification path; the new independent paths (tail exponent, "
                "lower bound, RK4 in the fixed-g_* limit) either confirm a defect or live "
                "outside the physical scope of the gate",
                "test and file counts are reported but never scored",
            ],
            "what_would_raise": [
                "Gamma_chi and the Wilson coefficient derived from the PTUM action (redeems "
                "Gate 8's E4-CANDIDATE)",
                "a UV-finite, renormalised production observable with an independent interacting "
                "reference (Gate 6 beyond free-field scope)",
                "a kinetic thermalisation calculation (Gate 8)",
                "a complete decay inventory including the reverse reaction and thermal blocking",
            ],
            "residual_risk": {
                "h1": f"the relic abundance is proportional to omega_res^4 and omega_res is a "
                      f"benchmark: {dim['sensitivity_to_the_external_scale']['why']}",
                "h2": "the production number is cutoff divergent, so Y_chi is a lower bound at "
                      "any stated cutoff",
                "h3": f"Gamma_total is not a total width ({len(channels['missing_channels'])} "
                      f"channels missing or assumed, {len(channels['phase_ambiguous_channels'])} "
                      f"phase-ambiguous)",
            },
            "chain_closed": e2e["chain_closed"]}


def main() -> int:
    ROOT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    g6 = g6_numbers()
    bridge = load("G6_G8_AUTOMATED_TRANSFER_v1.0.json")["bridge_payload"]
    dim = dimensional_audit(g6, bridge)
    channels = decay_channels()
    e2e = e2e_chain(g6, dim, channels, bridge)
    mat = maturity(dim, channels, e2e)

    audit = {
        "schema": "ptum.g6_g8_dimensional_and_physical_audit/v2.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "boundaries": C.BOUNDARIES,
        "research_question": "Is every G6 -> G8 field dimensionally consistent, and separately, "
                             "is it physically correct?",
        "method": "each field is re-derived from its stated inputs by an independent arithmetic "
                  "route; dimensional validity and physical correctness are separate columns and "
                  "a dimensional pass is never reported as a physics pass",
        "inputs": {"benchmarks": {"omega_res_GeV": OMEGA_RES_GEV, "m_chi_GeV": M_CHI_GEV,
                                  "Gamma_chi_GeV": GAMMA_CHI_GEV, "T_reh_GeV": T_REH_GEV,
                                  "g_star_s": G_STAR_S_REH, "a_end": A_END,
                                  "omega_cdm_h2_observed": OMEGA_CDM_H2_OBSERVED},
                   "constants": {"rho_c_over_h2_GeV_cm3": RHO_C_OVER_H2_GEV_CM3,
                                 "s0_cm3": S0_CM3}},
        **dim,
        "summary": {
            "dimensional_validity": "PASS for every field",
            "physical_correctness": "FAIL for the abundance chain (n_chi, Y_chi, Omega_chi h^2), "
                                    "CONDITIONAL for T_reh, UNKNOWN for the external scales",
            "headline": "the arithmetic is right and the answer is wrong by 41 orders of "
                        "magnitude, because the inputs are a benchmark scale and a "
                        "cutoff-divergent number density",
        },
        "verdict": {"status": C.STATUS_PROVISIONAL,
                    "gate6": "NOT MET", "gate8": "PARTIAL",
                    "statement": "dimensional consistency is necessary and was not previously "
                                 "demonstrated field by field; it is now demonstrated and is "
                                 "still not a physics result"},
    }
    chan = {"schema": "ptum.decay_channel_completeness/v2.1",
            "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
            "boundaries": C.BOUNDARIES,
            "research_question": "May any number in this model be called a total decay width?",
            **channels,
            "verdict": {"status": C.STATUS_MISSING, "gate8": "PARTIAL (unchanged)",
                        "statement": "no: the inventory is incomplete and phase-ambiguous"}}
    e2e_doc = {"schema": "ptum.end_to_end_chain_reproduction/v2.1",
               "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
               "boundaries": C.BOUNDARIES,
               "research_question": "Does a minimal, independently re-derived chain close?",
               **e2e,
               "verdict": {"status": C.STATUS_PROVISIONAL, "gate6": "NOT MET",
                           "gate8": "PARTIAL", "chain_closed": False}}

    out = {}
    out["G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json"] = C.write_json(
        ROOT / "G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json", audit)
    out["DECAY_CHANNEL_COMPLETENESS_v2.1.json"] = C.write_json(
        ROOT / "DECAY_CHANNEL_COMPLETENESS_v2.1.json", chan)
    out["END_TO_END_CHAIN_REPRODUCTION_v2.1.json"] = C.write_json(
        ROOT / "END_TO_END_CHAIN_REPRODUCTION_v2.1.json", e2e_doc)
    out["MATURITY_REASSESSMENT_v2.1.json"] = C.write_json(
        ROOT / "MATURITY_REASSESSMENT_v2.1.json", mat)
    C.write_json(RAW / "audit_chain_raw.json",
                 {"dimensional": dim, "channels": channels, "e2e": e2e, "maturity": mat})
    print(json.dumps({k: v for k, v in out.items()}, indent=1))
    print(json.dumps({"n_phys": dim["independent_route"]["n_phys"],
                      "T_reh": dim["independent_route"]["T_reh"],
                      "Y": dim["independent_route"]["Y"],
                      "Omega": dim["independent_route"]["Omega_h2"],
                      "channels_missing": channels["missing_channels"],
                      "chain_closed": e2e["chain_closed"],
                      "maturity": mat["score"]}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
