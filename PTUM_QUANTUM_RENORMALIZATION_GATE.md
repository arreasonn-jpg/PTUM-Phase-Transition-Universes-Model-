# PTUM Quantum Waterfall Renormalization Gate

**Status:** BLOCKING REQUIREMENT. This document is a derivation and acceptance plan, not a claim that the quantum waterfall has been renormalized or simulated.

**Reference model:** metric signature `(-+++)`, real (Z_2) waterfall field (psi), and
[
m_{\rm eff}^{2}(\Phi)
=m_\psi^{2}\left(\frac{\alpha\Phi^{2}}{E_{\rm th}^{2}}-1\right),
\qquad
\Phi_c=\frac{E_{\rm th}}{\sqrt{\alpha}}.
]
The mass is positive above the threshold and tachyonic below it. The sign convention and threshold matching are not changed by this renormalization plan.

## 1. Why the present bare-WKB lattice cannot be promoted to a quantum prediction

The exact-head fixed-box audit on commit `150487cf9f92684b2120310948e8a9d050f4f13d` (workflow [45152898999](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45152898999), artifact [14807855439](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45152898999/artifacts/14807855439)) found:

- At fixed (L=8\,\mu^{-1}), the bare (psi)-stress increases monotonically by a factor (16664.2325) over (N=4,6,8,10,12,16,20,24,32,48,64).
- The (N=32\to64) log-log slope against the lattice UV cutoff is (3.8822733), consistent with the leading (Lambda^4) zero-point divergence in three spatial dimensions.
- At fixed (Delta x=\mu^{-1}), the density spread as the box grows from (8) to (64\,\mu^{-1}) is (2.38067\times10^{-13}). This is a finite-volume check at fixed spacing, not a continuum-limit result.
- At (N=64), (ho_{\psi,\rm bare}/\rho_\Phi=7.1072\times10^{-3}), and the bare-total Hubble mismatch is (3.5473\times10^{-3}).
- The artifact explicitly reports zero-point energy retained, no vacuum subtraction, no counterterms and no continuum limit.

Therefore the existing Gaussian initializer is a **bare first-order adiabatic-WKB classical-statistical sample**. Its metadata is accurate. It is not yet a renormalized quantum initial state, and the subsequent nonlinear lattice evolution is cutoff dependent.

## 2. The renormalization problem is interacting and curved-spacetime, not merely a vacuum offset

The fluctuation operator about the homogeneous (psi=0) background has the schematic form
[
\mathcal D_\psi
=-\Box + m_{\rm eff}^{2}(\Phi)+\xi_\psi R
+\text{interaction/self-energy terms}.
]
A one-loop in-in calculation begins from a closed-time-path effective action, schematically
[
\Gamma^{(1)}_\psi
=\frac{i}{2}\operatorname{Tr}_{\rm CTP}\log\mathcal D_\psi.
]
The (Phi)-dependent mass means that the divergent and finite terms feed back into the (Phi) equation as well as the (psi) stress tensor.

A consistent counterterm basis must be derived from the same action and must include, as applicable to the chosen EFT truncation:

1. Waterfall-sector mass and quartic renormalization, (delta m_\psi^2) and (delta\lambda_\psi).
2. The mixed (Phi^2\psi^2) coupling and the induced (Phi)-potential terms. Since (m_{\rm eff}^2(\Phi)) is field dependent, the one-loop determinant generates terms proportional to (m_{\rm eff}^4(\Phi)), which contain constant, (Phi^2), and (Phi^4) pieces.
3. Curvature couplings for both scalar fields, `R\psi^2` and `R\Phi^2`, with renormalized \(\xi_\psi(\mu_R)\) and \(\xi_\Phi(\mu_R)\). The one-loop divergence proportional to \(M_\psi^2(\Phi)R\) contains an \(R\Phi^2\) term because the waterfall mass depends on \(\Phi\). Minimal classical values can be imposed as renormalization conditions at a specified scale; they must not be silently assumed to remain zero under quantum renormalization.
4. Gravitational counterterms for the cosmological constant, the Einstein term, and curvature-squared operators such as (R^2) and (R_{\mu\nu}R^{\mu\nu}).
5. The derivative operators required by the chosen EFT truncation when the background-dependent mass varies in spacetime.

The plateau potential (V_{\rm eff}(\Phi)=V_0[1-e^{-\lambda_\Phi\Phi^2/M_{\rm Pl}^2}]) is not a closed renormalizable polynomial under quantum corrections. PTUM must therefore be treated as an EFT with an explicit cutoff and matching conditions for the retained Wilson coefficients. A renormalization prescription cannot be completed while the cutoff and these finite conditions are unspecified.

## 3. Do not apply a naive fourth-order subtraction to the interacting model

Fourth-order adiabatic subtraction is a standard tool for the stress tensor of a **free** scalar in FLRW. It is not automatically a complete action-level prescription for an interacting (\lambda\psi^4) theory with a field-dependent mass.

Markkanen and Tranberg derive an action-consistent one-loop renormalization procedure for a self-interacting scalar in FRW and explicitly find that, once interactions are included, naive adiabatic subtraction can introduce finite terms that cannot be obtained merely by redefining the constants of the classical action. Their analysis motivates deriving counterterms from the action and fixing finite parts with explicit renormalization conditions rather than subtracting a convenient WKB expression by itself: [arXiv:1303.0180](https://arxiv.org/abs/1303.0180).

Physical-scale adiabatic regularization is a relevant comparison for **free** cosmological scalar modes. It was developed to remove UV divergences while reducing infrared distortions in light-field examples, but it does not by itself solve the interacting PTUM waterfall: [Phys. Rev. D 109, 045015 (2024)](https://doi.org/10.1103/PhysRevD.109.045015).

The static one-loop effective potential is also insufficient across the waterfall. When (m_{\rm eff}^2<0), its logarithm develops an imaginary part, signalling instability of the chosen background rather than supplying a real-time nonlinear evolution. The transition must be treated with a real-time in-in framework.

## 4. Required implementation sequence

### R0. Fix the renormalized EFT definition

- State the EFT cutoff (\Lambda_{\rm EFT}) and the operator truncation.
- Choose a stable reference background for the renormalization conditions. A convenient reference point to evaluate is (\Phi_{\rm ref}=\sqrt{2}\,\Phi_c), where the tree-level waterfall mass equals (m_\psi^2); this is a proposed reference point, not an already adopted parameter choice.
- Fix (m_\psi(\mu_R)), (\lambda_\psi(\mu_R)), the mixed coupling, (\xi_\psi(\mu_R)), the (Phi)-potential coefficients and the gravitational finite parts.
- Derive the counterterms from one common action and verify that the renormalized sector currents still sum to zero.

### R1. Free-field curved-FRW renormalization oracle

Before nonlinear evolution, implement the free test-field limit and compare two independently derived stress-tensor prescriptions where their domains overlap.

Required controls:
- Minkowski stable vacuum with the declared finite renormalization condition.
- A known expanding-FRW free-field benchmark.
- Wronskian preservation and positive-frequency initialization in the stable phase.
- Separate UV-cutoff, volume, time-step and arithmetic-precision convergence.
- Renormalized continuity (\dot\rho_\psi+3H(\rho_\psi+p_\psi)=0) within a measured error budget.
- No subtraction that removes the amplified infrared tachyonic modes.

### R2. Interacting one-loop backreaction

- Derive the (Phi)-dependent self-energy and renormalized (\langle\psi^2\rangle), (\rho_\psi), and (p_\psi) from the same in-in approximation.
- Include the corresponding force in the (Phi) equation and the renormalized stress in the Friedmann constraint.
- Demonstrate conservation of the combined (Phi+psi) system, not just finiteness of one density integral.
- Verify that the renormalized initial Friedmann constraint closes as the cutoff is varied.

### R3. Nonlinear evolution and defect network

Only after R0-R2 pass:
- evolve the nonlinear real-(Z_2) field with the matched lattice counterterms;
- separate highly occupied classical IR modes from UV vacuum modes instead of treating every half-quantum UV mode as a classical degree of freedom;
- demonstrate lattice-spacing, volume, time-step and ensemble convergence;
- measure domain-wall area density and its scaling independently of the analytic (A\)-factor estimate;
- test whether any thermal or explicit bias is present in the action before claiming domain-wall removal.

## 5. Acceptance rule

The quantum waterfall gate remains **NOT MET** until the renormalized stress tensor, renormalized force on (Phi), initial Friedmann constraint, combined conservation law, and cutoff/volume/time-step convergence all pass. A finite plot, a Wronskian check, a first-order WKB sample, or subtraction of the leading (\Lambda^4) term alone is not sufficient.

Until then:
- retain the current classical lattice as a finite-cutoff prototype;
- keep `vacuum_renormalized=false` and `vacuum_subtraction_applied=false` in its metadata;
- do not report quantum-seeded waterfall production, a physical wall-network abundance, reheating yield, or relic abundance from it.

## References

- T. Markkanen and A. Tranberg, “A Simple Method for One-Loop Renormalization in Curved Space-Time,” arXiv:1303.0180 (2013), [https://arxiv.org/abs/1303.0180](https://arxiv.org/abs/1303.0180).
- A. Ferreiro, S. Monin and F. Torrenti, “Physical scale adiabatic regularization in cosmological spacetimes,” *Phys. Rev. D* **109**, 045015 (2024), [https://doi.org/10.1103/PhysRevD.109.045015](https://doi.org/10.1103/PhysRevD.109.045015).


## 2026-11-24 scalar-sector heat-kernel UV coefficient (R0 partial)

The branch now derives the coupled two-real-scalar Hessian of the common
PTUM potential and evaluates its local four-dimensional Gaussian
one-loop heat-kernel coefficient a_2 modulo covariant total derivatives:
\[
a_2^{\rm bulk}=
\frac12\operatorname{tr}\left[
\left(\mathcal H+(\Xi-\tfrac16\mathbf1)R\right)^2
\right]
+\frac{2}{180}(R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2).
\]
Here \(\mathcal H=V_{,IJ}\) includes the off-diagonal \(\Phi\)-\(\psi\)
mixing from the same tree-level potential, and
\(\Xi=\mathrm{diag}(\xi_\Phi,\xi_\psi)\) is explicit input. The code
does not silently set the quantum-renormalized curvature couplings or
their scale; tests use \(\xi_I=0\) only as the declared classical
minimal-coupling control.

ptum_renormalization.py reports the Hessian/curvature and geometric
pieces separately. The regression controls cover the flat constant-
Hessian limit, off-diagonal mixing, a conformal maximally symmetric
limit, explicit curvature-coupling dependence, and a tachyonic Hessian.
The coefficient remains real in the tachyonic region because the UV
heat-kernel coefficient is polynomial in the operator; no unstable
static logarithm or imaginary effective potential is evaluated.

**This is not renormalization.** The implementation does not choose
\(\Lambda_{\rm EFT}\), \(\mu_R\), finite matching conditions, the
dimensional-regularization pole normalization, boundary/initial-state
counterterms, SM/gauge/fermion or graviton loops, a CTP finite part,
a renormalized stress tensor, or the renormalized force on \(\Phi\).
The two-scalar Gaussian coefficient is an R0 algebraic check only.
Gate 5 remains **NOT MET**. The next required step is to fix the EFT
operator truncation and renormalization conditions, then derive and
match the complete counterterm action before implementing the R1
free-field oracle.


### R0.1 exact scalar operator-basis expansion

The two-field matrix coefficient is now expanded into independent local
pieces. With \(U=V_{\rm eff}''\), \(M^2=m_{\rm eff}^2(\Phi)\),
\(c=\alpha m_\psi^2/E_{\rm th}^2\), and
\(\delta\xi_I=\xi_I-1/6\):
\[
\begin{aligned}
a_2^{\rm bulk}
&=\tfrac12U^2+\tfrac12M^4
+\psi^2(cU+3\lambda_\psi M^2+4c^2\Phi^2)
+\tfrac12(c^2+9\lambda_\psi^2)\psi^4\\
&\quad+R(\delta\xi_\Phi U+\delta\xi_\psi M^2)
+R\psi^2(\delta\xi_\Phi c+3\delta\xi_\psi\lambda_\psi)\\
&\quad+\tfrac12R^2(\delta\xi_\Phi^2+\delta\xi_\psi^2)
+\tfrac{2}{180}(R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2).
\end{aligned}
\]
The \(M^4\) term expands into \(1,\Phi^2,\Phi^4\), and
\(R M^2\) into \(R,R\Phi^2\). The independent \(U^2\) and \(RU\)
terms retain the non-polynomial plateau dependence. The new
ptum_scalar_heat_kernel_a2_decomposition helper expands the same
coefficient and checks it against the matrix trace; this is an
algebraic identity check, not an independent loop calculation.

The exact-head workflow 45364524478 on 5f190b87aa7f883ec721fd35e432f76b539c052f
completed successfully: 186 Python tests passed; the two-scale smoke
scan passed 4/4 with zero failed integrations; the 11-grid bare-WKB
UV audit passed and retained renormalized=false; the 46-page PDF built.
Its final LaTeX pass had 79 Underfull hbox warnings, zero Overfull
hboxes, and zero unresolved reference/citation warnings. Long scans
were skipped by design. Gate 5 remains NOT MET.


### R0.2 one-loop RG projection in a polynomial scalar control EFT

A separate two-real-scalar polynomial control model is now used to test
the map from the local pole residue to renormalization-group beta
functions. For
\[
V_{\rm poly}=\rho_{\rm vac}
+\tfrac12m_\Phi^2\Phi^2+\tfrac12m_\psi^2\psi^2
+\tfrac14\lambda_{\Phi,4}\Phi^4
+\tfrac14\lambda_\psi\psi^4
+\tfrac12c\Phi^2\psi^2,
\]
the code returns the one-loop MS-bar beta functions for the vacuum
energy, both masses, both quartics, the mixed coupling, both
non-minimal curvature couplings, the Einstein-curvature coefficient,
and the \(R^2\), Ricci-squared and Euler-density coefficients. The
curvature basis is reduced modulo the four-dimensional Euler density.
The quartic boundedness condition is checked before any coefficient is
returned.

Three regressions were added: reconstruction of the complete
\(a_2/(16\pi^2)\) residue from the beta coefficients at nonzero fields
and nonzero constant curvature; decoupled single-scalar and mixed
coupling limits, including the conformal \(\xi=1/6\) fixed point; and
fail-closed rejection of an unbounded quartic potential and invalid
scalar inputs.

This is an RG consistency oracle for the **polynomial control theory**,
not a beta-function solution for the non-polynomial PTUM plateau.
The plateau retains the functional counterterms
\([V_{\rm eff}''(\Phi)]^2\) and \(R_E V_{\rm eff}''(\Phi)\), so a finite
quartic truncation cannot be silently substituted. The code does not
select \(\Lambda_{\rm EFT}\), \(\mu_R\), renormalized boundary values or
finite matching conditions. It includes no SM/gauge/fermion/graviton
loops, boundary/initial-surface terms or real-time CTP finite part.
R0 remains partial, Gate 5 remains **NOT MET**, and no lattice vacuum
subtraction or physical quantum prediction is claimed.


## 2026-11-25 exact-head verification of the polynomial RG control

Workflow [45590315635](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45590315635) on exact code head 977ab5919d1055bfc3545473687a9a3cea3237d3 completed successfully:
- 203 Python regression cases passed, including the full pole-residue reconstruction, decoupled and mixed beta-function limits, conformal-coupling fixed point, and fail-closed quartic stability checks.
- The two-scale homogeneous smoke scan passed 4/4 with zero failed integrations. Its strict-JSON payload uses \(\Phi_c/M_{\rm Pl}=0.9862280831209068\), records quantum_vacuum_seeded=false, and has maximum chain-rule continuity residual \(3.3603\times10^{-12}\).
- The 11-grid bare-WKB UV audit passed and its JSON was parsed with non-finite constants rejected. The fixed-box bare stress grows by \(16664.2325\), the high-cutoff log slope is \(3.8822733\), and the fixed-spacing volume spread is \(2.38067\times10^{-13}\). Zero-point energy remains; subtraction and counterterms are false; no continuum limit is claimed.
- The 47-page LaTeX PDF built. The polynomial-control display was split after the preceding exact-head run showed an Overfull box. This run has zero Overfull boxes and no unresolved references/citations after the bibliography rerun. 80 Underfull hbox warnings remain.

The exact-head RG-control regressions and the manuscript equations are therefore verified. The polynomial model remains a control theory only. R0 is still incomplete because the plateau functional counterterms, EFT cutoff, renormalized boundary data, finite matching conditions, full loop content and boundary/initial-state terms remain unresolved. Gate 5 remains **NOT MET**.


### R1.1 exact conformal-scalar radiation-FRW benchmark

The branch now includes an exact analytic free-field control for one
massless real scalar with \(\xi=1/6\) on spatially flat radiation FLRW.
The conformal mode \(v_k=a\varphi_k\) is an exact plane wave with
Wronskian \(i\). The heat-kernel trace anomaly is obtained from
\(a_2^{\rm bulk}=(R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2)/180\).
For \(a\propto t^{1/2}\), this gives
\(\langle T^\mu{}_\mu\rangle=H^4/(240\pi^2)\).
Homogeneous conservation and the trace identity, with the independent
state-dependent \(a^{-4}\) component set to zero, give
\(\rho=H^4/(960\pi^2)\) and \(p=H^4/(576\pi^2)\).

Regression tests check the exact mode equation and Wronskian, the
curvature invariants, the trace identity, continuity, the Minkowski
limit and invalid-input rejection. This is an analytic R1 benchmark,
not a general adiabatic-subtraction implementation and not a second
numerical stress-tensor prescription. Massive/minimally coupled modes,
independent point-splitting comparison, numerical UV/volume/time-step
convergence and a renormalized PTUM waterfall remain open. Gate 5
remains **NOT MET**.


## 2026-11-25 exact-head verification of the conformal radiation benchmark

Workflow [45591701409](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45591701409) on exact head 8c903c7575c46ddbf592e83949531f09c86a0fd4 completed successfully:
- 211 Python regression cases passed. The new tests cover exact conformal mode equation/Wronskian, the heat-kernel anomaly, trace and continuity Ward identities, the Minkowski limit and invalid-input rejection.
- The two-scale smoke scan passed 4/4 with zero failed integrations. Its strict-JSON payload uses \(\Phi_c/M_{\rm Pl}=0.9862280831209045\), records quantum_vacuum_seeded=false, and has maximum chain-rule continuity residual \(3.2166\times10^{-12}\).
- The 11-grid bare-WKB UV audit passed. Its strict-JSON payload retains the same cutoff-growth evidence: fixed-box bare-stress factor \(16664.2325\), high-cutoff log slope \(3.8822733\), and fixed-spacing volume spread \(2.38067\times10^{-13}\). Zero-point energy remains; subtraction and counterterms are false; no continuum limit is claimed.
- The 48-page LaTeX PDF built with zero Overfull boxes and no unresolved references/citations after the bibliography rerun. 80 Underfull hbox warnings remain.

The analytic conformal-scalar benchmark is verified as a free-field control only. It is not a general adiabatic subtraction, an independent point-splitting comparison, or a renormalization of the massive interacting PTUM waterfall. R1 remains partial and Gate 5 remains **NOT MET**.


## 2026-11-26 R1.3 fourth-order adiabatic stress-tensor control

The new ptum_adiabatic_stress.py module derives the order-four WKB
frequency and the corresponding Hilbert energy-density and isotropic
pressure counterterms for a real scalar with external time-dependent
mass and curvature coupling on a supplied spatially flat FLRW history.
The implementation uses conformal-time derivative jets through fourth
order, expands the nonlinear WKB equation consistently, and returns
both order-two and order-four field-variance completions. The standard
field-variance UV subtraction is still identified as order two; the
order-four variance is exposed separately for the matched WKB
energy-transfer identity.

The finite-band integrator checks the canonical Wronskian and requires
positive zeroth-order and full mode frequencies on the supplied band.
It returns bare, counterterm and subtracted finite-band rho, pressure
and variance, plus the external-mass source
(1/2) dot(M^2) <psi^2>. For M^2=m_eff^2(Phi), positive-Phi downward
motion has dot(M^2)<0. At the classical/bare level with psi^2>=0
this is negative transfer; a finite renormalized variance can be
sign-indefinite, so its finite source must be evaluated explicitly.

Six regressions cover exact conformal-massless and Minkowski-massive
limits, exact finite-band vacuum subtraction in both controls, independent
finite-difference checks of W2' and W2'', the matched order-four
external-mass Ward identity, and fail-closed Wronskian/frequency/jet
validation.

This closes only a local free-field adiabatic stress-counterterm
derivation/control. The integrals remain finite-band; no IR/UV tails,
finite renormalization conditions, finite CTP part, renormalized Phi
force, self-consistent Friedmann backreaction, SM/gauge/fermion/graviton
loops, or lattice counterterms are included. No physical quantum
waterfall or relic result is claimed. Gate 5 remains NOT MET and Gate
10 remains PARTIAL pending exact-head CI and the outstanding warning
cleanup.


## 2026-11-26 exact-head verification of R1.3

Workflow [45795403829](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45795403829) on code head 91aea66bf2fd8101d850c9ab30d8b190d99da8ea completed successfully:
- 222 Python regression cases passed.
- The two-scale homogeneous CI smoke scan passed 4/4 with zero failed integrations. The strict-JSON rows use the exact endpoint-matched Phi_c/M_Pl=0.9862280831209068, explicitly record quantum_vacuum_seeded=false, and have maximum chain-rule continuity residual 3.3603e-12.
- The 11-grid bare-WKB UV audit passed. Its fixed-spacing volume spread is 2.38067e-13 and its high-cutoff log slope is 3.8822733. The artifact explicitly retains zero-point energy and records vacuum_subtraction_applied=false, counterterms_applied=false and continuum_limit_claimed=false.
- The 48-page manuscript PDF built. The first exact-head pass exposed three overfull equations in the newly added R1.3 subsection; those equations are split in the follow-up layout commit. Underfull boxes remain elsewhere, and the full scan/convergence jobs were skipped by design.

The Python and numerical control jobs are green, but this does not convert the finite-band WKB helper into a complete renormalization prescription. Gate 5 remains NOT MET.

## 2026-11-26 R1.3 exact massive de Sitter mode control

An additional independent analytic control now tests the fourth-order
stress counterterms on a **massive, minimally coupled** scalar in de
Sitter, not only on the conformal-massless and Minkowski-massive limits.
For \(H=1\), \(a(\eta)=-1/\eta\), \(M^2=2\), and \(\xi=0\), the mass
and curvature terms cancel in the canonical mode equation:
\[
\Omega_k^2=k^2+a^2M^2-a''/a=k^2,\qquad
v_k=e^{-ik\eta}/\sqrt{2k}.
\]
At \(\eta=-1\), the exact bare Hilbert mode contributions are
\[
\rho_{k,\mathrm{bare}}=k/2+3/(4k),\qquad
p_{k,\mathrm{bare}}=k/6-1/(4k).
\]
The new regression checks the exact mode Wronskian and compares these
closed-form expressions with the order-four local counterterms at
\(k=20,40,80\). The residuals scale as \(k^{-7}\), consistent with the
first omitted sixth adiabatic order. The manuscript displays the same
analytic control.

This is a stronger R1 free-field UV check, but it does **not** supply
momentum-tail integration, a cutoff-independent finite stress tensor,
independent point-splitting in a general background, finite matching
conditions, a renormalized \(\Phi\) force, or self-consistent
Friedmann/CTP backreaction. It does not change the bare lattice
initializer or its UV divergence. Gate 5 remains **NOT MET**.

## 2026-11-26 exact-head verification of the massive de Sitter R1.3 control

Workflow [45797854235](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/45797854235) on exact head 2a8d02ede094a82578cd82cac3ec07df74ebf6ad passed 223 Python regression cases. The exact massive minimally coupled de Sitter test verifies the plane-wave Wronskian and the k^{-7} remainder of both fourth-order mode-stress counterterms. The two-scale homogeneous smoke scan passed 4/4 with zero failures; its strict JSON uses the exact \(\Phi_c/M_{\rm Pl}=0.9862280831209045\), explicitly records quantum_vacuum_seeded=false, and has maximum chain-rule continuity residual \(3.2166\times10^{-12}\). The 11-grid bare-WKB UV audit passed and still records zero-point energy retained, no vacuum subtraction, no counterterms and no continuum limit. The 49-page PDF built with 81 final-pass Underfull hboxes, zero Overfull hboxes and zero unresolved references/citations. The long full-scan and paired-convergence jobs were skipped by design.

This verifies the new analytic free-field control only. The interacting renormalized stress, renormalized \(\Phi\) force, momentum tails, finite matching conditions, self-consistent Friedmann/CTP backreaction and lattice counterterms remain absent. Gate 5 remains NOT MET.


## 2026-11-27 R1.4 general spatially-flat FLRW conformal-anomaly oracle

The free-field anomaly control now covers a general spatially-flat FLRW
instant, not only the radiation solution. With signature (-+++),
\[
R=6(2H^2+\dot H),\quad
R_{\mu\nu\rho\sigma}^2=12[(\dot H+H^2)^2+H^4],
\]
\[
R_{\mu\nu}^2=9(\dot H+H^2)^2+3(\dot H+3H^2)^2.
\]
Consequently
\[
R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2
=-12H^2(H^2+\dot H).
\]
For one massless conformally coupled real scalar, the declared scheme
sets the scheme-dependent \(\Box R\) coefficient to zero. The trace is
\[
T^\mu{}_\mu=-\frac{H^2(H^2+\dot H)}{240\pi^2}.
\]
The conservation and trace identities then give
\[
\rho=\frac{H^4}{960\pi^2}+\frac{C}{a^4},\qquad
p=\frac{T^\mu{}_\mu+\rho}{3},
\]
where the state-dependent comoving-radiation constant \(C\) is an
explicit input. The implementation reports the curvature invariants,
trace, energy density, pressure, time derivative and normalized Ward
residuals separately.

Regressions cover Minkowski, de Sitter, radiation and a generic
non-radiation flat-FLRW instant, including a nonzero state component.
The radiation specialization agrees with the earlier radiation-only
benchmark. This is an analytic conformal-anomaly/conservation oracle;
it is not an independent point-splitting mode integral, a general
massive-field subtraction, or an interacting PTUM calculation.
The finite \(\Box R\) convention is explicit and must not be transferred
to another renormalization scheme without matching.

R1 gains a broader exact analytic control only. No cutoff tails,
massive minimally coupled general-background comparison, finite
matching conditions, interacting \(\Phi\) force, CTP backreaction or
lattice counterterms are supplied. Gate 5 remains **NOT MET** and
Gate 10 remains **PARTIAL** pending exact-head CI and warning cleanup.


## 2026-11-28 R1.5 action-matched finite-band Phi-sector source

For a free real scalar with an externally prescribed homogeneous mass
\(M^2(\Phi)\), the interaction in the action is
\(-\tfrac12M^2(\Phi)\psi^2\). Variation with respect to \(\Phi\)
therefore gives the term
\[
\mathcal C_\Phi=\frac12M^2_{,\Phi}\langle\psi^2\rangle
\]
on the left-hand side of the homogeneous \(\Phi\) equation. With the
declared Hilbert-sector split,
\[
Q_\psi^0=\frac12\dot M^2\langle\psi^2\rangle
=\dot\Phi\,\mathcal C_\Phi,\qquad Q_\Phi^0=-Q_\psi^0.
\]
This sign gives \(Q_\psi^0<0\) for \(M^2_{,\Phi}>0\) and
\(\dot\Phi<0\).

The finite-band stress helper now optionally takes \(M^2_{,\Phi}\) and
\(\dot\Phi\), verifies the chain rule against the supplied conformal-time
mass jet, and returns \(\mathcal C_\Phi\) and \(Q_\Phi^0\) using both the
order-two variance subtraction and the order-four matched diagnostic.
Regression coverage includes the algebraic action/source identity, rejection
of missing or inconsistent chain-rule data, and a time-dependent external
mass mode evolution for which the subtracted stress obeys
\(\dot\rho_{\psi,\rm sub}=Q_\psi^0\) in Minkowski space.

This is a useful action-consistency bridge between the free-field stress
and the \(\Phi\)-sector source, but it is still only a finite momentum band
on an external background. It is **not** a finite renormalized force:
the EFT cutoff, finite matching conditions, momentum tails, interacting
self-energy, CTP finite part, and self-consistent \(\Phi\)/Friedmann
backreaction remain unresolved. No nonlinear lattice counterterms or
defect-network simulation are supplied. Gate 5 remains **NOT MET**.


## 2026-11-28 R1.5 exact-head regression and layout follow-up

Workflow [46130156148](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46130156148)
passed the 231-test Python suite, 4/4 smoke trajectories, and the
11-grid bare-WKB audit. The time-dependent external-mass Ward regression
therefore passed on the exact code head. The PDF built to 49 pages, but
the new combined sector-source equation produced a 49.91374pt Overfull
hbox. It has been rewritten as a four-line aligned derivation; exact-head
LaTeX verification is pending. Gate 5 remains NOT MET.


## 2026-11-28 R1.5 exact-head CI confirmation

Workflow [46130428147](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46130428147)
passed 232 Python tests, including the time-dependent external-mass
subtracted-stress Ward regression, and the two-scale smoke scan passed
4/4 with zero integration failures. The smoke artifact strictly parses,
uses the exact endpoint \(\Phi_c/M_{\rm Pl}=0.9862280831209045\), and
explicitly sets quantum_vacuum_seeded=false. The 11-grid UV artifact
still retains zero-point energy and applies no vacuum subtraction or
counterterms. The 49-page PDF now has zero Overfull hboxes and no final-pass
unresolved references; 87 Underfull hboxes remain. The R1.5 result is
therefore an externally prescribed free-field Ward control only. Gate 5
remains NOT MET.


## 2026-11-28 R1.6 finite-band IR/UV and momentum-grid convergence control

A new free-field control tests whether the existing finite-band stress
integrator reproduces a known non-vacuum spectrum while its IR cutoff, UV
cutoff and momentum resolution are varied independently. In Minkowski
space with constant mass, choose a normalized pure Gaussian state
\[
\beta_k=i\beta_0e^{-k/k_*},\qquad
\alpha_k=\sqrt{1+|\beta_k|^2},\qquad
|\alpha_k|^2-|\beta_k|^2=1.
\]
At the evaluation instant the imaginary phase removes the anomalous
interference term. The exact vacuum-subtracted spectra are
\[
\rho_{k,\rm sub}=\omega_k|\beta_k|^2,\qquad
p_{k,\rm sub}=\frac{k^2}{3\omega_k}|\beta_k|^2,\qquad
|\varphi_k|^2_{\rm sub}=\frac{|\beta_k|^2}{\omega_k},
\quad \omega_k=\sqrt{k^2+M^2}.
\]
The integration measure is \(k^2/(2\pi^2)\). These formulae are
independent of the fourth-order subtraction implementation and are
integrated separately with adaptive quadrature over \(0\leq k<\infty\).

The numerical control uses \(M^2=1.7\,{\rm GeV}^2\),
\(k_*=0.8\,{\rm GeV}\), and \(\beta_0=0.25\). These are arbitrary
free-field test scales, not PTUM parameters or a cosmological benchmark.
The finite-band integrator is compared in three independent families:
fixed-band resolution refinement, UV-cutoff extension at fixed IR cutoff,
and IR-cutoff extension at fixed UV cutoff. The finest relative errors
against the independent adaptive reference are:

| Family | \(\rho\) | \(p\) | \(\langle\varphi^2\rangle\) |
|---|---:|---:|---:|
| Fixed-band grid refinement | \(3.4540\times10^{-8}\) | \(5.6879\times10^{-8}\) | \(1.5029\times10^{-8}\) |
| UV extension | \(9.5435\times10^{-8}\) | \(7.3476\times10^{-10}\) | \(1.7819\times10^{-7}\) |
| IR extension | \(1.2206\times10^{-7}\) | \(5.6879\times10^{-8}\) | \(1.7896\times10^{-7}\) |

All are below the predeclared \(2\times10^{-7}\) reference tolerance.
The maximum normalized Wronskian error is below \(10^{-12}\). The strict
JSON artifact is ptum_adiabatic_band_audit.json; the ZIP SHA-256 is
463ff9083d55b67f5c1cdca8b63fe8b59e6bdb2ce49b8fc6f7a17702085a3298
and the contained JSON SHA-256 is
83c82117e93b7188a9e5a65ec1a6f51eaefa81c68c0732908a8e0d2ccd475633.

Exact-head workflow [46131831457](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46131831457)
on commit 00784e748d73fded40fd962ddfa912a2c283ea27 passed 234 Python
tests, the 4/4 two-scale smoke scan, the 11-grid bare-WKB audit, this
new finite-band audit, and the 49-page manuscript build. The final
LaTeX pass had zero Overfull hboxes, 87 Underfull hboxes, and no final-pass
unresolved references/citations or warnings. The full 100-row scan and
paired scan-convergence jobs were skipped because the homogeneous
simulation source was unchanged.

This closes only a free Minkowski mode-sum convergence control. It does
not renormalize the time-dependent PTUM waterfall, establish interacting
momentum tails, choose finite renormalization conditions, include a
finite CTP part, supply lattice counterterms, or include
\(\Phi\)/Friedmann backreaction. The report explicitly remains
finite-band and non-physical. R1 remains partial; Gate 5 remains
**NOT MET**.


### R0.3 analytic field derivatives of the scalar pole functional

The new `ptum_scalar_heat_kernel_a2_field_derivatives` routine returns
\(\partial_\Phi a_2\) and \(\partial_\psi a_2\) at fixed metric.
It differentiates the same two-field Hessian used in the scalar
heat-kernel coefficient, including the off-diagonal mixing. The result
is independently reconstructed by differentiating the expanded local
operator basis. A fail-closed relative agreement threshold of
\(5\times10^{-12}\) is applied.

The regression set checks central finite differences in stable and
tachyonic regions, real-\(\psi\) \(Z_2\) parity, and invalid inputs.
This is a local Euclidean pole-residue derivative, not a renormalized
counterterm force. The pole normalization/sign, EFT cutoff, finite
matching conditions, non-polynomial operator truncation, SM and
gravitational loops, boundary/initial-state terms, CTP finite part and
self-consistent backreaction remain unspecified. R0 is still partial
and Gate 5 remains **NOT MET**.


### R0.4 flat-space scalar beta functional for the PTUM potential

The new `ptum_scalar_potential_one_loop_beta` routine evaluates the
local one-loop MS-bar scalar beta functional
\[
\beta_V^{(1)}(\Phi,\psi)
=\frac{1}{32\pi^2}\operatorname{tr}[\mathcal H^2]
=\frac{a_{2,\rm flat}}{16\pi^2}
\]
for the actual non-polynomial PTUM potential. Its field gradients are
obtained from the R0.3 heat-kernel pole derivatives. The result is
checked against the existing polynomial two-scalar beta coefficients
in the exact \(\lambda_\Phi=0\) control limit; the regression also
checks finite-difference gradients and non-negativity of
\(\operatorname{tr}(\mathcal H^2)\) in stable and tachyonic cases.

This is only the local scalar-loop potential beta in flat space,
modulo bulk total derivatives. It is not an integrated RG flow or a
complete EFT: the cutoff, functional operator truncation, boundary
values and finite matching conditions are not fixed, and curvature,
SM/gauge/fermion/graviton loops, boundary terms and real-time CTP
backreaction are not included. R0 remains partial; Gate 5 remains
**NOT MET**.




### R0.5: retained scalar heat-kernel total derivative

For the Euclidean Laplace-type operator
\[
D_E=-\nabla_E^2\mathbf 1+\mathcal H(\Phi,\psi)+\Xi R_E,
\]
the local four-dimensional coefficient also contains
\[
a_{2,\mathrm{tot}}
=-\frac16\Box_E\operatorname{tr}\mathcal H
+\left(\frac{N}{30}-\frac{\operatorname{tr}\Xi}{6}\right)\Box_E R_E
=\nabla_\mu J^\mu,
\]
with
\[
J^\mu=-\frac16\nabla^\mu\operatorname{tr}\mathcal H
+\left(\frac{N}{30}-\frac{\operatorname{tr}\Xi}{6}\right)\nabla^\mu R_E.
\]
The new ptum_scalar_heat_kernel_a2_total_derivative helper evaluates this term for the actual two-field PTUM Hessian. It computes \(\Box\operatorname{tr}\mathcal H\) by the analytic field-space chain rule, accepts an explicit positive-definite Euclidean metric and covariant field/curvature jets, and returns both the local divergence and its current. The regressions compare the chain rule and current divergence against independent central finite differences on a nontrivial constant Euclidean metric and verify the \(N/180\) conformal-curvature coefficient for \(N=2\).

This is the previously omitted local bulk total-derivative part of the Gaussian scalar heat-kernel coefficient. It does not integrate the boundary flux, derive boundary heat-kernel coefficients or initial-state counterterms, choose finite renormalization conditions, calculate a CTP finite part, include SM/gauge/fermion/graviton loops, or compute a renormalized stress/force. The local coefficient can be combined with the already implemented bulk term, but it is not a complete boundary-value or in-in effective action. Gate 5 remains NOT MET.




## 2026-11-29 exact-head R0.5 and archive regression verification

Exact source head 208b2e0d06ce8a7448e01d2fcf38b674d58169a4 was verified
by workflow [46250821541](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46250821541):
- 245 Python regression tests passed, including the local heat-kernel total-derivative/current checks and the pinned PTUM.zip inventory test.
- The four-trajectory two-scale smoke scan passed 4/4 with zero failed integrations.
- The 11-grid bare-WKB UV audit, finite-band free-field IR/UV/grid convergence audit, and CLASS/Cobaya archive-inventory job all passed.
- The manuscript built to 49 pages. The final LaTeX pass had zero Overfull hboxes, 87 Underfull hboxes, and no unresolved references/citations or final-pass LaTeX warnings.
- The 100-row scan, targeted scan-convergence and paired full-grid convergence jobs were skipped because the homogeneous simulation source was unchanged.

The PTUM.zip inventory test pins the inspected 6,248,335-byte archive
to SHA-256 d9ba2321f7170b583082f733b14cfebf051a3a9062d6918a947ca5f3186ea4ac.
It confirms 38 non-directory entries and no CLASS/Cobaya reproduction
input candidates. The archive audit remains inventory-only and does not
apply a patch, build CLASS, execute Cobaya, or reproduce a posterior.
Gate 9 remains NOT MET. Gate 5 remains NOT MET. Gate 10 remains PARTIAL
because 87 Underfull hboxes persist and the long scan jobs were skipped.




### R0.6: curved-space scalar beta-density decomposition

The new ptum_scalar_curved_one_loop_beta helper evaluates the bulk one-loop
MS-bar scalar beta density from the same two-real-scalar Euclidean Hessian:
\[
\beta_{\mathcal L}^{(1)}=\frac{a_2}{16\pi^2}
=\beta_{V,\mathrm{flat}}+
R_E\,B_R(\Phi,\psi)+R_E^2 B_{R^2}
+\beta_{\mathrm{geom}}.
\]
It exposes the field-dependent coefficient
\[
B_R=\frac{1}{16\pi^2}
\operatorname{tr}\!\left[\mathcal H
\left(\Xi-\frac16\mathbf1\right)\right],
\]
the constant \(R_E^2\) coefficient
\[
B_{R^2}=\frac{1}{32\pi^2}
\operatorname{tr}\!\left(\Xi-\frac16\mathbf1\right)^2,
\]
and the geometric curvature-squared term
\[
\beta_{\mathrm{geom}}=
\frac{N}{2880\pi^2}
(R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2).
\]
The decomposition is checked against the original matrix heat-kernel coefficient; the flat limit is checked against R0.4; field derivatives of both the full beta density and \(B_R\) are checked against finite differences; and the conformal \(\Xi=\mathbf1/6\) limit removes the \(R_E\) and \(R_E^2\) terms. Four new regression tests cover these identities and invalid inputs.

This is a bulk scalar-loop beta-density only. It does not solve the running of \(\xi_i\), integrate the RG flow, choose the EFT cutoff/operator truncation or finite matching conditions, include total-derivative boundary/initial-state terms, add SM/gauge/fermion/graviton loops, or calculate a CTP stress/force/backreaction. It is not a physical cosmological prediction. Gate 5 remains NOT MET.

## 2026-11-29 sampled pre-threshold mode-grid convergence

Exact code head `bb04e3ba37fed9079f5426f71c58802b0a0b3d63` passed workflow [46255281118](https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs/46255281118). The new `converge_prethreshold_mode_stability` helper and strict-JSON CLI audit compare four output-grid resolutions for the same integrated single-field background.

Configuration: V0 = 10^64 GeV^4, Phi_initial = 1.5 Phi_c, tau_end = 10, output grids Nt = (1001, 2001, 4001, 8001), 16 logarithmic comoving modes with 50 <= k/mu <= 500, rtol = 2e-9, atol = 1e-11, and a predeclared 2% final-grid relative-change threshold. The resolved pre-threshold sample counts are (12, 24, 48, 96).

| Quantity | Coarse to fine | Final relative change |
|---|---|---:|
| Threshold time tau_c | 0.1196606611 to 0.1196600007 | 8.052e-7 |
| Sampled k_min/mu for positive canonical frequency | 3.69875933 to 3.69893705 | 1.653e-6 |
| Maximum initial first-order WKB parameter | 0.07746125 to 0.07745904 | 4.189e-6 |
| Maximum pre-threshold first-order WKB parameter | 0.09040838 to 0.09041330 | 7.644e-6 |

All supplied modes remained physically stable, had positive canonical frequency, and met the declared first-order WKB parameter threshold throughout the sampled pre-threshold interval at every resolution. The maximum Hubble-interpolation consistency error at the finest resolution was 1.614e-8. The audit also fails closed if the band contains a mode without a valid canonical/WKB measure, if resolution profiles are unordered, or if fewer than two resolutions are supplied.

Strict JSON artifact SHA-256: `4524189f8e804b89eb6a826b8164d5bb8c7b2879a35907f4b80385d5cf816b25`. Workflow results: **255 Python tests passed**; two-scale smoke **4/4 integrations passed**; bare-WKB 11-grid audit, finite-band free-field oracle, CLASS/Cobaya archive inventory, and 49-page LaTeX build passed. The full 100-row waterfall scan and both scan-convergence jobs were skipped because this commit did not change the homogeneous simulation equations.

This is an output-time-grid convergence result for a **finite prescribed comoving band** on a single-field background. It is not a continuum-time theorem, all-k stability proof, fourth-order/Hadamard state, physical quantum seed, inhomogeneous threshold-crossing simulation, interacting renormalization, or quantum backreaction. The background is not evolved with the mode stress. Gate 2 remains **PARTIAL**; Gate 5 remains **NOT MET**; Gate 10 remains **PARTIAL**.



## 2026-12-02 discrete-symmetry breaking and odd-scalar EFT matching

The dimension-five operator uses the same fermion-Higgs field monomials
as the ordinary SM Yukawa potential. For generation-universal
\(\mathbb Z_2\) charges with \(q_\psi=1\), ordinary Yukawa invariance
forces each active \(\mathcal O_{\rm SM}\) monomial to be even, so its
\(\psi\)-dressed copy is odd. The exact source audit checks all 64
binary assignments: eight preserve the ordinary Yukawa sector, and
none also preserve a nonzero selected \(\psi\)-dressed operator.
Generation-dependent flavour charges are not excluded, but cannot be
assessed without explicit \(Y_f,C_f\) matrices and flavour-mixing
constraints.

Consequently the real-\(\psi\) reflection is not an exact symmetry of
the stated full action for the declared generation-universal
assignment. At minimum, a gauge-singlet linear \(\psi\) term is no
longer symmetry-forbidden. The renormalized coefficient of this
tadpole, and any other retained odd scalar operators allowed by the
chosen EFT symmetries, must be fixed by matching conditions or shown
to vanish by an additional specified symmetry. This note does not
claim that a particular loop has generated a particular finite
coefficient: the SM-loop mixing, thermal
\(\langle\mathcal O_{\rm SM}\rangle_T\), finite vacuum bias and
domain-wall lifetime have not been calculated. Gate 5 remains
**NOT MET**.


## 2026-12-03: matrix-valued Dirac MS-bar determinant

A conditional fermion-only one-loop helper is now available for arbitrary
finite complex Dirac mass matrices \(M\) and supplied derivatives
\(\partial M/\partial\psi\). It uses the spectral matrix function of
\(M^\dagger M\), with the MS-bar constant \(3/2\), and returns both
the constant-background determinant and its \(\psi\) derivative.
The derivative is evaluated through a trace identity and tested against
finite differences for non-diagonal complex matrices.

This is a calculational building block only. It does not choose
\(Y_f,C_f\), a Higgs background, a renormalization scale, matching
conditions, finite counterterms, or the EFT operator basis. It omits
scalar, gauge, Goldstone, thermal, derivative and curvature terms and
cannot be used as a real-time renormalized force. If the Higgs background
vanishes, the ordinary Dirac mass matrix from the Yukawa sector vanishes;
the fermion determinant then cannot by itself generate a vacuum bias.
Gate 5 remains **NOT MET**.


### 2026-12-05 fermion determinant covariance and scale-identity regressions

The supplied-matrix Dirac MS-bar helper now has two additional independent
regression identities. First, its potential and field derivative are
invariant under independent unitary left/right flavour-basis rotations
of both the mass matrix and its field derivative. Second, the explicit
renormalization-scale derivative at fixed mass matrix is checked against
\[
\frac{\partial V_1}{\partial\ln\mu_R}
=\frac{N_c}{8\pi^2}\operatorname{Tr}[(M^\dagger M)^2].
\]
These are algebraic consistency tests of the same fermion-only,
constant-background determinant, not an independent loop computation
or a choice of finite matching conditions. They do not supply the
actual PTUM/SM Wilson matrices, Higgs condensate, scalar/gauge loops,
curved-space counterterms, CTP force, or renormalized stress tensor.
Gate 5 remains NOT MET.


## 2026-12-07 conditional thin-wall domain-wall bias bound (not a PTUM result)

For a local broken-phase quartic approximation
\[
V(\psi)=\frac{\lambda_\psi}{4}(\psi^2-v^2)^2-J\psi,
\]
the unbiased planar kink satisfies the static first-integral relation `(dpsi/dx)^2/2=V_0(psi)`. Its tension is
\[
\sigma=\int_{-v}^{v}d\psi\sqrt{2V_0(\psi)}
=\frac{2\sqrt{2\lambda_\psi}}{3}v^3.
\]
For a perturbatively small linear bias, evaluating `-J psi` on the unperturbed vacua gives `Delta V=2|J|v+O(J^3)` (the first-order shift is sufficient for the leading splitting). If a scaling network is parameterized as `rho_wall=C_wall sigma H`, the estimates are
\[
H_{\rm ann}\sim\frac{\Delta V}{\sigma},\qquad
H_{\rm dom}\sim\frac{C_{\rm wall}\sigma}{3\bar M_{\rm Pl}^2}.
\]
Thus a necessary thin-wall estimate for annihilation before both a supplied BBN epoch and wall domination is
\[
\Delta V\gtrsim\sigma\max(H_{\rm BBN},H_{\rm dom}).
\]
`ptum_domain_wall_bias.py` implements these expressions and reports the expansion parameter `|J|/(lambda_psi v^3)` against a declared maximum fraction. The geometry coefficient is explicit because it depends on network evolution and is not universal.

This does not fix the PTUM odd-operator Wilson coefficients or renormalized tadpole, does not calculate the finite-temperature condensate, and does not evolve a wall network. The local quartic approximation also freezes the fuel field and omits the actual `Phi`-dependent profile and expansion corrections to the wall solution. The output is a conditional bound only; it cannot establish a PTUM wall lifetime or BBN safety. Gate 5 remains **NOT MET**.
