# Gate 5 — 3D cosmological wall-network experiment plan (2026-12-18)

**Status:** design record, agreed order of work after the ε→ΔV conversion check
(`reports/PTUM_EPSILON_TO_DELTA_V_CONVERSION_CHECK_2026-12-18.md` — closed,
uniform). No new analytic formula: the point of this programme is to test the
*dynamics* the analytic closure assumes.

**The question (one sentence):** does a spontaneously formed 3D Kibble–Zurek
wall network actually disappear at the bias PTUM requires
(`ε ≈ 1.57e-8 μ³` declared / `2.8e-8 μ³` at the `C_wall = 1.0` domination
bound), and with what measured `C_wall`, `ξ`, and coarsening behaviour?

**Two experiments that must never be reported as one result:**

| | Controlled annihilation | Cosmological-bias annihilation |
|---|---|---|
| initial state | imposed minimal surface (Schwarz-P/Gyroid) | spontaneous KZ quench, multiple seeds |
| bias range | `O(1–20) μ³` (barrier-intact, ≤ 16 % of cusp) | `0`, `1.57e-8`, intermediate, `2.8e-8` μ³ |
| what it can show | the machinery responds; 1D/2D/thin-wall validation | **the actual Gate 5 question** |
| current status | done in 2D/3D controlled form (`ptum_wall_annihilation`) | **open** |

High-bias annihilation is easy to observe and does not close Gate 5.

## Stage 1 — initial network

> **Status 2026-12-18: DONE** — delivered as `ptum_gate5_kz_stage1.py`
> (bias-free, background-driven quench through `Φ_c`, measured τ_Q, fixed
> L = 8/μ ladder N ∈ {8,12,16}, 3 seeds), 7 tests in
> `tests/test_ptum_gate5_kz_stage1.py`, pilot of 7 runs with raw NPZ archives
> in `reports/kz_stage1/`. Report: `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md`.
> **Finding feeding Stage 2:** ξ saturates the box at L = 8/μ (k_peak pinned
> to the fundamental shell), so the ξ(τ_Q) scaling law needs a larger volume
> and/or a pre-saturation window — no scaling law claimed in Stage 1.

- Same physical KZ quench protocol for every run (quench rate, start
  temperature/time, `η_start`), varied only where the stage says so.
- ≥ 3 independent seeds per configuration (sign-mask / RNG seed).
- Same physical volume at ≥ 3 grid resolutions (`a·dx/ξ_wall` ladder),
  building on `ptum_lattice_ensemble.seed_lattice_configuration` +
  `ptum_twofield_lattice.run_twofield_lattice_waterfall` (extend the seeding
  to a quench through `Φ_c` rather than the vacuum ensemble).
- Reuse `ptum_gate5_continuum_bias.run_2d_kz_scaling_and_annihilation` as the
  2D reference protocol; the 3D run must reproduce its qualitative stages
  (domain formation → coarsening → frozen/diluted, as applicable).

## Stage 2 — volume and resolution convergence

> **Status 2026-12-18: EXECUTED + ANALYZED — PARTIAL (user-accepted).**
> 21 runs (18 approved + 3× N64 contingency), protocol fingerprint
> `65caa222`, τ_c = 5.758 ± 1e-8, τ_Q = 0.6017 ± 1e-9, residuals
> ≤ 2.8e-17, formation 21/21, all rungs in the coarsening regime.
> Seeds executed: **11, 12, 13** (the design seeds — the earlier
> "13, 14, 15 superseded" line in this block was a pre-loss
> transcription error, corrected 2026-12-18: rung means over 11/12/13
> reproduce the accepted A/V ladder exactly, e.g. L16N16 mean
> 0.1012003 vs accepted 0.1012; the N64 triple maps to
> s11=0.0719 / s12=0.0616 / s13=0.0389 with s13 dom(τ20)=447). Ladder: L=16 × N={16,24,32,48,64} (dx 1→0.25)
> + volume arm L={16,24,32} N=48 (dx=0.5).
>
> **Results (final numbers; raw NPZ/summaries lost in the 2026-12-18
> workspace reset — REGENERATED 2026-12-18 with seeds 11/12/13: every
> quoted value below reproduced within ≤0.07 % (4-dp rounding) — A/V
> ladder, successive changes −10.5/−8.2/−20.9/−12.6 exact, coarse
> domains 2/2/2/2/2 (0.0 %), k_peak locks 13/21 & 21/21 exact,
> τ_form 12.58/12.50/12.50/12.58/11.83 exact):**
>
> - **Resolution arm A/V(τ=20):** 0.1012 / 0.0905 / 0.0831 / 0.0657 /
>   0.0575 → successive changes −10.5 / −8.2 / −20.9 / −12.6 % — **no
>   plateau: A/V is NOT continuum-converged through dx=0.25.** Quote
>   A/V at fixed dx only; absolute values are dx-dependent.
> - **Topology:** raw sign-mask domains 2/2/3/24/164 and raw Euler
>   −16/−8/−6/+17/+155 are UV-dependent; after periodic σ=2/mu
>   coarse-grain: domains 2/2/2/2/2 with 0.0 % successive change —
>   **macro-topology converges exactly**; smoothed Euler −3.3…−1.7 no
>   drift. τ_form 12.58/12.50/12.50/12.58/11.83 (≤0.7 % first four).
>   N64 seed spread in A/V = 29 % (one pathological seed) → statistics
>   insufficient at dx=0.25.
> - **Volume arm (dx=0.5):** A/V(τ=6) 0.5656/0.5664/0.5663 (≤0.2 % →
>   volume-independent ✓); A/V(τ=20) 0.0831/0.0789/0.0781 (L24→L32
>   −1.0 % < noise → converged ✓); seed spreads A/V 8.8→1.0→4.1 %,
>   ξ_birth 25→21→8.6 % (**Q3 self-averaging: yes**); ξ_birth means
>   9.04/16.76/23.88 (box-coupled); domains 3/6.7/11 (extensive).
> - **k_peak:** end-state lock k_peak=k_min in **21/21**; birth-window
>   lock 13/21; shared-mode S(k=2π/8) at τ=6 — volume arm 25.1±2.5 /
>   14.5±1.0 / 13.5±9.5 (L16 1.7× outlier), resolution arm dx-weighted
>   2.86→0.59→0.39→0.15 (19× drift) → **birth-scale volume-independence
>   NOT established (Q1)**. Locks reported, never averaged away; no
>   scaling law claimed outside the birth window.
> - **Verdict: PARTIAL** (7-item checklist: 6 met, convergence item
>   partial). Gate-5 blockers untouched.
> - **Stage-3 implications:** reference config L=24/N=48 (dx=0.5),
>   measured ≈128 s/run; A/V dx-systematic is common-mode and cancels
>   in fixed-grid paired bias comparisons; absolute A/V always labelled
>   dx-dependent.

> *(Design record below — retained as history; executed ladder/seeds as
> stated above.)* Timed probes (seed 11, full protocol) established the
> cost model; the approved set was **6 configurations × 3 seeds = 18
> runs + 3 contingency ≈ 40 min wall time**.

### Experiment matrix — two independent arms, never merged into one ladder

Increasing L and N together would change dx and mix volume with resolution;
the arms therefore vary exactly one thing each (the seed-control row is the
≥3 seeds carried inside every configuration).

| arm | fixed | varied | configurations (dx = L/N) | seeds |
|---|---|---|---|---|
| **A. Volume** | dx = 0.5, quench, physical spectrum | L | L=16/N=32, L=24/N=48, L=32/N=64 | 11, 12, 13 |
| **B. Resolution** | L = 16, quench, physical spectrum | N (dx = 1.0, 0.667, 0.5, 0.333) | L=16/N=16, L=16/N=24, L=16/N=32, L=16/N=48 | 11, 12, 13 |
| **C. Seed control** | physical parameters | RNG seed | shared with A/B (L=16/N=32 is the arms' shared crossover rung) | 11, 12, 13 |

Volume ladder candidates L = 16, 24, 32 μ⁻¹ follow the Stage-1 saturation
finding (ξ/L = 0.784 at L = 8). The three seeds and the quench protocol
(φ_i = 1.05 Φ_c, φ̇_i = 0, τ ∈ [0, 20], 81 outputs) are identical to Stage 1;
τ_c, τ_Q, formation and all diagnostics are re-recorded per run.

### Measured quantities (every run, same diagnostic set)

1. Physical wall area density A/V (`wall_area_density_over_mu`, full history).
2. Correlation length ξ = 2π/k_peak (**declared convention**, raw k recorded).
3. Spectrum peak position k_peak (and k_peak/k_min).
4. Domain count and Euler characteristic (periodic, from
   `ptum_network_diagnostics`).
5. Formation time and its evolution (τ_form, variance jump, regime).
6. Energy and Friedmann/field balance residuals (RHS + continuity).
7. The ratios ξ/L and k_peak/k_min — **if ξ/L → O(1) or k_peak locks to the
   fundamental shell, no scaling law is extracted from that condition**; the
   lock itself is reported.

Two scale windows are recorded per run: `post_formation_scale`
(τ_form → end) and `scale_from_crossing` (τ_c → τ_c+2.25, the birth window).

### Probe findings that shaped the design (2026-12-18, seed 11)

- **Protocol is background-invariant:** τ_c = 5.758, τ_Q = 0.6017,
  τ_form = 12.50 identical across L = 8…32 and N = 16…64 — the volume and
  resolution arms isolate observables, not protocol drift.
- **k_peak locks to the fundamental shell from τ ≈ 8 onward at every volume**
  (ξ = 0.784·L exactly at L = 8/16/24/32), and at L = 8/16 the lock is
  already present at the first post-crossing snapshot: the waterfall
  instability is IR-dominated (growth rate maximal at k = 0) and coarsening
  sweeps to box arrest within ~2τ of formation. End-state ξ(τ=20) is
  therefore box-quantized everywhere — Stage 2 reports the lock and never
  quotes a scaling law from it.
- **The birth window is de-locked at large L:** at τ = 6.0 (0.24τ after the
  crossing) L=24 shows k_peak = 0.821 μ (shell m=3, ξ ≈ 7.7) and L=32 shows
  k_peak = 0.438 μ (shell m=2, ξ ≈ 14.3), both collapsing to the fundamental
  shell by τ = 8.0. The two values sit in adjacent shells around
  k* ≈ 0.65 μ — consistent with one box-independent birth scale masked by
  shell binning — so the birth window (τ_c → τ_c+2.25) is the KZ-relevant
  measurement epoch, resolved at ≥ 1τ cadence for N ≤ 32 and at 2τ cadence
  for N ≥ 48.
- **A/V already shows both effects:** resolution at fixed L=16 —
  0.1013 (dx=1.0) → 0.0843 (dx=0.667) → 0.0863 (dx=0.5): successive changes
  −16.6 % then +2.4 % (converging; the N=48 rung tests a third point);
  volume at fixed dx=0.5 — 0.0863 / 0.0798 / 0.0770 (L=16/24/32).
- **Seed spread is large where the box is small** (Stage-1 L=8 A/V over
  seeds: 0.030–0.105) — Stage 2 measures the seed-spread vs L trend
  (self-averaging) with 3 seeds per configuration.

### Cost (measured probes, full τ ∈ [0,20], 81 outputs)

| configuration | cells | measured time/run | raw NPZ under storage policy |
|---|---|---|---|
| L=16, N=16 (dx=1.0) | 4 096 | 4.7 s | 1.4 MB (stride 1) |
| L=16, N=24 (dx=0.667) | 13 824 | 14.2 s | 1.4 MB (stride 4) |
| L=16, N=32 (dx=0.5) | 32 768 | 32.6 s | 3.3 MB (stride 4) |
| L=16, N=48 (dx=0.333) | 110 592 | ≈ 128 s (extrapolated from L=24) | 6.2 MB (stride 8) |
| L=24, N=48 (dx=0.5) | 110 592 | 128.0 s | 6.2 MB (stride 8) |
| L=32, N=64 (dx=0.5) | 262 144 | 310.5 s | 14.5 MB (stride 8) |

rhs evaluations are nearly N-independent (1943–2369), so cost scales as
N³; the fit t ≈ 1.6 s + 4.0e-7 s·eval·cell reproduces all probes within 6 %.
**18-run total: ≈ 31 min integration + overhead ≈ 35 min; ≈ 100 MB archives**
(scaling to float32 field histories — scalars stay float64 — with
per-configuration stride recorded in `solver.field_history_stride` and in
the NPZ itself; stride ≤ 8 keeps a τ = 6 snapshot in every archive so the
birth window survives decimation). Contingency: if A/V at L=16 has not
plateaued by N=48, add N=64 (≈ 5 min/run); if the birth-scale lock persists
at L=32, the volume arm reports the lock and no ξ scaling law is claimed.

### Acceptance criteria

- Volume effect separated from resolution effect (two arms, one variable each).
- Initial spectrum represents the same physical target on every grid
  (shell-target tests, as in Stage 1).
- Seed spread reported for every configuration (≥ 3 seeds).
- Volume dependence of A/V and ξ examined (arm A).
- k_peak not locked to the fundamental shell, **or the lock explicitly
  reported** (birth window and end state separately).
- Convergence of A/V, ξ and domain diagnostics across ≥ 2 successive
  resolution increases (arm B; a single observable is not enough).
- Raw NPZ outputs and the per-run parameter manifest preserved.

- ≥ 3 grid resolutions and ≥ 3 physical box sizes (`a·L·H` ladder spanning
  the `0.3–3.0` scaling window of `ptum_network_scale_audit`).
- Measure physical correlation length and network density per run; separate
  `1/a` dilution from true coarsening exactly as
  `ptum_network_diagnostics.coarsening_or_dilution` does (scaled area,
  sign-mask Hamming, periodic components, Euler characteristic, `S(k)`,
  autocorrelation).
- Explicit periodic-boundary report: winding configurations that cannot
  decay in a torus are a boundary effect, not physics; state it as a
  quantified residual, not as annihilation.

## Stage 3 — bias scan

> **Status 2026-12-18: EXECUTED + ANALYZED — 45/45 runs, three
> user-approved checkpoints passed. Full report:
> `reports/PTUM_GATE5_STAGE3_2026-12-18.md`. Gate 5: NOT MET.**

### Executed design (flags a–d approved by the user 2026-12-18)

| group | levels | seeds | grid | runs |
|---|---|---|---|---|
| A (paired, from τ_switch=15) | B0, B1=0.5ε_dom, B2=1.0ε_dom, B3=2.0ε_dom, B4=10ε_dom | 11,12,13 | L24 N48 (dx 0.5) | 15 |
| A extra resolution | B0, B2 | 11,12,13 | L24 N36 (dx 0.667) | 6 |
| APC (paired) | PC17 (threshold), PC100 (mechanism) | 11,12,13 | both grids | 12 |
| B (from quench, never merged with A) | B0, B2, B4, PC100 | 11,12,13 | L24 N48 | 12 |

ε_dom,min = 7.856523459032295×10²⁸ GeV³ (audit measured_16cube);
ΔV = 2ε·vev (v = vev, approved reading); H_ann = ΔV/σ at ξ=1;
entry bias_over_mu3 = ε/μ³; matched ICs = shared source NPZ (sha256 per
arm, reused across groups); τ_ann kept in ≥3 definitions
(av50 / av10 / f10 / neg0). Control-role separation is encoded in every
payload: B0–B4 `cosmological_bias_regime`, PC17
`spinodal_threshold_control` (measure, never assume), PC100
`mechanism_positive_control` (never a Gate-5 result), gate5 `NOT_MET`.

### Results (headline)

- **Cosmological null:** R_A(τ,ε) = 1 ± 4.0×10⁻⁵ over 1 212 paired
  points (B0→B4, both grids); d(A/V)/dτ, ξ and k_peak identical across
  levels; barrier ratio B4 = 2.7×10⁻⁹. Formation in group B identical
  across B0/B2/B4 to ≤3×10⁻⁵ relative. **No annihilation, no measurable
  wall drift — the null and its force-scale explanation
  (F(B2)=1.25×10⁻⁹ vs spinodal F_c≈0.77 → 6×10⁸ deficit) are the
  scientific deliverable of this stage.**
- **PC100 (mechanism control): 6/6 f10 threshold crossing + strong
  suppression; 0/6 topological extinction (neg0 never fires)** — τ_ann^(f) =
  16.25/16.00/16.25 (n48) and 16.25×3 (n36): seed σ 0.9 %, resolution
  shift +0.5 %; τ_ann^(50) = 21.1±0.8 (n48) / 20.8±0.1 (n36);
  τ_ann^(10) = 32–34 (n48) / 29.5–29.75 (n36); full sign extinction not
  reached (0.3 % residual pockets). Φ barrier intact (0.955).
- **PC17 (threshold control): never annihilates** — f10/neg0 null in
  6/6; av50 only in 2/3 n48 seeds (τ 31.75, 37.0), 0/3 n36; f_final
  0.27–0.54. Marginal, seed- and resolution-dependent — measured, not
  assumed.
- **Misread guard:** PC100 from the quench collapses f by τ=0.25
  (network never forms, barrier ratio 329 = labelled spinodal crossing)
  vs A-PC100 formed-then-annihilated at τ16+ — the two are
  distinguishable in f(τ) and never conflated.
- All 45 runs success; RHS residual ≤4.8×10⁻¹⁷, continuity ≤1.9×10⁻⁵.
- Cost: A 65 min + APC 24 min + B 52 min ≈ 2.3 h (2-core box).

### Acceptance mapping (user's 7) — all met, see report §6

Conversion validated on all paths; paired ICs from same NPZ; zero-bias
control in every group; PC100 crosses f10 6/6 with strong suppression,
topological extinction 0/6 (PC17 separate; neg0 never fires);
cosmological vs high-bias never pooled; τ_ann with seed+resolution
dependence; A/V non-convergence stated (fixed-dx only, dx-labelled).

### Limitations (stated in results)

A/V dx-dependent (0.072 vs 0.094 at τ40); 3 seeds =
`exploratory_3_seed`; neg0 not reached for PC100; cross-history A/V
never compared (16–42 % history sensitivity); Stage-2 raw artifacts
lost in the 2026-12-18 workspace reset (regenerated 2026-12-18 with
seeds 11/12/13 — all preserved numbers reproduced within ≤0.07 %;
numbers preserved above).

### Historical design note (pre-approval sketch)

Earlier ladder sketch: zero bias, declared/domination cosmological
values, intermediate decades, high O(1–20) μ³ reported separately —
superseded by the executed matrix above (same intent: cosmological scan
kept strictly separate from the positive control). Barrier-intact check
retained as implemented: `|ε| < ε_max(Φ(t))` at every output time
(`_cusp_epsilon_max_over_mu3`), so barrier erasure can never be misread
as biased annihilation; PC levels are the labelled spinodal-crossing
regime.

## Stage 4 — measurements (per run)

- `A/V`: physical wall-area density (coarea estimator with the existing
  Gaussian delta-sequence smearing).
- `L_corr`: real-space autocorrelation length; `k_peak` from `S(k)`.
- domain count (periodic 6-connected) + cubical Euler characteristic.
- `H_ann`, `H_dom` recomputed **from the run's own measured VEV and
  measured σ** (one VEV/ΔV/σ row — the 2026-12-18 consistency rule applies
  to the experiment's inputs and outputs alike).
- measured 3D `C_wall` — only if and where scaling is established; a frozen
  box's `A/H` is not `C_wall` (retracted 0.72 stays retracted).
- measured `ξ` from the curvature/correlation scale: this is the experiment
  that finally tests the `ξ = 1` assumption behind `H_ann = ΔV/σ`.

## Stage 5 — acceptance criteria (Gate 5 blockers addressed)

1. **`network_coarsens`:** scaled area falls *and* independent 3D
   topological/spectral diagnostics confirm domain growth/merging, stable
   across seeds, volumes, and resolutions (fail-closed guards of
   `ptum_gate5_closure` unchanged).
2. **`wall_annihilation_under_bias`:** a spontaneously formed network is
   seen to vanish at the **cosmological** bias, with the zero-bias control
   not vanishing — seed/resolution/volume stability required.
3. **`conditional_analytic_disappearance_before_bbn`:** stays CONDITIONAL
   until (2) lands; then it can be promoted by supplying the experiment to
   `gate5_closure_verdict(..., annihilation=...)`.
4. 2D `C_wall = 1.900 ± 0.070` may only be compared to the 3D measurement
   as a dimension-labelled pair, never merged.

## Sequencing and honesty constraints

- Stages 1–2 before any bias claim: an unconverged grid cannot distinguish
  pinning from coarsening (`ptum_wall_annihilation.pinning_resolution_audit`
  already showed Peierls–Nabarro pinning freezes walls *inside* the scaling
  window).
- Every run's policy flags go through the existing vocabulary
  (`network_dynamics_simulated`, `physical_bias_derived_from_ptum`,
  `xi_measured_from_network_dynamics`).
- Compute budget: pilot at the smallest acceptable ladder first (e.g. 3
  resolutions × 2 boxes × 3 seeds at `V0 = 1e60`), report the pilot as a
  pilot, then scale. Do not present single-seed single-grid evidence.
