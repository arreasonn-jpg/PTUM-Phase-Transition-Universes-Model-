# PTUM 10/10 Scientific Acceptance Matrix

This file defines the evidence required before PTUM can be called scientifically and computationally ready. A passing CI workflow is necessary but not sufficient. A phenomenological ansatz is not counted as a microscopic derivation, and an author-reported result is not counted as independently reproduced.

## Acceptance gates

| Gate | Required evidence for 10/10 | Current status |
|---|---|---|
| 1. Complete action and conventions | One explicit covariant action; fixed metric/sign conventions; all fields, dimensions, gauge representations, potentials, couplings, real/complex field choices and symmetry-breaking structure specified | **MET (classical tree-level EFT)**. The minimally coupled Einstein + PTUM + chiral-SM action, field representations, canonical dimensions, Higgs and Yukawa potentials, dimension-five PTUM operators, and the explicit ψ/Φ_res symmetry scope are specified. The manuscript now displays the exact per-generation SU(3)^3, SU(3)^2U(1), SU(2)^2U(1), U(1)^3 and mixed gravitational-U(1) anomaly sums; a Fraction-based registry audit checks these and the even-doublet SU(2) Witten condition. Quantum/UV completion remains outside this gate and open separately |
| 2. Inflation-to-waterfall connection | Exact inflation endpoint; threshold crossing in the same coupled background; stability of all modes before crossing; quantum seed prescription | **PARTIAL**. The wrapper initializes from the integrated single-field inflationary trajectory at Phi=(1+start_fraction)Phi_c and evolves the expanding psi-bar=0 invariant background through Phi_c. Linear psi_k modes are initialized in a first-order adiabatic vacuum in the stable phase and evolved through tachyonic intervals with Wronskian and adiabaticity checks; the exact-head regression verifies that the initial field and velocity match the inflationary trajectory. The finite-band pre-threshold audit separates physical mass/frequency from canonical X_k=a^(3/2)psi_k frequency. New coupled pre-threshold backreaction audit `ptum_gate2_prethreshold_audit.py` (`V0=1e64`, finite band `k/mu in [20, 200]`) confirms `min(omega_phys^2/mu^2)=356.83 > 0`, `min(Omega_canon^2/mu^2)=350.72 > 0`, `max|rho_psi_ren|/rho_phi=2.78e-11`, `max|<psi^2>_ren|/psi_0^2=0.0256`, Wronskian error `7.31e-8`, and threshold-crossing shift `|delta tau_c|=2.061e-14 mu^-1` relative to `include_backreaction=False`. This remains **PARTIAL**: the backreaction uses a finite k-band only; continuum Hadamard UV renormalization, IR/UV-complete initial-state prescription, metric perturbations, nonlinear rescattering, and SM sources remain absent |
| 3. Hilbert tensors and conservation | Every sector tensor derived from the same action; all Q_i^nu derived; sum of currents cancels; numerical conservation converges independently with solver tolerance and timestep | **PARTIAL**. The classical tree-level gauge, Higgs, chiral-fermion and PTUM Hilbert tensors and all interaction currents are written from one action. New numerical audit `ptum_gate3_conservation_audit.py` verifies across 20 random 4D inhomogeneous states that the 5-sector action-derived currents (`Phi, psi, SM, DM, DE`) cancel to `max_rel=4.62e-18` (negative control dropping `DE`: `2.93e-4`), and verifies coupled FRW conservation convergence: `rtol=1e-5..1e-11` drives state error monotonically (`1.71e-5 -> 9.43e-8 -> 1.72e-9 -> 3.06e-11`) and `C_FRW` down (`6.02e-8 -> 3.25e-10 -> 7.94e-12 -> 1.16e-12`); output `dt` halving (`401 -> 3201` points) drops `C_FRW` from `1.70e-11 -> 4.29e-12 -> 1.16e-12 -> 5.35e-13` (observed order `1.69`, near 2.0 until reaching solver floor; double-counted `U_int` negative control gives `2.88e-3`). Remains **PARTIAL** because SM gauge/Higgs/fermion dynamical fields are still not evolved in the solver |
| 4. Background numerical solution | Stable expanding-FRW integration; positivity/domain checks; independent energy and continuity diagnostics with robust background-energy normalization; timestep and solver-tolerance convergence | **MET for the homogeneous two-field post-threshold background domain**. Exact simulation source head \texttt{b388bfe371b46b229266320a4a3edc9812a65e18}: 100/100 baseline trajectories and the paired 500/500 integration, 400-comparison study passed. All 100 output-grid comparisons passed; every finite-difference continuity residual decreased on the 4,001-to-256,001 grid refinement (median observed order 0.9906; minimum reduction factor 1.3797). Successive tolerance refinements passed 98/100, 99/100, and 100/100; three intermediate comparisons exceeded strict limits but were resolved by subsequent refinement. State/classification error envelopes were monotonic, all 100 regime flags and metric-availability patterns were unchanged across five profiles, and the finest adjacent comparison passed 100/100. This gate remains limited to homogeneous post-threshold equations and does not close Gates 2 or 5 |
| 5. Waterfall/tachyonic dynamics | Inhomogeneous mode evolution, correct vacuum initial conditions, lattice or validated mode treatment, backreaction, rescattering and defect-topology analysis | **NOT MET**. The two-field classical lattice now evolves both \(\Phi(\mathbf x)\) and \(\psi(\mathbf x)\), includes nonlinear scalar mode coupling, classical rescattering and a volume-averaged FRW source. Exact-head workflow [46854911064](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46854911064) on commit `40b21ae30913e650fde7656b04df32bcfcd53578` completed 31 unique classical integrations, 33 profile records, and zero integration failures. The Gaussian delta-sequence coarea estimator gives a positive finest-triplet observed order of 1.9783 for wall area; the final three adjacent spatial comparisons are below 2% (96→128: 0.3128%; 128→160: 0.1448%; 160→192: 0.07894%). The final five spatial pairs pass, but the first five coarse pairs remain above 2%, so the complete spatial ladder is not converged. Periodic replication is an exact tiling control, not statistical finite-volume convergence; the eight-member phase ensemble is classical sensitivity only. The classical-lattice audit explicitly reports no continuum limit, quantum-vacuum seed, vacuum subtraction, counterterms, renormalized stress/force, metric perturbations, anisotropic-stress backreaction, or SM sources. Per `PTUM_PHYSICS_DECISIONS_2026-12-10.md`, D1 keeps \(\psi\) real; the original D1.2 SM-derived bias route failed (10.7 dex portal, 18.0 dex fermion–Higgs) and is retained as a **historical** criterion rather than a current requirement after the later 2026-12-10 decision adopting explicit phenomenological breaking \(V_{\rm bias}=-\epsilon_\psi\psi\) (`DECLARED`, not derived). The earlier `network_coarsens` pass and `C_wall = 0.72` reading are **retracted**: `ptum_network_diagnostics.py` (schema v2) confirms via 5 independent diagnostics (scaled area `A a`, crossing drift, 3D sign-mask Hamming distance, periodic 6-connected components and exact cubical Euler characteristic, and 3D structure factor `S(k)`/`k_peak`/`L_corr` plus autocorrelation length) across 4 seeds that the superhorizon box stays frozen and dilutes as `1/a`; `C_wall = 1.0` is a conservative benchmark, not a measured scaling coefficient. `ptum_gate5_closure.py` (schema v3) reports **NOT MET** with three active blockers on the current claim: `network_coarsens` (**FAIL**), `wall_annihilation_under_bias` (**NOT_VALIDATED**), and `conditional_analytic_disappearance_before_bbn` (**CONDITIONAL**). Quartic normal ordering (`PROVISIONAL_PASS`, `delta_lambda/lambda = -1.74` at 32³) and energy-weighted classicality (`PROVISIONAL_PASS`) do not close the interacting quantum-renormalized waterfall or defect-annihilation requirements. **2026-12-18 single-convention consistency audit** (`ptum_gate5_consistency_audit.py`, `tests/test_ptum_gate5_consistency_audit.py`): `H_ann = ΔV/σ` is now the only definition in every code path — `ptum_explicit_breaking.bbn_condition` formerly used `H_ann = ΔV/(C_wall σ)`, which agreed only at the benchmark `C_wall = 1.0` (divergence exactly `1/C_wall`; now quantified, not used) — and the quoted `H_ann = 295.2 GeV` / `H_dom = 528.2 GeV` pair is reconciled at one VEV/ΔV/σ per row (analytic row: 295.2 / 530.035 GeV, required tilt 7.90e28 GeV³; measured-16³ row: 295.8 / 528.2 GeV, required tilt 7.856e28 GeV³; domination controls in both rows; declared `ε = 4.4e28 GeV³` beats BBN by 58.5 e-folds but sits below the `C_wall = 1.0` domination bound). This closes the analytic bookkeeping item only — the three Gate 5 blockers above are untouched |
| 6. Resonance and relic abundance | Expanding-background mode equations; converged monodromy/Floquet growth; momentum integration; backreaction; thermalization and entropy dilution; independently reproduced relic abundance | **NOT MET**. The waterfall wrapper evolves a finite band of linear modes through the tachyonic interval on a supplied single-field FRW background. A separate free Minkowski squeezed-state oracle now verifies finite-band IR/UV cutoff and momentum-grid convergence against adaptive quadrature, but the actual PTUM expanding-background spectrum remains unconverged. Self-consistent quantum mean-field (Hartree) backreaction is present since 2026-12-16 (`ptum_resonance_relic.py`): Wronskian, energy/continuity and momentum-grid controls are implemented and test-pinned, and a classical 3D Minkowski lattice comparison against the same-parameter Hartree run exists (`ptum_gate6_preheating_3d.py`); in that examined classical Minkowski comparison, at `q=-10`, the Hartree excitation fraction is `4.6x` the lattice value — a property of this setup only, not a universal Hartree error factor. Not validated: quantum nonlinear scattering beyond Hartree, the full backreaction chain tied to expanding PTUM cosmology, a converged PTUM monodromy/Floquet/relic calculation, thermalization and entropy dilution. `g_dm` and `m_chi` are declared parameters, not derived from the fundamental action, and the relic abundance remains a conditional bookkeeping calculation. Evidence: `reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md` — momentum-grid (`N_k`) convergence is test-pinned; the `k_max` UV sweep is audit-recorded but not test-pinned; no IR (`k_min`) sweep of the backreacting resonance grid is recorded; the audit numbers are SHA-bound to the current module bytes but are not connected to raw run logs or regeneration parameters; and Gate 6 outputs are not connected to Gate 8 initial conditions. The research direction is now fixed by `PTUM_PHYSICS_DECISIONS_2026-12-10.md` D2 (Γ_ψ derived from operators, BBN-bounded log scan, temperature-dependent g_*, T_reh computed rather than chosen); the verdict is unchanged |
| 7. Proxy-fluid realization | Demonstrate a stable parameter region with the required averaged equation of state, sound speed and anisotropic stress from the dynamics; show convergence and perturbative stability | **NOT MET**. The exact-head 100-row scan has 5/100 quartic-classifier rows, all in the low-scale underdamped control with the largest manually imposed classical seed \(\psi_{\rm init}=5\psi_0\) and offset \(0.01\Phi_c\); none of the 50 high-scale threshold-matched trajectories passes. Their \(w_{\psi,\rm exc}=0.3722\text{--}0.3736\), \(Q=10.65\text{--}11.07\), virial ratio \(0.9061\text{--}0.9096\), and \(H/\omega\simeq6.9\times10^{-5}\text{--}7.0\times10^{-5}\) are stable across all five tested homogeneous grid/tolerance profiles. This is a narrow classical control, not a quantum-seeded attractor or microscopic proxy-fluid. Sound speed, anisotropic stress, inhomogeneous stability and robust parameter-volume evidence remain absent. The research direction is now fixed by `PTUM_PHYSICS_DECISIONS_2026-12-10.md` D3 (the proxy fluid is the ψ quartic condensate; w=1/3, c_s^2=1/3, σ=0 are measurement targets, not assumed results); the verdict is unchanged |
| 8. Reheating and entropy | Full energy partition from the coupled trajectory; decay/thermalization rates; BBN-compatible thermal history; comoving entropy calculation | **PARTIAL**. The repository includes conditional broken-phase scalar/pseudoscalar two-body and electroweak-symmetric chiral three-body vacuum widths (calculation infrastructure for vacuum decay widths), plus a continuous constant-\(w_c\), constant-\(\Gamma\), constant-\(g_*\) condensate/radiation FRW integrator and a newer smooth variable-\(g_*(T)/g_{*s}(T)\) comoving-entropy (`u=S_tilde^(4/3)`, BDF) reheating integrator (`ptum_thermal_history.py`); the continuous-decay and variable-g* solvers are implemented, and their energy and entropy ledgers are audited by numerical tests. At `log10(Gamma)=-22`, `T_var=1.1598e-2 GeV` (`g_*=10.75`) is `+70.8%` hotter than the constant-`g_*=100` reference (`T_var/T_const(100)=1.7078`; scaling expectation `(100/10.75)^(1/4)=1.746`), and kinematic thermal-mass shutoff (`broken_phase_dirac_pair_width`) drops `Gamma` smoothly to `0` at `m_f/M_psi=0.50`. This remains a conditional benchmark, not a PTUM-derived prediction: Wilson coefficients and decay widths are not derived from the PTUM fundamental action, and the cutoff, a realistic table-based QCD equation of state, self-consistent temperature-dependent particle masses, coupled energy partition, thermal blocking/enhancement, inverse processes, portal pair production and nonperturbative preheating remain unresolved; Gate 6 outputs are not yet connected to Gate 8 initial conditions. Evidence: `reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md` — the variable-g* comparison (`T_var`, `T_const(100)`, `+70.8%`, thermal-mass shutoff) is audit-recorded (not test-pinned) and is not connected to raw run logs or regeneration parameters. |
| 9. Observational reproducibility | Public exact CLASS patch; pinned version/commit; complete configs, likelihoods, data, chains and commands; independent rerun reproduces posteriors and model comparison | **NOT MET**. The CLASS patch itself *is* documented and independently verified in-tree (`5/9` inventory items present via `ptum_gate9_evidence_inventory.py`, updated 2026-12-16): `class_patch/ptum_pfd_class_v3.2.0.patch` pins v3.2.0 (`aa92943e`), `clean_tree_apply_log.txt` verifies `git apply --check` and 5/5 `patched_files.sha256` against upstream `v3.2.0`, and `build_and_test_log.txt` verifies clean and patched `class` builds with `0.000e+00` `TT/EE/P(k)` diff at `Delta_N_fluid = 0`, reproduced `H_pfd/H_fs - 1`, and finite `l_max = 5000`. What remains absent is the observational chain (`4/9` missing): Cobaya YAML configs, likelihoods/data versions, MCMC chains, and independent posterior rerun. Reported posteriors therefore remain author-reported |
| 10. Software and manuscript reproducibility | Pinned environment; deterministic seeds; strict data schemas; full CI; clean LaTeX build; no unresolved references or contradictory claims; artifact hashes | **PARTIAL**. On working branch `arena/095c993d-ptum-phase-transition-universe` (2026-12-16), pinned `requirements-ci.txt` (`numpy==2.4.6`, `scipy==1.17.1`, `pytest==9.2.0`) passed **all 46/46 test files (`501 passed, 3 skipped, 0 failed`)** in two batches (`378 passed, 2 skipped` + `123 passed, 1 skipped`). Static audit of `main.tex` (288,597 bytes, 6,319 lines) found **159/159 unique labels (0 duplicates), 85/85 resolved refs, 54/54 resolved citations, 11/11 figures present under `\graphicspath{{figures/}}`, brace balance `0`, and zero stale/contradictory phrases** (no un-retracted `C_wall=0.72` or stale `3/9`). All 20 output objects across the 11 new P2–P4/Gate 2–7 modules declare versioned `"schema"` strings, and SHA-256 digests are recorded in `reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md` §11.13 (`36` dirty text files, `835 KB`, no stray binaries). Remains **PARTIAL** — the earlier rationale that `pdflatex`/`latexmk` are unavailable in this sandbox (so a live PDF rebuild of `main.tex` "awaits GitHub Actions `latex-build` on push") is **superseded**: the `latex-build` job passed on PR #35. The remaining Gate 10 blockers are (i) the four conditional CI jobs — `full-waterfall-scan`, `scan-convergence` and `scan-full-grid-convergence` are opt-in (`workflow_dispatch` / `ptum/full-scan-*` branch / `[FULL-SCAN]` PR title), and `class-cobaya-archive-audit` runs only when `PTUM.zip` is tracked (an absent archive is **skipped, never passed**); (ii) raw NPZ/MCMC archives bound to a hash manifest; and (iii) clean-room reproduction from a clean checkout |

## Current implementation evidence

- Canonical scalar kinetic and stress-tensor conventions use metric signature (-+++).
- The waterfall mass is now
  `m_eff^2(Phi) = m_psi^2 (alpha Phi^2/E_th^2 - 1)`,
  stable above Phi_c and tachyonic below it.
- The exact epsilon_H = 1 endpoint for lambda_phi = 0.02 is approximately 0.98622808 M_Pl. The older epsilon_V = 1 proxy endpoint, approximately 1.387175 M_Pl, is not the exact end.
- The threshold-matched scan derives Phi_c from the exact Hubble-flow endpoint.
- The revised scan uses 50 initial conditions per energy scale, two scales, 4001 output points per trajectory and a 20 mu^-1 time span. It is a homogeneous post-threshold sensitivity scan, not an inhomogeneous waterfall calculation.
- The quartic energy-dominance indicator is Q/2 = <V4>/<|V2|>; the necessary energy-dominance boundary is Q > 2. Independent equation-of-state and virial checks are also required.
- The simulation now has a positive excitation-energy split about the instantaneous real-psi minimum. It preserves total rho and p, and the cycle-averaged w_psi uses this excitation energy; the raw Hilbert split remains separately available. This diagnostic is limited to the pre-reheating two-field truncation.
- A separate free Minkowski squeezed-state audit now verifies fourth-order stress and second-order variance subtraction against adaptive quadrature under independent IR, UV and fixed-band momentum-grid refinements; it is not a PTUM prediction.
- The signed sector source depends on the declared stress-tensor split. Under the current split, Q_psi^0 is negative for dot(Phi) < 0; this is not described as positive energy injection into psi.
- The exact epsilon_H=1 single-field endpoint has V_end/V0 about 0.01926493, K_end/V0 about 0.00963246 and rho_end/V0 about 0.02889739. The idealized instantaneous-thermalization temperature is about 1.72e15 GeV at V0^(1/4)=1e16 GeV and g*=100; this is an upper-limit benchmark, not the coupled energy partition or a reheating prediction.

## Non-negotiable scientific rules

1. Never weaken a failed test merely to obtain green CI. Any tolerance must be justified by a numerical error estimate or convergence study.
2. Never infer a physical phase from one scalar diagnostic. Require independent energy, virial, equation-of-state and stability evidence.
3. Never call the homogeneous post-threshold scan a simulation of the threshold crossing.
4. Never infer quantum vacuum seeding from an exactly zero classical initial condition.
9. Never call a real-scalar Z2 waterfall defect-free: check whether its two tachyonic minima generate domain walls; cosmic strings require a separately specified field manifold and topology.
5. Never call a frozen-background Floquet exponent a relic abundance.
6. Never describe a phenomenological proxy-fluid closure as microscopically realized without a calculation of its production and perturbations.
7. Never call author-reported MCMC output independently reproduced without public inputs and chains.
8. Keep all scientific changes on reviewable branches and PRs. Do not merge or modify main without explicit user instruction.
10. Never merge evidence levels. State which level every number belongs to, with the same terminology in every document: 2D `C_wall` ≠ 3D cosmological `C_wall`; controlled minimal-surface annihilation ≠ spontaneous Kibble–Zurek network annihilation; Hartree relic estimate ≠ full PTUM relic abundance; normal-ordering/tadpole cancellation ≠ full interacting time-dependent renormalization. The current metric-signature standard is `(-+++)`; the old `(+---)` convention must not reappear.

## 10/10 decision rule

PTUM is 10/10 only when all ten gates are **MET**, every numerical claim is reproducible from a clean checkout, the latest full CI and manuscript build pass, and no critical physics or claim-boundary issue remains open. Until then, report the gate statuses above rather than assigning an inflated percentage.


## Latest engineering correction

The high-resolution scan now derives each post-threshold fuel velocity from the integrated single-field FRW trajectory rather than the potential slow-roll formula at an arbitrary displaced field value. The scan validates all 100 expected rows and fails if any integration fails; the JSON summary is written before this gate so failures remain inspectable. The zero-seed cases are marked as exact classical invariant controls, not quantum-vacuum seeds. The coupled threshold crossing, quantum-seeded inhomogeneous evolution and backreaction remain unmet.


## 2026-11-13 classical action completion update

Gate 1 is now **MET for the explicitly stated minimally coupled classical
tree-level EFT**. The manuscript specifies the \(SU(3)_c\times SU(2)_L\times
U(1)_Y\) representations, three chiral generations, complex Higgs doublet,
four real PTUM gauge singlets, all displayed potentials and interaction
operators, canonical dimensions, and the actual symmetry breaking induced by
the odd \(\psi\mathcal O_{\rm SM}/\Lambda\) operator. The tree-level SM
Hilbert tensor is expressed as gauge + Higgs + symmetric on-shell
chiral-fermion (Belinfante) pieces. The ordinary SM Yukawa equations of
motion are included in the on-shell fermion tensor, so the ordinary
Yukawa potential is not added a second time as a separate metric term.
The distinct PTUM operator is outside the SM reference action and is
assigned exactly once through the explicit $-g^{\\mu\\nu}U_Y$ term.

ptum_covariant_action.py and regression tests check the hypercharge
contractions, non-Abelian singlet contractions, and canonical dimensions.
This is an algebraic consistency layer, not an SM field solver. Gate 3 remains
**PARTIAL** because no numerical evolution or independent conservation
convergence has yet been performed with the SM/Higgs/fermion fields active.
The quantum/renormalized effective action, loop-induced curvature operators,
thermal bias of the real-\(\psi\) vacua, and reheating rates remain open.



## 2026-11-13 follow-up: LaTeX and Hilbert bookkeeping

The latest observed 43-test regression step passed, but the LaTeX job
failed because `mathrsfs` was not loaded for `\\mathscr D_\\mu`.
The package is now loaded and a source regression guards its presence.
A further tensor audit removed a duplicate explicit ordinary-SM-Yukawa
term from the displayed on-shell fermion Hilbert tensor; the separate
PTUM interaction $U_Y$ remains assigned once to the SM sector.
The current branch has 45 tests, but these newest changes have not yet
been verified by a fresh CI run. Gate 3 remains PARTIAL until the
independent variational and full-sector conservation checks are complete.



## 2026-11-13 expanding-mode implementation update

The frozen-background Mathieu solver is now complemented by a
linear `integrate_expanding_mode` routine. It integrates the
(chi_k) equation on supplied (a(t)), (H(t)), and
(Phi_{\\rm res}(t)) histories, imposes a first-order adiabatic
vacuum only when the initial WKB condition is satisfied, and reports
the final instantaneous occupation estimate and Wronskian error.
Regression tests cover a de Sitter vacuum-preservation control and
fail-closed rejection of a non-adiabatic initial state.

Gate 6 remains **NOT MET**: the histories are external inputs rather
than a self-consistent PTUM background, and there is no backreaction,
rescattering, momentum-integrated relic abundance or entropy history.
The threshold-matched benchmark remains overdamped. The branch now
contains 47 Python regression tests, but the newest tests and LaTeX
fix have not yet been observed in a fresh CI run.



## 2026-11-13 finite-band spectrum update

The expanding-mode module now evolves each mode on a supplied
(a(t),H(t),Phi_{\\rm res}(t)) history, checks H=dot(a)/a consistency,
and computes a finite-band trapezoidal estimate of n_chi,com over a
strictly increasing k-grid. The finite-band output is explicitly not
extrapolated beyond its input range. Regression tests cover the
vacuum-preservation control and momentum-grid validation.

Gate 6 remains **NOT MET**. Momentum-range and resolution convergence,
a self-consistent PTUM background, backreaction, rescattering,
nonlinear mode coupling, and entropy dilution are still missing.
The latest branch contains 51 tests, but no fresh CI run has yet
verified the newest mode and manuscript changes.



## 2026-11-13 tachyonic interval regression

The expanding mode solver no longer requires (Omega_k^2(t)>0)
throughout the entire supplied history. It requires a real positive
initial frequency for the adiabatic vacuum, permits intermediate
(Omega_k^2<0) intervals, and assigns an instantaneous particle
number only if the final frequency is positive. The initial WKB
derivative is obtained from the derivative of (Omega_k^2), avoiding
a square root of negative intermediate values. A regression test
checks tachyonic growth and Wronskian preservation.

Gate 6 remains **NOT MET** because this solver still uses externally
supplied histories and no self-consistent PTUM production/relic
calculation has been performed. The current branch contains 51 tests;
the latest full CI run is still pending.

## 2026-11-13 claim-boundary correction: nonlinear lattice evidence

The manuscript's former LATTICEEASY subsection described specific
$256^3/512^3$ runs, sub-percent energy conservation, a lattice Floquet
exponent, a dark-matter relic density, defect statistics, and entropy
outputs. The current canonical repository does not expose the solver,
complete run inputs, raw configurations, or machine-readable outputs
needed to reproduce those numbers. The manuscript subsection has
therefore been replaced by an explicit status statement and a
reproduction checklist. Those historical numerical values are
withdrawn from the verified-results record; they are not accepted
evidence for Gates 5, 6, or 8.

Two regression tests were added to ensure that the manuscript keeps
this boundary explicit and describes the proxy-fluid as a
phenomenological closure. The new tests are awaiting the next CI run.


## 2026-11-14 final particle-basis validity gate

The expanding-background mode solver now distinguishes three independent
conditions before reporting an instantaneous occupation number:
(i) the final canonical frequency squared is positive;
(ii) the final first-order WKB measure
$|\\dot\\Omega_k/\\Omega_k^2|$ is no larger than the declared
threshold (default 0.1); and (iii) the canonical Wronskian remains within
the numerical tolerance. A positive final frequency by itself is not
enough to define an adiabatic particle basis. If any condition fails,
the mode occupation is NaN and a finite-band number density is withheld.
The same validity flag is propagated through the waterfall spectrum and
its fixed-band resolution helper.

Two numerical regression tests cover a positive-frequency but rapidly
varying final mass history, verifying that the mode occupation and
spectrum density are withheld. A manuscript source test guards the
claim boundary. The default threshold is a conservative numerical
criterion, not a physical constant; convergence under changing this
threshold remains required before a production result.

### Verification checkpoint

- Workflow run 43501562655, on the previous PR head
  859353fcefcf7ced7efb434d98b31a1ffac97e8d, completed successfully:
  **72 Python tests passed**, the four-trajectory two-scale smoke scan
  passed, and the 41-page LaTeX manuscript compiled and was uploaded.
  The final LaTeX log has zero reported Overfull \\hbox warnings.
- The smoke-scan artifact contains exactly four trajectories, not the
  full 100. The zero-seed rows remain exact classical invariant controls.
  The two nonzero-seed rows were classified as non-quartic or
  insufficient-oscillation-data; neither establishes the proxy-fluid
  regime. These four rows are a CI smoke check only.
- The final-WKB code, documentation and three new regression tests
  bring the branch to 75 tests. They are newer than run 43501562655
  and therefore remain **pending fresh CI verification**.
- The complete 100-trajectory high-resolution scan has not yet produced
  an inspected, validated artifact on the current PR head. No full-scan
  regime conclusion is claimed.

Gate 6 remains **NOT MET**. The mode calculation is still linear on a
prescribed single-field background, has a finite momentum band, and
contains no mode backreaction, rescattering, nonlinear fragmentation,
or entropy dilution. Gates 5 and 7 remain **NOT MET**; the real-scalar
$Z_2$ defect problem and microscopic proxy-fluid perturbation closure
are unresolved. PTUM is not 10/10.


## 2026-11-14 fresh CI verification (supersedes earlier pending checkpoint)

The manuscript wording regression introduced with the final-WKB particle-basis guard was initially stale: workflow 43580694626 reported 74 passed and one failed because the test expected the older phrase "occupation number is withheld", while the manuscript correctly states that both the occupation number and associated finite-band number density are withheld. The regression assertion was aligned to the actual manuscript wording in commit 82ab0f26014de58634386efd1d90b635f6ec9e45.

Fresh PR workflow 43580982470 on that head completed successfully:
- Python regression suite: **75 passed**.
- Two-scale CI smoke scan: four of four integrations succeeded (two per scenario).
- Both scenarios returned one `insufficient_oscillation_data` and one `non_quartic` classification. No quartic proxy-fluid realization was demonstrated.
- LaTeX manuscript build and PDF artifact upload: passed.
- The LaTeX log contains no reported Overfull \\hbox warnings, but it still contains Underfull \\hbox warnings and two float-placement warnings (`h` changed to `ht`). Gate 10 therefore remains PARTIAL rather than clean.

This is a four-trajectory smoke scan only. The 100-trajectory full scan, its strict-JSON artifact, solver-tolerance/time-grid convergence, and classification-stability checks remain outstanding. The full scan must run on an isolated `ptum/full-scan-*` branch so it cannot supersede or cancel the PR workflow.

Gate 10 remains **PARTIAL**. Gates 2--9 retain the statuses in the matrix above; no acceptance gate is promoted by a passing software-only smoke run. PTUM remains **NOT 10/10**.


## 2026-11-14 latest-head verification and full-scan isolation

The documentation-only follow-up commits are on PR head
`d4f5f8b37a526c6fba35d19cb9c0396710da2e1a`. Workflow
`43582227619` completed successfully on this exact head:
- **75 passed** in the Python regression suite;
- four of four smoke integrations succeeded, with zero integration
  failures;
- each scenario still produced one `insufficient_oscillation_data`
  and one `non_quartic` classification;
- the LaTeX PDF build and artifact upload succeeded.

The LaTeX log still contains numerous Underfull \\hbox warnings and
two distinct `h`-to-`ht` float-placement warnings. No Overfull
\\hbox warning or LaTeX error was reported. This is a successful
build, not a warning-free manuscript. Gate 10 remains PARTIAL.

An isolated full-scan execution branch,
`ptum/full-scan-2026-11-14-r2`, was created from this PR head and
received execution-manifest commit
`c101aaed58e44c9f0159ebb806a84d670cd892e2`. It is configured to
run the 100-trajectory full profile without modifying the PR branch
or `main`. At this checkpoint, no completed run or validated 100-row
artifact has been confirmed; the scan result is not yet evidence.

No physical gate is promoted by the 75-test CI result. The coupled
quantum-seeded inhomogeneous waterfall, nonlinear backreaction,
rescattering, converged spectrum/relic calculation, proxy-fluid
microphysics, thermal history, and independent CLASS/Cobaya
reproduction remain unmet or partial as listed in the matrix.


## 2026-11-14 analytic real-psi defect-topology progress

The real waterfall scalar has a genuine pair of degenerate minima in the
unbiased broken phase. The manuscript now derives the planar kink and its
flat-space tension,
`psi_wall=v tanh(mu_eff z/sqrt(2))` and
`sigma_wall=2 sqrt(2) mu_eff^3/(3 lambda_psi)`, at fixed
post-threshold background. It also derives the spinodal source for a
linear tilt `-epsilon_bias psi`, the small-bias vacuum splitting
`DeltaV ~= 2 epsilon_bias v`, and necessary order-of-magnitude
conditions for annihilation before wall domination and BBN.

The new `ptum_defects.py` implements the exact tilted-quartic stationary
minima, the spinodal threshold, the kink tension, and conditional
annihilation/domination estimates. Seven regression tests cover the
static kink equation, numerical tension integral, small-bias splitting,
spinodal disappearance of the false vacuum, zero-bias persistence, the
necessary bias bound, and the dimension-five operator-to-source mapping.

This is analytic defect-topology progress only. The renormalized
`<O_SM>`, Wilson coefficients, thermal history and actual bias are not
specified, and no expanding inhomogeneous network, formation probability,
wall evolution, backreaction or rescattering has been computed. Gate 5
therefore remains **NOT MET**. The new tests and manuscript change are
pending the next CI result.


## 2026-11-14 tilted-domain-wall diagnostic API regression

Workflow `43584145515` on PR head
`5d5247163e52effb8c4edeff26b9cc99a16f0ff4` ran 83 tests and reported
82 passed, 1 failed. The failure was a real public-API omission:
`_tilted_minima` computed the dimensionful true and false stationary
minima, but `domain_wall_bias_diagnostics` did not return those two
values. The moderate-bias regression therefore raised `KeyError:
'true_minimum'`. No physics tolerance was involved.

The diagnostic now exposes `true_minimum` and `false_minimum` as
dimensionful field values, and returns `None` for both when the
metastable minimum disappears at/above the spinodal. The regression
now checks the stationary cubic
`y^3-y-b=0`, positive curvature `3y^2-1>0` at both minima, the
direct potential difference, and the spinodal absence of both minima.
The correction is on the authorized PR branch; a fresh full CI run is
required before marking Gate 10's software status improved.

This does not change Gate 5: the analytic tilted-potential minima and
flat-space kink do not determine the renormalized SM condensate, the
actual bias, the expanding defect-network evolution, or its formation
probability. Gate 5 remains **NOT MET**.

## 2026-11-14 fresh verification after tilted-minimum API fix

Workflow `43585095937` completed successfully on the current PR
head `3f78946668bd43d59953ead562abf158105ec595`:
- **83/83 Python regression tests passed**.
- The two-scale CI smoke scan completed all four integrations with
  zero integration failures.
- Each scenario still contained one
  `insufficient_oscillation_data` and one `non_quartic` result;
  no quartic proxy-fluid phase was demonstrated.
- The 42-page manuscript PDF compiled and was uploaded.
- The final LaTeX pass reported no Overfull `\\hbox` warnings and
  no unresolved-reference warning, but retained numerous Underfull
  `\\hbox` warnings and two `h`-to-`ht` float-placement warnings.
  This is a successful build, not a warning-free build.

The regression failure in workflow `43584145515` (82 passed, one
`KeyError`) is resolved by returning the exact stationary minima
from `domain_wall_bias_diagnostics` and testing their stationarity,
positive curvature and spinodal disappearance. Gate 10 remains
**PARTIAL** because manuscript warnings remain and the full reproducible
100-trajectory scan has not yet been inspected.

The isolated full scan run `43582371029` on
`ptum/full-scan-2026-11-14-r2` remains in progress at the time of this
checkpoint. It was launched from the earlier PR head
`d4f5f8b37a526c6fba35d19cb9c0396710da2e1a`, before the latest
domain-wall diagnostic API correction. No full-scan artifact is
available yet. Its output may be used only after verifying that the
scan-relevant source and configuration are identical to the current
PR head; otherwise the scan must be rerun from the current source.


## 2026-11-14 conditional finite-temperature fermion bias estimator

The real-`psi` defect analysis now includes a finite-temperature,
zero-temperature-subtracted ideal Dirac-gas contribution to the
dimension-five operator bias. For a broken-phase mass eigenstate with
fixed mass and diagonal real mass-basis coupling
`y_psi_f=Re[(C_f)_ii] v_H/(sqrt(2) Lambda)`, with `v_H` the
fixed broken-phase Higgs expectation value, the code evaluates the Fermi-Dirac
integral for `Delta_T <bar(f)f>` and returns the signed source in
the convention `V_bias=-epsilon_bias psi`. The relativistic limit
is `Delta_T <bar(f)f> -> N_c m_f T^2/6`. The manuscript records the
same integral and its sign convention.

The implementation is explicitly conditional: equilibrium free
Dirac gas, fixed broken-phase masses and Higgs expectation value,
zero chemical potential, and no gauge/QCD corrections, thermal
masses, electroweak crossover, non-equilibrium production or
renormalized vacuum condensate. No Wilson coefficients, cutoff,
thermal history or actual PTUM bias are assigned. The result is a
parameterized one-loop estimate, not a wall-lifetime prediction.

Six regressions cover the relativistic limit, dimensional scaling,
zero-mass/zero-temperature limits, signed-coupling cancellation,
input validation and manuscript claim boundaries. The branch now
contains 89 Python tests by source count; the new tests and LaTeX
equations await fresh CI. Gate 5 remains **NOT MET** because the
actual bias and expanding inhomogeneous defect network are not
calculated.


## 2026-11-14 thermal-bias LaTeX layout correction

Workflow `43586022884` completed successfully on
`9902041fa8c2dfaf52eab213cfbbd82612e67b58`: 89 Python tests passed,
all four smoke integrations succeeded, and the 42-page manuscript
compiled. The final log audit nevertheless found an Overfull
`\\hbox` at the long inline broken-phase coupling expression in
the new thermal-bias paragraph. The coupling has been moved to a
display equation in commit `d9455781f0a643f6c1b2badc199bf2fb6fedcab7`.
The fresh LaTeX build on that latest source is pending; Gate 10 stays
PARTIAL until the new log is checked. The previous build also retained
numerous Underfull `\\hbox` warnings and two float-placement warnings.



## 2026-11-15 bounded scan execution and fresh CI checkpoint

The previous isolated full-scan attempt, workflow `43582371029` on
source head `d4f5f8b37a526c6fba35d19cb9c0396710da2e1a`, completed only
20 of 100 trajectories before the hosted runner received a shutdown
signal. The full-scan step was cancelled and no scan JSON/checkpoint
artifact was uploaded. This is an execution failure, not a physical
result; no regime conclusion is drawn from those 20 rows. The old
attempt predates the deterministic solver-work guard below.

The homogeneous integrator and scan runner now:
- count RHS evaluations for every DOP853 trajectory;
- stop a trajectory after a configurable default budget of 100000 RHS
  evaluations, recording the exact attempted count and limit;
- classify a budget-exhausted trajectory as failed, never as a physical
  regime;
- preserve solver method, tolerances, evaluation count and budget status
  in the strict-JSON checkpoint and final summary; and
- print the initial conditions before each trajectory so a stalled row
  is identifiable from the workflow log.

The 100000-call limit is an engineering fail-closed guard, not a physical
cutoff and not a relaxation of `rtol=1e-9` or `atol=1e-12`. Any row
that reaches it remains a failed integration and prevents a passing full
scan. This change is intended to turn an indefinitely long adaptive solve
into an inspectable failure while allowing the remaining grid points to
be attempted.

Workflow `43701174233` completed on PR source head
`5379ec8a2e85e875c9819121b0409ea454cf99e9`:
- **93 Python regression tests passed**;
- all four two-scale smoke integrations succeeded;
- each scenario still returned one `insufficient_oscillation_data`
  and one `non_quartic` result, so the smoke scan does not establish
  quartic proxy-fluid behavior;
- the 42-page manuscript PDF compiled and uploaded;
- the final log audit found no Overfull `\\hbox` warnings and no
  float-placement warnings after splitting the thermal-condensate
  equation and changing two table placements to `[htbp]`;
- Underfull `\\hbox` warnings remain and require a typography review.
  Citation warnings occur during the initial LaTeX pass and are resolved
  by subsequent `latexmk` passes; no unresolved-reference warning is
  present in the final pass.

The fresh full scan has been explicitly armed on PR #2 by a temporary
title marker and is running as workflow `43701420639` on source head
`af9724092c94d8469fcf23a87f29438b2cf8c58a`. The title marker has been
removed after the workflow was queued. At this checkpoint the full-scan
job is in progress; no 100-row artifact or result is yet accepted.

Gate 4 remains **PARTIAL** until timestep and solver-tolerance convergence
are measured. Gate 10 remains **PARTIAL** because Underfull warnings
remain and the bounded full scan is not yet inspected. Gates 5, 6, 7 and
9 remain **NOT MET**. No physical acceptance gate is promoted by the
93-test result or four-row smoke scan. PTUM is **NOT 10/10**.


## 2026-11-15 full-scan artifact audit and current-head verification

Workflow 43701420639 produced a complete 100-row JSON artifact on
source head af9724092c94d8469fcf23a87f29438b2cf8c58a. The job log
shows that this run actually used DOP853 with a 100000-RHS evaluation
budget, not the later intended Radau/1000000 profile. The artifact
digest is sha256:4f98f4320ff5cfccb2917607270a8be86ee20eb9ed21b1e71ec8441660ce5722.
The file parses as strict JSON and contains 100 rows with no NaN or
Infinity tokens:
- High-scale threshold-matched: 49/50 integrations succeeded; 47
  were classified non_quartic, 2 insufficient_oscillation_data, and
  1 failed at the RHS budget.
- Low-scale underdamped control: 48/50 integrations succeeded; 41
  were classified non_quartic, 7 insufficient_oscillation_data, and
  2 failed (one RHS budget exhaustion and one non-finite total density).
- None of the 97 successful rows had quartic_achieved=true.

This artifact is a diagnostic failure record, not an accepted full-scan
result. Comparing source af972... with the current scan source
ca053f58e3713b274e22f0d69bd5ca89863dab26 shows 21 intervening commits
and modifications to ptum_task1_scan.py, ptum_task1_simulation.py,
the workflow and regression tests. Therefore the 97 successful rows
must not be reused as validation of the current implementation.

The latest PR-head verification is now:
- Workflow 43702269416 on the previous head had 96 passed and 2 failed.
  Both failures came from synthetic successful-scan fixtures that did
  not contain all fields required by the strict summary schema. The
  production simulation result schema was not weakened; the fixtures
  were completed in commit ca053f58e3713b274e22f0d69bd5ca89863dab26.
- Workflow 43703059616 then passed 98 tests and all four smoke
  integrations. Its one overflow warning was the deliberate
  non-finite-state regression path; that warning is now explicitly
  asserted rather than left unexamined.
- Workflow 43703509401 on commit b0aa8b32c67a90e0981826ac44c7470c37ff7ce4
  passed 98 tests with no warnings in the pytest summary, all four
  smoke integrations, and the 42-page LaTeX build/PDF upload.
- Each smoke scenario still contains one insufficient_oscillation_data
  and one non_quartic row. The smoke test does not establish the
  quartic proxy-fluid regime.
- The final LaTeX build has zero Overfull hbox and zero float-placement
  warnings. Underfull hbox warnings remain (213 log messages across
  repeated latex passes); the final pass has no unresolved references.

A fresh 100-trajectory run is being triggered from the current PR source
using the workflow's explicit Radau profile, rtol=1e-9, atol=1e-12 and
a 1000000-RHS per-trajectory engineering budget. Its artifact must be
inspected independently. Gate 4 remains PARTIAL until time-grid and
solver-tolerance convergence are measured. Gate 10 remains PARTIAL
because the manuscript still has Underfull hbox warnings and the
current full scan is not yet validated. No physical gate is promoted
by the older DOP853 artifact or the four-row smoke scan.


## 2026-11-15 primordial-background and mode-spectrum claim audit

The public ptum_inflation_background.py module generates the
eight-point scalar-dominated FRW background and first-order
Hubble-flow table. The regression suite checks all eight rows,
the requested 60-e-fold duration, and key reference observables.
This supports reproducibility of the background scan only.

The separately described 200-mode Mukhanov-Sasaki integration is
not reproduced by that module. Its mode solver, raw spectra and
numerical outputs are absent from the repository. The manuscript's
previous wording that called the mode integration numerically
verified with the public background script has been corrected:
the mode-spectrum agreement is now explicitly AUTHOR-REPORTED.
Gate 9 remains NOT MET because neither this mode-spectrum result nor
the CLASS/Cobaya likelihood pipeline has been independently
reproduced. No observational acceptance is inferred from the
background-only CI test.

## 2026-11-15 current-source Radau scan audit and LaTeX regression repair

Workflow 43703987436 ran the 100-trajectory profile on source
f16c89d5a5d8b0506c569cc073688cb435494fad with Radau,
rtol=1e-9, atol=1e-12, and a 1,000,000-RHS engineering guard.
Its uploaded artifact ptum-two-field-full-scan has ZIP digest
sha256:464c73c9907115ce6bc57ec53722fcc4ede4d8f17d0e66db856fcef00f8876a2.
The extracted results JSON contains exactly 100 rows, parses with
non-standard JSON constants rejected, and contains no non-finite
numeric values. The extracted JSON SHA-256 is
b348651738c1a5d35d15432ef2f1d8873ddfa9ea827238f84c1772b6ac1593e3.

- High-scale threshold-matched case: 49/50 integrations succeeded;
  47 successful rows were non_quartic, two were
  insufficient_oscillation_data, and one integration exhausted the
  RHS budget.
- Low-scale underdamped control: 49/50 integrations succeeded;
  42 successful rows were non_quartic, seven were
  insufficient_oscillation_data, and one integration exhausted the
  RHS budget.
- The two failures have the same initial-condition tuple in their
  respective dimensionful benchmarks:
  psi_init=4.460941604639096e12,
  psi_dot_init=0,
  phi_offset=2.4014653823994024e16.
  Both reached 1,000,001 attempted Radau RHS evaluations against the
  1,000,000 limit. They remain failed integrations, not physical
  classifications.
- None of the 98 successful rows satisfies the joint quartic
  classifier. This is a negative result for this finite homogeneous
  post-threshold grid only; it does not rule out other parameter
  regions or inhomogeneous dynamics.
- The median/max finite-difference continuity residual normalized by
  H rho is 3.7233e-2 / 3.7234e-2 for the high-scale rows and
  4.0332e-6 / 1.7795e-4 for the low-scale rows. The chain-rule
  residuals are smaller, but the high-scale maximum reaches
  1.6846e-10. These discrepancies make output-grid and solver
  tolerance convergence mandatory; the 4001-point output is not yet
  accepted as converged.
- Comparing scan source f16c89... with PR head 31b1be... shows
  only documentation and main.tex changes; ptum_task1_scan.py,
  ptum_task1_simulation.py, and the scan workflow are unchanged.
  The artifact is therefore relevant as a diagnostic of the current
  scan implementation, but it fails the all-100-integrations-success
  acceptance requirement.

Workflow 43704489063 on source head 31b1be... passed all 98
Python regressions and the four-row smoke scan, but the LaTeX job
failed with Improper prevdepth at the section following the
Mukhanov-Sasaki subsection. The source contained an orphaned
begin{itemize} with no item and no matching end{itemize}.
Commit c75b972e9ff14d0b576a9436c0486cf8a6112b84 removes that
invalid list, rewrites the subsection so the unavailable 200-mode
calculation is consistently labelled AUTHOR-REPORTED, and avoids
presenting it as a reproduced Planck result. Two regression tests
were then added in commit
68d7a53672bd6a076bfbcd7f4e2828d554c05bfe: a nested LaTeX-environment
balance check and a mode-spectrum claim-boundary check. The source
now contains 100 test functions; these two additions and the LaTeX
repair are awaiting a fresh workflow run.

Gates 4 and 10 remain PARTIAL. Gates 5, 6, 7 and 9 remain NOT MET.
No gate is promoted by the 98 successful scan rows, the smoke scan,
or the Python-only success. PTUM is NOT 10/10.

### Follow-up CI result for the LaTeX repair

Workflow 43705365503 confirms that the orphaned-list correction compiles:
the 42-page PDF was produced, with zero Overfull hbox warnings, zero
float-placement warnings, zero Improper prevdepth errors, and no
unresolved citations or references on the final LaTeX pass. The log
still contains 138 Underfull hbox messages, so Gate 10 is not warning-free.

The same workflow ran 100 Python tests: 99 passed and one newly added
claim-boundary test failed because the phrase "not independently
reproduced" was split across a source newline. This was a brittle
whitespace assertion, not a scientific-code failure. Commit
a5f86d7c8ca746e6948cfa5c391d11a63985ab87 normalizes whitespace before
checking the phrase. The 100-test suite after this test-only correction
is pending fresh CI verification.

### Fresh full verification after the claim-test correction

Workflow 43705535067 on PR head
49933f4f1593327845944266e3412e67a3b545f3 completed successfully:
- Python regression suite: 100 passed in 12.81 s.
- Four-trajectory two-scale smoke scan: 4/4 integrations succeeded.
  Each scale still contains one insufficient_oscillation_data and one
  non_quartic row; this is not evidence of a quartic phase.
- LaTeX: 42-page PDF built and uploaded. Final pass has zero Overfull
  hbox, zero float-placement warnings, zero Improper prevdepth errors,
  and zero unresolved citation/reference warnings. There are still
  138 Underfull hbox messages across the build log.

The new environment-balance and whitespace-normalized claim-boundary
tests both pass. Gate 10 remains PARTIAL because the full 100-row scan
has two failed integrations, solver/time-grid convergence is open,
and Underfull hbox warnings remain. No physical gate is promoted.

### 2026-11-15 manuscript update from the Radau artifact

The critical numerical-status paragraph in main.tex now reports the
current 100-row Radau artifact rather than saying the revised scan is
still uninspected. It records 98 successful integrations and two
RHS-budget failures; no successful row passes the joint quartic
classifier. The high-scale maximum Q is about 1.002, below the Q>2
energy-dominance boundary. The low-scale control has transient
large-seed rows with Q up to about 11.12, w about 0.363 and virial
ratio about 0.890, but only two half-cycles in the final 20 percent,
so the late-time adiabatic diagnostic is unavailable. These are not
a sustained quartic-fluid realization.

The manuscript now states that the BDF cross-check at unchanged
rtol=1e-9, atol=1e-12 and the same RHS guard is running on isolated
execution PR #5. A regression test guards the updated scan-status
claim. The new 101-test source suite is awaiting fresh PR CI.

The 98-row Radau artifact remains diagnostic rather than accepted
converged evidence: two rows failed, output-grid/tolerance convergence
is absent, and the scan is homogeneous and post-threshold. Gates 4
and 10 remain PARTIAL; Gate 7 remains NOT MET.

### 2026-11-15 BDF versus Radau solver cross-check

The isolated BDF full scan (workflow 43705977596, execution PR #5)
produced 100 strict-JSON rows with no non-finite numeric values.
Artifact ZIP SHA-256:
8ec851ad0e92e554a34014d5f5f7227fc305519052aab60014a40ab3bac851e3.
Extracted JSON SHA-256:
7cd7c40081788262d92823846b20ddf4dcf70d30c6c1c97bda011300f6d7bd34.

BDF also completed 98/100 trajectories and exhausted the same
1,000,000-RHS guard on the exact same two rows as Radau. All 98
common successful rows have identical regime labels. Relative
differences between Radau and BDF final values are small:
max 5.99e-7 in Phi, 1.11e-6 in Phi_dot, 4.66e-5 in psi,
2.36e-3 in psi_dot, 6.06e-7 in H, 1.21e-6 in total rho,
and 2.29e-4 in final averaged w. Classification diagnostics agree
closely: max relative differences are 1.27e-5 in Q, 1.32e-6 in w,
and 3.98e-5 in the virial ratio. The maximum absolute difference in
the chain-rule residual diagnostic is 1.15e-10; for the
finite-difference residual normalized by H rho it is 3.33e-6.

This is cross-method agreement for the 98 successful rows, not a
solver-tolerance or output-grid convergence proof. Both methods
fail at the same two trajectories, and the scan remains incomplete.
The next targeted solver probe is DOP853 on those two rows; do not
raise the RHS budget without first inspecting solver behavior.

The follow-up PR #2 workflow 43706959822 on source head
`bebd0bd1e5f75e31d3d0ba8dfe84a9b53293bea0` completed successfully:
- The current regression source contains 103 test functions; the
  Python regression job passed.
- All four two-scale smoke integrations passed.
- The LaTeX manuscript build and PDF artifact upload passed.
- The full 100-trajectory scan was skipped in this regular PR run;
  it is handled on an isolated execution branch.

The previous 101-test pending note is superseded by this fresh
successful workflow. Latest-content verification workflow 43754277984 (isolated CI PR #8)
passed all 103 Python regression tests, the four-trajectory two-scale
smoke scan, and the LaTeX build. The manuscript PDF is 42 pages.
The final LaTeX pass has zero unresolved references, zero unresolved
citations and zero Overfull hbox warnings, but 74 Underfull hbox
warnings remain. Gate 10 therefore remains PARTIAL, not warning-free.

### 2026-11-15 current-source DOP853 execution

The earlier DOP853 execution PR #6 is stale: it was based on
`4227a3e50e2a0564a44a19dea2338dafa328ca53`, while the current PR #2
source at the time of the rerun is `bebd0bd1e5f75e31d3d0ba8dfe84a9b53293bea0`.
Its failed full-scan artifact is retained as historical diagnostic
material and is not accepted as a same-source comparison.

A new isolated execution branch,
`ptum/full-scan-2026-11-15-dop853-current`, was created directly
from PR #2 source commit
`bebd0bd1e5f75e31d3d0ba8dfe84a9b53293bea0`. Draft execution PR #7
was opened against PR #2. Workflow 43753469944 completed successfully:
the Python regression, four-row smoke scan, LaTeX build, and full
100-trajectory DOP853 job all passed. The full-scan artifact has ZIP
SHA-256
`3e758909f191c863b358424be0d7d86a253224fe066e3ceaa279368719e39c8b`;
the extracted strict-JSON result has SHA-256
`e848ff87c8fa3741d65f5fd2909d56db4af567a903d4dc05845cb081d175372c`.
It contains exactly 100 rows, all 100 integrations successful, with
no NaN/Infinity tokens. The high-scale scenario has 48 non-quartic
and two insufficient-oscillation rows; the low-scale scenario has
43 non-quartic and seven insufficient-oscillation rows. No row
passes the joint quartic classifier.

The two trajectories that exhausted the 1,000,000-RHS guard under
both Radau and BDF complete under DOP853, with 7,718 and 1,334 RHS
evaluations, respectively. Both are classified non-quartic by DOP853.
On the 98 rows successfully integrated by all three solvers, all
regime labels are identical. DOP853 versus Radau maximum relative
differences are 3.16e-9 in Phi, 1.18e-7 in Phi_dot, 4.77e-7 in psi,
9.12e-6 in psi_dot, 2.86e-10 in H, and 5.72e-10 in total density.
The maximum relative differences in Q, averaged w and virial
diagnostics are 5.95e-8, 1.81e-8 and 1.77e-7, respectively.

This resolves the all-100-integrations-success requirement for the
declared homogeneous grid using DOP853 and gives strong cross-method
agreement on the 98 common successful rows. It does not independently
validate the two DOP853-only rows against Radau/BDF, and it is not a
solver-tolerance or output-grid convergence proof. The scan remains
homogeneous and post-threshold, not a coupled quantum-seeded
inhomogeneous waterfall. Gates 4 and 10 remain PARTIAL; Gates 5, 6,
7 and 9 remain NOT MET. No physical gate is promoted by a successful
scan or software CI alone. PTUM is NOT 10/10.


### 2026-11-15 targeted tolerance and output-grid convergence

Isolated convergence PR #9 workflow 43754922200 completed:
- 36/36 DOP853 integrations succeeded across four selected trajectories.
- Python regression: 107 passed.
- LaTeX build: successful, 42-page PDF.
- Final LaTeX pass: 73 Underfull hbox warnings; zero Overfull hboxes,
  unresolved references or unresolved citations.
- Full 100-row scan was skipped in this convergence-only workflow.

The four probes were the two rows that exhausted Radau/BDF RHS budgets,
the high-scale row with the largest high-scale Q diagnostic, and the
low-scale row with the largest low-scale Q diagnostic. Tolerances were
`1e-9/1e-12`, `1e-10/1e-13`, and `1e-11/1e-14`; output grids
were 4,001 through 256,001 points.

Across tolerance changes, the maximum final-state relative difference
was 4.75e-7 and the maximum relative difference in Q, averaged w and
virial diagnostics was 3.48e-7. Across the final grid doubling
(128,001 to 256,001), all four regime labels, quartic flags and
late-half-cycle counts were unchanged. Maximum absolute changes were
7.57e-4 in Q_final, 2.57e-4 in w_final, 2.25e-4 in virial_final,
and 6.05e-4 in the maximum finite-difference continuity diagnostic.

The script now encodes provisional targeted-probe limits:
- final-state relative difference <= 1e-6;
- classification-diagnostic relative difference <= 1e-5;
- Q_final, w_final, virial_final and maximum finite-difference
  continuity-diagnostic absolute changes <= 1e-3.

All four selected probes pass these limits. The artifact ZIP SHA-256 is
`d4f80abf0e2705d3d019e67855592efaf7242ee96a90f970798119748a6bfe51`;
the extracted strict-JSON SHA-256 is
`f99e7da8644c399e3bb5ff6d6b08cbffe272ab75c99faad311689fa283a71899`.

This is targeted stability evidence for four trajectories only.
It does not establish convergence of the complete 100-row grid.
Gate 4 remains PARTIAL, and no additional physical gate is promoted.


## 2026-11-15 complete 100-row output-grid comparison

The isolated DOP853 full-grid workflow 43757836487 completed at
256,001 output points. The artifact was downloaded and inspected, not
merely inferred from a green CI badge.

- 256,001-point result: 100/100 successful rows, zero failed rows,
  100 unique row keys, complete checkpoint, DOP853, rtol=1e-9,
  atol=1e-12, 20 mu^-1 duration and the unchanged 1,000,000 RHS guard.
- Direct 128,001 -> 256,001 comparison: all six final-state variables
  (Phi, Phi_dot, psi, psi_dot, H, rho_total) are bitwise-identical in
  the serialized JSON for all 100 rows. The adaptive solver nfev counts
  are also identical. All regime labels, quartic flags, oscillation
  counts, late-half-cycle counts and adiabaticity flags are unchanged.
- Q_final: 96 finite rows; maximum absolute change 1.1011e-3,
  median absolute change 9.5536e-7, maximum symmetric relative change
  1.1297e-4. The maximum occurs in the low-scale control with
  seed=5, velocity=1, offset=0.01.
- w_final: 96 finite rows; maximum absolute change 3.4015e-4,
  median absolute change 1.5264e-4. Its largest relative difference is
  not a useful convergence measure because at least one value is close
  to zero and the estimate changes sign.
- virial_final: 96 finite rows; maximum absolute change 3.4157e-4,
  median absolute change 2.9904e-7, maximum symmetric relative change
  3.7693e-4.
- The median ratio of the finite-difference continuity residual
  (256,001 / 128,001) is 0.5003, consistent with first-order
  output-difference refinement; the observed range is 0.4499--1.0294.
  The sampled maximum chain-rule residual is not monotone: its median
  ratio is 1.0 and its maximum ratio is 11.88, indicating a newly
  resolved local maximum rather than uniform reduction.
- Against the archived 4,001-point baseline, final-state relative
  differences remain bounded by 8.3194e-8 across the six state
  variables, and no classification field changes. However, the
  maximum absolute Q_final, w_final and virial_final changes remain
  6.5194e-2, 1.9880e-2 and 1.9403e-2, respectively. The original
  4,001-point output grid therefore undersampled some cycle-averaged
  diagnostics.
- The provisional 1e-3 absolute Q grid limit is exceeded slightly
  (1.1011e-3) in one row. No tolerance has been relaxed. Full diagnostic
  convergence is still not declared; Q requires a denser or
  independently integrated cycle-average estimator and a justified
  error bound. Gate 4 remains PARTIAL.

Artifact SHA-256:
- 4,001-point baseline ZIP:
  3e758909f191c863b358424be0d7d86a253224fe066e3ceaa279368719e39c8b
- 128,001-point ZIP:
  3e2527d127e2e32fb7ec7305086d95e44eea3bc3daf7aae5cbdf48ea8c169dec
- 256,001-point ZIP:
  882e7d72e2ab62432a0d6d9d6898aeb5922029377e2d435a619588d0f792e280

Workflow 43757836487 passed Python regression, the 100-row refined-grid
scan and LaTeX build. This verifies the scan and build at that head;
it does not close the physical waterfall, backreaction, relic or
observational gates.


## 2026-11-16 latest CI and full-scan opt-in

The last completed workflow on the pre-opt-in commit
`bc1f6dafb689be427631ae3baa79692b9fde1694` was
`43759304001`:

- Python regression: **108 passed** in 20.24 s.
- The two-scale smoke scan completed **4/4** trajectories with zero
  failed integrations.
- The LaTeX job produced a 42-page PDF. Its final pass retained
  73 Underfull hbox warnings and one Overfull hbox at source line 1937.
  The earlier-pass undefined-reference messages disappeared by the
  final pass; the build is successful, but not warning-free.
- The full 100-row scan and targeted convergence jobs were skipped
  because the PR had not yet opted into the long verification path.

To prevent that gap recurring, PR #2 was marked `[FULL-SCAN]`.
The workflow now also runs the existing four-case tolerance/output-grid
probe for that explicit PR #2 opt-in, and a regression test guards this
condition. Workflow commit:
`37b48c41b8342597e910f03e7717c70463fba93b`; test commit:
`c5b3c95e065999dc719b1052db66e3c9855d2d82`.

The new head has not yet completed CI. The next synchronize-triggered
workflow is expected to run the 100-row DOP853 scan and the targeted
four-case convergence probe. The latter is still not a 100-row
tolerance/output-grid convergence study. Gate 4 remains PARTIAL, and
no physical gate is promoted by the successful smoke scan.


## 2026-11-16 dense-output cycle estimator ported to PR #2

The dense-output cycle estimator developed on the isolated PR #11 branch
has now been ported to the canonical PR #2 branch. The PR #2
`ptum_task1_simulation.py` was byte-identical to the estimator's
pre-change base, so the source port did not overwrite later simulation
logic. The implementation:

- locates `psi_dot=0` turning points from the adaptive ODE solver mesh,
  refines root bracketing, and rejects stationary zero plateaus and
  monotonic non-oscillatory histories;
- integrates the cycle moments for Q, quartic virial, excitation
  pressure/density and mean H with adaptive vector quadrature;
- retains the former sampled estimators separately as cross-checks;
- uses one physical-time late-tail definition for the classifier and
  dense-cycle adiabaticity test.

The port includes regressions for the harmonic analytic oracle, non-unit
mu, multiple roots per accepted solver step, root-refinement stability,
adaptive-mesh invariance, real DOP853 step-size stability, malformed
inputs, stationary/monotonic histories and nonuniform physical-time
classification.

A chunked strict-JSON 100-row, 256,001-output-point rerun has also been
added. PR #2's `[FULL-SCAN]` workflow opt-in now schedules three
distinct numerical checks: the 100-row 4,001-point baseline, the
existing four-trajectory tolerance/output-grid probe, and the new
100-row 256,001-point dense-estimator run. The high-resolution job
writes incremental checkpoints and fails closed on missing, duplicate
or unsuccessful rows.

**Validation status:** implementation and tests are committed, but no
CI result or 100-row dense-estimator artifact is claimed yet. The older
PR #11 256,001-point artifact used the sampled estimator and is
historical for the new dense implementation. Gate 4 remains PARTIAL.
The 100-row comparison will be inspected only after the new artifacts
complete; four selected tolerance probes are not full-grid tolerance
convergence.


## 2026-11-16 CI-discovered dense-cycle regressions and correction

The first PR #2 workflow after the dense-estimator port,
`43841837289`, reported **122 passed and 7 failed**. The failures
identified two implementation defects rather than scientific
disagreements:

1. Five legacy classifier regressions supplied empty dense-cycle arrays.
   Because empty arrays have matching shapes, the classifier selected
   the dense branch instead of the sampled compatibility fallback and
   returned `insufficient_oscillation_data`.
2. Two analytic dense-cycle tests ended at (4\pi). Floating-point
   (sin(4\pi)) was a tiny nonzero value with the same sign as the
   preceding sample, so the final endpoint turning point was omitted.

The correction requires at least one dense cycle before selecting the
dense classifier branch and snaps only start/end derivative values
within a scale-relative floating-point roundoff bound to zero. It does
not loosen the root-refinement criteria or any physical classification
threshold. Two direct regressions were added. Fresh CI is required;
the failed run is not treated as a pass.


## 2026-11-16 pre-fix full-scan and targeted-convergence evidence

Workflow `43841837289` ran on dense-estimator head
`f4b62bd13e80466789c40ba272bcd8ad5b0471b8`. The numerical scan jobs
completed, although the workflow as a whole did not pass because the
Python regression job found seven defects later corrected in
`a172c6a72121d63ba8391af9d35ba8d225e39403`.

**100-row 4,001-point baseline job:** 100/100 integrations succeeded,
50 in each scenario, with zero failed trajectories. The provisional
classification count was 5 quartic, 89 non-quartic and 6 insufficient.
All five quartic classifications were in the low-scale underdamped
control at the largest classical seed, (psi_{
m init}=5psi_0), and
the smallest threshold offset, (0.01Phi_c). Their (Q) values were
10.65--11.07, (w) 0.372--0.374, quartic virial 0.906--0.910 and
(H/omega) about (6.9	imes10^{-5}), but they contained only four
or five late half-cycles. These are large classical-seed results, not
quantum-vacuum-seeded evidence or proof of a robust attractor. The
six insufficient rows include exact zero-seed controls; this is
consistent with the classical invariant (psi=0) subspace.

**Targeted tolerance/output-grid probe:** 36/36 integrations succeeded
for four selected cases. It tested output grids 4,001 through 256,001
points and tolerances ((10^{-9},10^{-12})),
((10^{-10},10^{-13})), and ((10^{-11},10^{-14})). All four cases
passed the targeted grid and tolerance limits. The largest adjacent
grid change in the finite-difference continuity residual was
(6.043\times10^{-4}), below the declared (10^{-3}) limit; Q,
virial and w changes were zero at the reported precision. The largest
tolerance-induced classification relative difference was
(9.38\times10^{-7}), below (10^{-5}), and the largest final-state
relative difference was (4.75\times10^{-7}), below (10^{-6}).
This is a four-case probe, not a full 100-row convergence campaign.

The 100-row 256,001-point dense-estimator job was still running when
these results were recorded. The 4,001-point scan and targeted probe
are pre-fix evidence; the endpoint-root correction changes the source
and therefore requires a fresh rerun before they can support final
acceptance. The Python job had 122 passed and 7 failed; no test failure
was hidden or waived. The correction and two focused regressions are
in commit `a172c6a72121d63ba8391af9d35ba8d225e39403`.

The manuscript built successfully to 42 pages, but the final LaTeX
pass retained 73 Underfull hbox warnings and one Overfull hbox at line
1937. Gate 4 remains PARTIAL; Gate 10 remains PARTIAL.


## 2026-11-16 second CI pass: analytic fixture dimensional mismatch

The corrected-head workflow `43842597075` reached 130 passed and one
failed test. The remaining failure was isolated to the synthetic
harmonic quadrature oracle: it passed (mu=1) (and the separate unit
test used (mu=2.5)) while leaving (m_psi) at (10^{13},mathrm{GeV}),
so the model's actual (mu=sqrt{|m_{
m eff}^2|}) was about
(1.41\times10^{12},mathrm{GeV}). The synthetic trajectory's kinetic
moment was therefore (O(10^{-28})) of the potential scale, and the
reported worst-component relative quadrature error correctly became
large. This was an inconsistent test fixture, not a reason to weaken
the error estimate.

The output-grid oracle now uses (mu=mathrm{params.mu}), and the
non-unit-(mu) oracle chooses (m_psi) so the model's (mu) is
exactly 2.5 in the test's units. Both retain strict (10^{-8})
quadrature-error assertions. Fresh CI is pending.


## 2026-11-16 100-row dense output-grid comparison

Workflow `43842597075` on simulation-code head
`10cba1b7419d231811c7e3117449c4caa092831a` completed the baseline,
targeted-convergence and refined-grid jobs successfully. The Python job
had 130 passes and one failure in a synthetic test fixture; the
simulation implementation itself was unchanged by the subsequent
fixture-only correction.

The 256,001-point artifact
`ptum-full-grid-convergence-256001` (artifact ID `14213598714`,
SHA-256
`5408e45ce71558474f21d16ffae92024264108cacac3d415d142240d0b915890`)
records 100/100 successful integrations, 100 unique row keys, zero
failed rows and a complete checkpoint. It uses DOP853 with
(rtol=10^{-9}), (atol=10^{-12}), and 256,001 output points per
trajectory.

A strict row-key join to the 4,001-point baseline matched all 100 rows:

- All six final state variables ((Phi,dotPhi,psi,dotpsi,H,
ho))
  were identical at the reported JSON precision.
- (Q), (w), quartic virial ratio, regime labels and quartic flags
  were identical across the two output grids.
- The maximum difference in the analytic FRW continuity residual was
  (2.98\times10^{-10}).
- The maximum finite-difference continuity residual fell from
  (3.7234\times10^{-2}) at 4,001 points to
  (6.0499\times10^{-4}) at 256,001 points, a factor of 61.5
  reduction. The median fell from (9.7020\times10^{-3}) to
  (1.6127\times10^{-4}).
- Across the 96 rows with cycle data, the maximum relative quadrature
  error estimate was (5.97\times10^{-6}), and the maximum normalized
  absolute estimate was (4.19\times10^{-8}).

The four-case targeted convergence artifact also passed 36/36 runs
across seven output grids and three solver tolerances. Its maximum
continuity-residual grid change was (6.043\times10^{-4}), maximum
classification tolerance difference (9.38\times10^{-7}), and maximum
final-state relative difference (4.75\times10^{-7}).

The baseline classifier still found only five quartic rows, all at the
largest classical seed (5\psi_0) in the low-scale control and smallest
offset (0.01\Phi_c). They had only four or five late half-cycles.
This is not evidence for quantum vacuum seeding or a broad attractor.
The 100-row tolerance campaign is still incomplete, and the corrected
test fixture in commit `7af32e39757f4b4c8cd78f2bda0b1eed9d83d345`
awaits fresh CI. Gate 4 and Gate 10 remain PARTIAL.


## 2026-11-17 current-head CI audit and paired-convergence correction

Workflow 43843783240 completed successfully on PR head
32f33013d81617ac998ddd0707be374f0bb1ecb6:

- Python regression suite: **131 passed** in 25.90 s.
- Four-trajectory two-scale smoke scan: **4/4** successful.
- Homogeneous 100-row baseline: **100/100** integrations, zero failed rows.
- Dense 256,001-point rerun: **100/100** integrations, 100 unique row keys,
  zero failed rows and a complete checkpoint.
- Four-case tolerance/output-grid probe: **36/36** successful integrations.
- LaTeX build: 42-page PDF generated successfully.

Artifact SHA-256 digests reported by GitHub Actions:
- 100-row baseline ZIP: 2ae9179bc475cc83289fc4d4216c768d2dc07c5fe2ec4e1c46eeb76ff601e690.
- 256,001-point dense ZIP: 6504e95396e1799b5162f6074d705a5afc67158291752d24cdffe6ae32be97cb.
- Targeted convergence ZIP: d8a1e2cff1d7f160053068a1a5402a46b320db2d623f690a9d665af6ecb81515.

The three extracted JSON files parse under strict JSON with NaN/Infinity
rejected. Their SHA-256 digests are respectively:
5c86db1631da9efd35f956a266edbd5c30cfdae405de1cb9e6e06029c042c1a2,
663dc5cee842f81fe67d0063e7341aa6fd6c9555ae7c24f07e76a4c055d08035,
and
12af7465fb6b840ff53bbc63fcf93d2c9b21c123e8519e61fa1aaf22b84f988f.

The two separate full scans join to all 100 normalized initial-condition
keys. Their classification labels and flags agree for all rows. Maximum
absolute differences in the cycle diagnostics are 2.01e-9 for Q,
2.00e-10 for averaged w, and 1.39e-10 for the quartic virial ratio.
Maximum symmetric relative differences in the six final-state variables
are: Phi 2.86e-13, Phi_dot 1.86e-11, psi 4.42e-9, psi_dot 8.32e-8,
H 3.36e-13, and total density 6.72e-13. The dense quadrature
relative-error estimate is at most 5.97e-6.

**Important comparison limitation:** the baseline and refined-grid jobs
constructed their endpoint-matched scenario parameters independently.
Their stored Phi_c/M_Pl values differ by about 2.3e-15 relatively,
so the absolute initial conditions differ at roundoff level even though
their dimensionless row keys match. The preceding join is a strong
near-agreement diagnostic, but it is not a perfectly controlled
same-input output-grid experiment. The finite-difference continuity
residual maximum falls from 3.7234e-2 to 6.0499e-4 (about 61.5-fold),
while the maximum difference in the chain-rule residual diagnostic is
3.87e-10. No physical acceptance gate is promoted by this comparison.

To remove that ambiguity, the workflow now includes a paired study with
one shared set of scenario parameter objects and exact initial-condition
values. It will run 100 rows in each of four profiles: 4,001 points at
1e-9/1e-12, 256,001 points at the same tolerance, then 256,001 points
at 1e-10/1e-13 and 1e-11/1e-14. This is 400 integrations and 300
row-by-row comparisons. Strict-JSON checkpoints are written after each
trajectory. The new paired study is pending CI and is not yet evidence.

The scan classifications remain 89 non-quartic, six insufficient and
five quartic. All five quartic rows are in the low-scale control at the
largest classical seed and smallest threshold offset, with only four or
five late half-cycles. They are not quantum-vacuum-seeded results and
do not establish a robust quartic attractor.

The LaTeX build remains successful but not warning-free: the final log
contains 73 Underfull hbox warnings and one Overfull hbox warning at
source line 1937. Gate 10 remains PARTIAL. Gate 4 remains PARTIAL pending
the paired study and coupled inhomogeneous dynamics.


## 2026-11-17 manuscript overfull-line correction (verification pending)

The long complex-Higgs reheating equation was split across an aligned
display, moving the interaction derivative to the right-hand side without
changing the equation or its sign. The source regression now checks the
aligned form and the derivative term. This addresses the previously
reported Overfull hbox at source line 1937 in the source layout; the
next LaTeX build must confirm whether the warning is gone. The 73
Underfull hbox warnings remain unresolved. Gate 10 stays PARTIAL until
a fresh final-pass log is inspected.


## 2026-11-17 paired-study first CI audit and manuscript source correction

Workflow 44056098156 ran on pre-regression-fix head
bf91301c788f7b318f6306ca0a1373c745695d58.

- The homogeneous 100-row, 4,001-point DOP853 baseline completed
  100/100 integrations with zero failed rows. Its strict-JSON output
  contains 89 non-quartic, five quartic and six insufficient-oscillation
  classifications.
- All five quartic labels are restricted to the low-scale control,
  psi_init=5 psi_0, threshold offset 0.01 Phi_c, with four or five
  late half-cycles. They are large classical-seed results, not
  quantum-vacuum-seeded evidence or a robust attractor.
- The four-case targeted tolerance/output-grid probe completed 36/36
  integrations and reported targeted_stability_pass=true.
- The paired 400-run, identical-input study was still running at the
  time of this audit. No paired-study result is claimed.
- Python regression reported 134 passed and two failed. Both failures
  were stale source guards: the Higgs-equation assertion retained
  doubled literal backslashes after the source reflow, and the workflow
  assertion still expected the former ptum_full_grid_convergence.py
  filename. The guards were corrected in
  fbc30429e18aab5395dd21b8f71a9f9e04cbc705, and a test was added for
  the 100 unique shared input rows and all four paired profiles.
- The 42-page LaTeX build succeeded, but inspection of the final compile
  output disproved the earlier assumption that the equation reflow had
  removed the overfull box: one Overfull hbox of 40.16039 pt remains
  at source line 1939, alongside 73 Underfull hbox warnings in the
  final pass.

The displayed Higgs equation has now been shortened by defining the
fermion/Higgs source J_H separately and splitting its two derivative
contributions across an aligned display. This is an algebraic
re-expression of the same variational equation, not a change to the
action or its signs. The regression now guards both derivative terms.
A fresh LaTeX build must verify whether the overfull box is removed.
The Underfull warnings remain unresolved. Gates 4 and 10 remain
PARTIAL; no physical gate is promoted by this CI audit.


## 2026-11-17 action-derived sector-current audit

A small independent algebraic audit module, ptum_sector_currents.py,
now evaluates the transfer four-vectors from the interaction assignments
in the full action. It covers the Phi-psi portal, the psi-Higgs portal,
the dimension-five psi O_SM/Lambda operator, and the chi-Phi_res portal.
The Higgs contribution is expressed through the gauge-invariant
nabla^nu(H^dagger H) contraction, so it includes the real-component
identity corresponding to H^dagger D^nu H+(D^nu H)^dagger H.

The derivation assigns each interaction potential to the sector stated
in main.tex. The non-owner sector receives the field-gradient derivative
of that interaction; the owner receives the negative sum. The module
therefore returns Q_Phi, Q_psi, Q_SM, Q_DM and Q_DE with their total
summing to zero algebraically. All gradients are contravariant; with
(-+++), grad^0=-dot(field). Regression tests compare the portal
derivatives against independent central finite differences, check
pairwise/current-total cancellation, and cross-check the homogeneous
Q_psi^0 sign against the existing two-field solver.

This is an algebraic current audit, not a numerical Hilbert-tensor
divergence calculation and not a full SM/Higgs/fermion evolution.
Gate 3 remains PARTIAL; no conservation gate is promoted until the
full sector fields are dynamically evolved and independent variational
and numerical convergence checks are complete.


## 2026-11-17 paired 400-run study: tolerance convergence not yet met

Workflow 44056098156 completed all four profiles with 400/400
successful integrations, 100 unique rows in every profile, zero
integration failures and 300 row comparisons. The identical-input
4,001-to-256,001 output-grid comparison passed 100/100. The two
solver-tolerance comparisons passed 188/200; 12 comparisons failed
the existing numerical acceptance limits. All classification flags
and regime labels remained unchanged, and the chain-rule residual
difference remained below 3.6e-10. However, the maximum final-state
relative difference reached 9.14e-6 against the 1e-6 limit, and the
maximum relative difference in a cycle classification metric reached
4.37e-5 against the 1e-5 limit. These are real tolerance-sensitivity
failures; no threshold was relaxed.

The failures are concentrated in the phase-sensitive final psi_dot
component for selected low-scale oscillatory rows and in relative
w_final differences where the mean is close to zero for selected
high-scale rows. The absolute w_final differences are small, but the
declared relative criterion is not met. This is not treated as a
successful convergence result.

The paired study now adds a fifth 100-row profile at rtol=1e-12 and
atol=1e-15, with the same 256,001-point grid and exact shared inputs.
This raises the study to 500 integrations and 400 comparisons. The
existing 1e-6 final-state and 1e-5 classification limits are unchanged.
The additional profile tests whether the 12 discrepancies decrease
under a further solver refinement or approach a phase/roundoff floor.
The new profile is pending fresh CI; no outcome is claimed.


## 2026-11-17 Higgs-source layout verified; workflow guard correction

Workflow 44059480978 built the revised 43-page manuscript successfully.
Its compile output contains no Overfull hbox warning, confirming that
the separately defined J_H source removed the previous 40.16039 pt
overflow. Underfull hbox warnings remain (73 in the final compile pass),
so Gate 10 is still PARTIAL and the manuscript is not warning-free.

The same workflow completed the 100-row baseline and the targeted
36-run convergence probe. Its Python regression job reported 136 passed
and one failed assertion: the workflow test expected the ungrouped
string 256001, while the actual workflow comment spells the grid as
256,001. This is a stale text guard, not a numerical or physics failure.
The assertion is corrected to match the checked-in workflow wording.

The paired four-profile 400-run job was still running on that head.
Separately, commit 17b6446c1ad2164f68a40b2ff851c834869a7b17 added a
fifth 1e-12/1e-15 tolerance profile after the first complete paired
study found 12/200 tolerance comparisons outside the unchanged limits.
That 500-run study is pending on the next exact-head workflow. The
sector-current algebra audit is also included on the current branch;
it does not promote Gate 3.


## 2026-11-17 signed Z2-bias interface

The thermal Dirac estimate returns a signed source for
V_bias=-epsilon_bias*psi. The wall-network diagnostic previously
accepted only a non-negative magnitude, so a negative thermal source
could not be passed directly and the preferred vacuum sign was lost.
The diagnostic now accepts either sign, uses the magnitude for the
spinodal and annihilation criteria, and flips the reported true/false
minima when epsilon_bias is negative. It also returns the magnitude
and the preferred-sign flag explicitly.

A regression compares positive and negative tilts: the two stationary
minima must exchange signs, while the positive vacuum-energy splitting,
wall-annihilation estimate and spinodal ratio remain invariant. This
does not predict the Wilson coefficients, renormalized SM condensate,
wall network or its cosmological evolution. Gate 5 remains NOT MET.


## 2026-11-17 chiral-SM versus toy-coupling claim-boundary correction

A stale paragraph in the reheating-current discussion described the
explicit chiral Standard Model action and its Hilbert tensor as still
missing, even though both are defined earlier in the manuscript. The
paragraph is corrected: \(\bar f f\) is now explicitly a generic
vector-like Dirac toy coupling, while the PTUM chiral-SM interaction
remains the gauge-invariant dimension-five operator
\(\psi\mathcal O_{\rm SM}/\Lambda\). The separate real-scalar portal
example is also labelled as a toy model and no longer uses a symbol
that could be mistaken for the Standard Model Higgs field.

This is a claim-boundary and manuscript-consistency correction, not
new physical evidence. Gate 1 remains MET only for the specified
classical tree-level EFT. Gate 3 remains PARTIAL: no full SM/Higgs/
fermion evolution or independent full-sector numerical conservation
convergence has been demonstrated. No other acceptance gate is
promoted by this correction. A fresh regression and LaTeX build are
required before the correction is considered verified.


## 2026-11-17 paired-study profile regression alignment

The paired convergence driver contains five execution profiles: one
4,001-point reference, one 256,001-point profile at the reference
tolerance, and three stricter 256,001-point solver-tolerance profiles
(\(10^{-10}/10^{-13}\), \(10^{-11}/10^{-14}\), and
\(10^{-12}/10^{-15}\)). A stale regression still expected only four
profiles after the fifth tolerance level was introduced. The regression
now checks all five profile names, roles, grids and exact tolerances;
the workflow comment now correctly says four distinct tolerance levels.

This corrects a test/workflow mismatch only. The five-profile, 500-run
paired study has not yet completed on the current head, and no tolerance
convergence claim is made. Gate 4 remains PARTIAL.


## 2026-11-18 paired 500-run tolerance audit and comparator correction

Workflow 44063032840 ran on PR head
6014e116ae372ca25d4f8eac185e6402963016a9 and completed:
- 142 Python tests passed;
- the four-trajectory smoke scan passed 4/4;
- the homogeneous baseline scan passed 100/100;
- the targeted four-case convergence probe passed 36/36;
- the paired study completed 500/500 integrations, 100 unique rows in each of five profiles, zero failed integrations, and 400 comparisons;
- the 43-page manuscript PDF built successfully.

The paired workflow correctly returned failure under its original comparator:
281/300 solver-tolerance comparisons passed. That comparator compared every refined tolerance directly against the 1e-9/1e-12 profile and used a pure relative difference for every dimensionless classification metric. The strict JSON artifact was downloaded and inspected:
- ZIP SHA-256: 43fc944f12866c0e74bc079b40a521dab863655215cfb91b2b0950f20748a119.
- Extracted JSON SHA-256: c01e03bdbf1de0bcb3c801488a60dd77f8d2a83d9c6144a42194e3b53b735a9e.
- 500/500 integrations succeeded; all five profiles contain 100 unique shared-input rows.

The original failure exposed two distinct comparison issues, not integration failures:
1. The 1e-9/1e-12 profile is not yet a sufficiently accurate reference for phase-sensitive final psi_dot. Its difference from tighter solutions grows when compared directly to that fixed reference, even though successive refinements converge.
2. w_final is dimensionless and can be close to zero. Dividing its difference by |w_final| produced relative errors up to 4.38e-5 for absolute changes around 1e-10, an ill-conditioned measure for a bounded dimensionless observable.

Post-hoc successive-pair analysis of the preserved raw rows gives:
- Maximum final-state relative difference by adjacent tolerance pair:
  8.079e-6, 1.057e-6, 1.629e-7.
- Every one of the six state-component error envelopes decreases monotonically across the three refinements.
- Maximum normalized absolute classification-diagnostic difference by pair:
  5.091e-9, 3.960e-10, 6.646e-11.
- Every classification-diagnostic error envelope decreases monotonically; all classification flags and metric-availability states remain unchanged for all 100 rows.
- Maximum chain-rule residual differences by pair remain below 3.93e-10.
- Maximum finite-difference residual differences decrease from 1.61e-5 to 3.86e-6 to 1.66e-7.

The convergence driver has been revised to compare adjacent solver-tolerance profiles. It retains the pure relative difference as a diagnostic, but acceptance for dimensionless classification observables now uses
abs(a-b)/max(1,abs(a),abs(b)), which is absolute for observables below their natural unit scale and relative for values above it. Acceptance requires monotonic reduction of every state and classification error envelope, unchanged flags and metric availability, passing conservation diagnostics, and all 100 rows passing the finest adjacent tolerance pair. The original 1e-6 final-state, 1e-5 normalized classification, 1e-8 chain-rule and 1e-3 finite-difference limits are unchanged.

Commit f546728c02e0b3f10e9970ca55d63c34166468ba implements the successive-refinement comparator and strict-JSON schema v2. Commit 44309ff9091426787102b60614c3f291845854c4 adds regression tests for near-zero dimensionless w and for monotonic-envelope/final-pair acceptance. These changes are newer than workflow 44063032840; the new comparator has not yet been verified by CI. Gate 4 remains PARTIAL until the exact-head 500-run rerun passes. This remains a homogeneous post-threshold scan and does not meet Gates 2, 3, or 5.


## 2026-11-18 chiral Standard Model anomaly audit

The representation registry now evaluates the perturbative gauge-anomaly sums per generation after converting right-handed fields to left-handed charge conjugates. It checks SU(3)^3, SU(3)^2 U(1)_Y, SU(2)^2 U(1)_Y, U(1)_Y^3 and mixed gravitational-U(1)_Y. All five sums vanish exactly as Python Fractions. The SU(2) Witten global-anomaly check counts four left-handed doublets per generation (three colour copies of Q_L plus L_L), twelve for three generations, an even number.

Commit 1f2f29cbd2f90d135750936a7c32a5c9c0a02ced adds the audit to ptum_covariant_action.py and makes validate_action_registry include it. Commit 30650e05f7862b6d02f2ecbf2cdd8b2682b0fe77 adds an exact-arithmetic regression. This is a representation-level consistency audit of the specified minimal SM field content; it does not calculate quantum corrections, anomaly matching in a UV completion, or any PTUM waterfall dynamics. The new test awaits exact-head CI.


## 2026-11-18 manuscript anomaly derivation

Commit 63955448934fae2ab727d54f82a350273455bb63 adds the per-generation chiral-SM anomaly sums to main.tex, explicitly rewriting right-handed fields as left-handed charge conjugates and stating the Dynkin/cubic-index conventions. It displays the SU(3)^3, SU(3)^2 U(1)_Y, SU(2)^2 U(1)_Y, U(1)_Y^3 and mixed gravitational-U(1)_Y cancellations, and the even twelve-doublet SU(2) Witten count for three generations. Commit 0acac9613abccb916810e6ac7bdd11af6bad67f3 adds a manuscript regression guarding the displayed equations and their scope statement. The action registry and manuscript now cross-check the same declared minimal SM representation content. This remains a gauge-consistency audit, not a PTUM UV completion or a quantum waterfall calculation. The latest exact-head CI has not yet been inspected.


## 2026-11-18 convergence-summary availability audit

A further review of the paired artifact showed that quadratic_virial_final is unavailable in all 100 rows of all four refined-grid/tolerance profiles; Q, w and virial are available for 94 rows, and H_over_omega for 73. The successive-refinement summary now explicitly reports per-diagnostic availability and lists diagnostics consistently unavailable across every profile, rather than treating a never-computed optional diagnostic as a numerical convergence failure. It still requires per-row availability to match between adjacent profiles, all six state components to be present for every row at every refinement, monotonic envelopes for every available diagnostic, and all 100 rows to pass the finest pair.

Commit 3a8b6b557e2733163e0cf672b16e81174a8697b6 implements the availability handling and fail-closed state completeness. Commit a597cc157505297b82e70387bef7a4b8fc83f598 adds regressions for the consistently unavailable quadratic virial metric and for a missing intermediate state component. This makes the limitation visible; it does not claim the quadratic virial diagnostic has been computed. The new exact-head CI is pending.


## 2026-11-18 explicit full-scan push trigger

The exact-head workflow started for 0a24ee1e0691ce199d3ddd8348bfeb6b519ad4c5 was cancelled when the branch advanced, and the subsequent exact-head commit had no check runs. The workflow has therefore been amended to include the authorized branch in push triggers. Normal pushes run regression/smoke/LaTeX checks; an explicit [FULL-SCAN] commit message on this branch additionally runs the full 100-row baseline, targeted convergence probe and paired 500-integration convergence study. The full-scan concurrency group is kept separate and is not cancelled by subsequent ordinary scientific commits. Workflow-dispatch now also enables the targeted and paired convergence jobs.

Commit 529e02f7188e02229dd01c8c45f857d985764418 implements the push/dispatch conditions and concurrency behavior. Commit 4daed65a0ab1e47970714dd0d99cffcfff2bd352 adds workflow regressions. The exact-head run will be triggered by the final explicit full-scan commit after this documentation update; no current-head CI result is claimed.


## 2026-11-19 exact-head convergence and defect-risk update

Workflow 44280971987 completed successfully on exact head
1c975a73c7e7daa17c01adffe0fd19d929e8d7bb. All five jobs passed:
146 Python regression tests; the four-trajectory two-scale smoke scan;
the 100-row baseline scan; 36/36 targeted convergence integrations; and
the paired 500-integration study with 400 comparisons. The paired JSON
reports full_study_pass=true, all five profiles contain 100 unique rows,
and there are zero failed integrations. The 4,001-to-256,001 output-grid
comparison preserves all final states and classification flags. The
independent finite-difference continuity residual maximum decreases from
3.7234e-2 to 6.0499e-4, a factor 61.5. A post-hoc row-wise audit gives a
minimum reduction factor 1.38 and median observed order 0.991. Solver
tolerance refinements pass 98/100, 99/100 and 100/100 strict comparisons;
all state and available classification error envelopes decrease
monotonically, and the finest adjacent pair passes every row. The original
281/300 fixed-reference failure remains historical and is not relabelled.

The 100-row baseline classifications are 89 non-quartic, 6 insufficient
oscillation data and 5 quartic. These five quartic labels occur in the
low-scale underdamped control; they do not demonstrate a benchmark-wide
quartic attractor. The zero-seed rows remain exact classical invariant
controls, not quantum seeds.

Gate 4 is promoted to MET only for the stated homogeneous two-field
post-threshold background problem. It does not imply that the coupled
inflation-to-waterfall crossing or inhomogeneous dynamics have been solved.
The exact-input strict-JSON artifact has ZIP SHA-256
f4d6566db7984c83f3564688a0ceac762dcc4f3ee7905cd0fa0e8a2ed6d25842
and JSON SHA-256
800661282f7a5ee0a92d887def3c6f0207028b6992741127f726a1ccdbea3f3c.

A conditional real-psi domain-wall benchmark has also been added. For
mu_eff=m_psi=1e13 GeV, lambda_psi=0.1, T_BBN=5 MeV, g*=10.75,
Mbar_Pl=2.435e18 GeV and scaling area factor A=1, the radiation Hubble
rate is 1.11474e-23 GeV, the static wall tension is 9.42809e39 GeV^3,
and the scaling estimate gives H_dom=530.035 GeV. With no explicit bias,
annihilation does not occur in the analytic estimate before domination or
BBN. The small-bias source required to annihilate before both is
7.90130e28 GeV^3, about 6.49158e-11 of the spinodal source. This is a
conditional scaling-network estimate with frozen Phi=0, not a network
simulation or a prediction of the actual SM-induced bias. Gate 5 remains
NOT MET.

The current LaTeX log for the verified head contains one Overfull hbox
(43.24 pt at the anomaly align block) and numerous Underfull hbox warnings.
The anomaly expressions are now line-broken, and the output-grid
finite-difference reduction is promoted to an explicit CI acceptance
condition. These newest edits await exact-head CI; Gate 10 remains PARTIAL.


## 2026-11-19 final-pass LaTeX audit

The exact-head LaTeX job 135459775171 on commit
82806504c37fe16be97b8c672e13e892a8f1999a completed successfully. The
anomaly align block no longer produces an Overfull hbox. The first
pdflatex pass reported undefined references while labels were being
written; the final third pdflatex pass has no unresolved reference or
citation warnings. Seventy-four Underfull hbox warnings remain in the
final pass, including several badness-10000 paragraphs. The build is
successful but not typographically warning-free. The source-level
regression suite on this head had 149 passes and one assertion mismatch
between test wording and the manuscript; that assertion has been aligned
with the manuscript wording without changing any scientific threshold.
A fresh exact-head Python CI run is required.


## 2026-11-19 domain-wall network geometry sensitivity

The analytic scaling estimate now reports the critical area factor
A_crit = 3 Mbar_Pl^2 H_BBN / sigma_wall. For the conditional benchmark
mu_eff=1e13 GeV, lambda_psi=0.1, T_BBN=5 MeV and g*=10.75,
A_crit=2.1031456023788425e-26. The scaling estimate predicts
H_dom/H_BBN=A/A_crit. Thus A=1 implies domination far before BBN,
whereas A below A_crit does not dominate before BBN in this ansatz.
This is an explicit sensitivity threshold, not a determination of the
network area factor or a defect-network simulation.

Commit d742d283017f704b42f54f082b5b169817f9280b adds the critical-area
diagnostics; commit acad9566af23a1a0254dfddd2499695a84a586fd adds
regressions for the threshold and its two sides. Commit
eb42b1908476e967069cfd3b9eb784836bc59ad1 displays the same relation
and benchmark value in main.tex; commit
6fae0105ded05fe0c6cb9f67df1ed6a7cc782ce4 guards the manuscript equation.
The source-text regression now normalizes whitespace before checking
the wrapped LaTeX sentence.

## 2026-11-19 latest exact-head CI status

Workflow 44495908967 ran on PR merge commit 2b3f23d5461400c0f5ad677e5ca3f65f868749aa,
whose head was branch commit 8a88479a9da61166c490d0fe76e866ce39e6d565.
The LaTeX build and PDF upload passed. Python regression reported
149 passed and one failed: a literal phrase assertion crossed a source
line break in main.tex. The four-trajectory smoke scan and all three
full-scan jobs were skipped after the Python job failed. The assertion
has since been changed to compare whitespace-normalized manuscript
text, and the area-factor regression and manuscript equation are newer
than this run. They require a fresh exact-head CI run. Seventy-four
Underfull hbox warnings remain in the last verified final LaTeX pass;
the final pass had no Overfull hbox or unresolved reference/citation
warnings. Gate 10 remains PARTIAL.


## 2026-11-19 exact-head re-verification request

The latest branch now includes the domain-wall area-factor threshold,
its two-sided regression, the manuscript equation, and a whitespace-
normalized source assertion. These changes postdate workflow 44495908967.
The next branch commit explicitly opts into a fresh full scan as well as
the normal regression, smoke and LaTeX jobs. Until those jobs complete,
the new code and manuscript edits are pending verification. The prior
workflow 44280971987 remains evidence only for the homogeneous
post-threshold two-field scan and its then-current source tree.

## 2026-11-19 nonlinear classical lattice prototype

The new periodic 3-D lattice solver includes the real psi field's spatial
gradients, nonlinear quartic dynamics, homogeneous Phi backreaction and
the Friedmann source on an expanding FRW background. It supports classical
rescattering and a finite-grid sign-crossing wall-area diagnostic for
caller-supplied classical initial fields. Regression coverage checks the
periodic discrete integration-by-parts identity, the homogeneous ODE limit,
and a nonuniform field run.

This is an important numerical foundation but not a quantum waterfall
calculation. The initial fields are not adiabatic-vacuum samples, no
vacuum counterterms or continuum renormalization are implemented, and
lattice spacing/volume/time-step convergence has not been demonstrated.
The wall-area output is not the analytic scaling area factor. Gate 5
therefore remains **NOT MET**. Exact-head CI for this prototype is pending.

The lattice solver also reports a chain-rule RHS energy-balance residual
for d(rho)/d(tau)+3h(rho+p). The homogeneous and inhomogeneous regressions
require the normalized instantaneous residual to be below 1e-12. This
checks the finite-lattice energy functional against the implemented
discrete equations; it does not establish continuum renormalization or
full-sector covariant conservation. The updated tests await exact-head CI.

The finite-grid sign-crossing estimator now assigns exact-zero sites to
the non-negative phase and has a periodic planar two-wall regression.
This removes a zero-site undercount in the diagnostic; it does not remove
its lattice-spacing, box-size or wall-resolution dependence. Gate 5
remains **NOT MET**.

The manuscript's lattice appendix now acknowledges the public
ptum_lattice_waterfall.py prototype while distinguishing it from a
quantum-seeded, renormalized, converged full-field calculation. It also
clarifies that the author-reported lattice/perturbation implementation
is distinct and remains unavailable for independent reproduction.
A new source regression guards these statements. Gate 5 remains
**NOT MET**; this is a claim-boundary correction, not new physical
evidence.

The manuscript now displays the prototype's inhomogeneous psi equation,
homogeneous Phi backreaction equation, Friedmann energy source and
isotropic pressure, together with the discrete periodic integration-by-
parts identity. A source regression checks all four equation labels and
the explicit two-field/classical scope. The four numerical lattice
regressions passed 155 Python tests on intermediate head
0b738954de21468b876e81734129b90b6d2e4cf9 (workflow 44501482600);
the later displayed-equation and manuscript-boundary regression awaits
the current exact-head run. Gate 5 remains **NOT MET**.

Workflow 44502156872 on head 7ce82fec2335300de2074bfb1fa90157bebfd430
reported 155 passed and one failed. The sole failure was a stale manuscript
test expecting the obsolete "no reviewable solver" sentence after the
appendix had correctly documented the classical prototype. Commit
06164c1b7ac9c2333f9e869d7d5bd73223765e9b updates that regression to check
the new claim boundary and reject the obsolete sentence. No scientific
tolerance was weakened. Gate 10 remains **PARTIAL** until the fresh
exact-head Python and LaTeX jobs complete.



## 2026-11-20 bare adiabatic-WKB Gaussian initializer

The classical lattice module now contains
sample_adiabatic_vacuum_initial_conditions. It uses the canonical
$X=a^{3/2}\psi/\psi_0$ mode and the central-difference lattice
dispersion, including the $-3h'/2-9h^2/4$ FRW terms. The first-order
WKB amplitude derivative is retained when constructing the correlated
field/velocity covariance. All lattice modes, including the zero mode,
must have positive canonical frequency squared and satisfy the declared
adiabaticity bound. A deterministic NumPy seed and SHA-256 hashes of
the generated physical arrays are recorded; the lattice solver verifies
the hashes if this provenance is supplied.

This is a bare Gaussian classical-statistical representation of the
symmetrized free-field two-point function at one initial time. It is not
a quantum evolution: it does not reproduce commutators or entanglement,
the zero-point energy is retained, and no vacuum subtraction,
counterterms or continuum renormalization are applied. The initial
background derivatives use homogeneous Phi only and omit psi vacuum
backreaction. Consequently the bare ensemble still has UV-cutoff
dependence and cannot support a physical quantum-waterfall, defect
probability or relic claim. Four regressions check lattice dispersion
and deterministic seeding, refusal of tachyonic/non-adiabatic states,
ensemble covariance, and provenance/hash enforcement. Gate 5 remains
**NOT MET**.

The exact-head CI before this change, workflow 44502331090 on
4ebaa7175f1ebcb460082eac6063a8ff1d07235c, passed 156 Python tests,
the four-trajectory smoke scan, and a 43-page LaTeX build. Its final
LaTeX log still contained two Overfull hbox warnings (186.03 pt and
28.77 pt) and numerous Underfull hbox warnings. The new initializer,
manuscript equations and four regressions await exact-head CI.

The full homogeneous scan workflow 44498664018 completed on
49c820b2e23e16a9109ff5a8877fdd0fd6bf71db. All five jobs passed:
100/100 baseline trajectories, 36/36 targeted convergence integrations,
500/500 paired integrations and 400/400 comparisons. The paired strict
JSON has SHA-256
15b7a0f87f709816f25cab156226d03b8dddae0ebb0ebd584403a8b41c314d14;
the 100-row baseline JSON has SHA-256
5c86db1631da9efd35f956a266edbd5c30cfdae405de1cb9e6e06029c042c1a2.
The baseline labels were 89 non-quartic, 6 insufficient-oscillation,
and 5 quartic; all five quartic labels occurred in the low-scale
underdamped control and do not establish a benchmark-wide attractor.
The scan metadata marks all 100 rows as not quantum-vacuum seeded.
A GitHub compare audit confirms that the interval from 49c820 to
4ebaa changed no homogeneous background or scan source file; the scan
artifacts remain evidence only for that unchanged homogeneous domain,
not for the new lattice initializer.


## 2026-11-21 bare WKB stress and fixed-box UV-cutoff audit

The latest exact-head workflow 44715189629 on commit
7d35cc775531bacbf1fdca729da705d34d2577d6 completed successfully:
161 Python tests passed, the four-trajectory/two-scale smoke scan passed,
and the 44-page LaTeX PDF built. The full 100-row and paired convergence
jobs were skipped because this was not a [FULL-SCAN] run. The final LaTeX
pass has no Overfull hbox or unresolved cross-reference/citation warning,
but numerous Underfull hbox warnings remain.

A new independent audit module, ptum_lattice_uv_audit.py, evaluates the
Gaussian ensemble expectation of the bare finite-lattice stress tensor
from the WKB mode covariances. It includes the velocity-shift covariance,
the central-difference gradient energy, and the Gaussian Wick estimate
< s^4 >= 3 < s^2 >^2 for the quartic term. It computes the corresponding
bare total H and H-prime, so the difference from the homogeneous-Phi
test-field background is quantified rather than hidden.

The CI audit is configured for fixed comoving box size and N=4,6,8,10.
Its purpose is to expose the cutoff dependence of the unsubtracted
zero-point stress. It applies no vacuum subtraction or counterterms and
does not claim a continuum limit. Gate 5 remains NOT MET. The actual
artifact values and SHA-256 are to be recorded after the exact-head
workflow completes.

Gate 10 remains PARTIAL: a successful Python/LaTeX build does not erase
the remaining Underfull hbox warnings, and the long homogeneous scan jobs
were skipped on this non-full-scan run.


The first exact-head run for the new audit, workflow 44893207629 on
86a57c7599e941595b2638f57bdf2ea94298dd5b, exposed an implementation
error: the WKB velocity shift is a mode-dependent array, not a scalar.
The first regression run therefore reported 161 passed and 3 failed,
and no cutoff artifact was produced. The audit now validates and sums
the full mode-dependent shift array. A manuscript source assertion was
also aligned with the exact prose already present. The corrected
implementation requires a fresh exact-head run; no numerical cutoff
ratio is claimed from the failed attempt.


## 2026-11-21 exact-head bare WKB stress artifact

Workflow 44893367362 on exact head 9d9def8ac72205bc8b912590553fcf0ab38f7f73 completed successfully. The regression suite reported 164 passed; the two-scale smoke scan had zero failed integrations; the bare WKB audit produced a strict-JSON artifact. The 44-page manuscript built successfully. Its final LaTeX pass had zero Overfull hboxes and zero unresolved references/citations, but 77 Underfull hbox warnings remain.

The fixed-box N=4,6,8,10 audit used box size 8 mu^-1 and seed 20261121. The lattice cutoff increased from 1.7320508 mu to 4.3301270 mu. The bare psi stress increased from 1.20259796e48 to 2.16686483e49 GeV^4, a factor 18.0182; the end-to-end log slope was 3.15553. The bare-total Hubble mismatch relative to the homogeneous-Phi test-field background increased from 2.13247e-7 to 3.84232e-6. The audit retains zero-point energy and applies no subtraction or counterterms. It quantifies cutoff dependence only.

Artifact ZIP SHA-256: c4fd531a8de4bd6a31177514afa9e0c7f8f46b67b12cef538315c2b73b643f12.
Extracted strict-JSON SHA-256: 3f24f7c54748b2498d9e3cf57500bd3a738b2b0491cc63ae1a2baf0076f68fbf.

The next audit extension holds the comoving box fixed through N=64 to examine the high-cutoff slope, and separately holds dx fixed while increasing the box to test finite-volume stability of the equal-time Gaussian mode sum. This is a numerical audit of the bare initial covariance, not time-evolved lattice convergence or renormalization. The extended study awaits exact-head CI.


## 2026-11-21 extended bare WKB UV/volume audit

Exact-head workflow 44895764302 on commit
25b46d4b2ec9442842af089d636259a184e16e99 completed the dedicated
lattice-UV audit and LaTeX jobs successfully. The Python job reported
165 passed and one failed. Its sole failure was a stale source assertion
expecting the phrase "fixed-box UV-cutoff audit", while the manuscript
accurately says "fixed-box sequence therefore isolates UV-cutoff
dependence". This is a test/manuscript wording mismatch, not a numerical
failure. The regression is being aligned to the actual manuscript text
and now also guards the archived numerical benchmark.

The strict-JSON audit used seed 20261121 and fixed comoving box
L=8 mu^-1 for N=4,6,8,10,12,16,20,24,32,48,64. The reported lattice
cutoff increased from 1.7320508076 mu to 27.7128129211 mu. The bare
psi stress increased from 1.2025979590e48 to 2.0040371966e52 GeV^4,
a factor 16664.2325. The N=32-to-64 high-cutoff log slope was 3.8822733,
consistent with the leading Lambda^4 zero-point divergence over this
finite range. The bare-total versus homogeneous-Phi Hubble mismatch
increased from 2.13247e-7 to 3.54730e-3, exposing the increasing
test-field/Friedmann inconsistency as the UV cutoff is raised.

The separate fixed-spacing sequence used dx=mu^-1 and
N=8,12,16,24,32,48,64. Its equal-time bare density relative spread was
2.38067e-13, below the declared 1e-8 finite-volume stability threshold.
This is finite-volume stability of the same bare Gaussian mode sum at
fixed spacing. It is not a UV continuum limit, a subtraction scheme,
a renormalized stress tensor, or time-evolved lattice convergence.

Artifact ZIP SHA-256:
1b99b0fa6a9bc6058690aaaf2b9e60312e7e03e43c266210162201ed902d6b1d.
Extracted strict-JSON SHA-256:
260730f3857d1b65433a2a435b041d6c6779d5b75f63b6c8c2e5ba9447493749.

The 44-page LaTeX build passed. Its final pass had zero Overfull hboxes
and zero unresolved references/citations, but 77 Underfull hbox warnings
remain. Gate 5 remains NOT MET because the Gaussian stress is bare,
UV divergent and not self-consistent with the WKB test-field background.
Gate 10 remains PARTIAL. The corrected Python source regression requires
a fresh exact-head run.


The first follow-up exact-head run after the extended audit, workflow
44896882170 on 26f1a4b, again reported 165 passed and one failed. The
remaining failure was a second stale source phrase: the test expected
"does not subtract the vacuum energy", while the manuscript states
"Neither sequence subtracts the vacuum energy". The numerical UV audit
and 44-page LaTeX build both passed; the final LaTeX pass retained 77
Underfull hbox warnings and had zero Overfull hboxes or unresolved
references/citations. The test is now aligned to the exact manuscript
wording. A fresh exact-head regression run is required; no physical
threshold or numerical tolerance was changed.


The next exact-head PR run 44897305916 on 8ce8d59 reported 165
passed and one failed. The sole remaining failure was another literal
wording mismatch: the test expected "define a physical continuum limit"
while the manuscript says "or defines a physical continuum limit".
The source assertion now follows the exact sentence. The lattice audit
and LaTeX jobs again passed; the fresh push run was still completing at
the time of this update. No physical criterion or tolerance changed.


## 2026-11-21 exact-head verification of extended bare WKB audit

Push workflow 44897514397 completed successfully on exact head
242552ae69baaddbfc1f5c1b671c135f636b0744:
- Python regression: 166 passed.
- Four-trajectory, two-scale smoke scan: 4/4 successful; two rows
  classified as insufficient oscillation data and two as non-quartic.
  All four records explicitly say quantum_vacuum_seeded=false.
- Extended bare WKB UV/volume audit: passed and produced strict JSON.
- LaTeX: 44-page PDF built successfully.
- The full 100-row and paired homogeneous scans were skipped because
  this commit did not opt into [FULL-SCAN]; no new full-scan result is
  claimed from this workflow.

The final LaTeX pass has 77 Underfull hbox warnings, zero Overfull
hboxes, and zero unresolved references/citations. Gate 10 therefore
remains PARTIAL.

The exact-head audit artifact reproduces the extended result recorded
above: bare stress rises by a factor 16664.2325 at fixed L=8 mu^-1,
the N=32-to-64 log slope is 3.8822733, and the fixed-spacing volume
spread is 2.38067e-13. The strict-JSON SHA-256 is
260730f3857d1b65433a2a435b041d6c6779d5b75f63b6c8c2e5ba9447493749;
the exact-head ZIP SHA-256 is
671fb04d320d80b00abc383970c5575a8be8e863fbb591a878c4b92c0391f49b.

This confirms the source-regression correction and the bare mode-sum
diagnostics only. It does not provide vacuum subtraction, counterterms,
a renormalized continuum limit, time-evolved lattice convergence, or a
physical quantum-waterfall result. Gate 5 remains NOT MET.


## 2026-11-21 CP-resolved broken-phase fermion operator matching

The gauge-invariant dimension-five interaction
$-\psi\mathcal O_{\rm SM}/\Lambda$ is now matched in a single-flavour
mass basis with complex diagonal coefficient
$C_{f,ii}=c^S_{fi}+i c^P_{fi}$. The manuscript displays
$y^S_{\psi f}=c^S_{fi}v/(\sqrt2\Lambda)$ and
$y^P_{\psi f}=c^P_{fi}v/(\sqrt2\Lambda)$ in
$-\psi\bar f(y^S+i y^P\gamma_5)f$. The ideal CP-even equilibrium
thermal-bias estimator is explicitly restricted to the scalar
one-point function; it assumes the thermal pseudoscalar condensate
vanishes.

ptum_defects.py now maps a supplied diagonal complex Wilson
coefficient, broken-phase Higgs vev and EFT cutoff into scalar and
pseudoscalar couplings, then passes only the scalar component to the
existing ideal Dirac-gas bias integral. Regressions cover real/imaginary
parts, cutoff scaling, pure-pseudoscalar zero bias in the stated
CP-even approximation, and agreement with the direct scalar-coupling
path.

This is a matching/API consistency improvement, not a prediction of
the bias. The diagonal Wilson coefficients, cutoff, temperature-
dependent Higgs vev, renormalized zero-temperature condensates, QCD
effects, off-diagonal flavour dynamics and thermal history remain
unspecified. The free-gas result remains conditional. Gate 5 remains
NOT MET; no domain-wall network evolution or annihilation time is
claimed.


## 2026-11-22 conditional perturbative reheating-width implementation

The new `ptum_reheating.py` module implements two distinct vacuum quasiparticle limits without conflating the electroweak phases.

For one massless chiral channel from the gauge-invariant dimension-five operator, with (s=(p_f+p_{\bar f})^2),
[
\sum |\mathcal M|^2=|C_f|^2s/\Lambda^2,
\qquad
\frac{d\Phi_3}{ds}=\frac{M^2-s}{128\pi^3M^2},
\qquad
\Gamma_1=\frac{|C_f|^2M^3}{1536\pi^3\Lambda^2}.
]
An explicit multiplicity counts orthogonal colour, weak, flavour and charge-conjugate channels. Amplitudes to the same final state must be combined before squaring.

After electroweak symmetry breaking, for (-\psi\bar f(y_S+i y_P\gamma_5)f),
[
\Gamma_{2}=\frac{N_cM}{8\pi}
\left[y_S^2\left(1-\frac{4m_f^2}{M^2}\right)^{3/2}
+y_P^2\left(1-\frac{4m_f^2}{M^2}\right)^{1/2}\right].
]
The scalar and pseudoscalar pieces do not interfere in the spin-summed width.

The report builder returns partial widths, branching fractions, the sudden-decay estimate (T_{\rm rh}=(90/\pi^2g_*)^{1/4}\sqrt{\bar M_{\rm Pl}\Gamma}), and conditional 5 MeV BBN, electroweak-crossover and EFT-cutoff checks. It assumes massless final states and vacuum matrix elements for the unbroken-phase result. It does not include thermal masses, Pauli blocking, Bose enhancement, condensate depletion, Higgs-portal pair processes, nonperturbative preheating, a Boltzmann energy partition or entropy evolution. No numerical PTUM benchmark is claimed because the Wilson matrices, cutoff and time-dependent quasiparticle spectrum are not fixed.

The code, four numerical regressions and manuscript-source regression are newer than workflow 44898158765. They require exact-head CI before being counted as verified evidence. Gate 8 remains PARTIAL; Gate 10 remains PARTIAL.


## 2026-11-22 exact-head reheating implementation verification

PR workflow 45009882010 on head 5c4c1756271063542bffd3d7ac5a4539313fd171 completed successfully:
- 173 Python regression cases passed, including the new broken/unbroken-phase decay-width and sudden-decay report tests.
- The four-trajectory/two-scale smoke scan completed 4/4 with zero failed integrations.
- The 11-grid bare WKB UV/volume audit passed; it reproduced the documented bare cutoff ratio 16664.2325, high-cutoff slope 3.8822733 and fixed-spacing volume spread 2.381e-13.
- The 45-page LaTeX build completed. The second pass had no unresolved references/citations but retained 76 Underfull and 3 Overfull hbox warnings.

The Overfull warnings were localized to the long broken-phase Wilson-matching display and the two new unbroken-phase three-body displays. Commit 32f94f30504b2db0771c45aed97d4b9e20cb840c rewrites these as aligned multi-line equations without changing the formulas. Exact-head CI for 32f94 is pending. Gate 10 remains PARTIAL until the new build and all remaining warnings are audited.


## 2026-11-23 conditional continuous reheating-fluid implementation

A new ptum_reheating_history.py module integrates a homogeneous
constant-w_c, constant-Gamma, constant-g_star condensate/radiation
system in e-fold time. Radiation contributes to the Friedmann rate.
The code integrates three cumulative ledgers independently:
condensate expansion work, radiation expansion work, and energy
transferred from condensate to radiation. Their residuals test the
separate sector budgets and the total continuity equation.

The module reports the radiation-domination and H=Gamma events,
the sampled temperature maximum, the continuous bath temperature at
H=Gamma, and the comoving entropy history under prompt thermalization
and constant relativistic degrees of freedom. At H=Gamma, the identity
T_cont/T_sudden=Omega_r^(1/4) is checked; the sudden-decay expression
is recovered only if radiation already dominates at that event.

Five new regression tests cover the zero-width redshifting limit,
comoving-entropy conservation without a source, separate energy-budget
closure with decay, the continuous/sudden temperature identity,
initial radiation/width edge cases, input-domain checks, and the
manuscript equations. These tests are pending a fresh exact-head CI run.

Gate 8 remains PARTIAL. This is not a PTUM-derived reheating prediction:
w_c(t), Gamma(T), Wilson matrices, the cutoff, the evolving
quasiparticle spectrum and the scalar-to-SM energy partition are not
specified. Prompt thermalization, constant g_*, and the absence of
thermal thresholds, inverse processes, thermal blocking/enhancement,
Higgs-portal pair production, nonperturbative preheating and rescattering
are explicit limitations. Gate 10 remains PARTIAL until the new exact
head passes CI and the remaining manuscript warnings are resolved.


### 2026-11-23 exact-head regression correction

PR push workflow 45152225396 on 01dc0b5 completed the Python job with
176 passed and two failed. One failure was numerical: the non-stiff
DOP853 dense interpolant developed a non-monotone late-time entropy
sample while the decay source made the equations stiff. A local
independent solve of the same normalized equations with BDF reduced
the maximum integrated energy-budget residual below \(5\\times10^{-15}\)
and removed the observed entropy decrease. The production integrator
now uses BDF, and the sampled entropy monotonicity diagnostic tolerance
is tightened from \(10^{-4}\) to \(10^{-5}\), not relaxed.

The second failure was a source-test mismatch: main.tex correctly
escapes underscores in the filename as TeX, while the assertion searched
for the unescaped Python filename. The assertion now checks the escaped
source spelling. The BDF solver change and source-test correction are
awaiting a fresh exact-head CI run. Gate 8 remains PARTIAL.


## 2026-11-23 exact-head verification and UV-cutoff result

The continuous reheating integration was changed from DOP853 to BDF after the prior dense-output interpolant showed a non-monotone sampled comoving-entropy artifact in the stiff decay tail. The numerical monotonicity diagnostic was tightened to (10^{-5}); no physical tolerance was loosened. On exact head `150487cf9f92684b2120310948e8a9d050f4f13d`, workflow [45152898999](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45152898999) passed 178 tests, the 4/4 smoke scan, the lattice UV audit and the LaTeX build.

The bare-WKB audit artifact [14807855439](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45152898999/artifacts/14807855439) reports:
- Fixed box (L=8\,\mu^{-1}), (N=4,6,8,10,12,16,20,24,32,48,64): the unsubtracted bare (psi)-stress increases monotonically by a factor 16664.2325.
- The high-cutoff (N=32\rightarrow64) log-log slope of (
ho_{\psi,\rm bare}) against the lattice cutoff is 3.8822733. This is consistent with the leading (Lambda^4) zero-point divergence in three spatial dimensions; it is not evidence of renormalization.
- At fixed (\Delta x=\mu^{-1}), increasing the box from (8\) to (64\,\mu^{-1}) gives a relative density spread (2.38067\times10^{-13}). This is a finite-volume check at fixed spacing, not a continuum-limit check.
- At (N=64), (
ho_{\psi,\rm bare}/
ho_\Phi=7.1072\times10^{-3}) and the bare-total Hubble mismatch is (3.5473\times10^{-3}).
- The artifact explicitly records `vacuum_subtraction_applied=false`, `counterterms_applied=false`, and `continuum_limit_claimed=false`.

**Decision:** the bare first-order WKB Gaussian sample cannot be promoted to a physical quantum initial state for nonlinear FRW evolution. The next scientific blocker is a covariantly consistent renormalization prescription for the time-dependent interacting scalar in FRW, including the renormalized stress tensor, initial Friedmann constraint, and cutoff/volume/time-step convergence. Until that prescription is derived and independently tested, the nonlinear lattice remains a finite-cutoff classical-statistical prototype. The real-(\psi) (Z_2) domain-wall risk also remains open.

The PR title now opts into a fresh full-scan run. That run must verify the current exact head rather than reusing earlier 100-row and paired-convergence artifacts. No result from that requested run is claimed here.


## 2026-11-23 fresh 100-row scan and targeted convergence

On exact code head `c42a9a8e7007fc223297b475282a729d5a068595`, the full scan artifact `14860881053` contains 100/100 successful homogeneous post-threshold trajectories. The 50 high-scale threshold-matched rows produced 48 non-quartic classifications and two exact zero-seed invariant controls with insufficient oscillation data. The 50 low-scale underdamped controls produced 41 non-quartic rows, five quartic rows and four rows with insufficient oscillation data.

All five quartic rows share the largest tested initial amplitude, (\psi_{\rm init}=5\psi_0), and the smaller field offset, (0.01\Phi_c); the initial velocity spans the five values in the scan grid. The result demonstrates a conditional quartic-like homogeneous regime in the low-scale control, but no quartic trajectory in the 50-row high-scale threshold-matched benchmark. It does not establish a quantum vacuum seed, a broad attractor, or a proxy-fluid perturbation theory.

The targeted convergence artifact `14859383848` contains 36/36 successful runs for four representative cases. The four case summaries all pass the declared state, classification, flag and diagnostic-stability checks. Maximum final-state relative differences across tolerance refinements are (3.05\times10^{-8}), (5.50\times10^{-9}), (2.24\times10^{-9}), and (4.75\times10^{-7}) for the high-scale implicit-budget, low-scale implicit-budget, high-scale largest-(Q), and low-scale largest-(Q) cases, respectively. The maximum normalized classification differences are below (9.4\times10^{-7}).

The separate all-100-row paired output-grid and four-tolerance study is still running. Its results must be added only after the artifact is complete and independently inspected.

The next quantum-waterfall requirement is documented in [`PTUM_QUANTUM_RENORMALIZATION_GATE.md`](PTUM_QUANTUM_RENORMALIZATION_GATE.md). In particular, the bare WKB cutoff divergence cannot be repaired by simply subtracting one initial vacuum-energy constant; the interacting curved-spacetime counterterm basis and finite renormalization conditions must be derived from the common action.


## 2026-11-23 full paired 100-row convergence completed

The full-grid artifact `14860754631` contains 500/500 successful integrations and all 400 expected comparisons across five numerical profiles for the same 100 initial conditions: 4,001-point reference output, 256,001-point refined output, and three successive solver-tolerance refinements.

**Output-grid result (100 paired rows):**
- 100/100 rows passed; every finite-difference FRW continuity residual decreased on refinement.
- Grid refinement ratio: 64.
- Median reduction factor: 61.5445; median observed order: 0.99059.
- Minimum reduction factor: 1.37970; minimum observed order: 0.07739.
- All diagnostics were available. The script's declared criterion is every row improving and median observed order at least 0.8; it passed.

**Solver-tolerance result (three successive 100-row comparisons):**
- First refinement: 98/100 strict comparisons passed.
- Second refinement: 99/100 strict comparisons passed.
- Finest adjacent refinement: 100/100 strict comparisons passed.
- State-error and dimensionless-classification-error envelopes decreased monotonically by field; classification flags and metric availability were unchanged; all chain-rule and finite-difference diagnostic checks passed.
- The three earlier non-passing rows were two cases at the first refinement and one case at the second refinement, all in the low-scale underdamped control with `seed=0` or `seed=5`, `velocity=1`, `offset=0.1`. Their only failing criterion was the strict final-state relative-difference limit; the next refinements reduced those errors, and the finest pair passed all rows.

The study's explicit acceptance logic therefore returns `full_study_pass=true` despite 397/400 strict pairwise comparisons passing: it requires complete coverage, no failed integrations, monotonic error envelopes, unchanged flags/availability, all output-grid rows passing, and all 100 rows passing the finest adjacent tolerance comparison. It does **not** claim that the first two tolerance refinements independently passed every strict pairwise threshold.

This closes the current homogeneous background output-grid/tolerance convergence package. It does not close the quantum waterfall, inhomogeneous dynamics, renormalization, backreaction, rescattering, or defect-network gates.


## 2026-11-24 two-scalar heat-kernel UV coefficient

The R0 renormalization work now has an algebraic scalar-sector result:
ptum_renormalization.py computes the local four-dimensional bulk
\(a_2\) coefficient for the coupled canonical \((\Phi,\psi)\) Gaussian
operator using the full \(2\times2\) potential Hessian, including its
off-diagonal mixing. The curvature couplings \(\xi_\Phi,\xi_\psi\) are
explicit inputs. The formula is checked against flat constant-Hessian,
conformal maximally symmetric, curvature-coupling and tachyonic
polynomial controls.

This is **not** a renormalized result. The EFT cutoff, renormalization
scale, finite matching conditions, pole normalization, boundary and
initial-state terms, SM/gauge/fermion and graviton loops, CTP finite
parts, renormalized stress tensor and force on \(\Phi\) remain absent.
Gate 5 remains **NOT MET**; R0 is only partially advanced. No lattice
initial condition or Friedmann source has been modified.

Exact prior head f3c05f574356e52adc55f22bc4596601fe1e5a10 was verified by
workflow 45264117068: 178 Python tests passed, the two-scale smoke scan
completed 4/4 with zero failed integrations, and the 11-grid bare-WKB
UV audit completed. The 45-page PDF was produced, but its final log
still contains Underfull-box warnings and unresolved reference/citation
warnings. This run did not opt into the long full-scan jobs; the
historical 100-row/500-integration artifacts remain the separate
homogeneous convergence evidence described above.


## 2026-11-24 exact-head R0 algebraic UV checks

On exact head 5f190b87aa7f883ec721fd35e432f76b539c052f,
workflow 45364524478 completed successfully:
- 186 Python tests passed.
- Two-scale smoke scan: 4/4 trajectories succeeded, zero failed integrations.
- 11-grid bare-WKB UV/volume audit passed. The artifact still reports
  renormalized=false; the fixed-box bare stress grows by 16664.232 and
  the N=32-to-64 cutoff slope is 3.8822733.
- 46-page LaTeX PDF built. Final pass: 79 Underfull hbox warnings,
  zero Overfull hboxes, and zero unresolved references/citations.
- Long homogeneous scans were skipped by design; the previously
  accepted 100-row/500-integration convergence artifacts remain the
  separate homogeneous-domain evidence.

The R0 code now includes both the matrix-trace a_2 coefficient and an
expanded operator-basis identity check. This does not select an EFT
truncation, cutoff, renormalization scale or finite matching conditions.
Gate 5 remains NOT MET.


## 2026-11-24 Euclidean scalar pole normalization (R0 extension)

The two-scalar bulk \(a_2\) result now has an explicit dimensional-
regularization convention. For
\(\Gamma_E^{(1)}=+\tfrac12\operatorname{Tr}\ln\mathcal D_E\),
\(d=4-\epsilon\), and \(\epsilon=4-d\), the local pole is
\(-a_2^{\rm bulk}/(16\pi^2\epsilon)\), cancelled by the Euclidean
counterterm coefficient \(+a_2^{\rm bulk}/(16\pi^2\epsilon)\).
The implementation returns the coefficients of \(1/\epsilon\), and
regressions check the single-real-scalar flat constant-mass limit,
explicit cancellation sign, finite-input validation, and manuscript
normalization.

This fixes a convention-dependent local scalar bulk pole only. It does
not supply the renormalization scale, finite \(\overline{\rm MS}\)
constant, EFT matching conditions, boundary/initial-state terms,
SM/gauge/fermion/graviton loops, real-time CTP finite parts, a
renormalized stress tensor/\(\Phi\) force, or lattice counterterm
implementation. No initial condition or Friedmann source was changed.
Gate 5 remains NOT MET. The new exact-head regression and manuscript
build are pending CI.


## 2026-11-24 exact-head pole verification and field-gradient extension

The exact head dc6ba177e84b269cfd790de9c72a6bb7054d2904 was verified by
workflow 45367381969:
- 191 Python regression cases passed.
- Two-scale smoke scan: 4/4 successful trajectories, zero failed
  integrations.
- The 11-grid bare-WKB UV audit produced strict JSON. Its ZIP SHA-256 is
  2dcb72f48f623f6000f97f0ccc67e1ce2ae39de8415633cd12ab99b0c38191ba;
  extracted JSON SHA-256 is
  260730f3857d1b65433a2a435b041d6c6779d5b75f63b6c8c2e5ba9447493749.
  The fixed-box bare-stress ratio remains 16664.2325, the N=32-to-64
  cutoff slope is 3.8822733, the fixed-spacing volume spread is
  2.38067e-13, and the artifact explicitly says zero-point energy is
  retained, vacuum subtraction/counterterms are false, and no continuum
  limit is claimed.
- The 46-page PDF built. PDF SHA-256 is
  aab465e7503caf43bb4e29e661d0ca67ce48752af0ee57e59c7ac02e8ac22c85;
  artifact ZIP SHA-256 is
  8ad74b011497f62c637e539485f3678ca04190e40e8eaca392a8bf2f6331f852.
  The final LaTeX pass had 79 Underfull hboxes, zero Overfull hboxes,
  and zero unresolved references/citations. The manuscript is not
  warning-free.
- Long homogeneous scans were skipped by design; no new 100-row scan
  or paired convergence result is claimed from this workflow.

The scalar bulk pole helper passed the flat single-real-scalar
normalization and sign tests. The next extension analytically
differentiates the same bulk coefficient with respect to both
background fields at fixed curvature, returns the divergent force
coefficients and their cancelling counterterms, and adds central-
difference plus \(Z_2\)-symmetry regressions. These new changes are
pending exact-head CI. Gate 5 remains NOT MET; Gate 10 remains PARTIAL.


### Exact-head field-gradient regression result

Workflow 45368160766 on head bd9daf3317ccc6ce71bdadb4ddadb5f906ac4d7b
reported 193 passed and one failed. The only failure was the manuscript
source assertion expecting a trace identity to be contiguous despite
intentional aligned equation line breaks. Both numerical field-gradient
regressions passed; the LaTeX build and 11-grid bare-WKB UV audit passed.
Because the Python job failed, the two-scale smoke scan did not run.
The assertion now checks separate mathematical fragments, with no
equation or tolerance change. Fresh exact-head CI is pending. Gate 5
remains NOT MET; Gate 10 remains PARTIAL.


## 2026-11-24 exact-head verification of the scalar pole derivatives

Exact-head workflow 45368498672 on d5649884cae49ede9c4cb83915a3f0a4670d83b2
completed successfully:
- 194 Python regression cases passed, including the two independent
  central-difference field-gradient checks, the real-psi Z2 control,
  and the manuscript source regression.
- Two-scale smoke scan: 4/4 successful, zero failed integrations.
- The 11-grid bare-WKB UV audit passed. Its strict-JSON artifact confirms
  the same cutoff-dependent bare stress: fixed-box ratio 16664.2325,
  N=32-to-64 log slope 3.8822733, fixed-spacing volume spread
  2.38067e-13. Zero-point energy is retained; vacuum subtraction and
  counterterms are not applied; no continuum limit is claimed.
- The 46-page manuscript PDF built. Final LaTeX pass: 80 Underfull
  hboxes, zero Overfull hboxes, zero unresolved references and zero
  unresolved citations. This is not a warning-free build.
- Long 100-row and paired convergence jobs were skipped by design.
  No new homogeneous full-scan result is claimed.

The pole derivative implementation remains a local Euclidean bulk
coefficient at fixed curvature. It is not a finite renormalized force,
metric variation, renormalized stress tensor, or real-time CTP equation.
Gate 5 remains NOT MET and Gate 10 remains PARTIAL.



## 2026-11-25 local scalar pole metric-variation extension

A new helper derives the inverse-Euclidean-metric variation of the
coupled two-scalar local bulk \(a_2\) coefficient. In four dimensions,
the curvature-squared combination is reduced modulo the Euler density
to \(A R_E^2+B R_{\mu\nu}R^{\mu\nu}\), while the field-dependent
terms contribute \(-g_{\mu\nu}U_0/2\) and
\(F G^E_{\mu\nu}+(g_{\mu\nu}\Box_E-\nabla_\mu\nabla_\nu)F\).
The \(R^2\) and Ricci-squared variations include their second
covariant-derivative terms. The helper requires and validates the
Euclidean curvature and derivative tensors as explicit inputs.

Five regressions cover the flat limit, constant-curvature limit,
conformal-coupling trace identity, inconsistent curvature data, and
the displayed manuscript equations. These newest code, test and
manuscript changes are awaiting exact-head CI. The previous exact-head
workflow 45369471261 on 9ac3ef28fb36d2eed955b9a1c8cef1ee15fcdbfb
passed 194 Python tests, the 4/4 two-scale smoke scan, the 11-grid
bare-WKB UV audit, and the 46-page LaTeX build. The final LaTeX pass
still had 80 Underfull hbox warnings; it had zero Overfull hboxes and
zero unresolved references/citations. Long scans were skipped by
design. The new metric-variation changes have not been verified by
that earlier run.

Gate 5 remains NOT MET: this is a local divergent Euclidean metric
Euler derivative, not a finite renormalized stress tensor, real-time
CTP source, or lattice counterterm. Gates 2, 3, 8 and 10 remain PARTIAL;
Gates 5, 6, 7 and 9 remain NOT MET. Gate 1 remains MET only for the
stated classical tree-level EFT, and Gate 4 remains MET only for the
homogeneous two-field post-threshold background. PTUM is not 10/10.



### 2026-11-25 metric-variation regression correction

The first workflow on the metric-variation implementation,
45586007724, reported one Python failure in the deliberately inconsistent
Ricci-scalar input test. The test changed the scalar by an absolute
1 GeV^2, which was below the scale-aware tolerance for the benchmark
curvature (of order \(m_\psi^2\)). The test input is now perturbed by
\(10^{-3}m_\psi^2\); the implementation tolerance is unchanged. A
Python regex literal was converted to a raw string to avoid a
DeprecationWarning. The UV audit passed; the LaTeX job was still in
progress at the last inspection. The corrected head requires a new
exact-head Python and manuscript run. Gate 5 remains NOT MET and
Gate 10 remains PARTIAL.



### 2026-11-25 metric-variation tensor audit refinement

The metric Euler derivative now reports its four additive tensor pieces
separately and validates the first algebraic Bianchi identity. A
regression supplies a fully antisymmetric four-form perturbation that
leaves the Ricci contraction unchanged but violates Bianchi; it must be
rejected. The flat-limit test checks the component sum. This additional
code and test revision is awaiting exact-head CI. The prior one-failure
test-stimulus correction remains documented above; no production
tolerance was altered.



## 2026-11-25 exact-head metric-variation verification

Workflow 45586718905 on exact head
8bfbe348675470223477cdb8e45b5b7a7f233b8d completed successfully:
- 199 Python tests passed, including the metric Euler-derivative limits,
  curvature-jet validation, Bianchi rejection and tensor-component sum.
- The two-scale smoke scan passed 4/4 with zero failed integrations.
- The 11-grid bare-WKB UV audit passed.
- The 47-page LaTeX build completed with zero unresolved references or
  citations, but its final pass retained 66 Underfull and two Overfull
  hbox warnings. The two Overfull warnings were traced to the newly
  added metric-variation displays and have been split across aligned
  lines in a later commit. That later exact-head build is pending.

The smoke JSON (SHA-256
105e3c4e1e560ba5d292da7ca476b50e0e308fe9088fa4641e2b48e21d4766f6)
contains 4/4 successful rows, exact Phi_c/M_Pl=0.9862280831209068,
and quantum_vacuum_seeded=false. The UV audit JSON (SHA-256
260730f3857d1b65433a2a435b041d6c6779d5b75f63b6c8c2e5ba9447493749)
shows the fixed-box bare-stress factor 16664.2325, high-cutoff slope
3.8822733, fixed-spacing volume spread 2.38067e-13, and explicit
zero-point retention with no subtraction/counterterms/continuum claim.

The latest LaTeX formatting change is pending exact-head CI. Gate 5
remains NOT MET and Gate 10 remains PARTIAL.



### 2026-11-25 independent metric-variation finite-difference regression

A new regression constructs the compact Euclidean product
\(S^2(K_1)\times S^2(K_2)\), evaluates the complete local \(a_2\)
density and its integrated volume, and independently finite-differences
the action under separate constant rescalings of each two-sphere metric.
The numerical derivatives are compared with the corresponding block
traces of the analytic metric Euler tensor. The test includes the full
Euler-density term in the action, so it checks the expected topological
cancellation as well as the non-topological curvature terms. This new
regression is pending exact-head CI. It is a check of the divergent
local Euclidean coefficient only; Gate 5 remains NOT MET.



## 2026-11-25 exact-head metric-variation acceptance result

Workflow 45587737076 on exact head
ee6a7dced58f30122150fcbaae832cf356423778 passed:
- 200 Python regression cases, including the independent product-sphere
  finite-difference comparison of the full integrated \(a_2\) action
  against the analytic inverse-metric Euler derivative for each
  two-sphere block.
- 4/4 two-scale smoke trajectories with zero integration failures.
- The 11-grid bare-WKB UV-cutoff audit.
- The 47-page manuscript build, with zero Overfull hboxes and zero
  unresolved references/citations; 80 Underfull hbox warnings remain.

The smoke and UV artifacts were extracted and parsed with a strict JSON
parser that rejects NaN/Infinity. The smoke payload contains four
successful classical rows, uses the exact endpoint threshold
\(\Phi_c/M_{\rm Pl}=0.9862280831209045\), and explicitly records
\(\texttt{quantum\_vacuum\_seeded=false}\). The UV payload continues
to show the fixed-box bare stress factor 16664.2325 and high-cutoff
slope 3.8822733; zero-point energy remains and no subtraction,
counterterms, continuum limit or physical quantum prediction is
claimed. The PDF artifact is a valid 47-page PDF and contains the
metric-variation equations.

This closes the software verification of the new local metric Euler
derivative under the tested algebraic limits and product-sphere
finite-difference variations. It does not close Gate 5: finite
renormalization conditions, boundary/initial-state terms, the
renormalized stress tensor, SM/gauge/fermion/graviton loops, CTP
finite parts and lattice counterterm implementation remain absent.
Gate 10 remains PARTIAL because Underfull hbox warnings persist.
The long scans were skipped; no new 100-row physical scan is claimed.


### 2026-11-25 polynomial scalar RG control (pending exact-head CI)

A two-real-scalar polynomial control EFT now has one-loop MS-bar beta
coefficients derived from the existing heat-kernel pole. The beta
coefficients reconstruct the complete local \(a_2/(16\pi^2)\) density,
including the scalar potential, non-minimal curvature, Einstein and
curvature-squared terms in the declared Euclidean basis. Regressions
cover the matrix-residue reconstruction, decoupled and mixed limits,
the conformal-coupling fixed point, and fail-closed quartic stability.

This is not the RG flow of the non-polynomial PTUM plateau and does not
choose \(\Lambda_{\rm EFT}\), \(\mu_R\) boundary data or finite matching
conditions. R0 remains partial; Gate 5 remains **NOT MET**. Exact-head
Python and manuscript verification are pending. No lattice subtraction
or physical quantum result is claimed.


### 2026-11-25 exact-head verification of the polynomial RG control

Workflow 45590315635 on exact head
977ab5919d1055bfc3545473687a9a3cea3237d3 passed 203 Python tests,
the 4/4 two-scale smoke scan, the 11-grid bare-WKB UV audit and the
47-page manuscript build. The beta-function reconstruction and all
three new RG regressions passed. The smoke and UV JSON payloads were
strictly parsed. The manuscript has zero Overfull boxes and no
final-pass unresolved references/citations; 80 Underfull hbox warnings
remain.

The UV audit still reports a fixed-box bare-stress factor of 16664.2325
and a high-cutoff log slope of 3.8822733. Zero-point energy remains,
no subtraction or counterterms are applied, and no continuum limit is
claimed. The RG beta functions apply only to the polynomial control
model, not the PTUM plateau. R0 remains partial, Gate 5 remains
**NOT MET**, and Gate 10 remains **PARTIAL**.


### 2026-11-25 analytic conformal radiation-FRW benchmark (pending exact-head CI)

An exact free massless conformal-scalar benchmark has been added for
radiation-dominated spatially flat FLRW. The code returns the conformal
plane-wave modes and Wronskian, the heat-kernel trace anomaly, and the
homogeneous conserved stress tensor after setting the independent
state-dependent \(a^{-4}\) component to zero. Tests cover the trace,
continuity, curvature-invariant and Minkowski limits.

This advances R1 only as an analytic benchmark. It is not a general
adiabatic subtraction or an independent numerical point-splitting
comparison. Massive/interacting modes, numerical UV/volume/time-step
convergence and PTUM backreaction remain absent. Gate 5 remains
**NOT MET**; exact-head CI is pending.


### 2026-11-25 exact-head conformal radiation-FRW benchmark verification

Workflow 45591701409 on exact head
8c903c7575c46ddbf592e83949531f09c86a0fd4 passed 211 Python tests,
the 4/4 two-scale smoke scan, the 11-grid UV audit and the 48-page
LaTeX build. The exact conformal mode/Wronskian and trace/continuity
Ward-identity tests passed after replacing overstrict absolute-zero
assertions with scale-normalized residual checks.

The smoke artifact remains a homogeneous classical scan, not a
quantum-seeded waterfall. The UV artifact still shows a fixed-box
bare-stress factor of 16664.2325 and a high-cutoff log slope of
3.8822733, with zero-point energy retained and no subtraction,
counterterms or continuum claim. The PDF has zero Overfull boxes and
no final-pass unresolved references/citations, but 80 Underfull hbox
warnings remain. R1 remains partial, Gate 5 remains **NOT MET**, and
Gate 10 remains **PARTIAL**.


### 2026-11-25 fresh exact-endpoint full-grid revalidation queued

The current branch now requests a fresh full scan because older
100-row results predate subsequent changes to the action signs,
threshold matching and numerical diagnostics. The scan derives
\(\Phi_c\) from the exact Hubble-flow endpoint and will run 100
homogeneous post-threshold trajectories plus the paired
4,001/256,001-point and four-level solver-tolerance study on the same
initial-condition grid. The scan is explicitly classical and
quantum_vacuum_seeded=false. The run is queued; no result is inferred.
Gate 4 remains scoped to the homogeneous post-threshold equations.
Gate 5 remains **NOT MET** and Gate 7 remains **NOT MET**.


## 2026-11-25 exact-head paired convergence result

The fresh paired study in workflow 45592679131 ran on source head
4590fc37825399f668098bdf3177b261e60e071f. It completed all five
profiles and passed the declared homogeneous-domain acceptance rule:
- 500/500 integrations succeeded, zero failed runs, 400 comparisons.
  Each of the five profiles has 100/100 expected unique row keys, with
  no missing or unexpected keys.
- The 4,001-to-256,001 output-grid comparison passed 100/100 rows.
  The finite-difference FRW continuity residual decreased for every
  row; median observed order was 0.9905928, median reduction factor
  61.5445, and minimum reduction factor 1.37970.
- Successive solver-tolerance comparisons passed 98/100, 99/100 and
  100/100 rows. The first two refinements are retained as history and
  are not represented as full strict-threshold passes. All six state
  error envelopes and all measured dimensionless classification
  diagnostic envelopes decreased monotonically; classification flags,
  metric availability and conservation checks remained consistent.
  The finest adjacent tolerance pair passed 100/100. The production
  tolerances were not relaxed.
- The 400-comparison summary reports 297/300 strict pairwise tolerance
  comparisons passing, with 100/100 at the final adjacent refinement.
  The acceptance rule explicitly requires monotonic envelopes and a
  passing finest pair, not retroactive passage of earlier pairs.
- Quadratic virial data were consistently unavailable in all rows and
  are recorded as unavailable, not as measured. Q, w and the virial
  diagnostic were available in 94/100 rows; H/omega was available in
  73/100 rows.
- Artifact ZIP SHA-256:
  108f00e04b2b919572b0fe1c7ab2b1c14ec1a8fe8d18750a7ac6176d63eed2b5.
  Extracted strict-JSON SHA-256:
  de97dd3d35d5c20d0ee63c00fecd1c5efa0cf3b588a3083a4c0f7838da4f5d2c.
  Both JSON files in the ZIP were parsed with non-finite constants rejected.

All six jobs in workflow 45592679131 passed: 211 Python cases, the
4/4 two-scale smoke scan, the 100/100 baseline scan, the 36-run
targeted convergence probe, the paired 500-run study and the 11-grid
bare-WKB UV audit, plus the LaTeX build. The PDF has zero Overfull
boxes and zero unresolved references/citations, but 80 Underfull
hbox warnings remain.

This closes the fresh output-grid and solver-tolerance package only
for the homogeneous two-field post-threshold equations. It does not
simulate the threshold crossing or quantum-seeded inhomogeneous
waterfall and does not include renormalized backreaction, rescattering,
defect-network evolution or relic production. Gate 4 remains scoped
to that homogeneous domain. Gate 5 remains NOT MET; Gate 10 remains
PARTIAL.


## 2026-11-25 fresh exact-endpoint 100-row baseline scan

Workflow 45592679131 on exact source head 4590fc37825399f668098bdf3177b261e60e071f completed the baseline full scan:
- 100/100 integrations succeeded, zero failed rows; 50 rows in each scenario and 100 unique initial-condition keys.
- All rows use the exact threshold Phi_c/M_Pl = 0.9862280831209045, 4,001 output points over 20 mu^-1, DOP853, rtol=1e-9, atol=1e-12, and quantum_vacuum_seeded=false.
- Classification counts: high-scale threshold-matched, 48 non-quartic and 2 insufficient-oscillation rows, 0 quartic; low-scale underdamped control, 41 non-quartic, 4 insufficient-oscillation and 5 quartic rows. Overall: 89 non-quartic, 6 insufficient-oscillation, 5 quartic.
- Every quartic row lies in the low-scale control at the largest tested classical field seed (psi_init=5 psi_0) and the smaller offset (0.01 Phi_c). Their w_final spans 0.37218--0.37363, Q_final 10.651--11.071, virial ratio 0.90607--0.90962, and H/omega about 6.87e-5--7.01e-5. They are not quantum-vacuum-seeded attractor evidence.
- The strict JSON artifact was parsed with non-finite JSON constants rejected. ZIP SHA-256: 82d1771f15417d172152233fcd1c41fcec776df936b6b56dfc59f958dcc2556d; extracted result JSON SHA-256: 625873f9d761e6df694170c33efa02dc543464f87542d75f76ff747c856764e3.
- The maximum chain-rule FRW continuity residual was 1.33249e-10; the maximum sampled finite-difference residual ratio was 0.03723375. These are diagnostics of the homogeneous ODE/output-grid calculation, not a full inhomogeneous stress-tensor conservation result.
- Exact-head short checks on this scan head passed 211 Python cases, 4/4 two-scale smoke trajectories, targeted convergence, the 11-grid bare-WKB UV audit, and LaTeX. The PDF is 48 pages; its final pass has zero Overfull boxes and zero unresolved references/citations, but 80 Underfull hbox warnings remain.

This baseline scan is separate from the paired 500-run convergence study recorded below. It is a homogeneous post-threshold classical sensitivity scan, not the coupled threshold crossing or quantum-seeded inhomogeneous waterfall.


## 2026-11-25 R1.2 second-order adiabatic subtraction for field variance

The new ptum_adiabatic_subtraction.py helper derives the local adiabatic
counterterm for the scalar field variance in four-dimensional FLRW. For the
canonical conformal-time mode
v_k'' + [k^2+a^2 M^2+(6 xi-1)a''/a] v_k = 0, define
omega_k^2=k^2+a^2 M^2 and
W2 = (6 xi-1)a''/(2 a omega_k) - omega_k''/(4 omega_k^2)
     + 3(omega_k')^2/(8 omega_k^3),
|v_k|^2_ad^(0-2) = 1/(2 omega_k) - W2/(2 omega_k^2).
The derivatives of the supplied M^2(eta) are included in omega_k' and
omega_k''. The finite-band integral also checks the canonical Wronskian
v_k v_k'^* - v_k' v_k^* = i and rejects non-positive zeroth-order
frequencies rather than assigning a vacuum to unstable modes.

Five new regressions cover the exact conformal massless and Minkowski
massive limits, independent finite-difference checks of the frequency
derivatives, Wronskian rejection, and non-positive-frequency/grid rejection.

This is an R1 field-variance subtraction control only. The integral is
explicitly finite-band: neither IR nor UV tails are extrapolated, finite
renormalization conditions are not selected, and no stress-tensor
subtraction, renormalized Phi force, CTP finite part, initial
Friedmann closure, or lattice counterterm is supplied. It does not
renormalize the nonlinear PTUM waterfall. Gate 5 remains NOT MET.


## 2026-11-25 exact-head short CI for adiabatic variance helper

Workflow 45596418537 on code head 9171604a41e25b8fb0ee78833be09603fd592293 passed:
- 216 Python regression cases, including the five second-order adiabatic field-variance tests;
- 4/4 two-scale homogeneous smoke trajectories with zero failed integrations;
- the 11-grid bare-WKB UV cutoff audit;
- the 48-page manuscript PDF build.

The final LaTeX pass has zero unresolved references/citations and zero
Overfull hboxes. It retains 80 Underfull hbox warnings. The UV audit
still reports the bare fixed-box stress growth factor 16664.2325 and
high-cutoff log slope 3.8822733; zero-point energy remains and no
subtraction, counterterms or continuum limit are claimed. The long
full-scan jobs were skipped for this non-FULL-SCAN commit; the separate
paired 500-run convergence result remains tied to source head
4590fc37825399f668098bdf3177b261e60e071f, whose simulation source was
unchanged by the adiabatic helper.

The new field-variance routine remains a finite-band R1 control only.
It does not close the renormalized stress tensor, the Phi force, the
initial Friedmann constraint or the nonlinear lattice counterterms.
Gate 5 remains NOT MET and Gate 10 remains PARTIAL.


## 2026-11-26 R1.3 local fourth-order adiabatic stress control

A new order-four WKB stress-counterterm module and finite-band
integrator have been added for a real scalar with an external
time-dependent mass on supplied spatially flat FLRW backgrounds.
The code derives W2 and W4 from the nonlinear WKB frequency equation,
varies the same nonminimally coupled scalar Hilbert tensor into rho
and pressure, checks canonical Wronskian normalization, and refuses
non-positive adiabatic frequencies. The order-two field-variance UV
subtraction remains distinct from the order-four matched WKB variance
completion.

Regression coverage includes the exact conformal-massless and
Minkowski-massive limits, finite-band vacuum cancellation, independent
W2 derivative finite differences, the matched external-mass Ward
identity, and fail-closed inputs. Exact-head workflow 45795403829 passed 222 Python regression cases, the 4/4 homogeneous smoke scan, and the 11-grid bare-WKB UV audit. The 48-page PDF built; three overfull equations in the new display are split in the follow-up layout commit.

This advances only the local free-field renormalization controls.
Finite renormalization conditions, momentum tails, a renormalized
Phi force, self-consistent Friedmann backreaction, CTP finite parts,
SM/gauge/fermion/graviton loops, and lattice counterterms remain absent.
Gate 5 remains NOT MET; Gate 10 remains PARTIAL until exact-head CI and
the remaining warning cleanup are complete. PTUM is not 10/10.


## 2026-11-26 R1.3 exact massive de Sitter verification

The new exact massive minimally coupled de Sitter control is now verified
on the branch head by 223 passing Python cases. This raises confidence in
the local free-field fourth-order subtraction but does not close Gate 5:
the lattice is still unsubtracted and cutoff dependent, and interacting
renormalization/backreaction are absent. Gate 10 remains PARTIAL because
the full scan/convergence jobs were skipped, 81 Underfull hbox warnings
remain, and clean-room observational reproduction is outstanding.


## 2026-11-26 exact-head linear-crossing verification

The linear waterfall wrapper is now explicitly documented as constructing
the expanding psi-bar=0 background from the integrated single-field
inflationary trajectory at Phi=(1+delta)Phi_c, evolving it through the
threshold, and evolving finite-band psi_k modes from a first-order
adiabatic vacuum. A new regression checks the initial field and velocity
against state_at_field_value, the stable-to-tachyonic mass sign change,
expansion, exact homogeneous psi=0, and the absence of mode backreaction.
This is not a self-consistent quantum background; Gate 2 remains PARTIAL.

Exact-head workflow 45799709372 on commit cb4ee0ebeae8ced796691d0dce4690373337da70 passed 224 Python cases, 4/4 smoke trajectories, the 11-grid bare-WKB audit, and the 49-page manuscript build. The final LaTeX pass retains 81 Underfull hboxes, with zero Overfull hboxes and no unresolved references/citations. The smoke and UV JSON artifacts were strictly parsed. The full 100-row and paired convergence jobs were skipped on this non-FULL-SCAN head; the next commit requests that exact-head revalidation.

The intermediate test failures were not hidden: commit f4b0b2d misplaced manuscript assertions in an import tuple and failed collection; commit 97b018f corrected the placement, after which 223 cases passed and one obsolete lattice-claim assertion failed. Commit cb4ee0e updated that assertion to the corrected manuscript statement that the lattice is classical nonlinear but not a quantum-renormalized four-field simulation. The final exact-head run passed all 224 cases.



## 2026-11-26 exact-head 100-row baseline revalidation

Workflow [45800154570](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45800154570) ran on exact source head
\texttt{b388bfe371b46b229266320a4a3edc9812a65e18}. The baseline
DOP853 scan completed 100/100 integrations with zero failures,
50 initial conditions per energy scale, exact
\(\Phi_c/M_{\rm Pl}=0.9862280831209068\), 4,001 output points over
\(20\mu^{-1}\), \(\mathrm{rtol}=10^{-9}\), and
\(\mathrm{atol}=10^{-12}\). Its strict-JSON artifact has ZIP SHA-256
\texttt{f4ab5ee18afb92a6509b50fe5062a529354b2333a841457edad5fd5b5bad0916}
and result JSON SHA-256
\texttt{5c86db1631da9efd35f956a266edbd5c30cfdae405de1cb9e6e06029c042c1a2}.

Observed classifications:
- high-scale threshold-matched: 48 non-quartic, 2 insufficient oscillation,
  0 quartic;
- low-scale underdamped control: 41 non-quartic, 4 insufficient
  oscillation, 5 quartic;
- total: 89 non-quartic, 6 insufficient oscillation, 5 quartic.

The five quartic-classifier rows all use the largest manually specified
classical seed \(\psi_{\rm init}=5\psi_0\) and the smaller offset
\(0.01\Phi_c\), and occur only in the low-scale control. Their
\(w_\psi=0.37218\text{--}0.37363\),
\(Q=10.6511\text{--}11.0710\), virial ratio
\(0.90607\text{--}0.90962\), and \(H/\omega\) maximum
\(6.8652\times10^{-5}\text{--}7.0139\times10^{-5}\).
The scan records \texttt{quantum\_vacuum\_seeded=false}. This is
not evidence for a quantum-seeded attractor, high-scale quartic phase,
inhomogeneous stability, or a microscopic proxy-fluid realization.

The maximum chain-rule continuity residual is \(1.19986\times10^{-10}\);
the maximum finite-difference residual ratio is \(3.72337\times10^{-2}\)
and remains sampling-sensitive. The paired current-head 100-row/500-integration output-grid and
solver-tolerance revalidation completed successfully: 100/100 output-grid
comparisons passed; all 100 finite-difference residuals decreased on
grid refinement; tolerance refinements passed 98/100, 99/100 and 100/100;
all 100 classifications and metric-availability patterns were unchanged
across five profiles; and the finest adjacent tolerance comparison
passed 100/100. Three intermediate pairwise comparisons exceeded strict
thresholds but were resolved by later refinement. Gate 4 remains scoped to the
homogeneous post-threshold domain; Gate 5 remains NOT MET, Gate 7
remains NOT MET, and Gate 10 remains PARTIAL.

In the same workflow, the exact-head Python regression passed 224 cases,
the two-scale smoke scan passed 4/4 with zero failed integrations,
the 11-grid bare-WKB UV audit passed, and the 49-page manuscript built.
The final LaTeX pass had 81 Underfull hbox warnings, zero Overfull hboxes,
and zero unresolved references/citations. Strict-JSON smoke and UV
artifacts were inspected. The UV audit still shows a high-cutoff
bare-stress log slope of 3.8822733, retained zero-point energy, and no
vacuum subtraction, counterterms, or continuum-limit claim.
The full-scan workflow completed successfully. The paired study's
strict-JSON artifact is recorded below; the documentation-only regression
run on 6c2fb71 had one assertion-only failure (223/224) because the test
expected an unescaped LaTeX underscore. The corrected assertion is in commit
\texttt{65eab8dfe3ff1e3c407946793e749f4255cfae40}; workflow 45804043025
passed all 224 Python tests. Its final LaTeX pass retains 87 Underfull
hbox warnings, with zero Overfull hboxes and no unresolved references.



## 2026-11-26 exact-head paired convergence completion

The full-scan workflow [45800154570](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45800154570) completed successfully on simulation source head
\texttt{b388bfe371b46b229266320a4a3edc9812a65e18}. The paired study
contains 500/500 successful integrations (100 each at the reference
4,001-point grid, 256,001-point grid, and three successively tighter
solver tolerances) and 400 comparisons. Strict JSON parsing rejected
non-finite constants and succeeded. Artifact ZIP SHA-256:
\texttt{440c45ab73dc1ed9f8bfb8ea09f43a823a43b74f7d9b53ba4092812ef8be73e4};
result JSON SHA-256:
\texttt{de97dd3d35d5c20d0ee63c00fecd1c5efa0cf3b588a3083a4c0f7838da4f5d2c}.

All 100 output-grid comparisons passed. Every finite-difference
continuity residual decreased on the 64-fold grid refinement; the
median observed order was 0.9905928, minimum observed order 0.0773922,
median reduction factor 61.5445 and minimum reduction factor 1.3797.
The three tolerance refinements had 98/100, 99/100 and 100/100 passing
adjacent comparisons (297/300 overall). The three intermediate
comparisons that exceeded strict thresholds were retained and resolved
by subsequent refinement. State and classification error envelopes
decreased monotonically; all 100 regime flags and metric-availability
patterns remained unchanged across all five profiles; the finest
adjacent comparison passed 100/100. Its maximum final-state relative
difference was \(1.62786\times10^{-7}\), maximum normalized
classification-metric difference \(6.36010\times10^{-11}\), maximum
chain-rule residual difference \(1.56662\times10^{-10}\), and maximum
finite-difference residual difference \(1.81134\times10^{-7}\).

The 89 non-quartic / 6 insufficient-oscillation / 5 quartic-classifier
baseline labels are therefore numerically stable within this declared
homogeneous post-threshold grid/tolerance study. All five quartic rows
remain confined to the low-scale manually seeded control; none appears
in the high-scale threshold-matched set. This is not an inhomogeneous
or quantum-waterfall convergence result and does not close Gate 7.

The same workflow passed 224 Python regression cases, the 4/4 smoke
scan, the 11-grid bare-WKB UV audit, and the 49-page manuscript build.
The PDF retains 81 Underfull hbox warnings, with zero Overfull hboxes
and zero unresolved references/citations. The lattice UV artifact still
retains zero-point energy and applies no vacuum subtraction or
counterterms; its high-cutoff bare-stress slope is 3.8822733. Gate 4
is MET only for the homogeneous post-threshold background domain;
Gates 5 and 7 remain NOT MET and Gate 10 remains PARTIAL.



## 2026-11-26 exact-head documentation/test CI

Workflow [45804043025](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45804043025) on head
\texttt{65eab8dfe3ff1e3c407946793e749f4255cfae40} passed 224/224
Python regression cases, 4/4 smoke trajectories, the 11-grid bare-WKB
UV audit and the 49-page manuscript build. The exact smoke and UV JSON
artifacts were strictly parsed. The smoke uses the exact endpoint
threshold, explicitly records quantum_vacuum_seeded=false, and has
maximum chain-rule residual \(3.36033\times10^{-12}\). The UV audit
retains zero-point energy, applies no vacuum subtraction or counterterms,
and reports high-cutoff bare-stress slope 3.8822733.

The final LaTeX pass has 87 Underfull hbox warnings, zero Overfull
hboxes and zero unresolved references/citations. This run skipped the
long scans because the commit changes only documentation/tests; the
full scan and paired homogeneous convergence remain verified on the
unchanged simulation source head b388bfe in workflow 45800154570.
Gate 10 remains PARTIAL.


## 2026-11-26 domain-wall required-source validity check

A small fail-closed refinement was added to \texttt{ptum_defects.py}.
The helper now returns the ratio
\(r_{\rm req}=\epsilon_{\rm req}^{\rm lin}/\epsilon_{\rm crit}\) and
\texttt{required_linear_source_small_bias_approx_valid}. The validity
flag checks the required linearized source against the configured
small-bias fraction (default 0.1), rather than relying only on whether
the currently supplied bias is small. Regression tests cover both a
benchmark-like valid source and a large-network extrapolation where
\(0.1<r_{\rm req}<1\). This closes no physical defect criterion:
the Wilson coefficient, renormalized SM condensate, thermal history,
network dynamics and annihilation simulation remain missing. Gate 5
remains NOT MET.



## 2026-11-26 domain-wall diagnostic follow-up CI

Workflow [45805018373](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45805018373) passed 225 Python tests, 4/4 smoke trajectories, the 11-grid bare-WKB audit and the 49-page manuscript build. The new regression verifies that the required linearized domain-wall source is marked invalid when it lies outside the configured small-bias fraction even if a metastable minimum still exists. The final LaTeX pass has 87 Underfull hbox warnings, zero Overfull hboxes and no unresolved references/citations. Long scan jobs were skipped for this defect-only commit; the full homogeneous scan/convergence evidence remains on simulation source head b388bfe. Gate 5 remains NOT MET.


## 2026-11-27 R1.4 general flat-FLRW conformal anomaly control

ptum_free_field_renormalization.py now evaluates the conformal trace
anomaly and its conserved stress completion for a general spatially-flat
FLRW instant. The declared scheme fixes the ambiguous Box(R) trace
coefficient to zero and exposes the state-dependent C/a^4 radiation
component as an input. The implementation checks the curvature-invariant
identity, trace identity and continuity residual. Regression cases cover
Minkowski, de Sitter, radiation and a generic non-radiation background;
the radiation result is cross-checked against the earlier specialized
benchmark.

This is an analytic free-field oracle, not an independent point-splitting
mode integral, not a massive/interacting subtraction, and not a PTUM
waterfall prediction. It does not change the lattice vacuum metadata.
Gate 5 remains NOT MET; Gate 10 remains PARTIAL until the exact-head
workflow for this commit is observed and the remaining warning/clean-room
work is completed.


## 2026-11-27 Gate 9 current-source audit

The exact branch head d2f15928ba6af8b75b0dc9d823d0a291acbf22f3 has
86 tracked tree entries. PTUM.zip exists at 6,248,335 bytes, but its
contents remain unverified. Outside that archive, there is no separately
tracked CLASS patch/diff, production Cobaya YAML, MCMC chain file or
raw likelihood/data bundle. This inventory does not prove that the
archive lacks such files; it only prevents claiming that they have
been independently inspected.

Exact-head workflow 45971792497 passed 227 tests, a 4/4 two-scale
smoke scan, the 11-grid bare-WKB UV audit and a 49-page LaTeX build.
The full 100-row scan and paired convergence jobs were skipped. The
bare-WKB audit still applies no vacuum subtraction or counterterms and
makes no continuum-limit claim. Gate 9 remains NOT MET; Gate 5 remains
NOT MET; Gate 10 remains PARTIAL.


## 2026-11-28 R1.5 action-matched finite-band Phi-sector source

The finite-band fourth-order adiabatic stress helper now optionally accepts
both \(dM^2/d\Phi\) and \(\dot\Phi\). It checks
\[
\dot M^2=M^2_{,\Phi}\dot\Phi
\]
against the physical-time derivative inferred from the conformal-time mass
jet. Using the same order-zero-to-two or order-zero-to-four subtracted
\(\langle\psi^2\rangle\), it returns
\[
\mathcal C_\Phi^{\rm band}
=\frac12M^2_{,\Phi}\langle\psi^2\rangle_{\rm band,sub},
\qquad
Q_\psi^0=\dot\Phi\,\mathcal C_\Phi^{\rm band},
\qquad
Q_\Phi^0=-Q_\psi^0.
\]
The order-two variance is the UV subtraction control; the order-four
variance is retained as a matched stress/variance Ward diagnostic. They
are reported separately and are not interchangeable renormalization
schemes.

New regressions check the chain rule and opposite sector sources, reject
incomplete/inconsistent mass data, and evolve a non-vacuum finite-band
mode ensemble on a time-dependent external mass to verify
\(\dot\rho_{\psi,\rm sub}=Q_\psi^0\) in Minkowski space. These are
external-background free-field Ward controls only. They do not select
finite renormalization conditions, complete momentum tails, renormalize
the interacting waterfall, or include \(\Phi\)/Friedmann backreaction.
Gate 5 remains **NOT MET**.

## 2026-11-27 exact-head software/build status

Workflow [45973043125](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45973043125)
on exact head ce5c7fe40ab89ac2efa3a378df7344fea678d8ed passed 228
Python tests, the 4/4 two-scale smoke scan, the 11-grid bare-WKB UV
audit, and the 49-page manuscript build. The final LaTeX pass retained
81 Underfull hboxes, with zero Overfull hboxes and zero unresolved
references/citations. The full 100-row scan and paired convergence
jobs were skipped. The bare UV artifact retains zero-point energy and
applies no vacuum subtraction or counterterms.


## 2026-11-28 exact-head R1.5 test and first manuscript build

Workflow [46130156148](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46130156148)
on code head 0fd308c57be4c71acd1a341e1edc98efa4f17e9a passed 231
Python tests, the 4/4 two-scale smoke scan, and the 11-grid bare-WKB
UV audit. The smoke scan reported zero failed integrations. The 49-page
PDF built, but the new two-line sector-source display generated a
49.91374pt Overfull hbox; 81 Underfull hboxes also remain. The display
has been split into aligned lines in the follow-up source commit and
must be rechecked on its exact head. The UV audit still reports
zero-point energy retained, no vacuum subtraction, no counterterms,
and no continuum-limit claim. The long scan/convergence jobs were
skipped because the simulation source was unchanged.


## 2026-11-28 R1.5 exact-head CI and artifact verification

Workflow [46130428147](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46130428147)
on commit 93d9bea4ac92d64fe8320e36e4d6f22976d0383c passed 232
Python regressions, the 4/4 two-scale smoke scan, the 11-grid bare-WKB
UV audit, and the 49-page manuscript build. The smoke had zero failed
integrations. Its strict-JSON rows retain
\(\Phi_c/M_{\rm Pl}=0.9862280831209045\),
\(\texttt{quantum\_vacuum\_seeded=false}\), and a maximum chain-rule
continuity residual \(3.2166235\times10^{-12}\). The two zero-seed rows
are exact classical invariant controls; the nonzero seeds are classical,
not vacuum fluctuations. Both oscillatory smoke classifications remain
non-quartic.

The smoke ZIP SHA-256 is
9e345475f4cfbb62851cff3b799251043f49c44f42bfc44ec36a27782e0753dc;
its JSON SHA-256 is
d3d85207367776136410b324d078279984224dfe1d707b43590e14700fb6e179.
The UV ZIP SHA-256 is
c6dd2af32bd338179e6b8d1a789fb6144745117ccf88bebeca238a7ea86e7f8f;
its JSON SHA-256 is
260730f3857d1b65433a2a435b041d6c6779d5b75f63b6c8c2e5ba9447493749.
The UV artifact confirms 11 grids, a high-cutoff bare-stress slope
3.8822732966, and fixed-spacing volume-density spread
\(2.38067\times10^{-13}\). It explicitly retains zero-point energy,
applies no vacuum subtraction or counterterms, and claims no continuum
limit.

The final LaTeX pass has zero Overfull hboxes, 87 Underfull hboxes,
zero unresolved references/citations and zero final-pass LaTeX warnings.
The first-pass undefined references/citations are resolved by the
latexmk rerun. The 100-row scan and paired convergence jobs were skipped
because the simulation source was unchanged. Gate 5 and Gate 9 remain
NOT MET; Gate 10 remains PARTIAL.


## 2026-11-28 R1.6 exact-head evidence

Workflow [46131831457](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46131831457)
on exact head 00784e748d73fded40fd962ddfa912a2c283ea27 passed 234 Python
tests, 4/4 smoke trajectories with zero failures, the 11-grid bare-WKB
audit, the new free-field finite-band convergence audit, and the 49-page
manuscript build. The final LaTeX pass has zero Overfull hboxes, 87
Underfull hboxes, and no final-pass unresolved references/citations or
warnings.

The new audit uses a free Minkowski squeezed state with arbitrary control
scales, checks the exact particle spectra and Wronskian, and compares
fixed-band grid refinement, UV extension and IR extension with
independent adaptive quadrature. The finest rho/pressure/variance
relative errors are respectively:
- fixed-band resolution: \(3.4540\times10^{-8}\),
  \(5.6879\times10^{-8}\), \(1.5029\times10^{-8}\);
- UV extension: \(9.5435\times10^{-8}\), \(7.3476\times10^{-10}\),
  \(1.7819\times10^{-7}\);
- IR extension: \(1.2206\times10^{-7}\), \(5.6879\times10^{-8}\),
  \(1.7896\times10^{-7}\).

The audit ZIP SHA-256 is
463ff9083d55b67f5c1cdca8b63fe8b59e6bdb2ce49b8fc6f7a17702085a3298;
the contained JSON SHA-256 is
83c82117e93b7188a9e5a65ec1a6f51eaefa81c68c0732908a8e0d2ccd475633.
The separate bare-WKB UV artifact continues to retain zero-point energy
and does not apply vacuum subtraction or lattice counterterms. The full
100-row scan, full-grid convergence and scan-convergence jobs were
skipped because the homogeneous simulation source was unchanged.

This free-field control does not satisfy the PTUM waterfall,
renormalization, backreaction or relic gates. Gate 5 and Gate 6 remain
NOT MET; Gate 10 remains PARTIAL.


## 2026-11-28 R0.3 scalar heat-kernel pole derivatives

The two-real-scalar Gaussian UV-pole coefficient now has explicit field
derivatives at fixed metric. The implementation evaluates each derivative
in two ways: directly from
\(\partial_I[\tfrac12\operatorname{tr}(A^2)]\), including the
off-diagonal \(\Phi\)-\(\psi\) Hessian, and by differentiating the
expanded local operator basis. The two representations must agree to a
relative residual below \(5\times10^{-12}\). The \(\Phi\) derivative
has mass dimension three, as does the \(\psi\) derivative.

Three regressions were added for central finite-difference agreement in
stable and tachyonic backgrounds, the real-\(\psi\) \(Z_2\) parity
(even \(a_2\) and \(\partial_\Phi a_2\), odd
\(\partial_\psi a_2\)), and fail-closed invalid inputs. These are
tests of a local UV-pole functional derivative, not of a finite
counterterm force. The pole prefactor/sign, EFT cutoff, retained
functional operator basis, finite matching conditions, CTP finite
part, renormalized stress, and self-consistent backreaction remain
unfixed. Gate 5 remains **NOT MET**; Gate 10 remains **PARTIAL**
pending exact-head CI.


## 2026-11-28 R0.4 scalar-only functional beta

For the flat-space two-real-scalar Gaussian determinant, the local
potential beta functional is now evaluated on the actual PTUM Hessian:
\[
\beta_V^{(1)}(\Phi,\psi)
=\frac{1}{32\pi^2}\operatorname{tr}[\mathcal H(\Phi,\psi)^2]
=\frac{a_{2,\rm flat}(\Phi,\psi)}{16\pi^2}.
\]
Its \(\Phi\) and \(\psi\) derivatives use the R0.3 matrix/expanded
pole-derivative identity. A separate \(\lambda_\Phi=0\) polynomial
control reduces the PTUM potential to the existing two-scalar quartic
test theory; the functional result agrees with the polynomial beta
coefficients after reconstruction of the full potential.

This is a scalar-loop, flat-space, local-potential MS-bar beta
functional. It does not integrate the RG flow, select a cutoff or
functional EFT truncation, set boundary values or finite matching
conditions, include curvature/gauge/fermion/graviton running, or
compute a real-time force/backreaction. It therefore does not close
R0 or Gate 5. Gate 5 remains **NOT MET**.




### R0.5: retained scalar heat-kernel total derivative

For the Euclidean Laplace-type operator
\[
D_E=-\nabla_E^2\mathbf 1+\mathcal H(\Phi,\psi)+\Xi R_E,
\]
the local four-dimensional coefficient also contains
\[
a_{2,\mathrm{tot}}
=-\frac16\Box_E\operatorname{tr}\mathcal H
+\left(\frac{N}{30}-\frac{\operatorname{tr}\Xi}{6}\right)\Box_E R_E
=\nabla_\mu J^\mu,
\]
with
\[
J^\mu=-\frac16\nabla^\mu\operatorname{tr}\mathcal H
+\left(\frac{N}{30}-\frac{\operatorname{tr}\Xi}{6}\right)\nabla^\mu R_E.
\]
The new ptum_scalar_heat_kernel_a2_total_derivative helper evaluates this term for the actual two-field PTUM Hessian. It computes \(\Box\operatorname{tr}\mathcal H\) by the analytic field-space chain rule, accepts an explicit positive-definite Euclidean metric and covariant field/curvature jets, and returns both the local divergence and its current. The regressions compare the chain rule and current divergence against independent central finite differences on a nontrivial constant Euclidean metric and verify the \(N/180\) conformal-curvature coefficient for \(N=2\).

This is the previously omitted local bulk total-derivative part of the Gaussian scalar heat-kernel coefficient. It does not integrate the boundary flux, derive boundary heat-kernel coefficients or initial-state counterterms, choose finite renormalization conditions, calculate a CTP finite part, include SM/gauge/fermion/graviton loops, or compute a renormalized stress/force. The local coefficient can be combined with the already implemented bulk term, but it is not a complete boundary-value or in-in effective action. Gate 5 remains NOT MET.




## 2026-11-29 exact-head R0.5 and archive-inspection evidence

Workflow [46250263155](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46250263155) on exact head
65e6c28533fc2397828b5eee61d556fe4521de12 completed successfully:
- 244 Python regression tests passed, including three R0.5 total-derivative tests.
- The four-trajectory two-scale smoke scan passed 4/4 with zero failed integrations.
- The 11-grid bare-WKB lattice UV audit and the free-field finite-band IR/UV/grid convergence audit passed.
- The CLASS/Cobaya archive inventory job passed and uploaded artifact 15259012371.
- The manuscript built to 49 pages. On the final LaTeX pass there were zero Overfull hboxes, 87 Underfull hboxes, and no unresolved references/citations or final-pass LaTeX warnings.
- The 100-row scan and paired scan-convergence jobs were skipped because the homogeneous simulation source was unchanged; this run does not revalidate those long jobs.

The PTUM.zip archive in the inventory artifact was directly inspected: 38 non-directory entries, 6,248,335 bytes, SHA-256
d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac.
It contains manuscript, figures, LaTeX outputs/logs, class files and notes,
but no CLASS patch/diff/source, production Cobaya YAML, pinned dependency
lock, MCMC chain, raw likelihood/data bundle or CLASS commit metadata.
All candidate groups are empty. The audit explicitly did not apply a
patch, build CLASS, execute Cobaya or reproduce a posterior. Gate 9
therefore remains NOT MET.

R0.5 adds the local scalar heat-kernel total-derivative contribution and
its boundary current, but does not evaluate boundary/initial-surface
functionals or the real-time CTP finite part. Gate 5 remains NOT MET.
Gate 10 remains PARTIAL because the final PDF still has 87 Underfull
hboxes and this run skipped the long scan/convergence jobs.




## 2026-11-29 exact-head R0.5 and archive regression verification

Exact source head 208b2e0d06ce8a7448e01d2fcf38b674d58169a4 was verified
by workflow [46250821541](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46250821541):
- 245 Python regression tests passed, including the local heat-kernel total-derivative/current checks and the pinned PTUM.zip inventory test.
- The four-trajectory two-scale smoke scan passed 4/4 with zero failed integrations.
- The 11-grid bare-WKB UV audit, finite-band free-field IR/UV/grid convergence audit, and CLASS/Cobaya archive-inventory job all passed.
- The manuscript built to 49 pages. The final LaTeX pass had zero Overfull hboxes, 87 Underfull hboxes, and no unresolved references/citations or final-pass LaTeX warnings.
- The 100-row scan, targeted scan-convergence and paired full-grid convergence jobs were skipped because the homogeneous simulation source was unchanged.

The PTUM.zip inventory test pins the inspected 6,248,335-byte archive
to SHA-256 d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac.
It confirms 38 non-directory entries and no CLASS/Cobaya reproduction
input candidates. The archive audit remains inventory-only and does not
apply a patch, build CLASS, execute Cobaya, or reproduce a posterior.
Gate 9 remains NOT MET. Gate 5 remains NOT MET. Gate 10 remains PARTIAL
because 87 Underfull hboxes persist and the long scan jobs were skipped.




### R0.6: curved-space scalar beta-density decomposition

The new ptum_scalar_curved_one_loop_beta helper evaluates the bulk one-loop
MS-bar scalar beta density from the same two-real-scalar Euclidean Hessian:
\[
\beta_{\mathcal L}^{(1)}=\frac{a_2}{16\pi^2}
=\beta_{V,\mathrm{flat}}+
R_E\,B_R(\Phi,\psi)+R_E^2 B_{R^2}
+\beta_{\mathrm{geom}}.
\]
It exposes the field-dependent coefficient
\[
B_R=\frac{1}{16\pi^2}
\operatorname{tr}\!\left[\mathcal H
\left(\Xi-\frac16\mathbf1\right)\right],
\]
the constant \(R_E^2\) coefficient
\[
B_{R^2}=\frac{1}{32\pi^2}
\operatorname{tr}\!\left(\Xi-\frac16\mathbf1\right)^2,
\]
and the geometric curvature-squared term
\[
\beta_{\mathrm{geom}}=
\frac{N}{2880\pi^2}
(R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2).
\]
The decomposition is checked against the original matrix heat-kernel coefficient; the flat limit is checked against R0.4; field derivatives of both the full beta density and \(B_R\) are checked against finite differences; and the conformal \(\Xi=\mathbf1/6\) limit removes the \(R_E\) and \(R_E^2\) terms. Four new regression tests cover these identities and invalid inputs.

This is a bulk scalar-loop beta-density only. It does not solve the running of \(\xi_i\), integrate the RG flow, choose the EFT cutoff/operator truncation or finite matching conditions, include total-derivative boundary/initial-state terms, add SM/gauge/fermion/graviton loops, or calculate a CTP stress/force/backreaction. It is not a physical cosmological prediction. Gate 5 remains NOT MET.


## 2026-11-29 finite-band pre-threshold mode-stability audit

The new `audit_prethreshold_mode_stability` helper in
`ptum_waterfall_modes.py` evaluates the stable side of the actual
single-field inflation-to-waterfall background. For the canonical
variable X_k=a^(3/2) psi_k, it checks

\[
\Omega_k^2=\frac{k^2}{a^2}+m_{\rm eff}^2
-\frac32\dot H-\frac94H^2,
\qquad
\epsilon_k=\frac{|\dot\Omega_k|}{\Omega_k^2}
=\frac{|\dot Q_k|}{2Q_k^{3/2}},
\quad Q_k=\Omega_k^2.
\]

The physical frequency (k/a)^2+m_eff^2 is reported separately
from Omega_k^2. This matters because expansion can make the
canonical oscillator frequency non-positive for an infrared mode even
when the physical mass is still positive. The threshold endpoint is
included in the one-sided canonical-frequency audit with
m_eff^2(Phi_c)=0 imposed from the model definition.

Four regressions cover: (i) the distinction between physical stability
and canonical WKB positivity, including a low-k failure and a high-k
control; (ii) an early tachyonic mass that cannot be hidden by choosing
a large k; (iii) invalid grids/crossing times; and (iv) the actual
inflation-derived waterfall background. The reported k threshold is a
maximum over the supplied sampled time grid, not a continuous-time
certificate. The audit is finite-band and first-order WKB only. The initial-state adiabaticity limit and the maximum pre-threshold evolution limit are separate inputs, so an initially admissible state is not silently treated as adiabatic throughout the interval.

No initial-state order, quantum seed, counterterm, background equation,
or physical parameter was changed. The helper does not include a
Hadamard/UV-complete state, mode stress or force backreaction, nonlinear
rescattering, or a continuum all-k proof. Gate 2 remains **PARTIAL**;
Gate 5 remains **NOT MET**; Gate 10 remains **PARTIAL** until exact-head
tests/CI and the remaining reproducibility and warning requirements pass.

## 2026-11-29 pre-threshold audit sampling regression

Exact-head workflow [46253667268](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46253667268) on `0e75f9edcd2cdc44818cdf436e73830479d2e06f` failed one Python regression (252 passed, 1 failed). The new finite-band audit correctly rejected the integration test's `start_fraction=0.05`, 10-`mu^{-1}`, 1,001-sample history because fewer than three output samples lay before the threshold. This was an under-resolved test fixture, not evidence of a physical tachyonic mass before crossing. The fail-closed audit guard was retained.

The regression fixture now starts at (1.5\Phi_c) and uses 4,001 samples over the same interval, so it resolves the stable pre-threshold segment. A separate regression explicitly verifies that an under-sampled pre-threshold history is rejected. No physical tolerance, WKB criterion, model parameter or solver tolerance was relaxed. The audit, LaTeX, bare-WKB UV and CLASS/Cobaya archive-inventory jobs passed on the failed workflow; full scan/convergence jobs were skipped. The corrected exact-head CI is pending.

Gate 2 remains **PARTIAL**: this finite-band sampled WKB check is not a continuum all-mode stability proof or a self-consistent quantum initial-state/backreaction calculation. Gate 10 remains **PARTIAL** pending a fresh exact-head full regression/build verification and the remaining clean-room reproducibility work.

## 2026-11-29 exact-head pre-threshold audit verification

Commit `9ec5df29ed73d9f336a1974b56821910b4e3e64b`; workflow [46254503202](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46254503202) completed successfully.

- **253/253 Python regressions passed.** The previously failing pre-threshold integration case now uses a resolved stable interval, and a separate regression confirms that fewer than three pre-crossing samples are rejected. No WKB or solver tolerance was relaxed.
- **Two-scale smoke: 4/4 integrations passed, zero failures.** Strict JSON artifact SHA-256: `105e3c4e1e560ba5d292da7ca476b50e0e308fe9088fa4641e2b48e21d4766f6`. The exact threshold is `Phi_c/M_Pl=0.9862280831209068`; all rows state `quantum_vacuum_seeded=false`. Maximum chain-rule continuity residual is (3.3603\times10^{-12}). The coarse-grid finite-difference residual reaches (3.7233\times10^{-2}), so it is not substituted for the chain-rule conservation diagnostic. This four-row smoke contains no quartic-classifier pass and is not a re-run of the 100-row scan.
- **Bare-WKB UV audit: 11 grids passed.** The high-cutoff slope is 3.8822733 and the fixed-spacing volume-density spread is (2.381\times10^{-13}). JSON SHA-256: `260730f3857d1b65433cd131f8c7256c006c85c69f63b6c8c2e5ba9447493749`. Zero-point energy remains; no vacuum subtraction, counterterms or continuum-limit claim is made.
- **Finite-band adiabatic free-field oracle passed.** JSON SHA-256: `83c82117e93b7188a9e5a65ec1a6f51eaefa81c68c0732908a8e0d2ccd475633`. This is a Minkowski squeezed-state quadrature control, not a PTUM waterfall prediction or backreaction result.
- **CLASS/Cobaya archive inventory passed.** The inspected `PTUM.zip` has SHA-256 `d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac`; it contains no candidate CLASS patch/source, production Cobaya YAML, pinned dependency lock, chains, or likelihood/data bundle. No posterior was reproduced.
- **Manuscript built to 49 pages.** Final LaTeX pass: 87 Underfull hboxes, zero Overfull hboxes, zero final-pass warnings and zero unresolved references/citations. The first pass emitted forward-reference warnings that the subsequent pass resolved.
- The 100-row waterfall scan, targeted scan-convergence and paired full-grid convergence jobs were skipped because this commit changes only regression setup and documentation.

The pre-threshold audit remains finite-band, sampled-time and first-order WKB only. It does not establish continuum all-mode stability, a Hadamard/UV-complete initial state, quantum stress/force backreaction, rescattering or a renormalized waterfall. Gate 2 remains **PARTIAL**; Gate 5 and Gate 6 remain **NOT MET**; Gate 9 remains **NOT MET**; Gate 10 remains **PARTIAL** because clean-room reproducibility and warning cleanup are incomplete. The homogeneous 100-row evidence remains attached to its earlier exact simulation source head and is not reasserted here.

## 2026-11-29 sampled pre-threshold mode-grid convergence

Exact code head `bb04e3ba37fed9079f5426f71c58802b0a0b3d63` passed workflow [46255281118](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46255281118). The new `converge_prethreshold_mode_stability` helper and strict-JSON CLI audit compare four output-grid resolutions for the same integrated single-field background.

Configuration: V0 = 10^64 GeV^4, Phi_initial = 1.5 Phi_c, tau_end = 10, output grids Nt = (1001, 2001, 4001, 8001), 16 logarithmic comoving modes with 50 <= k/mu <= 500, rtol = 2e-9, atol = 1e-11, and a predeclared 2% final-grid relative-change threshold. The resolved pre-threshold sample counts are (12, 24, 48, 96).

| Quantity | Coarse to fine | Final relative change |
|---|---|---:|
| Threshold time tau_c | 0.1196606611 to 0.1196600007 | 8.052e-7 |
| Sampled k_min/mu for positive canonical frequency | 3.69875933 to 3.69893705 | 1.653e-6 |
| Maximum initial first-order WKB parameter | 0.07746125 to 0.07745904 | 4.189e-6 |
| Maximum pre-threshold first-order WKB parameter | 0.09040838 to 0.09041330 | 7.644e-6 |

All supplied modes remained physically stable, had positive canonical frequency, and met the declared first-order WKB parameter threshold throughout the sampled pre-threshold interval at every resolution. The maximum Hubble-interpolation consistency error at the finest resolution was 1.614e-8. The audit also fails closed if the band contains a mode without a valid canonical/WKB measure, if resolution profiles are unordered, or if fewer than two resolutions are supplied.

Strict JSON artifact SHA-256: `4524189f8e804b89eb6a826b8164d5bb8c7b2879a35907f4b80385d5cf816b25`. Workflow results: **255 Python tests passed**; two-scale smoke **4/4 integrations passed**; bare-WKB 11-grid audit, finite-band free-field oracle, CLASS/Cobaya archive inventory, and 49-page LaTeX build passed. The full 100-row waterfall scan and both scan-convergence jobs were skipped because this commit did not change the homogeneous simulation equations.

This is an output-time-grid convergence result for a **finite prescribed comoving band** on a single-field background. It is not a continuum-time theorem, all-k stability proof, fourth-order/Hadamard state, physical quantum seed, inhomogeneous threshold-crossing simulation, interacting renormalization, or quantum backreaction. The background is not evolved with the mode stress. Gate 2 remains **PARTIAL**; Gate 5 remains **NOT MET**; Gate 10 remains **PARTIAL**.

## 2026-11-29 current-branch verification of the exact-endpoint 100-row scan

The full scan and paired convergence artifacts from workflow 45592679131 were re-opened and parsed with non-standard JSON constants rejected. Their homogeneous simulation source remains the current source: the blob SHA values at current branch head 049ad772af510e67c1a2a9f4d1770eb5a82888c4 match exact scan source head 4590fc37825399f668098bdf3177b261e60e071f for all five files:

- ptum_task1_simulation.py: f5d635a31b345ad34010ac0d0a61dd0d9804b81c
- ptum_task1_scan.py: d903f2f9174235fd4215ad46169e5b02f41cc184
- ptum_inflation_background.py: 007cebf4860b21e26131b8b83b32481b5fb136b0
- ptum_scan_convergence.py: 08e8b202633ac06fd622e3c5c6618fbce885f27e
- ptum_full_grid_convergence.py: 7b5cb3414e9a512b77c533c8babcb6ccf1782f4a

The baseline artifact contains exactly 100 rows: 50 high-scale threshold-matched and 50 low-scale underdamped-control rows; all 100 integrations succeeded. Every row uses Phi_c/M_Pl = 0.9862280831209045, DOP853, rtol=1e-9, atol=1e-12, 4,001 output samples over 20 mu^-1, and quantum_vacuum_seeded=false.

| Scenario | Non-quartic | Insufficient oscillation data | Quartic |
|---|---:|---:|---:|
| High-scale threshold-matched | 48 | 2 | 0 |
| Low-scale underdamped control | 41 | 4 | 5 |
| Total | 89 | 6 | 5 |

All five quartic classifications occur only in the low-scale control at the largest tested classical seed, psi_init = 5 psi_0, and the smaller post-threshold offset, 0.01 Phi_c. Across those rows, Q_final = 10.6511 to 11.0710, w_final = 0.37218 to 0.37363, virial_final = 0.90607 to 0.90962, and H/omega_max = 6.865e-5 to 7.014e-5. They are not quantum-vacuum-seeded attractor evidence and none belongs to the high-scale benchmark. The quadratic virial diagnostic is unavailable in all 100 rows of the paired convergence study; it is not treated as measured.

The paired full-grid study contains 500 successful integrations, zero failures, 100 unique row keys in each of five profiles, and all 400 requested comparisons. The 4,001-to-256,001 output-grid comparison passes 100/100 rows: the finite-difference FRW residual improves in every row, with median observed order 0.990593, median reduction factor 61.5445, and minimum reduction factor 1.37970. The solver-tolerance ladder is 1e-9/1e-12, 1e-10/1e-13, 1e-11/1e-14 and 1e-12/1e-15. The successive pairwise comparisons pass 98/100, 99/100 and 100/100 rows; every state and available classification error envelope decreases monotonically, all classification flags and metric availability remain unchanged, and the finest adjacent pair passes 100/100. Quadratic virial remains unavailable; Q, w and virial are available in 94/100 rows, and H/omega in 73/100.

At the finest adjacent tolerance pair, maximum relative state differences are: H 6.39e-12, Phi 3.05e-11, Phi_dot 1.00e-9, psi 4.06e-9, psi_dot 1.63e-7, and rho_total 1.28e-11. The maximum chain-rule residual difference is 1.57e-10. These are homogeneous ODE comparisons, not an inhomogeneous stress-tensor conservation proof.

Artifact digests: baseline strict-JSON SHA-256 625873f9d761e6df694170c33efa02dc543464f87542d75f76ff747c856764e3; baseline ZIP SHA-256 82d1771f15417d172152233fcd1c41fcec776df936b6b56dfc59f958dcc2556d; paired full-grid strict-JSON SHA-256 de97dd3d35d5c20d0ee63c00fecd1c5efa0cf3b588a3083a4c0f7838da4f5d2c; paired ZIP SHA-256 108f00e04b2b919572b0fe1c7ab2b1c14ec1a8fe8d18750a7ac6176d63eed2b5. The separate 36-run targeted convergence probe is not the historical 36-point scan and is not substituted for the 100-row paired study.

The scan source files above are unchanged at the current branch head, and the exact-head scan workflow passed. The results therefore remain valid for the homogeneous two-field post-threshold equations. They do not establish the coupled threshold crossing, a quantum-vacuum initial ensemble, inhomogeneous tachyonic growth, quantum backreaction, nonlinear lattice convergence, a domain-wall scaling solution, relic abundance or perturbation-level quartic-fluid equivalence. Gate 4 remains **PARTIAL**; Gate 5 remains **NOT MET**; Gate 10 remains **PARTIAL**.



## 2026-11-30 two-field inhomogeneous classical lattice extension

A new ptum_twofield_lattice.py solver evolves both real fields
\(\Phi(\mathbf x,t)\) and \(\psi(\mathbf x,t)\) on a periodic cubic grid.
The same scalar action supplies both local Euler-Lagrange equations,
the volume-averaged energy density, and the isotropic pressure. Unlike the
earlier prototype, \(\Phi\) is no longer constrained to be spatially
homogeneous. Both fields have their own matched periodic Laplacian and
forward-gradient energy, and the local \(\partial_\Phi m_{\rm eff}^2\psi^2/2\)
force is included in the \(\Phi\) equation. The volume-averaged FRW source
therefore includes both gradient energies and both inhomogeneous field
kinetic energies.

A deterministic \(4^3\) smoke run and regression suite are added. The
homogeneous limit is compared directly with the previous
ptum_lattice_waterfall.py solver. A separate two-inhomogeneous-field
test checks finite output, expansion, nonzero gradients/variances, and
the matched discrete RHS energy-balance identity. The smoke artifact is
strict JSON and records the initial-condition hash and all approximation
flags.

**Claim boundary:** this is an advance in the classical nonlinear
truncation, not a quantum result. The metric remains spatially flat FRW
with a volume-averaged source; metric perturbations and anisotropic-stress
backreaction are not evolved. Initial fields are caller-supplied classical
configurations, not a renormalized vacuum ensemble. The code applies no
vacuum subtraction or counterterms and demonstrates no continuum,
volume, timestep, or ensemble convergence. Its RHS balance residual is
an internal identity, while the sampled finite-difference continuity
residual is reported separately. It does not close the quantum waterfall,
relic, or defect-network acceptance gates.

Gate 5 remains **NOT MET**. Gates 2 and 3 remain **PARTIAL**. Gate 4
remains limited to the previously converged homogeneous post-threshold
domain. Gate 10 remains **PARTIAL** until the exact-head CI and the
new lattice smoke artifact are inspected.


## 2026-11-30 exact-head two-field lattice smoke verification

Commit `e814f5d7683d48d25800dbaf67d2406868e5a14a`; workflow
[46401016914](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46401016914)
completed successfully.

- **260/260 Python regressions passed.**
- The new two-field classical lattice smoke completed on a \(4^3\) periodic grid, box length \(8\,\mu^{-1}\), \(\tau\in[0,0.02]\), 11 output samples, DOP853 \(rtol=10^{-9}\), \(atol=10^{-11}\), and 17 RHS evaluations.
- Both \(\Phi\) and \(\psi\) were spatially inhomogeneous; both gradient-energy histories and variances were finite and nonzero. The volume-averaged FRW source expanded from \(a=1\) to \(1.0000405272\).
- The matched discrete RHS energy-balance residual was \(3.9653\times10^{-18}\); the sampled finite-difference continuity residual was \(8.1261\times10^{-12}\). These are short-interval internal/discrete diagnostics, not a time-integrated conservation or continuum proof.
- Strict-JSON smoke artifact SHA-256: `6a17a607cb1783d5a795f654334bdc7cb94a0106f39ce76809790bec6f033d8f`; artifact ZIP SHA-256: `527a4d72ea96525f087c0d0f973af37bdf81a7492df0da68b1e726df1d6f45df`.
- Pre-threshold mode-grid audit, bare-WKB UV audit, finite-band adiabatic oracle, CLASS/Cobaya archive inventory and LaTeX build jobs all completed successfully. The full homogeneous 100-row scan and its convergence jobs were skipped because the homogeneous simulation source was unchanged.

The 50-page manuscript build exposed one overfull equation line (95.98 pt at source line 5093) and 89 underfull boxes on the final pass. The volume-averaged Friedmann and pressure equations have now been split across aligned lines without changing their algebra. A source regression checks both line breaks; exact-head LaTeX re-verification is pending.

The lattice remains a caller-seeded, finite-cutoff classical scalar truncation. It does not include quantum vacuum seeds, renormalization, counterterms, metric perturbations, anisotropic-stress backreaction, SM fields, or spatial/volume/timestep/ensemble convergence. Gate 5 remains **NOT MET**; Gates 2 and 3 remain **PARTIAL**; Gate 4 remains restricted to the already-converged homogeneous post-threshold domain; Gate 10 remains **PARTIAL**.


## 2026-11-30 exact-head re-verification of two-field lattice and manuscript equations

Exact code head `d8676182c80230ccb5df459b2949b088c5274bd2` passed workflow
[46401504137](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46401504137).

- **260/260 Python regressions passed.** This includes the revised manuscript wording guard and a regression requiring the two volume-averaged stress equations to be line-broken.
- The deterministic two-field classical lattice smoke passed on a \(4^3\) grid, \(L=8\,\mu^{-1}\), \(\tau\in[0,0.02]\), 11 output samples, \(rtol=10^{-9}\), \(atol=10^{-11}\), and 17 RHS evaluations. The matched discrete RHS identity residual is \(3.9653\times10^{-18}\); the sampled continuity residual is \(8.1261\times10^{-12}\). This short smoke is not a time-integrated conservation or convergence study.
- Strict-JSON smoke SHA-256: `6a17a607cb1783d5a795f654334bdc7cb94a0106f39ce76809790bec6f033d8f`; smoke ZIP SHA-256: `b6e302621af70eb80abb8cd09540e77cbf87d577f2df652f92265d84681ee453`.
- The pre-threshold mode-grid, bare-WKB UV, finite-band adiabatic, and CLASS/Cobaya archive-inventory jobs passed. The 100-row homogeneous waterfall scan and its two convergence jobs were skipped because the homogeneous ODE sources were unchanged.
- The manuscript built to 50 pages. The split Friedmann/pressure equations removed the prior 95.98 pt overfull line: **zero Overfull hboxes**. The final pass still has **89 Underfull hboxes**; no unresolved references/citations or other `LaTeX Warning:` messages; the 89 Underfull hbox diagnostics remain were found. PDF SHA-256: `0e149d9176917f67a578bd1e50a095f65b270645de803e614665e8893742f4a4`; uploaded PDF ZIP SHA-256: `b51a4a336f7799004e135974dcb36f5d607d81c41564a6903d77cec5e1d39779`.

The two-field solver remains a finite-cutoff classical scalar truncation with caller-supplied classical initial data and a volume-averaged, unperturbed FRW metric. It has not demonstrated spatial/volume/timestep/ensemble convergence, quantum vacuum seeding, renormalization, counterterms, metric or anisotropic-stress backreaction, SM sources, or time-integrated conservation. Gate 5 remains **NOT MET**; Gates 2 and 3 remain **PARTIAL**; Gate 4 remains limited to its previously converged homogeneous post-threshold domain; Gate 10 remains **PARTIAL**.


## 2026-11-30 documentation-head CI verification

Documentation-head commit `9e2262e1d8419fd5df42461ded699268abda92aa` passed
workflow [46401865336](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46401865336).
The workflow repeated **260/260 Python tests**, the four-trajectory two-scale smoke, two-field lattice smoke, pre-threshold finite-band audit, bare-WKB UV audit, finite-band adiabatic oracle, CLASS/Cobaya archive inventory and 50-page manuscript build. All executed jobs passed; the 100-row homogeneous waterfall and its convergence jobs were skipped because their source equations were unchanged. The final LaTeX pass retained **zero Overfull hboxes**, **89 Underfull hboxes**, and no unresolved references/citations or other `LaTeX Warning:` messages; the 89 Underfull hbox diagnostics remain.

This is a documentation-head reproducibility check; the two-field lattice's scientific scope remains exactly as stated above. Gate 5 remains **NOT MET** and the overall project is not 10/10.


## 2026-11-30 follow-up documentation-head verification

Documentation head `3857a58969ae941621a363aa8e20c965fca12c0d` passed
workflow [46402183589](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46402183589):
**260/260 Python tests**, the two-scale and two-field lattice smoke jobs,
pre-threshold mode-grid audit, bare-WKB UV audit, finite-band adiabatic
audit, CLASS/Cobaya archive inventory, and 50-page LaTeX build all passed.
The final LaTeX pass had zero Overfull hboxes, 89 Underfull hboxes, and
no unresolved references/citations or other `LaTeX Warning:` messages; the 89 Underfull hbox diagnostics remain. The full
100-row homogeneous scan and its convergence jobs were skipped because
the corresponding ODE sources were unchanged.

This verifies the documentation-only head; it does not add new physical
evidence beyond the classical two-field smoke described above.


## 2026-11-30 final documentation-head CI status

The previous documentation head `5f3ad06deb7a166b16d3199497864003e30bcd57`
passed workflow [46402441304](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46402441304):
260/260 Python tests and all executed smoke/audit/build jobs passed. The
full 100-row homogeneous scan and its convergence jobs were skipped because
their ODE sources were unchanged. The manuscript remains 50 pages with
zero Overfull hboxes and 89 Underfull hbox diagnostics; no unresolved
references/citations or other `LaTeX Warning:` messages remain.



## 2026-11-30 time-integrated continuity and wall-area diagnostics

The two-field lattice now reports a trapezoidal output-grid residual for
\(\Delta\rho+\int 3(H/\mu)(\rho+p)\,d\tau\). The artifact explicitly
marks this as **measured** while keeping
`time_integrated_energy_conservation_demonstrated=false\): a single
finite-cutoff run is not a conservation proof or a timestep-convergence
study. The smoke artifact schema is version 2.

A planar periodic sign-changing slab has two walls because of periodic
boundary conditions. A regression now checks its nearest-neighbour wall
area density \(A/V=2/(La)\), including the \(a^{-1}\) physical dilution
and the exact-zero-site convention. This validates only the geometric
estimator; it does not demonstrate domain-wall network formation,
scaling, or acceptable cosmology.

Gate 5 remains **NOT MET** pending spatial/volume/timestep/ensemble
convergence, a justified quantum initial state, renormalization,
metric/anisotropic-stress treatment, and nonlinear defect-network
evolution. No relic abundance or quantum waterfall claim is added.


## 2026-11-30 exact-head integrated-continuity and planar-wall diagnostics

Code head `d9573939b143c152b4233f0310e494ffd73db85f` passed workflow
[46403099991](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46403099991):
**261/261 Python tests** and all executed audit/smoke/build jobs passed.
The full homogeneous 100-row waterfall scan and its convergence jobs were
skipped because the homogeneous ODE sources were unchanged.

The schema-v2 two-field smoke artifact records the trapezoidal output-grid
continuity residual
\[
\frac{\left|\Delta\rho+\int 3(H/\mu)(\rho+p)\,d\tau\right|}{|\rho_{\rm initial}|}
=4.0131094868\times10^{-14}.
\]
The matched discrete RHS identity residual is \(3.9653420548\times10^{-18}\);
the sampled finite-difference continuity residual is
\(8.1260598379\times10^{-12}\). The report sets
`time_integrated_energy_conservation_measured=true` but deliberately keeps
`time_integrated_energy_conservation_demonstrated=false`. These are
short-run finite-grid diagnostics, not a timestep-converged conservation
proof. The deterministic smoke still uses a \(4^3\) grid, \(L=8\mu^{-1}\),
\(\tau\in[0,0.02]\), 11 output samples, and caller-supplied classical data.

Strict-JSON smoke SHA-256:
`43e5fb90ccabe3b31e35d3651daf3d9cd48fb48cf59d479508b3ab2295f47091`;
artifact ZIP SHA-256:
`fb03bd374579b7d012735d53049c57629270e50791ba5d4ca81ff22bd8f8124c`.

A new analytic regression checks the periodic planar sign-changing slab:
periodicity requires two walls and the nearest-neighbour estimator returns
\(A/V=2/(La)\), including the expected \(a^{-1}\) physical dilution and
the exact-zero-site convention. This validates the geometric estimator
only; it does not establish wall-network formation, scaling, stability,
or acceptable domain-wall cosmology.

The manuscript built to 50 pages with zero Overfull hboxes and 89
Underfull hbox diagnostics; no unresolved references/citations or other
`LaTeX Warning:` messages remained. Gate 5 remains **NOT MET**; Gates 2
and 3 remain **PARTIAL**; Gate 4 remains limited to the homogeneous
post-threshold domain; Gate 10 remains **PARTIAL**.


## 2026-12-01 two-field classical lattice convergence audit (new implementation)

A dedicated ptum_twofield_lattice_convergence.py audit has been added for
the finite-cutoff classical two-real-scalar solver. It separates:
(i) fixed-box spatial-grid refinement, (ii) fixed-spacing periodic-volume
replication using the same analytic periodic pattern, (iii) a maximum
internal solver-step cap, (iv) solver-tolerance refinement, (v) output
sampling refinement, and (vi) an eight-member fixed-seed classical phase
sensitivity ensemble. The core solver now accepts a positive finite
max_step cap and reports it in its result metadata.

The volume check is an exact periodic tiling/normalization control, not a
statistical finite-volume limit. The phase ensemble uses arbitrary classical
Fourier phases and is not a quantum vacuum ensemble. All runs remain
caller-specified classical initial data on a volume-averaged, unperturbed
FRW background. No vacuum subtraction, counterterms, quantum commutators,
metric perturbations, anisotropic-stress backreaction, or SM sources are
added. The audit therefore cannot close Gate 5, and no status is promoted
before exact-head CI artifacts are inspected. Gate 5 remains **NOT MET**;
Gate 10 remains **PARTIAL**.


## 2026-12-01 first exact-head classical lattice convergence pilot

The first audit implementation ran on exact head c8dee7899d8dd0d952dba7b6d946d5fa8e325cda in workflow
[46619075077](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46619075077).
The new convergence job itself completed successfully: 19 unique runs,
4 cached profile reuses, 23 profile records, and zero integration failures.
The Python regression step reported 280 passed, 3 skipped and one failed;
the sole failure was a manuscript-phrase assertion mismatch, not a solver
failure. The LaTeX and remaining job outcomes are tracked separately.

Pilot diagnostics:
- Fixed-box spatial profiles N=(8,12,16), L=8 gave adjacent maximum
  history changes 11.11% and 3.975%; neither pair met the declared 2%
  threshold. This is evidence that the initial grid ladder was not yet
  sufficient, not a convergence pass.
- Fixed-spacing periodic replication N=L=(8,12,16) gave adjacent
  volume-average changes 2.05e-10 and 4.11e-10. This validates the
  periodic tiling/normalization control only, not statistical finite-volume
  convergence.
- Maximum-step caps 0.01, 0.005 and 0.0025 produced 32, 62 and 122 RHS
  evaluations respectively; the final-history changes were below 5e-11.
- The first tolerance ladder used the same 0.0025 maximum-step cap for all
  profiles and therefore did not independently test tolerance control
  (all profiles used 122 RHS evaluations). That design is corrected below.
- Output-sampling residuals decreased from 1.4623e-13 (11 samples) to
  3.6410e-14 (21) and 8.9548e-15 (41).
- Eight arbitrary classical phase realizations were measured; this is
  sensitivity information only, not a quantum or physical ensemble result.

The initial observed-order estimate compared every coarse grid directly
with the finest grid and was not a valid adjacent-difference Richardson
estimate. It is withdrawn. The revised audit extends both spatial and
periodic-volume ladders through N=32, estimates order only from successive
grid differences, records actual accepted internal steps, and removes the
maximum-step cap from the solver-tolerance ladder. No physical or quantum
claim is promoted.


## 2026-12-01 isotropic wall-area estimator and exact-head lattice convergence audit

The wall-area diagnostic in `ptum_lattice_waterfall.py` now corrects the
leading cubic-grid orientation bias of nearest-neighbour sign-crossing
counts. Each crossing is weighted by the edge-midpoint ratio
\[
\frac{\|\nabla\psi\|_2}{\|\nabla\psi\|_1},
\]
so a smooth planar interface is not assigned the raw \(L^1\) orientation
factor. The periodic oblique-plane control has analytic
\(A/V=2\sqrt{3}/L\); its relative error decreases over \(N=8,16,32\)
and is below \(2\times10^{-5}\) at \(N=32\). This is a geometric estimator
regression only; curved-wall and defect-network dynamics remain untested.

The revised schema-v2 convergence audit ran on code head
`1aa534a7901e2e4f4a5aaac722d7898cea256982` in workflow
[46624091274](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46624091274),
which completed successfully. The exact-head Python regression step
reported **286 passed, 3 skipped**. All executed CI jobs passed; the
100-row homogeneous waterfall scan and its paired scan-convergence jobs
were skipped, so this run adds no new homogeneous-scan evidence.

The lattice audit completed **27 unique integrations**, emitted **30
profile records**, reused 3 cached profiles, and recorded zero integration
failures. Its diagnostics are:

- Fixed-box spatial ladder \(N=(8,12,16,24,32,48,64,96)\), \(L=8\):
  adjacent maximum history changes were 11.111%, 3.975%, 2.836%, 3.712%,
  2.179%, 1.776%, and 0.618%. The first five coarse adjacent pairs fail
  the 2% threshold. Only the finest two pairs, \(48\to64\) and
  \(64\to96\), pass. The finest triplet gives empirical observed orders
  near 1.995 for the smooth field/energy histories and 4.206 for the
  wall-area estimator. The latter is retained as an empirical finite-grid
  value, not interpreted as a universal convergence order. The complete
  coarse-to-fine ladder therefore remains **not converged**.
- Exact periodic-volume replication passed at all four adjacent
  comparisons, with maximum relative changes between
  \(1.61\times10^{-10}\) and \(5.54\times10^{-10}\). This is an exact
  tiling/normalization control, not a statistical finite-volume limit.
- Maximum internal steps \(0.01,0.005,0.0025\,\mu^{-1}\) used
  2, 4, and 8 accepted steps (32, 62, and 122 RHS evaluations).
  Adjacent history changes were \(3.67\times10^{-11}\) and
  \(4.58\times10^{-11}\).
- The independent solver-tolerance ladder ran to \(2\,\mu^{-1}\) with
  no maximum-step cap. It used 4, 6, and 10 accepted steps (62, 92,
  and 152 RHS evaluations); adjacent history changes were
  \(6.42\times10^{-7}\) and \(1.30\times10^{-8}\), both below 2%.
  This confirms that the tolerance control was actually exercised,
  unlike the earlier one-step pilot.
- The report distinguishes integration completion from fine-grid
  numerical checks. Its
  `all_fine_grid_numerical_checks_passed=true` result means the finest
  spatial window plus the volume, maximum-step, and tolerance controls
  passed their declared checks. It does **not** override the five
  unresolved coarse spatial pairs and does not demonstrate a continuum
  limit.

The manuscript built to 52 pages. The final LaTeX pass had zero Overfull
hboxes, 90 Underfull hbox diagnostics, no unresolved references/citations,
and no remaining `LaTeX Warning:` messages. The compacted abstract removed
the previous first-page `\\twocolumn` height warning. PDF SHA-256:
`4aa3ccb226343c6ec6dee0627cab0d6b93973dad7f8ff76da164ec939e488c7d`.
Strict-JSON convergence artifact SHA-256:
`fdcba2cfb887eeefc1ab7c37eb6885ad6ded91d83d2638b60282fcf9f8db8ec6`;
artifact ZIP SHA-256:
`afa40696fb7832a69059990c2ef94289ef462882b211b245437951cb0a133f52`.

**Acceptance remains unchanged:** Gate 5 is **NOT MET**; Gate 4 remains
limited to the homogeneous post-threshold ODE plus a finite-grid
caller-seeded classical lattice pilot; Gate 10 remains **PARTIAL**.
No quantum vacuum state, renormalized real-time backreaction, physical
ensemble limit, rescattering, defect-network evolution, or continuum
limit has been demonstrated.


## 2026-12-01 action-derived sector-current audit refinement

The action registry now derives, rather than hard-codes, the canonical
mass dimensions of each interaction and its transfer-current components.
The monomials are represented with exact rational field dimensions:
\(U_{\Phi\psi}\), \(U_{\chi r}\), \(U_{\psi H}\), and
\(U_Y=\psi\mathcal O_{\rm SM}/\Lambda\) each have dimension four, while
each current component has dimension five. The dimension-five operator
uses \([\mathcal O_{\rm SM}]=4\) and \([\Lambda]=1\).

The current-sign audit now derives the assigned-sector coefficient
\(-1\) and complementary-sector coefficient \(+1\) from the declared
Hilbert-tensor assignment. In the \((-+++)\) homogeneous convention,
\(\nabla^0\varphi=-\dot\varphi\), so the time-component coefficients
are derived with the opposite signs. The Higgs portal explicitly
contains both independent complex variations \(H\) and \(H^\dagger\);
its SM-side current is the sum of both gauge-covariant derivative
contributions.

Regression tests now reject a dimensionally inconsistent Higgs
conjugate and a duplicated interaction assignment. The manuscript
formula for the complex Higgs current is also guarded by source tests.

**Scope remains algebraic classical tree-level bookkeeping.** The
registry is not a substitute for an independent vierbein/Noether
variation, does not evolve the SM fields, and does not demonstrate
dynamical or quantum conservation. Gate 3 remains **PARTIAL**; no
acceptance gate is promoted by this audit.


## 2026-12-01 exact monomial-derivative transfer coefficients

The action registry now differentiates each declared interaction monomial
with exact rational prefactors. The resulting derivative coefficients are
\(1\) for \(U_{\Phi\psi,\Phi}\), \(2\) for
\(U_{\chi r,\Phi_{\rm res}}\), \(1\) for \(U_{Y,\psi}\), and
\(1/2\) for each independent \(H\) and \(H^\dagger\) derivative of
\(U_{\psi H}\). The differentiated field monomials are retained in the
audit output, not only their dimensions.

The covariant assigned-sector coefficients are the negatives of these
derivatives; the partner-sector coefficients are their positives.
The homogeneous time components reverse those signs because
\(\nabla^0\varphi=-\dot\varphi\) in the \((-+++)\) convention.
Regression checks compare all four resulting coefficient structures
against the explicit \(Q_i^\nu\) expressions in main.tex.

This is still an exact algebraic audit of the declared classical action
split, not a substitute for an independent full variational derivation
or a numerical full-sector conservation study. Gate 3 remains **PARTIAL**.


## 2026-12-01 spatial ladder extension (results pending exact-head CI)

The classical fixed-box spatial-refinement ladder has been extended from
\(N\le96\) to
\(N=(8,12,16,24,32,48,64,96,128,160,192)\). The audit now requires a
complete 11-profile ladder, the final three adjacent comparisons to
satisfy the predeclared 2% threshold, and positive finite observed-order
estimates from the finest triplet \((128,160,192)\) before recording
asymptotic fine-grid support. Coarse comparisons remain reported and are
not discarded.

This is still a short-time, finite-cutoff, caller-seeded classical
calculation. The extension is not a quantum waterfall, a continuum
limit, or a physical ensemble result. Gate 5 remains **NOT MET** pending
the exact-head numerical artifact and the separate quantum/backreaction
requirements.

## 2026-12-02 Gaussian coarea wall-area estimator and exact-head classical lattice convergence

The two-field classical lattice replaces the discontinuous nearest-neighbour
wall count with the local Gaussian delta-sequence coarea estimate
\[
\frac{A}{V}\simeq\frac{1}{a}
\left\langle
\frac{\exp[-(\psi/(\Delta x|\nabla\psi|))^2]}
{\sqrt{\pi}\Delta x}
\right\rangle ,
\]
corresponding to \(A/V=a^{-1}\langle\delta(\psi)|\nabla\psi|\rangle\) with a local
field-space width \(\epsilon=\Delta x|\nabla\psi|\). The implemented
width is one comoving cell. Analytic periodic axis-aligned and oblique
plane tests, amplitude invariance, \(a^{-1}\) dilution, and invalid-input
checks pass. This is a finite-grid estimator for smooth resolved
zero-level sets, not a discontinuous-field or defect-network scaling
oracle.

Exact code head `40b21ae30913e650fde7656b04df32bcfcd53578` passed workflow
[46854911064](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46854911064):

- **305 Python tests passed, 3 skipped**; the four-trajectory two-scale
  smoke passed 4/4 with no failed integrations.
- The two-field classical lattice smoke completed on a \(4^3\) grid,
  \(L=8\,\mu^{-1}\), \(\tau\in[0,0.02]\), 11 output samples and 17 RHS
  evaluations. Its trapezoidal integrated-continuity residual was
  \(4.0131\times10^{-14}\), measured but not demonstrated as a
  conservation proof.
- The high-resolution numerical-method audit completed **31 unique
  integrations**, **33 profile records**, **2 cache hits**, and **zero
  integration failures**. The fixed-box spatial ladder was
  \(N=(8,12,16,24,32,48,64,96,128,160,192)\), \(L=8\,\mu^{-1}\).
  Adjacent maximum history changes were 26.1565%, 12.8696%, 11.3605%,
  5.0048%, 3.5772%, 1.2340%, 0.8807%, 0.3128%, 0.1448%, and
  0.07894%. The first five coarse pairs fail the predeclared 2%
  threshold; the final five pass. The finest triplet
  \((128,160,192)\) has positive observed orders for every diagnostic:
  the wall-area order is 1.97829, while the main energy, pressure,
  expansion and gradient diagnostics are approximately second order.
- The fixed-spacing periodic replication control passed all four pairs
  at relative changes \(1.61\times10^{-10}\) to
  \(5.53\times10^{-10}\); this is exact periodic tiling, not a
  statistical finite-volume limit. Maximum-step and independent
  solver-tolerance controls passed. The output-sampling integrated
  continuity residual decreased from \(1.4623\times10^{-13}\) at 11
  samples to \(8.9548\times10^{-15}\) at 41 samples. The eight-member
  phase ensemble is explicitly arbitrary classical sensitivity data,
  not a physical quantum ensemble.
- The strict-JSON convergence artifact SHA-256 is
  `af7a61fa0c9857d502cb5d60f304f30ef9ba5562b6698bac38788dcd687bfc94`;
  its ZIP SHA-256 is
  `859d79251a265c3e0c93db5db46d6cdbad6fb70322f8a421e3a82cce90d4f3bf`.
- The same workflow passed the bare-WKB UV, finite-band adiabatic,
  pre-threshold mode-grid, Python regression, lattice smoke and LaTeX
  jobs. The manuscript built to 52 pages with zero Overfull hboxes,
  90 Underfull hbox diagnostics, and no final-pass unresolved
  references/citations or LaTeX warnings. The 100-row homogeneous scan
  and its paired convergence jobs were skipped; the CLASS/Cobaya archive
  inventory was skipped because `PTUM.zip` was not tracked.

The report sets
`all_fine_grid_numerical_checks_passed=true`, but also sets the complete
spatial-ladder criterion false because five coarse pairs remain above 2%.
It explicitly keeps `continuum_limit_demonstrated=false`,
`quantum_vacuum_seeded=false`,
`physical_ensemble_convergence_demonstrated=false`,
`vacuum_renormalized=false`, and
`anisotropic_stress_backreaction_included=false`. The classical scalar
lattice has volume-averaged FRW backreaction and nonlinear rescattering;
it does not supply a renormalized quantum waterfall, metric perturbations,
SM sources, a continuum limit, or a defect-network scaling result.
Gate 5 remains **NOT MET** and Gate 10 remains **PARTIAL**.


## 2026-12-02 generation-universal discrete-charge audit

The exact action uses the same fermion-Higgs field monomials in the
ordinary SM Yukawa potential and the dimension-five
\(\psi\mathcal O_{\rm SM}/\Lambda\) interaction. With \(q_\psi=1\) and
generation-universal binary charges, the ordinary Yukawa constraints
leave 8 of 64 assignments; none also makes a nonzero \(\psi\)-dressed
operator invariant. This is a conditional algebraic no-go, not a
calculation of the finite-temperature condensate or vacuum bias.
Generation-dependent flavour assignments remain untested because the
\(Y_f,C_f\) supports and flavour-mixing constraints are unspecified.
Gate 5 remains **NOT MET**; no domain-wall removal is claimed.


## 2026-12-03 conditional fermion determinant

A matrix-valued MS-bar Dirac-fermion Coleman-Weinberg helper evaluates
\(V_1=-N_c\operatorname{Tr}[B^2(\ln(B/\mu^2)-3/2)]/(16\pi^2)\),
where \(B=M^\dagger M\), and its derivative for a supplied
background-dependent mass matrix. The derivative uses the Hermitian
matrix-function trace identity and is regression-tested against finite
differences for a complex flavour-mixing matrix.

This is a conditional fermion-only determinant, not the full SM effective
potential or a real-time renormalized stress/force. It requires explicit
\(M(\psi,H)\), matching scale and counterterm conditions before use in
a PTUM prediction. At zero Higgs background, the ordinary Dirac mass
matrix from Yukawa terms vanishes; this helper then gives zero fermion
determinant and does not calculate Higgs/thermal condensate effects.
Scalar, gauge, Goldstone, thermal, derivative and curvature terms are
not included. Gate 5 remains **NOT MET**; Gates 2, 3 and 6 are unchanged.


## 2026-12-05 fermion determinant regression extension

The supplied-matrix Dirac MS-bar Coleman-Weinberg helper now has two
additional regression controls: invariance of its potential and field
derivative under independent unitary left/right flavour-basis rotations,
and the explicit renormalization-scale derivative identity
\(\partial V_1/\partial\ln\mu_R
=N_c\operatorname{Tr}[(M^\dagger M)^2]/(8\pi^2)\).
These checks strengthen the algebraic validation of the fermion-only
constant-background helper. They do not specify the physical PTUM/SM
flavour matrices or finite EFT matching conditions and do not constitute
a renormalized in-in force/stress calculation. Gate 5 remains NOT MET.
A fresh exact-head CI run is required before counting these regressions
as passed.


## 2026-12-05 exact-head verification of fermion determinant identity checks

Branch head `bb06d7b5b717c4464966b2692d81e80eb46b94cc` passed workflow [47521295294](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/47521295294) on 2026-12-05:

- Python regression: **323 passed, 3 skipped**.
- Two-scale CI smoke: **4/4 integrations succeeded**, zero integration failures; its four cases are smoke controls, not the 100-row study.
- Pre-threshold finite-band mode-grid, finite-band IR/UV/momentum-grid oracle, bare-WKB UV audit, two-field classical lattice smoke, and classical lattice convergence job all completed successfully.
- The lattice convergence job's process succeeded, but its scientific JSON flag remains `within_declared_2pct_threshold=false`: five coarse adjacent spatial pairs still fail the predeclared 2% criterion. The final five pairs pass. No continuum or quantum convergence is inferred.
- LaTeX produced a **52-page** PDF (3,297,252 bytes) with zero Overfull hboxes. Underfull hbox diagnostics remain. The initial LaTeX pass emitted expected unresolved-reference/citation warnings while auxiliary files were being generated; the final pass completed without a fatal build error. This does not constitute a clean-room build.
- The CLASS/Cobaya archive audit ran, but its inventory step was skipped because `PTUM.zip` is not tracked at this branch head. No CLASS/Cobaya reproduction occurred.
- The full 100-row homogeneous scan and paired scan-convergence jobs were skipped because the relevant homogeneous ODE sources were unchanged. The smoke scan is not a substitute.

These results verify the 2026-12-05 fermion determinant flavour-basis covariance and renormalization-scale identity regressions on the exact head. They do not provide physical flavour matrices, EFT matching/counterterms, a renormalized in-in force/stress, quantum backreaction, or defect resolution. Gates 5 and 6 remain **NOT MET**; Gates 2, 3, 8, 10 remain **PARTIAL**; Gate 9 remains **NOT MET**. PTUM is not 10/10.


## 2026-12-07 conditional thin-wall bias bounds

Added `ptum_domain_wall_bias.py` as a parameterized analytic diagnostic for the local broken-phase quartic potential `V(psi)=lambda_psi(psi^2-v^2)^2/4-J psi`. At zero bias the planar kink tension is `sigma=2 sqrt(2 lambda_psi) v^3/3`. In the small-bias regime the vacuum splitting is `DeltaV=2 |J| v`; under the explicitly declared scaling estimate `rho_wall=C_wall sigma H`, the annihilation and domination scales are `H_ann=DeltaV/sigma` and `H_dom=C_wall sigma/(3 Mbar_Pl^2)`. The necessary estimate for annihilation before both the supplied BBN epoch and wall domination is `DeltaV >= sigma max(H_BBN,H_dom)`.

The helper reports when the linear-bias approximation exceeds its declared small-bias domain and exposes the network geometry coefficient. It does not infer `J`, `v`, or `lambda_psi` from PTUM, solve the evolving `Phi`-dependent wall profile, simulate a network, or establish the scaling coefficient. This is a conditional thin-wall bound only. The generation-universal Yukawa audit already shows that the declared full action does not possess the assumed exact real-psi Z2; the actual renormalized odd operators and vacuum splitting still require EFT matching. Gate 5 remains **NOT MET**; no defect removal or BBN-safe PTUM prediction is claimed.


## 2026-12-16 Gate 5 record synchronization and 3D topological diagnostics update

Synchronized Gate 5 documentation with the 2026-12-10 explicit-breaking decision and the coarsening/`C_wall` retraction, and upgraded `ptum_network_diagnostics.py` (schema v2) and `ptum_gate5_closure.py` (schema v3):

- **Current Gate 5 claim vs historical claim:** The real scalar `psi` is unchanged. The original SM-derived bias requirement (D1.2) failed by 10.7 dex (dimension-3 portal) and 18.0 dex (dimension-5 fermion–Higgs) and is preserved as a **historical** criterion (`blocks_original_claim = True`, `blocks_current_claim = False`), not as an active derivation requirement. The explicit linear term `V_bias = -epsilon_psi psi` is carried openly as a phenomenological input (`DECLARED`).
- **Active blocking criteria (three, unchanged verdict `NOT MET`):** `network_coarsens` (**FAIL**), `wall_annihilation_under_bias` (**NOT_VALIDATED**), and `conditional_analytic_disappearance_before_bbn` (**CONDITIONAL**). `ptum_gate5_closure.py` (v3) adds fail-closed guards so a frozen or rigidly translating history cannot pass `network_coarsens` even if `coarsening_detected` is toggled in isolation, and surfaces the full 3D topological and spectral metrics in `network_coarsens.value`.
- **Provenance of `H_ann` and `C_wall` values:** `C_wall = 0.72` (measured `A/H = 0.72456` on the frozen 16³ run at `tau = 20`) is **retracted** as a scaling coefficient; `C_wall = 1.0` is a **conservative benchmark**, not a measured scaling coefficient. The pre-retraction `H_dom ≈ 383 GeV` (`380.3 GeV` at `0.72`, `382.7 GeV` at `0.72456`) came from applying that retracted `A/H`; with conservative `C_wall = 1.0` and the measured 16³ VEV, `H_dom = 528.2 GeV` (`DeltaV_min = 4.963e42 GeV^4`, `J_min = 7.856e28 GeV^3`). The quoted `H_ann = 295.2 GeV` (58.5 e-folds above `H_BBN`) evaluates the explicit-breaking audit at the declared tilt `epsilon = 4.4e28 GeV^3` with analytic `v = 3.162e13 GeV` and `C_wall = 1.0` (so `4.4e28 GeV^3` sits below the conservative `C_wall = 1.0` domination bound `7.856e28 GeV^3`).
- **Upgraded 3D topological diagnostics (replacing sole reliance on `crossing_drift`):** `ptum_network_diagnostics.py` (v2) adds cell-level 3D sign-mask Hamming distance (mean-subtracted and raw `psi > 0`), periodic 3D 6-connected component counts, exact periodic cubical-complex Euler characteristic `chi = V - E + F - C`, 3D sign-field structure factor `S(k)` with `k_peak`, unbinned `k_mean`, comoving correlation length `L_corr`, mode-wise L1 spectral drift, and 3-axis real-space autocorrelation length. It separates `frozen_superhorizon`, `translating_wall_motion`, `coarsening`, and `undetermined` (fixing the earlier branch that could label a frozen field with an artificially falling area as `coarsening`).
- **Verified measurements (this session, `.venv` matching `requirements-ci.txt`):**
  - 16³ (`seed = 11`, `tau in [0, 20]`, 61 points): `frozen_superhorizon`, `area_slope = -0.65336`, `expansion_exponent = +0.65245`, `scaled_area_slope = -0.000908`, `scaled_area_relative_drift = 0.001687`, `sign_change_drift = 0.0`, `sign_mask_hamming_max = 0.0`, `raw_sign_mask_hamming_max = 0.0`, `domain_count = 41 -> 41` (`18+ / 23-`), `euler_plus = -227`, `euler_minus = -252` (`abs_drift = 0`), `k_peak_m = 3` (`k_peak/mu = 2.35619`), `L_corr/mu^-1 = 1.15288`, `ac_L/L = 0.03629`, `spectrum_l1_drift = 0.0`.
  - 12³ multi-seed check (`seeds = 11, 23, 37, 42`, `tau in [0, 20]`, 41 points): 4/4 `frozen_superhorizon`, 0/4 `coarsening_detected`, `max_sign_mask_hamming = 0.0`, `max_domain_count_relative_drift = 0.0`, `max_euler_characteristic_abs_drift = 0`, `max_spectrum_l1_drift = 0.0`, `max_abs_scaled_area_slope = 0.000933`.
- **Docstring hygiene:** Corrected stale coarsening wording in `ptum_wall_network.py::run_wall_network()`, stale `~1e-13` / "thirteen orders" ratio wording in `ptum_explicit_breaking.py`, stale `measured C_wall` / `measured 0.72` wording in `ptum_bias_scan.py`, and stale `with sigma and C_wall measured` text in `ptum_gate5_closure.py`.
- **Gate verdicts unchanged:** Gate 1 MET (classical tree-level EFT); Gate 4 MET (homogeneous post-threshold); Gates 2, 3, 8, 10 PARTIAL; Gates 5, 6, 7, 9 NOT MET. PTUM is not 10/10.


## 2026-12-16 Priority 2 Gate 5 physical-evidence update (Gate 5 remains NOT MET)

Added two focused diagnostic modules with regression tests (`ptum_renormalization_scheme.py`, `ptum_wall_annihilation.py`, `tests/test_ptum_renormalization_scheme.py`, `tests/test_ptum_wall_annihilation.py`), strengthening physical understanding of Gate 5's renormalization (§5.2), pinning, scaling-window entry, and barrier-intact annihilation (§§5.3–5.5) **without changing the Gate 5 verdict (`NOT MET`)**:

- **Finite-scheme renormalization (`ptum_renormalization_scheme.py`, §5.2):** Exact discrete-FFT tadpole variance matches Monte Carlo across `N = 8, 16, 24, 32` (`max |z| = 2.12`, cutoff slope `2.218`, `a_crit = 0.3293 / mu`, `N_crit = 24.29` at `L = 8 / mu`, `delta_lambda / lambda = -1.7351` on `32^3`). The mass-difference divergence `V_0(m) - V_0(2m)` scales logarithmically (`R^2 = 0.98935` against `ln(1/a)`). Normal ordering with the *same* `V_0` jointly flattens energy (`slope = -0.0081`), pressure (`E + p = 0.0`), and cubic force (`bare slope = +0.7668` vs normal-ordered `+0.0034`, `d/ds_bar <(lam/4):s^4:> = <lam :s^3:>` to `9.58e-11`). Finite reference-vacuum scheme shifts match identically (`max rel residual = 1.76e-15`). Open limits flagged explicitly: `two_loop_matching_done = False`, `interacting_time_dependent_renormalization_done = False`, `continuum_limit_claimed = False`.
- **Peierls–Nabarro grid pinning vs superhorizon freezing (`ptum_wall_annihilation.py::pinning_resolution_audit`):** Fixing `V0 = 1e62` and `L = 4.0 / mu` (inside `0.3 <= a L H <= 3.0` throughout `tau in [0, 16]`) and refining only `N = 8 -> 12 -> 16 -> 24` reduces `a dx / xi_eff` (`3.53->15.06` down to `1.18->5.02`) and monotonically unfreezes evolution (`sign_mask_hamming_max: 0.000 -> 0.000 -> 0.002 -> 0.020`, `|scaled_area_slope|: 0.0113 -> 0.0337 -> 0.0567 -> 0.0956`). Thus the `V0 = 1e64, L = 8, N = 16` benchmark is doubly obstructed (superhorizon *and* grid-pinned), and `V0 = 1e60, L = 12, N = 16` pins after `tau ~ 20` (`a dx / xi_eff = 6.5 -> 11.3`).
- **Self-consistent scaling-window coarsening (`box_size_scaling_comparison`):** At `V0 = 1e60, N = 16`, `L = 12, 16, 20` enter `0.3 <= a L H <= 3.0` (`39–41/41` pts) and genuinely coarsen from quantum-vacuum seeds (`domains: 60->2, 66->2, 63->8`; `k_peak: 2->1, 3->1, 2->1`; `hamming = 0.67, 0.58, 0.47`), whereas `L = 3, 4, 6` are subhorizon and homogenize to 1 domain by `tau = 20` even at `eps = 0`.
- **Barrier-intact bias-switched 3D minimal-surface annihilation (`minimal_surface_bias_annihilation`):** On the expanding PTUM lattice (`V0 = 1e60, Phi = 0.75 Phi_c, emax_min = 125.5–127.2 mu^3`), symmetric zero-mean-curvature `Schwarz-P` and `Gyroid` networks survive at `eps = 0` (`pos_end ~ 0.48–0.495`, `1/a` dilution) and annihilate under barrier-intact bias down to `eps = 0.25 mu^3` (`0.20%` of cusp; `area -> 0.00000`, `fav -> 1.0000`, `t_fav95 = 7.25`, `t_area10 = 8.0`, energy balance `~1.1e-17–2.2e-17`), with exact `Z_2` antisymmetry for `eps = ±5.0`, monotonic annihilation timing across `eps = 0.25..20.0`, and resolution convergence across `N = 12 -> 16 -> 24` (`eps = 0`: `pos_end = 0.4664 -> 0.4800 -> 0.4906`; `eps = 2.0`: `t_fav95 = 5.5 -> 5.5 -> 5.25`, `t_area10 = 6.5 -> 6.75 -> 6.5`). High bias (`eps = 200`, `eps/emax > 1`) is explicitly rejected as barrier erasure.
- **Unresolved blockers keeping Gate 5 `NOT MET`:** (1) `minimal_surface_bias_annihilation` uses a controlled symmetric initial geometry, not a spontaneously formed Kibble–Zurek network; (2) `eps = 0.25 mu^3` is still `~1.6e7x` above the cosmological benchmark requirement `1.57e-8 mu^3` (`C_wall = 1.0`); (3) interacting two-loop / time-dependent renormalization and continuum-limit coarsening (`C_wall` measurement) remain open. Active blockers stay `network_coarsens` (`FAIL`), `wall_annihilation_under_bias` (`NOT_VALIDATED`), and `conditional_analytic_disappearance_before_bbn` (`CONDITIONAL`).


## 2026-12-16 Gate 5 spontaneous-KZ + Gate 9 CLASS v3.2.0 independent build update

### Gate 5 (still `NOT MET` — physical horizon/bias gap remains unsimulable on a uniform grid)
- **Spontaneous quantum-seeded KZ bias switching (`ptum_wall_annihilation.py::spontaneous_kz_bias_check`):** Starts in the stable phase (`Phi = 1.05 Phi_c`) with the inflationary `Phi_dot` and adiabatic quantum-vacuum seed (`seed_lattice_configuration`), evolves through spontaneous threshold crossing and domain formation, then ramps barrier-intact bias (`|eps|/emax_min <= 0.174`) on at `tau_on = 7.0`:
  - `V0 = 1e60, L = 6.0, N = 16, tau = 0..22`: `eps = 0.0` (`area: 0.1741 -> 0.06532, pos: 0.736 -> 0.8733`), `eps = +10.0` (`0.1728 -> 0.04045, pos -> 0.9507`), `eps = -10.0` (`0.1755 -> 0.08577, pos -> 0.7932`), **`eps = +20.0` (`0.1715 -> 0.00051, pos -> 0.9998`, `99.7%` area consumed)**, `eps = -20.0` (`0.1768 -> 0.11284, pos -> 0.6841`, **`+0.3157` opposite-sign volume split**).
  - `V0 = 1e60, L = 8.0, N = 20, tau = 0..22`: `dom = 5 -> 2`, `eps = 0.0` (`pos: 0.350 -> 0.3144`), `eps = +10.0` (`0.3708`), `eps = -10.0` (`0.2371`), `eps = +20.0` (`0.4437`), `eps = -20.0` (`0.1529`, **`+0.2908` opposite-sign split**).
- **200× bias range & `dt95(eps)` scaling law (`Schwarz-P, L = 4, N = 16, tau = 0..25`):** Barrier-intact annihilation persists down to **`eps = 0.10 mu^3` (`0.08%` of cusp; `fav = 0.9998`, `area_f = 0.00080`)**. Across `eps = 0.10..20.0`, `dt95 = 4.5023 - 0.8601 * ln(eps)` (`R^2 = 0.99763, max_err = 0.1180 tau`), reflecting exponential growth of the unstable mode of the zero-mean-curvature saddle rather than thin-wall `1/eps` scaling (not extrapolated as proof for cosmological `eps = 1.57e-8 mu^3`).
- **Multi-seed scaling-window `A/H` (`V0 = 1e60, tau = 0..20`):** `L = 12, N = 16` (`seeds = 11, 23, 37`): `dom = 60->2, 63->2, 51->2`, `A/H(20) = 4.73, 4.61, 4.00`; `L = 16, N = 16` (`seed = 11`): `66->2`, `A/H(20) = 5.22`; `L = 12, N = 20` (`seed = 11`, `dx/xi = 5.21`): `114->2`, `A/H(20) = 3.73`. Because `dx/xi` is still `5.2–8.7` and `a L H = 0.37–0.49`, this does not replace the conservative `C_wall = 1.0` benchmark or establish a continuum `C_wall`.
- **Why Gate 5 stays `NOT MET`:** Resolving `xi ~ 1/mu` inside a horizon `1/H_dom ~ 10^{10}/mu` requires `N ~ 10^{10}` cells per side (impossible on a uniform 3D grid); cosmological `eps = 1.57e-8 mu^3` is still `~6.4e6x` below the lowest tested `0.10 mu^3`; and two-loop / interacting time-dependent renormalization remains open.

### Gate 9 (still `NOT MET` — inventory upgraded `3/9 -> 5/9`)
- Independently fetched upstream `lesgourg/class_public` tag `v3.2.0` (`codeload.github.com`), verified patch SHA-256 (`370310fee44e4f84da2579960f5fa86549345d9fb6351b355aaae0276f6b71de`), verified `git apply --check` / `git apply` on a clean tree, verified **5/5** patched file SHA-256 checksums, **compiled both clean and patched `class` binaries** (`gcc 12.2.0`), and independently verified:
  - `clean` vs `patched` (`Delta_N_fluid = 0.0`): `max_rel_TT = 0.000e+00`, `max_rel_EE = 0.000e+00`, `max_rel_Pk = 0.000e+00`.
  - Background `H_pfd / H_fs - 1` (`Delta_N_fluid = 0.31` vs `N_ur = 3.354`): `z < 1: 1.919e-06`, `1 <= z <= 1e3: 5.922e-07`, `1e3..1e6: 2.003e-13` (reproducing `VERIFIED_CLAIMS.md` X6 to 3 significant digits, including the known `Omega_Lambda` closure omission).
  - `TT(pfd=0.31)/TT(0)` at `l >= 2000`: `[0.9849, 1.0831]`; `TT(pfd=0.31)/TT(fs=0.31)` at `l >= 1000`: `[1.0202, 1.0297]`.
  - `l_max_scalars = 5000`: `finite = True`, `all_TT_pos = True`.
- Captured `class_patch/clean_tree_apply_log.txt` and `class_patch/build_and_test_log.txt`; `ptum_gate9_evidence_inventory.py` now reports **`5/9` artifacts present, Gate 9 status `NOT MET`**. The 4 remaining missing items (`cobaya_configs`, `likelihood_and_dataset_versions`, `mcmc_chains`, `independent_posterior_rerun`) are external author/observational assets not present in the repository or GitHub.


## 2026-12-16 Priorities 3–4 diagnostic tool layer (all gate verdicts unchanged)

Added four standalone diagnostic/verification modules with unit tests and negative controls. Per the acceptance policy, **passing tool tests do not close physical or observational gates**; Gate 5 remains **NOT MET**, so Gates 6 and 7 remain **NOT MET**, Gate 8 remains **PARTIAL**, Gate 9 remains **NOT MET** (`3/9` at P4 completion; subsequently upgraded to `5/9` by the CLASS v3.2.0 build logs above), and Gate 10 remains **PARTIAL**:

- **Gate 6 tool (`ptum_resonance_relic.py`, `tests/test_ptum_resonance_relic.py`):** Self-consistent Hartree/mean-field backreacting expanding-FRW resonance solver (`Phi_res` + adiabatic-vacuum `chi_k` modes with identical quadrature weights in `<chi^2>_ren`, `rho_chi_ren`, and `p_chi_ren`), momentum-grid convergence audit, and conditional entropy-diluted `Omega_chi h^2` bookkeeping helper. Verified: backreaction suppresses runaway growth at `q = -2.0` (`n_chi: 1.099 -> 4.537e-2`, `W_err = 7.71e-8`, Minkowski `dE = 3.70e-8`), zero-coupling negative control gives `|n_chi| = 4.64e-10`, expanding FRW run (`a_end = 1.705`) conserves Wronskian to `5.31e-8`, and `N_k = 16 -> 32 -> 64` converges to `6.48e-5`. Covers `ptum_floquet.py` monodromy (`det = 1`) and narrow-resonance `mu_z / |q| -> 0.5`. Open: full 3D rescattering, thermalization, and PTUM-derived couplings/relic abundance (`gate5_closed = False`, `ptum_relic_abundance_claimed = False`).
- **Gate 7 tool (`ptum_proxy_fluid.py`, `tests/test_ptum_proxy_fluid.py`):** Exact 3D lattice spatial stress-tensor diagnostic `<T^i_j>`, traceless anisotropic stress `sigma_aniso = sqrt(3/2 Pi^i_j Pi^j_i) / <rho_psi>`, cycle-averaged `<w>`, adiabatic sound speed `c_a^2`, amplitude-perturbation sound speed `c_s^2`, virial ratio `R_vir`, and quartic dominance `Q`. Verified: pure quartic (`w = 0.333067`, `R_vir = 0.999400`, `c_s^2 = 0.331491`, `sigma = 0.0`), pure quadratic negative control (`w = -0.000308`), single-axis plane-wave negative control (`sigma_aniso = 2 rho_grad / rho` to `1e-12`), and real expanding 3D lattice large-amplitude control (`w = 0.32338`, `c_a^2 = 0.34246`, `sigma_aniso = 0.00016`, `R_vir = 0.96985`, `Q = 57.79`). Open: post-Gate-5 quantum-seeded quartic realization (`physical_ic_quartic_established = False`, `cosmological_proxy_fluid_proven = False`).
- **Gate 8 tool (`ptum_thermal_history.py`, `tests/test_ptum_thermal_history.py`):** Smooth SM-like `g_*(T)` / `g_{*s}(T)` curves (`106.75 -> 3.363 / 3.909`), comoving entropy-variable (`u = S_tilde^(4/3)`) BDF reheating integrator (avoiding both the `d rho_r/dN = -4 rho_r` ~50% QCD entropy-violation bug and a `Radau` startup Jacobian clipping bug), and BBN-bounded `log10(Gamma)` scan computing `T_reh` and implied reference `|C|`. Verified: across a `20.47x` post-decay drop in `g_{*s}(T)` (`10 GeV -> 0.44 keV`), `a^3 T^3` rises by `20.47x` while comoving entropy `S_com = a^3 s(T)` stays constant to `5.99e-7`; width scan separates sub-BBN (`log10 Gamma = -26`, `T = 0.154 MeV`, fail) from BBN-safe (`-22..-8`, `11.6 MeV..64.0 TeV`, pass). Open: tabulated lattice-QCD EOS, thermal blocking/inverse decays, and derived Wilson coefficients (`gate8_met = False`).
- **Gate 9 tool (`ptum_mcmc_convergence.py`, `tests/test_ptum_mcmc_convergence.py`):** Weighted split Gelman–Rubin `R_hat - 1`, autocorrelation-adjusted `ESS`, 68%/95% credible intervals, one-sided 95% upper limits, reference-posterior comparison, and Cobaya chain-file loader (`weight minuslogpost params...`). Verified on synthetic converged chains (`R_hat - 1 < 0.02`, `ESS >= 400`, reference reproduced) and deliberately offset unconverged chains (`R_hat - 1 > 0.2`, rejected). At P4 completion `ptum_gate9_evidence_inventory.py` reported `3/9` artifacts; after adding the clean-tree apply and build logs above it reports `5/9` (`cobaya_configs`, `likelihood_and_dataset_versions`, `mcmc_chains`, `independent_posterior_rerun` remain missing). Gate 9 remains **NOT MET**.

## 2026-12-16 Pre-Gate-10 achievable-items sweep (Gates 1–9)

Completed the remaining in-repo computational checks across Gates 2, 3, 6, 7, 8, and 9 before starting Gate 10. **No gate verdict was promoted**; Gates 1 & 4 remain `MET` (within classical/homogeneous scope), Gates 2, 3, 8, 10 remain `PARTIAL`, and Gates 5, 6, 7, 9 remain `NOT MET`.

- **Gate 2 (`ptum_gate2_prethreshold_audit.py`, `tests/test_ptum_gate2_gate3_audits.py`):** Coupled inflation-to-waterfall pre-threshold backreaction (`V0=1e64`, finite band `k/mu in [20, 200]`) keeps `min(omega_phys^2/mu^2)=356.83 > 0`, `min(Omega_canon^2/mu^2)=350.72 > 0`, `max|rho_psi_ren|/rho_phi=2.78e-11`, `max|<psi^2>_ren|/psi_0^2=0.0256`, `W_err=7.31e-8`, and `|tau_c(BR)-tau_c(lin)|=2.061e-14 mu^-1`. Open: Hadamard continuum UV renormalization, IR/UV-complete initial state, metric perturbations, SM sources.
- **Gate 3 (`ptum_gate3_conservation_audit.py`, `tests/test_ptum_gate2_gate3_audits.py`):** 5-sector (`Phi, psi, SM, DM, DE`) action-derived `Q_i^nu` cancels to `4.62e-18` across 20 random 4D inhomogeneous samples (drop-`DE` negative control: `2.93e-4`). Coupled FRW `C_FRW` converges monotonically across `rtol=1e-5..1e-11` (`6.02e-8 -> 3.25e-10 -> 7.94e-12 -> 1.16e-12`; state error `1.71e-5 -> 3.06e-11`) and `dt` refinement `401..3201` (`1.70e-11 -> 4.29e-12 -> 1.16e-12 -> 5.35e-13`, observed order `1.69`; double-counted `U_int` control: `2.88e-3`). Open: dynamical SM gauge/Higgs/fermion field evolution.
- **Gate 6 UV-cutoff `k_max` convergence (`ptum_resonance_relic.py`, backreacting Minkowski, `q=-2.0`, `t_end=16`, `coupling=1e-1`):** `k_max=1.5 (N_k=48): n_chi=0.040805, rho_chi=0.077595, f_chi=0.155190`; `2.0 (64): 0.041422, 0.078923, 0.157845`; `3.0 (96): 0.041699, 0.079938, 0.159876`; `4.0 (128): 0.041737, 0.080142, 0.160285` (`0.09%` shift `3.0->4.0`, `W_err <= 1.67e-7`). Open: full 3D expanding-FRW rescattering, thermalization, and PTUM-derived relic abundance.
- **Gate 7 real quantum-vacuum-seeded 3D lattice proxy-fluid (`ptum_proxy_fluid.py` on `run_scaled_network`, `L=12, N=16, tau=0..20, seed=11`):**
  - `V0=1e60`: `w=1.14292 (std 3.27533)`, `c_a^2=-1.0726`, `sigma_aniso_mean=0.04867 (max 0.66764)`, `R_vir=0.0181`, `Q=0.37389`, `grad=0.05874` -> `proxy_fluid_targets_met=False` (domain-wall-well dominated).
  - `V0=1e56`: `w=0.22053 (std 0.00053)`, `c_a^2=0.18144`, `sigma_aniso_mean=0.00815 (max 0.01581)`, `R_vir=161.62`, `Q=0.00915`, `grad=0.32838` -> `proxy_fluid_targets_met=False` (kinetic/gradient dominated).
  - Confirms quantitatively that only the manually imposed large-amplitude `psi=15 psi_0` control reaches `w~1/3, c_a^2~1/3, sigma~0`.
- **Gate 8 variable-`g_*(T)` vs constant-`g_*=100` (`ptum_thermal_history.py`, `rho0=1e48, w_c=1/3`, analytic `f_r(H=Gamma)=1-e^(-1/2)=0.39347` check):** `log10(Gamma)=-22`: `T_var=1.1598e-2 GeV` (`g_*=10.75`, `T_var/T_const(100)=1.7078` matched by `(100/10.75)^(1/4)=1.746`, `T_var/T_var_analytic=0.9779`); `-16`: `6.8924 GeV` (`g_*=94.43`, ratio `1.0149`); `-8`: `6.3956e4 GeV` (`106.75`, `0.9417`); `-2`: `6.5397e7 GeV` (`106.75`, `0.9629`); `+2`: `1.4230e9 GeV` (transient ramp-up, `0.2130`). Kinematic thermal-mass shutoff (`broken_phase_dirac_pair_width`, `M_psi=1e12 GeV, N_c=3`): `m_f/M_psi = 0.00 -> 1.1937e7, 0.25 -> 7.7531e6, 0.45 -> 9.8858e5, 0.49 -> 9.4064e4, 0.50 -> 0.0` GeV. Open: lattice-QCD EoS, inverse/scattering thermalization, Wilson matrices.
- **Gate 9 Table 3 asymptotic check (`ptum_table3_asymptotic_check.py`):** Baumann et al. `phi = 0.191 pi eps` matches printed Table 3 to `<= 0.0264 deg` (`dN=0.05..0.31: diff=+0.0008, -0.0054, -0.0089, +0.0264 deg`; all-neutrino baseline `14.058 deg`). Full acoustic peak positions `l_1..l_5` from the patched CLASS `v3.2.0` binary were not re-extracted after `/tmp/class_ptum_check` was cleared between turns (logs in `class_patch/` preserve `TT/EE/Pk=0`, `H_pfd/H_fs-1`, `TT(pfd)/TT(fs)=1.0202..1.0297`, `l_max=5000`); `4/9` external Cobaya/likelihood/chain/rerun artifacts remain missing.

## 2026-12-16 Attempt to close the four `NOT MET` gates (5, 6, 7, 9)

Pushed the maximum computationally tractable, scientifically honest physics checks on each `NOT MET` gate. **None of the four can honestly be promoted to `MET` in-repo**, and Gate 7 revealed a quantitative structural no-go for the current double-well `psi` potential:

- **Gate 5 (`ptum_gate5_continuum_bias.py`, `tests/test_ptum_gate5_continuum_bias.py`) — still `NOT MET`:**
  - *1D exact planar kink vs relativistic thin-wall (`N=4096, dx=0.025/mu, sigma=2 sqrt(2)/3`):* `eps/mu^3=0` gives drift `1.13e-15`; **`eps/mu^3=+-1.57e-8`** (exact cosmological PTUM bias, `8.5` orders below the 3D lattice floor) gives `dx_pde=-+8.426e-6` vs `dx_tw=-+8.412e-6` (**`ratio=1.00166`**); across `1e-6..1e-1` (`v/c=2.7e-5..0.937`) `ratio=1.00007, 0.99997, 0.99993, 0.99978, 0.99965`.
  - *2D continuum-resolved radiation-era KZ scaling (`256^2, dx_c=0.25, eta=15..65`):* 3-seed unbiased plateau **`C_wall^(2D)=1.900 +/- 0.070`**; barrier-intact `eps=+0.020` (`5%` cusp) drives `A/V: 0.3532->0.0016, f_pos->0.9923`; `eps=+-0.050` (`13%` cusp) drives **`A/V: 0.3532->0.0005/0.0006, f_pos->0.9997 / 0.0003`**.
  - *Why still `NOT MET`:* 1D planar kink has zero curvature; 2D != 3D continuum `C_wall`; uniform 3D grid still needs `N~10^10` per side for `xi` in `1/H_dom`; 2-loop interacting time-dependent renormalization remains open.
- **Gate 6 (`ptum_gate6_preheating_3d.py`, `tests/test_ptum_gate6_preheating_3d.py`) — still `NOT MET`:**
  - *PTUM-matched expanding-FRW Hartree (`H_c/omega_psi`):* `Phi_res` is critically damped (`H_end/omega_Phi=0.491` for all `V0`); `psi` is underdamped (`H_c/omega_psi=2.85e-5, 2.85e-3, 2.85e-1` at `V0=1e56, 1e60, 1e64`). Matched `V0=1e60` (`g_dm=8.0`): `f_chi=0.904, n_chi_com=0.443, W_err=1.27e-7` (`m_chi=0.1 omega_psi` overcloses by `10^8..10^{16}x`; `Omega_chi h^2=0.120` hits `m_chi=1.63e4..1.63e-4 GeV` for `T_reh=1e6..1e14 GeV`). Matched `V0=1e64` (`g_dm=8.0`): `f_chi=0.255, n_chi_com=0.248, W_err=5.31e-8` (`m_chi(0.120)=3.32e10..332 GeV`).
  - *3D classical nonlinear preheating (`32^3, phi0=5.0, Minkowski`) vs Hartree:* `g_dm=0.00` control gives `f_grad_phi=0.0000, f_chi=0.0000`; `g_dm=0.32 (q=-4.0)` gives `f_chi=0.1621, f_grad_phi=0.0540` vs Hartree `0.1969`; `g_dm=0.80 (q=-10.0)` gives `f_chi=0.1441, f_grad_phi=0.0789` vs Hartree **`0.6656`** (**`4.6x` Hartree overestimation** due to nonlinear rescattering saturation).
  - *Why still `NOT MET`:* expanding 3D PTUM-coupled `(Phi, psi, chi)` lattice, Boltzmann thermalization/freeze-out, and UV-derived `(g_dm, m_chi)` remain open (downstream of Gate 5).
- **Gate 7 (`ptum_gate7_nogo_audit.py`, `tests/test_ptum_gate7_nogo_audit.py`) — still `NOT MET` (structural no-go quantified):**
  - Subtracting the negative broken-minimum energy `V_min = -eta^2/4` removes the `w_raw ~ +1.0` vacuum-offset artifact in `ptum_proxy_fluid.py` and exposes the physical excitation EOS `w_exc` on quantum-seeded 3D lattices (`L=12, N=16, tau=40`): `V0=1e56, 1e58` have not yet crossed `Phi_c` (`<eta>=+5.12, +2.52`); `V0=1e60` (`<eta>=-50.22`) gives `Q=0.494, d_rms=0.20, w_exc=-0.261` (`w_raw=+1.019`); `V0=1e64, m=1e13` gives `Q=0.499, d_rms=0.06, w_exc=-0.067` (`w_raw=+1.001`); `V0=1e64, m=1e14` gives `Q=0.498, d_rms=0.15, w_exc=-0.206` (`w_raw=+1.007`).
  - *Structural bound:* from `s ~ 0` into `V(s) = -|eta| s^2/2 + s^4/4`, the minimum satisfies `V4(s_min)/|V2(s_min)| = 1/2` (`Q -> 0.500`), broken-phase oscillations are quadratic (`w -> 0`), and domain walls carry `w = -2/3`, trapping `w_exc in [-2/3, 0]`. Reaching `w = 1/3` requires modifying the model/closure (e.g., thermalization into relativistic radiation or a genuinely quartic-dominated sector).
- **Gate 9 — still `NOT MET` (`5/9` inventory):**
  - Public GitHub check confirmed no releases or sibling repos under `arreasonn-jpg` host `PTUM.zip` or chains. Existing in-tree records already include the Colab Cobaya `3.6.2` config template (`records/colab/04_mcmc_setup.py`) and verified full-Boltzmann `TT/EE` peak-shift outputs (`records/x15_table3_class_peaks/t3{a,b,c}_output.txt`: `TT peaks 6-9 ratio=0.552..0.553`, `EE peaks 10-13 ratio=0.624..0.640` vs Baumann `0.191 pi eps`). The 4 missing assets (`cobaya_configs`, author's 321 MB `likelihood_and_dataset_versions` + `covmat`, `mcmc_chains`, and real third-party `independent_posterior_rerun`) remain external and cannot be fabricated.

## 2026-12-18 Gate 5 single-convention consistency audit and Gate 10 documentation sync

This section records the two items the 17 Dec 2026 re-review asked to complete before returning to the real 3D cosmological network problem. PR #35 has since been merged (branch HEAD `55668f0`); the review's premise that it was still open with main at `7c4be87` no longer holds.

### Gate 5: `H_ann` / `H_dom` consistency audit (done)

- **One canonical definition.** `H_ann = ΔV/σ` (local pressure/tension balance at horizon-scale curvature) is now the single annihilation-rate definition in every code path. `ptum_explicit_breaking.bbn_condition` previously computed `H_ann = ΔV/(C_wall σ)`, so the two analytic paths agreed only at the benchmark `C_wall = 1.0` and diverged by exactly `1/C_wall` otherwise (checked at 0.72, 1.0, 2.0). The `C_wall` factor remains where it belongs: the wall *density* `H_dom = C_wall σ/(3 M_Pl²)` and the bound `ΔV_min = σ·max(H_BBN, H_dom)`. `ptum_gate5_closure.py` now labels its source `H_ann = DeltaV/sigma` (the old string also contained a `C_walk` typo).
- **`H_ann` is a reference estimate, not an identity.** The canonical formula is `H_ann = ΔV/σ` *at the assumed characteristic curvature* `R = ξ/H` with `ξ = 1`: the general form is `H_ann ~ ξ·ΔV/σ`, where `ξ` is the network curvature parameter and is **not** `C_wall` (which enters only the wall density `H_dom`). `ξ = 1` stays an explicit assumption until network dynamics measures `ξ` (Stage 4 of the 3D plan below). Likewise, `ΔV = 2 ε_ψ v` is the small-bias conversion, so `ΔV_min` [GeV⁴] and the required tilt `ε_ψ,min` [GeV³] are different quantities related only by `ε_ψ,min = ΔV_min/(2v)`.
- **One VEV, one ΔV, one σ per row.** New `ptum_gate5_consistency_audit.py` recomputes everything twice — at the analytic broken-phase VEV (`m_ψ/√λ = 3.1623e13 GeV`) and at the measured-16³ reference (recorded `σ = 9.396e39 GeV³`, `v = 3.1587e13 GeV`) — and cross-checks three separate call paths (`ptum_domain_wall_bias`, `ptum_explicit_breaking`, `ptum_wall_network`) to 1e-9 at any `C_wall`. **These three paths encode the same analytic ansatz; their agreement proves software and accounting consistency, not independent physical validation** — the physical validation is what the 3D experiment below must supply:

  | row | H_ann [GeV] | H_dom [GeV] | required tilt [GeV³] |
  |---|---|---|---|
  | analytic VEV, declared ε = 4.4e28 | 295.2 | 530.035 | 7.90e28 |
  | measured 16³ VEV, declared ε = 4.4e28 | 295.8 | 528.2 | 7.856e28 |

  The historically quoted `295.2` (analytic) and `528.2` (measured) are therefore different quantities at different references — not a contradiction, but they must never be compared across rows. Within either row `H_ann < H_dom`, so domination controls; the declared `ε = 4.4e28 GeV³` (`1.57e-8 μ³`) beats BBN by 58.5 e-folds but sits below the `C_wall = 1.0` domination bound `J_min = 7.856e28 GeV³` (`2.8e-8 μ³`), consistent with the provenance note already in this file. `ptum_bias_scan.py`'s docstring was corrected accordingly (it quoted the stale `4.4e28` as the *required* tilt).
- **Condition hierarchy (preserved explicitly).** Annihilation before BBN is the *necessary* condition; annihilation before wall domination is the *stronger* cosmological condition and is the binding one here (`H_ann < H_dom` at the declared tilt on both reference rows). The declared bias therefore does **not** close the domination problem: the audit's `interpretation` field and `declared_tilt_beats_domination = False` record this rather than letting the BBN e-fold margin read as a pass.
- **ε_ψ → ΔV conversion check (2026-12-18, prerequisite for the 3D experiment):** all twelve call paths use `ΔV = 2 ε_ψ v` / `ε_ψ = ΔV/(2v)` (exact tilted-minima evaluators reduce to it to `O((ε/λv³)²)`); no path divides by `C_wall` or drops the factor 2. The reported `7.856e28` is the required **tilt** `ε_ψ,min` [GeV³] derived from `ΔV_min = 4.963e42` [GeV⁴] via `ΔV_min/(2v)` — the identity is test-pinned, along with the μ³ bridges `1.57e-8 μ³ = 4.4e28` and `2.8e-8 μ³ = 7.856e28`. Full path-by-path table: `reports/PTUM_EPSILON_TO_DELTA_V_CONVERSION_CHECK_2026-12-18.md`. No code change was required.
- **Next: the real 3D network experiment.** Design recorded in `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` (five stages: KZ initial network → volume/resolution convergence → bias scan with zero/cosmological/intermediate/high levels reported separately → per-run measurements including measured `C_wall` and `ξ` → acceptance criteria). High-bias controlled annihilation and cosmological-bias annihilation of a spontaneous network are two different experiments and will never be reported as one result.
- **Scope.** This closes an analytic bookkeeping item only: no network was simulated, no `C_wall` measured, no `ξ` measured (`policy` flags in the audit are all `False`), and the three Gate 5 blockers (`network_coarsens` FAIL, `wall_annihilation_under_bias` NOT_VALIDATED, `conditional_analytic_disappearance_before_bbn` CONDITIONAL) are unchanged. Tests: `tests/test_ptum_gate5_consistency_audit.py` (12 tests, including the ε→ΔV uniformity check), plus the existing Gate 5/explicit-breaking/bias-scan suites; the full repository suite passes **513 passed, 3 skipped** (the 501 recorded above + these 12). Rendered audit artifact: `reports/ptum_gate5_consistency_audit.json`.

### Stage 1 of the 3D experiment: bias-free KZ seeding rig (done, 2026-12-18)

- **Delivered:** `ptum_gate5_kz_stage1.py` (built on the validated 3D modules without modifying them), `tests/test_ptum_gate5_kz_stage1.py` (7 tests), a pilot of 7 zero-bias runs at fixed L = 8/μ with raw archives `reports/kz_stage1/*.npz` + `reports/kz_stage1/stage1_pilot_summary.json`, and `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md`. Reproducibility: each run's `regeneration_key` (seed, N, L, φ start) reproduces the four IC arrays bit-for-bit (test-pinned for three seeds); initial-spectrum normalization test-pinned against the continuum `|u_s(k)|²` target, with shared-shell targets identical across N ∈ {8, 12, 16} (same physical box, only dx = L/N changes).
- **Quench protocol:** background-driven crossing of `Φ_c` — no externally prescribed Φ profile, so the setup is labelled a **controlled KZ experiment, not a cosmological solution** — with τ_Q measured per run as `1/|d(m_eff²/μ²)/dτ|` at the zero crossing: 0.6017 (baseline), 0.4554 (start 1.10), 0.1097 (initial velocity −0.1); crossing times 5.758 / 8.258 / 0.514. The protocol itself is resolution-independent: τ_Q identical across the ladder (relative spread ~1e-15).
- **Formation and diagnostics:** 3D network formation observed in 7/7 runs after the transition (variance jumps 84–699; `coarsening` regime in 6/7 — the velocity-quench run saturates at 2 domains and classifies `frozen_superhorizon`); RHS energy-balance residuals ≤ 9.0e-17. Resolution dependence at fixed volume: τ_form spread 26 % (9.75–12.75), N=16 still holds 12 domains at τ=20 vs 2 at N=8/12 (coarsening less complete at higher resolution inside the window). Seed spread at N=12: τ_form spread 28 % (9.50–12.75), ξ spread 1.7 %, τ_Q seed-independent.
- **Honest limitation:** the KZ scaling of ξ with τ_Q is **not established** — at L = 8/μ the post-formation correlation length saturates the box (ξ/μ = 6.269 ≈ 0.784·L, k_peak pinned to the fundamental shell in 6/7 runs), so the rig cannot resolve ξ's quench dependence at this volume. Larger L and/or a pre-saturation measurement window is a Stage-2 decision; no scaling law is claimed.
- **Scope:** zero bias everywhere (`policy.bias_over_mu3 = 0.0`, test-pinned); no annihilation tested; Gate 5 remains **NOT MET** (three blockers unchanged). Full suite after Stage 1: **520 passed, 3 skipped** (the 513 recorded above + these 7).
- **Evidence-ledger wording (binding for later evaluation):** Stage 1 = **3D KZ experiment infrastructure and pilot network production completed; the KZ scaling law is not yet verified.** Infrastructure/production and scaling-law verification are separate claims and must not be merged when Stage 2–5 results are evaluated.

### Stage 2 of the 3D experiment: volume/resolution convergence (PARTIAL, 2026-12-18)

- **Executed:** 21 runs (18 approved + 3× N64 contingency), protocol fingerprint `65caa222`, τ_c = 5.758 ± 1e-8, τ_Q = 0.6017 ± 1e-9, residuals ≤ 2.8e-17, formation 21/21, all rungs coarsening. Ladder: L=16 × N={16,24,32,48,64} (dx 1→0.25) + volume arm L={16,24,32} with N={32,48,64} (dx=0.5, shared crossover L16/N32); **seeds 11,12,13** (the design seeds; the earlier "13,14,15" line was a pre-loss transcription error, corrected 2026-12-18 — rung means over 11/12/13 reproduce the accepted ladder exactly).
- **Resolution arm A/V(τ=20):** 0.1012 / 0.0905 / 0.0831 / 0.0657 / 0.0575 → successive changes −10.5 / −8.2 / −20.9 / −12.6 % — **no plateau: A/V is NOT continuum-converged through dx=0.25** (fixed-dx comparisons only; absolute values dx-dependent). Raw domains 2/2/3/24/164 (UV); after periodic σ=2/mu coarse-grain: **domains 2/2/2/2/2, 0.0 % successive change — macro-topology converges exactly**; smoothed Euler no drift. N64 seed spread 29 % → statistics insufficient at dx=0.25.
- **Volume arm (dx=0.5):** A/V(τ=6) volume-independent ≤0.2 %; A/V(τ=20) L24→L32 −1.0 % < noise → converged; seed spreads A/V 8.8→1.0→4.1 %, ξ_birth 25→21→8.6 % (**self-averaging: yes**); ξ_birth means box-coupled (9.04/16.76/23.88).
- **k_peak:** end-state lock 21/21, birth lock 13/21 — locks reported, never averaged away; shared-mode S(k=2π/8) birth probe shows volume non-independence (**Q1 not established**) and 19× dx drift on the resolution arm. No scaling law claimed outside the birth window.
- **Verdict: PARTIAL acceptance** (7-item checklist: 6 met, convergence item partial). Gate 5 untouched. Stage-2 raw artifacts were lost in the 2026-12-18 workspace reset; **regenerated 2026-12-18 and verified equivalent**: every number above reproduced within ≤0.07 % (4-dp rounding), successive changes / coarse domains / k_peak locks / τ_form exact (root causes of the interim gaps: seed-set transcription, formation settled-window, coarse-mask mean-subtraction, k_peak lock rule — all documented in `reports/kz_stage2/stage2_matrix_summary.json` `regeneration_note`). Full suite after rebuild: **536 passed, 3 skipped** (recorded after Stage 3).

### Stage 3 of the 3D experiment: bias scan (EXECUTED, 2026-12-18 — Gate 5 remains NOT MET)

- **Executed:** 45/45 approved runs in three checkpointed groups — A (5 cosmological levels × 3 paired seeds, L24/N48) + extra-resolution B0/B2 (N36) = 21; APC (PC17 threshold + PC100 mechanism × 3 × 2 grids) = 12; B (quench-start B0/B2/B4/PC100 × 3) = 12. Matched ICs = shared source NPZ (sha256 per arm); conversions code-verified (ε/μ³ entry, ΔV = 2ε·vev, H_ann = ΔV/σ, ε_dom,min = 7.856523459032295e28 GeV³).
- **Control-role separation (binding):** B0–B4 = cosmological regime; **PC17 = threshold control — measured, never assumed: never annihilates (6/6)**; **PC100 = mechanism positive control (6/6 f10 threshold crossing with strong network suppression, τ_ann^(f) = 16.0–16.25; 0/6 topological extinction — neg0 never fires; neg0 is operational on the σ=2/μ coarse grain and does not prove mathematical extinction of all microscopic components) — explicitly NOT a Gate-5 result**; Gate 5 = NOT_MET in every artifact.
- **Headline result — the cosmological null:** R_A(τ,ε) = 1 ± 4.0e-5 over 1 212 paired points (B0→B4, both grids); d(A/V)/dτ, ξ, k_peak identical across levels; barrier ratio B4 = 2.7e-9; group-B formation identical across B0/B2/B4 to ≤3e-5. **No annihilation and no measurable wall drift under cosmological bias — explained by the force scale (F(B2) = 1.25e-9 vs spinodal F_c ≈ 0.77, a 6e8 deficit; even PC17 at F ≈ F_c fails to annihilate in-window).** The null plus the calibrated ε-response (null → threshold → full at PC100) is this stage's scientific deliverable.
- **τ_ann ≥ 3 definitions kept:** for PC100 — f10 = 16.17 ± 0.14 (n48, most stable: 0.9 % seed σ, +0.5 % resolution shift), av50 = 21.1 ± 0.8, av10 = 32–34; full sign extinction not reached (0.3 % residual pockets, reported honestly).
- **Misread guard:** PC100 from the quench collapses the sign fraction by τ = 0.25 (network never forms) — formation collapse and network annihilation are distinguishable in f(τ) and never conflated; A and B groups never merged.
- **Evidence-ledger wording:** Stage 3 = **bias machinery validated at code level and the cosmological-bias annihilation question shown to be lattice-inaccessible at accessible τ (measured null + calibrated response); no cosmological annihilation claim exists, none may be inferred from PC100.** Full report: `reports/PTUM_GATE5_STAGE3_2026-12-18.md`.

### Gate 10: documentation sync (done)

- `FINAL_SUMMARY.md` refreshed from its stale 2026-11-30 state: it now carries the 17 Dec gate matrix, PR #35's CI outcome (8 passed / 4 skipped with reasons), the single-convention numbers above, the evidence-level table, and the revised priorities; the 2026-11-30 referee-session record is preserved as history.
- The Gate 10 rationale in this file no longer claims LaTeX cannot be built (superseded: `latex-build` passed on PR #35). Real remaining Gate 10 blockers are now stated as: four conditional CI jobs (opt-in full scans; archive audit skipped while `PTUM.zip` is untracked — skipped ≠ passed), hash-manifest binding for raw NPZ/MCMC archives, and clean-room reproduction.
- Hash manifest: `reports/SHA256SUMS_2026-12-18.txt` binds the in-tree artifacts (`main.tex`, `requirements-ci.txt`, all tracked `reports/*`, and the new audit module/test/rendered JSON). The **raw NPZ and MCMC chain archives are not in this checkout** (they remain external, alongside the untracked `PTUM.zip`), so their binding stays open exactly as Gate 9 records.
- Evidence-level terminology recorded once in `PTUM_CLAIM_BOUNDARY.md` and required by rule 10 above: 2D vs 3D `C_wall`; controlled minimal-surface vs spontaneous KZ annihilation; Hartree relic estimate vs full PTUM relic; normal-ordering vs full interacting renormalization.
- Signature convention check: `main.tex` (line 217) and the acceptance/claim-boundary/physics-decisions documents all use `(-+++)`; no `(+---)` occurrence remains in the repository's markdown or TeX.



