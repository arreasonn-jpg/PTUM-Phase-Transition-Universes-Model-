# Asymptotic-observable audit — v2.3 §4 to §8

*generated 2026-12-25T22:05:37Z from `ASYMPTOTIC_OBSERVABLE_v2.3.json`
(sha256 `f86f66c78e20a127f948dde0d6729e4ac4d2f9d5a3233bda3ea5d4d3913269f6`) and
`G6_G8_PHYSICAL_DECISION_v2.3.json`*

## §4 Is there an asymptotic out-state?

**Class: NO_ASYMPTOTIC_OUT_STATE**

The criteria were fixed before the measurement: an out-state at time *t* requires
ε₁ = |ω̇|/ω² < 0.01, ε₂ = |ω̈|/ω³ < 0.01,
|Q|/ω² < 0.01 and |Δn_k|/n_k <
0.01 sustained over
2.0 time units, with Bogoliubov coefficients independent of
the upper limit of the window.

| epoch | k | median ε₁ | max ε₂ | max &#124;Q&#124;/ω² | relative Δn_k |
|---|---|---|---|---|---|
| early_time | 1 | 4.402e-01 | 8.369e+00 | 3.448e-03 | 6.56e+05 |
| early_time | 4 | 3.378e-02 | 3.381e-02 | 2.180e-04 | 29 |
| early_time | 16 | 3.072e-03 | 1.554e-04 | 1.679e-05 | 0.455 |
| early_time | 64 | 6.502e-04 | 2.052e-06 | 1.080e-06 | 0.136 |
| threshold_crossing | 1 | 3.822e-01 | 9.216e+00 | 3.066e-03 | 7.61 |
| threshold_crossing | 4 | 3.246e-02 | 3.729e-02 | 1.945e-04 | 0.574 |
| threshold_crossing | 16 | 1.960e-03 | 1.666e-04 | 1.234e-05 | 0.128 |
| threshold_crossing | 64 | 5.895e-04 | 1.941e-06 | 7.914e-07 | 0.137 |
| interacting_regime | 1 | 4.745e-01 | 1.072e+01 | 2.778e-03 | 0.484 |
| interacting_regime | 4 | 3.438e-02 | 4.386e-02 | 1.766e-04 | 0.703 |
| interacting_regime | 16 | 2.275e-03 | 1.890e-04 | 1.105e-05 | 0.488 |
| interacting_regime | 64 | 5.563e-04 | 1.865e-06 | 6.933e-07 | 0.144 |
| late_time | 1 | 3.161e-01 | 1.142e+01 | 2.342e-03 | 3.06 |
| late_time | 4 | 2.860e-02 | 4.685e-02 | 1.498e-04 | 0.701 |
| late_time | 16 | 1.990e-03 | 1.995e-04 | 9.379e-06 | 3.37 |
| late_time | 64 | 5.163e-04 | 1.776e-06 | 5.862e-07 | 0.0356 |

Three things are visible in that table and none of them is a tuning artefact.

1. **The adiabatic parameters are k-dependent, not time-dependent.** At the end of the window
   ε₁ = 1.872e-01 at k = 1 and
   5.198e-04 at k = 64: the UV is adiabatic
   everywhere in the late window while the IR never is. The positive/negative-frequency split is
   therefore stable only above k ≈ 7.05.
2. **The interaction never becomes small in the IR.** |Q|/ω² reaches 3.448e-03
   at k = 1, so the adiabatic expansion is not under control there at any epoch.
3. **The occupation does not freeze, even where the mode is adiabatic.** Over the last window the
   median n_k still changes by a factor 3.06
   at k = 1, and above the adiabatic threshold the median relative change is still
   0.261
   with a maximum of
   7.021e+03
   (a mode near the threshold whose occupation is exponentially small).

an out-state does exist for k above about 7 at any *fixed* time: eps1 there is below 1e-2 and the WKB split is stable. What fails is that the occupation of those same modes keeps growing, so the object one would call the out-vacuum is still being populated. The class is therefore NO_ASYMPTOTIC_OUT_STATE for the physical background as integrated, and any out-state quoted at finite time would be a CONDITIONAL object tied to that time

There is no threshold crossing to report on this background: |Q|/ω² aside, the effective mass
μ² = m² + 2gφ² ranges over [0.01, 8.01] and never changes
sign (no crossing).
Because the minimum is positive, no symmetry restoration is possible in this model, and the phrase
"threshold crossing" in the table refers only to the epochs where the background's derivative terms
peak, not to a massless point.

## §5 Endpoint independence

The endpoint coefficient is recomputed analytically and independently of the mode solver:

    β₁(k) = −i/(4k) [ a H e^{−2ikη} ]_ends ,     n_k^endpoint = |β₁|²

| k | 8→16 growth | endpoint fraction at t_end |
|---|---|---|
| 1 | 5.859 | 3.19e-05 |
| 4 | 1.904 | 0.0565 |
| 8 | 9.734 | 0.227 |
| 16 | 1.521 | 0.645 |
| 32 | 0.958 | 0.9 |

Two statements are needed and neither is optional:

* **The window dependence is not an endpoint artefact.** The endpoint estimate *shrinks* by
  15.8 per cent (a factor
  0.8424) when the window is extended from t = 8 to t = 16,
  while the measured occupation grows by the factors in the table above. The growth is accumulated
  production.
* **The endpoint term is not negligible either.** At k ≥ 8 the endpoint fraction is of order unity, so
  the high-k tail is endpoint dominated. The term is reported and preserved; it is never subtracted to
  present the remainder as physical production.

the finite-time estimator loses its dependence on the upper end only if (a) |a H / k| << 1 at *both* ends, so the endpoint term is a pure phase, and (b) dn_k/dt = 0 at the end, so the accumulated part has saturated. Condition (a) alone is not sufficient: at k = 64 it holds and the spectrum is frozen, but at k = 8 it holds too and n_k still grows by a factor 9.7. |a H / k| at the end of the window is 6.550e-01 at k = 1 and 5.117e-04 at k = 64, so the low-k end never satisfies the condition, and the measured growth of n_k with the window is far larger than the endpoint estimate can account for

What actually removes the window dependence is *saturation*, not adiabaticity: the estimator loses its
dependence on the upper end when dn_k/dt = 0 there. On this background that happens only in the
high-k regime where n_k is already tiny, so the window dependence is confined to — and is intrinsic
to — the part of the spectrum where particles are being produced.

## §6 The five quantities, evaluated separately

| quantity | value | why |
|---|---|---|
| 1_instantaneous_particle_number | `{"median_n_k_k1_to_32_at_t_end": 3.751756142422735e-07, "a3n_at_t_end": 0.015266258045891577}` | a finite-time, prescription-dependent diagnostic, not an observable |
| 2_asymptotic_particle_number | `NO_NUMBER` | cannot be formed: section 4 finds NO_ASYMPTOTIC_OUT_STATE |
| 3_renormalised_stress_energy | `NO_NUMBER` | the brief forbids producing a numerical value when the energy density is not computable; it is not computable here |
| 4_renormalised_energy_density | `NO_NUMBER` | the excess-energy ladder of the Hadamard audit shows why: the subtracted energy still grows with the cutoff because the state carries genuine high-k content |
| 5_physical_relic_density | `NO_NUMBER` | G6 stays NOT_AVAILABLE; no relic prediction is issued in v2.3 |

No numerical energy density is produced, because the Hadamard test fails and therefore no
renormalisation prescription exists. That is the brief's instruction and it is also the physically
correct statement: the excess-energy ladder of the Hadamard audit shows the subtracted energy still
growing with the cutoff, because the state carries genuine high-k content. A number here would hide a
divergence behind a cutoff.

## §7 Method comparison and degree of independence

| method | result | shares implementation with | independent of |
|---|---|---|---|
| `adiabatic_number` | finite, state and order dependent | bogoliubov_number | energy_ladder, parametrix |
| `bogoliubov_number` | identical to the adiabatic number at the same order; not a cross-check | adiabatic_number | energy_ladder |
| `asymptotic_out_state_number` | not available: NO_ASYMPTOTIC_OUT_STATE | – | – |
| `hadamard_parametrix_check` | HADAMARD_FAILED for the prepared state; convergent for states of order >= 4 | – | adiabatic_number, bogoliubov_number |
| `renormalised_energy_density` | not available | hadamard_parametrix_check | – |

two genuinely independent routes exist: the algebraic mode deficit (test M) and the cutoff ladder of the excess energy (test T). The adiabatic and Bogoliubov numbers are the same object and are not counted as two. The paramettix ladder and the energy density share the subtraction, so the failure of the latter is not independent evidence about the former

## §8 Decision

**Branch C.** No physically well-defined particle number is obtainable on this background as formulated. Not because no UV definition can be written — section 3 exhibits states that are Hadamard to order 8 and pass the cutoff-ladder test — but because (i) the state actually used in v2.1/v2.2 is measurably not Hadamard, (ii) no asymptotic out-state exists within the integrated window, and (iii) the renormalised energy density therefore has no value.

* why not A: branch A requires an asymptotic particle number defined on a Hadamard state; neither condition holds (`HADAMARD_FAILED`,
  `NO_ASYMPTOTIC_OUT_STATE`).
* why not B alone: branch B described the *finite* object correctly and that part stands: a prescription-dependent finite-time number exists and is reported as such. It cannot be promoted to a physical observable because the two conditions that would make it one — a Hadamard state and an asymptotic region — both fail, so the physical question is answered C, not B
* the branch-B object is retained as an explicitly conditional finite-time number
  (explicitly conditional, never a universal relic prediction, never handed to G8 as verified input).

**Consequences.** G6 relic prediction `NOT_AVAILABLE`; G8 physical relic
chain `OPEN`; nothing is handed to G8
(`None`).

**What is missing, physically.** a Hadamard initial state of adiabatic order >= 4 actually used in the production run, with its fourth-order subtraction implemented; a background whose history is static or adiabatic at both ends, so that an out-vacuum exists and the Bogoliubov coefficients are window independent; a renormalisation prescription for the energy density with fixed finite parts (once the Hadamard state exists) and a demonstration that the produced spectrum is integrable against the geometric counterterms; a relic calculation that takes the asymptotic number, not the instantaneous one, into the freeze-out equation.

**Gates and maturity.** Gate 5 `NOT MET`, Stage 5 `CLOSED`,
maturity 87.5 % `HOLD` with
Δ = 0.0. v2.3 is a negative/diagnostic result. A failed Hadamard test, a null out-state search and a withdrawn hypothesis earn no gate or maturity credit

**Benchmark.** Ω h² = 0.12 was not used as an input or a target, no parameter was fitted, and no
external input (ω_res, m_χ, Wilson coefficients) entered any v2.3 computation.

## Final principle

A finite particle number is not thereby unique; a Hadamard initial state is not thereby an asymptotic
out-state; an out-state is not thereby a validated relic chain. v2.3 shows that the first link fails
and that the second is absent, and leaves both gaps explicit.
