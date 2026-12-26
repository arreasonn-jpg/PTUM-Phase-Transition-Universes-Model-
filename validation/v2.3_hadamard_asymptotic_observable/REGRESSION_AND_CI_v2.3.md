# Regression and CI — v2.3

*Scope, counts and the CI record for the `validation/v2.3_hadamard_asymptotic_observable/` package.*

## Test scope

The v2.3 work adds one test module, `tests/test_ptum_v23_hadamard.py`, to the existing suite. It
checks the artefacts, the algebra the artefacts rest on, and the boundaries the package must respect;
it never re-runs a mode integration except for two cheap algebra checks (the jet Leibniz identity and
the adiabatic-order convergence at k = 32).

| scope | passed | skipped | note |
|---|---|---|---|
| v2.1 branch point (`55668f0`, base of this branch) | 513 | 3 | recorded in v2.2 §9 |
| v2.2 head before this package (`255e35f`) | 526 | 3 | recorded in v2.2 §9 |
| v2.2 sealed package (`9cebf9b`) | 548 | 1 | baseline this package must not reduce |
| an out-of-tree copy of the v2.2 tree (`/tmp/pr36tree`) | 687 | 3 | larger because the copy also collects the v2.1/v2.2 audit modules twice |
| **v2.3 (this package)** | **572** | **1** | 548 + 24 new checks; nothing removed, nothing skipped that used to run |

The count is a *bookkeeping* statement: it says the evidence is present and self-consistent, not that
the physics is right. The three v2.3 numbers that matter scientifically are negative results and earn
no credit.

## What the new tests assert

* the four artefacts parse, the three documents are non-empty, and the raw evidence tree is present;
* the v2.1 and v2.2 sealed packages still verify against their own manifests (byte for byte), and the
  v2.2 manifest digest still begins `8680509e…`;
* the v2.3 manifest covers every file in the package and matches the bytes on disk;
* the boundaries hold: Gate 5 `NOT MET`, Stage 5 `CLOSED`, Gate 6 `NOT MET`, Gate 8 `OPEN`,
  maturity 87.5 % `HOLD` with Δ = 0.0, PR #36 `OPEN` and unmerged, PR #37 `DRAFT`, no gate or maturity
  credit claimed, and nothing handed to G8;
* the Ω h² = 0.12 benchmark is named only in the statement that it was not used, and no field in any
  artefact carries a fitted benchmark value (a blanket text scan is deliberately *not* used — the
  string occurs inside other numbers and inside the non-use statement);
* the corrected jet algebra satisfies the Leibniz rule (the v2.2 defect D1 in its simplest form);
* the adiabatic orders converge at k = 32, so the order-8 subtraction of the Hadamard test is
  converged and the test is not measuring a truncated series;
* the producer's deficit falls as k^(-2) with R² > 0.999, and the modulus residual equals the closed
  form `(W_n − ω)/(2ωW_n)` — the reason the modulus channel cannot certify;
* the cutoff ladder reproduces the analytic classification of k^(-4), k^(-3) and k^(-2) residuals as
  converged, logarithmic and power divergent, and flags an identically zero integrand as trivial
  rather than as convergence;
* the Hadamard artefact's verdict follows its own recorded evidence (`FAILED` exactly when the energy
  channel fails and the matched order is below 4), and the order-4/order-6 controls really do converge
  while the producer does not;
* the out-state class is one of the four allowed classes and equals the recorded measurement;
* items 2–5 of §6 carry `NO_NUMBER`, so no numerical energy density or relic density is issued;
* every endpoint row carries both the endpoint estimate and the measured spectrum, so the endpoint
  term cannot have been silently stripped;
* the decision records the sha256 of each source artefact and the hashes match the files;
* branch C is derived from the two recorded failure classes, not asserted.

## Commands

```
PYTHONPATH=. python ptum_v23_reproduce.py      # §1  (~95 s)
PYTHONPATH=. python ptum_v23_hadamard.py       # §2/§3 (~47 s)
PYTHONPATH=. python ptum_v23_observables.py    # §4-§7 (~12 s)
PYTHONPATH=. python ptum_v23_report.py         # the two markdown audits
PYTHONPATH=. python ptum_v23_decision.py       # §8
PYTHONPATH=. python ptum_v23_manifest.py       # §9, verifies v2.1 and v2.2 integrity
PYTHONPATH=. python -m pytest tests -q         # full suite
```

Every script is deterministic up to the generated timestamp; the SHA256 of each artefact is quoted in
the artefact itself and in the manifest.

## CI

CI status for the commit that carries this package is recorded in the pull request #37 conversation
and in the table below once the run completes. The package is not sealed before the run finishes, and
no push is made if a critical data contradiction appears.

| item | value |
|---|---|
| branch | `arena/df1d29e2-ptum-phase-transition-universe` |
| commit carrying the package | `b16ea03` |
| run | **51855625553** — `completed` / `success` |
| `python-regression` job | success (full suite, 572 passed / 1 skipped) |
| other jobs in the run | `adiabatic-band-convergence-audit`, `detect-bundled-archive`, `latex-build`, `twofield-lattice-classical-convergence`, `lattice-uv-cutoff-audit`, `prethreshold-mode-grid-audit`, `twofield-lattice-classical-smoke`: all success; the four scan/archive jobs are skipped by their own guards, not by this change |
| earlier runs on the branch | `51847987196` (`46d11d7`) and `51849130079` (`9cebf9b`), both success |

Documentation-only commits after `b16ea03` (this table, the manifest refresh) are covered by the same
workflow; the last run on the branch is the gate and its id is quoted in the pull request #37
conversation. Nothing in this package is sealed before that run reports.

## Data contradictions

None found that would block the push. Two bookkeeping points are recorded rather than hidden:

1. the v2.2 order-4 quantities are affected by the tooling defect D1 (disclosed, corrected numbers
   recomputed in v2.3, v2.2 bytes untouched);
2. the W₂ hypothesis F2 was *rejected*: an earlier reading of this audit compared values at different
   times, and the comparison is withdrawn in `REPRODUCTION_v2.3.json` with the numbers that replace it.
