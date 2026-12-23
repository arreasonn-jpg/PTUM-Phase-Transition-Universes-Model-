# PTUM Stage-4 Adım-8 — Box-lock ve Sonlu Hacim Etkisinin Ayrıştırılması (2026-12-21)

Input: `reports/kz_stage4/largevol_records.json` (SHA-256 `700c49f0dc0dd5e3…`), read-only; **yeni simülasyon matrisi YOK**; L=8 merdivenden tamamen çıkarıldı (asla ölçek kanıtı). Design frozen before analysis: `reports/PTUM_STAGE4_BOXLOCK_SPLIT_DESIGN_2026-12-21.md`.

##0. Research question (frozen)

> Final penceresindeki geometrik kararlılık, spektral box-lock'tan bağımsız olarak gerçek bir fiziksel ağ ölçeğine karşılık geliyor mu?

##0b. Binding rules (verbatim)

- k_peak = k_min / on-fundamental results are NEVER scaling evidence; non-separation from the fundamental mode is an EXPLICIT FINITE-VOLUME LIMITATION, never a failure.
- No new physical claim; no coefficient; C_wall stays uncalibrated for cosmological use until this finite-volume gate closes.

##1. Axis A1 — k_peak vs fundamental mode (L=12→16→24)

| window | k_peak/k_min L12 | L16 | L24 | class | lock frac (L12/L16/L24) | branch | k_peak dx |
|---|---|---|---|---|---|---|---|
| Formation | 1.312 | 1.842 | 1.414 | inconclusive | 1/1/0.9259 | xi_branch/xi_branch/xi_branch | dx_sensitive |
| Early coarsening | 1.276 | 1.276 | 1.276 | tracks_fundamental | 1/1/1 | xi_branch/xi_branch/xi_branch | dx_invariant |
| Late coarsening | null | null | null | no_data | null/null/null | not_evaluable/not_evaluable/not_evaluable | not_evaluable |
| Final | 1.276 | 1.276 | 1.276 | tracks_fundamental | 1/1/1 | xi_branch/xi_branch/xi_branch | dx_invariant |

Reading: Early and Final coincide exactly (the spectral peak is stationary from early coarsening onward); Formation is texture-driven — non-monotone ladder → inconclusive, dx_sensitive peak (the known texture arm, reported, never promoted).

`k_peak = k_min` (and on-fundamental) results are NEVER scaling evidence; non-separation = explicit finite-volume limitation, NOT a failure.

##2. Axis A2 — ξ_spec/L ladder

| window | ξ/L L12 | L16 | L24 | class |
|---|---|---|---|---|
| Formation | 0.7712 | 0.5849 | 0.7492 | inconclusive |
| Early coarsening | 0.7836 | 0.7836 | 0.7836 | box_scaled |
| Late coarsening | null | null | null | no_data |
| Final | 0.7836 | 0.7836 | 0.7836 | box_scaled |

##3. Axis A3 — Geometric side (side-by-side)

| window | R_curv L12 | L16 | L24 | endpoint | volume class | curvature locked fracs | curvature_unlocked |
|---|---|---|---|---|---|---|---|
| Formation | 0.6282 | 0.6312 | 0.63 | 0.002991 | volume_converged | 0/0/0 | True |
| Early coarsening | 1.13 | 1.082 | 1.086 | 0.03931 | volume_converged | 0/0/0 | True |
| Late coarsening | null | null | null | null | no_data | null/null/null | False |
| Final | 0.9821 | 0.9435 | 0.951 | 0.03161 | volume_converged | 0/0/0 | True |

Continuity vs Adım-6 R_curv ladders: max|Δ| = 0 (available=True).

##4. Axis A4 — Verdict (the answer)

| window | spectral verdict |
|---|---|
| Formation | mixed |
| Early coarsening | finite_volume_limited |
| Late coarsening | no_data |
| Final | finite_volume_limited |

Geometric Final: volume_class=volume_converged, curvature_unlocked=True → established = True.

**Answer:** geometric lengths: established at fixed physical scale (volume-converged, curvature not box-locked); spectral correlation length: NOT established — explicit finite-volume limitation (k_peak tracks k_min, ξ_spec/L flat across L=12→24).

##5. Non-claims (verbatim)

- k_peak = k_min / on-fundamental results are NEVER scaling evidence; non-separation from the fundamental mode is an EXPLICIT FINITE-VOLUME LIMITATION, never a failure.
- No new physical claim; no coefficient; C_wall stays uncalibrated for cosmological use until this finite-volume gate closes.
- Estimators/gates/thresholds/verdicts unchanged; no winner between estimators; sensitivity blocks stay labeled.
- CI success does NOT re-verify raw npz (Tier-2 semantics from Adım-7 unchanged).
- R_curv is not an annihilation radius; H1 diagnostic-only; Formation/Early texture arm; four-thing separation holds; Gate 5 = NOT MET.

##6. Bottom line

- geometric lengths: established at fixed physical scale (volume-converged, curvature not box-locked); spectral correlation length: NOT established — explicit finite-volume limitation (k_peak tracks k_min, ξ_spec/L flat across L=12→24).
- No coefficient; C_wall stays uncalibrated for cosmological use until this gate closes; **Gate 5 = NOT MET**.
