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
