# PTUM Gate 5 — Stage 1: bias-free 3D KZ seeding rig — 2026-12-18

**Requested by:** the approved 5-stage 3D network experiment plan
(`PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md`), Stage 1.
**Deliverable:** `ptum_gate5_kz_stage1.py` + `tests/test_ptum_gate5_kz_stage1.py`
(7 tests) + this report + raw archives in `reports/kz_stage1/`.
**Result:** **Stage-1 acceptance met, with one measured limitation** — the rig
works end-to-end (reproducible ICs, measured quench, formation in 7/7 runs,
raw outputs, zero bias), but the KZ scaling of ξ with τ_Q is **not extractable
at L = 8/μ** because the correlation length saturates the box (finding below,
feeds Stage 2).

**Scope labels (on every run, machine-recorded in `policy`):** controlled KZ
experiment; quench is *background-driven* (Φ evolves on the lattice, no
externally prescribed profile); **not** a cosmological solution (classical
truncation, unperturbed FRW, no metric perturbations); **zero bias**;
annihilation not tested; **Gate 5 remains NOT MET**.

## Interface matching: 2D protocol → 3D Stage 1

| `run_2d_kz_scaling_and_annihilation` (2D) | Stage 1 (`ptum_gate5_kz_stage1`, 3D) |
|---|---|
| 2D, own integrator, radiation-era `a = η/η₀` | 3D, `run_twofield_lattice_waterfall`, PTUM two-field FRW |
| no fuel field: minima fixed at ±1, mass tachyonic from t=0 | quench = **measured** crossing of `Φ_c` by background-driven Φ |
| "sudden quench": smoothed white noise (std 0.05, `exp(-k²/2)`), v = 0 | adiabatic vacuum ensemble in the **stable** phase (`η > 0`), Wronskian-enforced, D1.4 |
| quench rate **not defined** — no τ_Q | `τ_Q = 1/|d(m_eff²/μ²)/dτ|` at zero crossing, recorded per run |
| own sign-crossing area estimator | coarea area + full `ptum_network_diagnostics` + post-formation ξ/k_char report |
| bias via tanh ramp in its experiments | **bias = 0.0 everywhere**, asserted in `policy` |

Nothing in the existing validated modules was modified; Stage 1 imports
`seed_lattice_configuration`, `lattice_vacuum_modes`,
`run_twofield_lattice_waterfall`, `coarsening_or_dilution`,
`measured_power_spectrum`, `expected_vacuum_variance` as-is.

## The four review points → what was done

1. **Quench protocol.** Φ is *not* an imposed profile: start at
   `phi_over_phi_c` ∈ {1.05, 1.10} (plus optional initial velocity
   `phi_dot_over_mu_phi_c`) in the stable phase; the lattice background rolls
   through `Φ_c` on its own. τ_Q is **measured** from the realized
   `Φ_mean(τ)` trajectory (definition recorded in every summary:
   `tau_Q = 1/|d(m_eff^2/mu^2)/d tau|` at the crossing). Still labelled a
   controlled KZ experiment, not a cosmological solution.
2. **Resolution ladder.** Physical box fixed at `L = 8.0/μ` for all runs;
   N ∈ {8, 12, 16} changes only `dx = L/N` (recorded per run). Volume effects
   are structurally excluded from the resolution comparison.
3. **Initial fluctuations.** Every grid draws the same continuum spectrum
   `|u_s(k)|² = μ²/(2ψ₀²ω_s(k))` at its own physical momenta
   `k = 2πn/L`. Tests pin: shared-shell targets are identical across N
   (rel 1e-12), seed-averaged shell power sits on the target within a
   statistical band `4/√(samples) + 5%` (a factor-2 slip cannot hide), and
   the seed-averaged total variance matches the analytic lattice sum per grid.
   The UV-dominated *total* legitimately differs with N — recorded, not hidden.
4. **KZ validation quantities.** Every run records post-formation
   `k_peak`, `k_mean`, `ξ = 2π/k_peak` (**declared convention**, raw k always
   recorded), domain counts, Euler drift, plus formation time and variance
   jump — so seed/resolution/quench dependence is reportable, not judged by
   "walls visible".

## Pilot: 7 runs, one physical box, zero bias

Command: `python ptum_gate5_kz_stage1.py --output-dir reports/kz_stage1`
(~25 s). Full machine summary: `reports/kz_stage1/stage1_pilot_summary.json`;
per-run machine records (quench, spectrum, solver, policy, scale windows):
`reports/kz_stage1/<label>.summary.json` (7 files); raw field/energy
histories: `reports/kz_stage1/*.npz` (7 files, ~8.4 MB, SHA256 in the
manifest).

| run | N | seed | φ_i/Φ_c | φ̇_i | τ_c | τ_Q | τ_form | jump | ξ/μ | k_pk/μ | domains → | regime |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| resolution_N8 | 8 | 11 | 1.05 | 0 | 5.758 | 0.6017 | 12.50 | 431 | 6.269 | 1.002 | 16 → 2 | coarsening |
| resolution_N12 | 12 | 11 | 1.05 | 0 | 5.758 | 0.6017 | 12.75 | 351 | 6.269 | 1.002 | 22 → 2 | coarsening |
| resolution_N16 | 16 | 11 | 1.05 | 0 | 5.758 | 0.6017 | 9.75 | 84 | 6.269 | 1.002 | 57 → 12 | coarsening |
| seed_12 | 12 | 12 | 1.05 | 0 | 5.758 | 0.6017 | 9.50 | 84 | 6.162 | 1.020 | 26 → 28 | coarsening |
| seed_13 | 12 | 13 | 1.05 | 0 | 5.758 | 0.6017 | 12.50 | 185 | 6.269 | 1.002 | 23 → 5 | coarsening |
| quench_start_1p10 | 12 | 11 | 1.10 | 0 | 8.258 | 0.4554 | 13.75 | 349 | 6.269 | 1.002 | 26 → 2 | coarsening |
| quench_velocity_-0p1 | 12 | 11 | 1.05 | −0.1 | 0.514 | 0.1097 | 5.00 | 699 | 6.269 | 1.002 | 2 → 2 | frozen_superhorizon |

Energy quality: max RHS energy-balance residual ≤ 9.0e-17 on every run;
continuity residual recorded per run. All ICs carry their `regeneration_key`
(seed|n|L|φ_i|φ̇_i); regenerating from the key reproduces the four arrays
bit-for-bit (tested for 3 seeds).

### Findings

- **The quench knobs work and are recorded.** τ_Q spans 0.110–0.602 with
  crossings at τ_c = 0.51 / 5.76 / 8.26; the velocity knob also pulls
  formation earlier (τ_form 5.00 vs 12.75).
- **The background-driven quench is resolution-independent:** τ_Q identical
  across N = 8/12/16 (relative spread ~1e-15) — the protocol does not
  contaminate the ladder.
- **Resolution dependence (fixed volume):** τ_form spread 26 % (9.75–12.75);
  initial domain count grows with N (16/22/57 — cells quantize domains);
  by τ = 20 the N = 16 run still holds 12 domains vs 2 at N = 8/12, i.e.
  coarsening is *less complete* at higher resolution inside the window.
  The variance jump is grid-dependent by construction (vacuum variance is a
  UV lattice sum), which is why jumps are compared within a grid, not across.
- **Seed spread (N = 12):** τ_Q seed-independent (background property);
  τ_form spread 28 % (9.50–12.75); ξ spread 1.7 %; domain counts vary
  (16→…, 26→28, 23→5).
- **KZ scaling of ξ(τ_Q): examined — and box-saturated at this volume.**
  ξ/μ = 6.269 ≈ 0.784·L in 6/7 runs with `k_peak` pinned to the fundamental
  shell (m = 1, k = 1.002 μ): within the fitting window the correlation
  length has already reached the box scale, so it *cannot* respond to τ_Q
  (the one run off the pin, seed_12, differs by 1.7 %). The τ_Q ladder
  itself is healthy (0.110–0.602); what is missing is dynamic range in L.
  **Consequence for the plan:** the ξ ∝ τ_Q scaling law needs a larger box
  and/or a pre-saturation measurement window — a Stage-2 volume decision,
  not a rig defect. No scaling law is claimed here.
- The `ptum_network_diagnostics` correlation-length ratio is `null` in these
  runs because its fit window starts at 30 % of the history (τ ≈ 6), before
  formation (τ ≈ 9.5–13.75), where `k_mean` is undefined — which is exactly
  why Stage 1 adds its own post-formation `post_formation_scale_report`.

## Stage-1 acceptance checklist

- [x] ICs reproducible for three seeds (bitwise, `test_initial_conditions_reproduce_bitwise_for_three_seeds`)
- [x] three resolutions represent the same physical volume (`test_three_resolutions_share_one_physical_volume`)
- [x] quench protocol and τ_Q explicitly recorded (per-run `quench` + `solver` blocks; `test_quench_rate_report_measures_a_synthetic_crossing`)
- [x] physical normalization of the initial spectrum verified (`test_initial_spectrum_matches_the_physical_target`, `test_shared_shell_targets_are_identical_across_resolutions`)
- [x] 3D network formation observed after the KZ transition (7/7 runs, jumps 84–699, coarsening regime; `test_stage1_smoke_run_records_everything`)
- [x] energy, field and network diagnostics recorded as raw outputs (7 NPZ + 7 per-run summary JSON + `stage1_pilot_summary.json`, SHA256-manifested)
- [x] resolution dependence and seed spread reported (this report + `reports` blocks of the summary JSON)
- [x] zero bias everywhere (`policy.bias_over_mu3 = 0.0`, tested)
- [ ] KZ ξ(τ_Q) scaling law — **not established**: examined, box-saturated at L = 8/μ (documented above; deferred with reasoning to Stage 2)

## Reproduction

```bash
python -m pytest tests/test_ptum_gate5_kz_stage1.py        # 7 tests, ~2 s
python ptum_gate5_kz_stage1.py --output-dir reports/kz_stage1   # full pilot, ~25 s
python ptum_gate5_kz_stage1.py --quick                       # single N=8 run
```

Rerunning with the same `regeneration_key` reproduces each initial condition
bit-for-bit; the pilot JSON records seed, full parameters, solver settings
(rtol/atol/max_rhs/output grid), quench report, spectrum report and policy
flags for every run.
