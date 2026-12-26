# PTUM v2.4 — Hadamard parametrix certification

This is §2 and §3 of the v2.4 package: the Hadamard condition is decided on the **two-point
function** and on the **short-distance structure of the parametrix**, not on the convergence of
one energy integral.

Generated 2026-12-25T23:44:48Z at commit `11c7e818f0201d441d287f29990ed64a51f6a909`.

## 1. The two-point function

```
W(x,x') = <0| chi(x) chi(x') |0> = int d^3k/(2 pi)^3 chi_k(t) chi_k^*(t') e^{i k.(x-x')}
chi'' + 3 H chi' + omega_k^2 chi = 0,   omega_k^2 = k^2/a^2 + m^2 + 2 g phi(t)^2
x = a^{3/2} chi:   x'' + Omega^2 x = 0,  Omega^2 = omega^2 + Q,  Q = -(3/2) Hdot - (9/4) H^2
Wronskian: x_k x_k'^* - x_k^* x_k' = i   (chi chi'^* - chi^* chi' = i a^{-3})
```

Assumptions, all of them used and none of them hidden: spatially flat FRW with the recorded
PTUM trajectory; a free Gaussian scalar, so the two-point function determines the state;
homogeneity and isotropy, so the mode functions depend on `k = |k|`; no metric perturbations;
no UV backreaction beyond what the coupled run already contains.

## 2. The parametrix and the equivalent mode-function criterion

```
G_H(x,x') = (1/4 pi^2) [ Delta^{1/2}/(sigma + i0) + v(x,x') ln(sigma + i0) + w(x,x') ]
```

`sigma` is the Synge function and `Delta` the van Vleck determinant, both fixed by the metric.
`v` is fixed order by order by the wave equation; in four dimensions its coefficient is the
**fourth adiabatic order**. `w` is fixed only up to a smooth homogeneous solution — that freedom
*is* the state.

For a homogeneous state the coincident limit is `int k^2 dk/(2 pi^2) |chi_k|^2`, so the parametrix
is reproduced **if and only if** the amplitude has the full adiabatic expansion
`|chi_k|^2 = 1/(2 a^3 W_full)` to all orders, i.e. the amplitude deficit
`D(k) = |chi_k|/|chi_k^param| - 1` falls faster than any power of `k`.

Two conditions are kept apart throughout: matching through **order 4** makes the renormalised
stress tensor finite (the standard point-splitting condition); matching to **all orders** makes
the state Hadamard. The first is weaker and is never reported as the second.

## 3. The theorem (mathematical, not numerical)

> No state prepared by truncating the adiabatic expansion at finite order `n` is Hadamard.
> Its deficit is `D(k) = c_n k^{-(n+2)} (1 + O(k^{-2}))` with `c_n != 0`, so its two-point
> function differs from the parametrix by a distribution whose spectral tail decays only
> algebraically. Such a difference is finitely differentiable but not smooth at coincidence,
> while Hadamard requires it to be `C^infinity`.

The step that makes this a theorem rather than a measurement is the adiabatic counting: one power
of `eps ~ H/k` per order, so the first omitted term scales as `eps^{n+2}`. The exponent is then
*verified* numerically, which is a different epistemic act and is labelled as such.

## 4. Verification of the exponent at 30 digits

Model: `a(s) = e^s`, `Omega^2 = K^2 e^{-2s} + m^2`, `m = 0.1`, `H = 1`, at `s = 0`, with exact
derivatives, so the recursion can be pushed to adiabatic order 24.

| order n | fitted exponent | predicted |
| --- | --- | --- |
| 0 | -1.963 | -2 |
| 2 | -3.821 | -4 |
| 4 | -5.888 | -6 |
| 6 | -7.785 | -8 |
| 8 | -9.810 | -10 |

The producer's amplitude (`W = omega`, no `Q`) gives a deficit exponent of **-1.902** against the predicted `-2`:

```
K=2: -9.215e-02  K=4: -2.886e-02  K=8: -7.656e-03  K=16: -1.943e-03  K=32: -4.877e-04
```

Two further properties of the same series, both measured rather than assumed:

| K | minimum successive difference | at order | turnaround seen |
| --- | --- | --- | --- |
| 2 | 1.512e-03 | 2 | yes |
| 4 | 1.626e-05 | 6 | yes |
| 8 | 3.467e-09 | 14 | yes |
| 16 | 1.428e-13 | 20 | beyond order 20 |
| 32 | 1.274e-19 | 20 | beyond order 20 |

The differences fall and then rise: the series is **asymptotic, not convergent**. The optimal
truncation error falls exponentially in `K/H` (log slope -1.198),
while every fixed order improves only as a power. That is the precise sense in which
"a finite-order adiabatic state is not exact and cannot be made exact by adding orders".

## 5. The states

| state | class | deficit exponent (model) | order-4 adequate | note |
| --- | --- | --- | --- | --- |
| `producer` | **HADAMARD_FAILED** | -1.9 | no |  |
| `adiabatic_0` | **HADAMARD_FAILED** | -1.96 | no |  |
| `adiabatic_2` | **HADAMARD_NOT_CONFIRMED** | -3.82 | no | finite but not admissible |
| `adiabatic_4` | **HADAMARD_NOT_CONFIRMED** | -5.89 | yes |  |
| `adiabatic_6` | **HADAMARD_NOT_CONFIRMED** | -7.79 | yes |  |
| `adiabatic_8` | **HADAMARD_NOT_CONFIRMED** | -9.81 | yes |  |
| `squeezed_order_8` | **HADAMARD_NOT_CONFIRMED** | -9.81 | yes | same class as its parent |

The exponent column is the analytic-model value of §4, which is the one the verdict rests on.
The round-off-limited fits on the physical background are in the JSON as
`deficit_exponent_background_fit`; they are flatter for the order-6 and order-8 constructions
because those are order-4-plus (F24-D2).

Wronskian normalisation (`max |W_k + i|` over every `k`):

```
  producer             4.44e-16
  adiabatic_0          4.44e-16
  adiabatic_2          3.33e-16
  adiabatic_4          4.44e-16
  adiabatic_6          4.44e-16
  adiabatic_8          4.44e-16
  squeezed_order_8     6.66e-16
```

Positive-frequency orientation (`Im(chi_dot/chi) < 0` for every `k`): all states, all k. Bogoliubov maps between the states are unitarity-saturated to 1.4e-15.

The squeezed control matters: it carries a large tail (`|beta|^2` up to 8.66e-04) and still belongs to its
parent's class, so a large tail by itself is not evidence against a state.

## 6. Verdict

| object | verdict |
| --- | --- |
| prepared state | **HADAMARD_FAILED** |
| every finite-order state | **HADAMARD_NOT_CONFIRMED** |
| `HADAMARD_CONFIRMED` | not claimed for anything |

**Nothing is certified Hadamard.** The prepared state fails, and the finite-order states are
not Hadamard for a structural reason that no amount of extra adiabatic order can repair — only
an infinite-order (optimally truncated) construction could, and that is not claimed here.

The weaker statement that *is* available: the order-4 and higher constructions satisfy the
standard point-splitting condition for a finite renormalised stress tensor. It is recorded in
its own field (`renormalisation_sufficient`) and is not a Hadamard certificate.

## 7. Labels used in this document

| claim | label |
| --- | --- |
| no finite-order state is Hadamard | mathematical proof (§3) |
| the exponents are `-(n+2)` | analytic asymptotic argument + 30-digit verification (§4) |
| order 4 is the threshold for `<T>` | standard result, used as a literature input, not derived here |
| the prepared state fails in practice | numerical support (§4, and the energy ladder of §4 of the report) |

