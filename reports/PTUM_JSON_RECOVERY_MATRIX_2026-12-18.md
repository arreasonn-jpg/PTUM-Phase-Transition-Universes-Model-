# PTUM JSON Recovery Matrix — 68 lost summary files (2026-12-18)

**Status:** classification complete; rebuild NOT yet executed; no experiment rerun.
**Loss evidence:** `reports/SHA256SUMS_2026-12-18.txt` (the PR-#36 pre-loss manifest,
157 entries = 79 NPZ + 68 JSON) verifies 89 present / **68 missing** — every missing
path is a `*.summary.json` or `*_matrix_summary.json` under `reports/kz_stage2/` and
`reports/kz_stage3/`. Root cause: `.gitignore` line `*.json` (only `!reports/*.json`
whitelisted top-level), so the summary layer was never committed and did not survive
the 2026-12-18 workspace re-provision.

## 0. Taxonomy (binding for every rebuild)

| Class | Meaning | Rule |
|---|---|---|
| **O — Orijinal** | Preserved original artifact | Surviving NPZ, tracked reports/docs, this manifest. For the 68 files: **none** (all content lost). Values preserved *inside* tracked documents are classed **O(report)** with citation. |
| **R — Yeniden inşa** | Recomputed from NPZ + code/config | Must carry the reconstruction provenance block (§3). Sub-classes: **R1** exact from NPZ arrays; **R2** deterministic from code/config constants; **R4** same method as original but input-limited (strided ψ-history / float32) → value may differ from the original within the disclosed deviation. |
| **L — Kurtarılamaz** | Not derivable without a rerun | Integration-time diagnostics and full-field trajectories. **Never estimate or back-fill these.** |

Honesty rules (user decision, binding): rebuilt files are never presented as
original run output; residuals/fingerprints are never guessed — fingerprints that are
*bit-deterministic recomputations* from known config (R2) are allowed and labelled;
residuals are L, period. The four Stage-3 categories — (i) original JSON measurement,
(ii) NPZ recalculation under the patched rule, (iii) report/acceptance-preserved
historical value, (iv) unrecoverable run-time metadata — are kept in separate keys
and never merged (§3).

## 1. Schema field classification

### 1.1 S2-run — `reports/kz_stage2/L{box}N{n}_s{seed}.summary.json` (21 files)

Produced by `run_kz_stage1` + Stage-2 protocol block. NPZ inputs available:
`tau, Phi_mean, psi_variance, psi_initial, psi_final, psi_history(strided, 21),
rho_total, pressure_total, scale_factor, wall_area_density_over_mu, …` (float64).

| Field (section.field) | Class | Source / method |
|---|---|---|
| schema, schema_version, stage, label | R2 | constants + filename |
| initial_conditions.* (metadata) | R2 | `kz_initial_conditions(seed, n, box)` — pure config, no timestamps |
| initial_spectrum.* | R2 | `initial_spectrum_report(params, ICs)` |
| quench.* (tau_c, crossed, rate) | R1 | npz `tau` + `Phi_mean` → `quench_rate_report` |
| formation.* (network_formed, formation_tau, variance_jump, settled_vev_sq) | R1 | npz `psi_variance` + patched absolute settled window τ∈[16,20]; fixup proved exact vs accepted values |
| post_formation_scale.* (xi, k_peak, histories) | **R4** | needs full 161-snapshot ψ-history; NPZ keeps strided 21 → same method, fewer snapshots; original values unrecoverable, not quoted in tracked docs |
| scale_from_crossing.* | **R4** | same; **except** the τ=6 sample, which is stride-preserved → lock census exact |
| network_diagnostics.structure_factor (windowed histories, k_peak mean) | **R4** | windowed over history |
| network_diagnostics.structure_factor.k_peak_over_mu_last, mode indices | R1 | final snapshot / stride-preserved last point |
| network_diagnostics.topology (domain_count first/last, euler drift) | R1 | npz `psi_initial` / `psi_final` |
| network_diagnostics.correlation/autocorrelation lengths | **R4** | history-derived → R4 |
| network_regime | **R4** | the enum needs the full 161-snapshot float64 ψ-history (lost with the summaries); the strided-fp32 recompute classifies dilution-branch runs `undetermined` (dilution_tolerance=0.15). The acceptance first-run line "all rungs coarsening" (L3670) predates this regime logic and is **not** in the regen-verified list (L3674); the arm-level fact that IS exactly rebuildable — every full-history A·a slope < 0 — is a hard gate of the rebuild |
| measurements.correlation_length_ratio, autocorrelation_length_ratio, correlation_length_over_mu | **R4** | from history |
| measurements.xi_over_mu_2pi_over_k_peak, xi_over_box, k_peak_over_mu_post_formation_mean | **R4** | from scale_report (history) |
| measurements.k_peak_birth_over_mu_mean, xi_birth_over_mu | **R4** | birth-window mean over strided history ≠ original full-window mean; **not quoted in any tracked doc** |
| measurements.birth_window_tau_max, k_min_over_mu | R2 | config |
| measurements.k_peak_over_mu_last, k_peak_over_kmin_last, k_peak_mode_index_first/last | R1 | final snapshot |
| measurements.domain_count_first/last, euler_characteristic_abs_drift, wall_area_density_final_over_mu | R1 | npz snapshots (float64 `psi_initial`/`psi_final` bit-exact) / scalar |
| **acceptance "Raw domains 2/2/3/24/164 (UV)" (L3671)** | **O(report)** | fp64 τ=20 sign-mask component sum, computed in memory at run time; npz stores only strided fp32 history + fp64 first/last → **never re-derived** (npz analogues at fp32-τ20 / fp64-τ40 differ and are disclosed as SOFT by the rebuild) |
| **energy_diagnostics.max_abs_rhs_energy_balance_residual_relative** | **L** | integration-time RHS residual |
| **energy_diagnostics.max_abs_continuity_residual_relative** | **L** | integration-time |
| energy_diagnostics.rho_total_final_GeV4, pressure_total_final_GeV4, scale_factor_final | R1 | npz scalars |
| solver.method, tau_span, n_output_points, rtol, atol, max_rhs_evaluations, grid_shape, dx_over_mu_inverse, field_history_stride | R2 | constants + config |
| **solver.rhs_evaluations** | **L** | integration counter |
| policy.* (14 fields) | R2 | module constants |
| parameters.* (Stage-2 protocol block) | R2 | constants |
| protocol_fingerprint | R2 | `protocol_fingerprint(summary)` — deterministic; value `2f09fd0e…` = the fingerprint carried by the lost JSONs (session record). Acceptance L3670 still quotes `65caa222` from the first-run era — discrepancy documented by the rebuild, not gated |
| stage2_run_identity | R2 | config + NPZ sha256 (verifiable); original pre-identity archives lacked it — rebuild adds it only with the §3 provenance block |

### 1.2 S2-matrix — `reports/kz_stage2/stage2_matrix_summary.json` (1 file)

| Field | Class | Source / method |
|---|---|---|
| schema, schema_version, stage, ladder, seeds, labels | R2 | module constants |
| **created_at, elapsed_s, resumed_runs** | **L** | original run provenance — replaced by §3 block, never faked |
| rows[].label, box, n_cells, dx, seed | R2 | config/filename |
| rows[].av_tau6, av_tau20, av_final | R1 | npz `wall_area_density_over_mu` (float64, exact) |
| rows[].tau_c | R1 | quench from `Phi_mean` |
| rows[].tau_form, network_formed | R1 | patched window; accepted means 12.583/12.500/12.500/12.583/11.833 |
| rows[].k_peak_birth, xi_birth | **R4** | strided birth-window mean (see §1.1) |
| rows[].k_peak_last, k_min, k_peak_over_kmin_last, k_peak_tau6 | R1 | τ=6 census → 13/21 (acceptance-quoted) |
| rows[].domain_count_last | R1 | npz `psi_final` float64 component sum (τ=40) |
| rows[].network_regime | **R4** | strided-fp32 recompute (see §1.1) |
| **rows[].rhs_residual, continuity_residual** | **L** | integration-time |
| rows[].birth_shared_power | R1 | `_birth_shared_mode_powers` reads the same NPZ (original did too) |
| rows[].protocol_fingerprint | R2 | deterministic |
| reports.resolution_arm, volume_arm (arm_report) | R1 | pure function of rebuilt rows (k_peak_birth/xi_birth members inherit R4) |
| reports.volume_arm_seed_stats (av_tau20) | R1 | |
| reports.volume_arm_seed_stats (xi_birth, k_peak_birth) | **R4** | inherit row R4 |
| reports.k_peak_locks | R1 | mode-index rule (patched keys); values 13/21 + 21/21 are O(report) in acceptance L3673 |
| reports.shared_mode_birth (k, tau, per_row) | R2 / R1 | constants + NPZ probe |
| reports.coarse_grained_topology | R1 | `coarse_grained_topology_report` over NPZ dir; fixup proved 2/2/2/2/2 exact |
| regeneration_note (as written by fixup) | O(report) | content documented in acceptance §Stage-2 (loss + root causes); rebuild re-attests it |

### 1.3 S3-run — `reports/kz_stage3/{group}_{level}_s{seed}_n{n}.summary.json` (45 files)

NPZ inputs per run: **only** `tau, av, f_neg` (float32). Source NPZs
(`source_s{seed}_n{n}.npz`, float64 phase space) survive for fingerprinting.

| Field | Class | Source / method |
|---|---|---|
| group, level, seed, n_cells, box_over_mu, dx | R2 | filename + config |
| role | R2 | `LEVEL_ROLES` |
| eps_GeV3, eps_over_mu3, delta_v_GeV4, h_ann_xi1_GeV | R2 | `level_eps` / `delta_v` / `h_ann_reference` (ΔV=2ε·v, v=vev) |
| tau_switch, tau_end | R1 | npz `tau[0]` / `tau[-1]` (15.0/40.0 exact in fp32) |
| av_final, f_neg_final | **R1-fp32** | npz float32 → ≤6e-8 relative vs original float64; disclosed |
| **continuity_resid_max, continuity_resid_integrated, rhs_balance_resid_max** | **L** | integration-time |
| **phi_bound_max** | **L** | max over full Φ trajectory (not stored) |
| **barrier_ratio_max, barrier_intact** | **L** | need Φ_mean trajectory (not in S3 NPZ); report preserves aggregates only (PC100 0.955; B4 2.7e-9; B max 9.22e-7) → those aggregates are O(report) |
| success | O(report) | report: Stage-3 complete 45/45 — per-run True follows from the original record |
| source_fingerprint | R1 | `snapshot_hash` over source-NPZ float64 arrays — bit-exact |
| method | R2 | `"periodic_3d_two_real_scalar_classical_lattice"` (code constant) |
| **xi_over_mu, k_peak_over_mu_mean, k_peak_over_mu_last, scale_report_available** | **L** | need ψ trajectory (S3 NPZ has none); select aggregates O(report) (cosmological ξ/k_peak identical across levels) |
| gate5_status | R2 | `NOT_MET` constant |
| tau_ann_av50 / av10 / av01 / f10 | **R1†** | npz + **patched post-baseline rule**; A/APC rule-equivalent to original → reproduces report §3.1/§3.2 tables; **B-group rebuilt values differ from the original old-rule values (originals unrecoverable)** — B_PC100 av50/av10/f10 rebuild to 15.25/20.75/22.0 (s11,s12) and 15.25/20.75/21.75 (s13) |
| tau_ann_neg0, annihilated_in_window | A-group (21): **O(report)** — acceptance "No annihilation" + report §7; APC (12): **O(report)** — §3.1 "not reached", §3.2 null 6/6; **B-group (12): L** — needs ψ trajectory, no report statement |
| protocol_fingerprint | R2 | deterministic (parameters/policy constants + method constant) |

### 1.4 S3-matrix — `reports/kz_stage3/stage3_matrix_summary.json` (1 file)

| Field | Class | Source / method |
|---|---|---|
| policy, levels, seeds, gate5_status, control_separation, labels, acceptance_notes, groups_run | R2 | module constants + file inventory |
| **created_at, elapsed_s** | **L** | replaced by §3 block |
| r_a_curves.* | R1 | `paired_r_a` over A-group NPZ `av` — reproduces R_A = 1 ± 4e-5 (acceptance-quoted) |
| runs[] (45) | per §1.3 | same classes, incl. per-file L set |

## 2. Per-file inventory (68 files)

| # | file | schema | L fields (kurtarılamaz) | O(report) anchors | verdict |
|---|---|---|---|---|---|
| 1 | `S2: L16N16_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 2 | `S2: L16N16_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 3 | `S2: L16N16_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 4 | `S2: L16N24_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 5 | `S2: L16N24_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 6 | `S2: L16N24_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 7 | `S2: L16N32_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 8 | `S2: L16N32_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 9 | `S2: L16N32_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 10 | `S2: L16N48_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 11 | `S2: L16N48_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 12 | `S2: L16N48_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 13 | `S2: L16N64_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 14 | `S2: L16N64_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 15 | `S2: L16N64_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 16 | `S2: L24N48_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 17 | `S2: L24N48_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 18 | `S2: L24N48_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 19 | `S2: L32N64_s11.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 20 | `S2: L32N64_s12.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 21 | `S2: L32N64_s13.summary.json` | S2-run | rhs_energy_resid, cont_resid, rhs_evaluations | — | R-partial |
| 22 | `S2: stage2_matrix_summary.json` | S2-matrix | created_at, elapsed_s, resumed_runs, rows.rhs_resid, rows.cont_resid | — | R-partial |
| 23 | `S3: APC_PC100_s11_n36.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 24 | `S3: APC_PC100_s11_n48.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 25 | `S3: APC_PC100_s12_n36.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 26 | `S3: APC_PC100_s12_n48.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 27 | `S3: APC_PC100_s13_n36.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 28 | `S3: APC_PC100_s13_n48.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 29 | `S3: APC_PC17_s11_n36.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 30 | `S3: APC_PC17_s11_n48.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 31 | `S3: APC_PC17_s12_n36.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 32 | `S3: APC_PC17_s12_n48.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 33 | `S3: APC_PC17_s13_n36.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 34 | `S3: APC_PC17_s13_n48.summary.json` | S3-run/APC | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (§3.1/§3.2), τ_ann tables, success | R-partial |
| 35 | `S3: A_B0_s11_n36.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 36 | `S3: A_B0_s11_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 37 | `S3: A_B0_s12_n36.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 38 | `S3: A_B0_s12_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 39 | `S3: A_B0_s13_n36.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 40 | `S3: A_B0_s13_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 41 | `S3: A_B1_s11_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 42 | `S3: A_B1_s12_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 43 | `S3: A_B1_s13_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 44 | `S3: A_B2_s11_n36.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 45 | `S3: A_B2_s11_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 46 | `S3: A_B2_s12_n36.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 47 | `S3: A_B2_s12_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 48 | `S3: A_B2_s13_n36.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 49 | `S3: A_B2_s13_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 50 | `S3: A_B3_s11_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 51 | `S3: A_B3_s12_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 52 | `S3: A_B3_s13_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 53 | `S3: A_B4_s11_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 54 | `S3: A_B4_s12_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 55 | `S3: A_B4_s13_n48.summary.json` | S3-run/A | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last | neg0=null (acceptance "No annihilation"), success | R-partial |
| 56 | `S3: B_B0_s11_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 57 | `S3: B_B0_s12_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 58 | `S3: B_B0_s13_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 59 | `S3: B_B2_s11_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 60 | `S3: B_B2_s12_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 61 | `S3: B_B2_s13_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 62 | `S3: B_B4_s11_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 63 | `S3: B_B4_s12_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 64 | `S3: B_B4_s13_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 65 | `S3: B_PC100_s11_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 66 | `S3: B_PC100_s12_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 67 | `S3: B_PC100_s13_n48.summary.json` | S3-run/B | cont_resid, rhs_resid, phi_bound, barrier_ratio, barrier_intact, xi_over_mu, k_peak_mean, k_peak_last, **neg0, annihilated_in_window** | success=45/45 (report) | R-partial (+neg0 L) |
| 68 | `S3: stage3_matrix_summary.json` | S3-matrix | created_at, elapsed_s, runs[].(S3-run L set) | r_a_curves (R1), aggregates | R-partial |

**Totals:** 68/68 files are **R-partial** (rebuildable with disclosed holes); 0 files
fully original; the L set is uniform per schema except S3 B-group neg0 (12 files with
one extra L field).

## 3. Reconstruction provenance block (mandatory in every rebuilt JSON)

The block is **per-file**: `reconstructed_fields` and `unrecoverable_fields`
contain exactly the fields of THAT file (see §2 for the per-file L set). Two
examples — an S2-run and an S3-run/B:

```json
{
  "reconstruction_status": "R-partial",
  "reconstructed_fields": ["quench.tau_c", "formation.formation_tau",
                           "measurements.k_peak_over_kmin_last", "protocol_fingerprint"],
  "unrecoverable_fields": {
    "energy_diagnostics.max_abs_rhs_energy_balance_residual_relative": null,
    "energy_diagnostics.max_abs_continuity_residual_relative": null,
    "solver.rhs_evaluations": null
  },
  "provenance": {
    "source": ["reports/kz_stage2/L24N48_s11.npz", "code", "config constants"],
    "method": "offline_reconstruction",
    "original_json_available": false,
    "evidence": "reports/SHA256SUMS_2026-12-18.txt (pre-loss manifest)",
    "rebuilt_at": "<UTC timestamp>",
    "builder": "<script id>@<git commit>",
    "classes": {"R1": ["..."], "R2": ["..."], "R4": ["..."],
                "O_report": ["field@citation"]},
    "deviations": ["R4: scale/structure histories from strided 21-snapshot psi_history"]
  }
}
```

```json
{
  "reconstruction_status": "R-partial",
  "reconstructed_fields": ["tau_ann_av50", "tau_ann_av10", "tau_ann_f10",
                           "av_final", "source_fingerprint", "protocol_fingerprint"],
  "unrecoverable_fields": {
    "continuity_resid_max": null,
    "rhs_balance_resid_max": null,
    "phi_bound_max": null,
    "barrier_ratio_max": null,
    "xi_over_mu": null,
    "tau_ann_neg0": null,
    "annihilated_in_window": null
  },
  "provenance": {
    "source": ["reports/kz_stage3/B_PC100_s11_n48.npz",
               "reports/kz_stage3/source_s11_n48.npz", "code", "config constants"],
    "method": "offline_reconstruction",
    "original_json_available": false,
    "evidence": "reports/SHA256SUMS_2026-12-18.txt (pre-loss manifest)",
    "rebuilt_at": "<UTC timestamp>",
    "builder": "<script id>@<git commit>",
    "classes": {"R1": ["tau_ann_av50", "av_final", "source_fingerprint"],
                "R2": ["role", "eps_GeV3", "method", "protocol_fingerprint"]},
    "deviations": ["R1-fp32: av/f scalars from float32 npz",
                   "R1-dagger: tau_ann under the patched post-baseline rule — "
                   "B_PC100 rebuilt av50/av10/f10 = 15.25/20.75/22.0 (s11,s12), "
                   "15.25/20.75/21.75 (s13) are NEW-RULE recalculations, "
                   "NOT the original run's results"]
  }
}
```

**Null semantics (binding):**
- `null` **inside `unrecoverable_fields`** = machine-readable status "known
  unrecoverable" — never a value, never a zero, never an estimate.
- A field **at its natural path** whose value is genuinely `null` (e.g.
  `"tau_ann_neg0": null` on an A-group run) = a *recovered value* meaning
  "threshold never fired". The two nulls never share a namespace.
- L fields are **omitted at their natural path** in rebuilt files — no
  consumer can mistake a missing residual for a real one (§5: the
  checkpoint gate then fails closed, by design).
- The four Stage-3 categories stay in separate keys: original JSON
  measurement (lost), NPZ new-rule recalculation (R1†), report-preserved
  historical value (O(report)), run-time metadata (L). They are never
  merged, and a rebuilt value is never presented as an original.

Rebuilt files additionally carry `stage2_run_identity` where applicable
(hash-verified) so resume stays fail-closed. **No placeholder numbers, no
re-derived residuals, ever.**

## 4. Rebuild + verification plan (option (a), no rerun)

1. One offline script per schema (S2-run+S2-matrix, S3-run+S3-matrix); pure
   post-processing — seconds to minutes, no ODE work.
2. Verification gates before anything is written into the record:
   - S2 rows vs acceptance §Stage-2: vol τ20, τ_form rung means, locks 13/21+21/21,
     N64 spread, coarse 2/2/2/2/2 — must match ≤0.07 % / exact as before.
   - S3 A/APC τ_ann vs report §3.1/§3.2 tables — must match exactly (grid values).
   - r_a_curves vs acceptance R_A = 1 ± 4e-5.
   - Any mismatch → stop and investigate; never write a non-reproducing rebuild.
3. Old manifest preserved: copy `SHA256SUMS_2026-12-18.txt` →
   `SHA256SUMS_2026-12-18_PRE_LOSS.txt` before regenerating the manifest over the
   rebuilt set (regen happens only after rebuild verification passes).

## 5. Open interaction (flagged, decision deferred)

The Patch-4 checkpoint gate reads `continuity_resid_max`/`rhs_balance_resid_max` from
prior-group rows. Rebuilt rows have residuals = absent (class L) → **a future Stage-3
invocation of APC/B would fail closed** and require fresh A/APC runs (option (b) for
those groups only). No Stage-3 re-invocation is currently planned (the record is
complete); if one is ever needed, choose between (i) rerunning the prior group or
(ii) an explicit report-attested residual bound in the gate. Recorded, not resolved.

## 6. Archive policy (final — approved 2026-12-19)

Status: **closed**. Adopted after the 2026-12-18 loss event (68 summary JSONs)
and the 2026-12-19 re-provision event; every rule is enforced by an artifact or
check that already exists in the repo (practiced commits: `d9b5285`, `f7ca891`,
`c52c686`, plus the Stage-1 recovery commit).

1. **Unit rule (NPZ + JSON + report + manifest).** Never commit a report whose
   JSON/NPZ pairs are absent, never leave an evidence JSON untracked
   (`.gitignore` whitelist `!reports/kz_stage*/*.json`), and update the manifest
   entry for the unit in the SAME commit.
2. **Three-tier classification — every file is exactly one of:**
   - **RAW** (tracked, never rewritten): `reports/kz_stage1|2|3/*.npz`
     (7 + 21 + 51 files), `reports/kz_stage3/source_*.npz` (6),
     `fisher_forecast_runs/*.txt`, `records/`, the original report documents.
   - **DERIVED** (tracked, class-labelled in the manifest): rebuilt summaries
     (class R — `rebuild_stage1/2/3_summaries.py`), reports (O/A), figures.
   - **TRANSIENT** (never tracked; regenerable or disposable): `__pycache__/`,
     `.pytest_cache/`, `/tmp/ptum-venv`, LaTeX build products, and run
     directories `ptum_gate5*_runs/` (resume checkpoints + stdout — obsolete
     once a run completes). Rule: a transient directory may hold only
     regenerable content; anything unique must be promoted into `reports/`
     before the stage closes. `.gitignore` now declares `ptum_gate5*_runs/`.
3. **Run identity + resume**: every future run writes `stage2_run_identity`
   (hash + config) at write time; resume validates fail-closed (in code).
4. **Manifest at every commit boundary**: hash list of every tracked artifact;
   superseded manifests kept as `*_PRE_LOSS`/`*_vN` (practiced: PRE_LOSS
   byte-identical `8c4c6266…`, `c52c686`, v2 `169` entries).
5. **Durability**: unpushed/untracked work is lost on re-provision — proven
   twice (2026-12-18: 68 summary JSONs; 2026-12-19: the re-provision reverted
   the workspace and took the never-committed Stage-1 summaries plus every
   `ptum_gate5*_runs/` directory). Rule: commit and push at stage boundaries,
   not at session end; `git status --short` must be empty at every push.
6. **Loss register (tracked)**: §2 below (68 files), the PRE_LOSS manifest,
   `reports/SHA256SUMS_2026-12-18_CLASSES.md` (O/A/R/N + LOST with original
   hashes). Stage-1's 8 summaries: lost, then rebuilt 2026-12-19 from NPZ
   (class R; original hashes from `git show 6ef9632:…` in the CLASSES ledger) —
   the originals remain unrecoverable and the rebuilds are not original output.
7. **Option (b) full reruns** (Stage-2 ≈ 5133 s, Stage-3 ≈ 2.6 h) stay
   **deferred**: reserved for L fields only if a consumer ever requires
   per-run residuals.

## 7. Scientific status (unchanged)

Gate 5 = **NOT MET**. Stage-3 shows no measurable network extinction at cosmological
bias levels; PC100 is a mechanism positive control (6/6 f10 crossing + strong
suppression; 0/6 topological extinction), not a cosmological-bias success. This
recovery preserves that negative result intact — no L field, if ever rerun, can turn
it into a Gate-5 claim.
