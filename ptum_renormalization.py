"""Local one-loop UV coefficient for the coupled PTUM scalar sector.

This module derives the bulk heat-kernel a_2 coefficient for the Gaussian
(two-real-scalar) fluctuation operator built from the common tree-level
PTUM potential. It is a UV-pole oracle, not a renormalization prescription.

The curvature invariants passed to scalar_heat_kernel_a2 must use the same
Euclidean Laplace-type convention as
    D_E = -nabla_E^2 I + Hessian(V) + Xi R_E.
The bulk coefficient helper omits covariant total derivatives. A separate
helper returns the local scalar total-derivative contribution and its
current, but does not integrate boundary fluxes or include boundary/
initial-surface heat-kernel coefficients. No finite counterterms, CTP
state-dependent terms, stress tensor, or real-time backreaction are computed.
"""
from __future__ import annotations

import numpy as np

from ptum_task1_simulation import M_PL, PTUMParameters, meff_sq_psi


def _finite_real_scalar(name: str, value: float) -> float:
    if isinstance(value, (bool, np.bool_)):
        raise ValueError(f"{name} must be a finite real scalar")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite real scalar") from exc
    if not np.isfinite(result):
        raise ValueError(f"{name} must be a finite real scalar")
    return result


def ptum_scalar_hessian(
    Phi: float,
    psi: float,
    params: PTUMParameters,
) -> np.ndarray:
    """Return d^2 V(Phi,psi)/d(Phi,psi)^2 in the canonical field basis.

    V = V_eff(Phi) + m_eff^2(Phi) psi^2/2 + lambda_psi psi^4/4,
    m_eff^2 = c_psi Phi^2 - m_psi^2,
    c_psi = alpha m_psi^2 / E_th^2.
    The matrix has units GeV^2. Negative eigenvalues in the tachyonic
    region are allowed; no static logarithm is evaluated.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    required = {
        "V0": params.V0,
        "lambda_phi": params.lambda_phi,
        "Phi_c": params.Phi_c,
        "m_psi": params.m_psi,
        "E_th": params.E_th,
        "lambda_psi": params.lambda_psi,
    }
    for name, value in required.items():
        _finite_real_scalar(name, value)
    if params.V0 <= 0.0 or params.lambda_phi < 0.0:
        raise ValueError("V0 must be positive and lambda_phi non-negative")
    if params.Phi_c <= 0.0 or params.m_psi <= 0.0 or params.E_th <= 0.0:
        raise ValueError("Phi_c, m_psi and E_th must be positive")
    if params.lambda_psi < 0.0:
        raise ValueError("lambda_psi must be non-negative")

    x = params.lambda_phi * (phi / M_PL) ** 2
    c_psi = params.alpha * params.m_psi**2 / params.E_th**2
    d2v_phi = (
        2.0 * params.V0 * params.lambda_phi / M_PL**2
        * np.exp(-x) * (1.0 - 2.0 * x)
        + c_psi * waterfall**2
    )
    mixed = 2.0 * c_psi * phi * waterfall
    d2v_psi = (
        float(meff_sq_psi(phi, params))
        + 3.0 * params.lambda_psi * waterfall**2
    )
    hessian = np.array([[d2v_phi, mixed], [mixed, d2v_psi]], dtype=float)
    if not np.all(np.isfinite(hessian)):
        raise ValueError("PTUM scalar Hessian overflowed or became non-finite")
    return hessian


def scalar_heat_kernel_a2(
    hessian_gev2: np.ndarray,
    xi: float | tuple[float, ...] | list[float] | np.ndarray,
    *,
    ricci_scalar_gev2: float,
    riemann_squared_gev4: float,
    ricci_tensor_squared_gev4: float,
) -> dict[str, object]:
    """Return the bulk a_2 coefficient for N coupled real scalar fields.

    For D_E = -nabla_E^2 I + H + Xi R_E, with trivial field-space
    connection, modulo covariant total derivatives:
      a_2 = 1/2 tr[(H + (Xi - I/6) R_E)^2]
            + N/180 (Riemann^2 - RicciTensor^2).

    Inputs H and R have units GeV^2; curvature squares have units GeV^4.
    Only a_2 is returned. No pole prefactor or counterterm sign is chosen.
    """
    hessian = np.asarray(hessian_gev2, dtype=float)
    if hessian.ndim != 2 or hessian.shape[0] == 0 or hessian.shape[0] != hessian.shape[1]:
        raise ValueError("hessian_gev2 must be a non-empty square matrix")
    if not np.all(np.isfinite(hessian)):
        raise ValueError("hessian_gev2 must contain only finite real values")
    scale = max(1.0, float(np.max(np.abs(hessian))))
    if not np.allclose(hessian, hessian.T, rtol=0.0, atol=1.0e-12 * scale):
        raise ValueError("hessian_gev2 must be symmetric")

    xi_values = np.asarray(xi, dtype=float)
    if xi_values.ndim == 0:
        xi_values = np.full(hessian.shape[0], float(xi_values), dtype=float)
    if xi_values.shape != (hessian.shape[0],) or not np.all(np.isfinite(xi_values)):
        raise ValueError("xi must be a finite scalar or one value per scalar field")

    ricci = _finite_real_scalar("ricci_scalar_gev2", ricci_scalar_gev2)
    riemann_sq = _finite_real_scalar("riemann_squared_gev4", riemann_squared_gev4)
    ricci_tensor_sq = _finite_real_scalar(
        "ricci_tensor_squared_gev4", ricci_tensor_squared_gev4
    )
    shifted = hessian + np.diag((xi_values - 1.0 / 6.0) * ricci)
    mass_curvature = 0.5 * float(np.trace(shifted @ shifted))
    n_fields = int(hessian.shape[0])
    geometry = (n_fields / 180.0) * (riemann_sq - ricci_tensor_sq)
    total = mass_curvature + geometry
    if not np.all(np.isfinite([mass_curvature, geometry, total])):
        raise ValueError("heat-kernel coefficient is non-finite")

    return {
        "a2_mass_curvature_GeV4": mass_curvature,
        "a2_geometry_GeV4": geometry,
        "a2_bulk_GeV4": total,
        "shifted_hessian_GeV2": shifted.tolist(),
        "field_count": n_fields,
        "assumptions": {
            "operator": "D_E=-nabla_E^2 I + Hessian(V) + Xi R_E",
            "curvature_inputs_use_euclidean_laplace_type_convention": True,
            "canonical_scalar_field_space_connection_is_trivial": True,
            "covariant_total_derivatives_omitted": True,
            "boundary_and_initial_surface_terms_included": False,
            "dimensional_regularization_pole_prefactor_applied": False,
            "finite_renormalization_conditions_fixed": False,
            "renormalized_stress_tensor_computed": False,
            "real_time_CTP_finite_part_computed": False,
            "SM_gauge_and_fermion_loops_included": False,
            "graviton_loops_included": False,
            "physical_prediction": False,
        },
    }


def ptum_scalar_heat_kernel_a2(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    ricci_scalar_gev2: float,
    riemann_squared_gev4: float,
    ricci_tensor_squared_gev4: float,
) -> dict[str, object]:
    """Evaluate the coupled (Phi,psi) scalar-sector a_2 coefficient.

    xi_phi and xi_psi are explicit renormalized curvature-coupling inputs.
    Their finite values and renormalization scale are not selected here.
    """
    hessian = ptum_scalar_hessian(Phi, psi, params)
    result = scalar_heat_kernel_a2(
        hessian,
        (xi_phi, xi_psi),
        ricci_scalar_gev2=ricci_scalar_gev2,
        riemann_squared_gev4=riemann_squared_gev4,
        ricci_tensor_squared_gev4=ricci_tensor_squared_gev4,
    )
    result["field_basis"] = ["Phi", "psi"]
    result["background"] = {
        "Phi_GeV": float(Phi),
        "psi_GeV": float(psi),
        "xi_phi": float(xi_phi),
        "xi_psi": float(xi_psi),
    }
    return result


def ptum_scalar_heat_kernel_a2_decomposition(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    ricci_scalar_gev2: float,
    riemann_squared_gev4: float,
    ricci_tensor_squared_gev4: float,
) -> dict[str, object]:
    """Expand the same two-field a_2 coefficient into local operator pieces.

    This algebraic decomposition is useful for specifying an EFT
    counterterm basis. It does not select which operators are retained or
    assign finite renormalization conditions.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)
    ricci = _finite_real_scalar("ricci_scalar_gev2", ricci_scalar_gev2)
    riemann_sq = _finite_real_scalar("riemann_squared_gev4", riemann_squared_gev4)
    ricci_tensor_sq = _finite_real_scalar(
        "ricci_tensor_squared_gev4", ricci_tensor_squared_gev4
    )

    x = params.lambda_phi * (phi / M_PL) ** 2
    u_phi = (
        2.0 * params.V0 * params.lambda_phi / M_PL**2
        * np.exp(-x) * (1.0 - 2.0 * x)
    )
    m2_psi = float(meff_sq_psi(phi, params))
    c_psi = params.alpha * params.m_psi**2 / params.E_th**2
    delta_xi_phi = xi_phi_value - 1.0 / 6.0
    delta_xi_psi = xi_psi_value - 1.0 / 6.0
    lam = params.lambda_psi

    components = {
        "phi_self_potential_GeV4": 0.5 * u_phi**2,
        "waterfall_mass_potential_GeV4": 0.5 * m2_psi**2,
        "mixed_quadratic_psi2_GeV4": (
            u_phi * c_psi
            + 3.0 * lam * m2_psi
            + 4.0 * c_psi**2 * phi**2
        ) * waterfall**2,
        "quartic_psi4_GeV4": 0.5 * (c_psi**2 + 9.0 * lam**2) * waterfall**4,
        "linear_curvature_GeV4": ricci * (
            delta_xi_phi * u_phi + delta_xi_psi * m2_psi
        ),
        "curvature_psi2_GeV4": ricci * waterfall**2 * (
            delta_xi_phi * c_psi + 3.0 * delta_xi_psi * lam
        ),
        "curvature_squared_GeV4": 0.5 * ricci**2 * (
            delta_xi_phi**2 + delta_xi_psi**2
        ),
        "geometry_GeV4": (2.0 / 180.0) * (riemann_sq - ricci_tensor_sq),
    }
    total = float(sum(components.values()))
    matrix_result = ptum_scalar_heat_kernel_a2(
        phi,
        waterfall,
        params,
        xi_phi=xi_phi_value,
        xi_psi=xi_psi_value,
        ricci_scalar_gev2=ricci,
        riemann_squared_gev4=riemann_sq,
        ricci_tensor_squared_gev4=ricci_tensor_sq,
    )
    residual = total - float(matrix_result["a2_bulk_GeV4"])
    scale = max(1.0, sum(abs(value) for value in components.values()))
    if abs(residual) > 5.0e-13 * scale:
        raise ArithmeticError("expanded a_2 decomposition disagrees with matrix trace")

    return {
        "components_GeV4": components,
        "a2_bulk_GeV4": total,
        "matrix_identity_residual_GeV4": residual,
        "operator_basis": [
            "1",
            "Phi^2",
            "Phi^4",
            "V_eff''(Phi)^2",
            "R",
            "R*Phi^2",
            "R*V_eff''(Phi)",
            "R^2",
            "Riemann^2",
            "RicciTensor^2",
            "psi^2",
            "psi^2*V_eff''(Phi)",
            "psi^2*m_eff^2(Phi)",
            "Phi^2*psi^2",
            "psi^4",
            "R*psi^2",
        ],
        "assumptions": matrix_result["assumptions"],
    }


def scalar_one_loop_pole_coefficients(a2_bulk_gev4: float) -> dict[str, object]:
    """Return scalar-sector Euclidean one-loop simple-pole coefficients.

    Convention: Gamma_E^(1) = +1/2 Tr ln(D_E), dimensional
    regularization d = 4 - epsilon with epsilon = 4-d. For the local
    bulk heat-kernel coefficient defined above,

        Gamma_E,div^(1) / integral(sqrt(g_E)) =
            - a2_bulk / (16 pi^2 epsilon),

    so the cancelling Euclidean local counterterm density has the
    opposite coefficient. This returns the coefficients multiplying
    1/epsilon; it does not insert a renormalization scale, choose an
    MS-bar finite constant, or define finite renormalization conditions.
    Boundary/initial-surface and real-time CTP terms are outside this
    bulk Euclidean result.
    """
    a2 = _finite_real_scalar("a2_bulk_gev4", a2_bulk_gev4)
    pole_coefficient = a2 / (16.0 * np.pi**2)
    gamma_divergence = -pole_coefficient
    counterterm = pole_coefficient
    return {
        "a2_bulk_GeV4": a2,
        "dimensional_regularization": "d=4-epsilon, epsilon=4-d",
        "one_loop_effective_action_convention": "Gamma_E^(1)=+1/2 Tr ln(D_E)",
        "pole_factor": "1/epsilon",
        "gamma1_divergent_density_coefficient_GeV4": gamma_divergence,
        "euclidean_counterterm_density_coefficient_GeV4": counterterm,
        "pole_cancellation_residual_GeV4": gamma_divergence + counterterm,
        "assumptions": {
            "scalar_bulk_heat_kernel_only": True,
            "covariant_total_derivatives_omitted": True,
            "boundary_and_initial_surface_terms_included": False,
            "renormalization_scale_inserted": False,
            "msbar_finite_constant_inserted": False,
            "finite_renormalization_conditions_fixed": False,
            "finite_effective_action_computed": False,
            "renormalized_stress_tensor_computed": False,
            "real_time_CTP_finite_part_computed": False,
            "SM_gauge_fermion_and_graviton_loops_included": False,
            "physical_prediction": False,
        },
    }


def ptum_scalar_one_loop_pole_field_gradients(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    ricci_scalar_gev2: float,
) -> dict[str, object]:
    """Return field derivatives of the scalar bulk a2 and its simple pole.

    Curvature invariants are held fixed while differentiating with respect
    to the two background fields. Since the geometric a2 term is
    field-independent, d a2/dvarphi = tr[A dH/dvarphi], where
    A = H + (Xi - I/6) R_E. This is the derivative of the local Euclidean
    bulk pole only, not a finite or renormalized real-time force.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)
    ricci = _finite_real_scalar("ricci_scalar_gev2", ricci_scalar_gev2)
    alpha = _finite_real_scalar("alpha", params.alpha)

    hessian = ptum_scalar_hessian(phi, waterfall, params)
    c_psi = alpha * params.m_psi**2 / params.E_th**2
    x = params.lambda_phi * (phi / M_PL)**2
    v_eff_third = (
        4.0 * params.V0 * params.lambda_phi**2 * phi / M_PL**4
        * np.exp(-x) * (2.0 * x - 3.0)
    )

    hessian_phi = np.array(
        [
            [v_eff_third, 2.0 * c_psi * waterfall],
            [2.0 * c_psi * waterfall, 2.0 * c_psi * phi],
        ],
        dtype=float,
    )
    hessian_psi = np.array(
        [
            [2.0 * c_psi * waterfall, 2.0 * c_psi * phi],
            [2.0 * c_psi * phi, 6.0 * params.lambda_psi * waterfall],
        ],
        dtype=float,
    )
    shifted_hessian = hessian + np.diag(
        np.array([xi_phi_value, xi_psi_value], dtype=float) - 1.0 / 6.0
    ) * ricci
    da2_dphi = float(np.trace(shifted_hessian @ hessian_phi))
    da2_dpsi = float(np.trace(shifted_hessian @ hessian_psi))
    derivatives = np.array([da2_dphi, da2_dpsi], dtype=float)
    if not np.all(np.isfinite(derivatives)):
        raise ValueError("scalar heat-kernel field gradient is non-finite")

    loop_factor = 1.0 / (16.0 * np.pi**2)
    gamma_gradient = -loop_factor * derivatives
    counterterm_gradient = loop_factor * derivatives
    return {
        "field_basis": ["Phi", "psi"],
        "a2_field_gradient_GeV3": {
            "Phi": da2_dphi,
            "psi": da2_dpsi,
        },
        "gamma1_divergent_density_field_gradient_coefficient_GeV3": {
            "Phi": float(gamma_gradient[0]),
            "psi": float(gamma_gradient[1]),
        },
        "euclidean_counterterm_density_field_gradient_coefficient_GeV3": {
            "Phi": float(counterterm_gradient[0]),
            "psi": float(counterterm_gradient[1]),
        },
        "pole_factor": "1/epsilon",
        "hessian_field_derivatives_GeV": {
            "Phi": hessian_phi.tolist(),
            "psi": hessian_psi.tolist(),
        },
        "assumptions": {
            "curvature_invariants_held_fixed_in_field_derivative": True,
            "scalar_bulk_heat_kernel_only": True,
            "boundary_and_initial_surface_terms_included": False,
            "finite_effective_action_computed": False,
            "renormalized_real_time_force_computed": False,
            "renormalized_stress_tensor_computed": False,
            "physical_prediction": False,
        },
    }



def ptum_scalar_one_loop_pole_metric_variation(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    metric_euclidean: np.ndarray,
    ricci_tensor_euclidean_gev2: np.ndarray,
    ricci_scalar_euclidean_gev2: float,
    riemann_tensor_euclidean_gev2: np.ndarray,
    box_ricci_tensor_euclidean_gev4: np.ndarray,
    hessian_ricci_scalar_euclidean_gev4: np.ndarray,
    hessian_F_euclidean_gev4: np.ndarray,
) -> dict[str, object]:
    """Vary the local two-scalar bulk a2 pole with respect to g_E^{mu nu}.

    Tensor slots of riemann_tensor_euclidean_gev2 are ordered
    R_{mu alpha nu beta}.  The Euclidean metric is positive definite and
    uses the analytic continuation of the manuscript's MTW Riemann
    convention.  The supplied covariant derivative data are
    Box(R_{mu nu}), nabla_mu nabla_nu R, and nabla_mu nabla_nu F,
    respectively.  Their contractions are checked before use.

    In exactly four dimensions, modulo the Euler density and boundary
    terms, the local coefficient is
        a2 = U + F R + A R^2 + B R_{mu nu} R^{mu nu},
    where U=tr(H^2)/2, F=tr[(Xi-I/6)H],
    A=tr[(Xi-I/6)^2]/2-N/180, and B=N/60.
    The returned tensor is (1/sqrt(g_E)) delta int sqrt(g_E) a2 /
    delta g_E^{mu nu}.  It is a metric Euler derivative of the divergent
    local coefficient, not a renormalized stress tensor or a finite
    in-in source.  The four-dimensional Euler term has zero bulk
    variation; its boundary and dimensional-continuation finite pieces
    are not represented.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)

    def tensor(name: str, value: np.ndarray, shape: tuple[int, ...]) -> np.ndarray:
        raw = np.asarray(value)
        if raw.dtype.kind == "b":
            raise ValueError(f"{name} must contain finite real tensor components")
        try:
            array = np.asarray(value, dtype=float)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(
                f"{name} must contain finite real tensor components"
            ) from exc
        if array.shape != shape or not np.all(np.isfinite(array)):
            raise ValueError(
                f"{name} must have shape {shape} and finite real components"
            )
        return array

    metric = tensor("metric_euclidean", metric_euclidean, (4, 4))
    metric_scale = max(1.0, float(np.max(np.abs(metric))))
    if not np.allclose(
        metric, metric.T, rtol=0.0, atol=1.0e-12 * metric_scale
    ):
        raise ValueError("metric_euclidean must be symmetric")
    try:
        np.linalg.cholesky(metric)
        inverse_metric = np.linalg.inv(metric)
    except np.linalg.LinAlgError as exc:
        raise ValueError("metric_euclidean must be positive definite") from exc

    ricci = tensor(
        "ricci_tensor_euclidean_gev2", ricci_tensor_euclidean_gev2, (4, 4)
    )
    ricci_scale = max(1.0, float(np.max(np.abs(ricci))))
    if not np.allclose(ricci, ricci.T, rtol=0.0, atol=1.0e-10 * ricci_scale):
        raise ValueError("ricci_tensor_euclidean_gev2 must be symmetric")
    scalar_ricci = _finite_real_scalar(
        "ricci_scalar_euclidean_gev2", ricci_scalar_euclidean_gev2
    )
    riemann = tensor(
        "riemann_tensor_euclidean_gev2",
        riemann_tensor_euclidean_gev2,
        (4, 4, 4, 4),
    )
    riemann_scale = max(1.0, float(np.max(np.abs(riemann))))
    riemann_atol = 1.0e-9 * riemann_scale
    if not np.allclose(
        riemann, -riemann.swapaxes(0, 1), rtol=0.0, atol=riemann_atol
    ):
        raise ValueError("Riemann tensor must be antisymmetric in its first pair")
    if not np.allclose(
        riemann, -riemann.swapaxes(2, 3), rtol=0.0, atol=riemann_atol
    ):
        raise ValueError("Riemann tensor must be antisymmetric in its second pair")
    if not np.allclose(
        riemann, riemann.transpose(2, 3, 0, 1),
        rtol=0.0, atol=riemann_atol,
    ):
        raise ValueError("Riemann tensor must have pair-exchange symmetry")
    riemann_bianchi = (
        riemann
        + riemann.transpose(0, 2, 3, 1)
        + riemann.transpose(0, 3, 1, 2)
    )
    if not np.allclose(
        riemann_bianchi, 0.0, rtol=0.0, atol=3.0 * riemann_atol
    ):
        raise ValueError("Riemann tensor must satisfy the first Bianchi identity")

    ricci_from_riemann = np.einsum(
        "mn,manb->ab", inverse_metric, riemann
    )
    curvature_scale = max(
        1.0,
        float(np.max(np.abs(ricci))),
        float(np.max(np.abs(ricci_from_riemann))),
    )
    if not np.allclose(
        ricci_from_riemann, ricci,
        rtol=1.0e-9, atol=1.0e-10 * curvature_scale,
    ):
        raise ValueError("Ricci tensor is inconsistent with the Riemann contraction")
    scalar_from_ricci = float(np.einsum("mn,mn", inverse_metric, ricci))
    if not np.isclose(
        scalar_from_ricci, scalar_ricci,
        rtol=1.0e-9, atol=1.0e-10 * max(1.0, abs(scalar_ricci)),
    ):
        raise ValueError("Ricci scalar is inconsistent with the Ricci tensor")

    box_ricci = tensor(
        "box_ricci_tensor_euclidean_gev4",
        box_ricci_tensor_euclidean_gev4,
        (4, 4),
    )
    if not np.allclose(
        box_ricci, box_ricci.T, rtol=0.0,
        atol=1.0e-10 * max(1.0, float(np.max(np.abs(box_ricci)))),
    ):
        raise ValueError("Box(Ricci tensor) must be symmetric")
    hessian_ricci = tensor(
        "hessian_ricci_scalar_euclidean_gev4",
        hessian_ricci_scalar_euclidean_gev4,
        (4, 4),
    )
    hessian_F = tensor(
        "hessian_F_euclidean_gev4", hessian_F_euclidean_gev4, (4, 4)
    )
    for name, hessian in (
        ("Hessian(R)", hessian_ricci),
        ("Hessian(F)", hessian_F),
    ):
        if not np.allclose(
            hessian, hessian.T, rtol=0.0,
            atol=1.0e-10 * max(1.0, float(np.max(np.abs(hessian)))),
        ):
            raise ValueError(f"{name} must be symmetric")

    box_R = float(np.einsum("mn,mn", inverse_metric, hessian_ricci))
    box_R_from_ricci = float(np.einsum("mn,mn", inverse_metric, box_ricci))
    if not np.isclose(
        box_R_from_ricci, box_R,
        rtol=1.0e-9, atol=1.0e-10 * max(1.0, abs(box_R)),
    ):
        raise ValueError("Box(R) must equal the metric trace of Box(Ricci tensor)")
    box_F = float(np.einsum("mn,mn", inverse_metric, hessian_F))

    hessian = ptum_scalar_hessian(phi, waterfall, params)
    delta_xi = np.diag(
        [xi_phi_value - 1.0 / 6.0, xi_psi_value - 1.0 / 6.0]
    )
    field_count = int(hessian.shape[0])
    if field_count != 2:
        raise ArithmeticError("PTUM scalar pole variation expects two real scalar fields")
    U = 0.5 * float(np.trace(hessian @ hessian))
    F = float(np.trace(delta_xi @ hessian))
    A = 0.5 * float(np.trace(delta_xi @ delta_xi)) - field_count / 180.0
    B = field_count / 60.0

    ricci_up = inverse_metric @ ricci @ inverse_metric
    ricci_squared = float(np.einsum("mn,mn", ricci, ricci_up))
    riemann_squared = float(np.einsum(
        "mr,as,nl,bk,manb,rslk",
        inverse_metric, inverse_metric, inverse_metric, inverse_metric,
        riemann, riemann,
    ))
    geometry = (field_count / 180.0) * (
        riemann_squared - ricci_squared
    )
    a2_bulk = (
        0.5 * float(np.trace(
            (hessian + delta_xi * scalar_ricci)
            @ (hessian + delta_xi * scalar_ricci)
        ))
        + geometry
    )

    einstein = ricci - 0.5 * metric * scalar_ricci
    H1 = (
        2.0 * scalar_ricci * ricci
        - 0.5 * metric * scalar_ricci**2
        - 2.0 * hessian_ricci
        + 2.0 * metric * box_R
    )
    H2 = (
        2.0 * np.einsum("manb,ab->mn", riemann, ricci_up)
        - 0.5 * metric * ricci_squared
        - hessian_ricci
        + 0.5 * metric * box_R
        + box_ricci
    )
    metric_components = {
        "volume_potential_term_GeV4": -0.5 * metric * U,
        "field_curvature_term_GeV4": (
            F * einstein + metric * box_F - hessian_F
        ),
        "ricci_scalar_squared_term_GeV4": A * H1,
        "ricci_tensor_squared_term_GeV4": B * H2,
    }
    metric_euler = sum(metric_components.values())
    if not np.all(np.isfinite(metric_euler)) or not np.isfinite(a2_bulk):
        raise ValueError("scalar pole metric variation is non-finite")

    loop_factor = 1.0 / (16.0 * np.pi**2)
    return {
        "field_basis": ["Phi", "psi"],
        "a2_bulk_GeV4": float(a2_bulk),
        "a2_operator_coefficients": {
            "U_GeV4": U,
            "F_GeV2": F,
            "A_dimensionless": A,
            "B_dimensionless": B,
            "ricci_squared_GeV4": ricci_squared,
            "riemann_squared_GeV4": riemann_squared,
        },
        "metric_variation_components_GeV4": {
            name: value.tolist() for name, value in metric_components.items()
        },
        "curvature_variation_tensors_GeV4": {
            "H1_R_squared": H1.tolist(),
            "H2_Ricci_squared": H2.tolist(),
        },
        "metric_euler_derivative_a2_GeV4": metric_euler.tolist(),
        "metric_euler_derivative_trace_GeV4": float(
            np.einsum("mn,mn", inverse_metric, metric_euler)
        ),
        "gamma1_divergent_metric_euler_derivative_coefficient_GeV4": (
            -loop_factor * metric_euler
        ).tolist(),
        "euclidean_counterterm_metric_euler_derivative_coefficient_GeV4": (
            loop_factor * metric_euler
        ).tolist(),
        "pole_factor": "1/epsilon",
        "variation_variable": "inverse Euclidean metric g_E^{mu nu}",
        "assumptions": {
            "operator": "D_E=-nabla_E^2 I+Hessian(V)+Xi R_E",
            "euclidean_metric_positive_definite": True,
            "riemann_slots": "R_{mu alpha nu beta}",
            "riemann_convention": "analytic continuation of the manuscript MTW convention",
            "curvature_and_covariant_derivative_tensors_are_caller_supplied": True,
            "four_dimensional_euler_density_dropped_from_bulk_variation": True,
            "boundary_and_initial_surface_terms_included": False,
            "dimensional_continuation_finite_terms_included": False,
            "result_is_metric_euler_derivative_not_stress_tensor": True,
            "finite_renormalization_conditions_fixed": False,
            "renormalized_stress_tensor_computed": False,
            "real_time_CTP_finite_part_computed": False,
            "SM_gauge_fermion_and_graviton_loops_included": False,
            "physical_prediction": False,
        },
    }


def scalar_quartic_one_loop_rg_beta_functions(
    m_phi_squared_gev2: float,
    m_psi_squared_gev2: float,
    lambda_phi4: float,
    lambda_psi4: float,
    mixed_coupling: float,
    xi_phi: float,
    xi_psi: float,
) -> dict[str, object]:
    """Return one-loop MS-bar beta functions for a two-real-scalar quartic control EFT.

    The Euclidean potential normalization is
        V = rho_vac + m_phi^2 Phi^2/2 + m_psi^2 psi^2/2
            + lambda_phi4 Phi^4/4 + lambda_psi4 psi^4/4
            + c Phi^2 psi^2/2.
    The curvature action is
        zeta_R R + xi_phi R Phi^2/2 + xi_psi R psi^2/2
        + alpha_R R^2 + beta_R Ricci^2 + gamma_R E_4.

    These coefficients follow by expanding the same two-field heat-kernel
    pole a2/(16 pi^2 epsilon), with epsilon=4-d, in this polynomial
    control basis. They are not beta functions for the non-polynomial
    PTUM plateau potential. No boundary values, EFT cutoff, or finite
    renormalization conditions are selected here.
    """
    m_phi2 = _finite_real_scalar("m_phi_squared_gev2", m_phi_squared_gev2)
    m_psi2 = _finite_real_scalar("m_psi_squared_gev2", m_psi_squared_gev2)
    lam_phi = _finite_real_scalar("lambda_phi4", lambda_phi4)
    lam_psi = _finite_real_scalar("lambda_psi4", lambda_psi4)
    mixed = _finite_real_scalar("mixed_coupling", mixed_coupling)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)

    if lam_phi < 0.0 or lam_psi < 0.0:
        raise ValueError("quartic self-couplings must be non-negative")
    stability_bound = -np.sqrt(lam_phi) * np.sqrt(lam_psi)
    if mixed < stability_bound:
        raise ValueError(
            "quartic potential is unbounded below: mixed_coupling "
            "is below -sqrt(lambda_phi4*lambda_psi4)"
        )

    delta_xi_phi = xi_phi_value - 1.0 / 6.0
    delta_xi_psi = xi_psi_value - 1.0 / 6.0
    loop = 1.0 / (16.0 * np.pi**2)
    field_count = 2.0

    # Flat-space potential and mass beta functions from 1/2 tr(H^2).
    beta = {
        "rho_vacuum_Euclidean_GeV4": (
            (m_phi2**2 + m_psi2**2) / (32.0 * np.pi**2)
        ),
        "m_phi_squared_GeV2": (
            6.0 * lam_phi * m_phi2 + 2.0 * mixed * m_psi2
        ) * loop,
        "m_psi_squared_GeV2": (
            2.0 * mixed * m_phi2 + 6.0 * lam_psi * m_psi2
        ) * loop,
        "lambda_phi4": (
            18.0 * lam_phi**2 + 2.0 * mixed**2
        ) * loop,
        "lambda_psi4": (
            18.0 * lam_psi**2 + 2.0 * mixed**2
        ) * loop,
        "mixed_coupling": (
            6.0 * mixed * (lam_phi + lam_psi) + 8.0 * mixed**2
        ) * loop,
        "xi_phi": (
            6.0 * lam_phi * delta_xi_phi
            + 2.0 * mixed * delta_xi_psi
        ) * loop,
        "xi_psi": (
            2.0 * mixed * delta_xi_phi
            + 6.0 * lam_psi * delta_xi_psi
        ) * loop,
        "einstein_R_E_coefficient_GeV2": (
            delta_xi_phi * m_phi2 + delta_xi_psi * m_psi2
        ) * loop,
    }

    # Curvature-squared basis after the four-dimensional Euler reduction:
    # a2 = ... + A R^2 + B R_mu_nu R^mu_nu + (N/180) E4.
    A = 0.5 * (delta_xi_phi**2 + delta_xi_psi**2) - field_count / 180.0
    B = field_count / 60.0
    beta_curvature = {
        "R_E_squared": A * loop,
        "Ricci_tensor_squared": B * loop,
        "Euler_density": (field_count / 180.0) * loop,
    }
    all_values = np.asarray(
        list(beta.values()) + list(beta_curvature.values()), dtype=float
    )
    if not np.all(np.isfinite(all_values)):
        raise ValueError("one-loop scalar RG beta coefficients are non-finite")

    return {
        "beta_definition": "beta_g = mu_R * d g / d mu_R",
        "scheme": "MS-bar",
        "loop_order": 1,
        "potential_normalization": (
            "rho_vac + m_phi^2*Phi^2/2 + m_psi^2*psi^2/2 "
            "+ lambda_phi4*Phi^4/4 + lambda_psi4*psi^4/4 "
            "+ mixed_coupling*Phi^2*psi^2/2"
        ),
        "curvature_basis": (
            "zeta_R*R_E + xi_phi*R_E*Phi^2/2 + xi_psi*R_E*psi^2/2 "
            "+ alpha_R*R_E^2 + beta_R*R_munu^2 + gamma_R*E_4"
        ),
        "beta_coefficients": beta,
        "curvature_beta_coefficients": beta_curvature,
        "quartic_boundedness_condition": (
            "lambda_phi4 >= 0, lambda_psi4 >= 0, "
            "mixed_coupling >= -sqrt(lambda_phi4*lambda_psi4)"
        ),
        "assumptions": {
            "two_real_scalar_fields": True,
            "only_scalar_one_loop_determinant_included": True,
            "curvature_couplings_are_explicit_inputs": True,
            "curvature_squared_basis_uses_four_dimensional_euler_reduction": True,
            "one_loop_scalar_wavefunction_counterterm": 0.0,
            "finite_renormalization_conditions_selected": False,
            "renormalization_scale_boundary_values_supplied": False,
            "eft_cutoff_selected": False,
            "nonpolynomial_ptum_plateau_beta_functions_returned": False,
            "sm_gauge_fermion_and_graviton_loops_included": False,
            "boundary_or_initial_surface_terms_included": False,
            "real_time_ctp_finite_part_computed": False,
            "physical_prediction": False,
        },
    }

def ptum_scalar_heat_kernel_a2_field_derivatives(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    ricci_scalar_gev2: float,
    riemann_squared_gev4: float,
    ricci_tensor_squared_gev4: float,
) -> dict[str, object]:
    """Differentiate the two-scalar bulk heat-kernel pole coefficient.

    The derivatives are taken at fixed metric (so the curvature invariants
    are held fixed).  They are derivatives of the local Euclidean UV-pole
    residue a2, not a renormalized force: no pole prefactor, counterterm
    sign, finite matching condition, or real-time CTP prescription is
    selected here.

    Two algebraically independent representations are evaluated:
      (i)  d[1/2 tr(A^2)]/d(field), with
           A = Hessian(V) + diag((xi_I - 1/6) R);
      (ii) the derivative of the expanded local operator basis returned
           by ptum_scalar_heat_kernel_a2_decomposition.
    Their agreement is checked before the result is returned.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)
    ricci = _finite_real_scalar("ricci_scalar_gev2", ricci_scalar_gev2)
    riemann_sq = _finite_real_scalar(
        "riemann_squared_gev4", riemann_squared_gev4
    )
    ricci_tensor_sq = _finite_real_scalar(
        "ricci_tensor_squared_gev4", ricci_tensor_squared_gev4
    )

    matrix_result = ptum_scalar_heat_kernel_a2(
        phi,
        waterfall,
        params,
        xi_phi=xi_phi_value,
        xi_psi=xi_psi_value,
        ricci_scalar_gev2=ricci,
        riemann_squared_gev4=riemann_sq,
        ricci_tensor_squared_gev4=ricci_tensor_sq,
    )
    shifted = np.asarray(matrix_result["shifted_hessian_GeV2"], dtype=float)

    x = params.lambda_phi * (phi / M_PL) ** 2
    u_phi = (
        2.0 * params.V0 * params.lambda_phi / M_PL**2
        * np.exp(-x) * (1.0 - 2.0 * x)
    )
    u_phi_prime = (
        -4.0 * params.V0 * params.lambda_phi**2 * phi / M_PL**4
        * np.exp(-x) * (3.0 - 2.0 * x)
    )
    c_psi = params.alpha * params.m_psi**2 / params.E_th**2
    m2_psi = float(meff_sq_psi(phi, params))
    m2_phi_derivative = 2.0 * c_psi * phi
    delta_xi_phi = xi_phi_value - 1.0 / 6.0
    delta_xi_psi = xi_psi_value - 1.0 / 6.0
    lam = float(params.lambda_psi)

    # Matrix derivative of 1/2 tr(A^2), including the off-diagonal
    # Hessian entry.  A is symmetric, so d(1/2 tr(A^2))=tr(A dA).
    matrix_phi = (
        shifted[0, 0] * u_phi_prime
        + shifted[1, 1] * m2_phi_derivative
        + 2.0 * shifted[0, 1] * (2.0 * c_psi * waterfall)
    )
    matrix_psi = (
        shifted[0, 0] * (2.0 * c_psi * waterfall)
        + shifted[1, 1] * (6.0 * lam * waterfall)
        + 2.0 * shifted[0, 1] * (2.0 * c_psi * phi)
    )

    # Independent derivative of the expanded local operator basis.
    expanded_phi = (
        u_phi * u_phi_prime
        + m2_psi * m2_phi_derivative
        + waterfall**2 * (
            c_psi * u_phi_prime
            + 3.0 * lam * m2_phi_derivative
            + 8.0 * c_psi**2 * phi
        )
        + ricci * (
            delta_xi_phi * u_phi_prime
            + delta_xi_psi * m2_phi_derivative
        )
    )
    expanded_psi = (
        2.0 * waterfall * (
            c_psi * u_phi
            + 3.0 * lam * m2_psi
            + 4.0 * c_psi**2 * phi**2
            + ricci * (
                delta_xi_phi * c_psi
                + 3.0 * delta_xi_psi * lam
            )
        )
        + 2.0 * waterfall**3 * (c_psi**2 + 9.0 * lam**2)
    )

    def relative_residual(left: float, right: float) -> float:
        return float(
            abs(left - right)
            / max(abs(left), abs(right), np.finfo(float).tiny)
        )

    phi_residual = relative_residual(matrix_phi, expanded_phi)
    psi_residual = relative_residual(matrix_psi, expanded_psi)
    if (not np.all(np.isfinite([
            matrix_phi, matrix_psi, expanded_phi, expanded_psi,
            phi_residual, psi_residual,
        ]))):
        raise FloatingPointError("heat-kernel field derivatives are non-finite")
    if max(phi_residual, psi_residual) > 5.0e-12:
        raise ArithmeticError(
            "matrix and expanded heat-kernel field derivatives disagree: "
            f"Phi={phi_residual:.6g}, psi={psi_residual:.6g}"
        )

    return {
        "d_a2_dPhi_GeV3": float(matrix_phi),
        "d_a2_dpsi_GeV3": float(matrix_psi),
        "matrix_d_a2_dPhi_GeV3": float(matrix_phi),
        "matrix_d_a2_dpsi_GeV3": float(matrix_psi),
        "expanded_d_a2_dPhi_GeV3": float(expanded_phi),
        "expanded_d_a2_dpsi_GeV3": float(expanded_psi),
        "matrix_expansion_relative_residual_Phi": phi_residual,
        "matrix_expansion_relative_residual_psi": psi_residual,
        "field_derivative_mass_dimension": 3,
        "a2_mass_dimension": 4,
        "derivative_at_fixed_metric": True,
        "curvature_invariants_GeV": {
            "ricci_scalar_squared_dimension": 2,
            "riemann_squared_dimension": 4,
            "ricci_tensor_squared_dimension": 4,
        },
        "assumptions": {
            "two_real_scalar_gaussian_operator": True,
            "same_tree_level_PTUM_potential_as_hessian": True,
            "matrix_and_expanded_derivations_compared": True,
            "curvature_invariants_held_fixed_under_field_derivative": True,
            "dimensional_regularization_pole_prefactor_applied": False,
            "counterterm_sign_selected": False,
            "finite_renormalization_conditions_selected": False,
            "eft_cutoff_selected": False,
            "renormalized_force_on_Phi_computed": False,
            "real_time_CTP_backreaction_computed": False,
            "physical_PTUM_prediction": False,
        },
    }

def ptum_scalar_potential_one_loop_beta(
    Phi: float,
    psi: float,
    params: PTUMParameters,
) -> dict[str, object]:
    """Return the scalar-only one-loop MS-bar beta functional of the PTUM potential.

    In flat Euclidean space and modulo total derivatives, the two-real-scalar
    Gaussian determinant gives
        beta_V(Phi,psi) = tr[H(Phi,psi)^2] / (32*pi^2)
                       = a2_flat(Phi,psi) / (16*pi^2),
    where H is the Hessian of the same PTUM tree-level potential used by
    ptum_scalar_hessian.  The field derivatives are obtained from the
    action-matched heat-kernel pole derivative helper.

    This is a local scalar-loop functional beta, not a solution of its RG
    flow.  It does not select the EFT cutoff, boundary values, finite
    matching conditions, curvature terms, or the additional operators
    required by a specified EFT truncation.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    hessian = ptum_scalar_hessian(phi, waterfall, params)
    a2_result = ptum_scalar_heat_kernel_a2(
        phi,
        waterfall,
        params,
        xi_phi=1.0 / 6.0,
        xi_psi=1.0 / 6.0,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )
    derivatives = ptum_scalar_heat_kernel_a2_field_derivatives(
        phi,
        waterfall,
        params,
        xi_phi=1.0 / 6.0,
        xi_psi=1.0 / 6.0,
        ricci_scalar_gev2=0.0,
        riemann_squared_gev4=0.0,
        ricci_tensor_squared_gev4=0.0,
    )

    loop_factor = 1.0 / (16.0 * np.pi**2)
    beta_from_trace = float(np.trace(hessian @ hessian)) / (32.0 * np.pi**2)
    beta_from_a2 = float(a2_result["a2_bulk_GeV4"]) * loop_factor
    beta_value = beta_from_a2
    beta_phi = float(derivatives["d_a2_dPhi_GeV3"]) * loop_factor
    beta_psi = float(derivatives["d_a2_dpsi_GeV3"]) * loop_factor
    identity_scale = max(
        abs(beta_from_trace), abs(beta_from_a2), np.finfo(float).tiny
    )
    identity_residual = abs(beta_from_trace - beta_from_a2) / identity_scale
    values = np.asarray([
        beta_from_trace, beta_from_a2, beta_phi, beta_psi, identity_residual
    ])
    if not np.all(np.isfinite(values)):
        raise FloatingPointError("PTUM scalar potential beta functional is non-finite")
    if identity_residual > 5.0e-13:
        raise ArithmeticError(
            "trace and heat-kernel beta functionals disagree: "
            f"relative residual {identity_residual:.6g}"
        )
    if beta_value < 0.0:
        raise ArithmeticError(
            "real symmetric scalar Hessian must give a non-negative tr(H^2)"
        )

    return {
        "beta_V_scalar_one_loop_GeV4": beta_value,
        "d_beta_V_dPhi_scalar_one_loop_GeV3": beta_phi,
        "d_beta_V_dpsi_scalar_one_loop_GeV3": beta_psi,
        "beta_from_trace_GeV4": beta_from_trace,
        "beta_from_heat_kernel_GeV4": beta_from_a2,
        "trace_identity_relative_residual": identity_residual,
        "scalar_hessian_GeV2": hessian.tolist(),
        "beta_definition": "beta_V = mu_R * dV_E/dmu_R in MS-bar",
        "loop_order": 1,
        "field_basis": ["Phi", "psi"],
        "potential": (
            "V_eff(Phi) + 0.5*m_eff_squared(Phi)*psi^2 "
            "+ 0.25*lambda_psi*psi^4"
        ),
        "operator_scope": (
            "flat-space local potential functional from the two-real-scalar "
            "Gaussian determinant, modulo total derivatives"
        ),
        "assumptions": {
            "same_tree_level_hessian_as_PTUM_action": True,
            "scalar_loops_only": True,
            "flat_euclidean_curvature": True,
            "curvature_beta_functions_included": False,
            "sm_gauge_and_fermion_loops_included": False,
            "graviton_loops_included": False,
            "rg_flow_integrated": False,
            "eft_cutoff_selected": False,
            "renormalization_scale_boundary_values_supplied": False,
            "finite_renormalization_conditions_selected": False,
            "full_eft_operator_truncation_selected": False,
            "real_time_ctp_backreaction_computed": False,
            "physical_PTUM_prediction": False,
        },
    }


def ptum_scalar_heat_kernel_a2_total_derivative(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    metric_euclidean: np.ndarray,
    grad_phi_covector_euclidean_gev2: np.ndarray,
    grad_psi_covector_euclidean_gev2: np.ndarray,
    grad_ricci_scalar_covector_euclidean_gev3: np.ndarray,
    box_phi_gev3: float,
    box_psi_gev3: float,
    box_ricci_scalar_gev4: float,
) -> dict[str, object]:
    """Return the retained local total-derivative part of the scalar a_2.

    The Euclidean Laplace-type operator is
        D_E = -nabla_E^2 I + H(Phi,psi) + Xi R_E.
    In four dimensions its local coefficient contains
        a_2,tot = -1/6 Box tr(H)
                  + (N/30 - tr(Xi)/6) Box R_E
                = nabla_mu J^mu,
        J^mu = -1/6 nabla^mu tr(H)
               + (N/30 - tr(Xi)/6) nabla^mu R_E.

    This routine evaluates the exact chain rule for the trace of the
    Hessian of the PTUM plateau potential. The metric and all jets are
    Euclidean/covariant inputs. It returns the local divergence and its
    current, but does not integrate the current over a boundary or add
    boundary/initial-surface heat-kernel coefficients.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)
    box_phi = _finite_real_scalar("box_phi_gev3", box_phi_gev3)
    box_psi = _finite_real_scalar("box_psi_gev3", box_psi_gev3)
    box_ricci = _finite_real_scalar(
        "box_ricci_scalar_gev4", box_ricci_scalar_gev4
    )

    # Reuse the action-matched Hessian validator for model-parameter and
    # background-domain checks before differentiating its trace.
    ptum_scalar_hessian(phi, waterfall, params)

    raw_metric = np.asarray(metric_euclidean)
    if raw_metric.dtype.kind not in "iuf":
        raise ValueError("metric_euclidean must contain finite real components")
    metric = np.asarray(raw_metric, dtype=float)
    if metric.shape != (4, 4) or not np.all(np.isfinite(metric)):
        raise ValueError("metric_euclidean must be a finite 4x4 matrix")
    metric_scale = max(1.0, float(np.max(np.abs(metric))))
    if not np.allclose(
        metric, metric.T, rtol=0.0, atol=1.0e-12 * metric_scale
    ):
        raise ValueError("metric_euclidean must be symmetric")
    try:
        np.linalg.cholesky(metric)
        inverse_metric = np.linalg.inv(metric)
    except np.linalg.LinAlgError as exc:
        raise ValueError("metric_euclidean must be positive definite") from exc

    def covector(name: str, value: np.ndarray) -> np.ndarray:
        raw = np.asarray(value)
        if raw.dtype.kind not in "iuf":
            raise ValueError(f"{name} must contain finite real components")
        result = np.asarray(raw, dtype=float)
        if result.shape != (4,) or not np.all(np.isfinite(result)):
            raise ValueError(f"{name} must be a finite four-vector")
        return result

    grad_phi = covector(
        "grad_phi_covector_euclidean_gev2",
        grad_phi_covector_euclidean_gev2,
    )
    grad_psi = covector(
        "grad_psi_covector_euclidean_gev2",
        grad_psi_covector_euclidean_gev2,
    )
    grad_ricci = covector(
        "grad_ricci_scalar_covector_euclidean_gev3",
        grad_ricci_scalar_covector_euclidean_gev3,
    )

    lam_phi = float(params.lambda_phi)
    x = lam_phi * (phi / M_PL) ** 2
    exponential = float(np.exp(-x))
    c_psi = float(params.alpha * params.m_psi**2 / params.E_th**2)
    d_psi = c_psi + 3.0 * float(params.lambda_psi)

    # tr(H) = V_eff''(Phi) + m_eff^2(Phi)
    #         + (c_psi + 3 lambda_psi) psi^2.
    # Its first and second field derivatives are analytic.
    u_third = (
        -4.0 * params.V0 * lam_phi**2 * phi / M_PL**4
        * exponential * (3.0 - 2.0 * x)
    )
    u_fourth = (
        -4.0 * params.V0 * lam_phi**2 / M_PL**4
        * exponential * (3.0 - 12.0 * x + 4.0 * x**2)
    )
    d_trace_dphi = u_third + 2.0 * c_psi * phi
    d_trace_dpsi = 2.0 * d_psi * waterfall
    d2_trace_dphi2 = u_fourth + 2.0 * c_psi
    d2_trace_dpsi2 = 2.0 * d_psi

    grad_phi_squared = float(grad_phi @ inverse_metric @ grad_phi)
    grad_psi_squared = float(grad_psi @ inverse_metric @ grad_psi)
    box_trace_hessian = (
        d_trace_dphi * box_phi
        + d_trace_dpsi * box_psi
        + d2_trace_dphi2 * grad_phi_squared
        + d2_trace_dpsi2 * grad_psi_squared
    )

    field_count = 2.0
    ricci_box_coefficient = (
        field_count / 30.0 - (xi_phi_value + xi_psi_value) / 6.0
    )
    total_derivative = (
        -box_trace_hessian / 6.0
        + ricci_box_coefficient * box_ricci
    )
    grad_trace_covector = (
        d_trace_dphi * grad_phi + d_trace_dpsi * grad_psi
    )
    current_covector = (
        -grad_trace_covector / 6.0
        + ricci_box_coefficient * grad_ricci
    )
    current_contravariant = inverse_metric @ current_covector

    values = np.asarray(
        [
            d_trace_dphi,
            d_trace_dpsi,
            d2_trace_dphi2,
            d2_trace_dpsi2,
            grad_phi_squared,
            grad_psi_squared,
            box_trace_hessian,
            ricci_box_coefficient,
            total_derivative,
        ]
        + current_covector.tolist()
        + current_contravariant.tolist(),
        dtype=float,
    )
    if not np.all(np.isfinite(values)):
        raise FloatingPointError(
            "scalar heat-kernel total-derivative contribution is non-finite"
        )

    return {
        "a2_total_derivative_GeV4": float(total_derivative),
        "box_trace_hessian_GeV4": float(box_trace_hessian),
        "ricci_box_coefficient": float(ricci_box_coefficient),
        "trace_hessian_field_gradient_GeV1": {
            "Phi": float(d_trace_dphi),
            "psi": float(d_trace_dpsi),
        },
        "trace_hessian_field_hessian_dimensionless": {
            "PhiPhi": float(d2_trace_dphi2),
            "psipsi": float(d2_trace_dpsi2),
            "Phipsi": 0.0,
        },
        "field_gradient_norms_GeV4": {
            "Phi": grad_phi_squared,
            "psi": grad_psi_squared,
        },
        "total_derivative_current_covector_GeV3": current_covector.tolist(),
        "total_derivative_current_contravariant_GeV3": (
            current_contravariant.tolist()
        ),
        "euclidean_metric_determinant": float(np.linalg.det(metric)),
        "operator_convention": (
            "D_E=-nabla_E^2 I+Hessian(V)+Xi*R_E"
        ),
        "local_heat_kernel_identity": (
            "a2_total=-Box(tr(H))/6"
            "+(N/30-tr(Xi)/6)*Box(R_E)=nabla_mu(J^mu)"
        ),
        "assumptions": {
            "two_real_scalar_fields": True,
            "same_tree_level_PTUM_hessian_as_bulk_a2": True,
            "euclidean_positive_definite_metric": True,
            "covariant_total_derivative_retained_locally": True,
            "boundary_flux_current_returned": True,
            "boundary_integral_evaluated": False,
            "boundary_and_initial_surface_heat_kernel_terms_included": False,
            "dimensional_regularization_pole_prefactor_applied": False,
            "finite_renormalization_conditions_selected": False,
            "renormalized_stress_tensor_computed": False,
            "real_time_CTP_finite_part_computed": False,
            "self_consistent_backreaction_computed": False,
            "physical_prediction": False,
        },
    }


def ptum_scalar_curved_one_loop_beta(
    Phi: float,
    psi: float,
    params: PTUMParameters,
    *,
    xi_phi: float,
    xi_psi: float,
    ricci_scalar_gev2: float,
    riemann_squared_gev4: float,
    ricci_tensor_squared_gev4: float,
) -> dict[str, object]:
    """Return the bulk curved-space scalar one-loop MS-bar beta density.

    For the two-real-scalar Euclidean operator
        D_E = -nabla_E^2 I + H + Xi R_E,
    the bulk heat-kernel coefficient is
        a_2 = 1/2 tr[(H + (Xi-I/6)R_E)^2]
              + N/180 (Riemann^2 - RicciTensor^2).
    The beta-density convention used by the flat-space routine is
        beta_L^(1) = a_2/(16*pi^2).

    The result is decomposed into the flat potential, the field-dependent
    coefficient multiplying R_E, the coefficient multiplying R_E^2, and
    the purely geometric curvature-squared term. It is a local bulk
    functional, modulo covariant total derivatives; it is not an
    integrated RG flow or a complete EFT renormalization prescription.
    """
    phi = _finite_real_scalar("Phi", Phi)
    waterfall = _finite_real_scalar("psi", psi)
    xi_phi_value = _finite_real_scalar("xi_phi", xi_phi)
    xi_psi_value = _finite_real_scalar("xi_psi", xi_psi)
    ricci = _finite_real_scalar("ricci_scalar_gev2", ricci_scalar_gev2)
    riemann_sq = _finite_real_scalar(
        "riemann_squared_gev4", riemann_squared_gev4
    )
    ricci_tensor_sq = _finite_real_scalar(
        "ricci_tensor_squared_gev4", ricci_tensor_squared_gev4
    )

    hessian = ptum_scalar_hessian(phi, waterfall, params)
    a2_result = ptum_scalar_heat_kernel_a2(
        phi,
        waterfall,
        params,
        xi_phi=xi_phi_value,
        xi_psi=xi_psi_value,
        ricci_scalar_gev2=ricci,
        riemann_squared_gev4=riemann_sq,
        ricci_tensor_squared_gev4=ricci_tensor_sq,
    )
    derivatives = ptum_scalar_heat_kernel_a2_field_derivatives(
        phi,
        waterfall,
        params,
        xi_phi=xi_phi_value,
        xi_psi=xi_psi_value,
        ricci_scalar_gev2=ricci,
        riemann_squared_gev4=riemann_sq,
        ricci_tensor_squared_gev4=ricci_tensor_sq,
    )

    loop_factor = 1.0 / (16.0 * np.pi**2)
    delta_xi_phi = xi_phi_value - 1.0 / 6.0
    delta_xi_psi = xi_psi_value - 1.0 / 6.0
    n_fields = 2.0

    beta_flat = float(np.trace(hessian @ hessian)) / (32.0 * np.pi**2)
    beta_R_coefficient = loop_factor * (
        delta_xi_phi * float(hessian[0, 0])
        + delta_xi_psi * float(hessian[1, 1])
    )
    beta_R2_coefficient = (
        delta_xi_phi**2 + delta_xi_psi**2
    ) / (32.0 * np.pi**2)
    beta_geometry = (
        n_fields / 180.0 * (riemann_sq - ricci_tensor_sq) * loop_factor
    )
    beta_R_term = beta_R_coefficient * ricci
    beta_R2_term = beta_R2_coefficient * ricci**2
    beta_total_from_decomposition = (
        beta_flat + beta_R_term + beta_R2_term + beta_geometry
    )
    beta_total_from_heat_kernel = (
        float(a2_result["a2_bulk_GeV4"]) * loop_factor
    )
    identity_scale = max(
        abs(beta_total_from_decomposition),
        abs(beta_total_from_heat_kernel),
        np.finfo(float).tiny,
    )
    identity_residual = abs(
        beta_total_from_decomposition - beta_total_from_heat_kernel
    ) / identity_scale

    lam_phi = float(params.lambda_phi)
    x = lam_phi * (phi / M_PL) ** 2
    exponential = float(np.exp(-x))
    c_psi = float(params.alpha * params.m_psi**2 / params.E_th**2)
    lam_psi = float(params.lambda_psi)
    u_third = (
        -4.0 * params.V0 * lam_phi**2 * phi / M_PL**4
        * exponential * (3.0 - 2.0 * x)
    )
    u_fourth = (
        -4.0 * params.V0 * lam_phi**2 / M_PL**4
        * exponential * (3.0 - 12.0 * x + 4.0 * x**2)
    )
    d_beta_R_dphi = loop_factor * (
        delta_xi_phi * u_third
        + delta_xi_psi * 2.0 * c_psi * phi
    )
    d_beta_R_dpsi = loop_factor * (
        delta_xi_phi * 2.0 * c_psi * waterfall
        + delta_xi_psi * 6.0 * lam_psi * waterfall
    )
    d2_beta_R_dphi2 = loop_factor * (
        delta_xi_phi * u_fourth + delta_xi_psi * 2.0 * c_psi
    )
    d2_beta_R_dpsi2 = loop_factor * (
        delta_xi_phi * 2.0 * c_psi
        + delta_xi_psi * 6.0 * lam_psi
    )

    d_beta_total_dphi = (
        float(derivatives["d_a2_dPhi_GeV3"]) * loop_factor
    )
    d_beta_total_dpsi = (
        float(derivatives["d_a2_dpsi_GeV3"]) * loop_factor
    )
    values = np.asarray(
        [
            beta_flat,
            beta_R_coefficient,
            beta_R2_coefficient,
            beta_geometry,
            beta_R_term,
            beta_R2_term,
            beta_total_from_decomposition,
            beta_total_from_heat_kernel,
            identity_residual,
            d_beta_R_dphi,
            d_beta_R_dpsi,
            d2_beta_R_dphi2,
            d2_beta_R_dpsi2,
            d_beta_total_dphi,
            d_beta_total_dpsi,
        ],
        dtype=float,
    )
    if not np.all(np.isfinite(values)):
        raise FloatingPointError("PTUM curved-space scalar beta density is non-finite")
    if identity_residual > 5.0e-13:
        raise ArithmeticError(
            "curved-space beta decomposition and heat-kernel coefficient disagree: "
            f"relative residual {identity_residual:.6g}"
        )

    return {
        "beta_curved_scalar_one_loop_GeV4": float(
            beta_total_from_heat_kernel
        ),
        "beta_flat_potential_GeV4": float(beta_flat),
        "beta_R_coefficient_GeV2": float(beta_R_coefficient),
        "beta_R_term_GeV4": float(beta_R_term),
        "beta_R2_coefficient_dimensionless": float(beta_R2_coefficient),
        "beta_R2_term_GeV4": float(beta_R2_term),
        "beta_geometric_curvature_squared_GeV4": float(beta_geometry),
        "d_beta_curved_dPhi_GeV3": float(d_beta_total_dphi),
        "d_beta_curved_dpsi_GeV3": float(d_beta_total_dpsi),
        "d_beta_R_coefficient_dPhi_GeV1": float(d_beta_R_dphi),
        "d_beta_R_coefficient_dpsi_GeV1": float(d_beta_R_dpsi),
        "d2_beta_R_coefficient_dPhi2_dimensionless": float(
            d2_beta_R_dphi2
        ),
        "d2_beta_R_coefficient_dpsi2_dimensionless": float(
            d2_beta_R_dpsi2
        ),
        "beta_from_heat_kernel_GeV4": float(beta_total_from_heat_kernel),
        "beta_from_operator_decomposition_GeV4": float(
            beta_total_from_decomposition
        ),
        "decomposition_relative_residual": float(identity_residual),
        "scalar_hessian_GeV2": hessian.tolist(),
        "beta_definition": "beta_L = mu_R * dL_E/dmu_R in MS-bar",
        "loop_order": 1,
        "field_basis": ["Phi", "psi"],
        "curvature_invariants_held_fixed_under_field_derivatives": True,
        "operator_scope": (
            "bulk local curved-space scalar beta density from the "
            "two-real-scalar Gaussian determinant, modulo covariant total derivatives"
        ),
        "assumptions": {
            "same_tree_level_hessian_as_PTUM_action": True,
            "scalar_loops_only": True,
            "flat_and_curvature_dependent_terms_included": True,
            "field_dependent_R_coefficient_included": True,
            "R_squared_and_geometric_curvature_terms_included": True,
            "covariant_total_derivatives_included": False,
            "boundary_and_initial_surface_terms_included": False,
            "sm_gauge_and_fermion_loops_included": False,
            "graviton_loops_included": False,
            "running_of_xi_parameters_solved": False,
            "rg_flow_integrated": False,
            "eft_cutoff_selected": False,
            "renormalization_scale_boundary_values_supplied": False,
            "finite_renormalization_conditions_selected": False,
            "full_eft_operator_truncation_selected": False,
            "real_time_ctp_backreaction_computed": False,
            "physical_PTUM_prediction": False,
        },
    }
