# PTUM v2.4 — Hadamard certification, Taylor-algebra impact and asymptotic existence audit

**Status: HOLD. Maturity 87.5 %, Δ 0.0. No new relic density. No E4 credit.**

Generated 2026-12-25T23:19:38Z at commit `11c7e818f0201d441d287f29990ed64a51f6a909`.
Branch `arena/df1d29e2-ptum-phase-transition-universe`. PR #37 stays a draft; PR #36 stays open.

## What this package answers

| question | answer |
| --- | --- |
| do the alternative initial states satisfy Hadamard? | **No.** The prepared state fails; the finite-order states are not Hadamard by theorem. The order-4 states are adequate for renormalisation, which is weaker |
| which earlier results does the v2.2 Taylor defect affect? | 7 unaffected, 4 affected and reproduced, 1 invalidated, 0 unresolved; two quantitative statements corrected |
| is the missing asymptotic out-state a property of the background? | **Yes** — decision **B**: no out-state in the late-time limit of this trajectory, not merely outside the window |

## §1 Taylor-algebra blast radius

`TAYLOR_ALGEBRA_BLAST_RADIUS_v2.4.json` — 12 results traced through the dependency graph.

| class | count |
| --- | --- |
| `UNAFFECTED` | 7 |
| `AFFECTED_REPRODUCED` | 4 |
| `AFFECTED_REQUIRES_RECOMPUTATION` | 0 |
| `INVALIDATED` | 1 |
| `UNRESOLVED` | 0 |

Calibration: the recomputation reproduces the sealed v2.2 numbers **exactly** where the defect
cannot act — tail envelope 7.114771e-05, `a^3 n` 0.015266 and 0.013985, energy density 0.005968 and 0.003433 — which is what makes the corrected
columns credible.

Two findings change v2.3's wording:

- **F24-D2** — the order-6 and order-8 states of v2.3 require 6th and 8th derivatives of `Omega`;
  the background jets carry four. Those labels are downgraded to *order-4-plus*. The v2.3 verdict
  does not move (it was already `HADAMARD_FAILED` for the producer and never certified the
  finite-order states), but the words "converged order 6" must not be repeated.
- **F24-D3** — the corrected algebra moves the order-4 energy density from 0.003121 to 0.003424, so the v2.2 claim of a 9.1 % recipe dependence between orders 2 and 4 shrinks to 0.26 %. The recipe dependence
  is real but lives between orders 0 and 2 (42 %), where the algebra swap changes nothing.

## §2–§3 Hadamard certification

`HADAMARD_PARAMETRIX_CERTIFICATION_v2.4.md` and `INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json`.

- the condition is decided on the two-point function and the parametrix, not on an energy integral;
- a **theorem** says no finite-order truncation is Hadamard (deficit `k^{-(n+2)}`);
- the exponent is verified at 30 digits in an exactly solvable model: 0→-1.96, 2→-3.82, 4→-5.89, 6→-7.79, 8→-9.81 against the predicted −2, −4, −6, −8, −10;
- the series is asymptotic, the optimal truncation error falls exponentially in `K/H`;
- verdict: **HADAMARD_FAILED** for the prepared state, **HADAMARD_NOT_CONFIRMED** for every
  finite-order state, **HADAMARD_CONFIRMED for nothing**;
- the order-4 adequacy for point-splitting is recorded separately and is not a Hadamard claim.

## §4 The renormalised energy channel

`RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json` — verdict **NO_NUMBER**.

Wider ladders (five states × four subtraction orders × seven cutoffs to 512), both preparation-time
and end-of-window energies, the prescription axis, and the numerical error. Two method
corrections are recorded:

- **F24-C1** — the relative-threshold test of v2.3 mislabels a small log-divergent integral as
  convergent when a large finite part dominates the increment; the increment plateau says the
  prepared state's ladder is logarithmic for every subtraction order;
- **F24-C2** — the excess-energy ladder is *second order* in the amplitude deficit, so its
  integrand is not even a power law (fit quality `r^2` 0.09–0.67). **Finite-cutoff convergence
  was never able to establish the Hadamard property**, which is exactly the boundary this package
  is asked to respect.

The standard local-covariant conditions are stated and only one of them can be tested here:
finiteness. Conservation is `NOT_TESTED` (no spatial stress components exist in this chain) and
the trace anomaly is `NOT_AVAILABLE`. The recipe is also applied under a hypothesis known to
fail — the state is not Hadamard — so the finite numbers are labelled *finite-part estimates*.

## §5 The scope of the asymptotic-out-state statement

`ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json` — decision **B**.

| claim | verdict |
| --- | --- |
| A: an artefact of this window | excluded — four windows to `t_end = 64` show no trend |
| B: the late-time limit of this background | **selected** |
| C: the definition does not admit it | retained as a reinforcing second reason |
| D: undecidable | not selected — the analytic argument is decisive here |

The trajectory is decelerating and oscillating: `eps1` has a late-time mean of order one in every
window, the comoving horizon `aH` falls, the interaction `2 g phi^2` does not settle either, and
the occupations of fixed modes keep changing. No adiabatic out-region exists, and a longer run
would only move the `k` at which the local mode parameter is small. The Stage-5 simulation is
**not started** and is not the way to settle this.

## §6 Endpoint versus production

`ENDPOINT_PRODUCTION_DECOMPOSITION_v2.4.json`. The two-endpoint interference term
`-H_0 H_e cos(2 k eta_e)/(8 k^2)` and the accumulated term `(H_0^2 + H_e^2)/(16 k^2)` are
reported separately, with the bound `|cross| <= 2 x accumulated` verified numerically, the
`k` range where the endpoint term would be `O(1)` (`k <= H_conf/sqrt(8) ~ 0.015`, below the
grid) and the UV and IR regimes kept apart.

**Stripping the endpoint term does not produce physical production** and nothing in this package
treats it as if it did.

## §7 Method independence

| method | what it carries | shares with |
| --- | --- | --- |
| M1 adiabatic mode recursion | the deficit exponent, the state construction | background, jets, precision |
| M2 local Seeley–DeWitt geometry | which order multiplies `ln sigma` | background only |
| M3 energy-channel ladder | a different observable from the same modes | M1 in full |
| M4 exact model, 30 digits | the arithmetic of the exponent claim | the recursion formula |

Genuinely independent: M1–M2, M2–M4, M1–M4. Not independent: M1–M3. Two implementations of the
same series (jets versus Taylor coefficients) are a code cross-check and are **never** counted as
two methods.

## §8 Five separate decisions

`G6_G8_PHYSICAL_STATUS_v2.4.json`.

| decision | result |
| --- | --- |
| 1 initial-state Hadamard admissibility | NOT_ADMISSIBLE for the state used in v2.1/v2.2; NOT_CONFIRMED for every constructed finite-order state |
| 2 asymptotic out-state existence | NO |
| 3 uniqueness of the particle number | NO |
| 4 renormalised energy density | NOT_AVAILABLE |
| 5 physical relic prediction | NOT_AVAILABLE |

G6 is **NOT_AVAILABLE** and was not reopened: the brief allows a revisit only if all four
preconditions hold, and none does. G8 stays **OPEN** with **no transfer** from G6. Gate 5 remains
**NOT MET** and Stage 5 remains **CLOSED**.

## §9 Package and integrity

Eight named artefacts, the raw evidence under `raw/`, and a SHA256 manifest that excludes itself.

| package | files verified | untouched |
| --- | --- | --- |
| v2.1 | 36 | True |
| v2.2 | 16 | True |
| v2.3 | 10 | True |

Every earlier manifest is verified byte for byte; no v2.1, v2.2 or v2.3 file is edited by this
phase, and the corrected numbers live only in the v2.4 files.

## §10 Maturity and claim discipline

| item | value |
| --- | --- |
| maturity | **87.5 %**, `HOLD`, Δ **0.0** |
| E4 credit | **none taken** — E4 needs a proof of the Hadamard property of a constructible state |
| proof versus numerical verification | kept apart in every table |
| independence classes | preserved and printed per check (`INDEPENDENT_*`, `SAME_IMPL`) |
| test count | does not move the score |
| sealing | nothing is called sealed before CI completes |

Nothing in this package is a relic density, and nothing here is a step towards one: it removes
three claims that rested on method artefacts and replaces them with a theorem and a scope
statement.

