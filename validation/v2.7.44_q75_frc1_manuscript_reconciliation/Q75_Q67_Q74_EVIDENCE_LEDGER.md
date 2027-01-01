# Q75 — Q67–Q74 Evidence Ledger (B2)

Evidence: `Q75_RAW_EVIDENCE/Q75_B2_EVIDENCE_LEDGER.json`
Code: `code/ptum_q75_b_audit.py::b2`

## 1. Packages covered

| campaign | package | reports | JSON artefacts (at Q75 start) |
|---|---|---|---|
| Q67 | `validation/v2.7.36_q67_full_manuscript_scientific_stress_test` | 17 | 17 |
| Q68 | `validation/v2.7.37_q68_integrated_physical_closure` | 15 | 16 |
| Q69 | `validation/v2.7.38_q69_q68_forensic_normalization_reaudit` | 8 | 11 |
| Q70 | `validation/v2.7.39_q70_friedmann_mode_reheating_consistency` | 6 | 12 |
| Q71 | `validation/v2.7.40_q71_physical_mode_reheating_channel_reaudit` | 5 | 10 |
| Q72 | `validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure` | 7 | 16 |
| Q73 | `validation/v2.7.42_q73_quantum_backreaction_thermal_history_originality` | 11 | 0 → regenerated |
| Q74 | `validation/v2.7.43_q74_action_level_covariant_renormalization_tachyonic_ir_closure` | 9 | 0 → regenerated |

**Q73 and Q74 had no JSON at Q75 start** because of the workspace snapshot
truncation described in the executive report. Both engines were re-run; see §4.

All eight packages were located, so the B2 inventory covers the whole Q67–Q74
range.

## 2. The status vocabulary and the counts

Six labels, used exactly:

| label | meaning | count |
|---|---|---|
| `MANUSCRIPT_REQUIRED` | a result the manuscript must state and does not | 8 |
| `MANUSCRIPT_CORRECTION_REQUIRED` | a statement in the manuscript that is wrong or overstated | 6 |
| `VALIDATION_APPENDIX_ONLY` | belongs in the validation appendix, not the main text | 6 |
| `RESEARCH_OPEN` | an open problem, not a defect | 1 |
| `REJECTED_OR_RETRACTED` | a claim withdrawn or refuted | 1 |
| `DUPLICATE_OR_ALREADY_PRESENT` | already in `main.tex`; verification only | 1 |

Total: **23 findings**.

## 3. The twenty-three findings

### Q67 — full manuscript scientific stress test

| finding | label | report | location in `main.tex` |
|---|---|---|---|
| full Friedmann relation `H² = Σρ_i/(3M_Pl²)` and the exact background equations from the Hamilton-Jacobi form | `DUPLICATE_OR_ALREADY_PRESENT` | `TR-03_MATEMATIK.md` | ~5067 and the background section |
| limits of the observational claims (no CLASS/Cobaya-grade prediction may be claimed) | `MANUSCRIPT_REQUIRED` | `TR-07_GOZLEM.md` | abstract / conclusions |

### Q68–Q70 — `A_s`, `ε_*`, Friedmann correction, BBN, `g_*`

| finding | label | location |
|---|---|---|
| `A_s` normalisation of `V_0`, plus the exact-MS-bar route (`V0 = 2.6250e64 GeV⁴`, `H_* = 3.6211e13 GeV`) | `MANUSCRIPT_REQUIRED` | ~1457, ~1673, ~5065 (tree-level only) |
| `ε_*` definition and the exact pivot convention | `MANUSCRIPT_CORRECTION_REQUIRED` | ~1457 |
| Friedmann correction to the mode equation and the reheating consistency check | `VALIDATION_APPENDIX_ONLY` | none |
| BBN bound on `Λ`: direction of the bound and the `Σ` definition | `MANUSCRIPT_REQUIRED` | ~1222–1248 |
| `g_*(T)` vs `g_*s(T)` | `MANUSCRIPT_CORRECTION_REQUIRED` | ~1245, ~2847–2851, ~2908 |

### Q71–Q72 — modes, Wronskian, EW channels, three-body width, Yukawa, EFT

| finding | label | location |
|---|---|---|
| physical normalisation of the ψ modes (Bogoliubov coefficients, Wronskian = 1) | `VALIDATION_APPENDIX_ONLY` | none |
| Wronskian verified in double precision and again at 50-digit mpmath precision | `VALIDATION_APPENDIX_ONLY` | none |
| EW reheat channels separated by the electroweak regime (4-way split); three-body width from spinor/isospin counting | `MANUSCRIPT_REQUIRED` | ~2440–2475 |
| narrow margin of the EFT norm bound | `MANUSCRIPT_REQUIRED` | EFT discussion |
| the Yukawa hierarchy is a specific ansatz, not a general theorem | `MANUSCRIPT_CORRECTION_REQUIRED` | Yukawa / flavour section |
| `Γ = H` is a **definition** of the reheating temperature, not a thermalization proof | `MANUSCRIPT_CORRECTION_REQUIRED` | ~2440–2475 |

### Q73 — renormalization, tachyonic IR, backreaction diagnostics

| finding | label | location |
|---|---|---|
| covariant WKB/UV expansion and the **limits** of adiabatic subtraction (undefined for `P ≤ 0`) | `VALIDATION_APPENDIX_ONLY` | none |
| IR tachyonic modes are not covered by the WKB argument | `RESEARCH_OPEN` | none |
| missing finite renormalization conditions: `⟨ψ²⟩_ren`, `⟨T_μν⟩_ren` **NOT COMPUTABLE** as written | `MANUSCRIPT_REQUIRED` | quantum-sector section |
| backreaction diagnostics (`64.2`, `8.02`) are order-of-magnitude only and cutoff dependent | `VALIDATION_APPENDIX_ONLY` | none |

### Q74 — action audit, covariant renormalization, UV/IR, finite parts, conservation, backreaction

| finding | label | location |
|---|---|---|
| action audit: no `ξ_ψRψ²`, no `R²` or `R_μνR^μν` in `L_PTUM^(0)`; the dimension-5 SM portal is named but not in the leading Lagrangian | `MANUSCRIPT_REQUIRED` | ~356–364, ~946–952 |
| covariant renormalization: divergent form fixed, `W² = 0` in FRW, independent curvature basis `{1, R, R², R_μν²}` | `VALIDATION_APPENDIX_ONLY` | none |
| UV/IR separation is a valid **method** (exact modes + two-term counterterm; remainder converges) | `VALIDATION_APPENDIX_ONLY` | none |
| the finite renormalization conditions are **four groups of six** counterterm finite parts; none fixed | `MANUSCRIPT_REQUIRED` | quantum-sector section |
| sector continuity identities symbolically exact with **one shared action** | `MANUSCRIPT_CORRECTION_REQUIRED` | ~904–927 |
| backreaction: level 1 VERIFIED, level 2 NOT MET, level 3 MODEL EXTENSION REQUIRED | `MANUSCRIPT_REQUIRED` | backreaction section |

**Q75's own correction to this ledger is recorded in the JSON** under the Q74
"four conditions" entry: Q75 A2 shows the number of independent finite parts is
**six** (general metric) or **three** (homogeneous background), and that Q74's
four is a *grouping*. The label `MANUSCRIPT_REQUIRED` is unchanged — what must
be written in the manuscript is the corrected count.

## 4. Q73/Q74 artefact status after the Q75 provenance repair

| package | engine | checks | tests | evidence |
|---|---|---|---|---|
| Q73 | re-run by Q75 in 615.7 s | **29/29** | 50 passed | 12 evidence JSONs regenerated; 4 registers rebuilt from them with `"reconstructed": true` |
| Q74 | re-run by Q75 in 135.1 s | **30/31** | 23 passed, 1 failed | 10 evidence JSONs regenerated; 3 registers + 2 evidence bodies rebuilt with `"reconstructed": true` |

The single Q74 check failure is `Q74_T0e`, which now asserts **false** by design:
the 12 Q73 evidence files are *regenerated* and no longer byte-identical to the
destroyed originals, and reporting `true` would be a provenance error. The single
Q74 test failure is `test_engine_checks_all_pass`, which asserts `31/31` and
therefore cannot hold after that repair. **Neither is a scientific failure.**

## 5. Provenance statement (mandatory)

* the Q73/Q74 registers rebuilt by Q75 are **reconstructions**, flagged
  `"reconstructed": true`, and are **never** presented as original provenance;
* the original Q73/Q74 `SHA256SUMS` are preserved verbatim inside this package as
  `Q75_SNAPSHOT_Q73_SHA256SUMS.txt` and `Q75_SNAPSHOT_Q74_SHA256SUMS.txt`;
* the Q73/Q74 manifests were then rebuilt from the regenerated files
  (31 and 27 entries, all OK);
* Q71 and Q72 were **not** touched: Q71 16/16, Q72 24/24 manifest entries OK.
