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
**Status: VERIFIED** (Colab, independent DOP853)
- n_s fit vs n_s_HF: +3.5e-4 to +5.7e-4 across 4 lambdas
- V_0^{1/4} = 5.8e15 to 1.27e16 GeV (matches Section 3.4 range)
- Quadratic residual < 5.2e-5 (paper: <1e-4)
- Action: "author-reported" tag can be removed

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


