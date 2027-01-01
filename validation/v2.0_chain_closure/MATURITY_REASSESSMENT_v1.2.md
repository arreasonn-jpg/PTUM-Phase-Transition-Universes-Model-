# PTUM — Maturity Reassessment v1.2

**Scope:** engineering / numerical maturity only. No gate status is changed by this document.
**Base:** `validation/MATURITY_REASSESSMENT_v1.1.{md,json}` (PR #36, commit `2ee8bcc`), hash-verified 16/16 in `G6_RAW_EVIDENCE_PROVENANCE_v1.0.json`.
**Reference commit for comparison:** `2ee8bcc10726df1ca7d98490ab3c70c626f434b1`; canonical HEAD at generation: `55668f07e88dc146673e8d9e011117c0bd94ac4b`.
**Companion JSON:** `MATURITY_REASSESSMENT_v1.2.json`.

---

## 1. Decision

**Maturity is held at 35.0/40 = 87.5 %. Delta = 0.0. No gate advancement (`[]`).**

This package repaired three real numerical defects (an aliased convergence claim, a
tolerance floor, a manual data-copying chain) and produced one negative result that
removes a v1.0 over-claim. None of that is *physical* evidence, and both open gates are
open for physical reasons:

| Gate | Status | Why the status cannot move |
|---|---|---|
| Gate 6 | **NOT MET** | no UV-converged production estimator; order-0 adiabatic subtraction leaves a ~25 % `k^-1` tail deficit, order-2 insufficient; no raw production log; no thermalisation |
| Gate 8 | **PARTIAL** | `Γ_χ` and the Wilson coefficient are EXTERNAL; the χ↔SM operator does not exist; instantaneous thermalisation is an assumption |

Gate 5 stays **NOT MET**, Stage-5 stays **CLOSED**, PR #36 stays **OPEN**.

> A numerically closing equation is not the same as a physically correctly derived
> equation. Every item in this document is judged against that line.

---

## 2. New evidence register (and why none of it is an E-point)

`counted_as_E4 = false` for all seven items. The reason is stated per item so the
judgement is auditable rather than a matter of taste.

| ID | Artifact | Independence class | Why not E4 |
|---|---|---|---|
| M12-1 | `G6_UV_CONVERGENCE_v1.0.json` | INDEPENDENT_ANALYTIC + IN | **Negative result**: it removes a v1.0 interpretation (a smaller UV-converged relic number) rather than agreeing with a physical reference |
| M12-2 | `G6_BDF_TOLERANCE_REMEDIATION_v1.0.json` | IN (independent RK4, producer BDF never called) | proves the ODE was integrated wrongly and is now right; says nothing about whether the equations are physically correct |
| M12-3 | `G8_ENTROPY_THERMODYNAMICS_AUDIT_v1.0.json` | INDEPENDENT_ANALYTIC + IN | strongest item in the package — **E4-CANDIDATE**; blocked because the model still rests on CALIBRATED `g_*(T)` and an EXTERNAL `Γ_χ` |
| M12-4 | `WILSON_DECAY_DERIVATION_AUDIT_v1.0.json` | INDEPENDENT_ANALYTIC widths + DERIVED tree matching | amplitudes validated, operator not derived from the PTUM action; `C`, `Λ`, `v` remain EXTERNAL |
| M12-5 | `G6_G8_AUTOMATED_TRANSFER_v1.0.json` | IN (second arithmetic route) | fixes bookkeeping; L3 remains ACCOUNTING_ONLY |
| M12-6 | `QCD_THERMAL_SCOPE_AUDIT_v1.0.json` | SIMC | sensitivity study on a calibrated model is not evidence for the model |
| M12-7 | `END_TO_END_CHAIN_REPRODUCTION_v1.0.json` | IN + SIMC | the chain does not close (S4 FAIL, S3 PARTIAL) |

### The one item that came close

M12-3 satisfies the *formal* pattern that earned points for Gates 2 and 5 (closed-form
reference, independent integrator, negative control available). It was still not
counted, because of what it references: the constant-`g_*` analytic limit and the
sudden-decay identity are analytic facts about **the same equations** the producer
solves. The physical content of Gate 8 — what decays, into what, at what rate — is
supplied from outside the model. Crediting M12-3 would let algebra stand in for physics,
which is exactly the confusion the governing principle forbids. It is therefore held as
an E4-CANDIDATE to be redeemed only when `Γ_χ` is derived.

---

## 3. What the package did change (numerical, not physical)

1. **The convergence claim was wrong, and is now withdrawn.** The v1.0 `k_max` sweep
   held `N_k = 24` fixed, so raising `k_max` did not refine the grid — it aliased it.
   With `Δk` held fixed the window deficit is 8.58 % (`k_max` 2→4) and the tail is a
   `k^-2.45` mismatch current (analytic 2.42) that keeps growing, so **no UV-converged
   `a³n_χ` exists for the current estimator**. Status: DIAGNOSTIC.
2. **The BDF defect is fixed, opt-in, and provably not a physics fix.** Legacy scalar
   `atol=1e-12` against a required depth of `(Γ/H_i)² = 1.78e-55` put the radiation
   floor 2.4e16 above the analytic value and silently suppressed the `H = Γ` event
   (reported `N_end = 6.87` instead of the correct ≈ 31.5). The repaired path agrees with
   an independent fixed-step RK4 to 0.15 % (event to 1.4e-5). The default path is
   unchanged and bit-reproducible, and a `RuntimeWarning` names the problem.
3. **Manual G6→G8 copying is gone.** Seven links are classified
   (`DEFINED`: L1, L2, L5, L7; `ACCOUNTING_ONLY`: L3; `NOT_APPLICABLE`: L4, L6), the
   payload is deterministic and unit-protected, and the remaining manual copies are 0.
4. **The v1.0 state-dependent `dS` ratio is withdrawn** — not reproducible from any
   committed convention (conventions a/b give 0.9999–1.003).

---

## 4. Gate-by-gate E1–E4

| Gate | Points | E1 tests | E2 archived+hashed | E3 reproduced | E4 independent |
|---|---|---|---|---|---|
| 1 | 4 | ✓ | ✓ | ✓ | ✓ (unchanged) |
| 2 | 4 | ✓ | ✓ | ✓ | ✓ INDEPENDENT_ANALYTIC radiation solution + negative control |
| 3 | 3 | ✓ | ✓ | ✓ | ✗ REJECTED (algebraic-by-construction) |
| 4 | 4 | ✓ | ✓ | ✓ | ✓ (unchanged) |
| 5 | 4 | ✓ | ✓ | ✓ | ✓ dual/coarea cross-validation |
| 6 | 4 | ✓ | ✓ | ✓ | ✓ **finite-band free-field oracle only** |
| 7 | 3 | ✓ | ✓ | ✓ | ✗ none |
| 8 | 3 | ✓ | ✓ | ✓ | ✗ none (M12-3 = E4-CANDIDATE) |
| 9 | 2.5 | ✓ | ✓ | ✓ | ✗ none |
| 10 | 3.5 | ✓ | ✓ | ✓ | ✗ none (figure reproducibility 0/18) |
| **Σ** | **35.0 / 40 = 87.5 %** | | | | |

**Gate 6 E4 scope limit (carried forward verbatim in meaning):** the credit covers the
momentum-integration / cutoff / vacuum-subtraction chain against closed-form
squeezed-state identities. It does **not** cover interactive Hartree physics and does
**not** cover the relic chain. The Hartree/lattice ratio 2.362 comes from the same
producer family and is not independent.

---

## 5. Regression and independence discipline

* Full suite: **513 passed, 3 skipped, 0 failed, 246 s** (the new closure tests add 12
  cases in 8.5 s; the count is reported as bookkeeping, not as maturity).
* Every new test declares an independence class in its docstring. The only `IN` tests
  are the bridge arithmetic route, the independent-route reproducibility, and the
  analytic small-`alpha_u`/tolerance statements; everything else is `SAME_IMPL`.
* No test writes into a prior `validation/` tree; the canonical prior hashes were
  re-verified after the run (16/16).
* Gate 6/Gate 8 statuses are untouched because no new physical evidence arrived.

---

## 6. Open debt (unchanged priority order)

| ID | Item | State |
|---|---|---|
| D1 | producer default `atol` path remains floor-limited | MITIGATED (warning), opt-in repair available |
| D2 | order-0 adiabatic subtraction; order-2 insufficient | REGISTERED, not applied (would change production numbers silently) |
| D3 | `Γ_χ` from the PTUM action | MISSING — blocks the E2E chain and Gate 8 E4 |
| D4 | χ↔SM thermalisation operator | MISSING — blocks bridge L3 and the G8 energy partition |
| D5 | `ω_res`, `m_χ` in GeV | EXTERNAL |
| D6 | lattice QCD EOS, thermal masses, blocking, inverse decays | MISSING — priority-ordered in `QCD_THERMAL_SCOPE_AUDIT_v1.0.json` |
| D7 | channel list mixes an unbroken-phase three-body benchmark with broken-phase two-body channels | FLAGGED — do not quote `Γ_total = 7.04e-17 GeV` as "the" PTUM width before one phase is chosen |

## 7. What would raise 87.5 %

1. `Γ_χ` and `C` derived from the PTUM action → redeems M12-3/M12-4 for Gate 8.
2. A UV-converged production estimator with an independent interacting reference →
   Gate 6 beyond the free-field scope.
3. A kinetic thermalisation calculation replacing instantaneous thermalisation.

Until then the honest headline is the one the previous package already stated: the task
is operationally complete and numerically strong, but the physical acceptance of G6 and
G8 is not.
