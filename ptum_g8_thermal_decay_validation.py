#!/usr/bin/env python3
"""Gate 8 decay & thermal-evolution validation (v1.0).

Independent recomputation of decay widths / Wilson matching / g_* anchors /
T_var benchmark ratios WITHOUT presenting external inputs as derived:

  A. Widths: fresh transcription of the documented perturbative formulas
     (chiral 3-body, Dirac pair) compared with the producer across parameter
     grids, including the kinematic shutoff at m_f/M=0.50 and the acceptance
     shutoff table (M=1e12, N_c=3, y_S=0.01, y_P=0 - coupling inferred and
     documented).
  B. Wilson matching: y_S=Re(C) v/(sqrt2 Lambda) recomputed independently;
     classification: C, v, Lambda EXTERNAL; matching DERIVED (tree level);
     derivation from the PTUM action = MISSING.
  C. g_*(T)/g_*s(T): check the module against its declared standard anchors
     (106.75 high-T; 3.363/3.909 neutrino era; 10.75 at ~10 MeV) and invert
     rho(T), s(T) with an independent bisection (producer uses brentq).
     Mid-curve = CALIBRATED tanh parameterization, NOT lattice-QCD data.
  D. T_var benchmark: reproduce the recorded audit numbers (rho0=1e48,
     w_c=1/3, log10Gamma grid), compute the constant-g_*=100 reference and
     ratios independently.  The standing Erratum for T_var/T_var_analytic=0.9779
     (denominator undefined in source/tests) is PRESERVED: no new definition is
     retro-attributed to 0.9779; this phase's own analytic sudden-decay
     reference is labeled separately.
  E. Entropy/energy ledger scalars recorded from the producer (SAME_IMPL);
     independent ledger check lives in the Boltzmann cross-validation.

Raw outputs: validation/g6_g8_chain/g8_runs.json
Output: validation/G8_THERMAL_DECAY_VALIDATION_v1.0.json
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ptum_defects import broken_phase_fermion_couplings_from_wilson
from ptum_reheating import (
    REDUCED_PLANCK_MASS_GEV,
    broken_phase_dirac_pair_width,
    chiral_dimension_five_three_body_width,
    reheating_temperature_from_width,
)
from ptum_thermal_history import (
    integrate_thermal_reheating_history,
    radiation_density_sm,
    sm_effective_dof,
    temperature_from_radiation_density,
    temperature_from_entropy_density,
    entropy_density_sm,
)

SCHEMA = "ptum.g8_thermal_decay_validation/v1"
OUT_DIR = Path("validation/g6_g8_chain")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------- independent transcriptions (documented perturbative formulas) ----

def chiral_width_independent(mass: float, coefficient: complex, scale: float,
                             multiplicity: int) -> float:
    """Gamma = N_ch |C|^2 M^3 / (1536 pi^3 Lambda^2)  (own transcription)."""
    c = complex(coefficient)
    return multiplicity * (abs(c) ** 2) * mass ** 3 / (1536.0 * math.pi ** 3 * scale ** 2)


def dirac_pair_width_independent(mass: float, fermion_mass: float,
                                 y_scalar: float, y_pseudo: float,
                                 n_c: int) -> float:
    """Gamma = N_c M/(8pi) [yS^2 beta^3 + yP^2 beta], beta=sqrt(1-4 m_f^2/M^2);
    exactly zero at and below threshold (own transcription)."""
    if mass <= 2.0 * fermion_mass:
        return 0.0
    beta = math.sqrt(1.0 - 4.0 * fermion_mass ** 2 / mass ** 2)
    return n_c * mass / (8.0 * math.pi) * (y_scalar ** 2 * beta ** 3
                                           + y_pseudo ** 2 * beta)


def bisection_invert(f, lo: float, hi: float, target: float, iters: int = 200) -> float:
    """Independent monotone inversion by bisection (geometric midpoints)."""
    for _ in range(iters):
        mid = math.sqrt(lo * hi)
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    checks = {}

    def add(tid, ok, detail):
        checks[tid] = {"pass": bool(ok), "detail": detail}

    # ---- A1. chiral 3-body width grid ----
    chiral_rows = []
    worst_chiral = 0.0
    for mass in (1.0e3, 1.0e6, 1.0e9, 1.0e12):
        for coeff in (0.1 + 0.0j, 0.5 + 0.5j, 1.0 + 0.0j):
            for scale in (1.0e15, 1.0e16):
                for mult in (1, 3, 9):
                    prod = chiral_dimension_five_three_body_width(
                        mass, coeff, scale, channel_multiplicity=mult)
                    mine = chiral_width_independent(mass, coeff, scale, mult)
                    rel = abs(prod - mine) / max(abs(mine), 1e-300)
                    worst_chiral = max(worst_chiral, rel)
                    chiral_rows.append({"M": mass, "C": [coeff.real, coeff.imag],
                                        "Lambda": scale, "mult": mult,
                                        "producer": prod, "independent": mine,
                                        "rel": rel})
    add("T1_chiral_width_independent_match", worst_chiral < 1e-12, worst_chiral)

    # ---- A2. Dirac pair width grid + acceptance shutoff table ----
    pair_rows = []
    worst_pair = 0.0
    for m_f_ratio in (0.0, 0.1, 0.25, 0.45, 0.49, 0.499, 0.5, 0.51, 0.75):
        mass = 1.0e12
        m_f = m_f_ratio * mass
        for y_s, y_p in ((0.01, 0.0), (0.03, 0.02), (0.0, 0.05)):
            prod = broken_phase_dirac_pair_width(mass, m_f, y_s, y_p,
                                                 color_multiplicity=3)
            mine = dirac_pair_width_independent(mass, m_f, y_s, y_p, 3)
            rel = abs(prod - mine) / max(abs(mine), 1e-300) if mine else abs(prod)
            worst_pair = max(worst_pair, rel)
            pair_rows.append({"m_f_over_M": m_f_ratio, "yS": y_s, "yP": y_p,
                              "producer": prod, "independent": mine, "rel": rel})
    add("T2_pair_width_independent_match", worst_pair < 1e-12, worst_pair)

    # acceptance shutoff table reproduction (M=1e12, N_c=3, yS=0.01, yP=0)
    acc_table = {0.00: 1.1937e7, 0.25: 7.7531e6, 0.45: 9.8858e5,
                 0.49: 9.4064e4, 0.50: 0.0}
    shutoff_rows = []
    worst_shutoff = 0.0
    for ratio, recorded in acc_table.items():
        got = dirac_pair_width_independent(1.0e12, ratio * 1.0e12, 0.01, 0.0, 3)
        rel = abs(got - recorded) / max(abs(recorded), 1e-300) if recorded else abs(got)
        worst_shutoff = max(worst_shutoff, rel)
        shutoff_rows.append({"m_f_over_M": ratio, "recorded_GeV": recorded,
                             "independent_GeV": got, "rel": rel})
    # hard threshold behavior
    add("T3_kinematic_shutoff_exact_at_half",
        dirac_pair_width_independent(1.0e12, 0.5e12, 0.01, 0.0, 3) == 0.0
        and dirac_pair_width_independent(1.0e12, 0.6e12, 0.01, 0.0, 3) == 0.0
        and dirac_pair_width_independent(1.0e12, 0.499e12, 0.01, 0.0, 3) > 0.0,
        "zero at/above m_f/M=0.5, positive below")
    add("T4_acceptance_shutoff_table_reproduced", worst_shutoff < 5e-4,
        {"worst_rel": worst_shutoff, "rows": shutoff_rows})

    # ---- B. Wilson matching independence ----
    wilson_rows = []
    worst_wilson = 0.0
    for c_re, c_im in ((0.5, 0.0), (1.0, 0.3), (0.0, 0.8), (-0.7, 0.1)):
        for vev in (246.0, 1.0e12):
            for cutoff in (1.0e15, 1.0e16):
                prod = broken_phase_fermion_couplings_from_wilson(
                    complex(c_re, c_im), vev, cutoff)
                factor = vev / (math.sqrt(2.0) * cutoff)
                mine_s, mine_p = c_re * factor, c_im * factor
                rel = max(abs(prod["scalar_coupling"] - mine_s) / max(abs(mine_s), 1e-300),
                          abs(prod["pseudoscalar_coupling"] - mine_p)
                          / max(abs(mine_p), 1e-300))
                worst_wilson = max(worst_wilson, rel)
                wilson_rows.append({"C": [c_re, c_im], "v": vev, "Lambda": cutoff,
                                    "rel": rel})
    add("T5_wilson_matching_independent_match", worst_wilson < 1e-12, worst_wilson)

    # ---- C. g_* anchors + independent inversions ----
    anchor_checks = []
    for T, want_g, want_gs in ((1.0e5, 106.75, 106.75),
                               (1.0e3, 106.75, 106.75),
                               (1.0e-2, 10.75, 10.75),
                               (1.0e-4, 3.363, 3.909)):
        g, gs = sm_effective_dof(T)
        anchor_checks.append({"T": T, "g_star": g, "g_star_s": gs,
                              "want": [want_g, want_gs],
                              "ok": abs(g - want_g) < 0.05 and abs(gs - want_gs) < 0.05})
    # independent inversions (bisection) vs producer round trips
    inv_rows = []
    worst_inv = 0.0
    for T in (1.0e-2, 1.0, 100.0, 1.0e9):
        rho = radiation_density_sm(T)
        s = entropy_density_sm(T)
        T_rho = bisection_invert(
            lambda t: (math.pi ** 2 / 30.0) * sm_effective_dof(t)[0] * t ** 4,
            1e-14, 1e19, rho)
        T_s = bisection_invert(
            lambda t: (2.0 * math.pi ** 2 / 45.0) * sm_effective_dof(t)[1] * t ** 3,
            1e-14, 1e19, s)
        rel_rho = abs(T_rho - T) / T
        rel_s = abs(T_s - T) / T
        worst_inv = max(worst_inv, rel_rho, rel_s)
        # producer's brentq path
        T_rho_prod = temperature_from_radiation_density(rho)
        T_s_prod = temperature_from_entropy_density(s)
        inv_rows.append({"T": T, "indep_rho_rel": rel_rho, "indep_s_rel": rel_s,
                         "producer_rho_rel": abs(T_rho_prod - T) / T,
                         "producer_s_rel": abs(T_s_prod - T) / T})
    add("T6_gstar_anchors", all(a["ok"] for a in anchor_checks), anchor_checks)
    add("T7_independent_inversions", worst_inv < 1e-6, worst_inv)

    # ---- D. T_var benchmark reproduction + independent ratios ----
    rho0, w_c = 1.0e48, 1.0 / 3.0
    recorded = {-22.0: (1.1598e-2, 10.75), -16.0: (6.8924, 94.43),
                -8.0: (6.3956e4, 106.75), -2.0: (6.5397e7, 106.75),
                2.0: (1.4230e9, None)}
    tvar_rows = []
    worst_tvar = 0.0
    for log_g, (rec_t, rec_g) in recorded.items():
        run = integrate_thermal_reheating_history(
            rho0, 10.0 ** log_g, condensate_equation_of_state=w_c,
            max_efolds=45.0, n_output_points=513)
        t_var = run["t_at_h_equals_gamma_gev"]
        g_at = sm_effective_dof(t_var)[0] if t_var else None
        rel = abs(t_var - rec_t) / rec_t
        worst_tvar = max(worst_tvar, rel)
        tvar_rows.append({
            "log10_gamma": log_g, "recorded_T_var": rec_t, "reproduced_T_var": t_var,
            "rel_vs_recorded": rel,
            "recorded_g_star": rec_g, "reproduced_g_star": g_at,
            "producer_ledger": {
                "max_energy_continuity_relative_residual":
                    run.get("max_energy_continuity_relative_residual"),
                "post_decay_comoving_entropy_drift_relative":
                    run.get("post_decay_comoving_entropy_drift_relative"),
                "post_decay_a3T3_ratio": run.get("post_decay_a3T3_ratio"),
                "post_decay_g_star_s_drop_factor":
                    run.get("post_decay_g_star_s_drop_factor"),
                "bbn_compatible": run.get("bbn_compatible_at_h_equals_gamma"),
            },
        })
    add("T8_tvar_benchmark_reproduced", worst_tvar < 1e-3, worst_tvar)

    # constant-g*=100 reference (log10Gamma=-22)
    # Recorded acceptance reference is ANALYTIC: T_const = T_sudden * f_r^(1/4)
    # with f_r(H=Gamma)=1-e^(-1/2) for w_c=1/3 (documented identity in
    # ptum_reheating_history docstring).  Computed here independently.
    # ALSO: the constant-g* BDF path is exercised and its limitation recorded
    # (see artifact finding; it cannot resolve H=Gamma at Gamma/H0~1e-28 with
    # rho_r0=0 because the terminal completion event fires at the atol floor).
    from ptum_reheating_history import integrate_perturbative_reheating_history
    gamma22 = 1e-22
    run_var = integrate_thermal_reheating_history(
        rho0, gamma22, condensate_equation_of_state=w_c,
        max_efolds=45.0, n_output_points=513)
    t_var = run_var["t_at_h_equals_gamma_gev"]
    g_at_t = sm_effective_dof(t_var)[0]
    t_sudden = reheating_temperature_from_width(gamma22, g_at_t)  # g*(T_var) variant
    t_sudden_g100 = reheating_temperature_from_width(gamma22, 100.0)  # constant-100
    f_r_identity = 1.0 - math.exp(-0.5)
    # recorded T_const(100) = T_sudden(Gamma, g*=100) * f_r(H=Gamma)^(1/4)
    t_const = t_sudden_g100 * f_r_identity ** 0.25
    # observation (NOT a validation - Erratum binding applies):
    t_analytic_g_at_t_variant = t_sudden * f_r_identity ** 0.25
    # constant-g* BDF path (recorded, with limitation)
    import warnings
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        run_const100 = integrate_perturbative_reheating_history(
            rho0, gamma22, condensate_equation_of_state=w_c, g_star=100.0,
            max_efolds=45.0, n_output_points=513)
        const_warnings = [str(w.message) for w in caught]
    h_gamma_evt = (run_const100.get("events") or {}).get("H_equals_Gamma")
    const_bdf_path = {
        "H_equals_Gamma_event": "None" if h_gamma_evt is None else h_gamma_evt,
        "terminated_on": (run_const100.get("integration") or {}).get(
            "termination_message"),
        "final_radiation_fraction": (run_const100.get("reheating_diagnostics") or {}).get(
            "final_radiation_fraction"),
        "cumulative_transfer_fraction": ((run_const100.get("history") or {}).get(
            "cumulative_transfer_fraction") or [None])[-1],
        "warnings": const_warnings[:3],
        "independent_RK4_reference_rho_r_max_normalized": 5.271929630830427e-29,
        "finding": "at Gamma/H_initial~4e-28 with rho_r0=0 the BDF path's terminal "
                   "completion event fires at the atol=1e-12 numerical floor "
                   "(rho_r inflated to ~1e-12 vs independent RK4 ~5e-29; overflow "
                   "warning observed) -> H=Gamma event never recorded. The recorded "
                   "T_const(100) acceptance number is the ANALYTIC sudden-decay x "
                   "f_r^(1/4) identity, not this path. Status: PRODUCER_PATH_"
                   "LIMITATION at extreme Gamma/H0 (documented, not hidden).",
    }
    ratio = t_var / t_const
    scaling = (100.0 / g_at_t) ** 0.25
    # THIS phase's own sudden-decay analytic reference (labeled; NOT a
    # retro-definition of the recorded 0.9779 ratio - see Erratum binding)
    t_sudden = reheating_temperature_from_width(gamma22, sm_effective_dof(t_var)[0])
    ratio_checks = {
        "class": "SIMC reproduction + IN independent arithmetic",
        "T_var": t_var, "T_const_g100": t_const,
        "T_var_over_T_const": ratio,
        "recorded_ratio": 1.7078,
        "ratio_rel_vs_recorded": abs(ratio - 1.7078) / 1.7078,
        "scaling_expectation_(100/g*)^(1/4)": scaling,
        "recorded_scaling": 1.746,
        "T_sudden_decay_this_phase_reference_gstar_at_Tvar": t_sudden,
        "T_var_over_T_sudden_gstar_at_Tvar": t_var / t_sudden,
        "T_sudden_gstar100": t_sudden_g100,
        "T_const_g100_formula": "T_sudden(Gamma,g*=100)*(1-e^(-1/2))^(1/4)",
        "observation_Tvar_over_Tanalytic_gstar_at_Tvar_variant":
            t_var / t_analytic_g_at_t_variant,
        "observation_note": "this variant numerically equals the Erratum 0.9779 "
                            "ratio (rel ~1.5e-5) but the acceptance's intended "
                            "T_var_analytic definition is not established by "
                            "source/tests -> RECORDED AS OBSERVATION ONLY, not a "
                            "validation (Erratum binding honored).",
        "erratum_binding": "T_var/T_var_analytic=0.9779 has NO reference defined in "
                           "source/tests (Erratum 2026-12-22); this phase does NOT "
                           "re-derive or re-validate it; the sudden-decay number above "
                           "is a separate, explicitly labeled reference.",
        "plus_70p8pct_arithmetic": ratio - 1.0,
    }
    add("T9_ratio_vs_recorded_1p7078",
        abs(ratio - 1.7078) / 1.7078 < 5e-3, ratio)

    # ---- E. Wilson/provenance classification + missing list ----
    missing = [
        "Wilson coefficients derived from the PTUM fundamental action (EXTERNAL "
        "inputs today; matching relation is tree-level DERIVED)",
        "RGE running of Gamma(T) / Wilson matrices (scan uses constant Gamma)",
        "table-based lattice-QCD equation of state (tanh parameterization only)",
        "self-consistent temperature-dependent particle masses",
        "thermal blocking/enhancement and inverse decays",
        "Higgs-portal pair production in the bath",
        "coupled energy partition beyond condensate->radiation transfer",
        "nonperturbative preheating contribution",
        "G6 -> G8 automated transfer (see G6_G8_TRANSFER_AUDIT_v1.0.json)",
    ]

    result = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "checks": checks,
        "all_checks_pass": all(c["pass"] for c in checks.values()),
        "chiral_width_grid": {"rows": chiral_rows, "worst_rel": worst_chiral,
                              "class": "IN (independent transcription; formula itself "
                                       "CONDITIONAL - Wilson coefficient EXTERNAL)"},
        "pair_width_grid": {"rows": pair_rows, "worst_rel": worst_pair,
                            "class": "IN (independent transcription)"},
        "acceptance_shutoff_table": {"rows": shutoff_rows,
                                     "inferred_coupling": "yS=0.01, yP=0 (documented: "
                                     "reproduces recorded values to <5e-4)",
                                     "class": "SIMC reproduction + IN transcription"},
        "wilson_matching": {"rows": wilson_rows, "worst_rel": worst_wilson,
                            "class": "IN",
                            "classification_of_inputs": {
                                "wilson_coefficient": "EXTERNAL",
                                "higgs_vev": "EXTERNAL",
                                "cutoff": "EXTERNAL",
                                "matching_relation": "DERIVED (tree level)",
                                "derivation_from_PTUM_action": "MISSING"}},
        "gstar": {"anchors": anchor_checks, "inversions": inv_rows,
                  "classification": "CALIBRATED (tanh steps to standard asymptotes; "
                                    "NOT lattice-QCD data)"},
        "tvar_benchmark": {"rows": tvar_rows, "worst_rel_vs_recorded": worst_tvar,
                           "ratio_checks": ratio_checks, "class": "SIMC reproduction"},
        "entropy_energy_ledgers": {
            "class": "SAME_IMPL (producer scalars recorded; independent ledger check "
                     "in BOLTZMANN_CROSS_VALIDATION_v1.0.json)",
            "values_from_tvar_runs": [r["producer_ledger"] for r in tvar_rows]},
        "constant_gstar_bdf_path": const_bdf_path,
        "missing": missing,
        "boundaries": {"gate5": "NOT MET", "stage5": "CLOSED", "pr36": "OPEN",
                       "gate6": "NOT MET", "gate8": "PARTIAL (no status change)"},
    }
    out = Path("validation/G8_THERMAL_DECAY_VALIDATION_v1.0.json")
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=float),
                   encoding="utf-8")
    raw = OUT_DIR / "g8_runs.json"
    raw.write_text(json.dumps({
        "schema": "ptum.g8_runs_raw/v1",
        "generated_utc": result["generated_utc"],
        "chiral_width_grid": chiral_rows,
        "pair_width_grid": pair_rows,
        "acceptance_shutoff_table": shutoff_rows,
        "wilson_matching": wilson_rows,
        "tvar_benchmark": tvar_rows,
        "ratio_checks": ratio_checks,
    }, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({
        "all_pass": result["all_checks_pass"],
        "checks": {k: v["pass"] for k, v in checks.items()},
        "worst_chiral": worst_chiral, "worst_pair": worst_pair,
        "worst_shutoff_rel": worst_shutoff, "worst_tvar_rel": worst_tvar,
        "ratio": ratio, "scaling": scaling,
        "sha256": sha256_file(str(out)),
        "raw_sha256": sha256_file(str(raw)),
    }, indent=1, default=float))
    return 0 if result["all_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
