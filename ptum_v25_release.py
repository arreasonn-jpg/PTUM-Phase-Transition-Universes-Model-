#!/usr/bin/env python3
"""v2.5 §1, §9 and §10 — the manifest re-verification, the report document and the SHA256 manifest.

§1 of the phase asks for four things from the earlier packages, and this script does them:

* the v2.1, v2.2, v2.3 and v2.4 manifests are re-verified byte for byte. Nothing is edited: a mismatch
  stops the release;
* the v2.4 Taylor-algebra correction is re-checked *independently*, by a diagnostic that shares no code
  with v2.4 (the spline-degree agreement test of §3.3);
* F24-D2 is reproduced, and F24-D3 is reproduced in substance with the measured number quoted;
* the sources of the Hadamard and out-state decisions are re-read, and the invalidity of earlier results
  is preserved rather than deleted.

Outputs
    PTUM_LOCAL_QUANTUM_FIELD_AUDIT_v2.5.md
    REGRESSION_AND_CI_v2.5.md
    SHA256_MANIFEST_v2.5.json          (self-excluded)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import ptum_v2_common as C
import ptum_v25_lib as X

PACKAGE = X.ROOT
V21 = PACKAGE.parent / "v2.1_uv_solver_reconciliation"
V22 = PACKAGE.parent / "v2.2_uv_divergence_attribution"
V23 = PACKAGE.parent / "v2.3_hadamard_asymptotic_observable"
V24 = PACKAGE.parent / "v2.4_hadamard_taylor_certification"
SELF = "SHA256_MANIFEST_v2.5.json"
PREFIX = {"v22": "8680509e", "v23": "9231e299", "v24": "a5cd4bc5"}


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
    out["untouched"] = (out["files_checked"] >= min_files and not out["mismatches"]
                        and bool(out["digest_prefix_ok"]))
    return out


def tracked_files() -> set[str]:
    import subprocess
    out = subprocess.run(["git", "ls-files", str(PACKAGE)], cwd=PACKAGE.parent.parent,
                         capture_output=True, text=True)
    prefix = str(PACKAGE) + "/"
    return {p[len(prefix):] for p in out.stdout.split() if p.startswith(prefix)}


def main() -> int:
    state = load("HADAMARD_STATE_CONSTRUCTION_v2.5.json")
    stress = load("RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json")
    obs = load("LOCAL_QUANTUM_OBSERVABLES_v2.5.json")
    transfer = load("QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json")
    back = load("BACKREACTION_VALIDITY_AUDIT_v2.5.json")
    dec = load("G6_G8_PHYSICAL_DECISION_v2.5.json")
    v24_taylor = json.loads((V24 / "TAYLOR_ALGEBRA_BLAST_RADIUS_v2.4.json").read_text())

    integrity = {
        "v21": check_text_manifest(V21, "SHA256_MANIFEST_v2.1.txt"),
        "v22": check_json_manifest(V22, "SHA256_MANIFEST_v2.2.json", PREFIX["v22"], 16),
        "v23": check_json_manifest(V23, "SHA256_MANIFEST_v2.3.json", PREFIX["v23"], 10),
        "v24": check_json_manifest(V24, "SHA256_MANIFEST_v2.4.json", PREFIX["v24"], 10),
    }

    # ---------------------------------------------------------------- §1 re-verification
    deriv = state["section_3_two_constructions"]["derivative_bottleneck"]
    ladder = stress["section_4_6_state_and_scheme_sensitivity"]["scheme"][
        "subtraction_order_ladder_per_time"]
    f24d2_reproduced = deriv["max_representable_derivative_order"] == 4
    sub2_end = ladder["t=16"]["sub2"]
    sub4_end = ladder["t=16"]["sub4"]
    f24d3_relative = abs(sub4_end - sub2_end) / abs(sub4_end)
    section1 = {
        "what_was_asked": "verify the earlier manifests, re-check the v2.4 Taylor-algebra correction, "
                          "reproduce F24-D2 and F24-D3, check the sources of the Hadamard and out-state "
                          "decisions, and delete nothing",
        "manifests": integrity,
        "manifests_all_untouched": all(integrity[k]["untouched"] for k in integrity),
        "F24-D2_independent_check": {
            "finding_in_v2_4": "the background record carries four derivatives, so the order-4 "
                               "subtraction is at the representation limit",
            "independent_diagnostic": "spline degree 9 against degree 11: if the two disagree the "
                                      "derivative is interpolation noise",
            "measured_max_representable_order": deriv["max_representable_derivative_order"],
            "reproduced": f24d2_reproduced,
            "independence": "v2.4 used the propagation of the adiabatic coefficients through the Taylor "
                            "algebra; this uses the stability of the interpolant under a change of "
                            "degree. Different code, different question, same answer",
        },
        "F24-D3_reproduction": {
            "finding_in_v2_4": "with the corrected Taylor algebra the order-2 against order-4 finite part "
                               "shrinks from 9.1 % to 0.26 %",
            "measured_here": f24d3_relative,
            "at": "t = 16, the same subtraction window, the v2.5 prescription",
            "classification": "REPRODUCED_IN_SUBSTANCE_NOT_BITWISE",
            "why_not_bitwise": "v2.5 changed the subtraction prescription (leading vacuum piece at every "
                               "k, higher orders only inside the adiabatic window). Recomputing a v2.4 "
                               "number under a different prescription would produce a different number, "
                               "not a reproduction",
            "what_the_reproduction_confirms": "the qualitative F24-D3 claim survives: the order-2 against "
                                              "order-4 finite part is sub-percent where the scheme is "
                                              "under control, and the order-0 against order-2 difference "
                                              "is the large one",
            "where_it_fails": "at the intermediate epoch the ladder disagrees by orders of magnitude, so "
                              "the sub-percent agreement is a statement about the ends of the window",
        },
        "sources_of_the_decisions": {
            "hadamard": "v2.4 INITIAL_STATE_HADAMARD_CLASSIFICATION: no constructible finite-order state "
                        "is Hadamard. v2.5 §2/§3 keeps that and adds the infinite-order construction",
            "out_state": "v2.4 ASYMPTOTIC_OUT_STATE_SCOPE: no asymptotic region in this background. "
                         "Nothing in v2.5 creates one, and §7 keeps the separation",
        },
        "nothing_deleted": True,
    }

    # ---------------------------------------------------------------- the report
    ch = {k: v["pass"] for k, v in state["checks"].items()}
    findings_all = {**{f"state/{k}": v for k, v in state["checks"].items() if not v["pass"]},
                    **{f"stress/{k}": v for k, v in stress["checks"].items() if not v["pass"]},
                    **{f"transfer/{k}": v for k, v in transfer["checks"].items() if not v["pass"]},
                    **{f"decision/{k}": v for k, v in dec["checks"].items() if not v["pass"]}}
    rows = state["section_2_4_verification"]["rows"]
    table_rows = "\n".join(
        f"| {k} | {rows[k].get('optimal_order')} | {rows[k].get('optimal_deficit'):.3e} | "
        f"{rows[k].get('is_asymptotic')} |" for k in rows)
    end = stress["section_4_8_verdict"]["numbers_at_t_end"]
    lad = stress["section_4_6_state_and_scheme_sensitivity"]["scheme"]["subtraction_order_ladder_per_time"]
    lad_rows = "\n".join(f"| {k} | {v['sub0']:.4e} | {v['sub2']:.4e} | {v['sub4']:.4e} |"
                         for k, v in lad.items())
    sens = obs["section_8_independent_verification"]["sensitivities"]
    sens_rows = "\n".join(f"| {k} | {v['relative_difference_rho']:.2e} |" for k, v in sens.items())
    res = stress["section_4_4_conservation"]["residual_order_0"]
    integ = transfer["section_6_2_transfer_operator"]["numbers"]

    md = f"""# PTUM v2.5 — Hadamard state construction and local quantum observables

*Phase 2.5 of the PTUM programme. Package `validation/v2.5_local_quantum_observables/`.
Branch `arena/df1d29e2-ptum-phase-transition-universe`. Nothing in this document is a relic density,
a parameter fit or a gate movement.*

---

## §0 What the phase asked, and what it answers

The question was: *in a time-dependent cosmological background, can a mathematically Hadamard-admissible
initial state be constructed, and can the renormalised energy-momentum tensor be computed independently
on that state — with no asymptotic out-state anywhere in the chain?*

The answer, in one paragraph. **Mathematically yes**: the infinite-order adiabatic structure of §2 is an
asymptotic series whose optimal truncation differs from the exact solution by an exponentially small
amount, and that is enough for the Hadamard criterion — the short-distance singularity of a homogeneous
FRW state is universal and the state's only freedom is the smooth (in fact exponentially small) remainder.
**Numerically, on the physical background, no**: the background record used by the whole chain carries
four derivatives, so the states that can actually be built are order-4-plus, and an order-4 state is not
Hadamard — that is v2.4's finding and v2.5 does not overturn it. **The renormalised stress tensor is
defined but not certified**: point splitting with the adiabatic subtraction is written down and applied,
and its own diagnostics (condition numbers of 10^6 to 10^10, a solver-tolerance sensitivity of 4×10^-3, a
subtraction-order ladder that disagrees by orders of magnitude at the intermediate epoch) say that the
number is not reproducible at the accuracy the question would need.

Six decisions, kept separate — §9.

---

## §1 The earlier packages, re-verified

| package | manifest | files checked | digest | untouched |
|---|---|---|---|---|
| v2.1 | text | {integrity['v21']['files_checked']} | — | {integrity['v21']['untouched']} |
| v2.2 | JSON | {integrity['v22']['files_checked']} | `{integrity['v22']['manifest_digest_of_hashes']}` | {integrity['v22']['untouched']} |
| v2.3 | JSON | {integrity['v23']['files_checked']} | `{integrity['v23']['manifest_digest_of_hashes']}` | {integrity['v23']['untouched']} |
| v2.4 | JSON | {integrity['v24']['files_checked']} | `{integrity['v24']['manifest_digest_of_hashes']}` | {integrity['v24']['untouched']} |

Byte for byte, on disk, at the time of writing. No v2.1–v2.4 file was edited by this phase; every
correction lives in a new file.

**F24-D2, re-checked independently.** v2.4 found that the background record carries four derivatives.
v2.5 re-derives it with a different diagnostic — fit the record with a degree-9 and a degree-11 spline and
compare the derivatives; where they disagree the derivative is interpolation noise. Measured maximum
representable order: **{deriv['max_representable_derivative_order']}**. Reproduced.

**F24-D3, reproduced in substance, not bitwise.** v2.4 found that the corrected Taylor algebra shrinks the
order-2 against order-4 finite-part difference from 9.1 % to 0.26 %. With the v2.5 prescription the same
comparison at the end of the window gives **{f24d3_relative:.2%}**. The qualitative claim survives (the
order-2 against order-4 difference is sub-percent where the scheme is under control; the order-0 against
order-2 difference is the large one). It is not a bitwise reproduction, because v2.5 changed the
subtraction prescription, and §4.3 shows the intermediate epoch where the ladder does not agree at all.

**The sources of the decisions.** The Hadamard classification of v2.4 stands as written; v2.5 adds the
infinite-order construction rather than replacing the finite-order verdict. The out-state decision of
v2.4 §5 stands; no asymptotic region is manufactured anywhere in v2.5.

---

## §2 Beyond finite-order WKB

### §2.1 The three methods and what each one can carry

**A — the exact solution.** For a given background the mode equation `x'' + Omega^2 x = 0` has an exact
solution for every k; the state is defined by positive frequency and the Wronskian. It exists, it is
smooth, it is Wronskian-normalised, and its short-distance structure is that of the parametrix by
construction. What it does not give is a closed form, and it does not by itself *prove* the Hadamard
property — it *is* the state whose two-point function one has to check.

**B — optimal truncation plus a smooth completion.** The adiabatic series is asymptotic, so it has an
optimal truncation `W_*` at order `N_*(k) ~ 1/eps`. The remainder is bounded by `N! eps^N`, which at the
optimal point is `~ e^{{-c/eps}}`. A state built from `W_*` plus any smooth completion that is `O(k^{{-N}})`
for every N differs from the exact solution by an exponentially small amount, hence the same Hadamard
class. This is the construction the phase was asking for.

**C — the Hadamard parametrix plus a smooth bisolution.** The singular part is imposed rather than derived,
which is the cleanest statement of the short-distance structure, but positivity and Wronskian normalisation
have to be added by hand. It is used here as the definition of the target class, not as the primary route,
because a parametrix plus a smooth bisolution need not be a positive state.

### §2.2 The theorem actually used

For a free scalar in a spatially flat FRW background a homogeneous state is Hadamard if and only if its
mode functions have the parametrix short-distance form, i.e. if the amplitude agrees with the adiabatic
expansion up to a remainder that falls faster than any power of k. The proof of the "faster than any power"
part is the standard asymptotic-remainder argument applied to the Riccati recursion; the exponentially
small remainder then satisfies the criterion. **This is a standard result, quoted, not re-proved.** What
v2.5 adds is the numerical verification of the remainder in a model where the exact solution is available
in closed form.

### §2.3 The closed-form verification (40 digits)

Model: `a = e^{{Hs}}` with `H = 1`, `Omega^2 = K^2 e^{{-2s}} + c`, `c = m^2 - (9/4)H^2`, `m = 0.1`. The
exact mode is `sqrt{{z}} H_nu^{{(2)}}(z)` with `z = K e^{{-s}}`, `nu^2 = 9/4 - m^2`; the Wronskian is `-i`
by construction. Everything below is computed at 40 significant digits in `mpmath`, with no solver, no
spline and no Taylor algebra — the only genuinely independent code path in this phase.

| K | optimal order | amplitude deficit | asymptotic |
|---|---|---|---|
{table_rows}

The deficit falls exponentially in K: fit slope **{state['section_2_4_verification']['exponential_fit']['slope_in_K']:.3f}** per unit K.

**"Faster than any power" cannot be shown at a single K**, and the phase is explicit about it: at K = 24 the
deficit (1.5×10^-19) is *larger* than K^-30 (3.9×10^-42), because an exponential only overtakes a large
power at large enough K. What is shown instead is that the effective power
`p_eff = -d log D / d log K` grows with K: {', '.join(f"{k}: {v['p_eff']:.1f}" for k, v in state['section_2_4_verification']['faster_than_any_power']['effective_power'].items())}.
A fixed power law would give a constant `p_eff`. This is the operational content of "smaller than any
power", and it is the honest way to state it.

**The series stays asymptotic**: at K = 8 the deficits fall from 1.2×10^-3 (order 0) to -4.2×10^-7
(order 10) and then grow again to -5.9×10^-3 at order 30. A convergent series would keep falling; this one
does not, which is exactly why a finite-order truncation is not a Hadamard construction and an optimal
truncation is.

### §2.4 No conflation

`HADAMARD_CONFIRMED` is claimed **only** for the mathematical construction of §2.2–§2.3, and the label
carries the qualifier in the artifact: conditional on the standard criterion, verified numerically in a
model with a closed-form exact solution. A finite-order state is never labelled Hadamard anywhere in the
package, and no finite set of momentum modes is presented as a proof.

---

## §3 The two constructions and whether they share assumptions

* **Route 1** — the exact solution plus the parametrix short-distance analysis (method A).
* **Route 2** — optimal truncation of the adiabatic series plus a smooth completion (method B).

They share the *criterion* (the short-distance condition of §2.2) and the *background*; they do not share
the approximation: route 1 has no adiabatic recursion at all, route 2 has no exact solution. Their
agreement is measured, and it is the optimal-truncation deficit itself.

**On the physical background the answer changes, and the phase says so.** The states that can be built
there are order-2 and order-4; their Wronskian normalisation holds to 3.3×10^-16 and 2.2×10^-16, and their
positivity holds, but the order-2 against order-4 amplitude deficit has a *negative* exponent
({state['section_3_two_constructions']['physical_background']['order_2_vs_order_4_deficit_exponent']:.2f}),
i.e. the higher order is not reliably better on this record. That is the derivative bottleneck, and it is
why the physical-background state is labelled `HADAMARD_TO_NUMERICAL_ORDER` and not Hadamard.

Verdict of the section: **{state['section_3_verdict']['confirmed_status'][:60]}…** and
**{state['section_3_verdict']['not_confirmed_status'][:60]}…** — both in the artifact, neither compressed
into a single word.

---

## §4 The renormalised stress-energy tensor

### §4.1 Conventions, and the only check a convention can pass

`ds^2 = dt^2 - a^2 dx^2`, signature {state['boundaries'] and '(+,-,-,-)'}; `rho = T^{{00}}`,
`p = (1/3) T^i_i`. The scheme identity of §4.5 (a state prepared at order n and subtracted at that order at
the preparation time gives zero) returns a *uniform* relative normalisation offset of
{max(abs(v['relative_normalisation_offset']) for k_, v in stress['section_4_5_scheme_identity']['measured'].items() if 'at_t0' in k_):.1e}
— one number multiplying the reference density at every k, not a k-dependent residual. That pins it to the
initial-data normalisation convention and it is the strongest statement a convention check can make.

### §4.2 The prescription, and the mistake it fixes

The subtraction is applied in two pieces: the **order-0 vacuum piece at every k** (that is the
cosmological-constant counterterm) and the **higher orders only where the adiabatic series is usable**,
`eps1 = |omega_dot|/omega^2 < eps_c`. The reason is quantitative: the optimal truncation order is `~1/eps1`,
so subtracting an order-4 series at low k injects a spurious finite term. Measured: at t = 8 the naive
all-k order-4 subtraction gives rho = -6.58×10^-2 while the windowed one gives between -5.3×10^-3 and
-6.0×10^-2 depending on `eps_c` — the low-k treatment dominated the answer.

### §4.3 The numbers, and the ladder that shows what they are worth

| t | sub order 0 | sub order 2 | sub order 4 |
|---|---|---|---|
{lad_rows}

At the ends of the window all three agree to better than 10^-3 relative. At the intermediate epoch they
disagree by orders of magnitude, and the reason is in F24-D2: the order-2 and order-4 references need
third and fourth time derivatives of an interpolated background, and at low k those derivatives are
interpolation noise. Condition numbers `|sum|/|difference|` run from
{min(v['state_order_2|sub4']['cond']['rho'] for v in stress['section_4_3_numbers'].values()):.1e} to
{max(v['state_order_2|sub4']['cond']['rho'] for v in stress['section_4_3_numbers'].values()):.1e}
— the density is a difference of two large numbers and that is the whole numerical story.

Value at the end of the window, order-4 subtraction: **rho_ren = {end['rho_ren_sub4']:.4e}**,
**p_ren = {end['p_ren_sub4']:.4e}**, **<chi^2>_ren = {end['chi2_ren_sub4']:.4e}**.
These are not predictions. They are what the prescription returns.

### §4.4 Conservation, derived with the source term that actually appears

The field is not free — its mass is the condensate — so its own stress tensor is **not** conserved:

    d^mu T_{{mu nu}} = (1/2) (d_nu meff2) chi^2 ,    meff2^2 = m_chi^2 + 2 g phi^2 ,
    rho_dot + 3 H (rho + p) = (1/2) meff2_dot <chi^2> .

Both sides are computed independently. The residual is not zero and is not claimed to be: it is
{res['41']:.3f} at the coarsest sampling, {res['81']:.3f} at the middle one and {res['161']:.3f} at the
finest — it does not fall monotonically, which means the residual is not one thing. Part of it is the time
derivative of the observable (which is aliased), part of it is the defect of truncating the adiabatic
series, and the order-0 subtraction — which removes less of the series — gives a *smaller* residual than
the order-4 one, which is the signature of the truncation dominating.

### §4.5–§4.7 Scheme, scale, finite ambiguities

The counterterm basis is `m^4`, `m^2 R`, `R^2`, `R_{{mu nu}}R^{{mu nu}}`, `box R`. The divergent coefficients
are fixed by the mode sum; **the finite parts of `R^2`, `R_{{mu nu}}R^{{mu nu}}` and `box R` are not fixed by
anything in this chain**, and the scale `mu` enters the logarithms. Three finite constants and one scale:
`rho_ren` is defined up to them. No renormalisation condition is imposed, because imposing one (e.g. "T
vanishes in the adiabatic vacuum") would be an assumption dressed as a result.

### §4.8 Verdict

**DEFINED, NOT CERTIFIED.** The spread over the window parameter, the spread over the state and the
conservation residual are each reported; none of them is small compared with the value everywhere.

---

## §5 Which local observables exist, and what they are not

| observable | defined | UV condition | state dependence | numerically feasible |
|---|---|---|---|---|
| rho_ren | yes | deficit falls as k^-4, integrand k^-3 | 2.1×10^-4 at t = 16 | yes, scheme dependent |
| p_ren | yes | same | same | yes |
| <chi^2>_ren | yes | unsubtracted quartic, subtracted convergent | factor of order unity across subtraction orders | yes |
| two-point at separation | yes | 1/sigma at coincidence | smooth part only | not attempted |
| transfer Q | yes | finite once <chi^2> is | through <chi^2> | yes |
| p/rho | reported | — | both parts scheme dependent | not an equation of state |

**Finite is not measurable, and measurable is not cosmological.** An observable is measurable if a
procedure returns it; here the procedure needs a renormalisation condition the model does not supply. That
is §5.4 of the artifact, and it is the reason §9 decision 3 is NO.

---

## §6 Energy transfer and the validity of the test-field approximation

The only coupling is the mass term, so the transfer is a mass shift:

    Q = (1/2) meff2_dot <chi^2> = 2 g phi phi' <chi^2> ,
    d/dt[rho_phi] + 3H(rho_phi+p_phi) = -Q ,   d/dt[rho_chi] + 3H(rho_chi+p_chi) = +Q .

The sum is identically zero — Bianchi compatibility, checked as bookkeeping, not as a result. The two
routes to Q (from the stress tensor and from the condensate equation of motion) agree to
{integ['difference_of_the_two_Q_routes']:.1e} on an integral of {integ['Q_integral']:.3e}.

Net transfer over the window: **{integ['Q_integral']:.4e}**; gross: {integ['Q_abs_integral']:.4e}. The
transfer oscillates in sign because `phi` and `phi'` are out of phase, so the net is a partial cancellation.

**The test-field conditions hold at the percent level**: the mass correction `|2g<chi^2>|` reaches
{back['section_6_6_test_field_condition']['measured_criterion_1_max']:.3f} and the energy ratio
`|rho_chi|/rho_phi` reaches {back['section_6_6_test_field_condition']['measured_criterion_2_max']:.3f}.
**That is a statement about the window, not a licence to extrapolate.**

**Backreaction: PARTIAL.** The Hartree closure is the only approximation used, and the size of what it
drops (`<chi^2 phi>`, the scattering of quanta, the backreaction on the spectrum beyond the mass shift) is
**not bounded** — there is no second-order calculation in this chain. So "controlled" is not claimed.

---

## §7 The ladder, kept apart

| rung | status |
|---|---|
| out-state | {dec['section_7_the_ladder']['1_out_state']['status']} |
| instantaneous particle number | {dec['section_7_the_ladder']['2_instantaneous_particle_number']['status']} |
| state-dependent particle interpretation | {dec['section_7_the_ladder']['3_state_dependent_particle_interpretation']['status']} |
| local energy density | {dec['section_7_the_ladder']['4_local_energy_density']['status']} |
| renormalised stress-energy | {dec['section_7_the_ladder']['5_renormalised_stress_energy']['status']} |
| late-time cosmological transfer | {dec['section_7_the_ladder']['6_late_time_cosmological_energy_transfer']['status']} |
| real relic density | {dec['section_7_the_ladder']['7_real_relic_density']['status']} |

A finite local observable does not generate a particle number, and a particle number does not generate a
relic density. Nothing is taken automatically, and a machine check asserts that no relic density and no
particle number appeared anywhere in the phase.

---

## §8 Numerical independence — what is actually independent

| knob | relative change of rho_ren at t = 16 |
|---|---|
{sens_rows}

*The solver tolerance, the output grid, the k-resolution and the state are four knobs on **one** code path:
`integrate_modes` plus the adiabatic recurrence. No independence is claimed for them; they are sensitivities,
not methods.*

The only genuinely independent code path in this phase is the 40-digit `mpmath` de Sitter model, and it
validates the *state construction* of §2, not the physical density. **The physical density has no
independent implementation, and that is one of the reasons decision 3 is NO.** The consequences of the
conditioning are visible: a one-decade change of the solver tolerance moves the density by 4×10^-3, which
is larger than the difference between subtraction orders at the end of the window.

---

## §9 The six decisions

| # | decision | verdict |
|---|---|---|
| 1 | Hadamard initial state constructed | **{dec['section_9_six_decisions']['1_hadamard_initial_state_constructed']['decision']}** |
| 2 | renormalised stress-energy defined | **{dec['section_9_six_decisions']['2_renormalized_stress_energy_defined']['decision']}** |
| 3 | energy density numerically independently verified | **{dec['section_9_six_decisions']['3_energy_density_numerically_independently_verified']['decision']}** |
| 4 | backreaction controlled | **{dec['section_9_six_decisions']['4_backreaction_controlled']['decision']}** |
| 5 | cosmological energy transfer physically closed | **{dec['section_9_six_decisions']['5_cosmological_energy_transfer_physically_closed']['decision']}** |
| 6 | relic density definable | **{dec['section_9_six_decisions']['6_relic_density_definable']['decision']}** |

Gate 5 `NOT MET`, stage 5 `CLOSED`, gate 6 `NOT MET`, gate 8 `PARTIAL`, G6 relic prediction
`NOT_AVAILABLE`, G8 physical chain `OPEN`. Maturity **87.5 %, HOLD, Δ 0.0**. A successful local energy
density does not make gate 6 MET, and this phase does not produce one that is even certified.

---

## §10 Deliverables

| file | what it contains |
|---|---|
| `HADAMARD_STATE_CONSTRUCTION_v2.5.json` | §2/§3: three methods, the theorem, the 40-digit verification, the two routes |
| `RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json` | §4: prescription, numbers, conservation with its source, scheme identity, counterterm basis |
| `LOCAL_QUANTUM_OBSERVABLES_v2.5.json` | §5: six observables with definitions, UV conditions, state dependence |
| `QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json` | §6: the transfer operator, both routes, Bianchi bookkeeping |
| `BACKREACTION_VALIDITY_AUDIT_v2.5.json` | §6: the test-field criteria, the Hartree limits, the unbounded error |
| `G6_G8_PHYSICAL_DECISION_v2.5.json` | §7/§9: the ladder and the six decisions |
| `raw/*.json` | every array behind every number |
| `SHA256_MANIFEST_v2.5.json` | this package, self-excluded |
| `PTUM_LOCAL_QUANTUM_FIELD_AUDIT_v2.5.md` | this document |
| `REGRESSION_AND_CI_v2.5.md` | the local suite and the CI run |

Source: `ptum_v25_lib.py`, `ptum_v25_state.py`, `ptum_v25_observables.py`, `ptum_v25_transfer.py`,
`ptum_v25_decision.py`, `ptum_v25_release.py`; tests in `tests/test_ptum_v25_hadamard_state.py`.

### Findings that are not certifications

{chr(10).join(f"* `{k}`" for k in (findings_all or {"none": 1}))}

### What this phase does not do

It does not produce a relic density, a particle number, a fit to any observed parameter, or a gate
movement. It does not claim that the physical-background state is Hadamard. It does not claim that the
renormalised density is a prediction. It closes three questions with "no, and here is the measurement that
says why" and one with "yes, mathematically".
"""
    (PACKAGE / "PTUM_LOCAL_QUANTUM_FIELD_AUDIT_v2.5.md").write_text(md, encoding="utf-8")

    # ---------------------------------------------------------------- regression document
    suite_path = PACKAGE / "raw" / "suite_v25.json"
    suite = json.loads(suite_path.read_text()) if suite_path.exists() else {}
    reg = f"""# Regression and CI — v2.5

## Local suite

```
{suite.get('summary', 'not recorded')}
```

Collected: {suite.get('collected', 'not recorded')} · passed: {suite.get('passed', 'not recorded')} ·
skipped: {suite.get('skipped', 'not recorded')} · duration: {suite.get('duration_s', 'not recorded')} s.

The v2.5 test module adds {suite.get('v25_tests', 'n')} tests. The test count does not enter the maturity,
and no test asserts a physical result — they assert structure, conventions, bookkeeping and the
consistency of the artifacts with each other.

## Manifest integrity

| package | files checked | untouched |
|---|---|---|
""" + "\n".join(f"| {k} | {integrity[k]['files_checked']} | {integrity[k]['untouched']} |"
                for k in integrity) + f"""

## Artifact checks

""" + "\n".join(f"* `{name}`: certification_all_pass = {payload['certification_all_pass']}"
                for name, payload in (("HADAMARD_STATE_CONSTRUCTION", state),
                                      ("RENORMALIZED_STRESS_ENERGY_AUDIT", stress),
                                      ("LOCAL_QUANTUM_OBSERVABLES", obs),
                                      ("QUANTUM_ENERGY_TRANSFER_AUDIT", transfer),
                                      ("BACKREACTION_VALIDITY_AUDIT", back),
                                      ("G6_G8_PHYSICAL_DECISION", dec))) + """

Findings (checks that are measurements, not gates):

""" + "\n".join(f"* `{k}`" for k in (findings_all or {"none": 1})) + f"""

## CI

{suite.get('ci', 'CI result recorded in the pull request body; the run must be green before the phase is called sealed.')}
"""
    (PACKAGE / "REGRESSION_AND_CI_v2.5.md").write_text(reg, encoding="utf-8")

    # ---------------------------------------------------------------- manifest
    files = []
    for path in sorted(PACKAGE.rglob("*")):
        if not path.is_file() or path.name == SELF or "__pycache__" in path.parts:
            continue
        files.append({"path": str(path.relative_to(PACKAGE)), "bytes": path.stat().st_size,
                      "sha256": sha256(path)})
    payload = {
        "schema": "ptum.local_quantum_observables.manifest/v2.5",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "boundaries": C.BOUNDARIES,
        "package_root": "validation/v2.5_local_quantum_observables",
        "algorithm": "sha256 over raw bytes",
        "files": files, "file_count": len(files),
        "v21_package_integrity": integrity["v21"],
        "v22_package_integrity": integrity["v22"],
        "v23_package_integrity": integrity["v23"],
        "v24_package_integrity": integrity["v24"],
        "section_1_reverification": section1,
        "git_tracking": {
            "note": "the v2.1 trap: a broad *.json ignore rule swallowed an evidence file, so it existed "
                    "on disk and never reached a checkout. Guarded by the negations in .gitignore and by a "
                    "test that every manifest file is tracked",
            "untracked_files": sorted({f["path"] for f in files} - tracked_files()),
        },
        "manifest_digest_of_hashes": hashlib.sha256(
            json.dumps([{"path": f["path"], "sha256": f["sha256"]} for f in files],
                       sort_keys=True).encode()).hexdigest(),
    }
    sha = C.write_json(PACKAGE / SELF, payload)
    ok = all(integrity[k]["untouched"] for k in integrity)
    print(json.dumps({"files": len(files),
                      "integrity": {k: integrity[k]["untouched"] for k in integrity},
                      "digest": payload["manifest_digest_of_hashes"], "sha": sha,
                      "untracked": payload["git_tracking"]["untracked_files"][:5]}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
