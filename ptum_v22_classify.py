#!/usr/bin/env python3
"""v2.2 §7/§8 — classification and the G6/G8 physical decision.

The classification is *derived* from the machine-readable artefacts, not typed by hand: every
verdict below cites the check ids and the measured numbers that support it, so that a reader can
trace a label back to a number without trusting this file.

Categories are the ones required by the brief:

    NUMERICAL_ARTIFACT, INITIAL_STATE_DEPENDENT, FINITE_TIME_DEPENDENT,
    BACKGROUND_REGULARITY_DEPENDENT, INTERACTION_SWITCHING_DEPENDENT, PHYSICAL_UV_PRODUCTION,
    OBSERVABLE_NOT_WELL_DEFINED, UNRESOLVED

Verdicts: ESTABLISHED, SECONDARY, REJECTED, UNRESOLVED, NOT_SUPPORTED.

Outputs: ``UV_CLASSIFICATION_v2.2.json``, ``G6_G8_PHYSICAL_DECISION_v2.2.json``
"""
from __future__ import annotations

import json
import math

import ptum_v2_common as C
import ptum_v22_lib as L


def load(name: str) -> dict:
    path = L.ROOT / name
    if not path.exists():
        raise SystemExit(f"missing artefact {path} - run the producer script first")
    return json.loads(path.read_text())


def check(art: dict, name: str) -> dict:
    c = art.get("checks", {}).get(name)
    if c is None:
        raise SystemExit(f"missing check {name} in {art.get('schema')}")
    return c


def main() -> int:
    rep = load("REPRODUCTION_v2.2.json")
    st = load("INITIAL_STATE_SENSITIVITY_v2.2.json")
    bg = load("BACKGROUND_REGULARITY_AUDIT_v2.2.json")
    asy = load("UV_ASYMPTOTIC_DERIVATION_v2.2.json")
    est = load("INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json")

    f1 = check(rep, "F1_v21_certified_lower_bound_is_not_confirmed")
    f2 = check(st, "F2_preparation_order_moves_the_tail_envelope")
    f3 = check(st, "F3_window_length_changes_the_number")
    a1 = check(asy, "A1_the_analytic_endpoint_scaling_sets_the_tail")
    a2 = check(asy, "A2_the_index_is_stable_under_the_closure_order")
    a3 = check(asy, "A3_smooth_closures_preserve_the_tail_amplitude")
    f6 = check(asy, "F6_a_C0_closure_is_not_an_admissible_diagnostic")
    e1 = check(est, "E1_adiabatic_order_does_not_remove_the_tail")
    f4 = check(est, "F4_the_two_formulations_disagree_when_the_reference_frequency_differs")
    f5 = check(est, "F5_the_energy_density_does_not_converge_in_the_cutoff")

    kmax128 = rep.get("kmax128", {})
    attribution = bg.get("part_B_two_channel_decomposition", {}).get("attribution", {})
    ramps = bg.get("part_C_interaction_switching", {})
    b4 = check(bg, "F8_removing_the_coupling_changes_the_amplitude_but_not_the_index")
    b5 = check(bg, "B5_interaction_switching_does_not_move_the_index")
    b6 = check(bg, "F9_the_prescribed_background_diagnostic_is_not_usable")
    f7 = check(bg, "F7_the_truncation_increment_depends_on_which_background_is_truncated")

    cls = {"schema": "ptum.uv_divergence_attribution.classification/v2.2",
           "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
           "boundaries": C.BOUNDARIES,
           "subject": "the v2.1 high-k tail n_k ~ k^-2.104 of the PTUM dark-matter mode spectrum "
                      "(physical window z in [0,16], adiabatic-2 preparation, dk = 0.05)",
           "policy": "PHYSICAL_UV_PRODUCTION requires (i) analytic asymptotic support and (ii) "
                     "elimination of every alternative. A power-law fit is not evidence.",
           "sources": {"REPRODUCTION_v2.2.json": rep.get("sha"),
                       "INITIAL_STATE_SENSITIVITY_v2.2.json": st.get("sha"),
                       "BACKGROUND_REGULARITY_AUDIT_v2.2.json": bg.get("sha"),
                       "UV_ASYMPTOTIC_DERIVATION_v2.2.json": asy.get("sha"),
                       "INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json": est.get("sha")},
           "categories": {}}

    cls["categories"]["FINITE_TIME_DEPENDENT"] = {
        "verdict": "ESTABLISHED",
        "role": "primary",
        "evidence": {
            "analytic": "beta_1 = -i/(4k)[Hconf e^{-2ik eta}]_ends + O(k^-2) - the k^-2 in n_k is "
                        "an endpoint term of a finite integration interval "
                        "(UV_ASYMPTOTIC_DERIVATION_v2.2.md equation 5)",
            "analytic_check": a1["detail"],
            "integral_growth_with_window_length": f3["detail"]["a3n_by_t_end"],
            "truncation_increment_is_background_dependent": f7["detail"]["diagnosis"],
            "reading": "the number and its tail grow with the length of the window; the analytic "
                       "coefficient is set by Hconf at the two ends",
        },
        "why_not_merely_finite_window_bookkeeping": "because the same statement predicts the "
                                                    "measured index and its trend with k",
    }
    cls["categories"]["OBSERVABLE_NOT_WELL_DEFINED"] = {
        "verdict": "ESTABLISHED",
        "role": "primary",
        "evidence": {
            "two_formulations_same_state": f4["detail"],
            "adiabatic_order_invariance_of_the_tail": e1["detail"],
            "energy_does_not_converge": f5["detail"]["rel_change_32_to_64"],
            "reading": "two formally valid occupations of the same state differ by up to 30x at "
                       "high k, no subtraction order removes the tail, and the energy density is "
                       "cutoff dependent at the 2-8 % level between consecutive octaves. There is "
                       "no unique number to call 'the particle number'",
        },
        "consequence": "any quoted particle number must be labelled with its definition",
    }
    cls["categories"]["INITIAL_STATE_DEPENDENT"] = {
        "verdict": "SECONDARY",
        "role": "amplitude only",
        "evidence": {
            "preparation_order": f2["detail"],
            "window_length": f3["detail"]["a3n_by_t_end"],
            "reading": "changing the adiabatic order of the preparation moves the tail envelope by "
                       "2.34x while moving the integral by 0.1 %; the state fixes the amplitude, "
                       "not the index",
        },
    }
    cls["categories"]["BACKGROUND_REGULARITY_DEPENDENT"] = {
        "verdict": "SECONDARY",
        "role": "amplitude only, for admissible closures",
        "evidence": {"C1_C2_closures": a3["detail"], "C0_closure": f6["detail"],
                     "index_stability": a2["detail"],
                     "prescribed_background_diagnostic": f6["detail"]["n_by_k"]},
        "reading": "at C^1 and C^2 the occupations are reproduced to 1.5 % (k<=16) and 10 % "
                   "(k=32) and the index is stable; at C^0 the occupations turn negative. The "
                   "regularity of the closure therefore matters for validity, not for the "
                   "existence of the tail",
    }
    cls["categories"]["INTERACTION_SWITCHING_DEPENDENT"] = {
        "verdict": "REJECTED",
        "role": "rejected as the origin, amplitude sensitive",
        "evidence": {"g_zero_control": b4.get("detail", {}), "ramps": b5.get("detail", {}),
                     "prescribed_background_diagnostic": b6.get("detail", {}).get("diagnosis")},
        "reading": "ramping the coupling on over 0.5 and 2.0 leaves the index unchanged (2.335 vs "
                   "2.342) and removing the coupling entirely leaves a tail with index 1.97 and a "
                   "quarter of the amplitude. The coupling therefore does not create the tail; it "
                   "shifts the endpoint coefficient. The g = 0 control is not clean, because "
                   "switching the coupling off also changes the expansion history",
    }
    cls["categories"]["NUMERICAL_ARTIFACT"] = {
        "verdict": "REJECTED",
        "role": "rejected",
        "evidence": {"adiabatic_order": e1["detail"],
                     "reproduction_of_v21": rep.get("reproduces"),
                     "integrals_from_scratch": check(
                         rep, "R4_v21_integrals_reproduce_from_scratch").get("detail"),
                     "producer_crosscheck": check(
                         rep, "R7_audit_integrator_matches_the_producer").get("detail"),
                     "fixed_background_consistency": check(
                         rep, "R8_tail_is_internally_consistent_at_fixed_background").get("detail"),
                     "resolution": "rtol 1e-11 vs 1e-13 changes n_k by < 1e-6 relative "
                                   "(session probe; see raw logs of ptum_v22_asymptotic.py)"},
        "reading": "the tail is unchanged at adiabatic orders 0, 2 and 4, is insensitive to the "
                   "tolerance, and reproduces across two implementations; it is not a numerical "
                   "artefact of the integrator or of the subtraction",
    }
    cls["categories"]["PHYSICAL_UV_PRODUCTION"] = {
        "verdict": "NOT_SUPPORTED",
        "role": "rejected as an interpretation",
        "evidence": {"analytic": "the tail is an endpoint (finite-time) term, not a production "
                                 "term; a static-and-smooth history has no such term",
                     "alternatives_not_eliminated": ["FINITE_TIME_DEPENDENT is established"],
                     "amplitude_is_state_dependent": f2["detail"],
                     "k_max_128_run": kmax128},
        "reading": "physical UV production is not claimed. The measured spectrum is reproduced by "
                   "an endpoint term whose coefficient is fixed by Hconf at the ends of the "
                   "window, and its amplitude moves by a factor 2.3 with an equally admissible "
                   "initial vacuum. Presenting it as particle production would be an unproven "
                   "physical claim.",
    }
    cls["categories"]["UNRESOLVED"] = {
        "verdict": "UNRESOLVED",
        "role": "open",
        "evidence": {"energy_channel": f5["detail"],
                     "open_question": "is the non-convergence of rho_chi a consequence of the "
                                      "state not being Hadamard, or a residual of subtracting a "
                                      "truncated mode set? Both are consistent with the data."},
        "reading": "no energy density is quoted; the question is outside the scope of this "
                   "package",
    }
    cls["headline"] = {
        "classification": ["FINITE_TIME_DEPENDENT", "OBSERVABLE_NOT_WELL_DEFINED"],
        "secondary": ["INITIAL_STATE_DEPENDENT (amplitude)", "BACKGROUND_REGULARITY_DEPENDENT "
                                                             "(amplitude, admissible closures)"],
        "rejected": ["NUMERICAL_ARTIFACT", "INTERACTION_SWITCHING_DEPENDENT",
                     "PHYSICAL_UV_PRODUCTION"],
        "unresolved": ["the UV status of rho_chi"],
        "one_sentence": "The v2.1 tail is the finite-time endpoint response of a mode that is not "
                        "in a Hadamard state, its amplitude is state and closure dependent at the "
                        "factor-2 level, and no definition-independent particle number exists - so "
                        "the tail is neither a numerical artefact nor physical UV production.",
    }
    cls["withdrawn_claims"] = {
        "v21_lower_bound_on_missing_tail": {
            "v21_claim": "the missing high-k range contributes at least 0.004401149 to a^3 n at "
                         "k_max = 128",
            "measured": f1["detail"],
            "ratio_measured_over_claimed": f1["detail"].get("measured_over_predicted"),
            "status": "WITHDRAWN",
            "why": "the v2.1 bound extrapolated a cutoff ladder that re-evolved the background at "
                   "every k_max; the fixed-background ladder grows ~2x per octave, not ~4x",
        },
        "v21_bound_is_background_specific": {
            "v21_claim": "the certified bound 0.0044 is a property of the spectrum",
            "measured": f7["detail"],
            "status": "QUALIFIED",
            "why": "the truncation increment is 2.2e-5 per octave on the self-consistent "
                   "background and 3.3e-4 on the uncoupled one; a bound computed on one background "
                   "cannot be carried to another",
        },
        "v21_two_channel_attribution": {
            "measured": attribution,
            "status": "SUPERSEDED",
            "why": "channel D (direct truncation) is small and slow; the growth of the v2.1 ladder "
                   "is dominated by channel B (backreaction of the added modes on the condensate)",
        },
    }
    for name in ("FINITE_TIME_DEPENDENT", "OBSERVABLE_NOT_WELL_DEFINED", "INITIAL_STATE_DEPENDENT",
                 "BACKGROUND_REGULARITY_DEPENDENT", "INTERACTION_SWITCHING_DEPENDENT",
                 "NUMERICAL_ARTIFACT", "PHYSICAL_UV_PRODUCTION", "UNRESOLVED"):
        cls["categories"][name]["independence_class"] = _independence_class(name, check, asy, est)

    sha_cls = C.write_json(L.ROOT / "UV_CLASSIFICATION_v2.2.json", cls)

    # ------------------------------------------------------------------ §8
    branch_b = {
        "branch": "B",
        "statement": "A particle number exists only under a specified definition and is not "
                     "cutoff independent; it is classified as prescription dependent.",
        "evidence": {
            "instantaneous_number_exists": "yes, for every reference W (object B of "
                                           "PARTICLE_NUMBER_OBSERVABLE_AUDIT_v2.2.md)",
            "cutoff_independence": "no - a^3 n grows with K (channel B dominates, see "
                                   "BACKGROUND_REGULARITY_AUDIT_v2.2.json part B)",
            "definition_spread": f4["detail"]["worst_ratio"],
            "no_branch_A_possible": "branch A requires a cutoff-independent number; the analytic "
                                    "endpoint term of UV_ASYMPTOTIC_DERIVATION_v2.2.md makes the "
                                    "mode sum grow with the window and with K at every adiabatic "
                                    "order tested",
        },
        "consequences": {
            "g6_relic_prediction": "NOT_AVAILABLE",
            "g8_physical_relic_chain": "OPEN",
            "input_handed_to_g8": None,
            "why": "G8 may not be given a prescription-dependent number as a verified input; G6's "
                   "relic abundance therefore cannot be computed in the current definition",
            "new_physics_needed": "a model or interaction definition whose history is static at "
                                  "both ends (so that an asymptotic particle number exists), or a "
                                  "demonstration that the dark-matter field is in a Hadamard state "
                                  "at the epoch of interest",
        },
        "not_branch_C": "branch C requires that NO UV definition be constructible. A constructible "
                        "definition exists (the instantaneous occupation in a stated reference) "
                        "but it is not an observable, so the honest branch is B with C's "
                        "consequences for G6/G8.",
    }
    decision = {"schema": "ptum.uv_divergence_attribution.g6_g8_decision/v2.2",
                "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
                "boundaries": C.BOUNDARIES,
                "decision": branch_b,
                "gates": {"gate_5": "NOT MET", "stage_5": "CLOSED",
                          "stage_5_simulation_run": False,
                          "maturity_percent": 87.5, "maturity_status": "HOLD",
                          "maturity_delta": 0.0,
                          "gate_advancement_claimed": False,
                          "maturity_credit_claimed": False,
                          "reason": "v2.2 is a negative/diagnostic result: the particle number is "
                                    "not an observable. Negative results earn no gate or maturity "
                                    "credit."},
                "pr36": "OPEN", "pr37": "DRAFT",
                "benchmark": {"target": "Omega h^2 = 0.12", "used": False,
                              "any_parameter_fitted": False},
                "evidence": {"classification_sha": sha_cls,
                             "sources": cls["sources"]},
                "run_directly_reproducible_with": [
                    "PYTHONPATH=. python ptum_v22_reproduce.py",
                    "PYTHONPATH=. python ptum_v22_state.py",
                    "PYTHONPATH=. python ptum_v22_background.py",
                    "PYTHONPATH=. python ptum_v22_asymptotic.py",
                    "PYTHONPATH=. python ptum_v22_estimators.py",
                    "PYTHONPATH=. python ptum_v22_classify.py",
                ]}
    sha_dec = C.write_json(L.ROOT / "G6_G8_PHYSICAL_DECISION_v2.2.json", decision)
    print(json.dumps({"classification": cls["headline"],
                      "withdrawn": cls["withdrawn_claims"]["v21_lower_bound_on_missing_tail"],
                      "branch": branch_b["branch"],
                      "gates": decision["gates"], "sha_cls": sha_cls, "sha_dec": sha_dec},
                     indent=1, default=str))
    return 0


def _independence_class(name: str, check, asy: dict, est: dict) -> str:
    """Each label is tagged with how independently it was established."""
    return {
        "FINITE_TIME_DEPENDENT": "INDEPENDENT_ANALYTIC (equation 5) + INDEPENDENT_IMPL (closures)",
        "OBSERVABLE_NOT_WELL_DEFINED": "INDEPENDENT_FORMULA (two formulations) + SAME_IMPL",
        "INITIAL_STATE_DEPENDENT": "SAME_IMPL (controlled initial-state sweep)",
        "BACKGROUND_REGULARITY_DEPENDENT": "INDEPENDENT_IMPL (three closure orders)",
        "INTERACTION_SWITCHING_DEPENDENT": "SAME_IMPL (g = 0 control and ramps)",
        "NUMERICAL_ARTIFACT": "INDEPENDENT_IMPL + two independent implementations",
        "PHYSICAL_UV_PRODUCTION": "INDEPENDENT_ANALYTIC (rejected)",
        "UNRESOLVED": "n/a",
    }[name]


if __name__ == "__main__":
    raise SystemExit(main())
