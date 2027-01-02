# Q76 — PTUM Integrated Scientific Closure Campaign

**Independent Renormalization, Backreaction, Numerical Convergence, Provenance
and Physical Predictivity Audit**

Package: `validation/v2.7.45_q76_integrated_scientific_closure/`
Campaign: Q76. Six workstreams (A–F), all with new computation.

> **A `PASS` is never a `VALIDATED`.** Test results, numerical reproduction and
> physical validation are three different things and are reported separately in
> every Q76 document.

## Verdict vocabulary

`VALIDATED` — independent method and sufficient evidence
`CONDITIONALLY_VALIDATED` — validated under explicitly stated assumptions
`NUMERICALLY_REPRODUCED` — reproduced numerically, physical interpretation limited
`ANALYTICALLY_DERIVED` — derivation complete
`PROVISIONAL` — plausible, closure evidence missing
`NOT_MET` — the required condition is not met
`OPEN` — requires research
`REJECTED` — an earlier claim is invalid
`NOT_APPLICABLE` — not in the model's scope

## Headline scientific result

**The prediction chain breaks at one single link, and it is not numerical.**

```
Lagrangian -> field equations -> quantum state -> renormalization
    -> backreaction -> cosmological evolution -> observable -> data
```

Links 1 and 2 are closed or partial. **Link 3 — quantum state → renormalization
— is broken**: there are **6 independent finite parts** in the Gaussian sector
(4 geometric + 2 matter) and **0 of 7** candidate physical conditions is
available in PTUM. Everything downstream (links 4–7) is unavailable for that one
reason. The model therefore does **not** produce a renormalised physical
prediction today, and this is a *structural* fact about the model, not a
computational shortfall.

## What Q76 corrected

| # | correction | where |
|---|---|---|
| 1 | **Q75's natural scale was wrong by exactly 1/λ_ψ = 10.** `m_ψ²/(8π²) = 1.266515×10²⁴ GeV²`, not `1.2666×10²⁵`. Q75 quoted `ψ_min²/(8π²)` = `|m_eff²|/(λ_ψ·8π²)`. | `renormalization/` |
| 2 | **Q75's `(ξ_ψ−1/6)Rψ²/(8π²ε)` divergence**: right structure and right `(ξ−1/6)` factor (confirmed from `a₁ = M²−R/6`), but the wrong **object** (`⟨ψ²⟩`, not `⟨T_μν⟩`) and it **misses the `λ_ψ` factor**: the `Rψ²` counterterm comes from `a₂` with coefficient `3λ_ψ(ξ−1/6)`. | `renormalization/` |
| 3 | **"Four conditions suffice" is wrong.** The derived count is **6** on a general metric, **3** on a homogeneous background. | `renormalization/` |
| 4 | **The five counts are different numbers** and are kept apart: 4 geometric operators / 8 off-shell counterterms (6 Gaussian) / 2 conditions for `⟨ψ²⟩` / 6 for `⟨T_μν⟩` / observable-dependent. | `renormalization/` |
| 5 | **`dψ/dN = (u′−u)/a`** — the correction used by Q75 is the *endpoint* (`a = 1`) value only. A code audit of every Q67–Q76 engine finds **0** remaining occurrences of the uncorrected form (5 hits, all verified correct). | `backreaction/` |
| 6 | **Two independent formulations** of the background (second-order with the Hamiltonian constraint *not* imposed) agree to `1.3×10⁻¹²` in `N_end`, and the constraint survives at `7.6×10⁻¹³`. | `backreaction/` |

## What Q76 confirmed by independent computation

* `λ_ψ⟨ψ²⟩_bare/|m_eff²| = 64.839564` (Q74: `64.8416647`, rel. diff `3.24×10⁻⁵`)
* `√⟨ψ²⟩_bare/ψ_min = 8.044788` (Q74: `8.0449185`, rel. diff `1.62×10⁻⁵`)
* the UV asymptote coefficient `k_c² m_ψ²/(4π²a⁵)` recovered to `1.07×10⁻⁶` by
  Richardson extrapolation (no analytic counterterm assumed)
* the tachyonic band boundary `k_c(P>0) = 0.653 / 3.1835 / 4.7292` at
  `τ = 0 / 20 / 40`
* `dρ/dτ + 3ah(ρ+p) = ½(dm_eff²/dτ)|ψ|²` as a symbolic identity, and
  numerically to `2.39×10⁻⁸` worst relative residual over 9 `(k,τ)` points
  (evaluated with **exact analytic derivatives**; a finite-difference check
  measures only round-off here — see `energy_transfer/README.md`). The
  conformal-time friction is `3(a′/a) = 3ah`, **not** `3h`.
* `sign(Q_Φ) = sign(Φ Φ̇)`, threshold `Φ Φ̇ = 0`; the 9 zero crossings split
  into **5 `Φ = 0` crossings** (matching Q75) and **4 turning points** (`Φ̇ = 0`),
  identical on 2001/8001/20001-point grids
* Wronskian invariant `Im(χ*′χ) = 1/(2H_*)` conserved to `1.000000` for every mode

## Package layout

```
README.md                    this file
REPORT_TR.md                 the Turkish report (sections A..M)
SCIENTIFIC_DECISION_TR.md    the decision matrix and what each verdict means
EVIDENCE_LEDGER_TR.md        claim -> evidence -> test -> verdict index
REPRODUCIBILITY_TR.md        how to re-run everything, and what determinism means
LIMITATIONS_TR.md            what Q76 does NOT establish
renormalization/             Workstream A: operator basis, divergences, FRC-1, c_psi
backreaction/                Workstream B: background, psi=chi/a, modes, scan
uv_ir/                       Workstream C: UV asymptote, convergence, tachyonic band
energy_transfer/             Workstream D: T_munu, exchange, conservation
provenance/                  Workstream E: claim inventory, independence, recovery
decision_matrix/             Workstream F: layers, prediction chain, blockers, Q77
engines/                     the five independent Q76 engines
tests/                       the independent test module
evidence/                    machine-readable JSON evidence (no RNG anywhere)
manifests/                   the evidence manifest
SHA256SUMS                   this package's manifest
```

## Boundaries preserved

Gate 5 **NOT MET** · Stage-5 **CLOSED** · P01 **NOT STARTED** ·
PR #36 **OPEN**, unmerged · PR #37 **OPEN, DRAFT** ·
`main.tex` unchanged (`0d326d5e…daa`) ·
`main.pdf` unchanged (`dff3bfb0…5ff3`, not created, not regenerated) ·
Q71–Q75 packages unmodified ·
no merge, rebase, force-push or history rewrite ·
reconstructed evidence never labelled original

## Verification status (all reported, all separate)

| what | result |
|---|---|
| engine check registers | A **14/14** · BCD **23/23** · E **7/7** · F **5/5** — **49** checks, 0 fail |
| independent tests | `pytest tests/test_q76_integrated_closure.py` — **29 passed** |
| package integrity | `sha256sum -c SHA256SUMS` — **52/52 OK** |
| manifest | `manifests/Q76_MANIFEST.json` (52 files, agrees with `SHA256SUMS`) |
| CI | **not run** for Q76; no CI result is claimed |
| regeneration | the two JSON evidence files touched by the last two B/C/D fixes were
  regenerated by the same engine run that produced all the others (same process) |

**Closure status: `PARTIAL`.** Every closure criterion is reported and backed by
machine-readable evidence, but two criteria are *not* met and cannot be met by
computation alone: (i) the `c_ψ` discrepancy is **precisely diagnosed but not
physically resolved** (no physical anchor exists in PTUM), and (ii) physical
predictivity is **not** achieved — Q76 establishes *which* claims PTUM can
defend, and *which single physical condition* the missing closure requires.
