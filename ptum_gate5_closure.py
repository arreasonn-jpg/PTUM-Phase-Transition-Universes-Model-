#!/usr/bin/env python3
"""The Gate 5 verdict as one machine-checkable object.

Every earlier step measured one thing and stated its own limitation. This module
takes those measurements as inputs and answers the only question that matters
for the gate: is it closed, and if not, exactly which criterion is blocking?

The design rule is that a criterion is satisfied by a *measurement*, never by a
default. Nothing here recomputes physics; it reads the dictionaries the other
modules return and applies thresholds that are written down next to the numbers.
That keeps the failure modes visible: if a caller passes a fabricated
``bias_inversion`` with ``sm_operators_can_supply_the_bias = True``, the verdict
flips to MET, which is the correct behaviour and is tested.

The criteria, and why each one is on the list
---------------------------------------------
``network_forms``          the variance must jump by at least a decade, which is
                           the signature that the spinodal completed rather than
                           that the field merely drifted.
``network_coarsens``       the area density must fall after formation; a flat or
                           growing area density is a random field, not a network.
``bias_bound_computed``    the wall tension and the two Hubble scales must be in
                           the requirement, so the bound is a number rather than
                           a slogan.
``disappearance_before_bbn`` the annihilation Hubble rate implied by the bound
                           must sit at least one e-fold above ``H_BBN``. This is
                           conditional on a bias of the required size existing;
                           it is not a simulation, and the check says so.
``quartic_converges``      obstruction (a): the normal-ordered quartic must stop
                           moving with the cutoff while the paired one still
                           moves.
``classical_occupation``   obstruction (b): the energy-weighted occupation must
                           exceed ten, bounding the classical-statistical error
                           at ten per cent in the modes that carry the energy.
``bias_derivable_from_sm`` obstruction (d), introduced by the bias inversion:
                           some operator at a natural coefficient must supply the
                           tilt. This is the one that fails, by ten to eighteen
                           orders of magnitude.

Obstruction (c) - a lattice demonstration of the disappearance - is not a
criterion here, because it is not achievable: the required bias is fourteen
orders below the resolvable threshold and a periodic box cannot hold
horizon-scale curvature. It is recorded as evidence in the audit instead, and
``disappearance_before_bbn`` is explicitly labelled conditional.
"""
from __future__ import annotations

import math

VERDICT_SCHEMA = "ptum.gate5_closure"
VERDICT_SCHEMA_VERSION = 1


def _check(
    satisfied: bool,
    value: object,
    criterion: str,
    evidence: str,
) -> dict[str, object]:
    return {
        "satisfied": bool(satisfied),
        "value": value,
        "criterion": criterion,
        "evidence": evidence,
    }


def gate5_closure_verdict(
    *,
    network: dict[str, object] | None,
    requirement: dict[str, object] | None,
    bias_inversion: dict[str, object] | None,
    counterterm: dict[str, object] | None,
    occupation: dict[str, object] | None,
    minimum_variance_jump: float = 10.0,
    minimum_energy_weighted_occupation: float = 10.0,
    minimum_efolds_before_bbn: float = 1.0,
) -> dict[str, object]:
    """Assemble the Gate 5 verdict from the measured pieces.

    Any piece may be ``None``; the corresponding criterion is then reported as
    unsatisfied with ``"not measured"`` as its evidence, which is the honest
    outcome for a missing measurement and is deliberately not treated as a pass.
    """
    for name, value in (
        ("minimum_variance_jump", minimum_variance_jump),
        ("minimum_energy_weighted_occupation", minimum_energy_weighted_occupation),
        ("minimum_efolds_before_bbn", minimum_efolds_before_bbn),
    ):
        number = float(value)
        if not math.isfinite(number) or number <= 0.0:
            raise ValueError(f"{name} must be finite and positive")

    checks: dict[str, dict[str, object]] = {}

    # (1) formation
    if network is None:
        checks["network_forms"] = _check(
            False, None, "variance jump >= 10", "not measured"
        )
    else:
        jump = float(network["variance_jump"])
        checks["network_forms"] = _check(
            jump >= float(minimum_variance_jump),
            jump,
            f"variance jump >= {float(minimum_variance_jump):.0f}",
            (
                "the volume-averaged variance leaves the vacuum value and reaches "
                "the broken-phase value, so the transition completed on the grid"
            ),
        )

    # (2) coarsening
    if network is None:
        checks["network_coarsens"] = _check(
            False, None, "area density falls after formation", "not measured"
        )
    else:
        index = float(network["coarsening_index"])
        checks["network_coarsens"] = _check(
            math.isfinite(index) and index < 0.0,
            index,
            "area density falls after formation",
            "logarithmic slope of the coarea area density after formation",
        )

    # (3) the bound itself
    keys = ("wall_tension_GeV3", "bbn_hubble_GeV", "wall_domination_hubble_GeV")
    if requirement is None:
        checks["bias_bound_computed"] = _check(
            False, None, "tension and both Hubble scales present", "not measured"
        )
    else:
        present = all(key in requirement for key in keys)
        checks["bias_bound_computed"] = _check(
            present,
            (
                {
                    "wall_tension_GeV3": float(requirement["wall_tension_GeV3"]),
                    "which_bound_controls": requirement.get("which_bound_controls"),
                    "minimum_split_over_V0": requirement.get("minimum_split_over_V0"),
                }
                if present else None
            ),
            "tension and both Hubble scales present",
            "DeltaV >= sigma max(H_BBN, H_dom) with sigma and C_wall measured",
        )

    # (4) disappearance before BBN, conditional on the bias existing
    annihilation = None
    if requirement is not None and all(key in requirement for key in keys):
        sigma = float(requirement["wall_tension_GeV3"])
        h_bbn = float(requirement["bbn_hubble_GeV"])
        split = float(requirement.get("minimum_vacuum_split_GeV4", float("nan")))
        if math.isfinite(split) and sigma > 0.0 and split > 0.0:
            h_ann = split / sigma
            e_folds = math.log(h_ann / h_bbn)
            annihilation = {
                "hubble_at_annihilation_GeV": float(h_ann),
                "efolds_before_bbn": float(e_folds),
            }
            checks["disappearance_before_bbn"] = _check(
                e_folds >= float(minimum_efolds_before_bbn),
                annihilation,
                f"annihilation at least {float(minimum_efolds_before_bbn):.1f} e-folds above H_BBN",
                (
                    "implied by the bound if a bias of the required size exists; "
                    "the disappearance itself is not simulated, because the "
                    "required bias is far below what a box of this size resolves"
                ),
            )
        else:
            checks["disappearance_before_bbn"] = _check(
                False, None, "annihilation above H_BBN", "required split not supplied"
            )
    else:
        checks["disappearance_before_bbn"] = _check(
            False, None, "annihilation above H_BBN", "not measured"
        )

    # (5) obstruction (a)
    if counterterm is None:
        checks["quartic_converges"] = _check(
            False, None, "normal-ordered quartic stops moving with the cutoff",
            "not measured",
        )
    else:
        closes = bool(counterterm["counterterm_closes_the_quartic"])
        checks["quartic_converges"] = _check(
            closes,
            {
                "paired_slope": float(counterterm["paired_slope_in_cutoff"]),
                "normal_ordered_slope": float(
                    counterterm["normal_ordered_slope_in_cutoff"]
                ),
                "residual_spread": float(counterterm["normal_ordered_residual_spread"]),
            },
            "normal-ordered quartic stops moving with the cutoff",
            "normal ordering against the measured vacuum variance, no fitted coefficient",
        )

    # (6) obstruction (b)
    if occupation is None:
        checks["classical_occupation"] = _check(
            False, None, "energy-weighted occupation above the threshold",
            "not measured",
        )
    else:
        weighted = float(occupation["occupation_energy_weighted_at_closure"])
        checks["classical_occupation"] = _check(
            weighted >= float(minimum_energy_weighted_occupation),
            {
                "energy_weighted_occupation": weighted,
                "number_weighted_occupation": float(
                    occupation["occupation_number_weighted_at_closure"]
                ),
                "band_fraction_with_n_at_least_one": float(
                    occupation["band_fraction_with_n_at_least_one"]
                ),
            },
            f"energy-weighted occupation >= {float(minimum_energy_weighted_occupation):.0f}",
            (
                "the modes that carry the energy are populated; the "
                "classical-statistical error there is 1/n"
            ),
        )

    # (7) obstruction (d), the decisive one
    if bias_inversion is None:
        checks["bias_derivable_from_sm"] = _check(
            False, None, "a natural coefficient supplies the tilt", "not measured"
        )
    else:
        can = bool(bias_inversion["sm_operators_can_supply_the_bias"])
        checks["bias_derivable_from_sm"] = _check(
            can,
            {
                "portal_gap_dex": float(bias_inversion["portal_gap_dex"]),
                "fermion_gap_dex": float(bias_inversion["fermion_gap_dex"]),
                "controlling_bound": bias_inversion["controlling_bound"],
            },
            "a natural coefficient supplies the tilt",
            (
                "the required tilt is compared with what the dimension-3 portal "
                "and the dimension-5 fermion-Higgs operator deliver at natural "
                "coefficients; the gaps are in dex"
            ),
        )

    blocking = [name for name, check in checks.items() if not check["satisfied"]]
    closed = not blocking
    return {
        "schema": VERDICT_SCHEMA,
        "schema_version": VERDICT_SCHEMA_VERSION,
        "criteria": checks,
        "criteria_count": len(checks),
        "satisfied_count": len(checks) - len(blocking),
        "blocking_criteria": blocking,
        "closed": bool(closed),
        "verdict": "MET" if closed else "NOT MET",
        "conditional_items": [
            name for name in checks
            if name == "disappearance_before_bbn"
        ],
        "summary": (
            "Gate 5 is MET: every criterion is satisfied by a measurement."
            if closed else
            "Gate 5 is NOT MET. Blocking: "
            + ", ".join(blocking)
            + ". The disappearance criterion is conditional on a bias existing at "
            "the required size and is not simulated; the bias-derivability "
            "criterion is the one the SM operator inventory fails."
        ),
        "maturity_unchanged": True,
    }
