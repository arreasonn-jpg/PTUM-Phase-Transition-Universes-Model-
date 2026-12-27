#!/usr/bin/env python3
"""P01 pre-registration data — the quartic-volume scan, frozen before any campaign is run.

This module contains **data only**: the parameter grid, the acceptance thresholds with their
justifications, the controls, the observables and the failure policy. The audit script
(``ptum_v271_audit.py``) turns it into the machine-readable pre-registration, records a SHA-256 of the
threshold block, and refuses to accept a campaign run whose threshold hash differs.

Nothing here is a result. Every field that can only be measured by the campaign says so explicitly
(``"value": null, "status": "TO_BE_MEASURED"``) rather than carrying a placeholder number, and every
threshold that cannot be justified is labelled ``UNRESOLVED`` instead of being picked to look decisive.

Grounding: the model, conventions and parameter names follow the existing code
(``ptum_task1_simulation.PTUMParameters``, ``ptum_task1_scan.build_scan_scenarios``) and the existing
classifier convention (``ptum_gate7_nogo_audit.py``: ``q_dom > 2`` and ``|w_exc - 1/3| < 0.05``).
"""
from __future__ import annotations

PREREG = {
    "id": "P01",
    "version": "1.0",
    "status": "DESIGNED_NOT_RUN",
    "title": "Quartic-dominance volume scan of the threshold-triggered discharge",

    # ---------------------------------------------------------------- 0. question and hypothesis
    "research_question": (
        "Does the PTUM discharge reach quartic dominance somewhere in the declared parameter volume "
        "when the waterfall field starts from the exact classical invariant point (psi = 0, psi_dot = 0), "
        "i.e. without a hand-imposed seed?"),
    "hypothesis_H1": (
        "There exists a non-empty region of the declared parameter volume in which the coupling term "
        "-(alpha m_psi^2/E_th^2) Phi^2 psi^2 pumps enough energy across the threshold that the excitation "
        "energy about the instantaneous psi minimum becomes quartic-dominated (q > 2, |w_exc - 1/3| < 0.05, "
        "virial within 10%) with zero seed."),
    "null_hypothesis_H0": (
        "The structural no-go recorded in ptum_gate7_nogo_audit.py holds: from zero seed the field relaxes "
        "into the double-well minima with Q -> 1/2, w_exc in [-2/3, 0], and no quartic region exists at any "
        "point of the declared volume."),
    "what_is_tested": (
        "the *existence* of a quartic-dominant region with zero seed, and the size of the energy the "
        "coupling can actually deliver. It is not a test of whether a quartic fluid is a good dark sector, "
        "and it is not a lattice or defect calculation"),
    "falsifiers": [
        "a point in the declared grid with zero seed that satisfies all three quartic criteria on two "
        "independent integrators and on the tolerance/grid refinement ladder falsifies H0 for that point",
        "an exhaustive grid result with no such point AND an analytic pump bound below the quartic "
        "threshold at every grid cell falsifies H1",
        "a grid result with no such point and no analytic bound does NOT falsify H1: it is recorded as "
        "NOT_FOUND and the bound work continues",
    ],
    "what_it_cannot_establish": [
        "anything about inhomogeneous dynamics, defect networks or wall annihilation (that is P04)",
        "anything about the relic abundance (P09)",
        "that the quartic region, if found, is a quantum attractor: the initial state here is classical and "
        "the classicality of the region is a separate question (P05)",
    ],

    # ---------------------------------------------------------------- 1. model and potential
    "model": {
        "fields": "real Z2 waterfall field psi, real fuel field Phi, homogeneous, FRW metric",
        "potential": ("V(Phi,psi) = V0 (1 - exp(-lambda_phi Phi^2 / (2 M_Pl^2)))  "
                      "- 1/2 m_psi^2 psi^2 + 1/4 lambda_psi psi^4 "
                      "+ 1/2 (alpha m_psi^2 / E_th^2) Phi^2 psi^2"),
        "effective_mass": "m_eff^2(Phi) = m_psi^2 (alpha Phi^2 / E_th^2 - 1), tachyonic below Phi_c = E_th/sqrt(alpha)",
        "friedmann": "H^2 = (rho_Phi + rho_psi + rho_rad)/(3 M_Pl^2) with rho_psi including the negative "
                     "broken-phase minimum explicitly",
        "equations": "Phi'' + 3H Phi' + dV/dPhi = 0 and psi'' + 3H psi' + dV/dpsi = 0, prime = d/dt",
        "code_reference": "ptum_task1_simulation.PTUMParameters, ptum_inflation_background",
        "note": "the potential and the threshold convention are exactly those of the existing code; nothing "
                "is redefined here, and no term is added for the scan",
    },

    # ---------------------------------------------------------------- 2. conventions
    "conventions": {
        "metric": "(-+++), spatially flat FRW",
        "units": "energy in GeV; time in GeV^-1 internally, reported in mu^-1",
        "M_Pl": "2.435e18 GeV (reduced Planck mass), as in ptum_task1_simulation.M_PL",
        "sign_conventions": "canonical kinetic terms; V4 = +1/4 lambda_psi psi^4; m_eff^2 positive above Phi_c",
        "energy_split": ("rho_exc = K + G + V_exc with V_exc measured above the *instantaneous* broken-phase "
                         "minimum. The raw w = p/rho is explicitly not used: ptum_gate7_nogo_audit.py shows a "
                         "static broken-phase vacuum would appear as w_raw ~ +1"),
        "psi_real": "psi stays a real Z2 scalar (decision D1.1); complexification is rejected",
        "declared_breaking": ("the bias is NOT switched on in this scan. It belongs to P03/P04 and would make "
                              "the volume claim conditional on a declared parameter"),
    },

    # ---------------------------------------------------------------- 3. dimensional analysis
    "dimensional_analysis": {
        "statement": ("the dynamics are invariant under simultaneous rescaling of all dimensionful quantities "
                      "by a common factor, leaving the dimensionless ratios (V0^{1/4}/E_th, m_psi/E_th, "
                      "H/mu, lambda_psi, lambda_phi) unchanged. The scan is therefore performed in "
                      "dimensionless form with the state scaled as in "
                      "ptum_task1_simulation.dimensionless_state_scale_metadata"),
        "dimensionless_groups": {
            "r_H_mu": "H(thresh)/mu, the damping ratio; the Task-1 matrix shows the regime change at r_H_mu ~ 1",
            "r_V_E": "V0^{1/4}/E_th, the hierarchy between the plateau and the threshold scale",
            "r_m_E": "m_psi/E_th, the separation that makes the tachyonic band narrow",
            "lambda_psi": "dimensionless quartic",
            "lambda_phi": "dimensionless plateau shape, fixed at 0.02 for the whole campaign",
        },
        "why_it_matters": ("the earlier evidence is quoted at fixed (V0, m_psi) points; expressing the result "
                           "in the dimensionless groups is what makes a volume statement meaningful rather "
                           "than a list of runs"),
    },

    # ---------------------------------------------------------------- 4. parameters
    "fixed_parameters": {
        "lambda_phi": 0.02,
        "E_th_GeV": 1.0e16,
        "Phi_c": "0.9862280831209068 M_Pl (exact epsilon_H = 1 endpoint of the single-field trajectory)",
        "alpha": "(E_th/Phi_c)^2, i.e. fixed by the threshold condition m_eff^2(Phi_c) = 0",
        "M_Pl_GeV": 2.435e18,
        "lambda_psi": "scanned, see below",
        "m_psi_GeV": "scanned, see below",
        "V0_GeV4": "scanned, see below",
    },
    "scanned_parameters": {
        "V0_GeV4": {"range": [1e55, 1e64], "sampling": "5 log-spaced points: 1e55, 1e58, 1e61, 1e63, 1e64",
                    "why": "1e58 and 1e64 bracket the two regimes the Task-1 matrix already distinguishes "
                           "(H << mu vs H ~ mu); 1e63 sits at the published critical value"},
        "lambda_psi": {"range": [0.01, 1.0], "sampling": "3 log-spaced points: 0.01, 0.1, 1.0",
                       "why": "0.1 is the benchmark; a decade either side tests whether the quartic window is "
                              "a property of the potential's shape or of the benchmark"},
        "m_psi_GeV": {"range": [1e11, 1e15], "sampling": "3 log-spaced points: 1e11, 1e13, 1e15",
                      "why": "1e13 is the benchmark; the extremes move the tachyonic mass while keeping "
                             "m_psi/E_th in a range where the effective theory is at least nominally defined"},
        "phi_offset": {"values": [0.01, 0.1], "why": "the two offsets used by the existing scan, so that the "
                       "new grid contains and can be compared with the published rows"},
    },
    "initial_conditions": {
        "primary_arm_zero_seed": {"psi": 0.0, "psi_dot": 0.0,
                                  "why": "this is the hypothesis: the invariant point, no hand-imposed seed"},
        "control_arm_seeded": {"psi_over_psi0": [0.0, 0.5, 1.0, 2.0, 5.0],
                               "psi_dot_over_mu_psi0": [0.0, 0.5, 1.0, 2.0, 5.0],
                               "why": "the published grid; it is reused unchanged so that the positive "
                                      "control (a quartic row that already exists) stays inside the campaign"},
        "phi_initial": "state_at_field_value((1 + phi_offset) Phi_c) along the integrated inflationary "
                       "trajectory, i.e. the same initialization as ptum_task1_scan",
        "seed_policy": ("no random seed is used anywhere in the primary arm: the homogeneous problem is "
                        "deterministic. The seeded control arm is a 5x5 grid, enumerated, not sampled. Any "
                        "future stochastic extension must record the RNG, its seed and the draw count"),
    },
    "grid_size": {
        "primary_arm_rows": "5 (V0) x 3 (lambda_psi) x 3 (m_psi) x 2 (phi_offset) x 1 (zero seed) = 90",
        "control_arm_rows": "2 (V0) x 1 (lambda_psi=0.1) x 1 (m_psi=1e13) x 2 (phi_offset) x 25 (seeds) = 100",
        "total_rows": 190,
        "why_190": ("the control arm is the published 100-row grid verbatim, so that a change in the "
                    "classification of a published row would be caught as a regression rather than "
                    "discovered later"),
    },

    # ---------------------------------------------------------------- 5/6. volume and grid
    "volume_and_grid": {
        "spatial_volume": ("none: the problem is homogeneous. There is no box, no lattice and no finite-volume "
                           "systematic in this scan. Any statement about spatial convergence belongs to P04"),
        "parameter_volume": "the 3-dimensional box (log V0, log lambda_psi, log m_psi) declared above, "
                            "times phi_offset and the seed arm",
        "time_grid": {"t_span_mu_inverse": [0.0, 20.0], "n_output": 4001,
                      "why": "identical to the published scan (DEFAULT_T_MAX = 20, DEFAULT_N_POINTS = 4001) so "
                             "that rows are comparable; the refinement ladder halves and doubles this grid"},
        "refinement_ladder": {"n_output": [1001, 2001, 4001, 8001, 16001],
                              "applied_to": "all rows that classify as quartic, plus a 10% random-but-seeded "
                                            "subsample of the rows that do not",
                              "why": "the quartic rows are the claim; the subsample guards against a "
                                     "classification that flips with resolution"},
    },

    # ---------------------------------------------------------------- 7/8. solver
    "solver": {
        "integrator": "scipy.integrate.solve_ivp, DOP853 primary, Radau as the independent second route",
        "rtol": 1e-9, "atol": 1e-12,
        "why_tolerances": ("the existing scan's defaults (ptum_task1_simulation: rtol=1e-9, atol=1e-12 with "
                           "dimensionless state scaling). The tolerance ladder for the quartic rows is "
                           "1e-10 / 1e-11 to show that the classification is not tolerance-limited"),
        "stopping": {"t_end_mu_inverse": 20.0,
                     "max_rhs_evaluations": "the module's work guard, unchanged",
                     "cycle_criterion": "stop early only if the last 10 cycles change |w_exc| by < 1e-6 AND "
                                        "the classification flag is already decided; early stopping must be "
                                        "recorded per row"},
        "failure_policy": ("a row that exhausts the work guard, returns non-finite state, or violates the "
                           "Hamiltonian constraint beyond a declared bound is marked UNDECIDED, never FAILED "
                           "and never dropped. One retry is allowed with Radau; the retry's settings are "
                           "recorded. UNDECIDED rows are counted in the denominator of every fraction"),
    },

    # ---------------------------------------------------------------- 9. observables
    "observables": {
        "primary": {
            "q_dominance": "q = <V4>/<|V2|> cycle-averaged about the instantaneous minimum (the convention "
                           "already used by the classifier)",
            "w_exc": "p_exc/rho_exc cycle-averaged over the last 10 cycles",
            "virial_ratio": "R_vir = <psi_dot^2>/(4<U_exc>), with U_exc measured above the instantaneous "
                            "minimum",
        },
        "secondary": {
            "pump_integral": "W_pump = -int dtau (alpha m_psi^2/E_th^2) Phi^2 psi psi_dot over the crossing "
                             "window",
            "adiabatic_invariant": "J = E_exc/omega(t) evaluated before and after the crossing",
            "zero_crossings": "count of psi sign changes",
            "h_over_mu": "H/mu at the crossing",
            "energy_residual": "|rho_total(t)/rho_total(0) - 1| along the trajectory",
        },
        "why_these": ("the three primary observables are independent diagnostics of the same claim: the energy "
                      "ratio says the quartic term dominates, the equation of state says the mixture is "
                      "radiation-like, the virial ratio says the field is in the quartic oscillator's "
                      "equipartition. Any one of them alone is a scalar diagnostic, which the project's own "
                      "rules forbid"),
        "reported_with": "every observable carries its row id, the classifier version and the refinement level",
    },

    # ---------------------------------------------------------------- 10. thresholds
    "thresholds": [
        {"name": "q_dominance", "rule": "q > 2.0", "status": "PRE_EXISTING_CODE_CONVENTION",
         "justification": ("the necessary energy-dominance boundary of the quartic term: <V4> > 2<|V2|>. It is "
                           "used verbatim by ptum_gate7_nogo_audit.py (q_dom > 2.0) and by the acceptance "
                           "matrix, so it is not chosen here"),
         "where": "ptum_gate7_nogo_audit.py"},
        {"name": "w_exc_band", "rule": "|w_exc - 1/3| < 0.05", "status": "PRE_EXISTING_CODE_CONVENTION",
         "justification": ("the same 0.05 band as the existing classifier. Its numerical justification is the "
                           "cycle-averaging error: with >= 10 cycles inside the window and O(1e-9) solver "
                           "tolerance, the sampling error of a cycle average is at the 1e-3 level, so 0.05 is "
                           "~50x the resolution floor and cannot be tolerance-limited"),
         "where": "ptum_gate7_nogo_audit.py"},
        {"name": "virial_band", "rule": "|R_vir - 1| < 0.10", "status": "ANALYTIC_DERIVED",
         "justification": ("for a pure quartic oscillator <psi_dot^2> = 4<U>, so R_vir = 1 exactly; the 10% band "
                           "is the declared tolerance for a finite cycle window and for the admixture of the "
                           "quadratic term at the 2<|V2|> level"),
         "where": "analytic"},
        {"name": "tolerance_stability", "rule": "the classification must not change between rtol 1e-10 and 1e-11",
         "status": "NUMERICAL_RESOLUTION", "justification": "a classification that depends on the solver "
         "tolerance is a property of the solver", "where": "declared ladder"},
        {"name": "grid_stability", "rule": "the classification must not change on the 1001..16001 ladder",
         "status": "NUMERICAL_RESOLUTION",
         "justification": "the cycle average is computed from output samples; the ladder bounds that error",
         "where": "declared ladder"},
        {"name": "pump_bound_vs_threshold", "rule": "the analytic upper bound on W_pump is compared with the "
         "energy needed to reach q = 2 at the same point", "status": "UNRESOLVED",
         "justification": ("no closed-form bound on the pump integral exists yet for a time-dependent "
                           "m_eff^2(Phi(t)); the bound must be derived before a NOT_FOUND result may be "
                           "called a falsification. Until it is, a null grid result is NOT_FOUND, not a "
                           "refutation"),
         "where": "to be derived (P01 step 2)"},
        {"name": "quartic_fraction_decision", "rule": "H1 is SUPPORTED if >= 1 grid point with zero seed "
         "satisfies all three primary criteria on both integrators and both ladders; otherwise NOT_FOUND "
         "or FALSIFIED per the pump bound", "status": "DESIGN_DECISION",
         "justification": ("the hypothesis is existential ('there exists a region'). Requiring one clean point "
                           "is the weakest existential test; requiring a volume fraction would be a stronger "
                           "claim and is deliberately not made here"),
         "where": "this document"},
    ],

    # ---------------------------------------------------------------- 11. controls
    "controls": {
        "positive": [
            {"id": "C1", "what": "the published low-scale underdamped seeded row (V0=1e58, psi=psi_0, "
                                 "psi_dot=5 mu psi_0) which the existing scan classifies as quartic",
             "expected": "q > 2, |w_exc - 1/3| < 0.05", "why": "if the new pipeline cannot reproduce a "
             "classification that already exists, the pipeline is wrong and no null result is admissible"},
        ],
        "negative": [
            {"id": "C2", "what": "baseline V0=1e64, zero seed", "expected": "not quartic; w_exc -> -1",
             "why": "the overdamped case the Task-1 matrix already resolved"},
            {"id": "C3", "what": "coupling term switched off (alpha -> 0 with Phi_c held fixed)",
             "expected": "W_pump = 0 to round-off and no quartic point",
             "why": "isolates the pump: without it the hypothesis must fail, or the classifier is measuring "
                    "something else"},
            {"id": "C4", "what": "H = 0, fixed Phi: the exact quartic double-well oscillator",
             "expected": "w_exc = 1/3 and R_vir = 1 to integrator accuracy",
             "why": "an analytic limit in which the answer is known; this is the negative control that tests "
                    "the *observables*, not the model"},
            {"id": "C5", "what": "the gate-7 no-go configuration", "expected": "Q -> 0.5, w_exc in [-2/3, 0]",
             "why": "the no-go must be reproduced by the same pipeline that would refute it"},
        ],
    },

    # ---------------------------------------------------------------- 12. systematics
    "systematics": [
        {"source": "output-grid resolution", "how_bounded": "1001..16001 ladder on every quartic row"},
        {"source": "solver tolerance", "how_bounded": "rtol 1e-10 / 1e-11 ladder"},
        {"source": "cycle-averaging window", "how_bounded": "recompute the averages over the last 5, 10 and 20 "
                                                            "cycles; the classification must not change"},
        {"source": "initial-time placement relative to the threshold",
         "how_bounded": "the same construction as the published scan; the crossing time is reported per row "
                        "and rows whose crossing lies within 1% of t_end are flagged UNRESOLVED"},
        {"source": "Phi_c uncertainty from the inflation endpoint",
         "how_bounded": "Phi_c from the exact epsilon_H=1 endpoint is the declared value; its numerical "
                        "uncertainty is propagated by a 3-point variation and quoted with the result"},
        {"source": "parameter-space sampling bias", "how_bounded": "log-spaced grids are declared; no adaptive "
                                                                 "sampling is used in v1.0, so no sampling "
                                                                 "bias is introduced, at the cost of coarse "
                                                                 "coverage"},
        {"source": "classifier sensitivity", "how_bounded": "the thresholds are frozen with the hash; the "
                                                            "distance of each quartic row from each threshold "
                                                            "is reported so that a near-threshold row is "
                                                            "visible rather than hidden"},
    ],

    # ---------------------------------------------------------------- 13. independent validation
    "independent_validation": {
        "route_a": "DOP853 in cosmic time t (the production route)",
        "route_b": ("Radau in the same variable, with the state rescaled as in "
                    "dimensionless_state_scale_metadata; different order, different error control"),
        "route_c": ("a leapfrog/Verlet integration of the same potential in the H = 0 limit, where the "
                    "equations are Hamiltonian and the energy is conserved to a known symplectic error"),
        "what_must_agree": "the classification flag and the three primary observables to within their "
                           "declared bands, on every quartic row and on 10% of the rest",
        "what_may_differ": "timing of the crossing at the level of the integrator tolerance; the value of "
                           "W_pump at the level of the tolerance ladder",
        "shared_and_not_independent": ["the potential", "the parameter grid", "the classifier definition",
                                       "the cycle-averaging window"],
        "statement": ("no claim of independence beyond this list is made. A genuinely independent "
                      "implementation of the model does not exist in this repository"),
    },

    # ---------------------------------------------------------------- 14. archiving
    "archiving": {
        "package": "validation/v2.8_p01_quartic_volume_scan/",
        "per_row": "one JSON record: row id, parameters, ICs, integrator settings, classification, the three "
                   "primary observables, the secondary observables, the flags (UNDECIDED / near-threshold), "
                   "and the classifier version",
        "profiles": "an NPZ with the time series for every row that classifies as quartic and every control "
                    "row",
        "manifest": "SHA-256 of every file, self-excluded, plus the SHA-256 of the threshold block and of the "
                    "classifier script; the pre-registration hash is recorded *inside* the campaign manifest",
        "immutability": "the campaign may not modify validation/v2.1..v2.7; the audit script re-verifies them",
        "naming": "rows are never deleted or renumbered; a superseded row keeps its id and gains a "
                  "superseded_by field",
    },

    # ---------------------------------------------------------------- 15. failure and retry
    "failure_and_retry": {
        "policy": [
            "a failed integration is recorded as UNDECIDED with the solver message and the work counter",
            "one retry per row with Radau; the retry settings are recorded and both attempts are archived",
            "a row whose classification differs between the two integrators is UNDECIDED, not majority-voted",
            "a campaign in which more than 10% of the primary arm is UNDECIDED is reported as INCONCLUSIVE "
            "before any fraction is quoted",
            "no row is ever silently dropped, and the denominator of every fraction is the full row count",
        ],
        "why": "the project rules forbid weakening a test to obtain green output; the equivalent here is "
               "dropping hard rows to obtain a clean fraction",
    },

    # ---------------------------------------------------------------- 16. change management
    "change_management": {
        "freeze": ("the threshold block (this module's thresholds list) is hashed. The campaign script "
                   "refuses to run if the hash of the loaded threshold block differs from the hash recorded "
                   "in the pre-registration"),
        "amendment": ("any change to a threshold, a range, an observable or a control requires a new version "
                      "(1.1, 1.2, ...) committed BEFORE the corresponding run, with a changelog entry that "
                      "states what changed and why, and the previous version stays in the tree"),
        "post_hoc": ("after the campaign starts, a changed threshold invalidates the campaign: the results may "
                     "still be reported, but as *exploratory*, and the pre-registered status of P01 is lost"),
        "who": "the change is recorded in the repository, not in a message: the file, its hash and the commit",
    },
}

# --------------------------------------------------------------------------- outputs to other branches
# Every output carries the nine mandatory fields. Fields that can only be filled by the campaign say so.
OUTPUTS = [
    {
        "id": "O1", "name": "quartic-dominance classification per row",
        "source_data": "validation/v2.8_p01_quartic_volume_scan/rows/*.json (to be produced)",
        "production_method": "the frozen classifier: q > 2, |w_exc - 1/3| < 0.05, |R_vir - 1| < 0.10, applied "
                             "to the cycle-averaged last 10 cycles",
        "parameters": "the row's V0, lambda_psi, m_psi, phi_offset, seed",
        "units": "dimensionless (q, w_exc, R_vir)",
        "numerical_uncertainty": {"value": None, "status": "TO_BE_MEASURED",
                                  "method": "spread across the tolerance and grid ladders"},
        "convergence": {"value": None, "status": "TO_BE_MEASURED",
                        "method": "classification must be identical on both ladders"},
        "independent_validation": {"value": None, "status": "TO_BE_MEASURED",
                                   "method": "DOP853 vs Radau agreement on the flag"},
        "permitted_interpretation": ("'in the homogeneous post-threshold two-field truncation, at the declared "
                                     "grid point, the excitation energy about the instantaneous minimum is "
                                     "quartic-dominated by these three criteria'"),
        "forbidden_interpretation": [
            "that a quartic fluid exists cosmologically",
            "that the region is quantum-seeded or an attractor",
            "that a defect network or relic abundance follows",
            "that Gate 7 has moved",
        ],
    },
    {
        "id": "O2", "name": "energy actually delivered by the coupling across the threshold",
        "source_data": "the same rows; the W_pump integral is computed in the same pass",
        "production_method": "W_pump = -int (alpha m_psi^2/E_th^2) Phi^2 psi psi_dot dtau over the crossing "
                             "window, with the window edges recorded",
        "parameters": "row parameters; window definition",
        "units": "GeV^4 for the density-like integral; also reported as a fraction of the quartic threshold "
                 "energy at the same point",
        "numerical_uncertainty": {"value": None, "status": "TO_BE_MEASURED",
                                  "method": "window-edge variation and tolerance ladder"},
        "convergence": {"value": None, "status": "TO_BE_MEASURED", "method": "same ladder"},
        "independent_validation": {"value": None, "status": "TO_BE_MEASURED",
                                   "method": "cross-check against the change in the excitation energy over the "
                                             "same window"},
        "permitted_interpretation": "the coupling delivered this much energy into the psi sector over this window",
        "forbidden_interpretation": ["that the transfer is a thermal or dissipative process",
                                     "that Q_psi^0 as defined in the stress split equals this integral "
                                     "without an explicit derivation"],
    },
    {
        "id": "O3", "name": "adiabatic-invariant residual across the crossing",
        "source_data": "the same rows",
        "production_method": "J = E_exc/omega(t) evaluated before and after the crossing; report J_after/J_before",
        "parameters": "row parameters", "units": "dimensionless",
        "numerical_uncertainty": {"value": None, "status": "TO_BE_MEASURED", "method": "tolerance ladder"},
        "convergence": {"value": None, "status": "TO_BE_MEASURED", "method": "ladder"},
        "independent_validation": {"value": None, "status": "TO_BE_MEASURED", "method": "second integrator"},
        "permitted_interpretation": "the degree to which the crossing is non-adiabatic at this point",
        "forbidden_interpretation": ["that a particle number has been defined", "that the residual is a "
                                     "production cross-section"],
    },
    {
        "id": "O4", "name": "the analytic pump bound (or its absence)",
        "source_data": "derivation document (to be written); no simulation data",
        "production_method": "closed-form upper bound on W_pump for a time-dependent m_eff^2(Phi(t))",
        "parameters": "the dimensionless groups", "units": "GeV^4, reported as a ratio to the threshold energy",
        "numerical_uncertainty": {"value": None, "status": "TO_BE_DERIVED"},
        "convergence": {"value": None, "status": "NOT_APPLICABLE"},
        "independent_validation": {"value": None, "status": "TO_BE_DERIVED",
                                   "method": "must be checked against the measured W_pump on the control arm"},
        "permitted_interpretation": "an upper bound; if it lies below the threshold everywhere, H1 is falsified",
        "forbidden_interpretation": ["that the bound equals the delivered energy", "that the bound is tight"],
    },
    {
        "id": "O5", "name": "regression status of the published 100-row grid",
        "source_data": "the control arm (published grid verbatim)",
        "production_method": "re-run and compare classification flags with the published matrix",
        "parameters": "as published", "units": "flags",
        "numerical_uncertainty": {"value": None, "status": "TO_BE_MEASURED"},
        "convergence": {"value": None, "status": "TO_BE_MEASURED"},
        "independent_validation": {"value": None, "status": "TO_BE_MEASURED"},
        "permitted_interpretation": "whether the new pipeline reproduces the published classifications",
        "forbidden_interpretation": ["that a reproduced flag validates the physics", "that a mismatch is a "
                                     "discovery — it is first a pipeline discrepancy"],
    },
    {
        "id": "O6", "name": "the volume map in dimensionless groups",
        "source_data": "O1 aggregated over the primary arm",
        "production_method": "classification per (log V0^{1/4}/E_th, log m_psi/E_th, lambda_psi) cell",
        "parameters": "the three groups", "units": "dimensionless",
        "numerical_uncertainty": {"value": None, "status": "TO_BE_MEASURED"},
        "convergence": {"value": None, "status": "TO_BE_MEASURED"},
        "independent_validation": {"value": None, "status": "TO_BE_MEASURED"},
        "permitted_interpretation": "where, in the declared coarse grid, the classification is quartic",
        "forbidden_interpretation": ["that the grid resolves the boundary", "that a cell boundary is a "
                                     "physical phase transition"],
    },
]
