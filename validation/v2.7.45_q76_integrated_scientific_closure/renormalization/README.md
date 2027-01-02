# Workstream A — Renormalization closure

Engine: `../engines/ptum_q76_renormalization.py` (no Q67..Q75 import)
Checks: `../evidence/Q76_A_CHECKS.json` (14/14)

| file | content |
|---|---|
| `../evidence/Q76_A1_OPERATORS.json` | operator table, FRW reductions, dimensional classes, the FIVE separate counts |
| `../evidence/Q76_A2_DIVERGENCES.json` | a_1 / a_2, the xi-1/6 structure, the conformal point, dimensional consistency, the verdict on Q75's claim |
| `../evidence/Q76_A3_FRC1_CONDITIONS.json` | seven FRC-1 candidates: definition, required input, availability, fixing power |
| `../evidence/Q76_A4_CPSI_SCALE.json` | the c_psi dimensional audit and the resolution of the factor-10 discrepancy |
| `../evidence/Q76_A5_RENORM_DECISION_MATRIX.json` | the decision matrix |

## Result

* geometric operators dim <= 4 (mod total derivatives): **4**
* off-shell local counterterms with psi: **8** (Gaussian sector: **6**)
* conditions for the psi two-point function: **2**
* conditions for <T_munu>: **6**
* conditions for one observable: **observable dependent**

These five numbers are NOT equal and are not treated as equal.

* **Q75's natural scale was wrong by exactly 1/lambda_psi = 10.**
  `m_psi^2/(8 pi^2) = 1.266515e24 GeV^2`; Q75 quoted `psi_min^2/(8 pi^2)`
  = `|m_eff^2|/(lambda_psi 8 pi^2)`.
* **Q75's `(xi_psi - 1/6) R psi^2/(8 pi^2 eps)`**: the structure and the
  `(xi-1/6)` factor are right (confirmed from `a_1 = M^2 - R/6`, and the 4D
  conformal point of `-Box + R/6` verified symbolically).  The **object** is
  `<psi^2>` (a_1), not `<T_munu>`; and the R psi^2 counterterm is generated
  from `a_2` with coefficient `3 lambda_psi (xi - 1/6)`, so the missing
  `lambda_psi` is not a convention.
* **FRC-1 has no physical anchor**: 7 candidates, 0 physically selected.
* No numerical value was chosen for the finite part; `c_psi < 1` is a
  self-consistency bound, not a measurement.
