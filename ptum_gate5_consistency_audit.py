#!/usr/bin/env python3
"""One VEV, one Delta V, one sigma: the Gate 5 analytic closure, audited.

Why this module exists
----------------------
The 17 December 2026 re-review asked for a consistency audit before any further
Gate 5 work builds on the analytic numbers: ``H_ann = 295.2 GeV`` and
``H_dom = 528.2 GeV`` were quoted in the acceptance documents from *different*
VEV references (the analytic broken-phase ``v = 3.1623e13 GeV`` for the first,
the measured 16^3 network VEV ``v = 3.1587e13 GeV`` for the second), and the two
code paths did not even share one definition of ``H_ann``:
``ptum_domain_wall_bias`` used ``H_ann = DeltaV/sigma`` while
``ptum_explicit_breaking.bbn_condition`` used ``H_ann = DeltaV/(C_wall sigma)``
— identical only at the benchmark ``C_wall = 1.0``.

The canonical conventions, used everywhere below
-------------------------------------------------
* ``sigma   = (2 sqrt(2 lambda)/3) v^3``        (planar thin-wall tension)
* ``DeltaV  = 2 epsilon v``                     (small-bias tilt of the double
  well; its inverse is ``epsilon = DeltaV/(2 v)``, so ``DeltaV_min`` [GeV^4]
  and the required tilt ``epsilon_psi,min`` [GeV^3] are never the same
  quantity)
* ``H_ann   = xi * DeltaV / sigma`` with ``xi = 1`` assumed — this is a
  *reference analytic estimate*, not an identity: it follows from
  ``P_bias ~ DeltaV`` against ``P_tension ~ sigma/R`` at the characteristic
  curvature ``R = xi/H`` of the network. The curvature parameter ``xi`` is
  not ``C_wall`` (which enters the wall density only) and stays assumed at
  ``xi = 1`` until real network dynamics is validated.
* ``H_dom   = C_wall sigma / (3 M_Pl^2)``       (wall density reaches critical)
* ``DeltaV_min = sigma max(H_BBN, H_dom)``      (annihilate before BBN *and*
  before the network dominates; the domination bound is the stronger of the
  two and controls at the benchmark inputs)
* ``required tilt = DeltaV_min / (2 v)``

Every number this module reports is computed from exactly one VEV, one
``DeltaV`` and one ``sigma`` per reference row, and the same numbers are then
re-derived through three separate call paths (``ptum_domain_wall_bias``,
``ptum_explicit_breaking``, ``ptum_wall_network``) which must agree. All three
encode the *same* analytic ansatz, so their agreement proves software and
accounting consistency — it is not independent physical validation of the
estimate.

What it does NOT do
-------------------
It does not simulate a network, derive the tilt, measure ``C_wall``, or fix
``xi``: the coefficient stays the conservative ``1.0`` benchmark unless a
caller supplies a measured scaling value, and the policy flags say so.
"""
from __future__ import annotations

import json
import math

from ptum_domain_wall_bias import quartic_wall_bias_audit
from ptum_explicit_breaking import bbn_condition
from ptum_task1_simulation import M_PL, PTUMParameters
from ptum_wall_network import HUBBLE_BBN_GEV, bbn_bias_requirement

CONSISTENCY_SCHEMA = "ptum.gate5_consistency_audit"
CONSISTENCY_SCHEMA_VERSION = 1

# sigma implied by the measured 16^3 network VEV, as recorded in
# reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md and
# PTUM_10_OF_10_ACCEPTANCE.md (the row that produced H_dom = 528.2 GeV and
# J_min = 7.856e28 GeV^3 at C_wall = 1.0). Kept as a single recorded sigma so
# the implied VEV is derived rather than typed in twice.
RECORDED_MEASURED_16CUBE_SIGMA_GEV3 = 9.396e39

# The two quoted historical numbers, with the reference each was evaluated at.
QUOTED_H_ANN_GEV = 295.2    # analytic broken-phase VEV, declared tilt
QUOTED_H_DOM_GEV = 528.2    # measured 16^3 VEV, C_wall = 1.0

# The old explicit-breaking formula divided H_ann by C_wall; these are the
# coefficients the divergence has to be shown across (retracted 0.72, the
# benchmark 1.0, and an over-correction above 1).
LEGACY_C_WALL_CHECKED = (0.72, 1.0, 2.0)


def _positive(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return number


def _row(
    name: str,
    *,
    vev: float,
    epsilon: float,
    quartic_coupling: float,
    c_wall: float,
    hubble_bbn: float,
) -> dict[str, object]:
    """Compute every analytic quantity at exactly one VEV/sigma/DeltaV."""
    sigma = 2.0 * math.sqrt(2.0 * quartic_coupling) * vev**3 / 3.0
    delta_v = 2.0 * epsilon * vev
    h_ann = delta_v / sigma
    h_dom = c_wall * sigma / (3.0 * M_PL**2)
    controlling = "wall_domination" if h_dom > hubble_bbn else "bbn"
    delta_v_min = sigma * max(hubble_bbn, h_dom)
    required_tilt = delta_v_min / (2.0 * vev)
    return {
        "name": name,
        "vev_GeV": float(vev),
        "sigma_GeV3": float(sigma),
        "delta_v_GeV4": float(delta_v),
        "h_ann_GeV": float(h_ann),
        "h_dom_GeV": float(h_dom),
        "delta_v_min_GeV4": float(delta_v_min),
        "required_tilt_GeV3": float(required_tilt),
        "which_bound_controls": controlling,
        "efolds_above_bbn_at_declared_tilt": float(math.log(h_ann / hubble_bbn)),
    }


def gate5_consistency_audit(
    params: PTUMParameters,
    *,
    epsilon: float,
    vev: float | None = None,
    quartic_coupling: float | None = None,
    c_wall: float = 1.0,
    hubble_bbn: float = HUBBLE_BBN_GEV,
) -> dict[str, object]:
    """Recompute the Gate 5 analytic closure at a single VEV/ΔV/σ.

    ``vev`` defaults to the analytic broken-phase value ``m_psi/sqrt(lambda)``
    used by the declared-tilt audits; ``quartic_coupling`` defaults to
    ``params.lambda_psi``. The primary row is computed once and then
    cross-checked through all three independent code paths at the same inputs.
    Two reference rows (analytic and the recorded measured-16^3 sigma) are
    reported side by side so the historical ``295.2``/``528.2`` pair can be
    reconciled without mixing references.
    """
    tilt = _positive("epsilon", epsilon)
    lam = (
        _positive("quartic_coupling", quartic_coupling)
        if quartic_coupling is not None
        else _positive("quartic_coupling", params.lambda_psi)
    )
    coefficient = _positive("c_wall", c_wall)
    h_bbn = _positive("hubble_bbn", hubble_bbn)
    primary_vev = (
        _positive("vev", vev)
        if vev is not None
        else _positive("vev", float(params.m_psi) / math.sqrt(lam))
    )

    primary = _row(
        "single_reference",
        vev=primary_vev,
        epsilon=tilt,
        quartic_coupling=lam,
        c_wall=coefficient,
        hubble_bbn=h_bbn,
    )

    # --- cross-check 1: the conditional thin-wall audit -------------------
    wall_bias = quartic_wall_bias_audit(
        quartic_coupling=lam,
        vev=primary_vev,
        linear_bias=tilt,
        reduced_planck_mass=M_PL,
        hubble_bbn=h_bbn,
        wall_density_coefficient=coefficient,
    )
    wall_bias_agrees = all(
        math.isclose(a, b, rel_tol=1.0e-9)
        for a, b in (
            (wall_bias["annihilation_hubble_estimate"], primary["h_ann_GeV"]),
            (wall_bias["wall_domination_hubble_estimate"], primary["h_dom_GeV"]),
            (
                wall_bias["minimum_bias_energy_for_bbn_and_no_domination"],
                primary["delta_v_min_GeV4"],
            ),
            (
                wall_bias["minimum_linear_source_magnitude"],
                primary["required_tilt_GeV3"],
            ),
        )
    )

    # --- cross-check 2: the declared-breaking audit (canonical H_ann) -----
    breaking = bbn_condition(
        params, epsilon=tilt, vev=primary_vev, quartic_coupling=lam,
        hubble_bbn=h_bbn,
    )
    breaking_agrees = math.isclose(
        breaking["hubble_at_annihilation_GeV"], primary["h_ann_GeV"], rel_tol=1.0e-9
    )

    # --- cross-check 3: the wall-network requirement path ----------------
    # A minimal network record at the same VEV; the coefficient is supplied
    # explicitly so no scaling measurement is implied.
    network = {
        "vev_GeV": primary_vev,
        "C_wall_is_a_scaling_coefficient": False,
        "network_coefficient_C_wall": coefficient,
    }
    requirement = bbn_bias_requirement(
        params, network, hubble_bbn=h_bbn, wall_density_coefficient=coefficient
    )
    requirement_agrees = all(
        math.isclose(a, b, rel_tol=1.0e-9)
        for a, b in (
            (requirement["wall_tension_GeV3"], primary["sigma_GeV3"]),
            (requirement["wall_domination_hubble_GeV"], primary["h_dom_GeV"]),
            (requirement["minimum_vacuum_split_GeV4"], primary["delta_v_min_GeV4"]),
            (requirement["minimum_linear_source_GeV3"], primary["required_tilt_GeV3"]),
        )
    )

    # --- reference rows: each self-consistent, never mixed ----------------
    analytic_vev = float(params.m_psi) / math.sqrt(lam)
    measured_vev = (
        3.0 * RECORDED_MEASURED_16CUBE_SIGMA_GEV3
        / (2.0 * math.sqrt(2.0 * lam))
    ) ** (1.0 / 3.0)
    reference_rows = [
        _row(
            "analytic_broken_phase_vev",
            vev=analytic_vev,
            epsilon=tilt,
            quartic_coupling=lam,
            c_wall=coefficient,
            hubble_bbn=h_bbn,
        ),
        _row(
            "measured_16cube_recorded_sigma",
            vev=measured_vev,
            epsilon=tilt,
            quartic_coupling=lam,
            c_wall=coefficient,
            hubble_bbn=h_bbn,
        ),
    ]
    analytic_row, measured_row = reference_rows

    # --- legacy convention divergence (the bug this audit closes) ---------
    legacy_rows = []
    for legacy_c in LEGACY_C_WALL_CHECKED:
        legacy_h_ann = tilt * 2.0 * analytic_vev / (
            legacy_c * analytic_row["sigma_GeV3"]
        )
        legacy_rows.append(
            {
                "c_wall": legacy_c,
                "legacy_h_ann_GeV": float(legacy_h_ann),
                "canonical_h_ann_GeV": float(analytic_row["h_ann_GeV"]),
                "legacy_over_canonical": float(
                    legacy_h_ann / analytic_row["h_ann_GeV"]
                ),
                "formulas_agree": bool(
                    math.isclose(
                        legacy_h_ann, analytic_row["h_ann_GeV"], rel_tol=1.0e-12
                    )
                ),
            }
        )

    declared_beats_bbn = bool(primary["h_ann_GeV"] > h_bbn)
    declared_beats_domination = bool(
        tilt >= primary["required_tilt_GeV3"] * (1.0 - 1.0e-12)
    )

    return {
        "schema": CONSISTENCY_SCHEMA,
        "schema_version": CONSISTENCY_SCHEMA_VERSION,
        "conventions": {
            "sigma": "(2 sqrt(2 lambda)/3) v^3",
            "delta_v": "2 epsilon v (small bias); inverse epsilon = DeltaV/(2 v)",
            "epsilon_to_delta_v_identity": (
                "DeltaV_min [GeV^4] and the required tilt epsilon_psi,min "
                "[GeV^3] are different quantities related only by "
                "epsilon_psi,min = DeltaV_min / (2 v)"
            ),
            "H_ann": (
                "xi * DeltaV / sigma with xi = 1 assumed: a reference "
                "analytic estimate from P_bias ~ DeltaV vs P_tension ~ "
                "sigma/R at R = xi/H, not an identity; xi is the network "
                "curvature parameter and is NOT C_wall"
            ),
            "xi_curvature_parameter_assumed": 1.0,
            "H_dom": "C_wall sigma / (3 M_Pl^2)",
            "delta_v_min": "sigma max(H_BBN, H_dom)",
            "required_tilt": "delta_v_min / (2 v)",
            "condition_hierarchy": (
                "annihilation before BBN is necessary; annihilation before "
                "wall domination is stronger and is the binding condition "
                "at the benchmark inputs (H_ann < H_dom at the declared "
                "tilt, so the domination problem persists there)"
            ),
            "single_vev_per_row": True,
        },
        "inputs": {
            "tilt_GeV3": tilt,
            "quartic_coupling": lam,
            "primary_vev_reference": "analytic broken-phase m_psi/sqrt(lambda)"
            if vev is None
            else "caller supplied",
            "primary_vev_GeV": primary_vev,
            "c_wall": coefficient,
            "c_wall_is_a_measured_scaling_coefficient": False,
            "hubble_bbn_GeV": h_bbn,
        },
        "primary": {
            **primary,
            "declared_tilt_beats_bbn": declared_beats_bbn,
            "declared_tilt_beats_domination": declared_beats_domination,
            "tilt_over_required_tilt": float(
                tilt / primary["required_tilt_GeV3"]
            ),
        },
        "cross_checks": {
            "domain_wall_bias": {
                "h_ann_GeV": float(wall_bias["annihilation_hubble_estimate"]),
                "h_dom_GeV": float(wall_bias["wall_domination_hubble_estimate"]),
                "delta_v_min_GeV4": float(
                    wall_bias["minimum_bias_energy_for_bbn_and_no_domination"]
                ),
                "required_tilt_GeV3": float(
                    wall_bias["minimum_linear_source_magnitude"]
                ),
                "agrees": bool(wall_bias_agrees),
            },
            "explicit_breaking": {
                "h_ann_GeV": float(breaking["hubble_at_annihilation_GeV"]),
                "agrees": bool(breaking_agrees),
            },
            "wall_network_requirement": {
                "sigma_GeV3": float(requirement["wall_tension_GeV3"]),
                "h_dom_GeV": float(requirement["wall_domination_hubble_GeV"]),
                "delta_v_min_GeV4": float(
                    requirement["minimum_vacuum_split_GeV4"]
                ),
                "required_tilt_GeV3": float(
                    requirement["minimum_linear_source_GeV3"]
                ),
                "agrees": bool(requirement_agrees),
            },
            "all_agree": bool(
                wall_bias_agrees and breaking_agrees and requirement_agrees
            ),
        },
        "reference_rows": reference_rows,
        "historical_reconciliation": {
            "quoted_h_ann_GeV": QUOTED_H_ANN_GEV,
            "quoted_h_ann_recomputed_at_analytic_vev_GeV": float(
                analytic_row["h_ann_GeV"]
            ),
            "quoted_h_ann_relative_error": float(
                abs(analytic_row["h_ann_GeV"] - QUOTED_H_ANN_GEV)
                / QUOTED_H_ANN_GEV
            ),
            "quoted_h_dom_GeV": QUOTED_H_DOM_GEV,
            "quoted_h_dom_recomputed_at_measured_vev_GeV": float(
                measured_row["h_dom_GeV"]
            ),
            "quoted_h_dom_relative_error": float(
                abs(measured_row["h_dom_GeV"] - QUOTED_H_DOM_GEV)
                / QUOTED_H_DOM_GEV
            ),
            "single_reference_pairs": {
                "analytic_vev": {
                    "h_ann_GeV": float(analytic_row["h_ann_GeV"]),
                    "h_dom_GeV": float(analytic_row["h_dom_GeV"]),
                },
                "measured_vev": {
                    "h_ann_GeV": float(measured_row["h_ann_GeV"]),
                    "h_dom_GeV": float(measured_row["h_dom_GeV"]),
                },
            },
            "note": (
                "295.2 GeV and 528.2 GeV are different quantities (H_ann vs "
                "H_dom) evaluated at different VEV references (3.1623e13 "
                "analytic vs 3.1587e13 measured). Within either single "
                "reference both recompute together: H_ann < H_dom, so the "
                "domination bound controls. Comparisons must stay inside one "
                "reference row."
            ),
        },
        "legacy_convention_divergence": {
            "legacy_formula": "H_ann = DeltaV/(C_wall sigma) "
            "(ptum_explicit_breaking.bbn_condition, pre-2026-12-18)",
            "canonical_formula": "H_ann = DeltaV/sigma",
            "checked_c_wall": list(LEGACY_C_WALL_CHECKED),
            "rows": legacy_rows,
            "agrees_only_at_c_wall_1": True,
            "current_bbn_condition_is_canonical": bool(breaking_agrees),
        },
        "policy": {
            "physical_bias_derived_from_ptum": False,
            "network_dynamics_simulated": False,
            "c_wall_measured_as_scaling_coefficient": False,
            "xi_measured_from_network_dynamics": False,
            "single_vev_delta_v_sigma_used_per_row": True,
            "three_path_agreement_is_software_accounting_consistency_only": True,
        },
        "interpretation": (
            "At the declared tilt the walls annihilate far above H_BBN but "
            "below H_dom, so the necessary BBN condition is met while the "
            "stronger domination condition is not: the domination problem "
            "persists until a larger tilt or a validated network dynamics "
            "changes the estimate. The three-path agreement certifies the "
            "bookkeeping (one VEV, one DeltaV, one sigma, one conversion), "
            "not the physics of the R = xi/H assumption."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epsilon", type=float, default=4.4e28)
    parser.add_argument("--vev", type=float, default=None)
    parser.add_argument("--quartic-coupling", type=float, default=None)
    parser.add_argument("--c-wall", type=float, default=1.0)
    parser.add_argument("--output", default=None)
    args = parser.parse_args(argv)
    audit = gate5_consistency_audit(
        PTUMParameters(),
        epsilon=args.epsilon,
        vev=args.vev,
        quartic_coupling=args.quartic_coupling,
        c_wall=args.c_wall,
    )
    rendered = json.dumps(audit, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered)
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
