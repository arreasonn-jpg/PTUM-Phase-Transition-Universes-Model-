# Q75 — Backreaction Levels and the Reproduction of Q74's Two Diagnostics

Evidence: `Q75_RAW_EVIDENCE/Q75_A6_BACKREACTION.json`
Code: `code/ptum_q75_engine.py::a6`

## 1. What Q74 reported, and how Q75 reproduces it

Q74 T6 reports, at `τ = H_* t = 40` with `k_c ≤ 10³` (in units of `m_ψ`):

```
λ_ψ ⟨ψ²⟩_bare / |m_eff²|  =  64.8417
√⟨ψ²⟩_bare / ψ_min         =   8.0449
```

Q75 recomputes both with a **fully independent** implementation:

| element | Q74 | Q75 |
|---|---|---|
| background | RK4 in e-folds + 40-fold in-step bisection of `ε_H = 1` | `solve_ivp` **BDF** + **Brent** root finding on `N_end(x_i)` |
| background interpolation | linear (`np.interp`) on a uniform grid | `CubicSpline` of the BDF solution |
| post-endpoint background | fixed-step RK4 on a uniform η grid | **LSODA** with dense output |
| mode ODE | 2nd-order 2-component form | **cubic-spline** background + explicit `P(η)` |
| inflation-era mode | `DOP853`, `rtol = 1e-11` | `DOP853`, `rtol = 1e-12`, `N_bi` located by `brentq` |

The **background itself** is reproduced to the quoted digits by the independent
solver: `x_end = 0.986228`, `X_end = −0.57735027`, `h_end = 0.180339`,
`F_* = 0.88813568`, `X_* = −0.02138567`, `x_* = 10.465344`, `N_b = 55.000000`,
and the post-endpoint `a(20) = 3.20233`, `a(40) = 4.73624`, `η(40) = 14.889`.

**A real error was found and fixed during this reproduction, and it is reported
openly.** In the first Q75 attempt the ψ field was propagated with

```
dψ/dN = u′          (WRONG)
```

instead of the correct

```
ψ = χ/a = u e^{−(N − N_end)}   ⟹   dψ/dN = u′ − u .
```

For a super-horizon mode `u′ → u`, so the wrong expression leaves a spurious
`O(u)` kinetic term. It inflated the IR/tachyonic peak of the integrand by a
factor ≈ 2, and produced `λ⟨ψ²⟩/|m_eff²| = 127.26` and `√var/ψ_min = 11.27`
instead of `64.84` and `8.04`. **After the fix the two diagnostics reproduce
Q74.** The error was in Q75's own code, not in Q74.

## 2. Definitions, recorded explicitly

| quantity | definition | value |
|---|---|---|
| `λ_ψ` | `0.1` | — |
| `m_ψ` | `10¹³ GeV` | — |
| `⟨ψ²⟩_bare` | `∫^{k_c} d ln k_c · k_phys³|ψ_k|²/(2π²)`, trapezoid in `ln k_c` | cutoff-dependent |
| `m_eff²` | `m_ψ²(αΦ²/E_th² − 1)` evaluated on the classical background at `τ = 40` | `−9.9813 × 10^25 GeV²` |
| `ψ_min` | `√(|m_eff²_asymptotic|/λ_ψ)` with `m_eff² → −m_ψ²` | `3.1623 × 10^13 GeV` |
| cutoff | `k_c ≤ 10³` in units of `m_ψ` | — |
| time | `τ = H_* t = 40` | — |
| integration | 61-point log grid `k_c ∈ [10⁻³, 10³]` | — |
| units | GeV throughout | — |

## 3. What the two numbers do and do not show

**They show:**

* the perturbative expansion in `λ_ψ` is **not controlled** at `τ = 40`,
  `k_c ≤ 10³` — the ratio `64.8 ≫ 1`;
* the quantum spread exceeds the classical waterfall amplitude `ψ_min` by a
  factor `8`, so the picture "ψ oscillates about the minimum with small
  fluctuations" is **not justified**.

**They do not show:**

* a quantitative resolution of the backreaction — there is no self-consistent
  solution (level 3 below);
* the existence of a new background;
* the stability of a new background;
* any physical prediction: the variance is UV divergent and its renormalized
  value depends on the free `c_ψ` (Q75 A3/A4).

**They are cutoff dependent.** The bare diagnostic moves with `k_c,max` because
the leading term is a quadratic divergence. `Q75_A6_BACKREACTION.json →
cutoff_dependence` records the value at `k_c,max = 10, 100, 500, 1000`; the
spread measures the divergence, not a physical effect. **No renormalized
statement is extracted from it.**

## 4. The three levels — kept strictly separate

| level | what it is | status |
|---|---|---|
| **1** — modes on a fixed background | the mode ODE solved on the classical background | **VERIFIED** (methodology) |
| **2** — perturbative backreaction | the linearized equation with the quantum source; meaningful only if the source is small and `⟨ψ²⟩_ren` exists — **neither holds** | **NOT MET** |
| **3** — self-consistent semiclassical | would need `⟨T_μν⟩_ren` as input; `⟨T_μν⟩_ren` is **NOT COMPUTABLE** | **MODEL EXTENSION REQUIRED** |

**A passing test never promotes level 2 or level 3.** Q75's reproduction of
`64.84` and `8.04` is a *level-1* statement about the reliability of the
perturbative neglect; it does not make the backreaction a solved problem.

## 5. Verdicts

| statement | status |
|---|---|
| Q74's `64.84` and `8.04` are reproduced by an independent implementation | **VERIFIED** |
| the classical background is reproduced independently to the quoted digits | **VERIFIED** |
| perturbative backreaction is under control at `τ = 40` | **NOT MET** |
| the diagnostics are cutoff-independent | **NOT MET** |
| a self-consistent semiclassical solution exists | **MODEL EXTENSION REQUIRED** |
| levels 1/2/3 are kept separate throughout Q73/Q74/Q75 | **VERIFIED** |
