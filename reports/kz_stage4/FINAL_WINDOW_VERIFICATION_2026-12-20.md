# PTUM Stage-4 Adım-6 — Final-Penceresi Geometrik Doğrulama (2026-12-20)

Input: `reports/kz_stage4/largevol_records.json` (SHA-256 `700c49f0dc0dd5e3…`), read-only; **no new simulations**. Design frozen before analysis: `reports/PTUM_STAGE4_FINAL_WINDOW_VERIFICATION_DESIGN_2026-12-20.md`.

##0. User decisions encoded (2026-12-18)

- H1 = strongly-supported **diagnostic** hypothesis, NOT physical-mechanism evidence (metric limitation stays disclosed).
- Formation/Early = **texture research arm** (separate class, never deleted, never a coefficient source).
- Final = **candidate** for late-time geometric calibration — not 'nihai fiziksel kalibrasyon' until G-D1 + box-lock resolve.
- `R_curv` as dynamical annihilation radius: **NOT assumed**.

##1. Calibration-target classes

| Target | Window | Class | Status |
|---|---|---|---|
| Oluşum geometrisi | Formation | TEXTURE_ARM | texture_arm_reference_not_for_calibration |
| Geçiş geometrisi | Early coarsening | TEXTURE_ARM | texture_arm_reference_not_for_calibration |
| (user table: not listed) | Late coarsening | NOT_IN_USER_CLASS_TABLE | not_in_user_class_table_not_for_calibration |
| Geç-zaman geometrisi | Final | CANDIDATE_VERIFICATION | candidate_not_calibrated |

##2. V1 — Coarea/link SEPARATE convergence (Final primary)

| window | estimator | vol ladder L12/L16/L24 | endpoint L12→24 | finest step | gate view |
|---|---|---|---|---|---|
| Formation | coarea | 0.5378 / 0.5379 / 0.5365 | 0.002386 | 0.002566 | steps_not_decreasing_toward_fine |
| Formation | link | 1.565 / 1.568 / 1.561 | 0.003101 | 0.004749 | steps_not_decreasing_toward_fine |
| Early coarsening | coarea | 0.1078 / 0.1083 / 0.1023 | 0.05126 | 0.05561 | steps_not_decreasing_toward_fine |
| Early coarsening | link | 0.2031 / 0.201 / 0.1896 | 0.06671 | 0.05668 | steps_not_decreasing_toward_fine |
| Late coarsening | coarea | null / null / null | null | null | not_evaluable_missing_rung |
| Late coarsening | link | null / null / null | null | null | not_evaluable_missing_rung |
| Final | coarea | 0.09177 / 0.0874 / 0.08302 | 0.09538 | 0.05005 | steps_not_decreasing_toward_fine |
| Final | link | 0.1863 / 0.1773 / 0.1685 | 0.09535 | 0.04976 | steps_not_decreasing_toward_fine |

Independent G-D1 mirror: global band 2.043 vs stored 2.043 → max|Δ| = 0 (consistency: EXACT); per-window deltas in evidence.

##3. V2 — R_curv ↔ ξ_spec

| group | n | Pearson r | Spearman ρ | ratio mean (min–max) |
|---|---|---|---|---|
| all valid run-windows | 45 | 0.177 | 0.1169 | 0.06978 (0.02497–0.1209) |
| Formation | 15 | 0.1467 | 0.02371 | 0.04793 (0.02497–0.08809) |
| Early coarsening | 15 | -0.02856 | -0.5123 | 0.0844 (0.05712–0.1209) |
| Late coarsening | 0 | null | null | null (null–null) |
| Final | 15 | -0.1653 | -0.3172 | 0.07701 (0.05032–0.1052) |

Units: both μ-units; no fit, no constants (design §V2). The ratio ladders per volume rung are in evidence.

Reading: no strong monotone coupling between the two scales is evidenced (Final |Spearman ρ| < 0.35) — R_curv and ξ_spec stay separate fields per the three-field rule; no proportionality is assumed.

##4. V3 — Box-lock separation (classification table)

| window | C_wall | xi_geom | R_curv | xi_spec | coarea | link |
|---|---|---|---|---|---|---|
| Formation | texture_arm | texture_arm | texture_arm | texture_arm | texture_arm | texture_arm |
| Early coarsening | texture_arm | texture_arm | texture_arm | texture_arm | texture_arm | texture_arm |
| Late coarsening | no_data | no_data | no_data | no_data | no_data | no_data |
| Final | volume_converged | volume_converged | volume_converged | box_locked | volume_converged | volume_converged |

Rules (frozen pre-analysis): box_locked = mean frozen flag ≥ 0.5 or ξ_spec/L ≥ 1.0; volume_converged = volume endpoint rel ≤ 0.15, evaluable; resolution_open = resolution finest step > 0.15 or not evaluable; precedence no_data > texture_arm > unresolved > box_locked > volume_converged > resolution_open.

Per-rung ξ_spec/L, k_peak/k_min and lock fractions: evidence §V3.

##5. V4 — C_wall normalization audit

Definition chain (from source):

- ptum_stage4_geometry.geometry_snapshot:
-   C_wall   = area_density_over_mu / H_over_mu
-   xi_geom  = H_over_mu * R_curv_over_mu
-   R_curv   = 1 / ⟨|κ|⟩_A   (area-weighted; null when κ·dx ≤ KAPPA_NULL_IF_KAPPA_TIMES_DX_LE)
- H_over_mu is read from the archive (npz['H_over_mu'], simulation Hubble) — NOT a fitted constant.

Internal consistency over 1215 frames: max rel|Δ| (area/H_npz vs stored C_wall) = 0; H implied by area/C_wall vs archive = 1.786e-16 (n=1215); H implied by xi_geom/R_curv vs archive = 1.775e-16 (n=1215) — tolerance 1e-12 → PASS; npz SHA-verified: 15/15.

Scale ladders vs stored verdicts (consistency, not re-gating): max|Δ| = 0.

**Cosmological normalization: OPEN — H is the simulation Hubble parameter read from the archive; mapping C_wall to a cosmological normalization is NOT established by volume stability (user warning: volume stability alone never validates a coefficient)**.

##6. V5 — Coefficient distribution (CANDIDATE only)

| window | metric | rung | n | mean | std | CI½ | min–max | status |
|---|---|---|---|---|---|---|---|---|
| Formation | C_wall_mean | vol_L12N24 | 3 | 22.38 | 0.08682 | 0.2157 | 22.3–22.47 | texture_arm_reference_not_for_calibration |
| Formation | C_wall_mean | vol_L16N32 | 3 | 22.39 | 0.03113 | 0.07733 | 22.35–22.41 | texture_arm_reference_not_for_calibration |
| Formation | C_wall_mean | vol_L24N48 | 3 | 22.33 | 0.02998 | 0.07448 | 22.3–22.35 | texture_arm_reference_not_for_calibration |
| Formation | xi_geom_mean | vol_L12N24 | 3 | 0.01509 | 5.334e-05 | 0.0001325 | 0.01503–0.01514 | texture_arm_reference_not_for_calibration |
| Formation | xi_geom_mean | vol_L16N32 | 3 | 0.01516 | 1.42e-05 | 3.527e-05 | 0.01515–0.01518 | texture_arm_reference_not_for_calibration |
| Formation | xi_geom_mean | vol_L24N48 | 3 | 0.01513 | 3.142e-05 | 7.805e-05 | 0.0151–0.01516 | texture_arm_reference_not_for_calibration |
| Early coarsening | C_wall_mean | vol_L12N24 | 3 | 4.875 | 0.3828 | 0.9509 | 4.433–5.109 | texture_arm_reference_not_for_calibration |
| Early coarsening | C_wall_mean | vol_L16N32 | 3 | 4.867 | 0.374 | 0.9291 | 4.446–5.162 | texture_arm_reference_not_for_calibration |
| Early coarsening | C_wall_mean | vol_L24N48 | 3 | 4.597 | 0.05938 | 0.1475 | 4.56–4.665 | texture_arm_reference_not_for_calibration |
| Early coarsening | xi_geom_mean | vol_L12N24 | 3 | 0.025 | 0.0003569 | 0.0008865 | 0.02459–0.02524 | texture_arm_reference_not_for_calibration |
| Early coarsening | xi_geom_mean | vol_L16N32 | 3 | 0.02407 | 0.000605 | 0.001503 | 0.02338–0.0245 | texture_arm_reference_not_for_calibration |
| Early coarsening | xi_geom_mean | vol_L24N48 | 3 | 0.02416 | 0.0002288 | 0.0005683 | 0.0239–0.02433 | texture_arm_reference_not_for_calibration |
| Late coarsening | C_wall_mean | vol_L12N24 | 0 | null | null | null | null–null | not_in_user_class_table_not_for_calibration |
| Late coarsening | C_wall_mean | vol_L16N32 | 0 | null | null | null | null–null | not_in_user_class_table_not_for_calibration |
| Late coarsening | C_wall_mean | vol_L24N48 | 0 | null | null | null | null–null | not_in_user_class_table_not_for_calibration |
| Late coarsening | xi_geom_mean | vol_L12N24 | 0 | null | null | null | null–null | not_in_user_class_table_not_for_calibration |
| Late coarsening | xi_geom_mean | vol_L16N32 | 0 | null | null | null | null–null | not_in_user_class_table_not_for_calibration |
| Late coarsening | xi_geom_mean | vol_L24N48 | 0 | null | null | null | null–null | not_in_user_class_table_not_for_calibration |
| Final | C_wall_mean | vol_L12N24 | 3 | 4.508 | 0.4441 | 1.103 | 4.004–4.844 | candidate_not_calibrated |
| Final | C_wall_mean | vol_L16N32 | 3 | 4.293 | 0.3682 | 0.9147 | 3.873–4.562 | candidate_not_calibrated |
| Final | C_wall_mean | vol_L24N48 | 3 | 4.078 | 0.0386 | 0.09589 | 4.049–4.122 | candidate_not_calibrated |
| Final | xi_geom_mean | vol_L12N24 | 3 | 0.02001 | 0.0001555 | 0.0003863 | 0.01984–0.02015 | candidate_not_calibrated |
| Final | xi_geom_mean | vol_L16N32 | 3 | 0.01922 | 0.0002735 | 0.0006793 | 0.01891–0.0194 | candidate_not_calibrated |
| Final | xi_geom_mean | vol_L24N48 | 3 | 0.01937 | 0.0001005 | 0.0002497 | 0.01928–0.01948 | candidate_not_calibrated |

##7. V6 — Non-claims (verbatim)

- R_curv is NOT used or assumed as a dynamical annihilation radius; no H_ann inference of any kind.
- A distribution is NOT a calibrated coefficient: the estimator gates are not closed (G-D1 band, box-lock), so per the standing rule no new physical coefficient is produced.
- Final is a candidate for late-time geometric calibration, NOT 'nihai fiziksel kalibrasyon' — G-D1 and box-lock must resolve first.
- H1 remains a strongly-supported DIAGNOSTIC hypothesis, not physical-mechanism evidence; Formation/Early remain the texture research arm (never deleted, never a coefficient source).
- Four-thing separation: nothing here is cosmological-bias evidence; Gate 5 = NOT MET.

##8. Bottom line

- V1 consistency vs stored gates: EXACT (max|Δ|=0); V4 internal: PASS.
- Final-window verification status: Final→volume_converged/box_locked.
- Estimator gates NOT closed; no new physical coefficient; Formation/Early stay texture-arm; **Gate 5 = NOT MET**.
