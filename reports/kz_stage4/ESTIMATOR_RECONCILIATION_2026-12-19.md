# Adım-4 Estimator Reconciliation — E1–E5 (bias=0, synthetic)

**Date:** 2026-12-20 · **Commit at generation:** `223352a` · python 3.11.2, numpy 2.4.6
**Rule (binding):** neither estimator was modified to fit the other; both mathematical definitions and raw measurements are preserved (user directive, 2026-12-19). This document diagnoses; it does not gate — no acceptance threshold is introduced or changed here.

## E1 — What the link estimator counts (from source)

ptum_lattice_waterfall._wall_area_density_over_mu: count every nearest-neighbour sign-changing link (faces where (psi<0) differs between centres), each weighted at the edge midpoint by |grad psi|_2 / |grad psi|_1; density = sum(weighted crossings) / (N_cells * dx * a). The docstring states the raw count converges to the L1-oriented surface measure (a plane with normal n over-counted by sum|n_i|) and the |2|/|1| weight removes that leading cubic-grid orientation factor for smooth planar level sets.

ptum_lattice_waterfall._wall_area_density_coarea_over_mu (same math as ptum_stage4_geometry.coarea_weights): Gaussian coarea delta sequence A/V = <delta_eps(psi)|grad psi|>/a with local field-space width eps(x) = width_in_cells * dx * |grad psi|, so the integrand reduces to exp[-(psi/eps)^2] / (sqrt(pi) * width_in_cells * dx); width_in_cells = 1.0 (COAREA_WALL_WIDTH_IN_CELLS, frozen).

## E2 — Common analytic target

Both are estimators of the same continuum quantity when psi is smooth and the zero level set is resolved: the area density A/V of the psi = 0 level set (coarea formula A = integral delta(psi)|grad psi| dV; link = discrete crossing measure of the same set). They diverge only when the field is not a smooth resolved level set — the diagnostic measures exactly where that breakdown begins.

## E3 — Plane / sphere / cylinder: where the difference comes from

Clean analytic fixtures across resolution (density A/V, scale factor a = 1):

| fixture | n | truth | link | err(link) | coarea | err(coarea) | link/coarea |
|---|---|---|---|---|---|---|---|
| plane_axis | 16 | 0.25 | 0.25 | 0 | 0.2288 | 0.0849 | 1.09 |
| plane_oblique_111 | 16 | 0.433 | 0.4331 | 0.000169 | 0.3609 | 0.167 | 1.2 |
| sphere_R2 | 16 | 0.09817 | 0.1011 | 0.0299 | 0.1 | 0.0188 | 1.01 |
| cylinder_R1p5 | 16 | 0.1473 | 0.1456 | 0.011 | 0.1448 | 0.0165 | 1.01 |
| plane_axis | 24 | 0.25 | 0.25 | 0 | 0.2396 | 0.0417 | 1.04 |
| plane_oblique_111 | 24 | 0.433 | 0.433 | 3.3e-05 | 0.3941 | 0.09 | 1.1 |
| sphere_R2 | 24 | 0.09817 | 0.09689 | 0.0131 | 0.09899 | 0.00834 | 0.979 |
| cylinder_R1p5 | 24 | 0.1473 | 0.1296 | 0.12 | 0.1463 | 0.00667 | 0.886 |
| plane_axis | 32 | 0.25 | 0.25 | 0 | 0.2439 | 0.0244 | 1.02 |
| plane_oblique_111 | 32 | 0.433 | 0.433 | 1.04e-05 | 0.409 | 0.0554 | 1.06 |
| sphere_R2 | 32 | 0.09817 | 0.1017 | 0.0359 | 0.09863 | 0.00469 | 1.03 |
| cylinder_R1p5 | 32 | 0.1473 | 0.147 | 0.00159 | 0.1467 | 0.00366 | 1 |
| plane_axis | 48 | 0.25 | 0.25 | 0 | 0.2472 | 0.0111 | 1.01 |
| plane_oblique_111 | 48 | 0.433 | 0.433 | 2.04e-06 | 0.4215 | 0.0266 | 1.03 |
| sphere_R2 | 48 | 0.09817 | 0.09718 | 0.0102 | 0.09838 | 0.00208 | 0.988 |
| cylinder_R1p5 | 48 | 0.1473 | 0.1469 | 0.00268 | 0.147 | 0.00159 | 0.999 |
| plane_axis | 64 | 0.25 | 0.25 | 0 | 0.2484 | 0.00627 | 1.01 |
| plane_oblique_111 | 64 | 0.433 | 0.433 | 6.46e-07 | 0.4263 | 0.0154 | 1.02 |
| sphere_R2 | 64 | 0.09817 | 0.09915 | 0.00995 | 0.09829 | 0.00117 | 1.01 |
| cylinder_R1p5 | 64 | 0.1473 | 0.1472 | 0.000593 | 0.1471 | 0.000893 | 1 |

Noise sweep — noise_std = s · dx · grad_rms (s = 1 means the noise equals the per-cell smooth ψ change, i.e. sign flips at every scale — the texture physical runs carry after σ=2μ coarse-graining):

| fixture | n | s | truth | link | coarea | link/coarea | err(link) | err(coarea) |
|---|---|---|---|---|---|---|---|---|
| plane_axis | 32 | 0.0 | 0.25 | 0.25 | 0.2439 | 1.02 | 0 | 0.0244 |
| plane_axis | 32 | 0.25 | 0.25 | 0.42 | 0.2486 | 1.69 | 0.68 | 0.00564 |
| plane_axis | 32 | 0.5 | 0.25 | 0.3894 | 0.2596 | 1.5 | 0.558 | 0.0386 |
| plane_axis | 32 | 1.0 | 0.25 | 0.5152 | 0.3111 | 1.66 | 1.06 | 0.244 |
| plane_axis | 32 | 2.0 | 0.25 | 0.9302 | 0.4881 | 1.91 | 2.72 | 0.952 |
| plane_axis | 32 | 3.0 | 0.25 | 1.459 | 0.7144 | 2.04 | 4.84 | 1.86 |
| plane_axis | 32 | 4.0 | 0.25 | 2.057 | 0.8911 | 2.31 | 7.23 | 2.56 |
| sphere_R2 | 32 | 0.0 | 0.09817 | 0.1017 | 0.09863 | 1.03 | 0.0359 | 0.00469 |
| sphere_R2 | 32 | 0.25 | 0.09817 | 0.1102 | 0.1024 | 1.08 | 0.123 | 0.0431 |
| sphere_R2 | 32 | 0.5 | 0.09817 | 0.144 | 0.1107 | 1.3 | 0.467 | 0.128 |
| sphere_R2 | 32 | 1.0 | 0.09817 | 0.244 | 0.1461 | 1.67 | 1.48 | 0.488 |
| sphere_R2 | 32 | 2.0 | 0.09817 | 0.4941 | 0.2511 | 1.97 | 4.03 | 1.56 |
| sphere_R2 | 32 | 3.0 | 0.09817 | 0.7978 | 0.3986 | 2 | 7.13 | 3.06 |
| sphere_R2 | 32 | 4.0 | 0.09817 | 1.106 | 0.5533 | 2 | 10.3 | 4.64 |
| plane_axis | 48 | 0.0 | 0.25 | 0.25 | 0.2472 | 1.01 | 0 | 0.0111 |
| plane_axis | 48 | 0.25 | 0.25 | 0.4222 | 0.2507 | 1.68 | 0.689 | 0.00288 |
| plane_axis | 48 | 0.5 | 0.25 | 0.3894 | 0.2633 | 1.48 | 0.558 | 0.0533 |
| plane_axis | 48 | 1.0 | 0.25 | 0.4903 | 0.31 | 1.58 | 0.961 | 0.24 |
| plane_axis | 48 | 2.0 | 0.25 | 0.9217 | 0.4713 | 1.96 | 2.69 | 0.885 |
| plane_axis | 48 | 3.0 | 0.25 | 1.387 | 0.6947 | 2 | 4.55 | 1.78 |
| plane_axis | 48 | 4.0 | 0.25 | 1.927 | 0.9376 | 2.06 | 6.71 | 2.75 |
| sphere_R2 | 48 | 0.0 | 0.09817 | 0.09718 | 0.09838 | 0.988 | 0.0102 | 0.00208 |
| sphere_R2 | 48 | 0.25 | 0.09817 | 0.1108 | 0.1017 | 1.09 | 0.129 | 0.0361 |
| sphere_R2 | 48 | 0.5 | 0.09817 | 0.1454 | 0.1109 | 1.31 | 0.481 | 0.129 |
| sphere_R2 | 48 | 1.0 | 0.09817 | 0.2456 | 0.145 | 1.69 | 1.5 | 0.477 |
| sphere_R2 | 48 | 2.0 | 0.09817 | 0.4903 | 0.2453 | 2 | 3.99 | 1.5 |
| sphere_R2 | 48 | 3.0 | 0.09817 | 0.7458 | 0.3729 | 2 | 6.6 | 2.8 |
| sphere_R2 | 48 | 4.0 | 0.09817 | 1.05 | 0.5202 | 2.02 | 9.69 | 4.3 |

Network-like field (red-spectrum multi-mode, no analytic truth — ratio trend only):

| n | s | link | coarea | link/coarea |
|---|---|---|---|---|
| 48 | 0.0 | 0.3823 | 0.3734 | 1.02 |
| 48 | 0.5 | 0.5564 | 0.4194 | 1.33 |
| 48 | 1.0 | 0.9351 | 0.5333 | 1.75 |
| 48 | 2.0 | 1.783 | 0.8322 | 2.14 |

Signal-free white noise — the texture-dominated limit (both densities diverge with n; their ratio is stable):

| n | seed | link | coarea | link/coarea |
|---|---|---|---|---|
| 32 | 1 | 4.4 | 1.324 | 3.32 |
| 32 | 2 | 4.406 | 1.322 | 3.33 |
| 32 | 3 | 4.392 | 1.325 | 3.32 |
| 48 | 1 | 6.594 | 1.985 | 3.32 |
| 48 | 2 | 6.591 | 1.988 | 3.31 |
| 48 | 3 | 6.601 | 1.983 | 3.33 |
| 64 | 1 | 8.781 | 2.648 | 3.32 |
| 64 | 2 | 8.791 | 2.653 | 3.31 |
| 64 | 3 | 8.795 | 2.648 | 3.32 |

Sharp two-phase slab (tanh walls, physical-like bulk) with and without bulk noise (σ = 0.33 ≈ one third of the plateau):

| fixture | n | truth | link | err(link) | coarea | err(coarea) | link/coarea |
|---|---|---|---|---|---|---|---|
| slab_clean | 32 | 0.25 | 0.25 | 0 | 0.161 | 0.356 | 1.55 |
| slab_noise | 32 | 0.25 | 0.2964 | 0.186 | 0.2839 | 0.136 | 1.04 |
| slab_clean | 48 | 0.25 | 0.25 | 0 | 0.1861 | 0.256 | 1.34 |
| slab_noise | 48 | 0.25 | 0.3763 | 0.505 | 0.376 | 0.504 | 1 |

Pilot reference (read-only from `pilot_records.json`, valid windows — the observed values these sweeps must explain):

| window | n runs | mean link/coarea | min | max |
|---|---|---|---|---|
| Formation | 18 | 2.97 | 2.83 | 3.07 |
| Early coarsening | 13 | 1.75 | 1.49 | 1.92 |
| Late coarsening | 0 | null | null | null |
| Final | 18 | 1.84 | 1.27 | 2.1 |

## E4 — Orientation sensitivity (exact A/V = 2|m|/L)

| m | |m| | n | truth | link | err(link) | coarea | err(coarea) | link/coarea |
|---|---|---|---|---|---|---|---|---|
| (1,0,0) | 1 | 32 | 0.25 | 0.25 | 0 | 0.2439 | 0.0244 | 1.02 |
| (1,1,0) | 1.41 | 32 | 0.3536 | 0.3536 | 1.16e-05 | 0.3392 | 0.0406 | 1.04 |
| (1,1,1) | 1.73 | 32 | 0.433 | 0.433 | 1.04e-05 | 0.409 | 0.0554 | 1.06 |
| (2,1,0) | 2.24 | 32 | 0.559 | 0.5593 | 0.000464 | 0.5063 | 0.0942 | 1.1 |
| (2,1,1) | 2.45 | 32 | 0.6124 | 0.6122 | 0.000348 | 0.5488 | 0.104 | 1.12 |
| (3,2,1) | 3.74 | 32 | 0.9354 | 0.9348 | 0.000622 | 0.7548 | 0.193 | 1.24 |
| (3,0,0) | 3 | 32 | 0.75 | 0.75 | 0 | 0.6287 | 0.162 | 1.19 |
| (2,2,1) | 3 | 32 | 0.75 | 0.7497 | 0.000365 | 0.6466 | 0.138 | 1.16 |
| (1,0,0) | 1 | 48 | 0.25 | 0.25 | 0 | 0.2472 | 0.0111 | 1.01 |
| (1,1,0) | 1.41 | 48 | 0.3536 | 0.3536 | 2.3e-06 | 0.3468 | 0.019 | 1.02 |
| (1,1,1) | 1.73 | 48 | 0.433 | 0.433 | 2.04e-06 | 0.4215 | 0.0266 | 1.03 |
| (2,1,0) | 2.24 | 48 | 0.559 | 0.5591 | 0.000197 | 0.5328 | 0.0469 | 1.05 |
| (2,1,1) | 2.45 | 48 | 0.6124 | 0.6123 | 0.000168 | 0.5802 | 0.0525 | 1.06 |
| (3,2,1) | 3.74 | 48 | 0.9354 | 0.9351 | 0.00037 | 0.8355 | 0.107 | 1.12 |
| (3,0,0) | 3 | 48 | 0.75 | 0.75 | 0 | 0.6863 | 0.0849 | 1.09 |
| (2,2,1) | 3 | 48 | 0.75 | 0.7499 | 0.000199 | 0.6956 | 0.0725 | 1.08 |

Fixed-|m| orientation pair (|(3,0,0)| = |(2,2,1)| = 3): the two directions differ only in orientation, so any error gap between them is pure anisotropy.

| n | fixture | err(link) | err(coarea) | link/coarea |
|---|---|---|---|---|
| 32 | m=[3, 0, 0] | 0 | 0.162 | 1.19 |
| 32 | m=[2, 2, 1] | 0.000365 | 0.138 | 1.16 |
| 48 | m=[3, 0, 0] | 0 | 0.0849 | 1.09 |
| 48 | m=[2, 2, 1] | 0.000199 | 0.0725 | 1.08 |

## E5 — Verdict

- Smooth resolved level sets (clean fixtures, n >= 32): max relative error — link 3.6%, coarea 5.5% against the same analytic A/V (E2 target). Both converge to the same quantity there — E2 answer: yes, on smooth resolved level sets they measure the same thing.
- Sub-grid texture is the divergence mechanism: on the plane at n=48 the link/coarea ratio moves from 1.011 at s=0 to 2.056 at s=4.0, while the sphere moves from 0.988 to 2.018 — the link count adds every noise sign-change face, the coarea Gaussian down-weights cells whose |psi| exceeds its local width.
- Texture-dominated limit (signal-free white noise): the ratio stabilises at 3.32 (range 3.31–3.33 over n = 32/48/64 × 3 seeds) while BOTH densities diverge linearly with n — the link/coarea ratio there is a noise-composition number, not a geometry number.
- The pilot's Formation-window ratios (mean 2.97, max 3.07, n = 18) sit just below the pure-noise limit — those windows are noise-dominated (right after the quench, walls not yet organised), which is exactly where G-D1's worst band (2.07 → link/coarea 3.07) comes from. The disagreement is texture-driven, not definition-driven.
- Sharp two-phase slab (physical-like bulk): link is exact on the discontinuous wall (0.0% error), coarea undercounts (36% at n=32, 26% at n=48) — matching coarea's own docstring ('not a discontinuous-field oracle'). With bulk noise added the two agree (ratio 1.04–1.00).
- Orientation: the link |2|/|1| correction removes the leading cubic-grid factor on smooth planes (E4 errors <=0.04%); coarea carries a k-dependent discretisation error (up to 10.7% at n=48 for |m|=3.74). Anisotropy is second-order compared with the texture effect.
- E5 outcome: BOTH — agreement on smooth resolved level sets AND a documented, quantified systematic difference under sub-grid texture (ratio interpolates between ~1 and the pure-noise limit 3.32 with noise fraction). The estimators may not be used as mutual validation on textured fields; neither may be tuned toward the other (directive honoured: no estimator code changed).

Amplitude invariance (ψ → 3ψ, both estimators): link Δ = 0, coarea Δ = 1.11e-16.

## What this does NOT establish

- No estimator was changed; no pilot gate threshold was touched.
- No claim about which estimator is 'correct' for the physical network: the pilot's G-D1 band stays as recorded; this document explains its mechanism and the conditions under which each estimator is meaningful.
- Box-lock, windows, seeds, and all Adım-3 verdicts are unchanged by this diagnosis.
