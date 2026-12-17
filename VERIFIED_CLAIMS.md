# PTUM Verified Claims Registry

This document tracks every quantitative claim from the PTUM manuscript that
has been independently verified by a standalone reimplementation and/or
matched against the production code. Each entry records:

- **Claim ID**: unique identifier
- **Location**: section / equation / table in `main.tex`
- **Method**: how it was verified
- **Status**: VERIFIED / CLARIFIED / CORRECTED / PENDING

---

## Tier 1: Numeric claims fully verified

### V1. `tab:exactscan` (main.tex Section 3.3)
**Status: VERIFIED** (triple-redundant)
- Production code: `ptum_inflation_background.py::compute_observables`
- Independent code: `verify_tab_exactscan.py`
- Colab cross-check: DOP853 + bracketed brentq (separate environment)
- Result: 8/8 rows match to `max rel = 1.42e-09`
- Commit: `1c3b32d`

### V2. Section 3.4 identities
**Status: VERIFIED**
- Production keys match paper text exactly:
  - `x_end_slow_roll` = 1.3871750383 (paper: 1.387175)
  - `x_end_hubble_flow` = 0.9862280831 (paper: 0.986228)
  - `epsilon_V_at_hubble_end` = 2.0165698791 (paper: 2.01657)
  - `V_end_over_V0` = 0.0192649296 (paper: 0.01926493)
  - `kinetic_end_over_V0` = 0.0096324648 (paper: 0.00963246)
  - `rho_end_over_V0` = 0.0288973944 (paper: 0.02889739)
  - `old_potential_end_threshold_lead_efolds` = 0.3185198402 (paper: 0.31852)
  - `epsilon_2_star` = 0.0391699924 (paper: 0.03917)

### V3. Section 2.6 domain-wall tension
**Status: VERIFIED** (Colab, independent BVP)
- Formula: sigma_wall = 2*sqrt(2)/3 * mu^3 / lambda
- Numerical BVP energy: 0.9428115611 (2*sqrt(2)/3 = 0.9428090416)
- rel diff: 2.67e-06
- kink profile: max|psi_BVP - tanh(z/sqrt(2))| = 1.44e-06

### V4. Section 2.4 18-point scan
**Status: VERIFIED** (SHA-256 byte-for-byte)
- Reference: SHA = 5738649b6e6322396e36ca60dbf6aef8eacc80a19205ee64123213eac6bf7187
- Reproduced: identical SHA on Colab DOP853

### V5. Section 4.2 gamma(z) analytic form
**Status: PARTIALLY VERIFIED / INPUT PROVENANCE PENDING**
- The identity
  \(\gamma_{\Lambda\mathrm{CDM}}(z)
  = [1+c(1+z)^3]^{-1}\)
  follows algebraically for pressureless, uncoupled dark matter and
  constant-density dark energy.
- For the author-reported input `c = 0.3854`, direct arithmetic gives
  `gamma(0) = 0.721813`.
- The provenance of `c = 0.3854` has not been independently reproduced
  from inspectable CLASS/Cobaya chains or configuration files.
- The `f_DE(z)` expression applies to uncoupled dynamical dark energy
  only. It is not the interacting PTUM solution.
- The interacting PTUM fraction requires a jointly integrated
  dark-matter/dark-energy background with the specified transfer terms.
- The former CLASS residual claim is not independently reproducible
  from the currently available repository evidence and is not retained
  as a verified numerical result.
- Action: the manuscript now distinguishes the exact LambdaCDM
  identity, the uncoupled dynamical-DE case, and the interacting PTUM
  background system.

### V6. Section 3.5 Mukhanov-Sasaki 200-mode
**Status: PARTIAL RE-IMPLEMENTATION. The authors' script was not recovered; this is not "VERIFIED".**
- The earlier entry "VERIFIED (Colab, independent DOP853)" had no script or output in the repository and is withdrawn.
- `ptum_ms_modes.py` (commit 21881d2) is a new re-implementation: curvature mode equation in e-fold time, 200 log-spaced modes, 1e-4 <= k <= 1 Mpc^-1, WKB start at k/(aH)=500, DOP853.
- ASSUMPTIONS not fixed by the manuscript: A_s = 2.1e-9 (fixes V0), pivot 0.05 Mpc^-1, N_* = 55.
- Results, 8 lambdas (0.02 ... 5), `ptum_ms_modes_results.json`:
  n_s(fit) - n_s(first-order Hubble flow) = +3.48e-4 ... +5.75e-4.
  V0^(1/4) = 1.27e16 GeV (lambda=0.02), 5.84e15 (0.2), 2.16e15 (5). This follows from the assumed A_s; it is not an independent amplitude check.
- Sensitivity (lambda=0.05): N_*=50/55/60 gives 6.0/5.1/4.4e-4; shortening the k window gives 5.0-5.9e-4; pivot 0.002/0.01 gives 5.11/4.76e-4; Q0 500 vs 1000 gives no change.
  So "agrees with +3.5e-4..+5.7e-4" holds only at the order-of-magnitude level.
- Quadratic-fit residual of ln P: 1.5-1.7e-4 over the full window, scaling roughly as window length cubed (2.0e-5 over 4.6 e-folds).
  The old target "<5.2e-5 (paper <1e-4)" is NOT reproduced; the manuscript does not define the quantity behind "no reported features above 1e-4", so it is not comparable.
- Action: main.tex keeps the AUTHOR-REPORTED tag. Do not remove it.

### V7. Mathieu narrow-resonance (q << 1)
**Status: VERIFIED** (Colab, numerical Floquet)
- mu_z/q = 0.484 to 0.500 for q in [0.01, 1.0]
- Paper's "0.2 omega_res was narrow-resonance estimate" retraction:
  q ~ 0.4 confirmed

---

## Tier 2: Claims requiring clarification

### C1. 3H/(2mu) benchmark values (RESOLVED)
**Status: CLARIFIED IN CURRENT main.tex**

The current manuscript now states explicitly (near line 2633):
"The quoted ratios 3.50, 4.29, and the plateau value 25 are evaluated
at the tachyonic reference point Phi/Phi_c ≈ 0.973, giving
mu ≈ 2.32e12 GeV. The code default (Phi/Phi_c = 1.01) gives
mu ≈ 1.42e12 GeV; the plateau value gives mu ≈ 1.0e13 GeV. All three
reference choices yield 3H/(2mu) > 1; the benchmark is robustly
overdamped."

This matches our independent finding: three mu reference points
(2.32e12, 1.42e12, 1.0e13) all give overdamped ratios.

---

## Tier 3: Resolved and corrected claims

### X1. Mathieu q definition (RESOLVED)
**Status: CURRENT main.tex IS CORRECT**

Earlier analysis (based on pre-6525ab4 state) reported q ≡ g_DM A_res^2/omega_res^2
in the paper with factor-2 + sign error. The current main.tex (line ~3963) uses:
  q = -g_DM A_res^2 / (2 omega_res^2)
matching ptum_floquet.py and the physical derivation. This is now consistent.
No action required; the earlier factor-2 finding applies only to an
intermediate paper revision.
### X2. Mathieu broad-resonance formula (RESOLVED)
**Status: CURRENT main.tex IS CORRECT**

Current main.tex explicitly states: "No universal broad-resonance estimate
mu_max ~ q*omega_res/2 is assumed: the exponent and instability bands must
be computed from the monodromy matrix for the actual (A_k, q), then checked
against expansion and backreaction." This matches our numerical finding
(mu_max/(q/2) = 0.10 at q=100 in physical band).

The former closed-form relic abundance estimate is also withdrawn in the
current manuscript ("The former closed-form estimate that directly normalized
Omega_chi h^2 to 0.12 is withdrawn").

### X3. Low-scale quartic classification (paper vs code)

Paper §2.4: "No trajectory passes the joint quartic classifier."
Code (DOP853 full profile, current HEAD): **5 low-scale rows** ARE `quartic_achieved=True`.

Five rows (psi_init=2.23e13 GeV, phi_offset=0.01 Phi_c):
Q=10.6-11.1, w=0.372-0.374, virial=0.906-0.910, n_late=4-5, adiabatic=True.

Classification thresholds in ptum_task1_simulation.py::classify_outcome:
  virial_ratio defined as <K>/(2<V4>) -> quartic = 1.0
  5 rows virial~0.906 (within 10% of 1.0) -> classified quartic

Code is correct; paper's "0 quartic" statement predates current classifier
or refers to a different virial convention. The 5 rows do NOT establish a
sustained attractor but the automated classifier reports them as quartic.

Impact: paper §2.4 should acknowledge the 5 low-scale quartic-flagged rows.

### V8. Waterfall mode integrator: rejection behavior (behavior check, not a physics verification)
**Status: BEHAVIOR CHECK** (the code withholds results in the cases below; no physical result is verified)
`ptum_waterfall_modes.py` at V0=1e64 (H/mu rises from 2.957 to 4.906 over the run; overdamped benchmark):
- k/mu=1: fails with: initial canonical mode frequency is not real and positive
- k/mu=2 and k/mu=5: fail the adiabaticity check, |Omega_dot/Omega^2| = 71.18
Correction: an earlier version said all V0=1e64 modes fail with the frequency error; only k/mu=1 does.
Withdrawn: the earlier V0=1e56, t_end_mu=20 claim (fuel field did not cross Phi_c). Its output was not observed in full. For V0=1e56, H/mu=2.957e-4 and threshold_tau=121.7 was reported in the longer runs, which is consistent with no crossing at t_end_mu=20 but was not checked there.
Scope: shows that the integrator withholds results when its own checks fail. It does not show the checks are sufficient and says nothing about PTUM particle production.


### V9. Waterfall mode occupation numbers at V0=1e56 (behavior check, not a physics verification)
**Status: BEHAVIOR CHECK**
Setup: V0=1e56, t_end_mu=200, threshold_tau=121.7. Background is static psi=0 with no backreaction; only linear modes are evolved.

| k/mu | final canonical_freq^2 | n_k | outcome |
|------|------------------------|-----|---------|
| 1.0 | -2.27 (still tachyonic) | nan | withheld; Wronskian error 3.8e32 |
| 2.0 | +0.40 | 4.11e-4 | reported by the code; adiabaticity and Wronskian values not recorded here |
| 5.0 | +19.1 | -3e-9 | negative, so numerical noise (Wronskian tolerance is 1e-7); consistent with zero, not a production measurement |

Code rule (main.tex near line 747): report n_k only if the final canonical frequency is real and positive, final WKB adiabaticity < 0.1 and Wronskian drift < 1e-7. For k/mu=1 the rule correctly withheld n_k.
Scope: linear modes on a frozen background; says nothing about backreaction or the coupled system.


### X4. SM quantum-number arithmetic and gauge/Higgs Hilbert tensor (partial checks, scope-limited)
**Status: PARTIAL CHECKS** (this is NOT a verification of the covariant action of Sec. 3.5.3)
Measured:
- `ptum_sm_charge_check.py` (standard library only; tested via `tests/test_ptum_sm_charge_check.py`. Note updated 2026-12-16: `.github/workflows/ptum-scientific-tests.yml` now runs `python -m pytest -q tests`, so this test runs in CI; sympy-dependent tests remain skipped when sympy is absent), table of Eq. (sm_representations):
  grav-U(1), U(1)^3, SU(3)^2 U(1), SU(2)^2 U(1) sums are all 0; Witten count 12 (even);
  hypercharge of Qbar H d, Qbar Htilde u, Lbar H e is 0; electric charge of both SU(2) components is 0.
  Negative control: setting Y(u_R)=1/2 is detected (test_checks_detect_a_wrong_hypercharge).
- `ptum_hilbert_tensor_check.py` (sympy 1.14.0, not in requirements-ci.txt; its tests are SKIPPED when sympy is missing, so CI does not run them; run locally only):
  diagonal metric diag(-p0,g1,g2,g3), homogeneous abelian field B_1(t), real scalar h(t);
  T^{ab} = (2/sqrt(-g)) d(sqrt(-g) L)/d g_{ab} compared with the closed gauge+Higgs formula of Eq. (sm_hilbert_tensor): the four diagonal differences are exactly 0.
  Negative control: gauge trace coefficient 1/2 instead of 1/4 gives non-zero differences. There is no separate negative control for the Higgs part.
Checked by hand only (not measured): fermion kinetic term and trace term of T_f, the on-shell reduction K_f = U_SM,Y + U_Y, field-strength signs, Clifford convention, dimension counting of the operators.
(Update: spin-connection sign, non-abelian field strengths and off-diagonal vierbein components are partly covered by X13, for the connection only.) NOT checked: spin-connection sign (omega is not defined in the text), non-abelian terms, off-diagonal components, g'B-H covariant-derivative coupling (h and B are independent in the script), fermion part of the tensor, conservation of the full tensor.
Scope: arithmetic consistency of the quantum numbers and sign/normalization of the diagonal gauge and Higgs stress-energy terms in a minisuperspace. Says nothing about the full action or about reheating rates.

## X5 - Spin-connection sign, H_c/mu arithmetic, slow-roll gap, CI scope (2026-11-30)

- Spin connection (Eq. sm_spinor_derivative): `tests/test_ptum_spin_connection_check.py` (sympy; skipped without sympy, so not run by CI). Convention {gamma^a,gamma^b}=-2 eta^{ab}, eta=diag(-1,1,1,1), omega_{mu ab}=eta_{ac} e^c_nu nabla_mu e_b^nu. Diagonal vierbein diag(A,B,C,D)(t,x) with four arbitrary functions: omega is antisymmetric; sign -1/4 gives 0/16 violations of nabla_mu gamma^nu = 0, sign +1/4 gives 10/16. NOT tested: non-diagonal or rotated vierbeins, the fermion kinetic term, the gauge connection.
- H_c/mu: `tests/test_hc_ratio_arithmetic.py` checks internal arithmetic only: 3.50*sqrt(1.5)=4.287 -> 4.29 and 2*4.29/3=2.86 (manuscript previously said 2.84; corrected in commit 1709935). The quoted 3.50 itself is not recomputed here.
- Slow-roll vs Hubble-flow n_s gap: `tests/test_inflation_slowroll_gap.py` asserts the quoted range 4.9-5.8e-4 and the 1.3-1.5% r difference against `ptum_inflation_scan.json` (8 points; 7118 bytes; SHA-256 aaac8867892182f175b7d295b1290341ff423ed0389efb24bb5e3cbedb212440; force-added because `*.json` is in .gitignore; before it was tracked a clean clone failed this test, and earlier "145-147 passed" counts were working-directory results). A one-off recomputation with `compute_observables` agreed with the JSON (max relative difference 0.0).
- CI scope (updated 2026-12-16; supersedes 2026-11-30 note): `.github/workflows/ptum-scientific-tests.yml` now runs `python -m pytest -q tests` plus smoke, audit, lattice, and LaTeX jobs. Tests requiring optional packages not in `requirements-ci.txt` (e.g. `sympy`) are skipped unless those packages are installed.

## X6 - CLASS patch, chain recomputation, Table 3 phase (2026-12-01)

Scope: local reproduction from the author's files (read-only on D:).
No independent resampling; no physics validation of the patch.

- Patch: SHA-256 370310fee44e4f84da2579960f5fa86549345d9fb6351b355aaae0276f6b71de;
  applies to a git archive of tag v3.2.0 (aa92943e); 15/15 compared
  source files identical to the author's build trees.
- Author's 2026-05-02 `class` binary vs my build: TT/EE max relative
  difference 0.0 (printed precision) at DeltaN=0, 0.1, 0.31.
- Patched vs clean v3.2.0 at DeltaN=0: TT, EE (l<=3000) and P(k)
  (z=0, 112 rows) difference 0.0 (printed precision).
- l_max=5000: finite, TT>0, no errors at DeltaN=0, 0.31, 1.0.
  This is run behaviour, not a stability proof.
- Closure of Omega_Lambda in input.c omits Omega0_pfd:
  H(1)/H0-1 = 1.9186e-6 (DeltaN=0.31), 6.189e-6 (DeltaN=1.0),
  equal to Omega0_pfd/2 to three digits.
- Initial-condition variant (pfd added to rho_r): phase change below
  0.01 deg; does not explain the Table 3 gap.
- Phase pfd minus free streaming, peak-position definition: 0.06-0.27
  deg (DeltaN=0.1), 0.18-0.89 deg (0.31); Table 3 (0.45, 1.40) not
  reproduced; definition in the paper unspecified.
- Chains (final runs, 4 chains each): posterior means and 95% limits
  reproduce the paper (DeltaN 95% limit 0.315 pooled, 0.297-0.332 per
  chain); split R-hat-1 <= 0.008 (PTUM), <= 0.011 (LCDM); multivariate
  0.013-0.022 / 0.021-0.035; ESS about 870-1050. Paper's 5e5 samples,
  ESS 12000, R-1<0.01, rho(dN,omega_c)=-0.45 and [0,1], [0,3] prior
  reruns are not supported (found: 0.85, +0.88 for H0 and omega_c).
- Lowest sampled chi2 difference PTUM-LCDM +0.264 (AIC +2.264);
  inside the per-chain spread; no best-fit run.
- Planck+BAO production run (0.38) not converged (sampler R-1
  0.39-0.78).
- Background, patched CLASS, DeltaN=0.31 pfd vs N_ur=3.354 free
  streaming: max |H_pfd/H_fs-1| 1.9e-6 (z<1), 5.9e-7 (1<z<1000),
  2e-13 (1e3<z<1e6), 0 above.
- l_max=5000, DeltaN=0,0.2,...,1.0: no errors, finite, TT>0;
  TT/TT(0) at l>2000: 0.978-1.086 (0.2) up to 0.912-1.423 (1.0).
  Run behaviour only.
- No PolyChord file among 249 yaml/py/sh/md/log/txt files of the
  author's directory (CLASS source trees excluded); only mcmc
  samplers in 26 input.yaml files.
- **Independent sandbox reproduction (2026-12-16, upstream `codeload.github.com/lesgourg/class_public` tag `v3.2.0`):** patch SHA-256 `370310fe...71de`, `git apply --check` OK, 5/5 `patched_files.sha256` OK, clean and patched `class` binaries compiled cleanly. Verified `clean` vs `patched` (`Delta_N_fluid=0`): `max_rel_TT = max_rel_EE = max_rel_Pk = 0.000e+00`; `H_pfd/H_fs - 1` (`DeltaN=0.31` vs `N_ur=3.354`): `1.919e-6` (`z<1`), `5.922e-7` (`1..1e3`), `2.003e-13` (`1e3..1e6`); `l_max=5000` finite with `TT > 0`. Captured in `class_patch/clean_tree_apply_log.txt` and `class_patch/build_and_test_log.txt` (`ptum_gate9_evidence_inventory.py`: `5/9` present, Gate 9 remains `NOT MET` without Cobaya configs, likelihoods, chains, and independent MCMC rerun).

## X7 - Lattice prototype: what the tests measure (2026-12-01)

Code-consistency checks only. This is not a physics verification
and does not check the isocurvature or transfer-function claims.

- 26 of 282 collected tests match "lattice or wall or twofield";
  all pass locally (281 passed, 1 skipped overall). By test name,
  at least five check manuscript wording or a JSON artifact, not
  numerics.
- Homogeneous limit (4^3 grid, V0=1e56, tau in [0, 0.03]):
  run_lattice_waterfall agrees with run_simulation to rtol 5e-8 in
  Phi, Phi_dot, psi, psi_dot and H (asserted; integrators at rtol
  1e-10). The two-field lattice agrees with the one-field lattice
  to rtol 2e-8.
- Independence: both lattice modules import dveff_dphi,
  meff_sq_psi and veff_phi from ptum_task1_simulation, so the
  potential is shared. The lattice rhs is written separately from
  _dimensionless_rhs_with_scales. Only the lattice rhs was read
  (Hubble from the summed energy, Phi force with mean(psi^2), psi
  equation with Laplacian/a^2); the task1 rhs was not read.
- Two-field lattice, 4^3, tau in [0, 0.02]: the test asserts a
  rhs energy-balance residual < 1e-10 and an integrated continuity
  residual < 1e-6. The code itself keeps
  time_integrated_energy_conservation_demonstrated False. The
  measured residual values were not printed.
- Scope flags asserted by the tests: caller-supplied classical
  fields, no vacuum subtraction or renormalization, no metric
  perturbations, volume-averaged FRW source, no continuum limit.
- CI: PR head 57f5b6d had 8 jobs pass and 2 skipped (conditional);
  the base run at ca329a1 succeeded. The archive-inventory job is
  skipped because PTUM.zip is not tracked, so no zip check ran.
  Green CI means the scripts ran and met their own asserts.

## X8 - Fisher forecast of sigma(Delta N): own computation (2026-12-01)

Status: computed here with the patched CLASS (v3.2.0 + class_patch).
This is NOT a reproduction of the paper's 0.027 / 0.012.
The paper does not state noise model (T vs P), foreground,
delensing model, tau prior, Delta N fiducial or the "..." parameters.

My assumptions (my choices, not from the paper):
- fiducial 100 theta_s=1.0411, omega_b=0.02237, omega_cdm=0.12,
  tau=0.0544, n_s=0.9649, ln10^10 A_s=3.044, Delta N=0,
  N_ur=3.044, Y_He=0.2454 fixed, no w_DE;
- spectra TT, TE, EE only; no BB, no lens reconstruction,
  no foreground; l_min=30; f_sky 0.4 (S4), 0.5 (HD);
- S4: the six channels of the paper, l<=5000, lensed;
- HD: one channel (0.5 uK-arcmin, 0.35 arcmin), not four;
- tau prior sigma=0.007; P noise = 2 x T noise in the base row;
- central differences, except Delta N: one-sided because
  Delta N >= 0 (forward 0.05/0.10/0.20, second-order 0.05/0.10).

Results, sigma(Delta N), marginalised, five derivative variants:
- S4 base (l<=5000): 0.0247-0.0260 (paper 0.027).
  P noise = T noise: 0.0238-0.0251; no tau prior: 0.0247-0.0261.
- S4 with l<=3000: 0.0449-0.0462 (factor ~1.8 larger).
- HD lensless l<=20000: 0.0153-0.0160 (same at 12000).
- HD lensed l<=12000: 0.0128-0.0142 (paper 0.012); spread ~10%.
- S4 unmarginalised: 0.0031 (strong degeneracy with the rest).
- Derivative checks: n_s step 0.005 vs 0.01 relative L2
  difference 3e-4 (7.6e-6 for l>1000); Delta N derivative
  f.05 vs f.20 differ by 1.4%.

Not measured / not claimed:
- HD with four channels, lensed l<=20000, foreground, delensing,
  Y_He varied: S4 in X10, HD in X11; fiducial Delta N != 0
  only for S4 (see X9).
- Lensed l_max=20000 does not run on this 4 GB machine:
  buf_dxx request ~5.04 GB (printed size is %d, wrapped mod 2^32);
  l_scalar_max = l_max + delta_l_max (default 500).
- Linearised Delta N=0.1 over sigma is 3.9 (S4); the paper's
  2.8 / 5.2 use an unstated definition. No reconciliation claimed.
- The sigma values are optimistic lower bounds under these
  assumptions; the paper's 95% limit convention is not applied.
Files: fisher_forecast_runs/ (paths hard-coded, not run in CI).

## X9 - Fisher sigma(Delta N): fiducial Delta N = 0.1, S4 (2026-12-01)

Same assumptions as X8, only the fiducial Delta N moved from 0 to 0.1
(other parameters unchanged). S4, l<=5000, lensed, 17 CLASS runs.
Delta N derivative: four variants (central +-0.05, central +-0.1,
forward 0.05, backward 0.05).

sigma(Delta N), marginalised (Delta N = 0.1 fiducial):
- base: 0.0251-0.0258 (Delta N = 0: 0.0247-0.0260)
- P noise = T noise: 0.0243-0.0249 (0: 0.0238-0.0251)
- no tau prior: 0.0251-0.0261 (0: 0.0247-0.0261)
- l<=3000: 0.0453-0.0457 (0: 0.0449-0.0462)
- unmarginalised: 0.0031 (same as at Delta N = 0)

Derivative checks (relative L2, all l / l>1000):
- forward vs backward at 0.1: 1.8% / 1.3%
- central 0.05 vs central 0.1: 0.9% / 0.2%
- derivative at 0.1 vs at 0: 2.9% / 2.0%

Reading: within these assumptions sigma(Delta N) for S4 does not depend
on the fiducial between 0 and 0.1 beyond the ~5% derivative-variant
spread; the pre-set 10% threshold was not reached. Mild nonlinearity
is measurable in the derivative. This is a Gaussian (Fisher)
statement, not a statement about the posterior shape.

Not measured: HD at Delta N = 0.1, four-channel HD, foreground,
delensing, Y_He varied. 0.1/0.0257 = 3.9 is a plain ratio, not the
paper's S/N (definition not stated there); no reconciliation claimed.
Files: fisher_forecast_runs/ (paths hard-coded, not run in CI).

## X10 - Fisher sigma(Delta N): Y_He treatment, S4 (2026-12-01)

Same assumptions as X8 (fiducial Delta N = 0, S4, l<=5000, lensed,
TT/TE/EE, tau prior 0.007), only the helium fraction treatment varies.
Own computation; not a reproduction of the paper (it does not state
how Y_He is treated).

sigma(Delta N), marginalised, forward 0.05 / second-order 0.05 derivative:
- Y_He fixed 0.2454 (X8): 0.0254 / 0.0247
- Y_He free, no prior: 0.1194 / 0.0931
- Y_He free, prior 0.01: 0.0911 / 0.0774
- Y_He free, prior 0.003: 0.0454 / 0.0429
- free Y_He: sigma(Y_He) 0.0071, corr(Y_He, Delta N) = -0.964;
  the two derivative variants differ by up to 25% here (step of the
  Y_He derivative, +-0.005, not tested)
- BBN-consistent (CLASS table sBBN_2017.dat, PArthENoPE v1.2):
  0.0215 / 0.0210, about 15% below the fixed-Y_He value.

BBN-consistent check:
- table Y(Delta N=0) = 0.24537, Y(0.1) = 0.24670 vs CLASS log
  0.2454 and 0.2467 (Delta N enters CLASS BBN through Omega_r);
- table derivatives at omega_b = 0.02237: dY/domega_b = 0.397,
  dY/dDeltaN = 0.01338 (spline) / 0.01334 (secant);
- linear link and direct CLASS runs (YHe = BBN, 5 runs) give the
  same sigma (0.0215 / 0.0210); derivative differences <= 0.6%
  (omega_b link: 0.3% for l>1000); bbn_fid vs fid relative L2 5e-6.
- the BBN link through omega_b alone changes sigma by 0.4%; the
  link through Delta N gives the 15%.

Reading (hypothesis, not tested): Y_He rising with Delta N makes the
damping tail respond to Delta N additionally, which partly lifts the
degeneracy.

Not measured here (HD Y_He: see X11): fiducial Delta N = 0.1
with BBN, four-channel HD, foreground, delensing. The BBN table
assumes a neutron lifetime of 880.2 s and N_eff = 3.046 convention
(CLASS handles the 3.044 offset through Delta N_eff = N_eff,bbn - 3.046).
Files: fisher_forecast_runs/ (paths hard-coded, not run in CI;
the analysis scripts hard-code the linear-link constants).

## X11 - Fisher sigma(Delta N): Y_He treatment, HD single channel (2026-12-01)

Same method as X10 applied to the HD set: lensed l<=12000, ONE channel
(0.5 uK-arcmin, 0.35 arcmin; the paper uses four), f_sky 0.5,
fiducial Delta N = 0, TT/TE/EE, tau prior 0.007, l_min 30.
Own computation; not a reproduction of the paper's 0.012.

sigma(Delta N), forward 0.05 / second-order 0.05 derivative:
- Y_He fixed 0.2454: 0.0135 / 0.0128 (reproduces the earlier HD row)
- Y_He free, no prior: 0.0673 / 0.0462
- Y_He free, prior 0.01: 0.0614 / 0.0440
- Y_He free, prior 0.003: 0.0386 / 0.0324
- free Y_He: sigma(Y_He) 0.0033, corr(Y_He, Delta N) = -0.961;
  the two derivative variants differ by up to 45% here, so only
  intervals are given for the free rows (Y_He derivative step
  +-0.005 not tested)
- BBN-consistent, linear link: 0.0112 / 0.0107
- BBN-consistent, direct CLASS runs (YHe = BBN, 5 runs): 0.0113 / 0.0107
  about 16% below the fixed-Y_He value (S4: 15%).

Checks: linked vs direct Delta N derivative relative L2 0.6% / 0.2%
(all l); bbn_fid vs fid 5.0e-6. These numbers equal the S4 ones to
three digits; probable reason (not tested): the L2 norm uses raw C_l
and is dominated by l ~ 1000-3000, common to both sets.
The linear-link constants come from the BBN table (X10).

Reading: in this single-channel model the paper's 0.012 lies between
the BBN-consistent (0.0107-0.0113) and the fixed-Y_He (0.0128-0.0135)
values. The paper does not state its Y_He treatment, channel set or
delensing; no reproduction or contradiction is claimed.

Not measured: four-channel HD, lensed l<=20000 (memory; 14000: see X12), fiducial
Delta N = 0.1 for HD, foreground, delensing.
Files: fisher_forecast_runs/ (paths hard-coded, not run in CI).

## X12 - Fisher sigma(Delta N): HD single channel, lensed l<=14000 (2026-12-01)

Same setup as the HD row of X8 (one channel 0.5 uK-arcmin / 0.35 arcmin,
f_sky 0.5, Y_He fixed 0.2454, fiducial Delta N = 0, TT/TE/EE, tau prior
0.007, l_min 30), CLASS run with l_max_scalars = 14000 (16 runs, 13-38 s
each, under the 3.4 GB address-space limit; the n_s second-step runs of
the 12000 set were not repeated). Own computation, not a reproduction.

sigma(Delta N) for five derivative variants (f.05 f.10 f.20 q.05 q.10):
- 12000 set, l<=12000: 0.0135 0.0142 0.0141 0.0128 0.0142
- 14000 set, l<=12000: 0.0135 0.0141 0.0141 0.0128 0.0142
- 14000 set, l<=14000: 0.0135 0.0141 0.0141 0.0128 0.0141

Reading: raising l_max from 12000 to 14000 changes sigma by less than 1%
at four digits in this model. The fiducial spectra of the two sets differ
by 2.0e-7 (relative L2, l<=12000) and the q.05 Delta N derivative by
3.7e-5, so delta_l_max does not matter here.

Not measured: lensed l<=20000 (buf_dxx would need ~5 GB, see X8), so no
statement about the paper's setup; Y_He free / BBN-consistent at 14000;
four channels; foreground; delensing. The lensless 12000 -> 20000 result
of X8 is not evidence for the lensed case.
Files: fisher_forecast_runs/ (paths hard-coded, not run in CI).

## X13 - Spin-connection sign, gauge field strengths (2026-12-02)
**Status: PARTIAL CHECKS** (not a verification of the covariant action)
Script ptum_covariant_connection_check.py (numpy only), tests in tests/test_ptum_x13_x14_checks.py (6 tests, run locally; whether CI runs them was not checked).
Measured:
- Clifford {g^a,g^b} = -2 eta^{ab}, Dirac representation, eta = diag(-1,1,1,1): residual 0.
- 20 random NON-diagonal vierbeins at a point (e = 1 + 0.3 N(0,1), first derivatives 0.3 N(0,1), seed 12345). omega_{mu ab} = eta_ac e^c_nu nabla_mu e_b^nu is antisymmetric to 2.6e-13.
- Covariant constancy d_mu g^nu + Gamma^nu_{mu l} g^l + [Omega_mu, g^nu] = 0 with Omega = -1/4 omega g^{ab} (Eq. sm_spinor_derivative): worst residual 1.9e-12 (scale of d g >= 0.51). Negative control Omega = +1/4: smallest worst-case residual 1.6.
- Omega^dagger g0 + g0 Omega = 0 (psibar psi invariance): residual 0.
- Non-abelian: for D = d - i g W^I t^I, [D_mu,D_nu] = -i g F^I t^I with F^I = d_mu W_nu^I - d_nu W_mu^I + g f^{IJK} W_mu^J W_nu^K (sign +). Random W, dW, g = 0.65: SU(2) residual 1.1e-16, SU(3) 3.3e-16. Opposite sign: 0.69 and 1.46.
- Structure constants computed from the generators: SU(2) = Levi-Civita (epsilon^{IJK} of the text); SU(3) f123 = 1, f147 = 0.5, f458 = sqrt(3)/2 (standard values; the text does not define f^{ABC}).
Supersedes, for the connection only, the earlier statement that the spin-connection sign and off-diagonal components were not checked.
NOT checked: the fermion action and its stress tensor, curvature (second derivatives), the g'B-H coupling, representation content beyond the generators, quantum effects.

## X14 - Table 3 versus an asymptotic formula (2026-12-02)
**Status: ARITHMETIC COMPARISON; the origin of Table 3 is a HYPOTHESIS**
Script ptum_table3_asymptotic_check.py. Formula phi = C eps, eps = f dN / (1 + f (3.046 + dN)), f = 7/8 (4/11)^(4/3) = 0.227107, C = 0.191 pi. Source checked on 2026-12-02: Baumann, Green, Meyers and Wallisch, "Phases of New Physics in the CMB", arXiv:1508.06342v3, Eq. (2.67), gives theta approximately 0.191 pi epsilon_X + O(epsilon_X^2). Its Eq. (2.53) defines epsilon_X = rho_X/(rho_gamma + rho_X), the same fractional radiation density used here. This verifies the coefficient and its definition, not the origin of Table 3.
Measured (degrees, table vs formula): dN 0.05: 0.23 vs 0.2292; 0.10: 0.45 vs 0.4554; 0.20: 0.89 vs 0.8989; 0.31: 1.40 vs 1.3736. Max abs difference 0.026 (table has two decimals); ratios table/formula within 2%. All-neutrino limit 14.06.
Variants were explored and A was chosen after seeing the results (post-hoc). B (no dN in denominator): max difference 0.033; C (Neff 3.044): 0.026; D (eps = f dN, no normalisation): 0.39/0.78/1.56/2.42 vs table, ratio 0.57-0.59, does not match.
Not shown: how Table 3 was produced. The paper's table is fluid minus free-streaming; this equals the free-streaming shift only if the fluid has none (not checked). X6 peak-position differences (0.06-0.27 and 0.18-0.89 deg) lie below the table, about 0.6 times at the upper end; the phase definition may differ. Neither 'reproduced' nor 'wrong' is claimed.
## X15 - CLASS peak-shift measurement versus the Table 3 formula (2026-12-02)
**Status: MEASURED with patched CLASS (v3.2.0 + pfd patch); the origin of Table 3 is still NOT shown**
Files: records/x15_table3_class_peaks/ (pt5.py, t3a.py, t3b.py, outputs). The scripts read /tmp/pt5.py and /tmp/pc/class, so this is a measurement record, not a stand-alone test and not run in CI.
Definition: shift = 180 * (peak position of pfd run - peak position of free-streaming run) / local peak spacing, 3-point parabolic peak position on the integer-l grid (precision not measured), first peaks of C_l TT and EE separately. pfd: N_ur=3.044 and Delta_N_fluid=dN; free-streaming: N_ur=3.044+dN; all-nu: N_ur=0 and Delta_N_fluid=3.044 versus N_ur=3.044.
Rule written before t3a: ratio = mean(peaks 6-9) / X14 formula (variant A); supported if (max-min)/mean < 0.10 over five cases. Result: TT 0.072 and EE 0.056, both SUPPORTED. Ratios TT 0.563, 0.553, 0.563, 0.552 for dN 0.05, 0.10, 0.20, 0.31; EE 0.575, 0.571, 0.560, 0.559; all-nu TT 0.593, EE 0.543. Spread over the four dN cases alone: TT 2.0%, EE 2.9%.
Caveats: the value about 0.56 was first seen post hoc in pt5 output (two dN values). Blind predictions for dN 0.05, 0.2 and all-nu (0.13, 0.51, 7.9 deg) held within about 5%. The all-nu result depends on the window: the all-nu shift oscillates between 3.2 and 10.5 deg from peak to peak, and peaks 5-8 would give TT ratio 0.464 (spread above 10%).
t3b (l_max 5000, rule written before the run: hi/lo - 1 with hi = mean peaks 10-13, lo = mean peaks 6-9; above +0.10 RISING, below -0.10 FALLING, else SATURATED; fewer than 13 peaks no verdict): TT found only 9 peaks, no verdict (reason not investigated). EE dN 0.10: lo 0.5717, hi 0.6243, +0.092, SATURATED (just below threshold); EE dN 0.31: lo 0.5592, hi 0.6402, +0.145, RISING. The two cases disagree; no single statement about saturation is made.
t3c (l_max 8000, script and output in the same record directory): TT peaks 6-9 ratios are 0.552584 (dN 0.1) and 0.551759 (dN 0.31); EE peaks 10-13 ratios are 0.624267 and 0.640224. Thus increasing l_max does not move these measured windows toward unity. TT has no further local maximum after peak 9 (ell about 2651); the unlensed TT spectrum decreases monotonically through ell 8000, so peaks 10-13 and 14-17 are INCOMPLETE rather than a saturation result. EE also has only 14 detected peaks, so its 14-17 window is incomplete. The four CLASS runs completed successfully with the restored aa92943e + SHA-256-prefix-370310fe patch.
Not shown: how Table 3 was produced and which l range it represents. Table values 0.45 and 1.40 deg (dN 0.1 and 0.31) are about 1.7-1.9 times the CLASS mean of peaks 6-9 (about 0.25 and 0.76 deg) and about 1.6 times the EE mean of peaks 10-13. Neither 'reproduced' nor 'wrong' is claimed; the table may use a different definition.
## X16 - Fermion kinetic term, flat-space algebra (2026-12-02)
**Status: CHECKED numerically (flat space, algebra only); curved-space action NOT checked**
Script ptum_fermion_kinetic_check.py, tests/test_ptum_x16_fermion_check.py. Convention of main.tex: {g^a,g^b} = -2 eta^{ab}, eta = diag(-1,1,1,1), so g0 squared = +1 and g^i squared = -1; Dirac-type representation with g0 hermitian and g^i antihermitian.
Criteria were written before the first run (in the script header). Results: Clifford residual 0; hermiticity residual 0; with fbar = f^dag g0 the term (i/2)(fbar g^a d f - d fbar g^a f) is real (max |Im| 8.9e-16 over 200 random spinors and 4 indices); negative control fbar = f^dag (i g0) gives max |Im| 9.7. Mass shell: M = -g^mu k_mu with k^2 = -m^2 gives M M = m^2 to 6.7e-16; control with g' = i g (the +2 eta algebra) gives residual 3.4. g0 (g^ab)^dag g0 = -g^ab to 0; {g^c,g^ab} = 0 for c in (a,b) and has minimum norm 2.0 when c,a,b are distinct.
Consequence derived by me from the last two results (not measured directly): in the antisymmetrised derivative the spin-connection part reduces to a term proportional to omega_{mu ab} fbar {g^mu, g^ab} f, which contains only the totally antisymmetric part of omega.
The paper did not define fbar in any place the searches found (greps for dagger, overline, bar f equals; the text before line 2196 was not read in full). The sentence fbar = f^dag g0 added to main.tex is MY clarification, not the authors' definition; the term is real with this choice and not with f^dag (i g0).
Limits: the mass-shell check follows largely from the Clifford check and is not independent evidence. NOT checked: curved-space action and stress tensor, curvature (second derivatives), chiral projections of Q_L, u_R etc., the g'B-H coupling, quantum effects.
## X17 - Hilbert stress tensors, algebraic form at a point (2026-12-02)
**Status: CHECKED numerically at a point (gauge, Higgs, fermion with mass term and U(1) field); spin-connection variation NOT checked**
Script ptum_stress_tensor_check.py, tests/test_ptum_x17_stress_tensor.py. T^{mu nu} = (2/e) d(eL)/d g_{mu nu} by central finite differences (EPS 1e-5), random non-diagonal metrics, seeds 11-15, compared with the T_gauge, T_H and T_f,kin + g^{mu nu}(K_f - U) expressions of main.tex.
First run, criteria written before it, ABSOLUTE threshold 1e-6: gauge 1.0e-8 PASS; Higgs 6.2e-5 FAIL; fermion 2.9e-9 PASS; imaginary part 7e-15; sign controls (-T) 4.5, 35, 21 and kinetic-only flip 17, all detected. My prior of about 85% that all would pass did not hold literally.
Diagnosis (criterion written before it): Higgs seed 12 has max|T| = 2292 (ill-conditioned metric). Error at EPS 1e-4, 1e-5, 1e-6: 6.18e-3, 6.18e-5, 7.5e-7. The first step scales as EPS squared (ratio 100); the second step ratio is 82 (possibly rounding; not tested). The pre-registered condition 'below 1e-7 at EPS 1e-6' was NOT met literally (7.5e-7); the relative error there is 3.3e-10. Other seeds: absolute errors about 1e-9 at EPS 1e-5 and 1e-6.
Change made AFTER seeing this: R1-R3 now use the error relative to the largest component of the paper tensor, threshold 1e-6 (post hoc). The absolute result above stays recorded as a FAIL. No mismatch with the paper formula for T_H is indicated.
Not checked: variation of the spin connection (derivative terms of the vierbein), the antisymmetric part of the vierbein variation, non-abelian matrices in the stress tensor, chiral projections, curvature, the on-shell reduction T_SM = T_gauge + T_H + T_f,kin as such (the step K_f = U_SM,Y + U_Y follows from bilinearity, i.e. Euler's theorem, and was not measured), the g'B-H coupling, quantum effects.
