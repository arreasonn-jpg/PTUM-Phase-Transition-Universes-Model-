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

Added 2026-12-01 (Y_He treatment, S4, X10):
- ptum_fisher_yhe_setup.py (was /tmp/fr4.py): 2 runs yhe_p/yhe_m
- ptum_fisher_bbn_setup.py (was /tmp/fr5.py): 5 runs with YHe = BBN
- ptum_fisher_yhe_analysis.py (was /tmp/fa4.py): fixed/free/prior
- ptum_fisher_bbn_table_analysis.py (was /tmp/fa5.py): BBN table link
- ptum_fisher_bbn_direct_analysis.py (was /tmp/fa6.py): direct check
- fa4/fa5/fa6_results.txt: outputs
These need the /tmp/fr/s4 runs of the derivative setup first
(derivative_runs.sh deletes /tmp/fr, so run these afterwards).

Added 2026-12-01 (Y_He treatment, HD single channel, X11):
- ptum_fisher_hd_yhe_setup.py (was /tmp/fr6.py): 7 runs in /tmp/fr/hd12
- ptum_fisher_hd_yhe_analysis.py (was /tmp/fa7.py)
- fa7_results.txt: output
Needs the /tmp/fr/hd12 runs of the derivative setup first.

Added 2026-12-01 (HD lensed l<=14000, X12):
- ptum_fisher_hd14_setup.py (was /tmp/fr7.py): 16 runs in /tmp/fr/hd14
  (no n_s second-step runs, unlike the 12000 set which has 18)
- ptum_fisher_hd14_analysis.py (was /tmp/fa8.py): needs /tmp/fr/hd12 too
- fa8_results.txt: output
