# PTUM Library Package Manifest

**Review snapshot:** 2026-11-13  
**Canonical repository:** https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-

## Tracked manuscript/library assets

The repository contains the manuscript source `main.tex`, a historical
`main.pdf`, figure PDFs under `figures/`, the journal class files,
cover-letter/highlights material, and the supplementary-note source/PDF.
The tracked `main.pdf` predates the current scientific corrections and
must not be treated as the current compiled manuscript. A fresh PDF must
come from a successful CI LaTeX artifact.

Generated LaTeX auxiliary files, temporary compile logs, and stale
homogeneous-scan JSON outputs are not source artifacts and are excluded
from the scientific correction branch. The CI workflow publishes fresh
build and scan outputs as workflow artifacts when those jobs complete.

## Scientific source modules

The current correction branch also contains:
- `ptum_task1_simulation.py`: homogeneous two-field background model;
- `ptum_inflation_background.py`: exact single-field inflation endpoint and post-end trajectory matching;
- `ptum_task1_scan.py`: 100-trajectory homogeneous post-threshold sensitivity scan;
- `ptum_floquet.py`: frozen Mathieu monodromy, linear expanding-background mode evolution, and finite-band momentum integration;
- `ptum_covariant_action.py`: algebraic gauge-representation and operator-dimension registry;
- `tests/test_ptum_consistency.py`: 51 regression tests on the current branch;
- `PTUM_10_OF_10_ACCEPTANCE.md`: evidence gates and current scientific status.

These modules do not collectively constitute a self-consistent nonlinear
waterfall/reheating/relic-abundance simulation. See
`PTUM_CLAIM_BOUNDARY.md` and `PTUM_REPRODUCIBILITY_NOTES.md`.

## CLASS/Cobaya code-availability status

Historical package metadata referenced
`https://github.com/ErdemEsa/ptum-cosmology.git`. That URL returned
HTTP 404 through the 2026-11-13 repository API review. The current
canonical repository inventory does not expose the CLASS v3.2.0 patch
as an individually reviewable tracked source file. A `PTUM.zip`
archive name is not proof of its contents; the archive was not inspected
in this review.

Therefore public availability and clean-tree apply verification of the
CLASS patch are **UNVERIFIED**. The exact patch, target CLASS commit,
checksum, apply command, build log, production Cobaya configurations,
and full chains are still required for an independent reproduction.

## Reproducibility boundary

The Python environment is pinned in `requirements-ci.txt`, and the
scientific workflow is defined in
`.github/workflows/ptum-scientific-tests.yml`. The current branch has
51 regression tests, but the latest full CI run is pending at this
snapshot. The 100-trajectory scan and current LaTeX build are not yet
claimed as passing.

Passing CI is necessary but insufficient for 10/10. The remaining
physics gates include coupled quantum-seeded inhomogeneous waterfall
dynamics, backreaction/rescattering, converged expanding-background
mode production, a microscopic proxy-fluid realization, reheating and
entropy history, and independent CLASS/Cobaya reproduction.


## 2026-11-27 current-source audit

This addendum supersedes the historical 51-test/pending-CI snapshot in
the original manifest. The exact source head is
d2f15928ba6af8b75b0dc9d823d0a291acbf22f3. Its recursive Git tree has
86 entries. PTUM.zip is tracked at 6,248,335 bytes, but its internal
contents are unverified. No individually reviewable CLASS patch,
production Cobaya YAML, MCMC chain file or raw likelihood/data bundle
appears as a separate tracked path outside the archive.

Exact-head workflow 45971792497 completed successfully: 227 tests
passed; the two-scale smoke scan completed 4/4 with no integration
failures and explicitly no quantum vacuum seeds; the 11-grid bare-WKB
UV audit completed; and the 49-page manuscript PDF built. The final
LaTeX pass had 79 Underfull boxes, no Overfull boxes and no unresolved
references/citations. The full 100-row and convergence jobs were
skipped, not passed.

These software/build results do not satisfy the quantum waterfall,
renormalization, relic/backreaction or independent CLASS/Cobaya gates.


## 2026-11-28 R1.6 current-source addition

The branch adds ptum_adiabatic_band_audit.py, a strict-JSON free-field
Minkowski squeezed-state audit for fourth-order stress and second-order
variance subtraction. Exact-head workflow 46131831457 passed 234 tests
and the new IR/UV/grid convergence job. The result is a finite-band
free-field control only; it is not a PTUM waterfall, interacting
renormalization, backreaction or a relic prediction. The full 100-row
scan and paired convergence jobs were skipped because the homogeneous
simulation source was unchanged.




## 2026-11-29 PTUM.zip content inspection

The current PTUM.zip was inspected through the exact-head archive
inventory artifact from workflow 46250263155. It is a valid ZIP with
38 non-directory entries, size 6,248,335 bytes, and SHA-256
d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac.
The contents are manuscript, figures, LaTeX outputs/logs, journal class
files, and project notes. The archive inventory identifies no CLASS
patch/diff/source, Cobaya YAML, pinned dependency lock, chain, raw
likelihood/data bundle, or CLASS commit metadata; all CLASS/Cobaya
candidate groups are empty.

The archive audit is inventory-only. It did not apply a patch, build
CLASS, execute Cobaya, or reproduce a posterior. This exact archive
snapshot therefore does not satisfy Gate 9. External/private source
packages are not ruled out by this repository inspection.




## 2026-11-29 exact-head R0.5 and archive regression verification

Exact source head 208b2e0d06ce8a7448e01d2fcf38b674d58169a4 was verified
by workflow [46250821541](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46250821541):
- 245 Python regression tests passed, including the local heat-kernel total-derivative/current checks and the pinned PTUM.zip inventory test.
- The four-trajectory two-scale smoke scan passed 4/4 with zero failed integrations.
- The 11-grid bare-WKB UV audit, finite-band free-field IR/UV/grid convergence audit, and CLASS/Cobaya archive-inventory job all passed.
- The manuscript built to 49 pages. The final LaTeX pass had zero Overfull hboxes, 87 Underfull hboxes, and no unresolved references/citations or final-pass LaTeX warnings.
- The 100-row scan, targeted scan-convergence and paired full-grid convergence jobs were skipped because the homogeneous simulation source was unchanged.

The PTUM.zip inventory test pins the inspected 6,248,335-byte archive
to SHA-256 d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac.
It confirms 38 non-directory entries and no CLASS/Cobaya reproduction
input candidates. The archive audit remains inventory-only and does not
apply a patch, build CLASS, execute Cobaya, or reproduce a posterior.
Gate 9 remains NOT MET. Gate 5 remains NOT MET. Gate 10 remains PARTIAL
because 87 Underfull hboxes persist and the long scan jobs were skipped.
