# PTUM — Maturity Reassessment v2.1

**Scope:** engineering / numerical maturity only. **No gate status is changed by this document.**
**Baseline:** `MATURITY_REASSESSMENT_v1.2.{md,json}` (v2.0 package) — **35.0 / 40 = 87.5 %**.
**Companion JSON:** `MATURITY_REASSESSMENT_v2.1.json`.
**Start commit:** `ea8bc4ef0312ee07082ce93ab012f4b398cee8aa`; branch
`arena/df1d29e2-ptum-phase-transition-universe`.

---

## 1. Decision

**Maturity is held at 35.0/40 = 87.5 %. Delta = 0.0. Gate advancement: `[]`.**

| Gate | Status | Why it cannot move in this package |
|---|---|---|
| Gate 5 | **NOT MET** | Stage-5 stays CLOSED; no new campaign was launched, by instruction and by scope |
| Gate 6 | **NOT MET** | v2.1 makes the reason *stronger*: the UV tail is physical, `p = 2.104 < 3`, so no adiabatic order converges. That is a negative result, not evidence for the model |
| Gate 8 | **PARTIAL** | `Γ_χ` remains underived; the decay inventory shows 4 missing or assumed channels and 2 phase-ambiguous ones, so `Γ_total` is withdrawn |

Nothing in v2.1 is physical evidence *for* the model. Two results are physical evidence *about*
the model — that its relic abundance is not UV-convergent and not predictive — and negative
evidence does not pay E4 credit.

---

## 2. New evidence register — why none of it is E4

| ID | Artifact | Independence class | Counted as E4 | Why not |
|---|---|---|---|---|
| M21-1 | `G6_UV_CONVERGENCE_CLOSURE_v2.1.json` | `INDEPENDENT_ANALYTIC` (tail exponent, certified lower bound) + `SAME_IMPL` (ladders) | **false** | proves *no* order converges; withdraws a claim instead of agreeing with a reference. The analytic path is genuine and error-bounded, but it validates a defect, and the free-field oracle still does not cover interacting Hartree physics |
| M21-2 | `G8_BDF_ROBUSTNESS_v2.1.json` | `IN` (independent RK4, fixed-`g_*` limit) + `SAME_IMPL` | **false** | solver robustness: the equations' physics assumptions (instantaneous thermalisation, constant `w_c`, underived `Γ`) are untouched |
| M21-3 | `G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json` | `IN` (independent arithmetic route) | **false** | dimensional bookkeeping; its physical verdict is negative (`Ω h²` excluded by 41 orders of magnitude, `∝ ω_res⁴`) |
| M21-4 | `DECAY_CHANNEL_COMPLETENESS_v2.1.json` | inventory | **false** | an absence of evidence is not evidence |
| M21-5 | `END_TO_END_CHAIN_REPRODUCTION_v2.1.json` | `IN + SIMC` | **false** | the chain does not close (S4 FAIL) |
| M21-6 | `PROVENANCE_RECONCILIATION_v2.1.json`, `TEST_COUNT_RECONCILIATION_v2.1.json`, `TEST_NODEID_DELTA_v2.1.json` | bookkeeping | **false** | file and test counts never create credit |
| M21-7 | `tests/test_ptum_v21_closure.py` (12 tests) | declared per docstring | **false** | a passing suite is not physical validation |

### The one item that stays close

M21-1 contains a genuinely independent, referenced, traceable, error-bounded verification path:
the analytic tail exponent `p = 2` from gravitational production (`n_k ≈ (H/2ω)²`), the
integrability criterion `p > 3`, and the certified lower bound `c(K − k_max)` that follows from
it. Under the formal E4 pattern it would qualify. It is still not counted, because what it
verifies is a **divergence**: crediting it would pay the same points for "the number cannot be
computed" as for "the number is right". It is registered as evidence of a defect, with the
`D2-new` task as the way it could ever become positive evidence.

---

## 3. What changed (numerically), and what did not

1. **The v2.0 UV statement is corrected.** "The window deficit is 8.58 %" was an understatement:
   with `dk` fixed, the cutoff ladder is flat over `k_max` 4–16 and then grows monotonically
   (`0.17 %`, `0.60 %` per octave). The missing range is **unbounded**, with a certified lower
   bound (44 % of the measured value again at `k_max = 128`).
2. **The v2.0 order-2 probe is refuted, and the correct coefficient is installed and verified.**
   `W₂ = ω + Q/(2ω) − ω''/(4ω²) + 3ω'²/(8ω³)` reduces the adiabatic identity residual by 438×;
   the form the v2.0 probe used does nothing (0.66× of the order-0 residual). Order 2 nevertheless
   leaves the tail index unchanged (`2.10426` vs `2.10427`), which is what makes the divergence
   physical.
3. **The BDF repair is shown to be robust, not merely correct once.** 36 configurations across
   `Γ`, `ρ_c0`, `ρ_r0`, `w_c`, `N_max` and tolerance: no negative densities, no entropy decrease,
   no lost `H = Γ` event, self-consistency under tolerance tightening `≤ 3.5e-9`, independent RK4
   agreement `1.3e-4` in the fixed-`g_*` limit, legacy default path bit-preserved.
4. **The G6→G8 arithmetic is audited field by field** and reproduced by an independent route
   (`n = 3.847e27 GeV³`, `Y = 5.189e22`, `Ω h² = 1.424e40`; the v2.0 values within 0.3 %).
   Every field is dimensionally valid. The chain is still physically excluded, and `Ω h² ∝ ω_res⁴`
   with `ω_res` external.
5. **`Γ_total` is withdrawn as a total width** (D7 confirmed: 16 orders of magnitude between the
   unbroken-phase three-body and broken-phase two-body entries).

---

## 4. Gate-by-gate E1–E4 (unchanged rubric, unchanged scores)

| Gate | Points | E1 tests | E2 archived+hashed | E3 reproduced | E4 independent | Δ |
|---|---|---|---|---|---|---|
| 1 | 4 | ✓ | ✓ | ✓ | ✓ | 0 |
| 2 | 4 | ✓ | ✓ | ✓ | ✓ analytic solution + negative control | 0 |
| 3 | 3 | ✓ | ✓ | ✓ | ✗ rejected (algebraic by construction) | 0 |
| 4 | 4 | ✓ | ✓ | ✓ | ✓ | 0 |
| 5 | 4 | ✓ | ✓ | ✓ | ✓ dual/coarea | 0 |
| 6 | 4 | ✓ | ✓ | ✓ | ✓ **finite-band free-field only** | 0 |
| 7 | 3 | ✓ | ✓ | ✓ | ✗ none | 0 |
| 8 | 3 | ✓ | ✓ | ✓ | ✗ none (E4-CANDIDATE stands) | 0 |
| 9 | 2.5 | ✓ | ✓ | ✓ | ✗ none | 0 |
| 10 | 3.5 | ✓ | ✓ | ✓ | ✗ none | 0 |
| **Σ** | **35.0 / 40 = 87.5 %** | | | | | **0** |

**Gate 6 E4 scope limit (carried forward):** the credit covers the momentum-integration /
cutoff / vacuum-subtraction chain against closed-form squeezed-state identities. It does not
cover interacting Hartree physics and does not cover the relic chain. v2.1 does not extend it:
the new analytic path shows the production *number* diverges.

---

## 5. Regression and independence discipline

* 12 new tests in `tests/test_ptum_v21_closure.py`, each declaring its independence class; no
  existing test was modified or removed. The §3 reconciliation shows **0 outcome changes** on
  the 504 nodeids common to PR #36 and this head — new tests add, they never replace.
* Two of the new tests exist specifically to make regression impossible:
  `test_thresholds_are_pre_registered_and_immutable` (re-hashes the live threshold constant) and
  `test_second_order_adiabatic_form_is_the_verified_one` (the rejected v2.0 truncation must not
  come back).
* No test writes into a prior `validation/` tree; `test_previous_evidence_is_untouched` verifies
  the three tracked v2.0 files against their recorded hashes.
* The manifest is verified with `sha256sum -c` in place **and in a clean clone**.

---

## 6. Open debt (priority order)

| ID | Item | State |
|---|---|---|
| D2-new | analytic adiabatic coefficients to order 4 (finite differences cap the order at 2) | **NEW** — prerequisite for a renormalised observable |
| D5 | `ω_res`, `m_χ` in GeV | EXTERNAL — and now shown to control `Ω h² ∝ ω_res⁴` |
| D3 | `Γ_χ` from the PTUM action | MISSING — blocks Gate 8 E4 |
| D8 | reverse reaction / stimulated emission in the G6 mode equation | **NEW** — MISSING |
| D4 | χ↔SM thermalisation operator | MISSING |
| D6 | lattice QCD EOS, thermal masses, blocking, inverse decays | MISSING |
| D1 | producer default `atol` path floor-limited | MITIGATED (warning + opt-in repair) |
| D2 | order-0 subtraction in the producer's estimator | REGISTERED, deliberately not applied |
| D7 | channel list mixes phases | CONFIRMED — `Γ_total` withdrawn |

---

## 7. What would raise 87.5 %

1. A **renormalised (UV-finite) production observable** with an independent interacting
   reference. This is the only route for Gate 6 beyond the free-field scope, and it requires
   `D2-new` first.
2. `Γ_χ` and the Wilson coefficient **derived from the PTUM action** — redeems the Gate 8
   E4-CANDIDATE.
3. A **kinetic thermalisation** calculation replacing instantaneous thermalisation, plus the
   reverse reaction (D8).
4. A **complete decay inventory** with one phase chosen, including thermal blocking.

Until then the honest headline stands: the work is operationally complete, numerically strong,
dimensionally audited — and physically not accepted.
