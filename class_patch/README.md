# PTUM proxy-fluid (pfd) patch for CLASS v3.2.0

Status: author-supplied code. The apply check below was
reproduced in a WSL session. No physics result of the
patched code is claimed in this file.

## Base
- upstream: https://github.com/lesgourg/class_public
- commit: aa92943e4ab86b56970953589b4897adf2bd0f99
- tag: v3.2.0 (git describe --exact-match)

## Patch
- file: ptum_pfd_class_v3.2.0.patch (329 lines)
- SHA-256: 370310fee44e4f84da2579960f5fa86549345d9fb6351b355aaae0276f6b71de
- made from the author's tree class_patch_build with
  git diff --binary
- touches: include/background.h, include/perturbations.h,
  source/background.c, source/input.c, source/perturbations.c
- *.bak_* files, the built classy .so and egg-info are
  not part of the patch

## Apply check (reproduced)
    git archive of the v3.2.0 commit, then
    git apply --check ptum_pfd_class_v3.2.0.patch   -> OK
    git apply ptum_pfd_class_v3.2.0.patch           -> applied
    (git warns about trailing whitespace at patch line 94)

SHA-256 of the patched files:

    726e7715...1194  include/background.h
    c44cf495...2b    include/perturbations.h
    cd82d903...6c    source/background.c
    fdea1137...5d    source/input.c
    7c8634f4...22    source/perturbations.c

(full 64-hex values: patched_files.sha256 in this directory)

The patched source files are byte-identical to the author's trees class_patch_build and class_public_pfd_perturb (15 of 15 compared source files).

## New parameter
Delta_N_fluid (default 0, must be >= 0).
Omega0_pfd = Delta_N_fluid * 7/8 * (4/11)^(4/3) * Omega0_g
rho_pfd ~ a^-4, p = rho/3.
Perturbations: delta' = -4/3 (theta + metric_continuity),
theta' = k^2 delta / 4 + metric_euler, no shear.

## Provenance of the MCMC chains
The author's Cobaya YAMLs point to
/work/class_public_pfd_perturb/python. The container
contents at run time were not inspected: not verified.

Full SHA-256 values of the patched files:
patched_files.sha256 (same directory).

## Licence
The lines added by this patch are offered under the MIT licence
(file LICENSE in this directory). The patch also contains context
lines of CLASS v3.2.0 and applies to CLASS, which is distributed by
its authors under its own terms. The v3.2.0 tree contains no
licence file, and the GitHub licence API reported none for
lesgourg/class_public when checked on 2026-12-01. No permission
beyond what upstream grants is claimed. If upstream objects, the
patch file will be removed and only the checksums kept.
