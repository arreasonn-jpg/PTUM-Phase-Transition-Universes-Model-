#!/usr/bin/env python3
"""v2.3 §8 — the branch decision, and the G6/G8 consequence.

The decision is derived from the three evidence artefacts of the package, not asserted:

* ``INITIAL_STATE_CONSTRUCTION_v2.3.json`` — verdict ``HADAMARD_FAILED`` for the state actually used
  in v2.1/v2.2, with the order-4 and order-6 controls convergent, so the failure is a property of the
  state and not of the test;
* ``ASYMPTOTIC_OBSERVABLE_v2.3.json`` — class ``NO_ASYMPTOTIC_OUT_STATE``, the five quantities
  evaluated separately, and the endpoint term preserved;
* ``REPRODUCTION_v2.3.json`` — the v2.2 numbers reproduce, the tooling defect D1 and the two findings
  F1/F2 stand.

Branch A is excluded because no asymptotic out-state exists. Branch B is retained for the *finite*
object, exactly as in v2.2, and is not promoted. Branch C is chosen for the *physical* observable,
because neither of the two conditions that would make a finite number physical holds: the state used
is not Hadamard, and no asymptotic region exists. No relic prediction is issued.

Output: ``G6_G8_PHYSICAL_DECISION_v2.3.json``
"""
from __future__ import annotations

import hashlib
import json

import ptum_v2_common as C
import ptum_v23_lib as V


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(name: str) -> dict:
    return json.loads((V.ROOT / name).read_text())


def main() -> int:
    rep = load("REPRODUCTION_v2.3.json")
    had = load("INITIAL_STATE_CONSTRUCTION_v2.3.json")
    obs = load("ASYMPTOTIC_OBSERVABLE_v2.3.json")

    verdict = had["hadamard_verdict"]["verdict"]
    out_class = obs["out_state_class"]
    ladder = had["test_T_energy_channel"]["ladder"]
    five = obs["section_6_five_quantities"]
    with_numbers = [n for n, v in five.items() if isinstance(v["value"], dict)]
    without_numbers = [n for n, v in five.items() if v["value"] == "NO_NUMBER"]

    branch_a_blockers = {
        "hadamard_verdict": verdict,
        "out_state_class": out_class,
        "out_state_detail": obs["section_4_out_state_search"]["class_reading"],
        "reason": "branch A requires an asymptotic particle number defined on a Hadamard state; "
                  "neither condition holds",
    }
    payload = {
        "schema": "ptum.hadamard_asymptotic_observable.g6_g8_decision/v2.3",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "boundaries": C.BOUNDARIES,
        "decision": {
            "branch": "C",
            "statement":
                "No physically well-defined particle number is obtainable on this background as "
                "formulated. Not because no UV definition can be written — section 3 exhibits "
                "states that are Hadamard to order 8 and pass the cutoff-ladder test — but because "
                "(i) the state actually used in v2.1/v2.2 is measurably not Hadamard, (ii) no "
                "asymptotic out-state exists within the integrated window, and (iii) the "
                "renormalised energy density therefore has no value.",
            "why_not_A": branch_a_blockers,
            "why_not_B_alone": "branch B described the *finite* object correctly and that part "
                               "stands: a prescription-dependent finite-time number exists and is "
                               "reported as such. It cannot be promoted to a physical observable "
                               "because the two conditions that would make it one — a Hadamard "
                               "state and an asymptotic region — both fail, so the physical "
                               "question is answered C, not B",
            "branch_B_object_retained": {
                "what": "the instantaneous occupation in a stated adiabatic reference, with the "
                        "window and the reference order quoted",
                "status": "explicitly conditional, never a universal relic prediction, never handed "
                          "to G8 as verified input",
                "where": "ASYMPTOTIC_OBSERVABLE_v2.3.json section 6 item 1",
            },
            "evidence": {
                "hadamard": {"verdict": verdict,
                             "producer_plateau_increment": ladder["producer_v21_v22"][
                                 "min_abs_increment_above_32"],
                             "order_4_increment": ladder["adiabatic_4"][
                                 "max_abs_increment_above_32"],
                             "order_6_increment": ladder["adiabatic_6"][
                                 "max_abs_increment_above_32"],
                             "reading": "the prepared state's excess energy grows as log(Lambda); "
                                        "the order-4 and order-6 states converge, so Hadamard "
                                        "states are constructible and the failure is specific to "
                                        "the state used"},
                "out_state": {"class": out_class,
                              "k_above_which_adiabatic_at_end":
                                  obs["section_4_out_state_search"]["adiabaticity_and_growth"][
                                      "k_above_which_eps1_below_1e-2_at_t_end"],
                              "reading": obs["section_4_out_state_search"]["conditional_note"]},
                "quantities": {"with_numbers": with_numbers,
                               "without_numbers": without_numbers},
                "reproduction": {"certification_all_pass": rep["certification_all_pass"],
                                 "findings": rep["findings"],
                                 "reading": "the v2.2 numbers reproduce; the tooling defect D1 and "
                                            "the two findings F1/F2 are disclosed rather than "
                                            "overwritten"},
            },
            "consequences": {
                "g6_relic_prediction": "NOT_AVAILABLE",
                "g8_physical_relic_chain": "OPEN",
                "input_handed_to_g8": None,
                "why": "G6 needs the asymptotic number (item 2) and the renormalised energy density "
                       "(item 4). Neither exists: no out-state, and no Hadamard state to define the "
                       "subtraction. Handing G8 a finite-time, prescription-dependent number would "
                       "violate the brief",
                "missing_physics": [
                    "a Hadamard initial state of adiabatic order >= 4 actually used in the "
                    "production run, with its fourth-order subtraction implemented",
                    "a background whose history is static or adiabatic at both ends, so that an "
                    "out-vacuum exists and the Bogoliubov coefficients are window independent",
                    "a renormalisation prescription for the energy density with fixed finite parts "
                    "(once the Hadamard state exists) and a demonstration that the produced "
                    "spectrum is integrable against the geometric counterterms",
                    "a relic calculation that takes the asymptotic number, not the instantaneous "
                    "one, into the freeze-out equation",
                ],
                "what_theory_development_would_have_to_show": "that the PTUM background admits a "
                                                              "Hadamard state at the production "
                                                              "epoch and an asymptotic region after "
                                                              "it; neither is a numerical question",
            },
        },
        "gates": {
            "gate_5": "NOT MET", "stage_5": "CLOSED", "stage_5_simulation_run": False,
            "gate_6": "NOT MET", "gate_8": "OPEN",
            "maturity_percent": 87.5, "maturity_status": "HOLD", "maturity_delta": 0.0,
            "gate_advancement_claimed": False, "maturity_credit_claimed": False,
            "reason": "v2.3 is a negative/diagnostic result. A failed Hadamard test, a null "
                      "out-state search and a withdrawn hypothesis earn no gate or maturity credit",
        },
        "pr36": "OPEN", "pr36_merged": False, "pr37": "DRAFT",
        "benchmark": {"target": "Omega h^2 = 0.12", "used": False,
                      "any_parameter_fitted": False,
                      "external_inputs_used": [],
                      "external_inputs_note": "omega_res, m_chi, bare Wilson coefficients were not "
                                              "used by any v2.3 computation; all v2.3 numbers come "
                                              "from the model background and the mode equations"},
        "evidence": {
            "sources": {name: {"sha256": sha256(V.ROOT / name),
                               "certification_all_pass": load(name).get(
                                   "certification_all_pass")}
                        for name in ("REPRODUCTION_v2.3.json",
                                     "INITIAL_STATE_CONSTRUCTION_v2.3.json",
                                     "ASYMPTOTIC_OBSERVABLE_v2.3.json")},
        },
        "run_directly_reproducible_with": [
            "PYTHONPATH=. python ptum_v23_reproduce.py",
            "PYTHONPATH=. python ptum_v23_hadamard.py",
            "PYTHONPATH=. python ptum_v23_observables.py",
            "PYTHONPATH=. python ptum_v23_report.py",
            "PYTHONPATH=. python ptum_v23_decision.py",
            "PYTHONPATH=. python ptum_v23_manifest.py",
        ],
        "final_scientific_principle": "a finite particle number is not thereby unique; a Hadamard "
                                      "initial state is not thereby an asymptotic out-state; an "
                                      "out-state is not thereby a validated relic chain. v2.3 "
                                      "proves the first link fails and the second link is absent",
    }
    sha = V.write23("G6_G8_PHYSICAL_DECISION_v2.3.json", payload)
    print(json.dumps({"branch": payload["decision"]["branch"],
                      "hadamard": verdict, "out_state": out_class,
                      "g6": "NOT_AVAILABLE", "g8": "OPEN", "sha": sha}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
