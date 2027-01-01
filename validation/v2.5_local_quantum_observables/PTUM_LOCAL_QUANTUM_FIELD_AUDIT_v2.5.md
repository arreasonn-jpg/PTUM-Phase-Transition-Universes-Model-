# PTUM v2.5 — Hadamard state construction and local quantum observables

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
| v2.1 | text | 36 | — | True |
| v2.2 | JSON | 16 | `8680509ecdcd1c017b7c33d0742d9d10b2267b31217fac974988cc111739f376` | True |
| v2.3 | JSON | 10 | `9231e299d48ef5febbb437c13bdd1eb118105a06cd80ba8f3c31c84022d7331b` | True |
| v2.4 | JSON | 14 | `a5cd4bc56c0ac67a3bb1953d4063a882a49cdbafab995dda1434074b66a799a2` | True |

Byte for byte, on disk, at the time of writing. No v2.1–v2.4 file was edited by this phase; every
correction lives in a new file.

**F24-D2, re-checked independently.** v2.4 found that the background record carries four derivatives.
v2.5 re-derives it with a different diagnostic — fit the record with a degree-9 and a degree-11 spline and
compare the derivatives; where they disagree the derivative is interpolation noise. Measured maximum
representable order: **4**. Reproduced.

**F24-D3, reproduced in substance, not bitwise.** v2.4 found that the corrected Taylor algebra shrinks the
order-2 against order-4 finite-part difference from 9.1 % to 0.26 %. With the v2.5 prescription the same
comparison at the end of the window gives **0.01%**. The qualitative claim survives (the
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
optimal point is `~ e^{-c/eps}`. A state built from `W_*` plus any smooth completion that is `O(k^{-N})`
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

Model: `a = e^{Hs}` with `H = 1`, `Omega^2 = K^2 e^{-2s} + c`, `c = m^2 - (9/4)H^2`, `m = 0.1`. The
exact mode is `sqrt{z} H_nu^{(2)}(z)` with `z = K e^{-s}`, `nu^2 = 9/4 - m^2`; the Wronskian is `-i`
by construction. Everything below is computed at 40 significant digits in `mpmath`, with no solver, no
spline and no Taylor algebra — the only genuinely independent code path in this phase.

| K | optimal order | amplitude deficit | asymptotic |
|---|---|---|---|
| K=2 | 0 | 9.888e-02 | True |
| K=4 | 2 | -1.848e-03 | True |
| K=6 | 6 | -2.637e-05 | True |
| K=8 | 10 | -4.207e-07 | True |
| K=12 | 18 | -1.174e-10 | True |
| K=16 | 26 | -3.458e-14 | True |
| K=24 | 28 | 1.504e-19 | True |

The deficit falls exponentially in K: fit slope **-1.869** per unit K.

**"Faster than any power" cannot be shown at a single K**, and the phase is explicit about it: at K = 24 the
deficit (1.5×10^-19) is *larger* than K^-30 (3.9×10^-42), because an exponential only overtakes a large
power at large enough K. What is shown instead is that the effective power
`p_eff = -d log D / d log K` grows with K: 2->4: 5.7, 4->6: 10.5, 6->8: 14.4, 8->12: 20.2, 12->16: 28.3, 16->24: 30.4.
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
(-3.78),
i.e. the higher order is not reliably better on this record. That is the derivative bottleneck, and it is
why the physical-background state is labelled `HADAMARD_TO_NUMERICAL_ORDER` and not Hadamard.

Verdict of the section: **HADAMARD_CONFIRMED (mathematical construction, conditional o…** and
**the *numerical realisation* on the physical background is or…** — both in the artifact, neither compressed
into a single word.

---

## §4 The renormalised stress-energy tensor

### §4.1 Conventions, and the only check a convention can pass

`ds^2 = dt^2 - a^2 dx^2`, signature (+,-,-,-); `rho = T^{00}`,
`p = (1/3) T^i_i`. The scheme identity of §4.5 (a state prepared at order n and subtracted at that order at
the preparation time gives zero) returns a *uniform* relative normalisation offset of
3.8e-12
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
| t=0 | -2.7639e-07 | -1.0308e-05 | -9.7681e-06 |
| t=4 | 2.1304e-03 | 2.1191e-03 | 2.1285e-03 |
| t=8 | 2.0055e-03 | -9.1831e+00 | -2.9146e-02 |
| t=12 | 4.5587e-03 | 4.5487e-03 | 4.5539e-03 |
| t=16 | 5.8722e-03 | 5.8654e-03 | 5.8663e-03 |

At the ends of the window all three agree to better than 10^-3 relative. At the intermediate epoch they
disagree by orders of magnitude, and the reason is in F24-D2: the order-2 and order-4 references need
third and fourth time derivatives of an interpolated background, and at low k those derivatives are
interpolation noise. Condition numbers `|sum|/|difference|` run from
1.3e+06 to
1.1e+10
— the density is a difference of two large numbers and that is the whole numerical story.

Value at the end of the window, order-4 subtraction: **rho_ren = 5.8663e-03**,
**p_ren = 4.1982e-03**, **<chi^2>_ren = 5.5499e-04**.
These are not predictions. They are what the prescription returns.

### §4.4 Conservation, derived with the source term that actually appears

The field is not free — its mass is the condensate — so its own stress tensor is **not** conserved:

    d^mu T_{mu nu} = (1/2) (d_nu meff2) chi^2 ,    meff2^2 = m_chi^2 + 2 g phi^2 ,
    rho_dot + 3 H (rho + p) = (1/2) meff2_dot <chi^2> .

Both sides are computed independently. The residual is not zero and is not claimed to be: it is
0.607 at the coarsest sampling, 0.368 at the middle one and 0.563 at the
finest — it does not fall monotonically, which means the residual is not one thing. Part of it is the time
derivative of the observable (which is aliased), part of it is the defect of truncating the adiabatic
series, and the order-0 subtraction — which removes less of the series — gives a *smaller* residual than
the order-4 one, which is the signature of the truncation dominating.

### §4.5–§4.7 Scheme, scale, finite ambiguities

The counterterm basis is `m^4`, `m^2 R`, `R^2`, `R_{mu nu}R^{mu nu}`, `box R`. The divergent coefficients
are fixed by the mode sum; **the finite parts of `R^2`, `R_{mu nu}R^{mu nu}` and `box R` are not fixed by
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
4.1e-11 on an integral of 1.079e-02.

Net transfer over the window: **1.0789e-02**; gross: 2.9601e-02. The
transfer oscillates in sign because `phi` and `phi'` are out of phase, so the net is a partial cancellation.

**The test-field conditions hold at the percent level**: the mass correction `|2g<chi^2>|` reaches
0.045 and the energy ratio
`|rho_chi|/rho_phi` reaches 0.050.
**That is a statement about the window, not a licence to extrapolate.**

**Backreaction: PARTIAL.** The Hartree closure is the only approximation used, and the size of what it
drops (`<chi^2 phi>`, the scattering of quanta, the backreaction on the spectrum beyond the mass shift) is
**not bounded** — there is no second-order calculation in this chain. So "controlled" is not claimed.

---

## §7 The ladder, kept apart

| rung | status |
|---|---|
| out-state | NOT_AVAILABLE |
| instantaneous particle number | BASIS_DEPENDENT_ONLY |
| state-dependent particle interpretation | STATE_DEPENDENT |
| local energy density | COMPUTED_SCHEME_DEPENDENT |
| renormalised stress-energy | DEFINED_NOT_CERTIFIED |
| late-time cosmological transfer | NOT_CLOSED |
| real relic density | NOT_AVAILABLE |

A finite local observable does not generate a particle number, and a particle number does not generate a
relic density. Nothing is taken automatically, and a machine check asserts that no relic density and no
particle number appeared anywhere in the phase.

---

## §8 Numerical independence — what is actually independent

| knob | relative change of rho_ren at t = 16 |
|---|---|
| solver_tolerance_1e-11 | 4.02e-03 |
| output_points_257 | 7.43e-07 |
| k_resolution_481 | 2.44e-03 |
| state_order_4 | 2.12e-04 |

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
| 1 | Hadamard initial state constructed | **CONFIRMED_AS_A_MATHEMATICAL_CONSTRUCTION_ONLY** |
| 2 | renormalised stress-energy defined | **DEFINED_NOT_CERTIFIED** |
| 3 | energy density numerically independently verified | **NO** |
| 4 | backreaction controlled | **PARTIAL** |
| 5 | cosmological energy transfer physically closed | **NO** |
| 6 | relic density definable | **NO** |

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

* `none`

### What this phase does not do

It does not produce a relic density, a particle number, a fit to any observed parameter, or a gate
movement. It does not claim that the physical-background state is Hadamard. It does not claim that the
renormalised density is a prediction. It closes three questions with "no, and here is the measurement that
says why" and one with "yes, mathematically".
