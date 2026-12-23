# PTUM Stage-4 — Adım-7 Tasarımı: G-D1 Fiziksel Yorumlama ve Estimator Sistematiği (2026-12-21)

STATUS: **FROZEN BEFORE ANALYSIS.** No Adım-7 number existed when this file
was written. Methods, hypotheses, and decision rules are fixed here first.

NO NEW SIMULATION MATRIX (user directive 2026-12-21). Inputs:

1. `reports/kz_stage4/largevol_records.json` (Adım-5/6, 15 runs, read-only):
   per-frame `series` (both area estimators), window aggregates,
   `texture_profiles` (f_high, contrast_p90_p50, wall_support per window).
2. `reports/kz_stage4/estimator_diag_evidence.json` (Adım-4 E1–E5,
   SHA-bound in kz SHA256SUMS) — synthetic sweeps REUSED, not rerun.
3. Synthetic geometry evidence files (plane/sphere/cylinder/invariance,
   SHA-bound) — REUSED.
4. `pilot_npz/` archives are OPTIONAL and LOCAL ONLY (gitignored): this
   step's analysis must not require them (CI-checkout compatible).

Estimators, gates, thresholds, and verdicts are UNCHANGED. This step
interprets; it does not re-gate.

---

## 0. Research question (user, frozen verbatim)

> Final penceresinde coarea ve link estimatorleri arasındaki farkın, ağın
> fiziksel doku yapısından mı yoksa sayısal çözünürlük ve estimator
> tanımlarından mı kaynaklandığını bağımsız biçimde ayırabilir miyiz?

Four separations demanded (user): (i) resolution variation on the same
physical setup; (ii) texture-density variation at fixed resolution;
(iii) the two estimators' response to different geometric profiles;
(iv) how much `C_wall` is affected by these differences.

## 0b. Evidence-status tiers (user directive 2026-12-21, binding)

The report MUST state these as three DISTINCT evidence claims:

- **Tier 1 — committed integrity:** records/reports hashes
  (`kz SHA256SUMS 16/16`, manifest `198/198`, PRE_LOSS `8c4c6266…`).
- **Tier 2 — LOCAL raw-archive evidence:** npz SHA-256 **15/15**, recorded
  in `largevol_records.json` `sources`, verified only on a machine that
  HAS the local-only archives. **CI green does NOT re-verify raw npz** —
  CI runs without them and asserts graceful absence
  (`npz_missing_local_only`); Tier 2 keeps its own separate status.
- **Tier 3 — CI:** code/tests pass in an archive-less checkout
  (`gh run list`, completed success).

---

## 1. Axes and frozen decision rules

### Axis A — Resolution at the same physical setup (dx ladder)

L=16 ladder `vol_L16N32 → res_L16N48 → res_L16N64` (dx 0.5 → 0.333 →
0.25; same seed set {11,12,13}, same continuum setup). Per window ×
estimator: seed-mean area ladders; per-window estimator band
`dual_band` mirror per rung (imported from `ptum_stage4_pilot`); ratio
`link/coarea` per rung.

Frozen classification per window (band over that window's valid cells at
each rung; `r = band(N64)/band(N32)`):

- `dx_closing` if r ≤ 0.5;
- `dx_flat` if 0.5 < r < 2.0;
- `dx_growing` if r ≥ 2.0;
- `reaches_gate` reported separately if finest-rung band ≤ 0.10 (G-D1
  threshold — reported, never re-applied as a new gate).

Missing rung ⇒ `not_evaluable`. Late coarsening ⇒ `no_data`.

### Axis B — Texture at fixed resolution (dx = 0.5)

Cells = (run, window) at dx = 0.5 (volume ladder = 9 runs × 3 windows
with data = **27 cells**; the res-ladder runs are dx ≠ 0.5 and are
EXCLUDED from the fixed-resolution correlation). Variables:
`dual_area_rel_diff` vs stored `contrast_p90_p50`, `f_high`
(texture_profiles).

- Spearman ρ (dual_diff vs contrast) and (dual_diff vs f_high) over the
  27 cells: `texture_coupled` if max|ρ| ≥ 0.70 (n ≥ 25); `weak` if
  0.40 ≤ max|ρ| < 0.70; `not_texture_coupled` if max|ρ| < 0.40.
- Within-run window ordering (valid at ANY dx — the comparison is
  inside a single run): for each of the 15 runs, does the dual_diff
  ordering across its valid windows match the contrast ordering?
  Concordant-count reported as k/15; `ordering_concordant` if k ≥ 12.
- Decomposition reported (not gated): seed spread vs volume shift of
  dual_diff at fixed window (IC sensitivity vs box effect at same dx).

### Axis C — Estimator response to geometric profiles (REUSED evidence)

No new sweeps unless a gap appears. Mapping (frozen):

- Same fixture, varying resolution ⇒ `sweep_clean_resolution` (E3 p1).
- Same fixture/resolution, varying texture density ⇒ `sweep_noise`
  (E3 p2, noise_std = s·dx·grad_rms) + `sweep_pure_noise_limit` (E3 p4).
- Sharp two-phase profile ⇒ `sweep_bimodal_slab` (E3 p5; link exact on
  the discontinuous wall, coarea's docstring-declared limit; with bulk
  noise they agree).
- Curved smooth profiles ⇒ synthetic sphere/cylinder evidence files.
- Observed largevol window ratios (this step) are matched against these
  regimes **descriptively** — no winner declared between estimators
  (E1–E5 binding: raw agreement OR documented systematic difference;
  zero-forcing none; neither estimator adjusted).

Frozen `clean_profile_bias` rule (H_def signature): on CLEAN fixtures at
n ≥ 48, |link/coarea − 1| > 0.10 for ANY smooth fixture ⇒ definition
bias present even without texture; ≤ 0.10 for all ⇒ clean profiles not
biased (bias appears only under texture/profile stress).

### Axis D — How much C_wall is affected

`C_wall_coarea` is the gate metric (unchanged). `C_wall_link =
area_link/H` is a DIAGNOSTIC twin. Since H is common,
`C_wall_link / C_wall_coarea = link/coarea = 1 + dual_area_rel_diff`
(direction-aware from the raw means). Per window × rung report:
both values, relative gap %, and a `counterfactual_sensitivity` block:
G-A1/G-A2 ladder math re-run on link-based C_wall **labeled
`sensitivity_not_a_gate`** — stored verdicts remain authoritative and
unchanged. No calibration claim of any kind.

### Axis E — Separation matrix (the deliverable)

Rows = hypotheses; columns = axes A–D evidence; per-row verdict with the
frozen signatures:

| Hypothesis | Signature (frozen) |
|---|---|
| `H_res` — discretization origin | Axis A `dx_closing` in Final (band shrinks as dx→0) |
| `H_tex` — texture-activated definition sensitivity | Axis B `texture_coupled` OR `ordering_concordant` |
| `H_def` — intrinsic definition/profile bias (texture-independent) | Axis C `clean_profile_bias` present on clean fixtures |

Verdict per row: `supported` (signature met), `weak` (partial/mixed),
`unsupported` (signature contradicted), `not_evaluable`. The matrix must
readable without inference; mixed outcomes are reported as mixed — the
research question is answered with whatever separation the evidence
actually supports (including "partially separable").

## 2. Statistics

Complete-case seed-means (all three seeds) as in Adım-5/6; imported gate
math (`dual_band`, `finest_two_rung_gate`, `relative_change`,
`sample_stats` t(2)=4.303); Spearman via average-rank implementation
(no scipy dependency); no power-law fits (3 dx points → descriptive
ratios only); no threshold edits.

## 3. Non-claims (verbatim in evidence + report)

1. No estimator changed, reconciled, or fitted to the other; no
   zero-forcing; gates/thresholds/verdicts unchanged (sensitivity blocks
   labeled `sensitivity_not_a_gate`).
2. No winner declared between coarea and link; the Final systematic
   difference stays a DOCUMENTED systematic difference (E5).
3. No physical coefficient; no C_wall calibration; internal consistency
   never equals physical correctness (Adım-6 V4 lesson).
4. CI success ≠ raw-npz re-verification (Tier separation, §0b).
5. R_curv is not an annihilation radius; H1 stays diagnostic-only;
   Formation/Early stay the texture arm; four-thing separation holds;
   **Gate 5 = NOT MET**.

## 4. Artifacts

- `ptum_stage4_gd1_interpret.py` (single source; imports gate math;
  records read-only; synthetic C-axis reuses estimator_diag functions).
- `tests/test_ptum_gd1_interpret.py` (pure functions + records
  integration WITHOUT npz dependency — CI-safe by construction).
- `reports/kz_stage4/gd1_interpret_evidence.json` (+ SHA in SHA256SUMS).
- `reports/kz_stage4/GD1_INTERPRETATION_2026-12-21.md` (report §0–§n).
- Manifest v10 (new entries only; PRE_LOSS unchanged).

## 5. Non-goals

No new simulation matrix; no estimator/gate changes; no synthetic sweep
redefinitions (reuse Adım-4 code paths as-is); no physical constants; no
cosmological claims; no modification of Adım-4/5/6 artifacts.
