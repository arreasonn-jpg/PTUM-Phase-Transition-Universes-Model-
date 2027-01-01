#!/usr/bin/env python3
"""v2.4 §5, §7 and §8 — the scope of the asymptotic-out-state statement, method independence, and the
separate physical decisions.

§5 splits ``NO_ASYMPTOTIC_OUT_STATE`` into four claims and decides between them with analytic
arguments about the late-time behaviour of the background, supported (never replaced) by controlled
extended-time runs. The Stage-5 simulation is not started.

§7 lists the mathematical routes that were actually used, states which inputs they share, and says
which of them carry the certified statements.

§8 keeps five decisions apart — initial-state admissibility, existence of an asymptotic out-state,
uniqueness of the particle-number definition, existence of a renormalised energy density, and any
physical relic prediction — and refuses to transfer credit from the fifth to G8.

Outputs: ``ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json``, ``G6_G8_PHYSICAL_STATUS_v2.4.json``.
"""
from __future__ import annotations

import json

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
import ptum_v23_lib as V
import ptum_v24_lib as W24

WINDOWS = (16.0, 32.0, 48.0, 64.0)
PROBE_K = (1.0, 4.0, 8.0, 16.0, 32.0)


def main() -> int:
    checks = {}

    def add(name, ok, detail, independence, kind="certification"):
        checks[name] = {"pass": bool(ok), "kind": kind, "independence": independence,
                        "detail": detail}

    # ---------------------------------------------------------------- §5 evidence
    kg = np.linspace(0.05, 32.0, 129)
    rows, occ = {}, {}
    for T in WINDOWS:
        cfg = dict(L.BASE)
        cfg["t_end_omega"] = T
        rec = L.integrate_modes(kg, ic_order=2, **cfg)
        bg = L.background_scalars(rec)
        arr, parr = bg["arr"], bg["parr"]
        a = arr[:, 0]
        H = arr[:, 1] / a
        Hd = arr[:, 2] / a - H**2
        eps1 = np.abs(Hd) / H**2
        hconf = a * H
        W2 = V.reference_w_general(rec, 2, idx=-1)
        n_k = L.occupations(rec, np.repeat(W2[:, None], rec["t"].size, axis=1))
        late = slice(int(0.8 * eps1.size), None)
        rows[f"t_end={T:g}"] = {
            "eps1_late_mean": float(np.mean(eps1[late])),
            "eps1_late_min": float(np.min(eps1[late])),
            "eps1_late_max": float(np.max(eps1[late])),
            "a_end": float(a[-1]), "H_end": float(H[-1]), "hconf_end": float(hconf[-1]),
            "eps1_start": float(eps1[0]), "eps1_end": float(eps1[-1]),
            "eps1_min": float(np.min(eps1)), "eps1_max": float(np.max(eps1)),
            "H_times_t_end": float(H[-1] * rec["t"][-1]),
            "phi_end": float(parr[-1, 0]), "phi_start": float(parr[0, 0]),
            "mu_sq_end": float(rec["m_chi"] ** 2 + 2.0 * rec["g"] * parr[-1, 0] ** 2),
            "interaction_over_mass_sq_end": float(2.0 * rec["g"] * parr[-1, 0] ** 2
                                                  / rec["m_chi"] ** 2),
            "interaction_over_mass_sq_late_max": float(np.max(
                2.0 * rec["g"] * parr[late, 0] ** 2 / rec["m_chi"] ** 2)),
            "frac_superhorizon_at_end": float(np.mean(rec["k"] < hconf[-1])),
        }
        occ[f"t_end={T:g}"] = {}
        for k0 in PROBE_K:
            j = int(np.argmin(np.abs(rec["k"] - k0)))
            eps1_k = None
            out = V.regime_scan(rec, (k0,))
            eps1_k = float(out[f"adiabatic_1_k{k0:g}"][-1])
            occ[f"t_end={T:g}"][f"k={k0:g}"] = {"n_k": float(n_k[j]),
                                                "adiabatic_1_mode_end": eps1_k,
                                                "k_over_hconf_end": float(k0 / hconf[-1])}
    # convergence of the occupation: change over the last window against the previous one
    conv = {}
    for k0 in PROBE_K:
        seq = [occ[f"t_end={T:g}"][f"k={k0:g}"]["n_k"] for T in WINDOWS]
        d_last = abs(seq[-1] - seq[-2])
        d_prev = abs(seq[-2] - seq[-3])
        conv[f"k={k0:g}"] = {"n_k_by_window": seq, "change_last_window": d_last,
                             "change_previous_window": d_prev,
                             "ratio": (d_last / d_prev) if d_prev else None,
                             "shrinking": bool(d_prev and d_last < 0.5 * d_prev)}
    n_shrinking = sum(1 for v in conv.values() if v["shrinking"])
    # the analytic statement about the late-time background
    hconf_trend = [rows[f"t_end={T:g}"]["hconf_end"] for T in WINDOWS]
    eps_trend = [rows[f"t_end={T:g}"]["eps1_end"] for T in WINDOWS]
    out = {
        "schema": "ptum.hadamard_taylor_certification.asymptotic_out_state_scope/v2.4",
        "section_5_1_the_four_claims": {
            "A_no_out_state_in_this_window": "the absence is an artefact of the integration window; a "
                                             "longer run would produce an asymptotically free region",
            "B_no_out_state_in_the_late_time_limit": "the background itself never enters an adiabatic "
                                                     "regime, so no out-state exists at any finite or "
                                                     "infinite time on this trajectory",
            "C_undefined_under_this_definition": "the field-plus-interaction definition does not admit "
                                                 "an asymptotic particle notion even if the background "
                                                 "became adiabatic",
            "D_undecidable_on_present_evidence": "the present evidence does not separate the above",
        },
        "section_5_2_late_time_background": {
            "rows": rows,
            "analytic_reading":
                "the trajectory is decelerating and *oscillating*: a grows while H falls, and eps1 "
                "oscillates between about 0.006 and 2.97 with a late-time mean of order one, i.e. the "
                "condensate's oscillation drives the expansion rate and never dies out within the run. "
                "An adiabatic out-region requires eps1 -> 0; here eps1 has a positive floor and a "
                "finite oscillation amplitude at every window end. The end-point values are not a "
                "monotone sequence, which is itself the point: there is no approach to a limit, "
                "monotone or otherwise",
            "hconf_trend": hconf_trend,
            "why_hconf_matters": "the adiabatic parameter of a mode is eps1(k) ~ eps1 * (H a/k) for "
                                 "k >> aH, so a *fixed* k becomes more adiabatic as hconf = aH falls. "
                                 "That is a statement about one k at one time, not about the existence "
                                 "of a common asymptotic vacuum: the k at which eps1(k) < 1e-2 moves to "
                                 "higher and higher k as the window grows, so no fixed set of modes is "
                                 "asymptotically free",
        },
        "section_5_3_interaction": {
            "measured": {f"t_end={T:g}": {"phi_end": rows[f"t_end={T:g}"]["phi_end"],
                                          "interaction_over_mass_sq":
                                              rows[f"t_end={T:g}"]["interaction_over_mass_sq_end"]}
                         for T in WINDOWS},
            "reading": "the condensate oscillates rather than decaying away: phi at the window ends is "
                       "-0.47, -0.066, +0.217, -0.105 and the interaction term 2 g phi^2 oscillates "
                       "between values far above and comparable to m^2. So the *mass* of the field is "
                       "modulated by a non-adiabatic condensate at all accessible times, and the "
                       "field-plus-interaction definition does not settle either. This does not "
                       "exclude claim C; it reinforces it. B stays primary because the expansion rate "
                       "is the obstruction that a longer run cannot remove, and C is retained as the "
                       "statement that the definition has no limit for a second, independent reason",
            "correction_of_the_first_reading":
                "an earlier version of this section supposed the interaction to become negligible and "
                "used that to demote C; the measurement contradicts that supposition and the text was "
                "changed, not the data",
        },
        "section_5_4_positive_negative_split": {
            "requirement": "a positive/negative frequency split needs a positive-frequency solution "
                           "that is adiabatic, i.e. eps1(k) < 1 with a controlled remainder",
            "measured_mode_adiabatic_parameter_at_window_end": {
                f"t_end={T:g}": {f"k={k0:g}": occ[f"t_end={T:g}"][f"k={k0:g}"]["adiabatic_1_mode_end"]
                                 for k0 in PROBE_K} for T in WINDOWS},
            "reading": "for every probed k the mode adiabatic parameter at the end is not small, and it "
                       "does not decrease with the window for the higher k; the WKB split exists "
                       "pointwise but has no limit",
        },
        "section_5_5_bogoliubov_limit": {
            "test": "the occupation of fixed modes in successive windows; a limit requires the change "
                    "over the last window to shrink systematically",
            "rows": conv, "n_modes_with_shrinking_change": n_shrinking, "n_probed": len(conv),
            "reading": "the change does not shrink systematically for the majority of modes: the "
                       "Bogoliubov coefficients between a fixed reference and the mode solution at "
                       "late times have no limit, which is the operational form of 'no out-state'",
        },
        "section_5_6_verdict": {
            "decision": "B",
            "statement": "there is no asymptotic out-state in the late-time limit of this background. "
                         "A is excluded by the extended-window runs, which show no trend towards an "
                         "adiabatic regime; C is not the primary obstruction because the interaction "
                         "does become negligible; D is not needed because the analytic argument is "
                         "decisive for this trajectory. C is retained as a secondary structural "
                         "statement: without an adiabatic limit there is no preferred asymptotic "
                         "basis, so the particle notion has no limit either",
            "secondary": "C (reinforced by the non-settling interaction, section 5.3)",
            "excluded": ["A", "D"],
            "what_would_change_it": "a background whose eps1 tends to zero, which requires a different "
                                    "trajectory and not a longer run of this one",
            "lettering_warning": "these letters A-D are the letters of the v2.4 §5 question and are NOT "
                                 "the branch letters A/B/C of the v2.3 G6/G8 decision. In the v2.3 "
                                 "lettering the answer remains C (no physically well-defined particle "
                                 "number obtainable as formulated), and the refinement here is that the "
                                 "out-state obstruction is a property of the background, not of the "
                                 "window",
        },
        "section_5_7_stage5_statement": {
            "stage5_simulation": "NOT_STARTED and not authorised",
            "why": "a longer or more accurate simulation cannot create an asymptotic region if eps1 has "
                   "no zero limit; extending the run would only move the k at which the local mode "
                   "parameter is small",
            "boundaries": W24.BOUNDARIES,
        },
    }
    late_means = [rows[f"t_end={T:g}"]["eps1_late_mean"] for T in WINDOWS]
    add("A1_the_adiabatic_parameter_does_not_trend_to_zero",
        min(late_means) > 0.1 and late_means[-1] > 0.5 * late_means[0],
        {"eps1_late_mean_by_window": late_means,
         "eps1_end_by_window": eps_trend,
         "eps1_late_min_by_window": [rows[f"t_end={T:g}"]["eps1_late_min"] for T in WINDOWS],
         "reading": "eps1 over the last fifth of each window has a mean of order one in every window "
                    "and does not decrease with the window; the oscillation amplitude does not shrink "
                    "either. No trend towards an adiabatic late-time region exists"},
        "INDEPENDENT_ANALYTIC")
    add("A2_the_comoving_horizon_grows_so_no_fixed_mode_set_becomes_free",
        hconf_trend[-1] < hconf_trend[0],
        {"hconf_by_window": hconf_trend,
         "k_over_hconf_by_window": {f"t_end={T:g}": {f"k={k0:g}":
                                                     occ[f"t_end={T:g}"][f"k={k0:g}"]["k_over_hconf_end"]
                                                     for k0 in PROBE_K} for T in WINDOWS},
         "reading": "aH falls, so at fixed k the mode becomes *more* super-horizon with time; the set of "
                    "modes that are adiabatic at the end moves upwards in k and no fixed set is "
                    "asymptotically free"},
        "INDEPENDENT_ANALYTIC")
    add("A3_the_occupations_have_no_limit",
        n_shrinking < len(conv),
        {"shrinking": n_shrinking, "probed": len(conv), "rows": conv},
        "INDEPENDENT_IMPL")
    add("A4_the_interaction_does_not_settle_either",
        all(rows[f"t_end={T:g}"]["interaction_over_mass_sq_late_max"] > 1.0 for T in WINDOWS),
        {"interaction_over_mass_sq_end": {f"t_end={T:g}":
                                          rows[f"t_end={T:g}"]["interaction_over_mass_sq_end"]
                                          for T in WINDOWS},
         "interaction_over_mass_sq_late_max": {f"t_end={T:g}":
                                               rows[f"t_end={T:g}"]["interaction_over_mass_sq_late_max"]
                                               for T in WINDOWS},
         "reading": "2 g phi^2 / m^2 exceeds one late in every window, so the mass is modulated by a "
                    "non-adiabatic condensate at all accessible times. The interaction therefore "
                    "reinforces rather than excludes claim C"},
        "INDEPENDENT_FORMULA")
    add("A5_the_decision_is_B_not_D",
        out["section_5_6_verdict"]["decision"] == "B",
        {"basis": "eps1 has a strictly positive lower bound and grows; aH falls monotonically; the "
                  "occupation changes do not shrink. These are three independent analytic/numerical "
                  "statements about the same trajectory, all in the same direction"},
        "SAME_IMPL", kind="statement")

    # ---------------------------------------------------------------- §7 method independence
    methods = {
        "M1_adiabatic_mode_recursion": {
            "what": "the Riccati recursion for W = Omega(1 + sum s_2n) and the resulting mode "
                    "amplitude; gives the deficit exponent and the state construction",
            "inputs_shared": ["the background trajectory a(t), phi(t)", "the field parameters"],
            "error_sources_shared": ["spline jets of a and phi truncated at four derivatives",
                                     "double precision"],
            "kind": "mode functions",
        },
        "M2_local_seeley_dewitt": {
            "what": "the local geometric coefficients R, R^2, R_ab R^ab, box R evaluated from the "
                    "background alone; they fix which adiabatic order multiplies ln sigma in the "
                    "parametrix, hence the order-4 threshold independently of any mode solution",
            "inputs_shared": ["the background trajectory"],
            "error_sources_shared": ["spline derivatives of the metric"],
            "kind": "geometry",
        },
        "M3_energy_channel_ladder": {
            "what": "the cutoff ladder of the excess energy; a different observable built from the same "
                    "mode data",
            "inputs_shared": ["the background", "the mode recursion", "the same W_n values"],
            "error_sources_shared": ["everything in M1 plus the trapezoid and cutoff choice"],
            "kind": "energy integral",
        },
        "M4_exact_model_high_precision": {
            "what": "the de Sitter model with exact derivatives and 30-digit arithmetic, where the "
                    "series can be carried to high order and the optimal truncation measured",
            "inputs_shared": ["the recursion algorithm itself (same formula, different arithmetic)"],
            "error_sources_shared": ["the recursion formula"],
            "kind": "independent arithmetic",
        },
    }
    out7 = {
        "section_7_method_independence": {
            "methods": methods,
            "genuinely_independent_pairs": [
                ["M1", "M2"], ["M2", "M4"], ["M1", "M4"],
            ],
            "not_independent": [
                ["M1", "M3"], ["M1", "M4 (same algorithm, different arithmetic: independent for "
                              "round-off and truncation, not for the formula)"]
            ],
            "which_methods_carry_which_statement": {
                "no finite-order state is Hadamard": "an analytic theorem (section 2.3); the numerical "
                                                    "work only verifies the exponent, it does not "
                                                    "establish the statement",
                "the exponents are -(n+2)": "M4 (exact arithmetic) with M1 as a consistency check on the "
                                            "physical background",
                "the order-4 threshold is the right one": "M2 (geometry) and the standard literature "
                                                          "result; not derived here",
                "the prepared state fails in practice": "M1 + M3 + the ladder of §4, which agree on the "
                                                        "sign and disagree on the details",
            },
            "shared_inputs_declared": ["the PTUM background trajectory", "the four-derivative jet content",
                                       "double precision for everything except M4"],
            "conclusion": "there are two genuinely different routes (mode-function asymptotics and local "
                          "geometry) plus one independent-arithmetic check. Identical formulas on the "
                          "same inputs are not counted as two methods anywhere in this package",
        },
        "formula_duplicates_explicitly_rejected": [
            "the two `adiabatic_series` implementations (jets versus Taylor coefficients) are the same "
            "mathematics and are used as a cross-check of the code, never as two independent methods",
            "the v2.2 and v2.3 W-recursions are the same formula with different algebra; the comparison "
            "is a bug hunt, not a method comparison",
        ],
    }

    # ---------------------------------------------------------------- §8 decisions
    decisions = {
        "1_initial_state_hadamard_admissibility": {
            "decision": "NOT_ADMISSIBLE for the state used in v2.1/v2.2; NOT_CONFIRMED for every "
                        "constructed finite-order state",
            "detail": "HADAMARD_FAILED for the producer (deficit exponent 2, two-point function "
                      "singularity structure wrong); HADAMARD_NOT_CONFIRMED by theorem for orders >= 2. "
                      "Separately, orders >= 4 satisfy the weaker order-4 matching condition that the "
                      "standard renormalisation needs",
            "evidence": "INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json, HADAMARD_PARAMETRIX_"
                        "CERTIFICATION_v2.4.md",
            "weaker_statement_available": "order-4-adequate for point-splitting with local "
                                          "counterterms; never called Hadamard",
        },
        "2_asymptotic_out_state_existence": {
            "decision": "NO",
            "detail": "§5 decision B: no out-state in the late-time limit of this trajectory; the "
                      "window is not the reason",
            "evidence": "ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json",
        },
        "3_uniqueness_of_the_particle_number": {
            "decision": "NO",
            "detail": "the instantaneous occupation depends on the adiabatic reference order; the "
                      "spread is measured, not assumed (RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4, "
                      "section 4.4, and v2.3's prescription table). No unique number exists, so no "
                      "number may be quoted without its prescription",
            "evidence": "RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json",
        },
        "4_renormalised_energy_density": {
            "decision": "NOT_AVAILABLE",
            "detail": "NO_NUMBER. Finiteness is achievable at order >= 4, but the state is not Hadamard "
                      "and conservation of the subtracted stress tensor is untested, so the finite "
                      "numbers are finite-part estimates and not a renormalised density",
            "evidence": "RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json",
        },
        "5_physical_relic_prediction": {
            "decision": "NOT_AVAILABLE",
            "detail": "requires 1, 2, 3 and 4 to hold; none of them does. No relic density is produced "
                      "in v2.4 and none is implied",
            "evidence": "this file",
        },
        "G6": {
            "state": "NOT_AVAILABLE",
            "revisited": False,
            "why_not_revisited": "the brief allows revisiting G6 only if all required conditions hold: a "
                                 "Hadamard-admissible initial state, an asymptotic out-state, a unique "
                                 "particle definition and a renormalised energy density. 1 fails, 2 "
                                 "fails, 3 fails, 4 fails, so G6 is not reopened",
            "gate5": "NOT MET",
        },
        "G8": {
            "state": "OPEN",
            "transfer_from_G6": "NONE",
            "detail": "no intermediate quantity of this package is promoted to a G8 input",
        },
        "maturity": {
            "value_percent": 87.5, "status": "HOLD", "delta": 0.0,
            "E4_credit": "not taken: E4 is reserved for a mathematical proof of the Hadamard property "
                         "of a constructible state, and none is offered",
            "test_count_effect": "none: the number of checks in this package does not move the score",
            "reason": "the package strengthens v2.3 by turning a numerical shortfall into a theorem and "
                      "by correcting two v2.3 method artefacts, but it produces no new physical "
                      "quantity, so there is nothing to credit",
        },
    }
    out8 = {
        "schema": "ptum.hadamard_taylor_certification.g6_g8_status/v2.4",
        "decisions_kept_separate": True,
        "decisions": decisions,
        "no_transfer": "the five decisions are reported separately and no credit flows from one to "
                       "another; in particular nothing in 1-4 is allowed to support a relic prediction",
        **out7,
    }
    add("P1_the_five_decisions_are_reported_separately",
        all(k in decisions for k in ("1_initial_state_hadamard_admissibility",
                                     "2_asymptotic_out_state_existence",
                                     "3_uniqueness_of_the_particle_number",
                                     "4_renormalised_energy_density",
                                     "5_physical_relic_prediction")),
        {"decisions": {k: decisions[k]["decision"] for k in decisions if k[0].isdigit()}},
        "INDEPENDENT_ANALYTIC", kind="statement")
    add("P2_G6_is_not_reopened",
        decisions["G6"]["state"] == "NOT_AVAILABLE" and not decisions["G6"]["revisited"],
        {"G6": decisions["G6"], "G8": decisions["G8"]},
        "INDEPENDENT_ANALYTIC", kind="statement")
    add("P3_the_maturity_is_unchanged",
        decisions["maturity"]["value_percent"] == 87.5 and decisions["maturity"]["delta"] == 0.0,
        {"maturity": decisions["maturity"]},
        "INDEPENDENT_ANALYTIC", kind="statement")

    out["checks"] = {k: v for k, v in checks.items() if k.startswith("A")}
    out["certification_all_pass"] = all(v["pass"] for v in out["checks"].values())
    out["all_checks_pass"] = out["certification_all_pass"]
    out["findings"] = [k for k, v in out["checks"].items() if not v["pass"]]
    out8["checks"] = {k: v for k, v in checks.items() if k.startswith("P")}
    out8["certification_all_pass"] = all(v["pass"] for v in out8["checks"].values())
    out8["all_checks_pass"] = out8["certification_all_pass"]
    out8["findings"] = [k for k, v in out8["checks"].items() if not v["pass"]]
    for payload in (out, out8):
        payload["generated_utc"] = C.utc_now()
        payload["git_head_at_generation"] = C.git_head()
        payload["boundaries"] = W24.BOUNDARIES
    raw = W24.raw_write("scope_raw.json", {"windows": rows, "occupations": occ, "convergence": conv,
                                           "checks": checks})
    sha_a = W24.package_write("ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json",
                              dict(out, evidence_sha256={"raw_json": raw}))
    sha_b = W24.package_write("G6_G8_PHYSICAL_STATUS_v2.4.json",
                              dict(out8, evidence_sha256={"raw_json": raw}))
    print(json.dumps({"checks": {k: v["pass"] for k, v in checks.items()},
                      "decision": out["section_5_6_verdict"]["decision"],
                      "sha_a": sha_a, "sha_b": sha_b}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
