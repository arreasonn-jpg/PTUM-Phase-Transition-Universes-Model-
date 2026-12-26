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


@pytest.fixture
def two_generation_texture_supports():
    return {
        "down": ((0, 0),),
        "up": (),
        "charged_lepton": (),
    }


def test_generation_dependent_texture_audit_finds_overlap_no_go(two_generation_texture_supports):
    from ptum_covariant_action import generation_dependent_z2_texture_audit

    audit = generation_dependent_z2_texture_audit(
        two_generation_texture_supports,
        {"down": ((0, 0),)},
        generations=2,
    )

    assert audit["assignments_examined"] == 2 ** 11
    assert audit["ordinary_yukawa_invariant_assignment_count"] > 0
    assert audit["simultaneous_invariant_assignment_count"] == 0
    assert audit["generation_dependent_no_go"] is True
    assert audit["shared_support_no_go"] is True
    assert audit["support_overlap"]["down"] == [(0, 0)]


def test_generation_dependent_disjoint_texture_can_be_charge_feasible(two_generation_texture_supports):
    from ptum_covariant_action import generation_dependent_z2_texture_audit

    audit = generation_dependent_z2_texture_audit(
        two_generation_texture_supports,
        {"down": ((0, 1),)},
        generations=2,
    )

    assert audit["support_overlap"]["down"] == []
    assert audit["simultaneous_invariant_assignment_count"] > 0
    assert audit["generation_dependent_no_go"] is False
    assert audit["shared_support_no_go"] is False


def test_generation_dependent_texture_audit_reports_no_ptum_operator_case(two_generation_texture_supports):
    from ptum_covariant_action import generation_dependent_z2_texture_audit

    audit = generation_dependent_z2_texture_audit(
        two_generation_texture_supports,
        {},
        generations=2,
    )

    assert audit["simultaneous_invariant_assignment_count"] == audit[
        "ordinary_yukawa_invariant_assignment_count"
    ]


@pytest.mark.parametrize(
    "yukawa,ptum,generations",
    [
        ({"down": (), "up": ()}, {}, 2),
        ({"down": (), "up": (), "charged_lepton": ()}, {}, 4),
        ({"down": ((2, 0),), "up": (), "charged_lepton": ()}, {}, 2),
        ({"down": ((True, 0),), "up": (), "charged_lepton": ()}, {}, 2),
        ({"down": ((0, 0), (0, 0)), "up": (), "charged_lepton": ()}, {}, 2),
        ({"down": (), "up": (), "charged_lepton": ()}, {"unknown": ()}, 2),
    ],
)
def test_generation_dependent_texture_audit_rejects_invalid_inputs(yukawa, ptum, generations):
    from ptum_covariant_action import generation_dependent_z2_texture_audit

    with pytest.raises(ValueError):
        generation_dependent_z2_texture_audit(yukawa, ptum, generations=generations)


def test_connected_quark_mixing_graph_removes_disjoint_texture_loophole():
    from ptum_covariant_action import generation_dependent_z2_texture_audit

    yukawa = {
        "down": ((0, 0), (1, 1), (2, 2)),
        "up": ((0, 0), (1, 1), (2, 2)),
        "charged_lepton": ((0, 0), (1, 1), (2, 2)),
    }
    ptum = {"down": ((0, 1),)}
    mixing = {"Q": ((0, 1), (1, 2))}
    unconstrained = generation_dependent_z2_texture_audit(yukawa, ptum, generations=3)
    constrained = generation_dependent_z2_texture_audit(
        yukawa, ptum, generations=3, left_mixing_edges=mixing
    )

    assert unconstrained["simultaneous_invariant_assignment_count"] > 0
    assert constrained["mixing_compatible_assignment_count"] == 2 ** 14
    assert constrained["simultaneous_invariant_assignment_count"] == 0
    assert constrained["generation_dependent_no_go"] is True
    assert constrained["assumptions"]["flavour_mixing_constraints_included"] is True


@pytest.mark.parametrize(
    "edges",
    [
        {"Q": ((0, 3),)},
        {"L": ((True, 1),)},
        {"Q": ((0, 1), (1, 0))},
        {"u": ((0, 1),)},
    ],
)
def test_generation_dependent_texture_audit_rejects_invalid_mixing_graph(edges):
    from ptum_covariant_action import generation_dependent_z2_texture_audit

    supports = {"down": (), "up": (), "charged_lepton": ()}
    with pytest.raises(ValueError):
        generation_dependent_z2_texture_audit(
            supports, {}, generations=3, left_mixing_edges=edges
        )
