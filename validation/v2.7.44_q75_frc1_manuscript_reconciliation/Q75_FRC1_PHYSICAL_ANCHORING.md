# Q75 — FRC-1 Physical Anchoring: is there a physical anchor for the finite `δm_ψ²`?

Evidence: `Q75_RAW_EVIDENCE/Q75_A3_FRC1_ANCHORING.json`
Code: `code/ptum_q75_engine.py::a3`

## 1. The primary question

Does a **physical condition** fix the finite part of `δm_ψ²`, i.e. the
renormalized value of `⟨ψ²⟩`? Seven candidate anchors were evaluated separately,
each with an explicit reason. Status vocabulary used here: `YES`, `NO`,
`UNKNOWN`.

## 2. The seven candidates

| # | candidate anchor | verdict | reason |
|---|------------------|---------|--------|
| 1 | derivable from the tree action | **NO** | the finite part of a counterterm is not a consequence of the classical action. The action fixes the divergent part (through the mode structure) and the tree parameters `m_ψ, λ_ψ, α`. It does not fix a finite counterterm. |
| 2 | symmetry / Ward identity | **NO** | the only identities in the ψ sector are free-field Gaussianity and diffeomorphism invariance. Neither constrains a dimension-4 finite local term. There is no gauge symmetry in the ψ sector, and the shift symmetry that would protect `ψ²` is explicitly broken by the potential. |
| 3 | physical mass / pole condition | **UNKNOWN** | a pole condition would fix the renormalized `m_ψ²`, but PTUM has no physical particle in the tachyonic (discharge) regime `m_eff² < 0` and no mass measurement. It *is* the natural anchor if a UV completion or a free-particle post-discharge phase existed; PTUM has neither. |
| 4 | UV completion | **NO** | no UV completion is specified. One would fix the finite part — together with FRC-2…FRC-4 — but it is exactly the missing ingredient, not an available anchor. |
| 5 | independent measurement / observational calibration | **NO** | the finite part shifts `⟨ψ²⟩` by a `k`-independent constant and hence `ρ_ψ` by a constant. That combination is degenerate with `(Λ, G, m_ψ²)` and is not separately observable (Q74 T4/FRC-2). PTUM currently predicts no observable in this sector that could be used to calibrate it. |
| 6 | RG invariance of a predicted observable | **NO** | RG invariance fixes the *running* (the logarithmic part) but not the initial condition at `μ`. It relates FRC-1 to FRC-2 and cannot remove either. For an observable that PTUM actually predicted this would be the correct procedure, but no such observable exists in the quantum sector. |
| 7 | genuinely free model parameter | **YES** | with no UV completion and no measurement, the finite part of `δm_ψ²` is a free parameter of the extended model. |

**Count: 1 YES, 5 NO, 1 UNKNOWN.**

## 3. Conclusion — the rule is followed, no number is chosen

Because no candidate anchor is available, **no numerical value is selected for
`δm_ψ²`**. Following the standing rule, the parameter is **kept free** and the
result is reported as a **one-parameter family**
(`Q75_DELTA_MASS_SENSITIVITY.md`).

This is deliberately not a negative result dressed as a positive one: the
honest statement is that the model as written **cannot** predict `⟨ψ²⟩_ren`,
and adding the counterterm `½δm_ψ²ψ²` makes that explicit rather than hiding it.

## 4. The free parameter, defined explicitly

```
c_ψ  ≡  (8 π² / m_ψ²) × (finite part of δm_ψ²)
```

* **why this normalisation.** In the MS-bar convention at `μ = m_ψ`, the finite
  part of `⟨ψ²⟩` is `−(1/8π²) δm_ψ²`. Normalising by `m_ψ²/(8π²)` makes `c_ψ`
  dimensionless and `O(1)` for a natural finite part, i.e. the parameter is
  measured in units of the only fixed mass scale of the sector.
  `m_ψ²/(8π²) = 1.2666 × 10^25 GeV²`.
* **status.** FREE — not fixed, not fitted.
* **mathematical domain.** `c_ψ ∈ (−∞, +∞)`.
* **physically justified domain.** **UNKNOWN.** No argument available to PTUM
  restricts a finite range. `|c_ψ| ≫ 1` would require fine tuning or a UV scale
  far above `m_ψ`; that is a plausibility remark, not a derivation, and it is
  not used to restrict anything.

## 5. What would change the answer

The verdict "free parameter" is conditional on the absence of three things. If
any of them were supplied, FRC-1 would move from **MODEL EXTENSION REQUIRED** to
a determined quantity:

1. a UV completion specifying the threshold matching at `μ ~ M_UV`;
2. a physical, non-tachyonic particle in the ψ sector admitting a pole condition;
3. a predicted observable with an `⟨ψ²⟩`-dependent term that is not degenerate
   with `Λ, G, m_ψ²`.

None of the three exists in PTUM today. Supplying one is research, not a
recalculation.

## 6. Verdicts

| statement | status |
|---|---|
| no symmetry / Ward identity fixes the finite `δm_ψ²` | **VERIFIED** (derived, §2.2) |
| the tree action does not fix the finite `δm_ψ²` | **VERIFIED** (derived, §2.1) |
| the finite `δm_ψ²` is degenerate with `(Λ, G, m_ψ²)` in all current observables | **VERIFIED** (Q74 T4; re-derived in Q75 A5) |
| the finite `δm_ψ²` is a free parameter of the extended model | **VERIFIED** |
| `⟨ψ²⟩_ren` is computable with PTUM as written | **NOT COMPUTABLE** |
| the initial condition of `ξ_ψ(μ)` is definite | **MODEL EXTENSION REQUIRED** |
