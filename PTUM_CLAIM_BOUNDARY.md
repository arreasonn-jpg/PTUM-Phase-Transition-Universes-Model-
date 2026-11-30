# PTUM Claim Boundary and Verification Status

**Snapshot:** 2026-11-13  
**Canonical repository:** https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-  
**Scientific correction branch:** `ptum/scientific-consistency-fixes-2026-11-13`

## 1. Safe core claim

PTUM is an effective phenomenological cosmological framework that parametrizes a threshold-triggered discharge and candidate dark-matter, residual dark-energy-like, and proxy-fluid dark-radiation sectors. The current homogeneous numerical model evolves only the `Phi-psi` subsystem. It does not yet establish the microscopic production of all sectors, their energy partition, or the complete post-discharge thermal history.

The proxy-fluid component is currently an effective linear closure with
[
w=1/3,qquad c_s^2=1/3,qquad sigma=0.
]
This closure gives a different CMB response from free-streaming radiation, but it remains phenomenological. The current waterfall benchmark has not demonstrated a stable quartic oscillatory regime or derived the closure from microscopic field dynamics.

## 2. Observational status

The manuscript reports the benchmark values
[
Deltachi^2equivchi^2_{
m PTUM}-chi^2_{Lambda{
m CDM}}=+0.26,
qquad
Delta{
m AIC}=+2.26,
]
and
[
Delta N_{
m fluid}<0.31quad (95% 	ext{ credibility}).
]
These are **author-reported, not independently reproduced**. The exact CLASS patch, production Cobaya configuration, likelihood settings, and MCMC chains are not yet available as a fully inspectable, reproducible public pipeline. Under the stated sign convention, the positive differences weakly favor the simpler (Lambda)CDM benchmark, not PTUM.

The observational constraint applies to the phenomenological proxy-fluid perturbation model. It must not be presented as a measurement of a microscopically calculated PTUM discharge abundance.

## 3. Scalar action, threshold, and sign conventions

The manuscript uses metric signature ((-+++)), canonical scalar kinetic terms, and the waterfall mass
[
m_{
m eff}^2(Phi)
=m_psi^2left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right),
qquad
\Phi_c=\frac{E_{\rm th}}{\sqrt\alpha}.
]
Thus the proxy is stable for (|\Phi|>\Phi_c) and tachyonic for (|\Phi|<\Phi_c). The interaction potential in the scalar action is
[
U_{\Phi\psi}=+\frac12\frac{\alpha m_\psi^2}{E_{\rm th}^2}\Phi^2\psi^2.
]
The fuel equation, Hilbert-sector split, and signed transfer rates are written for this convention. For the stated split, (Q_\psi^0<0) when (\Phi>0) and (\dot\Phi<0); this signed source must not be described as positive energy injection into the proxy sector.

For (\lambda_\Phi=0.02), the exact canonical inflation endpoint is defined by (\epsilon_H=1):
[
\Phi_{\rm end}^{(H)}/M_{\rm Pl}\simeq0.98622808.
]
The older potential slow-roll proxy (\epsilon_V=1) gives approximately (1.387175M_{\rm Pl}) and is not the exact endpoint. Threshold-matched scans use the exact Hubble-flow endpoint. At that endpoint,
[
V_{\rm end}/V_0\simeq0.01926493,quad
K_{\rm end}/V_0\simeq0.00963246,quad
\rho_{\rm end}/V_0\simeq0.02889739.
]
The exact endpoint damping estimate is (3H_c/(2\mu)\simeq4.29); the potential-only estimate is approximately (3.50). Both indicate an overdamped threshold-matched benchmark. The plateau estimate is approximately (3H_*/(2\mu)\simeq25).

## 4. Homogeneous numerical status

The revised scan uses two scenarios:
- high-scale threshold-matched benchmark, (V_0=10^{64}\,\mathrm{GeV}^4);
- low-scale underdamped control, (V_0=10^{56}\,\mathrm{GeV}^4).

Each scenario has a (5\times5\times2) initial-condition grid, giving 50 trajectories per scenario and 100 total. Each trajectory uses 4001 output samples over (20\mu^{-1}). Fuel velocities at each post-threshold offset are taken from the integrated single-field FRW trajectory rather than from the potential slow-roll formula evaluated after the endpoint.

This remains a homogeneous **post-threshold sensitivity scan**. It does not evolve the coupled threshold crossing, quantum vacuum seeds, inhomogeneous tachyonic growth, rescattering, or backreaction. Exactly zero classical (\psi) initial data remain invariant under the deterministic homogeneous equations; they are not quantum-vacuum seeds.

The latest observed scan attempt was cancelled when a newer commit superseded its workflow run. No complete 100-row artifact has been validated. No regime conclusion from the revised 100-point scan is currently claimed.

## 5. Energy-momentum tensors and Standard Model EFT

The manuscript specifies a minimally coupled classical tree-level action for Einstein gravity, the four real PTUM singlets, the complex Higgs doublet, three chiral SM generations, and the (SU(3)_c\times SU(2)_L\times U(1)_Y) gauge fields. The ordinary SM Yukawa matrices are separated from the gauge-invariant dimension-five PTUM operators (\psi\mathcal O_{\rm SM}/\Lambda).

The sector assignment is explicit. The displayed on-shell symmetric chiral-fermion tensor includes the ordinary SM Yukawa equations of motion, so the ordinary Yukawa potential is not added a second time as a separate metric term. The distinct PTUM operator (U_Y), which is outside (S_{\rm SM}^{(0)}), is assigned once through
[
T_{\rm SM}^{\mu\nu}=T_{{\rm SM},0}^{\mu\nu}-g^{\mu\nu}U_Y.
]
Gauge-representation, hypercharge, non-Abelian singlet, and canonical-dimension checks are implemented in `ptum_covariant_action.py`.

This closes the **classical tree-level action specification** only. Independent vierbein variation, numerical divergence checks with all SM/Higgs/fermion fields active, quantum corrections, EFT/UV matching, and thermal evolution remain incomplete. The current numerical background does not evolve the SM fields.

## 6. Resonance and dark-matter abundance

The repository contains:
- a frozen-background Mathieu monodromy/Floquet solver;
- a linear expanding-background (\chi_k) integrator on supplied (a(t),H(t),\Phi_{\rm res}(t)) histories;
- an adiabatic-vacuum initialization check, (H=\dot a/a) consistency check, and Wronskian monitor;
- a finite-band trapezoidal momentum integral over an explicitly supplied (k)-grid.

The mode integrator can pass through intermediate intervals with negative canonical frequency squared, but requires a real adiabatic initial state and assigns an instantaneous particle number only when the final canonical frequency is positive. The finite-band integral does not extrapolate unresolved infrared or ultraviolet tails.

These tools are **linear calculations on externally supplied backgrounds**, not a self-consistent PTUM production simulation. There is no converged momentum-range/grid result, no self-consistent (\Phi_{\rm res}) history, no backreaction or rescattering, no nonlinear fragmentation, and no entropy-dilution calculation. No numerical (\Omega_\chi h^2) or relic abundance is claimed. The overdamped threshold-matched benchmark does not currently establish the coherent oscillatory history assumed by the simple Floquet treatment.

## 7. Proxy-fluid and defect boundaries

The real (\psi) waterfall potential has two degenerate tachyonic minima,
[
\psi_{\min}=\pm\sqrt{-m_{\rm eff}^2/\lambda_\psi}.
]
A spatially inhomogeneous transition can therefore produce (Z_2) domain walls. The model does not derive cosmic strings from this real-scalar truncation. The odd dimension-five fermion-Higgs operator may explicitly break (Z_2), but the induced vacuum bias and wall lifetime depend on Wilson coefficients and any additional discrete charge assignments; neither has been calculated. No defect-free claim is made.

Likewise, (w=1/3,c_s^2=1/3,\sigma=0) is not a demonstrated microscopic attractor. It remains a conditional phenomenological closure until field-level perturbations, sound speed, anisotropic stress, and stability are derived and converged.

## 8. Reproducibility and current CI boundary

The latest branch contains **51 regression tests**, including scalar/action checks, FRW diagnostics, frozen Floquet tests, expanding-mode vacuum and Wronskian checks, FRW history consistency, intermediate tachyonic evolution, and finite-band momentum-grid validation.

The latest previously completed workflow run (43400134268) passed its 43-test Python regression step but failed the LaTeX job because `mathrsfs` was not loaded for `\mathscr D_\mu`. The package was added, the on-shell SM tensor double-counting issue was corrected, and further mode tests were added. A new workflow run (43405427845) has been triggered for the latest branch; at the time of this snapshot it is pending, so the 51-test suite, 100-trajectory scan, and corrected LaTeX build are **not yet claimed as passing**.

The tracked `main.pdf` is an older library artifact and is not the current compiled manuscript. Fresh PDF and scan outputs must come from the CI artifacts. Generated LaTeX auxiliary files and stale scan summaries are excluded from the correction branch.

The historical repository URL `https://github.com/ErdemEsa/ptum-cosmology.git` returned HTTP 404 during the 2026-11-13 API review. The current repository does not expose the CLASS patch as an individually reviewable tracked source file, and the archive contents have not been verified. Public availability and apply-check success for that patch are therefore **UNVERIFIED**. See `PTUM_REPRODUCIBILITY_NOTES.md`.

## 9. Historical results that must not be reused

The earlier 36-point scan used the superseded activation-mass sign and the older (\epsilon_V=1) threshold estimate. Its classifications are historical only and do not validate the current waterfall convention. Likewise, the older (1.387175M_{\rm Pl}) threshold, the former 18-point scan description, and the previous universal Floquet/relic estimates are superseded.

## 10. Claims intentionally not made

PTUM is not claimed to be:
- a UV-complete or quantum-renormalized theory;
- a first-principles derivation of the pre-discharge background or a solution to the cosmological-constant problem;
- a completed coupled inflation-to-waterfall calculation with quantum seeds and backreaction;
- a microscopic derivation of the proxy-fluid closure;
- a converged parametric-resonance relic-abundance calculation;
- a fully evolved SM reheating and entropy history;
- an independently reproduced CLASS/Cobaya observational pipeline;
- a defect-free real-scalar waterfall model.

## 11. 10/10 acceptance rule

The ten evidence gates and their statuses are maintained in
`PTUM_10_OF_10_ACCEPTANCE.md`. PTUM is not 10/10 until all gates are met,
the latest full CI and LaTeX build pass, the complete 100-trajectory scan
is inspected and converged, and every quantitative scientific claim is
reproducible from a clean checkout.


## 2026-11-14 final particle-basis boundary

An instantaneous mode occupation is now accepted only when the final
canonical frequency is positive, the final first-order WKB measure
$|\\dot\\Omega_k/\\Omega_k^2|$ is at most 0.1 by default, and the
canonical Wronskian passes its declared tolerance. A positive final
frequency is not sufficient when the background remains rapidly
time-dependent. If the final WKB test or Wronskian test fails, the
occupation is withheld as NaN and the finite-band number-density
integral is withheld for the affected spectrum. The threshold is a
numerical reliability choice and must be varied in a convergence study.

This additional guard does not promote the linear mode calculation to
a relic prediction. The calculation still uses a prescribed
single-field background, a finite momentum interval, and no mode
backreaction, rescattering, nonlinear fragmentation, thermalization,
or entropy dilution. The full 100-trajectory homogeneous scan also
remains distinct from a quantum-seeded inhomogeneous waterfall.

The last verified CI checkpoint is workflow 43501562655 on the
previous head: 72 tests passed, the four-trajectory two-scale smoke
scan passed, and the LaTeX build passed with zero overfull-box warnings.
The branch now has 75 tests after the final-WKB correction; those
newest tests and code are pending a fresh CI run. The smoke artifact's
two nonzero-seed trajectories did not establish quartic domination or
a stable radiation-like proxy-fluid phase. No full-scan, relic-density,
or microscopic proxy-fluid claim is added.


## 12. 2026-11-14 verification update

The final-WKB manuscript regression was corrected in commit
`82ab0f26014de58634386efd1d90b635f6ec9e45`: the test now checks the
manuscript's actual statement that both the mode occupation and its
associated finite-band number density are withheld when the final
particle-basis validity conditions fail.

Workflow `43580982470` completed successfully on that commit:
- 75 Python regression tests passed;
- the four-trajectory, two-scale CI smoke scan completed with four
  successful integrations and zero integration failures;
- each energy-scale scenario contained one
  `insufficient_oscillation_data` result and one `non_quartic` result;
- the manuscript compiled and its PDF artifact was uploaded.

The LaTeX build still emits Underfull \\hbox and two float-placement
warnings, although no Overfull \\hbox warning was reported. These are
not treated as a clean-warning build. The four-row smoke scan does not
replace the 100-row high-resolution scan and cannot establish a physical
quartic regime.

The previous workflow `43580694626` failed only at the stale source
assertion (74 passed, 1 failed); the corrected branch head is verified
by `43580982470`. No full 100-trajectory artifact has yet been inspected.
The full scan, independent time-grid and solver-tolerance convergence,
inhomogeneous backreaction, rescattering, defect evolution, and
self-consistent relic/entropy calculation remain open. The project is
not 10/10.


### 2026-11-14 latest-head checkpoint

The latest PR head at this checkpoint is
`d4f5f8b37a526c6fba35d19cb9c0396710da2e1a`. Workflow
`43582227619` passed 75 Python regression tests, all four CI smoke
integrations, and the LaTeX build. The high- and low-scale smoke
scenarios each contained one `insufficient_oscillation_data` and one
`non_quartic` result; no quartic-dominated radiation-like phase was
established.

The LaTeX build is successful but not warning-free: the log contains
numerous Underfull \\hbox messages and two distinct float-placement
warnings; no Overfull \\hbox or LaTeX error was reported.

An isolated scan branch
`ptum/full-scan-2026-11-14-r2` was created from the latest PR head
and received manifest commit
`c101aaed58e44c9f0159ebb806a84d670cd892e2`. No completed 100-row
artifact has yet been inspected or validated. The full scan remains
a homogeneous post-threshold sensitivity study, not a quantum-seeded
inhomogeneous waterfall or a relic calculation.


## 2026-11-14 tilted-domain-wall diagnostic boundary

The analytic defect module now returns the dimensionful locations of the
true and false stationary minima for a tilted quartic potential. These
are algebraic stationary points of a frozen-background potential; they
are not a prediction of the bias. At or above the spinodal source the
metastable minimum no longer exists and both minimum-location fields are
reported as unavailable.

The bias source
\[
\epsilon_{\rm bias}=|C|\,|\langle\mathcal O_{\rm SM}\rangle|/\Lambda
\]
still depends on a renormalized operator expectation value, Wilson
coefficient, cutoff, and thermal history that have not been calculated
for PTUM. The kink tension and annihilation/domination estimates remain
conditional order-of-magnitude diagnostics. No defect formation
probability, network scaling solution, annihilation history, or
BBN-safe realization is claimed.


## 2026-11-14 conditional thermal fermion bias

A zero-temperature-subtracted ideal-gas expression is now implemented
for the finite-temperature scalar condensate of a free equilibrium
Dirac species in the broken electroweak phase. With fixed mass and the diagonal real mass-basis coupling
$m_f(\psi)=m_f+\operatorname{Re}[(C_f)_{ii}]v_H\psi/(\sqrt2\Lambda)$,
where $v_H$ is the fixed broken-phase Higgs expectation value and
$i$ labels a diagonal fermion mass eigenstate, it gives the conditional
thermal linear coefficient in the convention
$V_{\rm bias}=-\epsilon_{\rm bias}\psi$.

This estimate is not the PTUM bias prediction. It assumes a fixed
broken-phase Higgs expectation value, equilibrium free fermions and
zero chemical potential, and omits gauge/QCD corrections, thermal
masses, the electroweak crossover, non-equilibrium reheating, and
the renormalized vacuum condensate. The Wilson matrices, cutoff,
thermal history and operator renormalization remain unspecified.
No defect-wall annihilation time or BBN-safe network is claimed.



## 2026-11-15 verification and bounded-scan update

The latest verified PR workflow at this snapshot is
`43701174233` on source commit
`5379ec8a2e85e875c9819121b0409ea454cf99e9`: 93 Python tests passed,
all four two-scale smoke integrations succeeded, and the 42-page
manuscript PDF compiled. The smoke rows still classify as one
`insufficient_oscillation_data` and one `non_quartic` per energy
scenario; they do not demonstrate a quartic proxy-fluid regime.

The final LaTeX log audit found no Overfull `\\hbox` and no float
placement warnings after the thermal-condensate integral was split
across lines and two tables were changed from `[h]` to `[htbp]`.
Underfull `\\hbox` warnings remain. Initial-pass citation warnings
are resolved by later `latexmk` passes; no unresolved references
remain in the final pass.

A prior 100-point run (`43582371029`, old source
`d4f5f8b37a526c6fba35d19cb9c0396710da2e1a`) was cancelled by a
hosted-runner shutdown after 20/100 trajectories. The scan artifact
was not uploaded, so those rows are not a validated result and no
physical classification is inferred.

The current scan implementation adds a deterministic 100000-RHS-call
budget per DOP853 trajectory (configurable by CLI/API), records solver
statistics and budget exhaustion in strict JSON, and fails closed on
budget exhaustion. This is a resource guard only; it does not alter
the ODE tolerances or establish convergence. The new 100-trajectory
run is workflow `43701420639` on source commit
`af9724092c94d8469fcf23a87f29438b2cf8c58a`; it was in progress
at this update. Until its complete artifact is inspected, the full
scan remains unverified.

The safe scientific claim is unchanged: the repository has a
homogeneous two-field post-threshold solver, linear mode tools on
prescribed backgrounds, and analytic defect diagnostics. It does
not yet contain a converged quantum-seeded inhomogeneous waterfall,
nonlinear backreaction/rescattering, a relic-abundance calculation,
a microscopic proxy-fluid realization, or an independently rerun
CLASS/Cobaya pipeline. PTUM is not 10/10.


## 2026-11-15 full-scan and current verification boundary

A 100-row artifact from workflow 43701420639 is available, but it is
not a validated result for the current implementation. The job used
DOP853 with a 100000-call budget on source af9724092c94d8469fcf23a87f29438b2cf8c58a:
97/100 rows integrated successfully and three failed. No successful
row passed the joint quartic classifier. The JSON is strict and
inspectable, but the source comparison to ca053f58e3713b274e22f0d69bd5ca89863dab26
shows 21 intervening commits, including changes to the scan and
simulation modules and workflow. The old classifications are retained
only as a historical diagnostic and are not evidence for the current
code.

On the current PR source, workflow 43703509401 passed 98 Python tests,
all four smoke integrations, and the 42-page LaTeX build. The smoke
results remain one insufficient_oscillation_data and one non_quartic
row in each energy-scale scenario. They do not establish a quartic
proxy-fluid phase. The final LaTeX build has no Overfull hbox or
float-placement warnings, but Underfull hbox warnings remain.

A new current-source 100-trajectory Radau run is queued as workflow
43703837000, with rtol=1e-9, atol=1e-12 and a 1000000-RHS per-row
engineering guard. Until its complete artifact is inspected and all
integrations pass, no 100-row physical classification is claimed.
The simulation remains homogeneous and post-threshold; it does not
include quantum-seeded inhomogeneous modes, nonlinear backreaction,
rescattering, or a relic abundance. No acceptance gate is promoted
by the earlier DOP853 artifact or the passing smoke scan.


## 2026-11-15 distinction between public background scan and reported mode integration

The public module ptum_inflation_background.py reproduces the
scalar-dominated flat-FRW background and first-order Hubble-flow
observables for the eight-point lambda_phi scan. The manuscript table
is generated by this module; CI checks all eight scan rows, the
60-e-fold termination, and key reference observables. The table is
therefore a reproducible background calculation, not an
author-reported-only result.

A separate 200-mode Mukhanov-Sasaki calculation over
10^-4 <= k <= 1 Mpc^-1 is described in the manuscript, but its
mode-integration code, raw spectra and numerical outputs are not
included. The public background module does not integrate mode
functions. The earlier phrase claiming that the mode calculation was
numerically verified with the public script was inaccurate and has
been removed. The mode-spectrum agreement remains AUTHOR-REPORTED
and is not independently reproduced. This does not change Gate 9:
the CLASS/Cobaya likelihood pipeline, data and chains remain
unverified.

## 2026-11-15 Radau scan evidence boundary

The 100-row Radau artifact from workflow 43703987436 is a strict-JSON
diagnostic for the current scan code (the four commits from its source
to the current pre-fix PR head changed only acceptance/claim/correction
documentation and main.tex, not the scan modules or workflow). Its ZIP
SHA-256 is
464c73c9907115ce6bc57ec53722fcc4ede4d8f17d0e66db856fcef00f8876a2;
the extracted JSON SHA-256 is
b348651738c1a5d35d15432ef2f1d8873ddfa9ea827238f84c1772b6ac1593e3.

The scan completed 98/100 integrations. The high-scale benchmark had
47 non_quartic, two insufficient_oscillation_data and one RHS-budget
failure; the low-scale control had 42 non_quartic, seven
insufficient_oscillation_data and one RHS-budget failure. Both failed
rows share psi_init=4.460941604639096e12,
psi_dot_init=0 and phi_offset=2.4014653823994024e16, and each reached
1,000,001 attempted Radau RHS evaluations against the 1,000,000 guard.
No successful row passed the joint quartic classifier. This does not
prove that no quartic regime exists elsewhere; it shows only that the
declared finite homogeneous post-threshold grid did not establish one.

The high-scale median finite-difference continuity residual normalized
by H rho is about 3.72e-2, compared with about 4.03e-6 for the
low-scale control. The high-scale maximum chain-rule relative residual
is about 1.68e-10. These values require output-grid and solver-tolerance
convergence before the scan can be described as numerically converged.
The 100-row run is therefore a diagnostic artifact, not an accepted
physical result or a relic calculation.

The 200-mode Mukhanov-Sasaki spectrum remains AUTHOR-REPORTED because
the mode solver and raw spectra are absent. The public inflation
background module does not integrate those modes. The manuscript now
states this boundary explicitly.

The latest observed PR workflow 43704489063 passed 98 Python tests
and the four-row smoke scan but failed the LaTeX build because of an
unclosed itemize environment in the Mukhanov-Sasaki subsection. The
source correction and two regression guards are committed; the fresh
workflow is pending. No new physical acceptance claim follows from
these software changes.

The follow-up workflow 43705365503 verifies the corrected manuscript
build: 42-page PDF, zero Overfull hbox warnings, zero float-placement
warnings and no unresolved citations/references on the final LaTeX pass.
It still reports 138 Underfull hbox messages. The Python job reported
99 passed and one failed among 100 tests; the sole failure was a
whitespace-sensitive assertion spanning a LaTeX source line break.
Commit a5f86d7c8ca746e6948cfa5c391d11a63985ab87 normalizes whitespace
before checking the author-reported claim. A fresh full test run is
pending; no passing status is inferred from the test-only correction.

Fresh workflow 43705535067 on PR head 49933f4f1593327845944266e3412e67a3b545f3
passes all 100 Python tests and all four smoke integrations. The 42-page
LaTeX PDF builds; the final pass has no unresolved citations/references,
Overfull hbox, float-placement warning or Improper prevdepth error.
There are 138 Underfull hbox messages across the build log. The full
Radau scan remains 98/100 with two budget-exhausted rows and no
joint-quartic classifications among the 98 successful rows. The passing
smoke scan and 100-test suite do not change the physical claim boundary.

The manuscript now includes the current Radau scan outcome rather than
leaving the 100-row scan pending: 98/100 integrations succeeded, two
failed at the RHS budget, and none of the 98 successful rows passed
the joint quartic classifier. The high-scale maximum Q is about 1.002.
Some low-scale large-classical-seed rows have Q up to 11.12, w about
0.363 and virial ratio about 0.890, but only two late half-cycles occur
in the final 20 percent; the adiabaticity diagnostic is therefore
unavailable. This is a transient quartic-like average, not a sustained
quartic-fluid result. The isolated BDF cross-check (PR #5) is complete:
it matches the two Radau budget failures and all 98 successful-row
regime labels, but does not establish time-grid or tolerance convergence.

The isolated BDF rerun (workflow 43705977596, execution PR #5) also
completed 98/100 trajectories and failed on the same two RHS-budget
rows as Radau. All 98 shared successful rows have identical regime
labels. The maximum relative final-state differences are below
2.4e-3 (the largest is psi_dot); Q, w and virial classifier metrics
agree to at least about 4e-5 relative. This supports cross-method
stability of the 98 successful classifications but does not establish
time-grid or tolerance convergence. The BDF artifact is strict JSON
with 100 rows and no non-finite numeric values.

The first DOP853 execution PR #6 was based on a stale source commit
and its full scan failed, so it is not a valid same-source comparison.
A replacement isolated execution PR #7 was created directly from PR #2
source commit bebd0bd1e5f75e31d3d0ba8dfe84a9b53293bea0. Workflow
43753469944 completed the 100-row DOP853 profile at rtol=1e-9,
atol=1e-12 and a 1,000,000-RHS per-row guard. All 100 integrations
succeeded and no row passed the joint quartic classifier. The two
rows that exhausted the same RHS guard under Radau and BDF completed
under DOP853, but have no successful implicit-solver counterpart.
On the 98 rows common to all three successful sets, all regime labels
are identical and DOP853/Radau final-state and classifier diagnostics
agree closely. This is cross-method agreement, not tolerance or
output-grid convergence. The scan remains homogeneous and
post-threshold, not an inhomogeneous waterfall or relic calculation.


## Targeted numerical convergence boundary (2026-11-15)

A 36-run DOP853 convergence workflow tested four selected trajectories:
the two rows that exhausted Radau/BDF RHS budgets and two high-Q
controls. All runs succeeded. Across tolerance changes, maximum
final-state relative difference was 4.75e-7 and maximum relative
difference in Q/w/virial diagnostics was 3.48e-7. Across 128,001 ->
256,001 output samples, all four regime labels, quartic flags and
late-half-cycle counts were unchanged. Maximum absolute diagnostic
changes were 7.57e-4 (Q_final), 2.57e-4 (w_final), 2.25e-4
(virial_final) and 6.05e-4 (finite-difference continuity diagnostic).
All four probes pass the explicitly encoded targeted limits.

This does not establish convergence of all 100 scan trajectories.
The two DOP853-only rows still lack successful Radau/BDF counterparts,
although their DOP853 self-convergence is included in the targeted
study. The high-scale finite-difference continuity diagnostic remains
at percent-level magnitude; the small chain-rule continuity residual
is a separate diagnostic and must not be conflated with it. No claim
of a fully converged full-grid numerical study is made.

## Correction note (2026-11-30): solver-scan 98/100 statements

The 98/100 Radau/BDF statements above describe the scans of the source
trees of that time. Reruns on one machine (SciPy 1.17.1, Python 3.12):
at commit 4227a3e (before the dimensionless-variable commits) Radau and
BDF both give 98/100, with rows 20 and 70 (zero-based) exhausting the
1,000,000-RHS guard; at bebd0bd (Radau) and at the current source (DOP853,
Radau, BDF) every scan completes 100/100 with no guard exhaustion and
the three solvers give identical labels on all 100 rows (89 non_quartic,
6 insufficient_oscillation_data, 5 quartic). Comparing the 4227a3e Radau
rerun with the current Radau changes 7 labels (5 insufficient -> quartic,
2 non_quartic -> insufficient); classifier and source changes are not
separated. The commit responsible for removing the failures was not
isolated. Row-wise CI numbers in the records above are not re-derived.
\n
## Author-reported map (2026-11-30)

Classification of the `author-reported` labels in `main.tex` by the evidence they depend on.
Method: from the labels and surrounding text; no cluster below was reproduced except where stated.
Line numbers are deliberately not used (they shifted twice in this session); regenerate with
`grep -n -i "author-reported\|author reported" main.tex`.

| # | Evidence source | Sections / claims (by name) | Missing from the repository | Status |
|---|---|---|---|---|
| 1 | Modified CLASS outputs | CMB residuals and lensing-potential figures, fluid vs free-streaming spectra and values, CLASS implementation details and Validation (appendix), exact LCDM recovery at Delta N_fluid = 0 (Discussion) | The CLASS output files and figures; the patch itself is in class_patch/ (local commit b3f1c91, push pending licence check) | PARTIAL: patch applies to clean v3.2.0, builds, and the author's 2026-05-02 binary gives identical TT/EE (0.0) at DeltaN=0, 0.1, 0.31; DeltaN=0 recovery of TT, EE, P(k) at printed precision; appendix claim 'Friedmann sum < 1e-12' NOT reproduced (H(1)/H0-1 = Omega0_pfd/2 = 1.9e-6 at DeltaN=0.31); figures and table values not regenerated; physics not validated |
| 2 | MCMC chains | posterior constraints Delta N_fluid < 0.38 / 0.31, dataset-split, binned maximum-posterior diagnostic, convergence diagnostics, isocurvature likelihood, H0 = 68.64, SH0ES 4.7 -> ~3.5 sigma, Delta chi2 = +0.26 and Delta AIC = 2.26 | Cobaya YAMLs and chains exist only on the author's machine, not distributed | PARTIAL: means and limits recomputed from the stored chains (not an independent resampling); length, ESS, R-1, prior-robustness and correlation statements replaced or withdrawn; Planck+BAO (0.38) not converged; chi2 difference is a sampled-minimum difference |
| 3 | PolyChord | Bayesian evidence Z | Nested-sampling chains and configuration | Tier 4: no PolyChord configuration or output found in 249 yaml/py/sh/md/log/txt files on the author's machine; in addition the paper's Uniform[0,3] prior statement is contradicted by the stored MCMC YAMLs ([0,0.5]) |
| 4 | Transition / lattice code | detailed isocurvature and transfer-function subsection | lattice code, modified CLASS | Tier 4 |
| 5 | Fisher forecasts | sigma(Delta N_fluid) 0.027 (S4) and 0.012 (HD), phase-shift S/N, sigma(r), S4/HD 3-sigma thresholds (Discussion) | Fisher code, fiducials, derivatives, covariances, foreground and delensing model | Tier 4 |
| 6 | Analytic scan (kappa, lambda_res) | 89.6% / 95.1% shares (Dark-energy sector, Discussion, Conclusion) | the authors' scan script | PARTIAL: `ptum_de_scan_reconstruction.py` gives 89.8% / 95.3% under assumptions read from the figure (window, 1+w estimate, axes); sensitive to the window edge and parameter box; figure depth not reproduced; consistent with measuring the potential maximum, not a trajectory |
| 7 | Mukhanov-Sasaki 200-mode spectrum | primordial spectrum | the authors' solver, raw spectra | PARTIAL: `ptum_ms_modes.py` is a re-implementation, not the authors' solver |
| 8 | Algebra with author input | gamma(0) = 0.721813 from c = 0.3854 | provenance of c | arithmetic only |
| 9 | Phase-shift table (Table 3) | Delta N 0.05/0.1/0.2/0.31 -> 0.23/0.45/0.89/1.40 deg | The derivation and the phase definition | NOT REPRODUCED with the patch and a peak-position definition (0.06-0.27 deg at DeltaN=0.1 and 0.18-0.89 deg at 0.31 vs table 0.45 and 1.40); definition in the text unspecified; S/N not recomputed (no Fisher code); S/N is linear in DeltaN (S4 about 15*DeltaN, HD about 30*DeltaN) |

Not mapped (general statements): abstract, introduction status sentence, closing summary sentences.
Clusters 1-5 need external code (CLASS, Cobaya, PolyChord, lattice, Fisher) and cannot be opened without it.
Clusters 1-5 and the Table 3 row were classified from labels and snippets, not from reproduction.

Update (2026-12-01): rows 1, 2, 3 and 9 were updated after the
local checks listed in VERIFIED_CLAIMS.md, block X6. The
sentence above that clusters 1-5 cannot be opened without
external code no longer holds for clusters 1 and 2: the patch
and the chains were found on the author's machine. The
S/N values 2.8/5.2 (text) and 1.5/3.0 (table) at DeltaN=0.1
remain unreconciled.
