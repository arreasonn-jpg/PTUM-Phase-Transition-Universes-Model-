# Fisher forecast runs (2026-12-01)

Own computation, not a reproduction of the paper's forecast.

Files (copied unchanged from /tmp of the working session):
- ptum_fisher_derivative_setup.py (was /tmp/fr1.py)
- ptum_fisher_derivative_runs.sh (was /tmp/fr2.sh)
- ptum_fisher_analysis.py (was /tmp/fa1.py)
- fa1_results.txt: output of the analysis script

Limits:
- Paths are hard-coded to /tmp of one session
  (patched CLASS at /tmp/pc/class, outputs in /tmp/fr).
- Not run in CI. Not portable without edits.
- Needs CLASS v3.2.0 + class_patch (Delta_N_fluid).
- Spectra TT, TE, EE only; library: ptum_fisher_forecast.py.

Added 2026-12-01 (fiducial Delta N = 0.1, S4 only):
- ptum_fisher_dn01_setup.py (was /tmp/fr3.py): 17 runs in /tmp/fr_dn01/s4
- ptum_fisher_dn01_analysis.py (was /tmp/fa3.py): needs /tmp/fr/s4 too
- fa3_results.txt: output
Run from the repository root. The derivative_runs.sh now calls the
repository copy of the setup script; output paths stay in /tmp.
