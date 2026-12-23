# PTUM — Maturity (E1–E4) Reassessment under Strict Independence (v1.1)

Date: 2026-12-18 · Worktree `.conv_wt` (PR #36 base `8fffd03`) ·
Base documents: `PTUM_VALIDATION_GATE_MATRIX_v1.0.json`
(sha256 `c7d1ba357ff4c032c8fc8576d8b56f9a358728f46b31d42cbbe6ef4320aca966`)
+ `MATURITY_REASSESSMENT_v1.0.md` · Machine-readable companion:
`MATURITY_REASSESSMENT_v1.1.json`.

## What changed from v1.0 (this document's reason to exist)

v1.0 granted G6's +1 E4 on the basis of **dilution linearity + k-grid
convergence** (`tests/test_ptum_resonance_relic.py::test_expanding_resonance_
grid_convergence_and_relic_budget`, line 74). This phase's §2 re-audit
adjudicates that basis **RED — SAME_IMPL** and substitutes genuinely
independent evidence. Headline score is unchanged at **35/40 = 87.5%**, but
the G6 E4 basis is corrected; the old basis stays on record as rejected.

## Framework (source: gate matrix `maturity.formula`)

Per gate one point each (max 4): **E1** tests exist and pass · **E2**
evidence archived + hashed · **E3** reproduced locally with a source record ·
**E4** an *independent* check is present. Score = points / (10×4) × 100.

## Strict rules (binding, carried from v1.0)

1. E4 counts only claim-level independent checks (IA / independent-implementation
   class). SAME_IMPL reruns, tooling/import-graph checks, structural audits,
   and algebraic-by-construction identities — even with negative controls —
   are not E4.
2. Test-count increase never raises maturity by itself.
3. Gate acceptance statuses are not touched (G5/G6/G7/G9 stay NOT MET;
   gate advancement `[]`).
4. E3 stands on the latest sourced local reproduction record.

## G6 E4 re-adjudication (core of v1.1)

### RED (old basis, SAME_IMPL) — recorded, not counted

| Evidence | nodeid | Why RED |
|---|---|---|
| dilution linearity + k-grid convergence | `tests/test_ptum_resonance_relic.py::test_expanding_resonance_grid_convergence_and_relic_budget` (line 74; dilution at 74–77, k-grid at 79–84) | Both controls are exercised **through the producer itself** (`run_backreacting_resonance` in `ptum_resonance_relic.py`, imports: math/typing/numpy/scipy only). A convergence/behavior sweep of the same implementation against itself has no external reference; passing it demonstrates numerical hygiene, not independence. |

### SUBSTITUTE (accepted) — full E4 fields

**Evidence A — `tests/test_ptum_consistency.py::test_finite_band_momentum_convergence_matches_minkowski_squeezed_state_reference` (line 5697)**

- **Controlled quantity:** finite-band momentum-grid convergence of the
  band-audit energy/momentum integrals: per-family `finest_relative_errors`
  < 2e-7, finest Wronskian error < 1e-12, vacuum subtraction removes the
  vacuum piece while preserving the particle spectrum, IR and UV band
  extensions compared, all rows `finite_band_only`, no renormalized-stress
  claim; scope asserts `free_field_control_only = True`,
  `physical_PTUM_prediction = False`.
- **Independence degree:** INDEPENDENT_ANALYTIC. Reference is the closed-form
  Minkowski squeezed-state family (`_squeezed_minkowski_modes`:
  ω=√(k²+m²), Bogoliubov β²=0.25²·e^(−2k/0.8)) plus an adaptive
  quadrature reference (`_adaptive_reference`, `scipy.integrate.quad`) inside
  the oracle `ptum_adiabatic_band_audit.py` — *not* any PTUM resonance /
  Hartree / preheating producer output.
- **Common data / formula / intermediate / normalization dependencies:**
  shared: `numpy`, `scipy.quad`, physical constants inside the oracle.
  NOT shared with the G6 producer: `ptum_resonance_relic.py` (and
  `ptum_gate6_preheating_3d.py`) are never imported by the oracle or by this
  test's module (`tests/test_ptum_consistency.py` module-level imports:
  `ptum_full_grid_convergence`, `ptum_scan_convergence`,
  `ptum_task1_simulation`; the oracle is imported locally inside the test).
  No shared normalization with the producer (vacuum subtraction is defined
  by the analytic ½ω reference).
- **Reference source:** analytic squeezed-vacuum Bogoliubov identities
  (ρ bare − ½ω = ωβ²; pressure identity k²β²/3ω; Wronskian = i).
- **Verdict:** **ACCEPT** — claim-level independence for G6's
  momentum-integration + cutoff + vacuum-subtraction chain (the §3 MISSING
  k_min/k_max evidence is about the *producer's* production run, not about
  this E4; see `G6_INPUT_PROVENANCE_v1.0.json`).

**Evidence B — `tests/test_ptum_consistency.py::test_finite_band_minkowski_audit_keeps_the_exact_particle_spectrum` (line 5716)**

- **Controlled quantity:** exact analytic identities of the same oracle at
  3 explicit momenta: Wronskian = 1j (abs 2e-15), ρ bare − ½ω = ωβ²
  (rel 2e-14), pressure = k²β²/3ω (rel 2e-14).
- **Independence degree:** INDEPENDENT_ANALYTIC (closed-form identities,
  no producer data at all).
- **Common dependencies:** `numpy` + oracle formulas only (as above).
- **Reference source:** textbook squeezed-state identities.
- **Verdict:** **ACCEPT** (paired with A; guards the subtraction logic
  itself).

## G2 — E4 AYAKTA (upheld from v1.0)

- **nodeid:** `tests/test_ptum_independent_convergence.py::test_checker_matches_closed_form_radiation_solution` (line 31; docstring:
  "INDEPENDENT_ANALYTIC: exact derivatives of the known solution must close
  the three equations to machine precision") + negative control
  `::test_checker_detects_broken_data_negative_control` (line 41, +100% jump
  must be detected with ≥ half the analytically expected excess).
- **Controlled quantity:** Friedmann / continuity / expansion-law residuals
  of the Stage-1 checker against the *closed-form* radiation solution
  (all < 1e-12), plus demonstrable failure on broken data.
- **Independence degree:** INDEPENDENT_ANALYTIC (analytic truth, not the
  producer's archived numbers); negative control rules out vacuous PASS.
- **Common dependencies:** checker implementation `ptum_independent_
  convergence.py` + numpy; the closed form is external to the Stage-1
  producer chain.
- **Verdict:** **KEEP (4)**.

## G5 — E4 AYAKTA (upheld from v1.0)

- **nodeids:** `tests/test_ptum_convergence_geometry_figure_v1.py::
  TestDualCoareaCrossValidation::test_surface_of_revolution_both_estimators_converge`
  (line 98), `::test_amplitude_scale_invariance` (105),
  `::test_archived_series_is_coarea_and_reproduces` (111),
  `::test_method_dependence_is_quantified_not_assumed` (115),
  `::test_independence_classes_declared` (123).
- **Controlled quantity:** dual↔coarea estimator agreement on closed-form
  geometry (plane/sphere/cylinder/surface-of-revolution), scale invariance,
  archived-series reproduction, declared method dependence.
- **Independence degree:** analytic truth independent (closed-form
  geometry); estimator pair = INDEPENDENT measurement paths (different
  formulas), SAME_IMPL field source (disclosed in
  `validation/dual_coarea_cross_validation_v1.0.json` sha256
  `dec08e5454e5ebc536a05da888873f560651a38f18b08b924e5eefcd83e2459e`,
  keys `independence.analytic_truth` / `estimator_pair` / `archived_field`).
- **Verdict:** **KEEP (4)** — claim-relevant A/V–C_wall measurement chain has
  an independent analytic calibration.

## Per-gate ledger (v1.1)

| Gate | v1.1 pts | E4 decision |
|---|---|---|
| G1 | **4** | at max (unchanged) |
| G2 | **4** | AYAKTA (checker vs closed form + negative control) |
| G3 | **3** | REJECTED (algebraic-by-construction / same-impl; unchanged from v1.0) |
| G4 | **4** | at max (unchanged) |
| G5 | **4** | AYAKTA (dual↔coarea vs closed-form geometry) |
| G6 | **4** | OLD BASIS RED (dilution+k-grid SAME_IMPL) → **SUBSTITUTE ACCEPT** (finite-band momentum oracle ×2, INDEPENDENT_ANALYTIC, free_field_only) |
| G7 | **3** | none (unchanged) |
| G8 | **3** | none (unchanged) |
| G9 | **2.5** | none (unchanged) |
| G10 | **3.5** | none (unchanged; figure reproducibility 0/18 still open) |

## Score

- v1.0 base (matrix): 32.0/40 = 80.0%
- **v1.1 strict: 4+4+3+4+4+4+3+3+2.5+3.5 = 35.0/40 = 87.5%**
  — same headline as v1.0, **corrected G6 basis** (old evidence RED,
  substitute evidence ACCEPT with full E4 fields above).

## What this number does NOT mean

- Engineering/numerical evidence maturity only: **G5, G6, G7, G9 remain
  NOT MET**; gate advancement `[]`; Gate 5 NOT MET; Stage-5 CLOSED;
  PR #36 OPEN.
- G6's production-run provenance gaps (k_min sweep, raw logs,
  thermalization, G6→G8 link) remain MISSING in
  `G6_INPUT_PROVENANCE_v1.0.json` regardless of this score.
- The strict E4 rule stays binding: SAME_IMPL, tooling, and
  construction-caveat checks are evidence, never independence.
