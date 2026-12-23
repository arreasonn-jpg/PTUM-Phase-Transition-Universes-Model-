# PTUM — Figure Provenance Matrix (v1.0)

Date: 2026-12-18 · Worktree `.conv_wt` @ `aadfd20` · Engine: `ptum_figure_provenance_audit.py` ·
Machine results: `figure_provenance_v1.0.json` (sha256 `446cf867ab7bba60…`).

**Rules applied (brief §4): PDF presence alone never counts as reproducibility; missing
producer → `FIGURE_PRODUCER_MISSING`; missing data → `SOURCE_DATA_MISSING` (or
`SOURCE_DATA_UNTRACEABLE` when a non-data trace exists); figures were NOT modified; no
reproduction directory was needed because no producer exists (attempt impossible, not merely
untried). Git history (`--all`, diff-filter=A) contains no producer script, notebook, gnuplot,
R, or Makefile for any figure.**

## Summary

- PDFs: **18**, all parse intact (pypdf), all single-page.
- Referenced by `main.tex`: **9/18** (9 figures are NOT cited by the manuscript).
- Reproducible from the repository: **0/18**.
- `FIGURE_PRODUCER_MISSING`: **18/18**.
- Source data: `SOURCE_DATA_MISSING` ×17, `SOURCE_DATA_UNTRACEABLE` ×1 (`fig_DE_viable_region` — mentioned only by `ptum_de_scan_reconstruction.py`, which *reads* assumptions FROM the PDF, a reader not a producer).

## Matrix

| # | PDF (sha256 prefix) | Creator / Producer (PDF meta) | CreationDate | tex | Claim (caption, truncated) | Producer script | Source data | Reproduction |
|---|---|---|---|---|---|---|---|---|
| 1 | `PTUM_F3_proxy_fluid_vs_free_streaming_dark_radiation.pdf` (28317ca25d1e) | - / MuPDF 1.28.0 | - | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 2 | `PTUM_F4_CMB_phase_shift_diagnostic.pdf` (5fac61040368) | Matplotlib v3.10.8, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260614102139Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 3 | `fig_BBN_consistency.pdf` (86236ad6aaa2) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516101655Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 4 | `fig_DE_viable_region.pdf` (5e631f3d6a9d) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260515152013Z | Y | Viable-region scan of the PTUM dark-energy sector. Left: best achievable \(\log_{10}(1+... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_UNTRACEABLE | not_attemptable |
| 5 | `fig_PTUM_creation_scale.pdf` (e733c08e756e) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260515154133Z | Y | Characteristic PTUM creation scales inferred from the observed scalar amplitude. The PT... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 6 | `fig_eft_validity.pdf` (1202c4c5d903) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516205751Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 7 | `fig_exact_vs_SR_all_lambda.pdf` (e746d140f565) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516081012Z | Y | Comparison of exact-background and slow-roll primordial predictions across the full \(\... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 8 | `fig_fluid_vs_freestream.pdf` (7bbbf9f06522) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516204705Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 9 | `fig_forecast_PTUM.pdf` (d9cdfb670abc) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516210229Z | Y | Detection capability matrix for PTUM observables with current and future experiments. T... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 10 | `fig_gamma_z_numerical_vs_analytic.pdf` (0cbbe34a22f1) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516095014Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 11 | `fig_lensing_potential_PTUM.pdf` (887f7742bf12) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516204259Z | Y | Fractional residuals of the CMB lensing potential power spectrum \(C_L^{\phi\phi}\) for... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 12 | `fig_model_flowchart.pdf` (2fc7aa289eaa) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260512202207Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 13 | `fig_multi_dN_residuals_raw.pdf` (8d9af92fc544) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260507163137Z | Y | Raw CMB TT residuals (left) and matter-power residuals (right) for PTUM proxy-fluid dar... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 14 | `fig_ns_r_plane_exact.pdf` (66de3b1c6100) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516081014Z | Y | PTUM predictions in the \(n_s\)--\(r\) plane using the exact-background calculation. Bl... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 15 | `fig_perturbation_stability.pdf` (9a5bc6b67330) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260516101902Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 16 | `fig_profile_likelihood_dN.pdf` (e7b5f7cf6257) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260517211915Z | Y | Left: binned maximum-posterior (MAP) envelope of \(\Delta N_{\rm fluid}\) constructed f... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 17 | `lcdm_vs_ptum_triangle.pdf` (53af529f25c8) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260512194552Z | **N** | *(not in main.tex)* | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |
| 18 | `ptum_final_triangle.pdf` (5ff548ed8583) | Matplotlib v3.10.9, https://matplotlib.org / Matplotlib pdf backend v3.10 | D:20260511111527Z | Y | Posterior distributions from the full PTUM likelihood analysis. The pfd amplitude peaks... | **FIGURE_PRODUCER_MISSING** | SOURCE_DATA_MISSING | not_attemptable |

## Findings

1. **0/18 figures are reproducible from the repository.** Every figure lacks a producer
   script; no raw-data binding exists for17/18. The manuscript's visual evidence chain
   (Gate 10 reproducibility) is **PDF-artifact-only**.
2. **Half the figure set (9/18) is not referenced by `main.tex` at all** — including both
   `PTUM_F3`/`PTUM_F4` diagnostics, `fig_BBN_consistency`, `fig_fluid_vs_freestream`,
   `fig_gamma_z_numerical_vs_analytic`, `fig_eft_validity`, `fig_perturbation_stability`,
   `fig_model_flowchart`, `lcdm_vs_ptum_triangle` (orphan artifacts; provenance and
   manuscript role both unestablished).
3. **Producer toolchain is partially recoverable from PDF metadata only**: Matplotlib
   3.10.8 (1 fig), Matplotlib 3.10.9 (most), MuPDF 1.28.0 (`PTUM_F3` — a converter, not a
   plot library, suggesting post-processing outside any repo tool). Parameters, commands,
   and package environments: **unknown for all 18**.
4. `ptum_de_scan_reconstruction.py` documents that at least one figure's assumptions are
   **not stated in the text** and must be read from the PDF — an explicit text/figure
   provenance gap acknowledged in-repo.

## Status

| Item | Status |
|---|---|
| Figure PDF integrity (parse/pages) | **VALIDATED** (18/18 intact) |
| Figure reproducibility (regenerate from repo) | **NOT MET — FIGURE_PRODUCER_MISSING ×18** |
| Source-data binding | **NOT MET — SOURCE_DATA_MISSING ×17, UNTRACEABLE ×1** |
| Manuscript figure citation coverage | **UNRESOLVED** (9/18 cited) |
| Effect on prior results | none — figures unchanged, no claim restated |

Feeds Gate 10 (`PARTIAL`) and the final report question “18 figürden kaçı üretilebilir”: **0/18**.
