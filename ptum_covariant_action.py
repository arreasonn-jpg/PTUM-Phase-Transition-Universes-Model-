"""Machine-checkable field, operator, and discrete-charge audits for PTUM+SM.

This module validates representation, canonical-dimension, anomaly, and
explicitly declared symmetry bookkeeping. It does not evolve Standard Model
fields, compute quantum corrections, or replace the variational derivation
in main.tex.
"""
from fractions import Fraction
from itertools import product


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


ACTION_FIELD_MASS_DIMENSIONS = {
    "Phi": Fraction(1, 1),
    "psi": Fraction(1, 1),
    "chi": Fraction(1, 1),
    "Phi_res": Fraction(1, 1),
    "H": Fraction(1, 1),
    "H_dagger": Fraction(1, 1),
    "O_SM": Fraction(4, 1),
}

ACTION_FIELD_SECTORS = {
    "Phi": "Phi",
    "psi": "psi",
    "chi": "DM",
    "Phi_res": "DE",
    "H": "SM",
    "H_dagger": "SM",
    "O_SM": "SM",
}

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

# Each entry is one interaction in the same action used for the Hilbert split.
# The coefficient dimension plus the field monomial dimension must equal four.
# Complex H and H^dagger are independent variational variables, so both
# derivatives must occur in the Higgs-portal transfer current.
ACTION_INTERACTION_REGISTRY = {
    "waterfall_phi_psi": {
        "interaction": "U_PhiPsi",
        "symbolic_coefficient": "alpha*m_psi^2/E_th^2",
        "monomial_prefactor": Fraction(1, 2),
        "assigned_sector": "psi",
        "partner_sector": "Phi",
        "coefficient_mass_dimension": Fraction(0, 1),
        "field_powers": {"Phi": 2, "psi": 2},
        "derivative_fields": ("Phi",),
    },
    "dark_matter_residual": {
        "interaction": "U_chi_r",
        "symbolic_coefficient": "g_DM",
        "monomial_prefactor": Fraction(1, 1),
        "assigned_sector": "DM",
        "partner_sector": "DE",
        "coefficient_mass_dimension": Fraction(0, 1),
        "field_powers": {"chi": 2, "Phi_res": 2},
        "derivative_fields": ("Phi_res",),
    },
    "dimension_five_yukawa": {
        "interaction": "U_Y",
        "symbolic_coefficient": "1/Lambda",
        "monomial_prefactor": Fraction(1, 1),
        "assigned_sector": "SM",
        "partner_sector": "psi",
        "coefficient_mass_dimension": Fraction(-1, 1),
        "field_powers": {"psi": 1, "O_SM": 1},
        "derivative_fields": ("psi",),
    },
    "higgs_portal": {
        "interaction": "U_psiH",
        "symbolic_coefficient": "g_psiH",
        "monomial_prefactor": Fraction(1, 2),
        "assigned_sector": "psi",
        "partner_sector": "SM",
        "coefficient_mass_dimension": Fraction(0, 1),
        "field_powers": {"psi": 2, "H": 1, "H_dagger": 1},
        "derivative_fields": ("H", "H_dagger"),
    },
}


def _interaction_mass_dimension(specification):
    """Derive an interaction's canonical mass dimension from its monomial."""
    prefactor = specification["monomial_prefactor"]
    if not isinstance(prefactor, Fraction) or prefactor <= 0:
        return None
    if not specification.get("symbolic_coefficient"):
        return None
    dimension = specification["coefficient_mass_dimension"]
    for field, power in specification["field_powers"].items():
        if (
            field not in ACTION_FIELD_MASS_DIMENSIONS
            or isinstance(power, bool)
            or not isinstance(power, int)
            or power < 0
        ):
            return None
        dimension += ACTION_FIELD_MASS_DIMENSIONS[field] * power
    return dimension


def _differentiate_interaction_monomial(specification, field):
    """Differentiate an exact rational monomial with respect to one field."""
    powers = dict(specification["field_powers"])
    power = powers.get(field, 0)
    if isinstance(power, bool) or not isinstance(power, int) or power < 1:
        return None
    coefficient_factor = specification["monomial_prefactor"] * power
    powers[field] = power - 1
    if powers[field] == 0:
        del powers[field]
    return coefficient_factor, powers


def sector_transfer_audit():
    """Derive action-split current signs and dimensions from interaction data.

    For an interaction U assigned to sector A, the on-shell Noether identity
    gives Q_A^nu = -sum_b (dU/db) nabla^nu b for fields b outside A.
    The complementary sector receives the opposite current. In homogeneous
    (-+++) FRW, nabla^0 b = -dot(b), so the time-component coefficients flip.

    This exact bookkeeping audit is not a replacement for the full vierbein
    variation, and it does not demonstrate dynamical or quantum conservation.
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
    for name, specification in ACTION_INTERACTION_REGISTRY.items():
        interaction = specification["interaction"]
        interaction_dimension = _interaction_mass_dimension(specification)
        components = []
        for field in specification["derivative_fields"]:
            field_dimension = ACTION_FIELD_MASS_DIMENSIONS.get(field)
            if (
                interaction_dimension is None
                or field_dimension is None
                or field not in specification["field_powers"]
                or specification["field_powers"][field] < 1
            ):
                continue
            potential_derivative_dimension = interaction_dimension - field_dimension
            field_gradient_dimension = field_dimension + Fraction(1, 1)
            differentiated = _differentiate_interaction_monomial(
                specification, field
            )
            if differentiated is None:
                continue
            derivative_factor, derivative_powers = differentiated
            components.append({
                "derivative_field": field,
                "derivative_coefficient_factor": derivative_factor,
                "derivative_monomial_powers": derivative_powers,
                "covariant_assigned_sector_coefficient_factor": -derivative_factor,
                "covariant_partner_sector_coefficient_factor": derivative_factor,
                "homogeneous_assigned_sector_coefficient_factor": derivative_factor,
                "homogeneous_partner_sector_coefficient_factor": -derivative_factor,
                "potential_derivative_mass_dimension": potential_derivative_dimension,
                "field_gradient_mass_dimension": field_gradient_dimension,
                "current_mass_dimension": (
                    potential_derivative_dimension + field_gradient_dimension
                ),
            })

        assigned_sector = specification["assigned_sector"]
        partner_sector = specification["partner_sector"]
        covariant_coefficients = {
            assigned_sector: Fraction(-1, 1),
            partner_sector: Fraction(1, 1),
        }
        homogeneous_coefficients = {
            sector: -coefficient
            for sector, coefficient in covariant_coefficients.items()
        }
        component_dimensions = {
            item["current_mass_dimension"] for item in components
        }
        current_dimension = (
            next(iter(component_dimensions))
            if len(component_dimensions) == 1
            else None
        )
        assignment_matches = (
            assignment_counts.get(interaction) == 1
            and assigned_sector in SECTOR_HILBERT_TENSOR_ASSIGNMENTS
            and interaction in SECTOR_HILBERT_TENSOR_ASSIGNMENTS[assigned_sector]
        )
        field_sectors_match_split = all(
            ACTION_FIELD_SECTORS.get(field) in {assigned_sector, partner_sector}
            for field in specification["field_powers"]
        )
        expected_external_fields = {
            field
            for field in specification["field_powers"]
            if ACTION_FIELD_SECTORS.get(field) == partner_sector
        }
        supplied_external_fields = tuple(specification["derivative_fields"])
        derivative_fields_complete = (
            len(supplied_external_fields) == len(set(supplied_external_fields))
            and set(supplied_external_fields) == expected_external_fields
        )
        derivative_fields_match_partner = (
            bool(components)
            and all(
                ACTION_FIELD_SECTORS.get(item["derivative_field"]) == partner_sector
                for item in components
            )
        )
        covariant_sum = sum(covariant_coefficients.values(), Fraction(0, 1))
        homogeneous_sum = sum(homogeneous_coefficients.values(), Fraction(0, 1))
        interactions[name] = {
            **specification,
            "interaction_mass_dimension": interaction_dimension,
            "current_components": components,
            "current_mass_dimension": current_dimension,
            "interaction_dimension_four": interaction_dimension == Fraction(4, 1),
            "current_dimension_five": current_dimension == Fraction(5, 1),
            "assignment_matches": assignment_matches,
            "field_sectors_match_split": field_sectors_match_split,
            "derivative_fields_complete": derivative_fields_complete,
            "derivative_fields_match_partner": derivative_fields_match_partner,
            "covariant_sector_coefficients": covariant_coefficients,
            "homogeneous_time_coefficients": homogeneous_coefficients,
            "covariant_pair_sum": covariant_sum,
            "homogeneous_pair_sum": homogeneous_sum,
            "pairwise_conservation": covariant_sum == 0 and homogeneous_sum == 0,
        }

    ordinary_sm_yukawa_internal_to_sm = (
        "U_SM_Y" in SECTOR_HILBERT_TENSOR_ASSIGNMENTS["SM"]
        and all(
            "U_SM_Y" not in terms
            for sector, terms in SECTOR_HILBERT_TENSOR_ASSIGNMENTS.items()
            if sector != "SM"
        )
    )
    return {
        "scope": "classical_tree_level_action_sector_bookkeeping",
        "sector_hilbert_tensor_assignments": SECTOR_HILBERT_TENSOR_ASSIGNMENTS,
        "interaction_assignment_counts": assignment_counts,
        "interaction_transfer_pairs": interactions,
        "ordinary_sm_yukawa_internal_to_sm": ordinary_sm_yukawa_internal_to_sm,
        "dynamic_conservation_demonstrated": False,
        "quantum_conservation_demonstrated": False,
    }


def validate_sector_transfer_audit():
    """Require unique action assignment, dimension-five currents and Q_i cancellation."""
    audit = sector_transfer_audit()
    expected_sectors = {"Phi", "psi", "DM", "DE", "SM"}
    expected_interactions = {"U_PhiPsi", "U_psiH", "U_chi_r", "U_Y"}
    return (
        set(audit["sector_hilbert_tensor_assignments"]) == expected_sectors
        and set(audit["interaction_assignment_counts"]) == expected_interactions
        and all(count == 1 for count in audit["interaction_assignment_counts"].values())
        and len(audit["interaction_transfer_pairs"]) == 4
        and all(
            item["interaction_dimension_four"]
            and item["current_dimension_five"]
            and item["assignment_matches"]
            and item["field_sectors_match_split"]
            and item["derivative_fields_complete"]
            and item["derivative_fields_match_partner"]
            and item["pairwise_conservation"]
            for item in audit["interaction_transfer_pairs"].values()
        )
        and audit["interaction_transfer_pairs"]["higgs_portal"]["derivative_fields"]
        == ("H", "H_dagger")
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


def generation_universal_z2_yukawa_audit(
    active_ptum_operators=("down", "up", "charged_lepton"),
):
    """Exhaustively test generation-universal Z2 charges for the Yukawa sector.

    The ordinary SM Yukawa monomials and the dimension-five PTUM operators
    use the same gauge-invariant fermion-Higgs field monomials. With
    generation-universal binary charges and q_psi=1, invariance of an
    ordinary Yukawa monomial fixes its parity to zero, while invariance of
    its psi-dressed copy would require that same parity to be one.

    active_ptum_operators lists the nonzero C_f sectors to test. The audit
    assumes the corresponding ordinary SM Yukawa sector is present.
    Generation-dependent flavour charges, matrix textures, and CKM/PMNS
    constraints are deliberately not inferred from unspecified matrices.
    """
    if isinstance(active_ptum_operators, str):
        raise ValueError("active_ptum_operators must be an iterable of operator names")
    try:
        active = tuple(active_ptum_operators)
    except TypeError as exc:
        raise ValueError(
            "active_ptum_operators must be an iterable of operator names"
        ) from exc
    allowed = {"down", "up", "charged_lepton"}
    if any(name not in allowed for name in active):
        raise ValueError(
            "active_ptum_operators must contain only down, up, charged_lepton"
        )
    if len(set(active)) != len(active):
        raise ValueError("active_ptum_operators must not contain duplicates")

    ordinary_preserving = []
    simultaneous_preserving = []
    for q_q, q_l, q_h, q_u, q_d, q_e in product((0, 1), repeat=6):
        charges = {
            "q_Q_L": q_q,
            "q_L_L": q_l,
            "q_H": q_h,
            "q_u_R": q_u,
            "q_d_R": q_d,
            "q_e_R": q_e,
            "q_psi": 1,
        }
        ordinary = {
            "down": (q_q + q_h + q_d) % 2,
            "up": (q_q + q_h + q_u) % 2,
            "charged_lepton": (q_l + q_h + q_e) % 2,
        }
        if not all(value == 0 for value in ordinary.values()):
            continue

        dressed = {
            name: (1 + ordinary[name]) % 2
            for name in active
        }
        record = {
            "charges": charges,
            "ordinary_yukawa_parities": ordinary,
            "psi_dressed_parities": dressed,
        }
        ordinary_preserving.append(record)
        if all(value == 0 for value in dressed.values()):
            simultaneous_preserving.append(record)

    no_go = bool(active) and not simultaneous_preserving
    return {
        "scope": "generation_universal_Z2_charge_assignment",
        "assignments_examined": 64,
        "psi_parity": 1,
        "active_ptum_operators": list(active),
        "ordinary_yukawa_invariant_assignment_count": len(ordinary_preserving),
        "simultaneous_invariant_assignment_count": len(simultaneous_preserving),
        "generation_universal_no_go": no_go,
        "ordinary_yukawa_invariant_assignments": ordinary_preserving,
        "simultaneous_invariant_assignments": simultaneous_preserving,
        "assumptions": {
            "ordinary_down_up_and_charged_lepton_yukawa_sectors_present": True,
            "generation_universal_binary_charges": True,
            "H_tilde_has_same_Z2_parity_as_H": True,
            "ordinary_and_PTUM_operators_share_the_same_field_monomials": True,
            "fixed_yukawa_and_C_f_coefficients_do_not_transform_as_spurions": True,
            "generation_dependent_flavour_assignments_assessed": False,
            "flavour_matrix_supports_supplied": False,
            "CKM_or_PMNS_constraints_included": False,
            "renormalized_thermal_bias_calculated": False,
            "domain_wall_network_evolution_calculated": False,
        },
    }


def generation_dependent_z2_texture_audit(
    yukawa_supports,
    ptum_supports,
    generations=3,
    psi_parity=1,
    left_mixing_edges=None,
):
    """Enumerate generation-dependent Z2 charges for explicitly supplied textures.

    A support pair (i, j) denotes a nonzero matrix entry connecting generation
    i of the left-handed multiplet to generation j of the right-handed one.
    The ordinary Yukawa monomial has parity q_left[i] + q_H + q_right[j].
    Its PTUM-dressed counterpart has the additional fixed q_psi parity.

    The audit does not invent Yukawa or Wilson-matrix textures. It requires
    both support maps from the caller and returns only an algebraic charge
    feasibility result. A shared nonzero support entry is an immediate
    no-go for q_psi=1, independently of generation-dependent assignments.

    ``left_mixing_edges`` optionally maps Q and/or L to generation-index
    pairs connected by nonzero entries of an unbroken-symmetry mixing matrix.
    Each edge requires equal Z2 charges at its endpoints. A connected graph
    therefore enforces a generation-universal charge on that left multiplet.
    This is a conditional graph constraint, not a fit to measured CKM/PMNS.
    """
    operators = {
        "down": ("Q", "d"),
        "up": ("Q", "u"),
        "charged_lepton": ("L", "e"),
    }
    if isinstance(generations, bool) or not isinstance(generations, int):
        raise ValueError("generations must be an integer")
    if not 1 <= generations <= 3:
        raise ValueError("generations must be between 1 and 3")
    if isinstance(psi_parity, bool) or psi_parity not in (0, 1):
        raise ValueError("psi_parity must be 0 or 1")
    if not isinstance(yukawa_supports, dict) or set(yukawa_supports) != set(operators):
        raise ValueError("yukawa_supports must define down, up, and charged_lepton")
    if not isinstance(ptum_supports, dict) or not set(ptum_supports) <= set(operators):
        raise ValueError("ptum_supports may define only down, up, charged_lepton")
    if left_mixing_edges is None:
        left_mixing_edges = {}
    if not isinstance(left_mixing_edges, dict) or not set(left_mixing_edges) <= {"Q", "L"}:
        raise ValueError("left_mixing_edges may define only Q and L")

    def normalize_edges(mapping, name):
        raw = mapping.get(name, ())
        if isinstance(raw, (str, bytes)):
            raise ValueError(f"{name} mixing edges must be an iterable of index pairs")
        try:
            pairs = tuple(tuple(pair) for pair in raw)
        except TypeError as exc:
            raise ValueError(f"{name} mixing edges must be an iterable of index pairs") from exc
        normalized = set()
        for pair in pairs:
            if len(pair) != 2:
                raise ValueError(f"{name} mixing edges must contain two indices")
            i, j = pair
            if (isinstance(i, bool) or isinstance(j, bool)
                    or not isinstance(i, int) or not isinstance(j, int)
                    or not 0 <= i < generations or not 0 <= j < generations or i == j):
                raise ValueError(f"{name} mixing edge is invalid for the generation range")
            edge = tuple(sorted((i, j)))
            if edge in normalized:
                raise ValueError(f"{name} mixing edges contain a duplicate")
            normalized.add(edge)
        return frozenset(normalized)

    mixing_edges = {name: normalize_edges(left_mixing_edges, name) for name in ("Q", "L")}

    def normalize_support(mapping, name):
        raw = mapping.get(name, ())
        if isinstance(raw, (str, bytes)):
            raise ValueError(f"{name} support must be an iterable of index pairs")
        try:
            pairs = tuple(tuple(pair) for pair in raw)
        except TypeError as exc:
            raise ValueError(f"{name} support must be an iterable of index pairs") from exc
        normalized = set()
        for pair in pairs:
            if len(pair) != 2:
                raise ValueError(f"{name} support entries must contain two indices")
            i, j = pair
            if (
                isinstance(i, bool) or isinstance(j, bool)
                or not isinstance(i, int) or not isinstance(j, int)
                or not 0 <= i < generations or not 0 <= j < generations
            ):
                raise ValueError(f"{name} support index is outside the generation range")
            if (i, j) in normalized:
                raise ValueError(f"{name} support contains a duplicate entry")
            normalized.add((i, j))
        return frozenset(normalized)

    y_support = {name: normalize_support(yukawa_supports, name) for name in operators}
    c_support = {name: normalize_support(ptum_supports, name) for name in operators}
    overlap = {
        name: sorted(y_support[name] & c_support[name])
        for name in operators
    }

    ordinary_count = 0
    simultaneous_count = 0
    mixing_compatible_count = 0
    variable_count = 5 * generations + 1
    for bits in product((0, 1), repeat=variable_count):
        q_q = bits[0:generations]
        q_l = bits[generations:2 * generations]
        q_h = bits[2 * generations]
        offset = 2 * generations + 1
        q_u = bits[offset:offset + generations]
        q_d = bits[offset + generations:offset + 2 * generations]
        q_e = bits[offset + 2 * generations:offset + 3 * generations]
        left = {"Q": q_q, "L": q_l}
        right = {"u": q_u, "d": q_d, "e": q_e}

        mixing_ok = all(
            left[name][i] == left[name][j]
            for name, edges in mixing_edges.items()
            for i, j in edges
        )
        if not mixing_ok:
            continue
        mixing_compatible_count += 1

        ordinary_ok = True
        for name, (left_name, right_name) in operators.items():
            for i, j in y_support[name]:
                if (left[left_name][i] + q_h + right[right_name][j]) % 2:
                    ordinary_ok = False
                    break
            if not ordinary_ok:
                break
        if not ordinary_ok:
            continue
        ordinary_count += 1

        dressed_ok = True
        for name, (left_name, right_name) in operators.items():
            for i, j in c_support[name]:
                parity = (
                    psi_parity + left[left_name][i] + q_h + right[right_name][j]
                ) % 2
                if parity:
                    dressed_ok = False
                    break
            if not dressed_ok:
                break
        if dressed_ok:
            simultaneous_count += 1

    has_overlap_no_go = psi_parity == 1 and any(overlap.values())
    return {
        "scope": "generation_dependent_Z2_explicit_flavour_supports",
        "generations": generations,
        "assignments_examined": 2 ** variable_count,
        "psi_parity": psi_parity,
        "ordinary_yukawa_invariant_assignment_count": ordinary_count,
        "simultaneous_invariant_assignment_count": simultaneous_count,
        "mixing_compatible_assignment_count": mixing_compatible_count,
        "left_mixing_edges": {name: sorted(edges) for name, edges in mixing_edges.items()},
        "generation_dependent_no_go": ordinary_count > 0 and simultaneous_count == 0,
        "shared_support_no_go": has_overlap_no_go,
        "support_overlap": overlap,
        "yukawa_supports": {name: sorted(values) for name, values in y_support.items()},
        "ptum_supports": {name: sorted(values) for name, values in c_support.items()},
        "assumptions": {
            "H_tilde_has_same_Z2_parity_as_H": True,
            "all_supplied_nonzero_entries_must_be_invariant": True,
            "generation_dependent_left_and_right_charges_allowed": True,
            "yukawa_and_ptum_supports_are_user_supplied": True,
            "flavour_mixing_constraints_included": any(mixing_edges.values()),
            "spurion_transformations_included": False,
            "renormalized_thermal_bias_calculated": False,
            "domain_wall_network_evolution_calculated": False,
        },
    }
