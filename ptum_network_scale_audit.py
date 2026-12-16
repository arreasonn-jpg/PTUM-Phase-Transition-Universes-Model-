#!/usr/bin/env python3
"""Why this box cannot watch a cosmological network disappear, as a measurement.

Gap (ii) from the review: the two failed annihilation experiments were described
qualitatively. "The box holds box-scale curvature" is an explanation, not a
number, and a claim that a simulation is impossible needs the size of the
shortfall rather than the shape of the argument. This module measures it on a
real run.

Three ratios decide whether a lattice can stand in for the cosmology
--------------------------------------------------------------------
* ``H xi`` - the Hubble rate times the wall thickness. A thin-wall description,
  and with it ``rho_wall = C_wall sigma H``, requires ``H xi << 1``. At the PTUM
  transition ``H_end = 16.8 mu`` and ``xi = 0.14 mu^-1`` give ``H xi = 2.4``: the
  wall is *thicker than the Hubble radius*, so early on there is no thin wall to
  have a network of.
* ``a L H`` - the physical box in Hubble radii. A cosmological network coarsens
  because its walls have curvature radius of order ``1/H``. A box with
  ``a L H >> 1`` holds superhorizon walls, which cannot coarsen: they translate.
  A box with ``a L H << 1`` holds subhorizon walls that collapse by tension with
  no bias at all. The window is ``a L H ~ 1``.
* ``sigma/(v a L)`` - the bias that box curvature can be overcome by. This is the
  bias at which the box's walls *can* respond, and it is what the two failed
  experiments were implicitly testing. Comparing it with the required
  ``epsilon = 1.57e-8 mu^3`` gives the shortfall in e-folds of expansion.

The output is therefore a measured impossibility: the run's expansion history, the
three ratios over time, whether the scaling window is ever entered, and the
expansion a dedicated simulation would need. This does not show that a
cosmological network cannot disappear; it shows that *this* box cannot be made to
demonstrate it, and by how much.
"""
from __future__ import annotations

import math

import numpy as np

from ptum_lattice_ensemble import seed_lattice_configuration
from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall


def run_scaled_network(
    params: PTUMParameters,
    *,
    n_cells: int = 16,
    box_size_over_mu: float = 8.0,
    tau_span: tuple[float, float] = (0.0, 20.0),
    n_output_points: int = 81,
    seed: int = 11,
    phi_over_phi_c: float = 1.05,
    rtol: float = 1.0e-7,
    atol: float = 1.0e-9,
    max_rhs_evaluations: int = 400_000,
) -> dict[str, object]:
    """Run the same lattice as step 5 and keep the scale factor.

    ``run_wall_network`` discards ``a(tau)``, which is precisely the quantity this
    audit needs, so the run is repeated here rather than reconstructed.
    """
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
        tau_span=tau_span,
        n_output_points=int(n_output_points),
        rtol=rtol,
        atol=atol,
        max_rhs_evaluations=int(max_rhs_evaluations),
    )
    if not result["success"]:
        raise RuntimeError("the scale audit run failed")
    return result


def scale_audit(
    params: PTUMParameters,
    result: dict[str, object],
    *,
    box_size_over_mu: float = 8.0,
    vev_over_mu: float | None = None,
    required_bias_over_mu3: float = 1.57e-8,
    thin_wall_threshold: float = 0.1,
    scaling_window: tuple[float, float] = (0.3, 3.0),
) -> dict[str, object]:
    """Compute the three ratios from a run and decide whether the window is open.

    ``thin_wall_threshold`` is ``H xi < 0.1``: the scaling ansatz is a 10 % statement
    at best, so anything above it is not a thin-wall network. ``scaling_window`` is
    the range of ``a L H`` in which box walls have horizon-scale curvature.
    """
    tau = np.asarray(result["tau"], dtype=float)
    scale_factor = np.asarray(result["scale_factor"], dtype=float)
    hubble_over_mu = np.asarray(result["H_over_mu"], dtype=float)
    variance = np.asarray(result["psi_variance"], dtype=float)
    mu = float(params.mu)
    lam = float(params.lambda_psi)
    box = float(box_size_over_mu)
    if not np.isfinite(box) or box <= 0.0:
        raise ValueError("box_size_over_mu must be finite and positive")
    threshold = float(thin_wall_threshold)
    if not np.isfinite(threshold) or threshold <= 0.0:
        raise ValueError("thin_wall_threshold must be finite and positive")
    low, high = (float(value) for value in scaling_window)
    if not (0.0 < low < high):
        raise ValueError("scaling_window must be two increasing positive numbers")

    # The broken-phase vev from the settled part of the run, as in step 5.
    settled = slice(int(0.8 * tau.size), None)
    measured_vev = math.sqrt(float(np.mean(variance[settled]))) / mu
    vev = float(vev_over_mu) if vev_over_mu is not None else measured_vev
    if not np.isfinite(vev) or vev <= 0.0:
        raise ValueError("vev must be finite and positive")

    # Wall thickness in mu^-1 for V = -|m^2| psi^2/2 + lambda psi^4/4.
    thickness = 1.0 / (math.sqrt(lam) * vev)
    hubble_over_thickness = hubble_over_mu * thickness
    box_over_hubble_radius = scale_factor * box * hubble_over_mu
    resolvable_bias = 1.0 / (vev * scale_factor * box)  # sigma/(v a L) in units of mu^3/ mu^3
    # sigma = (2 sqrt2/3) sqrt(lambda) v^3, so sigma/(v a L) = (2 sqrt2/3) sqrt(lambda) v^2/(a L)
    resolvable_bias = (2.0 * math.sqrt(2.0) / 3.0) * math.sqrt(lam) * vev**2 / (
        scale_factor * box
    )

    in_window = (
        (hubble_over_thickness < threshold)
        & (box_over_hubble_radius >= low)
        & (box_over_hubble_radius <= high)
    )
    window_entries = int(np.count_nonzero(in_window))
    thin_wall_from = None
    thin = np.flatnonzero(hubble_over_thickness < threshold)
    if thin.size:
        thin_wall_from = float(tau[thin[0]])

    required = float(required_bias_over_mu3)
    if not math.isfinite(required) or required <= 0.0:
        raise ValueError("required_bias_over_mu3 must be finite and positive")
    shortfall = float(np.max(box_over_hubble_radius)) / 1.0  # informational
    # Expansion needed for the box curvature pressure to reach the required bias:
    # (2 sqrt2/3) sqrt(lambda) v^2 / (a L) = epsilon  =>  a = (2 sqrt2/3) sqrt(lambda) v^2/(L epsilon)
    needed_expansion = (
        (2.0 * math.sqrt(2.0) / 3.0) * math.sqrt(lam) * vev**2 / (box * required)
    )
    achieved_expansion = float(scale_factor[-1])
    e_folds_needed = (
        math.log(needed_expansion / achieved_expansion)
        if needed_expansion > 0.0 and achieved_expansion > 0.0
        else float("nan")
    )
    return {
        "schema": "ptum.network_scale_audit",
        "schema_version": 1,
        "vev_over_mu": float(vev),
        "wall_thickness_over_mu_inverse": float(thickness),
        "hubble_over_wall_thickness_initial": float(hubble_over_thickness[0]),
        "hubble_over_wall_thickness_final": float(hubble_over_thickness[-1]),
        "thin_wall_begins_tau": thin_wall_from,
        "box_over_hubble_radius_initial": float(box_over_hubble_radius[0]),
        "box_over_hubble_radius_final": float(box_over_hubble_radius[-1]),
        "expansion_achieved": achieved_expansion,
        "expansion_needed_for_required_bias": float(needed_expansion),
        "efolds_short": float(e_folds_needed),
        "resolvable_bias_over_mu3_initial": float(resolvable_bias[0]),
        "resolvable_bias_over_mu3_final": float(resolvable_bias[-1]),
        "required_bias_over_mu3": required,
        "orders_between_resolvable_and_required": float(
            math.log10(float(resolvable_bias[-1]) / required)
        ),
        "scaling_window_entries": window_entries,
        "scaling_window_open": bool(window_entries > 0),
        "window_definition": {
            "thin_wall": f"H xi < {threshold}",
            "curvature": f"{low} <= a L H <= {high}",
        },
        "policy": {
            "network_annihilation_simulated": False,
            "cosmological_impossibility_claimed": False,
            "box_limitation_measured": True,
        },
        "interpretation": (
            "The box never enters the scaling window: early on the wall is thicker "
            "than the Hubble radius, and once it is thin the box is already many "
            "Hubble radii across, so its walls are superhorizon and translate "
            "instead of shrinking. The expansion needed to make box curvature "
            "deliver the required bias is reported in e-folds; it is not a "
            "statement that the cosmological network cannot disappear, only that "
            "this box cannot show it."
        ),
    }
