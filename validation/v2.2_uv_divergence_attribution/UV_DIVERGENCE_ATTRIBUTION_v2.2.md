# UV_DIVERGENCE_ATTRIBUTION_v2.2

**PTUM v2.2 — UV divergence attribution and particle-number observable audit**

Branch `arena/df1d29e2-ptum-phase-transition-universe`, base `55668f07`.
Gate 5 **NOT MET** · Stage-5 **CLOSED** · no new Stage-5 simulation · PR #36 **OPEN** · PR #37 **DRAFT**
Maturity **87.5 % HOLD, Δ0.0** · no gate advancement claimed · no maturity credit claimed
`Ω h² = 0.12` was not used anywhere: no parameter was fitted, no benchmark appears in any input.

---

## 0. Executive summary

v2.1 measured a tail `n_k ∼ k^{-2.104}` in the PTUM dark-matter spectrum, could not bound it from
above, and certified a lower bound on what the missing high-`k` range would add. v2.2 set out to find
out what that tail *is*, and whether a physically meaningful particle number exists at all.

**Four results, in order of importance.**

1. **The v2.1 inference is withdrawn.** v2.1 could only say "the part of `a³n` beyond
   `k_max = 64` is *at least* 0.0044, because it grows with the cutoff". The first actual
   `k_max = 128` run measures that increment as **3.4915e-4**, i.e. **0.079×** the certified bound
   (F1). The bound was not wrong about divergence — `a³n` does keep growing — but the number quoted
   for it was an extrapolation of a ladder that re-evolved the background at every `k_max`. With one
   fixed background the per-octave increments grow **~2×** (matching the fitted `k^{-2.1}`), not
   ~3.8×. See §1.
2. **The tail is analytically explained as an endpoint term.** For a finite window whose expansion
   rate does not vanish at the ends, the first-order Bogoliubov amplitude is
   `β₁ = -i/(4k)[ℋ e^{-2ikη}]_ends + O(k⁻²)`, hence `n_k ≈ ℋ²/(16k²)`: the index **-2 is expected**,
   and the coefficient is fixed by `ℋ = aH` at the two ends. The analytic coefficient reproduces
   the measured `k² n_k` to within 0.59 decades (A1). The measured 2.10 is -2 plus a slow running,
   not a new exponent. See §2 and `UV_ASYMPTOTIC_DERIVATION_v2.2.md`.
3. **The tail is not an artefact and not production.** It survives adiabatic orders 0, 2 and 4 with
   an unchanged envelope to five digits (E1); it survives resmoothing the history at C¹ and C² with
   a 1.5 % change at `k ≤ 16` (A3); it does not depend on the interaction switching profile
   (index 2.335 → 2.342, B5); and it is produced *inside* the physical window, not by the closure.
   But it is also not physical UV production: its amplitude moves by a factor **2.34** between
   equally admissible adiabatic preparations (F2), and two formally valid definitions of the particle
   number of the same state differ by up to **30×** (F4).
4. **There is no definition-independent particle number in PTUM.** Therefore §8 branch **B** with
   branch C's consequences: the G6 relic prediction is `NOT_AVAILABLE`, the G8 physical relic chain
   stays **OPEN**, and no number is handed to G8 as a verified input.

**Classification (§7):** `FINITE_TIME_DEPENDENT` (established) and `OBSERVABLE_NOT_WELL_DEFINED`
(established); secondary `INITIAL_STATE_DEPENDENT` and `BACKGROUND_REGULARITY_DEPENDENT` in
amplitude only; `NUMERICAL_ARTIFACT`, `INTERACTION_SWITCHING_DEPENDENT` and `PHYSICAL_UV_PRODUCTION`
rejected; the UV status of `ρ_χ` `UNRESOLVED`.

---

## 1. §1 — Reproduction of v2.1

Evidence: `REPRODUCTION_v2.2.json`, `raw/reproduction_raw.json` (sha256 `80b253e2…`→ regenerated,
see the artefact). Everything is read from `G6_UV_CONVERGENCE_CLOSURE_v2.1.json` and the v2.1 raw
spectra; **no threshold was changed**.

| check | what it verifies | result |
|---|---|---|
| R1 | the 41-line v2.1 manifest re-verifies file by file | **pass** |
| R2 | the threshold block hashes to `ace02092…398e`, identical in the artefact, the live module and the expected constant | **pass** |
| R3 | tail index re-fitted from the raw v2.1 spectra: **2.1042719069603497** (order 0), **2.1042621169658813** (order 2), Theil–Sen 2.10115/2.10114; `c = min k²n_k` = 6.8759e-5 vs sealed 6.8768e-5 | **pass** |
| R4 | fresh runs reproduce the v2.1 integrals: `a³n(4)` 0.0151438457 vs 0.0151438451 (4.3e-8); `a³n(64)` 0.015266258 vs 0.015266320 (4.1e-6); index over [64,128] agrees to 8.3e-3 | **pass** |
| R6 | the grid ladder (`linspace(0.05, k_max, …)`) reproduces, and the cutoff scan is checked *separately* from the grid scan | **pass** |
| R7 | the v2.2 integrator reproduces the v2.1 producer run on the same grid | **pass** |
| R8 | at one fixed background the octave increments grow ~2× per octave (`p_eff = 2.156`) | **pass** |
| **F1** | the v2.1 certified lower bound | **fails by design** |

### 1.1 The `k_max = 128` run and the withdrawal

Fresh run, 2560 modes, 95 s:

```
a³n(64)  = 0.015266258
a³n(128) = 0.015615408        increment = 3.4915e-4
v2.1 certified bound           0.004401149
ratio                           0.0793        relative increase of a³n: 2.24 %
index [64,128] = 2.031275     [32,64] = 2.121662     n(128) = 4.05e-9
```

The index *falls towards 2* as `k` grows (2.42 → 2.12 → 2.03), which is what the analytic endpoint
term of §2 predicts. But the magnitude of the "missing tail" quoted in v2.1 is **13× too large**, and
the v2.1 statement that the high-`k` range contributes at least 0.0044 is **withdrawn**
(`UV_CLASSIFICATION_v2.2.json → withdrawn_claims.v21_lower_bound_on_missing_tail`).

**Cause, established numerically.** The v2.1 cutoff ladder re-evolved the background for every
`k_max`, so its increments grew by 3.8–4× per octave:

```
self-consistent (v2.1):  1.30e-3, -2.06e-6, 6.65e-6, 2.65e-5, 9.13e-5     ratios  -3.2, 4.0, 3.4
fixed background:        1.23e-5, 6.16e-6, 6.94e-6, 1.17e-5, 2.23e-5      ratios  0.50,1.13,1.68,1.91
```

`p_eff = 2.156` from the fixed-background ladder agrees with the fitted 2.03–2.12. The tail is
internally consistent; the *ladder* was not. This is the two-channel decomposition of §4: channel **D**
(direct truncation, small and slow) versus channel **B** (backreaction of the added hard modes on the
condensate, which shifts the soft spectrum and hence the whole sum).

A further qualification, measured in §4: the truncation increment is **background dependent**
(2.2e-5 per octave on the self-consistent background, 3.3e-4 on the uncoupled one, F7). A bound
computed on one background cannot be carried to another.

---

## 2. §2 — Analytic high-k asymptotic

Full derivation, its numerical verification and the regularity-order experiment:
**`UV_ASYMPTOTIC_DERIVATION_v2.2.md`** (evidence `UV_ASYMPTOTIC_DERIVATION_v2.2.json`, A1–A3, F6).

In one paragraph. With `x = a^{3/2}χ`, the mode equation is `x'' + Ω²x = 0`,
`Ω² = ω² - (3/2)Ḣ - (9/4)H²`. For `k ≫ aH`, `ω'/2ω = -H/2 + O(k⁻²)`, so in conformal time
`β₁ = -(1/2)∫dη ℋ e^{-2ikη} = -i/(4k)[ℋ e^{-2ikη}]_ends + O(k⁻²)`, giving `n_k ≈ ℋ²/(16k²)`.
**The index -2 is analytically expected and it is an endpoint term**; the coefficient needs no
derivative of the background, `ℋ'` enters at `O(k⁻³)`, and the interaction term cancels at this
order. Numerically the analytic coefficient reproduces `k² n_k` to within **0.59 decades** over
`k = 8…64`, with the measured `k²n_k` still slowly falling while the endpoint prediction is flat —
which is exactly the running that turns 2.000 into the fitted 2.10–2.42.

Attribution: mode-equation physics sets the index; initial conditions set the amplitude at the
factor-2 level; the finite-time definition is the *origin* of the `k⁻²`; numerics contribute at the
`1e-2` level to the fitted index.

---

## 3. §3 — Initial vacuum and its UV admissibility

Evidence: `INITIAL_STATE_SENSITIVITY_v2.2.json`, `raw/initial_state_raw.json`.

Controls (`S3`, `S4`, both **pass**): the seeded `|β| = 1e-3` control responds by 1.10 (expected
1.0 ± 0.5), and the baseline reproduces the uncoupled §4 run.

Findings (declared, both **fail** the declared criteria — they are results, not defects):

* **F2 — the tail envelope moves with the adiabatic order of the preparation.** Median `k²n_k` over
  `[16,32]`: order-2 preparation **3.166e-4**, order-0 **7.700e-5**, order-4 **7.956e-5** → spread
  **2.34×** against a declared state-independence criterion of 1.5×. Over the same three states the
  **integral moves by 0.1 %** (`a³n` 0.015174 / 0.015193 / 0.015184). So: the soft production is
  robust, the UV tail's amplitude is not. That is the signature of a state-dependent UV piece, not of
  a prediction.
* **F3 — the number grows with the window.** `a³n` = 0.00454 (t_end 8), 0.00816 (12), 0.01517 (16),
  0.0841 (20), 0.1312 (24). Re-preparing the state at z = 2, 4, 8 gives 0.00871, 0.00710, 0.01085 —
  the history before the preparation is discarded, so the number remembers how much history it was
  given. A number that depends on the length of the window by a factor 8.6 is a finite-time number.

**Adiabatic order of the initial data.** The preparation used by the physical run is the
adiabatic-2 vacuum (`ic_order=2`), which is accurate to `O((H/ω)²)` — i.e. `O(k⁻²)` at high `k`.
That residual is of exactly the order of the tail itself, which is why the tail's amplitude responds
to the preparation order. Hadamard admissibility would require the state to match the short-distance
Hadamard parametrix to all orders; an adiabatic-2 state does not, and a state whose UV residual is
`O(k⁻²)` in `n_k` is precisely a state with a non-integrable energy. **The v2.1 initial state is not
Hadamard**, and this is the cleanest statement of why the mode sum cannot converge.

**Classification of vacuum-induced UV excitation:** `INITIAL_STATE_DEPENDENT`, amplitude only,
factor 2.3.

---

## 4. §4 — Background regularity and interaction switching

Evidence: `BACKGROUND_REGULARITY_AUDIT_v2.2.json`, `raw/background_regularity_raw.json`.

### 4.1 Boundary audit (B1, pass)

Inside `z ∈ [0,16]` the background solves a smooth ODE: `a(z)`, `φ(z)` are `C^∞`, no piecewise
definition, no event-driven transition, no discontinuity in any derivative. The irregularity is at
the **endpoints of the history**, which is a property of the simulation window and not of the PTUM
equations: `H(0) = 4.087e-2 ≠ 0`, `H(16) = 2.074e-2 ≠ 0`, so both ends of the window contribute the
boundary term of §2 equation (5).

### 4.2 Two-channel decomposition of the cutoff dependence (B2 pass, F7)

| channel | increment 64→128 | fraction of total 4→128 |
|---|---|---|
| **D** direct truncation (one fixed background) | 2.23e-5 | 12.6 % |
| **B** backreaction of the added modes | 4.12e-4 | **87.4 %** |
| total (self-consistent ladder) | 4.72e-4 | 100 % |

The *soft* part of the spectrum itself moves when hard modes are added: `a³n(k ≤ 4)` shifts by
**2.65 %** between `K = 4` and `K = 128`. That shift is channel B, and it is not a truncation of the
sum. This is why the v2.1 ladder grew ~4× per octave while the spectrum only supports ~2×.

`F7` records the qualification: the truncation increment is not background independent
(2.2e-5 vs 3.3e-4 per octave on the two backgrounds).

### 4.3 Interaction switching (B5 pass, F8, F9)

* Ramping the coupling on over 0.5 and 2.0 leaves the index unchanged: 2.335 (abrupt), 2.589 (0.5),
  2.342 (2.0) → the *switching profile* does not set the index.
* With `g = 0` the tail survives with index **1.969** and 0.25× the amplitude (F8). The coupling is
  not a clean control — switching it off changes the expansion history and therefore the endpoint
  coefficient `ℋ` — and the index moving *towards* 2 is what the endpoint picture predicts.
* `F9`: the prescribed `tanh` switch-on diagnostic is **not usable** (no power law for `δ ≤ 0.2`;
  indices 10.9 and 5.6 for `δ = 1, 4`, on a background with `a³n ≈ 0.30–0.34`, twenty times the
  physical value). Its `a³n` column must not be quoted. It is superseded by the closure experiment
  in `UV_ASYMPTOTIC_DERIVATION_v2.2.md`.

### 4.4 Regularity order and the spectral index (the decisive experiment)

Same physical window, three closures differing only in regularity (A2 pass, A3 pass, F6 finding):

| closure | ratio to physical at k=8 / 16 / 32 | index [16,32] |
|---|---|---|
| physical window | 1 / 1 / 1 | −2.334 |
| `C¹` cubic Hermite | 1.005 / 0.994 / 0.985 | −2.351 |
| `C²` quintic Hermite | 1.004 / 0.977 / 0.900 | −2.455 |
| `C⁰` (H only continuous) | 0.26 / **−6.95** / **−39.1** | +0.159 (meaningless) |

Three statements follow, and they are the answer to §4:

1. A `C⁰` closure — the "naive extension" of the earlier probes — **turns the occupations negative**
   and is not an admissible diagnostic. `n_k` is not positive-definite, and a jump in `H'` drives
   `|x|` below its vacuum value.
2. Admissible closures **preserve the tail** to 1.5 % at `k ≤ 16` and 10 % at `k = 32`, with the
   index stable to 0.13. **The tail was produced inside the physical window**, which is why no
   resmoothing of the ends can remove it.
3. Low-regularity histories therefore change the **validity** of the calculation, while the
   amplitude of the tail is only weakly (10 %) sensitive to the regularity class of an admissible
   closure. The dependence on the length of the window (§3, F3) is far stronger — a factor 8.6.

---

## 5. §5 — The three objects, kept distinct

Full audit: **`PARTICLE_NUMBER_OBSERVABLE_AUDIT_v2.2.md`** (evidence
`INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json`).

| object | defines a UV-finite object? | is it an observable of PTUM? |
|---|---|---|
| renormalised `T_μν` (order-4 subtraction) | **no stable value found** (F5) | not established |
| instantaneous `n_k(W)` | no (definition dependent) | **no** — this is what v2.1 measured |
| asymptotic `|β|²` | only for a static future | **no** — PTUM's window has no static future |

Key numbers: raising the adiabatic reference from order 0 to 2 to 4 leaves the tail envelope
identical to five digits (7.11477e-5 / 7.11477e-5 / 7.11474e-5) while moving `a³n` by `O(10 %)`; the
energy density does not converge in the cutoff (`ρ_4`: 4.686e-3 → 4.006e-3 → 3.396e-3 → 3.121e-3 for
`K = 8,16,32,64`, with order 0 drifting *up*), so **no energy density is quoted** and **no
renormalisation prescription is applied**. The spread between valid prescriptions is 9 % (order 2 vs
4) and 42 % (order 0 vs 2) at `K = 64`, but quoting it would suggest a precision that does not exist.

---

## 6. §6 — Independent estimators

| estimator | independence | outcome |
|---|---|---|
| adiabatic order 0 / 2 / 4 on the same mode solution | *not independent* | envelope identical (E1) — consistency only |
| exact `(α,β)` Bogoliubov system vs the analytic first-order integral | different formulation, **analytic reference** | agree to **6.6e-4** (E2, pass) — implementation validated |
| same state through `(α,β)` with reference `ω` vs through the mode ODE with `Ω` | two valid definitions | differ by **0.15×–30×** (F4) — the definition ambiguity, quantified |
| smoothed (asymptotically static) history vs the physical window | different object (asymptotic vs instantaneous) | agree to 1.006 / 1.000 / 1.094 / 1.317 at k = 8/16/32/64 — for a history that *is* static, the number is asymptotic |
| analytic high-k `ℋ²/16k²` | **analytic** | reproduces the coefficient to 0.59 decades (A1) |

Shared error sources are stated in the audit: every route uses the same background, the same spline
representation and the same tolerances. "The same mode solution in a different formula" is not
independent validation, and is not treated as such here.

---

## 7. §7 — Classification

Evidence: `UV_CLASSIFICATION_v2.2.json` (derived by `ptum_v22_classify.py` from the five artefacts;
every label cites the checks and the numbers behind it).

| category | verdict | basis |
|---|---|---|
| **FINITE_TIME_DEPENDENT** | **ESTABLISHED** (primary) | §2 eq. (5); A1; F3 (a³n ×8.6 with window length); F7 |
| **OBSERVABLE_NOT_WELL_DEFINED** | **ESTABLISHED** (primary) | F4 (30× between valid definitions); E1; F5 |
| INITIAL_STATE_DEPENDENT | SECONDARY (amplitude) | F2 (2.34× envelope, 0.1 % integral) |
| BACKGROUND_REGULARITY_DEPENDENT | SECONDARY (amplitude; validity at C⁰) | A2, A3, F6 |
| INTERACTION_SWITCHING_DEPENDENT | REJECTED as origin | B5 (index 2.335→2.342), F8 (g=0: index 1.97, 0.25×) |
| NUMERICAL_ARTIFACT | REJECTED | E1, R4, R7, tolerance study |
| PHYSICAL_UV_PRODUCTION | **NOT SUPPORTED** | analytic account says endpoint term; alternatives not eliminated (they are *established*); amplitude state dependent |
| UNRESOLVED | the UV status of `ρ_χ` | F5: Hadamard failure vs truncated-subtraction residual |

**Why `PHYSICAL_UV_PRODUCTION` is not claimed.** The brief requires analytic asymptotic support *and*
elimination of the alternatives. The analytic support says the opposite of production: the mode is
dominated by the ends of the integration interval. The alternatives are not merely present, they are
established. A power-law fit is not evidence, and an unproven physical claim is never reported as
verified.

---

## 8. §8 — Decision tree

Evidence: `G6_G8_PHYSICAL_DECISION_v2.2.json`.

* **A** (well-defined, cutoff-independent number) — **not reached**. `a³n` grows with `K` at every
  adiabatic order tested, and the analytic endpoint term makes it grow with the window.
* **B** (finite only under a specified definition) — **this is the branch**. A constructible
  definition exists (the instantaneous occupation in a stated reference) but it is prescription
  dependent; it is therefore classified as such and **is not handed to G8 as a verified input**.
* **C** (no UV definition constructible) — not literally reached, but C's consequences apply, because
  B forbids using the number for a prediction.

Consequences, recorded in the decision artefact:

```
G6 relic prediction        NOT_AVAILABLE
G8 physical relic chain    OPEN
input handed to G8         none
gate advancement           none          maturity credit  none
Gate 5                     NOT MET       Stage-5          CLOSED
```

**What would be needed to reach A** (stated, not attempted): a history that is static at both ends,
so that an asymptotic particle number exists and the `k⁻²` endpoint term vanishes; or a
demonstration that the dark-matter field is in a Hadamard state at the epoch of interest, which would
require an initial state matched to the Hadamard parametrix to all adiabatic orders rather than to
order 2. Both are a change of the physical model or of its initial-data definition, and both are
outside the scope of a diagnostic package.

---

## 9. §9 — Evidence, tests and CI

* **Raw data:** `raw/reproduction_raw.json`, `raw/initial_state_raw.json`,
  `raw/background_regularity_raw.json`, `raw/asymptotic_derivation_raw.json`,
  `raw/estimator_comparison_raw.json`.
* **Manifest:** `SHA256_MANIFEST_v2.2.json` — per-file sha256, sizes, roles, the digest of the hash
  list, **and** a byte-for-byte re-verification of all 36 files of the v2.1 package to prove that the
  prior evidence is untouched.
* **Per-run parameters:** every artefact records the run parameters it used (`L.BASE`, tolerances,
  grids, `k` ranges) and the git HEAD at generation.
* **Test independence classes** are attached to every check: `SAME_IMPL`, `INDEPENDENT_IMPL`,
  `INDEPENDENT_FORMULA`, `INDEPENDENT_ANALYTIC`. Certification covers only checks whose class is not
  `SAME_IMPL`-only where an independent route exists; findings that fail are science, not defects.
* **Regression:** the v2.1 suite (`tests/test_ptum_v21_closure.py`, 13 tests) stays green; new v2.2
  tests live in a separate file. Full-suite counts are reported in `REGRESSION_AND_CI_v2.2.md`
  against the historical baselines **526/3**, **513/3** and **687/3**.
* **Sealing:** nothing is sealed until CI is green. PR #36 stays open, PR #37 stays a draft.

---

## 10. Limitations and what would change the conclusion

1. `ρ_χ` has no converged value; whether that is a Hadamard failure or a truncated-subtraction
   residual is **unresolved** here.
2. The tail amplitude's state dependence (2.34×) is measured across three preparations only; a
   four-state or six-state sweep would tighten it, and the non-monotone ordering (order 0 and 4
   agreeing, order 2 apart) is not explained.
3. The closure experiment varies the endpoints only. A window with a genuinely static past *and*
   future around the same physical epoch was not constructed, because that would be a different model.
4. Every number here is a number about a *state in a window*. The report deliberately does not
   promote any of them to a prediction.
