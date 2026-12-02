"""Exact charge-parity regressions for the PTUM dimension-five Yukawa operator."""

import pytest

from ptum_covariant_action import generation_universal_z2_yukawa_audit


@pytest.mark.parametrize(
    "active",
    [
        ("down",),
        ("up",),
        ("charged_lepton",),
        ("down", "up", "charged_lepton"),
    ],
)
def test_generation_universal_z2_cannot_preserve_yukawas_and_psi_dressed_copy(active):
    audit = generation_universal_z2_yukawa_audit(active)

    assert audit["assignments_examined"] == 64
    assert audit["ordinary_yukawa_invariant_assignment_count"] == 8
    assert audit["simultaneous_invariant_assignment_count"] == 0
    assert audit["generation_universal_no_go"] is True
    assert len(audit["ordinary_yukawa_invariant_assignments"]) == 8

    for record in audit["ordinary_yukawa_invariant_assignments"]:
        assert set(record["ordinary_yukawa_parities"].values()) == {0}
        assert set(record["psi_dressed_parities"].values()) == {1}
        assert record["charges"]["q_psi"] == 1


def test_no_go_is_conditional_on_at_least_one_nonzero_ptum_coefficient():
    audit = generation_universal_z2_yukawa_audit(())

    assert audit["ordinary_yukawa_invariant_assignment_count"] == 8
    assert audit["simultaneous_invariant_assignment_count"] == 8
    assert audit["generation_universal_no_go"] is False


@pytest.mark.parametrize(
    "active",
    [
        "down",
        ("down", "unknown"),
        ("down", "down"),
    ],
)
def test_discrete_symmetry_audit_rejects_malformed_operator_selection(active):
    with pytest.raises(ValueError):
        generation_universal_z2_yukawa_audit(active)
