# PTUM Integrated Layer Audit — Lattice, Waterfall Modes, Renormalization

**Date:** 2026-12-10
**Audited head:** `f0c5e7f2e557caf5b3035b029baa83f9b82721e4` (merge of PR #33, `main`)
**Method:** independent, read-only audit. No repository solver was modified. All checks below
were run outside the tracked tree from separately written reference code, so that a shared
defect between the module and its own self-check cannot hide.

---

## 0. Scope

This report answers one question only: **are the three layers added by PR #33 mathematically
self-consistent, or do they contain defects that would invalidate the evidence they are cited
for?** It does not re-open WP5 (dense-output / FD), which stays closed, and it does not change
any gate verdict in `PTUM_10_OF_10_ACCEPTANCE.md`.

---

## 1. CI and test-suite status (previously "in_progress")

The concern recorded before this audit — that the green result of the merge commit had not been
seen — is resolved.

| Item | Verified value |
|---|---|
| Workflow run | `48540775767` ("PTUM scientific regression tests", event `push`, branch `main`) |
| Run conclusion | **success** (7m25s) |
| Jobs | 8 success, 3 skipped (`scan-convergence`, `scan-full-grid-convergence`, `full-waterfall-scan` — path-filtered, homogeneous ODE sources unchanged) |
| `python-regression` | success, 1m7s |
| `latex-build` | success, 1m15s |
| `twofield-lattice-classical-convergence` | success, 7m21s |
| Test count, reproduced locally | **360 passed, 3 skipped** (total 363) in 62.73 s, numpy 2.4.6 / scipy 1.17.1 / pytest 9.2.0 |

The locally reproduced count matches the 363 reported in the closure documents. CI status is no
longer an open item.

### 1.1 A green job that verifies nothing

`class-cobaya-archive-audit` reports **success** in 6 s, with the annotation:

> `PTUM.zip is not tracked in this tree; archive inventory skipped (no check was run)`

A skipped check presented as a passing job is a false-reassurance pattern: the workflow summary
is green, but Gate 9 received no evidence from that job. The annotation is honest, but the
status colour is not. This does not affect any verdict — Gate 9 stays NOT MET — but the job
should either fail-with-neutral-status or be marked skipped so the green board stays meaningful.

---

## 2. Layer A — `ptum_twofield_lattice.py`

### 2.1 Matched discrete pair (claimed in the module docstring)

The module claims that the periodic central Laplacian and the forward-gradient quadratic form are
a matched pair under discrete integration by parts. Checked directly on random periodic fields:

| grid | \|mean(f·∇²f) + mean(\|D⁺f\|²)\| | scale |
|---|---|---|
| 4³ | 0.0 | 29.4 |
| 8³ | 7.1e-15 | 37.6 |
| 16³ | 0.0 | 43.9 |
| 32³ | 0.0 | 43.5 |

The identity holds to machine precision at every resolution. **Claim verified.**

### 2.2 Volume-averaged continuity

Two-field lattice, `tau_span=(0,0.05)`, 51 outputs, graded perturbation, `rtol=1e-10`:

| grid | dx/μ⁻¹ | FD residual `ρ̇+3H(ρ+p)` | analytic-RHS residual |
|---|---|---|---|
| 8³ | 1.0 | 3.07e-9 | 1.37e-17 |
| 16³ | 0.5 | 3.37e-9 | 1.76e-17 |

The *analytic* residual sits at machine precision and does **not** change with `dx`; the FD
residual is grid-independent at ~3e-9, i.e. it is set by output interpolation, not by
discretisation. **Interpretation, and this is the important caveat:** averaged energy
conservation in this solver is an *algebraic identity of the discrete construction*
(Section 2.1 forces it), not a physical result that improves as the continuum is approached. It
verifies that the pressure coefficient 1/6, the `a⁻²` gradient weighting and the coupling-force
normalisation are consistently implemented. It is **not** evidence of continuum validity, and it
must not be reported as such in Gate 5 or Gate 10 evidence.

### 2.3 Homogeneous-limit cross-validation against an independent solver — **not currently in the suite**

Because conservation is an identity, it cannot detect a uniformly wrong normalisation (both sides
of the identity would be wrong together). The discriminating test is a comparison against a
solver written independently of the lattice. Uniform initial conditions (`∇≡0`), evolved to
`tau=0.02`, compared with a from-scratch physical-unit two-field ODE
(`Φ̈+3HΦ̇+V'+c_ψΦψ²=0`, `ψ̈+3Hψ̇+m_eff²ψ+λ_ψψ³=0`, `H²=(ρ_Φ+ρ_ψ)/3M_PL²`):

| field | max\|diff\| | relative |
|---|---|---|
| Φ | 5.12e+2 | **2.15e-16** |
| ψ | 1.22e-4 | **1.82e-16** |

All normalisation coefficients (`hubble_prefactor`, `phi_kinetic_coefficient`, the
`φ_psi_force_coefficient` derived from `∂_Φ(½m_eff²ψ²)`, the `η` mass term, the `s³` self-coupling
with `ψ_0=μ/√λ_ψ`) are therefore independently confirmed. **This test is absent from `tests/`** —
`test_ptum_lattice_convergence.py` covers spatial convergence of wall area and diagnostics, not
the homogeneous limit.

> **Recommendation 1 (small, ~80 lines, no solver change):** add the homogeneous-limit
> comparison as a permanent regression test. It is the only check in the suite that can catch a
> normalisation error, and it currently lives only in this report.

---

## 3. Layer B — `ptum_waterfall_modes.py`

### 3.1 Canonical oscillator — re-derived term by term

`X_k = a^{3/2}ψ_k` gives, from `ψ̈+3Hψ̇+(k²/a²+m²)ψ=0`:

```
X'' + [k²/a² + m² − (3/2)Ḣ − (9/4)H²] X = 0
Ω̇² = −2H k²/a² + ṁ² − (3/2)ḧ − (9/2)HḢ
```

The code's `expansion_shift = 1.5*hdot + 2.25*h**2`, `canonical_offset = mass − expansion_shift`
and `canonical_frequency_dot = −2h k²/a² + ṁ² − 1.5ḧ − 4.5hḣ` reproduce both lines exactly.
**Verified.**

### 3.2 Background consistency

`ρ = ½φ̇² + V_eff(φ)` only, with `ψ ≡ 0` and `backreaction_included: False` — consistent with the
single-field background the module declares. No double counting of ψ in `H`.

### 3.3 Two residual caveats (already partly documented in-code)

1. `ḧ` is taken as the third derivative of a `CubicSpline` through the sampled background. Third
   derivatives of a cubic spline are piecewise linear and therefore noisy; the resulting `Ω²` and
   adiabaticity figures inherit that noise. This is a numerical-quality limitation of the audit
   input, not a defect, but the reported pre-threshold adiabaticity should be read as
   spline-limited rather than solver-limited.
2. The "canonical frequency positive pre-threshold" verdict is a statement about the supplied
   finite `k` band and time grid only — the module says so, and this audit confirms the wording is
   appropriately bounded.

---

## 4. Layer C — `ptum_renormalization.py`

### 4.1 Hessian vs finite differences of the potential

At `Φ=0.97Φ_c`, `ψ=0.2ψ_0`, `V=V_eff(Φ)+½m_eff²(Φ)ψ²+¼λ_ψψ⁴`:

| entry | code | finite-difference | relative deviation |
|---|---|---|---|
| `H_ΦΦ` | 6.3815498476e+17 | 6.3815496690e+17 | 2.8e-8 |
| `H_Φψ` | 7.2074548952e+19 | 7.2070945428e+19 | 5.0e-5 |
| `H_ψψ` | −5.6712000e+24 | −5.7283715e+24 | 1.0e-2 |

`H_ΦΦ` and `H_Φψ` agree within finite-difference precision. The 1% deviation in `H_ψψ` was
traced and is **not** a code defect: `V_eff ~ 1e56 GeV⁴` while the ψ-curvature is `~1e24 GeV²`, so
the second difference carries a `~4.6e-16` relative signal in a 1e56 background — catastrophic
cancellation in the *test*, not in the module. `H_ψψ = m_eff² + 3λ_ψψ²` is correct by
construction and the sign structure (`m_eff² = c_ψΦ² − m_ψ²`, tachyonic below `Φ_c`) is preserved.
`H_ΦΦ` also carries the correct "(1−2x)" sign for `V_eff = V_0(1−e^{−λ(Φ/M_PL)²})`; an earlier
suspicion of a sign error there was checked against `dveff_dphi` and dismissed.

### 4.2 `a_2` and the pole normalisation

- `a_2 = ½tr[(H+(ξ−1/6)R)²]` with `ξ=1/6`, `R=0` reproduces `½tr H²` **exactly** (rel. dev. 0.0).
- The `+N/180 (Riem² − Ric²)` Gauss–Bonnet term is the standard per-field coefficient.
- Pole normalisation checked against a closed-form case, one real scalar of constant mass with
  `Γ_E⁽¹⁾ = +½Tr ln D_E`: the code returns `−m⁴/(32π²)` (e.g. `m=1e10 GeV` →
  `−3.1662869888230557e+37`), which is the analytic value. `pole_cancellation_residual = 0`.

The module's boundary statement holds up: this is a UV-pole oracle, with no scale, no MS-bar
finite constant, no `T^{μν}`, no CTP real-time part and no SM/graviton loops. Gate-1/Gate-5
language that treats it as "renormalization" would be wrong; the code does not make that claim.

---

## 5. Cross-cutting findings

### 5.1 The raw-NPZ archival decision is cheaper than assumed

`PTUM_REPRODUCIBILITY_NOTES.md` states that the 105 MB `PTUM.zip` blob "remains in git history".
That is **stale**. The remote repository total size reported by the GitHub API is **9,940 KB
(≈9.9 MB)**; a full fresh clone packs 6.32 MiB. There is no large historical blob left to
rewrite around. Consequences:

- No history rewrite, `git filter-repo`, or migration is needed before deciding how to archive
  raw `.npz` binaries. The relevant question is only "what do we add from here".
- Recommended policy, in order of preference:
  1. **Keep `.npz` out of Git.** Keep the sha256 + schema + provenance manifest in-tree; the
     existing `evidence_sha256` field in `reports/ptum_work_package_verification_2026-12-10.json`
     is already the right pattern.
  2. **Publish the raw binaries as a versioned external archive** (Zenodo/OSF) with a DOI, and
     cite it from `PTUM_REPRODUCIBILITY_NOTES.md`. This satisfies Gate 9/10 archival intent
     without platform bandwidth limits.
  3. **Git LFS only** for a small, bounded, frequently-diffed subset (≲1–2 GB), not for lattice
     field dumps. LFS bandwidth quotas become a reproducibility hazard for reviewers who clone.

### 5.2 A genuine internal contradiction (Gate 10 requires that none exist)

- Gate 9 justification: *"patch availability and chains remain unverified"*.
- `PTUM_REPRODUCIBILITY_NOTES.md`: the CLASS patch is documented as reproduced —
  `git apply --check` passes on a `git archive` of v3.2.0 (`aa92943e`), 15/15 compared source
  files identical, patched code built and TT/EE matched at ΔN=0/0.1/0.31.

Gate 9's **verdict** (NOT MET) is still correct, because chains, likelihoods and an independent
posterior rerun are missing. But its *stated reason* contradicts another in-tree document. Gate 10
explicitly requires "no unresolved … contradictory claims", so this should be reworded to
"patch reproducibility documented in-tree; independent posterior reproduction absent".

---

## 6. Verdict

**No blocking defect was found in any of the three new layers.** All four mathematical claims that
carry weight — the matched discrete pair, the canonical oscillator, the Hessian, the heat-kernel
`a_2`/pole normalisation — check out independently, and the lattice additionally matches an
externally written two-field ODE to 2e-16 in the homogeneous limit.

Three things should **not** be upgraded on the strength of this audit:

1. The lattice's averaged-continuity result must not be cited as physical validation
   (Section 2.2: it is an identity of the construction).
2. Renormalization stays at "infrastructure", not "renormalization" (Section 4.2).
3. Engineering maturity stays where it is. This audit confirms existing claims; it adds no
   capability. Raising 80% → 90% on a consistency report would be an unearned promotion.

**Gate matrix unchanged:** 1 MET, 4 MET, 2/3/8/10 PARTIAL, 5/6/7/9 NOT MET.

### Proposed next actions, in order of value per line changed

1. Add the homogeneous-limit regression test (Section 2.3) — the only normalisation-level check
   the suite currently lacks.
2. Fix the two documentation issues (Section 5.2 contradiction; Section 1.1 green-but-empty job).
3. Decide the NPZ policy per Section 5.1 — now cheap, because history is already clean.
4. Only then, and only if Gate 5 is to be pursued: a lattice plane-wave dispersion test against
   the linear mode equations, accounting for the discrete `4sin²(k dx/2)/dx²` correction. This is
   the missing link between Layers A and B, and it is the natural first step from "classical
   lattice" toward "validated mode treatment".

---

## 7. Follow-ups implemented from this audit (same day)

| Action | Change | Verification |
|---|---|---|
| §2.3 — normalisation-level regression test | New `tests/test_ptum_twofield_lattice_homogeneous_limit.py`, 5 tests: (a) discrete Laplacian/gradient adjointness at machine precision for 4³/8³/16³, (b) homogeneous lattice vs independent physical-unit ODE at `1e-12`, (c) negative control `friction=2.9`, (d) negative control `λ_ψψ³ = 0`, (e) premise guard on the uniformity assertion | Positive comparison measures **2.15e-16** (Φ) and **1.82e-16** (ψ); the two negative controls measure **2.0e-10** and **4.5e-6**, i.e. the tolerance sits nine orders below the smallest injected defect. Full suite: **365 passed, 3 skipped** in 38.6 s. |
| §1.1 — green-but-empty job | Workflow now runs a `detect-bundled-archive` job first; `class-cobaya-archive-audit` is gated on its output. With `PTUM.zip` absent the audit job reports **skipped**, not success | YAML parses; job graph re-read from the file |
| §5.2 — Gate 9 contradiction | Gate 9 justification rewritten: the CLASS patch is stated as reproducible in-tree (v3.2.0 `aa92943e`, `git apply --check`, 15/15 file hashes), and the NOT MET verdict is now grounded only on the genuinely missing items (configs, likelihoods, chains, independent rerun, unconverged sampler) | Matches `PTUM_REPRODUCIBILITY_NOTES.md` §2 |
| §5.1 — NPZ archival decision | `PTUM_REPRODUCIBILITY_NOTES.md` §3a: raw binaries neither committed nor LFS-tracked; in-tree SHA-256 + command + JSON summary; frozen external DOI archive for binaries; stale 105 MB claim corrected | Remote repo size re-measured (9,940 KB) |

Gate verdicts remain unchanged: 1 MET, 4 MET, 2/3/8/10 PARTIAL, 5/6/7/9 NOT MET.

---

## 8. Bridge A↔B: lattice dispersion vs linear mode theory

Section 6 listed, as the remaining link between the two dynamical layers, a comparison of the
lattice's plane-wave dispersion with the linear mode equation. Implemented as
`tests/test_ptum_twofield_lattice_dispersion.py` (5 tests, 6 s).

A single `cos(k x)` ψ mode of amplitude `1e-6 ψ_0` is placed on a uniform `Φ = 1.05 Φ_c`
background (stable phase, `m_eff²/μ² = 5.15`, oscillatory) and compared against

```
ψ'' + 3h ψ' + (k_disc²/a² + m_eff²(Φ)/μ²) ψ = 0
```

integrated on the lattice's own `a(τ)`, `h(τ)`, `Φ(τ)` histories by a reference integrator that
shares no code with the solver.

| grid | dx | agreement with `k_disc²` | agreement with naive `k²` |
|---|---|---|---|
| 8³ | 1.00 | 3.07e-9 | 1.32e-2 |
| 16³ | 0.50 | 3.09e-9 | 3.35e-3 |
| 32³ | 0.25 | 3.13e-9 | 8.41e-4 |

with `k_disc² = 4 sin²(k dx/2)/dx²`. Shape preservation (projection of each time slice onto the
initial profile) is `≤ 3.2e-14`, so no spurious mode coupling is generated at linear order.

**Three statements this supports.**

1. The lattice's gradient operator is *exactly* the operator whose eigenvalue is `k_disc²`. The
   agreement is resolution independent at 3.1e-9, i.e. limited by background interpolation and
   solver tolerance, not by the grid.
2. The continuum limit is second order: the residual of the naive-`k²` hypothesis falls 3.94× and
   3.99× per refinement (observed order 1.98, 2.00). This is a genuine convergence statement about
   the spatial operator, not a tolerance that happened to pass.
3. The `k²/a²` coefficient in `ptum_waterfall_modes` and the `a⁻²∇²` term in `ptum_twofield_lattice`
   are the *same* operator up to discretisation, so a mode may be tracked through both layers
   without a hidden convention mismatch.

**What this does not support.** The check is classical, on a supplied uniform background, in the
stable phase only. It does not touch the tachyonic band, a quantum vacuum state, backreaction, or
the inhomogeneous nonlinear evolution. **Gate 5 remains NOT MET**, and Gate 2 is unaffected: the
pre-threshold mode audit is still a finite-band statement on a supplied background.

What it does remove is a specific silent-failure mode. Until now, a convention mismatch between
the two `k²/a²` implementations would have been invisible, because each layer only ever checked
itself. Any future A↔B comparison — the natural next step toward Gate 5 — now rests on verified
common ground.

---

## 9. Tachyonic-band bridge: lattice amplification vs linear mode theory

Section 8 validated the spatial operator where the mode only oscillates. Gates 5 and 6 live in
the opposite regime — the crossing, where `m_eff²(Φ)` changes sign and infrared modes grow.
`tests/test_ptum_twofield_lattice_tachyonic_bridge.py` (6 tests, 20 s) carries one `cos(k x)` mode
through `Φ = Φ_c` (`Φ_0 = 1.02 Φ_c`, `dΦ/dτ = −0.02 Φ_c`, crossing at `τ = 1.005`, `τ ∈ [0, 6]`)
and compares the **full history**, not just its endpoint.

| grid | amplification `A` | \|lattice − linear(k_disc)\| | naive-`k²` deviation |
|---|---|---|---|
| 8³ | 4348.7 | 8.1e-12 | 1.38e-2 |
| 16³ | 4305.0 | 7.0e-12 | 3.60e-3 |
| 32³ | 4293.5 | — | 9.08e-4 |

**Four statements this supports.**

1. The lattice reproduces the linear tachyonic evolution to ~1e-11 relative across the crossing.
   The two solvers agree on the *time-dependent* growth, not merely on a final number.
2. The growth is caused by the crossing, not by numerics: before `Φ = Φ_c` the normalized
   amplitude peaks at 1.0000, and it is only after the sign change that `A` reaches 4.3e3.
3. `A_k` is a convergent physical quantity: successive differences fall 43.7 → 11.5, ratio 3.80,
   observed order 1.93. Richardson extrapolation gives `A_∞ ≈ 4290` with a sub-0.5% discretisation
   uncertainty at 32³.
4. The check is sensitive: the naive continuum dispersion still fails at 1e-3–1e-2, and it fails
   *quadratically* in `dx`, so the pass is not a tolerance artefact.

**What this does not support.** The mode is seeded *classically* with an explicit amplitude of
`1e-8 ψ_0`. There is no quantum vacuum state, no mode-function normalization, no backreaction on
`Φ` or `a`, no rescattering, and no momentum integration over a converged band; the background is
supplied rather than self-consistent. **Gates 5 and 6 remain NOT MET.** What has changed is that
`A_k` can now be measured on two independent solvers with a verified common convention, which is
the precondition for any future relic-abundance calculation — not the calculation itself.

---

## 10. Gate 9 inventory and why the four open gates stay open

`ptum_gate9_evidence_inventory.py` (+ 3 tests) scans a root for the artifacts Gate 9 names and
reports which are present. It is deliberately a scan, not a verdict:

- A missing artifact is decisive.
- A present artifact is only necessary. No filesystem can demonstrate an *independent* rerun, so
  `independent_rerun_demonstrated` is hard-wired `False` and the reported status never leaves
  NOT MET, even when every file it can see is present (asserted in
  `test_artifacts_are_detected_without_ever_closing_the_gate`).
- On this tree it reports **3 / 9**: patch source, patch checksum and upstream pin are present;
  apply log, build log, Cobaya configs, likelihood/dataset metadata, chains and the rerun are not.

This is the mechanism that keeps a green file count from being mistaken for a satisfied gate.

### 10.1 Status of the four open gates, stated once and plainly

| gate | what would have to exist | does it exist | can this repository produce it alone |
|---|---|---|---|
| 5 | quantum vacuum state, renormalized mode stress, self-consistent backreaction, continuum limit, defect network | no | no — needs new physics work, not new files |
| 6 | converged PTUM Floquet/monodromy spectrum, momentum integration, thermalization, entropy dilution, independent relic abundance | no | partly; would still fail without backreaction |
| 7 | a stable region with the required `w`, `c_s²`, anisotropic stress *derived* from dynamics, plus inhomogeneous stability | no (5/100 rows, all low-scale with an imposed seed; 0/50 high-scale) | measurement is possible; the required region is not established |
| 9 | public configs, likelihoods, chains and an independent posterior rerun | 3/9 artifacts, no rerun | no — the chains and the third party are outside this repository |

No amount of code in this branch changes those verdicts. What this branch changed is the
*quality* of the ground underneath them: the two dynamical layers now rest on verified common
conventions (§8, §9), and the one gate whose evidence is a file inventory can no longer be
inflated by counting files (§10).

---

## 11. Physical foundation decisions and the first Gate 5 component

The three open questions that blocked Gates 5/6/7 were resolved as **decisions**, recorded in
`PTUM_PHYSICS_DECISIONS_2026-12-10.md` with an explicit evidence ledger and an explicit statement
that a decision is not a result:

- **D1 (Gate 5).** ψ stays a real scalar; complexification is rejected as a domain-wall
  workaround. The Z₂ bias must be derived from the dimension-5 operator and checked against
  `ΔV_vac ≳ σ_wall max(H_BBN, H_dom)`; the existing order-of-magnitude benchmark is a *conditional*
  estimate and must not be cited as a PTUM prediction. The initial state comes from the quantum
  vacuum; the nonlinear evolution is classical-statistical, and exact commutators are not required
  step by step.
- **D2 (Gate 6).** `Γ_ψ` derived from operators, with a log scan bounded below by
  `H_BBN/H_end = 2.75e-36` (verified here: `g_*=10.75`, `T=5 MeV` gives `H=1.11e-23 GeV`).
  `g_*(T)` temperature dependent; `T_reh` computed, not chosen; four targets kept separate.
- **D3 (Gate 7).** The proxy fluid is the ψ quartic condensate; `w=1/3, c_s²=1/3, σ=0` are
  measurement targets. `c_s²` must come from perturbations and `σ` from the full stress tensor.

The acceptance matrix now cites these decisions in the Gate 5/6/7 cells. **No verdict changed** —
the wording says explicitly that the decision fixes what must be computed.

### 11.1 `ptum_vacuum_ensemble.py` (+11 tests) — first Gate 5 component

The ensemble generator that D1.4 step 3 requires. For a real field on a periodic box it draws
`(ψ, ψ̇)` with the **symmetrized** vacuum covariance, per mode:

```
<|ψ_k|²> = |u_k|²,   <|ψ̇_k|²> = |u̇_k|²,   Re<ψ_k ψ̇_k^*> = Re(u_k u̇_k^*)
```

with `ψ` and `ψ̇` exactly real. The cross-correlation is carried by a two-stage Gaussian, not
dropped: a non-adiabatic admixture `u̇ = (γ − iω)u` is reproduced at the expected `γ/(2ω)` and is
detectable above 3σ in the infrared modes, so a construction that silently dropped the correlation
would fail the test.

**What is not reproduced, by construction:** the antisymmetric part of the two-point function —
the commutator, i.e. the Wronskian itself. No classical ensemble can carry it; that is the
definition of the classical-statistical approximation, and the module says so in its docstring
rather than implying otherwise.

**Cross-module lock.** The Wronskian convention `u u̇^* − u̇ u^* = i` was derived by hand and then
verified against the actual solver: `ptum_floquet.integrate_expanding_mode` returns
`W(t₀) = 1.000000000000000i` with defect `1.1e-16` at `k = 0.5, 1, 3`. A test now seeds the
ensemble from *those* mode functions and requires the same defect, so a future change to either
side fails loudly instead of silently rescaling the ensemble.

**Guard against a silent failure mode.** `realize_vacuum_ensemble` refuses mode functions whose
Wronskian defect exceeds tolerance. Seeding from a mis-normalized basis would otherwise scale the
entire energy budget without any error surfacing.

**Still missing for Gate 5** (unchanged verdict): wiring the ensemble into
`ptum_twofield_lattice.py`, vacuum subtraction, UV-cutoff and lattice-convergence study of the
ensemble-averaged stress tensor, occupation-number tracking through the tachyonic phase, and the
3D defect-network run with the derived bias. The module also does no evolution and no
renormalization — it produces initial conditions only, and states that in its docstring.

### 11.2 The five Gate 5 steps (same day, in order)

The list at the end of §11.1 was then worked through in sequence. Each step is a module with its
own tests, and each records what it did **not** establish.

| step | module | tests | what it fixed | what it did not |
|---|---|---|---|---|
| 1 | `ptum_lattice_ensemble.py` | 6 | ensemble → lattice units | no evolution, no renormalization |
| 2 | `ptum_lattice_subtraction.py` | 9 | paired vacuum subtraction; cutoff/lattice convergence of the stress | no counterterm, no continuum limit |
| 3 | `ptum_mode_occupation.py` | 8 | what `n_k` means per mode and per lattice mode set | `n_k >> 1` **not** establishable on a ψ=0 background |
| 4 | `ptum_postspinodal_occupation.py` | 8 | backreacted homogeneous background; `n_k` measured after closure | no fragmentation, no spectrum |
| 5 | `ptum_wall_network.py` | 5 | 3D network formation, coarsening, measured `C_wall` | disappearance not simulated |

**Step 1 — unit conversion.** The lattice evolves `s = ψ/ψ₀` in `τ = μt` with dimensionless
wavenumbers, so the physical canonical normalization becomes
`|u_s|² = μ²/(2ψ₀²ω_s)` and the Wronskian target `iμ²/ψ₀²`, not the physical `i/(μψ₀²)`. Two
units slips were caught by the round trip before any physics ran: a missing `μ⁻³` from
`(1/V)Σ_k` over dimensionless `k`, and a mass term evaluated at `mean(ψ)` instead of at the
background `Φ` (a vacuum realization has zero mean, so that silently returned the tachyonic mass).
Seeded ensemble vs analytic mode sum: 0.99806 at 8³, 1.00098 at 16³.

**Step 2 — subtraction is not renormalization.** Paired subtraction (same random numbers, same
grid) removes the lattice zero-point energy exactly: a zero-occupation state subtracts to 0.0. At a
fixed physical box the three behaviours then separate:

| `N` | `k_cut/μ` | bare `ρ` | quadratic `ρ` | quad/continuum | subtracted quartic | quartic share |
|---|---|---|---|---|---|---|
| 8 | 3.14 | 2.02e49 | 1.349e49 | 0.949 | 9.3e46 | 0.7% |
| 16 | 6.28 | 1.01e50 | 1.390e49 | 0.978 | 2.4e47 | 1.7% |
| 24 | 9.42 | 4.30e50 | 1.434e49 | 1.009 | 5.0e47 | 3.3% |
| 32 | 12.57 | 1.30e51 | 1.420e49 | 0.999 | 8.6e47 | 5.7% |

The bare stress grows by 64× with log slopes 2.31, 3.58, 3.85; the **gradient** part reaches 4.02
while the **mass** part only reaches 1.71, so no mass counterterm can cancel it. The quadratic
sector tracks the continuum integral to 5% and its deviation shrinks from 0.051 to 0.0014. The
subtracted **quartic does not settle** — it grows 9.2× (slope 1.9) — because
`<ψ⁴> = 3<ψ²>²` and the vacuum variance diverges, so subtraction leaves a term proportional to it.
A `δλ` counterterm or normal ordering is required and **neither is applied**. This is also why
`w_total` is not quotable while `w_quadratic` is: at `Φ = 1.05Φ_c`, `w_quad = 0.109 ± 0.013`
against a continuum 0.115, and scanning toward `Φ_c` it goes 0.109, 0.235, 0.309, **0.336** for
`m/μ = 2.27, 1.01, 0.45, 0.14` against continuum 0.115, 0.235, 0.305, 0.330. `w = 1/3` is
therefore *measured* as the massless limit of a computed pressure, which is what D3 asked for.

**Step 3 — the validity condition could not be closed, and that is the result.** In PTUM
`m_eff²(Φ_c) = 0` and then runs to `−50.25 μ²` as `Φ → 0`: the waterfall has no stable phase after
the crossing. Measured on `V0 = 1e56`, `start_fraction = 0.01`: spinodal onset coincides with the
threshold crossing, 39% of the window is spinodal, band edge 0.81 μ, and the trajectory never
returns. `n_k` is therefore NaN through the whole growth phase, and at the last instant it is
defined it is 2.6, 3.7, 3.2 for `k = 0.1, 0.3, 0.6` — order one, not `≫1`. What the step does
establish is the squeezing amplitude (3.9e3 at `k = 0.1`), its agreement with the closed-form
spinodal exponent (8.27 vs 8.14), Wronskian preservation per mode (1.3e-9), and — after feeding the
quantum integrator `√λ_k` so both sides solve one equation — 1.6e-10 agreement between the lattice
mode set and the per-mode calculation. At fixed `|k|` the modes instead spread by `e³·⁵` across
directions, the finite-difference dispersion deciding the outcome.

**Step 4 — `n_k ≫ 1` is real, on a bounded band, with an energy check.** With the self-consistent
homogeneous background, the occupation is defined again after the band closes. At first closure
(`start = 1.003Φ_c`, `τ* = 20.4`): `n = 5.8e4, 1.9e4, 3.3e3, 1.1e2, 2.7, 0.081, 0.012` for
`k = 0.1 … 1.0`, band `n ≥ 100` up to `k = 0.45 μ`, modes above `1 μ` unoccupied. The amplified
modes carry `3.9e-6` of the total energy, so the linear treatment is self-consistent *at the moment
it is evaluated*. Evaluating later is not meaningful: the homogeneous `ψ̄` oscillates through the
unstable point, re-opens the band twice per period, and the implied mode energy rises to 0.67 of
the total. That is a homogeneity artefact, recorded as `late_time_artifact`, and it is the
quantitative argument for the 3D nonlinear run. The magnitude is exponentially sensitive: 1.001 vs
1.003 Φ_c moves `n(0.3μ)` from 4.2e6 to 5.8e4, a factor 70, while the inequality survives.

**Step 5 — the network, and why its disappearance cannot be simulated.** `V0 = 1e64`, 16³:
formation at `τ = 1.0`, variance jump 656×, `v = 22.39 μ`, coarsening index `−0.646`, residual/peak
area 0.141, and a **measured** `C_wall = A/H = 0.72`. That last number matters because the existing
benchmark assumes `C_wall = 1`; measured it is within 30% of that, so the assumption is supported
rather than overturned. With `C_wall = 1` the module reproduces the documented benchmark to 0.5%
(tension 9.396e39 vs 9.42809e39 GeV³, `H_dom` 528.2 vs 530.035 GeV, minimum source 7.856e28 vs
7.90130e28 GeV³) — a regression test, not a coincidence.

The leftover requirement is `H_dom = 383 GeV ≫ H_BBN = 1.11e-23 GeV`, so wall domination, not BBN,
sets the bound, and `ΔV_min = 3.6e42 GeV⁴ = 3.6e-22 V0`. **The disappearance itself cannot be
simulated**: annihilation happens at `H_ann/μ ≈ 2.7e-10`, i.e. `ln(H_end/H_ann) ≈ 25` e-folds of
expansion after the transition, whereas the box holds the network over ~1 e-fold. Resolving it
directly would need a comoving dynamic range of order `1e11` between wall thickness and box. The
inequality, with measured `σ` and measured `C_wall`, is therefore the strongest available evidence,
and the residual area density in a periodic box is a bound on `C_wall` rather than a decay.

**Gate 5 verdict: unchanged — NOT MET.** What changed is that the remaining shortfall is now
specific and quantified: step 2 shows the quartic divergence needs a counterterm, step 4 shows
`n_k ≫ 1` holds only on the low-`k` band after closure, and step 5 shows the disappearance is a
bias requirement that no lattice run in this repository can demonstrate. None of those are reasons
to raise the verdict, and none were treated as such.

### 11.3 The bias bound, inverted (Gate 5, step 6)

Step 5 left `ΔV_min = 3.6e42 GeV⁴ = 3.6e-22 V0` and read it as small. That reading
compares the requirement with the potential; it should compare it with what an operator can
deliver, and the answer is different. `ptum_bias_scan.py` (6 tests) inverts the bound:

```
ΔV = 2 ε v,   y_ψ = C_f v_H/(√2 Λ),   ε = y_ψ Δ_T<f̄f>
```

| quantity | measured network | benchmark (`C_wall = 1`) |
|---|---|---|
| required tilt ε | 4.40e28 GeV³ | 7.9e28 GeV³ |
| split scale ΔV^¼ | 4.08e10 GeV | — |
| ε / (λ v³) | 1.40e-11 | 6.49e-11 (documented) |
| ΔV / barrier | 1.11e-10 | — |
| portal coefficient `ψH†H` | 1.45e24 GeV = 4.6e10 × v | — |
| best fermionic (top, T = 1e10) | `y = 5.1e6`, `C = 9.2e17` at `Λ = v` | — |

**The gap is 10.7 orders for the dimension-3 Higgs portal and 18.0 for the dimension-5
fermionic route.** A dimension-3 tadpole needs no `1/Λ` and is the least suppressed candidate the
SM offers; if it misses by ten orders, the fermionic route cannot rescue the mechanism at any
cutoff, since `C ∝ Λ` and `Λ ≥ v`.

**The result is a fork, and the fork is the finding.** If the network only had to disappear before
BBN, `H_ann ≥ 1.11e-23 GeV` would require `ε = 1.7e3 GeV³` — a portal coefficient of 0.055 GeV or
a Yukawa of 3.5e-8, i.e. essentially any explicit breaking at all. Because the scaling estimate
puts wall domination at `H_dom = 383 GeV` with the measured `C_wall = 0.72`, twenty-five orders
earlier, the binding requirement is the domination one and no SM operator meets it with a natural
coefficient. Varying the measured `C_wall` by a factor of ten moves the requirement by ten, against
a gap of ten to thirty orders: the conclusion is not sensitive to the measurement.

**Consequence for D1.** The stated mechanism — derive the Z₂ breaking from the dimension-5
fermion–Higgs operator with Wilson coefficients and renormalized SM VEVs — **does not close**.
Either PTUM carries an explicit Z₂ breaking in the ψ sector at `ΔV ≈ 1e-10` of the barrier, or it
has a wall-domination problem. Neither option is chosen here; the module reports the gap per
operator and states that no Wilson coefficient is derived. Gate 5 therefore remains **NOT MET**,
now with a specific field-theory obstruction named rather than an unspecified benchmark.

An environment note for reproducibility: the sandbox that ran these steps had to be rebuilt
(`python3 -m venv` plus `requirements-ci.txt`, numpy 2.4.6 / scipy 1.17.1 / pytest 9.2.0), and the
virtualenv is outside Git. Suite on the committed head: 432 passed, 3 skipped.

### 11.4 Attempting to close Gate 5 outright (steps 7–9)

The step list ran out with three obstructions named. This section records an attempt to close all
three and assemble a single verdict. **Two close; the third does not, and the reason is physical
rather than numerical. Gate 5 stays NOT MET, now with one blocking criterion instead of three.**

**(a) The quartic: closed by normal ordering.** `ptum_quartic_counterterm.py`. The divergence is a
tadpole. Pairing cancels the pure vacuum quartic but leaves

```
<s^4>_paired - <s^4>_vac = 3 (V - V_0)(V + V_0),
```

and `V + V_0` carries the lattice zero-point variance, which grows like `1/a²`. Normal ordering
against the measured variance, `:s⁴: = s⁴ - 6V₀ s² + 3V₀²`, removes exactly that piece. Fixed
physical box, `N = 8, 16, 24, 32`, 32 realizations:

| N | V₀ | paired quartic | normal-ordered | δλ/λ |
|---|---|---|---|---|
| 8 | 1.36e-2 | 2.49e-4 | 1.55e-4 ± 0.09e-4 | −0.082 |
| 16 | 6.59e-2 | 6.49e-4 | 1.74e-4 ± 0.13e-4 | −0.395 |
| 24 | 1.59e-1 | 1.35e-3 | 1.76e-4 ± 0.14e-4 | −0.952 |
| 32 | 2.89e-1 | 2.16e-3 | 1.51e-4 ± 0.17e-4 | −1.736 |

Log slope in the cutoff: **+1.564** paired, **+0.009** normal-ordered, residual spread 8.2 %. The
counterterm is `δλ = −6λV₀`, `δm² = −3λV₀`, both measured. One honest warning belongs with it: by
32³ the coupling shift exceeds the bare coupling, so the quartic is a strongly cutoff-dependent
operator on these lattices. That is a statement about the discretization, not about the state.

**(b) The classicality: closed to a stated accuracy.** The step-4 module now reports the occupation
weighted by the same `k²ω` the energy integral uses, because the ensemble's validity condition is
about the modes that carry the energy, not about the count. At first closure:

| statistic | value |
|---|---|
| energy-weighted occupation | **45.2** |
| number-weighted occupation | 8.9e3 |
| band fraction with `n_k ≥ 1` | 0.556 |
| classical-statistical error `1/n̄_ρ` | 2.2 % |
| mode energy fraction | 3.86e-6 |

So the ensemble is classical to about 2 % in the modes that matter. It is *not* classical by five
orders, and step 4's threshold of 100 is met by the number-weighted statistic but not by the
energy-weighted one; both are reported and the verdict uses ten with `1/n` as the justification.

**(c) The disappearance: not closable, two attempts recorded.** The solver gained a τ-dependent bias
(`bias_over_mu3` accepts a callable; the default path is unchanged and the step-5 tests still
reproduce bit-identical numbers), so a formed network could be biased after the fact.

*Attempt 1 - freeze then bias.* Network formed to τ = 6, bias ramped in over Δτ = 0.5, run to τ = 20.
At ε = 24 μ³ the area density is **identical to the control to four digits** (0.0238 at τ = 20 for
ε = 0 … 24), while the mean field drifts only to 0.09 ψ₀. A periodic box holds straight walls that
*translate* under a pressure rather than shrink, so area density is blind to the bias by
construction. With the bias switched on from τ = 0 the network is suppressed at ε ≳ 20 μ³, but that
is a formation effect, not annihilation, and conflating the two would be the wrong claim.

*Attempt 2 - an isolated ring.* A closed wall of radius R = 1.0, 1.5, 2.0 μ⁻¹ with a bias applied.
This fails differently: the ring collapses under its own tension at *zero* bias for R ≥ 1.5 μ⁻¹, and
the thin ring at R = 1.0 dissolves into a non-collapsing configuration. A single loop has no bias
threshold, so the experiment cannot calibrate the `ΔV ≳ σH` law.

Both failures are the same physics: the required bias, `ε = 4.4e28 GeV³ = 1.57e-8 μ³`, is eight to
nine orders below the threshold at which a box of this size responds (5–20 μ³), because the law acts on
horizon-scale curvature and the box holds box-scale curvature. The criterion therefore stays
**conditional**, and is labelled so in the verdict object.

**The verdict object.** `ptum_gate5_closure.gate5_closure_verdict` takes the five measured
dictionaries and returns seven checks:

| criterion | status | value |
|---|---|---|
| `network_forms` | PASS | variance jump 656× |
| `network_coarsens` | PASS | index −0.646 |
| `bias_bound_computed` | PASS | domination controls, 3.6e-22 V₀ |
| `disappearance_before_bbn` | PASS (conditional) | `H_ann = 383 GeV`, **58.8 e-folds** above `H_BBN` |
| `quartic_converges` | PASS | slope 0.009 vs 1.564 |
| `classical_occupation` | PASS | n̄_ρ = 45.2 |
| `bias_derivable_from_sm` | **FAIL** | portal 10.7 dex, fermion 18.0 dex |

`verdict = "MET"` iff all seven hold. A test supplies a fabricated viable coefficient and the verdict
flips to MET, which is the check that the function can report both outcomes; a second test asserts
that absent measurements are reported as unsatisfied rather than silently passing.

**Where Gate 5 now stands.** From "Wilson coefficients, `⟨O_SM⟩`, cutoff and thermal history are
unspecified" to a single named failure: **the Standard Model operator inventory cannot supply the
Z₂-breaking tilt**, and this is the *first* criterion in the gate that isolates a model-building
question from a computational one. No lattice run, no counterterm and no better statistics can
change it. Either PTUM carries an explicit breaking in the ψ sector at `≈1e-10` of the barrier, or
the wall-domination problem stands, or the dimension-5 route is dropped from D1 and the gate is
rewritten to say the breaking is an input. Choosing among those three is a physics decision, not a
measurement, and this audit does not make it.

**Correction, same day.** §11.4 said the required bias is "fourteen orders" below the threshold at
which the box responds. That was a units slip: `ε = 4.4e28 GeV³` is `1.57e-8 μ³` with
`μ = 1.41e12 GeV`, not `4.4e-11 μ³` (which is the value of the *dimensionless* ratio
`ε/(λ v³)`). Against a response threshold of 5–20 μ³ the shortfall is **eight to nine orders**, and
the sentence has been corrected rather than left standing. Slips #4 and #5 in this programme were
of the same family and are recorded in §11.4's step list: a length computed with an extra factor of
`μ`, and a seed displacement labelled `over_mu` while carrying GeV.

### 11.5 Response to review: statuses, distributions, and the declared breaking

Four points were raised against §11.4, all of them correct, and all four changed the work.

**(a) The error bars were unreadable as reported.** The table quoted `1.55e-4 ± 0.09e-4` and the
prose dropped the exponent, which reads as an uncertainty 500 times the value. The errors are the
standard error of the mean over 32 realizations (sample standard deviation over `√R`), and they are
**6–12 % of the value**: 9.2e-6, 1.3e-5, 1.4e-5, 1.7e-5. The module now returns
`normal_ordered_relative_stderr` and an `uncertainty_definition`, and the constancy test is a
`χ²` against the inverse-variance weighted mean instead of an eyeballed spread:

`weighted mean = 1.6284e-4 ± 6.2e-6`, **`χ²/dof = 0.93`** across `N = 8, 16, 24, 32`.

A `χ²/dof` of 0.93 means the four values are statistically indistinguishable: the scatter is exactly
what the errors predict. That is a stronger statement than the 8.2 % spread and it is the one the
verdict now uses, together with `|slope| < 0.25`. The status remains **PROVISIONAL_PASS**, because
normal ordering against the measured variance is not a renormalization proof: reference-state
dependence, scheme dependence of the finite parts, the interacting time-dependent case and
`δλ/λ = −1.74` at `32³` are all still open, and the last of those says the quartic is strongly
cutoff dependent on these lattices.

**(b) The mean occupation was doing too much work.** It was: the median occupation is **2.74** and
`p10 = 6.7e-4`, so half the tracked grid is not classical at all. What carries the physics is where
the energy sits, and `ptum_postspinodal_occupation` now reports it:

| statistic | value |
|---|---|
| `p10 / p25 / median / p75 / p90` | 6.7e-4 / 0.012 / 2.74 / 3.3e3 / 2.7e4 |
| energy share in `n_k > 1` | **0.9999** |
| energy share in `n_k > 10` | **0.9988** |
| energy share in `n_k > 100` | 0.9988 |
| UV spectral slope (three largest `k`) | −3.51 |
| stability at `τ = 35.2 / 50.2` | share `> 10`: 1.000 / 1.000 |

So 99.9 % of the energy is in modes with `n_k > 10`. The criterion in the verdict is that share,
not `1/n̄`, and `1/n̄` is described as an indicator rather than an error bound for all observables.
Status **PROVISIONAL_PASS**, since mode mixing and rescattering are still absent.

**(c) Two failed experiments are not two independent proofs.** Accepted: both failures trace to the
same box-scale curvature limitation, so they are one diagnosis with two symptoms. The criterion is
renamed `conditional_analytic_disappearance_before_bbn` and its status is **CONDITIONAL**;
`wall_annihilation_under_bias` is its own criterion with status **NOT_VALIDATED**, carrying both
attempts in its value. The verdict can only close if a caller supplies an experiment that watched a
formed network vanish, and a test fabricates exactly that to prove the object can return MET.

**(d) The breaking is now declared, not derived.** `ptum_explicit_breaking.py` implements
`V_total = V_PTUM − ε_ψ ψ` with `ε_ψ` a phenomenological parameter and runs the six checks:

| check | result |
|---|---|
| minima | `ΔV = 2εv` to 1e-6; minimum shift `7.0e-12` of `v`; `+` well favoured |
| stability | barrier survives; `ε/ε_max = 3.6e-11`, with `ε_max = 1.217e39 GeV³` and death confirmed at `1.01 ε_max` |
| spinodal | growth rate `7.089 μ` unchanged; unstable-point displacement `9.9e-8` of the seed |
| radiative | **no additive one-loop correction** (`V_1'` is odd); `δm²/m²`, `δλ/λ` leading-log only, scope labelled |
| BBN | `H_ann = 295.2 GeV`, 58.5 e-folds above `H_BBN`, `ε/ε_min = 2.7e25` |
| cross-check | tension and `H_ann` agree with `ptum_domain_wall_bias` to machine precision |

The dimensionless ratios are the honest way to state the size, and they differ by orders from the
"1e-10 of the barrier" phrasing: `ΔV/V_barrier = 1.11e-10`, but `ε/(λ v³) = 1.39e-11`,
`ε/ε_max = 3.61e-11` and `ε/m³ = 4.40e-11`.

**The verdict object, rewritten with the agreed vocabulary** (`ptum_gate5_closure`, now schema v2):
`PASS` ×3, `PROVISIONAL_PASS` ×2, `CONDITIONAL` ×1, `NOT_VALIDATED` ×1, `FAIL` ×1, `DECLARED` ×1.
`blocking_criteria = [conditional_analytic_disappearance_before_bbn, wall_annihilation_under_bias]`
and `blocking_criteria_under_original_claim` additionally holds `sm_derived_bias` and
`explicit_z2_breaking_declared`. **Gate 5 remains NOT MET**, and the SM-derivation failure stops
blocking only because the claim was weakened — which the object states in words rather than by
dropping the row.

**One bug worth recording.** The distribution code used `for fraction in (0.25, 0.5)`, which rebound
the name holding the mode energy fraction and silently set it to 0.5. The energy-budget test caught
it immediately; the loop variable is now `span_fraction` and the reason is in a comment. Suite
432 → 454 passed, 3 skipped.

### 11.6 The last two gaps: running of the bias, and the box limitation measured

The review left two items open: radiative stability beyond a one-loop assertion, and a quantitative
statement of what the annihilation experiment would need. Both are now computed.

**(i) The bias at one loop: the ratio does not run, and that is an invariance.** `ptum_bias_rge.py`.
A linear term is the field operator itself, so `ε₀ = Z_ψ^{-1/2} ε` and
`γ_ε = −γ_ψ/2`; in a quartic theory `γ_ψ` vanishes at one loop, so `dε/d ln μ = 0` and the leading
correction is second order. With `β(λ) = 18λ²/16π²` and `β(m²) = 6λm²/16π²` (vertex `6λ`), the two
are related by `d ln m²/d ln λ = 1/3`, which makes

`X = ε/(λ v³)`, with `λ v³ ~ λ^{1/2}`, **one-loop invariant**.

| μ (GeV) | λ | v (GeV) | X | `H_ann` (GeV) |
|---|---|---|---|---|
| 3.16e13 | 0.100000 | 3.1600e13 | 1.39441302e-11 | 295.59 |
| 2.15e15 | 0.105055 | 3.1085e13 | 1.39441302e-11 | 298.03 |
| 1.47e17 | 0.110649 | 3.0552e13 | 1.39441302e-11 | 300.61 |
| 1.00e19 | 0.116872 | 3.0000e13 | 1.39441302e-11 | 303.37 |

Drifts over 12.6 e-folds: `λ` **+16.9 %**, `v` **−5.1 %**, `X` **2.2e-16** (machine precision),
`H_ann` **+2.63 %**. The annihilation margin is 58.5 e-folds, so the running moves it by 1.5
e-folds of the margin — irrelevant, and now measured rather than asserted. The integrator is checked
against the closed form to 3.6e-16 so the invariance is not an artefact of one code path. Two-loop
size `(λ/16π²)² = 4.0e-7`, reported and uncomputed; no finite-scheme matching to a lattice
observable. **Status of the radiative item: closed at one loop, open at two, and labelled so.**

**(ii) Why this box cannot show the disappearance, in numbers.** `ptum_network_scale_audit.py` runs
the same lattice as step 5 but keeps `a(τ)`, which `run_wall_network` discards, and measures the
three ratios that decide whether a box can stand in for the cosmology:

| quantity | initial | final |
|---|---|---|
| `H ξ` (wall thickness `ξ = 0.141 μ⁻¹`) | 0.346 | 0.0046 |
| `a L H` (box in Hubble radii) | 19.6 | 5.54 |
| `σ/(v a L)` (bias box curvature can overcome) | 18.7 μ³ | 0.886 μ³ |
| expansion achieved | 1 | **21.1** |

The scaling window needs `H ξ < 0.1` **and** `0.3 ≤ a L H ≤ 3`. The first holds from `τ = 1`; the
second never does — **zero entries**. That is the frozen-network result stated as a measurement
instead of an explanation: the box is always more than five Hubble radii across, so its walls are
superhorizon and translate under a pressure instead of shrinking.

The shortfall then has two numbers, both asserted in the tests so that a future run which changes
them breaks the claim rather than the documentation:

* **7.75 orders** between the bias box curvature can deliver (0.886 μ³) and the required tilt
  (1.57e-8 μ³);
* **17.8 e-folds** of expansion between what the run achieved (21.1) and what would close the gap
  (1.19e9).

What this does *not* say is that a cosmological network cannot disappear. The policy block refuses
that phrasing explicitly (`cosmological_impossibility_claimed: False`,
`box_limitation_measured: True`), and a test enforces it. It says that this box cannot be made to
demonstrate it, and how far away the demonstration is.

**Where the two items leave Gate 5.** Unchanged: **NOT MET**, blocking on the conditional analytic
disappearance and the unvalidated annihilation. What changed is the quality of the record: the
declared parameter now has a one-loop running analysis with an invariance at its centre, and the
experiment that remains undone has a stated cost of eighteen e-folds. Suite 454 → 464 passed, 3
skipped.

### 11.7 Retraction: the network does not coarsen, and `C_wall` was never measured

Chasing the remaining gap turned up a wrong reading of step 5. Both claims built on it are withdrawn.

**What was claimed.** That the area density falls as a power law (index −0.646), that this is the
coarsening of the network, and that the measured `C_wall = A/H = 0.72` corroborates the conservative
`C_wall = 1` benchmark.

**What is measured.** Two independent diagnostics in `ptum_network_diagnostics.py`:

| diagnostic | value |
|---|---|
| log slope of the area, `d ln A/d ln τ` | **−0.6533** |
| log slope of the expansion, `d ln a/d ln τ` | **+0.6525** |
| log slope of the *scaled* area, `d ln(A a)/d ln τ` | −0.00085 |
| relative drift of `A a` over the run | **0.2 %** |
| sign-change fraction along all three axes | **0.4305013020833333** at every time after formation |
| relative drift of the sign structure | **0.0** |

The area slope is the expansion exponent with a minus sign. The comoving area `A a` is constant. The
sign structure — the only thing that could show domains merging — does not move at all: not slowly,
identically, to sixteen digits. The run is a **frozen superhorizon network diluting as `1/a`**, and
the `−0.646` index was never a coarsening measurement.

**Why it freezes.** `a L H` runs 19.6 → 5.5 over τ ∈ [0, 20] and, in an extended probe to τ = 60,
only reaches 3.86 asymptotically — **the scaling window `0.3 ≤ a L H ≤ 3` is never entered**, at any
duration. A wall cannot cross a box that is five Hubble radii wide within a Hubble time, so nothing
can merge. This is the failed-annihilation obstruction seen from the other side: the same superhorizon
geometry that prevents annihilation also prevents coarsening, so the two failures are one fact.

**What follows for `C_wall`.** `C_wall = A/H` is a scaling coefficient only for a scaling network.
Here it is the ratio of a frozen configuration's area density to `H`, and it neither supports nor
overturns the benchmark. `bbn_bias_requirement` therefore now defaults to the conservative **1.0** with
`coefficient_source = "conservative benchmark: the measured A/H belongs to a frozen superhorizon
network and is not a scaling coefficient"`, and the numbers return to the documented ones:
`σ = 9.36e39 GeV³`, `ΔV = 4.968e42 GeV⁴ = 4.97e-22 V0`, `H_dom = 528.5 GeV` against the published
530.035, the difference being the measured VEV.

**Verdict change.** `network_coarsens` moves from **PASS** to **FAIL**, with both slopes and the
sign-structure drift in its value. Blocking is now three items:

`conditional_analytic_disappearance_before_bbn`, `wall_annihilation_under_bias`, `network_coarsens`.

Gate 5 remains **NOT MET**, and the correction makes the answer *worse*, which is the point: a gate
that closes on a misread diagnostic is not closed. Two tests were rewritten to assert dilution rather
than coarsening, and a third asserts that fabricating an annihilation experiment alone no longer
closes the gate — the coarsening criterion now blocks independently.

**How the error survived.** The coarea measure is a *physical* area density in an expanding box, so
`A ∝ 1/a` produces exactly the negative slope that coarsening would. One diagnostic cannot separate
them, and no second diagnostic was run. The extension to τ = 60 was what forced the question: a
network that coarsens should keep coarsening, and this one stopped moving while its area kept falling.
