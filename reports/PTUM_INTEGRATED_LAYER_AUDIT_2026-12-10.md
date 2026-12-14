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
