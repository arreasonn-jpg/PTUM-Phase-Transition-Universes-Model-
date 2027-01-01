# Regression and CI — v2.5

## Local suite

```
609 passed, 1 skipped, 5 warnings in 211.84s (0:03:31)
```

Collected: 610 · passed: 609 ·
skipped: 1 · duration: 211.84 s.

The v2.5 test module adds 20 tests. The test count does not enter the maturity,
and no test asserts a physical result — they assert structure, conventions, bookkeeping and the
consistency of the artifacts with each other.

## Manifest integrity

| package | files checked | untouched |
|---|---|---|
| v21 | 36 | True |
| v22 | 16 | True |
| v23 | 10 | True |
| v24 | 14 | True |

## Artifact checks

* `HADAMARD_STATE_CONSTRUCTION`: certification_all_pass = True
* `RENORMALIZED_STRESS_ENERGY_AUDIT`: certification_all_pass = True
* `LOCAL_QUANTUM_OBSERVABLES`: certification_all_pass = True
* `QUANTUM_ENERGY_TRANSFER_AUDIT`: certification_all_pass = True
* `BACKREACTION_VALIDITY_AUDIT`: certification_all_pass = True
* `G6_G8_PHYSICAL_DECISION`: certification_all_pass = True

Findings (checks that are measurements, not gates):

* `none`

## CI

CI result is recorded in the pull request body after the run; nothing in this package is called sealed before CI completes.
