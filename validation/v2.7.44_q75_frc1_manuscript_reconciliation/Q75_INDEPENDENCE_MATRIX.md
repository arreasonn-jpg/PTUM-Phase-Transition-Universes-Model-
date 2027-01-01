# Q75 — Independence Matrix

Machine-readable copy: `Q75_INDEPENDENCE_MATRIX.json`
This file is the human-readable summary of which claim is verified *how*.

## Principle

> Running the same code twice is not independent algorithmic validation.

Every Q75 claim is mapped to a verification class. A claim that has no
independent verification is class **E** and is declared, not hidden.

| class | meaning |
|---|---|
| **A** | symbolic derivation (sympy), exact, no numerics |
| **B** | independent numerical implementation — different solver, discretisation or formulation |
| **C** | reproduction of a prior campaign's number with independent code |
| **D** | text / manifest inspection (no computation) |
| **E** | not independently verified (declared) |

## Algorithmic independence of the numerics (class B/C)

| element | Q74 | Q75 |
|---|---|---|
| e-fold background | RK4, fixed step | `solve_ivp` **BDF**, `rtol = 1e-12` |
| `ε_H = 1` endpoint | 40-fold in-step subdivision | `solve_ivp` termination **event** |
| initial `x_i` | 52-fold bisection | **Brent** `brentq` |
| background interpolation | `np.interp` (linear) | **`CubicSpline`** |
| post-endpoint background | fixed-step RK4 on a uniform η grid | **LSODA** with dense output |
| η(τ) inversion | dense-output bisection | spline inversion of the LSODA solution |
| mode ODE | 2nd-order `χ` form, `P(η)` from the ODE state | cubic-spline background, explicit `P(η)`, `DOP853` |
| inflation-era mode | `rtol = 1e-11` | `rtol = 1e-12`, `N_bi` by `brentq` |
| UV asymptote | analytic counterterm inserted by hand | **Neville/Richardson extrapolation** of the exact integrand |
| k-grid | 1 density (61 log points) | **4** densities (61, 31, 121 log; 200 linear) |
| envelope windows | 3 | **5** |
| ODE tolerance | 1 value | 2 values (`1e-11`, `1e-13`) |

**Agreement obtained:** background to the quoted digits; the two Q74 backreaction
diagnostics to `3.2 × 10⁻⁵` and `1.6 × 10⁻⁵`; the tachyonic boundary `k_c(P>0)`
to the quoted digits; the UV `k²` coefficient to `10⁻⁶`–machine precision.

## Claim → class

| claim | class | how |
|---|---|---|
| divergent form of `⟨ψ²⟩`, `⟨T_μν⟩` | A | sympy series of the leading adiabatic integrand |
| `Ω₂`, `Ω₄` are exact WKB solutions | A | verification **by substitution** with formal ε-series division; the test discriminates a 10 % wrong `Ω₄` |
| operator basis `{1,R,R²,R_μν²,ψ²,Rψ²}` | A | `Weyl² = 0` in FRW; Gauss–Bonnet a total derivative |
| **6** independent finite parts (general) / **3** (homogeneous) | A | operator count + the homogeneous combination `δΛ − 3H²δ(1/G)/G` |
| no symmetry / field redefinition reduces the count | A | linearity of the quadratic ψ action |
| FRC-1 has no physical anchor | A+D | seven candidates enumerated and ruled out individually |
| `c_ψ < 1` for the waterfall | A | `m_eff²_ren < 0` solved for `c_ψ` |
| continuity identity and `Q_ψ + Q_Φ = 0` | A | sympy residual **0** |
| `sign(Q_Φ) = sign(Φ Φ̇)` | A | sign factor derived; 5 zero crossings located |
| classical background reproduced | B | BDF/Brent/CubicSpline/LSODA vs RK4/bisection/linear |
| `64.84` and `8.04` reproduced | C | `64.8396`, `8.0448` |
| UV asymptote matches the exact integrand | B | Richardson extrapolation, no analytic counterterm assumed |
| remainder converges | B | 4 grids × 3 cutoffs × 5 windows |
| ODE-tolerance independence | B | `rtol` 1e-11 vs 1e-13, max change `1.4 × 10⁻⁵` |
| Wronskian conservation | B | invariant computed from the dense solution |
| the reported 53-page PDF is PR #36's `main.pdf` | D | SHA256 of the downloaded blob, bit-for-bit |
| default-branch `main.pdf` is built from older source | D | git history + `ModDate` + blob SHAs |
| no branch is canonical | D | diverged lineages, both OPEN |
| the 12 manuscript claims' statuses | D | regex search of `main.tex` with line numbers |
| level-2 / level-3 backreaction | **E** | not independently verifiable — no self-consistent solution exists |
| any physical value of `δm_ψ²` | **E** | deliberately not determined; kept free |

**No Q75 claim is supported only by re-running the same code.**

## Deliberate non-claims (class E, declared)

* the **value** of `c_ψ` / `δm_ψ²`;
* any **renormalized** `⟨ψ²⟩` or `⟨T_μν⟩`;
* a **canonical** manuscript lineage;
* any **level-2 or level-3** backreaction statement;
* any **physical** interpretation of the bare backreaction diagnostics.

## Test result vs physical verification

The engine has 26 checks and the independent test module has 18 tests. **A PASS
is a test result, never a physical verification.** Q75 reports the two
separately (see `Q75_TEST_RESULTS.json`), and no verdict in
`Q75_CHAIN_STATUS_MATRIX.json` was promoted on the strength of a passing test.
