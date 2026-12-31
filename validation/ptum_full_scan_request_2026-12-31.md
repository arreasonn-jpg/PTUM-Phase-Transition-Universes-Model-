# PTUM exact-head full-scan request — 2026-12-31

## Purpose

Request a fresh exact-head execution of the existing long-running scientific
verification jobs on `ptum/scientific-consistency-fixes-2026-11-13`:

- the complete 100-trajectory homogeneous post-threshold scan;
- targeted solver-tolerance/output-grid convergence;
- paired 100-row, five-profile full-grid convergence.

This is a verification rerun, not a new physical model or a claim that the
homogeneous scan is a quantum-seeded inhomogeneous waterfall. The current
workflow previously skipped these jobs on the 2026-12-29 exact head because
the homogeneous ODE source was unchanged. The earlier 2026-12-17 full scan
remains historical evidence; this request checks the present branch head.

## Scientific invariants

- Exact threshold: derive `Phi_c` from the canonical `epsilon_H=1` endpoint.
- Preserve the declared metric signature `(-+++)` and revised waterfall mass.
- Keep the scan classified as homogeneous, classical, post-threshold sensitivity.
- Keep `quantum_vacuum_seeded=false`; do not reinterpret zero classical seeds.
- Do not change solver tolerances, acceptance thresholds, parameter grids,
  initial conditions, or classification rules for the purpose of obtaining
  a pass.
- Preserve all failed/null/undefined diagnostics in strict JSON.
- A successful workflow process does not automatically promote Gate 5 or 7.

## Requested review outputs

Inspect the raw strict-JSON artifacts, row counts and identities, integration
failure records, output-grid residuals, solver-tolerance comparisons,
classification stability, and artifact SHA-256 values. Update the acceptance,
claim-boundary, and scientific-corrections documents only after the artifacts
have been inspected. Any discrepancy must remain visible and must not be
relabelled as success.

## Status

REQUESTED. No new numerical result is asserted by this file.
