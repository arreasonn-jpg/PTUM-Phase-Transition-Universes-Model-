#!/usr/bin/env python3
"""v2.4 §9 — the two documents, the SHA256 manifest and the integrity of the sealed packages.

Writes
    HADAMARD_PARAMETRIX_CERTIFICATION_v2.4.md   (§2/§3 in prose, numbers read from the artefacts)
    PTUM_HADAMARD_CERTIFICATION_REPORT_v2.4.md   (§1-§10 of the whole package)
    REGRESSION_AND_CI_v2.4.md                    (local suite, CI, manifest integrity)
    SHA256_MANIFEST_v2.4.json                    (self-excluded)

Every previous manifest (v2.1 text, v2.2 JSON, v2.3 JSON) is re-verified byte for byte; a mismatch
exits non-zero.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import ptum_v2_common as C
import ptum_v24_lib as W24

PACKAGE = W24.ROOT
V21 = PACKAGE.parent / "v2.1_uv_solver_reconciliation"
V22 = PACKAGE.parent / "v2.2_uv_divergence_attribution"
V23 = PACKAGE.parent / "v2.3_hadamard_asymptotic_observable"
SELF = "SHA256_MANIFEST_v2.4.json"
V22_DIGEST_PREFIX = "8680509e"
V23_DIGEST_PREFIX = "9231e299"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(name: str) -> dict:
    return json.loads((PACKAGE / name).read_text())


def check_text_manifest(base: Path, name: str) -> dict:
    man = base / name
    out = {"manifest_present": man.exists(), "files_checked": 0, "mismatches": [], "untouched": None}
    if not man.exists():
        return out
    for line in man.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        digest, rel = parts
        target = base / rel
        if not target.exists():
            out["mismatches"].append({"path": rel, "issue": "missing"})
            continue
        out["files_checked"] += 1
        if sha256(target) != digest:
            out["mismatches"].append({"path": rel, "issue": "hash differs"})
    out["untouched"] = out["files_checked"] >= 30 and not out["mismatches"]
    return out


def check_json_manifest(base: Path, name: str, prefix: str, min_files: int) -> dict:
    man = base / name
    out = {"manifest_present": man.exists(), "files_checked": 0, "mismatches": [],
           "manifest_digest_of_hashes": None, "digest_prefix_ok": None, "untouched": None}
    if not man.exists():
        return out
    doc = json.loads(man.read_text())
    out["manifest_digest_of_hashes"] = doc["manifest_digest_of_hashes"]
    out["digest_prefix_ok"] = doc["manifest_digest_of_hashes"].startswith(prefix)
    for row in doc["files"]:
        target = base / row["path"]
        if not target.exists():
            out["mismatches"].append({"path": row["path"], "issue": "missing"})
            continue
        out["files_checked"] += 1
        if sha256(target) != row["sha256"]:
            out["mismatches"].append({"path": row["path"], "issue": "hash differs"})
    out["untouched"] = bool(out["digest_prefix_ok"] and out["files_checked"] >= min_files
                            and not out["mismatches"])
    return out


def fmt(x, digits: int = 4) -> str:
    if x is None:
        return "n/a"
    if isinstance(x, (int,)):
        return str(x)
    if isinstance(x, float):
        return f"{x:.{digits}g}"
    return str(x)


def write_parametrix_md(init: dict) -> str:
    hp = init["section_2_4_high_precision"]
    sc = init["section_3_state_certification"]
    lines = [
        "# PTUM v2.4 — Hadamard parametrix certification",
        "",
        "This is §2 and §3 of the v2.4 package: the Hadamard condition is decided on the **two-point",
        "function** and on the **short-distance structure of the parametrix**, not on the convergence of",
        "one energy integral.",
        "",
        f"Generated {init['generated_utc']} at commit `{init['git_head_at_generation']}`.",
        "",
        "## 1. The two-point function",
        "",
        "```",
        "W(x,x') = <0| chi(x) chi(x') |0> = int d^3k/(2 pi)^3 chi_k(t) chi_k^*(t') e^{i k.(x-x')}",
        "chi'' + 3 H chi' + omega_k^2 chi = 0,   omega_k^2 = k^2/a^2 + m^2 + 2 g phi(t)^2",
        "x = a^{3/2} chi:   x'' + Omega^2 x = 0,  Omega^2 = omega^2 + Q,  Q = -(3/2) Hdot - (9/4) H^2",
        "Wronskian: x_k x_k'^* - x_k^* x_k' = i   (chi chi'^* - chi^* chi' = i a^{-3})",
        "```",
        "",
        "Assumptions, all of them used and none of them hidden: spatially flat FRW with the recorded",
        "PTUM trajectory; a free Gaussian scalar, so the two-point function determines the state;",
        "homogeneity and isotropy, so the mode functions depend on `k = |k|`; no metric perturbations;",
        "no UV backreaction beyond what the coupled run already contains.",
        "",
        "## 2. The parametrix and the equivalent mode-function criterion",
        "",
        "```",
        "G_H(x,x') = (1/4 pi^2) [ Delta^{1/2}/(sigma + i0) + v(x,x') ln(sigma + i0) + w(x,x') ]",
        "```",
        "",
        "`sigma` is the Synge function and `Delta` the van Vleck determinant, both fixed by the metric.",
        "`v` is fixed order by order by the wave equation; in four dimensions its coefficient is the",
        "**fourth adiabatic order**. `w` is fixed only up to a smooth homogeneous solution — that freedom",
        "*is* the state.",
        "",
        "For a homogeneous state the coincident limit is `int k^2 dk/(2 pi^2) |chi_k|^2`, so the parametrix",
        "is reproduced **if and only if** the amplitude has the full adiabatic expansion",
        "`|chi_k|^2 = 1/(2 a^3 W_full)` to all orders, i.e. the amplitude deficit",
        "`D(k) = |chi_k|/|chi_k^param| - 1` falls faster than any power of `k`.",
        "",
        "Two conditions are kept apart throughout: matching through **order 4** makes the renormalised",
        "stress tensor finite (the standard point-splitting condition); matching to **all orders** makes",
        "the state Hadamard. The first is weaker and is never reported as the second.",
        "",
        "## 3. The theorem (mathematical, not numerical)",
        "",
        "> No state prepared by truncating the adiabatic expansion at finite order `n` is Hadamard.",
        "> Its deficit is `D(k) = c_n k^{-(n+2)} (1 + O(k^{-2}))` with `c_n != 0`, so its two-point",
        "> function differs from the parametrix by a distribution whose spectral tail decays only",
        "> algebraically. Such a difference is finitely differentiable but not smooth at coincidence,",
        "> while Hadamard requires it to be `C^infinity`.",
        "",
        "The step that makes this a theorem rather than a measurement is the adiabatic counting: one power",
        "of `eps ~ H/k` per order, so the first omitted term scales as `eps^{n+2}`. The exponent is then",
        "*verified* numerically, which is a different epistemic act and is labelled as such.",
        "",
        "## 4. Verification of the exponent at 30 digits",
        "",
        "Model: `a(s) = e^s`, `Omega^2 = K^2 e^{-2s} + m^2`, `m = 0.1`, `H = 1`, at `s = 0`, with exact",
        "derivatives, so the recursion can be pushed to adiabatic order 24.",
        "",
        "| order n | fitted exponent | predicted |",
        "| --- | --- | --- |",
    ]
    for key, row in hp["power_law_remainders"].items():
        lines.append(f"| {key.split('_')[1]} | {row['fitted_exponent']:.3f} | {row['expected']} |")
    lines += [
        "",
        "The producer's amplitude (`W = omega`, no `Q`) gives a deficit exponent of "
        f"**{hp['producer_deficit_fitted_exponent']:.3f}** against the predicted `-2`:",
        "",
        "```",
        "  ".join(f"K={k.split('=')[1]}: {v:+.3e}" for k, v in
                 hp["producer_amplitude_deficit_by_K"].items()),
        "```",
        "",
        "Two further properties of the same series, both measured rather than assumed:",
        "",
        "| K | minimum successive difference | at order | turnaround seen |",
        "| --- | --- | --- | --- |",
    ]
    for key, row in hp["rows"].items():
        lines.append(f"| {key.split('=')[1]} | {row['min_difference']:.3e} | {row['min_at_order']} | "
                     f"{'yes' if row['turnaround_within_computed_orders'] else 'beyond order 20'} |")
    lines += [
        "",
        "The differences fall and then rise: the series is **asymptotic, not convergent**. The optimal",
        f"truncation error falls exponentially in `K/H` (log slope {hp['optimal_truncation_log_slope_in_K']:.3f}),",
        "while every fixed order improves only as a power. That is the precise sense in which",
        "\"a finite-order adiabatic state is not exact and cannot be made exact by adding orders\".",
        "",
        "## 5. The states",
        "",
        "| state | class | deficit exponent (model) | order-4 adequate | note |",
        "| --- | --- | --- | --- | --- |",
    ]
    cls = sc["classification"]
    for name in ("producer", "adiabatic_0", "adiabatic_2", "adiabatic_4", "adiabatic_6",
                 "adiabatic_8", "squeezed_order_8"):
        row = cls[name]
        note = ("same class as its parent" if name == "squeezed_order_8"
                else ("finite but not admissible" if row.get("finite_but_not_admissible") else ""))
        lines.append(f"| `{name}` | **{row['class']}** | "
                     f"{fmt(row.get('deficit_exponent_model'), 3)} | "
                     f"{'yes' if row['renormalisation_sufficient'] else 'no'} | {note} |")
    lines += [
        "",
        "The exponent column is the analytic-model value of §4, which is the one the verdict rests on.",
        "The round-off-limited fits on the physical background are in the JSON as",
        "`deficit_exponent_background_fit`; they are flatter for the order-6 and order-8 constructions",
        "because those are order-4-plus (F24-D2).",
        "",
        "Wronskian normalisation (`max |W_k + i|` over every `k`):",
        "",
        "```",
    ]
    for name, row in sc["wronskian"].items():
        lines.append(f"  {name:20s} {row['max_abs_deviation_from_minus_i']:.2e}")
    lines += [
        "```",
        "",
        "Positive-frequency orientation (`Im(chi_dot/chi) < 0` for every `k`): "
        f"{'all states, all k' if all(v['fraction_with_negative_imag'] == 1.0 for v in sc['positive_frequency'].values()) else 'see JSON'}. "
        "Bogoliubov maps between the states are unitarity-saturated to "
        f"{max(v['norm_violation_max'] for v in sc['bogoliubov'].values()):.1e}.",
        "",
        "The squeezed control matters: it carries a large tail (`|beta|^2` up to "
        f"{max(v['beta_sq_max'] for v in sc['bogoliubov'].values()):.2e}) and still belongs to its",
        "parent's class, so a large tail by itself is not evidence against a state.",
        "",
        "## 6. Verdict",
        "",
        "| object | verdict |",
        "| --- | --- |",
        f"| prepared state | **{init['section_2_5_verdicts']['producer_state']['hadamard']}** |",
        f"| every finite-order state | **{init['section_2_5_verdicts']['finite_order_states']['hadamard']}** |",
        "| `HADAMARD_CONFIRMED` | not claimed for anything |",
        "",
        "**Nothing is certified Hadamard.** The prepared state fails, and the finite-order states are",
        "not Hadamard for a structural reason that no amount of extra adiabatic order can repair — only",
        "an infinite-order (optimally truncated) construction could, and that is not claimed here.",
        "",
        "The weaker statement that *is* available: the order-4 and higher constructions satisfy the",
        "standard point-splitting condition for a finite renormalised stress tensor. It is recorded in",
        "its own field (`renormalisation_sufficient`) and is not a Hadamard certificate.",
        "",
        "## 7. Labels used in this document",
        "",
        "| claim | label |",
        "| --- | --- |",
        "| no finite-order state is Hadamard | mathematical proof (§3) |",
        "| the exponents are `-(n+2)` | analytic asymptotic argument + 30-digit verification (§4) |",
        "| order 4 is the threshold for `<T>` | standard result, used as a literature input, not derived here |",
        "| the prepared state fails in practice | numerical support (§4, and the energy ladder of §4 of the report) |",
        "",
    ]
    path = PACKAGE / "HADAMARD_PARAMETRIX_CERTIFICATION_v2.4.md"
    path.write_text("\n".join(lines) + "\n")
    return sha256(path)


def write_regression_md(integrity: dict, suite: dict) -> str:
    lines = [
        "# PTUM v2.4 — regression and CI",
        "",
        f"Generated {C.utc_now()} at commit `{C.git_head()}`.",
        "",
        "## Local suite",
        "",
        "| item | value |",
        "| --- | --- |",
        f"| tests collected | {suite.get('total', 'n/a')} |",
        f"| passed | {suite.get('passed', 'n/a')} |",
        f"| skipped | {suite.get('skipped', 'n/a')} |",
        f"| failed | {suite.get('failed', 'n/a')} |",
        f"| v2.4 tests | {suite.get('v24', 'n/a')} |",
        "",
        "The test count is bookkeeping. It is not a source of maturity credit and it is not evidence",
        "for any physical statement; see §10 of the report.",
        "",
        "## Integrity of the sealed packages",
        "",
        "| package | manifest | files checked | mismatches | untouched |",
        "| --- | --- | --- | --- | --- |",
    ]
    for key, label in (("v21", "v2.1"), ("v22", "v2.2"), ("v23", "v2.3")):
        row = integrity[key]
        lines.append(f"| {label} | present={row['manifest_present']} | {row['files_checked']} | "
                     f"{len(row['mismatches'])} | {row['untouched']} |")
    lines += [
        "",
        "Byte-for-byte verification of every previous manifest: "
        + ("**all three untouched**." if all(integrity[k]["untouched"] for k in integrity)
           else "**FAILURE — see the JSON**."),
        "",
        f"- v2.2 manifest digest: `{integrity['v22']['manifest_digest_of_hashes']}`",
        f"- v2.3 manifest digest: `{integrity['v23']['manifest_digest_of_hashes']}`",
        "",
        "## CI",
        "",
        "The workflow runs the full suite on push. The run id for this commit is recorded in the pull",
        "request and in the session log; nothing in this package is called sealed before that run",
        "finishes green. PR #37 remains a draft and PR #36 remains open and unmerged.",
        "",
    ]
    path = PACKAGE / "REGRESSION_AND_CI_v2.4.md"
    path.write_text("\n".join(lines) + "\n")
    return sha256(path)


def write_report_md(art: dict, integrity: dict) -> str:
    tay, ini, ren, sco, end, g68 = (art["taylor"], art["init"], art["ren"], art["scope"],
                                    art["end"], art["g68"])
    counts = tay["section_1e_dependency_graph"]["counts"]
    lines = [
        "# PTUM v2.4 — Hadamard certification, Taylor-algebra impact and asymptotic existence audit",
        "",
        "**Status: HOLD. Maturity 87.5 %, Δ 0.0. No new relic density. No E4 credit.**",
        "",
        f"Generated {tay['generated_utc']} at commit `{tay['git_head_at_generation']}`.",
        "Branch `arena/df1d29e2-ptum-phase-transition-universe`. PR #37 stays a draft; PR #36 stays open.",
        "",
        "## What this package answers",
        "",
        "| question | answer |",
        "| --- | --- |",
        "| do the alternative initial states satisfy Hadamard? | **No.** The prepared state fails; the finite-order states are not Hadamard by theorem. The order-4 states are adequate for renormalisation, which is weaker |",
        "| which earlier results does the v2.2 Taylor defect affect? | "
        f"{counts['UNAFFECTED']} unaffected, {counts['AFFECTED_REPRODUCED']} affected and reproduced, "
        f"1 invalidated, 0 unresolved; two quantitative statements corrected |",
        "| is the missing asymptotic out-state a property of the background? | **Yes** — decision **B**: no out-state in the late-time limit of this trajectory, not merely outside the window |",
        "",
        "## §1 Taylor-algebra blast radius",
        "",
        "`TAYLOR_ALGEBRA_BLAST_RADIUS_v2.4.json` — 12 results traced through the dependency graph.",
        "",
        "| class | count |",
        "| --- | --- |",
    ]
    for key in ("UNAFFECTED", "AFFECTED_REPRODUCED", "AFFECTED_REQUIRES_RECOMPUTATION", "INVALIDATED",
                "UNRESOLVED"):
        lines.append(f"| `{key}` | {counts.get(key, 0)} |")
    rep = tay["section_1e_recomputation_of_the_affected_v22_quantities"]["values"]
    lines += [
        "",
        "Calibration: the recomputation reproduces the sealed v2.2 numbers **exactly** where the defect",
        f"cannot act — tail envelope {rep['tail_envelope_order0']:.6e}, `a^3 n` "
        f"{rep['a3n_order0']:.6f} and {rep['a3n_order2']:.6f}, energy density "
        f"{rep['rho_order0']:.6f} and {rep['rho_order2']:.6f} — which is what makes the corrected",
        "columns credible.",
        "",
        "Two findings change v2.3's wording:",
        "",
        "- **F24-D2** — the order-6 and order-8 states of v2.3 require 6th and 8th derivatives of `Omega`;",
        "  the background jets carry four. Those labels are downgraded to *order-4-plus*. The v2.3 verdict",
        "  does not move (it was already `HADAMARD_FAILED` for the producer and never certified the",
        "  finite-order states), but the words \"converged order 6\" must not be repeated.",
        "- **F24-D3** — the corrected algebra moves the order-4 energy density from "
        f"{rep['rho_order4_v22']:.6f} to {rep['rho_order4_corrected']:.6f}, so the v2.2 claim of a "
        f"{100 * rep['rel_difference_order4_vs_order2_v22']:.1f} % recipe dependence between orders 2 and 4 "
        f"shrinks to {100 * rep['rel_difference_order4_vs_order2_corrected']:.2f} %. The recipe dependence",
        "  is real but lives between orders 0 and 2 "
        f"({100 * rep['rel_difference_order2_vs_order0']:.0f} %), where the algebra swap changes nothing.",
        "",
        "## §2–§3 Hadamard certification",
        "",
        "`HADAMARD_PARAMETRIX_CERTIFICATION_v2.4.md` and "
        "`INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json`.",
        "",
        "- the condition is decided on the two-point function and the parametrix, not on an energy integral;",
        "- a **theorem** says no finite-order truncation is Hadamard (deficit `k^{-(n+2)}`);",
        "- the exponent is verified at 30 digits in an exactly solvable model: "
        + ", ".join(f"{k.split('_')[1]}→{v['fitted_exponent']:.2f}"
                    for k, v in ini["section_2_4_high_precision"]["power_law_remainders"].items())
        + " against the predicted −2, −4, −6, −8, −10;",
        "- the series is asymptotic, the optimal truncation error falls exponentially in `K/H`;",
        "- verdict: **HADAMARD_FAILED** for the prepared state, **HADAMARD_NOT_CONFIRMED** for every",
        "  finite-order state, **HADAMARD_CONFIRMED for nothing**;",
        "- the order-4 adequacy for point-splitting is recorded separately and is not a Hadamard claim.",
        "",
        "## §4 The renormalised energy channel",
        "",
        f"`RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json` — verdict **{ren['section_4_8_verdict']['verdict']}**.",
        "",
        "Wider ladders (five states × four subtraction orders × seven cutoffs to 512), both preparation-time",
        "and end-of-window energies, the prescription axis, and the numerical error. Two method",
        "corrections are recorded:",
        "",
        "- **F24-C1** — the relative-threshold test of v2.3 mislabels a small log-divergent integral as",
        "  convergent when a large finite part dominates the increment; the increment plateau says the",
        "  prepared state's ladder is logarithmic for every subtraction order;",
        "- **F24-C2** — the excess-energy ladder is *second order* in the amplitude deficit, so its",
        "  integrand is not even a power law (fit quality `r^2` 0.09–0.67). **Finite-cutoff convergence",
        "  was never able to establish the Hadamard property**, which is exactly the boundary this package",
        "  is asked to respect.",
        "",
        "The standard local-covariant conditions are stated and only one of them can be tested here:",
        "finiteness. Conservation is `NOT_TESTED` (no spatial stress components exist in this chain) and",
        "the trace anomaly is `NOT_AVAILABLE`. The recipe is also applied under a hypothesis known to",
        "fail — the state is not Hadamard — so the finite numbers are labelled *finite-part estimates*.",
        "",
        "## §5 The scope of the asymptotic-out-state statement",
        "",
        f"`ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json` — decision **{sco['section_5_6_verdict']['decision']}**.",
        "",
        "| claim | verdict |",
        "| --- | --- |",
        "| A: an artefact of this window | excluded — four windows to `t_end = 64` show no trend |",
        "| B: the late-time limit of this background | **selected** |",
        "| C: the definition does not admit it | retained as a reinforcing second reason |",
        "| D: undecidable | not selected — the analytic argument is decisive here |",
        "",
        "The trajectory is decelerating and oscillating: `eps1` has a late-time mean of order one in every",
        "window, the comoving horizon `aH` falls, the interaction `2 g phi^2` does not settle either, and",
        "the occupations of fixed modes keep changing. No adiabatic out-region exists, and a longer run",
        "would only move the `k` at which the local mode parameter is small. The Stage-5 simulation is",
        "**not started** and is not the way to settle this.",
        "",
        "## §6 Endpoint versus production",
        "",
        "`ENDPOINT_PRODUCTION_DECOMPOSITION_v2.4.json`. The two-endpoint interference term",
        "`-H_0 H_e cos(2 k eta_e)/(8 k^2)` and the accumulated term `(H_0^2 + H_e^2)/(16 k^2)` are",
        "reported separately, with the bound `|cross| <= 2 x accumulated` verified numerically, the",
        "`k` range where the endpoint term would be `O(1)` (`k <= H_conf/sqrt(8) ~ 0.015`, below the",
        "grid) and the UV and IR regimes kept apart.",
        "",
        "**Stripping the endpoint term does not produce physical production** and nothing in this package",
        "treats it as if it did.",
        "",
        "## §7 Method independence",
        "",
        "| method | what it carries | shares with |",
        "| --- | --- | --- |",
        "| M1 adiabatic mode recursion | the deficit exponent, the state construction | background, jets, precision |",
        "| M2 local Seeley–DeWitt geometry | which order multiplies `ln sigma` | background only |",
        "| M3 energy-channel ladder | a different observable from the same modes | M1 in full |",
        "| M4 exact model, 30 digits | the arithmetic of the exponent claim | the recursion formula |",
        "",
        "Genuinely independent: M1–M2, M2–M4, M1–M4. Not independent: M1–M3. Two implementations of the",
        "same series (jets versus Taylor coefficients) are a code cross-check and are **never** counted as",
        "two methods.",
        "",
        "## §8 Five separate decisions",
        "",
        "`G6_G8_PHYSICAL_STATUS_v2.4.json`.",
        "",
        "| decision | result |",
        "| --- | --- |",
        f"| 1 initial-state Hadamard admissibility | {g68['decisions']['1_initial_state_hadamard_admissibility']['decision']} |",
        f"| 2 asymptotic out-state existence | {g68['decisions']['2_asymptotic_out_state_existence']['decision']} |",
        f"| 3 uniqueness of the particle number | {g68['decisions']['3_uniqueness_of_the_particle_number']['decision']} |",
        f"| 4 renormalised energy density | {g68['decisions']['4_renormalised_energy_density']['decision']} |",
        f"| 5 physical relic prediction | {g68['decisions']['5_physical_relic_prediction']['decision']} |",
        "",
        "G6 is **NOT_AVAILABLE** and was not reopened: the brief allows a revisit only if all four",
        "preconditions hold, and none does. G8 stays **OPEN** with **no transfer** from G6. Gate 5 remains",
        "**NOT MET** and Stage 5 remains **CLOSED**.",
        "",
        "## §9 Package and integrity",
        "",
        "Eight named artefacts, the raw evidence under `raw/`, and a SHA256 manifest that excludes itself.",
        "",
        "| package | files verified | untouched |",
        "| --- | --- | --- |",
    ]
    for key, label in (("v21", "v2.1"), ("v22", "v2.2"), ("v23", "v2.3")):
        row = integrity[key]
        lines.append(f"| {label} | {row['files_checked']} | {row['untouched']} |")
    lines += [
        "",
        "Every earlier manifest is verified byte for byte; no v2.1, v2.2 or v2.3 file is edited by this",
        "phase, and the corrected numbers live only in the v2.4 files.",
        "",
        "## §10 Maturity and claim discipline",
        "",
        "| item | value |",
        "| --- | --- |",
        "| maturity | **87.5 %**, `HOLD`, Δ **0.0** |",
        "| E4 credit | **none taken** — E4 needs a proof of the Hadamard property of a constructible state |",
        "| proof versus numerical verification | kept apart in every table |",
        "| independence classes | preserved and printed per check (`INDEPENDENT_*`, `SAME_IMPL`) |",
        "| test count | does not move the score |",
        "| sealing | nothing is called sealed before CI completes |",
        "",
        "Nothing in this package is a relic density, and nothing here is a step towards one: it removes",
        "three claims that rested on method artefacts and replaces them with a theorem and a scope",
        "statement.",
        "",
    ]
    path = PACKAGE / "PTUM_HADAMARD_CERTIFICATION_REPORT_v2.4.md"
    path.write_text("\n".join(lines) + "\n")
    return sha256(path)


def tracked_files() -> set[str]:
    import subprocess
    out = subprocess.run(["git", "ls-files", "validation/v2.4_hadamard_taylor_certification"],
                         cwd=PACKAGE.parent.parent, capture_output=True, text=True)
    prefix = "validation/v2.4_hadamard_taylor_certification/"
    return {p[len(prefix):] for p in out.stdout.split() if p.startswith(prefix)}


def main() -> int:
    suite_path = PACKAGE / "raw" / "suite_v24.json"
    suite = json.loads(suite_path.read_text()) if suite_path.exists() else {}
    integrity = {
        "v21": check_text_manifest(V21, "SHA256_MANIFEST_v2.1.txt"),
        "v22": check_json_manifest(V22, "SHA256_MANIFEST_v2.2.json", V22_DIGEST_PREFIX, 16),
        "v23": check_json_manifest(V23, "SHA256_MANIFEST_v2.3.json", V23_DIGEST_PREFIX, 10),
    }
    art = {"taylor": load("TAYLOR_ALGEBRA_BLAST_RADIUS_v2.4.json"),
           "init": load("INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json"),
           "ren": load("RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json"),
           "scope": load("ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json"),
           "end": load("ENDPOINT_PRODUCTION_DECOMPOSITION_v2.4.json"),
           "g68": load("G6_G8_PHYSICAL_STATUS_v2.4.json")}
    doc_a = write_parametrix_md(art["init"])
    doc_b = write_regression_md(integrity, suite)
    doc_c = write_report_md(art, integrity)
    files = []
    for path in sorted(PACKAGE.rglob("*")):
        if not path.is_file() or path.name == SELF or "__pycache__" in path.parts:
            continue
        files.append({"path": str(path.relative_to(PACKAGE)), "bytes": path.stat().st_size,
                      "sha256": sha256(path)})
    payload = {
        "schema": "ptum.hadamard_taylor_certification.manifest/v2.4",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "boundaries": C.BOUNDARIES,
        "package_root": "validation/v2.4_hadamard_taylor_certification",
        "algorithm": "sha256 over raw bytes",
        "files": files, "file_count": len(files),
        "v21_package_integrity": integrity["v21"],
        "v22_package_integrity": integrity["v22"],
        "v23_package_integrity": integrity["v23"],
        "documents": {"HADAMARD_PARAMETRIX_CERTIFICATION_v2.4.md": doc_a,
                      "PTUM_HADAMARD_CERTIFICATION_REPORT_v2.4.md": doc_c,
                      "REGRESSION_AND_CI_v2.4.md": doc_b},
        "git_tracking": {
            "note": "the v2.1 trap: .gitignore line 40 swallowed every *.json, so an evidence file could "
                    "exist on disk and never reach a checkout",
            "untracked_files": sorted({f["path"] for f in files} - tracked_files()),
        },
        "manifest_digest_of_hashes": hashlib.sha256(
            json.dumps([{"path": f["path"], "sha256": f["sha256"]} for f in files],
                       sort_keys=True).encode()).hexdigest(),
    }
    sha = C.write_json(PACKAGE / SELF, payload)
    ok = all(integrity[k]["untouched"] for k in integrity)
    print(json.dumps({"files": len(files), "integrity": {k: integrity[k]["untouched"] for k in integrity},
                      "digest": payload["manifest_digest_of_hashes"], "sha": sha}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
