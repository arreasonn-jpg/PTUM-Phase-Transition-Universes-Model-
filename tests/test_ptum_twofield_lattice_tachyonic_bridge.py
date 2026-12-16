"""Tachyonic-band bridge: lattice mode growth vs linear mode theory.

Why this test exists
--------------------
``test_ptum_twofield_lattice_dispersion.py`` validates the spatial operator and
the ``k^2/a^2`` coefficient in the *stable* phase, where the mode only
oscillates. Gate 5/6 depend on the opposite regime: the waterfall crossing, where
``m_eff^2(Phi)`` changes sign and infrared modes grow exponentially.

This test carries a single ``cos(k x)`` psi mode through the threshold
``Phi = Phi_c`` on the lattice and compares its full history against the linear
mode equation

    psi'' + 3h psi' + (k_disc^2/a^2 + m_eff^2(Phi)/mu^2) psi = 0

integrated on the lattice's own ``a(tau)``, ``h(tau)``, ``Phi(tau)`` histories by
a reference that shares no code with the solver.

What this establishes
---------------------
1. The lattice reproduces the linear tachyonic amplification to ~1e-11 relative
   over the whole crossing, not just at the final time.
2. The growth is caused by the crossing: before ``Phi = Phi_c`` the mode amplitude
   is preserved to 1.0000 and only post-crossing amplification appears.
3. The amplification factor converges at second order under refinement, so
   ``A_k`` is a meaningful physical number rather than a grid artefact.
4. The naive continuum dispersion fails in this band too, so the check is not
   insensitive.

What this does NOT establish (Gate 5/6 stay open)
-------------------------------------------------
The mode is *classically* seeded with an explicit amplitude. There is no quantum
vacuum state, no mode-function normalization, no backreaction of the mode on
``Phi`` or on ``a``, no rescattering, and no momentum integration over a converged
band. The background is supplied, not self-consistent. This is the correct
comparison of two solvers on common ground, not a waterfall prediction.

Measured on the audited head (box L = 8/mu, k = 2 pi/L, Phi_0 = 1.02 Phi_c,
dPhi/dtau = -0.02 Phi_c, crossing at tau = 1.005, tau in [0, 6]):

    n =  8: A = 4348.7   |lattice - linear| = 8.1e-12   naive-k^2 = 1.38e-2
    n = 16: A = 4305.0   |lattice - linear| = 7.0e-12   naive-k^2 = 3.60e-3
    n = 32: A = 4293.5                                   naive-k^2 = 9.08e-4

    A(n=8) - A(n=16) = 43.7,  A(n=16) - A(n=32) = 11.5  -> ratio 3.80
"""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline

from ptum_task1_simulation import PTUMParameters, meff_sq_psi
from ptum_twofield_lattice import run_twofield_lattice_waterfall

# Agreement achievable with the exact discrete dispersion (measured <= 2.4e-11),
# with a 400x margin.
TACHYONIC_MATCH_TOLERANCE = 1.0e-8

BOX_SIZE_OVER_MU = 8.0
TAU_END = 6.0
N_OUTPUT_POINTS = 401
INITIAL_FUEL_OVER_PHI_C = 1.02
FUEL_RATE_OVER_MU_PHI_C = -0.02
MODE_AMPLITUDE_OVER_PSI0 = 1.0e-8

_RUN_CACHE: dict[int, dict[str, object]] = {}


def _parameters():
    return PTUMParameters(V0=1.0e56)


def _run_crossing(n_cells):
    """Evolve one cos(k x) psi mode through Phi = Phi_c on the lattice."""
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
        Phi_initial=np.full(shape, INITIAL_FUEL_OVER_PHI_C * params.Phi_c),
        Phi_dot_initial=np.full(
            shape, FUEL_RATE_OVER_MU_PHI_C * params.mu * params.Phi_c
        ),
        psi_initial=np.broadcast_to(
            MODE_AMPLITUDE_OVER_PSI0 * params.psi_0 * wave[:, None, None], shape
        ).copy(),
        psi_dot_initial=np.zeros(shape),
        box_size_over_mu=BOX_SIZE_OVER_MU,
        tau_span=(0.0, TAU_END),
        n_output_points=N_OUTPUT_POINTS,
        rtol=1.0e-12,
        atol=1.0e-18,
    )

    tau = np.asarray(result["tau"], dtype=float)
    fuel = np.asarray(result["Phi_mean"], dtype=float)
    offsets = fuel - params.Phi_c
    sign_change = np.where(np.diff(np.sign(offsets)) != 0)[0]
    assert sign_change.size >= 1, "the fuel field must cross Phi_c in this interval"
    crossing_index = int(sign_change[0])

    # The mode varies along one axis only, so one grid line carries it.
    mode_line = np.asarray(result["psi"])[:, :, 0, 0] / params.psi_0
    mode_amplitude_history = mode_line[:, 0]  # cell at k x = 0, cos = 1

    cache = {
        "dx": dx,
        "k_comoving": k_comoving,
        "k_squared_discrete": 4.0 * np.sin(k_comoving * dx / 2.0) ** 2 / dx**2,
        "k_squared_continuum": k_comoving**2,
        "mode_amplitude_history": mode_amplitude_history,
        "mode_line": mode_line,
        "crossing_index": crossing_index,
        "crossing_tau": float(tau[crossing_index]),
        "tau": tau,
        "scale_factor": np.asarray(result["scale_factor"], dtype=float),
        "hubble_over_mu": np.asarray(result["H_over_mu"], dtype=float),
        "phi_mean": fuel,
        "effective_mass_squared_over_mu2": np.asarray(
            [meff_sq_psi(value, params) / params.mu**2 for value in fuel]
        ),
    }
    _RUN_CACHE[n_cells] = cache
    return cache


def amplitude_history(case):
    """Mode amplitude normalized to its initial value."""
    history = np.asarray(case["mode_amplitude_history"], dtype=float)
    assert history[0] != 0.0
    return history / history[0]


def linear_amplification_history(case, k_squared):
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

    solution = solve_ivp(
        rhs,
        (float(tau[0]), float(tau[-1])),
        [1.0, 0.0],
        t_eval=tau,
        method="DOP853",
        rtol=1.0e-13,
        atol=1.0e-20,
    )
    assert solution.success, solution.message
    return solution.y[0] / solution.y[0][0]


def _max_relative_deviation(lattice_history, reference_history):
    scale = float(np.max(np.abs(reference_history)))
    assert scale > 0.0
    return float(np.max(np.abs(lattice_history - reference_history)) / scale)


def test_the_mode_is_far_below_the_nonlinear_threshold():
    """The lattice must be solving the linear equation for this comparison to hold."""
    params = _parameters()
    for n_cells in (8, 16):
        case = _run_crossing(n_cells)
        peak = float(np.max(np.abs(case["mode_amplitude_history"]))) * params.psi_0
        mass_squared = abs(float(np.min(case["effective_mass_squared_over_mu2"]))) * params.mu**2
        assert mass_squared > 0.0
        # lambda psi^2 / |m_eff^2| is the size of the omitted psi^3 term.
        assert params.lambda_psi * peak**2 / mass_squared < 1.0e-5


def test_amplification_history_matches_linear_mode_theory():
    """The lattice must reproduce the full tachyonic history, not just its endpoint."""
    for n_cells in (8, 16):
        case = _run_crossing(n_cells)
        lattice = amplitude_history(case)
        reference = linear_amplification_history(case, case["k_squared_discrete"])
        deviation = _max_relative_deviation(lattice, reference)
        assert deviation < TACHYONIC_MATCH_TOLERANCE, (n_cells, deviation)


def test_growth_is_caused_by_the_threshold_crossing():
    """Before Phi = Phi_c the amplitude must be preserved; after it must grow."""
    case = _run_crossing(8)
    lattice = amplitude_history(case)
    crossing = case["crossing_index"]
    assert crossing > 5

    pre_crossing_peak = float(np.max(np.abs(lattice[:crossing])))
    assert pre_crossing_peak <= 1.01, pre_crossing_peak

    final_amplification = float(abs(lattice[-1]))
    assert final_amplification > 1.0e3, final_amplification

    # And the effective mass must actually have changed sign at the crossing.
    mass_squared = case["effective_mass_squared_over_mu2"]
    assert mass_squared[0] > 0.0
    assert mass_squared[-1] < 0.0


def test_analysis_mode_shape_is_preserved_through_the_crossing():
    """No spurious mode mixing while the mass term changes sign."""
    for n_cells in (8, 16):
        case = _run_crossing(n_cells)
        history = case["mode_line"]
        base = history[0]
        base_norm_squared = float(base @ base)
        assert base_norm_squared > 0.0
        amplitudes = (history @ base) / base_norm_squared
        residual = history - np.outer(amplitudes, base)
        scale = float(np.max(np.abs(amplitudes))) * np.sqrt(base_norm_squared)
        assert scale > 0.0
        assert float(np.max(np.abs(residual))) / scale < 1.0e-8, n_cells


def test_naive_continuum_dispersion_is_rejected_in_the_tachyonic_band():
    """Negative control: k^2 instead of k_disc^2 must fail here too."""
    for n_cells in (8, 16, 32):
        case = _run_crossing(n_cells)
        lattice = amplitude_history(case)
        reference = linear_amplification_history(case, case["k_squared_continuum"])
        deviation = _max_relative_deviation(lattice, reference)
        assert deviation > TACHYONIC_MATCH_TOLERANCE, (n_cells, deviation)


def test_amplification_factor_converges_at_second_order():
    """A_k is a physical number only if it converges under refinement."""
    amplifications = []
    for n_cells in (8, 16, 32):
        case = _run_crossing(n_cells)
        amplifications.append(float(abs(amplitude_history(case)[-1])))

    fine = amplifications[2]
    assert amplifications[0] > amplifications[1] > amplifications[2] > 1.0e3
    # Successive differences must fall by ~4x for a second-order operator.
    coarse_gap = amplifications[0] - amplifications[1]
    fine_gap = amplifications[1] - amplifications[2]
    assert fine_gap > 0.0
    ratio = coarse_gap / fine_gap
    assert 3.0 < ratio < 5.0, (amplifications, ratio)

    observed_order = float(np.log(ratio) / np.log(2.0))
    assert 1.5 < observed_order < 2.5, observed_order

    # Richardson estimate of the continuum amplification, with the residual gap
    # reported as the discretisation uncertainty of the measured value.
    continuum_estimate = fine - fine_gap / 3.0
    assert abs(continuum_estimate - fine) / continuum_estimate < 5.0e-3
