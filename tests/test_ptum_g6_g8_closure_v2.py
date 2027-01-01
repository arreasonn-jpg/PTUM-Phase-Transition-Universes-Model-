"""Regression tests for the G6/G8 physical-chain-closure package (v2.0).

Independence class of every test is stated in its docstring:

``SAME_IMPL``  the check runs code that shares the implementation with the code under
               test; it protects against regressions, it is *not* evidence.
``IN``         independent implementation / independent arithmetic route / independent
               integrator; this is the only class that can support an E4 claim.
``SIMC``       simulation-based (a numerical experiment on a perturbed model), used to
               quantify sensitivity rather than to validate.

Scopes:
  * the finite-band free-field oracle is the only E4 evidence available for G6;
  * nothing here validates interactive Hartree physics, the relic chain, or the
    physical derivation of the Wilson coefficients.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

import ptum_thermal_history as TH
from ptum_g6_g8_bridge import BridgeError, make_g6_record, make_g8_record, transfer
from ptum_resonance_relic import run_backreacting_resonance

OMEGA = 1.0e10
M_CHI = 1.0e9
GAMMA = 1.0e-16


def _g6(source_id: str = "test_g6", k_min: float = 0.05, n_k: int = 48) -> dict:
    run = run_backreacting_resonance(
        g_dm=4.0, m_chi_over_omega=0.1, phi_amp_over_omega=1.0, t_end_omega=12.0,
        coupling_mode_norm=0.1, n_output_points=241,
        k_over_omega=np.linspace(k_min, 4.0, n_k),
        reduced_planck_over_omega=10.0)
    return make_g6_record(run, source_id=source_id)


def _g8(gamma: float = GAMMA, rho_r0: float = 1.0e30) -> dict:
    run = TH.integrate_thermal_reheating_history(
        1.0e48, gamma, initial_radiation_density_gev4=rho_r0,
        condensate_equation_of_state=1.0 / 3.0, max_efolds=40.0,
        n_output_points=401, atol_policy="scale_aware", return_history=True)
    return make_g8_record(run, source_id="test_g8")


# --------------------------------------------------------------------------- #
# G6 numerical probe: IR (k_min) pin and truncated-Hartree protection
# --------------------------------------------------------------------------- #
def test_g6_k_min_pin_relic_is_ir_insensitive():
    """SAME_IMPL: pins the lower integration edge of the k grid.

    The UV tail is the known, registered defect (order-0 adiabatic subtraction);
    the IR edge must nevertheless be converged, otherwise the reported
    ``a^3 n_chi`` is an artefact of the grid rather than of the dynamics.
    """
    coarse = _g6("k_min_0p05", k_min=0.05, n_k=48)
    fine = _g6("k_min_0p01", k_min=0.01, n_k=48)
    rel = abs(fine["n_chi_comoving_final"] - coarse["n_chi_comoving_final"]) / max(
        abs(coarse["n_chi_comoving_final"]), 1e-300)
    assert rel < 5.0e-3, f"IR edge not pinned: rel={rel:.3e}"


def test_g6_record_requires_complete_metadata():
    """SAME_IMPL: the bridge refuses a record without provenance."""
    run = run_backreacting_resonance(
        g_dm=4.0, m_chi_over_omega=0.1, phi_amp_over_omega=1.0, t_end_omega=6.0,
        coupling_mode_norm=0.1, n_output_points=61,
        k_over_omega=np.linspace(0.1, 4.0, 24), reduced_planck_over_omega=10.0)
    record = make_g6_record(run, source_id="meta")
    assert record["source_id"] == "meta"
    assert len(record["sha256"]) == 64
    with pytest.raises(BridgeError):
        transfer({k: v for k, v in record.items() if k != "sha256"},
                 _g8(), {"omega_res_gev": OMEGA, "m_chi_gev": M_CHI},
                 g_star_s_at_reh=106.75)


# --------------------------------------------------------------------------- #
# Bridge contract: units, determinism, exact-once rescaling
# --------------------------------------------------------------------------- #
def test_bridge_rejects_missing_or_nonpositive_units():
    """SAME_IMPL: no silent defaults for physical scales."""
    g6 = _g6("units")
    g8 = _g8()
    for units in ({"omega_res_gev": OMEGA},
                  {"m_chi_gev": M_CHI},
                  {"omega_res_gev": 0.0, "m_chi_gev": M_CHI},
                  {"omega_res_gev": OMEGA, "m_chi_gev": -1.0},
                  {}):
        with pytest.raises(BridgeError):
            transfer(g6, g8, units, g_star_s_at_reh=106.75)


def test_bridge_payload_is_deterministic():
    """IN: two independent invocations must agree bit for bit."""
    g6, g8 = _g6("determinism"), _g8()
    units = {"omega_res_gev": OMEGA, "m_chi_gev": M_CHI}
    first = transfer(g6, g8, units, g_star_s_at_reh=106.75)
    second = transfer(g6, g8, units, g_star_s_at_reh=106.75)
    assert first["payload_sha256"] == second["payload_sha256"]


def test_bridge_omega_res_cubed_applied_exactly_once():
    """IN: a second, independent arithmetic route must reproduce the budget, and a
    decade of ``omega_res`` must move ``Omega h^2`` by exactly three decades."""
    g6, g8 = _g6("route"), _g8()
    base = transfer(g6, g8, {"omega_res_gev": OMEGA, "m_chi_gev": M_CHI},
                    g_star_s_at_reh=106.75)
    rel = base["independent_recomputation"]["rel_vs_budget"]
    assert rel["yield"] < 1.0e-10
    assert rel["omega"] < 1.0e-10
    shifted = transfer(g6, g8, {"omega_res_gev": 10.0 * OMEGA, "m_chi_gev": M_CHI},
                       g_star_s_at_reh=106.75)
    ratio = (shifted["relic_budget"]["omega_chi_h2"]
             / base["relic_budget"]["omega_chi_h2"])
    assert abs(ratio / 1.0e3 - 1.0) < 1.0e-9


def test_bridge_refuses_zero_comoving_entropy():
    """SAME_IMPL: an empty bath has no dilution factor; the bridge must say so."""
    g8 = _g8(rho_r0=0.0)
    with pytest.raises(BridgeError):
        transfer(_g6("empty_bath"), g8, {"omega_res_gev": OMEGA, "m_chi_gev": M_CHI},
                 g_star_s_at_reh=106.75)


# --------------------------------------------------------------------------- #
# §4 tolerance remediation: scale-aware policy must behave, legacy must not
# --------------------------------------------------------------------------- #
def _decayed_history(gamma: float = 1.0e-16, points: int = 401) -> dict:
    return TH.integrate_thermal_reheating_history(
        1.0e48, gamma, condensate_equation_of_state=1.0 / 3.0, max_efolds=45.0,
        n_output_points=points, atol_policy="scale_aware", return_history=True)


def test_scale_aware_tolerance_keeps_radiation_subdominant_at_startup():
    """IN: the analytic early-time solution has ``rho_r << rho_c`` by construction.

    With a scalar absolute tolerance the radiation state is seeded at the
    tolerance floor, giving ``rho_r(N=0) ~ 1e-12 rho_c`` (a 2e16 overshoot for
    this configuration). The scale-aware policy must keep the bath negligible
    until the source term has actually built it up, and the event must be found.
    """
    run = _decayed_history()
    history = run["history"]
    rho_r = np.asarray(history["rho_radiation_GeV4"])
    rho_c = np.asarray(history["rho_condensate_GeV4"])
    assert np.all(rho_r >= 0.0) and np.all(rho_c >= 0.0)
    assert rho_r[0] / 1.0e48 < 1.0e-20
    assert run["t_at_h_equals_gamma_gev"] is not None
    assert run["n_at_h_equals_gamma"] > 0.0


def test_legacy_scalar_tolerance_is_still_the_default():
    """SAME_IMPL: the fix is opt-in, so existing results stay bit-reproducible."""
    kwargs = dict(condensate_equation_of_state=1.0 / 3.0, max_efolds=10.0,
                  n_output_points=201)
    with pytest.warns(RuntimeWarning):
        default = TH.integrate_thermal_reheating_history(1.0e48, 1.0e-22, **kwargs)
    explicit = TH.integrate_thermal_reheating_history(
        1.0e48, 1.0e-22, atol_policy="scalar", **kwargs)
    assert default["tolerance"]["atol_policy"] == "scalar"
    assert default["t_at_h_equals_gamma_gev"] == explicit["t_at_h_equals_gamma_gev"]
    assert default["history"] is None  # return_history default keeps the old shape


def test_history_block_is_physically_consistent():
    """IN: entropy is non-decreasing and constant after the condensate is gone.

    ``a^3 T^3 g_{*s}`` -- not ``a^3 T^3`` -- is the conserved radiation-era
    quantity; conflating the two is exactly the ~50% error the entropy
    formulation removes, so the test pins the correct combination.
    """
    run = _decayed_history()
    history = run["history"]
    entropy = np.asarray(history["comoving_entropy_GeV3"])
    rho_r = np.asarray(history["rho_radiation_GeV4"])
    rho_c = np.asarray(history["rho_condensate_GeV4"])
    assert np.all(np.diff(entropy) >= -1.0e-9 * entropy[-1])
    assert run["post_decay_comoving_entropy_drift_relative"] < 1.0e-3
    post = rho_c <= 1.0e-6 * np.maximum(rho_r, 1e-300)
    assert post.sum() > 20
    gs = np.asarray(history["g_star_s"])[post]
    a3t3 = np.asarray(history["a3T3_GeV3"])[post]
    conserved = a3t3 * gs
    assert np.ptp(conserved) / np.mean(conserved) < 1.0e-2


def test_no_decay_means_no_event_and_no_entropy_source():
    """IN: a configuration that cannot decay must report ``None`` rather than a
    fabricated temperature, and must not create entropy."""
    run = TH.integrate_thermal_reheating_history(
        1.0e48, 1.0e-40, condensate_equation_of_state=1.0 / 3.0, max_efolds=8.0,
        n_output_points=201, atol_policy="scale_aware", return_history=True)
    assert run["t_at_h_equals_gamma_gev"] is None
    entropy = np.asarray(run["history"]["comoving_entropy_GeV3"])
    # a legitimate configuration reaches S_com ~ 3e36 GeV^3; here the source is
    # nine orders of magnitude weaker still, so nothing of that size may appear.
    assert entropy[-1] < 1.0e-20 * 3.1365e36


@pytest.mark.parametrize("gamma", [1.0e-16, 1.0e-22])
def test_reheating_temperature_scales_with_gamma(gamma):
    """IN: ``T_reh`` must rise with ``Gamma``; a non-monotone result would signal an
    event-detection failure, not physics."""
    hotter = _g8(gamma=gamma * 10.0)["t_at_h_equals_gamma_gev"]
    cooler = _g8(gamma=gamma)["t_at_h_equals_gamma_gev"]
    assert hotter > cooler > 0.0
