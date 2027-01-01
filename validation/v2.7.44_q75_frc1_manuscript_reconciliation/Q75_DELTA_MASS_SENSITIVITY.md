# Q75 — Renormalized Quantum-Sector Sensitivity to the Free FRC-1 Parameter

Evidence: `Q75_RAW_EVIDENCE/Q75_A4_SENSITIVITY.json`
Code: `code/ptum_q75_engine.py::a4`

## 1. Why there is a parameter at all

A3 established that the finite part of `δm_ψ²` has **no physical anchor** in PTUM
as written. Following the standing rule, **no value is chosen**; the result is
the one-parameter family below. Nothing in this file is presented as a
computed prediction.

## 2. The dimensionless parametrisation

```
c_ψ  ≡  (8 π² / m_ψ²) × (finite part of δm_ψ²)
```

and the two consequences of the same counterterm, which must be applied
together (this is the content of the renormalization condition):

```
m_eff²_ren  =  m_ψ² ( α Φ²/E_th² − 1 + c_ψ )
⟨ψ²⟩_ren    =  ⟨ψ²⟩_ren(c_ψ=0) − c_ψ m_ψ² / (8π²)
```

Natural scale: `m_ψ²/(8π²) = 1.2666 × 10^25 GeV²`, with `m_ψ = 10^13 GeV`.

**Ranges, kept explicitly separate:**

| range | value |
|---|---|
| mathematical scan range | `c_ψ ∈ (−∞, +∞)` |
| physically justified range | **UNKNOWN** |

The scan below is *exploratory only*. No value is selected, and the "physically
justified range" is reported as UNKNOWN rather than guessed.

## 3. Effect on the effective mass and the mode frequency

`c_ψ` enters the conformal mode frequency through `a² δm_ψ²`:

```
P(c_ψ) = P(0) + a² c_ψ m_ψ²/H_*² .
```

Computed on the actual background at `τ = 40`
(`Q75_A0_BACKGROUND.json`: `a = 4.73624`, `|m_eff²| = 9.9813 × 10^25 GeV²`):

* at `kc = 100` the shift is `O(c_ψ a² m_ψ²/H_*²)`, i.e. a relative change of
  `P` that is `≪ 1` for `|c_ψ| ≲ 1` and `O(1)` for `|c_ψ| ~ 10²`;
* the rows are in `Q75_A4_SENSITIVITY.json → frequency_shift_rows`.

## 4. Stability condition — the one real constraint found

`m_eff²_ren < 0` (the tachyonic band that drives the waterfall) requires

```
α Φ²/E_th²  <  1 − c_ψ      ⟺      |Φ| < Φ_c(c_ψ) = (E_th/√α) √(1 − c_ψ) ,   c_ψ < 1 .
```

Therefore:

* **`c_ψ < 1`** — the tachyonic band exists and the waterfall operates;
* **`c_ψ ≥ 1`** — `m_eff²_ren ≥ 0` everywhere. **The tachyonic band and with it
  the entire waterfall/activation mechanism are removed.** PTUM's own reheating
  picture disappears.

This is a **self-consistency bound, not a determination**: it leaves the
half-line `c_ψ < 1` completely free. It is reported because it is real, and it
is *not* used to select a value.

## 5. Effect on `⟨ψ²⟩_ren` and on the bare diagnostic

Relative to the bare variance Q74 reported at `τ = 40`, `k_c ≤ 10³`
(`⟨ψ²⟩_bare = 6.4721 × 10^28 GeV²`, a UV-divergent object quoted only as a
diagnostic):

| `c_ψ` | `Δ⟨ψ²⟩ = −c_ψ m_ψ²/(8π²)` [GeV²] | `Δ/⟨ψ²⟩_bare` |
|---|---|---|
| −10 | +1.2666 × 10^26 | 1.96 × 10^−3 |
| −1 | +1.2666 × 10^25 | 1.96 × 10^−4 |
| 0 | 0 | 0 |
| +1 | −1.2666 × 10^25 | −1.96 × 10^−4 |
| +10 | −1.2666 × 10^26 | −1.96 × 10^−3 |

Two readings, both important:

* **relative to the bare (divergent) variance the shift is tiny.** That is not a
  result about physics: the bare variance is dominated by the quadratic UV
  divergence, which is precisely the object the counterterm cancels.
* **relative to a renormalized variance the shift is `O(1)`** — the two are the
  same size by construction. So any statement about `⟨ψ²⟩_ren` is
  `O(c_ψ)`-ambiguous. This is the quantitative sense in which the model does
  not predict it.

## 6. Effect on `⟨T_μν⟩_ren`

`δm_ψ²` enters `⟨T_μν⟩` through the trace of the ψ stress tensor and through the
shift of `m_eff²` in the mode frequency. Both are `O(c_ψ)`, and both are
degenerate with `(Λ, 1/G, m_ψ²)` in the homogeneous sector (Q75 A2 §4). No
separate observable is produced, so the effect on `⟨T_μν⟩_ren` cannot be
isolated — the statement is **NOT COMPUTABLE** in the same sense as in Q74.

## 7. Sensitivity to the renormalization scale

The choice of `μ` does not change the physics but does change the split between
"counterterm" and "finite part". Q74 T4 records that using `μ = E_th` instead of
`μ = m_ψ` shifts the finite part by

```
(m_ψ²/8π²) ln(E_th²/m_ψ²) = (m_ψ²/8π²) × 6.9 ,
```

i.e. by `6.9` in the `c_ψ` units defined here — an `O(1)` change, and by
construction larger than the `|c_ψ| ≤ 1` "natural" window. That is a statement
about scheme dependence only; it does not pick a value.

## 8. Effect on physical observables

None isolable today. The reason is structural, not numerical: the two
observables PTUM can compute in this sector (`ρ_ψ`, `p_ψ`) contain `⟨ψ²⟩_ren`
only through `λ_ψ⟨ψ²⟩_ren` and `½ṁ_eff²⟨ψ²⟩_ren`; both are degenerate with
renormalizations of `m_ψ²` and `m_eff²`. There is therefore **no observable that
can be used to calibrate `c_ψ`**, which is exactly why A3's anchor #5 is NO.

## 9. Verdicts

| statement | status |
|---|---|
| a one-parameter family in `c_ψ` describes the entire freedom of FRC-1 | **VERIFIED** |
| `c_ψ < 1` is required for the waterfall to exist | **VERIFIED** (derived) |
| the mathematically allowed range is unbounded | **VERIFIED** |
| a physically justified range exists | **UNKNOWN** |
| the shift of `⟨T_μν⟩_ren` is separable from `(Λ, 1/G, m_ψ²)` | **NOT MET** |
| any physical observable calibrates `c_ψ` | **NOT MET** |
| `⟨ψ²⟩_ren` is computable with PTUM as written | **NOT COMPUTABLE** |
| the value of `c_ψ` | **MODEL EXTENSION REQUIRED** (free parameter, deliberately not fixed) |
