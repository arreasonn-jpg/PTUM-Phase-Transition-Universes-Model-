# PARTICLE_NUMBER_OBSERVABLE_AUDIT_v2.2

**Package:** PTUM v2.2 — UV divergence attribution and particle-number observable audit
**Section:** §5 (three objects, kept distinct) and §6 (independent estimators)
**Evidence:** `INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json`, `raw/estimator_comparison_raw.json`,
`UV_ASYMPTOTIC_DERIVATION_v2.2.json`, `INITIAL_STATE_SENSITIVITY_v2.2.json`
**Boundaries:** Gate 5 NOT MET · Stage-5 CLOSED · Maturity 87.5 % HOLD (Δ0.0)

---

## 1. The question, stated precisely

v2.1 computed "the particle number" with an adiabatic-2 reference and found `n_k ∼ k^{-2.104}` and a
mode sum `a³n` that kept growing with the cutoff. Two questions were collapsed into one:

1. *Is there a cutoff-independent number?* (a UV question)
2. *Is that number the occupation of any well-defined Fock space?* (an observable question)

They have different answers, and the second one is the answer PTUM needs. This audit separates the
three objects that have been called "the particle number".

## 2. The three objects

| object | definition | UV requirement | status in v2.2 |
|---|---|---|---|
| **A. Renormalised stress tensor** `T_μν` | classical stress tensor with the mode sum subtracted at adiabatic order 4 and the counterterms absorbed | four derivatives of the background; the quartic, quadratic and logarithmic divergences must all be removed | **partial**: order-4 subtraction implemented (`reference_w4_final`), finite part measured, **no stable value found** (§5 below) |
| **B. Instantaneous particle number** `n_k(W)` | `n_k = \|x'\|²/(2W) + W\|x\|²/2 − 1/2` for a chosen reference `W` | none — exists for every `W`, which is exactly why it is not an observable | **this is what v2.1 measured** |
| **C. Asymptotic particle number** `\|β\|²` | `β` w.r.t. the out-vacuum; defined only if the history has an asymptotically static out-region | requires the future to be static; otherwise no out-Fock-space exists | **constructed for smoothed histories only, as a diagnostic** |

Object **B** is a property of a *state* and a *reference frequency*, not of the field theory. There is
no theorem that makes `B` cutoff-independent, and no counterterm that removes a physical occupation.
The v2.1 report treated `B` as if it were `C`; that is the category error this audit removes.

## 3. Which observable is adiabatic-2 valid for?

Adiabatic-2 (`W₂ = ω + a₁`) is:

* **valid** as a reference for object **B** — it defines a state-dependent instantaneous number that
  is accurate to `O((H/ω)²)`;
* **valid** as the initial-vacuum preparation inside a window — it is exactly the state v2.1 started
  from;
* **not valid** for object **A**: the subtraction must be carried to the order that cancels all
  divergences in four dimensions (order 4), otherwise the residual is cutoff dependent;
* **not valid** for object **C**: `C` requires the out-vacuum, and adiabatic-2 with the *in-window*
  `H` and `Ḣ` is not the out-vacuum of any static future.

Adiabatic-4 was implemented only as a **controlled comparison**: `W₄` is built from the same closed-
form machinery (`reference_w4_final`), verified against the independent jet-algebra implementation to
`3.5e-14` (§1 of the main report). It is not used to define any quoted number.

## 4. Does raising the adiabatic order remove the tail?

No. At `K = 64`, over the window `[32, 64]`:

| reference | median `k² n_k` | `a³n` |
|---|---|---|
| order 0 (`ω`) | 7.11477e-5 | 0.0152663 |
| order 2 (`W₂`) | 7.11477e-5 | 0.0139848 |
| order 4 (`W₄`) | 7.11474e-5 | 0.0148232 |

The **tail envelope is identical to five digits** across three adiabatic orders (check `E1`). The
integral `a³n` changes by `O(10 %)` because the reference frequency enters the *sum over all k*, but
the tail — the object that diverges — does not move. This is the strongest single statement in the
audit: *the tail is not a truncation artefact of the adiabatic expansion*. Whatever it is, no choice
of adiabatic order removes it.

## 5. Is the energy density UV-finite?

No stable value was obtained. `ρ_χ` with the vacuum piece `W/(2a³)` subtracted, as a function of the
cutoff:

| `K` | order 0 | order 2 | order 4 |
|---|---|---|---|
| 8 | 5.8281e-3 | 4.6630e-3 | 4.6864e-3 |
| 16 | 5.8395e-3 | 4.0361e-3 | 4.0062e-3 |
| 32 | 5.8684e-3 | 3.5032e-3 | 3.3960e-3 |
| 64 | 5.9675e-3 | 3.4330e-3 | 3.1214e-3 |
| 32 → 64 | **+1.7 %** | **−2.0 %** | **−8.1 %** |

No order converges: order 0 drifts up, orders 2 and 4 drift down, and the spread between orders at
`K = 64` is 9 % (2 vs 4) and 42 % (0 vs 2). Check `F5` records this as a **finding that fails**: the
energy density of this state is *not* obtained. **No energy density is quoted from v2.2.**

Two readings are possible and v2.2 does not decide between them: either (i) the state is not
Hadamard, so its stress tensor has a state-dependent divergence that no local counterterm removes, or
(ii) the subtraction of the *truncated mode set* leaves a residual that is itself cutoff dependent.
Both are consistent with everything measured, and distinguishing them requires a point-splitting
calculation that is out of scope here.

## 6. Which terms feed the tail?

From §2's derivation (equation 5 of `UV_ASYMPTOTIC_DERIVATION_v2.2.md`):

```
β₁(k) = -i/(4k) [ ℋ e^{-2ikη} ]_ends + O(k⁻²)
```

* The `k⁻²` in `n_k` comes from the **two ends of the integration interval**, i.e. from `ℋ = aH ≠ 0`
  at the boundaries of the simulated window. It is a *finite-time* term.
* The interaction `2gφ²` does not contribute at this order (it cancels in `ω'/2ω`); the background
  audit's part C measures this directly.
* The adiabatic order of the reference does not contribute (§4 above).
* The initial state contributes to the **amplitude** at the factor-2 level (`INITIAL_STATE_SENSITIVITY`:
  tail envelope 2.34× across admissible preparations, while the integral moves by 0.1 %).

## 7. Is the remainder interpretable after subtraction?

* As object **B**: yes — it is the instantaneous occupation of a specified state in a specified
  reference, and it is a legitimate, reproducible number. It is simply not a prediction.
* As object **C**: only if the history has a static future. §6's smoothed-history test
  (asymptotically static closure) reproduces the instantaneous number to `1.006 / 1.000 / 1.094 /
  1.317` at `k = 8/16/32/64`, so for a history that *is* asymptotically static the number is
  asymptotic. The PTUM window is not such a history, so `C` does not exist for PTUM.
* As object **A**: no — the residual does not converge in the cutoff (§5), so there is no finite
  remainder to interpret.

## 8. Uniqueness of the renormalisation prescription

Two questions hide here.

*For the number (B):* no prescription defines it uniquely, because the number is not a local
quantity. Different valid references `W` give different numbers. This is not a defect of the
prescription; it means the object is definition dependent.

*For the energy (A):* the finite part depends on the subtraction point, on the order, and on the
matching of the counterterms. The measured spread between valid orders at `K = 64` is **9 % (2 vs 4)**
and **42 % (0 vs 2)**; and since no order converges in the cutoff, quoting a spread would suggest a
precision that does not exist. **v2.2 does not apply the prescription at all** — per the standing
rule, a prescription that cannot be defined is not applied.

## 9. The independent-estimator table (§6)

| estimator | formula | validity condition | shares with the reference calculation |
|---|---|---|---|
| adiabatic order 0/2/4 (`E1`) | `n_k(W)` | `W` must be an admissible reference | *the same mode solution* — a consistency statement, not a verification |
| exact `(α,β)` system | `dβ/dz = (ω'/2ω) e^{-2iθ} α` | `β` small enough that the first-order integral converges; exact as an ODE | different formulation of the same physics — validates the implementation |
| first-order integral (`E2`) | equation (2) | `\|β\| ≪ 1`; `ω'/ω²` small | **analytic** — the only item here that shares no code with the mode integrator |
| asymptotic/out-vacuum (§6 part C) | `\|β\|²` w.r.t. a static future | requires an asymptotically static history | different object (C vs B) |
| analytic high-k (§2) | `ℋ²/(16k²)` | `k ≫ aH`, endpoints dominant | **analytic** |

Measured agreements and disagreements:

* `E2` (**passes**): the exact `(α,β)` integrator reproduces the analytic first-order integral to
  **6.6e-4** relative, over `k = 8…64`. The αβ implementation is therefore validated against an
  independent formula.
* `F4` (**fails, deliberately recorded**): the *same* state expressed through the `(α,β)` system
  with reference `ω` and through the mode ODE with `Ω` gives numbers differing by **0.15× to 30×** at
  `k = 8…64`. The cause is structural, not numerical: the mode equation carries `Ω² = ω² + Q`, so
  the two formulations use different reference frequencies and therefore compute **different
  objects**. This is a direct measurement of the definition ambiguity: two formally valid
  "occupations" of the same state differ by more than an order of magnitude at high `k`.
* The smoothed-history test (§6 part C) agrees with the physical-window occupations to 0–32 %.

**Common error sources, stated explicitly:** every item on the list shares the same background
solution, the same spline representation of `a` and `φ`, and the same tolerance settings; the first
three share the same state. Agreement among them is therefore *internal consistency*, never an
independent verification. Only the two analytic entries (`E2`'s reference value and §2's `ℋ²/16k²`)
provide independent support, and both support the *scaling*, not the physical interpretation.

## 10. Bottom line for §5/§6

1. Adiabatic-2 is **adequate** for what it does — define an instantaneous occupation of a state in a
   window — and **inadequate** for what v2.1 wanted — a UV-finite prediction.
2. The tail is not a subtraction artefact (identical at orders 0, 2, 4), not an interaction-switching
   artefact (§4 part C), and not a closure artefact at the `< 2 %` level (`A3`). It **is** an
   endpoint/finite-time term (§2 equation 5) whose amplitude is state dependent at the factor-2 level
   (§3).
3. No energy density is quoted; no renormalisation prescription is applied.
4. Where two valid definitions of the same state disagree by 30×, "the particle number" is not a
   well-defined observable of PTUM. That is the answer §5 was asked for, and it is a negative result
   that is still a scientific result.
