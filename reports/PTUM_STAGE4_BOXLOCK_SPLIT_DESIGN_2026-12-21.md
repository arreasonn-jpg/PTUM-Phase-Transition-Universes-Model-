# PTUM Stage-4 — Adım-8 Tasarımı: Box-lock ve Sonlu Hacim Etkisinin Ayrıştırılması (2026-12-21)

STATUS: **FROZEN BEFORE ANALYSIS.** No Adım-8 verdict number existed when
this file was written (only the exploratory probe that motivated the
rules below; all decision thresholds are fixed here first).

NO NEW SIMULATION MATRIX, NO NEW PHYSICAL CLAIM (user decision 2026-12-21):
this step resolves the FINITE-VOLUME LIMITS of the existing geometric
calibration. Until this gate closes, `C_wall` must NOT be used as a
calibrated coefficient in cosmological calculations.

## 0. Research question (user, frozen verbatim)

> Final penceresindeki geometrik kararlılık, spektral box-lock'tan
> bağımsız olarak gerçek bir fiziksel ağ ölçeğine karşılık geliyor mu?

## 0b. Binding methodological rules (user, verbatim intent)

1. **`k_peak = k_min` (and its frozen-flag equivalents) is NEVER scaling
   evidence.**
2. If the peak does NOT separate from the fundamental mode in larger
   boxes, that is reported as an **explicit finite-volume limitation —
   NEVER as a failure.**
3. `L=8` is EXCLUDED from this step entirely (standing rule: L=8 is
   never scaling evidence); the ladder is L=12 → 16 → 24 @ dx = 0.5.
4. Geometric numerical convergence ≠ physical-coefficient justification:
   the two stay separated; no coefficient is produced here.
5. **Gate 5 = NOT MET**; four-thing separation holds; R_curv is not an
   annihilation radius; H1 diagnostic-only; Formation/Early texture arm.

## 1. Inputs (read-only)

- `reports/kz_stage4/largevol_records.json` (15 runs): window aggregates
  (`k_peak_mean`, `xi_spec_mean`, `box_locked_spectral_frac`,
  `box_locked_curvature_frac`, `curvature_below_resolution_frac`) +
  per-frame `series` (`k_peak_over_mu`, `xi_spec_over_mu`,
  `R_curv_over_mu`).
- `reports/kz_stage4/final_verify_evidence.json` (Adım-6): R_curv ladder
  values for the SHA-style continuity check (A3).
- Frozen constants FROM CODE (quoted, never re-derived):
  `SPECTRAL_KPEAK_KMIN_TOL = 1.05`, `SPECTRAL_XI_OVER_L_MAX = 0.4`,
  `CURVATURE_R_OVER_L_MAX = 0.25` (`ptum_stage4_geometry.py`).
- `pilot_npz` archives: NOT required (CI-checkout compatible; Tier-2
  semantics from Adım-7 unchanged).

## 2. Axes and frozen decision rules

### A1 — Does k_peak leave the fundamental mode as L grows?

Per window × volume rung (seed-means, complete-case): `k_peak_mean`,
`k_min = 2π/L`, ratio `k_peak/k_min`. Ladder L12→L16→L24.

- `tracks_fundamental` ⇔ max/min of the ratio over the three volumes ≤
  1.25 AND ratio(L24)/ratio(L12) ≤ 1.25 (peak follows the box).
- `separating` ⇔ ratio(L24)/ratio(L12) ≥ 2.0 (physical-scale signature:
  k_peak ≈ const ⇒ ratio ∝ L).
- else `inconclusive`.
- Supporting (reported, not gated): dx-invariance of `k_peak` over the
  L=16 resolution ladder — max relative deviation ≤ 1 % → `dx_invariant`
  (the lock is not a discretization artifact).
- Branch attribution: which frozen-flag branch fires at the seed-mean
  level (`k_branch`: k_peak ≤ 1.05·k_min; `xi_branch`: ξ_spec > 0.4·L).

### A2 — ξ_spec/L ladder

Per window: seed-mean `xi_spec_mean / L` at L12/16/24.

- `box_scaled` ⇔ max/min ≤ 1.25 (ξ grows with the box).
- `physical` ⇔ value(L24) ≤ 0.75 × value(L12) (ξ constant ⇒ ratio ∝ 1/L;
  exact constancy would give 0.5).
- else `inconclusive`.
- `box_locked_spectral_frac` reported per rung (frozen flag, both
  branches); `locked_all_volumes` ⇔ mean frac ≥ 0.5 at every volume.

### A3 — Geometric side, side-by-side (does IT stay at a fixed physical
length?)

- `R_curv` volume ladder from per-frame series over window
  frame_indices (same helper semantics as Adım-6), endpoint rel change
  ≤ 15 % → `volume_converged` (threshold unchanged).
- Curvature box-lock: `box_locked_curvature_frac` and
  `curvature_below_resolution_frac` per rung (frozen flag
  R_curv > 0.25·L); `curvature_unlocked` ⇔ mean frac < 0.5 at every
  volume.
- Continuity check: R_curv seed-mean ladder vs Adım-6
  `V2_rcurv_xispec.ratio_ladders_volume` values → max|Δ| (expect 0).

### A4 — Verdict (the answer)

Per window spectral classification:

- `finite_volume_limited` ⇔ A1 `tracks_fundamental` AND A2 `box_scaled`
  (report with the explicit finite-volume-limitation language of §0b.2).
- `physical_scale_established` ⇔ A1 `separating` AND A2 `physical`
  (only then may the spectral scale be called box-independent — and even
  then no coefficient is produced here).
- else `mixed`.

Research-question answer = A3 geometric verdict + A4 spectral verdict,
combined by the frozen template:

- geometric `volume_converged` + `curvature_unlocked` AND spectral
  `finite_volume_limited` → "geometric lengths: established at fixed
  physical scale; spectral correlation length: NOT established —
  explicit finite-volume limitation."
- other combinations reported verbatim as evidenced (including mixed).

## 3. Statistics

Complete-case seed-means ({11,12,13}); ratios from seed-means (no fits,
no power laws — 3 volumes, descriptive only); thresholds above frozen
pre-analysis; imported helpers from Adım-6 module where they exist;
consistency mirrors reported with max|Δ| (discrepancies reported, never
silently resolved).

## 4. Non-claims (verbatim in evidence + report)

1. `k_peak = k_min` / on-fundamental results are NEVER scaling evidence;
   non-separation is an explicit finite-volume limitation, NOT a failure.
2. No new physical claim; no coefficient; C_wall stays uncalibrated for
   cosmological use until this gate closes (user decision).
3. Estimators/gates/thresholds/verdicts unchanged; sensitivity blocks
   stay labeled; no winner between estimators.
4. CI success ≠ raw-npz re-verification (Tier-2 semantics unchanged).
5. R_curv is not an annihilation radius; H1 diagnostic-only;
   Formation/Early texture arm; four-thing separation; **Gate 5 = NOT
   MET**.

## 5. Artifacts

- `ptum_stage4_boxlock_split.py` (single source; read-only inputs).
- `tests/test_ptum_boxlock_split.py` (pure rules + records integration,
  npz-free by construction).
- `reports/kz_stage4/boxlock_evidence.json` (+ SHA in SHA256SUMS).
- `reports/kz_stage4/BOXLOCK_SPLIT_2026-12-21.md` (report §0–§n).
- Manifest v11 (new entries only; PRE_LOSS unchanged).

## 6. Non-goals

No new simulations; no L=8 rows; no threshold edits; no physical
constants; no cosmological claims; no modification of Adım-4/5/6/7
artifacts; no estimator changes.
