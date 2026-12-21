# PTUM Stage-4 Adım-7 — G-D1 Fiziksel Yorumlama ve Estimator Sistematiği (2026-12-21)

Input: `reports/kz_stage4/largevol_records.json` (SHA-256 `700c49f0dc0dd5e3…`), read-only; **no new simulation matrix**. Estimator'lar/kapılar DEĞİŞMEDİ. Design frozen before analysis: `reports/PTUM_STAGE4_GD1_INTERPRETATION_DESIGN_2026-12-21.md`.

##0. Research question (frozen)

> Final penceresinde coarea ve link estimatorleri arasındaki farkın, ağın fiziksel doku yapısından mı yoksa sayısal çözünürlük ve estimator tanımlarından mı kaynaklandığını bağımsız biçimde ayırabilir miyiz?

##0b. Evidence tiers (distinct claims — user directive)

- **Tier 1 (committed integrity):** kz SHA256SUMS 16/16, manifest 198/198, PRE_LOSS unchanged = True.
- **Tier 2 (LOCAL raw npz):** current machine 0/15 → `absent_local_only`; Adım-6 time-of-verification record: **15/15 SHA-256** (committed `final_verify_evidence.json`) — LOCAL-ONLY archives; **CI green does NOT re-verify raw npz**.
- **Tier 3 (CI):** archive-less checkout runs code/tests; run id in the CLASSES ledger at ship time.

##1. Axis A — Resolution at the same physical setup (L=16 ladder)

| window | band N32 | band N48 | band N64 | r=N64/N32 | class | ratio link/coarea N32→N64 | reaches ≤10% |
|---|---|---|---|---|---|---|---|
| Formation | 1.923 | 1.998 | 2.043 | 1.063 | dx_flat | 2.915 → 2.996 → 3.038 | False |
| Early coarsening | 0.8615 | 0.67 | 0.516 | 0.599 | dx_flat | 1.856 → 1.648 → 1.469 | False |
| Late coarsening | null | null | null | null | no_data | null → null → null | False |
| Final | 1.033 | 0.8623 | 0.6979 | 0.6759 | dx_flat | 2.029 → 1.862 → 1.692 | False |

Consistency vs stored `band_by_rung`: max|Δ| = 0 (independent mirror).

##2. Axis B — Texture at fixed resolution (dx = 0.5, 27 cells)

- Spearman(dual_diff, contrast) ρ = -0.4408 (n=27); Spearman(dual_diff, f_high) ρ = 0.9096 (n=27).
- Classification: **texture_coupled** (frozen rules: max|ρ| ≥ 0.70 with n ≥ 25) — driven by the f_high axis (positive: denser high-frequency texture ⇔ larger estimator gap); the contrast axis is weak-negative.
- Within-run ordering (dual vs contrast, k/15): **0/15** → ordering_not_concordant. Reading: 0/15 means the orders are systematically REVERSED (Formation: lowest contrast, highest gap) — an inverse coupling, still structure; the exact-match rule was frozen pre-analysis and is not redefined here.
- Reading limitation: the 27 cells are window-structured (between-window variation dominates); the seed-spread vs volume-shift decomposition (evidence §axis_B) quantifies the within-rung component.

##3. Axis C — Estimator response to geometric profiles (REUSED E1–E5)

- Clean-profile bias rule (`|link/coarea − 1| > 0.1 on ANY clean fixture at n ≥ 48`) → **present = False** (rows in evidence).
- Smooth max rel err (n≥32): coarea 0.05545, link 0.03594.
- Pure-noise ratio mean = 3.321; bimodal slab rows and noise ladder (plane n=48) in evidence.
- Geometry fixture ratios (plane/sphere/cylinder snapshots): evidence §axis_C. Mapping is descriptive — **no winner declared** (E1–E5 binding).
- Observed regime mapping (descriptive): Final ratio over the dx ladder 1.692–2.029 (mean 1.861) sits at the noise-ladder s=2 band (1.956); Formation 2.915–3.038 approaches the pure-noise limit 3.321; clean fixtures at n≥48 all within ±3 % of unity.

##4. Axis D — How much C_wall is affected

| window | rung | C_wall (coarea, gate) | C_wall (link, twin) | link/coarea | rel gap |
|---|---|---|---|---|---|
| Formation | vol_L12N24 | 22.38 | 65.14 | 2.91 | 1.91 |
| Formation | vol_L16N32 | 22.39 | 65.25 | 2.914 | 1.914 |
| Formation | vol_L24N48 | 22.33 | 64.94 | 2.908 | 1.908 |
| Formation | res_L16N48 | 33.97 | 101.8 | 2.995 | 1.995 |
| Formation | res_L16N64 | 45.7 | 138.8 | 3.038 | 2.038 |
| Early coarsening | vol_L12N24 | 4.875 | 9.188 | 1.885 | 0.8847 |
| Early coarsening | vol_L16N32 | 4.867 | 9.035 | 1.856 | 0.8564 |
| Early coarsening | vol_L24N48 | 4.597 | 8.523 | 1.854 | 0.8542 |
| Early coarsening | res_L16N48 | 4.639 | 7.647 | 1.648 | 0.6483 |
| Early coarsening | res_L16N64 | 6.214 | 9.135 | 1.47 | 0.4701 |
| Final | vol_L12N24 | 4.508 | 9.153 | 2.03 | 1.03 |
| Final | vol_L16N32 | 4.293 | 8.714 | 2.03 | 1.03 |
| Final | vol_L24N48 | 4.078 | 8.28 | 2.03 | 1.03 |
| Final | res_L16N48 | 3.533 | 6.583 | 1.863 | 0.8631 |
| Final | res_L16N64 | 3.326 | 5.633 | 1.694 | 0.6935 |

Counterfactual link-based ladders: labeled `sensitivity_not_a_gate` in evidence — **stored verdicts remain authoritative and unchanged**.

##5. Axis E — Separation matrix (the answer)

| hypothesis | claim | signature | observed | verdict |
|---|---|---|---|---|
| H_res | difference originates from numerical resolution | Axis A Final = dx_closing | dx_flat | **unsupported** |
| H_tex | texture-activated estimator-definition sensitivity | Axis B texture_coupled OR ordering_concordant | texture_coupled | **supported** |
| H_def | intrinsic definition/profile bias without texture | Axis C clean_profile_bias present | False | **unsupported** |

Answer: H_res=unsupported; H_tex=supported; H_def=unsupported — separation reported exactly as evidenced (including partial/mixed outcomes); no hypothesis is promoted beyond its frozen signature

Interpretation (within the frozen signatures): the difference separates onto the TEXTURE axis — clean profiles agree to ≤3 % at n≥48 (H_def unsupported), the band does not close with dx (H_res unsupported), and the gap tracks texture density (H_tex supported) — i.e. texture-activated estimator-definition sensitivity, NOT discretization error. This is an interpretation of the separation, not a calibration and not a winner between estimators.

##6. Non-claims (verbatim)

- No estimator changed, reconciled, or fitted to the other; no zero-forcing; gates/thresholds/verdicts unchanged (sensitivity blocks labeled sensitivity_not_a_gate).
- No winner declared between coarea and link; the Final systematic difference stays a DOCUMENTED systematic difference (E5).
- No physical coefficient; no C_wall calibration; internal consistency never equals physical correctness.
- CI success does NOT re-verify raw npz: npz SHA-256 15/15 is LOCAL-ONLY evidence (Tier 2); CI runs without the archives and asserts graceful absence (Tier 3).
- R_curv is not an annihilation radius; H1 stays diagnostic-only; Formation/Early stay the texture arm; four-thing separation holds; Gate 5 = NOT MET.

##7. Bottom line

- Research question answered per frozen signatures: H_res=unsupported; H_tex=supported; H_def=unsupported — separation reported exactly as evidenced (including partial/mixed outcomes); no hypothesis is promoted beyond its frozen signature.
- Estimators/gates unchanged; no winner; no coefficient; **Gate 5 = NOT MET**.
