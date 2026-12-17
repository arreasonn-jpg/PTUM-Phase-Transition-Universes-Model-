"""Tests for coupled pre-threshold backreaction (Gate 2) and multi-sector conservation (Gate 3)."""
from __future__ import annotations

import math

from ptum_gate2_prethreshold_audit import run_coupled_prethreshold_audit
from ptum_gate3_conservation_audit import (
    audit_coupled_conservation_convergence,
    audit_five_sector_current_cancellation,
)


def test_gate2_coupled_prethreshold_stability_and_tiny_backreaction() -> None:
    lin = run_coupled_prethreshold_audit(include_backreaction=False)
    br = run_coupled_prethreshold_audit(include_backreaction=True)
    assert lin["schema"] == "ptum.coupled_prethreshold_audit"
    assert lin["crossed_threshold"] is True
    assert br["crossed_threshold"] is True
    assert br["all_prethreshold_modes_physically_stable"] is True
    assert float(br["min_physical_frequency_sq_over_mu2"]) > 0.0
    assert float(br["min_canonical_frequency_sq_over_mu2"]) > 0.0
    assert float(br["max_wronskian_error"]) < 1.0e-6
    assert abs(float(br["tau_threshold_crossing"]) - float(lin["tau_threshold_crossing"])) < 1.0e-9
    assert br["policy"]["finite_k_band_only"] is True
    assert br["policy"]["hadamard_continuum_uv_done"] is False
    assert br["policy"]["gate2_met"] is False


def test_gate3_five_sector_cancellation_and_tolerance_dt_convergence() -> None:
    q_audit = audit_five_sector_current_cancellation(n_samples=20)
    assert q_audit["all_sectors_cancel_to_machine_precision"] is True
    assert float(q_audit["max_relative_sum_violation"]) < 1.0e-13
    assert q_audit["negative_control_detected"] is True

    c_audit = audit_coupled_conservation_convergence()
    assert c_audit["tolerance_error_monotonic"] is True
    assert c_audit["double_count_negative_control_violates"] is True
    assert float(c_audit["observed_dt_convergence_order"]) > 1.3
    assert math.isfinite(float(c_audit["timestep_rows"][-1]["c_frw_rel"]))
    assert c_audit["policy"]["sm_gauge_higgs_fermion_fields_evolved"] is False
    assert c_audit["policy"]["gate3_met"] is False
