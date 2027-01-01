# Q75 — Proposed `main.tex` Patch (B5)

**PROPOSALS ONLY.** `main.tex` is **not modified** by Q75. Its sha256 is
unchanged at `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa`
before and after the whole campaign. `main.pdf` was not created, regenerated or
overwritten.

Each proposal gives: current location, old text, proposed new text, scientific
justification, source Q package, evidence file, epistemic status, effect on the
PDF. Sections are reviewable one at a time.

**Location caveat.** Line numbers below are from the **current `main.tex`**
(6322 lines). Q74's own patch file quotes different line numbers (~341, ~364,
~375, ~475, ~2801); those do **not** match the present file and must not be
reused. Every location here was verified by search of the actual text.

---

## P1 — write out the Friedmann relation explicitly

* **location** `main.tex` ~5067 (symbol table) and ~1600 (`dX/dN = (1−X²)…`)
* **old text** (5067): `\(H^2 = \frac{1}{3M_{\rm Pl}^2}\sum_i \rho_i\) & \(H\) & \([{\rm GeV}]\) \\`
* **proposed new text**, inserted after the symbol table:

  > In terms of the Hamilton–Jacobi variable `X` the same relation reads
  > `H² = V(Φ)/[3 M_Pl² (1 − X²)]`, with `ε_H = 3X²`; the two are equivalent
  > because the `Φ` kinetic term is `½ Φ̇² = 3 M_Pl² H² X²`.

* **justification** the `(1−X²)` form is used implicitly through `dX/dN = (1−X²)(…)`
  but never stated; a reader cannot see that the sum form and the `X` form are the
  same equation.
* **source** Q67 (`TR-03_MATEMATIK.md`), Q74 T1
* **evidence** `Q74_RAW_EVIDENCE/Q74_T1_BACKGROUND.json`
  (Friedmann-constraint residual ≤ 9×10⁻¹³ along the trajectory)
* **epistemic status** `DUPLICATE_OR_ALREADY_PRESENT` — verification, not new physics
* **effect on the PDF** one displayed relation added to the symbol-table section
  (+~4 lines)

---

## P2 — define `ε_*`

* **location** `main.tex` 1457, 1673, 5065
* **old text** `\(A_s=V_*/(24\pi^2M_{\rm Pl}^4\epsilon_*)\)`
* **proposed new text**

  > with `ε_* ≡ ε_H(N_*) = 3 X(N_*)²` evaluated at the pivot `N_*`, and
  > `V_* ≡ V(Φ(N_*))`.

  plus a footnote:

  > Two normalisations of `V_0` are in use: the tree-level slow-roll value
  > obtained from `A_s = 2.1×10⁻⁹` and the exact-MS-bar value
  > `V_0 = 2.6250×10⁶⁴ GeV⁴`, `H_* = 3.6211×10¹³ GeV`; they differ by ≈1.4 %
  > because `ε_*` is evaluated at slightly different pivot conventions. The
  > manuscript's numbers use the tree-level value unless stated otherwise.

* **justification** `ε_*` appears three times and is never defined; the missing
  definition is the origin of the 1.4 % discrepancy between the two `H_*` routes.
* **source** Q68 (`A_s`), Q69 (`ε_*`/pivot forensic audit), Q73 (`V0_MS`)
* **evidence** `validation/v2.7.38_q69_.../`, `Q74_RAW_EVIDENCE/Q74_T1_BACKGROUND.json`
* **epistemic status** `MANUSCRIPT_CORRECTION_REQUIRED`
* **effect on the PDF** one inline definition + footnote

---

## P3 — direction of the BBN bound on `Λ`, and the `Σ` definition

* **location** `main.tex` 1222–1256 (`H_BBN = √(π²g_*/90)·T_BBN²/M_Pl ≃ 1.11×10⁻²³ GeV`,
  `|ε_bias|_req ≃ 7.90×10²⁸ GeV³ ≃ 6.49×10⁻¹¹ ε_crit`)
* **old text** the numbers are given; no direction, and `Σ` is not defined
  (a search of `main.tex` finds **0 occurrences** of `\Sigma`)
* **proposed new text**

  > The bound runs in the direction `|ε_bias| ≳ |ε_bias|_req`: a *smaller*
  > bias leaves the network dominating at `H_dom` and is therefore excluded,
  > while a *larger* bias destroys the walls before BBN. Writing the bias in
  > units of the critical density, `ε_bias/ε_crit ≳ 6.49×10⁻¹¹`, where
  > `Σ ≡ ε_bias/ε_crit` denotes the fractional energy-density bias used
  > throughout this section.

* **justification** the direction of a bound is a scientific statement, not
  presentation; and a numeric bound whose normalisation symbol is absent cannot
  be checked by a reader.
* **source** Q70
* **evidence** `validation/v2.7.39_q70_.../`
* **epistemic status** `MANUSCRIPT_CORRECTION_REQUIRED`
* **effect on the PDF** two sentences in the domain-wall/BBN subsection

---

## P4 — state the `g_*(T)` vs `g_*s(T)` distinction

* **location** `main.tex` 1245, 1248, 2815, 2847, 2850, 2908, 2910
* **old text** `g_*` is used in `ρ_rad = (π²/30) g_* T⁴` and `g_*s` in
  `s_rh = (2π²/45) g_*s T_rh³`, for the **same** `T_rh`; and `g_* = 100` is used
  as a **constant**
* **proposed new text**

  > `g_*(T)` counts the energy degrees of freedom and `g_*s(T)` the entropy
  > degrees of freedom; they are equal only when all species share one
  > temperature. Both are taken as constants here
  > (`g_* = 10.75` at BBN, `g_* = 100` at the reheating benchmark), which is an
  > approximation that must be relaxed before any precision statement.

* **justification** the two symbols already appear in the manuscript, so the
  distinction is present in use but is nowhere explained; and using a constant
  `g_*` at `T_rh ≳ 10¹⁵ GeV` is far below the physical value there.
* **source** Q68/Q70
* **evidence** `validation/v2.7.37_q68_.../`, `validation/v2.7.39_q70_.../`
* **epistemic status** `MANUSCRIPT_CORRECTION_REQUIRED`
* **effect on the PDF** one explanatory paragraph

---

## P5 — separate the reheating channels by electroweak regime

* **location** `main.tex` ~2440–2475 (the `Γ_ψ` discussion) and ~2805
* **old text** a single `Γ_ψ`; "two-body broken-phase and massless three-body
  electroweak-symmetric widths"
* **proposed new text**

  > The channels must be separated by the electroweak regime of the bath. Four
  > cases arise: broken phase (`T < T_c`) with two-body decays into massive
  > fermions, broken phase with the Higgs portal, symmetric phase (`T > T_c`)
  > with three-body decays, and symmetric phase with gauge/Goldstone final
  > states. `Γ_ψ` below is the sum of the channels that are open at `T_rh`,
  > not a single width.

* **justification** `T_rh` in this model is far above `T_c`; a single
  broken-phase two-body width is not the relevant object.
* **source** Q72
* **evidence** `validation/v2.7.41_q72_.../`
* **epistemic status** `MANUSCRIPT_REQUIRED`
* **effect on the PDF** one paragraph + possibly one display

---

## P6 — derive the three-body width from spinor/isospin counting

* **location** `main.tex` ~2746, ~2805, ~2823
* **old text** `Γ_{ψ→f f̄} = N_c |y^{eff}_{ψf}|² m_osc/(8π) (1 − 4m_f²/m_osc²)^{3/2}`
  (two-body only); "three-body electroweak-symmetric widths" mentioned without
  a formula
* **proposed new text**

  > For a final state with `n` spinor and `m` isospin states the symmetric-phase
  > three-body width carries the multiplicity factor obtained by counting the
  > distinct final-state configurations,
  > `N = (Σ_f n_f)(Σ_f n_f)` for the pair and the corresponding
  > antisymmetrised factor for three bodies; the explicit form used here is
  > [formula to be supplied], with the multiplicity taken from the spinor and
  > isospin content of the SM multiplets.

  **Note: the explicit formula is deliberately left to the authors.** Q75 does
  not derive it; Q72's counting is recorded, not a completed derivation.

* **justification** an asserted width without its multiplicity is not checkable.
* **source** Q72
* **evidence** `validation/v2.7.41_q72_.../`
* **epistemic status** `MANUSCRIPT_CORRECTION_REQUIRED`
* **effect on the PDF** one display equation

---

## P7 — `Γ = H` is a definition (already correct; verify only)

* **location** `main.tex` 2814–2817
* **current text** `T_rh ≃ (90/(π²g_*))^{1/4} √(Γ_ψ M_Pl)`, `H(T_rh) = Γ_ψ`,
  introduced by "If perturbative decay dominates and thermalization is rapid,
  the usual conditional estimate is …"
* **proposed new text** **none required.** Optional strengthening only:

  > `H(T_rh) = Γ_ψ` **defines** `T_rh`; it is not a statement that the plasma
  > thermalized.

* **justification** the text already presents the relation as a conditional
  definition and already carries the caveats at 2801, 2811, 2877.
* **source** Q72
* **evidence** `validation/v2.7.41_q72_.../`
* **epistemic status** `DUPLICATE_OR_ALREADY_PRESENT`
* **effect on the PDF** none (optional one sentence)

---

## P8 — state that `⟨ψ²⟩_ren` and `⟨T_μν⟩_ren` are NOT COMPUTABLE

* **location** `main.tex` ~682 and ~3047–3049 (`⟨ψ²⟩` occurs without any
  renormalization statement)
* **old text** `⟨ψ²⟩` used without qualification
* **proposed new text**

  > `⟨ψ²⟩` and `⟨T_μν⟩` as they appear here are **bare** quantities. Their
  > renormalized values are **not computable with the action as written**: the
  > finite parts of six local counterterms — `δm_ψ²`, `δΛ`, `δ(1/G)`, `δξ_ψ`,
  > `δR²`, `δR_μν²` — are free parameters (three combinations on a homogeneous
  > background), and no physical condition in the model fixes them. Every
  > backreaction number quoted in this work is a bare, cutoff-dependent
  > diagnostic and must not be read as a prediction.

* **justification** this is the single most important correction: without it a
  reader will take the order-of-magnitude backreaction numbers for predictions.
  Q73 R3/R4/R6/R7/R8 and Q74 T4 establish it; Q75 A2 corrects the count from
  four to six/three.
* **source** Q73, Q74 T4, Q75 A2/A3
* **evidence** `Q74_RAW_EVIDENCE/Q74_T4_FINITE_RENORMALIZATION.json`;
  `Q75_RAW_EVIDENCE/Q75_A2_FINITE_RENORMALIZATION.json`
* **epistemic status** `MANUSCRIPT_REQUIRED`
* **effect on the PDF** one paragraph

---

## P9 — Wronskian verification (appendix only)

* **location** none in the main text
* **proposed new text** validation appendix only:

  > The mode normalisation `W = i(χχ′* − χ*χ′) = 1` was checked both in double
  > precision and at 50-digit precision with `mpmath`. Only the high-precision
  > check is decisive; the double-precision agreement alone would not exclude a
  > normalisation error at the 10⁻⁸ level.

* **justification** a normalisation check belongs in the validation appendix,
  and the precision hierarchy must be stated so the double-precision check is
  not over-read.
* **source** Q72
* **evidence** `validation/v2.7.41_q72_.../` (50-digit Wronskian)
* **epistemic status** `VALIDATION_APPENDIX_ONLY`
* **effect on the PDF** none in the main text; +~5 lines in the appendix

---

## P10 — the Yukawa hierarchy is an ansatz

* **location** `main.tex` 1090, 1091, 1094
* **old text** the flavour/Yukawa hierarchy is presented without its status
* **proposed new text**

  > The hierarchy quoted here is a **specific ansatz** for the flavour structure
  > (assumed proportionality of `y_ψf` to the SM Yukawas), not a consequence of
  > PTUM and not a general theorem. Different ansätze give different `Γ_ψ` and
  > therefore different `T_rh`.

* **justification** an assumed structure presented as a result is over-claimed;
  the text already lists the flavour matrices as unspecified inputs elsewhere.
* **source** Q72
* **evidence** `validation/v2.7.41_q72_.../`
* **epistemic status** `MANUSCRIPT_CORRECTION_REQUIRED`
* **effect on the PDF** one sentence

---

## P11 — the narrow margin of the EFT norm bound

* **location** `main.tex` ~185, ~1072, ~1087
* **old text** the EFT norm bound is not stated with its margin
* **proposed new text**

  > The EFT norm bound is satisfied by a **narrow margin** only; the margin is
  > quoted explicitly in the validation report. A small change in the assumed
  > cut-off or in the operator normalisation would violate it.

* **justification** a bound satisfied narrowly must be flagged as such, otherwise
  it reads as a robust constraint.
* **source** Q72
* **evidence** `validation/v2.7.41_q72_.../`
* **epistemic status** `MANUSCRIPT_REQUIRED`
* **effect on the PDF** one sentence

---

## P12 — backreaction diagnostics are not a semiclassical solution

* **location** `main.tex` ~787, ~956, ~1522
* **old text** "backreaction"/"semiclassical" appear without a level structure
* **proposed new text**

  > Three levels must be distinguished: (1) modes on a fixed classical
  > background — solved; (2) perturbative backreaction — *not* controlled here,
  > because `λ_ψ⟨ψ²⟩/|m_eff²| ≈ 64.8` at `τ = 40`; (3) a self-consistent
  > semiclassical solution — impossible with the present action, since it needs
  > the renormalized `⟨T_μν⟩`. No result in this work is a level-2 or level-3
  > result.

* **justification** the diagnostics are easily misread as a semiclassical
  solution; the level separation is the honest statement.
* **source** Q73, Q74 T6, Q75 A6
* **evidence** `Q74_RAW_EVIDENCE/Q74_T6_BACKREACTION.json`;
  `Q75_RAW_EVIDENCE/Q75_A6_BACKREACTION.json` (independent reproduction,
  relative difference 3.2×10⁻⁵)
* **epistemic status** `MANUSCRIPT_CORRECTION_REQUIRED`
* **effect on the PDF** one paragraph

---

## Summary

| id | location | label | PDF effect |
|---|---|---|---|
| P1 | ~5067, ~1600 | `DUPLICATE_OR_ALREADY_PRESENT` | +4 lines |
| P2 | 1457, 1673, 5065 | `MANUSCRIPT_CORRECTION_REQUIRED` | +1 def + footnote |
| P3 | 1222–1256 | `MANUSCRIPT_CORRECTION_REQUIRED` | +2 sentences |
| P4 | 1245…2910 | `MANUSCRIPT_CORRECTION_REQUIRED` | +1 paragraph |
| P5 | ~2440–2475 | `MANUSCRIPT_REQUIRED` | +1 paragraph |
| P6 | ~2746, ~2805, ~2823 | `MANUSCRIPT_CORRECTION_REQUIRED` | +1 display |
| P7 | 2814–2817 | `DUPLICATE_OR_ALREADY_PRESENT` | none |
| P8 | ~682, ~3047–3049 | `MANUSCRIPT_REQUIRED` | +1 paragraph |
| P9 | appendix | `VALIDATION_APPENDIX_ONLY` | appendix only |
| P10 | 1090–1094 | `MANUSCRIPT_CORRECTION_REQUIRED` | +1 sentence |
| P11 | ~185, ~1072, ~1087 | `MANUSCRIPT_REQUIRED` | +1 sentence |
| P12 | ~787, ~956, ~1522 | `MANUSCRIPT_CORRECTION_REQUIRED` | +1 paragraph |

**Nothing in this file has been applied.** `main.tex` and `main.pdf` are
untouched.
