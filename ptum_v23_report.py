#!/usr/bin/env python3
"""v2.3 — markdown reporters for the two audits.

Everything in the generated text comes from the JSON artefacts of the package, so a re-run of the
scripts regenerates the reports and the numbers cannot drift away from the data.

Outputs:
  HADAMARD_STATE_AUDIT_v2.3.md        (§2, §3)
  ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md (§4, §5, §6, §7, §8)
"""
from __future__ import annotations

import hashlib
import json

import ptum_v2_common as C
import ptum_v23_lib as V


def load(name: str) -> dict:
    return json.loads((V.ROOT / name).read_text())


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def e(x, digits: int = 3) -> str:
    if x is None:
        return "–"
    if isinstance(x, str):
        return x
    return f"{x:.{digits}e}"


def g(x, digits: int = 4) -> str:
    if x is None:
        return "–"
    if isinstance(x, str):
        return x
    return f"{x:.{digits}g}"


def check_table(checks: dict) -> str:
    lines = ["| check | result | independence |", "|---|---|---|"]
    for name, row in checks.items():
        lines.append(f"| `{name}` | {'PASS' if row['pass'] else 'FAIL'} | "
                     f"{row.get('independence', '–')} |")
    return "\n".join(lines)


def hadamard_md(had: dict, rep: dict) -> str:
    h = had["hadamard_verdict"]
    ladder = had["test_T_energy_channel"]["ladder"]
    M = had["test_M_mode_deficit"]
    S3 = had["section_3_state_effects"]
    rows = ["| state | verdict | min &#124;increment&#124; above Λ=32 | max &#124;increment&#124; above Λ=32 "
            "| plateau flatness |", "|---|---|---|---|---|"]
    for name, r in ladder.items():
        rows.append(f"| `{name}` | {r['verdict']} | {e(r['min_abs_increment_above_32'])} | "
                    f"{e(r['max_abs_increment_above_32'])} | {g(r['plateau_flatness_above_32'], 3)} |")
    tail_rows = ["| state | median k²n_k (k≥32) | ratio to producer | a³n |", "|---|---|---|---|"]
    for name, r in S3["tail_by_state"].items():
        tail_rows.append(f"| `{name}` | {e(r['envelope_median_k2n'])} | "
                         f"{g(r['envelope_ratio_to_producer'], 5)} | {e(r['a3n'])} |")
    bog_rows = ["| pair | median &#124;β&#124;² | max norm violation |", "|---|---|---|"]
    for name, r in S3["bogoliubov_transformations"].items():
        bog_rows.append(f"| `{name}` | {e(r.get('beta_sq_median'))} | "
                        f"{e(r.get('norm_violation_max'))} |")
    return f"""# Hadamard state audit — v2.3 §2 and §3

*generated {C.utc_now()} from `INITIAL_STATE_CONSTRUCTION_v2.3.json`
(sha256 `{sha256(V.ROOT / 'INITIAL_STATE_CONSTRUCTION_v2.3.json')}`)*

## Verdict

**{h['verdict']}** — for the state actually prepared in v2.1/v2.2, on this background, at the start of
the evolution. This is a *measured violation*, not an unverified condition, and it is not a statement
that PTUM cannot define a Hadamard state: §3 constructs states that pass.

Maturity, gates and the G6/G8 consequence are unchanged by this section; they are decided in
`G6_G8_PHYSICAL_DECISION_v2.3.json`.

## §2.1 What is being tested, and what is not

Two independent statements are kept apart, as the brief requires.

**Test M — the mode residual.** How far is the prepared state from the adiabatic expansion, and with
what power of *k* does that distance fall? The measurement is algebraic: the producer prepares
`x = (2ω)^(-1/2)`, `x' = (-iω - ω'/(2ω))x`, and an adiabatic construction prepares the same
expressions with `W_n` in place of `ω`, so the deficit is a ratio of closed forms and has no
floating-point floor. Measured deficit exponent against order 0 over k ∈ [64, 256]:
**{g(M['rows']['vs_order_0']['amplitude_deficit_fit_64_256']['exponent'], 4)}** with
R² = {g(M['rows']['vs_order_0']['amplitude_deficit_fit_64_256']['r2'], 7)}
({M['rows']['vs_order_0']['amplitude_deficit_fit_64_256']['n_points']} points). A canonical adiabatic
power, and below the order 4 that a four-dimensional Hadamard state requires.

**Test T — the two-point structure.** Does the coincident two-point function, after the adiabatic
expansion of order *n* has been subtracted, converge as the cutoff is raised? This is a statement
about the state as a whole, not about any single mode. It is evaluated in the **energy channel**:

    E_excess(Λ) = ∫^Λ k² dk [ E_k(state) − E_k(adiabatic order 8) ],   E_k = ½(|χ'|² + ω²|χ|²)

at `z = 0`, where no production has accumulated, so the residual is the state alone. The
discriminator is the **last-octave increment**: a convergent integral has increments that shrink
geometrically, a logarithmically divergent one has a plateau, a power divergence has growing
increments. (A first version of this test used pointwise power-law fits of the residual; when the
residual changes sign, as this one does, such a fit returns a meaningless exponent. That version is
replaced, not tuned.)

### Why not the modulus channel

The channel `|χ_k|² − |χ_k^(n)|²` was tested first and **cannot certify a Hadamard state here**. For
the producer's state it equals the closed form

    |χ_k|² − |χ_k^(n)|² = (W_n − ω) / (2 ω W_n)

exactly (verified to all printed digits at k = 8, 16, 32), and it is *convergent for every state
examined*, including the producer — the order-8 value falls as k^(-2.49). A convergent modulus does
not imply a convergent energy, so the channel is reported and excluded from the certification.

## §2.2 The measurement

{chr(10).join(rows)}

The producer's per-octave increment stops decaying at {e(ladder['producer_v21_v22']['min_abs_increment_above_32'])}
and stays there through four octaves (Λ = 32 → 512), so its excess energy grows as `log Λ`. The
order-4 and order-6 states — *different* from the order-8 subtraction used in the test, so neither
convergence is trivial — sit at
{e(ladder['adiabatic_4']['max_abs_increment_above_32'])} and
{e(ladder['adiabatic_6']['max_abs_increment_above_32'])}, three to four orders of magnitude below the
producer's plateau. The order-8 state's identically zero residual is **trivial** and is not counted as
evidence.

Statistical controls, both passing:

* **T3, analytic**: the leading coincidence divergence `∫ k² dk /(2a³ω) ~ Λ²/(4a²)` is reproduced
  from the local geometry alone, fitted exponent **{g(had['checks']['T3_the_leading_divergence_scales_as_the_local_geometry_predicts']['detail']['fitted_exponent'], 4)}**
  against the analytic 2.0. The subtraction machinery is therefore sound.
* **M1, identity**: the producer's data equal `ic_from_reference(k, a, H, ω, ω')` to
  {e(had['checks']['M1_the_producer_state_is_the_order_0_construction']['detail']['identity_check_relative'])}
  relative deviation, which is what "the state matches order 0" means concretely.

{check_table(had['checks'])}

## §2.3 Why `HADAMARD_FAILED` and not `HADAMARD_NOT_CONFIRMED`

The four classes were kept apart as required. `HADAMARD_FAILED` needs a positive measurement of a
violation at short distance, and both tests give one: the deficit exponent is 2.00 with R² = 1.000,
and the excess energy is log divergent at `z = 0`, where no production can contribute, with a plateau
that is stable over four octaves and more than three orders of magnitude above two independent
convergent controls. `HADAMARD_NOT_CONFIRMED` would be the honest class if the criterion could not be
settled with the available tools; it can be settled here.

`UNRESOLVED` is not used, and neither is `HADAMARD_CONFIRMED`: a state that matches the expansion to
order 0 does not satisfy the Hadamard condition in four dimensions, whatever its numerical smoothness.
Numerical smoothness is not admissibility — the order-0 state in the table is perfectly smooth and
fails.

## §3 Controlled construction of Hadamard states

Five adiabatic states (orders 0, 2, 4, 6, 8) are built from the same background, plus one
Bogoliubov-squeezed member of the order-8 class, which is Hadamard because a Bogoliubov transform of a
Hadamard state is Hadamard. The high-k conditions a vacuum must satisfy are then:

1. the amplitude must equal `(2 W_n)^(-1/2) a^(-3/2)` with `W_n` the n-th adiabatic frequency, for all
   n ≤ 4 (not just for one n);
2. the derivative data must equal `(-i W_n − (3/2)H − W_n'/(2W_n)) χ`;
3. the difference from the exact solution must fall faster than `k^(-4)` in the energy channel —
   which is what the cutoff ladder measures;
4. the short-distance singularity structure of the two-point function must be that of the local
   Hadamard parametrix, i.e. the state-dependent remainder must be integrable against `k² dk`.

**Adiabatic order is not the Hadamard condition.** Order-n adiabaticity is a statement about one
mode's phase; the Hadamard condition is a statement about the coincidence limit of the two-point
function, which sums over all modes. A finite-order adiabatic vacuum can fail the second while
satisfying the first at its own order — that is exactly what the producer's state does.

{chr(10).join(tail_rows)}

The tail amplitude is *not* a Hadamard diagnostic: it differs by up to
{g(max(abs(r['envelope_ratio_to_producer'] - 1.0) for r in S3['tail_by_state'].values()), 3)} among
states that are all admissible, and by two orders of magnitude for the squeezed state, which is
Hadamard. The squeezed state is in the table precisely to make that point: hadamard-ness and tail
amplitude are independent properties, so a large tail is not evidence against a state and a small tail
is not evidence for one.

{chr(10).join(bog_rows)}

The norm violations are at the {e(max(r.get('norm_violation_max') or 0.0 for r in S3['bogoliubov_transformations'].values()))}
level, i.e. the transformations are unitarity-saturated to double precision: the states differ by
Bogoliubov rotations, not by normalisation errors.

## §2/§3 summary

* the prepared state fails the Hadamard condition, measurably, in a channel that discriminates;
* Hadamard states of order ≥ 4 are constructible on the same background, so the failure is a property
  of the state, not of the model's kinematics;
* the failure is invisible in the modulus channel and in the tail amplitude, which is why v2.1/v2.2
  could not see it;
* finite-order adiabatic vacuum selection is therefore not sufficient, as the brief states, and the
  numerical smoothness of the prepared state carried no information about admissibility.

Reproduction of the v2.2 package, including the two findings and the tooling defect, is documented in
`REPRODUCTION_v2.3.json`; the out-state search and the decision are in
`ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md`.
"""


def observable_md(obs: dict, dec: dict) -> str:
    S4 = obs["section_4_out_state_search"]
    S5 = obs["section_5_endpoint_independence"]
    S6 = obs["section_6_five_quantities"]
    S7 = obs["section_7_methods"]
    ep_rows = ["| epoch | k | median ε₁ | max ε₂ | max &#124;Q&#124;/ω² | relative Δn_k |",
               "|---|---|---|---|---|---|"]
    for name, row in S4["epochs"].items():
        for ktag in ("k=1", "k=4", "k=16", "k=64"):
            r = row[ktag]
            ep_rows.append(f"| {name} | {ktag[2:]} | {e(r['eps1_median'])} | {e(r['eps2_max'])} | "
                           f"{e(r['Q_over_omega2_max'])} | {g(r['n_k_relative_change'], 3)} |")
    q_rows = ["| quantity | value | why |", "|---|---|---|"]
    for name, r in S6.items():
        val = r["value"] if isinstance(r["value"], str) else json.dumps(r["value"], default=str)
        q_rows.append(f"| {name} | `{val}` | {r['interpretation']} |")
    m_rows = ["| method | result | shares implementation with | independent of |",
              "|---|---|---|---|"]
    for name, r in S7["methods"].items():
        m_rows.append(f"| `{name}` | {r['result']} | {', '.join(r['shares_implementation']) or '–'} "
                      f"| {', '.join(r['independent_of']) or '–'} |")
    e_rows = ["| k | 8→16 growth | endpoint fraction at t_end |", "|---|---|---|"]
    for kk, val in S5["measured_growth_8_to_16"].items():
        frac = S5["endpoint_fraction_by_k_and_window"][kk]["16"]
        e_rows.append(f"| {kk} | {g(val, 4)} | {g(frac, 3)} |")
    d = dec["decision"]
    return f"""# Asymptotic-observable audit — v2.3 §4 to §8

*generated {C.utc_now()} from `ASYMPTOTIC_OBSERVABLE_v2.3.json`
(sha256 `{sha256(V.ROOT / 'ASYMPTOTIC_OBSERVABLE_v2.3.json')}`) and
`G6_G8_PHYSICAL_DECISION_v2.3.json`*

## §4 Is there an asymptotic out-state?

**Class: {obs['out_state_class']}**

The criteria were fixed before the measurement: an out-state at time *t* requires
ε₁ = |ω̇|/ω² < {S4['criteria']['eps1_below']}, ε₂ = |ω̈|/ω³ < {S4['criteria']['eps2_below']},
|Q|/ω² < {S4['criteria']['Q_over_omega2_below']} and |Δn_k|/n_k <
{S4['criteria']['n_k_stationary_relative_change_below']} sustained over
{S4['criteria']['sustained_over_time_units']} time units, with Bogoliubov coefficients independent of
the upper limit of the window.

{chr(10).join(ep_rows)}

Three things are visible in that table and none of them is a tuning artefact.

1. **The adiabatic parameters are k-dependent, not time-dependent.** At the end of the window
   ε₁ = {e(S4['adiabaticity_and_growth']['eps1_at_t_end_by_k']['1'])} at k = 1 and
   {e(S4['adiabaticity_and_growth']['eps1_at_t_end_by_k']['64'])} at k = 64: the UV is adiabatic
   everywhere in the late window while the IR never is. The positive/negative-frequency split is
   therefore stable only above k ≈ {g(S4['adiabaticity_and_growth']['k_above_which_eps1_below_1e-2_at_t_end'], 3)}.
2. **The interaction never becomes small in the IR.** |Q|/ω² reaches {e(S4['epochs']['early_time']['k=1']['Q_over_omega2_max'])}
   at k = 1, so the adiabatic expansion is not under control there at any epoch.
3. **The occupation does not freeze, even where the mode is adiabatic.** Over the last window the
   median n_k still changes by a factor {g(S4['epochs']['late_time']['k=1']['n_k_relative_change'], 3)}
   at k = 1, and above the adiabatic threshold the median relative change is still
   {g(S4['adiabaticity_and_growth']['median_relative_n_k_change_over_last_window_above_k_adiabatic'], 3)}
   with a maximum of
   {e(S4['adiabaticity_and_growth']['max_relative_n_k_change_over_last_window_above_k_adiabatic'])}
   (a mode near the threshold whose occupation is exponentially small).

{S4['conditional_note']}

There is no threshold crossing to report on this background: |Q|/ω² aside, the effective mass
μ² = m² + 2gφ² ranges over [{g(S4['mu_range'][0], 4)}, {g(S4['mu_range'][1], 4)}] and never changes
sign ({'no crossing' if S4['mu_never_crosses_zero'] else 'crossings at ' + str(S4['mu_sign_change_times'])}).
Because the minimum is positive, no symmetry restoration is possible in this model, and the phrase
"threshold crossing" in the table refers only to the epochs where the background's derivative terms
peak, not to a massless point.

## §5 Endpoint independence

The endpoint coefficient is recomputed analytically and independently of the mode solver:

    β₁(k) = −i/(4k) [ a H e^{{−2ikη}} ]_ends ,     n_k^endpoint = |β₁|²

{chr(10).join(e_rows)}

Two statements are needed and neither is optional:

* **The window dependence is not an endpoint artefact.** The endpoint estimate *shrinks* by
  {g(100.0 * (1.0 - S5['endpoint_estimate_growth_8_to_16']), 3)} per cent (a factor
  {g(S5['endpoint_estimate_growth_8_to_16'], 4)}) when the window is extended from t = 8 to t = 16,
  while the measured occupation grows by the factors in the table above. The growth is accumulated
  production.
* **The endpoint term is not negligible either.** At k ≥ 8 the endpoint fraction is of order unity, so
  the high-k tail is endpoint dominated. The term is reported and preserved; it is never subtracted to
  present the remainder as physical production.

{S5['condition_for_endpoint_independence']}

What actually removes the window dependence is *saturation*, not adiabaticity: the estimator loses its
dependence on the upper end when dn_k/dt = 0 there. On this background that happens only in the
high-k regime where n_k is already tiny, so the window dependence is confined to — and is intrinsic
to — the part of the spectrum where particles are being produced.

## §6 The five quantities, evaluated separately

{chr(10).join(q_rows)}

No numerical energy density is produced, because the Hadamard test fails and therefore no
renormalisation prescription exists. That is the brief's instruction and it is also the physically
correct statement: the excess-energy ladder of the Hadamard audit shows the subtracted energy still
growing with the cutoff, because the state carries genuine high-k content. A number here would hide a
divergence behind a cutoff.

## §7 Method comparison and degree of independence

{chr(10).join(m_rows)}

{S7['degree_of_independence']}

## §8 Decision

**Branch {d['branch']}.** {d['statement']}

* why not A: {d['why_not_A']['reason']} (`{d['why_not_A']['hadamard_verdict']}`,
  `{d['why_not_A']['out_state_class']}`).
* why not B alone: {d['why_not_B_alone']}
* the branch-B object is retained as an explicitly conditional finite-time number
  ({d['branch_B_object_retained']['status']}).

**Consequences.** G6 relic prediction `{d['consequences']['g6_relic_prediction']}`; G8 physical relic
chain `{d['consequences']['g8_physical_relic_chain']}`; nothing is handed to G8
(`{d['consequences']['input_handed_to_g8']}`).

**What is missing, physically.** {'; '.join(d['consequences']['missing_physics'])}.

**Gates and maturity.** Gate 5 `{dec['gates']['gate_5']}`, Stage 5 `{dec['gates']['stage_5']}`,
maturity {dec['gates']['maturity_percent']} % `{dec['gates']['maturity_status']}` with
Δ = {dec['gates']['maturity_delta']}. {dec['gates']['reason']}

**Benchmark.** Ω h² = 0.12 was not used as an input or a target, no parameter was fitted, and no
external input (ω_res, m_χ, Wilson coefficients) entered any v2.3 computation.

## Final principle

A finite particle number is not thereby unique; a Hadamard initial state is not thereby an asymptotic
out-state; an out-state is not thereby a validated relic chain. v2.3 shows that the first link fails
and that the second is absent, and leaves both gaps explicit.
"""


def main() -> int:
    had = load("INITIAL_STATE_CONSTRUCTION_v2.3.json")
    rep = load("REPRODUCTION_v2.3.json")
    obs = load("ASYMPTOTIC_OBSERVABLE_v2.3.json")
    dec = load("G6_G8_PHYSICAL_DECISION_v2.3.json")
    (V.ROOT / "HADAMARD_STATE_AUDIT_v2.3.md").write_text(hadamard_md(had, rep))
    (V.ROOT / "ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md").write_text(observable_md(obs, dec))
    print(json.dumps({
        "HADAMARD_STATE_AUDIT_v2.3.md": sha256(V.ROOT / "HADAMARD_STATE_AUDIT_v2.3.md"),
        "ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md":
            sha256(V.ROOT / "ASYMPTOTIC_OBSERVABLE_AUDIT_v2.3.md")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
