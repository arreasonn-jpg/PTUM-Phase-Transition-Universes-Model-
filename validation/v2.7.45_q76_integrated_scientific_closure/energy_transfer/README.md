# Workstream D — Energy transfer and conservation

Engine: `../engines/ptum_q76_workstreams.py` (D)

| file | content |
|---|---|
| `../evidence/Q76_D1_STRESS_TENSOR.json` | T_munu derived from the Lagrangian; rho and p |
| `../evidence/Q76_D2_EXCHANGE.json` | the exchange identities |
| `../evidence/Q76_D3_SIGN_CROSSINGS.json` | sign(Q_Phi) and the zero crossings of Phi*dPhi/dt |
| `../evidence/Q76_D4_CONSERVATION.json` | numeric + symbolic continuity |

## Results

* `rho = psidot^2/2 + (grad psi)^2/(2 a^2) + V`,
  `p  = psidot^2/2 - (grad psi)^2/(6 a^2) - V` (derived from T_munu, not assumed)
* `Q_Phi = +(1/2)(dm_eff^2/dt)<psi^2>`, `Q_psi = -(1/2)(dm_eff^2/dt)<psi^2>`,
  `Q_psi + Q_Phi = 0` identically
* `sign(Q_Phi) = sign(Phi*dPhi/dt)`; threshold `Phi*dPhi/dt = 0`.
  The 9 zero crossings in `0 <= tau <= 40` **decompose**:
  **5** where `Phi = 0` (this is Q75's five) and **4** turning points where
  `dPhi/dt = 0`.  Same counts on 2001 / 8001 / 20001-point grids.
* the continuity equation is an identity for constant m; with a running m_eff^2
  the excess is exactly `(1/2)(dm_eff^2/dt) psi^2`
* worst numeric residual over 9 (k_c, tau) points: **2.39e-08** relative

## How the numeric continuity check is done, and why not by finite differences

The identity is evaluated with **exact analytic derivatives**:
`chi'' = -P chi` from the mode ODE, `(a'/a)' = a''/a - (a'/a)^2 = -a^2 u^2/2`
from the background ODEs, `d(k_phys^2)/deta = -2 k_phys^2 (a'/a)` and
`d(m_eff^2)/deta = 2 m_psi^2 x (a u)/x_c^2`.

A 2-point finite difference CANNOT test this identity: for super-horizon modes
the two terms `d rho/deta` and `3(a'/a)(rho+p)` are each `~1e13`, opposite in
sign, and cancel to `~1e7`.  A difference with step `h` carries absolute error
`~ eps * 1e13 / h`, measured as a spurious relative residual of order **1**
that is independent of `h` and of the ODE tolerance.  That is round-off, not a
violation of conservation.  Q76 records the trap instead of reporting the
false failure.

**Unit trap (caught inside Q76):** the FRW friction in conformal time is
`3 (a'/a) = 3 a h`, **not** `3 h`.  Using `3 h` is a factor-`a` error and makes
the identity appear to fail at the 10% level.  Locked down by
`test_conformal_time_friction_is_3_a_h_not_3_h`.
