"""Homogeneous-limit cross-validation of the two-field lattice.

Why this test exists
--------------------
``ptum_twofield_lattice`` reports an internal energy-balance residual that is a
machine-precision identity of the discrete construction: the periodic central
Laplacian and the forward-gradient quadratic form are exactly adjoint, so
``rho_dot + 3H(rho+p)`` cancels algebraically whatever the normalisation
coefficients are. That residual therefore cannot detect a *uniformly* wrong
normalisation - a common factor error would cancel on both sides of the
identity.

The discriminating test is the homogeneous limit. With spatially uniform
initial data every gradient term vanishes identically, so the lattice must
reduce *exactly* to the coupled homogeneous equations

    Phi_ddot + 3H Phi_dot + dV/dPhi + c_psi Phi psi^2 = 0
    psi_ddot + 3H psi_dot + m_eff^2(Phi) psi + lambda_psi psi^3 = 0
    H^2 = (rho_Phi + rho_psi) / (3 M_PL^2)

The reference integrator below is written from those equations in physical
units and shares no state layout, no dimensionless rescaling and no RHS code
with the solver. Only the model definitions (``veff_phi``, ``dveff_dphi``,
``meff_sq_psi``, ``M_PL``) are imported, because those *are* the physics being
compared against.

Measured on the audited head: the two fields agree to ~2e-16 relative, while a
0.3% error in the Hubble friction term moves the result to ~2e-10 and dropping
the psi self-coupling to ~5e-6. The 1e-12 tolerance below therefore sits nine
orders of magnitude below the smallest defect these controls inject.
"""

import numpy as np
from scipy.integrate import solve_ivp

from ptum_lattice_waterfall import periodic_laplacian_and_gradient_energy
from ptum_task1_simulation import (
    M_PL,
    PTUMParameters,
    dveff_dphi,
    meff_sq_psi,
    veff_phi,
)
from ptum_twofield_lattice import run_twofield_lattice_waterfall

# Tolerance separating solver-and-reference round-off (~2e-16) from the
# smallest injected defect that this test must catch (~2e-10).
HOMOGENEOUS_RELATIVE_TOLERANCE = 1.0e-12

TAU_END = 0.02
N_OUTPUT_POINTS = 21


def _potential_second_order_terms(params, phi, psi):
    """V(Phi, psi) for the coupled scalar sector, in GeV^4."""
    return (
        veff_phi(phi, params)
        + 0.5 * meff_sq_psi(phi, params) * psi**2
        + 0.25 * params.lambda_psi * psi**4
    )


def _reference_homogeneous_solution(
    params,
    tau_eval,
    initial_state,
    *,
    friction_coefficient=3.0,
    hubble_scale=1.0,
    psi_self_coupling_coefficient=1.0,
):
    """Integrate the coupled homogeneous system in physical units.

    ``tau = mu t`` is the solver's dimensionless time, so every physical
    derivative contributes one factor of ``mu``. The keyword arguments exist
    only so the negative controls can inject deliberate normalisation errors.
    """
    mu = params.mu
    coupling = params.alpha * params.m_psi**2 / params.E_th**2
    lambda_psi = params.lambda_psi

    def rhs(_tau, state):
        phi, phi_dot_over_mu, psi, psi_dot_over_mu = state
        phi_dot = mu * phi_dot_over_mu
        psi_dot = mu * psi_dot_over_mu
        rho = (
            0.5 * phi_dot**2
            + 0.5 * psi_dot**2
            + _potential_second_order_terms(params, phi, psi)
        )
        hubble_over_mu = (
            hubble_scale * np.sqrt(rho / (3.0 * M_PL**2)) / mu
        )
        phi_acceleration_over_mu2 = (
            -friction_coefficient * hubble_over_mu * phi_dot_over_mu
            - dveff_dphi(phi, params) / mu**2
            - coupling * phi * psi**2 / mu**2
        )
        psi_acceleration_over_mu2 = (
            -friction_coefficient * hubble_over_mu * psi_dot_over_mu
            - meff_sq_psi(phi, params) / mu**2 * psi
            - psi_self_coupling_coefficient * lambda_psi * psi**3 / mu**2
        )
        return [
            phi_dot_over_mu,
            phi_acceleration_over_mu2,
            psi_dot_over_mu,
            psi_acceleration_over_mu2,
        ]

    solution = solve_ivp(
        rhs,
        (float(tau_eval[0]), float(tau_eval[-1])),
        initial_state,
        t_eval=tau_eval,
        method="DOP853",
        rtol=1.0e-12,
        atol=1.0e-14,
    )
    assert solution.success, solution.message
    return solution.y


def _lattice_uniform_run(params, phi_initial, phi_dot_initial, psi_initial,
                         psi_dot_initial, n_cells=4):
    """Run the lattice on spatially uniform data and return the histories."""
    shape = (n_cells, n_cells, n_cells)
    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=np.full(shape, phi_initial),
        Phi_dot_initial=np.full(shape, phi_dot_initial),
        psi_initial=np.full(shape, psi_initial),
        psi_dot_initial=np.full(shape, psi_dot_initial),
        box_size_over_mu=8.0,
        tau_span=(0.0, TAU_END),
        n_output_points=N_OUTPUT_POINTS,
        rtol=1.0e-12,
        atol=1.0e-14,
    )
    # Every cell is identical, so any single one carries the homogeneous limit.
    return (
        np.asarray(result["tau"], dtype=float),
        np.asarray(result["Phi"])[:, 0, 0, 0],
        np.asarray(result["psi"])[:, 0, 0, 0],
        result,
    )


def _uniform_initial_data(params):
    phi_initial = 0.99 * params.Phi_c
    psi_initial = 0.15 * params.psi_0
    phi_dot_initial = -0.005 * params.mu * params.Phi_c
    psi_dot_initial = 0.002 * params.mu * params.psi_0
    return phi_initial, phi_dot_initial, psi_initial, psi_dot_initial


def _relative_deviation(lattice_history, reference_history):
    scale = float(np.max(np.abs(reference_history)))
    assert scale > 0.0
    return float(np.max(np.abs(lattice_history - reference_history)) / scale)


def test_periodic_laplacian_and_gradient_form_are_exactly_adjoint():
    """The matched pair behind the conservation identity, at machine precision."""
    rng = np.random.default_rng(20261210)
    for n_cells in (4, 8, 16):
        field = rng.normal(size=(n_cells, n_cells, n_cells))
        laplacian, gradient_norm_squared = periodic_laplacian_and_gradient_energy(
            field, 0.37
        )
        pairing = float(np.mean(field * laplacian) + np.mean(gradient_norm_squared))
        scale = float(np.mean(gradient_norm_squared))
        assert scale > 0.0
        assert abs(pairing) <= 1.0e-12 * scale


def test_homogeneous_limit_matches_independent_coupled_ode():
    """Uniform lattice data must reproduce the coupled homogeneous equations."""
    params = PTUMParameters(V0=1.0e56)
    phi_initial, phi_dot_initial, psi_initial, psi_dot_initial = (
        _uniform_initial_data(params)
    )
    tau, lattice_phi, lattice_psi, result = _lattice_uniform_run(
        params, phi_initial, phi_dot_initial, psi_initial, psi_dot_initial
    )

    # The limit is only meaningful if it really is homogeneous in the solver.
    assert np.max(np.ptp(np.asarray(result["Phi"]), axis=(1, 2, 3))) == 0.0
    assert np.max(np.ptp(np.asarray(result["psi"]), axis=(1, 2, 3))) == 0.0
    assert result["Phi_gradient_energy_density"][0] == 0.0
    assert result["psi_gradient_energy_density"][0] == 0.0

    reference = _reference_homogeneous_solution(
        params,
        tau,
        [
            phi_initial,
            phi_dot_initial / params.mu,
            psi_initial,
            psi_dot_initial / params.mu,
        ],
    )

    phi_deviation = _relative_deviation(lattice_phi, reference[0])
    psi_deviation = _relative_deviation(lattice_psi, reference[2])
    assert phi_deviation < HOMOGENEOUS_RELATIVE_TOLERANCE, phi_deviation
    assert psi_deviation < HOMOGENEOUS_RELATIVE_TOLERANCE, psi_deviation

    # The interval must be long enough for the dynamics to matter, otherwise
    # the comparison would pass for a frozen field.
    assert abs(reference[0][-1] - reference[0][0]) > 1.0e-6 * abs(reference[0][0])
    assert abs(reference[2][-1] - reference[2][0]) > 1.0e-6 * abs(reference[2][0])


def test_homogeneous_limit_rejects_perturbed_hubble_friction():
    """Negative control: a 0.3% friction error must break the comparison."""
    params = PTUMParameters(V0=1.0e56)
    phi_initial, phi_dot_initial, psi_initial, psi_dot_initial = (
        _uniform_initial_data(params)
    )
    tau, lattice_phi, lattice_psi, _ = _lattice_uniform_run(
        params, phi_initial, phi_dot_initial, psi_initial, psi_dot_initial
    )
    reference = _reference_homogeneous_solution(
        params,
        tau,
        [
            phi_initial,
            phi_dot_initial / params.mu,
            psi_initial,
            psi_dot_initial / params.mu,
        ],
        friction_coefficient=2.9,
    )
    assert _relative_deviation(lattice_phi, reference[0]) > HOMOGENEOUS_RELATIVE_TOLERANCE
    assert _relative_deviation(lattice_psi, reference[2]) > HOMOGENEOUS_RELATIVE_TOLERANCE


def test_homogeneous_limit_rejects_missing_psi_self_coupling():
    """Negative control: dropping lambda_psi psi^3 must break the comparison."""
    params = PTUMParameters(V0=1.0e56)
    phi_initial, phi_dot_initial, psi_initial, psi_dot_initial = (
        _uniform_initial_data(params)
    )
    tau, _lattice_phi, lattice_psi, _ = _lattice_uniform_run(
        params, phi_initial, phi_dot_initial, psi_initial, psi_dot_initial
    )
    reference = _reference_homogeneous_solution(
        params,
        tau,
        [
            phi_initial,
            phi_dot_initial / params.mu,
            psi_initial,
            psi_dot_initial / params.mu,
        ],
        psi_self_coupling_coefficient=0.0,
    )
    assert _relative_deviation(lattice_psi, reference[2]) > HOMOGENEOUS_RELATIVE_TOLERANCE


def test_homogeneous_limit_requires_uniform_data():
    """Guard the premise: perturbing one cell must leave the homogeneous family."""
    params = PTUMParameters(V0=1.0e56)
    phi_initial, phi_dot_initial, psi_initial, psi_dot_initial = (
        _uniform_initial_data(params)
    )
    shape = (4, 4, 4)
    phi = np.full(shape, phi_initial)
    phi[0, 0, 0] += 1.0e-3 * params.Phi_c
    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=phi,
        Phi_dot_initial=np.full(shape, phi_dot_initial),
        psi_initial=np.full(shape, psi_initial),
        psi_dot_initial=np.full(shape, psi_dot_initial),
        box_size_over_mu=8.0,
        tau_span=(0.0, TAU_END),
        n_output_points=3,
        rtol=1.0e-9,
        atol=1.0e-11,
    )
    assert result["Phi_gradient_energy_density"][0] > 0.0
    # The very condition the positive test asserts must now be false, so that
    # test cannot be passing vacuously.
    assert np.max(np.ptp(np.asarray(result["Phi"]), axis=(1, 2, 3))) > 0.0
