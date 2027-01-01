# Q75 — FRC-1 Physical Anchoring, Renormalized Quantum-Sector Sensitivity & Integrated Manuscript Reconciliation Audit

Package: `validation/v2.7.44_q75_frc1_manuscript_reconciliation/`
Campaign: Q75. Two parallel tracks: **A** (FRC-1 and the physical closure of
the quantum sector) and **B** (integrated Q67–Q74 manuscript reconciliation).

## Headline results

* **"Four conditions suffice" is WRONG.** The count of independent finite
  renormalization conditions is **6** on a general metric and **3** on a
  homogeneous background. Q74's four is a *grouping* of six. — `Q75_FINITE_RENORMALIZATION_CONDITIONS.md`
* **FRC-1 has no physical anchor.** 1 YES of 7 candidates, and that one is
  "genuinely free model parameter". **No numerical value was chosen**; the
  parameter is kept free and reported as a one-parameter family in `c_ψ`. — `Q75_FRC1_PHYSICAL_ANCHORING.md`, `Q75_DELTA_MASS_SENSITIVITY.md`
* **`⟨ψ²⟩_ren` and `⟨T_μν⟩_ren` are NOT COMPUTABLE** with the action as written.
* **The energy-exchange sign comes from the background, not from conservation:**
  `sign(Q_Φ) = sign(Φ Φ̇)`. — `Q75_ENERGY_TRANSFER_SIGN_ANALYSIS.md`
* **Q74's `64.84` and `8.04` are reproduced** by an independent implementation
  to `3.2×10⁻⁵` and `1.6×10⁻⁵`. — `Q75_BACKREACTION_LEVELS.md`
* **The UV asymptote is VERIFIED; the remainder convergence is CONDITIONALLY
  VERIFIED** (the envelope flattens in the last decade at `τ = 20, 40`). The two
  claims were verified separately. — `Q75_UV_IR_INDEPENDENT_AUDIT.md`
* **The 53-page PDF is PR #36's `main.pdf`**, identified bit-for-bit by SHA256
  `3b61e538…ed8f`. The default-branch `main.pdf` is 43 pages and was built from
  an **older** `main.tex`. **No branch was declared canonical.** — `Q75_PDF_SOURCE_PROVENANCE_AUDIT.md`

## Status vocabulary

`VERIFIED`, `CONDITIONALLY VERIFIED`, `PARTIAL`, `NOT MET`, `NOT COMPUTABLE`,
`MODEL EXTENSION REQUIRED`, `UNKNOWN`

The six-value manuscript vocabulary (`MANUSCRIPT_REQUIRED`,
`MANUSCRIPT_CORRECTION_REQUIRED`, `VALIDATION_APPENDIX_ONLY`, `RESEARCH_OPEN`,
`REJECTED_OR_RETRACTED`, `DUPLICATE_OR_ALREADY_PRESENT`) applies only to the B2
ledger and the B3 claims.

> A `PASS` in `Q75_CHECKS.json` is a **test** result, never a physical
> verification. The two are reported separately in `Q75_TEST_RESULTS.json`.

## Package contents

| file | role |
|---|---|
| `Q75_EXECUTIVE_REPORT.md` | the report (Turkish), three headings |
| `Q75_FRC1_PHYSICAL_ANCHORING.md` | A3 |
| `Q75_FINITE_RENORMALIZATION_CONDITIONS.md` | A2 — the derivation of the count |
| `Q75_DELTA_MASS_SENSITIVITY.md` | A4 |
| `Q75_ENERGY_TRANSFER_SIGN_ANALYSIS.md` | A5 |
| `Q75_BACKREACTION_LEVELS.md` | A6 |
| `Q75_UV_IR_INDEPENDENT_AUDIT.md` | A7 |
| `Q75_Q67_Q74_EVIDENCE_LEDGER.md` | B2 |
| `Q75_MANUSCRIPT_RECONCILIATION_MATRIX.md` | B3 + B4 |
| `Q75_PDF_SOURCE_PROVENANCE_AUDIT.md` | B1 |
| `Q75_PROPOSED_MAIN_TEX_PATCH.md` | B5 — proposals only |
| `Q75_ERROR_GAP_REGISTER.md` / `.json` | errors, gaps, preserved boundaries |
| `Q75_INDEPENDENCE_MATRIX.md` / `.json` | claim → verification class |
| `Q75_CHAIN_STATUS_MATRIX.json` | every verdict |
| `Q75_TEST_RESULTS.json` | engine + pytest, separately |
| `Q75_SHA256SUMS` | this package's manifest |
| `Q75_SNAPSHOT_Q73_SHA256SUMS.txt`, `Q75_SNAPSHOT_Q74_SHA256SUMS.txt` | the Q73/Q74 manifests as they were before the provenance repair |
| `code/ptum_q75_analytics.py` | Q75 independent analytics (no Q71–Q74 import) |
| `code/ptum_q75_engine.py` | the analysis engine (26 checks) |
| `code/ptum_q75_b_audit.py` | Track B (read-only GitHub + text audit) |
| `code/ptum_q75_regen_registers.py` | rebuilds lost derived registers, `reconstructed: true` |
| `tests/test_q75_independent_reconciliation.py` | 18 independent tests, no engine output imported |
| `Q75_RAW_EVIDENCE/` | 15 JSON evidence files |

## Reproduce

```
.venv_q73/bin/python validation/v2.7.44_q75_frc1_manuscript_reconciliation/code/ptum_q75_engine.py
.venv_q73/bin/python -m pytest validation/v2.7.44_q75_frc1_manuscript_reconciliation/tests/ -q
```

Engine: **26/26** in ~134 s. Tests: **18 passed** in ~113 s.
Track B needs `gh` (read-only API); without it the local facts and the text
audit still run and the remote facts are recorded as unavailable.

## Provenance notice

A workspace snapshot truncation destroyed the untracked `.json` evidence of Q73
and Q74 at the start of this campaign. Both engines were re-run
(Q73 29/29 in 615.7 s; Q74 30/31 in 135.1 s) and the derived registers were
rebuilt from the regenerated evidence. **Every rebuilt file carries
`"reconstructed": true` and is never presented as original provenance.**
See `Q75_EXECUTIVE_REPORT.md` §0.1 and `Q75_ERROR_GAP_REGISTER.md` §2.

## Boundaries

Gate 5 **NOT MET** · Stage-5 **CLOSED** · P01 **NOT STARTED** ·
PR #36 **OPEN** · PR #37 **OPEN/DRAFT** ·
`main.tex` unchanged (`0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa`) ·
`main.pdf` not created, regenerated or overwritten
