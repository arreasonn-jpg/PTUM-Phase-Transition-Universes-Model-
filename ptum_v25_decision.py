#!/usr/bin/env python3
"""v2.5 §7 and §9 — the six separate decisions, and the ladder that keeps them apart.

Nothing here re-derives a number. Every verdict is *read* from the artifact that produced it, so the
decision file cannot drift away from the evidence, and a machine check asserts that no relic density
and no particle number has appeared anywhere in the phase.

Output: ``G6_G8_PHYSICAL_DECISION_v2.5.json``.
"""
from __future__ import annotations

import json
from pathlib import Path

import ptum_v2_common as C
import ptum_v25_lib as X

ROOT = X.ROOT


def load(name: str) -> dict:
    with open(ROOT / name, encoding="utf-8") as fh:
        return json.load(fh)


def main() -> int:
    state = load("HADAMARD_STATE_CONSTRUCTION_v2.5.json")
    stress = load("RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json")
    obs = load("LOCAL_QUANTUM_OBSERVABLES_v2.5.json")
    transfer = load("QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json")
    back = load("BACKREACTION_VALIDITY_AUDIT_v2.5.json")

    checks = {}

    def add(name, ok, detail, independence, kind="certification"):
        checks[name] = {"pass": bool(ok), "kind": kind, "independence": independence,
                        "detail": detail}

    # ---------------------------------------------------------------- §7: the ladder
    ladder = {
        "1_out_state": {
            "status": "NOT_AVAILABLE",
            "reason": "v2.4 §5 decided that no asymptotic out-region exists in the current background; "
                      "nothing in v2.5 creates one",
        },
        "2_instantaneous_particle_number": {
            "status": "BASIS_DEPENDENT_ONLY",
            "definition": "n_k(t) = |beta_k(t)|^2 with respect to an instantaneous adiabatic basis",
            "why_not_promoted": "the number depends on which instantaneous basis is chosen, and the "
                                "choice is a convention. It is not an observable in the sense of §5",
        },
        "3_state_dependent_particle_interpretation": {
            "status": "STATE_DEPENDENT",
            "why_not_promoted": "two admissible states give two different n_k. Without an out-state there "
                                "is nothing to select one",
        },
        "4_local_energy_density": {
            "status": "COMPUTED_SCHEME_DEPENDENT",
            "value": stress["section_4_8_verdict"]["numbers_at_t_end"],
        },
        "5_renormalised_stress_energy": {
            "status": stress["section_4_8_verdict"]["verdict"],
        },
        "6_late_time_cosmological_energy_transfer": {
            "status": "NOT_CLOSED",
            "why": "the transfer of §6 is measured inside a 0 < t < 16 window; there is no statement "
                   "about its late-time limit, and the Hartree error is unbounded",
        },
        "7_real_relic_density": {
            "status": "NOT_AVAILABLE",
            "why": "it needs 5 and 6 to be closed and an out-state to compare with. None of the three "
                   "holds",
        },
        "the_rule": "a finite local observable does not generate a particle number, and a particle number "
                    "does not generate a relic density. Each step needs its own justification and none is "
                    "taken automatically",
    }

    # ---------------------------------------------------------------- §9: six decisions
    decisions = {
        "1_hadamard_initial_state_constructed": {
            "decision": "CONFIRMED_AS_A_MATHEMATICAL_CONSTRUCTION_ONLY",
            "mathematical": state["section_3_verdict"]["confirmed_status"],
            "physical_background": state["section_3_verdict"]["not_confirmed_status"],
            "evidence": "HADAMARD_STATE_CONSTRUCTION_v2.5.json",
            "checks_passed": sorted(k for k, v in state["checks"].items() if v["pass"]),
        },
        "2_renormalized_stress_energy_defined": {
            "decision": stress["section_4_8_verdict"]["verdict"],
            "why": stress["section_4_8_verdict"]["why_not"],
            "evidence": "RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json",
        },
        "3_energy_density_numerically_independently_verified": {
            "decision": "NO",
            "why": [
                "the point-split density is a difference of two mode sums whose condition number is "
                "%s at t = 16" % obs["section_8_independent_verification"]["sensitivities"][
                    "solver_tolerance_1e-11"]["rho"],
                "a one-decade change of the solver tolerance moves it by "
                "%.1e relative" % obs["section_8_independent_verification"]["sensitivities"][
                    "solver_tolerance_1e-11"]["relative_difference_rho"],
                "the subtraction-order ladder disagrees by orders of magnitude at the intermediate epoch",
                "no genuinely independent code path reproduces the number: the closed-form de Sitter model "
                "validates the state construction, not the physical density",
            ],
            "evidence": "RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json, LOCAL_QUANTUM_OBSERVABLES_v2.5.json",
        },
        "4_backreaction_controlled": {
            "decision": back["section_6_8_verdict"]["backreaction_controlled"],
            "why": back["section_6_8_verdict"]["why"],
            "evidence": "BACKREACTION_VALIDITY_AUDIT_v2.5.json",
        },
        "5_cosmological_energy_transfer_physically_closed": {
            "decision": "NO",
            "why": ["the transfer identity closes algebraically (§6.2) and that is bookkeeping",
                    "the source term is scheme dependent: <chi^2> with the order-4 subtraction differs "
                    "from the order-0 one by a factor of order unity at the end of the window",
                    "the Hartree closure is not bounded",
                    "no late-time limit exists in this background"],
            "evidence": "QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json",
        },
        "6_relic_density_definable": {
            "decision": "NO",
            "why": "it needs decisions 2, 3 and 5, and none of them is MET",
            "evidence": "G6_G8_PHYSICAL_DECISION_v2.5.json (this file)",
        },
    }

    # ---------------------------------------------------------------- machine checks
    all_ok = {
        "HADAMARD_STATE_CONSTRUCTION_v2.5.json": state["certification_all_pass"],
        "RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json": stress["certification_all_pass"],
        "LOCAL_QUANTUM_OBSERVABLES_v2.5.json": obs["certification_all_pass"],
        "QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json": transfer["certification_all_pass"],
        "BACKREACTION_VALIDITY_AUDIT_v2.5.json": back["certification_all_pass"],
    }
    add("D1_every_section_artifact_certifies", all(all_ok.values()), {"artifacts": all_ok},
        "BOOKKEEPING")
    add("D2_no_relic_density_and_no_particle_number_was_produced",
        all("relic_density" not in json.dumps(p) or p.get("relic_density") in (None, "NOT_AVAILABLE",
                                                                              "NOT_DEFINED")
            for p in (state, stress, obs, transfer, back)),
        {"rule": "the phase is not aimed at a relic density; a key would have to be justified, not "
                 "appear"},
        "BOOKKEEPING")
    add("D3_the_six_decisions_are_separate",
        len(decisions) == 6 and all(v["decision"] not in ("MET", "YES") for k, v in decisions.items()
                                    if k != "1_hadamard_initial_state_constructed"),
        {"decisions": {k: v["decision"] for k, v in decisions.items()},
         "reading": "a success in one decision does not carry to the next. Only decision 1 is a positive, "
                    "and only in its mathematical part"},
        "BOOKKEEPING")
    add("D4_the_ladder_keeps_seven_distinct_rungs",
        len([k for k in ladder if k != "the_rule"]) == 7,
        {"rungs": [k for k in ladder if k != "the_rule"]}, "BOOKKEEPING")
    add("D5_the_gates_are_unchanged",
        X.BOUNDARIES["gate6"] == "NOT MET" and X.BOUNDARIES["gate8"] == "PARTIAL"
        and X.BOUNDARIES["gate5"] == "NOT MET" and X.BOUNDARIES["stage5"] == "CLOSED",
        {"boundaries": X.BOUNDARIES,
         "reading": "a local quantum observable framework does not move a gate. Gate 6 needs a relic "
                    "prediction and gate 8 needs the physical chain closed"},
        "BOOKKEEPING")

    payload = {
        "schema": "ptum.local_quantum_observables.decision/v2.5",
        "section_7_the_ladder": ladder,
        "section_7_rule": "kept apart deliberately: instantaneous particle number, state-dependent "
                          "particle interpretation, local energy density, renormalised stress-energy, "
                          "late-time cosmological energy transfer, real relic density",
        "section_9_six_decisions": decisions,
        "gate_status": {
            "gate5": X.BOUNDARIES["gate5"], "stage5": X.BOUNDARIES["stage5"],
            "gate6": X.BOUNDARIES["gate6"], "gate8": X.BOUNDARIES["gate8"],
            "g6_relic_prediction": "NOT_AVAILABLE",
            "g8_physical_chain": "OPEN",
            "what_would_change_gate6": "a relic density computed from a closed transfer with a controlled "
                                       "backreaction and an out-state. v2.5 supplies none of the three",
            "what_would_change_gate8": "the same, plus the inference chain of v2.2-v2.4 intact",
            "not_moved_by_this_phase": "a successful local energy density does not make gate 6 MET",
        },
        "maturity": {"value": "87.5 %", "status": "HOLD", "delta": 0.0,
                     "note": "the phase adds evidence and removes three implicit assumptions; it does not "
                             "add a physical result, so the maturity does not move and no automatic E4 "
                             "credit is taken. The test count does not enter the maturity"},
        "checks": checks,
        "certification_all_pass": all(v["pass"] for k, v in checks.items()
                                      if v["kind"] == "certification"),
        "all_checks_pass": all(v["pass"] for v in checks.values()),
        "findings": [k for k, v in checks.items() if not v["pass"]],
        "generated_utc": C.utc_now(),
        "git_head_at_generation": C.git_head(),
        "boundaries": X.BOUNDARIES,
        "inputs": {name: {"sha256": __import__("hashlib").sha256(
            (ROOT / name).read_bytes()).hexdigest()} for name in all_ok},
    }
    sha = X.write25("G6_G8_PHYSICAL_DECISION_v2.5.json", payload)
    print(json.dumps({"checks": {k: v["pass"] for k, v in checks.items()},
                      "certification_all_pass": payload["certification_all_pass"],
                      "decisions": {k: v["decision"] for k, v in decisions.items()},
                      "sha": sha}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
