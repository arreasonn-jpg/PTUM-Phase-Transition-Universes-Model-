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

> **Status 2026-12-18: DESIGN COSTED — awaiting execution approval.**
> Timed probes (seed 11, full protocol) establish the cost model below; the
> smallest meaningful experiment set is **6 configurations × 3 seeds = 18
> runs, ≈ 35 min wall time, ≈ 100 MB raw archives**.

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

1. zero bias (control — must reproduce the frozen/dilution baseline),
2. cosmological bias `1.57e-8 μ³` (declared) and `2.8e-8 μ³` (domination
   bound),
3. intermediate decades (`1e-6`, `1e-4`, `1e-2` μ³),
4. high controlled bias (`O(1–20) μ³`) — **reported separately**, only as
   the positive control.

Bias applied barrier-intact: verify `|ε| < ε_max(Φ(t))` at every output time
(as `ptum_wall_annihilation` already does), so barrier erasure can never be
misread as biased annihilation.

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
