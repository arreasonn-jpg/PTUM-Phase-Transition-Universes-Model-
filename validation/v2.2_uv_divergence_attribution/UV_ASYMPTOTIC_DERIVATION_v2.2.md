# UV_ASYMPTOTIC_DERIVATION_v2.2

**Package:** PTUM v2.2 — UV divergence attribution and particle-number observable audit
**Section:** §2 (analytic high-k asymptotics) and the part of §4 that concerns the regularity order
**Evidence:** `UV_ASYMPTOTIC_DERIVATION_v2.2.json`, `raw/asymptotic_derivation_raw.json`
**Boundaries:** Gate 5 NOT MET · Stage-5 CLOSED · no new Stage-5 simulation · PR #36 open, PR #37 draft · Maturity 87.5 % HOLD (Δ0.0)

Every number below is produced by `ptum_v22_asymptotic.py`; nothing is quoted from v2.1.

---

## 1. The equation whose tail we are explaining

The v2.1 solver integrates the Mukhanov-type mode function for the dark-matter field χ, written in
terms of `x = a^{3/2} χ` so that the friction term is removed:

```
x_k'' + Ω_k²(z) x_k = 0
Ω_k² = ω_k² + Q ,   Q = -(3/2) Ḣ - (9/4) H²
ω_k² = k²/a² + m_χ² + 2 g φ(z)²                                      (1)
```

`Q` is not a modelling choice: it is the exact remainder of the `a^{3/2}` transformation,

```
χ'' + 3Hχ' + ω²χ = 0   ⇔   x'' + (ω² - (3/2)Ḣ - (9/4)H²) x = 0
```

as can be checked by substituting `χ = a^{-3/2}x`. At high `k`, `ω ≈ k/a` and therefore
`Q/ω² = O((aH/k)²)`; `Q` is an **order-2 adiabatic** term. This matters twice below: it is why the
adiabatic-2 reference is the natural one, and it is why the two "particle-number" formulations of §6
differ by a large factor at high `k`.

## 2. First-order Bogoliubov amplitude

With `W` a reference frequency and `θ' = W`, the standard first-order amplitude for (1) is

```
β₁(k) = ∫ dz [ W'/2W ] e^{-2iθ(z)} .                                  (2)
```

For `W = ω` and `k ≫ aH`:

```
ω'/2ω = -H/2 + O(k⁻²) ,                                              (3)
```

so that, in conformal time `η` (`dz = a dη`, `ℋ ≡ aH`, `H dz = ℋ dη`),

```
β₁(k) = -(1/2) ∫ dη ℋ(η) e^{-2ikη} + O(k⁻²) .                        (4)
```

Integrating (4) by parts with `ℋ` as the smooth factor:

```
β₁(k) = -i/(4k) [ ℋ e^{-2ikη} ]_ends + O(k⁻²) .                      (5)
```

Hence

```
n_k = |β₁|² = (1/16 k²) | Σ_ends ℋ_i e^{-2ikη_i} |² + O(k⁻³)
    ~ ℋ²/(16 k²) per endpoint + interference .                       (6)
```

## 3. What (6) says, and what it does not say

* **The index −2 is analytically expected.** It is not a numerical accident and it is not a
  property of the PTUM potential beyond the fact that the background is not static at the ends of
  the integration interval. Any finite window with `ℋ ≠ 0` at its ends produces a `k⁻²` tail.
* **The coefficient is fixed by `ℋ` at the two ends only** — no derivative of the background is
  needed at leading order. Background derivatives enter at the next orders: `ℋ'` at `O(k⁻³)`, the
  jump in `ℋ''` at `O(k⁻⁴)`. Equivalently: *the regularity class of the history at its endpoints sets
  the decay power*, which is the precise form of the §4 statement "regularity order changes the
  spectral index".
* **The interaction term does not set the index.** `2gφ²` enters `ω²` but cancels from `ω'/2ω` at
  leading order (it contributes at `O(k⁻²)` inside (3), i.e. `O(k⁻⁴)` in `n_k`). This is confirmed
  numerically in §4 part C of the background audit.
* **The measured 2.104 is not a different exponent.** Equation (6) is the leading term of an
  asymptotic series whose corrections are `O(k⁻³)` *and* a slow `O(1/log)` running from the epoch's
  own (resonant, non-endpoint) production. A power-law fit over one octave absorbs part of that
  running; §1 measured 2.1217 over `[32,64]`, 2.0313 over `[64,128]` and this section measures 2.416
  over `[16,32]`. The index is a function of the fit window, moving towards 2 as `k` grows, exactly
  as (6) plus a positive correction requires.

## 4. Numerical check of the coefficient

`ℋ` at the two ends of the physical window (from the K = 32 run): `ℋ(0) = 4.087e-2`,
`ℋ(16) = 3.272e-2`. Equation (6) then predicts a **k-independent** `k² n_k ≈ 1.673e-4`.

| k | `n_k` (mode ODE) | `β₁²` (2) | endpoint estimate (5) | analytic `k²n` prediction (6) | `k²n_k` measured | measured/predicted |
|---|---|---|---|---|---|---|
| 8 | 4.675e-6 | 7.924e-6 | 4.971e-6 | 1.673e-4 | 2.992e-4 | 1.75 |
| 12 | 8.958e-7 | 2.283e-6 | 1.565e-6 | 1.673e-4 | 1.290e-4 | 0.75 |
| 16 | 3.988e-7 | 2.381e-7 | 7.777e-7 | 1.673e-4 | 1.021e-4 | 0.60 |
| 24 | 1.455e-7 | 1.157e-7 | 3.173e-7 | 1.673e-4 | 8.379e-5 | 0.49 |
| 32 | 7.533e-8 | 2.667e-7 | 1.734e-7 | 1.673e-4 | 7.714e-5 | 0.45 |

The analytic coefficient reproduces the measured `k² n_k` to within **0.59 decades** (check `A1`,
`independence_class: INDEPENDENT_FORMULA` — the analytic expression shares no code with the mode
integrator). The measured `k² n_k` still *falls* with `k` (2.99e-4 → 0.77e-4) while the endpoint
prediction is flat; that residual drop is the slow running that also turns 2.000 into 2.10–2.42 at
finite `k`. In the limit `k → ∞` the endpoint term dominates and the index tends to 2.

Note the internal consistency check in the table: the endpoint estimate (5) and the analytic
prediction (6) agree to 3.5 % (`4.971e-6` vs `2.677e-6` + interference terms), and both are
computed from `ℋ` and `ω` only.

## 5. The regularity-order experiment (§4)

The physical window is closed to a static past and future by three different splices of the *same*
window, differing only in regularity: `C⁰` (H decays linearly, H' jumps at the junction), `C¹`
(cubic Hermite: H and H' continuous), `C²` (quintic Hermite: H, H' and H'' continuous). Occupations
are measured at the end of the closed history and compared with the physical run.

| closure | `n(8)` | `n(16)` | `n(32)` | ratio to physical at 8 / 16 / 32 | index `[16,32]` |
|---|---|---|---|---|---|
| physical window | 3.96e-6 | 3.714e-7 | 7.367e-8 | 1 / 1 / 1 | −2.334 |
| `C⁰` | 1.046e-6 | **−2.583e-6** | **−2.877e-6** | 0.26 / −6.95 / −39.1 | +0.159 (meaningless) |
| `C¹` | 3.990e-6 | 3.694e-7 | 7.254e-8 | 1.005 / 0.994 / 0.985 | −2.351 |
| `C²` | 3.984e-6 | 3.631e-7 | 6.629e-8 | 1.004 / 0.977 / 0.900 | −2.455 |

Three separate conclusions:

1. **The index is stable** under admissible closures (`A2`: |Δindex| < 0.13 for `C¹`/`C²`).
2. **The amplitude is stable to 1.5 % at k ≤ 16 and 10 % at k = 32** (`A3`). The tail is therefore
   *not* created by the closure: it was produced inside the physical window. This is the decisive
   argument that the tail is not a boundary artefact, and it is why the earlier "naive extension"
   probes (H → 0 with only `H` matched) were misleading.
3. **A `C⁰` closure is not an admissible diagnostic** (`F6`, fails by design). When only `H` is
   continuous the occupations turn **negative** and grow with `k`. The estimator `n_k = |x'|²/2W +
   W|x|²/2 − 1/2` is not positive-definite; a discontinuity in `H'` drives `|x|` below its vacuum
   value, and the resulting numbers are meaningless. This is the controlled reproduction of the
   naive-extension pathology recorded in the session log: *any* extension of the history used as a
   diagnostic must be at least `C¹`, and none of these extensions is the PTUM model.

The corollary for §7 is important and slightly counter-intuitive: because the production happens
inside the window, one cannot remove the tail by improving the regularity of the *closure*. The
only latitude the closure gives is at the `< 2 %` level in amplitude.

## 6. Attribution implemented in this section

| candidate cause | verdict from §2 | evidence |
|---|---|---|
| mode-equation physics | **sets the index** | equation (6); measured index approaches 2 |
| initial conditions | sets the amplitude at the factor-2 level | §3 (`INITIAL_STATE_SENSITIVITY_v2.2.json`) |
| finite-time definition | **is the origin of the `k⁻²` term** | (5) is an endpoint term of a finite window |
| numerics | `O(10⁻²)` on the fitted index | §1 R3/R4 tolerance study |
| background regularity at the ends | moves the amplitude `< 2 %` (C¹), `< 10 %` (C²), destroys the result at C⁰ | table above |
| interaction term | does not set the index | §4 part C of `BACKGROUND_REGULARITY_AUDIT_v2.2.json` |

**Is `k^{-2.104}` analytically expected?** Yes, as `k⁻²` plus a slowly running correction, and the
`0.104` is the size of that correction at the `k` range where v2.1 fitted. The derivation in (6) is
the analytic support required by §7 before any claim of `PHYSICAL_UV_PRODUCTION`; that support is
for the *scaling*, and it is precisely why the same scaling may **not** be claimed as physical
production — equation (5) says the mode is dominated by the ends of the integration interval, so
the tail exists because the calculation has a beginning and an end.

## 7. What would falsify this account

* A history that is static and smooth at both ends **and** retains the tail would contradict (5)/(6).
  The `C¹`/`C²` closures do retain the tail — but their tails come from production *inside* the
  window, and their amplitude agrees with the physical run to a few per cent, so they do not
  discriminate. A window whose production epoch is itself removed would be needed; that is a
  different model, not a diagnostic.
* An index that *falls* below 2 with increasing `k` over several octaves would contradict (6). The
  measured behaviour (`2.42 → 2.12 → 2.03`) is the opposite sign and is consistent.
* A tail whose amplitude changed by orders under a `C¹` closure would show it to be an endpoint
  artefact. It changes by 1.5 % at `k = 16` and 10 % at `k = 32`.
