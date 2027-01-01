#!/usr/bin/env python3
"""v2.7 — authored analysis for the master-program inventory: branches, problems, dependencies.

This module contains **judgement, not measurement**. Everything measurable lives in
``ptum_v27_inventory.py``; what is here is the part of an inventory that a script cannot compute:

* the research branches and what each one delivers;
* the twenty most critical scientific problems, in the project's own terms;
* the dependency edges between them, and the order the edges imply;
* the acceptance test that would close each problem — stated so that it could fail.

Two rules are enforced mechanically by the generator rather than promised here:

1. every ``evidence`` pointer must resolve: the file must exist and the anchor string must appear in it;
2. the dependency edges must form a DAG, and the published solution order must be a topological order.

A pointer is a pair ``(path, anchor)``. The anchor is a short verbatim string from the cited file, so a
claim that silently drifts away from its evidence breaks the build instead of the reader's trust.
"""
from __future__ import annotations

# --------------------------------------------------------------------------- branches
# ``gate`` is the acceptance gate the branch is meant to move (or None), ``feeds`` lists the branches
# that consume its results. ``delivers`` is what the branch must produce before anything above it may
# use a physical number from it.
BRANCHES = {
    "B1_homogeneous_background": {
        "title": "Homogeneous background, inflation and the exact endpoint",
        "gate": "Gate 4 (MET for its domain), Gate 1",
        "status": "MET_FOR_DOMAIN",
        "delivers": "a converged homogeneous post-threshold two-field background and the exact epsilon_H=1 "
                    "endpoint used to place the threshold",
        "feeds": ["B2", "B4", "B7"],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "MET for the homogeneous two-field post-threshold background domain")],
    },
    "B2_threshold_and_linear_modes": {
        "title": "Threshold crossing and linear mode evolution",
        "gate": "Gate 2",
        "status": "PARTIAL",
        "delivers": "a coupled crossing with linear psi_k modes, an adiabatic initial state and a Wronskian check",
        "feeds": ["B3", "B5"],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "continuum Hadamard UV renormalization")],
    },
    "B3_quantum_renormalization": {
        "title": "Quantum renormalization of the waterfall sector (R0-R2)",
        "gate": "Gate 5 support",
        "status": "PARTIAL_ORACLE_ONLY",
        "delivers": "a renormalized stress tensor, a renormalized force on Phi, a closed Friedmann constraint "
                    "and a conservation law that survives cutoff variation",
        "feeds": ["B4", "B5"],
        "evidence": [("PTUM_QUANTUM_RENORMALIZATION_GATE.md", "The quantum waterfall gate remains **NOT MET** until")],
    },
    "B4_lattice_defects": {
        "title": "Nonlinear lattice waterfall, defect network and annihilation",
        "gate": "Gate 5",
        "status": "NOT_MET",
        "delivers": "converged 3D nonlinear evolution with a measured wall-area scaling and a bias-driven "
                    "annihilation history",
        "feeds": ["B5", "B6", "B7"],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "`network_coarsens` (**FAIL**)")],
    },
    "B5_resonance_and_relic": {
        "title": "Parametric resonance and the dark-matter relic",
        "gate": "Gate 6",
        "status": "NOT_MET",
        "delivers": "a converged monodromy/Floquet growth on the expanding background, a momentum integral with "
                    "backreaction, and a relic abundance that is an output rather than a target",
        "feeds": ["B7", "B8"],
        "evidence": [("validation/v2.5_local_quantum_observables/G6_G8_PHYSICAL_DECISION_v2.5.json",
                      "\"g6_relic_prediction\": \"NOT_AVAILABLE\"")],
    },
    "B6_proxy_fluid": {
        "title": "Proxy-fluid realization: w, c_s^2 and anisotropic stress from dynamics",
        "gate": "Gate 7",
        "status": "NOT_MET",
        "delivers": "a stable parameter region whose averaged w, c_s^2 and sigma are measured outputs of the "
                    "condensate, plus inhomogeneous stability",
        "feeds": ["B8"],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "narrow classical control, not a quantum-seeded attractor")],
    },
    "B7_reheating_and_entropy": {
        "title": "Reheating and entropy history",
        "gate": "Gate 8",
        "status": "PARTIAL",
        "delivers": "Gamma from PTUM operators, a temperature-dependent g_*(T), a computed T_reh and a "
                    "BBN-compatible thermal history",
        "feeds": ["B8"],
        "evidence": [("PTUM_PHYSICS_DECISIONS_2026-12-10.md", "D2.1")],
    },
    "B8_observational_pipeline": {
        "title": "Observational reproducibility (CLASS + Cobaya + chains)",
        "gate": "Gate 9",
        "status": "NOT_MET",
        "delivers": "a public patch, pinned configs, likelihoods, chains and an independent posterior rerun",
        "feeds": [],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "What remains absent is the observational chain (`4/9` missing)")],
    },
    "B9_software_and_manuscript": {
        "title": "Software, manuscript and evidence hygiene",
        "gate": "Gate 10",
        "status": "PARTIAL",
        "delivers": "a pinned environment, strict schemas, a clean build and a machine-readable claim boundary",
        "feeds": [],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "Remains **PARTIAL** because `pdflatex`/`latexmk` are unavailable in this sandbox")],
    },
    "B10_hilbert_and_conservation": {
        "title": "Hilbert tensors, sector currents and numerical conservation",
        "gate": "Gate 3",
        "status": "PARTIAL",
        "delivers": "action-derived tensors for every sector with a conservation residual that converges "
                    "independently of solver tolerance and time step, with the SM fields actually evolved",
        "feeds": ["B4", "B6"],
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "Remains **PARTIAL** because SM gauge/Higgs/fermion dynamical fields")],
    },
    "B11_uv_completion": {
        "title": "UV completion, the metastable background and the hierarchy",
        "gate": None,
        "status": "UNRESOLVED",
        "delivers": "a first-principles origin for the metastable pre-discharge background and a stated EFT "
                    "cutoff that the whole construction respects",
        "feeds": [],
        "evidence": [("PTUM_THEORETICAL_INVENTORY_REPORT.md", "No concrete UV completion")],
    },
}

# --------------------------------------------------------------------------- problems
# kind: which of the four kinds of work the problem primarily needs.
# ``closes_if`` is written so that it could fail; a problem without a falsifiable closing statement is
# not a problem, it is a wish.
PROBLEMS = [
    {
        "id": "P01",
        "title": "Tachyonic-to-quartic transition: is the central dynamical claim realized at the scales the "
                 "benchmark uses?",
        "branch": "B4/B6", "gates": ["Gate 5", "Gate 7"], "kind": "numerical",
        "why": "The model's central claim is a threshold-triggered discharge that lands in a quartic regime. "
               "The test matrix shows the quartic regime only when H << mu, and the threshold-matched "
               "high-scale rows never reach it.",
        "evidence": [("PTUM_THEORETICAL_INVENTORY_REPORT.md", "Quartic regime ONLY achieved when H"),
                     ("PTUM_10_OF_10_ACCEPTANCE.md", "none of the 50 high-scale threshold-matched trajectories passes")],
        "depends_on": [],
        "work": {
            "analytic": "integrate the m_eff^2(Phi(t)) entry as a time-dependent pump and derive the "
                        "parametric pump amplitude in terms of the roll speed at crossing",
            "theoretical": "state which of the two regimes (overdamped vs underdamped) the EFT is supposed to "
                           "occupy, and why that is not a choice",
            "numerical": "map the (V0, alpha, lambda_psi, psi_seed) volume with the existing homogeneous "
                         "integrator plus the coupled crossing, and report the quartic volume fraction",
            "observational": "none directly; it sets whether the proxy-fluid target is reachable at all",
        },
        "closes_if": "a pre-registered volume scan reports a non-empty quartic-dominance region at "
                     "threshold-matched scales, with the three independent diagnostics (w, Q, virial) agreeing",
    },
    {
        "id": "P02",
        "title": "Energy transfer Phi -> psi from the action, without imposed seeds",
        "branch": "B4/B10", "gates": ["Gate 5", "Gate 3"], "kind": "theoretical",
        "why": "The quartic regime needs energy that the zero-velocity initial state does not supply. The "
               "transfer must come from the coupling term, with a current derived from the same action, not "
               "from a hand-set psi_init.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "positive excitation-energy split about the instantaneous real-psi minimum"),
                     ("PTUM_PHYSICS_DECISIONS_2026-12-10.md", "D1.2 The Z")],
        "depends_on": ["P01"],
        "work": {
            "analytic": "derive Q_psi^0 and Q_Phi^0 from the declared split and show the sum vanishes "
                        "off-shell only through the field equations",
            "theoretical": "separate 'transfer' from 're-splitting of one energy': the excitation split is a "
                           "bookkeeping choice, the current is not",
            "numerical": "measure the transfer integral along the coupled trajectory and check it against the "
                         "change in the excitation energy, with a negative control that removes the coupling",
            "observational": "none",
        },
        "closes_if": "the transfer measured from the trajectory equals the action-derived current within a "
                     "declared tolerance, and the quartic regime is reached with psi_init = 0",
    },
    {
        "id": "P03",
        "title": "Origin of the Z2 bias after the dimensional portal failed",
        "branch": "B4", "gates": ["Gate 5"], "kind": "theoretical",
        "why": "The SM-derived bias route failed by 10.7 and 18.0 dex, so the bias is currently DECLARED. A "
               "declared breaking is legitimate as a phenomenological input, but it makes the defect-"
               "annihilation conclusion conditional on it.",
        "evidence": [("PTUM_PHYSICS_DECISIONS_2026-12-10.md", "10.7 dex (dimension-3")],
        "depends_on": ["P02"],
        "work": {
            "analytic": "enumerate the operators that can bias a real Z2 scalar and compute their sizes at "
                        "the relevant temperature",
            "theoretical": "state explicitly whether the bias is a UV input or an emergent thermal effect",
            "numerical": "show that the annihilation history is not sensitive to the bias value over the "
                         "allowed decade",
            "observational": "wall-tension bounds would constrain the bias indirectly; not claimed here",
        },
        "closes_if": "either a derived bias within 2 decades of the required size, or a demonstrated "
                     "insensitivity of the annihilation history to the declared value",
    },
    {
        "id": "P04",
        "title": "Defect-network scaling and annihilation under bias",
        "branch": "B4", "gates": ["Gate 5"], "kind": "numerical",
        "why": "Gate 5's two active blockers are `network_coarsens` (FAIL) and `wall_annihilation_under_bias` "
               "(NOT_VALIDATED). Without them there is no wall abundance and no annihilation history.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "`wall_annihilation_under_bias` (**NOT_VALIDATED**)")],
        "depends_on": ["P03"],
        "work": {
            "analytic": "scaling ansatz for A(t) with bias; state the exponent the simulation must reproduce",
            "theoretical": "decide whether the superhorizon frozen network is a physical statement or a "
                           "box artefact before interpreting it",
            "numerical": "extend the spatial ladder so that the coarse pairs also fall under the pre-declared "
                         "2% criterion; add a bias sweep with per-seed error bars",
            "observational": "none",
        },
        "closes_if": "the full spatial ladder is converged (not only the fine pairs) and the annihilation "
                     "history is measured, with the frozen-box reading retracted or explained",
    },
    {
        "id": "P05",
        "title": "Quantum state of the waterfall: a renormalized stress tensor that survives cutoff variation",
        "branch": "B3", "gates": ["Gate 5"], "kind": "theoretical",
        "why": "The lattice's own audit reports bare-stress growth of 16664x over the lattice ladder and a "
               "log-log slope 3.88 against the UV cutoff: the lattice is a finite-cutoff prototype, not a "
               "quantum initial state.",
        "evidence": [("PTUM_QUANTUM_RENORMALIZATION_GATE.md", "increases monotonically by a factor (16664.2325)")],
        "depends_on": [],
        "work": {
            "analytic": "derive the Hadamard short-distance form for the field-dependent mass and the "
                        "counterterm basis it forces",
            "theoretical": "fix the renormalization conditions at a stated scale and state what the residual "
                           "finite ambiguity is",
            "numerical": "v2.1-v2.6 chain: free-field oracle, exact de Sitter and radiation-FRW controls, "
                         "v2.6 stability and scheme-dependence audit",
            "observational": "none",
        },
        "closes_if": "the renormalized stress is cutoff-independent across a decade of k_max at fixed physical "
                     "volume, and the residual ambiguity is quoted as a number",
    },
    {
        "id": "P06",
        "title": "The conservation defect of the subtracted stress tensor (local counterterm divergence)",
        "branch": "B3", "gates": ["Gate 5", "Gate 3"], "kind": "theoretical",
        "why": "v2.6 measured the renormalized residual to be exactly the reference's own defect, growing like "
               "k_max^4 (exponents 4.84, 4.22, 4.05): per-mode adiabatic subtraction does not produce a "
               "conserved tensor because the counterterm's divergence is never added back.",
        "evidence": [("validation/v2.6_renormalization_stability_audit/RAPOR_v2.6.md", "kuartik ıraksaktır")],
        "depends_on": ["P05"],
        "work": {
            "analytic": "compute the divergence of the local counterterm L g_{mu nu} and show it cancels the "
                        "reference defect identically",
            "theoretical": "decide between adding the local term explicitly and moving to a point-splitting "
                           "subtraction where locality is structural",
            "numerical": "re-run the v2.6 conservation audit against the corrected construction; the target is "
                         "a residual that does not grow with the cutoff",
            "observational": "none",
        },
        "closes_if": "the measured residual stops scaling with k_max and lands inside the pre-declared 5% "
                     "tolerance at three cutoffs",
    },
    {
        "id": "P07",
        "title": "One-loop backreaction: renormalized <psi^2> and rho_psi driving Phi",
        "branch": "B3", "gates": ["Gate 5"], "kind": "theoretical",
        "why": "R2 is the step that makes the quantum layer a dynamical statement rather than an oracle. "
               "Without it the waterfall runs on a classical background with a quantum label.",
        "evidence": [("PTUM_QUANTUM_RENORMALIZATION_GATE.md", "Demonstrate conservation of the combined")],
        "depends_on": ["P06"],
        "work": {
            "analytic": "in-in self-energy at one loop with the field-dependent mass; the Phi^2 and Phi^4 "
                        "pieces induced by m_eff^4(Phi)",
            "theoretical": "state the truncation and what it drops",
            "numerical": "evolve the coupled (Phi, renormalized stress) system and check the Friedmann "
                         "constraint closes as the cutoff varies",
            "observational": "none",
        },
        "closes_if": "the combined Phi+psi system conserves to a measured budget and the constraint closes "
                     "under cutoff refinement",
    },
    {
        "id": "P08",
        "title": "Parametric resonance on the expanding background: converged Floquet/monodromy growth",
        "branch": "B5", "gates": ["Gate 6"], "kind": "numerical",
        "why": "Gate 6 needs a converged growth exponent. A frozen-background Floquet exponent is explicitly "
               "not a relic abundance, and the expanding-background spectrum is unconverged.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "the actual PTUM expanding-background spectrum remains unconverged")],
        "depends_on": ["P01"],
        "work": {
            "analytic": "Mathieu/Whittaker reduction in the adiabatic-amplitude limit; the width of the "
                        "unstable band as a function of the pump amplitude",
            "theoretical": "separate the resonance from the discharge dynamics that sets the pump",
            "numerical": "k- and time-convergence of the growth exponent on the expanding background, with "
                         "the free-field oracle as the negative control",
            "observational": "none",
        },
        "closes_if": "the growth exponent converges under k-grid, time-step and box refinement, and the "
                     "unstable band is non-empty for the declared benchmark",
    },
    {
        "id": "P09",
        "title": "Relic abundance as an output: momentum integral, backreaction, thermalization",
        "branch": "B5", "gates": ["Gate 6"], "kind": "numerical",
        "why": "Omega_chi h^2 ~ 0.12 is currently a target. Three ingredients are missing and each one can "
               "change the number by orders of magnitude.",
        "evidence": [("PTUM_THEORETICAL_INVENTORY_REPORT.md", "Ω_χh² ~ 0.12 is a *target benchmark*")],
        "depends_on": ["P08"],
        "work": {
            "analytic": "phase-space integral with the measured growth; the occupation number at the end of "
                        "the tachyonic interval",
            "theoretical": "state which dark-matter candidate is being counted (psi quanta, chi, or the "
                           "resonantly amplified mode)",
            "numerical": "coupled mode + Boltzmann evolution with backreaction, and a convergence ladder in "
                         "k_max and time step",
            "observational": "the resulting abundance is compared to Omega_DM, not fitted to it",
        },
        "closes_if": "the abundance converges under refinement and is reported with an error budget, produced "
                     "without targeting 0.12",
    },
    {
        "id": "P10",
        "title": "Coupling non-equilibrium resonance to the post-discharge Boltzmann evolution",
        "branch": "B5/B7", "gates": ["Gate 6", "Gate 8"], "kind": "theoretical",
        "why": "The resonance is a coherent, non-equilibrium process; the thermal history assumes equilibrium "
               "distributions. The interface between them is where entropy and dilution enter.",
        "evidence": [("PTUM_THEORETICAL_INVENTORY_REPORT.md", "Full self-consistent coupling of non-equilibrium resonance")],
        "depends_on": ["P09"],
        "work": {
            "analytic": "matching condition between the coherent occupation and the thermal distribution",
            "theoretical": "define the thermalization time and what 'thermalized' means operationally",
            "numerical": "Boltzmann/kinetic integration stitched to the mode solution, with entropy "
                         "conservation as the check",
            "observational": "N_eff bounds constrain the dark-radiation share",
        },
        "closes_if": "entropy is conserved across the stitching, and N_eff is predicted rather than bounded",
    },
    {
        "id": "P11",
        "title": "Proxy fluid realized: w = 1/3, c_s^2 = 1/3 and sigma = 0 as measured outputs",
        "branch": "B6", "gates": ["Gate 7"], "kind": "numerical",
        "why": "D3 declares these three as measurement targets of the quartic condensate. Gate 7 records the "
               "opposite: 5/100 rows are quartic, all in the manually seeded low-scale control.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "Sound speed, anisotropic stress, inhomogeneous stability and robust parameter-volume evidence remain absent")],
        "depends_on": ["P01", "P04"],
        "work": {
            "analytic": "averaged w and c_s^2 of a quartic condensate including the excitation split; the "
                        "anisotropic-stress tensor of the same condensate",
            "theoretical": "state the conditions under which a condensate may be treated as a perfect fluid",
            "numerical": "measure w, Q, virial and c_s^2 on the quartic rows with an error budget; extend to a "
                         "parameter volume rather than one seed",
            "observational": "the measured w and c_s^2 are what the CLASS patch must be run with",
        },
        "closes_if": "the three quantities are measured with error bars on a quartic region that is not the "
                     "manually seeded control",
    },
    {
        "id": "P12",
        "title": "Perturbative stability of the proxy fluid in the presence of the condensate",
        "branch": "B6", "gates": ["Gate 7"], "kind": "theoretical",
        "why": "A background with w = 1/3 says nothing about its perturbations. Gradient instabilities and "
               "tachyonic sound speeds are the standard failure modes of effective fluid closures.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "convergence and perturbative stability")],
        "depends_on": ["P11"],
        "work": {
            "analytic": "quadratic action for condensate perturbations; the effective sound speed and the "
                        "stability window",
            "theoretical": "relation between the condensate's c_s^2 and the fluid's, and why they may differ",
            "numerical": "perturbation evolution on the quartic background, with a grid-refinement ladder",
            "observational": "a stable window is a precondition for any CMB statement",
        },
        "closes_if": "a non-empty parameter window has c_s^2 > 0 with bounded growth of all perturbation modes",
    },
    {
        "id": "P13",
        "title": "Gamma_psi from PTUM operators (Wilson coefficients and decay channels)",
        "branch": "B7", "gates": ["Gate 8"], "kind": "theoretical",
        "why": "D2.1 requires the decay rate to come from the operators. The repository has conditional "
               "broken-phase and chiral three-body widths with no PTUM Wilson coefficients behind them.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "Wilson matrices, cutoff, lattice-QCD EoS, quasiparticle mass history")],
        "depends_on": [],
        "work": {
            "analytic": "match the PTUM Lagrangian to the operators that mediate psi decay; compute the "
                        "coefficients at the EFT cutoff",
            "theoretical": "state the truncation and the renormalization scale",
            "numerical": "implement the matched widths and re-run the existing width regressions",
            "observational": "BBN and N_eff bound the allowed Gamma range",
        },
        "closes_if": "the widths used in the thermal history are functions of the PTUM couplings, with the "
                     "matching scale stated",
    },
    {
        "id": "P14",
        "title": "Temperature-dependent g_*(T) and T_reh as a result, not a choice",
        "branch": "B7", "gates": ["Gate 8"], "kind": "numerical",
        "why": "The thermal integrator has variable g_*(T) and a computed T_reh path, but D2.4 says T_reh is "
               "not a free parameter; the current chain still has too many declared inputs.",
        "evidence": [("PTUM_PHYSICS_DECISIONS_2026-12-10.md", "D2.4 T_reh is not a free parameter")],
        "depends_on": ["P13"],
        "work": {
            "analytic": "entropy conservation with g_*(T), g_{*s}(T) and the condensate source term",
            "theoretical": "state the thermalization assumption explicitly and what it costs",
            "numerical": "solve the coupled condensate-radiation system with lattice-QCD EoS inputs and a "
                         "convergence ladder in the stiffness parameter",
            "observational": "T_reh and N_eff are compared to BBN/CMB bounds",
        },
        "closes_if": "T_reh is computed from the trajectory with no tuned thermalization efficiency, and the "
                     "result is stable under EoS and rate variations",
    },
    {
        "id": "P15",
        "title": "BBN-compatible thermal history for the whole discharge",
        "branch": "B7", "gates": ["Gate 8"], "kind": "numerical",
        "why": "A reheating history that produces too much entropy or too many relativistic species is "
               "excluded regardless of the dark-sector story.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "BBN-compatible thermal history")],
        "depends_on": ["P14"],
        "work": {
            "analytic": "the standard BBN sensitivity to Delta N_eff and to the expansion rate at T ~ 1 MeV",
            "theoretical": "which sector carries the extra radiation and when it decouples",
            "numerical": "propagate the computed history to T = 1 MeV and evaluate Delta N_eff",
            "observational": "compare with the published N_eff and light-element bounds",
        },
        "closes_if": "the predicted Delta N_eff and the light-element yields sit inside the published bounds, "
                     "with the dominant uncertainty identified",
    },
    {
        "id": "P16",
        "title": "Observational chain: public configs, likelihoods, chains and an independent rerun",
        "branch": "B8", "gates": ["Gate 9"], "kind": "observational",
        "why": "The CLASS patch is verified in-tree (5/9 items present) but the Cobaya configs, likelihoods "
               "and chains are missing, so every posterior in the manuscript is author-reported.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "Reported posteriors therefore remain author-reported")],
        "depends_on": ["P11"],
        "work": {
            "analytic": "none beyond the model definition already published",
            "theoretical": "state which parameters are sampled and which are fixed by the discharge",
            "numerical": "publish configs, likelihood versions and chain summaries with hashes",
            "observational": "an independent rerun reproduces the posteriors and the model comparison",
        },
        "closes_if": "a third party, from a clean checkout and the published inputs, reproduces Delta chi^2 and "
                     "the Delta N_fluid bound",
    },
    {
        "id": "P17",
        "title": "Observational discriminators: phase shift, isocurvature and the sign of the evidence",
        "branch": "B8", "gates": ["Gate 9"], "kind": "observational",
        "why": "The manuscript's own numbers (Delta chi^2 = +0.26, Delta AIC = +2.26) weakly favour LambdaCDM. "
               "An honest inventory has to state that the model is not favoured by its own analysis.",
        "evidence": [("PTUM_CLAIM_BOUNDARY.md", "weakly favor the simpler")],
        "depends_on": ["P16"],
        "work": {
            "analytic": "the shape of the phase shift as a function of Delta N_fluid and the fluid's c_s^2",
            "theoretical": "which observable could distinguish the condensate from free-streaming radiation",
            "numerical": "forecast the discriminating power for a next-generation survey",
            "observational": "state the current evidence sign explicitly, without spin",
        },
        "closes_if": "a pre-registered forecast identifies an observable with detectable separation, or the "
                     "inventory records that none was found",
    },
    {
        "id": "P18",
        "title": "Standard-Model fields actually evolved in the solver (Gate 3's remaining gap)",
        "branch": "B10", "gates": ["Gate 3"], "kind": "numerical",
        "why": "The sector currents cancel to 4.6e-18 analytically and the FRW conservation residual converges, "
               "but the SM gauge/Higgs/fermion fields are not evolved, so the numerical statement covers a "
               "truncated system.",
        "evidence": [("PTUM_10_OF_10_ACCEPTANCE.md", "SM gauge/Higgs/fermion dynamical fields are still not evolved")],
        "depends_on": [],
        "work": {
            "analytic": "the SM stress tensor and source terms already written; state which are dynamical",
            "theoretical": "decide the truncation (fluid vs field) and its error",
            "numerical": "evolve at least the Higgs and one gauge sector with the PTUM fields; measure the "
                         "conservation residual of the enlarged system",
            "observational": "none",
        },
        "closes_if": "the conservation residual of the enlarged system converges with tolerance and time step "
                     "as it does in the truncated one",
    },
    {
        "id": "P19",
        "title": "UV completion, metastable background and the hierarchy",
        "branch": "B11", "gates": [], "kind": "theoretical",
        "why": "The inventory names it: no concrete UV completion, the metastable background is not derived, "
               "and V_res/V0 ~ 1e-108 reparameterizes the cosmological-constant problem. No gate depends on "
               "it, which is exactly why it must be stated rather than implied.",
        "evidence": [("PTUM_THEORETICAL_INVENTORY_REPORT.md", "Cosmological constant problem: V_res/V₀ ~ 10⁻¹⁰⁸")],
        "depends_on": [],
        "work": {
            "analytic": "state the EFT cutoff and the operator truncation; show the discharge scales sit below it",
            "theoretical": "a candidate origin for the metastable background, or an explicit statement that "
                           "the framework is phenomenological at this level",
            "numerical": "none that changes a gate",
            "observational": "none",
        },
        "closes_if": "either a completion is exhibited, or the framework is labelled phenomenological at the "
                     "background level in every document that quotes a discharge scale",
    },
    {
        "id": "P20",
        "title": "Evidence hygiene: one machine-readable status source instead of a chronological log",
        "branch": "B9", "gates": ["Gate 10"], "kind": "numerical",
        "why": "The claim boundary is an append-only log of 2476 lines and the acceptance matrix has 3638 "
               "lines of superseding updates; the current status of a gate can only be established by reading "
               "to the end. That is a reproducibility hazard, not a stylistic one.",
        "evidence": [("PTUM_CLAIM_BOUNDARY.md", "## 9. Historical results that must not be reused")],
        "depends_on": [],
        "work": {
            "analytic": "define the status schema: one record per gate, with an evidence pointer and a date",
            "theoretical": "decide what 'MET' means per gate so that it cannot be redefined later",
            "numerical": "generate the status file from the artifacts (this inventory is the first step), and "
                         "make the tests fail if a document contradicts it",
            "observational": "none",
        },
        "closes_if": "every gate status in the repository is produced by a script from artifacts, and no "
                     "document can contradict it without failing CI",
    },
]

# --------------------------------------------------------------------------- edges and order
# ``EDGES`` are the hard dependencies: the second cannot be closed before the first.
EDGES = [
    ("P01", "P02"), ("P02", "P03"), ("P03", "P04"), ("P01", "P08"), ("P08", "P09"), ("P09", "P10"),
    ("P05", "P06"), ("P06", "P07"), ("P01", "P11"), ("P04", "P11"), ("P11", "P12"), ("P11", "P16"),
    ("P16", "P17"), ("P13", "P14"), ("P14", "P15"), ("P09", "P10"), ("P11", "P16"),
]

# Tie-break priority used when several problems are ready at once: lower runs first. The reasoning is
# declared here so that the published order is reproducible rather than editorial.
PRIORITY = {
    "P01": 1,   # the central claim; everything physical hangs off it
    "P02": 2,   # its mechanism
    "P05": 3,   # the quantum layer that must be right before any quantum label is used
    "P06": 4,   # the conservation defect found in v2.6
    "P03": 5,
    "P04": 6,
    "P07": 7,
    "P08": 8,
    "P11": 9,
    "P09": 10,
    "P10": 11,
    "P12": 12,
    "P13": 13,
    "P14": 14,
    "P15": 15,
    "P16": 16,
    "P17": 17,
    "P18": 18,
    "P19": 19,
    "P20": 20,
}
