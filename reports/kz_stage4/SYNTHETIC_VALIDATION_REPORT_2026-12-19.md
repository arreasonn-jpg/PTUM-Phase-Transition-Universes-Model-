# Stage-4 synthetic geometry — validation evidence package

Generated: 2026-12-19T23:09:23+00:00 · git `ab07aaceee476f7308e331dfb61fa75bfe822721` (dirty at generation: True)

**Scope.** Software validation of the measurement instrument only.
No physical 3D network was measured; these numbers certify the
estimator, not any xi_geom or C_wall of a real wall network (those
require the bias=0 pilot and its convergence gates). `xi_eff` is not
measured here and never shares a field with `xi_geom`/`C_wall`.

## Estimator and parameters

- **kappa**: `div(n), n = grad(psi)/|grad(psi)|, periodic central differences (Laplace/sum convention: sphere -> 2/R, cylinder -> 1/R)`
- **aggregation**: `R_curv = 1 / sum(w*|kappa|)/sum(w)  (area-weighted L1 mean)`
- **area**: `Gaussian coarea weights, same w as the curvature average`
- **width_in_cells**: `1.0`
- **thresholds**: {"CURVATURE_R_OVER_L_MAX": 0.25, "KAPPA_NULL_IF_KAPPA_TIMES_DX_LE": 1e-06, "SPECTRAL_KPEAK_KMIN_TOL": 1.05, "SPECTRAL_XI_OVER_L_MAX": 0.4}
- **snapshot_parameters**: {"H_over_mu": 0.02, "box_over_mu": 8.0, "scale_factor": 1.0}

## Environment

- python 3.11.2 · numpy 2.4.6 · Linux-6.1.158+-x86_64-with-glibc2.36
- git commit `ab07aaceee476f7308e331dfb61fa75bfe822721` (record of the code that measured;
  authoritative source hashes below)
- `4ba0e7c1de2c19d3f7a302ca92acdd8bd5fe2d08640f2195f691e12bb1f7204b`  ptum_stage4_geometry.py
- `408d1aef668d4e18a09312806cb3739ca8c3f1daa49cd38c8ab14b5e555f9207`  tests/test_ptum_stage4_geometry.py
- `d0d1f965e5d97c3e4c8a98d3c756059eb496dc8b06ad23d94c450a5a7270c362`  reports/PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md

## Results

### T1 — plane (expected area 2/L axis, 2√3/L oblique; R_curv null at resolved sizes)
| orientation | N | area expected | area measured | rel err | kappa·dx | R_curv |
|---|---|---|---|---|---|---|
| axis | 8 | 0.250000 | 0.179225 | 2.83e-01 | 1.07e-01 | 9.3891 |
| axis | 16 | 0.250000 | 0.228768 | 8.49e-02 | 3.20e-18 | null |
| axis | 32 | 0.250000 | 0.243910 | 2.44e-02 | 2.32e-289 | null |
| axis | 64 | 0.250000 | 0.248432 | 6.27e-03 | 0.00e+00 | null |
| oblique | 8 | 0.433013 | 0.285880 | 3.40e-01 | 4.51e-01 | 2.2152 |
| oblique | 16 | 0.433013 | 0.360907 | 1.67e-01 | 1.21e-06 | 414690.9055 |
| oblique | 32 | 0.433013 | 0.409003 | 5.54e-02 | 1.66e-16 | null |
| oblique | 64 | 0.433013 | 0.426339 | 1.54e-02 | 1.86e-16 | null |

### T2 — sphere (R = 1, Laplace pressure radius)
| N | dx | R_curv expected (R/2) | measured | rel err |
|---|---|---|---|---|
| 16 | 0.500 | 0.5000 | 0.5777 | 15.5339% |
| 32 | 0.250 | 0.5000 | 0.5166 | 3.3143% |
| 64 | 0.125 | 0.5000 | 0.5040 | 0.7920% |

### T3 — cylinder (R = 1) + T7 box-lock fixture
| N | dx | R_curv expected | measured | rel err |
|---|---|---|---|---|
| 32 | 0.250 | 1.0000 | 0.9937 | 0.6307% |
| 64 | 0.125 | 1.0000 | 0.9981 | 0.1901% |

### T4/T5/T6/T7 — invariance, dilution, registry, flags
| control | quantity | measured deviation |
|---|---|---|
| amplitude ×1e-3 / ×1e3 | area, R_curv | 0.00e+00 / 0.00e+00 |
| sign flip ψ→−ψ | area, R_curv, signed mean flip | 0.00e+00, 0.00e+00, 0.00e+00 |
| translation (2,3,1) cells | area, R_curv | 1.41e-16, 0.00e+00 |
| dilution a→2a | A ratio, C_wall ratio, R/xi drift | 0.500000, 0.500000, 0.00e+00, 0.00e+00 |
| registry | xi_eff in geometry snapshot | False |

### Gates

- **synthetic_plane_evidence.json**: ALL PASS
- **synthetic_sphere_evidence.json**: ALL PASS
- **synthetic_cylinder_evidence.json**: ALL PASS
- **synthetic_invariance_evidence.json**: ALL PASS

## Design-time failures -> fixes (instrument build log)

- **F1** — caught: sphere prototype converged to R/2, not R. Fixed: identified the Laplace/sum convention of div n (P = 2*sigma/R); design section 1.2 corrected to the pressure-radius definition BEFORE freeze (f3464a0)
- **F2** — caught: coarea weight prefactor written with local width (breaks amplitude invariance and the identity with the standing area estimator). Fixed: prefactor fixed to the global 1/(sqrt(pi)*width*dx), matching _wall_area_density_coarea_over_mu; identity asserted rel=1e-12 in T1
- **F3** — caught: design T5 row read A ~ a^-3, contradicting design 2.1 and the implementation (A ~ a^-1). Fixed: erratum before any Stage-4 data exists; definitions unchanged
- **F4** — caught: plane null state fails at N=8 (kappa*dx = 0.107) and borderline at oblique N=16 (1.21e-6 vs floor 1e-6). Fixed: null gated at resolved sizes N>=32, approach asserted at N=16; the declared floor 1e-6 was NOT bent; the N=8 two-wall coarse-grid artifact is recorded in this package
- **F5** — caught: T7 cylinder fixture R = L/2 is not representable (level set leaves the box). Fixed: fixture changed to R = 2.5 (> L/4 = 2) — tests the same flag with a valid geometry
- **F6** — caught: window_mask W_late tuple-unpack typo. Fixed: fixed before the first green run; guard behavior (W_coarse all-False) covered by tests

## Package SHA-256

- `dcc55b9c1db87caded874f913cd4a64efadfc0a0c1cdf8b183f7c7e99eef3475`  reports/kz_stage4/synthetic_plane_evidence.json
- `954af9e1934339643fff3725b56836c8371f0299bd88cd52c7b151ba75849d58`  reports/kz_stage4/synthetic_sphere_evidence.json
- `be97b4152980846bc2afde89f2494968d3cd517b8d569f91527d282e99537fea`  reports/kz_stage4/synthetic_cylinder_evidence.json
- `4675df1abebce64209cfb2c4019b3553308132a75324f35b28d786defb160ef5`  reports/kz_stage4/synthetic_invariance_evidence.json

Verify from the repo root: `sha256sum -c reports/kz_stage4/SHA256SUMS`

## What this package does NOT establish

- No physical-network xi_geom or C_wall (bias=0 pilot pending).
- No xi_eff (needs measured annihilation dynamics, separate record).
- R_curv = 1/<|kappa|>_A is a geometric mean-absolute-curvature scale; its equality to a dynamical effective radius is exactly what the physical stage must test, not assume.

