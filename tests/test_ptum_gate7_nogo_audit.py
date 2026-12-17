"""Tests for Gate 7 minimum-subtracted excitation EOS structural audit."""
from __future__ import annotations

from ptum_gate7_nogo_audit import measure_quantum_seeded_excitation_eos


def test_quantum_seeded_double_well_does_not_reach_quartic_radiation() -> None:
    res = measure_quantum_seeded_excitation_eos(
        V0=1.0e64, m_psi=1.0e13, lambda_psi=0.1, n_cells=12, tau_end=20.0, seed=11
    )
    assert res["crossed_into_broken_phase"] is True
    assert 0.45 < float(res["quartic_dominance_Q_final"]) < 0.60
    assert float(res["w_raw_final"]) > 0.90  # negative vacuum minimum artifact
    assert -0.70 < float(res["w_exc_final"]) < 0.05  # physical wall + cold matter band
    assert res["quartic_radiation_reached"] is False
    assert res["policy"]["broken_phase_w_exc_lies_in_wall_to_matter_band"] is True
    assert res["policy"]["gate7_met"] is False
