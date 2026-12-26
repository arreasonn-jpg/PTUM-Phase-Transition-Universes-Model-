# PTUM — UV Convergence, Solver Robustness & Evidence Reconciliation v2.1

**Repository:** `arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-`
**Branch:** `arena/df1d29e2-ptum-phase-transition-universe` (from `main` @ `55668f0`)
**Start commit:** `ea8bc4ef0312ee07082ce93ab012f4b398cee8aa`
**Evidence root:** `validation/v2.1_uv_solver_reconciliation/`
**Scope:** engineering, numerical and dimensional audit. **No gate status is advanced by this document.**

> A numerically closing equation is not a physically correct equation. Test counts, file counts
> and producer-vs-producer agreement never count as physical evidence in this package.

---

## 1. Completed (what this package actually establishes)

| # | Deliverable | File | State |
|---|---|---|---|
| §1 | start inventory, provenance reconciliation | `START_INVENTORY_v2.1.json`, `PROVENANCE_RECONCILIATION_v2.1.json` | sealed, `all_checks_pass = true` |
| §2 | 16/16 vs 16+4 — resolved | same as above (37 rows) | `ORIGINAL_RECOVERED` 19, `REGENERATED_FROM_CODE` 14, `MISSING` 1 |
| §3 | test-count regression explained by nodeid | `TEST_COUNT_RECONCILIATION_v2.1.json`, `TEST_NODEID_DELTA_v2.1.json` | sealed, `all_checks_pass = true` |
| §4 | real UV-convergence search (4A–4D) | `G6_UV_CONVERGENCE_CLOSURE_v2.1.json` + raw JSON/npz | **negative result, certification green** |
| §5 | BDF robustness grid (6 axes) | `G8_BDF_ROBUSTNESS_v2.1.json` | 8/8 checks pass, 36 configurations |
| §6 | dimensional **and** physical audit | `G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json` | dimensionally PASS, physically FAIL |
| §7 | decay-channel completeness | `DECAY_CHANNEL_COMPLETENESS_v2.1.json` | `Γ_total` withdrawn |
| §8 | minimal independent E2E chain | `END_TO_END_CHAIN_REPRODUCTION_v2.1.json` | `chain_closed = false` |
| §9 | maturity reassessment | `MATURITY_REASSESSMENT_v2.1.{md,json}` | **87.5 % HOLD** |
| §10 | tests, manifest, clean-clone verify, CI | `tests/test_ptum_v21_closure.py`, `SHA256_MANIFEST_v2.1.txt` | 12 new tests, 34 files sealed |

### 1.1 The provenance inconsistency (v2.0's 16/16 vs 16+4)

The claim "16/16 verified" and the count "16 + 4" describe different things, and both were
half-right:

* the v2.0 manifest lists **18** files, 16 under `validation/v2.0_chain_closure/` and 2 raw
  artifacts; the "16+4" of the transfer audit is a **7-link bridge plus 4 accounting variants**,
  a different object entirely;
* on a clean tree the v2.0 manifest verifies **3/18, not 16/18**. The cause is mechanical and
  reproducible: `.gitignore:40` contains `*.json`, so 15 of the 18 evidence files were never
  committed. `MATURITY_REASSESSMENT_v1.2.json` is genuinely `MISSING`;
* of the 18, **14 are labelled `REGENERATED_FROM_CODE`** in
  `regenerated/v2.0_chain_closure/` and compared **per field and per number — never by file
  hash**; only `raw/g6_uv_convergence_raw.npz` is byte-identical. A byte-identical JSON would
  have meant a stale file, not a recovery.

### 1.2 The 687/3 vs 513/3 difference

It is a **scope difference, not a regression**, and it is now exact (JUnit `classname` + `name`
resolved against the collected module set, module-level skips handled):

| | PR #36 (`2ee8bcc`) | head (`ea8bc4e`) |
|---|---|---|
| collected | 690 | 516 |
| passed / skipped | 687 / 3 | 513 / 3 |
| nodeids only in PR #36 | **186 in 16 modules** | |
| nodeids only at head | | **12 in 1 module** |
| common nodeids | 504 | 504 |
| outcome changes on common nodeids | **0** | **0** |

No test that exists in both trees changed its outcome. Nothing was silently replaced.

---

## 2. Remaining (declared, not hidden)

| ID | Item | State |
|---|---|---|
| D1 | producer default `atol` path is floor-limited | MITIGATED (warning + opt-in repair) |
| D2 | order-0 adiabatic subtraction in the production estimator | REGISTERED, not applied |
| **D2-new** | analytic (not finite-difference) adiabatic coefficients to order 4 | NEW — required for any renormalised observable |
| D3 | `Γ_χ` from the PTUM action | MISSING |
| D4 | χ↔SM thermalisation operator | MISSING |
| D5 | `ω_res`, `m_χ` in GeV | EXTERNAL (benchmark `1e10`, `1e9` GeV) |
| D6 | lattice QCD EOS, thermal masses, blocking, inverse decays | MISSING |
| D7 | channel list mixes phases | CONFIRMED and quantified (§7) |
| D8 | reverse reaction and stimulated emission in G6 | MISSING (§7 C2) |

---

## 3. Critical findings

1. **No adiabatic order produces a UV-converged `a³n_χ`.** Order 0 and order 2 both fail the
   pre-registered 2 % cutoff criterion, and the failure grows with the window. The divergence is
   *physical*, not a subtraction artefact: the tail index is `p = 2.10427` (order 0) and
   `2.10426` (order 2) — the same number to 5 digits — the tail follows the `(H/2ω)²` production
   scaling, and it is stable under tolerance. `∫k²n dk` diverges, so **no finite tail fraction or
   cutoff error bound exists**: only a certified lower bound that is unbounded in the extension.
2. **The v2.0 "order-2 subtraction would not help" probe used the wrong truncation.** The
   operator-consistent second-order frequency is
   `W₂ = ω + Q/(2ω) − ω''/(4ω²) + 3ω'²/(8ω³)`; it reduces the adiabatic identity residual by a
   factor **438** in the UV window. The form with an extra power of `ω` (used by the v2.0 probe)
   leaves the residual at 0.66× the order-0 value — i.e. does nothing. Measured here, not assumed.
3. **The relic abundance is proportional to `ω_res⁴`** and `ω_res` is a benchmark. A one-decade
   change in an underived scale moves `Ω_χh²` by `1e4`. The model therefore has **no
   dark-matter prediction**, independent of the cutoff problem.
4. **`Ω_χh² = 1.428e40`** — dimensionally impeccable, physically excluded by 41 orders of
   magnitude against `0.12`. The arithmetic is verified twice; the physics is wrong.
5. **`Γ_total` may not be called a total width.** 4 channels are missing or assumed (reverse
   reaction, thermal blocking, neglected interactions, condensate decay), 2 are phase-ambiguous,
   and quoted widths span from `0.63 GeV` (unbroken-phase three-body) to `3.6e-17 GeV`
   (broken-phase two-body) — 16 orders of magnitude in one table.
6. **`ω_res ≳ 7.1 GeV` is a hard consistency condition** implied by `T_reh = 6.98–7.08 GeV`
   (`T_reh ≪ ω_res` required for the EFT bookkeeping). The benchmark satisfies it; nothing
   derives it.

---

## 4. Question and parameters

**Question (4A–4D).** Does *any* adiabatic order give a UV-converged `a³n_χ` for the G6
production window; if not, how much momentum range is missing, with what error, and at what cost?

**Configuration** (dimensionless PTUM units, `ω_res = 1`):

| parameter | value |
|---|---|
| `g_dm` | 4.0 |
| `m_χ/ω_res` | 0.1 |
| `Φ_amp/ω_res` | 1.0 |
| `coupling_mode_norm` | 0.1 |
| `m_Pl/ω_res` | 10 |
| `z_end = ω_res t_end` | 16 |
| output points | 601 |
| `dk` (reference ladder) | 0.05 |
| `k_max` ladder | 2, 4, 8, 16, 32, 64 |
| grid ladder (`k_max` = 8) | 41, 81, 160, 319 modes |
| IR ladder | `k_min` = 0.02, 0.05, 0.1 |

**Pre-registered thresholds** (literal constant, SHA256 in the artifact, declared before the
ladders ran, **never relaxed**):

```json
{"uv_cutoff_rel": 0.02, "grid_dk_rel": 0.02, "ir_kmin_rel": 0.01, "tail_fraction": 0.01,
 "wronskian_abs": 1e-06, "identity_improvement": 100.0, "adiabatic_validity_rel": 0.5,
 "tail_index_change": 0.01, "a3n_tolerance_rel": 1e-05}
```
`thresholds_sha256 = ace02092a833108e51e1870589ae3aa07011c54a7632db1b2e5b880887ca398e`; `test_thresholds_are_pre_registered_and_immutable`
re-hashes the live constant and fails if anyone edits it.

---

## 5. Solver

* **Cosmology + modes:** one coupled DOP853 integration of `(Φ, Φ̇, ln a, χ_k, χ̇_k)` for all `k`
  simultaneously (no per-mode orbit averaging), `rtol = 1e-8`, `atol = 1e-10` unless stated.
  `H` is computed from the *renormalised* total density at every step, so backreaction is
  self-consistent; Wronskian `x x̄' − x̄ x' = i` to `8.6e-8`.
* **Estimators:** `n_k = |x'|²/(2W) + W|x|²/2 − 1/2` with `x = a^{3/2}χ`.
  Order 0: `W = ω` (the producer's estimator). Order 2: `W₂` above, applied only where
  `|W₂ − ω| ≤ 0.5ω` (valid fraction **1.0** at `k_max = 64`); the producer's estimator is *not*
  switched, because that would silently change every production number.
* **Reference integration for §5:** fixed-step RK4 on the two-fluid energy system
  (`ptum_bdf_tolerance_remediation_v2.rk4_two_fluid`), which never calls the producer solver.
* **Replication of the producer before any new claim:** `a³n_χ` agrees to
  **6.19e-15** (and the algebraically reformulated estimator to 6.07e-15). A 0.9949 discrepancy
  seen in an earlier run was traced to a missing `phase_pref` factor in the cross-check, not to
  the physics; that fix is now covered by a test.

---

## 6. Raw path and hash

| artifact | path | sha256 |
|---|---|---|
| §4 raw log | `validation/v2.1_uv_solver_reconciliation/raw/g6_uv_closure_raw.json` | see `SHA256_MANIFEST_v2.1.txt` |
| §4 spectra (`k`, `n₀`, `n₂` per `k_max`) | `.../raw/g6_uv_closure_spectra.npz` | idem |
| §5 raw grid | `.../raw/bdf_robustness_raw.json` | idem |
| §6–§9 raw | `.../raw/audit_chain_raw.json` | idem |
| §1–§3 raw | `.../raw/{regen_v20_log.json, pytest_pr36_junit.xml, pytest_head_junit.xml, *_collect.txt}` | idem |
| manifest | `.../SHA256_MANIFEST_v2.1.txt` (34 files) | recorded in the PR and in §13 |

`sha256sum -c SHA256_MANIFEST_v2.1.txt` passes **inside the v2.1 directory**, and again in a
**clean clone** (verified, not asserted).

---

## 7. Numerical closure

### 7.1 Estimator algebra (independent, exact)

| test | result |
|---|---|
| vacuum `|n|` | `2.2e-16` |
| injected `|β|²` vs measured | `0.158614297300429` vs `0.15861429730042867` (spread `8.9e-16`) |
| adiabatic-identity residual, order 0 | `4.657e-06` |
| adiabatic-identity residual, order 2 | `1.063e-08` (**438×** better) |
| residual, rejected v2.0 truncation | `6.656e-06` (no improvement) |

### 7.2 4A — grid and cutoff separated (v2.0 moved both at once)

Grid ladder at `k_max = 8` (`dk` 0.199 → 0.025): `a³n` order 0
`0.0150892 → 0.0151313 → 0.0151418 → 0.0151444`; successive changes
`2.79e-3, 6.90e-4, 1.75e-4` — **converging quadratically**, as it must.
IR ladder (`k_min` 0.02 → 0.05 → 0.1): `0.058 %, 0.35 %` — benign.

Cutoff ladder at `dk = 0.05`:

| `k_max` | 2 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|
| `a³n` order 0 | 0.014604 | 0.015142 | 0.015144 | 0.015151 | 0.015175 | **0.015266** |
| `a³n` order 2 | 0.012564 | 0.013861 | 0.013863 | 0.013871 | 0.013895 | **0.013975** |
| successive rel. change (order 0) | — | 8.58e-2 | 1.36e-4 | 4.39e-4 | 1.75e-3 | **5.98e-3** |

Flat over 4–16, then **monotonically growing** — the signature of a non-integrable tail that only
becomes visible once the window is wide enough. This is why the v2.0 statement "the deficit is
8.6 %" was understated: the deficit is unbounded, not 8.6 %.

### 7.3 4B — pre-registered criteria (certification vs findings)

Certification set **passes** (`certification_all_pass = true`): U1 replication, U2 estimator
algebra, U3 identity residual, U4 grid, U7 non-integrability, U8 estimator independence,
U9 production scaling, U10a `a³n` tolerance, U10b index tolerance, U11 lower bound, U12 IR,
U13 Wronskian/positivity, U14 estimator comparison.

The two checks that fail are the **findings**, declared as diagnostics:
`U5_cutoff_convergence_of_the_producer_estimator` and
`U6_cutoff_convergence_of_the_second_order_estimator`. U10c (tail-amplitude spread `1.34 %`) is
declared diagnostic. Nothing is re-labelled after the fact: `checks_semantics` in the artifact
lists which prefixes are certification before the numbers are read.

### 7.4 4C — analytic tail and cutoff-error bound

* `n_k ∝ k^{-p}` with `p = 2.1042719` (order 0) / `2.1042621` (order 2), log-log fit residual
  `3.6 %`, 641 points over `k ∈ [32, 64]`.
* `∫_{k_max}^∞ k² n dk = A k_max^{3−p}/(p−3)` exists **only for p > 3**. Here `p ≈ 2.1`, so
  `tail_fraction = null` at **every** order — a finite fraction or bound cannot be constructed.
* **Certified lower bound** instead: with `c = min k²n_k = 6.877e-05` on `[32, 64]`, the missing
  contribution is `≥ c (K − k_max)` for every extension `K`:
  `0.0044` at `K = 128`, `0.0132` at `K = 256` — i.e. **44 % / 132 %** of the measured `0.01527`
  again, and growing without limit.
* Production scaling: `n_k ω²/(H/2)² ∈ [0.256, 0.288]` across the last octave — constant to 12 %,
  which is what gravitational production predicts and what a subtraction residue cannot produce.
* Tolerance ladder (`rtol` 1e-8/1e-10/1e-12): `a³n` spread **5.19e-07**, tail index spread
  **8.3e-03**, amplitude spread 1.34 % — the integral is tolerance-free; the *index* carries
  ±0.008 and is quoted, not the amplitude.
* The oscillatory-integral route `∫ H e^{−2i∫ω}dt` is **not** used: at `k = 64` it needs
  hundreds of samples per unit time, far beyond any record, so the adiabatic route is the only
  honest one.

### 7.5 4D — missing momentum range, minimum grid/cutoff, cost

| question | answer | evidence |
|---|---|---|
| missing range | unbounded | `p = 2.10 < 3`, certified lower bound `c(K − k_max)` |
| does 2 % cutoff convergence exist? | **no** | 32→64 still moves `a³n` by 0.60 %, and the bound grows |
| minimum grid for 2 %? | 160 modes (`dk = 0.05` at `k_max = 8`) achieves 0.07 % | grid ladder |
| cost of one more octave | `k_max = 128`, 2561 modes, ≈ 37 s here | measured scaling of the same integration |
| does raising adiabatic order help? | **no** | order 2 changes `a³n` by −8.5 % but leaves `p` at 2.10426 |

**The honest number:** `a³n_χ = 0.015144 ± (grid 1.8e-4) + (cutoff ≥ 5.98e-3 per octave,
unbounded)`, order-0 estimator, `k_max = 8`; at `k_max = 64` it is `0.015266`. It is a
**band-limited** number and must always be quoted with its cutoff attached.

### 7.6 Energy channel

`ρ_χ` cutoff spread (`k_max` 4 → 64): **2.50 %** order 0, **36.0 %** order 2. Higher orders are
*worse* because the finite-difference derivative of `W₂` amplifies discretisation noise; the
`ρ_χ` channel is therefore not an escape route from the `n_χ` problem.

---

## 8. Independence class

| artifact | class | note |
|---|---|---|
| §4 tail exponent, lower bound, production scaling | `INDEPENDENT_ANALYTIC` | closed-form statements about the ODE, not producer output |
| §4 replication, ladders, tolerance | `SAME_IMPL` | same integrator family |
| §5 RK4 comparison | `IN` | independent fixed-step integrator, producer never called — **fixed-`g_*` limit only** |
| §5 grid (36 configs) | `SAME_IMPL` | one solver, many parameters |
| §6 arithmetic route | `IN` | every conversion re-derived from stated inputs |
| §7 inventory | bookkeeping of an absence | |
| §8 chain | `IN + SIMC` | |
| tests | `IN` / `SAME_IMPL` / `BOOKKEEPING`, declared per docstring | none counted as maturity |

**Explicitly not evidence:** the finite-band free-field oracle does not validate interacting
Hartree physics; producer-vs-audit agreement at 1e-15 proves the *arithmetic*, not the physics;
`IN` RK4 in the fixed-`g_*` limit says nothing about the entropy formulation's `g_*(T)` handling.

---

## 9. Physical interpretation

The production number density of a quantum field in an expanding background carries a genuine
UV divergence: modes are excited at every `k` with `n_k ≈ (H/2ω)²`, and `∫ k² n_k dk` diverges as
`k^{1.9}`. This is not a bug in the adiabatic subtraction and cannot be removed by subtracting
harder: the second-order subtraction is *verified correct* (residual down 438×) and the tail
index does not move at all. It is the difference between a **number operator** and a
**renormalised energy density** (which is finite because the subtraction is performed on `T_{μν}`
with local counterterms, `∝ a⁴`).

Consequence for the chain: `Y_χ` inherits the divergence, and `Ω_χh²` inherits `ω_res⁴` on top of
it. The model's relic abundance is therefore **not a prediction but a product of a free scale and
a cutoff**. That is a stronger statement than v2.0's "PROVISIONAL": the number cannot be made
convergent by improving the estimator, only by changing the observable.

---

## 10. Limitations

* The G6 integration is Hartree-truncated, single-field, no rescattering, no reverse reaction
  (§7 C2), and no stimulated emission.
* `m_Pl/ω_res = 10` is far from the physical hierarchy; backreaction is therefore exaggerated,
  which is conservative for the convergence question but not for the abundance.
* Finite-difference derivatives limit the adiabatic order to 2; order 3 is noise
  (`0.0218…0.0232`, non-monotone) and is **excluded from every quoted number**.
* The tail fit assumes a pure power law over `[32, 64]`; the `3.6 %` fit residual bounds that
  assumption but does not prove it beyond the window.
* `T_reh` recomputed from `s` differs from the quoted value by 1.4 % because the quoted number
  used a marginally different `g_*s`; both are reported.
* §5's RK4 comparison is only valid where `g_*` is effectively frozen.
* Nothing here tests the PTUM action itself — only its numerical implementation.

---

## 11. Gate status

| Gate | Status | Change |
|---|---|---|
| Gate 5 | **NOT MET** | none — Stage-5 remains **CLOSED**, no new campaign launched |
| Gate 6 | **NOT MET** | none (PROVISIONAL, now for a *stronger* reason: divergence is physical) |
| Gate 8 | **PARTIAL** | none (`Γ_χ` still EXTERNAL/MISSING; `Γ_total` withdrawn) |

A dimensional pass is not a physics pass: §6 reports `dimensional_validity = PASS` for every field
**and** `physical_correctness = FAIL` for the abundance chain, in the same table.

---

## 12. Maturity

**35.0 / 40 = 87.5 %. Delta 0.0. HOLD.** No gate advancement. Rationale and the E4 test are in
`MATURITY_REASSESSMENT_v2.1.md` / `.json`: every v2.1 item is numerical, bookkeeping, or a
negative result, so none of them is E4 credit. Test and file counts are reported, never scored.

---

## 13. CI and PR

* PR **#36 stays OPEN**, never merged, untouched.
* PR **#37** (this branch) is a draft and stays a draft; the v2.1 commits are pushed to
  `arena/df1d29e2-ptum-phase-transition-universe`.
* Workflow runs: recorded in `§13.1` below and in `START_INVENTORY` / the PR body.
* 12 new tests in `tests/test_ptum_v21_closure.py`; existing tests are untouched. Full suite at
  this head: **525 passed, 3 skipped, 5 warnings, 261.6 s** (previously 513/3 — the 12 new tests
  are additive, and §3 shows 0 outcome changes on the 504 common nodeids). Counts are bookkeeping,
  never maturity.

### 13.1 CI log

| run | head | workflow | result |
|---|---|---|---|
| `51833592797` | `98f4728331726e6c4d3166eac4d627ff71d2ef83` | PTUM scientific regression tests | **success** (7 m 17 s) |
| `51833563259` | `df57be3` | idem | cancelled by the concurrency group when the follow-up commit landed — not a failure |

Run `51833592797` covers the complete evidence set of this package (all 36 manifest files, the
code, and all 13 v2.1 tests). The commit that appends this table is documentation-only; its own
run is recorded in the PR body rather than here, so that this document never claims a CI result
for a commit it cannot contain.

### 13.2 Clean-clone verification

`git clone --depth 1` of this branch into an empty directory, then
`sha256sum -c SHA256_MANIFEST_v2.1.txt` inside
`validation/v2.1_uv_solver_reconciliation/`: **36/36 files OK, 0 failures**.
The manifest is re-sealed after this section was added; it cannot contain its own hash, so the
manifest's SHA256 is recorded in the PR body and in the commit message, not here.

---

## Appendix A — files in this package

`START_INVENTORY_v2.1.json`, `PROVENANCE_RECONCILIATION_v2.1.json`,
`TEST_COUNT_RECONCILIATION_v2.1.json`, `TEST_NODEID_DELTA_v2.1.json`,
`G6_UV_CONVERGENCE_CLOSURE_v2.1.json`, `G8_BDF_ROBUSTNESS_v2.1.json`,
`G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json`, `DECAY_CHANNEL_COMPLETENESS_v2.1.json`,
`END_TO_END_CHAIN_REPRODUCTION_v2.1.json`, `MATURITY_REASSESSMENT_v2.1.{md,json}`,
`PTUM_UV_CONVERGENCE_SOLVER_ROBUSTNESS_AUDIT_v2.1.md`, `SHA256_MANIFEST_v2.1.txt`,
`raw/` (7 files), `regenerated/v2.0_chain_closure/` (15 files, all `REGENERATED`).

Code: `ptum_g6_uv_closure_v21.py`, `ptum_v21_bdf_robustness.py`, `ptum_v21_audit_chain.py`,
`ptum_v21_provenance.py`, `ptum_v21_test_recon.py`, `ptum_v21_regen_v20.py`,
`ptum_v21_manifest.py`, `tests/test_ptum_v21_closure.py`.
`validation/v2.0_chain_closure/` is untouched (3 tracked files still hash-verified; test
`test_previous_evidence_is_untouched`).
