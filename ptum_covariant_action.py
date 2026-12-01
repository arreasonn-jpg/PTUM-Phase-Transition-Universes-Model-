"""Machine-checkable field and operator registry for the classical PTUM+SM EFT.

This module validates representation and canonical-dimension bookkeeping only.
It does not evolve Standard Model fields, compute quantum corrections, or
replace the variational derivation in main.tex.
"""
from fractions import Fraction


SM_FIELD_REPRESENTATIONS = {
    "Q_L": {"su3": "3", "su2": "2", "hypercharge": Fraction(1, 6), "dimension": Fraction(3, 2)},
    "u_R": {"su3": "3", "su2": "1", "hypercharge": Fraction(2, 3), "dimension": Fraction(3, 2)},
    "d_R": {"su3": "3", "su2": "1", "hypercharge": Fraction(-1, 3), "dimension": Fraction(3, 2)},
    "L_L": {"su3": "1", "su2": "2", "hypercharge": Fraction(-1, 2), "dimension": Fraction(3, 2)},
    "e_R": {"su3": "1", "su2": "1", "hypercharge": Fraction(-1, 1), "dimension": Fraction(3, 2)},
    "H": {"su3": "1", "su2": "2", "hypercharge": Fraction(1, 2), "dimension": Fraction(1, 1)},
    "H_tilde": {"su3": "1", "su2": "2", "hypercharge": Fraction(-1, 2), "dimension": Fraction(1, 1)},
}

PTUM_SCALAR_REPRESENTATIONS = {
    name: {
        "su3": "1",
        "su2": "1",
        "hypercharge": Fraction(0, 1),
        "dimension": Fraction(1, 1),
        "reality": "real",
    }
    for name in ("Phi", "psi", "chi", "Phi_res")
}


def _conjugate_representation(rep):
    if rep == "3":
        return "3bar"
    if rep == "3bar":
        return "3"
    return rep


def _contains_singlet(group, rep_a, rep_b):
    """Whether the listed pair contains a singlet for the representations used."""
    if rep_a == "1" and rep_b == "1":
        return True
    if group == "su3":
        return {rep_a, rep_b} == {"3", "3bar"}
    if group == "su2":
        # The SU(2) doublet is pseudoreal: 2 x 2 contains an epsilon singlet.
        return rep_a == "2" and rep_b == "2"
    raise ValueError(f"Unsupported gauge group: {group}")


def yukawa_hypercharge_residuals():
    """Return total U(1)_Y charge for each gauge-invariant SM Yukawa monomial."""
    y = {name: rep["hypercharge"] for name, rep in SM_FIELD_REPRESENTATIONS.items()}
    return {
        "down": -y["Q_L"] + y["H"] + y["d_R"],
        "up": -y["Q_L"] + y["H_tilde"] + y["u_R"],
        "charged_lepton": -y["L_L"] + y["H"] + y["e_R"],
    }


def yukawa_nonabelian_singlet_checks():
    """Check colour and weak-isospin singlet contractions in the three operators."""
    definitions = {
        "down": ("Q_L", "H", "d_R"),
        "up": ("Q_L", "H_tilde", "u_R"),
        "charged_lepton": ("L_L", "H", "e_R"),
    }
    checks = {}
    for name, (left, higgs, right) in definitions.items():
        left_rep = SM_FIELD_REPRESENTATIONS[left]
        higgs_rep = SM_FIELD_REPRESENTATIONS[higgs]
        right_rep = SM_FIELD_REPRESENTATIONS[right]
        checks[name] = {
            "su3": _contains_singlet(
                "su3", _conjugate_representation(left_rep["su3"]), right_rep["su3"]
            ),
            "su2": _contains_singlet(
                "su2", _conjugate_representation(left_rep["su2"]), higgs_rep["su2"]
            ),
        }
    return checks


def operator_mass_dimensions():
    """Canonical mass dimensions of all interaction monomials in the specified EFT."""
    d = {name: rep["dimension"] for name, rep in SM_FIELD_REPRESENTATIONS.items()}
    d.update({name: rep["dimension"] for name, rep in PTUM_SCALAR_REPRESENTATIONS.items()})
    return {
        "ordinary_down_yukawa": d["Q_L"] + d["H"] + d["d_R"],
        "ordinary_up_yukawa": d["Q_L"] + d["H_tilde"] + d["u_R"],
        "ordinary_charged_lepton_yukawa": d["L_L"] + d["H"] + d["e_R"],
        "psi_d5_down": d["psi"] - Fraction(1, 1) + d["Q_L"] + d["H"] + d["d_R"],
        "psi_d5_up": d["psi"] - Fraction(1, 1) + d["Q_L"] + d["H_tilde"] + d["u_R"],
        "psi_d5_charged_lepton": d["psi"] - Fraction(1, 1) + d["L_L"] + d["H"] + d["e_R"],
        "higgs_portal": 2 * d["psi"] + 2 * d["H"],
        "waterfall_portal": 2 * d["Phi"] + 2 * d["psi"],
        "dark_matter_portal": 2 * d["chi"] + 2 * d["Phi_res"],
        "gauge_kinetic": Fraction(4, 1),
        "fermion_kinetic": Fraction(1, 1) + d["Q_L"] + d["Q_L"],
        "higgs_mass_term": Fraction(2, 1) + 2 * d["H"],
        "higgs_quartic": 4 * d["H"],
    }


def gauge_anomaly_audit():
    """Return exact one-generation SM perturbative and Witten-anomaly sums.

    Right-handed fermions are represented as left-handed charge conjugates:
    u_R^c, d_R^c and e_R^c therefore carry the opposite hypercharge and the
    conjugate colour representation. Dynkin indices are T(3)=T(2)=1/2;
    the SU(3) cubic index is A(3)=+1 and A(3bar)=-1.
    """
    y = {name: rep["hypercharge"]
         for name, rep in SM_FIELD_REPRESENTATIONS.items()}
    q = y["Q_L"]
    u_conjugate = -y["u_R"]
    d_conjugate = -y["d_R"]
    lepton_doublet = y["L_L"]
    electron_conjugate = -y["e_R"]
    dynkin_fundamental = Fraction(1, 2)

    perturbative = {
        "su3_cubic": 2 - 1 - 1,
        "su3_squared_u1": (
            2 * q * dynkin_fundamental
            + u_conjugate * dynkin_fundamental
            + d_conjugate * dynkin_fundamental
        ),
        "su2_squared_u1": (
            3 * q * dynkin_fundamental
            + lepton_doublet * dynkin_fundamental
        ),
        "u1_cubic": (
            6 * q**3
            + 3 * u_conjugate**3
            + 3 * d_conjugate**3
            + 2 * lepton_doublet**3
            + electron_conjugate**3
        ),
        "mixed_gravitational_u1": (
            6 * q
            + 3 * u_conjugate
            + 3 * d_conjugate
            + 2 * lepton_doublet
            + electron_conjugate
        ),
    }
    weak_doublets_per_generation = 3 + 1
    generation_count = 3
    weak_doublets_total = generation_count * weak_doublets_per_generation
    return {
        "perturbative_anomalies_per_generation": perturbative,
        "weak_doublets_per_generation": weak_doublets_per_generation,
        "weak_doublets_total": weak_doublets_total,
        "witten_su2_anomaly_absent": weak_doublets_total % 2 == 0,
        "right_handed_neutrino_included": False,
    }


def validate_gauge_anomaly_cancellation():
    """Check perturbative SM gauge anomalies and the global SU(2) anomaly."""
    audit = gauge_anomaly_audit()
    return (
        all(
            coefficient == 0
            for coefficient in
            audit["perturbative_anomalies_per_generation"].values()
        )
        and audit["witten_su2_anomaly_absent"]
    )


SECTOR_HILBERT_TENSOR_ASSIGNMENTS = {
    "Phi": ("canonical_kinetic", "V_eff"),
    "psi": ("canonical_kinetic", "V_psi0", "U_PhiPsi", "U_psiH"),
    "DM": ("canonical_kinetic", "m_chi2_chi2_over_2", "U_chi_r"),
    "DE": ("canonical_kinetic", "W"),
    "SM": (
        "gauge_kinetic",
        "Higgs_kinetic",
        "chiral_fermion_kinetic",
        "U_SM_Y",
        "U_Y",
    ),
}

SECTOR_TRANSFER_PAIRS = {
    "waterfall_phi_psi": {
        "interaction": "U_PhiPsi",
        "assigned_sector": "psi",
        "partner_sector": "Phi",
        "derivative_field": "Phi",
        "covariant_sector_coefficients": {
            "psi": Fraction(-1, 1),
            "Phi": Fraction(1, 1),
        },
        "homogeneous_time_coefficients": {
            "psi": Fraction(1, 1),
            "Phi": Fraction(-1, 1),
        },
        "current_mass_dimension": Fraction(5, 1),
    },
    "dark_matter_residual": {
        "interaction": "U_chi_r",
        "assigned_sector": "DM",
        "partner_sector": "DE",
        "derivative_field": "Phi_res",
        "covariant_sector_coefficients": {
            "DM": Fraction(-1, 1),
            "DE": Fraction(1, 1),
        },
        "homogeneous_time_coefficients": {
            "DM": Fraction(1, 1),
            "DE": Fraction(-1, 1),
        },
        "current_mass_dimension": Fraction(5, 1),
    },
    "dimension_five_yukawa": {
        "interaction": "U_Y",
        "assigned_sector": "SM",
        "partner_sector": "psi",
        "derivative_field": "psi",
        "covariant_sector_coefficients": {
            "psi": Fraction(1, 1),
            "SM": Fraction(-1, 1),
        },
        "homogeneous_time_coefficients": {
            "psi": Fraction(-1, 1),
            "SM": Fraction(1, 1),
        },
        "current_mass_dimension": Fraction(5, 1),
    },
    "higgs_portal": {
        "interaction": "U_psiH",
        "assigned_sector": "psi",
        "partner_sector": "SM",
        "derivative_field": "H",
        "covariant_sector_coefficients": {
            "psi": Fraction(-1, 1),
            "SM": Fraction(1, 1),
        },
        "homogeneous_time_coefficients": {
            "psi": Fraction(1, 1),
            "SM": Fraction(-1, 1),
        },
        "current_mass_dimension": Fraction(5, 1),
    },
}


def sector_transfer_audit():
    """Machine-check the manuscript's classical action-sector bookkeeping.

    This registry records the interaction assignment and the equal-and-
    opposite covariant currents obtained by varying the same classical
    action. It is not a replacement for the variational derivation and
    does not demonstrate dynamical or quantum conservation.
    """
    assigned_interactions = {
        "U_PhiPsi", "U_psiH", "U_chi_r", "U_Y"
    }
    assignment_counts = {
        interaction: sum(
            interaction in terms
            for terms in SECTOR_HILBERT_TENSOR_ASSIGNMENTS.values()
        )
        for interaction in assigned_interactions
    }
    interactions = {}
    for name, specification in SECTOR_TRANSFER_PAIRS.items():
        covariant_sum = sum(
            specification["covariant_sector_coefficients"].values(),
            Fraction(0, 1),
        )
        homogeneous_sum = sum(
            specification["homogeneous_time_coefficients"].values(),
            Fraction(0, 1),
        )
        interactions[name] = {
            **specification,
            "covariant_pair_sum": covariant_sum,
            "homogeneous_pair_sum": homogeneous_sum,
            "current_dimension_five": (
                specification["current_mass_dimension"] == Fraction(5, 1)
            ),
            "pairwise_conservation": (
                covariant_sum == 0 and homogeneous_sum == 0
            ),
        }
    return {
        "scope": "classical_tree_level_action_sector_bookkeeping",
        "sector_hilbert_tensor_assignments": SECTOR_HILBERT_TENSOR_ASSIGNMENTS,
        "interaction_assignment_counts": assignment_counts,
        "interaction_transfer_pairs": interactions,
        "ordinary_sm_yukawa_internal_to_sm": True,
        "dynamic_conservation_demonstrated": False,
        "quantum_conservation_demonstrated": False,
    }


def validate_sector_transfer_audit():
    """Require unique interaction assignment and exact opposite Q_i^nu pairs."""
    audit = sector_transfer_audit()
    expected_sectors = {"Phi", "psi", "DM", "DE", "SM"}
    return (
        set(audit["sector_hilbert_tensor_assignments"]) == expected_sectors
        and all(
            count == 1
            for count in audit["interaction_assignment_counts"].values()
        )
        and set(audit["interaction_assignment_counts"]) == {
            "U_PhiPsi", "U_psiH", "U_chi_r", "U_Y"
        }
        and len(audit["interaction_transfer_pairs"]) == 4
        and all(
            item["pairwise_conservation"] and item["current_dimension_five"]
            for item in audit["interaction_transfer_pairs"].values()
        )
        and audit["ordinary_sm_yukawa_internal_to_sm"]
    )


def validate_action_registry():
    """Check gauge invariance, dimensions, anomalies and classical sector bookkeeping."""
    hypercharge_ok = all(value == 0 for value in yukawa_hypercharge_residuals().values())
    nonabelian_ok = all(
        all(group_checks.values())
        for group_checks in yukawa_nonabelian_singlet_checks().values()
    )
    dimensions_ok = all(
        value == Fraction(4, 1) for value in operator_mass_dimensions().values()
    )
    ptum_singlets_ok = all(
        rep["su3"] == "1"
        and rep["su2"] == "1"
        and rep["hypercharge"] == 0
        and rep["reality"] == "real"
        for rep in PTUM_SCALAR_REPRESENTATIONS.values()
    )
    return (
        hypercharge_ok
        and nonabelian_ok
        and dimensions_ok
        and ptum_singlets_ok
        and validate_gauge_anomaly_cancellation()
        and validate_sector_transfer_audit()
    )
