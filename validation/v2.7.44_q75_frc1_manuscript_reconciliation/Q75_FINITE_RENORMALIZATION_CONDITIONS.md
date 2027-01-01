# Q75 — Finite Renormalization Conditions: the derivation of the count

Evidence: `Q75_RAW_EVIDENCE/Q75_A2_FINITE_RENORMALIZATION.json`
Code: `code/ptum_q75_analytics.py::symbolic_freedom_count`, `code/ptum_q75_engine.py::a2`

## 1. The question Q75 was asked to answer without assuming the answer

Q74 listed **four** finite renormalization conditions and called them the complete
set required by the divergences. Q75 does **not** accept "four conditions suffice".
The count is derived here from the operator basis, and the answer is **not four**.

## 2. The operator basis (derived)

The divergent part of the one-loop effective action of the ψ sector in a curved
background can contain only local, generally covariant operators of mass
dimension ≤ 4 built from the metric, the curvature and ψ:

| # | operator | dim | note |
|---|----------|-----|------|
| 1 | `1` (Λ) | 0 | vacuum energy |
| 2 | `R` | 2 | Einstein–Hilbert term, `1/G` |
| 3 | `R²` | 4 | first curvature-squared invariant |
| 4 | `R_μν R^μν` | 4 | second curvature-squared invariant |
| 5 | `ψ²` | 2 | mass counterterm `δm_ψ²` |
| 6 | `R ψ²` | 4 | non-minimal coupling `δξ_ψ` |

Two reductions are used and both are derived, not assumed:

* **`Riem²` is not independent in FRW.** `Riem² = Weyl² + 2 R_μν² − R²/3`, and in
  a spatially flat FRW metric `Weyl² = 0` identically (Q74 T2c, re-verified in
  Q75 `symbolic_freedom_count`). So `Riem²` is replaced by `R_μν²` and `R²`.
* **the Gauss–Bonnet combination is a total derivative in 4 dimensions**, so it
  contributes nothing to the field equations and adds no condition.

That is exactly **six** independent local operators.

## 3. One condition per operator — the freedom count

Each operator in the divergent part carries **one** undetermined finite
coefficient. Imposing a renormalization *scheme* fixes that coefficient; the
divergence itself does not. Hence:

```
number of independent finite renormalization conditions
        = number of independent local operators in the divergent part
        = 6            (general metric / general background)
```

**Q74's four is a grouping of six, not a reduction of the freedom.** The mapping
is:

| Q74 group | counterterm(s) | dimension |
|---|---|---|
| FRC-1 | `δm_ψ²` | 1 operator |
| FRC-2 | `δΛ` and `δ(1/G)` | **2** operators |
| FRC-3 | `δξ_ψ` | 1 operator |
| FRC-4 | `δR²` and `δR_μν²` | **2** operators |

6 counterterms, 4 groups (sizes 1, 1, 2, 2). The grouping is legitimate as
bookkeeping; it must not be quoted as the number of conditions.

## 4. The count on the homogeneous background is three, not six

On a spatially homogeneous background the two metric counterterms are not
separately visible: `δΛ` adds a constant to `⟨T_μν⟩` and `δ(1/G)` adds
`∝ H²`, and the two combine into the **single** combination

```
δΛ − 3 H² δ(1/G)/G
```

(symbolically derived in `symbolic_freedom_count`). The four-derivative
operators give a purely geometric stress-energy that is also degenerate on a
homogeneous background. So the number of conditions **actually needed to close
the homogeneous equations** is **three**:

1. `δm_ψ²` (dimension-2, ψ sector),
2. the single combination `δΛ − 3 H² δ(1/G)/G`,
3. `δξ_ψ`.

**Neither "four" nor "six" is the answer for the homogeneous sector: it is
three.** Both numbers are recorded, with the question they answer, in the JSON.

## 5. Can symmetry, covariance, field redefinition or on-shell equivalence reduce the count?

All four were examined and all four answer **no**:

* **symmetry.** The ψ sector has no gauge symmetry. The only symmetry is
  diffeomorphism invariance, which is *already* what makes the curvature basis
  reducible to six operators (removing the total derivative and identifying
  `Riem²`). No further reduction is available.
* **covariance.** Covariance fixes the *form* of every counterterm. It says
  nothing about its finite coefficient, so it cannot reduce the count.
* **field redefinition.** The quadratic ψ action admits only linear
  redefinitions `ψ → Z ψ`. These rescale the kinetic term and, after
  re-canonicalisation, `m_ψ²` and `λ_ψ`; they do **not** absorb the finite part
  of `⟨ψ²⟩`, which is the contact singularity of a two-point function. A
  non-linear redefinition `ψ → ψ + a ψ³/Λ²` would generate higher-point vertices
  that PTUM does not have, so it is not an equivalence of the model.
  **→ the field-redefinition route does not reduce the count.**
* **on-shell equivalence.** On-shell, a `δm_ψ²` counterterm is equivalent to a
  shift of the Lagrangian mass parameter `m_ψ²`. That relates the counterterm to
  a PTUM parameter — it does not determine its value, and it does not remove the
  freedom.

## 6. Why `ξ_ψ` is needed although it is absent from the tree action

The tree action of PTUM has `ξ_ψ = 0` (minimal coupling);
`Q74_RAW_EVIDENCE/Q74_T1_ACTION_AUDIT.json` records
`xi_psi_present_in_action: false`, and Q75 re-confirms it.

Minimal coupling is **not preserved by renormalization**. The one-loop divergence
of `⟨T_μν⟩` contains `(ξ_ψ − 1/6) R ψ² /(8π² ε)`. Setting `ξ_ψ = 0` at tree
level does not make this vanish; it makes the coefficient `−(1/6)/(8π² ε)`, i.e.
**the counterterm is generated anyway, with a divergent coefficient.** The
renormalized `ξ_ψ(μ)` is a free parameter and its **initial condition cannot be
obtained from the tree action** — only a UV completion or a measurement can fix
it. The renormalization group then determines `ξ_ψ(E)` from that initial value by
a multiplicative running.

## 7. Verdicts (status vocabulary)

| statement | status |
|---|---|
| the divergent form of `⟨ψ²⟩` and `⟨T_μν⟩` is fixed by the action | **VERIFIED** |
| the independent operator basis is `{1, R, R², R_μν², ψ², Rψ²}` (6 operators) | **VERIFIED** |
| the number of independent finite conditions is 6 (general) / 3 (homogeneous) | **VERIFIED** |
| Q74's "four conditions" is a *grouping* of six, not the number of conditions | **VERIFIED** |
| no symmetry / covariance / field redefinition / on-shell argument reduces the count | **VERIFIED** |
| `ξ_ψ` is generated even with `ξ_ψ = 0` at tree level | **VERIFIED** |
| the finite part of any of the six is fixed by PTUM as written | **MODEL EXTENSION REQUIRED** |
| the initial condition of `ξ_ψ(μ)` is derivable from the tree action | **NOT MET** |

A PASS in `Q75_CHECKS.json` is a *test* result. The physical statements above
carry the status vocabulary, and none of them is promoted on the strength of a
passing test.
