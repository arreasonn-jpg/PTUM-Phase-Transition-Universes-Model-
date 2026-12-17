#!/usr/bin/env python3
"""Three-dimensional Z2 wall network: formation, coarsening, bias requirement.

Step 5 of the Gate 5 lattice programme. D1 requires the wall network to form, to
be followed through its decay, and for the disappearance to be established before
BBN. This module measures the first two on the real two-field lattice and turns
the third into an inequality whose inputs are measured rather than assumed.

What is measured
----------------
The lattice run is the existing
:func:`ptum_twofield_lattice.run_twofield_lattice_waterfall`, seeded from the
vacuum ensemble of step 1 at ``sqrt(2 n_k + 1) = 1``. Two diagnostics carry the
physics:

* the volume-averaged ``psi`` variance, which jumps from the vacuum value to the
  broken-phase value ``v^2`` when the spinodal completes, and
* the coarea wall area density, whose fall after the jump was *read* as the
  coarsening of the network. It is not: the corrected reading is in
  ``ptum_network_diagnostics``, which shows that the comoving area ``A a`` is
  constant to 0.2 % and the sign structure never changes, so the fall is the
  ``1/a`` dilution of a frozen superhorizon network. The ``coarsening_index``
  field is retained for continuity but its magnitude is the expansion exponent.

The network coefficient ``C_wall`` in ``rho_wall = C_wall sigma H`` was then read
off as ``A/H``, giving 0.72 on a 16^3 box at tau = 20. That number is **not** a
scaling coefficient: a critical-density scaling network does not exist in this
box, which is frozen and superhorizon. So 0.72 neither supports nor overturns the
conservative ``C_wall = 1``; ``bbn_bias_requirement`` now defaults to 1.0 and says
which value it used and why.

What is not measured
--------------------
The network in a periodic box cannot vanish. Walls annihilate in pairs, but a
configuration that winds around the torus leaves at least one wall behind, and
without a bias nothing removes it. So the residual area density at the end of the
run is reported as a residual, not as a decay to zero, and the disappearance is
turned into a requirement on the vacuum bias rather than a claim.

The bias itself is not derived here. It comes from the dimension-five
fermion-Higgs operator with unspecified Wilson coefficients, and every number
below is conditional on that sector, on the thin-wall scaling estimate, and on
the box being large enough to hold more than a couple of domains.
"""
from __future__ import annotations

import math

import numpy as np

from ptum_domain_wall_bias import quartic_wall_bias_audit
from ptum_lattice_ensemble import seed_lattice_configuration
from ptum_network_diagnostics import coarsening_or_dilution
from ptum_task1_simulation import M_PL, PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall

HUBBLE_BBN_GEV = 1.11474e-23  # T = 5 MeV, g_* = 10.75


def run_wall_network(
    params: PTUMParameters,
    *,
    n_cells: int = 16,
    box_size_over_mu: float = 8.0,
    tau_span: tuple[float, float] = (0.0, 20.0),
    n_output_points: int = 101,
    seed: int = 11,
    phi_over_phi_c: float = 1.05,
    rtol: float = 1.0e-7,
    atol: float = 1.0e-9,
    max_rhs_evaluations: int = 400_000,
) -> dict[str, object]:
    """Run the lattice from the vacuum ensemble and measure the network.

    ``formation_fraction`` is the volume fraction whose ``|psi|`` has left the
    neighbourhood of zero; ``vev_over_mu`` is read from the late-time variance,
    ``sqrt(<psi^2>)``, which equals ``v`` once the field has settled.

    ``coarsening_index`` is retained for continuity as the logarithmic slope of
    the physical area density after formation. On an expanding box where a
    superhorizon network stays frozen, physical area dilutes as ``1/a``, so this
    slope tracks ``-d ln a / d ln tau`` rather than domain merging. Always read
    ``coarsening_diagnostics`` (from ``ptum_network_diagnostics``) before
    interpreting it as coarsening.
    """
    tau_start, tau_end = (float(value) for value in tau_span)
    if tau_end <= tau_start:
        raise ValueError("tau_span must be increasing")

    configuration = seed_lattice_configuration(
        params,
        n_cells=int(n_cells),
        box_size_over_mu=float(box_size_over_mu),
        rng=np.random.default_rng(int(seed)),
        phi_over_phi_c=float(phi_over_phi_c),
    )
    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=configuration["Phi"],
        Phi_dot_initial=configuration["Phi_dot"],
        psi_initial=configuration["psi"],
        psi_dot_initial=configuration["psi_dot"],
        box_size_over_mu=float(box_size_over_mu),
        tau_span=(tau_start, tau_end),
        n_output_points=int(n_output_points),
        rtol=rtol,
        atol=atol,
        max_rhs_evaluations=int(max_rhs_evaluations),
    )
    if not result["success"]:
        raise RuntimeError("wall-network lattice run failed")

    tau = np.asarray(result["tau"], dtype=float)
    area = np.asarray(result["wall_area_density_over_mu"], dtype=float)
    variance = np.asarray(result["psi_variance"], dtype=float)
    mean = np.asarray(result["psi_mean"], dtype=float)
    hubble = np.asarray(result["H_over_mu"], dtype=float)
    psi = float(params.psi_0)
    mu = float(params.mu)

    # The broken-phase VEV from the settled part of the run. Using the variance
    # rather than the potential minimum keeps the number a measurement.
    settled = slice(int(0.8 * tau.size), None)
    vev = float(np.sqrt(np.mean(variance[settled])))
    if not np.isfinite(vev) or vev <= 0.0:
        raise ValueError("the field never settles; no broken phase to measure")
    normalized_variance = variance / vev**2

    formed = np.flatnonzero(normalized_variance >= 0.5)
    if formed.size == 0:
        raise ValueError(
            "the variance never reaches half the broken-phase value; the "
            "transition did not complete inside this window"
        )
    formation_index = int(formed[0])
    formation_tau = float(tau[formation_index])

    tail = slice(formation_index, None)
    if np.count_nonzero(area[tail] > 0.0) < 3:
        raise ValueError("no usable area-density history after formation")
    start_fit = max(formation_index + 1, int(np.flatnonzero(tau >= formation_tau + 1.0)[0])
                    if np.any(tau >= formation_tau + 1.0) else formation_index + 1)
    fit_tau = tau[start_fit:]
    fit_area = area[start_fit:]
    positive = fit_area > 0.0
    coarsening_index = (
        float(np.polyfit(np.log(fit_tau[positive]), np.log(fit_area[positive]), 1)[0])
        if np.count_nonzero(positive) >= 3
        else float("nan")
    )
    diagnostics = coarsening_or_dilution(result)
    residual_area = float(area[-1])
    peak_after_formation = float(np.max(area[formation_index:]))
    network_coefficient = (
        residual_area / float(hubble[-1]) if float(hubble[-1]) > 0.0 else float("nan")
    )
    return {
        "tau": tau,
        "wall_area_density_over_mu": area,
        "psi_variance_over_vev_squared": normalized_variance,
        "psi_mean_over_vev": mean / vev,
        "hubble_over_mu": hubble,
        "vev_GeV": vev,
        "vev_over_mu": vev / mu,
        "formation_tau": formation_tau,
        "formation_psi_over_psi0": float(
            np.sqrt(normalized_variance[0])
        ),
        "variance_jump": float(normalized_variance[formation_index] / max(normalized_variance[0], 1e-30)),
        "coarsening_index": coarsening_index,
        "residual_area_density_over_mu": residual_area,
        "peak_area_density_after_formation": peak_after_formation,
        "residual_over_peak": (
            residual_area / peak_after_formation if peak_after_formation > 0.0 else float("nan")
        ),
        "network_coefficient_C_wall": network_coefficient,
        "network_regime": diagnostics["network_regime"],
        "C_wall_is_a_scaling_coefficient": diagnostics["c_wall_is_a_scaling_coefficient"],
        "coarsening_diagnostics": diagnostics,
        "energy_balance_residual_relative": float(
            result["max_abs_rhs_energy_balance_residual_relative"]
        ),
        "grid_shape": list(result["grid_shape"]),
        "box_size_over_mu": float(box_size_over_mu),
        "policy": {
            "seed": int(seed),
            "phi_over_phi_c": float(phi_over_phi_c),
            "periodic_box": True,
            "expansion_included": True,
            "bias_included": False,
            "network_can_vanish_in_periodic_box": False,
            "network_dynamics_simulated": True,
            "coarsening_measured": bool(diagnostics["coarsening_detected"]),
            "area_fall_is_dilution": bool(
                diagnostics["dilution_explains_area_history"]
            ),
        },
    }


def bbn_bias_requirement(
    params: PTUMParameters,
    network: dict[str, object],
    *,
    hubble_bbn: float = HUBBLE_BBN_GEV,
    wall_density_coefficient: float | None = None,
    max_linear_bias_fraction: float = 0.1,
) -> dict[str, object]:
    """Return the vacuum bias the measured network needs to disappear in time.

    The requirement is the one D1 states, ``DeltaV >= sigma max(H_BBN, H_dom)``,
    with ``sigma`` from the measured VEV. ``C_wall`` is only taken from the
    measurement when the network was actually found to be scaling; a frozen
    network's ``A/H`` is not a scaling coefficient, so the conservative 1.0 is used
    instead and ``coefficient_source`` says so. Supplying a number overrides both.

    The returned ``requirement_is_small`` compares ``DeltaV_min`` with ``V0``. A
    small value means the bias needed is numerically tiny compared with the
    potential, so the open question is whether any bias exists at all - the
    Wilson coefficients - rather than how large it must be.
    """
    if wall_density_coefficient is not None:
        coefficient = float(wall_density_coefficient)
        coefficient_source = "caller supplied"
    elif bool(network.get("C_wall_is_a_scaling_coefficient", False)):
        coefficient = float(network["network_coefficient_C_wall"])
        coefficient_source = "measured scaling coefficient"
    else:
        coefficient = 1.0
        coefficient_source = (
            "conservative benchmark: the measured A/H belongs to a frozen "
            "superhorizon network and is not a scaling coefficient"
        )
    if not np.isfinite(coefficient) or coefficient <= 0.0:
        raise ValueError("wall density coefficient must be finite and positive")
    vev = float(network["vev_GeV"])
    audit = quartic_wall_bias_audit(
        quartic_coupling=float(params.lambda_psi),
        vev=vev,
        linear_bias=0.0,
        reduced_planck_mass=M_PL,
        hubble_bbn=float(hubble_bbn),
        wall_density_coefficient=coefficient,
        max_linear_bias_fraction=max_linear_bias_fraction,
    )
    minimum_split = float(audit["minimum_bias_energy_for_bbn_and_no_domination"])
    v0 = float(params.V0)
    dominating_hubble = float(audit["wall_domination_hubble_estimate"])
    return {
        "wall_tension_GeV3": float(audit["wall_tension"]),
        "wall_density_coefficient": coefficient,
        "coefficient_source": coefficient_source,
        "wall_domination_hubble_GeV": dominating_hubble,
        "bbn_hubble_GeV": float(hubble_bbn),
        "minimum_vacuum_split_GeV4": minimum_split,
        "minimum_split_over_V0": minimum_split / v0 if v0 > 0.0 else float("nan"),
        "minimum_linear_source_GeV3": float(
            audit["minimum_linear_source_magnitude"]
        ),
        "which_bound_controls": (
            "wall_domination"
            if dominating_hubble > float(hubble_bbn)
            else "bbn"
        ),
        "requirement_is_small": bool(minimum_split < 1.0e-12 * v0),
        "bias_derived_from_ptum": False,
        "network_dynamics_simulated": True,
        "interpretation": (
            "Annihilation before BBN is a requirement on the vacuum bias, not a "
            "result of this simulation. With the supplied or conservative "
            "benchmark network coefficient the required splitting is a minute "
            "fraction of V0, so the controlling question is whether the "
            "dimension-five operator produces any bias at all, not whether it "
            "is large enough. The periodic box cannot demonstrate the "
            "disappearance itself: it can only bound the residual area density "
            "and report A/H (which is not a scaling coefficient for a frozen "
            "superhorizon network)."
        ),
    }
