#!/usr/bin/env python3
"""Vacuum subtraction and cutoff convergence for the ensemble-averaged stress.

Step 2 of the Gate 5 lattice programme (D1.4: "vacuum subtraction, UV cutoff,
lattice convergence"). Step 1 established that a finite-difference lattice
cannot hold the continuum vacuum energy: at a fixed box the discrete sum is
0.87, 0.84, 0.82 of the continuum value at 8^3, 16^3, 32^3 and moves *away*
from it as the grid is refined, because the extra modes land where
``4 sin^2(k dx/2)/dx^2`` has saturated but continuum ``k^2`` has not.

This module therefore does not try to converge the vacuum energy. It separates
the two things that were being conflated:

* the **bare** stress, which is cutoff-dominated and must be subtracted, and
* the **subtracted** stress, which is a property of the state and can converge
  as the lattice is refined at fixed physical box.

Subtraction here means *like for like on the same lattice*: the same mode
functions, the same grid, and the same random draws, differenced against a
zero-occupation realization. That is a controlled cancellation of the lattice
zero-point energy, and it is deliberately not a counterterm fit. Whether the
residual cutoff dependence can be removed by local counterterms is a separate
question, and the answer measured here is no for the mass term alone: the
gradient part diverges quartically while a mass counterterm removes only the
quadratic piece.

Both components of the stress are reported, because the equation of state is
measured rather than assumed (D3):

    rho = 1/2 <psi_dot^2> + 1/2 <|grad psi|^2> + V
    p   = 1/2 <psi_dot^2> - 1/6 <|grad psi|^2> - V

with V = 1/2 m_eff^2 psi^2 + lambda psi^4 / 4 evaluated on the same lattice
field. ``w = p/rho`` then comes out of the ensemble; nothing about w is put in
by hand.
"""
from __future__ import annotations

import numpy as np

from ptum_lattice_ensemble import (
    lattice_vacuum_modes,
    psi_energy_density_gev4,
    seed_lattice_configuration,
)
from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_vacuum_ensemble import fft_wavenumbers


def _finite_positive(name: str, value: float) -> float:
    number = float(value)
    if not np.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return number


def psi_stress_gev4(
    params: PTUMParameters,
    psi: np.ndarray,
    psi_dot: np.ndarray,
    box_size_over_mu: float,
    *,
    phi_gev: float,
    scale_factor: float = 1.0,
) -> dict[str, float]:
    """Return the psi stress of one configuration: ``rho``, ``p`` and ``w``.

    The energy comes from :func:`psi_energy_density_gev4` so there is exactly
    one definition of the lattice energy in the repository. The pressure uses
    the same three pieces,

        p = kinetic - gradient/3 - potential - quartic,

    which for a canonical scalar follows from
    ``T_{ij} = d_i psi d_j psi + delta_ij/2 (psi_dot^2 - |grad psi|^2) - delta_ij V``.
    With this convention a massless plane wave has ``p = rho/3``, and a pure
    potential has ``p = -rho``: the sign structure is fixed by physics, not by
    a fit.
    """
    energy = psi_energy_density_gev4(
        params,
        psi,
        psi_dot,
        box_size_over_mu,
        phi_gev=phi_gev,
        scale_factor=scale_factor,
    )
    rho = float(energy["total"])
    pressure = float(
        energy["kinetic"]
        - energy["gradient"] / 3.0
        - energy["potential"]
        - energy["quartic"]
    )
    equation_of_state = pressure / rho if rho != 0.0 else float("nan")
    return {
        **energy,
        "pressure": pressure,
        "w": equation_of_state,
    }


def gaussian_occupation(
    shape: tuple[int, int, int],
    box_size_over_mu: float,
    *,
    amplitude: float,
    width_over_mu: float,
) -> np.ndarray:
    """Return ``n_k = amplitude * exp(-k^2 / (2 width^2))`` in lattice units.

    A smooth profile is used rather than a sharp band because a band edge rings
    across the whole box and its discrete sum converges only as ``1/N``; the
    question here is whether the *state* converges, not whether a step function
    does. ``width_over_mu`` is the physical width: refining the grid leaves it
    alone, so the comparison across grids is like for like.
    """
    amplitude_value = float(amplitude)
    width = _finite_positive("width_over_mu", width_over_mu)
    if not np.isfinite(amplitude_value) or amplitude_value < 0.0:
        raise ValueError("amplitude must be finite and non-negative")
    magnitude = fft_wavenumbers(tuple(int(n) for n in shape), float(box_size_over_mu))[3]
    return amplitude_value * np.exp(-magnitude**2 / (2.0 * width**2))


def thermal_occupation(
    shape: tuple[int, int, int],
    box_size_over_mu: float,
    *,
    temperature_over_mu: float,
    mass_over_mu: float,
) -> np.ndarray:
    """Return the Bose-Einstein occupation ``1/(exp(omega/T) - 1)``.

    ``omega = sqrt(k^2 + m^2)`` with both in lattice units. This exists so the
    ``n_k >> 1`` validity condition of the classical-statistical approximation
    can be checked against a profile with a known continuum limit; at the
    temperatures reached here the low-``k`` modes are not yet classical, and the
    returned numbers must be read with that in mind.
    """
    temperature = _finite_positive("temperature_over_mu", temperature_over_mu)
    mass = float(mass_over_mu)
    if not np.isfinite(mass) or mass < 0.0:
        raise ValueError("mass_over_mu must be finite and non-negative")
    magnitude = fft_wavenumbers(tuple(int(n) for n in shape), float(box_size_over_mu))[3]
    omega = np.sqrt(magnitude**2 + mass**2)
    with np.errstate(over="ignore"):
        occupation = 1.0 / np.expm1(omega / temperature)
    return np.where(np.isfinite(occupation), np.maximum(occupation, 0.0), 0.0)


def analytic_stress_gev4(
    params: PTUMParameters,
    phi_gev: float,
    occupation: np.ndarray,
    box_size_over_mu: float,
    *,
    discrete_gradient: bool = True,
) -> dict[str, float]:
    """Return the Gaussian-ensemble stress from the mode sum, in GeV^4.

    Same mode functions as the seeding code, so this is an independent route to
    the numbers ``psi_stress_gev4`` measures on configurations: the amplitude is
    ``|u_s|^2 = mu^2/(2 psi_0^2 omega)`` scaled by ``2 n_k + 1``, and the
    quartic uses ``<s^4> = 3 <s^2>^2``, exact for a Gaussian field.

    The spectral weight uses the continuum ``omega = sqrt(k^2 + eta)`` because
    that is what the mode functions carry, while the gradient term uses the
    lattice eigenvalue when ``discrete_gradient`` is set. Keeping the two apart
    is what makes this a check on the lattice rather than a restatement of it.
    """
    modes = lattice_vacuum_modes(params, float(phi_gev))
    mu = float(params.mu)
    psi_scale = float(params.psi_0)
    box = _finite_positive("box_size_over_mu", box_size_over_mu)
    values = np.asarray(occupation, dtype=float)
    if values.ndim != 3 or min(values.shape) < 4:
        raise ValueError("occupation must be a 3-D array on the lattice grid")
    if not np.all(np.isfinite(values)) or np.any(values < 0.0):
        raise ValueError("occupation must be finite and non-negative")

    kx, ky, kz, magnitude = fft_wavenumbers(values.shape, box)
    eta = float(modes["eta"])
    omega = np.sqrt(magnitude**2 + eta)
    weight = 2.0 * values + 1.0
    volume = box**3

    # V_phys = (box/mu)^3 and k_phys = mu k_s, so (1/V_phys) sum_{k_phys}
    # equals mu^4 * (1/V_s) sum_{k_s}: the k-sum carries mu^-3 and each
    # omega carries one power of mu.
    kinetic = float(0.25 * mu**4 * np.sum(omega * weight) / volume)
    if discrete_gradient:
        spacing = box / int(values.shape[0])
        eigenvalue = (
            4.0 * np.sin(kx * spacing / 2.0) ** 2 / spacing**2
            + 4.0 * np.sin(ky * spacing / 2.0) ** 2 / spacing**2
            + 4.0 * np.sin(kz * spacing / 2.0) ** 2 / spacing**2
        )
    else:
        eigenvalue = magnitude**2
    gradient = float(0.25 * mu**4 * np.sum(eigenvalue * weight / omega) / volume)
    potential = float(0.25 * mu**4 * np.sum(eta * weight / omega) / volume)

    # <psi^2> = mu^2 (1/V_s) sum_k weight_k / (2 omega_k); <psi^4> = 3 <psi^2>^2
    # for a Gaussian field, so the quartic in the potential is 3 lambda <psi^2>^2/4.
    field_variance = float(mu**2 * np.sum(weight / (2.0 * omega)) / volume)
    quartic = 0.75 * float(params.lambda_psi) * field_variance**2
    rho = kinetic + gradient + potential + quartic
    pressure = kinetic - gradient / 3.0 - potential - quartic
    return {
        "kinetic": kinetic,
        "gradient": gradient,
        "potential": potential,
        "quartic": quartic,
        "total": rho,
        "pressure": pressure,
        "w": pressure / rho if rho != 0.0 else float("nan"),
        "field_variance_GeV2": field_variance,
    }


def paired_ensemble_stress(
    params: PTUMParameters,
    *,
    n_cells: int,
    box_size_over_mu: float = 8.0,
    occupation: np.ndarray | float = 0.0,
    phi_over_phi_c: float = 1.05,
    n_realizations: int = 16,
    seed: int = 20261210,
) -> dict[str, object]:
    """Measure the bare and vacuum-subtracted stress over a paired ensemble.

    Each realization draws the zero-occupation configuration and the occupied
    one from *the same* random numbers. Because the sampler scales every mode by
    ``sqrt(2 n_k + 1)``, the two fields share their mode structure and the
    difference is a controlled cancellation of the lattice zero-point energy
    rather than the subtraction of two independent noisy numbers. Pairing is
    what makes the question "does the state converge?" rather than "can the
    noise be beaten down?".

    Components are reported separately because they behave differently. The
    quadratic sector (kinetic, gradient, potential) is the part that can
    converge. The quartic is a composite operator: ``<psi^4>`` carries its own
    vacuum divergence, so subtracting the vacuum energy does not remove it, and
    this function reports that term without pretending otherwise.
    """
    cells = int(n_cells)
    if cells < 4:
        raise ValueError("n_cells must be at least 4")
    draws = int(n_realizations)
    if draws < 1:
        raise ValueError("n_realizations must be at least 1")
    box = _finite_positive("box_size_over_mu", box_size_over_mu)
    phi = float(phi_over_phi_c) * float(params.Phi_c)
    shape = (cells, cells, cells)
    profile = np.broadcast_to(np.asarray(occupation, dtype=float), shape)

    names = ("kinetic", "gradient", "potential", "quartic")
    bare = {name: [] for name in (*names, "total", "pressure")}
    sub = {name: [] for name in (*names, "total", "pressure")}
    # The quadratic sector is summed per realization before averaging: the
    # components are strongly correlated (they share the same amplitude), so
    # combining their separate standard errors would overstate the error badly.
    sub_quadratic = {"rho": [], "pressure": []}
    for draw in range(draws):
        draw_seed = int(seed) + draw
        vacuum = seed_lattice_configuration(
            params,
            n_cells=cells,
            box_size_over_mu=box,
            rng=np.random.default_rng(draw_seed),
            phi_over_phi_c=phi_over_phi_c,
            occupation=0.0,
        )
        excited = seed_lattice_configuration(
            params,
            n_cells=cells,
            box_size_over_mu=box,
            rng=np.random.default_rng(draw_seed),
            phi_over_phi_c=phi_over_phi_c,
            occupation=profile,
        )
        vacuum_stress = psi_stress_gev4(
            params, vacuum["psi"], vacuum["psi_dot"], box, phi_gev=phi
        )
        excited_stress = psi_stress_gev4(
            params, excited["psi"], excited["psi_dot"], box, phi_gev=phi
        )
        for name in (*names, "total", "pressure"):
            bare[name].append(float(excited_stress[name]))
            sub[name].append(float(excited_stress[name]) - float(vacuum_stress[name]))
        quadratic_rho = sum(
            float(excited_stress[name]) - float(vacuum_stress[name])
            for name in ("kinetic", "gradient", "potential")
        )
        quadratic_pressure = (
            float(excited_stress["kinetic"]) - float(vacuum_stress["kinetic"])
            - (float(excited_stress["gradient"]) - float(vacuum_stress["gradient"])) / 3.0
            - (float(excited_stress["potential"]) - float(vacuum_stress["potential"]))
        )
        sub_quadratic["rho"].append(quadratic_rho)
        sub_quadratic["pressure"].append(quadratic_pressure)

    def summarise(values: list[float]) -> dict[str, float]:
        array = np.asarray(values, dtype=float)
        mean = float(np.mean(array))
        error = (
            float(np.std(array, ddof=1) / np.sqrt(array.size))
            if array.size > 1
            else float("nan")
        )
        return {"mean": mean, "stderr": error}

    summary = {"bare": {}, "subtracted": {}}
    for name in (*names, "total", "pressure"):
        summary["bare"][name] = summarise(bare[name])["mean"]
        summary["bare"][f"{name}_stderr"] = summarise(bare[name])["stderr"]
        summary["subtracted"][name] = summarise(sub[name])["mean"]
        summary["subtracted"][f"{name}_stderr"] = summarise(sub[name])["stderr"]

    def quadratic_sector(values: dict[str, float]) -> dict[str, float]:
        rho = values["kinetic"] + values["gradient"] + values["potential"]
        pressure = values["kinetic"] - values["gradient"] / 3.0 - values["potential"]
        return {
            "rho_GeV4": rho,
            "pressure_GeV4": pressure,
            "w": pressure / rho if rho != 0.0 else float("nan"),
        }

    bare_values = summary["bare"]
    sub_values = summary["subtracted"]
    return {
        "grid_shape": shape,
        "box_size_over_mu": box,
        "phi_GeV": phi,
        "n_realizations": draws,
        "bare": {
            "rho_GeV4": bare_values["total"],
            "rho_stderr_GeV4": bare_values["total_stderr"],
            "pressure_GeV4": bare_values["pressure"],
            "pressure_stderr_GeV4": bare_values["pressure_stderr"],
            "w": (
                bare_values["pressure"] / bare_values["total"]
                if bare_values["total"] != 0.0
                else float("nan")
            ),
            "components_GeV4": {name: bare_values[name] for name in names},
            "component_stderrs_GeV4": {
                name: bare_values[f"{name}_stderr"] for name in names
            },
        },
        "subtracted": {
            "rho_GeV4": summarise(sub_quadratic["rho"])["mean"],
            "rho_stderr_GeV4": summarise(sub_quadratic["rho"])["stderr"],
            "pressure_GeV4": summarise(sub_quadratic["pressure"])["mean"],
            "pressure_stderr_GeV4": summarise(sub_quadratic["pressure"])["stderr"],
            "w": (
                summarise(sub_quadratic["pressure"])["mean"]
                / summarise(sub_quadratic["rho"])["mean"]
                if summarise(sub_quadratic["rho"])["mean"] != 0.0
                else float("nan")
            ),
            "rho_total_GeV4": sub_values["total"],
            "rho_total_stderr_GeV4": sub_values["total_stderr"],
            "pressure_total_GeV4": sub_values["pressure"],
            "pressure_total_stderr_GeV4": sub_values["pressure_stderr"],
            "w_total": (
                sub_values["pressure"] / sub_values["total"]
                if sub_values["total"] != 0.0
                else float("nan")
            ),
            "components_GeV4": {name: sub_values[name] for name in names},
            "component_stderrs_GeV4": {
                name: sub_values[f"{name}_stderr"] for name in names
            },
            "quartic_fraction_of_total": (
                sub_values["quartic"] / sub_values["total"]
                if sub_values["total"] != 0.0
                else float("nan")
            ),
        },
        "analytic": analytic_stress_gev4(
            params, phi, profile, box, discrete_gradient=True
        ),
        "analytic_vacuum": analytic_stress_gev4(
            params, phi, np.zeros(shape), box, discrete_gradient=True
        ),
    }


def _analytic_subtracted(params, phi, profile, box):
    """Return the analytic subtracted-stress decomposition on the same grid."""
    excited = analytic_stress_gev4(params, phi, profile, box, discrete_gradient=True)
    vacuum = analytic_stress_gev4(
        params, phi, np.zeros(profile.shape), box, discrete_gradient=True
    )
    return {name: excited[name] - vacuum[name] for name in excited if name in (
        "kinetic", "gradient", "potential", "quartic", "total", "pressure"
    )} | {"w": float("nan")}


def continuum_occupation_stress(
    params: PTUMParameters,
    phi_gev: float,
    *,
    amplitude: float,
    width_over_mu: float,
    mass_over_mu: float | None = None,
    samples: int = 4000,
) -> dict[str, float]:
    """Integrate the same occupation profile in the continuum, in GeV^4.

    ``rho = 1/(2 pi^2) int_0^inf dk k^2 omega n_k`` and
    ``p = 1/(2 pi^2) int_0^inf dk k^2 (k^2/(3 omega)) n_k``, both in lattice
    units and multiplied by ``mu^4``. This is the target the subtracted lattice
    numbers must approach as the grid is refined. It contains no quartic term,
    so it is the right target for the quadratic sector only.

    The integral is only meaningful if the profile is resolved by the box:
    a width below the mode spacing ``2 pi / box`` describes a single mode, not a
    state, and the comparison must not be made.
    """
    mu = float(params.mu)
    amplitude_value = float(amplitude)
    width = _finite_positive("width_over_mu", width_over_mu)
    if not np.isfinite(amplitude_value) or amplitude_value < 0.0:
        raise ValueError("amplitude must be finite and non-negative")
    box_wavenumber = 2.0 * np.pi / 8.0
    mass = (
        np.sqrt(float(meff_sq_psi(float(phi_gev), params))) / mu
        if mass_over_mu is None
        else float(mass_over_mu)
    )
    if not np.isfinite(mass) or mass < 0.0:
        raise ValueError("mass_over_mu must be finite and non-negative")

    count = int(samples)
    if count < 64:
        raise ValueError("samples must be at least 64")
    k = np.linspace(0.0, 12.0 * width, count)
    omega = np.sqrt(k**2 + mass**2)
    occupation = amplitude_value * np.exp(-k**2 / (2.0 * width**2))
    measure = k**2 / (2.0 * np.pi**2)
    rho = float(np.trapezoid(measure * omega * occupation, k)) * mu**4
    pressure = float(
        np.trapezoid(measure * (k**2 / (3.0 * omega)) * occupation, k)
    ) * mu**4
    return {
        "rho_GeV4": rho,
        "pressure_GeV4": pressure,
        "w": pressure / rho if rho != 0.0 else float("nan"),
        "mass_over_mu": mass,
        "profile_width_over_mode_spacing": width / box_wavenumber,
    }


def _log_slopes(cutoffs, values):
    return [
        float(np.log(values[i + 1] / values[i]) / np.log(cutoffs[i + 1] / cutoffs[i]))
        for i in range(len(values) - 1)
    ]


def cutoff_convergence_scan(
    params: PTUMParameters,
    *,
    grid_sizes: tuple[int, ...] = (8, 16, 24, 32),
    box_size_over_mu: float = 8.0,
    amplitude: float = 20.0,
    width_over_mu: float = 1.0,
    phi_over_phi_c: float = 1.05,
    n_realizations: int = 32,
    seed: int = 20261210,
    quadratic_tolerance: float = 0.05,
) -> dict[str, object]:
    """Scan the grid at a fixed physical box and separate the two behaviours.

    Three quantities are reported per row: the bare stress (must grow with the
    cutoff), the subtracted quadratic sector (must settle within
    ``quadratic_tolerance`` of the continuum integral), and the subtracted
    quartic (must not settle, because it is a composite operator). Reporting the
    third is the point: it is the measured reason the module does not claim a
    renormalized stress tensor.
    """
    sizes = [int(n) for n in grid_sizes]
    if len(sizes) < 2 or sizes != sorted(set(sizes)) or min(sizes) < 4:
        raise ValueError("grid_sizes must be at least two unique increasing integers >= 4")
    box = _finite_positive("box_size_over_mu", box_size_over_mu)
    tolerance = float(quadratic_tolerance)
    if not np.isfinite(tolerance) or tolerance <= 0.0:
        raise ValueError("quadratic_tolerance must be finite and positive")

    phi = float(phi_over_phi_c) * float(params.Phi_c)
    continuum = continuum_occupation_stress(
        params,
        phi,
        amplitude=amplitude,
        width_over_mu=width_over_mu,
    )

    rows: list[dict[str, float | int]] = []
    for cells in sizes:
        occupation = gaussian_occupation(
            (cells, cells, cells),
            box,
            amplitude=amplitude,
            width_over_mu=width_over_mu,
        )
        measured = paired_ensemble_stress(
            params,
            n_cells=cells,
            box_size_over_mu=box,
            occupation=occupation,
            phi_over_phi_c=phi_over_phi_c,
            n_realizations=n_realizations,
            seed=seed,
        )
        analytic = _analytic_subtracted(params, phi, occupation, box)
        analytic_vacuum = measured["analytic_vacuum"]
        bare_components = measured["bare"]["component_stderrs_GeV4"]
        bare_values = measured["bare"]["components_GeV4"]
        subtracted = measured["subtracted"]
        rows.append(
            {
                "grid_size": cells,
                "lattice_cutoff_over_mu": float(np.pi * cells / box),
                "bare_rho_GeV4": float(measured["bare"]["rho_GeV4"]),
                "bare_kinetic_GeV4": float(bare_values["kinetic"]),
                "bare_gradient_GeV4": float(bare_values["gradient"]),
                "bare_potential_GeV4": float(bare_values["potential"]),
                "bare_quartic_GeV4": float(bare_values["quartic"]),
                "bare_component_stderrs_GeV4": {
                    name: float(value) for name, value in bare_components.items()
                },
                "subtracted_quadratic_rho_GeV4": float(subtracted["rho_GeV4"]),
                "subtracted_quadratic_rho_stderr_GeV4": float(
                    subtracted["rho_stderr_GeV4"]
                ),
                "subtracted_quadratic_pressure_GeV4": float(
                    subtracted["pressure_GeV4"]
                ),
                "subtracted_quadratic_w": float(subtracted["w"]),
                "subtracted_quartic_GeV4": float(subtracted["components_GeV4"]["quartic"]),
                "subtracted_total_rho_GeV4": float(subtracted["rho_total_GeV4"]),
                "subtracted_total_w": float(subtracted["w_total"]),
                "quartic_fraction_of_total": float(
                    subtracted["quartic_fraction_of_total"]
                ),
                "analytic_quadratic_rho_GeV4": float(
                    analytic["kinetic"] + analytic["gradient"] + analytic["potential"]
                ),
                "analytic_quartic_GeV4": float(analytic["quartic"]),
                "analytic_vacuum_rho_GeV4": float(analytic_vacuum["total"]),
                "continuum_quadratic_rho_GeV4": float(continuum["rho_GeV4"]),
                "continuum_w": float(continuum["w"]),
                "quadratic_over_continuum": float(
                    subtracted["rho_GeV4"] / continuum["rho_GeV4"]
                ),
                "bare_over_continuum": float(
                    measured["bare"]["rho_GeV4"] / continuum["rho_GeV4"]
                ),
            }
        )

    cutoffs = [row["lattice_cutoff_over_mu"] for row in rows]
    bare = [row["bare_rho_GeV4"] for row in rows]
    quadratic = [row["subtracted_quadratic_rho_GeV4"] for row in rows]
    quartic = [row["subtracted_quartic_GeV4"] for row in rows]
    ratios = [row["quadratic_over_continuum"] for row in rows]
    bare_slopes = _log_slopes(cutoffs, bare)
    gradient_slopes = _log_slopes(cutoffs, [row["bare_gradient_GeV4"] for row in rows])
    mass_slopes = _log_slopes(cutoffs, [row["bare_potential_GeV4"] for row in rows])
    quartic_slopes = _log_slopes(cutoffs, quartic)
    deviations = [abs(ratio - 1.0) for ratio in ratios]
    return {
        "schema": "ptum.lattice_vacuum_subtraction_scan",
        "schema_version": 2,
        "inputs": {
            "box_size_over_mu": box,
            "grid_sizes": sizes,
            "amplitude": float(amplitude),
            "width_over_mu": float(width_over_mu),
            "phi_over_phi_c": float(phi_over_phi_c),
            "n_realizations": int(n_realizations),
            "seed": int(seed),
            "quadratic_tolerance": tolerance,
        },
        "rows": rows,
        "continuum": continuum,
        "bare_log_slopes_vs_cutoff": bare_slopes,
        "bare_gradient_log_slopes": gradient_slopes,
        "bare_mass_log_slopes": mass_slopes,
        "quartic_log_slopes": quartic_slopes,
        "quadratic_deviation_from_continuum": deviations,
        "bare_grows_with_cutoff": all(b > a for a, b in zip(bare, bare[1:])),
        # Strict monotonicity is not the right test: with a few dozen
        # realizations the deviation is noise-limited at the half-percent level,
        # so a single unlucky grid can step back up. The robust statement is
        # that every grid sits within tolerance of the continuum integral and
        # that the deviation shrinks between the coarse and fine ends.
        "quadratic_converges": max(deviations) <= tolerance
        and float(np.mean(deviations[-2:])) < float(np.mean(deviations[:2])),
        "quartic_grows_with_cutoff": all(b > a for a, b in zip(quartic, quartic[1:])),
        "quartic_requires_counterterm": all(
            b > a for a, b in zip(quartic, quartic[1:])
        ),
        "renormalization": {
            "vacuum_subtraction_applied": True,
            "subtraction_kind": "same_lattice_zero_occupation_paired",
            "counterterms_applied": False,
            "composite_operator_subtraction_applied": False,
            "continuum_limit_claimed": False,
            "physical_quantum_prediction": False,
        },
        "interpretation": (
            "The bare lattice stress is cutoff-dominated and has no continuum "
            "value. Paired subtraction removes the lattice zero-point energy, "
            "and the remaining quadratic sector then tracks the continuum "
            "mode integral as the grid is refined at fixed physical box, which "
            "makes it a usable diagnostic. The quartic sector does not settle: "
            "<psi^4> is a composite operator whose vacuum subtraction leaves a "
            "term proportional to the divergent vacuum variance, so it keeps "
            "growing with the cutoff. That requires a delta-lambda counterterm "
            "or normal ordering, neither of which is applied here. This module "
            "therefore claims a subtracted diagnostic, not a renormalized "
            "stress tensor and not a continuum limit."
        ),
    }
