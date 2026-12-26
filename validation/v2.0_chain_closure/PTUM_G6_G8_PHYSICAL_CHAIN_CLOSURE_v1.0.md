# PTUM — G6/G8 PHYSICAL CHAIN CLOSURE & NUMERICAL REMEDIATION v1.0

**Package:** continuation of *G6/G8 Independent Physical Chain Validation v1.0* (PR #36, head `2ee8bcc`).
**Branch under test:** `arena/df1d29e2-ptum-phase-transition-universe`, based on `55668f07e88dc146673e8d9e011117c0bd94ac4b` (`main`).
**Reference commit:** `2ee8bcc10726df1ca7d98490ab3c70c626f434b1` — PR #36 manifest re-verified **16/16** hashes before any work started.
**All new outputs:** `validation/v2.0_chain_closure/` (+ `raw/`). No prior `validation/` tree, report, or hash was modified.

---

## 0. Executive verdict

**EN.** Operationally the package is complete: eight sections executed, three numerical
defects repaired, one v1.0 over-claim withdrawn, one negative result registered as
required work. Physically the chain is **not** closed, and no integrated PTUM relic or
thermal prediction is claimed. **Gate 6 = NOT MET. Gate 8 = PARTIAL. Gate 5 = NOT MET.
Stage-5 = CLOSED. Maturity = 87.5 % (35/40, unchanged). PR #36 = OPEN, not merged.**

**TR.** Görev operasyonel olarak tamamlanmış, sayısal doğrulama bakımından güçlü; fakat
G6 ve G8'in fiziksel kabulü henüz tamamlanmış değil. Bu paket üç sayısal kusuru onardı
ve bir v1.0 iddiasını geri çekti; hiçbiri kapı statüsünü değiştirmeye yetmedi, çünkü iki
kapı da *fiziksel* nedenlerle açık: üretim tahmincisinde UV yakınsamış bir sayı yok ve
`Γ_χ` PTUM eyleminden türetilmemiş.

> **Governing principle.** A numerically closing equation is not the same as a
> physically correctly derived equation. Every status below is assigned against that
> line, not against residual size.

| Question | Answer |
|---|---|
| Is the G6 production number UV-converged? | **No.** A converged value does not exist for the current estimator (DIAGNOSTIC). |
| Was the BDF tolerance defect real? | **Yes.** 2.4e16 radiation overshoot and a silently lost `H = Γ` event. Fixed opt-in. |
| Is the variable-`g_*` `dS` form correct? | **Yes as an identity** (VALIDATED); the thermodynamic model behind it stays PROVISIONAL. |
| Are the Wilson coefficients derived from PTUM? | **No.** `C`, `Λ`, `v` EXTERNAL; only the tree matching is DERIVED. |
| Does G6→G8 transfer work automatically? | **Yes** for the bookkeeping links; the χ↔SM link is ACCOUNTING_ONLY by necessity. |
| Does the end-to-end chain close? | **No.** S4 FAIL (`Γ_χ`), S3 PARTIAL (energy partition is an assumption). |

---

## 1. Section 1 — safe start

* Working tree clean at `55668f0`; PR #36 fetched read-only as `origin/pr36`.
* Prior package never executed against the new code without a hash check: the first
  action of §3 was to re-hash all 16 rows of `SHA256_MANIFEST_G6_G8_CHAIN_v1.0.txt`
  (16/16 verified, `head_matches_recorded = true`).
* Largest job anywhere in the package: **1280-mode ODE** (`k_max = 64`, `n_k = 1280`).
  No Stage-5 simulation, no campaign, Stage-5 remains CLOSED.
* Environment: `python 3.x` + `scipy 1.17.1`, `numpy 2.4.6` in an isolated venv;
  `PYTHONPATH=.` from the repo root.

---

## 2. Section 2 — G6 UV convergence

**Artifact:** `G6_UV_CONVERGENCE_v1.0.json` · **raw:** `raw/g6_uv_convergence_raw.json`, `raw/g6_uv_convergence_raw.npz` (mode functions, spectral integrals, parameters, solver logs).

* **Research question.** Is the pinned production window `k ∈ [0.05, 2]ω` UV-converged,
  and does the v1.0 `k_max` sweep actually test convergence?
* **Parameters / solver.** `g_dm = 4`, `m_χ/ω = 0.1`, `φ_amp/ω = 1`, `t_end = 16/ω`,
  `coupling_mode_norm = 0.1`, expanding background `M_P/ω = 10`; producer BDF with
  `rtol = 1e-10`, `atol = 1e-12`; 8 ladders, 184 s total.
* **Result — the v1.0 sweep was aliased.** Holding `N_k = 24` fixed while raising `k_max`
  only coarsens `Δk`:

  | `k_max` | `N_k` | `Δk` | `a³n_χ` |
  |---|---|---|---|
  | 1 | 24 | — | 7.1646e-3 |
  | 2 | 24 | — | 1.3835e-2 |
  | 4 | 24 | — | 1.5106e-2 |
  | 8 | 24 | — | 1.4990e-2 |
  | 32 | 24 | — | 1.0422e-2 |

  The non-monotonicity is a grid artefact, not physics.
* **Result — fixed `Δk` ladder.** With `Δk = 0.05`: `k_max` 2 → 1.38440e-2, 4 →
  1.51438e-2, 8 → 1.51418e-2, 64 → 1.52663e-2. Window truncation **9.32 %**; the
  residual beyond `k ≈ 8` grows **+0.80 %** from `k_max = 4` to 64 and shows no sign of
  a plateau.
* **Diagnosis of the tail (INDEPENDENT_ANALYTIC).** The measured tail is a power law of
  index **2.4467** against the analytic mismatch-law prediction **2.4158**, with
  `n_k/(Δω/2ω)²` = 0.23–0.32 — i.e. order-0 adiabatic subtraction leaves a mismatch
  current `n_k ≈ 0.25 (ω'/ω²)²`, giving `∫ k² n_k dk ∝ k` : a **linearly divergent**
  integral. Tolerance independence (1e-8 vs 1e-10: 4e-6 relative) proves this is not a
  solver artefact.
* **Order-2 replacement is insufficient.** Order-2/order-0 ratio: 0.4718 (k=4), 0.9690
  (8), 0.9949 (12), 1.0001 (16), 1.0000 (32) — it removes a fixed fraction, not the
  divergence. A proper Bogoliubov projection is required. **Registered as required work,
  not applied** (it would silently change production numbers).
* **IR side is benign** (VALIDATED): `k_min ∈ [0.001, 0.1]` spread 4.18e-3, now pinned by
  a regression test.
* **Numerical closure.** Wronskian ≤ 5.6e-8 (producer), 5.0e-12 at the finest run;
  continuity residual 1.3e-4.
* **Independence level.** INDEPENDENT_ANALYTIC (mismatch law) + IN (RK4 probe) + SIMC
  (tolerances). RK4-vs-producer: 3.7e-3 at `k_max = 4`, 8.4e-2 at 16 — the probe
  disagrees where the producer's truncated window is under-resolved, i.e. the probe
  confirms rather than repairs the defect.
* **Physical interpretation.** The G6 relic number is a *band-limited* quantity. It may
  be quoted as such with an uncertainty that grows with the cutoff; it may not be quoted
  as `a³n_χ`.
* **Status:** **DIAGNOSTIC** (negative result). Gate 6 unchanged: **NOT MET**.

---

## 3. Section 3 — production evidence and parameter provenance

**Artifact:** `G6_RAW_EVIDENCE_PROVENANCE_v1.0.json` · **raw:** `raw/provenance_wilson_raw.json`.

* **Research question.** Which inputs behind the G6/G8 numbers are recovered, which are
  regenerated, and which are simply missing?
* **Result.** Prior package verified (16/16). **16** artifacts recovered, **4**
  regenerated and labelled `REGENERATED` with new IDs — no regenerated number is
  presented as recovered. Classification: **DERIVED 7, EXTERNAL 2, PROVISIONAL 1,
  MISSING 1**.
* **Gaps that cannot be improved:** the original production raw log/NPZ (MISSING — the
  v1.0 phase never archived it; regenerating it does not recover it), thermalisation
  (MISSING), `ω_res`/`m_χ`/`Γ_χ` (EXTERNAL/MISSING). The `k_min` sweep pin is
  **CLOSED in v2.0** by a regression test.
* **Explicit non-claim (carried forward verbatim in meaning).** The free-field
  finite-band oracle is **not** presented as interactive Hartree validation, and the
  Hartree/lattice ratio 2.362 (same producer family) is **not** independent.
* **Status:** **VALIDATED** as a provenance statement. Gate 6 unchanged.

---

## 4. Section 4 — controlled repair of the BDF tolerance defect

**Artifact:** `G6_BDF_TOLERANCE_REMEDIATION_v1.0.json` · **raw:** `raw/bdf_tolerance_remediation_raw.json`.

* **Research question.** Is the reheating failure a physics effect or a tolerance floor,
  and what is the minimal correct repair?
* **Reproducer written first** (`test_*` + raw rows), then the code change, as required.
* **Configuration.** `ρ_c0 = 1e48 GeV⁴`, `Γ = 1e-22 GeV`, `w_c = 1/3`, `N_max = 45`,
  513 output points; `H_i = 2.371e5 GeV`, `Γ/H_i = 4.218e-28`, required density depth
  `(Γ/H_i)² = 1.779e-55`, `atol/depth = 5.62e42`.
* **Old behaviour (reproduced).** `atol = 1e-12` → `ρ_r,max = 1.2508e-12` (analytic
  `5.272e-29`, i.e. **2.4e16 too high**), run "completes" at `N = 6.869`, and the
  `H = Γ` event is **silently absent**. Tightening (`1e-18`) or loosening (`1e-9`) the
  scalar tolerance does not repair it — the floor simply follows `atol`.
* **Mathematical justification.** The local error target is `rtol|y_i| + atol_i`; a single
  `atol` licenses the solver to discard any component below it. The physically required
  depth is fixed by the event condition itself: `H² = ρ/(3M̄²) = Γ² ⇒ ρ = 3M̄²Γ²`, which
  in units of `ρ_scale` is `(Γ/H_i)² = α`. Setting `atol_density = atol·α` keeps the
  target below the physical depth and leaves the trajectory untouched where
  `rtol|y_i|` dominates. The three cumulative integrals are `O(1)`, so their scales stay
  at 1.
* **Why the old behaviour was wrong.** It replaced a physical `O(α)` radiation floor by
  an `O(atol)` numerical one — a 42-decade error in the variable that sets the
  temperature — and it did so invisibly, because the solver still "succeeded".
* **Old vs new from identical ICs.** `scale_aware`: `ρ_r,max = 5.2639e-29` (**0.148 %**
  from the analytic `5.2726e-29`), `N(H=Γ) = 31.5166` (**1.4e-5** from the independent
  RK4 reference `31.5170`), energy-budget residual `1.0e-15`, densities non-negative,
  entropy monotone, event detected. Variable-`g_*` companion: `t_max` drops from
  `1.516e6` to `3.500e4` GeV (Γ = 1e-22) and from `1.5025e6` to `1.1069e6` GeV
  (Γ = 1e-16).
* **Backward compatibility.** Default path unchanged **bit for bit**; the fix is opt-in
  (`atol_policy='scale_aware'`); a `RuntimeWarning` names the problem when the scalar
  floor is expected to swamp the physical scale. G6's own resonance path is checked and
  is *not* floor-limited (`n_chi` tolerance-independence 4.8e-8; smallest reported mode
  occupation still >2 decades above `atol`).
* **Independence level.** IN — independent fixed-step RK4 on the documented equations;
  the producer BDF is never called to build the reference.
* **Status:** **VALIDATED** (numerical). Explicitly *not* a physics fix: instantaneous
  thermalisation and constant `w_c`, `Γ` are untouched.
* **Residual limitation:** the producer default remains floor-limited (D1).

---

## 5. Section 5 — variable-`g_*` thermodynamics and entropy

**Artifact:** `G8_ENTROPY_THERMODYNAMICS_AUDIT_v1.0.json` · **raw:** `raw/entropy_thermo_raw.json`.

* **Derivation (independent of the producer).** With
  `ρ_r = (π²/30) g_* T⁴`, `s = (2π²/45) g_{*s} T³`, energy conservation
  `d(ρ_r a³) = -p_r d(a³) + a³ Γρ_c dt` and `p_r = ρ_r/3`, the entropy source follows as
  `d(a³s) = a³ (Γρ_c/T) dt`; converting to `N` and `u = S̃^{4/3}` cancels the `1/T`
  singularity exactly, which is what makes the formulation regular at `u = 0`. The
  producer's `du/dN = (4/3)(Γ/H) z_c (ρ_scale/s_ref) (2π²g_{*s}/(45 s_ref))^{1/3}`
  matches the derived form term by term.
* **Constant-`g_*` analytic limit (IN).** Energy and entropy formulations both give
  `t(H=Γ) = 6.6806711558`, rel **1.09e-13**; `N(H=Γ) = 24.609`; `n_at_rd = 24.77225`;
  finite-difference first-law residual `2.47e-8`.
* **Sudden-decay identity.** `T_cont/T_sudden = Ω_r^{1/4}` recovered to residual
  `1.90e-4`.
* **Threshold behaviour.** `g_* ∈ [10.75, 106.75]`, crossover transitive and monotone;
  no derivative discontinuity beyond the (deliberate, CALIBRATED) tanh smoothing.
* **Startup transient.** `T_peak ∝ α_u^{1/4}` with `N* = 0.25`; law/measured = 0.7031
  with `g_{*s}` frozen at 106.75 — an analytic law with a known constant offset, i.e. a
  DIAGNOSTIC, tolerance-sensitive under the legacy scalar policy and gate-excluded.
* **v1.0 claim withdrawn.** The "state-dependent `dS` ratio" is not reproducible from any
  committed convention (conventions a/b give 0.9999–1.003). The v1.0 note is retracted
  rather than reinterpreted.
* **Ledgers separated.** Energy: budget residual ≤ 1e-8, continuity `O(1e-3)`; entropy:
  post-decay drift ≤ 1e-6. The artifact states explicitly that ledger closure is a
  statement about the implemented equations, not about the assumptions behind them.
* **Independence level.** INDEPENDENT_ANALYTIC (closed-form limit, sudden-decay identity)
  + IN (integrator comparison, grid-matched S3/S4).
* **Status:** `dS` form **VALIDATED**; thermodynamic model **PROVISIONAL**; `t_max`
  **DIAGNOSTIC**. Gate 8 unchanged: **PARTIAL**.

---

## 6. Section 6 — Wilson coefficients and decay widths

**Artifact:** `WILSON_DECAY_DERIVATION_AUDIT_v1.0.json` · **raw:** `raw/provenance_wilson_raw.json`.

* **Operator.** Dimension-5 `(C/Λ) ψ f̄_L H f_R`, `[C] = 0`, `[Λ] = 1`; matching to the
  broken phase gives `y = C v/(√2 Λ)` — verified against the analytic expression.
* **Widths (INDEPENDENT_ANALYTIC).** Chiral three-body `ψ → f_L H f_R` with multiplicity
  `N_ch = 3` matches the closed form to `< 1e-14`; Dirac pair `ψ → tt̄` matches
  `∝ y²β³` and vanishes identically for `m_f/M ≥ 0.5` (threshold) — grid checked.
* **Channel benchmark** (`M = 1e12`, `Λ = 1e15`, `C = 0.1`, `y_S = 1.7395e-14`):
  `m_f = 0` → `3.6118e-17 GeV` (BR 0.513); `m_f = 0.1M` → `3.3973e-17` (BR 0.483);
  `m_f = 0.49M` → `2.8462e-19` (BR 0.0040). `Γ_total = 7.0375e-17 GeV`,
  `τ = 1.421e16 s`, sudden-decay `T_reh = 7.077 GeV`.
* **Threshold sensitivity quantified:** a 0.39 → 0.49 → 0.5 `m_f/M` scan moves a channel
  width by up to 2.5 decades, so thermal masses (Q2) matter more than any numerical
  refinement here.
* **RGE bound:** `γ_C ≈ 3y_t² = 1.08`, `ΔlnC ≈ 0.047` over 3 decades → **10–30 %** on
  `Γ` if the running is neglected; PROVISIONAL, no two-loop matching.
* **Classification (cannot be laundered).** `C`, `Λ`, `v`, fermion masses: **EXTERNAL**.
  Tree matching, partial widths, total width/BR: **DERIVED (given external inputs)**.
  Thermal masses, blocking, inverse decays: **MISSING**. RGE: **PROVISIONAL**.
  PTUM-action derivation: **MISSING**.
* **Flagged inconsistency (new).** The channel table mixes an unbroken-phase three-body
  benchmark with broken-phase two-body channels; `Γ_total` sums only the latter. One
  phase must be chosen before `Γ_total` is quoted as "the" PTUM width (D7).
* **Status:** amplitudes **VALIDATED**, coefficients **EXTERNAL**. Gate 8 unchanged.

---

## 7. Section 7 — automated G6→G8 transfer bridge

**Artifact:** `G6_G8_AUTOMATED_TRANSFER_v1.0.json` · **library:** `ptum_g6_g8_bridge.py` · **raw:** `raw/g6_g8_bridge_raw.json`.

* **Seven links, classified, no silent defaults:**

  | Link | v1.0 | v2.0 | Content |
  |---|---|---|---|
  | L1 | MISSING | **DEFINED** | `a³n_χ → Y_χ` (`×ω_res³`, `÷a³`, `÷s(T_reh)`) |
  | L2 | MISSING | **DEFINED** | `Y_χ → Ω_χh²` |
  | L3 | MISSING | **ACCOUNTING_ONLY** | G6 energy split → G8 IC (no χ↔SM operator, not fed to the ODE) |
  | L4 | MISSING | **NOT_APPLICABLE** | — |
  | L5 | MISSING | **DEFINED** | dilution `D = S_com(0)/S_com(H=Γ)` |
  | L6 | MISSING | **NOT_APPLICABLE** | — |
  | L7 | MISSING (manual copy) | **DEFINED** | `T_reh →` G8 re-evaluation |

* **Worked point** (`ω_res = 1e10 GeV`, `m_χ = 1e9 GeV`, `Γ = 1e-16`): `Y_χ = 5.20426e22`,
  `Ω_χh² = 1.4280e40`, `D = 0.1899931`.
* **Unit protection.** `compute_relic_abundance_budget` is unit-blind; feeding mode-ODE
  numbers directly understates `Ωh²` by `ω_res³ = 1e30` here. The bridge applies the
  factor **exactly once** — proved by a second, independent arithmetic route agreeing to
  `< 1e-12`, and by a decade shift in `ω_res` moving `Ωh²` by exactly three decades.
* **Protection tests.** Missing unit, non-positive unit, missing quantity, missing
  history, zero comoving entropy → `BridgeError`. Payload deterministic (identical
  `payload_sha256` on rerun). **Manual copies remaining: 0.**
* **Remaining gaps.** G1 `ω_res` EXTERNAL, G2 `m_χ` EXTERNAL, G3 `Γ_χ` MISSING.
* **Status:** **VALIDATED** as a transport layer. It cannot create physics it does not
  have: a deterministic bridge across a missing link is still a missing link.

---

## 8. Section 8 — QCD EOS and thermal-process scope

**Artifact:** `QCD_THERMAL_SCOPE_AUDIT_v1.0.json` · **raw:** `raw/qcd_scope_e2e_raw.json`.

* **Research question.** What does the current thermal model *not* contain, and what does
  each omission cost?
* **Model inventory.** One CALIBRATED tanh `g_*(T)`/`g_{*s}(T)` table (5 step anchors);
  QCD crossover as a single step at `log10 T = -0.77`, width 0.08 dex. No thermal
  masses, no blocking, no inverse decays, no scattering channels, no chemical-equilibrium
  treatment. Anchor fidelity: scored anchors within **2 %** (106.75, 106.75, 10.75,
  3.363/3.909); the crossover and hadron-resonance region has no single reference value
  and is **not scored** rather than filled with invented numbers.
* **Measured sensitivity (SIMC), not guessed.** Rescaling the crossover width by ×0.5 and
  ×2 moves `T_reh` by at most **3.4e-10** (hot: `T_reh = 1.1e6 GeV`) and **2.0e-7**
  (cold configuration crossing the transition: `T_reh = 3.7e-3 GeV`). The reason is
  structural: at `H = Γ` the budget is condensate-dominated, so `g_*` barely enters.
* **Consequence — an honest demotion.** The QCD EOS is *not* the dominant uncertainty for
  the current observables; it is blocking only for anything that depends on `T ~ 0.1–1 GeV`
  physics (BBN, chemical decoupling), which is outside this model. Q1 is therefore
  priority **P3**, not P1.
* **Gap register (importance / expected effect / data requirement / difficulty / priority):**
  Q2 thermal masses **P1**, Q3 blocking **P1**, Q4 inverse decays **P1**,
  Q5 thermalisation condition **P1**, Q7 RGE **P2**, Q1 lattice EOS **P3**,
  Q6 portal pair production **P3**.
* **Discipline.** No lattice table was invented; the section stays **PROVISIONAL** by
  construction.
* **Status:** **PROVISIONAL**. Gate 8 unchanged.

---

## 9. Section 9 — end-to-end chain reproduction

**Artifact:** `END_TO_END_CHAIN_REPRODUCTION_v1.0.json` · **raw:** `raw/qcd_scope_e2e_raw.json`.

| Segment | Transition | Status | Independence |
|---|---|---|---|
| S1 | PTUM resonance ODE → `a³n_χ(t_end)` | **PASS** | SIMC producer + IN RK4 cross-check |
| S2 | `a³n_χ` → `Y_χ`, `Ω_χh²` | **PARTIAL** | IN bridge; needs EXTERNAL `ω_res`, `m_χ` |
| S3 | G6 energy budget → G8 ICs | **PARTIAL** | assumption, not derived |
| S4 | PTUM action → `Γ_χ` | **FAIL** | MISSING |
| S5 | `Γ_χ` + ICs → `T_reh`, `N_RD`, entropy history | **PASS** | IN independent integrators (§5) |
| S6 | `T_reh` → relic budget (loop closure) | **PASS** | IN automatic transfer, 0 manual copies |

* **Energy accounting held throughout:** G6 total at end `1.290154e39 GeV⁴` = G8 initial
  total, relative difference `0.0` (by construction); the *non-trivial* part — the split
  `condensate 0.9551 / bath 0.0449` — is an assumption and is labelled as such.
* **Chain closed: NO.** `chain_closed = false`, and this is recorded as an *observation*,
  not as a failing check, because the open segment **is** the finding.
* **Blocking dependency.** `Γ_χ` (and its Wilson coefficient) from the PTUM action;
  secondarily the χ→SM thermalisation operator needed to justify S3.
* **Reproducible now:** S1, S5, S6. **Conditional:** S2, S3. **Open:** S4.
* **Status:** **PROVISIONAL**; no integrated PTUM prediction claimed.

---

## 10. Section 10 — tests, maturity, Git and CI

**Test file:** `tests/test_ptum_g6_g8_closure_v2.py` (12 cases, 8.5 s). Independence class
declared per test:

| Test | Class | What it protects |
|---|---|---|
| `test_g6_k_min_pin_relic_is_ir_insensitive` | SAME_IMPL | IR edge (`k_min`) pin |
| `test_g6_record_requires_complete_metadata` | SAME_IMPL | bridge refuses records without provenance |
| `test_bridge_rejects_missing_or_nonpositive_units` | SAME_IMPL | no silent defaults |
| `test_bridge_payload_is_deterministic` | IN | determinism |
| `test_bridge_omega_res_cubed_applied_exactly_once` | IN | second arithmetic route + decade scaling |
| `test_bridge_refuses_zero_comoving_entropy` | SAME_IMPL | empty bath is not papered over |
| `test_scale_aware_tolerance_keeps_radiation_subdominant_at_startup` | IN | the §4 defect cannot return |
| `test_legacy_scalar_tolerance_is_still_the_default` | SAME_IMPL | bit-reproducible default + warning |
| `test_history_block_is_physically_consistent` | IN | `S_com` monotone, `a³T³g_{*s}` conserved |
| `test_no_decay_means_no_event_and_no_entropy_source` | IN | no fabricated `T_reh` |
| `test_entropy_and_radiation_thermodynamics_are_mutually_consistent` | IN | one DOF table for both relations |
| `test_reheating_temperature_scales_with_gamma` | IN | event detection is monotone in `Γ` |

**Full regression:** `513 passed, 3 skipped, 0 failed` in **246 s** on this tree. No prior
`validation/` file was rewritten by the suite; the 16/16 prior hashes were re-verified
after the run.

**Maturity (v1.2):** see `MATURITY_REASSESSMENT_v1.2.md` / `.json`.

| Gate | Points | E1 | E2 | E3 | E4 |
|---|---|---|---|---|---|
| 1 | 4 | ✓ | ✓ | ✓ | ✓ |
| 2 | 4 | ✓ | ✓ | ✓ | ✓ independent analytic radiation solution |
| 3 | 3 | ✓ | ✓ | ✓ | ✗ algebraic-by-construction |
| 4 | 4 | ✓ | ✓ | ✓ | ✓ |
| 5 | 4 | ✓ | ✓ | ✓ | ✓ dual/coarea |
| 6 | 4 | ✓ | ✓ | ✓ | ✓ **finite-band free-field oracle only** |
| 7 | 3 | ✓ | ✓ | ✓ | ✗ |
| 8 | 3 | ✓ | ✓ | ✓ | ✗ (E4-candidate M12-3, blocked on `Γ_χ`) |
| 9 | 2.5 | ✓ | ✓ | ✓ | ✗ |
| 10 | 3.5 | ✓ | ✓ | ✓ | ✗ |
| **Σ** | **35/40 = 87.5 %** | | | | |

**Gate 6 E4 scope limit, restated:** the credit covers the momentum-integration /
cutoff / vacuum-subtraction chain against closed-form squeezed-state identities. It does
**not** cover interactive Hartree physics and does **not** cover the relic chain. The
Hartree/lattice ratio 2.362 is same-producer-family and is not independent validation.

**Maturity decision: HOLD at 87.5 %.** Seven new evidence items were registered
(M12-1…M12-7); all are `counted_as_E4 = false`, each with its reason recorded. M12-3
(the entropy/thermodynamics audit) is the closest call and is held as an E4-candidate
because the model it validates still rests on CALIBRATED `g_*(T)` and an EXTERNAL `Γ_χ`.

**Git / CI.**

* Branch: `arena/df1d29e2-ptum-phase-transition-universe`; code commit
  `279792d919e52086707aa82b24cc595a1d1ce494`.
* Report/CI-record commit: `dafa2b935917648aa10472f9edd9b845e5797a32` (docs and manifest
  only; no code, artifact, or producer change relative to `279792d`). Re-run CI on that
  head: **SUCCESS** (run [51816771516](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/51816771516)).
* CI: **SUCCESS** — GitHub Actions run
  [51815844611](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/51815844611)
  on `279792d`: `python-regression` plus all seven scientific audit jobs green
  (`adiabatic-band-convergence-audit`, `lattice-uv-cutoff-audit`,
  `twofield-lattice-classical-convergence`, `twofield-lattice-classical-smoke`,
  `prethreshold-mode-grid-audit`, `latex-build`, `detect-bundled-archive`); 4 jobs
  skipped by workflow design (`full-waterfall-scan`, `scan-full-grid-convergence`,
  `scan-convergence`, `class-cobaya-archive-audit`).
  The workflow does not trigger on pushes to `arena/*`, so CI was obtained by opening a
  PR from the branch (see below); `workflow_dispatch` was refused by the token (HTTP 403).
* PR for this package: **#37 — draft, open, not merged** (no gate status change claimed).
* PR #36: **OPEN**, untouched, not merged; no push was made to `origin/main` or to the
  PR #36 branch.
* No completion is declared on the basis of the test run: CI green means the code does
  what this document says it does, not that the physics is validated.

---

## 11. Deliverables and hashes

| Deliverable | Path | SHA256 (first 32) |
|---|---|---|
| This report | `PTUM_G6_G8_PHYSICAL_CHAIN_CLOSURE_v1.0.md` | in the manifest (a file cannot hash itself) |
| §2 | `G6_UV_CONVERGENCE_v1.0.json` | see manifest |
| §3 | `G6_RAW_EVIDENCE_PROVENANCE_v1.0.json` | see manifest |
| §4 | `G6_BDF_TOLERANCE_REMEDIATION_v1.0.json` | see manifest |
| §5 | `G8_ENTROPY_THERMODYNAMICS_AUDIT_v1.0.json` | see manifest |
| §6 | `WILSON_DECAY_DERIVATION_AUDIT_v1.0.json` | see manifest |
| §7 | `G6_G8_AUTOMATED_TRANSFER_v1.0.json` | see manifest |
| §8 | `QCD_THERMAL_SCOPE_AUDIT_v1.0.json` | see manifest |
| §9 | `END_TO_END_CHAIN_REPRODUCTION_v1.0.json` | see manifest |
| §10 | `MATURITY_REASSESSMENT_v1.2.md`, `MATURITY_REASSESSMENT_v1.2.json` | see manifest |
| Manifest | `SHA256_MANIFEST_v1.0.txt` | authoritative for all of the above |
| Raw evidence | `raw/*.json`, `raw/*.npz` | recorded per artifact **and** in the manifest |

Self-embedded hashes were removed in v2.0: each artifact records only the hash of its raw
evidence plus a note that its own hash lives in the manifest. (An earlier draft embedded a
self-hash taken *before* the evidence block was added, which never matched the finished
file — the inconsistency was removed rather than explained away.)

---

## 12. Status summary

**Completed:** §1–§10 (8/8 artifacts + maturity + tests + manifest), 3 numerical defects
repaired, 1 over-claim withdrawn, 1 negative result registered.

**Remaining (blocked, not deferred by choice):**

| ID | Item | Blocks |
|---|---|---|
| D3 | `Γ_χ` from the PTUM action | E2E closure, Gate 8 E4 |
| D4 | χ↔SM thermalisation operator | bridge L3, G8 energy partition |
| D5 | `ω_res`, `m_χ` in GeV | S2 unit closure |
| D2 | renormalised production estimator (order-0 tail) | any `a³n_χ` claim |
| D6 | lattice EOS, thermal masses, blocking, inverse decays | Gate 8 physical scope |
| D7 | single-phase channel list | quoting `Γ_total` |

**Acceptance states.** G6: **NOT MET** (UV convergence absent, no raw production log, no
thermalisation). G8: **PARTIAL** (thermodynamic module validated mathematically;
`Γ_χ` external; EOS calibrated). E2E: **NOT CLOSED** (S4 FAIL, S3 PARTIAL). Gate 5:
**NOT MET**. Stage-5: **CLOSED**. Maturity: **87.5 %**, engineering/numerical only, G6's
E4 credit explicitly limited to the finite-band free-field oracle. PR #36: **OPEN**.
