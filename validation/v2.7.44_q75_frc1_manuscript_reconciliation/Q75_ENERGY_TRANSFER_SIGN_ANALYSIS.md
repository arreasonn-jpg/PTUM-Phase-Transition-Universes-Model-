# Q75 — Energy-Exchange Sign Analysis

Evidence: `Q75_RAW_EVIDENCE/Q75_A5_ENERGY_EXCHANGE.json`
Code: `code/ptum_q75_analytics.py::symbolic_energy_exchange`, `code/ptum_q75_engine.py::a5`

## 1. The four notions that must be kept apart

Q75 keeps these four statements separate throughout. Conflating them is the
error this section exists to prevent.

1. **total conservation** — `∇^μ(T_μν^{Φ} + T_μν^{ψ}) = 0`.
2. **intersector exchange** — a current `Q` with `Q_ψ + Q_Φ = 0`.
3. **energy-density decomposition** — how the total is *split* between sectors.
4. **renormalization-condition dependence** — how (3) depends on the free finite
   parts.

## 2. Re-derived from the action

The ψ sector of the PTUM action is

```
L_ψ = −½ (∂ψ)² − ½ m_eff²(Φ) ψ² − (λ_ψ/4) ψ⁴ ,
m_eff²(Φ) = m_ψ² (α Φ²/E_th² − 1) .
```

The mass depends on Φ, so the ψ stress tensor is not separately conserved.
Symbolically (explicit symbols, no `sp.Function`, no undefined `Derivative`):

```
dρ_ψ/dt + 3H(ρ_ψ + p_ψ) = ½ (dm_eff²/dt) ⟨ψ²⟩   (residual 0)
```

and the Φ sector receives exactly the opposite:

```
Q_Φ  =  − ½ (dm_eff²/dt) ⟨ψ²⟩ ,      Q_ψ + Q_Φ = 0  (exactly)
```

With `m_eff² = m_ψ²(αΦ²/E_th² − 1)` this is

```
Q_Φ  =  ½ (dm_eff²/dΦ) Φ̇ ⟨ψ²⟩  =  (m_ψ² α Φ Φ̇ / E_th²) ⟨ψ²⟩ .
```

All of these are in `Q75_A5_ENERGY_EXCHANGE.json` with sympy residual `0`.

**Total conservation alone tells us nothing about the sign** of the intersector
exchange: it only states `Q_ψ + Q_Φ = 0`. Any statement of the form "by
conservation the energy flows from X to Y" is invalid and is not made here.

## 3. The sign, derived

`ψ² ≥ 0` always in the Gaussian (free-field) approximation, and
`m_ψ² α/E_th² > 0` because every coupling is positive. Therefore

```
sign(Q_Φ) = sign( Φ · dΦ/dt ) .
```

**Sign-change threshold:**

```
Q_Φ changes sign  ⇔  Φ dΦ/dt = 0  ⇔  Φ = 0  or  dΦ/dt = 0 .
```

This is a **background** condition, not a parameter condition: the exchange
changes direction exactly when the fuel field crosses zero or turns around. The
engine locates the zero crossings of `Φ(τ)` on the actual background and reports
`5` crossings in `0 ≤ τ ≤ 40`.

**There is no sign-change threshold in `c_ψ` (FRC-1)** unless the renormalized
variance is driven negative. That is the one place the free parameter could in
principle enter: the threshold in the parameter family is

```
⟨ψ²⟩_ren(c_ψ) = 0   ⇔   c_ψ = 8π² ⟨ψ²⟩_ren(0)/m_ψ² ,
```

at which point the exchange direction reverses. Since `⟨ψ²⟩_ren(0)` is itself
not computable, this threshold is not computable either; it is recorded as the
sharpest statement available.

## 4. Dependence on the renormalization condition

A shift of the finite part of `⟨ψ²⟩`,

```
⟨ψ²⟩_ren → ⟨ψ²⟩_ren + C(μ) ,
```

shifts the exchange by

```
ΔQ_Φ = ½ (dm_eff²/dt) C(μ) ,
```

i.e. **always proportional to `dm_eff²/dt`**. Two consequences, both derived:

* the shift **never changes the sign** as long as `⟨ψ²⟩_ren + C(μ) > 0`;
* at any time with `dm_eff²/dt = 0` — including the zero crossings above — the
  exchange **vanishes identically for every value of FRC-1**. This is why the
  direction cannot be inferred from conservation plus a scheme choice.

## 5. Dependence on the decomposition

A constant shift of `ρ_ψ` by a constant `c` leaves the continuity equation
unchanged, since `dc/dt = 0` (recorded symbolically). So the *choice* of
decomposition does not by itself create an exchange. What does depend on the
decomposition is the split of the exchange current between `ψ`, `Φ` and — for the
dimension-five portal — the SM sector: `main.tex` already assigns the
`Φ–ψ` interaction and the `ψ²H†H` portal to `T_ψ^{μν}` explicitly.

## 6. Verdicts

| statement | status |
|---|---|
| `dρ_ψ/dt + 3H(ρ_ψ+p_ψ) = ½(dm_eff²/dt)⟨ψ²⟩` | **VERIFIED** (symbolic residual 0) |
| `Q_ψ + Q_Φ = 0` with one shared action | **VERIFIED** (symbolic residual 0) |
| sign of the exchange is `sign(Φ Φ̇)` and is independent of FRC-1 while `⟨ψ²⟩_ren > 0` | **VERIFIED** |
| a sign-change threshold exists in the background (`Φ Φ̇ = 0`) | **VERIFIED** |
| the sign change can be inferred from total conservation alone | **NOT MET** (invalid inference; not made) |
| the sign at a fixed `τ` is computable numerically | **VERIFIED** (5 zero crossings in `0 ≤ τ ≤ 40`) |
| the magnitude `|Q_Φ|` is computable | **NOT COMPUTABLE** (needs `⟨ψ²⟩_ren`) |
| the threshold `c_ψ = 8π²⟨ψ²⟩_ren(0)/m_ψ²` is computable | **NOT COMPUTABLE** |
