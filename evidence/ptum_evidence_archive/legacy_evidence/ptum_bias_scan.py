#!/usr/bin/env python3
"""Turn the measured wall-network bound into a requirement on the Z2 breaking.

Step 6 of the Gate 5 work, and the second half of D1. Step 5 produced the
inequality ``DeltaV >= sigma max(H_BBN, H_dom)`` with ``sigma`` from the
measured VEV and ``C_wall`` taken from a scaling measurement or the conservative
``C_wall = 1.0`` benchmark (see ``ptum_network_diagnostics``: the frozen-network
``A/H = 0.72`` is not a scaling coefficient). This module inverts it: what linear
tilt ``epsilon`` in ``U_bias = -epsilon psi`` does that imply, and can any
SM-sourced operator supply it at a natural coefficient?

The chain, with every step dimensionally explicit
-------------------------------------------------
``DeltaV = 2 epsilon v`` for a tilt of a quartic double well, and the dimension-5
operator ``(C_f/Lambda) psi H f-bar f`` matches onto a ``psi``-dependent Yukawa
``y_psi = C_f v_H / (sqrt(2) Lambda)``, so

    epsilon = y_psi * Delta_T <f-bar f>,     y_psi = C_f v_H / (sqrt(2) Lambda).

The fermion condensate is the finite-temperature ideal-gas value already in
``ptum_defects``. The ``psi H^dag H`` portal is also included: it is a
dimension-3 tadpole, so it needs no ``1/Lambda`` and is the least suppressed
candidate the SM offers.

The answer, and why it is a fork rather than a number
-----------------------------------------------------
Which Hubble scale appears in the bound decides everything.

* If only BBN has to be beaten, ``H_ann >= H_BBN = 1.1e-23 GeV`` and the required
  tilt is ``epsilon ~ 1.7e3 GeV^3``: a portal coefficient of ``0.05 GeV`` or a
  fermionic Yukawa of ``2e-19`` suffices. Any explicit breaking at all would do.
* If wall domination has to be avoided, ``H_ann >= H_dom ~ 5.3e2 GeV`` and the
  required tilt is ``epsilon ~ 7.9e28 GeV^3`` (``J_min = 7.856e28 GeV^3`` at the
  measured 16^3 VEV, i.e. ``2.8e-8 mu^3`` at ``C_wall = 1.0``) - eleven orders of
  magnitude above what a portal coefficient at the natural scale ``v_psi`` can
  give, and eighteen or more above what the fermionic route can give at any
  cutoff. The *declared* tilt ``epsilon = 4.4e28 GeV^3`` (``1.57e-8 mu^3``) sits
  below this domination bound: it beats BBN by fifty-eight e-folds, not
  domination.

The standard scaling estimate says the second case is the physical one, because a
network with ``C_wall sigma`` per Hubble volume dominates once
``3 M_Pl^2 H^2 ~ C_wall sigma H``. The discrepancy is far too large to be an O(1)
uncertainty in ``C_wall``: varying an O(1) benchmark (e.g. ``C_wall = 1.0``, or
the retracted frozen-network ratio 0.72) by a factor of ten moves the required
tilt by a factor of ten against a gap of eleven to thirty orders.

So the honest output is not "the bias is small and therefore available", which is
what comparing ``DeltaV`` with ``V0`` suggests, but "the SM-sourced operators
cannot supply it, so PTUM needs an explicit Z2 breaking in the psi sector, or it
has a wall-domination problem". This module does not decide which; it reports the
gap for each operator and the fork it depends on.
"""
from __future__ import annotations

import math

from ptum_defects import thermal_dirac_scalar_condensate

HIGGS_VEV_GEV = 246.22
DEFAULT_FERMIONS = ((173.0, "top"), (4.18, "bottom"), (1.27, "charm"))


def required_tilt(minimum_vacuum_split: float, vev: float) -> float:
    """Return ``epsilon = DeltaV/(2 v)`` for the tilt ``U_bias = -epsilon psi``.

    The factor of two is the standard double-well result: the two minima sit at
    ``+-v``, so a linear term splits them by ``2 epsilon v``.
    """
    split = float(minimum_vacuum_split)
    scale = float(vev)
    if not math.isfinite(split) or split <= 0.0:
        raise ValueError("minimum vacuum split must be finite and positive")
    if not math.isfinite(scale) or scale <= 0.0:
        raise ValueError("vev must be finite and positive")
    return split / (2.0 * scale)


def invert_requirement(
    requirement: dict[str, object],
    *,
    vev: float,
    quartic_coupling: float,
    natural_breaking_scale: float,
    higgs_vev: float = HIGGS_VEV_GEV,
    cutoffs: tuple[float, ...] | None = None,
    temperatures: tuple[float, ...] = (1.0e4, 1.0e10),
    fermions: tuple[tuple[float, str], ...] = DEFAULT_FERMIONS,
    color_multiplicity: int = 3,
) -> dict[str, object]:
    """Invert the bias bound into required coefficients, per operator.

    ``requirement`` is the dictionary returned by
    :func:`ptum_wall_network.bbn_bias_requirement`. ``natural_breaking_scale`` is
    the scale the psi sector itself would supply, used as the yardstick for the
    portal coefficient: a breaking at that scale is natural, one far above it is
    not.

    Two bounds are evaluated: the total one (domination or BBN, whichever the
    requirement says controls) and the BBN-only one, because the answer changes
    qualitatively between them and the difference must be visible.
    """
    scale_v = float(vev)
    lam = float(quartic_coupling)
    natural = float(natural_breaking_scale)
    v_h = float(higgs_vev)
    if not math.isfinite(natural) or natural <= 0.0:
        raise ValueError("natural_breaking_scale must be finite and positive")
    if not math.isfinite(v_h) or v_h <= 0.0:
        raise ValueError("higgs_vev must be finite and positive")
    if not math.isfinite(lam) or lam <= 0.0:
        raise ValueError("quartic_coupling must be finite and positive")

    cutoff_values = (
        (natural, 1.0e17, 1.0e19) if cutoffs is None else tuple(float(c) for c in cutoffs)
    )
    if any(not math.isfinite(c) or c <= 0.0 for c in cutoff_values):
        raise ValueError("cutoffs must be finite and positive")

    sigma = float(requirement["wall_tension_GeV3"])
    h_bbn = float(requirement["bbn_hubble_GeV"])
    dominating = float(requirement["wall_domination_hubble_GeV"])
    controlling = str(requirement.get("which_bound_controls", "wall_domination"))
    total_split = float(requirement["minimum_vacuum_split_GeV4"])
    bbn_split = sigma * h_bbn

    def route(split: float) -> dict[str, object]:
        epsilon = required_tilt(split, scale_v)
        critical = lam * scale_v**3
        portal = epsilon / (v_h**2 / 2.0)
        rows = []
        for mass, name in fermions:
            for temperature in temperatures:
                condensate = thermal_dirac_scalar_condensate(
                    float(mass), float(temperature), int(color_multiplicity)
                )
                if condensate <= 0.0:
                    continue
                yukawa = epsilon / condensate
                for cutoff in cutoff_values:
                    rows.append(
                        {
                            "fermion": name,
                            "mass_GeV": float(mass),
                            "temperature_GeV": float(temperature),
                            "condensate_GeV3": float(condensate),
                            "required_yukawa": float(yukawa),
                            "cutoff_GeV": float(cutoff),
                            "required_wilson": float(
                                yukawa * math.sqrt(2.0) * cutoff / v_h
                            ),
                        }
                    )
        best = min(rows, key=lambda row: row["required_wilson"]) if rows else None
        return {
            "minimum_vacuum_split_GeV4": float(split),
            "required_tilt_GeV3": float(epsilon),
            "split_scale_GeV": float(split ** 0.25),
            "tilt_over_critical_tilt": float(epsilon / critical),
            "split_over_barrier": float(split / (lam * scale_v**4 / 4.0)),
            "higgs_portal_coefficient_GeV": float(portal),
            "higgs_portal_over_natural_scale": float(portal / natural),
            "fermion_rows": rows,
            "best_fermion_route": best,
            "higgs_portal_viable": bool(portal <= natural),
            "fermion_route_viable": bool(
                best is not None and best["required_wilson"] <= 1.0
            ),
        }

    total = route(total_split)
    bbn_only = route(bbn_split)
    gap_portal = math.log10(total["higgs_portal_over_natural_scale"])
    gap_fermion = (
        math.log10(total["best_fermion_route"]["required_wilson"])
        if total["best_fermion_route"] is not None
        else float("nan")
    )
    return {
        "schema": "ptum.z2_bias_requirement_inversion",
        "schema_version": 1,
        "wall_tension_GeV3": sigma,
        "vev_GeV": scale_v,
        "natural_breaking_scale_GeV": natural,
        "higgs_vev_GeV": v_h,
        "quartic_coupling": lam,
        "controlling_bound": controlling,
        "wall_domination_hubble_GeV": dominating,
        "bbn_hubble_GeV": h_bbn,
        "total_bound": total,
        "bbn_only_bound": bbn_only,
        "portal_gap_dex": float(gap_portal),
        "fermion_gap_dex": float(gap_fermion),
        "sm_operators_can_supply_the_bias": bool(
            total["higgs_portal_viable"] or total["fermion_route_viable"]
        ),
        "fork": {
            "bbn_only_is_trivially_satisfied": bool(
                bbn_only["higgs_portal_viable"] or bbn_only["fermion_route_viable"]
            ),
            "domination_is_the_binding_requirement": controlling == "wall_domination",
            "what_decides": (
                "Whether the network dominates before BBN. It does, if the "
                "scaling estimate rho_wall = C_wall sigma H holds with an O(1) "
                "scaling coefficient (conservative benchmark C_wall = 1.0; the "
                "frozen-network A/H = 0.72 is not a measured scaling "
                "coefficient), because 3 M_Pl^2 H^2 reaches C_wall sigma H at "
                "H ~ few hundred GeV, twenty-five orders above H_BBN."
            ),
        },
        "interpretation": (
            "Comparing the required splitting with V0 suggests the bias is tiny "
            "and therefore easy; comparing it with what an operator can deliver "
            "says the opposite. The gap is eleven orders for a dimension-3 Higgs "
            "portal at the natural breaking scale and eighteen or more for the "
            "dimension-5 fermionic route at any cutoff. The model therefore needs "
            "an explicit Z2 breaking in the psi sector at the quoted level, or it "
            "has a wall-domination problem. No Wilson coefficient is derived here; "
            "the numbers are requirements that a model-building answer has to meet."
        ),
        "bias_derived_from_ptum": False,
    }
