# PTUM Verification and Closure Report (2026-12-10)

**Date:** 2026-12-10  
**Branch:** `arena/17e62047-ptum-phase-transition-universe`  
**Unified upstream heads:**
- `origin/ptum/full-grid-convergence-2026-11-15` (`04192ca1f2997e1e50a6a4ca3dfbd58e812276e4`)
- `origin/ptum/scientific-consistency-fixes-2026-11-13` (`52ebb23`)
- `origin/ptum/c-table3-covariant-2026-12-02` (`a8041be663b1e17264de9a9a42eabf2e9c39161f`)

**Machine-verifiable artifact:** `reports/ptum_work_package_verification_2026-12-10.json`  
**Canonical JSON SHA-256:** `7b913124e50651158cbf9d0e3f6a847f8101e118bfd40e12b402710bf3e36c39`

---

## 1. Executive Summary

Following the handoff report (`reports/PTUM_THREE_DAY_PROGRESS_REPORT_2026-12-10.md`), all completed numerical results have been **independently reproduced and verified from source**, and the remaining bounded engineering/diagnostic tasks have been **resolved and regression-tested** without relaxing any scientific claim boundary:

1. **All 5 previously completed work packages (WP1, WP2, WP3, WP4, WP11)** were independently rerun and verified at floating-point or strict solver-tolerance precision.
2. **The ~42.03% dense-output vs NPZ energy-derivative discrepancy (WP5) is completely resolved:**
   - At $\tau = 4.2178125$ ($t = 2.989928007499\times 10^{-12}\text{ GeV}^{-1}$), the reported dense-output values ($\mathrm{d}\rho/\mathrm{d}\tau = -2.337416177163\times 10^{51}\text{ GeV}^4$, $\mathrm{d}\rho/\mathrm{d}t = -3.297331288583\times 10^{63}\text{ GeV}^5$) come from initializing $\dot{\Phi}(0)$ via the **potential slow-roll approximation** (`create_initial_conditions()`, $\dot{\Phi}_0 = -1.609796383001\times 10^{27}\text{ GeV}^2$), whereas the scan NPZ value ($-2.321621536705\times 10^{63}\text{ GeV}^5$) comes from initializing $\dot{\Phi}(0)$ via the **integrated single-field Hubble-flow trajectory** (`ptum_task1_scan.py`, $\dot{\Phi}_0 = -1.386418472086\times 10^{27}\text{ GeV}^2$), both with $\Phi_0 = 0.99\Phi_c$, $\psi_0^{\text{init}} = 5\psi_0$, $\dot{\psi}_0^{\text{init}} = 5\mu\psi_0$.
   - Because $-3H(\dot{\Phi}^2 + \dot{\psi}^2)$ scales approximately with $\dot{\Phi}^2 H \propto |\dot{\Phi}|^2$, the two distinct trajectories differ by $(3.297331288583 - 2.321621536705)/2.321621536705 = 42.027080\%$.
   - When evaluated on the **same trajectory**, the exact chain-rule derivative of the DOP853 dense polynomial and the analytical RHS continuity expectation agree to **$7.994\times 10^{-8}$** (Hubble-flow IC) and **$2.204\times 10^{-9}$** (slow-roll IC) at `rtol=1e-10, atol=1e-13`.
3. **FD continuity residual root cause & time-normalization defect (WP5) are closed and regression-tested:**
   - On the 64,001-point uniform grid, 5-point finite differences (`FD5`) match the solver's local dense polynomial to **$4.12\times 10^{-10}$** (at the $\sim 1.23\times 10^{-9}$ IEEE-754 ULP floor of $\rho_{\text{total}} \simeq 1.45\times 10^{56}\text{ GeV}^4$). Thus the $\sim 10^{-7}\text{--}10^{-6}$ residual between `FD` and `-3H(\rho+p)` is purely the **local ODE interpolation defect of the degree-7 DOP853 polynomial between solver knots**, which shrinks monotonically to **$4.54\times 10^{-9}$** at `rtol=1e-12, atol=1e-15`.
   - `audit/PTUM_FD_RAW_TRACE_BENCHMARK_v4.py`, `audit/PTUM_ENERGY_DERIVATIVE_RECONSTRUCTION_v1.py`, and `audit/PTUM_TIME_NORMALIZATION_AUDIT_v1.py` are now committed with explicit $\mathrm{d}E/\mathrm{d}t = \mu\,\mathrm{d}E/\mathrm{d}\tau$ conversion and negative-control assertions in `tests/test_time_normalization_and_work_packages.py`.
4. **Adaptive-mesh / critical-window (WP6), independent physical-unit integrator (WP7), and parameter/regime sensitivity (WP8) are verified and archived.**
5. **Clean-room CLASS v3.2.0 (`aa92943`) + PTUM `pfd` patch (`370310f...`) build and X15 peak-shift validation** were executed from scratch in this sandbox: all 5 patched source SHA-256 digests matched `class_patch/patched_files.sha256`, `class` compiled cleanly, and all four TT/EE $\Delta N \in \{0.10, 0.31\}$ acoustic phase-shift means reproduced the reference values to $2.28\times 10^{-6}$ (TT) and $8.06\times 10^{-4}$ (EE).
6. **Full regression & CI smoke suite:** `363 passed, 1 skipped` in `pytest`, plus green runs of the 4-trajectory two-scale CI smoke scan, 11-grid bare-WKB UV audit, finite-band adiabatic IR/UV/grid oracle, pre-threshold mode-grid convergence audit, and two-field classical lattice smoke.

---

## 2. Updated 11-Work-Package Ledger

| # | Work Package | Status | Verified Quantitative Evidence |
|---|---|---|---|
| **1** | Source equations & sector-transfer signs | **Complete & Verified** | Exact $Q_\psi^0 + Q_\Phi^0 = 0$ ($\max |Q_\psi^0 + Q_\Phi^0| = 0.0$, $\max |Q_\psi^0| = 4.2064\times 10^{60}\text{ GeV}^5$). Trigger sign $m_{\text{eff}}^2(\Phi) = m_\psi^2[(\Phi/\Phi_c)^2 - 1] < 0$ for $|\Phi| < \Phi_c$. |
| **2** | Sector & total energy conservation | **Complete & Verified** | 64,001-pt Simpson closures: $\Phi$-sector $-5.01\times 10^{-14}$, $\psi$-sector $-6.25\times 10^{-11}$, total $-7.15\times 10^{-14}$; moving-minimum excitation balance $-8.28\times 10^{-11}$. |
| **3** | Analytic energy derivative & chain-rule closure | **Complete & Verified** | Median normalized chain-rule residual $5.58\times 10^{-17}$; maximum $2.26\times 10^{-16}$ (and $\le 6.50\times 10^{-15}$ on high-amplitude $5\psi_0$ runs). |
| **4** | Solver / tolerance cross-validation | **Complete & Verified** | `DOP853` vs `Radau` final-state max relative difference $2.69\times 10^{-11}$; `DOP853` vs `BDF` $5.91\times 10^{-7}$; monotonic tolerance ladder down to `1e-12 / 1e-15`. |
| **5** | FD derivative root-cause & dense-output 42% resolution | **Complete & Closed** | `tau` vs `t` unit defect fixed ($\mathrm{d}E/\mathrm{d}t = \mu\,\mathrm{d}E/\mathrm{d}\tau$) with negative-control regression test; 42.027% mismatch proven to be slow-roll vs Hubble-flow $\dot{\Phi}_0$; FD5 matches dense polynomial to $4.12\times 10^{-10}$. |
| **6** | Adaptive mesh & critical-window resolution | **Complete & Closed** | `run_simulation(..., retain_dense_solution=True)` wired to `audit_dense_solution`; 20-interval one-sided startup endpoint audit (220 samples) and Brent root turning-point refinement verified across `DOP853`, `Radau`, `BDF`. |
| **7** | Independent numerical validation & reproducibility | **Complete (Homogeneous Scope)** | Unscaled physical-time `RK45` integrator (independent of $\tau=\mu t$ nondimensionalization) reproduces `DOP853` final state to $2.99\times 10^{-9}$; clean-room CLASS v3.2.0 patch & X15 peak shifts reproduced to $<0.081\%$. |
| **8** | Physical regime & parameter sensitivity | **Complete (Diagnostic Scope)** | High-scale benchmark ($V_0 = 10^{64}\text{ GeV}^4$, $3H_c/(2\mu)=4.286$) has $0$ quartic trajectories; low-scale ($V_0 = 10^{56}\text{ GeV}^4$) activates tachyonic growth ($\times 1795.19$ for $10^{-3}\psi_0$) with $\max V_4/|V_2| = 0.9699 < 1$ (`QUARTIC_REGIME_NOT_ESTABLISHED` for $\psi_{\text{init}} \le \psi_0$; only manual $5\psi_0$ control enters quartic oscillations). |
| **9** | Permanent archival of raw evidence | **Repository-Side Complete / WSL Sync Pending** | Deterministic JSON evidence (`reports/ptum_work_package_verification_2026-12-10.json`), SHA-256 checksums, audit scripts (`audit/*.py`), and CLASS patch (`class_patch/`) committed in Git. Local WSL `.npz` binaries/logs remain on the user's machine (safe sync commands provided below). |
| **10** | Milestone audit & scientific gate assessment | **Complete (Assessed Honestly)** | Homogeneous two-field engineering suite is closed, raising homogeneous/software engineering readiness; however, **10/10 scientific acceptance remains NOT MET** (Gates 1 & 4 MET in declared scope; Gates 2, 3, 8, 10 PARTIAL; Gates 5, 6, 7, 9 NOT MET). |
| **11** | Friedmann–Raychaudhuri consistency | **Complete & Verified** | Max Friedmann relative residual $2.17\times 10^{-16}$; Raychaudhuri $\dot{H}$ vs FD median/p95/max relative error $4.63\times 10^{-10}$ / $1.35\times 10^{-9}$ / $2.87\times 10^{-9}$; integrated $\Delta H$ closure $-5.70\times 10^{-14}$; zero $\dot{H}>0$ violations. |

---

## 3. What Remains Open Outside Homogeneous Numerical Closure (Scientific & External Data Boundaries)

Per the non-negotiable scientific rules in `PTUM_10_OF_10_ACCEPTANCE.md`, passing numerical audits and software tests does **not** close open theoretical derivations or unverified external MCMC chains:

1. **Quantum-Seeded Inhomogeneous Waterfall &Sustained Quartic Fluid (Gates 5 & 7 — Open Research):**
   - In the cosmological high-scale regime ($V_0 = 10^{64}\text{ GeV}^4$), Hubble friction ($3H_c/(2\mu) \simeq 4.29$) overdamps homogeneous oscillations, and at low scale ($V_0 = 10^{56}\text{ GeV}^4$) small seeds ($\psi_{\text{init}} \le \psi_0$) do not sustain $V_4/|V_2| > 1$. Establishing a genuine proxy radiation fluid requires a self-consistent quantum-seeded, renormalized 3D lattice / rescattering calculation with $\mathbb{Z}_2$ domain-wall resolution.
2. **Coupled Dark-Matter Relic Abundance & Reheating Partition (Gates 6 & 8 — Open Research):**
   - Current reheating (`ptum_reheating_history.py`) and Floquet (`ptum_floquet.py`) modules are conditional benchmarks; microscopic Wilson-coefficient matching and Boltzmann relic-density integration remain open.
3. **Converged Cosmological MCMC Posterior (Gate 9 — External Data & Compute Required):**
   - The CLASS v3.2.0 `pfd` patch (`370310f...`) and X15 acoustic phase-shift forward model are now **clean-room verified**, and pinned setup runners are tracked in `records/colab/01_class_setup.py`–`04_mcmc_setup.py`.
   - However, the 321 MB Planck/Pantheon+/BAO `packages/` data directory and converged multi-chain Cobaya samples ($R - 1 < 0.02$; prior run had $R - 1 = 0.278097$) are not present in this repository and require external HPC/Colab execution against the Planck likelihood data.

---

## 4. Safe Commands to Reconcile the Local WSL Working Tree

When ready on the local WSL machine, run the following **non-destructive** sequence to preserve uncommitted `.npz` and local scripts before syncing:

```bash
# 1. Inspect current local branch and untracked/modified files without touching anything
git status --short --branch

# 2. Create a timestamped backup archive of all local untracked/modified audit & NPZ files
mkdir -p ~/ptum_wsl_backup_20261210
git status --porcelain | awk '{print $2}' | xargs -I{} cp --parents -r "{}" ~/ptum_wsl_backup_20261210/ 2>/dev/null || true

# 3. Fetch the updated remote branches (do NOT force-push or git reset --hard)
git fetch origin

# 4. Stash local uncommitted edits including untracked scripts (excluding ignored .venv)
git stash push -u -m "wsl-local-evidence-before-sync-2026-12-10"

# 5. Checkout or merge the verified Arena branch (or cherry-pick local NPZ manifests onto it)
git checkout -B ptum/wsl-reconciled-2026-12-10 origin/arena/17e62047-ptum-phase-transition-universe
git stash list
```
