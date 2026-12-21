# Stage-4 Bias=0 Pilot — Resolution / Volume / Estimator Gates

**Date:**2026-12-19 · **Commit at generation:** `820b7fa` (dirty=true) · python 3.11.2, numpy 2.4.6
**Nature:** new bias=0 control runs (experiment_stage=4) — the first Stage-4 *physical* data, control arm only. Not a cosmological-bias result, no annihilation test, **no `xi_eff`**. Stored separately from the Adım-2 retrospective; the two are never combined.

##0. Matrix and provenance

- Design: `PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md` §4/§5 (frozen) + user revision2026-12-19: resolution ladder starts at N ≥ 24 (Stage-1's N=16 rung already shown insufficient — the design's own extend-to-48 trigger had fired).
-18 runs: resolution {24,32,48}@L=8 (dx0.333/0.25/0.167) × seeds {11,12,13}; volume (8,16),(12,24),(16,32)@dx=0.5 × seeds; bias=0 hardcoded in `run_kz_stage1`; tau∈(0,20),81 outputs, float32 psi_history (design §2.2).
- Measurement: archives read back through the same `measure_run`/`geometry_snapshot` as Adım-2 (single source). Archives are local (`pilot_npz/`, gitignored); SHA-256 below.
- Records regenerated 2026-12-20 after a transient-tier loss: all 18 archives re-created by the frozen protocol and verified **SHA-256-identical to the originals (18/18)**; gates, verdicts and the Stage-1 cross-check are unchanged. Per directive, every window now stores its pre-rule classification (`validity_first` / `*_first` aggregates) next to the post-rule state, so the effect of the later-added phase-validity rules can be examined independently.

| rung | arm | L | N | dx |
|---|---|---|---|---|
| vol_L8N16 | volume | 8 | 16 | 0.5 |
| res_N24 | resolution | 8 | 24 | 0.3333 |
| vol_L12N24 | volume | 12 | 24 | 0.5 |
| res_N32 | resolution | 8 | 32 | 0.25 |
| vol_L16N32 | volume | 16 | 32 | 0.5 |
| res_N48 | resolution | 8 | 48 | 0.1667 |

| label | seed | tau_c | tau_form | jump | mean²/⟨ψ²⟩ final | domains | regime | npz SHA-256 |
|---|---|---|---|---|---|---|---|---|
| s11_vol_L8N16 | 11 | 5.758 | 9.75 | 84.3 | 0.558 | 57→12 | coarsening | `aa6da3d0caf40989…` |
| s11_res_N24 | 11 | 5.758 | 0.25 | 1.35 | 0.99 | 212→346 | coarsening | `787df264b13679d2…` |
| s11_vol_L12N24 | 11 | 5.758 | 12.50 | 169 | 0.131 | 244→4 | coarsening | `2126556fe012d593…` |
| s11_res_N32 | 11 | 5.758 | 12.75 | 39.4 | 0.0779 | 540→5 | coarsening | `a4df008c476c1893…` |
| s11_vol_L16N32 | 11 | 5.758 | 12.50 | 179 | 0.0268 | 522→3 | coarsening | `16d84807c61a87a6…` |
| s11_res_N48 | 11 | 5.758 | 0.00 | 1 | 0.985 | 1831→3282 | coarsening | `b6a03da1768f4656…` |
| s12_vol_L8N16 | 12 | 5.758 | 12.25 | 103 | 0.454 | 56→10 | coarsening | `61983d6dd71866da…` |
| s12_res_N24 | 12 | 5.758 | 11.50 | 58.2 | 0.248 | 254→11 | coarsening | `fcea83c2fd240b57…` |
| s12_vol_L12N24 | 12 | 5.758 | 13.25 | 191 | 0.011 | 230→2 | coarsening | `50faee20e5787b33…` |
| s12_res_N32 | 12 | 5.758 | 12.75 | 41.1 | 0.0705 | 536→3 | coarsening | `3b1fb200ee10df2b…` |
| s12_vol_L16N32 | 12 | 5.758 | 12.50 | 168 | 0.0893 | 550→3 | coarsening | `9faef58b5881de24…` |
| s12_res_N48 | 12 | 5.758 | 0.00 | 1 | 0.983 | 1774→3194 | coarsening | `7ec750ad66aa931b…` |
| s13_vol_L8N16 | 13 | 5.758 | 12.50 | 146 | 0.234 | 75→2 | coarsening | `5adef5782bc2ffcc…` |
| s13_res_N24 | 13 | 5.758 | 9.75 | 36.7 | 0.548 | 267→20 | coarsening | `58c1e58bfa4c1027…` |
| s13_vol_L12N24 | 13 | 5.758 | 12.75 | 177 | 0.0643 | 232→2 | coarsening | `9328d723d87449d7…` |
| s13_res_N32 | 13 | 5.758 | 0.00 | 1 | 0.992 | 542→847 | coarsening | `6b5a5a7e845fb860…` |
| s13_vol_L16N32 | 13 | 5.758 | 12.50 | 176 | 0.0366 | 532→3 | coarsening | `121559cfe1598ea3…` |
| s13_res_N48 | 13 | 5.758 | 0.00 | 1 | 0.985 | 1720→2887 | coarsening | `e9ce9050e76807a5…` |

**Rung behavior note (observed, recorded, not filtered):** several resolution-arm rungs end **single-phase-like** — N=48 for ALL three seeds, N=24 for seed11, N=32 for seed13 (volume arm: none) — and the frozen variance-based formation rule then misfires (`formation variance jump` ≈1 instead of ≳84, `tau_form` at the second output step, `mean²/⟨ψ²⟩` →1 with domain counts *rising* on noise). Two definitional validity rules were added on2026-12-19 after this was observed — `formation_rule_misfire` (nulls the tau_form-derived windows W_form/W_coarse for such runs) and `window_precedes_quench` (a window ending before tau_c cannot measure post-quench physics). They are phase definitions disclosed here per design §8; **no gate threshold changed**, and the affected rungs stay in the matrix — their geometry is measured and reported like every other rung.

##1. Q1 — Is the resolution sufficient? (G-A1, ≤15 % finest step)

| Pencere | C_wall N=24 | N=32 | N=48 | step 24→32 | step 32→48 (gated) | steps decrease | G-A1 |
|---|---|---|---|---|---|---|---|
| Formation | 34.21 | 45.73 | 68.93 | 0.3368 | 0.5074 | False | False (finest_step_above_15pct) |
| Early coarsening | null | null | null | null | null | None | not_evaluable |
| Late coarsening | null | null | null | null | null | None | not_evaluable |
| Final | 2.572 | 3.702 | 0.5598 | 0.4395 | 0.8488 | False | False (finest_step_above_15pct) |

Seed-mean values with95 % CI: §6 stats table. G-A1 columns show the design §5 rule (finest-two-rung ≤15 % **and** steps decrease toward fine); the effective pass additionally requires the G-D1 band ≤10 % (coupling declared in the design, applied here).

##2. Q2 — Is the geometry volume-independent? (G-A2, ≤15 % endpoint)

| Pencere | C_wall L=8 | L=12 | L=16 (dx=0.5) | rel8→12 | rel12→16 | rel8→16 (gated) | G-A2 |
|---|---|---|---|---|---|---|---|
| Formation | 22.12 | 22.38 | 22.39 | 0.01178 | 0.0001901 | 0.01197 | pass |
| Early coarsening | 4.55 | 4.875 | 4.867 | 0.07147 | 0.001641 | 0.06972 | pass |
| Late coarsening | null | null | null | null | null | null | not_evaluable |
| Final | 3.547 | 4.508 | 4.293 | 0.271 | 0.04774 | 0.2103 | fail |

##3. Q3 — Do the two area estimators agree? (G-D1, band ≤10 %)

| Pencere | band = max |coarea−link|/coarea (all valid run-windows) | n | G-D1 |
|---|---|---|---|
| Formation | 2.066 | 18 | fail (band_above_10pct) |
| Early coarsening | 0.9203 | 13 | fail (band_above_10pct) |
| Late coarsening | null | 0 | fail (not_evaluable_no_valid_run_window) |
| Final | 1.105 | 18 | fail (band_above_10pct) |

**Global band = 2.066** over 3 valid run-windows → ABOVE the10 % gate; per the design §5 coupling this blocks G-A1 from passing.

Band per rung (does the disagreement close as dx →0?):

| rung | dx | band (max over that rung's valid windows) | n |
|---|---|---|---|
| vol_L8N16 | 0.5 | 1.915 | 9 |
| res_N24 | 0.3333 | 2.013 | 8 |
| vol_L12N24 | 0.5 | 1.922 | 9 |
| res_N32 | 0.25 | 2.047 | 8 |
| vol_L16N32 | 0.5 | 1.923 | 9 |
| res_N48 | 0.1667 | 2.066 | 6 |

##4. G-X1 — Curvature convergence (ξ_geom, ≤15 % finest step)

| Pencere | ξ N=24 | N=32 | N=48 | step32→48 | G-X1 |
|---|---|---|---|---|---|
| Late coarsening | null | null | null | null | not_evaluable |
| Final | 0.01374 | 0.01644 | 0.003006 | 0.8172 | fail (finest_step_above_15pct) |

##5. G-T1 / G-B1 — temporal stability and box-lock

| rung | window spread | seed spread | window_unstable | box-lock spectral frac (per window) |
|---|---|---|---|---|
| vol_L8N16 | 1.844 | 0.2123 | True | 1/1/null/1 (s11) |
| res_N24 | 1.72 | 0.5886 | True | 1/1/1/1 (s11) |
| vol_L12N24 | 1.688 | 0.1109 | True | 1/1/null/1 (s11) |
| res_N32 | 1.7 | 0.5121 | True | 1/1/null/1 (s11) |
| vol_L16N32 | 1.721 | 0.1034 | True | 1/1/null/1 (s11) |
| res_N48 | 1.968 | 0.1795 | True | 1/0.56/1/1 (s11) |

Box-lock rows are stored with every value (design G-B1) and are **never** used as scaling evidence.

##6. G-S1 — per-rung statistics (mean ±95 % CI, n = 3, descriptive)

| rung | pencere | C_wall mean | CI½ | ξ_geom mean | CI½ | seeds (C_wall) |
|---|---|---|---|---|---|---|
| vol_L8N16 | Formation | 22.12 | 0.74 | 0.01511 | 0.0001 | 22.3, 21.8, 22.3 |
| vol_L8N16 | Early coarsening | 4.55 | 1.2 | 0.02504 | 0.0075 | 4.83, 3.97, 4.84 |
| vol_L8N16 | Late coarsening | null | null | null | null | null, null, null |
| vol_L8N16 | Final | 3.547 | 1.9 | 0.01837 | 0.002 | 2.85, 3.45, 4.34 |
| res_N24 | Formation | 34.21 | 0.29 | 0.01003 | 6.6e-05 | 34.2, 34.3, 34.1 |
| res_N24 | Early coarsening | 6.86 | 2.8 | 0.02655 | 0.0047 | null, 6.2, 7.52 |
| res_N24 | Late coarsening | null | null | null | null | null, null, null |
| res_N24 | Final | 2.572 | 5.1 | 0.01374 | 0.021 | 0.312, 4.34, 3.06 |
| vol_L12N24 | Formation | 22.38 | 0.22 | 0.01509 | 0.00013 | 22.3, 22.4, 22.5 |
| vol_L12N24 | Early coarsening | 4.875 | 0.95 | 0.025 | 0.00089 | 4.43, 5.11, 5.08 |
| vol_L12N24 | Late coarsening | null | null | null | null | null, null, null |
| vol_L12N24 | Final | 4.508 | 1.1 | 0.02001 | 0.00039 | 4, 4.84, 4.67 |
| res_N32 | Formation | 45.73 | 0.17 | 0.007545 | 3.2e-05 | 45.8, 45.7, 45.6 |
| res_N32 | Early coarsening | 6.613 | 1.2 | 0.02241 | 0.0027 | 6.34, 6.89, null |
| res_N32 | Late coarsening | null | null | null | null | null, null, null |
| res_N32 | Final | 3.702 | 7.3 | 0.01644 | 0.027 | 5.1, 5.69, 0.321 |
| vol_L16N32 | Formation | 22.39 | 0.077 | 0.01516 | 3.5e-05 | 22.4, 22.4, 22.4 |
| vol_L16N32 | Early coarsening | 4.867 | 0.93 | 0.02407 | 0.0015 | 4.99, 5.16, 4.45 |
| vol_L16N32 | Late coarsening | null | null | null | null | null, null, null |
| vol_L16N32 | Final | 4.293 | 0.91 | 0.01922 | 0.00068 | 4.44, 4.56, 3.87 |
| res_N48 | Formation | 68.93 | 0.085 | 0.005026 | 2.8e-05 | 69, 68.9, 68.9 |
| res_N48 | Early coarsening | null | null | null | null | null, null, null |
| res_N48 | Late coarsening | null | null | null | null | null, null, null |
| res_N48 | Final | 0.5598 | 0.25 | 0.003006 | 0.00031 | 0.467, 0.668, 0.545 |

##7. Gates and verdicts

| Gate / verdict | Result |
|---|---|
| G-A1 resolution arm | **not_converged** (evaluable windows: Formation, Final) |
| G-A2 volume arm | **not_stable** (evaluable: Formation, Early coarsening, Final) |
| G-X1 curvature | **not_converged** (evaluable: Final) |
| G-D1 estimator band | **above_10pct** (global 2.066) |
| G-T1 temporal | per-rung flags in §5 |
| G-S1 statistics | §6 (n = 3, descriptive only) |
| G-B1 box-lock | flags on every row; excluded from scaling |
| G-R1 registry | T6 separation enforced by `tests/test_ptum_stage4_geometry.py` (suite) |

##8. Cross-check vs Stage-1 (bit-identical rerun)

| comparison | max|Δ| tau | H | Phi_mean | psi_variance | psi_history (f32) |
|---|---|---|---|---|---|
| s11_vol_L8N16 vs stage1 resolution_N16 | 0 | 0 | 0 | 0 | 0 |

Same seed/grid/solver as Stage-1's `resolution_N16` — the scalar series must reproduce exactly; any nonzero delta would mean the pilot protocol drifted from Stage-1.

##9. What this does NOT establish

- No cosmological-bias claim: every run is bias = 0 control; `annihilation_tested = False`, `gate5_met = False` recorded per run.
- No `xi_eff`, no annihilation coefficient, no literature comparison of ξ or C_wall (design §8 guardrail3).
- Box-locked rows are measurements, never scaling evidence.
- n = 3 seeds: statistics are descriptive; no pass/fail on CI width.
- A failed gate is recorded as failed — no tolerance was moved after these results existed.
