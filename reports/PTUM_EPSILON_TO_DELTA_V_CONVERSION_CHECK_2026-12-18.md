# ε_ψ → ΔV conversion check across all call paths — 2026-12-18

**Requested by:** the 18 Dec 2026 re-review (prerequisite before writing the new 3D network experiment).
**Question:** is the conversion between the declared tilt `ε_ψ` [GeV³] and the vacuum splitting `ΔV` [GeV⁴] the same in every call path, and which quantity is the reported `7.856e28`?
**Result:** **uniform — no path found that disagrees.** Machine-checked by `tests/test_ptum_gate5_consistency_audit.py::test_epsilon_to_delta_v_conversion_is_uniform_across_call_paths` (9 sub-checks) and `::test_7856e28_is_the_required_tilt_not_the_vacuum_split`.

## The conversion, stated once

Small-bias (quartic double well, `|ε| ≪ λ v³`):

```
ΔV = 2 ε_ψ v          [GeV⁴]   forward
ε_ψ = ΔV / (2 v)      [GeV³]   inverse
```

Exact evaluation (tilted cubic stationary points, `ptum_defects._tilted_minima`,
`ptum_explicit_breaking.tilted_minima`) reduces to `2 ε v` at the declared bias
(physical correction `O((ε/λv³)²)` and far smaller than the numerical noise).
Caveat recorded by the test: `ptum_explicit_breaking.tilted_minima` obtains the
splitting by directly subtracting two `O(λv⁴) ~ 1e53 GeV⁴` well depths, so its
value carries ~`5e-6` relative catastrophic-cancellation noise at
`v ~ 3.16e13 GeV` (ratio field `splitting_over_two_epsilon_vev = 1.0000051`);
`ptum_defects` uses a cancellation-free Hellmann–Feynman closed form for the
same quantity. Both agree with `2 ε v` to `1e-4`, which is the tolerance the
test pins.

**The two bound quantities are different objects:**

| symbol | value at measured-16³ reference | units | meaning |
|---|---|---|---|
| `ΔV_min` | `4.963e42` | GeV⁴ | vacuum splitting the network needs (`σ·max(H_BBN, H_dom)`) |
| `ε_ψ,min = J_min` | `7.856e28` | GeV³ | the **required tilt** derived from it via `ΔV_min/(2v)` |
| declared `ε_ψ` | `4.4e28` | GeV³ | the declared phenomenological tilt (→ `ΔV = 2.78e42` GeV⁴) |
| `ε_ψ/μ³` (declared) | `1.57e-8` | μ³ | lattice input unit (`bias_over_mu3`, `μ = 1.4107e12` GeV) |
| `ε_ψ,min/μ³` | `2.8e-8` | μ³ | same, for the domination-bound tilt |

`7.856e28` is **never** a `ΔV`: every document quotes it with `GeV³` / `J_min` / `required tilt`, and the identity `7.856e28 × 2v = 4.963e42` is asserted in the test.

## Path-by-path audit

| # | call path | forward `ε → ΔV` | inverse `ΔV → ε` | status |
|---|---|---|---|---|
| 1 | `ptum_domain_wall_bias.quartic_wall_bias_audit` | `ΔV = 2 J v` | `source_min = ΔV_min/(2v)` | ✅ |
| 2 | `ptum_explicit_breaking.bbn_condition` | `splitting = 2 ε v` | `min_tilt = σ H_BBN/(2v)` (BBN-only bound) | ✅ |
| 3 | `ptum_explicit_breaking.tilted_minima` | exact cubic depths, ≈ `2 ε v` | ratio field `splitting_over_two_epsilon_vev` | ✅ |
| 4 | `ptum_bias_scan.required_tilt` | — | `split/(2v)` | ✅ round-trips |
| 5 | `ptum_bias_rge.radiative_drift_audit` | `H_ann = 3ε/(√2 √λ v²)` ≡ `2εv/σ` | — | ✅ algebra identical |
| 6 | `ptum_defects.domain_wall_bias_diagnostics` | exact `vacuum_bias` (small-bias gated) | `required_delta_v/(2v)` | ✅ matches path 1 to 1e-12 |
| 7 | `ptum_wall_network.bbn_bias_requirement` | via path 1 (`linear_bias=0` on the bound side) | `minimum_linear_source = ΔV_min/(2v)` | ✅ matches path 1 |
| 8 | `ptum_bias_scan.invert_requirement` | — | `required_tilt(split, v)` | ✅ |
| 9 | `ptum_gate5_consistency_audit._row` | `ΔV = 2 ε v` | `required_tilt = ΔV_min/(2v)` | ✅ cross-checks 1, 2, 7 |
| 10 | `ptum_gate5_continuum_bias.run_1d_kink_bias_audit` | dimensionless: `eps_dim = √λ·(ε/μ³)`, `ΔV_dim = 2 eps_dim` in units `μ⁴/λ` ↔ `2εv` with `v = μ/√λ` | thin-wall ratio test at `1.57e-8 μ³` | ✅ (algebra verified; ratio ≈ 1.00166 covered by its own test) |
| 11 | `ptum_twofield_lattice.run_twofield_lattice_waterfall` | input `bias_over_mu3` → `ε = b·μ³` → force `ε/(μ² ψ_scale)` ≡ `V_bias = -ε_ψ ψ` in energy units `ρ_scale = μ² ψ_scale²` | — | ✅ (source-verified: `bias_constant *= mu_cubed`, `bias_normalization = mu²·psi_scale`; the μ³-bridge identities `1.57e-8 μ³ = 4.4e28`, `2.8e-8 μ³ = 7.856e28` are test-pinned) |
| 12 | `ptum_wall_annihilation` / `ptum_network_scale_audit` | carry `ε` in μ³ only; compare like with like (`ε` vs `ε`) | — | ✅ no ΔV conversion involved |

Notes:

- Sign conventions differ by construction (`V_bias = -εψ` in the declared-breaking modules, `+εψ` in the lattice docstring line 72, signed `epsilon_bias` in `ptum_defects`); the sign only selects the favoured well and never enters a magnitude compared across paths.
- Path 2's `minimum_tilt_GeV3` is the **BBN-only** bound (`σ H_BBN/2v ≈ 1.66e3`), while path 1's `minimum_linear_source_magnitude` is the **max(H_BBN, H_dom)** bound (`≈ 7.9e28`): same conversion, different `ΔV`. Like-for-like comparisons are asserted separately in the test.

## Conclusion

The analytic threshold the new 3D experiment will rest on is converted identically in every call path: `ΔV = 2 ε_ψ v` / `ε_ψ = ΔV/(2v)`, one VEV per reference row. No code change was required by this check; it is recorded so the experiment's input bias (`ε` in μ³) and its analytic bound (`ΔV_min`, `ε_ψ,min`) cannot drift apart silently.
