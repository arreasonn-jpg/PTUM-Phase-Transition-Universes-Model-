# Workstream B — Backreaction and two-field dynamics

Engines: `../engines/ptum_q76_core.py` (background + modes),
`../engines/ptum_q76_workstreams.py` (B1..B4)
Checks: `../evidence/Q76_BCD_CHECKS.json`

| file | content |
|---|---|
| `../evidence/Q76_B1_BACKGROUND_TESTS.json` | two independent formulations, constraint residuals, endpoint |
| `../evidence/Q76_B2_TRANSFORMATION_AUDIT.json` | psi=chi/a symbolic chain + numeric equivalence + code audit of every Q67..Q76 engine |
| `../evidence/Q76_B3_BACKREACTION.json` | independent reproduction of 64.84 and 8.04 |
| `../evidence/Q76_B4_PARAMETER_SCAN.json` | 8-axis sensitivity scan and region classification |

## Solver choice and why

The e-fold system is smooth and non-stiff -> Radau (implicit RK) is used for the
*background*, while DOP853 (explicit 8th order) is used for the oscillatory mode
ODE, where an implicit solver paid 20x for nothing.  This was measured: Radau
took > 1500 s on 3 moments where DOP853 takes 5 s.

The critical structural difference from Q74/Q75 is **formulation F2**: the
second-order Klein-Gordon system with `h` carried as a THIRD ODE component and
`x'' = -(3-eps) x' - 3 F'(x)/h^2`.  The Hamiltonian constraint is NOT imposed
anywhere after N = 0, so the Friedman constraint becomes a genuine residual test
(measured: 7.6e-13).

## Key results

* independent formulation F2 vs F1: dN = 1.3e-12, dx = 2.4e-12
* constraint residual without imposing it: 7.6e-13
* endpoint X = -1/sqrt(3) exactly; x_end = 0.98622808; h_end = 0.18033929
* **`dpsi/dN = (u' - u)/a`** — the Q75 correction is the ENDPOINT (a=1) value only
* code audit of every Q67..Q76 engine: **0** remaining uncorrected `u'` forms
* `64.839564` vs Q74 `64.8416647` (3.24e-5); `8.044788` vs `8.0449185` (1.62e-5)

## Verification status

* engine checks: B1..B4 = the B/C/D register `../evidence/Q76_BCD_CHECKS.json`,
  **23/23** (B 11, C 7, D 5)
* independent tests: 29 passed in `../tests/test_q76_integrated_closure.py`
  (includes the Klein-Gordon residual test, which pins the factor
  `dPhi/dPhi / (M_Pl H^2) = 3 F'(x)/h^2` — dropping the `1/(1 - X_*^2)`
  normalisation or the factor 3 fails it)

## Levels

| level | status |
|---|---|
| 1 — fixed-background modes | NUMERICALLY_REPRODUCED |
| 2 — perturbative backreaction | NOT_MET |
| 3 — self-consistent semiclassical | OPEN |
