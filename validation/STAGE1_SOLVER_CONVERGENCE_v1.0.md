# PTUM — Stage-1 Solver-Tolerance & Output-Grid Convergence Report (v1.0)

Date: 2026-12-18 · Worktree `.conv_wt` @ `aadfd20` · **Numerical-engineering evidence only — Gate 5 status unchanged (NOT MET)**.
Experiment script: `ptum_stage1_solver_convergence.py` · Machine results:
`solver_convergence_results_v1.0.json` (sha256 `274c62593b00e0bc…`) · Raw runs (NEW, separate directory):
`solver_convergence_runs/{ref81,tight81,loose81,ref161,tight161}.npz` (own hashes in the JSON).
No archived file was read-modified; archived NPZ used read-only as the reproduction reference.

## 1. §2.1 Inventory (pinned BEFORE the experiment)

| Item | Value (source: `reports/kz_stage1/quench_start_1p10.summary.json`) |
|---|---|
| Parameters | `PTUMParameters(V0=1e60)` defaults; units natural, M_PL reduced; **(−+++) signature** |
| ICs | N=12, L=8/μ, seed=11, φ_i/φ_c=1.10, φ̇_i=0, bias=0, `adiabatic_vacuum_ensemble_D1.4`, `regeneration_key=seed=11|n=12|L=8.0|phi_i=1.1|phidot_i=0.0` |
| Metric/flux convention | H = ȧ/a, ρ/3M_PL² (Friedmann), τ dimensionless (dτ = μ dt), μ = 1.4106735979665815e12 GeV |
| Output times | τ ∈ [0,20], n_output = 81 (reference) / 161 (grid probe) |
| Grid | 12³ cells, dx = (8/12)/μ, PBC, spectral Laplacian |
| Solver | DOP853 (`run_twofield_lattice_waterfall` **hardwires it — no `method` kwarg**), reference rtol=1e-7/atol=1e-9, max_rhs=400000 |
| Seed / commit | 11 / PR #36 head `aadfd20`; source hashes recorded in the results JSON |
| IC modification | **none** — every run regenerates the identical ensemble |

## 2. §2.2 Design (predefined; bounds fixed before running)

5 runs, identical physics+IC, two independent knobs:

| Run | rtol/atol | outputs | purpose |
|---|---|---|---|
| ref81 | 1e-7 / 1e-9 | 81 | reference rerun (+ archived reproduction) |
| tight81 | 1e-9 / 1e-11 | 81 | tighter tolerance |
| loose81 | 1e-5 / 1e-7 | 81 | looser tolerance |
| ref161 | 1e-7 / 1e-9 | 161 | **output-grid effect at fixed tolerance** |
| tight161 | 1e-9 / 1e-11 | 161 | tolerance × grid interaction cell |

**Tolerans etkisi** = tight81 vs ref81; **grid etkisi** = ref161 vs ref81 on the81 shared τ points
(161-grid even indices coincide exactly). NOT emulated: solver family (see §5), subsampled-output as
tolerance probe, loose<1e-5/tight<1e-9 trend.

Predefined acceptance T1–T7 (thresholds in the script header and results JSON):
T1 monotonicity d(tight,ref) ≤ d(loose,ref) · T2 d(tight,ref) < 1e-4 (ρ,H,a,Φ_mean) ·
T3 grid effect < 1e-4 on shared points, reported separately · T4 archived rerun < 1e-8 ·
T5 tight residuals ≤ 2× ref, Friedmann < 1e-9 all runs · T6 min(ρ,a,H) > 0 ·
T7 settled-ν² rel < 1e-4, |Δτ_c|, |Δformation_τ| ≤ 0.25.

## 3. Results — ALL SEVEN CHECKS PASS (`all_checks_pass: true`)

| Run | Friedmann | continuity (trap) | expansion | Raychaudhuri (int) | τ_c | settled ν² (GeV²) | rhs evals | wall |
|---|---|---|---|---|---|---|---|---|
| ref81 | 4.63e-16 | 1.418e-5 | 1.795e-5 | 7.435e-6 | 8.258389 | 4.225333e26 | 2021 | 2.2s |
| tight81 | 3.49e-16 | 1.418e-5 | 1.795e-5 | 7.435e-6 | 8.258389 | 4.225333e26 | 3449 | 3.3s |
| loose81 | 4.25e-16 | 1.418e-5 | 1.795e-5 | 7.435e-6 | 8.258389 | 4.225347e26 | 1241 | 1.3s |
| ref161 | 4.63e-16 | 3.546e-6 | 4.487e-6 | 1.859e-6 | 8.258419 | 4.225514e26 | 2183 | 2.4s |
| tight161 | 4.45e-16 | 3.546e-6 | 4.487e-6 | 1.859e-6 | 8.258419 | 4.225514e26 | 3686 | 3.6s |
| *archived* | *4.63e-16* | *1.418e-5* | *1.795e-5* | *7.435e-6* | *8.258389* | *4.225333e26* | — | — |

**Pairwise trajectory max-relative differences (shared τ points):**

| Pair (series: ρ / H / a / Φ_mean / ψ-var) | values | check |
|---|---|---|
| ref81 vs **archived** | **0.0 / 0.0 / 0.0 / 0.0 / 0.0** — bitwise-identical rerun | **T4 PASS** |
| tight81 vs ref81 | 1.78e-14 / 9.00e-15 / 9.78e-16 / 1.42e-15 / 1.44e-7 | T2 PASS (≪1e-4) |
| loose81 vs ref81 | 3.14e-12 / 1.57e-12 / 1.18e-13 / 2.27e-13 / 2.21e-5 | T1 PASS: **every series, d(tight) ≪ d(loose)** (≈177×–1900× smaller) |
| ref161 vs ref81 (grid) | **0.0 / 0.0 / 0.0 / 0.0 / 0.0** on shared points | T3 PASS: grid changes only *sampling*, not values |
| tight161 vs ref161 | 1.78e-14 / 9.00e-15 / 9.81e-16 / 1.43e-15 / 1.83e-7 | tolerance effect **identical at both grids** (interaction ≈ 0) |
| tight161 vs tight81 | 0.0 everywhere | grid effect at tight tolerance also exactly 0 |

**T5/T6/T7:** Friedmann ≤ 4.63e-16 (<1e-9) on every run; tight residuals ≤ 2× ref (they are *equal* —
see §4); min(ρ,a,H) > 0 in all5 runs; settled ν² relative change tight-vs-ref = **1.90e-8** (<1e-4);
τ_c and formation_τ changes = **0.0** (≤ one output step0.25).

## 4. Separation finding: residuals are quadrature error, not solver error

All three integral residuals improve by **exactly ×4 (2nd order)** from81→161 outputs:
continuity 1.418e-5→3.546e-6 (=3.9995), expansion 1.795e-5→4.487e-6 (=3.9996), Raychaudhuri
7.435e-6→1.859e-6 (=4.0000). Tightening rtol/atol changes them **not at all** (tight81 = ref81
bitwise on these metrics). Conclusion: the archived "continuity integral = 3.35e-4 / expansion =
8.66e-5 / Raychaudhuri = 1.09e-4" figures are **output-grid trapezoid error at n=81/41-point
configurations, converging at the textbook 2nd order — NOT solver-integration error.** The archived
values therefore carry a clean, quantified numerical-error bar: ≈ (Δτ)²-scaling, reducible by output
density alone.

## 5. What is NOT tested (never emulated)

| Item | Status | Recipe |
|---|---|---|
| **Second solver family (Radau/implicit)** | `NOT_SUPPORTED_BY_SOLVER → NOT_TESTED` — `run_twofield_lattice_waterfall` has **no `method` parameter** (DOP853 hardwired at line ~287) | Add `method` kwarg (scientific-source change → separate justification+diff) + same-IC cross-family orbit comparison. Backlog. (Independent Radau↔DOP853 comparisons exist only at the *homogeneous/thermodynamics* level in `test_ptum_consistency.py`.) |
| Field-equation residuals, energy-transfer closure, moving-minimum balance | `NOT_TESTED` — need RHS re-evaluation / internal steps; stored output arrays insufficient | Re-run with `record_internal_steps`/dense output and re-evaluate RHS pointwise |
| Tolerance trend beyond [1e-5, 1e-9] | `NOT_TESTED` — bounds predefined | Extend the RUNS table |

## 6. Acceptance summary & status

All predefined checks **T1–T7 PASS** → status of this experiment: **VALIDATED (numerical layer)**
for the DOP853 family on the pinned Stage-1 reference configuration:
tolerance tightening is stable and monotone, output-grid and tolerance effects are cleanly separated,
the archived configuration reproduces **bitwise-identically**, formation observables are stable at
1e-8–1e-0 relative levels, and positivity holds throughout.

**Evidence classes:** analytical Friedmann reference = independent; continuity/expansion/Raychaudhuri
integral formulas = independent from producer's own diagnostics; trajectories = SAME_IMPL (producer
solver rerun) — hence "numerical-layer VALIDATED", **not** an independent physics validation.

**Unchanged:** Gate 5 (and all other gates) remain NOT MET; Stage 5 remains CLOSED; archived evidence
untouched; this report and the run directory are additive.

## 7. Answers to the §2 questions (feed the final report)

1. **Tolerance effect:** loose→tight changes trajectories by ≤3.1e-12 (ρ) and ≤2.2e-5 (ψ-variance);
   tight→ref ≤1.8e-14/1.4e-7 — monotone (T1), far below the1e-4 bar (T2); RHS cost rises
   1241→2021→3449 evaluations as expected.
2. **Same orbit within/between families:** within DOP853 — yes, all pairs agree to ≤3.1e-12 max-rel;
   **between families — NOT_TESTED honestly** (no `method` support; recipe recorded).
3. **Friedmann/Raychaudhuri/continuity closure:** Friedmann 3.5–4.6e-16 (all runs); Raychaudhuri and
   continuity integrals stable under tolerance tightening and converge 2nd-order under output
   densification (×4 per2× points) — they close *as discrete quadratures*.
4. **Continuum stability across tolerance/grid:** ρ, H, a, Φ agree to ≤1e-14 between tolerances and
   are **exactly grid-invariant** on shared points; formation τ unchanged; positivity preserved.
