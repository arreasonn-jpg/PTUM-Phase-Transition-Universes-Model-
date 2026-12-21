# PTUM Stage-4 — Adım-6 Tasarımı: Final-Penceresi Geometrik Doğrulama (2026-12-20)

STATUS: **FROZEN BEFORE ANALYSIS.** This document fixes methods, classes, and
non-claims BEFORE any verification number is computed. No Adım-6 result existed
when this file was written.

INPUT (read-only): `reports/kz_stage4/largevol_records.json` (Adım-5, 15 runs,
per-run `windows` + `series` + `flags`; SHA bound in
`reports/kz_stage4/SHA256SUMS`). **NO NEW SIMULATIONS** (user directive
2026-12-18: "yeni bir büyük matris üretmek yerine mevcut 15 koşunun verisini
kullanmak").

---

## 0. User decisions this design encodes (2026-12-18, binding)

1. **H1 classification:** "güçlü biçimde desteklenen tanısal hipotez"
   (strongly-supported diagnostic hypothesis) — NOT physical-mechanism
   evidence. The R_wall 0/18 failure and `metric_limitations` stay disclosed;
   the metric is NOT redefined.
2. **Formation / Early coarsening:** NOT deleted. Kept as a **separate class —
   texture research arm**; never a source of physical calibration
   coefficients (their resolution ladder does not converge: Formation
   finest-step %34.5, Early %33.9).
3. **Final:** candidate for **late-time geometric calibration** — may NOT be
   called "nihai fiziksel kalibrasyon" until the G-D1 estimator band and the
   spectral box-lock are resolved.
4. **No rush to physical coefficient calibration:** measurement-reliability
   conditions close first; coefficients second.
5. **Item 6 (verbatim intent):** whether `R_curv` can serve as a dynamical
   annihilation radius is **NOT assumed** anywhere in this step.

### Calibration-target classes (user table)

| Target | Window | Current status (Adım-5) | Class in this step |
|---|---|---|---|
| Oluşum geometrisi | Formation | texture-dominated, resolution not converged (%34.5) | `TEXTURE_ARM` — reported, no coefficients |
| Geçiş geometrisi | Early coarsening | texture + resolution issues (%33.9) | `TEXTURE_ARM` — reported, no coefficients |
| Geç-zaman geometrisi | Final | volume stable + curvature converged; G-D1 2.04 and box-lock open | `CANDIDATE_VERIFICATION` |

---

## 1. Six verification tasks (user's Adım-6 list) — method frozen

### V1 — Final-window coarea/link SEPARATE convergence
- Per window (Final primary; all four windows reported for context), build
  seed-mean ladders over the volume rungs `vol_L12N24 → vol_L16N32 →
  vol_L24N48` (fixed dx = 0.5) for `area_coarea_mean` and `area_link_mean`
  **separately** — never averaged into one number.
- Finest-two-rung step math: **imported** `finest_two_rung_gate` from
  `ptum_stage4_pilot` (≤15 % + steps decrease toward fine). Endpoint
  L12→L24 relative change reported per estimator (G-A2 view).
- Estimator band: **imported** `dual_band` (≤10 %). Mirror of Adım-5 G-D1
  computed independently from `runs[*].windows[*].dual_area_rel_diff`.
- Consistency check: recomputed ladders/band vs the stored
  `gates.G-D1_dual_area` / `gates.G-A1_resolution` values — report
  `max|Δ|` (expect 0; a discrepancy is reported, never silently resolved).

### V2 — R_curv ↔ ξ_spec relationship
- Per run-window: `R_curv_mean` = mean of `series["R_curv_over_mu"]` over
  `windows[w]["frame_indices"]`; `xi_spec_mean` taken from the window record.
- Report: ratio `R_curv_mean / xi_spec_mean` per run-window; Pearson AND
  Spearman correlation across all valid run-windows and per window; volume
  ladder of the ratio (seed-means).
- Both quantities are in μ-units (per the frozen definitions
  `R_curv = 1/⟨|κ|⟩_A`, `ξ_spec = 2π/k_peak`). No unit conversion, no fit
  constants.

### V3 — Box-lock separation (which constraint comes from where)
- Per rung × window: `box_locked_spectral_frac`, `box_locked_curvature_frac`,
  `curvature_below_resolution_frac`, `ξ_spec_mean / L`,
  `k_peak_mean · L / 2π` (= k_peak/k_min, since k_min = 2π/L), plus V1/V2
  ladder results.
- Output table classifies every quantity as exactly one of:
  `box_locked` (spectral scale pinned to the box), `volume_converged`
  (ladder passes ≤15 %), `resolution_open` (ladder fails), or
  `texture_arm` (Formation/Early class). This separation is the deliverable —
  it must be readable without inference.
- **Data-availability classes (amended pre-analysis, 2026-12-20, before any
  Adım-6 number existed):** `no_data` (window invalid in the records — Late
  coarsening is the frozen-guard no-frame window) and `unresolved`
  (curvature below resolution: `curvature_below_resolution_frac` ≥ 0.5 over
  seeds, so no R_curv/ξ_geom ladder exists). These are availability states,
  not results.
- **Frozen numeric rules:** `box_locked` ⇔ mean `box_locked_spectral_frac`
  ≥ 0.5 over seeds (the frozen `spectral_box_lock_flag` from
  `ptum_stage4_geometry`, never re-derived) OR `ξ_spec/L ≥ 1.0` (spectral
  quantity) / mean `box_locked_curvature_frac` ≥ 0.5 (curvature quantity).
  `volume_converged` ⇔ volume-ladder endpoint rel ≤ 15 % and evaluable.
  `resolution_open` ⇔ finest-two-rung resolution step > 15 % or not
  evaluable. Precedence: `no_data` > `texture_arm` > `unresolved` >
  `box_locked` > `volume_converged` > `resolution_open`.

### V4 — C_wall physical-normalization audit
- **Definition chain (from code, quoted not paraphrased):**
  `ptum_stage4_geometry.geometry_snapshot` computes
  `C_wall = area_density_over_mu / H_over_mu` and
  `xi_geom = H_over_mu · R_curv_over_mu`, with `H_over_mu` read from the
  archive (`npz["H_over_mu"]`, simulation Hubble).
- **Internal consistency:** re-derive per-frame `C_wall` from
  `series["area_density_over_mu"]` and the same H source where available;
  assert `max rel|Δ| ≤ 1e-12` against `series["C_wall"]` (recomputation from
  stored series only — archives are not re-measured unless the series check
  cannot be completed, in which case npz read-only fallback is allowed and
  disclosed).
- **Scale dependence:** C_wall volume ladder + resolution ladder per window
  vs stored G-A1/G-A2 verdicts (consistency, not re-gating); seed CoV per
  rung × window.
- **Cosmological normalization:** declared **OPEN** — H is the simulation's
  Hubble parameter; mapping C_wall to a cosmological normalization is not
  established by volume stability. Volume stability alone never validates a
  coefficient (user warning, verbatim intent).

### V5 — Coefficient distribution across seeds and volumes (CANDIDATE only)
- Final window: `xi_geom_mean` and `C_wall_mean` for every rung × seed;
  stats per rung (n=3): mean, sample std, min, max, ci95_half (t(2)=4.303,
  descriptive); pooled-across-volume stats labeled `candidate_not_calibrated`.
- Formation/Early: same numbers computed under class `TEXTURE_ARM` for
  reference, explicitly **not** usable for calibration.
- Every emitted coefficient row carries `"status": "candidate_not_calibrated"`.

### V6 — Non-claims (repeated verbatim in the report)
1. `R_curv` is NOT used or assumed as a dynamical annihilation radius; no
   H_ann inference of any kind.
2. A distribution is NOT a calibrated coefficient; estimator gates are not
   closed (G-D1 band 2.04, box-lock persists) → per standing rule no new
   physical coefficient is produced.
3. Final is a candidate, not "final physical calibration".
4. H1 remains diagnostic-only; Formation/Early remain texture-arm.
5. Four-thing separation: nothing here is cosmological-bias evidence;
   **Gate 5 = NOT MET**.

---

## 2. Statistics and thresholds (frozen)

- Seeds {11, 12, 13}; complete-case per rung (all seeds required for a
  seed-mean, exactly as `seed_means` does).
- `relative_change(a, b) = |a − b| / |b|` (imported).
- Thresholds UNCHANGED: resolution ≤15 %, volume ≤15 %, estimator band
  ≤10 %, t(2)=4.303. **No new gates; no threshold edits; no gate verdict is
  overwritten** — this step reports verification views and consistency
  against the stored Adım-5 verdicts.

## 3. Artifacts

- `ptum_stage4_final_verify.py` — single source; imports gate math from
  `ptum_stage4_pilot`; reads the records JSON read-only.
- `tests/test_ptum_final_verify.py` — pure-function tests (ladders, ratios,
  correlations, box-lock classification, candidate stats, non-claim text).
- `reports/kz_stage4/final_verify_evidence.json` (+ SHA in SHA256SUMS).
- `reports/kz_stage4/FINAL_WINDOW_VERIFICATION_2026-12-20.md` — report §0–§n.
- Manifest v9 (new entries only; PRE_LOSS unchanged).

## 4. Non-goals

No new simulations; no gate/threshold changes; no texture-metric
redefinition; no physical constants; no annihilation claims; no modification
of Adım-5 artifacts (records, report, texture_diagnostics stay byte-identical);
no estimator reconciliation beyond the consistency check in V1.
