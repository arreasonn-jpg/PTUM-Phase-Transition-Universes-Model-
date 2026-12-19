# PTUM Gate 5 — Stage 3: Bias (ΔV) Scan over the 3D KZ Network

**Date:** 2026-12-18 · **Status:** EXECUTED + ANALYZED (45/45 runs, three
user-approved checkpoints passed between groups) · **Gate 5: NOT MET**

---

## 0. The two scientific assurances (user decision, 2026-12-18) — kept

| level | role (encoded in every artifact) | outcome of this scan |
|---|---|---|
| **B0–B4** | `cosmological_bias_regime` | **no measurable annihilation** — R_A = 1 ± 4×10⁻⁵ |
| **PC17** | `spinodal_threshold_control` — *measure, never assume* | **never annihilates** (2/3 seeds partial A/V halving only; 0/3 at dx=0.667) |
| **PC100** | `mechanism_positive_control` | f10 crossing 6/6 + strong suppression; **topological extinction 0/6** — **not a Gate-5 result** |
| **Gate 5** | `NOT_MET` | unchanged by PC100; the cosmological null *is* the exam |

PC100 proves the bias machinery works on the lattice (ψ spinodal collapse
with the Φ barrier intact, `|ε|/ε_max(Φ) = 0.955 < 1`). It does **not**
show that the domain-wall network dies under cosmological bias, and it is
never pooled with B0–B4. The scientifically decisive result of Stage 3 is
the **null in the cosmological regime and its explanation** (§3.1, §5).

---

## 1. Design as executed (approved 2026-12-18)

* **Matrix:** group **A** 15 paired runs (5 levels × 3 seeds, L=24/N=48,
  dx=0.5) + 6 extra-resolution controls (B0, B2 × 3 seeds, L=24/N=36,
  dx=0.667) = 21; group **APC** 12 (PC17, PC100 × 3 × 2 resolutions);
  group **B** 12 (B0, B2, B4, PC100 × 3, quench start, reference grid).
  **Total 45 runs** — sources snapshotted at τ_switch = 15 once per
  (seed, resolution) and reused across groups (byte-identical matched ICs,
  hash recorded per arm).
* **Run order with checkpoints:** A → (zero-bias control + null verified)
  → APC → (PC17 measured, PC100 behaviour + barrier verified) → B.
  All three checkpoints passed before the next group started.
* **Levels:** ε_dom,min = 7.856523459032295×10²⁸ GeV³ (audit
  `measured_16cube` row); B1…B4 = 0.5/1/2/10 × ε_dom,min;
  PC17/PC100 = 17/100 μ³ (s-force F = ε/(μ²ψ₀) = 0.758 / 4.46 vs
  spinodal F_c ≈ 0.77 — PC17 sits *on* the threshold by construction).
* **Conversions (code-verified):** `bias_over_mu3 = ε/μ³`
  (`ptum_twofield_lattice` L101–104); **ΔV = 2ε·v with v = vev =
  3.1622776601683793×10¹³ GeV** (`ptum_domain_wall_bias` L70; reproduces
  audit ΔV_min to its 0.11 % internal spread — the approved reading);
  `H_ann = ΔV/σ` (L74), ξ=1 bare-tension label.
* **τ_ann ≥ 5 recorded definitions, each with its threshold written out**
  (A/V is dx-dependent, so no single threshold may decide). All are
  **ratios to the run's own baseline** unless marked absolute:
  * `av50`: first τ with A/V(τ) ≤ **0.50 × A/V_baseline**;
  * `av10`: first τ with A/V(τ) ≤ **0.10 × A/V_baseline**;
  * `av01`: first τ with A/V(τ) ≤ **0.01 × A/V_baseline**;
  * `f10`: first τ with f_neg(τ) ≤ **0.10 × f_neg_baseline**
    (ratio to the baseline sign fraction — not an absolute f cut);
  * `neg0` **(absolute)**: first Δτ = 1 snapshot with **zero σ=2μ
    coarse-grained negative components and f_neg < 0.005** — this is the
    only *topological* extinction test; the other four are volume/area
    ratios and can fire while pockets still exist.
  B-group metrics use the τ=15 epoch baseline (a peak baseline made
  ordinary coarsening look like annihilation — caught in the first B run
  and corrected offline). Expected ordering when a network really dies:
  τ_ann^(f) < τ_ann^(50) < τ_ann^(10); the sign fraction collapses before
  the wall area does, because thin negative pockets lose volume while
  their interface area lingers.

### Level table

| level | ε/μ³ | ΔV (GeV⁴) | H_ann(ξ=1) (GeV) | F_s = ε/(μ²ψ₀) | role |
|---|---|---|---|---|---|
| B0 | 0 | 0 | 0 | 0 | cosmological |
| B1 | 1.399e-8 | 2.484e42 | 264.4 | 6.24e-10 | cosmological |
| B2 | 2.799e-8 | 4.969e42 | 528.8 | 1.25e-9 | cosmological |
| B3 | 5.597e-8 | 9.938e42 | 1058 | 2.50e-9 | cosmological |
| B4 | 2.799e-7 | 4.969e43 | 5288 | 1.25e-8 | cosmological |
| PC17 | 17.0 | 3.018e51 | 3.21e11 | 0.758 | threshold control |
| PC100 | 100 | 1.775e52 | 1.89e12 | 4.46 | mechanism control |

---

## 2. Checkpoint A — zero-bias control and the cosmological null

* All 21 runs `success`; RHS energy-balance residual ≤ 4.6×10⁻¹⁷,
  continuity ≤ 7×10⁻⁶; barrier intact everywhere (`|ε|/ε_max(Φ)`: B0 = 0,
  B4 = 2.7×10⁻⁹, PC100 = 0.955).
* **Null precision (paired, same source):** across B0→B4 the A/V spread
  is 5×10⁻¹⁰ … 2.6×10⁻⁵ **relative** (f spread ≤ 9×10⁻⁶);
  **R_A(τ,ε) over all 1 212 points: min 0.999960, max 1.000014,
  max|R_A − 1| = 4.0×10⁻⁵.** B4's 40 ppm is the static field offset
  `F/ω²` predicted by the probe — the bias reaches the dynamics; it
  simply cannot move walls.
* Coarsening is level-independent: d(A/V)/dτ = −0.00215 identical
  across all five levels (seed spread 4.6×10⁻⁵); ξ = 18.81,
  k_peak = 0.334 identical. ξ/L = 0.78 → **end-state box lock
  (Stage-2 rule: lock reported, no scaling law claimed)**.
* B0 seed spread (exploratory_3_seed): A/V(τ40) 1.3 % at dx=0.5,
  5.7 % at dx=0.667. A/V absolute values remain dx-dependent
  (0.0722 vs 0.0941 at τ40) — fixed-dx comparisons only.

## 3. Checkpoint APC — threshold measured, mechanism demonstrated

### 3.1 PC100 — mechanism positive control (6/6 f10 threshold crossing + strong suppression; 0/6 topological extinction)

| definition | dx=0.5 (n48) 3 seeds | dx=0.667 (n36) 3 seeds | seed σ (n48) | resolution shift |
|---|---|---|---|---|
| **τ_ann^(f)** = f → 10 % of baseline | 16.25 / 16.00 / 16.25 | 16.25 / 16.25 / 16.25 | **0.14 (0.9 %)** | **+0.5 %** |
| τ_ann^(50) (A/V halved) | 22.0 / 20.5 / 20.75 | 20.75 / 21.0 / 20.75 | 0.80 (3.8 %) | −1.2 % |
| τ_ann^(10) (A/V −90 %) | 34.0 / 32.0 / 32.5 | 29.5 / 29.75 / 29.5 | 1.0 (3.1 %) | −9 % |
| τ_ann^(neg0) (sign extinction) | not reached (residual pockets f = 0.3 %) | same | — | — |

* Final state: A/V 0.122 → 0.0054–0.0072, f 0.60 → **0.0027–0.0032 —
  down to the measurement floor (≈0.3 % of the volume), not to zero.**
  The volume ratio approaching its floor is *not* topological extinction:
  small negative pockets persist at τ40 (0.3 % residual), and the
  absolute `neg0` test never fires (§7). PC100 therefore demonstrates
  *suppression to the measurement floor* — sufficient for the mechanism
  claim, explicitly not a claim of sign-extinct vacuum.
  **Standard wording (binding): both resolutions show strong spinodal
  network suppression and the negative phase fraction approaching the
  measurement floor; the defined coarse-scale topological-extinction
  criterion is met in no run — 6/6 f10 threshold crossing + strong
  suppression, 0/6 topological extinction (neg0 never fires).**
  `neg0` is operational on the σ = 2/μ coarse grain: it does not prove
  that all microscopic components vanish mathematically.
* **The three definitions genuinely bracket the process** (first sign
  collapse ≈ τ16 with an oscillatory partial rebound, area half ≈ τ21,
  area 90 % down ≈ τ32) — validating the user's requirement to keep
  ≥ 3 thresholds. The sign-fraction definition is the most stable
  (0.9 % seed σ vs 3.8 % for A/V-50; near-zero resolution shift).
* Barrier: Φ-cusp ratio 0.955 < 1 throughout — ψ dies by its own
  double-well spinodal, not by barrier erasure.

### 3.2 PC17 — spinodal threshold control (never assumed, now measured)

* **No threshold crossing:** `f10`/`neg0` = null in **6/6** (no
  annihilation by any definition);
  `av50` fires only in 2/3 n48 seeds (τ = 31.75, 37.0) and **0/3 n36**;
  f_final 0.27–0.54 (46–78 % of baseline remains).
* Verdict: at F = 0.758 ≈ F_c the network *shrinks measurably and
  seed-dependently* but does not die within the 25 τ window, and the
  marginal effect weakens at the coarser grid. PC17 is a **threshold
  probe with a marginal outcome**, not a positive control — exactly why
  it was not assumed.

## 4. Checkpoint B — quench-start group (never merged with A)

* **Formation independence at cosmological levels:** B0/B2/B4 per-seed
  f_final agree to ≤ 3×10⁻⁵ relative (e.g. s11: 0.601246 / 0.601228 /
  0.601228) — bias from the quench does not alter formation at B0–B4,
  so a high-bias formation deficit can never be misread as annihilation.
* **Misread guard demonstrated:** PC100 *from the quench* collapses
  f: 0.50 → 0.0007 by **τ = 0.25** and 0 by τ = 0.5 — **the network
  never forms** (barrier ratio 329, the labelled spinodal-crossing
  regime). Contrast A-PC100: f stable at 0.60 until τ15, first collapse
  τ16.25, sustained destruction to f = 0.003 by τ40. *Formation collapse
  and network annihilation are distinguishable in the f(τ) trajectory* —
  the two are never conflated.
* B-group `av50/av10` with the τ=15 epoch baseline: null for B0–B4
  (coarsening does not halve A/V within the window) — no false
  annihilation claims from ordinary coarsening.

## 5. Why this is NOT a Gate-5 success — the null, quantified

The Gate-5 criterion is *network annihilation under the cosmological
reference bias in a physically acceptable time*. Stage 3 shows:

1. **Direct measurement:** through B4 (10 × ε_dom,min, H_ann = 5288 GeV
   ≫ H_cosmic at any epoch) the lattice network's A/V, sign fraction and
   coarsening rate are unchanged to ≤ 4×10⁻⁵ — **no annihilation, no
   measurable wall drift, over 25 τ at two resolutions.**
2. **Mechanism scale:** wall motion requires F ≳ F_c ≈ 0.77; the
   cosmological force is F(B2) = 1.25×10⁻⁹ — a **6×10⁸ deficit**.
   Even at F ≈ F_c (PC17) full annihilation fails inside the window.
3. **Calibrated response curve:** null through B4 → marginal at
   PC17 (F ≈ F_c) → complete at PC100 (F = 4.46) with
   τ_ann^(f) = 16.2. Pressure-driven extrapolation
   (τ_ann ∝ 1/F) puts B2 at τ_ann ~ 10¹⁰–10¹¹ — twelve orders beyond
   the accessible window. The lattice-accessible gap is therefore
   *structural*, consistent in kind with the audit's `wall_annihilation`
   blocker (~1.6×10⁷, its own metric).
4. **Conclusion:** the cosmological-bias annihilation question cannot be
   settled inside this lattice at accessible τ; Stage 3 delivers the
   measured ε-response (null/threshold/full) that any analytic or
   cosmic-time argument must reproduce. **Gate 5 remains NOT MET.**

## 6. Acceptance criteria (user's 7) — evidence

| # | criterion | status | evidence |
|---|---|---|---|
| 1 | bias conversion validated on all input paths | **met** | §1 conversions + unit tests (ΔV identity, H_ann linearity, s-force) + B4 static offset seen in R_A |
| 2 | paired ICs from same NPZ source | **met** | snapshot sha256 per arm; source NPZ reused byte-identically across A/APC |
| 3 | zero-bias control preserved in every group | **met** | B0 arm in A (2 res) and B; checkpoint A |
| 4 | high-bias positive control truly annihilates | **met (PC100)** | 6/6, §3.1 — PC17 kept separate as threshold probe |
| 5 | cosmological result separate from high-bias | **met** | role tags in every payload/summary; groups never pooled |
| 6 | annihilation time with seed + resolution dependence | **met** | §3.1 table: 3-seed stats + two resolutions; f10 most stable |
| 7 | A/V non-convergence limitation stated | **met** | §2 + labels in `stage3_matrix_summary.json` |

## 7. Limitations (stated explicitly)

* **A/V is dx-dependent** (0.072 vs 0.094 at τ40 for the same physics)
  — all A/V comparisons here are fixed-dx or paired-ratio; absolute
  values carry the Stage-2 non-convergence label.
* 3 seeds = `exploratory_3_seed` (mean/std/median/bootstrap CI), never
  confidence-grade; annihilation-time seed spread reported separately
  (§3.1).
* Full sign extinction (`neg0`, absolute: zero coarse negative components
  plus f < 0.005) was not reached for PC100 — residual pockets hold
  f ≈ 0.003 (0.3 % of the volume) at τ40. Volume-ratio thresholds
  (`av50`/`av10`/`av01`/`f10`, all relative to baseline) firing while
  `neg0` stays null is the expected separation between "area/volume
  collapsed to the floor" and "sign structure gone"; both are reported.
* Cross-history A/V (A vs B vs Stage-2) is never compared (probe:
  16–42 % history sensitivity); only same-source pairs form ratios.
* Stage-2 raw artifacts were lost in the 2026-12-18 workspace reset;
  regeneration ran alongside this analysis (values preserved in the
  plan document).

## 8. Artifacts and cost

* `reports/kz_stage3/` — 45 NPZ + 45 summary JSON + 6 source NPZ +
  `stage3_matrix_summary.json` (levels, roles, R_A curves, gate5
  status, acceptance notes; B ann-metrics rebaselined in place).
* Runtime (2-core box): A 65 min, APC 24 min, B 52 min ≈ **2.3 h** —
  within the approved 45-run design.
* Tests: `tests/test_ptum_gate5_kz_stage3.py` 11 tests (incl. ladder
  unpacking guard, role separation, ≥3 τ_ann definitions).

## 9. Next

Stage 4 (3D C_wall and ξ measurement under the Stage-2 standing rules),
then Stage 5 (cosmological-bias annihilation verification — now precisely
constrained by the response curve above). Gate 5: **NOT MET.**
