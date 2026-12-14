# PTUM Physical Foundation Decisions — 2026-12-10

**Status of this document: decisions, not evidence.**

These three decisions fix the *research direction* for Gates 5, 6 and 7. They do not
change a single gate verdict, because a decision states what must be computed, not what
has been computed. `PTUM_10_OF_10_ACCEPTANCE.md` remains the authority on verdicts; this
file is the authority on intent.

The ordering is deliberate and non-negotiable in practice:

> **Gate 5 → Gate 6 → Gate 7.** First what the field *is* and how it is *created*, then what it
> *becomes*, and only then what an observer *measures*. Until the quantum initial state and the
> domain-wall fate of ψ are settled, the energy transfer of Gate 6 and the fluid properties of
> Gate 7 have nothing reliable to attach to.

---

## D1 — Gate 5: real ψ, quantum vacuum, classical-statistical 3D dynamics

**D1.1 ψ stays a real scalar.** It is a real scalar in the PTUM Lagrangian. Below the
threshold `m_eff²(Φ) = c_ψΦ² − m_ψ² < 0` the potential has two degenerate minima
`ψ_min = ±μ_eff/√λ_ψ`, which is precisely what generates the Z₂ symmetry and the domain-wall
risk. Complexifying ψ to escape that risk would change the number of degrees of freedom, the
symmetry structure and the defect topology — a different theory, not a repair. **Rejected:
complexification as a domain-wall workaround.**

**D1.2 The Z₂ breaking must be derived, not assumed.** The dimension-5 fermion–Higgs operator
already present in the manuscript can break the ψ reflection symmetry. Its existence is not
sufficient: what matters is the actual vacuum energy difference and the wall-decay time. The
required condition is

```
ΔV_vac  ≳  σ_wall · max(H_BBN, H_dom),
```

and the bias must be computed from Wilson coefficients and renormalized SM expectation values,
then checked against wall-network formation and decay in 3D, with disappearance confirmed
before BBN.

**D1.3 The existing benchmark is not a PTUM prediction.** The order-of-magnitude bias quoted in
the current manuscript is a *conditional* estimate for the required bias. It must never be
presented as a derived PTUM number. **Rejected: citing the benchmark as a result.**

**D1.4 Initial state from quantum theory, nonlinear evolution classical-statistical.** The
vacuum must be defined correctly at the start; once tachyonic growth drives the relevant modes
to large occupation numbers, the classical-statistical Gaussian ensemble is the appropriate
description. The required steps:

1. Adiabatic quantum vacuum in the stable phase.
2. Verify mode normalization via the Wronskian and check vacuum correlations.
3. Generate 3D initial configurations from the Gaussian ensemble.
4. Track tachyonic growth and the large-occupation-number condition `n_k ≫ 1`.
5. Subtract vacuum contributions, study the UV cutoff and lattice convergence.
6. Where feasible, compare the classical-statistical result against quantum results.

**Not required:** exact preservation of quantum commutators at every nonlinear lattice step.
Demanding that would exceed the validity of the classical-statistical approximation and would
convert an approximation into an impossible test. What *is* required is that the initial state
be derived from quantum theory and that the approximation's domain of validity be demonstrated.

**Current code status.** `ptum_twofield_lattice.py` accepts caller-supplied classical
configurations. It contains no quantum vacuum, no vacuum subtraction and no renormalization.
`ptum_vacuum_ensemble.py` (added with this decision) supplies the ensemble generator and the
correlation checks; wiring it into the nonlinear run is the next step.

**Gate 5 stays NOT MET** until the full chain above is demonstrated.

---

## D2 — Gate 6: Γ_ψ from operators, BBN-bounded scan, T_reh as a result

**D2.1 Γ_ψ must be derived from PTUM operators.** Wilson coefficients and decay channels first;
a parametric scan only while that derivation is outstanding.

**D2.2 Scan range is physically bounded, not arbitrary.**

```
10^-36 ≤ Γ_ψ / H_end ≤ 1
```

The lower bound is `H_BBN/H_end` with `H_BBN` evaluated at the BBN temperature floor.
Check: `g_* = 10.75`, `T = 5 MeV` gives `ρ = g_*π²T⁴/30 = 2.21e-9 GeV⁴` and
`H = √(ρ/3M_PL²) = 1.11e-23 GeV` — matching the quoted `H_BBN`. With `H_end = 4.03e12 GeV`
the ratio is `2.75e-36`. So the scan floor is a *derived* bound tracking `T_reh > 5 MeV`, not a
convenience. The final acceptance threshold must come from the continuous-reheating solution.

**D2.3 g_*(T) must be temperature dependent.** Constant values are acceptable for the first
benchmark only; physical results use the Standard Model relativistic degrees of freedom with
the appropriate high-temperature and BBN-era references.

**D2.4 T_reh is not a free parameter.**

```
T_reh = T_reh(Γ_ψ, g_*, ρ_initial, w_ψ)
```

It is computed from the decay width and the continuous energy transfer, using the existing
continuous-reheating integrator — not from the instantaneous-decay approximation.

**D2.5 Targets are separated.** Proxy-fluid abundance, thermal history, energy budget and dark
matter abundance are four distinct targets with four distinct criteria. The dark-matter target
additionally requires production and Boltzmann evolution, and the surviving pfd fraction cannot
be computed until the decay channels and branching ratios are fixed.

**Gate 6 stays NOT MET.**

---

## D3 — Gate 7: the proxy fluid is the ψ quartic condensate

**D3.1 The source is ψ, not Φ.** Φ is the fuel field that triggers the waterfall; the proxy fluid
is the ψ sector that forms after it. A scalar field oscillating quickly and coherently in a
quartic-dominated potential `V_ψ ≃ (λ_ψ/4)ψ⁴` has the cycle-averaged equation of state
`⟨w_ψ⟩ ≃ 1/3`.

**D3.2 The observational targets are already fixed by the manuscript's analysis:**

```
w_ψ = 1/3,   c_s,ψ² = 1/3,   σ_ψ = 0
```

These come from the pfd signature in `main.tex` and the phenomenological closure used in the
CLASS analysis. No new numbers are needed. **They are targets to be measured, not assumed
results.**

**D3.3 Three conditions on the measurement.**

- `w` must be computed from cycle-averaged energy and pressure, not asserted.
- `c_s²` must be extracted from field perturbations; it does not follow automatically from
  `w = 1/3`.
- `σ = 0` must be measured from the energy–momentum tensor; the homogeneous coherent-field
  result does not transfer automatically to an inhomogeneous 3D system. Scattering and
  fragmentation can produce non-zero anisotropic stress.

**Validated chain for Gate 7:** tachyonic activation of ψ → 3D nonlinear growth and rescattering
→ quartic-dominated fast-oscillation regime → cycle-averaged ψ stress tensor → `w ≃ 1/3`,
`c_s² ≃ 1/3`, `σ ≃ 0`.

**Gate 7 stays NOT MET** until that chain is measured.

---

## Evidence ledger: what would overturn each decision

| decision | falsified if |
|---|---|
| D1.1 real ψ | the derived bias cannot satisfy `ΔV_vac ≳ σ_wall max(H_BBN, H_dom)` for any admissible Wilson coefficients |
| D1.2 derived bias | 3D wall network survives past BBN even with the computed bias |
| D1.4 classical-statistical | the ensemble's validity condition `n_k ≫ 1` fails in the modes that dominate the dynamics |
| D2.1–D2.2 | the operator-derived Γ_ψ lands outside the BBN-bounded scan range |
| D2.4 | the continuous-reheating solution gives `T_reh < 5 MeV` for all Γ_ψ in the range |
| D3.1 | the ψ sector fails to reach the quartic-dominated oscillatory regime |
| D3.2 | the measured `w`, `c_s²` or `σ` differ materially from `1/3, 1/3, 0` |

A falsified decision is a scientific result, not a failure of this document. What is not
permitted is quietly amending a decision to preserve a gate.
