# Hadamard state audit — v2.3 §2 and §3

*generated 2026-12-25T22:05:37Z from `INITIAL_STATE_CONSTRUCTION_v2.3.json`
(sha256 `f543cb65eadcd1405af57b541f51d73027d1af440c5ab0c0ae0ac31334646f26`)*

## Verdict

**HADAMARD_FAILED** — for the state actually prepared in v2.1/v2.2, on this background, at the start of
the evolution. This is a *measured violation*, not an unverified condition, and it is not a statement
that PTUM cannot define a Hadamard state: §3 constructs states that pass.

Maturity, gates and the G6/G8 consequence are unchanged by this section; they are decided in
`G6_G8_PHYSICAL_DECISION_v2.3.json`.

## §2.1 What is being tested, and what is not

Two independent statements are kept apart, as the brief requires.

**Test M — the mode residual.** How far is the prepared state from the adiabatic expansion, and with
what power of *k* does that distance fall? The measurement is algebraic: the producer prepares
`x = (2ω)^(-1/2)`, `x' = (-iω - ω'/(2ω))x`, and an adiabatic construction prepares the same
expressions with `W_n` in place of `ω`, so the deficit is a ratio of closed forms and has no
floating-point floor. Measured deficit exponent against order 0 over k ∈ [64, 256]:
**1.999** with
R² = 1
(769 points). A canonical adiabatic
power, and below the order 4 that a four-dimensional Hadamard state requires.

**Test T — the two-point structure.** Does the coincident two-point function, after the adiabatic
expansion of order *n* has been subtracted, converge as the cutoff is raised? This is a statement
about the state as a whole, not about any single mode. It is evaluated in the **energy channel**:

    E_excess(Λ) = ∫^Λ k² dk [ E_k(state) − E_k(adiabatic order 8) ],   E_k = ½(|χ'|² + ω²|χ|²)

at `z = 0`, where no production has accumulated, so the residual is the state alone. The
discriminator is the **last-octave increment**: a convergent integral has increments that shrink
geometrically, a logarithmically divergent one has a plateau, a power divergence has growing
increments. (A first version of this test used pointwise power-law fits of the residual; when the
residual changes sign, as this one does, such a fit returns a meaningless exponent. That version is
replaced, not tuned.)

### Why not the modulus channel

The channel `|χ_k|² − |χ_k^(n)|²` was tested first and **cannot certify a Hadamard state here**. For
the producer's state it equals the closed form

    |χ_k|² − |χ_k^(n)|² = (W_n − ω) / (2 ω W_n)

exactly (verified to all printed digits at k = 8, 16, 32), and it is *convergent for every state
examined*, including the producer — the order-8 value falls as k^(-2.49). A convergent modulus does
not imply a convergent energy, so the channel is reported and excluded from the certification.

## §2.2 The measurement

| state | verdict | min &#124;increment&#124; above Λ=32 | max &#124;increment&#124; above Λ=32 | plateau flatness |
|---|---|---|---|---|
| `producer_v21_v22` | log_divergent | 1.026e-04 | 1.078e-04 | 1.05 |
| `adiabatic_0` | log_divergent | 4.366e-05 | 5.148e-05 | 1.18 |
| `adiabatic_2` | converged | 1.731e-09 | 5.761e-07 | 333 |
| `adiabatic_4` | converged | 3.305e-11 | 4.898e-09 | 148 |
| `adiabatic_6` | converged | 0.000e+00 | 1.610e-10 | – |
| `adiabatic_8` | identically_zero | 0.000e+00 | 0.000e+00 | – |

The producer's per-octave increment stops decaying at 1.026e-04
and stays there through four octaves (Λ = 32 → 512), so its excess energy grows as `log Λ`. The
order-4 and order-6 states — *different* from the order-8 subtraction used in the test, so neither
convergence is trivial — sit at
4.898e-09 and
1.610e-10, three to four orders of magnitude below the
producer's plateau. The order-8 state's identically zero residual is **trivial** and is not counted as
evidence.

Statistical controls, both passing:

* **T3, analytic**: the leading coincidence divergence `∫ k² dk /(2a³ω) ~ Λ²/(4a²)` is reproduced
  from the local geometry alone, fitted exponent **2.051**
  against the analytic 2.0. The subtraction machinery is therefore sound.
* **M1, identity**: the producer's data equal `ic_from_reference(k, a, H, ω, ω')` to
  0.000e+00
  relative deviation, which is what "the state matches order 0" means concretely.

| check | result | independence |
|---|---|---|
| `M1_the_producer_state_is_the_order_0_construction` | PASS | – |
| `M2_the_deficit_is_a_canonical_adiabatic_power` | PASS | – |
| `M3_the_matched_order_is_below_the_Hadamard_requirement` | PASS | – |
| `T1_the_state_alone_leaves_a_non_converging_excess_energy` | PASS | – |
| `T2_the_test_discriminates_and_places_the_requirement_at_order_4` | PASS | – |
| `T3_the_leading_divergence_scales_as_the_local_geometry_predicts` | PASS | – |
| `S1_the_states_are_related_by_unit_norm_bogoliubov_transformations` | PASS | – |
| `S2_the_tail_amplitude_follows_the_state_even_among_Hadamard_states` | PASS | – |

## §2.3 Why `HADAMARD_FAILED` and not `HADAMARD_NOT_CONFIRMED`

The four classes were kept apart as required. `HADAMARD_FAILED` needs a positive measurement of a
violation at short distance, and both tests give one: the deficit exponent is 2.00 with R² = 1.000,
and the excess energy is log divergent at `z = 0`, where no production can contribute, with a plateau
that is stable over four octaves and more than three orders of magnitude above two independent
convergent controls. `HADAMARD_NOT_CONFIRMED` would be the honest class if the criterion could not be
settled with the available tools; it can be settled here.

`UNRESOLVED` is not used, and neither is `HADAMARD_CONFIRMED`: a state that matches the expansion to
order 0 does not satisfy the Hadamard condition in four dimensions, whatever its numerical smoothness.
Numerical smoothness is not admissibility — the order-0 state in the table is perfectly smooth and
fails.

## §3 Controlled construction of Hadamard states

Five adiabatic states (orders 0, 2, 4, 6, 8) are built from the same background, plus one
Bogoliubov-squeezed member of the order-8 class, which is Hadamard because a Bogoliubov transform of a
Hadamard state is Hadamard. The high-k conditions a vacuum must satisfy are then:

1. the amplitude must equal `(2 W_n)^(-1/2) a^(-3/2)` with `W_n` the n-th adiabatic frequency, for all
   n ≤ 4 (not just for one n);
2. the derivative data must equal `(-i W_n − (3/2)H − W_n'/(2W_n)) χ`;
3. the difference from the exact solution must fall faster than `k^(-4)` in the energy channel —
   which is what the cutoff ladder measures;
4. the short-distance singularity structure of the two-point function must be that of the local
   Hadamard parametrix, i.e. the state-dependent remainder must be integrable against `k² dk`.

**Adiabatic order is not the Hadamard condition.** Order-n adiabaticity is a statement about one
mode's phase; the Hadamard condition is a statement about the coincidence limit of the two-point
function, which sums over all modes. A finite-order adiabatic vacuum can fail the second while
satisfying the first at its own order — that is exactly what the producer's state does.

| state | median k²n_k (k≥32) | ratio to producer | a³n |
|---|---|---|---|
| `producer_v21_v22` | -1.686e-05 | 1 | 1.525e-02 |
| `adiabatic_0` | -1.725e-05 | 1.0231 | 1.524e-02 |
| `adiabatic_2` | -1.703e-05 | 1.0101 | 1.522e-02 |
| `adiabatic_4` | -1.704e-05 | 1.0104 | 1.523e-02 |
| `adiabatic_6` | -1.704e-05 | 1.0103 | 1.522e-02 |
| `adiabatic_8` | -1.704e-05 | 1.0103 | 1.523e-02 |
| `squeezed_order_8` | 4.293e-03 | -254.6 | 1.984e-02 |

The tail amplitude is *not* a Hadamard diagnostic: it differs by up to
256 among
states that are all admissible, and by two orders of magnitude for the squeezed state, which is
Hadamard. The squeezed state is in the table precisely to make that point: hadamard-ness and tail
amplitude are independent properties, so a large tail is not evidence against a state and a small tail
is not evidence for one.

| pair | median &#124;β&#124;² | max norm violation |
|---|---|---|
| `producer_vs_adiabatic_0` | 1.182e-12 | 9.992e-16 |
| `producer_vs_adiabatic_2` | 4.505e-14 | 1.110e-15 |
| `producer_vs_adiabatic_4` | 4.767e-14 | 1.110e-15 |
| `producer_vs_adiabatic_6` | 4.767e-14 | 1.110e-15 |
| `producer_vs_adiabatic_8` | 4.767e-14 | 1.110e-15 |
| `adiabatic_4_vs_adiabatic_8` | 1.812e-23 | 8.882e-16 |
| `adiabatic_8_vs_squeezed_order_8` | 1.121e-05 | 8.882e-16 |

The norm violations are at the 1.110e-15
level, i.e. the transformations are unitarity-saturated to double precision: the states differ by
Bogoliubov rotations, not by normalisation errors.

## §2/§3 summary

* the prepared state fails the Hadamard condition, measurably, in a channel that discriminates;
* Hadamard states of order ≥ 4 are constructible on the same background, so the failure is a property
  of the state, not of the model's kinematics;
* the failure is invisible in the modulus channel and in the tail amplitude, which is why v2.1/v2.2
  could not see it;
* finite-order adiabatic vacuum selection is therefore not sufficient, as the brief states, and the
  numerical smoothness of the prepared state carried no information about admissibility.

Reproduction of the v2.2 package, including the two findings and the tooling defect, is documented in
`REPRODUCTION_v2.3.json`; the out-state search and the decision are in
`ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md`.
