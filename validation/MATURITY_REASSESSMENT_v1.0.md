# PTUM — Maturity (E1–E4) Reassessment under Strict Independence (v1.0)

Date: 2026-12-18 · Worktree `.conv_wt` @ `aadfd20` · Base: `PTUM_VALIDATION_GATE_MATRIX_v1.0.json`
(32/40 = 80.0%) + audit-phase claim (35/40 = 87.5%, chat-reported) + this phase's source evidence.

## Framework (source: gate matrix `maturity.formula`)

Per gate one point each (max4):
**E1** tests exist and pass · **E2** evidence archived + hashed · **E3** reproduced locally with a
source record · **E4** an *independent* check is present. Score = points / (10×4) × 100.

## Strict rules applied in this reassessment (per brief)

1. **E4 counts only claim-level independent checks** (IA / independent-implementation class).
   SAME_IMPL reruns, tooling/import-graph checks, structural audits, and
   *algebraic-by-construction* identities — even with negative controls — are **not** E4.
2. **Test-count increase never raises maturity by itself** (+15 tests this phase change nothing
   without criterion evidence).
3. Gate **acceptance statuses are not touched** by maturity scoring (G5/G6/G7/G9 stay NOT MET;
   gate advancement `[]`).
4. E3 stands on the latest *sourced* local reproduction record (v1.0 / audit phase records are
   not invalidated by this phase; this phase only adds new reproductions).

## Per-gate ledger

| Gate | v1.0 pts | Audit-phase claim | This phase's source evidence | Strict verdict | New pts |
|---|---|---|---|---|---|
| G1 | 4 | — | (none needed; at max) | unchanged | **4** |
| G2 | 3 | +1 E4: checker vs closed-form radiation (~1e-16), method-sensitivity, FD causal fix | `convergence_results_v1.0.json` records the independent analytic radiation checker + numerical method-sensitivity — claim-level independent | **E4 KEEP** | **4** |
| G3 | 3 | +1 E4: sector-current cancellation (INDEPENDENT_ALGEBRAIC, *construction caveat*) + dt/tolerance convergence | Source shows the identity is *algebraic-by-construction* (negative control only guards nontriviality) and the convergence study is same-implementation method variation; the gate's own `next_independent_test` (second, independently written derivation) is still absent | **E4 REJECTED** (same-implementation / construction-caveat evidence must not count as independent) | **3** |
| G4 | 4 | — | (none needed; at max) | unchanged | **4** |
| G5 | 3 | (audit: no E4 claimed) | **NEW this phase:** dual↔coarea cross-validation with closed-form analytic calibration (plane/sphere/cylinder/surface-of-revolution; `dual_coarea_cross_validation_v1.0.json`, IA class) independently validates the A/V–C_wall measurement chain that Gate 5's closure consumes; plus Stage-1 solver-tolerance convergence with independent Friedmann/integral closures (numerical layer) | **E4 NEW** (claim-relevant measurement chain now has an independent analytic check) | **4** |
| G6 | 3 | +1 E4: dilution linearity IA (exact ×2) + k-grid convergence; *audit also cited producer-internal lattice-vs-Hartree — excluded here* | Dilution-linearity independent analytic check + k-grid discretization independence stand on their own; producer-internal cross-comparison and SAME_IMPL Wronskian excluded from the count | **E4 KEEP (basis corrected)** | **4** |
| G7 | 3 | — | none | unchanged | **3** |
| G8 | 3 | — | none | unchanged | **3** |
| G9 | 2.5 | — | none | unchanged | **2.5** |
| G10 | 3.5 | — | Figure provenance audit: 18/18 PDFs hash-recorded+parse-intact (supports E2-style archival) but **0/18 reproducible** (`FIGURE_PRODUCER_MISSING` ×18) — negative reproducibility finding; E1 covered by new passing tests, no E4-level independent reproduction possible | no criterion flips (reproducibility gap was already the missing item) | **3.5** |

## Score

- v1.0 base: **32.0/40 = 80.0%**
- Audit-phase claim: 35.0/40 = 87.5% (composition G2+G3+G6)
- **Strict reassessment (this document): 4+4+3+4+4+4+3+3+2.5+3.5 = 35.0/40 = 87.5%**
  — same headline percentage, **corrected composition: G2+G5+G6 (G3 rejected, G5 added)**

## What this number does NOT mean

- It is an **engineering/numerical evidence maturity**, not gate passage: G5, G6, G7, G9 remain
  **NOT MET** and gate advancement remains `[]`.
- Figure reproducibility (0/18) and solver-family convergence (NOT_SUPPORTED_BY_SOLVER) are open
  items that keep G10/G5-style criteria below max.
- The strict E4 rule is now binding for any future +1: SAME_IMPL, tooling, and
  construction-caveat checks are recorded as evidence but never as independence.
