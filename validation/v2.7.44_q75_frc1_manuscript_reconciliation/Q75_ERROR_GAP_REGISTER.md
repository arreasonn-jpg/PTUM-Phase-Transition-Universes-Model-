# Q75 — Error and Gap Register

Machine-readable: `Q75_ERROR_GAP_REGISTER.json`

## 1. Status vocabulary

Seven values, used everywhere in Q75:

`VERIFIED`, `CONDITIONALLY VERIFIED`, `PARTIAL`, `NOT MET`, `NOT COMPUTABLE`,
`MODEL EXTENSION REQUIRED`, `UNKNOWN`

(The **six-value** vocabulary — `MANUSCRIPT_REQUIRED`,
`MANUSCRIPT_CORRECTION_REQUIRED`, `VALIDATION_APPENDIX_ONLY`, `RESEARCH_OPEN`,
`REJECTED_OR_RETRACTED`, `DUPLICATE_OR_ALREADY_PRESENT` — applies **only** to the
B2 ledger and the B3 claims, and is used only there.)

## 2. Provenance incident (reported openly)

| item | fact |
|---|---|
| what happened | a workspace snapshot truncation destroyed the untracked `.json` evidence of Q73 and Q74 at the start of the Q75 campaign |
| effect on science | **none** — the engines are deterministic and were re-run |
| effect on provenance | the Q73/Q74 registers and two Q74 evidence bodies were rebuilt from the regenerated evidence; each carries `"reconstructed": true`; they are **not** byte-identical to the destroyed originals and are **never** presented as originals |
| original manifests | preserved verbatim in this package: `Q75_SNAPSHOT_Q73_SHA256SUMS.txt`, `Q75_SNAPSHOT_Q74_SHA256SUMS.txt` |
| manifests now | Q73 **31/31**, Q74 **27/27**, Q72 **24/24**, Q71 **16/16** |
| Q73 re-run | **29/29** in 615.7 s; tests **50 passed** |
| Q74 re-run | **30/31** in 135.1 s; tests **23 passed, 1 failed** |

**The single Q74 check failure is `Q74_T0e`.** It now reports **false** by
design: the 12 Q73 evidence files are *regenerated* and no longer
byte-identical to the destroyed originals, and reporting `true` would be a
provenance error. **The single Q74 test failure is
`test_engine_checks_all_pass`**, which asserts `31/31` and therefore cannot hold
after that repair. **Neither is a scientific failure.** No Q74 verdict changed.

### Q74 engine modifications made by Q75 (recorded)

1. **`T0e`** — no longer asserts byte-identity with files that no longer exist;
   records `evidence_bytes_identical_to_original = False` with a provenance note.
2. **`T0f`** — the destroyed `Q74_T0_Q42_DRIFT_AUDIT.json` is replaced by a
   **live re-audit** performed by the engine: run the Q42 test to reproduce the
   dirty state, audit leaf by leaf, then `git checkout` to restore.
   Result: **12 files, 24 leaf diffs, 0 outside provenance fields, tree
   restored**.

`verdicts_changed: false`. `q71_q72_touched: false`.

## 3. Q75's own errors, found and fixed — all reported

| # | error | consequence | status |
|---|---|---|---|
| 1 | ψ propagated as `dψ/dN = u′` instead of `u′ − u` | inflated the IR/tachyonic peak of the integrand by ≈2×; gave `λ⟨ψ²⟩/|m_eff²| = 127.26` and `√var/ψ_min = 11.27` against Q74's `64.84` and `8.04` | **FIXED**; after the fix `64.8396` and `8.0448` (rel. diff `3.2×10⁻⁵`, `1.6×10⁻⁵`). **The error was in Q75's code, not in Q74.** |
| 2 | the A7 UV coefficient `c₂` was compared in Q74's dimensionless convention while the integrand was built in physical units | Richardson ratio off by `H_*²` | **FIXED**; `C₂ = m_ψ²/(4π²a⁵)`, `C₀ = −q̂H_*²/(8π²a³)` |
| 3 | first pass of the B3 checks marked "`g_*` vs `g_*s`" and "`Γ=H`" as `MANUSCRIPT_CORRECTION_REQUIRED` | two false positives | **FIXED against the text**: both are `DUPLICATE_OR_ALREADY_PRESENT`. `g_*` and `g_*s` are used side by side for the same `T_rh`, and `H(T_rh)=Γ_ψ` is written as a conditional definition |
| 4 | a sympy "solve for the unknown `Ω₂`/`Ω₄`" formulation degenerated, and substituting `p₀` **before** differentiating killed `Ω′` | spurious non-zero residuals | **FIXED** by verification-by-substitution with formal ε-series division; `Ω₂` and `Ω₄` residuals are exactly **0**, and the test discriminates a 10 % wrong `Ω₄` |

## 4. Open gaps

| item | status | source |
|---|---|---|
| FRC-1 finite part `δm_ψ²` | `MODEL EXTENSION REQUIRED` | `Q75_A3_FRC1_ANCHORING.json` |
| number of independent finite conditions is **6** (general) / **3** (homogeneous), **not 4** | `VERIFIED` | `Q75_A2_FINITE_RENORMALIZATION.json` |
| a physically justified range for `c_ψ` | `UNKNOWN` | `Q75_A4_SENSITIVITY.json` |
| remainder envelope flattens in the last decade at `τ = 20, 40` | `CONDITIONALLY VERIFIED` | `Q75_A7_UV_IR_AUDIT.json` |
| adiabatic subtraction undefined where `P ≤ 0` | `NOT MET` | `Q75_A7_UV_IR_AUDIT.json` |
| level-2 / level-3 backreaction | `NOT MET` / `MODEL EXTENSION REQUIRED` | `Q75_A6_BACKREACTION.json` |
| which manuscript lineage is canonical | `UNKNOWN` | `Q75_B1_PROVENANCE.json` |
| `main.pdf` not synchronized with `main.tex` | `NOT MET` | `Q75_B1_PROVENANCE.json` |
| default-branch `main.pdf` never rebuilt from the CI artifact | `NOT MET` | `Q75_B1_PROVENANCE.json` |
| CI artifact bytes could not be downloaded/hashed from the sandbox | `NOT MET` | `Q75_B1_PROVENANCE.json` |

## 5. Boundaries preserved

| boundary | state |
|---|---|
| Gate 5 | **NOT MET** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED** |
| PR #36 | **OPEN**, unmerged, not draft |
| PR #37 | **OPEN**, draft |
| `main.tex` | unchanged, sha256 `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa` |
| `main.pdf` | not created, not regenerated, not overwritten |

## 6. Two standing rules explicitly stated

* **A `PASS` in `Q75_CHECKS.json` is a test result and is never a physical
  verification.** The engine's 26 checks and the 18 independent tests are
  reported separately in `Q75_TEST_RESULTS.json`, and no verdict in
  `Q75_CHAIN_STATUS_MATRIX.json` was promoted on the strength of a passing test.
* **No engineering/numerical maturity percentage is given** for physical theory
  completion. If one were given it would be stated explicitly as **not** a
  measure of physical completion; Q75 gives none.
