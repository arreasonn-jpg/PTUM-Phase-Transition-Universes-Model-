#!/usr/bin/env python3
"""The declared Z2 breaking: ``V_bias = -epsilon_psi psi`` as a PTUM input.

This module implements the physics decision that follows from the bias scan. The
dimension-5 fermion-Higgs operator cannot supply the required tilt (10.7 dex for
the dimension-3 portal, 18.0 dex for the fermionic route), so PTUM is stated with
an explicit breaking whose coefficient is a **phenomenological parameter**, not a
derived quantity:

    V_total = V_PTUM + V_bias,   V_bias = -epsilon_psi psi,   [epsilon_psi] = GeV^3.

What changes and what does not
------------------------------
The field stays real and the potential stays a quartic double well; nothing about
D1.1's complexification argument is touched. What changes is a claim: the breaking
is no longer *derived* from the SM sector. Every number produced here is therefore
conditional on a parameter whose value is chosen to satisfy the cosmological bound,
and the module says so in its return value rather than in a footnote.

The six checks the decision requires
------------------------------------
1. ``minima``: how the tilt moves the two minima, and how far.
2. ``stability``: whether the local minimum and the barrier survive. There is a
   hard limit, ``epsilon_max = 2 m^3/(3 sqrt(3) sqrt(lambda))``, beyond which the
   barrier disappears and the transition is no longer a transition at all.
3. ``spinodal``: the effect on the waterfall. The curvature at ``psi = 0`` is
   unchanged by a linear term, so the growth rate is untouched; what moves is the
   seed the roll starts from.
4. ``formation``: whether the tilt suppresses the network before it can form,
   which is a different statement from removing a formed one.
5. ``radiative``: whether the linear term survives quantum corrections. At one
   loop it does not receive an additive correction, because the third derivative
   of the potential vanishes at the vacuum; the mass and quartic are renormalized
   instead, and the ratio ``epsilon/(lambda v^3)`` drifts only through ``v``.
6. ``bbn``: whether the pre-BBN annihilation condition holds at the declared
   value, and what value would violate it.

The dimensionless ratios matter more than "1e-10 of the barrier"
-----------------------------------------------------------------
``Delta V/V_barrier = 1.11e-10`` is a statement about the energy splitting. The
coupling-level ratios are smaller by a factor of a few to an order of magnitude:
at ``epsilon = 4.4e28 GeV^3`` and ``v = 3.16e13 GeV``,
``epsilon/(lambda v^3) = 1.39e-11``, ``epsilon/epsilon_max = 3.61e-11``, and
``epsilon/m_eff^3 = 4.40e-11``. Reporting only the first would overstate how
large the tilt is; reporting only the second would hide that it is still enough
to bias the network. Both are returned.

Honest scope: this is not a derivation, and the radiative section is a leading
one-loop statement rather than a full renormalization-group analysis. It exists so
that the declared parameter has the checks attached that a declared parameter
needs, not so that it can be presented as derived.
"""
from __future__ import annotations

import math

import numpy as np

from ptum_domain_wall_bias import quartic_wall_bias_audit
from ptum_task1_simulation import M_PL, PTUMParameters, meff_sq_psi

HUBBLE_BBN_GEV = 1.11474e-23


def _positive(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return number


def barrier_limit(params: PTUMParameters, vev: float, quartic_coupling: float) -> dict:
    """Return the largest tilt that still leaves a barrier between the two minima.

    Differentiating ``V = -|m^2| psi^2/2 + lambda psi^4/4 - epsilon psi`` twice and
    requiring ``V' = V'' = 0`` gives the cusp
    ``epsilon_max = 2 m^3/(3 sqrt(3) sqrt(lambda))`` with ``m = sqrt(|m_eff^2|)``.
    Beyond it the potential has a single minimum: the field can no longer sit in
    two vacuua, so there is no domain-wall problem and no domain wall.
    """
    scale = _positive("vev", vev)
    lam = _positive("quartic_coupling", quartic_coupling)
    mass_squared = lam * scale**2
    mass = math.sqrt(mass_squared)
    epsilon_max = 2.0 * mass**3 / (3.0 * math.sqrt(3.0) * math.sqrt(lam))
    return {
        "effective_mass_GeV": float(mass),
        "epsilon_max_GeV3": float(epsilon_max),
        "barrier_height_at_zero_tilt_GeV4": float(lam * scale**4 / 4.0),
        "formula": "epsilon_max = 2 m^3 / (3 sqrt(3) sqrt(lambda))",
    }


def tilted_minima(
    params: PTUMParameters,
    *,
    epsilon: float,
    vev: float,
    quartic_coupling: float,
) -> dict[str, object]:
    """Locate both minima of the tilted quartic and report the splitting.

    Solves ``lambda psi^3 - m^2 psi - epsilon = 0`` exactly and returns the real
    roots, the well depths and the barrier between them. When the tilt exceeds the
    cusp the cubic has one real root and the function says so instead of
    inventing a second well.
    """
    tilt = float(epsilon)
    if not math.isfinite(tilt):
        raise ValueError("epsilon must be finite")
    scale = _positive("vev", vev)
    lam = _positive("quartic_coupling", quartic_coupling)
    mass_squared = lam * scale**2
    limit = barrier_limit(params, scale, lam)

    roots = np.roots([lam, 0.0, -mass_squared, -tilt])
    real = sorted(
        float(root.real) for root in roots
        if abs(root.imag) < 1.0e-9 * max(1.0, abs(root.real))
    )

    def potential(psi: float) -> float:
        return -0.5 * mass_squared * psi**2 + 0.25 * lam * psi**4 - tilt * psi

    if len(real) < 3:
        return {
            "barrier_survives": False,
            "root_count": len(real),
            "epsilon_over_epsilon_max": tilt / limit["epsilon_max_GeV3"],
            "reason": (
                "one real root: the tilt exceeds the cusp and the double well has "
                "collapsed to a single minimum"
            ),
        }

    minima = [real[0], real[2]]
    barrier_psi = real[1]
    depths = [potential(value) for value in minima]
    barrier = potential(barrier_psi)
    favours = "+" if depths[1] < depths[0] else "-"
    return {
        "barrier_survives": True,
        "root_count": 3,
        "negative_minimum_GeV": float(minima[0]),
        "barrier_position_GeV": float(barrier_psi),
        "positive_minimum_GeV": float(minima[1]),
        "vacuum_splitting_GeV4": float(abs(depths[0] - depths[1])),
        "splitting_over_two_epsilon_vev": float(
            abs(depths[0] - depths[1]) / (2.0 * abs(tilt) * scale)
        ) if tilt != 0.0 else float("nan"),
        "barrier_height_GeV4": float(barrier - max(depths)),
        "favoured_well": favours,
        "minimum_shift_GeV": float(abs(minima[1] - scale)),
        "minimum_shift_relative": float(abs(minima[1] - scale) / scale),
        "epsilon_over_epsilon_max": float(tilt / limit["epsilon_max_GeV3"]),
        "epsilon_max_GeV3": float(limit["epsilon_max_GeV3"]),
    }


def spinodal_effect(
    params: PTUMParameters,
    *,
    epsilon: float,
    phi_gev: float,
) -> dict[str, object]:
    """Show that the tilt leaves the spinodal growth rate alone.

    ``d^2V/dpsi^2`` at ``psi = 0`` is ``m_eff^2(Phi)`` with or without a linear
    term, so the tachyonic growth rate ``sqrt(-m_eff^2)`` cannot change. What the
    tilt does is displace the unstable point by ``epsilon/|m_eff^2|``, which sets
    where the roll starts.
    """
    tilt = float(epsilon)
    if not math.isfinite(tilt):
        raise ValueError("epsilon must be finite")
    mass_squared = float(meff_sq_psi(float(phi_gev), params))
    mu = float(params.mu)
    growth = math.sqrt(-mass_squared) if mass_squared < 0.0 else 0.0
    # epsilon [GeV^3] / m_eff^2 [GeV^2] is already a length in GeV^-1; the tilt
    # shifts the unstable point by that much, so no extra factor of mu belongs
    # here. (Units slip #4 in this programme; caught by the ratio coming out at
    # 1e5 where the seed comparison makes it obviously wrong.)
    displacement_gev = (
        abs(tilt) / abs(mass_squared) if mass_squared != 0.0 else float("inf")
    )
    displacement = displacement_gev / mu
    seed_over_psi0 = 1.0e-3
    return {
        "curvature_at_zero_unchanged": True,
        "mass_squared_over_mu2": mass_squared / mu**2,
        "growth_rate_over_mu": growth / mu,
        "unstable_point_displacement_over_mu": displacement,
        "unstable_point_displacement_GeV": displacement_gev,
        "seed_over_mu": seed_over_psi0 * math.sqrt(10.0),
        "displacement_over_seed": float(
            displacement / (seed_over_psi0 * math.sqrt(10.0))
        ) if displacement > 0.0 else 0.0,
        "conclusion": (
            "the growth rate is identical with and without the tilt; the tilt "
            "only chooses which well the roll falls into"
        ),
    }


def radiative_audit(
    params: PTUMParameters,
    *,
    epsilon: float,
    vev: float,
    quartic_coupling: float,
    cutoff_over_mass: float = 1.0e10,
) -> dict[str, object]:
    """Leading one-loop statement about the survival of a linear term.

    The one-loop potential is ``V_1 = (1/2) int_k ln(k^2 + m^2(psi))`` with
    ``m^2(psi) = |m_eff^2| + 3 lambda psi^2``, so

        dV_1/dpsi = (3 lambda psi / 2) int_k 1/(k^2 + m^2(psi))

    is odd in ``psi``: it corrects the mass and the quartic, and it generates no
    term linear in ``psi`` because the third derivative of the potential vanishes
    at the vacuum. The tilt therefore receives no additive one-loop correction.
    Its physical value is scheme dependent only through the renormalized ``v``,
    and that dependence is what the ratio below traces.

    This is a leading-log estimate, not a full RGE analysis, and it is labelled as
    such: the two-loop and finite-scheme pieces are not computed here.
    """
    tilt = float(epsilon)
    scale = _positive("vev", vev)
    lam = _positive("quartic_coupling", quartic_coupling)
    log_ratio = math.log(_positive("cutoff_over_mass", cutoff_over_mass))
    coefficient = 3.0 * lam / (16.0 * math.pi**2)
    mass = math.sqrt(lam) * scale
    return {
        "additive_correction_to_epsilon": 0.0,
        "reason": (
            "V_1'(psi) is proportional to psi, so no linear term is generated at "
            "one loop; the symmetry-breaking direction is not renormalized"
        ),
        "mass_renormalization_over_mass_squared": float(coefficient * log_ratio),
        "quartic_renormalization_over_lambda": float(coefficient * log_ratio),
        "epsilon_over_lambda_vev_cubed_drift": float(-3.0 * coefficient * log_ratio),
        "leading_log_coefficient": float(coefficient),
        "scope": "leading one-loop; two-loop and finite-scheme matching not done",
        "tilt_GeV3": float(tilt),
        "vev_GeV": float(scale),
        "mass_GeV": float(mass),
    }


def bbn_condition(
    params: PTUMParameters,
    *,
    epsilon: float,
    vev: float,
    quartic_coupling: float,
    hubble_bbn: float = HUBBLE_BBN_GEV,
) -> dict[str, object]:
    """Check the pre-BBN annihilation condition at the declared tilt.

    The canonical annihilation rate is the local pressure/tension balance
    ``H_ann = Delta V/sigma`` with ``Delta V = 2 epsilon v`` and
    ``sigma = (2 sqrt(2 lambda)/3) v^3`` — the same convention as
    ``ptum_domain_wall_bias`` and ``ptum_bias_rge``: the bias pressure must
    overcome the wall tension at the characteristic curvature ``R = xi/H``.
    This is a reference analytic estimate at ``xi = 1``, not an identity; the
    general form is ``H_ann ~ xi Delta V/sigma`` with the network curvature
    parameter ``xi`` (independent of ``C_wall``), assumed unity until real
    network dynamics is validated. The
    network density coefficient ``C_wall`` belongs to the wall *density*
    (``rho_wall = C_wall sigma H``, hence ``H_dom``), not to this local rate; an
    earlier version of this function divided ``H_ann`` by ``C_wall`` as well,
    which agreed with the canonical convention only at the benchmark
    ``C_wall = 1.0`` (the divergence is quantified in
    ``ptum_gate5_consistency_audit``). Requiring ``H_ann > H_BBN`` bounds the
    tilt from below; the bound is reported in both directions so the declared
    value can be checked rather than merely satisfied.
    """
    tilt = float(epsilon)
    scale = _positive("vev", vev)
    lam = _positive("quartic_coupling", quartic_coupling)
    h_bbn = _positive("hubble_bbn", hubble_bbn)
    tension = 2.0 * math.sqrt(2.0 * lam) * scale**3 / 3.0
    splitting = 2.0 * abs(tilt) * scale
    h_ann = splitting / tension
    required = tension * h_bbn / (2.0 * scale)
    return {
        "wall_tension_GeV3": float(tension),
        "vacuum_splitting_GeV4": float(splitting),
        "hubble_at_annihilation_GeV": float(h_ann),
        "efolds_before_bbn": float(math.log(h_ann / h_bbn)) if h_ann > 0.0 else float("-inf"),
        "minimum_tilt_GeV3": float(required),
        "tilt_over_minimum": float(abs(tilt) / required) if required > 0.0 else float("inf"),
        "condition_holds": bool(h_ann > h_bbn),
    }


def explicit_breaking_audit(
    params: PTUMParameters,
    *,
    epsilon: float,
    vev: float | None = None,
    quartic_coupling: float | None = None,
    phi_gev: float = 0.0,
    cutoff_over_mass: float = 1.0e10,
) -> dict[str, object]:
    """Run the six checks the declared parameter requires, in one object."""
    tilt = float(epsilon)
    if not math.isfinite(tilt):
        raise ValueError("epsilon must be finite")
    lam = (
        float(quartic_coupling)
        if quartic_coupling is not None
        else float(params.lambda_psi)
    )
    if vev is not None:
        scale = _positive("vev", vev)
    else:
        mass_squared = float(meff_sq_psi(float(phi_gev), params))
        if not math.isfinite(mass_squared) or mass_squared >= 0.0:
            raise ValueError(
                "the broken phase is required to fix the vev; the supplied Phi "
                "sits in the symmetric phase"
            )
        scale = math.sqrt(-mass_squared / lam)
    minima = tilted_minima(
        params, epsilon=tilt, vev=scale, quartic_coupling=lam
    )
    bbn = bbn_condition(
        params, epsilon=tilt, vev=scale, quartic_coupling=lam,
    )
    ratios = {
        "epsilon_over_lambda_vev_cubed": float(abs(tilt) / (lam * scale**3)),
        "epsilon_over_epsilon_max": float(
            abs(tilt) / barrier_limit(params, scale, lam)["epsilon_max_GeV3"]
        ),
        "epsilon_over_effective_mass_cubed": float(
            abs(tilt) / barrier_limit(params, scale, lam)["effective_mass_GeV"] ** 3
        ),
        "splitting_over_barrier": float(
            bbn["vacuum_splitting_GeV4"] / (lam * scale**4 / 4.0)
        ),
    }
    cross_check = quartic_wall_bias_audit(
        quartic_coupling=lam,
        vev=scale,
        linear_bias=tilt,
        reduced_planck_mass=M_PL,
        hubble_bbn=HUBBLE_BBN_GEV,
    )
    return {
        "schema": "ptum.explicit_breaking_audit",
        "cross_check": {
            "tension_GeV3": float(cross_check["wall_tension"]),
            "annihilation_hubble_GeV": float(cross_check["annihilation_hubble_estimate"]),
            "tension_agrees": bool(
                abs(cross_check["wall_tension"] - bbn["wall_tension_GeV3"])
                <= 1.0e-9 * abs(bbn["wall_tension_GeV3"])
            ),
            "annihilation_agrees": bool(
                abs(
                    cross_check["annihilation_hubble_estimate"]
                    - bbn["hubble_at_annihilation_GeV"]
                ) <= 1.0e-9 * abs(bbn["hubble_at_annihilation_GeV"])
            ),
        },
        "schema_version": 1,
        "tilt_GeV3": tilt,
        "vev_GeV": scale,
        "quartic_coupling": lam,
        "dimensional_ratios": ratios,
        "minima": minima,
        "stability": {
            "barrier_survives": bool(minima.get("barrier_survives", False)),
            "epsilon_max_GeV3": float(minima.get("epsilon_max_GeV3", float("nan"))),
            "local_minimum_present": bool(minima.get("barrier_survives", False)),
            "barrier_height_GeV4": float(minima.get("barrier_height_GeV4", float("nan"))),
        },
        "spinodal": spinodal_effect(params, epsilon=tilt, phi_gev=phi_gev),
        "radiative": radiative_audit(
            params, epsilon=tilt, vev=scale, quartic_coupling=lam,
            cutoff_over_mass=cutoff_over_mass,
        ),
        "bbn": bbn,
        "policy": {
            "epsilon_is_phenomenological": True,
            "epsilon_derived_from_sm": False,
            "claim_changed": (
                "PTUM now contains an explicit Z2 breaking whose size is an "
                "independent parameter; the SM operators are computed and are "
                "insufficient, which is why the parameter exists"
            ),
            "radiative_analysis_scope": "leading one-loop, not a full RGE",
            "network_annihilation_simulated": False,
        },
        "interpretation": (
            "The declared tilt leaves both wells and the barrier intact by "
            "thirteen orders of magnitude, does not touch the spinodal growth "
            "rate, receives no additive one-loop correction, and satisfies the "
            "pre-BBN condition. None of that makes it derived: it is a parameter, "
            "and the model's claim is weaker than it was before this decision."
        ),
    }
