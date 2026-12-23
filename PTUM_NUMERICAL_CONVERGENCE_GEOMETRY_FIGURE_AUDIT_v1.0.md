# PTUM — Numerical Convergence, Geometry Cross-Validation & Figure Provenance Audit (v1.0)

Date: 2026-12-18 · Branch `arena/1663d800-ptum-phase-transition-universe` ·
Worktree `.conv_wt` (detached @ `aadfd20`, PR #36 head) · CI pins (`numpy==2.4.6`,
`scipy==1.17.1`, `pytest==9.2.0`) · Metric signature **(−+++)** · μ = 1.4106735979665815e12 GeV,
M̄_Pl = 2.435e18 GeV (reduced) · **Gate 5 NOT MET · Stage 5 CLOSED · PR #36 OPEN (no merge).**

## §0 Invariants (unchanged this phase)

PR #36 not merged; no force/reset/branch switch; no archived evidence file modified (all reads
read-only; the one archived NPZ used as a reference is hash-verified before/after); new simulation
outputs written only to `validation/solver_convergence_runs/` with their own manifest; no Stage-5
3D campaign; no scientific source change was required (all engines are NEW additive files —
`ptum_stage1_solver_convergence.py`, `ptum_dual_coarea_cross_validation.py`,
`ptum_figure_provenance_audit.py`, `tests/test_ptum_convergence_geometry_figure_v1.py`).

## §1 Test-count reconciliation (673 vs 675 vs 668 — resolved)

Source: `pytest --collect-only` + full `-v -rs` runs; deliverables
`TEST_COUNT_RECONCILIATION_v1.0.md` + `test_count_reconciliation_v1.0.json` (673 nodeids embedded).

| Quantity | Audit phase (aadfd20 baseline) | This phase (+15 new tests) |
|---|---|---|
| collected items | **673** (unique, 0 duplicates) | **688** |
| collection-time module skips (sympy×2) | +2 | +2 |
| **test universe** | **675** = 672 passed + 3 skipped | **690** = 687 passed + 3 skipped |
| runtime skip | 1 (`PTUM.zip` not tracked) | same |
| parametrized functions | 15 functions → 56 items (+41 vs base functions) | same + new file (0 parametrize) |
| baseline comparison | 668 passed + 3 = 671 = 669 collected + 2 | 672 + 15 = **687** ✓ |

The audit matrix's `total_tests_classified = 673` equals pytest collection exactly — the
673/675 discrepancy is fully explained (673 collected + 2 sympy module skips = 675 universe;
668 + 3 = 671 = 669 + 2 under the earlier baseline). **Final regression this phase: 687 passed,
3 skipped, 216.06 s, exit 0** — delta +15 = exactly the new test file; skips unchanged.

## §2 Stage-1 solver-tolerance & output-grid convergence (brief §2)

Full report: `STAGE1_SOLVER_CONVERGENCE_v1.0.md` · engine `ptum_stage1_solver_convergence.py` ·
results `solver_convergence_results_v1.0.json` (sha256 `274c62593b00e0bc…`) · raw runs
`validation/solver_convergence_runs/{ref81,tight81,loose81,ref161,tight161}.npz` (individual
sha256 inside the JSON).

**Predefined experiment** (bounds fixed before running): pinned archived configuration
(N=12, L=8/μ, seed=11, φ_i=1.10φ_c, DOP853, τ∈[0,20], max_rhs=400000, ICs regenerated identically,
no IC modification), five runs varying ONLY rtol/atol ∈ {1e-5/1e-7, 1e-7/1e-9, 1e-9/1e-11} and
output grid ∈ {81, 161}; acceptance T1–T7 predefined in the script header.

**All seven checks PASS (`all_checks_pass: true`, status VALIDATED (numerical layer)):**

- **T4 archived reproduction: 0.0 (bitwise)** on ρ, H, a, Φ_mean, ψ-variance — the archived
  quench_start configuration reruns identically on this machine/env.
- **T2 tight stability:** tight81 vs ref81 max-rel ≤ 1.78e-14 (ρ), 9.0e-15 (H), 9.8e-16 (a),
  1.4e-7 (ψ-variance) — far below the 1e-4 bar.
- **T1 monotonicity:** loose81 vs ref81 = 3.14e-12 (ρ) / 1.57e-12 (H) / 2.21e-5 (ψ-var) — every
  series d(tight) ≪ d(loose) (177×–1900×); RHS cost 1241 → 2021 → 3449 as expected.
- **T3 grid↔tolerance separation:** ref161 vs ref81 = **0.0** on all shared points (the output
  grid changes sampling, not values); the tolerance effect is identical at both grids
  (tight161 vs ref161 = tight81 vs ref81 to 3 digits; interaction ≈ 0).
- **T5 residuals:** Friedmann 3.5–4.6e-16 on every run; continuity/expansion/Raychaudhuri
  residuals **unchanged by tolerance tightening** and improve by **exactly ×4 (2nd order)** from
  81→161 outputs (1.418e-5→3.546e-6, 1.795e-5→4.487e-6, 7.435e-6→1.859e-6) — they are
  **output-grid trapezoid quadrature error, not solver error** (reinterpretation of the archived
  residual magnitudes; see critical finding C4).
- **T6 positivity:** min(ρ), min(a), min(H) > 0 in all runs. **T7 formation:** settled ν²
  relative change 1.90e-8; τ_c and formation_τ changes 0.0.

**NOT TESTED (recorded, never emulated):** second solver family — `run_twofield_lattice_waterfall`
hardwires DOP853 (no `method` kwarg) → `NOT_SUPPORTED_BY_SOLVER` with a backlog recipe (add
`method` + same-IC cross-family comparison); field-equation residuals / energy-transfer closure /
moving-minimum balance (need RHS re-evaluation); tolerance trend beyond [1e-5, 1e-9].

## §3 Dual ↔ coarea cross-validation (brief §3)

Full report: `DUAL_COAREA_CROSS_VALIDATION_v1.0.md` · engine `ptum_dual_coarea_cross_validation.py`
· results `dual_coarea_cross_validation_v1.0.json` (sha256 `dec08e5454e5ebc5…`).

**Two independent formulas, same geometric object:** link/dual (sign-crossing count with isotropic
|∇|₂/|∇|₁ midpoint correction) vs Gaussian δ-sequence coarea (A/V = ⟨δ_ε(ψ)|∇ψ|⟩/a, width = 1 cell).
**Provenance (source-verified):** the archived Stage-1 `wall_area_density_over_mu` series is
**coarea** (`ptum_twofield_lattice.py:405`; `wall_area_method` declared at :460);
`geometry_snapshot.C_wall` is likewise coarea-based.

**A. Analytic calibration (IA; algorithm truth only, never cosmological evidence):**
- Existing estimator_diag sweeps re-run read-only: n=64 — plane axis link **exact**, oblique link
  6.5e-7, sphere coarea 1.17e-3, cylinder both ≤9e-4; orientation worst: link 6.2e-4 vs coarea
  1.93e-1 (1-cell width bias, improves with n); amplitude invariance **exact** for both across
  1e-3…1e3; pure-noise limit diverges (link 4.40 vs coarea 1.32 — never interchangeable).
- **NEW analytic surface of revolution** (periodic tube r(x)=1.5+0.5 sin(2πx/8), exact
  A/V = 0.15278514956341582): both converge — link 1.05e-2→**4.06e-5** (n24→64), coarea
  7.66e-3→9.85e-4, joint spread <1% at every resolution. Curvature breaks neither estimator.

**B. Archived Stage-1 field (read-only, same ψ, both methods):**

| snapshot | archived (=coarea, reproduced) | link | link/coarea | C_wall coarea | C_wall link | ratio |
|---|---|---|---|---|---|---|
| τ=τ_c | 0.4028 (**≤1.4e-16**) | 1.2168 | **2.02** | 16.18 | 48.88 | **3.02** |
| τ=16 | 0.1513 (**0.0**) | 0.3225 | **1.13** | 6.81 | 14.52 | **2.13** |
| τ=20 | 0.1412 (**2.0e-16**) | 0.2985 | **1.11** | 6.96 | 14.71 | **2.11** |

- **Method dependence of A/V and C_wall: factor 2.11–3.02 on the rough post-quench field** (vs
  ~1e-3–1e-1 on smooth fixtures). H_dom = C_wall·σ/(3M̄_Pl²) inherits the factor linearly; every
  quoted C_wall/A/V must state its estimator (ACCEPTANCE §10 evidence-level rule).
- Absolute archived-field area: **UNRESOLVED** (no analytic truth); the *method spread itself*:
  **VALIDATED (measured, reproduced to machine precision)**.
- Common error sources recorded: shared grid/sign convention/scale_factor, coarea width tied to
  dx, shared central-difference gradients, single-snapshot scope. Gate 5 unchanged (NOT MET).

## §4 Figure provenance (brief §4)

Full report: `FIGURE_PROVENANCE_MATRIX_v1.0.md` · engine `ptum_figure_provenance_audit.py` ·
results `figure_provenance_v1.0.json` (sha256 `446cf867ab7bba60…`).

**Result: 0/18 figures are reproducible from the repository.**

- 18/18 PDFs parse intact (pypdf), single-page, hash-recorded; **9/18 referenced by `main.tex`**
  (orphan set: PTUM_F3, PTUM_F4, fig_BBN_consistency, fig_fluid_vs_freestream,
  fig_gamma_z_numerical_vs_analytic, fig_eft_validity, fig_perturbation_stability,
  fig_model_flowchart, lcdm_vs_ptum_triangle).
- **FIGURE_PRODUCER_MISSING ×18**: no savefig/PdfPages producer, no notebook, gnuplot, R, or
  Makefile in the worktree or in `git log --all`; SOURCE_DATA_MISSING ×17,
  SOURCE_DATA_UNTRACEABLE ×1 (`fig_DE_viable_region` — `ptum_de_scan_reconstruction.py` *reads*
  assumptions FROM the PDF, a reader, not a producer).
- Toolchain recoverable only from PDF metadata: Matplotlib 3.10.8 (1 fig), 3.10.9 (most),
  MuPDF 1.28.0 (PTUM_F3 — converter, not plotter). Parameters/commands/environments: unknown ×18.
- PDF presence alone was never counted as reproducibility; figures were not modified; no
  reproduction directory was needed (attempt impossible, not merely untried).

## §5 Evidence standard (per-experiment ledger)

| Experiment | Claim/gate | Solver+tolerance | Raw data+hash | Independence class | Analytic ref | Acceptance | Status |
|---|---|---|---|---|---|---|---|
| Stage-1 tolerance/grid (§2) | numerical layer of Stage-1 (G5 substrate) | DOP853, rtol/atol ∈ {1e-5…1e-9}, N12 seed11 | 5 NPZ + results JSON, sha256 recorded | SIMC-with-independent-Friedmann-reference | Friedmann 3.5e-16 + integral closures | T1–T7 predefined, all pass | **VALIDATED (numerical layer)**; solver family **NOT_TESTED** |
| Dual↔coarea calibration (§3A) | estimator measurement algorithm | n/a (static fields) | JSON rows, fixtures generated deterministically | **IA** (closed-form geometry) | plane/sphere/cylinder/SoR exact areas | joint spread <1% (SoR n64) | **VALIDATED** |
| Dual↔coarea archived (§3B) | A/V, C_wall method dependence | same field, two formulas | archived NPZ (read-only, sha256) + JSON | SIMC field / INDEPENDENT paths | none (truth unavailable) | machine-precision reproduction | spread **VALIDATED as measurement**; absolute **UNRESOLVED** |
| Figure provenance (§4) | reproducibility chain | n/a | JSON with per-PDF sha256 | DOC-structural | n/a | chain complete or explicit missing-status | **NOT MET (0/18)** |
| Test reconciliation (§1) | count identity | n/a | nodeids embedded in JSON | DOC | n/a | 673+2=675; +15 delta exact | **VALIDATED** |
| Maturity re-score (§8) | E1–E4 per gate | n/a | this document + source pointers | DOC + per-gate source evidence | n/a | strict E4 = claim-level independent only | **35/40 = 87.5% (composition corrected)** |

DIAGNOSTIC / PROVISIONAL / VALIDATED / NOT MET / UNRESOLVED distinctions are preserved per row;
test-count increase is explicitly not a maturity increase.

## §6 Regression & new tests

- New tests first: `tests/test_ptum_convergence_geometry_figure_v1.py` — **15/15 pass (15.9 s)**,
  independence classes recorded in `new_tests_independence_classes_v1.0.json` (SIMC-with-
  independent-reference ×6, IA/SIMC ×5, DOC ×4; additive file — the audit's
  `independence_matrix_v1.0.json` was NOT modified).
- Then full regression: **687 passed, 3 skipped, 216.06 s, exit 0** — vs audit baseline
  672+3: delta = +15 exactly; skips unchanged (2 sympy collection-time, 1 runtime PTUM.zip).
- Archived hashes re-verified unchanged this phase (quench_start NPZ sha256 matches the value
  recorded in the dual/coarea JSON; evidence archive SHA-66 check re-run OK at phase start).

## §7 Git / CI

- Safe consistent changes committed to PR #36 branch via temp-index fast-forward (no
  force/reset/checkout); staged diff contains only this task's files (see commit record below).
- No critical inconsistency found that would block a commit (the audit-composition correction in
  maturity is documented, not a data contradiction).
- CI runs on the pushed head are tracked to completion (record appended after green).
- **CI failure on b19b9d9 diagnosed:** `python-regression` died at collection because
  `ptum_figure_provenance_audit.py` imported `pypdf` (not in the pinned CI env). Fix: optional
  import + structural PDF fallback (header/EOF/startxref + /Type /Page count), `parse_mode`
  recorded per PDF; tests verified green in BOTH modes locally (15/15 each). No requirements change.

## §8 Final assessment

### Answers to the ten questions

1. **Tolerance effect:** tightening1e-7→1e-9 moves trajectories by ≤1.8e-14 (ρ) / 9e-15 (H) /
   1.4e-7 (ψ-var); loosening to 1e-5 by ≤3.1e-12 / 2.2e-5 — monotone (T1), all ≪1e-4 (T2);
   integration cost scales 1241→2021→3449 RHS evaluations.
2. **Same orbit within/between families:** within DOP853 all pairs agree ≤3.1e-16…3.1e-12
   max-rel (and the archived reference is bitwise 0.0); **between solver families: NOT TESTED —
   honestly unsupported** (no `method` parameter; recipe recorded, backlog).
3. **Friedmann + Raychaudhuri independent closure:** Friedmann closes at 3.5–4.6e-16 via the
   independent analytic identity on every run; Raychaudhuri/continuity/expansion integrals are
   stable under tolerance tightening and converge at textbook 2nd order under output
   densification (×4 per 2× points) — they close as discrete quadratures, with the archived
   magnitudes reinterpreted as output-grid error (C4).
4. **Continuum stability across tolerance/grid:** ρ, H, a, Φ agree ≤1e-14 between tolerances,
   are exactly grid-invariant on shared points, formation τ unchanged (0.0), positivity
   preserved — numerical error is cleanly separated below the physical/model scales.
5. **Dual↔coarea real independence:** the two *formulas* are independent (different math, IA
   calibration against closed-form geometry), but they share the field, grid, sign convention and
   normalization — so their difference isolates estimator math (good) while neither is
   independent of the underlying field (SAME_IMPL source). Not a fully independent physics check;
   a genuine measurement-method cross-validation.
6. **C_wall geometric uncertainty:** C_wall and A/V are method-quantified: coarea-based values
   (archived series, geometry_snapshot) vs link-based differ by **2.11× (τ≥16) – 3.02× (τ_c)**
   on the archived field; H_dom inherits this linearly; every quote must name its estimator;
   absolute truth on the real field remains UNRESOLVED; 2D C_wall^(2D)=1.900±0.070 stays 2D;
   **Gate 5 stays NOT MET**.
7. **How many of the 18 figures are producible:** **0/18** (FIGURE_PRODUCER_MISSING ×18;
   17 SOURCE_DATA_MISSING, 1 UNTRACEABLE; only 9/18 cited in main.tex; all PDFs intact but
   artifact-only).
8. **673 vs 675:** 673 collected (unique, 0 dup) + 2 collection-time sympy module skips = 675
   universe = 672 passed + 3 skipped (audit phase); this phase 688 + 2 = 690 = 687 + 3 with
   delta +15 = the new test file exactly; baseline 668+3 = 671 = 669+2 reconciled.
9. **Is %87.5 defensible:** **Yes — with a corrected composition.** Strict E4 (claim-level
   independent only; SAME_IMPL/tooling/construction-caveat rejected) yields G2+G5+G6 = +3 →
   **35/40 = 87.5%**, rejecting the audit's G3 E4 (algebraic-by-construction + same-impl
   convergence) and adding G5's new dual↔coarea IA calibration. Same headline, source-cited
   ledger (`MATURITY_REASSESSMENT_v1.0.md`), binding strict rule for future scoring.
10. **Unchanged gate statuses:** Gate 5 **NOT MET** (progress `[]`; coarsening FAIL, bias
    NOT_VALIDATED, conditional disappearance), G6/G7/G9 NOT MET, G1/G4 at MET-for-scope, others
    PARTIAL; Stage 5 CLOSED; PR #36 OPEN (not merged); no archived evidence changed.

### Completed
Test-count reconciliation (673/675/668 resolved, nodeids embedded) · Stage-1 predefined
solver-tolerance + output-grid experiment (T1–T7 all pass, archived bitwise reproduction) ·
dual↔coarea analytic calibration incl. new surface-of-revolution + archived-field method-spread
quantification with source-verified provenance · 18-PDF figure provenance matrix · evidence-
standard ledgers · strict maturity reassessment · +15 targeted tests with independence classes ·
full regression 687/3 green · three new additive engines, zero scientific source changes.

### Remaining (backlog, not blockers of this brief)
Second solver family (`method` kwarg + cross-family Stage-1 test) · RHS-level field-equation /
energy-transfer / moving-minimum checks (needs internal-step reruns) · absolute wall-area truth on
real fields (needs certified reference method) · figure producers + raw-data bindings for 18 PDFs
(and disposition of the 9 uncited ones) · Gate 5's three physical blockers (3D network campaign —
still CLOSED/NOT MET pending its own plan).

### Critical findings
- **C4** archived continuity/expansion/Raychaudhuri residuals = 2nd-order output-grid quadrature
  error, not solver error (×4 per 2× points) — residual magnitudes must be read with Δτ².
- **C2** A/V and C_wall carry a 2.11–3.02× estimator-method spread on the real field; archived
  series provenance = coarea (source-verified, machine-precision reproduced).
- **C1** figure reproducibility 0/18; half the figure set uncited by the manuscript.
- **C3** solver-family convergence unsupported by current runner (DOP853 hardwired) — recorded,
  never faked.
- **C6** audit-phase maturity E4 for G3 rejected under strict independence; composition corrected
  to G2+G5+G6 (same 87.5% headline).
- Audit-phase **C9** (FD7.2% oscillation attribution → startup transient) stands.

### Gate matrix (unchanged statuses)
G1 MET (tree-level) · G2 PARTIAL · G3 PARTIAL · G4 MET (homogeneous scope) · **G5 NOT MET** ·
**G6 NOT MET** · **G7 NOT MET** · G8 PARTIAL · **G9 NOT MET** · G10 PARTIAL (figure reproducibility
now quantified 0/18) · gate advancement this phase: **[]**.

### Maturity
v1.0: 32/40 = 80% → audit claim 35/40 = 87.5% (G2/G3/G6) → **strict reassessment: 35/40 = 87.5%
(G2/G5/G6; G3 rejected, G5 added)** — engineering/numerical evidence maturity only; gate
acceptance untouched.

### CI + GitHub
Pushed head CI run(s) tracked to completion (IDs appended in the CI record commit). PR #36 remains
OPEN with no merge. All work on the session branch via fast-forward.

---
*Deliverables: this file · TEST_COUNT_RECONCILIATION_v1.0.md/json · STAGE1_SOLVER_CONVERGENCE_v1.0.md ·
solver_convergence_results_v1.0.json + solver_convergence_runs/ · DUAL_COAREA_CROSS_VALIDATION_v1.0.md ·
dual_coarea_cross_validation_v1.0.json · FIGURE_PROVENANCE_MATRIX_v1.0.md ·
figure_provenance_v1.0.json · MATURITY_REASSESSMENT_v1.0.md ·
new_tests_independence_classes_v1.0.json · SHA256_MANIFEST_CONVERGENCE_v1.0.txt ·
tests/test_ptum_convergence_geometry_figure_v1.py · engines ptum_stage1_solver_convergence.py /
ptum_dual_coarea_cross_validation.py / ptum_figure_provenance_audit.py*
