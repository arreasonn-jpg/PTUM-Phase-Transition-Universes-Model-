#!/usr/bin/env python3
"""The Gate 5 verdict as one object, with a vocabulary that separates claims.

A boolean is too coarse for this gate. "The computation ran" is not "the
numerical criterion was met" and neither is "the physical claim is proven", so
each criterion carries a status from a fixed vocabulary and the gate closes only
if none of them blocks:

``PASS``              measured, criterion met, and the measurement settles the
                      question it was asked about.
``PROVISIONAL_PASS``  measured and consistent, but the measurement is necessary
                      rather than sufficient for the physical statement.
``CONDITIONAL``       an analytic consequence of an input, correct if the input
                      exists, not a demonstration.
``NOT_VALIDATED``     attempted, not established. Recorded with the attempt.
``FAIL``              the mechanism as stated does not work; the number is the
                      failure.
``DECLARED``          not evidence at all: a phenomenological input the model now
                      carries openly.
``NOT_MEASURED``      absent. Never treated as a pass.

The current claim and the original one are tracked separately
-------------------------------------------------------------
PTUM now contains an explicit Z2 breaking with a free coefficient, so the gate
that asks "is the breaking derived from the dimension-5 operator" and the gate
that asks "does the network disappear before BBN, given the declared breaking"
are different gates. Both are reported: ``blocks_current_claim`` and
``blocks_original_claim``. The SM-derivation failure stops blocking the current
claim only because the claim was weakened, and the object says so instead of
quietly dropping the row.

Gate 5 is MET only when nothing blocks the current claim.
"""
from __future__ import annotations

import math

VERDICT_SCHEMA = "ptum.gate5_closure"
VERDICT_SCHEMA_VERSION = 3

STATUSES = (
    "PASS",
    "PROVISIONAL_PASS",
    "CONDITIONAL",
    "NOT_VALIDATED",
    "FAIL",
    "DECLARED",
    "NOT_MEASURED",
)
BLOCKING_STATUSES = ("CONDITIONAL", "NOT_VALIDATED", "FAIL", "NOT_MEASURED")
SATISFIED_STATUSES = ("PASS", "PROVISIONAL_PASS", "DECLARED")


def _check(
    status: str,
    value: object,
    criterion: str,
    evidence: str,
    *,
    blocks_current_claim: bool | None = None,
    blocks_original_claim: bool | None = None,
) -> dict[str, object]:
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")
    blocks = status in BLOCKING_STATUSES
    return {
        "status": status,
        "satisfied": status in SATISFIED_STATUSES,
        "blocks_current_claim": (
            blocks if blocks_current_claim is None else bool(blocks_current_claim)
        ),
        "blocks_original_claim": (
            blocks if blocks_original_claim is None else bool(blocks_original_claim)
        ),
        "value": value,
        "criterion": criterion,
        "evidence": evidence,
    }


def gate5_closure_verdict(
    *,
    network: dict[str, object] | None,
    requirement: dict[str, object] | None,
    counterterm: dict[str, object] | None,
    occupation: dict[str, object] | None,
    bias_inversion: dict[str, object] | None = None,
    breaking: dict[str, object] | None = None,
    annihilation: dict[str, object] | None = None,
    minimum_variance_jump: float = 10.0,
    minimum_energy_share_above_ten: float = 0.9,
    minimum_efolds_before_bbn: float = 1.0,
) -> dict[str, object]:
    """Assemble the Gate 5 verdict from the measured pieces.

    ``breaking`` is the audit returned by
    :func:`ptum_explicit_breaking.explicit_breaking_audit`; when it is supplied the
    model is understood to carry the declared tilt and the SM-derivation failure is
    recorded as the reason the claim changed rather than as a live blocker.

    ``annihilation`` is the result of an experiment that watched a formed network
    disappear. It is absent by default because no such experiment exists in this
    repository, and its absence is reported as ``NOT_VALIDATED`` rather than
    assumed away. Supplying it is what would let the gate close.
    """
    for name, value in (
        ("minimum_variance_jump", minimum_variance_jump),
        ("minimum_energy_share_above_ten", minimum_energy_share_above_ten),
        ("minimum_efolds_before_bbn", minimum_efolds_before_bbn),
    ):
        number = float(value)
        if not math.isfinite(number) or number <= 0.0:
            raise ValueError(f"{name} must be finite and positive")

    claim_changed = breaking is not None
    # An experiment that watched a formed network vanish does two things at once:
    # it validates the annihilation criterion, and it confirms the analytic
    # estimate that criterion was predicted from. Neither is true when it is absent.
    experiment_validates = annihilation is not None and bool(
        annihilation.get("network_vanished", False)
    )
    checks: dict[str, dict[str, object]] = {}

    # (1) formation and (2) coarsening: real measurements of the lattice state.
    if network is None:
        checks["network_forms"] = _check(
            "NOT_MEASURED", None, "variance jump >= 10", "not measured"
        )
        checks["network_coarsens"] = _check(
            "NOT_MEASURED", None, "area density falls after formation", "not measured"
        )
    else:
        jump = float(network["variance_jump"])
        checks["network_forms"] = _check(
            "PASS" if jump >= float(minimum_variance_jump) else "FAIL",
            jump,
            f"variance jump >= {float(minimum_variance_jump):.0f}",
            "the volume-averaged variance leaves the vacuum and reaches the broken phase",
        )
        index = float(network["coarsening_index"])
        diagnostics = network.get("coarsening_diagnostics", {})
        topo = diagnostics.get("topology", {})
        spec = diagnostics.get("structure_factor", {})
        raw_coarsens = bool(diagnostics.get("coarsening_detected", False))
        frozen_flag = bool(diagnostics.get("sign_structure_frozen", False))
        translation_flag = bool(diagnostics.get("wall_translation_detected", False))
        regime = diagnostics.get("network_regime", network.get("network_regime"))
        # Fail-closed guard: frozen or purely translating histories cannot pass
        # coarsening even if a caller flips coarsening_detected in isolation.
        coarsens = bool(
            raw_coarsens
            and not frozen_flag
            and not translation_flag
            and regime == "coarsening"
        )
        checks["network_coarsens"] = _check(
            "PASS" if coarsens else "FAIL",
            {
                "coarsening_index": index,
                "network_regime": regime,
                "area_slope": diagnostics.get("area_slope"),
                "expansion_exponent": diagnostics.get("expansion_exponent"),
                "scaled_area_slope": diagnostics.get("scaled_area_slope"),
                "sign_structure_frozen": diagnostics.get("sign_structure_frozen"),
                "sign_mask_frozen": diagnostics.get("sign_mask_frozen"),
                "sign_mask_hamming_max": diagnostics.get("sign_mask_hamming_max"),
                "wall_translation_detected": diagnostics.get("wall_translation_detected"),
                "domain_count_first": topo.get("domain_count_first"),
                "domain_count_last": topo.get("domain_count_last"),
                "euler_characteristic_abs_drift": topo.get(
                    "euler_characteristic_abs_drift"
                ),
                "topology_changed": topo.get("topology_changed"),
                "k_peak_mode_index_first": spec.get("k_peak_mode_index_first"),
                "k_peak_mode_index_last": spec.get("k_peak_mode_index_last"),
                "k_mean_relative_change": spec.get("k_mean_relative_change"),
                "correlation_length_ratio": spec.get("correlation_length_ratio"),
                "autocorr_length_ratio": spec.get("autocorr_length_ratio"),
                "spectrum_l1_drift": spec.get("spectrum_l1_drift"),
            },
            "domain count falls and independent 3D topology/spectral diagnostics confirm coarsening",
            (
                "a negative area slope is not coarsening on its own: it must "
                "survive scaling by the expansion and be confirmed by 3D sign-mask, "
                "periodic connected-component, Euler-characteristic, and structure-factor "
                "diagnostics. A frozen or rigidly translating network does not coarsen"
                if not coarsens else
                "the scaled area falls and independent 3D topological/spectral "
                "diagnostics confirm domain growth or merging"
            ),
        )

    # (3) the bound, as numbers rather than a slogan.
    keys = ("wall_tension_GeV3", "bbn_hubble_GeV", "wall_domination_hubble_GeV")
    have_bound = requirement is not None and all(key in requirement for key in keys)
    if have_bound:
        checks["bias_bound_computed"] = _check(
            "PASS",
            {
                "wall_tension_GeV3": float(requirement["wall_tension_GeV3"]),
                "which_bound_controls": requirement.get("which_bound_controls"),
                "minimum_split_over_V0": requirement.get("minimum_split_over_V0"),
                "wall_density_coefficient": requirement.get("wall_density_coefficient"),
                "coefficient_source": requirement.get("coefficient_source"),
            },
            "tension and both Hubble scales present",
            "DeltaV >= sigma max(H_BBN, H_dom) with sigma from measured VEV and C_wall from scaling measurement or conservative 1.0 benchmark",
        )
    else:
        checks["bias_bound_computed"] = _check(
            "NOT_MEASURED", None, "tension and both Hubble scales present", "not measured"
        )

    # (4) the analytic disappearance: conditional by construction, never a proof.
    if have_bound:
        sigma = float(requirement["wall_tension_GeV3"])
        h_bbn = float(requirement["bbn_hubble_GeV"])
        if breaking is not None:
            h_ann = float(breaking["bbn"]["hubble_at_annihilation_GeV"])
            source = "the declared tilt: H_ann = DeltaV/sigma"
        else:
            split = float(requirement.get("minimum_vacuum_split_GeV4", float("nan")))
            h_ann = split / sigma if math.isfinite(split) and split > 0.0 else float("nan")
            source = "the required splitting"
        if math.isfinite(h_ann) and h_ann > 0.0:
            e_folds = math.log(h_ann / h_bbn)
            status = (
                "PASS" if experiment_validates and e_folds >= float(minimum_efolds_before_bbn)
                else "CONDITIONAL" if e_folds >= float(minimum_efolds_before_bbn)
                else "FAIL"
            )
            checks["conditional_analytic_disappearance_before_bbn"] = _check(
                status,
                {
                    "hubble_at_annihilation_GeV": float(h_ann),
                    "efolds_before_bbn": float(e_folds),
                    "source": source,
                },
                f"annihilation at least {float(minimum_efolds_before_bbn):.1f} e-folds above H_BBN",
                (
                    "the analytic estimate is confirmed by the supplied "
                    "experiment"
                    if status == "PASS" else
                    "analytic consequence of the tilt; the network's actual "
                    "disappearance is not simulated, so this cannot close the gate"
                ),
                blocks_current_claim=(False if status == "PASS" else None),
                blocks_original_claim=(False if status == "PASS" else None),
            )
        else:
            checks["conditional_analytic_disappearance_before_bbn"] = _check(
                "FAIL", None, "annihilation above H_BBN", "no usable splitting"
            )
    else:
        checks["conditional_analytic_disappearance_before_bbn"] = _check(
            "NOT_MEASURED", None, "annihilation above H_BBN", "not measured"
        )

    # (5) obstruction (a): consistent, but normal ordering is not a renormalization.
    if counterterm is None:
        checks["quartic_normal_ordering"] = _check(
            "NOT_MEASURED", None, "normal-ordered quartic stops moving with the cutoff",
            "not measured",
        )
    else:
        closes = bool(counterterm["counterterm_closes_the_quartic"])
        checks["quartic_normal_ordering"] = _check(
            "PROVISIONAL_PASS" if closes else "FAIL",
            {
                "paired_slope": float(counterterm["paired_slope_in_cutoff"]),
                "normal_ordered_slope": float(counterterm["normal_ordered_slope_in_cutoff"]),
                "chi_squared_per_dof": float(
                    counterterm.get("normal_ordered_chi_squared_per_dof", float("nan"))
                ),
                "residual_spread": float(counterterm["normal_ordered_residual_spread"]),
            },
            "normal-ordered quartic stops moving with the cutoff",
            (
                "the tadpole divergence is removed and the residual is cutoff "
                "independent; this is not a proof of renormalizability, since "
                "scheme dependence and the interacting time-dependent case are "
                "untouched"
            ),
        )

    # (6) obstruction (b): the distribution, not the mean, is the evidence.
    if occupation is None:
        checks["energy_weighted_classicality"] = _check(
            "NOT_MEASURED", None, "most of the energy in classical modes", "not measured"
        )
    else:
        distribution = occupation.get("occupation_distribution", {})
        at_closure = distribution.get("at_closure", {})
        shares = at_closure.get("energy_share_above", {})
        share = float(shares.get("n_gt_10", float("nan")))
        measured = bool(at_closure.get("defined", False)) and math.isfinite(share)
        checks["energy_weighted_classicality"] = _check(
            "PROVISIONAL_PASS" if measured and share >= float(minimum_energy_share_above_ten) else "NOT_MEASURED",
            {
                "energy_share_above_ten": share,
                "energy_share_above_one": float(shares.get("n_gt_1", float("nan"))),
                "median_occupation": float(at_closure.get("median", float("nan"))),
                "uv_spectral_slope": float(at_closure.get("spectral_slope_uv", float("nan"))),
                "energy_weighted_mean": float(
                    occupation.get("occupation_energy_weighted_at_closure", float("nan"))
                ),
            },
            f"energy share in modes with n_k > 10 >= {float(minimum_energy_share_above_ten):.2f}",
            (
                "the mean occupation is not the evidence; the energy share above a "
                "threshold is. Provisional because mode mixing and rescattering "
                "are not included, so 1/n is an indicator and not an error bound"
            ),
        )

    # (7) obstruction (c): attempted twice, not established - unless an
    # experiment that actually watched the disappearance is supplied.
    if annihilation is not None:
        vanished = bool(annihilation.get("network_vanished", False))
        checks["wall_annihilation_under_bias"] = _check(
            "PASS" if vanished else "FAIL",
            {
                "network_vanished": vanished,
                "method": annihilation.get("method"),
                "bias_over_mu3": annihilation.get("bias_over_mu3"),
                "required_bias_over_mu3": annihilation.get("required_bias_over_mu3"),
            },
            "a formed network is seen to disappear under a bias",
            str(annihilation.get("evidence", "supplied by the caller")),
        )
    else:
        checks["wall_annihilation_under_bias"] = _check(
            "NOT_VALIDATED",
            {
            "frozen_network_responds_at_epsilon_over_mu3_at_least": 5.0,
            "required_epsilon_over_mu3": 1.57e-8,
            "orders_below_the_resolvable_threshold": 8.5,
            "attempts": [
                "formed network biased at tau = 6: area density identical to four digits",
                "isolated wall ring R = 1.0-2.0: collapses by tension at zero bias",
            ],
        },
            "a formed network is seen to disappear under a bias of the required size",
            (
                "two attempts, both blocked by the box: straight walls translate "
                "instead of shrinking and a closed ring has no bias threshold. The "
                "cosmological network is not shown to disappear; it is argued to, "
                "from the volume-pressure law"
            ),
        )

    # (8) the SM route: recorded failure, and what it does to each claim.
    if bias_inversion is None:
        checks["sm_derived_bias"] = _check(
            "NOT_MEASURED", None, "a natural Wilson coefficient supplies the tilt",
            "not measured",
        )
    else:
        can = bool(bias_inversion["sm_operators_can_supply_the_bias"])
        portal_gap = float(bias_inversion["portal_gap_dex"])
        fermion_gap = float(bias_inversion["fermion_gap_dex"])
        checks["sm_derived_bias"] = _check(
            "PASS" if can else "FAIL",
            {
                "portal_gap_dex": portal_gap,
                "fermion_gap_dex": fermion_gap,
                "controlling_bound": bias_inversion["controlling_bound"],
            },
            "a natural Wilson coefficient supplies the tilt",
            (
                f"{portal_gap:.1f} dex short for the dimension-3 portal, "
                f"{fermion_gap:.1f} for the dimension-5 fermionic route"
            ),
            # Under the current claim this row is the reason the claim changed, not
            # a live blocker; under the original claim it is fatal.
            blocks_current_claim=(False if claim_changed else None),
            blocks_original_claim=(True if claim_changed else None),
        )

    # (9) the declared input itself: not evidence, and labelled so.
    if breaking is None:
        checks["explicit_z2_breaking_declared"] = _check(
            "NOT_MEASURED", None, "the breaking is carried openly as a parameter",
            "not declared and not measured",
        )
    else:
        policy = breaking.get("policy", {})
        checks["explicit_z2_breaking_declared"] = _check(
            "DECLARED" if policy.get("epsilon_is_phenomenological") else "FAIL",
            {
                "tilt_over_lambda_vev_cubed": float(
                    breaking["dimensional_ratios"]["epsilon_over_lambda_vev_cubed"]
                ),
                "tilt_over_epsilon_max": float(
                    breaking["dimensional_ratios"]["epsilon_over_epsilon_max"]
                ),
                "splitting_over_barrier": float(
                    breaking["dimensional_ratios"]["splitting_over_barrier"]
                ),
                "barrier_survives": bool(breaking["stability"]["barrier_survives"]),
                "spinodal_unchanged": bool(
                    breaking["spinodal"]["curvature_at_zero_unchanged"]
                ),
                "radiative_scope": breaking["radiative"]["scope"],
            },
            "carried openly as a phenomenological parameter",
            (
                "the six checks in ptum_explicit_breaking pass, and none of them "
                "makes the coefficient derived"
            ),
            blocks_original_claim=True if claim_changed else None,
        )

    blocking_current = [
        name for name, check in checks.items() if check["blocks_current_claim"]
    ]
    blocking_original = [
        name for name, check in checks.items() if check["blocks_original_claim"]
    ]
    closed = not blocking_current
    counts: dict[str, int] = {}
    for check in checks.values():
        counts[check["status"]] = counts.get(check["status"], 0) + 1
    return {
        "schema": VERDICT_SCHEMA,
        "schema_version": VERDICT_SCHEMA_VERSION,
        "criteria": checks,
        "status_counts": counts,
        "criteria_count": len(checks),
        "satisfied_count": sum(1 for check in checks.values() if check["satisfied"]),
        "blocking_criteria": blocking_current,
        "blocking_criteria_under_original_claim": blocking_original,
        "claim_changed": bool(claim_changed),
        "closed": bool(closed),
        "verdict": "MET" if closed else "NOT MET",
        "summary": (
            "Gate 5 is MET: no criterion blocks the current claim."
            if closed else
            "Gate 5 is NOT MET. Blocking now: "
            + ", ".join(blocking_current)
            + ". The SM-derivation failure no longer blocks because the claim was "
            "weakened, not because the evidence changed; it still blocks the "
            "original claim."
        ),
        "maturity_unchanged": True,
    }
