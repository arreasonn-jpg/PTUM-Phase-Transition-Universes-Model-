"""Conditional thin-wall estimates for an explicitly biased real-scalar Z2 sector.

This module does not infer a bias from PTUM. It maps supplied broken-phase
parameters and a supplied linear source J to analytic thin-wall diagnostics.
The estimates assume a quasi-static quartic double well and a scaling wall
network; geometry/network factors are explicit inputs.
"""
import math


def quartic_wall_bias_audit(
    *,
    quartic_coupling,
    vev,
    linear_bias,
    reduced_planck_mass,
    hubble_bbn,
    wall_density_coefficient=1.0,
    max_linear_bias_fraction=0.1,
):
    """Return kink tension and necessary bias estimates for V=λ(ψ²-v²)²/4-Jψ.

    For |J| << λ v³, the vacuum-energy splitting is ΔV ≈ 2 |J| v.
    The planar kink tension at J=0 is σ = 2 sqrt(2 λ) v³ / 3.
    A scaling estimate rho_wall = C_wall σ H gives
    H_dom = C_wall σ/(3 Mbar_Pl²), while pressure/tension balance gives
    H_ann ≈ ΔV/σ. Requiring annihilation before both domination and the
    supplied BBN epoch yields ΔV_min = σ max(H_BBN, H_dom).

    The returned validity flag checks both the supplied bias and the
    minimum bias required by the BBN/no-domination estimate. If the latter
    lies outside the declared small-bias domain, that bound cannot be
    interpreted using the linearized splitting.

    These are conditional analytic estimates, not a wall-network simulation.
    """
    values = {
        "quartic_coupling": quartic_coupling,
        "vev": vev,
        "linear_bias": linear_bias,
        "reduced_planck_mass": reduced_planck_mass,
        "hubble_bbn": hubble_bbn,
        "wall_density_coefficient": wall_density_coefficient,
        "max_linear_bias_fraction": max_linear_bias_fraction,
    }
    for name, value in values.items():
        if isinstance(value, bool) or not math.isfinite(float(value)):
            raise ValueError(f"{name} must be finite")
    if quartic_coupling <= 0 or vev <= 0 or reduced_planck_mass <= 0:
        raise ValueError("quartic coupling, vev and reduced Planck mass must be positive")
    if linear_bias < 0 or hubble_bbn <= 0 or wall_density_coefficient <= 0:
        raise ValueError("bias must be nonnegative; H_BBN and wall coefficient positive")
    if not 0 < max_linear_bias_fraction < 1:
        raise ValueError("max_linear_bias_fraction must lie strictly between zero and one")

    lam = float(quartic_coupling)
    v = float(vev)
    j = float(linear_bias)
    mpl = float(reduced_planck_mass)
    h_bbn = float(hubble_bbn)
    c_wall = float(wall_density_coefficient)
    max_bias_fraction = float(max_linear_bias_fraction)

    tension = (2.0 * math.sqrt(2.0 * lam) / 3.0) * v**3
    h_dom = c_wall * tension / (3.0 * mpl**2)
    delta_v_min = tension * max(h_bbn, h_dom)
    source_min = delta_v_min / (2.0 * v)
    bias_fraction = j / (lam * v**3)
    minimum_bias_fraction = source_min / (lam * v**3)
    delta_v = 2.0 * j * v
    spinodal_fraction = 2.0 / (3.0 * math.sqrt(3.0))
    metastable_exists = bias_fraction < spinodal_fraction
    annihilation_estimate_valid = (
        metastable_exists and bias_fraction <= max_bias_fraction
    )
    # A pressure/tension annihilation scale is meaningful only while the
    # false vacuum exists and the linear splitting is within its declared
    # approximation domain. Fail closed rather than returning a plausible
    # number outside that domain.
    h_ann = (
        delta_v / tension if annihilation_estimate_valid and j > 0
        else 0.0 if annihilation_estimate_valid else None
    )

    return {
        "scope": "conditional_quartic_thin_wall_scaling_estimate",
        "wall_tension": tension,
        "vacuum_energy_bias_linear_order": delta_v,
        "annihilation_hubble_estimate": h_ann,
        "wall_domination_hubble_estimate": h_dom,
        "bbn_hubble_input": h_bbn,
        "minimum_bias_energy_for_bbn_and_no_domination": delta_v_min,
        "minimum_linear_source_magnitude": source_min,
        "linear_bias_fraction": bias_fraction,
        "linear_bias_approximation_valid": bias_fraction <= max_bias_fraction,
        "minimum_required_bias_fraction": minimum_bias_fraction,
        "minimum_required_bias_within_linear_approximation": (
            minimum_bias_fraction <= max_bias_fraction
        ),
        # The metastable minimum disappears at the tilted-quartic spinodal.
        "spinodal_bias_fraction": spinodal_fraction,
        "linear_bias_below_spinodal": metastable_exists,
        "minimum_required_bias_below_spinodal": (
            minimum_bias_fraction < spinodal_fraction
        ),
        "thin_wall_metastable_vacuum_exists_for_supplied_bias": metastable_exists,
        "thin_wall_metastable_vacuum_exists_for_required_bound": (
            minimum_bias_fraction < spinodal_fraction
        ),
        "annihilation_estimate_valid": annihilation_estimate_valid,
        "annihilates_before_bbn_estimate": (
            None if h_ann is None else h_ann >= h_bbn
        ),
        "annihilates_before_domination_estimate": (
            None if h_ann is None else h_ann >= h_dom
        ),
        "network_geometry_coefficient": c_wall,
        "max_linear_bias_fraction": max_bias_fraction,
        "physical_bias_derived_from_ptum": False,
        "network_dynamics_simulated": False,
    }
