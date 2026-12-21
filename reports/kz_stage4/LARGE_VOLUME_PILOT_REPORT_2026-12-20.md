# Stage-4 Adım-5 — Large-Volume bias=0 Pilot Report

**Date:** 2026-12-20 · **Commit at generation:** `820b7fa` (dirty=True) · python 3.11.2, numpy 2.4.6
**Nature:** bias=0 control matrix (experiment_stage=4), separate from the Adım-3 pilot — results are NEVER combined with it. Not a cosmological-bias result; no annihilation test; **no `xi_eff`**.

##0. Protocol and provenance

- Design (frozen before data): `PTUM_STAGE4_LARGE_VOLUME_PILOT_DESIGN_2026-12-20.md` — L=8 excluded as scaling evidence; gate thresholds unchanged (≤15% / ≤10% /2× / t-CI); ladders re-declared there (G-A1 [L16N32→N48→N64], G-A2 endpoint L12→L24).
- Reused archives (vol_L12N24, vol_L16N32) are the Adım-3 npz files — protocol continuity proven by the cross-check in §8.
- Texture measurements (§4) are **diagnostic side measurements, NOT gates** (design §3, user directive).
- Phase-validity rules + dual classification (`validity_first`, `*_first`) carried over unchanged.

| rung | arm | L | N | dx | reused from Adım-3 |
|---|---|---|---|---|---|
| vol_L12N24 | volume | 12 | 24 | 0.5 | True |
| vol_L16N32 | volume+resolution | 16 | 32 | 0.5 | True |
| vol_L24N48 | volume | 24 | 48 | 0.5 | False |
| res_L16N48 | resolution | 16 | 48 | 0.3333 | False |
| res_L16N64 | resolution | 16 | 64 | 0.25 | False |

| label | seed | tau_c | tau_form | jump | mean²/⟨ψ²⟩ final | domains | regime |
|---|---|---|---|---|---|---|---|
| s11_vol_L12N24 | 11 | 5.758 | 12.50 | 169 | 0.131 | 244→4 | coarsening |
| s11_vol_L16N32 | 11 | 5.758 | 12.50 | 179 | 0.0268 | 522→3 | coarsening |
| s11_vol_L24N48 | 11 | 5.758 | 12.50 | 180 | 0.0421 | 1796→6 | coarsening |
| s11_res_L16N48 | 11 | 5.758 | 12.75 | 79.1 | 0.0687 | 1782→20 | coarsening |
| s11_res_L16N64 | 11 | 5.758 | 12.75 | 42.2 | 0.0738 | 4289→22 | coarsening |
| s12_vol_L12N24 | 12 | 5.758 | 13.25 | 191 | 0.011 | 230→2 | coarsening |
| s12_vol_L16N32 | 12 | 5.758 | 12.50 | 168 | 0.0893 | 550→3 | coarsening |
| s12_vol_L24N48 | 12 | 5.758 | 12.50 | 183 | 0.0259 | 1849→8 | coarsening |
| s12_res_L16N48 | 12 | 5.758 | 12.50 | 71.9 | 0.0666 | 1866→28 | coarsening |
| s12_res_L16N64 | 12 | 5.758 | 12.75 | 44.3 | 0.00981 | 4275→24 | coarsening |
| s13_vol_L12N24 | 13 | 5.758 | 12.75 | 177 | 0.0643 | 232→2 | coarsening |
| s13_vol_L16N32 | 13 | 5.758 | 12.50 | 176 | 0.0366 | 532→3 | coarsening |
| s13_vol_L24N48 | 13 | 5.758 | 12.50 | 186 | 0.00179 | 1876→6 | coarsening |
| s13_res_L16N48 | 13 | 5.758 | 12.50 | 73.1 | 0.0941 | 1727→24 | coarsening |
| s13_res_L16N64 | 13 | 5.758 | 10.00 | 23.5 | 0.547 | 4175→447 | coarsening |

##1. Q1 — Resolution convergence (G-A1, ladder L16 N32→48→64)

Finest-two-rung relative step of C_wall ≤15% AND steps decrease toward fine; effective pass additionally requires the G-D1 band ≤10% (design §5 coupling).

| window | value1 | value2 | value3 | step1 | step2(gated) | decrease | result |
|---|---|---|---|---|---|---|---|
| Formation | 22.39 | 33.97 | 45.7 | 0.5175 | 0.3452 | True | fail (finest_step_above_15pct) |
| Early coarsening | 4.867 | 4.639 | 6.214 | 0.04677 | 0.3393 | False | fail (finest_step_above_15pct) |
| Late coarsening | null | null | null | null | null | null | not_evaluable (not_evaluable_missing_rung) |
| Final | 4.293 | 3.533 | 3.326 | 0.1769 | 0.05862 | True | pass (G-A1_blocked_by_G_D1_band) |

##2. Q2 — Volume independence (G-A2, ladder L12→16→24 @dx=0.5)

Endpoint L12→L24 gated at ≤15%; L16 intermediate reported (design §2 of the large-volume addendum).

| window | value1 | value2 | value3 | step1 | step2(gated) | decrease | result |
|---|---|---|---|---|---|---|---|
| Formation | 22.38 | 22.39 | 22.33 | 0.0001901 | 0.002394 | 0.002583 | pass (None) |
| Early coarsening | 4.875 | 4.867 | 4.597 | 0.001641 | 0.05713 | 0.05558 | pass (None) |
| Late coarsening | null | null | null | null | null | null | not_evaluable (not_evaluable_missing_endpoint) |
| Final | 4.508 | 4.293 | 4.078 | 0.04774 | 0.09541 | 0.05006 | pass (None) |

##3. Q3 — Estimators reported separately (G-D1 band ≤10%)

| window | coarea mean | link mean | link/coarea | band(max) | n | G-D1 |
|---|---|---|---|---|---|---|
| Formation | 0.7053 | 2.095 | 2.97 | 2.043 | 15 | band_above_10pct |
| Early coarsening | 0.1123 | 0.1939 | 1.73 | 0.9203 | 15 | band_above_10pct |
| Late coarsening | null | null | null | null | 0 | not_evaluable_no_valid_run_window |
| Final | 0.0804 | 0.1562 | 1.94 | 1.035 | 15 | band_above_10pct |

Global band = 2.043 — ABOVE the10% gate. Per Adım-4 E5, the band is texture-sensitive; both estimators are reported above so each stands on its own record.

##4. Texture profile (diagnostic side measurement — NOT a gate)

Design §3 definitions frozen before data; see `texture_diagnostics.json` for anchors and the H1 test. Per window, mean over valid runs:

| window | f_high | contrast p90/p50 | R_wall(2,2) [limited, see E5 note] |
|---|---|---|---|
| Formation | 0.972 | 1.62 | 0.933 |
| Early coarsening | 0.589 | 7.91 | 0.902 |
| Late coarsening | null | null | null |
| Final | 0.639 | 13.2 | 0.907 |

R_wall carries no evidential weight until a revised definition is frozen (synthetic anchors showed it does not separate texture from walls — `texture_diagnostics.json` metric_limitations).

##5. G-X1 — Curvature convergence (ξ_geom ≤15%, W_coarse/W_late)

| window | ξ1 | ξ2 | ξ3 | finest step | result |
|---|---|---|---|---|---|
| Late coarsening | null | null | null | null | not_evaluable (not_evaluable_missing_rung) |
| Final | 0.01922 | 0.02022 | 0.01931 | 0.04504 | pass (None) |

##6. G-T1 / G-B1 — temporal stability and box-lock

| rung | window spread | seed spread | window_unstable | box-lock spectral frac (per window) | ξ_spec/L (Final) |
|---|---|---|---|---|---|
| vol_L12N24 | 1.69 | 0.111 | True | 1/1/null/1 (s11) | 0.784 |
| vol_L16N32 | 1.72 | 0.103 | True | 1/1/null/1 (s11) | 0.784 |
| vol_L24N48 | 1.77 | 0.0144 | True | 0.78/1/null/1 (s11) | 0.784 |
| res_L16N48 | 2.17 | 0.0817 | True | 1/1/null/1 (s11) | 0.784 |
| res_L16N64 | 2.3 | 0.316 | True | 1/1/null/1 (s11) | 0.784 |

Box-lock flags are stored per window, never scaling evidence (G-B1).

##7. G-S1 — per-rung statistics (mean ±95% CI, n=3, descriptive)

| rung | window | C_wall mean | CI½ | ξ_geom mean | CI½ | seeds (C_wall) |
|---|---|---|---|---|---|---|
| vol_L12N24 | Formation | 22.38 | 0.22 | 0.01509 | 0.00013 | 22.3, 22.4, 22.5 |
| vol_L12N24 | Early coarsening | 4.875 | 0.95 | 0.025 | 0.00089 | 4.43, 5.11, 5.08 |
| vol_L12N24 | Late coarsening | null | null | null | null | null, null, null |
| vol_L12N24 | Final | 4.508 | 1.1 | 0.02001 | 0.00039 | 4, 4.84, 4.67 |
| vol_L16N32 | Formation | 22.39 | 0.077 | 0.01516 | 3.5e-05 | 22.4, 22.4, 22.4 |
| vol_L16N32 | Early coarsening | 4.867 | 0.93 | 0.02407 | 0.0015 | 4.99, 5.16, 4.45 |
| vol_L16N32 | Late coarsening | null | null | null | null | null, null, null |
| vol_L16N32 | Final | 4.293 | 0.91 | 0.01922 | 0.00068 | 4.44, 4.56, 3.87 |
| vol_L24N48 | Formation | 22.33 | 0.074 | 0.01513 | 7.8e-05 | 22.3, 22.4, 22.3 |
| vol_L24N48 | Early coarsening | 4.597 | 0.15 | 0.02416 | 0.00057 | 4.67, 4.56, 4.56 |
| vol_L24N48 | Late coarsening | null | null | null | null | null, null, null |
| vol_L24N48 | Final | 4.078 | 0.096 | 0.01937 | 0.00025 | 4.12, 4.05, 4.06 |
| res_L16N48 | Formation | 33.97 | 0.21 | 0.01001 | 3.9e-05 | 34, 34, 33.9 |
| res_L16N48 | Early coarsening | 4.639 | 0.79 | 0.02431 | 0.0014 | 4.85, 4.79, 4.28 |
| res_L16N48 | Late coarsening | null | null | null | null | null, null, null |
| res_L16N48 | Final | 3.533 | 0.55 | 0.02022 | 0.00041 | 3.69, 3.62, 3.28 |
| res_L16N64 | Formation | 45.7 | 0.081 | 0.007517 | 2.2e-05 | 45.7, 45.7, 45.7 |
| res_L16N64 | Early coarsening | 6.214 | 3.4 | 0.01979 | 0.0057 | 5.84, 5.09, 7.71 |
| res_L16N64 | Late coarsening | null | null | null | null | null, null, null |
| res_L16N64 | Final | 3.326 | 2.2 | 0.01931 | 0.0069 | 4.13, 3.47, 2.39 |

##8. Protocol continuity vs Adım-3 (reused rungs)

| label | compared | max|Δ| (window aggregates) |
|---|---|---|
| s11_vol_L12N24 | 15 | 0 |
| s12_vol_L12N24 | 15 | 0 |
| s13_vol_L12N24 | 15 | 0 |
| s11_vol_L16N32 | 15 | 0 |
| s12_vol_L16N32 | 15 | 0 |
| s13_vol_L16N32 | 15 | 0 |

Any nonzero delta would mean the reused archives or the measurement path drifted from Adım-3.

##9. Gates and verdicts

| Gate / verdict | Result |
|---|---|
| G-A1 resolution arm | **not_converged** (evaluable: Formation, Early coarsening, Final) |
| G-A2 volume arm | **stable** (evaluable: Formation, Early coarsening, Final) |
| G-X1 curvature | **converged** |
| G-D1 estimator band | **above_10pct** (global 2.043) |
| G-T1 / G-S1 / G-B1 | §6 / §7 / flags stored |
| G-R1 registry | T6 separation enforced by suite |

##10. What this does NOT establish

- No cosmological-bias claim; `annihilation_tested = False`, `gate5_met = False` recorded per run.
- No `xi_eff`, no annihilation coefficient, no literature comparison of ξ or C_wall.
- No comparison against Adım-3 numbers in this document (separate-file principle); L=8 is never scaling evidence.
- Texture diagnostics are not acceptance gates; n=3 seeds is descriptive; a failed gate is recorded as failed — no tolerance was moved after these results existed.
