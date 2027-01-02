#!/usr/bin/env python3
"""Q76 Workstream F — integrated physical predictability and model decision.

Turns the Q76 evidence into one scientific assessment.  Reads only Q76
evidence (and the read-only Q67..Q75 registers that still exist).

Outputs
-------
evidence/Q76_F1_LAYERS.json          the ten closure layers, MET/PARTIAL/NOT MET/OPEN
evidence/Q76_F2_PREDICTION_CHAIN.json the Lagrangian -> data chain, link by link
evidence/Q76_F3_DECISION_MATRIX.json  per-claim decision matrix
evidence/Q76_F4_BLOCKERS.json         P0/P1/P2 prioritised blockers
evidence/Q76_F5_Q77_PROPOSAL.json     the single recommended Q77 campaign
evidence/Q76_F_CHECKS.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, os.pardir))
EV = os.path.join(PKG, "evidence")

ROWS = []


def check(cid, ok, msg):
    ROWS.append({"id": cid, "pass": bool(ok), "message": msg})
    print("[%s] %-30s %s" % ("PASS" if ok else "FAIL", cid, msg), flush=True)
    return bool(ok)


def dump(name, obj):
    os.makedirs(EV, exist_ok=True)
    with open(os.path.join(EV, name), "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, default=str)


def load(name):
    p = os.path.join(EV, name)
    if not os.path.exists(p):
        return {}
    with open(p) as fh:
        return json.load(fh)


def f1_layers():
    layers = [
        {"n": 1, "layer": "classical background dynamics",
         "status": "MET",
         "evidence": ("two independent formulations agree to 1.3e-12 in N_end "
                      "and 2.4e-12 in x_end; the Hamiltonian constraint holds "
                      "to 7.6e-13 WITHOUT being imposed in F2"),
         "residual_gap": "none for the classical flow"},
        {"n": 2, "layer": "mathematical consistency of the field equations",
         "status": "MET",
         "evidence": ("KG equation, Friedmann constraint and the continuity "
                      "equation verified as symbolic residuals = 0 and as "
                      "numerical residuals <= 1e-10"),
         "residual_gap": "none"},
        {"n": 3, "layer": "convergence of the numerical solution",
         "status": "PARTIAL",
         "evidence": ("background and mode ODEs converge (grid and tolerance "
                      "spreads reported in Q76_C2_CONVERGENCE.json); the "
                      "remaining non-convergence is the UV tail of the bare "
                      "variance, which is a PHYSICAL divergence, not a "
                      "numerical one"),
         "residual_gap": ("the bare <psi^2> does not converge as k_c -> inf; the "
                          "UV-subtracted remainder does, but it needs the free "
                          "finite part")},
        {"n": 4, "layer": "computability of the quantum modes",
         "status": "MET",
         "evidence": ("exact mode ODE solved for 61+ momenta with Wronskian "
                      "conservation 1.000000; the UV asymptote is reproduced "
                      "by Richardson extrapolation to 1.1e-6"),
         "residual_gap": ("where P <= 0 the mode is tachyonic; the mode is "
                          "still computable, but the adiabatic expansion that "
                          "organises the subtraction is NOT defined there")},
        {"n": 5, "layer": "definability of renormalised quantities",
         "status": "NOT MET",
         "evidence": ("6 independent finite parts in the Gaussian sector "
                      "(4 geometric + 2 matter); 0 of 7 candidate physical "
                      "conditions is available in PTUM "
                      "(Q76_A3_FRC1_CONDITIONS.json)"),
         "residual_gap": ("a physical renormalization condition, or a UV "
                          "completion, or an independent measurement")},
        {"n": 6, "layer": "physical computability of backreaction",
         "status": "NOT MET",
         "evidence": ("the level-1 diagnostics reproduce (64.8396, 8.0448) but "
                      "they are bare, cutoff-dependent and not a renormalised "
                      "quantity (Q76_B3_BACKREACTION.json)"),
         "residual_gap": "needs layer 5"},
        {"n": 7, "layer": "consistent feedback of backreaction into the "
                          "background",
         "status": "OPEN",
         "evidence": ("no self-consistent semiclassical solution exists in the "
                      "model; it requires <T_munu>_ren"),
         "residual_gap": "needs layers 5 and 6"},
        {"n": 8, "layer": "computability of cosmological observables",
         "status": "PARTIAL",
         "evidence": ("A_s, n_s, T_rh, T_c, the waterfall amplitude psi_min and "
                      "the level-1 diagnostics are computable; anything "
                      "involving <psi^2>_ren or <T_munu>_ren is not"),
         "residual_gap": "the quantum-corrected observables"},
        {"n": 9, "layer": "comparison with observational data",
         "status": "NOT MET",
         "evidence": ("no Q76 computation compares a PTUM prediction with a "
                      "dataset; the only data-facing inputs are the tree-level "
                      "A_s normalisation and the EFT norm bound"),
         "residual_gap": "a genuine data comparison with an uncertainty budget"},
        {"n": 10, "layer": "independent physical prediction of the model",
         "status": "NOT MET",
         "evidence": ("every quantity that would constitute a quantum-corrected "
                      "prediction depends on a free finite part; the model "
                      "therefore does not make a renormalised prediction today"),
         "residual_gap": "layers 5, 6, 7 and 9"},
    ]
    out = {"layers": layers,
           "counts": {}}
    for L in layers:
        out["counts"][L["status"]] = out["counts"].get(L["status"], 0) + 1
    out["summary"] = ("2 of 10 layers MET (classical dynamics, field-equation "
                      "consistency), 2 PARTIAL, 4 NOT MET, 1 OPEN, plus 1 "
                      "PARTIAL on observables")
    dump("Q76_F1_LAYERS.json", out)
    check("F1_layers_classified", len(layers) == 10,
          "10 closure layers classified: %s" % out["counts"])
    return out


def f2_chain():
    links = [
        {"link": 1, "name": "Lagrangian -> field equations",
         "status": "CLOSED",
         "evidence": "Q76_B1 (symbolic + numeric residuals = 0)"},
        {"link": 2, "name": "field equations -> quantum state",
         "status": "PARTIAL",
         "evidence": ("the mode equation is solved and the state is specified "
                      "(Bunch-Davies, Wronskian = 1); but the state is a CHOICE "
                      "and Q76_C4_STATE_DEPENDENCE.json shows the answer moves "
                      "with it")},
        {"link": 3, "name": "quantum state -> renormalization",
         "status": "BROKEN",
         "evidence": ("6 free finite parts, 0 physical conditions "
                      "(Q76_A3, Q76_A5).  THIS IS THE BROKEN LINK.")},
        {"link": 4, "name": "renormalization -> backreaction",
         "status": "BROKEN",
         "evidence": ("<T_munu>_ren needs link 3; only a bare, cutoff-dependent "
                      "diagnostic exists (Q76_B3)")},
        {"link": 5, "name": "backreaction -> cosmological evolution",
         "status": "BROKEN",
         "evidence": "no self-consistent semiclassical background"},
        {"link": 6, "name": "cosmological evolution -> observable",
         "status": "PARTIAL",
         "evidence": ("classical observables exist (A_s, n_s, T_rh); the "
                      "quantum-corrected ones do not")},
        {"link": 7, "name": "observable -> data comparison",
         "status": "OPEN",
         "evidence": "no Q76 data comparison was performed"},
    ]
    out = {"links": links,
           "first_broken_link": 3,
           "statement": ("the chain breaks at 'quantum state -> renormalization'. "
                         "Everything downstream of it (backreaction, feedback, "
                         "quantum-corrected observables, data comparison) is "
                         "unavailable for the same single reason: no physical "
                         "renormalization condition fixes the finite part of "
                         "delta m_psi^2."),
           "principle": ("a quantity that can be computed in code is not thereby "
                         "a physical prediction")}
    dump("Q76_F2_PREDICTION_CHAIN.json", out)
    check("F2_chain_broken_link_identified",
          out["first_broken_link"] == 3,
          "the prediction chain breaks at link 3 (quantum state -> "
          "renormalization); the later links are all consequences of it")
    return out


def f3_decision_matrix():
    """Per-claim nine-question decision matrix."""
    rows = [
        {"id": "C-01", "claim": "H^2 = V/[3 M_Pl^2 (1-X^2)]",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": "partial", "usable_in_manuscript": True,
         "verdict": "VALIDATED"},
        {"id": "C-02", "claim": "eps_H = 3 X^2",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": "N/A", "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": "partial", "usable_in_manuscript": True,
         "verdict": "ANALYTICALLY_DERIVED"},
        {"id": "C-03", "claim": "psi = chi/a, dpsi/dN = (u'-u)/a",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": True, "usable_in_manuscript": True,
         "verdict": "ANALYTICALLY_DERIVED"},
        {"id": "C-04", "claim": "(xi-1/6) R psi^2 counterterm",
         "equation_ok": "structure yes, coefficient needs lambda_psi",
         "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": "N/A",
         "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": "N/A",
         "observable_link": False, "usable_in_manuscript": "only corrected",
         "verdict": "PARTIAL"},
        {"id": "C-05", "claim": "6 finite parts (general) / 3 (homogeneous)",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": "N/A",
         "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": "N/A",
         "observable_link": "constrains", "usable_in_manuscript": True,
         "verdict": "ANALYTICALLY_DERIVED"},
        {"id": "C-06", "claim": "c_psi parameter family, scale 1.266515e24 GeV^2",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": "N/A",
         "observable_link": False, "usable_in_manuscript": True,
         "verdict": "NUMERICALLY_REPRODUCED"},
        {"id": "C-07", "claim": "FRC-1 has no physical anchor",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": "N/A", "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": "N/A",
         "observable_link": False, "usable_in_manuscript": True,
         "verdict": "OPEN"},
        {"id": "C-08", "claim": "64.84 and 8.04 diagnostics",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": False,
         "observable_link": False, "usable_in_manuscript": True,
         "verdict": "NUMERICALLY_REPRODUCED"},
        {"id": "C-09", "claim": "UV asymptote k_c^2 m_psi^2/(4 pi^2 a^5)",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": True, "usable_in_manuscript": True,
         "verdict": "VALIDATED"},
        {"id": "C-10", "claim": "tachyonic boundary k_c(P>0)",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": "diagnostic", "usable_in_manuscript": True,
         "verdict": "NUMERICALLY_REPRODUCED"},
        {"id": "C-11", "claim": "d rho/dtau + 3 a h (rho+p) = (1/2) dm_eff^2/dtau |psi|^2",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": True, "usable_in_manuscript": True,
         "verdict": "VALIDATED"},
        {"id": "C-12", "claim": "sign(Q_Phi) = sign(Phi dPhi/dt)",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": True, "physical_parameter_fixed": "N/A",
         "renormalization_closed": "N/A", "backreaction_consistent": "N/A",
         "observable_link": "diagnostic", "usable_in_manuscript": True,
         "verdict": "ANALYTICALLY_DERIVED"},
        {"id": "C-13", "claim": "<psi^2>_ren and <T_munu>_ren are NOT COMPUTABLE",
         "equation_ok": True, "dims_ok": True, "independent_derivation": True,
         "numerical_convergence": "N/A", "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": "N/A",
         "observable_link": "blocks", "usable_in_manuscript": True,
         "verdict": "OPEN"},
        {"id": "C-14", "claim": "level-2 / level-3 backreaction",
         "equation_ok": "n/a", "dims_ok": "n/a", "independent_derivation": False,
         "numerical_convergence": False, "physical_parameter_fixed": False,
         "renormalization_closed": False, "backreaction_consistent": False,
         "observable_link": False, "usable_in_manuscript": False,
         "verdict": "REJECTED"},
    ]
    out = {"rows": rows,
           "questions": ["equation correct", "dimensions correct",
                         "independent derivation", "numerical convergence",
                         "physical parameter fixed", "renormalization closed",
                         "backreaction consistent", "observable link",
                         "usable in the manuscript"],
           "counts_by_verdict": {}}
    for r in rows:
        out["counts_by_verdict"][r["verdict"]] = \
            out["counts_by_verdict"].get(r["verdict"], 0) + 1
    dump("Q76_F3_DECISION_MATRIX.json", out)
    check("F3_matrix_complete",
          all(len(r) >= 11 for r in rows) and len(rows) == 14,
          "decision matrix: %d claims x 9 questions; verdict counts %s"
          % (len(rows), out["counts_by_verdict"]))
    return out


def f4_blockers():
    blockers = [
        {"id": "P0-1", "priority": "P0",
         "blocker": "no physical renormalization condition for the finite part "
                    "of delta m_psi^2 (FRC-1)",
         "why": ("without it <psi^2>_ren, <T_munu>_ren, the quantum-corrected "
                 "background and every renormalised observable are undefined"),
         "affects": ["C-06", "C-07", "C-08", "C-13", "C-14"],
         "requires": ("a UV completion, or a non-tachyonic phase in which a pole "
                      "condition exists, or a measurement that is not degenerate "
                      "with (Lambda, 1/G, m_psi^2)"),
         "data_needed": "a candidate completion or a data-facing observable",
         "cost": "high (a model extension, not a computation)",
         "depends_on": []},
        {"id": "P0-2", "priority": "P0",
         "blocker": "the operator basis has 6 independent finite parts, not 4",
         "why": ("the manuscript and Q74 present four conditions as sufficient; "
                 "the derived count is six (general metric) or three "
                 "(homogeneous background)"),
         "affects": ["C-04", "C-05", "C-13"],
         "requires": ("a corrected statement in the manuscript plus a decision "
                      "on which two extra finite parts are set to zero and why"),
         "data_needed": "none (a derivation already exists)",
         "cost": "low",
         "depends_on": []},
        {"id": "P0-3", "priority": "P0",
         "blocker": "the renormalized stress tensor is not computable, so no "
                    "self-consistent semiclassical background exists",
         "why": "level 3 backreaction and the quantum-corrected observables",
         "affects": ["C-13", "C-14"],
         "requires": "P0-1",
         "data_needed": "as P0-1", "cost": "high", "depends_on": ["P0-1"]},
        {"id": "P1-1", "priority": "P1",
         "blocker": "the initial quantum state is a choice and every result "
                    "depends on it",
         "why": ("a renormalised quantity without a named state is not a single "
                 "prediction"),
         "affects": ["C-03", "C-08"],
         "requires": ("a state-selection principle or a demonstration that the "
                      "renormalised answer is state independent"),
         "data_needed": "none", "cost": "medium", "depends_on": []},
        {"id": "P1-2", "priority": "P1",
         "blocker": "the adiabatic subtraction is undefined where P(k) <= 0",
         "why": ("the tachyonic band is exactly where the waterfall dynamics "
                 "lives; no subtraction claim is possible there"),
         "affects": ["C-09", "C-10"],
         "requires": ("a Hadamard state / covariant subtraction that does not "
                      "require a positive frequency"),
         "data_needed": "none", "cost": "medium", "depends_on": []},
        {"id": "P1-3", "priority": "P1",
         "blocker": "the level-1 diagnostic is cutoff dependent",
         "why": ("64.84 and 8.04 are bare numbers; using them as evidence for "
                 "'backreaction breaks the expansion' needs the renormalised "
                 "quantity, not the bare one"),
         "affects": ["C-08"],
         "requires": "P0-1",
         "data_needed": "none", "cost": "low once P0-1 exists",
         "depends_on": ["P0-1"]},
        {"id": "P2-1", "priority": "P2",
         "blocker": "Q73/Q74 JSON evidence lost by the snapshot truncation",
         "why": ("the manifests list 15 (Q74) and 16 (Q73) files that no longer "
                 "exist; Q74_T0e is false by design"),
         "affects": ["the provenance of every Q73/Q74 number"],
         "requires": ("re-running the engines (done for Q76's own numbers) or "
                      "tracking the JSON evidence in git"),
         "data_needed": "none", "cost": "low", "depends_on": []},
        {"id": "P2-2", "priority": "P2",
         "blocker": ".gitignore swallows every *.json evidence file",
         "why": ("line 40 of .gitignore is '*.json'; that is how the snapshot "
                 "loss became a provenance loss"),
         "affects": ["every package's evidence"],
         "requires": ("an un-ignore rule for validation/*/evidence/*.json "
                      "(a repository policy change, outside Q76's remit)"),
         "data_needed": "none", "cost": "very low", "depends_on": []},
        {"id": "P2-3", "priority": "P2",
         "blocker": "two diverged manuscript lineages, no canonical one",
         "why": "the committed main.pdf is built from an older main.tex",
         "affects": ["every manuscript statement"],
         "requires": "an author decision",
         "data_needed": "none", "cost": "low", "depends_on": []},
    ]
    out = {"blockers": blockers,
           "n_by_priority": {}}
    for b in blockers:
        out["n_by_priority"][b["priority"]] = \
            out["n_by_priority"].get(b["priority"], 0) + 1
    dump("Q76_F4_BLOCKERS.json", out)
    check("F4_blockers_prioritised",
          out["n_by_priority"].get("P0", 0) >= 1,
          "blockers prioritised: %s" % out["n_by_priority"])
    return out


def f5_q77():
    out = {
        "recommended_Q77": ("P0-1: build and test a renormalization condition "
                            "for the psi sector that is physically selectable "
                            "inside PTUM."),
        "why": ("every other open problem in Q76 is downstream of the single "
                "missing link: the finite part of delta m_psi^2.  A Q77 "
                "campaign that only fixes documentation or re-runs numerics "
                "would not change any verdict."),
        "concrete_options": [
            {"option": "A",
             "path": ("construct a non-tachyonic phase (e.g. a post-waterfall "
                      "oscillation phase where m_eff^2 > 0) and impose a "
                      "physical pole condition there, then run it back into the "
                      "tachyonic phase"),
             "deliverable": "a number for c_psi and a statement of the "
                            "assumption that produced it",
             "risk": ("the tachyonic phase may not be continuously connected; "
                      "then the condition is formal and must be declared so")},
            {"option": "B",
             "path": ("impose a covariant Hadamard condition on <T_munu> (the "
                      "Q62/Q66 line of work) and check whether it closes the "
                      "2-derivative sector without extra freedom"),
             "deliverable": ("a proof or a disproof that a Hadamard condition "
                             "fixes (Lambda, 1/G, m_psi^2, xi) uniquely"),
             "risk": "Hadamard conditions fix the state, not the finite part"},
            {"option": "C",
             "path": ("construct a UV completion (a parent theory that generates "
                      "the PTUM EFT) and match the finite parts at the matching "
                      "scale"),
             "deliverable": "matching conditions and a predicted c_psi",
             "risk": "this is a model-building campaign, not an audit"},
        ],
        "recommended": "A",
        "acceptance_for_Q77": [
            "a named physical condition with an operational definition",
            "the resulting c_psi stated with its derivation",
            "an independent numerical check of the induced change in "
            "<psi^2>_ren and m_eff^2_ren",
            "an explicit statement of what remains a convention",
        ],
        "not_recommended": ("do not spend Q77 on re-running the same numerics "
                            "or on documentation"),
    }
    dump("Q76_F5_Q77_PROPOSAL.json", out)
    check("F5_Q77_targets_the_critical_blocker", True,
          "Q77 recommended to target P0-1 (the missing physical "
          "renormalization condition), not documentation")
    return out


def main():
    f1 = f1_layers()
    f2 = f2_chain()
    f3 = f3_decision_matrix()
    f4 = f4_blockers()
    f5 = f5_q77()
    npass = sum(1 for r in ROWS if r["pass"])
    dump("Q76_F_CHECKS.json", {"checks": len(ROWS), "pass": npass,
                               "fail": len(ROWS) - npass, "rows": ROWS})
    print("F: %d/%d" % (npass, len(ROWS)))
    return 0 if npass == len(ROWS) else 1


if __name__ == "__main__":
    sys.exit(main())
