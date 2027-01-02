# Workstream C — UV/IR, asymptotics, numerical convergence

Engine: `../engines/ptum_q76_workstreams.py` (C1..C5)

| file | content |
|---|---|
| `../evidence/Q76_C1_UV_ASYMPTOTE.json` | analytic vs Richardson-extracted k^2 coefficient |
| `../evidence/Q76_C2_CONVERGENCE.json` | 4 grids x 4 cutoffs x 3 quadratures x 2 tolerances |
| `../evidence/Q76_C3_IR_TACHYONIC.json` | exact P(k) > 0 boundary; tachyonic prescription |
| `../evidence/Q76_C4_STATE_DEPENDENCE.json` | dependence on the initial state |
| `../evidence/Q76_C5_ERROR_BUDGET.json` | numerical and physical error sources, kept separate |

## Two separate claims

* **UV asymptote** (VERIFIED): the exact integrand's `k_c^2` coefficient
  recovered by Richardson extrapolation agrees with the analytic
  `m_psi^2/(4 pi^2 a^5)` to **1.07e-6** at tau = 0, 20, 40.
* **Convergence of the UV-subtracted remainder**: reported separately in C2,
  with the grid spread, the cutoff sequence and the quadrature comparison.

## Tachyonic band

`P = khat^2 + a^2 m_eff^2 + (6 xi - 1) a''/a` is monotone in `khat^2`, so the
boundary is exact: `khat_c^2 = -(a^2 m_eff^2 + (6 xi - 1) a''/a)`, giving
`k_c = 0.653029 / 3.183503 / 4.729154` at tau = 0 / 20 / 40.

Where `P <= 0` the adiabatic series is **undefined**; no subtraction claim is
made there and the exact mode ODE is integrated without approximation.

## Error budget

Numerical and physical uncertainties are reported in **separate blocks** and are
never combined into a single error bar.  The cutoff dependence of the bare
variance measures the divergence; it is NOT a physical uncertainty.
