# PTUM — Dual ↔ Coarea Wall-Area Cross-Validation (v1.0)

Date: 2026-12-18 · Worktree `.conv_wt` @ `aadfd20` · Engine: `ptum_dual_coarea_cross_validation.py` ·
Machine results: `dual_coarea_cross_validation_v1.0.json` (sha256 `f36bb610863bbac2…`).
**Measurement-algorithm validation; synthetic fixtures are NEVER cosmological evidence.
Previous results unchanged; Gate 5 stays NOT MET (2D C_wall ≠ 3D, frozen network).**

## 1. The two paths (what each computes; source-verified)

| Path | Function | Formula |
|---|---|---|
| **D (link/dual)** | `ptum_lattice_waterfall._wall_area_density_over_mu` | sign-changing nearest-neighbour link count, each crossing weighted by \|∇ψ\|₂/\|∇ψ\|₁ at the edge midpoint (removes the leading L1 orientation factor) |
| **C (coarea)** | `ptum_lattice_waterfall._wall_area_density_coarea_over_mu` | Gaussian δ-sequence coarea identity A/V = ⟨δ_ε(ψ)\|∇ψ\|⟩/a with local width ε = width_in_cells·dx·\|∇ψ\| (width = 1 cell) |

**Provenance (verified in source this session):** the archived Stage-1 series
`wall_area_density_over_mu` is produced by the **coarea** path — `ptum_twofield_lattice.py`
line ~405 calls `_wall_area_density_coarea_over_mu`, and line ~460 declares
`wall_area_method = "gaussian_delta_sequence_coarea_local_gradient_width"`.
`geometry_snapshot`'s `C_wall` is likewise **coarea-based** (`area_density_over_mu`);
the link value is exposed separately as `area_density_link_over_mu`.
(The two estimators share: voxel grid, sign convention — exact zeros belong to the
non-negative phase — scale_factor normalization, single-snapshot scope, and central-difference
gradients. Their *difference* therefore isolates estimator math, not discretization.)

## 2. Part A — analytic calibration (algorithm truth only)

### A.1 Existing sweeps (re-run read-only from `ptum_stage4_estimator_diag.py`)

Clean fixtures at n=64 (density A/V vs closed-form truth):

| Fixture | truth | link rel-err | coarea rel-err | link/coarea |
|---|---|---|---|---|
| plane (axis) | 0.25000 | **0.0 (exact)** | 6.27e-3 | 1.0063 |
| plane (oblique 111) | 0.43301 | **6.46e-7** | 1.54e-2 | 1.0157 |
| sphere R=2 | 0.09817 | 9.95e-3 | **1.17e-3** | 1.0088 |
| cylinder R=1.5 | 0.14726 | 5.93e-4 | **8.93e-4** | 1.0003 |

Orientation sweep (integer-wavevector planes, exact A/V = 2\|m\|/L;16 rows): worst link error
**6.22e-4** (m=[3,2,1], n=32); worst coarea error **1.93e-1** (same row — the 1-cell Gaussian
width smooths high-orientation obliquity; link/coarea = 1.238 there).
Amplitude invariance (oblique plane ×{1, 1e-3, 1e3}): both estimators return **identical**
relative errors across amplitudes (link 2.04e-6, coarea 2.66e-2) — exact scale invariance.
Pure-noise limit (n=32): link 4.40 vs coarea 1.32 (ratio 3.32) — neither has truth on noise;
they *diverge*, which is why the estimator pair must never be quoted interchangeably.

### A.2 NEW analytic surface of revolution (this session)

Periodic tube with no caps: ψ = ρ_yz − r(x), r(x) = 1.5 + 0.5·sin(2πx/8);
exact area A = ∫₀^L 2π r √(1+r′²) dx (dense10⁶-point quadrature) → A/V = **0.15278514956341582**.

| n | link rel-err | coarea rel-err | \|link−coarea\|/truth |
|---|---|---|---|
| 24 | 1.05e-2 | 7.66e-3 | 2.85e-3 |
| 32 | 4.05e-3 | 4.12e-3 | 8.16e-3 |
| 48 | 6.60e-3 | 1.77e-3 | 4.83e-3 |
| 64 | **4.06e-5** | 9.85e-4 | 9.45e-4 |

Both paths converge to the analytic curved-surface truth (worst joint spread < 1% at every
resolution; link reaches 4e-5 at n=64). **Curvature does not break either estimator.**

## 3. Part B — archived Stage-1 field (read-only; same ψ, same grid, both methods)

`reports/kz_stage1/quench_start_1p10.npz` (sha256 recorded in JSON), N=12, dx=8/12:

| snapshot | archived series (=coarea, recomputed rel-diff) | link (alternative) | link/coarea | C_wall coarea | C_wall link | ratio |
|---|---|---|---|---|---|---|
| τ = τ_c (8.25) | 0.4028 (**1.4e-16**) | 1.2168 | **2.02** | 16.18 | 48.88 | **3.02** |
| τ = 16 | 0.1513 (**0.0**) | 0.3225 | **1.13** | 6.81 | 14.52 | **2.13** |
| τ = 20 | 0.1412 (**2.0e-16**) | 0.2985 | **1.11** | 6.96 | 14.71 | **2.11** |

- **Reproduction:** the coarea recomputation from the stored (float32) ψ history matches the
  archived series to ≤2e-16 — the archived wall-area series is provenance-confirmed as coarea.
- **Method spread on the real (rough, post-quench) field: factor 2.11–3.02.** On smooth analytic
  fixtures the pair agrees to ~1e-3–1e-1 (orientation-dependent); on the oscillatory archived field
  the link path counts every sub-cell sign-alternating link (weighted ≤1) while the Gaussian
  coarea applies its 1-cell width filter — the gap is estimator math, not grid or normalization
  (shared per §1).
- **C_wall / A/V method-dependence (the §3 deliverable):** `geometry_snapshot.C_wall` and the
  archived A/V series are **coarea-based**; a link-based C_wall on the same field would be
  **2.11× (τ≥16) to 3.02× (τ_c) larger**, and `H_dom = C_wall·σ/(3M̄_Pl²)` inherits that factor
  **linearly**. Any C_wall/A/V number must state its estimator; the two must never be mixed
  across documents (ACCEPTANCE §10 evidence-level rule).
- No analytic truth exists for the archived field → the spread is reported as **method
  uncertainty**, not as an error bar against a certified value: status for the archived-field
  absolute area = **UNRESOLVED (truth unavailable)**; the *method dependence itself* = **VALIDATED
  (measured, reproduced to machine precision)**.

## 4. Independence & status ledger

| Claim | Class | Status |
|---|---|---|
| Estimator math on analytic fixtures (plane/sphere/cylinder/SoR/orientation) | analytic truth independent; two INDEPENDENT formulas, SAME_IMPL field generation | **VALIDATED** (link ≤1% incl. exact planes; coarea ≤1.6% on fixtures except 1-cell-width oblique bias up to 19% at n=32, converging with n) |
| Amplitude scale-invariance of both estimators | independent sweep | **VALIDATED** (identical to all printed digits across 1e-3…1e3) |
| Archived series = coarea (provenance) | source line + machine-precision reproduction | **VALIDATED** |
| link↔coarea spread on archived Stage-1 field | INDEPENDENT paths, SAME_IMPL field | **VALIDATED as a measurement** (factor 2.11–3.02); absolute truth **UNRESOLVED** |
| C_wall method-dependence | derived from above | **VALIDATED** (ratio = area ratio; H_dom linear) |
| 3D cosmological C_wall / network scaling | — | **NOT TESTED HERE — Gate 5 NOT MET** (2D ≠ 3D; frozen network; estimators certified only as measurement algorithms) |

Common-error sources recorded in the JSON: shared grid/sign-convention/scale_factor, coarea
width tied to dx, shared central-difference gradients, single-snapshot scope.
