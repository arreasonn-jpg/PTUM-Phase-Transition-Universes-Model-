"""Plane-wave dispersion cross-check between the lattice and linear mode theory.

Why this test exists
--------------------
The homogeneous-limit test (``test_ptum_twofield_lattice_homogeneous_limit.py``)
pins every normalisation coefficient that survives when all gradients vanish.
It says nothing about the spatial operator, because uniform data has no gradient.

This test closes that gap. A small-amplitude ``psi`` plane wave is placed on a
uniform, slowly evolving ``Phi`` background in the stable phase, and its
evolution is compared with the linear mode equation

    psi_ddot + 3H psi_dot + (k_disc^2 / a^2 + m_eff^2(Phi)) psi = 0

integrated against the lattice's *own* background histories. The reference
integrator is written here from the equation and shares no code with the
solver.

The expected discrete momentum is not the continuum ``k``. The periodic central
Laplacian used by the lattice has the exact eigenvalue

    k_disc^2 = 4 sin^2(k dx / 2) / dx^2

for the mode ``cos(k x)``, so a correct lattice must reproduce the linear
evolution with ``k_disc``. Feeding the naive ``k^2`` instead must fail, and the
size of that failure must shrink quadratically under refinement -- which is what
demonstrates that the spatial operator is second-order accurate rather than
merely "close".

Measured on the audited head (box L = 8/mu, k = 2 pi / L, tau in [0, 2], Phi =
1.05 Phi_c):

    n =  8: |lattice - linear(k_disc)| = 3.07e-9   |lattice - linear(k)| = 1.32e-2
    n = 16:                             3.08e-9                              3.35e-3
    n = 32:                             3.12e-9                              8.41e-4

The discrete-dispersion agreement is resolution independent at ~3e-9, i.e. it is
set by background interpolation and solver tolerance, not by the grid; the
naive-k^2 deviation falls by 3.94x and 3.99x per refinement.
"""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline

from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_twofield_lattice import run_twofield_lattice_waterfall

# Agreement achievable with the exact discrete dispersion (measured ~3.1e-9),
# with a 30x margin so solver noise cannot flake the test.
DISCRETE_DISPERSION_TOLERANCE = 1.0e-7

BOX_SIZE_OVER_MU = 8.0
TAU_END = 2.0
N_OUTPUT_POINTS = 201
MODE_AMPLITUDE_OVER_PSI0 = 1.0e-6
FUEL_FIELD_OVER_PHI_C = 1.05  # stable phase: m_eff^2 > 0, oscillatory mode

_RUN_CACHE: dict[int, dict[str, object]] = {}


def _parameters():
    return PTUMParameters(V0=1.0e56)


def _run_mode_lattice(n_cells):
    """Lattice run of a single cos(k x) psi mode on a uniform Phi background."""
    if n_cells in _RUN_CACHE:
        return _RUN_CACHE[n_cells]

    params = _parameters()
    dx = BOX_SIZE_OVER_MU / n_cells
    k_comoving = 2.0 * np.pi / BOX_SIZE_OVER_MU
    coordinate = np.arange(n_cells, dtype=float) * dx
    wave = np.cos(k_comoving * coordinate)
    shape = (n_cells, n_cells, n_cells)

    result = run_twofield_lattice_waterfall(
        params,
        Phi_initial=np.full(shape, FUEL_FIELD_OVER_PHI_C * params.Phi_c),
        Phi_dot_initial=np.full(shape, -0.002 * params.mu * params.Phi_c),
        psi_initial=np.broadcast_to(
            MODE_AMPLITUDE_OVER_PSI0 * params.psi_0 * wave[:, None, None], shape
        ).copy(),
        psi_dot_initial=np.zeros(shape),
        box_size_over_mu=BOX_SIZE_OVER_MU,
        tau_span=(0.0, TAU_END),
        n_output_points=N_OUTPUT_POINTS,
        rtol=1.0e-12,
        atol=1.0e-15,
    )

    # Cell (0, 0, 0) sits at k x = 0, where cos(k x) = 1, so it carries the
    # full mode amplitude.
    mode_history = np.asarray(result["psi"])[:, 0, 0, 0] / params.psi_0
    cache = {
        "dx": dx,
        "k_comoving": k_comoving,
        "k_squared_discrete": 4.0 * np.sin(k_comoving * dx / 2.0) ** 2 / dx**2,
        "k_squared_continuum": k_comoving**2,
        "mode_history": mode_history,
        "tau": np.asarray(result["tau"], dtype=float),
        "scale_factor": np.asarray(result["scale_factor"], dtype=float),
        "hubble_over_mu": np.asarray(result["H_over_mu"], dtype=float),
        "phi_mean": np.asarray(result["Phi_mean"], dtype=float),
        "psi_snapshot": np.asarray(result["psi"], dtype=float),
    }
    _RUN_CACHE[n_cells] = cache
    return cache


def _linear_mode_solution(case, k_squared):
    """Integrate the linear mode equation on the lattice's own background."""
    params = _parameters()
    mu = params.mu
    tau = case["tau"]
    scale_factor = CubicSpline(tau, case["scale_factor"])
    hubble = CubicSpline(tau, case["hubble_over_mu"])
    fuel = CubicSpline(tau, case["phi_mean"])

    def rhs(time, state):
        mode, mode_dot = state
        mass_squared_over_mu2 = meff_sq_psi(float(fuel(time)), params) / mu**2
        return [
            mode_dot,
            -3.0 * hubble(time) * mode_dot
            - (k_squared / scale_factor(time) ** 2 + mass_squared_over_mu2) * mode,
        ]

    mode_history = case["mode_history"]
    solution = solve_ivp(
        rhs,
        (float(tau[0]), float(tau[-1])),
        [float(mode_history[0]), 0.0],
        t_eval=tau,
        method="DOP853",
        rtol=1.0e-12,
        atol=1.0e-16,
    )
    assert solution.success, solution.message
    return solution.y[0]


def _relative_deviation(lattice_history, reference_history):
    scale = float(np.max(np.abs(reference_history)))
    assert scale > 0.0
    return float(np.max(np.abs(lattice_history - reference_history)) / scale)


def test_mode_amplitude_is_small_enough_to_be_linear():
    """The mode must stay in the linear regime for the comparison to mean anything."""
    params = _parameters()
    case = _run_mode_lattice(8)
    history = case["mode_history"]
    # The psi^3 term relative to the mass term is lambda psi^2 / m_eff^2; keep it
    # at the 1e-12 level so the lattice is genuinely solving the linear equation.
    psi_peak = float(np.max(np.abs(history))) * params.psi_0
    mass_squared = meff_sq_psi(FUEL_FIELD_OVER_PHI_C * params.Phi_c, params)
    assert mass_squared > 0.0, "test must run in the stable phase"
    assert params.lambda_psi * psi_peak**2 / mass_squared < 1.0e-10


def test_plane_wave_matches_linear_mode_equation_with_discrete_dispersion():
    """The lattice must reproduce the linear mode equation using k_disc^2."""
    for n_cells in (8, 16):
        case = _run_mode_lattice(n_cells)
        reference = _linear_mode_solution(case, case["k_squared_discrete"])
        deviation = _relative_deviation(case["mode_history"], reference)
        assert deviation < DISCRETE_DISPERSION_TOLERANCE, (n_cells, deviation)


def test_linear_evolution_preserves_the_plane_wave_shape():
    """No spurious mode coupling: the spatial shape must be frozen at linear order."""
    for n_cells in (8, 16):
        case = _run_mode_lattice(n_cells)
        # The mode varies along one axis only, so a single grid line carries it.
        history = case["psi_snapshot"][:, :, 0, 0]
        base = history[0]
        base_norm_squared = float(base @ base)
        assert base_norm_squared > 0.0
        # Project every time slice onto the initial profile. A linear evolution
        # keeps the profile fixed, so the residual after projection must vanish;
        # any spurious mode coupling shows up here. Cells with cos(k x) = 0 are
        # harmless because the projection never divides by a local value.
        amplitudes = (history @ base) / base_norm_squared
        residual = history - np.outer(amplitudes, base)
        scale = float(np.max(np.abs(amplitudes))) * np.sqrt(base_norm_squared)
        assert scale > 0.0
        assert float(np.max(np.abs(residual))) / scale < 1.0e-9, n_cells


def test_naive_continuum_dispersion_is_rejected():
    """Negative control: feeding the continuum k^2 instead of k_disc^2 must fail."""
    for n_cells in (8, 16, 32):
        case = _run_mode_lattice(n_cells)
        reference = _linear_mode_solution(case, case["k_squared_continuum"])
        deviation = _relative_deviation(case["mode_history"], reference)
        assert deviation > DISCRETE_DISPERSION_TOLERANCE, (n_cells, deviation)


def test_dispersion_error_converges_at_second_order():
    """The naive-k^2 deviation must fall by ~4x per refinement of the grid."""
    deviations = []
    for n_cells in (8, 16, 32):
        case = _run_mode_lattice(n_cells)
        reference = _linear_mode_solution(case, case["k_squared_continuum"])
        deviations.append(_relative_deviation(case["mode_history"], reference))

    assert deviations[0] > deviations[1] > deviations[2] > 0.0
    for coarse, fine in zip(deviations, deviations[1:]):
        ratio = coarse / fine
        assert 3.5 < ratio < 4.5, (deviations, ratio)

    # The observed order, reported so a regression surfaces as a number.
    orders = [
        float(np.log(coarse / fine) / np.log(2.0))
        for coarse, fine in zip(deviations, deviations[1:])
    ]
    assert all(1.8 < order < 2.2 for order in orders), orders
