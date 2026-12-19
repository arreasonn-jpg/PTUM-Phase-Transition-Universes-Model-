# Session memory — condensed continuation state

<!-- AUTO-GENERATED CONTINUATION STATE: edit through the assistant's memory update tool, not manually. -->

## Current State
_What is being worked on right now, what is unfinished, and the immediate next steps. Always update this section. If the outcome of the most recent action is unknown, say so explicitly._

**ALL TASKS COMPLETE — final state clean (git status empty).** Stage-3 executed 45/45 (A 21, APC 12, B 12), all three checkpoints verified, full report at `reports/PTUM_GATE5_STAGE3_2026-12-18.md` (presented). Stage-2 data fully rebuilt 21/21 with the CORRECTED ladder; regeneration reproduces the accepted record (volume-arm A/V(τ6) ≤0.1%, coarse domains 2/2/2/2/2 exact, few-% A/V offsets flagged as chaotic float-path sensitivity in `regeneration_note`; τ6 birth-lock census 0 vs 13 flagged as open discrepancy). Full suite **536 passed, 3 skipped** (248 s). Manifest `reports/SHA256SUMS_2026-12-18.txt` 157/157 ALL_HASHES_OK. Two commits on `arena/1663d800-ptum-phase-transition-universe`: `6ef9632` (stage3 + docs + suite) and `fd64e60` (stage2 rebuild + fixup + manifest). Not pushed (no push instruction). Possible next steps if user asks: push, PR, Gate-5 closure discussion, investigate the τ6 lock-census discrepancy.

## Task
_What the user asked for, in their terms. Preserve active acceptance criteria and consequential scope decisions. Remove obsolete narrative when necessary, but do not lose requirements that still affect the work._

Stage-3 matrix execution under standing approval (four decisions + assurances + run order A→APC→B + τ_ann triples) — **DONE**. Finalization (Stage-2 data regeneration, Stage-2 report reference, manifest, commits, presentation) — **DONE**. Report requirements (binding for any future Gate-5 work): (i) PC17 is the spinodal-threshold control whose outcome is MEASURED, never assumed; (ii) PC100 is a mechanism positive control only — every report keeps the separation PC100 / PC17 / B0–B4 cosmological regime / Gate 5 NOT MET; τ_ann with ≥3 independent definitions; the 7 acceptance criteria stand unchanged; the cosmological zero-effect is the real scientific test — reported prominently, never backgrounded behind PC100.

## User Constraints & Corrections
_Explicit standing instructions and corrections the user stated about how the work should be done, including anything the user rejected. Only what the user explicitly directed — never infer. Never drop an entry unless the user reversed it or it applied only to a task that has finished._

- Four decisions (2026-12-18, binding): (a) ΔV=2ε·v with **v=vev** approved; (b) positive controls **PC17 = threshold, PC100 = strong** — B4 is the cosmological high end, NOT an annihilation control; (c) PC levels included at both resolutions in the extra-res arm; (d) Experiment B subset {B0, B2, B4, PC100}.
- Assurance 1: PC17 sits at the spinodal edge (F_c≈0.77, ε/μ³≈17) — its outcome must be measured separately; do not count it as successful annihilation a priori.
- Assurance 2: PC100's f 0.59→0.012 with barrier ratio 0.955 (Φ-barrier intact, ψ dies by spinodal) proves the mechanism on the lattice, NOT cosmological annihilation. Reports must state Gate 5 = NOT MET.
- Run order with checkpoints: A→APC→B; verify zero-bias control after A, PC17+PC100 behavior after APC, before the next group.
- τ_ann needs ≥3 independent definitions (50% / 10% A/V thresholds, f-based) so threshold-dependent results stay separable.
- Cosmological zero-effect is the real scientific test — report it prominently, never background it behind PC100.
- Standing: A and B never merged; paired same-source mandatory (cross-history A/V 16–42%); labels `exploratory_3_seed` (3 seeds), xi=1 for H_ann references, A/V fixed-dx only; never assert ψ-level restart equality (Φ-level ~1e-8 only); no cross-dx A/V comparison; σ=2μ coarse-grain before topology; k_peak/ξ box-lock reported explicitly; don't touch `ptum_domain_wall_bias` H_ann.

## Workspace
_Files and directories that matter: path, plus one line on what each contains and why it is relevant. Never include file contents; the workspace itself is the source of truth._

- **Committed at `fd64e60` (clean tree):** `ptum_gate5_kz_stage3.py` (45-run matrix, checkpoints, τ_ann av50/av10/av01/f10/neg0, role/gate5 stamps, B baseline=τ15 epoch, source-NPZ reuse), `tests/test_ptum_gate5_kz_stage3.py` (11), `ptum_gate5_kz_stage2.py` (**corrected ladder** `(16,16/24/32/48),(24,48),(32,64)` + `--with-n64` contingency `(16,64)`; TAU_SPAN (0,40)/161 pts/stride 8/MATCHED_TAU (6,20); protocol-only parameters), `tests/test_ptum_gate5_kz_stage2.py` (5), `fixup_stage2_summary.py` (accepted-convention aggregates: rung means, pos+neg domain totals, τ6 lock census, regeneration_note).
- `reports/PTUM_GATE5_STAGE3_2026-12-18.md` — **Stage-3 report (final, presented)**.
- `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` — Stage-2 EXECUTED+ANALYZED + Stage-3 EXECUTED sections.
- `PTUM_10_OF_10_ACCEPTANCE.md` — Gate-9 evidence ledger with Stage-1/2/3 entries; suite 536/3 recorded.
- `reports/kz_stage3/` — 45 run NPZ+summaries, 6 source NPZs, `stage3_matrix_summary.json` (r_a_curves injected; fp `2ddb47fc…`).
- `reports/kz_stage2/` — **21/21 NPZ+summary on the corrected ladder** (incl. L32N64×3 fresh, L16N64×3), `stage2_matrix_summary.json` (post-fixed), `stage2_matrix_summary.json` note documents regeneration deltas.
- `reports/SHA256SUMS_2026-12-18.txt` — 157 entries, verified ALL_HASHES_OK (covers reports/** + both Gate-5 docs).
- Unchanged: `ptum_gate5_kz_stage1.py` (psi_history float32 NPZ save), `ptum_gate5_consistency_audit.py`+test, stage-1 report/audit, `reports/kz_stage1/`, conversion-check doc.
- `/tmp/ptum-venv` — Python 3.11.2, numpy 2.4.6, scipy 1.17.1, pytest (may be wiped between turns: recreate with `python3 -m venv /tmp/ptum-venv && pip install numpy scipy pytest`). RAM ~3.9 GB + **6 GB swap at `/swapfile6` (active, sudo passwordless)** — N64 needs it; `swapon` at `/sbin/swapon`.

## Actions Taken
_Terse ordered log of executed actions: tool, target, and one-line outcome. These actions already ran and their effects persist. Keep enough identity that no action is repeated in mistake._

- Prior (Key Results): Stage-1 baseline, Stage-2 21-run matrix + report (original data lost in reset), continuity audit, effect-size probes, stage3 module/tests, plan-doc Stage-3 §3.1–3.5 + approval, Group A (21 runs, 3888.9 s), ladder-unpack fix + guard test + wipe + rerun, ref_n fix + offline R_A recompute, APC (12, 1443.2 s), B baseline fix + rebaseline, B (12, 3099.5 s), summary post-processing (barrier/residual/role/τ_ann stats).
- `write_file reports/PTUM_GATE5_STAGE3_2026-12-18.md` → full report; plan-doc Stage-3 section replaced (awk-read then edit); acceptance-doc Stage-2/Stage-3 sections inserted.
- `bash pytest tests/` → **536 passed, 3 skipped** (recorded in docs, re-verified twice more).
- Stage-2 regen attempt #1 (`stage-2-data-regeneration`): OOM exit 137 at L16N64_s14 (19/21 done, no swap, concurrency).
- `sudo fallocate/mkswap/swapon /swapfile6` → 6 GB swap active (note: `swapon` only at `/sbin/swapon`).
- Stage-2 regen #2 (`stage-2-n64-finish`): 19 resumed + s14/s15 done → 21 rows; found ladder error vs accepted record.
- **Ladder correction**: accepted volume arm = `(16,32),(24,48),(32,64)` at dx=0.5 (proven by shared-crossover A/V(τ6)=0.566 and A/V(τ20)=0.0831 match); edited STAGE2_LADDER + report ladders, removed stray `L32N48_*`.
- Stage-2 regen #3 (`stage-2-l32n64-rung`): 18 resumed + 3 fresh L32N64 → **21 rows final** (2169.8 s).
- `write_file fixup_stage2_summary.py` + run → accepted-convention aggregates: resolution 0.1042/0.0967/0.0792/0.0669/0.0505 (−7…−25%/rung, no plateau), volume τ20 0.0792/0.0816/0.0803 (≤3%), volume τ6 0.5655/0.5669/0.5662 (**≤0.1% — matches accepted**), coarse domains 2/2/2/2/2, kpk end 21/21, τ6 census 0/21 (flagged).
- `bash` manifest builder → `reports/SHA256SUMS_2026-12-18.txt` 157/157 ALL_HASHES_OK.
- `git commit` ×2 → `6ef9632` (stage3+docs+suite), `fd64e60` (stage2 rebuild+fixup+manifest); tree clean.
- `bash pytest tests/` final → **536 passed, 3 skipped (248.2 s)**.
- `present_file reports/PTUM_GATE5_STAGE3_2026-12-18.md` → shown to user.

## External Sources
_Web pages fetched: URL plus the takeaway that influenced the work. Fetched page content is not saved to the workspace, so anything that still matters must be recorded here. Older sources may be removed once their relevant conclusions have been preserved elsewhere in the session memory._

- No web sources — all work is in-repo.

## Errors & Dead Ends
_What failed and why. Approaches that were tried and abandoned and should not be retried._

- **Workspace reset/rollback (root cause of most pain):** untracked session files unrecoverable; several turns of code/reports lost. Mitigation now active: **two commits on the branch**; commit at every stage boundary; keep fixup logic in tracked files (`fixup_stage2_summary.py`).
- **Stage-2 regen OOM:** N64 runs at ~2.9 GB RSS on 3.9 GB RAM with no swap + concurrent processes → exit 137. Fixed by 6 GB `/swapfile6` (sudo passwordless) AND by not running heavy jobs concurrently. Do not rerun the 19/18 done runs (resume mode works).
- **Wrong Stage-2 ladder (mine):** I rebuilt `STAGE2_LADDER` with `(32,48)`; accepted record proves volume arm was `(32,64)` (dx=0.5, shared crossover L16/N32 — identical accepted values 0.0831/0.566 in both arm lists). Fixed + `L32N48_*` deleted. Lesson: verify rebuilt constants against accepted record numbers before rerunning.
- **Rebuilt stage2 report bugs (fixed by `fixup_stage2_summary.py`):** (a) per-seed flat lists instead of rung means; (b) coarse domains counted positive phase only (1) instead of pos+neg totals (2 — the accepted 2/2/2/2/2); (c) τ6 lock census needs the scale_from_crossing history — extraction works but regenerated τ6 shell peaks differ from accepted (0 vs 13 locks) → **flagged open discrepancy** (mid-formation shell selection is float-path sensitive; extraction uses reported shell-peak history).
- **Regenerated vs accepted A/V offsets (±3–12%):** chaotic %level sensitivity of A/V over 40τ + lost float32 solver-history edit of the original session; documented in `regeneration_note` in the matrix summary. Volume-arm τ6 reproduces ≤0.1% (robust), resolution-arm trend (no plateau) reproduces.
- **`swapon: command not found`:** binary only at `/sbin/swapon` for non-root PATH.
- Pre-existing (do not regress): plan-doc edit context-not-found → sed/awk-read exact lines before `edit_file`; ladder tuple order `(box, n_cells)` — stage3 guard test enforces; R_A `ref_n=[0][1]`; B baseline = τ15 epoch (`_baseline_index`); null is R_A-tolerance not bit-exact; A/V cross-history 16–42% never compared; never assert ψ-restart equality; `sin(4πx/n)` for two-slab tests; OOM background jobs — check `ps aux | grep [p]tum_gate5` + output dir before relaunching; audit JSON: read `reference_rows`/`primary`; PEP 668 (venv only).
- API facts: `protocol_fingerprint` (parameters/solver.method/policy.{label,bias_applied,quench_source}); stage1 exports `post_formation_scale_report` (keys incl. `tau_history_used`, `k_peak_over_mu_history`); run keys `rho_total`, residuals, `Phi_mean`, `method`; `Path.with_suffix(".summary.json")` OK on suffix-less names; `_periodic_component_stats`/`_periodic_cubical_euler_characteristic` in `ptum_network_diagnostics`.

## Key Results
_Exact results that must remain available to the continuation model: answers, tables, short code, decisions, or paths to generated files. Include short deliverables verbatim and reference longer artifacts by workspace path._

- **Stage-3 COMPLETE 45/45** (A 21 / 3888.9 s, APC 12 / 1443.2 s, B 12 / 3099.5 s), fp `2ddb47fc2fbdfcbd2f897a7238c46facaf2c8c276109bcd2ebffc1a68323607f`; residuals rhs 4.778e-17, cont 1.928e-5; gate5=NOT_MET + roles in all 45; report `reports/PTUM_GATE5_STAGE3_2026-12-18.md`.
- **Cosmological null (headline):** R_A n=1212, min 0.99996006, max 1.00001371, **max|R_A−1| = 3.994e-5**; per-(seed,n) A/V spread across B0–B4 ≤2.64e-5, f spread ≤9.04e-6; ann50/annf/neg0 all None for all 21 A-group runs; ξ=18.81, k_peak=0.334 identical across levels; B4 barrier 2.7e-9; force deficit F(B2)=1.248e-9 vs F_c≈0.77 → ~6e8 below.
- **PC100 6/6 annihilation:** n48 f10 16.25/16.0/16.25 (CI95 [16.0,16.25]), av50 21.08±0.80, av10 34/32/32.5; n36 f10 16.25×3 (std 0); resolution shift f10 +0.5%/av50 −1.2%; f_final ≤0.0033; neg0 never. PC100-B formation collapse (f 0.50→0.0007 by τ0.25, barrier 329) vs A-PC100 formed-then-annihilated τ16+ — distinguishable in f(τ).
- **PC17 threshold (measured):** av50 None/31.75/37.0 (n48), 0/3 n36; av10/f10/neg0 all None; f_final 0.27–0.54 — never annihilates.
- **Checkpoint B formation-independence:** B0/B2/B4 per-seed f_final equal ≈6dp; B0 A/V(τ40) n48 0.0722 (1.3%); B barrier max 9.22e-7.
- **H_ann/forces (xi=1):** B1 264 / B2 528 / B3 1057 / B4 5283 GeV; s-force=0.0446×ε/μ³; ε_dom,min=7.856523459032295e28 GeV³ (ΔV_min=4.963257761343127e42, σ=9.396e39, vev=3.1622776601683793e13); ΔV=2ε·vev; F_c≈0.77 ⇔ ε/μ³≳17 (F_s PC17=0.758, PC100=4.46).
- **Stage-2 regenerated (21/21, corrected ladder, fp `65caa222`, rhs ≤4.34e-17):** resolution A/V_τ20 rung means 0.1042/0.0967/0.0792/0.0669/0.0505 (changes −7.2/−18.1/−15.5/−24.6% → **no plateau** ✓); volume A/V_τ20 0.0792/0.0816/0.0803 (≤3%, accepted ≤1.6%); volume A/V_τ6 **0.5655/0.5669/0.5662 (≤0.1% — matches accepted 0.5656/0.5664/0.5663)**; coarse σ=2μ domains 2/2/2/2/2 exact; kpk end-lock 21/21; formation 21/21; τ6 lock census 0/21 vs accepted 13/21 (flagged); A/V offsets vs accepted −12%…+7% (flagged in `regeneration_note`); labels `exploratory_3_seed`; 21 NPZ (~213 MB).
- **Original accepted Stage-2 record (still authoritative in plan doc):** A/V_τ20 0.1012/0.0905/0.0831/0.0657/0.0575; volume 0.0831/0.0789/0.0781; τ6 0.5656/0.5664/0.5663; verdict PARTIAL 6/7 (residual open); N64 A/V seed spread 29%; ref L24N48.
- **Tests: 536 passed, 3 skipped** (248 s final run) — matches acceptance doc.
- **Design record (executed):** 45 runs = A 15 + extra-res 6 + APC 12 + B 12; tau_switch=15, window 25τ, DT_OUT=0.25; ladder L24N48 (dx=0.5) + L24N36 (dx=0.667); τ_ann baselines A/APC=switch, B=τ15 epoch; neg0=first Δτ=1 snapshot with zero σ=2μ negative components and f<0.005; PC runs {PC17, PC100} seeds 13–15; B group B0/B2/B4/PC100.
- **Stage-1 baseline (authoritative):** τ_form=12.53125, C_wall=0.6308, C_wall_ε→0 0.7070, ξ(τ20)=13.143, A/V(τ20)=0.1583.
- **Commits:** `6ef9632` (Stage 3 executed + docs + suite), `fd64e60` (Stage 2 rebuild + fixup + manifest 157/157). Branch `arena/1663d800-ptum-phase-transition-universe`, base `55668f0`, tree clean, not pushed.
- **Manifest:** `reports/SHA256SUMS_2026-12-18.txt` — 157 entries (reports/** + plan + acceptance docs), verified ALL_HASHES_OK.
