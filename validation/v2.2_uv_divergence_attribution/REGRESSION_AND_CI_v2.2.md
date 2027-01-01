# REGRESSION_AND_CI_v2.2

**PTUM v2.2 — §9 evidence and regression report**
Gate 5 **NOT MET** · Stage-5 **CLOSED** · Maturity **87.5 % HOLD, Δ0.0** · PR #36 **OPEN** · PR #37 **DRAFT**

---

## 1. What this package adds

| added | file | role |
|---|---|---|
| §1 reproduction | `ptum_v22_reproduce.py` → `REPRODUCTION_v2.2.json` | verifies the v2.1 manifest and thresholds, refits the tail, runs `k_max = 128` |
| §2 asymptotics | `ptum_v22_asymptotic.py` → `UV_ASYMPTOTIC_DERIVATION_v2.2.json`, `…md` | analytic endpoint term, regularity-order closure experiment |
| §3 initial state | `ptum_v22_state.py` → `INITIAL_STATE_SENSITIVITY_v2.2.json` | adiabatic preparation orders, state resets, window lengths |
| §4 background | `ptum_v22_background.py` → `BACKGROUND_REGULARITY_AUDIT_v2.2.json` | boundary audit, two-channel decomposition, switching |
| §5/§6 observables | `ptum_v22_estimators.py` → `INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json`, `PARTICLE_NUMBER_OBSERVABLE_AUDIT_v2.2.md` | three objects, estimator validity, recipe dependence |
| §7/§8 classification | `ptum_v22_classify.py` → `UV_CLASSIFICATION_v2.2.json`, `G6_G8_PHYSICAL_DECISION_v2.2.json` | labels derived from the artefacts |
| §9 manifest | `ptum_v22_manifest.py` → `SHA256_MANIFEST_v2.2.json` | per-file hashes plus a re-verification of the v2.1 package |
| shared machinery | `ptum_v22_lib.py`, `ptum_v22_jets.py` | mode integrator, closed-form `W₀/W₂/W₄`, Taylor algebra |
| tests | `tests/test_ptum_v22_attribution.py` | 21 tests, independence-class-labelled |

**No prior artefact was modified.** `ptum_g6_uv_closure_v21.py`,
`tests/test_ptum_v21_closure.py` and the whole `validation/v2.1_uv_solver_reconciliation/` tree are
byte-identical to the sealed v2.1 state; `SHA256_MANIFEST_v2.2.json → v21_package_integrity` re-verifies
**36/36** files with zero mismatches, and `tests/test_ptum_v22_attribution.py::test_prior_packages_are_untouched`
does the same check independently.

## 2. Test-scope comparison against the historical baselines

| tree | passed | skipped | failed | note |
|---|---|---|---|---|
| original checkout (pre-v2.1) | **687** | 3 | 0 | historical baseline |
| v2.1 branch point | **513** | 3 | 0 | historical baseline |
| v2.1 sealed head `255e35f` | **526** | 3 | 0 | baseline for v2.2 |
| **v2.2 (this package)** | **548** | **1** | **0** | +22 net: 21 new v2.2 tests, one previously-skipped test now runs in this environment |

The two skipped-test counts differ because two tests skip on an optional-dependency guard that is
satisfied in the current environment; that difference predates v2.2 and is not caused by these
changes. `511 + 13 = 526` (v2.1) and `526 + 21 = 547`, plus one previously-skipped test now
executing, gives **548**. The arithmetic is stated here rather than in a JSON because it is
bookkeeping, and bookkeeping never earns maturity credit.

New test file: `tests/test_ptum_v22_attribution.py` — **21 tests, all passing**.
Existing v2.1 file: `tests/test_ptum_v21_closure.py` — **13 tests, unchanged, all passing**.

## 3. Independence classes of the new tests

Every check in every v2.2 artefact carries one of `SAME_IMPL`, `INDEPENDENT_IMPL`,
`INDEPENDENT_FORMULA`, `INDEPENDENT_ANALYTIC`, `BOOKKEEPING`. The suite enforces their presence
(`test_every_artefact_declares_its_independence_classes`) so that a check cannot be quoted later
without its class. The strongest genuinely independent items are:

* `E2` — the exact `(α,β)` integrator against the **analytic** first-order integral (6.6e-4);
* `A1` — the analytic endpoint coefficient `ℋ²/16k²` against the mode-ODE spectrum (0.59 decades);
* `test_tail_index_is_reproduced_independently` — an independent least-squares refit of the sealed
  v2.1 raw spectra inside the test file (2.10427 reproduced to 1e-4).

## 4. Local run

```
PYTHONPATH=. python -m pytest tests -q
548 passed, 1 skipped in 238 s
```

Per-script wall times (this machine): `ptum_v22_reproduce.py` 210 s (the `k_max = 128` run alone is
95 s), `ptum_v22_state.py` 139 s, `ptum_v22_background.py` 500 s, `ptum_v22_asymptotic.py` 7 s,
`ptum_v22_estimators.py` 30 s, `ptum_v22_classify.py` 1 s, `ptum_v22_manifest.py` 1 s.

## 5. CI

Pushed on branch `arena/df1d29e2-ptum-phase-transition-universe` at commit `46d11d7`.

| item | value |
|---|---|
| workflow run | **51847987196** |
| job | `python-regression` — **success** |
| overall conclusion | **success** (8.7 min) |
| other jobs | `full-waterfall-scan`, `scan-full-grid-convergence`, `class-cobaya-archive-audit` — no failures; `PTUM.zip` archive inventory SKIPPED (not tracked in this tree, reported as SKIPPED rather than as a pass) |
| previous run (v2.1 head) | 51835056482 — success |

The manifest in this commit was regenerated **after** the CI run, so the sealed hashes correspond to
the tree that CI validated. Nothing was sealed before CI was green.

## 6. What is *not* claimed

* No gate advancement, no maturity change (87.5 % HOLD, Δ0.0), no Stage-5 run.
* No relic abundance, no `Ω h²` comparison, no fitted parameter.
* No energy density is quoted: `F5` shows that `ρ_χ` does not converge in the cutoff.
* No particle number is handed to G8 (branch B, see `G6_G8_PHYSICAL_DECISION_v2.2.json`).
* PR #36 stays open and unmerged; PR #37 stays a **draft**.
