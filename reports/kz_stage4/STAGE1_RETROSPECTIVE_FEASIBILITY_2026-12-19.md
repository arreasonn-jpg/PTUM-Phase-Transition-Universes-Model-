# Stage-1 NPZ Retrospective Feasibility — New Estimator on Old Data

**Date:** 2026-12-19 · **Branch commit:** `aac18f0` (dirty=true)
**Nature:** retrospective re-measurement of seven existing Stage-1 archives. No simulation rerun, no source array modified (SHA-256 below), results stored separately and **never combined** with future Stage-4 pilot measurements. **No `xi_eff` anywhere** — Stage-1 data does not determine the dynamical annihilation coefficient.

## 1. Inputs (read-only) and recorded SHA-256

| label | N | seed | arm | tau_c | tau_form | npz SHA-256 | summary SHA-256 |
|---|---|---|---|---|---|---|---|
| resolution_N8 | 8 | 11 | resolution | 5.758 | 12.50 | `1ac3947b1bc9e7dc…` | `96a16d2bb964db39…` |
| resolution_N12 | 12 | 11 | resolution | 5.758 | 12.75 | `ca9e26d79295c6e8…` | `f6b8d099520901c2…` |
| resolution_N16 | 16 | 11 | resolution | 5.758 | 9.75 | `3c9ebd5ca721375f…` | `040463d16f16409a…` |
| seed_12 | 12 | 12 | seed | 5.758 | 9.50 | `d2778375bf4b8c27…` | `4c421b5e31a6f0be…` |
| seed_13 | 12 | 13 | seed | 5.758 | 12.50 | `5fff52f5993ef281…` | `9477f19080fa8c76…` |
| quench_start_1p10 | 12 | 11 | quench | 8.258 | 13.75 | `4680c0d3601ca0a0…` | `db7a57c16e3fef13…` |
| quench_velocity_-0p1 | 12 | 11 | quench | 0.514 | 5.00 | `7d2e10b4402bb91a…` | `e86074f039d13fe6…` |

Full hashes: `stage1_retrospective_records.json` (`sources` block).

## 2. Frozen protocol

- **Estimator:** `ptum_stage4_geometry.geometry_snapshot` (same module as the synthetic evidence package) — coarea A/V, link A/V, `kappa_abs_area_mean`, `R_curv = 1/⟨|κ|⟩_A`, `xi_geom = H·R_curv`, `C_wall = (A/V)/H`, per-frame spectral box-lock. Amplitude-invariant, tested T1–T7.
- **Windows** (frozen `window_mask`, temporal one-to-one mapping; a failing window never invalidates another):
  - Formation → `W_birth` [tau_c+0.125, tau_c+2.25]
  - Early coarsening → `W_form` [tau_form, tau_form+2]
  - Late coarsening → `W_coarse` [tau_form+4, tau_form+8] (frozen guard tau_form+8 ≤ 16)
  - Final → `W_late` [16, 20] (ends on the last recorded frame)
- **Gates (pre-declared):** G1 finest step |Δ|/ref ≤ 15%; G2 volume ≤ 15% (not evaluable — single box); G3 dual-area ≤ 10%; G4 box-lock keeps value, never scaling evidence; G5 invalid window → null + reason.

## 3. Main results (per run × window)

| Run | Seed | N | Pencere | C_wall | xi_geom | A/V farkı (coarea vs link) | Box-lock (spec/curv frac) | Geçerlilik |
|---|---|---|---|---|---|---|---|---|
| resolution_N8 | 11 | 8 | Formation | 11.13 ± 0.58 | 0.03117 | 1.735 | 1.00/0.00 | valid |
| resolution_N8 | 11 | 8 | Early coarsening | 3.723 ± 0.15 | 0.02097 | 1.345 | 1.00/0.00 | valid |
| resolution_N8 | 11 | 8 | Late coarsening | null ± null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| resolution_N8 | 11 | 8 | Final | 3.598 ± 0.052 | 0.01917 | 1.437 | 1.00/0.00 | valid |
| resolution_N12 | 11 | 12 | Formation | 16.85 ± 0.79 | 0.02043 | 1.833 | 1.00/0.00 | valid |
| resolution_N12 | 11 | 12 | Early coarsening | 5.616 ± 0.16 | 0.02478 | 0.9895 | 1.00/0.00 | valid |
| resolution_N12 | 11 | 12 | Late coarsening | null ± null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| resolution_N12 | 11 | 12 | Final | 5.366 ± 0.057 | 0.02077 | 1.095 | 1.00/0.00 | valid |
| resolution_N16 | 11 | 16 | Formation | 22.28 ± 1.1 | 0.01508 | 1.915 | 1.00/0.00 | valid |
| resolution_N16 | 11 | 16 | Early coarsening | 4.831 ± 0.81 | 0.02847 | 0.7203 | 1.00/0.00 | valid |
| resolution_N16 | 11 | 16 | Late coarsening | null ± null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| resolution_N16 | 11 | 16 | Final | 2.846 ± 0.037 | 0.01752 | 1.02 | 1.00/0.00 | valid |
| seed_12 | 12 | 12 | Formation | 16.71 ± 0.94 | 0.02046 | 1.798 | 1.00/0.00 | valid |
| seed_12 | 12 | 12 | Early coarsening | 4.51 ± 1.1 | 0.01906 | 0.8472 | 1.00/0.00 | valid |
| seed_12 | 12 | 12 | Late coarsening | null ± null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| seed_12 | 12 | 12 | Final | 1.563 ± 0.032 | 0.01382 | 1.182 | 1.00/0.00 | valid |
| seed_13 | 13 | 12 | Formation | 16.41 ± 1.2 | 0.02018 | 1.776 | 1.00/0.00 | valid |
| seed_13 | 13 | 12 | Early coarsening | 3.438 ± 0.21 | 0.02136 | 0.9909 | 1.00/0.00 | valid |
| seed_13 | 13 | 12 | Late coarsening | null ± null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| seed_13 | 13 | 12 | Final | 3.156 ± 0.023 | 0.01907 | 1.121 | 1.00/0.00 | valid |
| quench_start_1p10 | 11 | 12 | Formation | 15.28 ± 0.85 | 0.02183 | 1.717 | 1.00/0.00 | valid |
| quench_start_1p10 | 11 | 12 | Early coarsening | 7.213 ± 0.35 | 0.02253 | 1.006 | 1.00/0.00 | valid |
| quench_start_1p10 | 11 | 12 | Late coarsening | null ± null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| quench_start_1p10 | 11 | 12 | Final | 6.938 ± 0.13 | 0.01943 | 1.103 | 1.00/0.00 | valid |
| quench_velocity_-0p1 | 11 | 12 | Formation | 10.36 ± 1 | 0.03793 | 1.378 | 1.00/0.00 | valid |
| quench_velocity_-0p1 | 11 | 12 | Early coarsening | 7.371 ± 0.23 | 0.02271 | 1.187 | 1.00/0.00 | valid |
| quench_velocity_-0p1 | 11 | 12 | Late coarsening | 8.684 ± 0.36 | 0.01605 | 1.255 | 1.00/0.00 | valid |
| quench_velocity_-0p1 | 11 | 12 | Final | 10.86 ± 0.39 | 0.01094 | 1.28 | 1.00/0.00 | valid |

`A/V farkı` = |mean(A_coarea) − mean(A_link)| / mean(A_coarea) inside the window (G3, gate ≤ 0.10). Box-lock fractions are over window frames: spectral = k_peak on the fundamental shell or ξ_spec/L > 0.4; curvature = R_curv > 0.25·L (G4: values above are kept but never used as scaling evidence).

## 4. Resolution ladder (seed-11 arm, fixed L = 8/μ) — G1

| Pencere | Metric | N=8 | N=12 | N=16 | rel(N12 vs N8) | rel(N16 vs N12) — finest step | G1 ≤15% |
|---|---|---|---|---|---|---|---|
| Formation | C_wall | 11.13 | 16.85 | 22.28 | 0.5148 | 0.3218 | fail |
| Formation | xi_geom | 0.03117 | 0.02043 | 0.01508 | 0.3445 | 0.2621 | fail |
| Early coarsening | C_wall | 3.723 | 5.616 | 4.831 | 0.5084 | 0.1397 | pass |
| Early coarsening | xi_geom | 0.02097 | 0.02478 | 0.02847 | 0.1821 | 0.1488 | pass |
| Late coarsening | C_wall | null | null | null | null | null | not_evaluable |
| Late coarsening | xi_geom | null | null | null | null | null | not_evaluable |
| Final | C_wall | 3.598 | 5.366 | 2.846 | 0.4915 | 0.4697 | fail |
| Final | xi_geom | 0.01917 | 0.02077 | 0.01752 | 0.08352 | 0.1566 | fail |

## 5. Seed summary (N = 12: seeds 11 / 12 / 13) — spread reported, not gated here

| Pencere | Metric | s11 | s12 | s13 | mean | std | spread (max−min)/mean |
|---|---|---|---|---|---|---|---|
| Formation | C_wall | 16.85 | 16.71 | 16.41 | 16.66 | 0.1851 | 0.02671 |
| Formation | xi_geom | 0.02043 | 0.02046 | 0.02018 | 0.02036 | 0.0001255 | 0.01369 |
| Early coarsening | C_wall | 5.616 | 4.51 | 3.438 | 4.521 | 0.8892 | 0.4817 |
| Early coarsening | xi_geom | 0.02478 | 0.01906 | 0.02136 | 0.02173 | 0.002353 | 0.2635 |
| Late coarsening | C_wall | null | null | null | null | null | null |
| Late coarsening | xi_geom | null | null | null | null | null | null |
| Final | C_wall | 5.366 | 1.563 | 3.156 | 3.362 | 1.559 | 1.131 |
| Final | xi_geom | 0.02077 | 0.01382 | 0.01907 | 0.01789 | 0.002957 | 0.3885 |

## 6. Quench arm (IC / velocity variants) — separate, outside G1/G3 gates

| run | regime (recorded) | Pencere | C_wall | xi_geom | A/V farkı | Box-lock spec | Geçerlilik |
|---|---|---|---|---|---|---|
| quench_start_1p10 | coarsening | Formation | 15.28 | 0.02183 | 1.717 | 1.00 | valid |
| quench_start_1p10 | coarsening | Early coarsening | 7.213 | 0.02253 | 1.006 | 1.00 | valid |
| quench_start_1p10 | coarsening | Late coarsening | null | null | null | n/a | null: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |
| quench_start_1p10 | coarsening | Final | 6.938 | 0.01943 | 1.103 | 1.00 | valid |
| quench_velocity_-0p1 | frozen_superhorizon | Formation | 10.36 | 0.03793 | 1.378 | 1.00 | valid |
| quench_velocity_-0p1 | frozen_superhorizon | Early coarsening | 7.371 | 0.02271 | 1.187 | 1.00 | valid |
| quench_velocity_-0p1 | frozen_superhorizon | Late coarsening | 8.684 | 0.01605 | 1.255 | 1.00 | valid |
| quench_velocity_-0p1 | frozen_superhorizon | Final | 10.86 | 0.01094 | 1.28 | 1.00 | valid |

The `quench_velocity_-0p1` run is the only run whose frozen `W_coarse` guard passes (tau_form = 5.00); its recorded regime is `frozen_superhorizon`, so its Late-coarsening row is shown but must not be read as coarsening evidence.
## 7. Gates and verdict

| Gate | Result | Detail |
|---|---|---|
| G1 finest step — Formation / C_wall | fail | rel(N16 vs N12) = 0.3218 (gate ≤ 15%); rel(N12 vs N8) = 0.5148 (reported) |
| G1 finest step — Formation / xi_geom | fail | rel(N16 vs N12) = 0.2621 (gate ≤ 15%); rel(N12 vs N8) = 0.3445 (reported) |
| G1 finest step — Early coarsening / C_wall | pass | rel(N16 vs N12) = 0.1397 (gate ≤ 15%); rel(N12 vs N8) = 0.5084 (reported) |
| G1 finest step — Early coarsening / xi_geom | pass | rel(N16 vs N12) = 0.1488 (gate ≤ 15%); rel(N12 vs N8) = 0.1821 (reported) |
| G1 finest step — Final / C_wall | fail | rel(N16 vs N12) = 0.4697 (gate ≤ 15%); rel(N12 vs N8) = 0.4915 (reported) |
| G1 finest step — Final / xi_geom | fail | rel(N16 vs N12) = 0.1566 (gate ≤ 15%); rel(N12 vs N8) = 0.08352 (reported) |
| G2 volume stability | not_evaluable_single_box | Stage-1 has one box (L = 8/μ, all seven runs); volume ladder absent. Gate ≤ 15% stays open for the pilot. |
| G3 dual-area (coarea vs link) | fail | 0/15 evaluable run-windows within 10% (quench arm excluded by protocol); fails: resolution_N8/Formation=1.735, resolution_N8/Early coarsening=1.345, resolution_N8/Final=1.437, resolution_N12/Formation=1.833, resolution_N12/Early coarsening=0.9895, resolution_N12/Final=1.095, resolution_N16/Formation=1.915, resolution_N16/Early coarsening=0.7203, resolution_N16/Final=1.02, seed_12/Formation=1.798, seed_12/Early coarsening=0.8472, seed_12/Final=1.182, seed_13/Formation=1.776, seed_13/Early coarsening=0.9909, seed_13/Final=1.121 |
| G4 box-lock | recorded_values_kept_never_scaling | per-frame spectral and curvature flags stored in every window record; no window's value is used as scaling evidence here |
| G5 invalid windows | null_with_reason | resolution_N8/Late coarsening: window_not_covered_frozen_guard_tau_form_plus_8_gt_16; resolution_N12/Late coarsening: window_not_covered_frozen_guard_tau_form_plus_8_gt_16; resolution_N16/Late coarsening: window_not_covered_frozen_guard_tau_form_plus_8_gt_16; seed_12/Late coarsening: window_not_covered_frozen_guard_tau_form_plus_8_gt_16; seed_13/Late coarsening: window_not_covered_frozen_guard_tau_form_plus_8_gt_16; quench_start_1p10/Late coarsening: window_not_covered_frozen_guard_tau_form_plus_8_gt_16 |

**Verdict: `non_convergence`** — finest-step gate failed in 2 evaluable window(s) and/or dual-area failed in 15/15 evaluable run-windows: Stage-1's resolutions do not support a stable geometric calibration.

*Implication for the bias=0 pilot ladder:* Stage-1's resolutions are insufficient for geometric calibration; the pilot's resolution ladder must start finer than N = 16 at L = 8/μ (or enlarge L first) and keep the dual-area comparison as a standing gate.

## 8. Cross-checks against Stage-1's own records

| run | computed k_peak (post-formation mean) | recorded k_peak | rel diff | archived A/V vs new coarea: max|Δ| over all frames | link/coarea (Final) |
|---|---|---|---|---|---|
| resolution_N8 | 1.002 | 1.002 | 0 | 1.1e-16 | 2.437 |
| resolution_N12 | 1.002 | 1.002 | 0 | 1.1e-16 | 2.095 |
| resolution_N16 | 1.002 | 1.002 | 0 | 2.2e-16 | 2.02 |
| seed_12 | 1.002 | 1.02 | 0.0171 | 1.1e-16 | 2.182 |
| seed_13 | 1.002 | 1.002 | 0 | 1.1e-16 | 2.121 |
| quench_start_1p10 | 1.002 | 1.002 | 0 | 1.7e-16 | 2.103 |
| quench_velocity_-0p1 | 1.002 | 1.002 | 0 | 1.1e-16 | 2.28 |

- `k_peak`: the retrospective's per-frame spectrum reproduces the Stage-1 recorded convention (shell `m = rint(|n|)`, peak-shell mean |k|) — exact on six runs, 1.7% on `seed_12` (whose recorded value sits on a different peak frame; both raw values are kept).
- **Archived A/V vs new coarea:** the archived `wall_area_density_over_mu` series and the new coarea estimate use the SAME frozen Gaussian formula — agreement to ~1e-16 over every frame validates that the read-only pipeline reproduces the original measurement exactly (it is a pipeline check, not a second estimator).
- **link/coarea:** the independent link-count estimator runs ~2–3× above coarea on these fields (G3 column). This estimator dependence is the substantive area finding and part of the non-convergence verdict — not a number to average away.

## 9. What this does NOT establish

- No new physical evidence: these are re-measurements of Stage-1 archives; nothing here is combined with, or substituted for, the future bias=0 pilot results.
- No `xi_eff`, no annihilation coefficient, no cosmological-bias claim.
- `R_curv = 1/⟨|κ|⟩_A` remains a mean absolute curvature scale only — not a dynamical annihilation radius.
- Box-locked windows: values reported, **never** presented as scaling evidence (G4).
- G2 (volume stability) was not evaluable on Stage-1's single box; it stays open for the pilot's volume ladder.
