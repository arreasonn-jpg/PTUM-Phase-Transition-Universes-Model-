# PTUM Research Status — Final Summary

**Updated**: 2026-12-18 · branch `arena/1663d800-ptum-phase-transition-universe` (HEAD = merge of PR #35, `55668f0`)
**Status**: **10/10 NOT met** — 2 gates MET, 4 PARTIAL, 4 NOT MET (17 Dec 2026 re-review; PR #35 CI SUCCESS with 8 jobs passed and 4 conditional jobs skipped)

This file was stale from 2026-11-30 (a 44-page "10/11 referee tasks" session record) and has been refreshed to be the current research-status index. It does **not** supersede the canonical documents:

- `PTUM_10_OF_10_ACCEPTANCE.md` — the acceptance gate matrix and dated evidence record;
- `PTUM_CLAIM_BOUNDARY.md` — claim boundaries, prohibited phrasings, evidence-level terminology;
- `PTUM_PHYSICS_DECISIONS_2026-12-10.md` — decisions D1–D3 (real ψ, declared Z2 breaking, proxy fluid).

---

## 1. Acceptance matrix (17 Dec 2026 re-review of PR #35)

| Gate | Status | Basis / primary blocker |
|---|---|---|
| 1. Covariant action | **MET** | Classical tree-level EFT: action, representations, anomaly sums, Witten condition. Quantum UV completion is outside this gate. |
| 2. Inflation → waterfall | **PARTIAL** | Pre-threshold backreaction audit (`ptum_gate2_prethreshold_audit.py`: min ω²/μ² = 356.83, Wronskian 7.31e-8, ρ_ren/ρ_φ = 2.78e-11) — but only on the finite band k/μ ∈ [20, 200]; no Hadamard continuum, no metric perturbations. |
| 3. Hilbert tensors / conservation | **PARTIAL** | Five-sector current cancellation 4.62e-18, negative control 2.93e-4, convergence order 1.69 — but SM fields are not evolved in the solver. |
| 4. Homogeneous background | **MET** | 100/100 + 500/500 + 400-comparison studies; median observed order 0.9906. Scoped to the homogeneous two-field post-threshold domain. |
| 5. Waterfall & defect network | **NOT MET** | Three blockers: `network_coarsens` **FAIL** (frozen topology), `wall_annihilation_under_bias` **NOT_VALIDATED** (lowest tested bias ~0.25 μ³ vs cosmological ~1.57e-8 μ³, ~1.6e7 gap), `conditional_analytic_disappearance_before_bbn` **CONDITIONAL**. 2D C_wall = 1.900 ± 0.070 is 2D, not 3D. |
| 6. Resonance & relic | **NOT MET** | Hartree vs 3D classical lattice at q = −10: f_χ 0.6656 vs 0.1441 (~4.6× Hartree overestimate). No momentum-integrated PTUM relic chain. |
| 7. Proxy fluid | **NOT MET** | Minimum-subtracted no-go: w_exc ≈ −0.261 (V₀=10⁶⁰), −0.067/−0.206 (V₀=10⁶⁴), Q ≈ 0.494–0.499 — no +1/3 radiation-like behaviour in the broken phase. |
| 8. Reheating & entropy | **PARTIAL** | Variable g*(T), comoving entropy conservation ΔS/S ≈ 5.99e-7 while g\*s varies ~20.47×; microphysics (Γ_ψ from operators, real EOS) missing. |
| 9. Observational reproducibility | **NOT MET** | CLASS v3.2.0 clean-tree build + patch, ΔN_fluid = 0 → TT/EE/P(k) diff 0.000e+00; evidence inventory still 5/9 (no Cobaya YAML, likelihood versions, chains, independent posterior rerun). |
| 10. Software & manuscript reproducibility | **PARTIAL** | 46/46 test files, 501 passed / 3 skipped; 159/159 labels, 85/85 refs, 54/54 citations, 11/11 figures; LaTeX build passes in CI. Remaining: 4 conditional CI jobs, archive/hash-manifest closure, clean-room reproduction. |

New code being added does not, by itself, close a gate.

## 2. What PR #35 added (merged at `55668f0`)

New/updated audits: Gate 2 pre-threshold backreaction, Gate 3 five-sector conservation, Gate 5 network topology (3D sign-mask Hamming, periodic components, Euler characteristic, structure factor), renormalization scheme (normal-ordering, δλ/λ = −1.7351 at 32³), wall dynamics (1D kink thin-wall ratio 1.00166, 2D KZ + bias annihilation, 3D minimal-surface annihilation, Peierls–Nabarro pinning), Gate 6 expanding-FRW Hartree + 3D lattice comparison, Gate 7 proxy-fluid tools + no-go audit, Gate 8 thermal history, Gate 9 CLASS build records + MCMC convergence tooling.

**CI on PR #35: 8 jobs passed, 4 skipped — the skips are by design, not failures:**

| Skipped job | Why it skips (`.github/workflows/ptum-scientific-tests.yml`) |
|---|---|
| `full-waterfall-scan` | opt-in only: `workflow_dispatch`, a `ptum/full-scan-*` branch, or a `[FULL-SCAN]`-tagged PR |
| `scan-convergence` | same opt-in conditions |
| `scan-full-grid-convergence` | same opt-in conditions |
| `class-cobaya-archive-audit` | runs only when `PTUM.zip` is tracked (`detect-bundled-archive` → `archive_present == 'true'`); an absent archive is recorded as **skipped, never as passed** |

## 3. 2026-12-18 consistency sync (this update)

**One canonical convention.** `H_ann = ΔV/σ` (local pressure/tension balance) is now the single definition in every code path. `ptum_explicit_breaking.bbn_condition` previously used `H_ann = ΔV/(C_wall·σ)`, which agreed with `ptum_domain_wall_bias` only at the benchmark `C_wall = 1.0`; the divergence was exactly `1/C_wall` and is now recorded (not used) by `ptum_gate5_consistency_audit`. `C_wall` continues where it belongs: in the wall *density* `H_dom = C_wall·σ/(3M_Pl²)` and in `ΔV_min = σ·max(H_BBN, H_dom)`.

**One VEV, one ΔV, one σ per row.** New `ptum_gate5_consistency_audit.py` (+ `tests/test_ptum_gate5_consistency_audit.py`) recomputes the pair that the review flagged, each row self-consistent:

| Reference row | v [GeV] | H_ann [GeV] | H_dom [GeV] | required tilt [GeV³] |
|---|---|---|---|---|
| analytic broken phase `m_ψ/√λ` | 3.1623e13 | **295.2** | **530.035** | 7.90e28 |
| measured 16³ (recorded σ = 9.396e39) | 3.1587e13 | 295.8 | **528.2** | **7.856e28** |

The quoted `295.2` and `528.2` were different quantities at different VEV references — not a contradiction, but comparisons must stay inside one row. Within either row `H_ann < H_dom`, so the **domination bound controls**: the declared tilt `ε = 4.4e28 GeV³` (1.57e-8 μ³) beats BBN by 58.5 e-folds but sits **below** the `C_wall = 1.0` domination bound `J_min = 7.856e28 GeV³` (2.8e-8 μ³). The hierarchy to preserve: **annihilation before BBN is necessary; annihilation before domination is stronger and is the binding condition** — the domination problem persists at the declared bias.

Three call paths (`ptum_domain_wall_bias`, `ptum_explicit_breaking`, `ptum_wall_network`) agree to 1e-9 at any `C_wall` (0.72, 1.0, 2.0) — this proves **software and accounting consistency only**: all three encode the same analytic ansatz, so it is not independent physical validation. Two caveats travel with every `H_ann` number: it is a **reference estimate** `H_ann = ΔV/σ` taken at the assumed characteristic curvature `R = ξ/H` with `ξ = 1` (general form `H_ann ~ ξ·ΔV/σ`; `ξ` is the network curvature parameter, **not** `C_wall`, and remains unmeasured until the 3D experiment), and the conversion behind the bounds is the small-bias `ΔV = 2 ε_ψ v`, so `ΔV_min` [GeV⁴] ≠ `ε_ψ,min` [GeV³] (`7.856e28 = ΔV_min/(2v)`, with `ΔV_min = 4.963e42`). The ε→ΔV conversion was audited across all twelve call paths before the 3D programme: `reports/PTUM_EPSILON_TO_DELTA_V_CONVERSION_CHECK_2026-12-18.md` (uniform, no code change required).

**Documentation sync.** This file refreshed; the Gate 10 rationale in `PTUM_10_OF_10_ACCEPTANCE.md` no longer claims `pdflatex` is unavailable (the CI `latex-build` job passed on PR #35 — the real remaining Gate 10 blockers are the four conditional jobs, the untracked archive, and clean-room reproduction); evidence-level terminology recorded in `PTUM_CLAIM_BOUNDARY.md`. Metric signature: `main.tex` and all acceptance documents use **(−+++)**; the old `(+---)` convention is not current and must not be reintroduced.

## 4. Evidence levels — must stay distinct in every document

| Evidence A | must not be conflated with | Evidence B |
|---|---|---|
| 2D `C_wall = 1.900 ± 0.070` | ↔ | 3D cosmological-network `C_wall` (unmeasured; `1.0` is a conservative benchmark) |
| controlled 3D minimal-surface annihilation (bias ≳ 0.25 μ³) | ↔ | spontaneous Kibble–Zurek network annihilation at cosmological bias (~1.57e-8 μ³) |
| Hartree relic estimate (e.g. f_χ = 0.6656 at q = −10) | ↔ | full PTUM relic abundance (not computed) |
| normal-ordering / tadpole cancellation (PROVISIONAL_PASS) | ↔ | full interacting time-dependent renormalization |

Related but distinct pairs that also require labels: 1D planar-kink thin-wall validation ↔ 3D network dynamics; CLASS technical build validation ↔ independent posterior reproduction; conditional analytic BBN disappearance ↔ simulated network disappearance.

## 5. Historical record — 2026-11-30 manuscript revision (preserved)

The previous content of this file recorded the referee-report session: **10/11 tasks complete** (task 11, Figure 7, withdrawn pending regeneration), P0 4/4, P1 5/5, P2 1/2. The critical numerical finding stands: **the tachyonic-to-quartic transition is not achieved with the benchmark parameters** (V₀ = 10⁶⁴ GeV⁴ is overdamped, 3H/2μ ≈ 25; the quartic regime needs V₀ ≲ 10⁵⁸ GeV⁴ or continued energy input). PDF was verified at 40–44 pages through 2026-11-30; the LaTeX build now runs in CI (see Gate 10). Details live in `TASK1_FINAL_FINDINGS.md`, `PTUM_CLAIM_BOUNDARY.md`, and the dated sections of `PTUM_10_OF_10_ACCEPTANCE.md`.

## 6. Current priorities (from the 17 Dec 2026 re-review)

1. **Gate 5 — the real 3D network** (design: `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md`): KZ initial networks → volume/resolution convergence → bias scan (zero / cosmological / intermediate / high, high-bias results reported separately) → measure `A/V`, `L_corr`, `k_peak`, domains, Euler characteristic, and the run's own `H_ann`/`H_dom`, measured 3D `C_wall`, and measured `ξ`. Keep two-loop renormalization as a separate evidence item. *(Done this session: `H_ann`/`H_dom` single-convention audit, single-VEV recomputation, ε→ΔV conversion check.)*
2. **Gate 7** — keep the minimum-subtracted no-go; map where quartic behaviour is possible; measure w, c_s², σ from one physical solution.
3. **Gate 6** — systematic Hartree-vs-3D-lattice map over parameter space; momentum-integrated FRW production at PTUM parameters; connect thermalization + entropy dilution.
4. **Gates 2/3** — widen the finite band toward the full spectrum; evolve SM sectors in the same solver; quantum backreaction and conservation in one system.
5. **Gates 8/9** — derive Γ_ψ from operators; archive Cobaya configs, likelihoods, chains; independent posterior reproduction.
6. **Gate 10** — run-or-document the four conditional CI jobs; hash-manifest for raw NPZ/MCMC archives; clean-room reproduction.
