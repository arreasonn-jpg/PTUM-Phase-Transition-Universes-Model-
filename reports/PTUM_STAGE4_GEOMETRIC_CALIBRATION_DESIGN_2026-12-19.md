# Stage-4 — 3D Geometric Calibration: Measurement Design (2026-12-19)

Status: **design freeze candidate** — definitions and estimators fixed *before*
any Stage-4 code is written (acceptance chain step 1). Bias is **zero in every
arm of this stage** (control): the geometric coefficients must not mix with
bias-driven network corruption; bias sweeps are a later, separate experiment
arm. All seed statistics carry the standing label `exploratory_3_seed`.

CI note: written while `9ada298` was `in_progress`; this document does not
depend on that verdict and no experiment output or code is closed on it.

---

## 1. Definitions (code-independent)

These definitions are binding for the code, tests, and reports that follow.
Changing any of them after Stage-4 data exists requires a new dated document,
never an in-place edit.

**Notation.** Lattice box side `L` (comoving, units of μ⁻¹), scale factor
`a(τ)`, grid spacing `dx = L/N`, physical volume `V_phys(τ) = (a(τ) L)³`,
field ψ(x, τ) with walls on the zero level set, tension σ (external input —
geometry calibration never needs its numeric value), Hubble scalar `H(τ)`.

1. **Wall area density.**
   `A_wall(τ)` = physical area of the ψ = 0 level set in V_phys;
   `𝒜(τ) = A_wall / V_phys` (units of mass = μ in natural units).
   `ρ_wall = σ 𝒜` (definition only; not measured here).
2. **Curvature radius (Laplace/sum convention — design-time verified).**
   With `n = ∇ψ/|∇ψ|` and `κ = ∇·n` (the *sum* of principal curvatures —
   the Laplace family, so the pressure comparison is exactly
   `P_curv = σ·κ`), the area-weighted mean absolute curvature and radius are

   ```
   <|κ|>_A  =  ∫_Σ |κ| dA  /  ∫_Σ dA          (Σ = level set)
   R_curv   =  1 / <|κ|>_A                      [length]
   ```

   Absolute value is part of the definition: coarsening networks are
   saddle-dominated, so the signed mean cancels toward zero and would report a
   meaningless infinite radius. The pressure comparison that motivates the
   definition is `P_curv = σ / R_curv` versus `P_bias = ΔV`, giving the
   measurable candidate `H_ann ~ ξ_geom ΔV / σ` with `ξ_geom = H R_curv`.
   **Normalization checks (prototype-measured, 2026-12-19):**
   - sphere of radius R: `∇·n = 2/R` (Laplace `P = 2σ/R`) →
     `R_curv = R/2` — the *pressure radius*, correct for `P = σ/R_curv`;
     measured error **0.78 % at N = 64**, decreasing (14.6 → 3.2 → 0.78 →
     0.2 % over N = 16/32/64/128);
   - cylinder of radius R (one principal curvature): `R_curv = R`; measured
     error **0.20 % at N = 64**.
   No single scalar reproduces the bare geometric radius of both a sphere and
   a cylinder; the Laplace convention is chosen because it is the one the
   pressure balance `P_curv = σ/R_curv = ΔV` actually uses.
3. **Geometric coefficient.**

   ```
   ξ_geom(τ) = H(τ) · R_curv(τ)          (dimensionless, ≥ 0)
   ```

   Measured from curvature geometry only. **Never** inferred from an
   annihilation time.
4. **Area coefficient.**

   ```
   C_wall(τ) = 𝒜(τ) / H(τ)               (dimensionless)
   ```

   Independent quantity: `ξ_geom` measures curvature, `C_wall` measures area
   density. One must not be derived from the other, and both are stored in
   separate fields (§6 registry).
5. **Effective coefficient (separate record).** `ξ_eff` remains the quantity
   derived *backwards from a measured annihilation time* (Stage-3 domain,
   `H_ann ~ ξ_eff ΔV / σ`). It is reported only in annihilation records and
   never shares a field, table row, or mean with `ξ_geom`.
6. **Legacy spectral scale.** `ξ_spec = 2π/k_peak` (existing convention) stays
   what it is — a spectral scale, not curvature. It is retained for
   continuity with Stages 1–3 and is always reported with box-lock flags.
7. **Windows (disjoint, declared a priori), for τ_span = (0, 20), 81 outputs:**
   - `W_birth` = [τ_c + 0.5·Δt, τ_c + 2.25], Δt = 0.25 (stage-1 birth window);
   - `W_form` = [τ_form, τ_form + 2] (post-formation);
   - `W_coarse` = [τ_form + 4, τ_form + 8] (coarsening; requires τ_form + 8 ≤ 16);
   - `W_late` = [16, 20] (settled window, same absolute convention the
     formation rule already uses).
   Each window reports `C_wall`, `ξ_geom`, `R_curv`, `𝒜`, `H` as time series
   plus window aggregates (mean over snapshots in window).
8. **Box-lock flags (declared a priori; flagged rows keep their values but are
   excluded from any scaling interpretation):**
   - `box_locked_spectral`: `k_peak ≤ 1.05 · k_min` (peak on the fundamental
     shell) or `ξ_spec / L > 0.4`;
   - `box_locked_curvature`: `R_curv > L/4` (the curvature radius no longer
     fits the box);
   - `single_phase`: snapshot has no zero level set (𝒜 = 0) → `R_curv`,
     `ξ_geom` recorded as null with the flag, never as a number.

## 2. The estimator (the critical design decision)

### 2.1 Area — primary: Gaussian coarea, offline from the stored field

Primary estimator is the already-implemented, plane-tested Gaussian coarea
delta sequence (`ptum_lattice_waterfall._wall_area_density_coarea_over_mu`,
`COAREA_WALL_WIDTH_IN_CELLS = 1.0`): with local width
ε(x) = w₀·dx·|∇ψ|, w₀ = 1,

```
w(x) = exp[ −( ψ / (w₀ dx |∇ψ|) )² ] / (√π · w₀ · dx)
𝒜    = ⟨ w ⟩ / a            (periodic volume average; matches A/V = ⟨δ(ψ)|∇ψ|⟩/a)
```

It is amplitude-invariant, dilutes exactly as 1/a, and converges
monotonically on planar interfaces (existing tests: finest error < 2 %).
Stage-4 computes it **offline from `psi_history`** at every stored snapshot —
the same weights `w(x)` that integrate the curvature average below, so `𝒜`
and `R_curv` share one discretization by construction.

Cross-check (not headline): the link-count estimator with isotropic
correction (`_wall_area_density_over_mu`) is what the runs stored in the NPZ
(`wall_area_density_over_mu`) and what the regime fits consume. Every Stage-4
row reports **both**; |coarea − link| / coarea is the declared systematic band.
Divergence beyond the band is a convergence-gate failure, not a choice of the
friendlier number.

### 2.2 Curvature — primary: coarea-weighted discrete mean curvature

On each snapshot (periodic lattice, central differences, float32 input
declared):

```
n      = ∇ψ / |∇ψ|                 (cells with |∇ψ| > 0; w ∝ |∇ψ| already
                                    suppresses critical points)
κ      = ∇· n                       (second-order central differences, np.roll)
<|κ|>_A = Σ_x w(x) |κ(x)| / Σ_x w(x)        (w = the coarea weights of §2.1)
R_curv = 1 / <|κ|>_A                (null + single_phase flag if Σw = 0)
```

Design commitments:

- **Same weights as the area** — a wall patch contributes to `𝒜` and to the
  curvature average with identical measure; no second smoothing parameter.
- **No field smoothing in the primary arm** (the Gaussian δ already
  localizes to the level set). A declared sensitivity arm repeats the
  measurement with a 1-cell Gaussian smear of ψ; the two are reported side by
  side as a robustness band, never mixed in one mean.
- **Aggregation = area-weighted L1 mean** (`1/⟨|κ|⟩_A`), chosen because it
  (i) is pressure-exact under the Laplace convention (sphere → R/2 with
  `P = 2σ/R`, cylinder → R with `P = σ/R`), (ii) survives saddle
  cancellation, (iii) matches `P_curv = σ⟨|κ|⟩_A`. Secondary diagnostics
  `⟨κ⟩_A` (signed) and `κ_rms` are stored for completeness but never replace
  the headline `R_curv`.
- **Design-time prototype (not Stage-4 code):** the estimator above was
  validated on synthetic sphere/cylinder/plane fields before this document
  froze (numbers in §1.2 and T2–T5); the production module implements
  exactly this spec.
- **Rejected alternatives (recorded so they cannot silently return):**
  | alternative | why rejected |
  |---|---|
  | `ξ_spec = 2π/k_peak` as curvature proxy | spectral, box-lockable (k_peak = k_min), measures peak shell not local bending |
  | voxel/Minkowski face-count curvature | O(dx) orientation bias, ties curvature to the sign mask at sub-wall resolution |
  | `1/√⟨κ²⟩_A` (RMS radius) | over-weights noise spikes; pressure-interpretation worse than the L1 mean |
  | signed `1/⟨κ⟩_A` | cancels on saddles → spurious divergence |
- **Precision:** stored `psi_history` is float32 (stride 1, 81 snapshots);
  float32 noise (~1e-7 relative) is far below the physical short-wavelength
  content of ψ and is disclosed in every record. Stage-4 *new* runs may store
  float64 history — a protocol change, recorded as such, not a silent swap.

### 2.3 Hubble and volumes

`H(τ)` = the runner's volume-averaged `H_over_mu` (already in the NPZ);
`V_phys = (aL)³` with `a` from `scale_factor`. Guards: H > 0 required for
`C_wall` and `ξ_geom` (else null + flag); all dimensionless outputs are
formed as ratios of like units so no μ factors are re-derived by hand.

## 3. Test contract (code before experiments)

| # | test | gate |
|---|---|---|
| T1 | planar level set (axis + oblique): `𝒜` vs analytic, `κ ≈ 0` | area error < 2 % at finest (existing coarea test), `R_curv` null/flagged as near-zero curvature |
| T2 | sphere radius R = L/8 at N ∈ {16, 32, 64} | `R_curv` within **5 %** of **R/2** (Laplace pressure radius) at N = 64 and error decreasing with N — prototype: 0.78 % @ N64 |
| T3 | cylinder radius R (axis along one lattice direction) | `R_curv` within **5 %** of R — prototype: 0.20 % @ N64 |
| T4 | amplitude invariance ψ → c·ψ (c ∈ {1e-3, 1e3}) | `𝒜`, `R_curv` unchanged to 1e-6 relative |
| T5 | pure-expansion dilution: synthetic a(τ) with frozen comoving field | `𝒜 ∝ a⁻¹` (area ∝ a⁻² over volume ∝ a³ — matches §2.1 and the implementation; erratum: this row once read `a⁻³`, corrected before any Stage-4 data existed), `C_wall` reproduces the analytic ratio to 1e-6 |
| T6 | field registry: `xi_geom`, `xi_eff`, `C_wall`, `xi_spec_2pi_over_k_peak` are distinct keys; annihilation writers never touch `xi_geom` and geometry writers never touch `xi_eff` | hard failure on cross-write (mirrors the Stage-3 separation tests) |
| T7 | box-lock flags fire on a box-filling mode (`k_peak = k_min`) and on `R_curv > L/4` synthetic | flags set, row excluded from aggregates, value retained |

T2–T5 run in CI without any cosmological run; they are the executable half of
acceptance step 1.

## 4. Experiment matrix (calibration, not a scan)

All arms: bias = 0, stage-1 protocol (τ ∈ (0, 20), 81 outputs, same PTUM
parameters), seeds {11, 12, 13} where statistics are claimed
(`exploratory_3_seed`).

| arm | variable | fixed | purpose |
|---|---|---|---|
| resolution | N ∈ {16, 24, 32} at L = 8 (dx = 0.5, 0.333, 0.25); extend to N = 48 only if the finest-step gate fails | physical box L, seeds, protocol | area + curvature convergence |
| volume | L ∈ {8, 12, 16} at dx = 0.5 (N = 16, 24, 32) | dx, seeds, protocol | finite-box effect |
| seed | {11, 12, 13} at each kept rung | everything else | statistics |
| time | W_birth, W_form, W_coarse, W_late reported separately | — | temporal stability |
| control | bias = 0 everywhere | — | bias-independent geometry |

Existing Stage-1 NPZs (7 runs) are a **feasibility baseline only**, never an
acceptance source (their `psi_history` is float32 and their ladder stops at
N = 16).

## 5. Acceptance gates (declared a priori; failure = report, never retune)

| gate | rule |
|---|---|
| G-A1 area convergence | in each window: finest-two-rung relative step of `C_wall` ≤ **15 %** *and* rung steps decrease toward fine; otherwise the arm is reported **not converged** and no calibration number is accepted |
| G-A2 volume stability | `C_wall` relative change L = 8 → L = 16 at dx = 0.5 ≤ **15 %** per window |
| G-X1 curvature convergence | finest-two-rung relative step of `ξ_geom` ≤ **15 %** in W_coarse and W_late; same non-convergence rule |
| G-T1 temporal report | three windows reported separately; if window spread exceeds 2× the seed spread, the row is flagged `window_unstable` (interpreted, not averaged away) |
| G-S1 statistics | per kept rung: mean, sample std, 95 % CI (t-distribution, n = 3 → wide intervals reported honestly); n = 3 is descriptive only — no pass/fail on the CI width |
| G-B1 box-lock | every row carries the §1.8 flags; flagged rows excluded from any scaling statement |
| G-R1 registry | T6 separation test green |
| G-D1 dual-area | coarea vs link-count systematic band reported; band > 10 % → G-A1 cannot pass |

These tolerances are internal-consistency bands for calibration usability,
fixed **before** any Stage-4 run exists. They are never adjusted toward
literature values of ξ or C_wall (guardrail 3 below).

## 6. Field registry (separation, enforced by T6)

| field | meaning | written by | never |
|---|---|---|---|
| `xi_geom` | H·R_curv from curvature geometry | Stage-4 geometry writers | annihilation code |
| `xi_eff` | back-derived from a measured annihilation time | annihilation records (Stage-3 lineage) | geometry writers |
| `C_wall` | 𝒜/H from area density | Stage-4 geometry writers | annihilation code |
| `xi_spec_2pi_over_k_peak` | legacy spectral scale | Stage-1–3 diagnostics (continuity) | any curvature claim |
| `box_locked_*`, `window_unstable`, `single_phase` | flags | Stage-4 writers | silent omission |

## 7. Feasibility probe on existing Stage-1 NPZ (baseline, not acceptance)

Window means from the seven existing runs (link-count `wall_area_density_over_mu`
÷ `H_over_mu`; late = [16, 20], form-proxy = [6.25, 8]):

| run | 𝒜/H @ late | 𝒜/H @ form-proxy |
|---|---|---|
| resolution_N8 | 3.60 | 11.08 |
| resolution_N12 | 5.37 | 16.71 |
| resolution_N16 | 2.85 | 22.13 |
| seed_12 | 1.56 | 16.61 |
| seed_13 | 3.16 | 16.29 |
| quench_start_1p10 | 6.94 | 16.46 |
| quench_velocity_-0p1 | 10.84 | 7.62 |

Reading (honest): the formation-proxy window shows the expected monotone
resolution dependence with **33–50 % rung steps** — far from the 15 % gate;
the late window is **non-monotone across N** (coarsening is stochastic and
the area is small), and seed spread is large. This confirms three design
choices: (i) the ladder must extend past N = 16 before any calibration
claim, (ii) late-window numbers need the seed statistics of §4, (iii) these
baseline values are documented so later improvements cannot be confused with
the starting point.

## 8. Guardrails (the three errors, verbatim commitments)

1. The A/V resolution dependence above is carried into every report; no
   `C_wall` value is accepted outside G-A1/G-A2.
2. `k_peak = k_min`, `ξ_spec/L ≳ 0.4`, or `R_curv > L/4` are labelled
   **box-lock**, never scaling.
3. No definition, window, threshold, or tolerance in this document changes
   to approach a literature expectation for ξ or C_wall. Corrections happen
   only as new dated documents with the failed-then-revised value disclosed.

## 9. Acceptance chain → artifacts

| chain step | artifact |
|---|---|
| 1 definitions fixed | this document (code-independent) + T1–T7 |
| 2 area convergence | G-A1, G-A2, G-D1 on Stage-4 runs |
| 3 curvature convergence | G-X1 (+ T2/T3 synthetic) |
| 4 temporal stability | windows §1.7 + G-T1 + G-B1 |
| 5 statistics | G-S1 (`exploratory_3_seed`) |
| 6 coefficient separation | §6 registry + T6 |
