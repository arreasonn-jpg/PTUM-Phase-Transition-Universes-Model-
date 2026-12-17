# PTUM Physical Foundation Decisions — 2026-12-10

**Status of this document: decisions, not evidence.**

These three decisions fix the *research direction* for Gates 5, 6 and 7. They do not
change a single gate verdict, because a decision states what must be computed, not what
has been computed. `PTUM_10_OF_10_ACCEPTANCE.md` remains the authority on verdicts; this
file is the authority on intent.

The ordering is deliberate and non-negotiable in practice:

> **Gate 5 → Gate 6 → Gate 7.** First what the field *is* and how it is *created*, then what it
> *becomes*, and only then what an observer *measures*. Until the quantum initial state and the
> domain-wall fate of ψ are settled, the energy transfer of Gate 6 and the fluid properties of
> Gate 7 have nothing reliable to attach to.

---

## D1 — Gate 5: real ψ, quantum vacuum, classical-statistical 3D dynamics

**D1.1 ψ stays a real scalar.** It is a real scalar in the PTUM Lagrangian. Below the
threshold `m_eff²(Φ) = c_ψΦ² − m_ψ² < 0` the potential has two degenerate minima
`ψ_min = ±μ_eff/√λ_ψ`, which is precisely what generates the Z₂ symmetry and the domain-wall
risk. Complexifying ψ to escape that risk would change the number of degrees of freedom, the
symmetry structure and the defect topology — a different theory, not a repair. **Rejected:
complexification as a domain-wall workaround.**

**D1.2 The Z₂ breaking must be derived, not assumed.** The dimension-5 fermion–Higgs operator
already present in the manuscript can break the ψ reflection symmetry. Its existence is not
sufficient: what matters is the actual vacuum energy difference and the wall-decay time. The
required condition is

```
ΔV_vac  ≳  σ_wall · max(H_BBN, H_dom),
```

and the bias must be computed from Wilson coefficients and renormalized SM expectation values,
then checked against wall-network formation and decay in 3D, with disappearance confirmed
before BBN.

**D1.3 The existing benchmark is not a PTUM prediction.** The order-of-magnitude bias quoted in
the current manuscript is a *conditional* estimate for the required bias. It must never be
presented as a derived PTUM number. **Rejected: citing the benchmark as a result.**

**D1.4 Initial state from quantum theory, nonlinear evolution classical-statistical.** The
vacuum must be defined correctly at the start; once tachyonic growth drives the relevant modes
to large occupation numbers, the classical-statistical Gaussian ensemble is the appropriate
description. The required steps:

1. Adiabatic quantum vacuum in the stable phase.
2. Verify mode normalization via the Wronskian and check vacuum correlations.
3. Generate 3D initial configurations from the Gaussian ensemble.
4. Track tachyonic growth and the large-occupation-number condition `n_k ≫ 1`.
5. Subtract vacuum contributions, study the UV cutoff and lattice convergence.
6. Where feasible, compare the classical-statistical result against quantum results.

**Not required:** exact preservation of quantum commutators at every nonlinear lattice step.
Demanding that would exceed the validity of the classical-statistical approximation and would
convert an approximation into an impossible test. What *is* required is that the initial state
be derived from quantum theory and that the approximation's domain of validity be demonstrated.

**Current code status.** `ptum_twofield_lattice.py` accepts caller-supplied classical
configurations. It contains no quantum vacuum, no vacuum subtraction and no renormalization.
`ptum_vacuum_ensemble.py` (added with this decision) supplies the ensemble generator and the
correlation checks; wiring it into the nonlinear run is the next step.

**Gate 5 stays NOT MET** until the full chain above is demonstrated.

---

## D2 — Gate 6: Γ_ψ from operators, BBN-bounded scan, T_reh as a result

**D2.1 Γ_ψ must be derived from PTUM operators.** Wilson coefficients and decay channels first;
a parametric scan only while that derivation is outstanding.

**D2.2 Scan range is physically bounded, not arbitrary.**

```
10^-36 ≤ Γ_ψ / H_end ≤ 1
```

The lower bound is `H_BBN/H_end` with `H_BBN` evaluated at the BBN temperature floor.
Check: `g_* = 10.75`, `T = 5 MeV` gives `ρ = g_*π²T⁴/30 = 2.21e-9 GeV⁴` and
`H = √(ρ/3M_PL²) = 1.11e-23 GeV` — matching the quoted `H_BBN`. With `H_end = 4.03e12 GeV`
the ratio is `2.75e-36`. So the scan floor is a *derived* bound tracking `T_reh > 5 MeV`, not a
convenience. The final acceptance threshold must come from the continuous-reheating solution.

**D2.3 g_*(T) must be temperature dependent.** Constant values are acceptable for the first
benchmark only; physical results use the Standard Model relativistic degrees of freedom with
the appropriate high-temperature and BBN-era references.

**D2.4 T_reh is not a free parameter.**

```
T_reh = T_reh(Γ_ψ, g_*, ρ_initial, w_ψ)
```

It is computed from the decay width and the continuous energy transfer, using the existing
continuous-reheating integrator — not from the instantaneous-decay approximation.

**D2.5 Targets are separated.** Proxy-fluid abundance, thermal history, energy budget and dark
matter abundance are four distinct targets with four distinct criteria. The dark-matter target
additionally requires production and Boltzmann evolution, and the surviving pfd fraction cannot
be computed until the decay channels and branching ratios are fixed.

**Gate 6 stays NOT MET.**

---

## D3 — Gate 7: the proxy fluid is the ψ quartic condensate

**D3.1 The source is ψ, not Φ.** Φ is the fuel field that triggers the waterfall; the proxy fluid
is the ψ sector that forms after it. A scalar field oscillating quickly and coherently in a
quartic-dominated potential `V_ψ ≃ (λ_ψ/4)ψ⁴` has the cycle-averaged equation of state
`⟨w_ψ⟩ ≃ 1/3`.

**D3.2 The observational targets are already fixed by the manuscript's analysis:**

```
w_ψ = 1/3,   c_s,ψ² = 1/3,   σ_ψ = 0
```

These come from the pfd signature in `main.tex` and the phenomenological closure used in the
CLASS analysis. No new numbers are needed. **They are targets to be measured, not assumed
results.**

**D3.3 Three conditions on the measurement.**

- `w` must be computed from cycle-averaged energy and pressure, not asserted.
- `c_s²` must be extracted from field perturbations; it does not follow automatically from
  `w = 1/3`.
- `σ = 0` must be measured from the energy–momentum tensor; the homogeneous coherent-field
  result does not transfer automatically to an inhomogeneous 3D system. Scattering and
  fragmentation can produce non-zero anisotropic stress.

**Validated chain for Gate 7:** tachyonic activation of ψ → 3D nonlinear growth and rescattering
→ quartic-dominated fast-oscillation regime → cycle-averaged ψ stress tensor → `w ≃ 1/3`,
`c_s² ≃ 1/3`, `σ ≃ 0`.

**Gate 7 stays NOT MET** until that chain is measured.

---

## Status of D1 after the Gate 5 steps 1–6 (same day)

Seven components were built against D1. Their numbers are in
`reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md` §11.1–§11.3; what matters here is
what they do to the decision.

**Built and recorded.**

1. `ptum_vacuum_ensemble.py` — quantum adiabatic vacuum, Wronskian-consistent 3D
   configurations, per-realisation subtraction.
2. `ptum_lattice_ensemble.py` — ensemble statistics with component standard errors.
3. `ptum_lattice_subtraction.py` — UV cutoff and lattice-convergence bookkeeping.
4. `ptum_mode_occupation.py` — `n_k` from the lattice, cross-checked against
   `verify_lattice_against_quantum`.
5. `ptum_postspinodal_occupation.py` — `n_k ≫ 1` **measured**, but only on the
   post-closure low-k band (`n_k = 5.8e4 … 1.4e-4` for `k/μ = 0.1 … 2.0`); on a ψ = 0
   background the condition cannot hold, and superhorizon modes are not covered.
6. `ptum_wall_network.py` — 3D formation and (misread) coarsening with
   an `A/H = 0.72` (`0.72456` at `τ = 20`) that is **not** a scaling coefficient, `σ_wall = 9.40e39 GeV³`, area slope −0.65, energy balance to
   1e-15.
7. `ptum_bias_scan.py` — the step-5 bound inverted into a required coefficient.

**What the inversion says, and why it is not a detail.** The requirement is
`ε = 4.4e28 GeV³`, i.e. `1.4e-11 λ_ψ v³` and `1.1e-10` of the barrier. Compared with
`V0` that looks comfortably small, which is how the benchmark has been read. Compared
with what an operator can deliver it is not small at all:

| route | required coefficient | shortfall |
|---|---|---|
| `ψ H†H` portal, dimension 3 | `1.45e24 GeV = 4.6e10 × v_ψ` | 10.7 dex |
| `(C/Λ) ψ H f̄f`, dimension 5 | `y = 5.1e6`, `C = 9.2e17` at `Λ = v_ψ` | 18.0 dex |

A dimension-3 tadpole needs no `1/Λ`, so it is the least suppressed candidate the SM
offers; since the fermionic coefficient scales as `Λ` and `Λ ≥ v_ψ`, no cutoff choice
rescues that route. The conclusion does not depend on the measured `C_wall` within a
factor of ten, because the gap is ten to thirty orders.

**The fork, stated rather than hidden.** If the network only had to vanish before BBN,
`H_ann ≥ 1.11e-23 GeV` gives `ε = 1.7e3 GeV³` — a portal coefficient of 0.055 GeV or a
Yukawa of 3.5e-8, satisfied by essentially any explicit breaking. It is the
wall-domination bound, at `H_dom ≈ 4e2 GeV` and twenty-five orders earlier, that is
binding. Whether that bound applies is therefore the single assumption carrying the
conclusion, and it rests on the standard `ρ_wall = C_wall σ H` scaling.

**Effect on D1.** The real-scalar content of D1.1 is untouched — an explicit real
tadpole `μ³ψ` or `ψ H†H` is still a real scalar, and this result gives no reason to
complexify ψ. What fails is **D1's derivation route**: the Z₂ breaking is not derivable
from dimension-5 fermion–Higgs operators with renormalized SM VEVs at natural Wilson
coefficients. It has to be put in by hand at roughly `1e-10` of the barrier, or PTUM has
a wall-domination problem. **The evidence ledger below is not amended**; D1.1's own row
is now triggered, and that is recorded here as the scientific result it is, not
neutralised by rewording the criterion.

Caveats bounding the claim: the condensate is the ideal-gas value
(`N_c m T²/6`), three fermions and two temperatures were scanned, and `Λ ≥ v_ψ` was
assumed. A factor-of-a-few error in `⟨f̄f⟩` changes nothing against eighteen orders;
nothing in the SM at `T ≈ 1e10 GeV` makes the condensate `1e18` times larger.

**Gate 5 remains NOT MET.** Three specific obstructions now stand where "unspecified"
stood before: the subtracted quartic does not converge without a `δλ` counterterm,
`n_k ≫ 1` holds only on a bounded band, and the required disappearance cannot be
demonstrated at the accessible comoving dynamic range (~25 e-folds needed, ~1 available)
— it can only be expressed as a bias requirement, which step 6 then shows the SM cannot
meet.

## Gate 5 closure attempt (steps 7–9, added the same day)

An attempt was made to close the gate outright rather than itemise it further. Two of the three
remaining obstructions closed; the third was shown to be unclosable at this dynamic range by two
independent attempts. The full numbers are in
`reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md` §11.4.

| obstruction | outcome |
|---|---|
| (a) subtracted quartic does not converge | **closed**: it is a missing tadpole counterterm. Paired slope +1.564 in the cutoff, normal-ordered +0.009, residual spread 8.2 %, `δλ = −6λV₀` measured |
| (b) `n_k ≫ 1` only on a bounded band | **closed to a stated accuracy**: the energy-weighted occupation is 45.2, so the classical-statistical error in the modes that carry the energy is 2.2 % |
| (c) disappearance cannot be simulated | **not closable here**: a frozen network in a periodic box translates instead of shrinking (area density identical to four digits at `ε = 24 μ³`), and an isolated ring collapses by tension with no bias at all. The required bias is eight to nine orders below the resolvable threshold |
| (d) the bias cannot be derived from SM operators | **open, and decisive**: 10.7 dex (dimension-3 portal) and 18.0 dex (dimension-5 fermion route) |

**Historical snapshot — superseded by the decision and retraction sections below.** Seven criteria, one blocking at that stage: `ptum_gate5_closure.gate5_closure_verdict` then returned
`verdict = "NOT MET"` with `blocking_criteria = ["bias_derivable_from_sm"]`. Six criteria passed on
measurement: formation (variance jump 656×), ~~coarsening (index −0.646)~~ *(retracted: the index is the expansion exponent; see §11.7 of the audit)*, the computed bound
(`3.6e-22 V₀` using the retracted `A/H = 0.7246`; `4.96e-22 V₀` with the conservative `C_wall = 1.0` benchmark), the conditional disappearance (`H_ann = 383 GeV` using the retracted `A/H = 0.7246`, 58.8 e-folds above `H_BBN`; superseded by `H_ann = 295.2 GeV` at the declared `ε = 4.4e28 GeV³` with `C_wall = 1.0`, and `H_dom = 528.2 GeV` at `J_min = 7.856e28 GeV³` with `C_wall = 1.0` and the measured 16³ VEV), the
counterterm, and the energy-weighted classicality. A test supplies a fabricated viable coefficient
and the verdict flips to MET, so the object can report both outcomes.

**What this means for D1, stated plainly.** For the first time the gate is blocked by a
*model-building* question rather than by a computation. No lattice run, counterterm or better
statistics changes criterion (d). D1 as written requires the breaking to be *derived* from the
dimension-5 fermion–Higgs operator with renormalized SM VEVs, and that derivation fails by more than
ten orders of magnitude. Three options follow, and the choice is a physics decision that this
document does not make on the author's behalf:

1. **An explicit Z₂ breaking in the ψ sector** at `ΔV ≈ 1e-10` of the barrier. The real-scalar
   content of D1.1 survives untouched — a tadpole `μ³ψ` is still a real scalar, and there is no
   reason to complexify ψ — but D1's *derivation route* would be replaced by a parameter, and the
   claim boundary must say so.
2. **Keep the derivation route and accept wall domination**, which is not viable: the walls
   dominate at `H ≈ 4e2 GeV`, roughly `T ≈ 1e10 GeV`, long before BBN.
3. **Reopen the operator inventory**: a new singlet, a different symmetry-breaking sector, or a
   dimension-6 operator at a lower cutoff. Note that `C ∝ Λ` makes the fermionic route worse, not
   better, as `Λ` rises; a lower cutoff is already at its floor `Λ = v_ψ`.

Option 1 is the only one that keeps the model's cosmology; it is also the one that changes what D1
claims. Recorded here so the choice is visible, not implied. Gate 5 stays **NOT MET** until it is
made and the claim boundary is updated.
## Decision taken: D1 keeps the real field and declares the breaking (2026-12-10)

Option 1 is adopted, under the condition the review attached to it.

**The model now contains an explicit breaking as an input.**

```
V_total = V_PTUM - epsilon_psi psi,     [epsilon_psi] = GeV^3
```

It is a *phenomenological parameter*, chosen so that the wall network annihilates before BBN. It is
**not** derived from `psi O_SM/Lambda`, whose contribution is computed and is 10.7 to 18.0 orders of
magnitude too small. The real scalar is untouched; the defect topology is untouched; what changes is
the claim, which is weaker than before.

The six checks the decision requires are implemented in `ptum_explicit_breaking.py` and pass:

| check | result |
|---|---|
| 1. minima | `ΔV = 2εv` to 1e-6; the positive well favoured; minimum shifts `7.0e-12` of `v` |
| 2. stability | barrier survives: `ε/ε_max = 3.6e-11` against `ε_max = 1.217e39 GeV³`, and the collapse is confirmed at `1.01 ε_max` |
| 3. waterfall | curvature at `ψ=0` unchanged, growth rate `7.089 μ` independent of `ε`; unstable-point displacement `9.9e-8` of the seed |
| 4. network | a tilt from `τ=0` suppresses the network at `ε ≳ 20 μ³`; this is a *formation* effect and is not counted as annihilation |
| 5. radiative | no additive one-loop correction, because `V_1'(ψ)` is odd; `δm²`, `δλ` leading-log only, scope labelled |
| 6. BBN | `H_ann = 295.2 GeV`, 58.5 e-folds above `H_BBN`; threshold tilt `1.66e3 GeV³`, i.e. `2.7e25` times smaller than the declared value |

**Size stated properly.** "1e-10 of the barrier" refers to the energy splitting. The coupling-level
ratios are three orders smaller and are what the spinodal threshold should be compared against:
`ε/(λ v³) = 1.39e-11`, `ε/ε_max = 3.61e-11`, `ε/m³ = 4.40e-11`, `ΔV/V_barrier = 1.11e-10`, with
`ε = 4.4e28 GeV³ = 1.57e-8 μ³`.

### Revised Gate 5 table

| sub-criterion | status |
|---|---|
| quartic normal ordering | PROVISIONAL_PASS (`χ²/dof = 0.93`; not a renormalization proof) |
| energy-weighted classicality | PROVISIONAL_PASS (99.88 % of the energy in `n_k > 10`) |
| network formation / coarsening | **FAIL**: formation passes; coarsening does not occur (area slope −0.653 = expansion exponent +0.653, `A a` constant to 0.2 %, sign structure frozen) |
| wall annihilation under bias | NOT_VALIDATED |
| analytic pre-BBN disappearance | CONDITIONAL |
| SM-derived bias | FAIL |
| declared explicit breaking | DECLARED |

**Gate 5: NOT MET.** *(Pre-retraction snapshot: two blockers at this point — `conditional_analytic_disappearance_before_bbn` and `wall_annihilation_under_bias`. After the coarsening retraction below, three criteria block the current claim: add `network_coarsens` (`FAIL`).)* The SM-derivation failure no longer blocks the current claim only because the claim was
weakened, and the verdict object says so in words; it still blocks the original claim.

### What was wrong in the previous entry and is now corrected

* The annihilation shortfall was quoted as fourteen orders. It is **eight to nine**:
  `ε = 1.57e-8 μ³` against a response threshold of 5–20 μ³. The fourteen-order figure confused
  `ε/(λ v³)` with `ε/μ³`.
* The counterterm error bars were quoted without their exponent, reading as 500 times the value.
  They are 6–12 % of it, and the four grids are consistent at `χ²/dof = 0.93`.
* The occupation mean was over-read. The median is 2.74; the energy share is the evidence.

### Next, in the review's order

1. Claim boundary and Lagrangian — **done** (`PTUM_CLAIM_BOUNDARY.md`, 2026-12-10 section).
2. Radiative stability audit — **one loop done and quantified**: `dε/d ln μ = 0`, the ratio
   `ε/(λv³)` is exactly one-loop invariant (2.2e-16), `H_ann` drifts +2.63 % over 12.6 e-folds
   against a 58.5 e-fold margin, two-loop size 4.0e-7 uncomputed. Finite-scheme matching to a
   lattice observable remains open.
3. Energy-weighted `n_k` distribution — **done** (percentiles, shares, UV slope, time stability).
4. Normal-ordering uncertainties and cutoff convergence — **clarified** (`χ²/dof`, relative errors);
   scheme dependence and the interacting case remain open.
5. Expanding multi-domain-wall bias-switching experiment — **not done, and now costed**: the scaling
   window `Hξ < 0.1` and `0.3 ≤ aLH ≤ 3` is entered zero times in the step-5 geometry (`aLH` goes
   19.6 → 5.54), box curvature can deliver 0.886 μ³ against a required 1.57e-8 μ³, and closing the
   gap needs **17.8 more e-folds of expansion** than the run achieved.
6. Verification of real pre-BBN network disappearance — **blocked** on (5), with the blocking
   measured rather than argued.
### Retraction recorded the same day (coarsening and `C_wall`)

The Gate 5 verdict changed after §11.7 of the audit: the measured area slope is the expansion
exponent with a minus sign, the comoving area `A a` is constant to 0.2 %, and the sign structure
does not move at all. The simulated network **does not coarsen**; it freezes in a superhorizon box
and dilutes as `1/a`. Two earlier statements are withdrawn:

* "the network coarsens, index −0.646" — **retracted**, it is `−d ln a/d ln τ`;
* "`C_wall = 0.72` corroborates the benchmark" — **retracted**, a frozen network's `A/H` is not a
  scaling coefficient. The requirement now uses the conservative `C_wall = 1.0` and says so.

Gate 5 blocking is now three items: the conditional analytic disappearance, the unvalidated
annihilation, and the failed coarsening criterion.

### Current Gate 5 record (synchronized 2026-12-16)

- **Active blockers (3, `verdict = "NOT MET"`, `ptum_gate5_closure.py` schema v3):**
  1. `network_coarsens` (**FAIL**): confirmed by 5 independent diagnostics in `ptum_network_diagnostics.py` (schema v2) — scaled area `A a`, crossing drift, 3D sign-mask Hamming distance, periodic 6-connected components and exact cubical Euler characteristic `chi = V - E + F - C`, and 3D sign-field structure factor `S(k)`/`k_peak`/`k_mean`/`L_corr` plus autocorrelation length. All four tested seeds (`11, 23, 37, 42` on 12³, plus `11` on 16³) stay `frozen_superhorizon` with exact zero Hamming, domain-count, Euler, and spectral drift.
  2. `wall_annihilation_under_bias` (**NOT_VALIDATED**): neither box-scale experiment demonstrates annihilation of a formed cosmological network.
  3. `conditional_analytic_disappearance_before_bbn` (**CONDITIONAL**): analytic consequence only.
- **Historical vs current claim:** D1.2 (SM-derived bias) remains preserved as a **historical** criterion (`blocks_original_claim = True`, `blocks_current_claim = False`); the explicit breaking `V_bias = -epsilon_psi psi` is carried openly (`DECLARED`).
- **`C_wall` and `H_ann`/`H_dom` provenance:** `C_wall = 1.0` is a conservative benchmark, not a measured scaling coefficient. Pre-retraction `H_dom ≈ 383 GeV` (`382.7 GeV`) used the retracted frozen-network `A/H = 0.7246`; with conservative `C_wall = 1.0` and the measured 16³ VEV, `H_dom = 528.2 GeV` (`J_min = 7.856e28 GeV³`). At the declared `ε = 4.4e28 GeV³` with `C_wall = 1.0` and analytic `v = 3.162e13 GeV`, `H_ann = 295.2 GeV` (58.5 e-folds above `H_BBN`).

### Priority 2 evidence update (2026-12-16; Gate 5 stays NOT MET)

Two new diagnostic modules advance §§5.2–5.5 without closing Gate 5:
- `ptum_renormalization_scheme.py`: exact discrete-FFT tadpole matches MC across `N=8..32` (`max |z|=2.12`, `a_crit=0.3293/mu`, `N_crit=24.29`, `delta_lambda/lambda=-1.735` at `32^3`); mass-difference `V_0(m)-V_0(2m)` fits `ln(1/a)` (`R^2=0.98935`); joint energy/pressure/force normal ordering flattens all three (`E_no slope=-0.0081`, `F_bare slope=+0.7668` vs `F_no slope=+0.0034`, `E+p=0`, `dE/ds_bar = F` to `9.58e-11`); finite reference-vacuum shifts close to `1.76e-15`. Two-loop and interacting time-dependent renormalization remain open.
- `ptum_wall_annihilation.py`: isolates Peierls–Nabarro grid pinning inside `0.3 <= aLH <= 3.0` (`V0=1e62, L=4, N=8..24`), demonstrates vacuum-seeded coarsening inside the scaling window at `V0=1e60` (`L=12,16,20`, distinct from subhorizon collapse at `L=3,4,6`), and verifies barrier-intact 3D minimal-surface bias annihilation (`Schwarz-P`, `Gyroid`, `2x2x2 Schwarz-P`) down to `eps=0.25 mu^3` (`0.20%` of cusp) with `eps=0` control, exact `±5` `Z_2` antisymmetry, `N=12->16->24` convergence, and barrier-erasure rejection (`eps=200`). Still `~1.6e7x` above the cosmological `1.57e-8 mu^3` benchmark and not a spontaneous Kibble–Zurek network, so `network_coarsens` (`FAIL`), `wall_annihilation_under_bias` (`NOT_VALIDATED`), and `conditional_analytic_disappearance_before_bbn` (`CONDITIONAL`) stay unchanged.

---

## Evidence ledger: what would overturn each decision

| decision | falsified if |
|---|---|
| D1.1 real ψ | the derived bias cannot satisfy `ΔV_vac ≳ σ_wall max(H_BBN, H_dom)` for any admissible Wilson coefficients |
| D1.2 derived bias | 3D wall network survives past BBN even with the computed bias |
| D1.4 classical-statistical | the ensemble's validity condition `n_k ≫ 1` fails in the modes that dominate the dynamics |
| D2.1–D2.2 | the operator-derived Γ_ψ lands outside the BBN-bounded scan range |
| D2.4 | the continuous-reheating solution gives `T_reh < 5 MeV` for all Γ_ψ in the range |
| D3.1 | the ψ sector fails to reach the quartic-dominated oscillatory regime |
| D3.2 | the measured `w`, `c_s²` or `σ` differ materially from `1/3, 1/3, 0` |

A falsified decision is a scientific result, not a failure of this document. What is not
permitted is quietly amending a decision to preserve a gate.

**Status of these rows on 2026-12-10.** D1.1's row is **triggered** for the SM-operator
route: no admissible Wilson coefficient satisfies the bound, by 10.7 dex (dimension-3
portal) or 18.0 dex (dimension-5 fermion–Higgs). The row stands as written rather than
being relaxed, and the consequence — an explicit Z₂ breaking at `≈1e-10` of the
barrier, or a wall-domination problem — is recorded in the status section above. D1.4's
row is **partly resolved**: `n_k ≫ 1` holds on the post-closure low-k band and fails
outside it, so the row is neither confirmed nor cleared. D1.2's row remains **untestable**
on any lattice in this repository and is expressed as a bias requirement instead.
