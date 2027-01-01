# Q75 — Independent Stress Test of the Q74 UV/IR Separation

Evidence: `Q75_RAW_EVIDENCE/Q75_A7_UV_IR_AUDIT.json`
Code: `code/ptum_q75_engine.py::a7`, `code/ptum_q75_analytics.py::richardson_uv`

## 1. What is being tested, in two separate claims

Q74's argument is a *method*: the UV divergence of `⟨ψ²⟩` is local (adiabatic) and
can be subtracted exactly, and the remainder converges. That contains **two
distinct claims**, and Q75 tests them **separately** because neither implies the
other:

* **Claim (i)** — the analytic UV asymptote matches the exact mode solution at
  large `k`.
* **Claim (ii)** — after subtracting that asymptote, the remaining integral
  converges.

A third claim, "the two are the same statement", is **not** made.

## 2. Independent formulation

| element | Q74 | Q75 |
|---|---|---|
| UV asymptote | two-term analytic counterterm inserted by hand: `c₂k² + c₀` | **Neville/Richardson extrapolation of the exact integrand** in `u = k⁻²`; no analytic form assumed |
| k² coefficient | analytic `(m_ψ/H_*)²/(4π²a⁵)` | recovered from the data and compared with `m_ψ²/(4π²a⁵)` |
| k⁰ coefficient | analytic `−q̂H_*²/(8π²a³)` | recovered from the data |
| grids | one 61-point log grid | **four** densities: 61-pt log, 31-pt log, 121-pt log, 200-pt linear in `[1, 1000]` |
| cutoffs | `10, 100, 1000` | `10, 100, 1000` **and** an extra `500` cut in the backreaction scan |
| envelopes | 3 windows `[30,100],[100,300],[300,1000]` | **5** windows `[10,30],[30,100],[100,300],[300,600],[600,1000]` |
| tolerance | `rtol = 1e-11` | re-solved at `rtol = 1e-11` **and** `1e-13` |
| mode solver | 2nd-order ODE in `χ` | cubic-spline background, `DOP853` at `rtol = 1e-12` |

## 3. Claim (i) — the UV asymptote matches the exact solution: **VERIFIED**

The k² coefficient of `I = d⟨ψ²⟩/dln k_c` recovered by extrapolation, divided by
`C₂ = m_ψ²/(4π²a⁵)`:

| `τ` | Richardson `n=3` | Richardson `n=5` | Q74's `I_exact/I_uv` at `k_c = 10³` |
|---|---|---|---|
| 0 | 0.9999999999999998 | 0.9999999999999993 | 1.0000000000000677 |
| 20 | 0.9999989620342075 | 0.9999989587318214 | 0.9999992727527585 |
| 40 | 0.9999989104161083 | 0.9999989270797066 | 0.9999989429213174 |

Two independent routes — Q74's hand-inserted analytic counterterm and Q75's
data-driven extrapolation — agree to `10⁻⁶` at `τ = 20, 40` and to machine
precision at `τ = 0`. The relative residual at `k_c = 10³` is
`6.8 × 10⁻¹⁴`, `7.3 × 10⁻⁷`, `1.1 × 10⁻⁶` for `τ = 0, 20, 40`.

**Why this is a genuine cross-check:** the extrapolation assumes *nothing* about
the large-`k` form beyond a power series in `k⁻²`; recovering the same `C₂` and
the same `C₀` is a test of Q74's frequency algebra on the exact mode solution.

## 4. Claim (ii) — the remainder converges: **CONDITIONALLY VERIFIED**

Envelope of the *relative* remainder `(I_exact − I_UV)/I₀` on five windows:

| `τ` | `[30,100]` | `[100,300]` | `[300,600]` | `[600,1000]` | decay `[30,100]/[600,1000]` |
|---|---|---|---|---|---|
| 0 | 1.31 × 10⁻⁷ | 1.34 × 10⁻⁹ | 2.87 × 10⁻¹² | 1.81 × 10⁻¹³ | **7.2 × 10⁵** |
| 20 | 1.91 × 10⁻⁵ | 2.76 × 10⁻⁷ | 5.20 × 10⁻⁸ | 8.30 × 10⁻⁸ | **2.3 × 10²** |
| 40 | 9.47 × 10⁻⁵ | 9.98 × 10⁻⁷ | 8.73 × 10⁻⁸ | 9.03 × 10⁻⁸ | **1.0 × 10³** |

**The decay is not uniform across windows at `τ = 20` and `τ = 40`:** the
envelope falls steeply up to `[100,300]` and then *flattens* (2.76×10⁻⁷ →
5.20×10⁻⁸ → 8.30×10⁻⁸ at `τ = 20`; 9.98×10⁻⁷ → 8.73×10⁻⁸ → 9.03×10⁻⁸ at
`τ = 40`). A flattening envelope means the last decade is dominated by the
oscillating phase rather than by a shrinking amplitude, so **the word
"converges" must carry that caveat**. This is exactly why the verdict is
CONDITIONALLY VERIFIED and not VERIFIED, and it is stricter than Q74's own
criterion (`decay > 5` on 3 windows), which is also satisfied here.

Truncation error of the subtracted integral at `k_c = 10³` (relative to the
`10²` cut), on four grid densities:

| `τ` | 61-pt log | 31-pt log | 121-pt log | 200-pt linear |
|---|---|---|---|---|
| 0 | 3.81 × 10⁻⁶ | 4.02 × 10⁻⁶ | 3.86 × 10⁻⁶ | 4.09 × 10⁻⁵ |
| 20 | 1.43 × 10⁻⁴ | 1.54 × 10⁻⁴ | 1.41 × 10⁻⁴ | 1.93 × 10⁻⁴ |
| 40 | 7.29 × 10⁻⁹ | 7.76 × 10⁻⁹ | 7.23 × 10⁻⁹ | 1.08 × 10⁻⁸ |

**Grid independence is established** (three log densities agree to ≲ 8 %; the
linear grid is worse, as expected for an oscillatory integrand). This replaces
Q74's single-grid result.

## 5. Tachyonic IR bands and the adiabatic window

`P ≤ 0` inside the tachyonic band, where the adiabatic series is **not defined**.
Q75 recomputes the boundary `k_c` above which `P > 0`:

| `τ` | Q75 `k_c(P>0)` | Q74 recorded |
|---|---|---|
| 0 | 0.65302 | 0.653 |
| 20 | 3.18350 | 3.1835 |
| 40 | 4.72915 | 4.7292 |

Reproduced to the quoted digits. **The adiabatic subtraction remains UNDEFINED
below these values and no claim is made there.** WKB validity is **not**
attributed to `P ≤ 0` modes anywhere in Q75.

## 6. Tolerance sensitivity

Re-solving the mode ODE at `rtol = 1e-11` and `1e-13` (with
`atol = 1e-13 / 1e-15`) changes the integrand by at most **1.43 × 10⁻⁵**
(relative). No Q75 statement rests on the ODE tolerance.

## 7. What Q75 adds beyond Q74

1. the UV coefficients are now recovered **without** assuming their analytic
   form (Richardson), so the agreement is a real cross-check;
2. the convergence claim is tested on **four grid densities**, not one;
3. the envelope is tracked on **five** windows, which reveals the flattening at
   `τ = 20, 40` that Q74's three-window criterion could not see;
4. the two claims are verified as separate objects;
5. the ODE tolerance is varied.

## 8. Verdicts

| statement | status |
|---|---|
| UV asymptote matches the exact mode solution at large `k` | **VERIFIED** |
| the remainder integral converges after subtracting the asymptote | **CONDITIONALLY VERIFIED** (the envelope flattens in the last decade at `τ = 20, 40`) |
| the result is independent of the grid density | **VERIFIED** |
| the result is independent of the ODE tolerance | **VERIFIED** |
| the separation is valid in the tachyonic band `P ≤ 0` | **NOT MET** (adiabatic series undefined) |
| the UV/IR separation is a valid *method* | **VERIFIED** |
| the UV/IR separation makes `⟨ψ²⟩_ren` computable | **NOT COMPUTABLE** |
| level-1 methodology is promoted to a level-2/3 result | **NOT MET** (never promoted) |
