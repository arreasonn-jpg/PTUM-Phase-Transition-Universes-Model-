# PTUM Reproducibility Notes

**Review snapshot:** 2026-11-13  
**Canonical repository:** https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-

## 1. Public repository and historical reference

The active repository reviewed for this branch is:

```text
https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-
```

Earlier package metadata referenced:

```text
https://github.com/ErdemEsa/ptum-cosmology.git
```

The legacy URL returned HTTP 404 through the GitHub repository API during the 2026-11-13 review. This does not prove whether the repository is private, renamed, or deleted; its contents could not be verified from the current connection.

## 2. Evidence-based code availability

| Item | Current status | Evidence boundary |
|---|---|---|
| Manuscript source | Present | `main.tex` is tracked |
| Historical manuscript PDF | Present | `main.pdf` predates current branch corrections; not a current build |
| Figure artifacts | Present | Tracked under `figures/` |
| Scalar homogeneous simulation | Present | `ptum_task1_simulation.py` |
| Inflation background integrator | Present | `ptum_inflation_background.py` |
| High-resolution homogeneous scan runner | Present | `ptum_task1_scan.py`; expects 100 trajectories |
| Frozen Mathieu/Floquet solver | Present | `ptum_floquet.py` |
| Linear expanding-background mode solver | Present | `integrate_expanding_mode` in `ptum_floquet.py`; supplied backgrounds only |
| Finite-band momentum integration | Present | `integrate_expanding_spectrum`; no IR/UV extrapolation or convergence claim |
| Covariant action registry | Present | `ptum_covariant_action.py`; algebraic representation/dimension checks only |
| Python regression tests | Present | `tests/`; 147 tests pass locally (clean clone at a4356ba: 132 passed, 2 skipped without sympy); CI runs only `tests/test_ptum_consistency.py` |
| CLASS v3.2.0 patch source | Present (local commit b3f1c91; push pending licence check) | `class_patch/ptum_pfd_class_v3.2.0.patch`, SHA-256 `370310fee44e4f84da2579960f5fa86549345d9fb6351b355aaae0276f6b71de`; force-added because `.gitignore` ignores `*.patch`; the v3.2.0 tree has no licence file and the upstream licence has not been checked |
| PTUM.zip archive | Removed by the author (not needed) | Not needed for the checks below. **Correction (2026-12-10):** an earlier version of this row stated that a 105 MB `PTUM.zip` blob "remains in git history". That is stale. The remote repository measures 9,940 KB through the GitHub API and a fresh full clone packs 6.3 MiB, so no such blob is present and **no history rewrite is required**. The archival decision below is therefore free of legacy constraints. |
| CLASS patch clean-tree apply check | Reproduced locally | `git apply --check` passes on a `git archive` of tag v3.2.0 (aa92943e); patched-file hashes are in `class_patch/patched_files.sha256`; 15 of 15 compared source files are identical to the author's `class_patch_build` and `class_public_pfd_perturb` trees; the patched code was built and gives unpatched TT/EE at DeltaN=0; the author's 2026-05-02 `class` binary gives identical TT/EE (difference 0.0) to this build at DeltaN=0, 0.1 and 0.31 |
| Production Cobaya YAML files | Present on the author's machine, not in the repository | Read-only inspection of likelihoods, priors and sampler settings; final runs use Uniform[0,0.5] on `Delta_N_fluid` (0.3 in one test run); no [0,1] or [0,3] reruns found |
| Full MCMC chains | Present on the author's machine, not in the repository | Posterior summaries recomputed from the stored chains (not an independent resampling); convergence statements in the paper replaced by recomputed values; the Planck+BAO production run is not converged (sampler R-1 0.39 to 0.78) |

## 3. Current CI status
The workflow is `.github/workflows/ptum-scientific-tests.yml`; its Python dependencies are pinned in `requirements-ci.txt`.
Run numbers quoted in earlier versions of this file (43400134268, 43405427845) are historical and superseded; query the current state with `gh run list --branch <branch>`.
Until 2026-12-01 the pytest step ran only `tests/test_ptum_consistency.py`. The workflow was then changed to run the whole `tests/` directory (sympy-dependent tests are skipped because sympy is not in `requirements-ci.txt`). The first CI run after that change must be checked; a passing local run is not a CI result.
## 3a. Raw-evidence archiving policy (2026-12-10)

The numerical claims in this repository are evidenced by machine-readable JSON plus SHA-256
checksums (`reports/ptum_work_package_verification_2026-12-10.json`, `audit/`). The raw `.npz`
field dumps and logs behind those numbers live outside Git. Policy, adopted after the audit in
`reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md`:

1. **Raw binaries are not committed to Git** and are not added to Git LFS. LFS bandwidth quotas
   become a reproducibility hazard for reviewers who clone, and binary churn makes the history
   unreadable.
2. **In-tree, per-artifact:** the SHA-256 digest, the generating script path, the exact command and
   the strict-JSON summary. This is the existing `evidence_sha256` pattern and it is sufficient to
   prove that a published binary is the one the report was computed from.
3. **Out-of-tree, raw binaries:** one versioned external archive (Zenodo or OSF) with a DOI,
   cited here and in the manuscript's data-availability statement. The archive is frozen per
   release; no file is overwritten in place.
4. **No history rewrite is needed.** The remote repository is 9,940 KB, so the archival decision
   does not have to work around any legacy large blob.

Nothing about this policy weakens Gates 9 or 10: both require an *accessible* record, not a Git
record. What they still require — and what is still missing — is an independent rerun, not more
storage.

## 4. Requirements to make the CLASS/Cobaya claim reproducible

To claim that the CLASS v3.2.0 patch is publicly available and independently applicable, the repository must expose:

1. The exact patch file as a tracked, individually reviewable source file.
2. The exact upstream CLASS version and commit SHA.
3. A cryptographic checksum for the patch.
4. The clean-tree apply command.
5. A reproducible log showing the patch applies without conflicts.
6. A build/test command and successful output.
7. The exact production Cobaya YAML files, likelihood versions, dataset versions, parameter priors, and sampler settings.
8. Full chains or an accessible archival record with checksums and enough metadata to reproduce posterior summaries and model comparison.

Status of the claim: the patch applies to a clean v3.2.0 tree and builds, and chain-derived summaries were recomputed from the author's stored chains. Items 7 and 8 (YAML files, chains) remain on the author's machine and are not distributed, and the chains were not independently resampled. The statement that the CLASS/Cobaya analysis is independently reproducible therefore remains **not established**.

## 5. Reproduction commands

From a clean checkout of the correction branch:

```bash
python -m pip install -r requirements-ci.txt
python -m pytest -q tests/test_ptum_consistency.py
python ptum_task1_scan.py
latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error main.tex
```

The 100-trajectory scan is a homogeneous post-threshold sensitivity study, not an inhomogeneous quantum-seeded waterfall simulation. Its output must be inspected and subjected to timestep, solver-tolerance, and output-grid convergence before any physical regime conclusion is accepted.

The expanding-background mode solver requires supplied histories (a(t),H(t),\Phi_{\rm res}(t)). It does not generate a self-consistent PTUM background, include backreaction/rescattering, or by itself yield a relic abundance.

## 6. Reproducibility boundary

A passing Python test suite is necessary but not sufficient. The project is not 10/10 until the latest CI and LaTeX build pass, the complete 100-trajectory scan is validated, all relevant numerical convergence studies are supplied, the CLASS/Cobaya pipeline is independently reproducible, and the microscopic waterfall, resonance, reheating, and proxy-fluid claims are supported by the required calculations.

## 2026-11-13 follow-up: nonlinear lattice status

The manuscript's former nonlinear-lattice subsection has been replaced.
The current canonical repository does not expose an individually
reviewable PTUM lattice solver, full run configuration, raw field
configurations, or diagnostic artifacts sufficient to reproduce the
previously described numerical outputs. Consequently, the historical
grid-size, energy-conservation, Floquet, relic-density, defect, and
entropy values are not treated as verified results. A future release
must provide the solver/version, action and discretization, physical
initial-state prescription and UV treatment, fixed seeds, energy
bookkeeping, raw outputs, checksums, and volume/grid/timestep/ensemble
convergence.

The current numerical evidence remains limited to the homogeneous
two-field background and linear modes on prescribed external
background histories. The proxy-fluid closure remains phenomenological.
Two regression tests now guard the manuscript's claim boundary; their
latest CI result is pending.


## 2026-11-15 current-source three-solver scan comparison

The full homogeneous post-threshold scan was run with Radau
(workflow 43703987436), BDF (workflow 43705977596) and DOP853
(workflow 43753469944). The current-source DOP853 execution branch
was created from PR #2 source commit
`bebd0bd1e5f75e31d3d0ba8dfe84a9b53293bea0`. The subsequent PR #2
changes through the audit update modify manuscript, tests and
documentation only; the scan and simulation implementation are
unchanged.

All three artifacts contain the same ordered 100-row initial-condition
grid. Radau and BDF each complete 98/100 integrations and hit the
1,000,000-RHS engineering guard on the same two rows. DOP853 completes
100/100 at the same `rtol=1e-9`, `atol=1e-12`, output grid and
RHS guard. The two DOP853-only rows are non_quartic, but they have
no successful Radau/BDF counterpart and therefore lack independent
cross-method validation.

Across the 98 rows successful under all three methods, all regime
labels are identical. DOP853/Radau maximum relative differences:
`final_Phi` 3.1589e-9, `final_Phi_dot` 1.1799e-7,
`final_psi` 4.7689e-7, `final_psi_dot` 9.1140e-6,
`final_H` 2.8607e-10, `final_rho_total` 5.7215e-10,
`w_final` 1.8036e-8, `Q_final` 5.9411e-8, and
`virial_final` 1.7698e-7. These are pairwise solver differences
on the common successful subset. They are not a substitute for
tighter-tolerance runs or output-grid convergence.

DOP853 regime counts are:
- High-scale threshold-matched: 48 non_quartic, 2
  insufficient_oscillation_data, zero quartic_achieved.
- Low-scale underdamped control: 43 non_quartic, 7
  insufficient_oscillation_data, zero quartic_achieved.

The full scan is now complete under DOP853 for the declared finite
homogeneous grid. It does not establish an inhomogeneous quantum-
seeded waterfall, backreaction, rescattering, a microscopic
proxy-fluid realization, relic abundance, or observational validity.


## Targeted DOP853 convergence artifact (workflow 43754922200)

The convergence-only workflow tested four representative trajectories
with 36 integrations: three tolerance pairs (1e-9/1e-12,
1e-10/1e-13, 1e-11/1e-14) and seven output grids
(4,001, 8,001, 16,001, 32,001, 64,001, 128,001, 256,001).
All 36 integrations succeeded and the script's targeted stability
flag is true for all four cases.

Across tolerance changes, maximum final-state relative difference
was 4.75e-7 and maximum relative difference in Q/w/virial diagnostics
was 3.48e-7. Across 128,001 -> 256,001 output samples, all regime
labels, quartic flags and late-half-cycle counts were unchanged.
Maximum absolute differences were 7.57e-4 in Q_final, 2.57e-4 in
w_final, 2.25e-4 in virial_final and 6.05e-4 in the maximum
finite-difference continuity diagnostic. The thresholds used are
provisional and apply only to these four selected trajectories:
1e-6 final-state relative, 1e-5 classification relative and 1e-3
absolute for the listed output-grid diagnostics.

Artifact ZIP SHA-256:
`d4f80abf0e2705d3d019e67855592efaf7242ee96a90f970798119748a6bfe51`.
Extracted JSON SHA-256:
`f99e7da8644c399e3bb5ff6d6b08cbffe272ab75c99faad311689fa283a71899`.

This targeted study does not establish convergence of the complete
100-row scan. It does not simulate an inhomogeneous quantum-seeded
waterfall or establish a relic abundance.

## Correction note (2026-11-30)

The statement that Radau and BDF each complete 98/100 integrations
applies to the source trees of the earlier scans (reproduced at commit
4227a3e). At the current source all three solvers complete 100/100 with
no RHS-guard exhaustion and identical regime labels (89/6/5). See
PTUM_CLAIM_BOUNDARY.md, correction note of the same date, and main.tex
Section 2.4. The Mukhanov-Sasaki 200-mode result remains author-reported;
ptum_ms_modes.py is a partial re-implementation with stated assumptions.


## 2026-11-27 exact-head repository and CI audit

**Source:** canonical branch head d2f15928ba6af8b75b0dc9d823d0a291acbf22f3.  
**Tracked tree:** 86 entries, recursive tree response not truncated.

The tracked tree contains PTUM.zip (6,248,335 bytes), the manuscript,
figures, Python modules, one CI workflow, and regression tests. Outside
that archive, the tree contains no individually reviewable CLASS patch
or diff, no production Cobaya YAML configuration, no MCMC chain files,
and no raw likelihood/data bundle. The archive exists, but its contents
remain unverified; its presence is not evidence that it contains a
valid patch or complete pipeline. No claim about the archive's internal
contents is made here.

Workflow 45971792497 ran on the exact source head above and completed
successfully:
- 227 Python tests passed.
- The four-trajectory, two-scale smoke scan completed 4/4 with zero
  integration failures. Its strict JSON contains no NaN/Infinity.
  Exact endpoint matching gives Phi_c/M_Pl=0.9862280831209068, and
  every row declares quantum_vacuum_seeded=false. The largest sampled
  chain-rule continuity residual is 3.3603e-12.
- The 11-grid bare-lattice UV audit passed as a diagnostic. It still
  records zero-point energy, with vacuum_subtraction_applied=false,
  counterterms_applied=false and continuum_limit_claimed=false.
- The manuscript built to a 49-page PDF. On the final LaTeX pass there
  were 79 Underfull hboxes, zero Overfull hboxes and no unresolved
  citations/references. Initial-pass forward-reference warnings were
  resolved on the second pass.

The full 100-row scan, full-grid convergence and scan-convergence jobs
were skipped by workflow conditions. Their earlier artifacts are not
revalidated by workflow 45971792497. This addendum supersedes the
historical 51-test/pending-CI snapshot above.

**Gate 9 remains NOT MET.** The exact CLASS upstream commit, patch
source/checksum, clean-tree apply/build log, production Cobaya YAMLs,
likelihood/data versions and independently rerunnable chains are still
not available as a verified package. No observational result is
reclassified as independently reproduced.


## 2026-11-27 exact-head software/build recheck

The branch head ce5c7fe40ab89ac2efa3a378df7344fea678d8ed was
verified by workflow [45973043125](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45973043125):
228 Python regression cases passed; the two-scale smoke scan completed
4/4 with zero failed integrations; the 11-grid bare-WKB UV audit passed;
and the 49-page manuscript PDF built. The final LaTeX pass retained
81 Underfull hboxes, zero Overfull hboxes, and zero unresolved
references/citations. The full 100-row scan and paired convergence jobs
were skipped on this test/documentation-only head. The bare-WKB audit
still retains zero-point energy, applies no vacuum subtraction or
counterterms, and makes no continuum-limit claim. The tracked PTUM.zip
archive remains uninspected; CLASS/Cobaya inputs and chains remain
unverified.


## 2026-11-28 exact-head R1.5 CI and LaTeX follow-up

Workflow [46130156148](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46130156148)
on head 0fd308c57be4c71acd1a341e1edc98efa4f17e9a passed 231 Python
tests, 4/4 smoke trajectories, and the 11-grid bare-WKB UV audit. The
smoke had zero integration failures. The PDF built to 49 pages, but
the new source equation produced one 49.91374pt Overfull hbox and
81 Underfull hboxes. The source equation was split into aligned lines
for exact-head rebuild. The long 100-row scan and paired convergence
jobs were skipped because the simulation source did not change.


## 2026-11-28 exact-head R1.5 artifacts and build

Workflow [46130428147](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46130428147)
on commit 93d9bea4ac92d64fe8320e36e4d6f22976d0383c passed 232 tests,
4/4 smoke trajectories with zero failed integrations, the 11-grid
bare-WKB UV audit, and the 49-page manuscript build. The final LaTeX
pass has zero Overfull hboxes, 87 Underfull hboxes, zero unresolved
references/citations and zero final-pass warnings.

The smoke artifact is strict JSON with four rows, exact
Phi_c/M_Pl=0.9862280831209045, quantum_vacuum_seeded=false and maximum
chain-rule continuity residual 3.2166235e-12. The two zero-seed rows
remain exact classical invariant controls; the nonzero seeds are
classical, not quantum vacuum fluctuations. Its ZIP SHA-256 is
9e345475f4cfbb62851cff3b799251043f49c44f42bfc44ec36a27782e0753dc;
the contained JSON SHA-256 is
d3d85207367776136410b324d078279984224dfe1d707b43590e14700fb6e179.

The UV artifact has 11 grids, high-cutoff bare-stress slope 3.8822732966,
and fixed-spacing volume-density spread 2.38067e-13. It explicitly
retains zero-point energy, applies no vacuum subtraction or counterterms,
and makes no continuum-limit claim. Its ZIP SHA-256 is
c6dd2af32bd338179e6b8d1a789fb6144745117ccf88bebeca238a7ea86e7f8f;
the contained JSON SHA-256 is
260730f3857d1b65433cd131f8c7256c006c85c69e415e1fe816ad1cf95a430.

The full 100-row scan and paired convergence jobs were skipped because
the simulation source was unchanged. PTUM.zip remains uninspected and
the independent CLASS/Cobaya pipeline remains unverified.


## 2026-11-28 exact-head R1.6 finite-band convergence audit

Exact source head 00784e748d73fded40fd962ddfa912a2c283ea27,
workflow [46131831457](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46131831457).
The 234-test regression suite passed. The two-scale homogeneous smoke
scan completed 4/4 with zero integration failures; the 11-grid bare-WKB
UV audit passed; the new finite-band adiabatic audit passed; and the
49-page manuscript built. The final LaTeX pass had zero Overfull
hboxes, 87 Underfull hboxes and no final-pass unresolved references,
citations or warnings.

The new audit compares fourth-order stress and second-order variance
subtraction for a free Minkowski squeezed state with independent adaptive
quadrature. Finest relative errors were \(3.4540\times10^{-8}\),
\(5.6879\times10^{-8}\), and \(1.5029\times10^{-8}\) for fixed-band
resolution; \(9.5435\times10^{-8}\), \(7.3476\times10^{-10}\), and
\(1.7819\times10^{-7}\) for UV extension; and
\(1.2206\times10^{-7}\), \(5.6879\times10^{-8}\), and
\(1.7896\times10^{-7}\) for IR extension (rho, pressure, variance).
The Wronskian error is below \(10^{-12}\). The artifact ZIP SHA-256 is
463ff9083d55b67f5c1cdca8b63fe8b59e6bdb2ce49b8fc6f7a17702085a3298;
the contained JSON SHA-256 is
83c82117e93b7188a9e5a65ec1a6f51eaefa81c68c0732908a8e0d2ccd475633.

The full 100-row homogeneous scan and paired scan-convergence jobs were
skipped because the simulation source was unchanged. The separate
11-grid lattice artifact still retains bare zero-point energy and makes
no vacuum-subtraction or continuum-limit claim. The new finite-band
control is not a PTUM waterfall, interacting renormalization,
self-consistent backreaction or relic calculation. PTUM.zip and the
independent CLASS/Cobaya package remain unverified.




## 2026-11-29 exact PTUM.zip content inspection

The archive-inventory job in workflow 46250263155 ran on source head
65e6c28533fc2397828b5eee61d556fe4521de12 and uploaded artifact
15259012371. The outer inventory artifact SHA-256 is
8a9de4d0fcf8cf032b7d81e183f7a59c9873c06cb4542ccb463a0dd8d2580a60;
the inventory JSON SHA-256 is
286699c629bab94c1afe9e4852357d4a9c4fdfe30138df8d8dc57f60aa1572bb.

The nested PTUM.zip is 6,248,335 bytes, has SHA-256
d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac,
passes ZIP CRC validation, and contains 38 non-directory entries. Its
contents are manuscript/source and PDF files, figures, LaTeX logs and
auxiliary outputs, journal class files, cover-letter/highlights material,
and the existing audit/manifest/claim-boundary notes. The complete
entry list was inspected. The archive contains no CLASS patch/diff/source,
no production Cobaya YAML, no pinned dependency lock, no MCMC chain,
no raw likelihood/data bundle, and no CLASS commit metadata. Every
candidate group in the machine-readable inventory is empty.

The audit scope is explicitly inventory-only:
patch_applied=false, class_built=false, cobaya_executed=false, and
posterior_independently_reproduced=false. This is now direct evidence
about the contents of this exact archive snapshot, rather than an
uninspected-archive statement. It does not prove that external or private
copies do not exist. Gate 9 remains NOT MET; the exact upstream CLASS
commit/patch, complete Cobaya inputs and likelihood data, and rerunnable
chains are still required.




### 2026-11-29 exact-head software/build check

Workflow 46250263155 on exact head
65e6c28533fc2397828b5eee61d556fe4521de12 completed successfully:
244 Python tests passed; the two-scale smoke scan completed 4/4 with
zero failed integrations; the 11-grid bare-WKB audit and the free-field
finite-band IR/UV/grid convergence audit passed; and the CLASS/Cobaya
archive-inventory job completed. The manuscript built to 49 pages.
The final LaTeX pass had zero Overfull hboxes, 87 Underfull hboxes,
and no unresolved references/citations or final-pass LaTeX warnings.
The full 100-row scan and paired scan-convergence jobs were skipped
because the homogeneous simulation source was unchanged.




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
