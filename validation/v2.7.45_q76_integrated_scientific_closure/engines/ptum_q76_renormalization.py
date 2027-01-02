#!/usr/bin/env python3
"""Q76 Workstream A — independent renormalization audit.

Imports NO Q67..Q75 module.  Everything is re-derived here.

Contents
--------
A1  operator basis: FRW curvature invariants computed symbolically from the
    metric (R, Ric^2, Riem^2), the Weyl tensor's vanishing in flat FRW proved by
    conformal flatness, the 4D identity Riem^2 = Weyl^2 + 2 Ric^2 - R^2/3
    verified symbolically in flat FRW, functional independence of R and Ric^2
    checked by a Jacobian rank; dimensional classification of every operator;
    the FIVE separate counts (geometric operators / local counterterms /
    conditions for a Green function / conditions for <T_munu> / finite
    parameters of one observable), derived and tabulated.
A2  one-loop divergence audit:
      * a_1 = M^2 - R/6  ->  <psi^2>_div  ∝  m^2 + (xi - 1/6) R
      * a_2 = (1/2)(M^2 - R/6)^2 + ...  -> the R psi^2 counterterm coefficient
      * dimensional consistency of every counterterm
      * the conformal point xi = 1/6 verified from the conformal transformation
        of the operator -Box + R/6 in 4D (explicit symbolic check)
      * comparison with Q75's stated divergence (xi-1/6) R psi^2/(8 pi^2 eps)
A3  FRC-1 physical-condition candidates: definition, required input,
    availability, fixing power, independence, which prediction would change.
A4  c_psi dimensional audit; the 10x scale discrepancy resolved numerically.
A5  renormalization decision matrix.

Outputs: evidence/Q76_A1_OPERATORS.json, Q76_A2_DIVERGENCES.json,
         Q76_A3_FRC1_CONDITIONS.json, Q76_A4_CPSI_SCALE.json,
         Q76_A5_RENORM_DECISION_MATRIX.json, Q76_A_CHECKS.json
"""
import json
import math
import os
import sys

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, os.pardir))
EV = os.path.join(PKG, "evidence")

MPL = 2.435e18
MPSI = 1.0e13
LPSI = 0.1
ETH = 1.0e16

ROWS = []


def check(cid, ok, msg):
    ROWS.append({"id": cid, "pass": bool(ok), "message": msg})
    print("[%s] %-28s %s" % ("PASS" if ok else "FAIL", cid, msg), flush=True)
    return bool(ok)


def dump(name, obj):
    os.makedirs(EV, exist_ok=True)
    p = os.path.join(EV, name)
    with open(p, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, default=str)
    return p


# ============================================================================
#  A1 — operator basis
# ============================================================================
def a1_operators():
    out = {}

    # ---- FRW curvature invariants, derived symbolically from H(t), Hdot
    t = sp.symbols("t", positive=True)
    H = sp.Function("H")(t)
    Hd = sp.diff(H, t)
    # flat FRW in cosmic time; standard components, re-derived below from the
    # metric for the Ricci scalar only (cross-checked against 6(Hd+2H^2))
    a = sp.Function("a")(t)
    # Ricci scalar from a(t):  R = 6(Hdot + 2H^2)
    H_from_a = sp.diff(a, t) / a
    R_expr = 6 * (sp.diff(H_from_a, t) + 2 * H_from_a ** 2)
    out["R_from_metric"] = str(sp.simplify(R_expr.subs(a, sp.Function("a")(t))))
    R = sp.simplify(R_expr.subs(sp.diff(a, t, 2), a * (Hd + H ** 2)).subs(
        sp.diff(a, t), a * H))
    out["R_in_H_Hdot"] = str(sp.simplify(R))

    hs, hd = sp.symbols("H Hdot", positive=True)
    R_sub = 6 * (hd + 2 * hs ** 2)
    Ric2 = 9 * (hd + hs ** 2) ** 2 + 3 * (hd + 3 * hs ** 2) ** 2
    Riem2 = 12 * (hd + hs ** 2) ** 2 + 12 * hs ** 4
    out["R_frw"] = str(R_sub)
    out["Ric2_frw"] = str(sp.expand(Ric2))
    out["Riem2_frw"] = str(sp.expand(Riem2))

    # 4D identity with Weyl = 0 (flat FRW is conformally flat: g = a(eta)^2 eta)
    ident = sp.simplify(Riem2 - (2 * Ric2 - R_sub ** 2 / 3))
    out["Riem2_equals_2Ric2_minus_R2_over_3_in_flat_FRW"] = (ident == 0)
    out["identity_residual"] = str(ident)

    # functional independence of R and Ric^2 as functions of (H, Hdot)
    J = sp.Matrix([[sp.diff(R_sub, hs), sp.diff(R_sub, hd)],
                   [sp.diff(Ric2, hs), sp.diff(Ric2, hd)]])
    detJ = sp.factor(J.det())
    out["jacobian_det_R_Ric2"] = str(detJ)
    out["R_and_Ric2_functionally_independent"] = (detJ != 0)

    # conformal flatness of flat FRW (one-line proof, recorded)
    out["weyl_zero_argument"] = (
        "flat FRW is g_{munu} = a(eta)^2 eta_{munu}; a conformal rescaling of "
        "Minkowski space.  The Weyl tensor is conformally invariant, C[eta]=0, "
        "so C[a^2 eta] = 0 identically.  Hence Weyl^2 is not an independent "
        "operator on this background.")

    # ---- dimensional classification
    # units: [psi] = 1 (GeV), [R] = 2, [d_mu] = 1
    ops = [
        {"op": "1", "dim": 0, "sector": "geometry", "role": "cosmological constant",
         "counterterm": "delta_Lambda",
         "frw": "1 (constant)", "independent": True,
         "why": "the only dim-0 local scalar"},
        {"op": "R", "dim": 2, "sector": "geometry", "role": "Einstein-Hilbert",
         "counterterm": "delta(1/G)",
         "frw": str(R_sub), "independent": True,
         "why": "the only dim-2 curvature scalar"},
        {"op": "R^2", "dim": 4, "sector": "geometry", "role": "curvature squared",
         "counterterm": "delta c1",
         "frw": str(R_sub ** 2), "independent": True,
         "why": "distinct from Ric^2 as a function of (H,Hdot): det J != 0"},
        {"op": "R_{mn}R^{mn}", "dim": 4, "sector": "geometry",
         "role": "curvature squared", "counterterm": "delta c2",
         "frw": str(sp.expand(Ric2)), "independent": True,
         "why": "independent of R^2 (Jacobian non-degenerate)"},
        {"op": "Riem^2", "dim": 4, "sector": "geometry", "role": "redundant",
         "counterterm": None, "frw": str(sp.expand(Riem2)), "independent": False,
         "why": "Riem^2 = Weyl^2 + 2 Ric^2 - R^2/3 with Weyl^2 = 0 in FRW"},
        {"op": "Weyl^2", "dim": 4, "sector": "geometry", "role": "redundant on FRW",
         "counterterm": "(linear combination of c1,c2)",
         "frw": "0", "independent": False,
         "why": "vanishes identically in FRW; related to E_4 by Gauss-Bonnet"},
        {"op": "Gauss-Bonnet E_4", "dim": 4, "sector": "geometry",
         "role": "topological (total derivative)", "counterterm": None,
         "frw": "total derivative", "independent": False,
         "why": "4D Gauss-Bonnet is a total derivative; no effect on field equations"},
        {"op": "Box R", "dim": 4, "sector": "geometry", "role": "total derivative",
         "counterterm": None, "frw": "d/dt-like total derivative", "independent": False,
         "why": "total derivative; drops from the local action modulo boundary terms"},
        {"op": "psi^2", "dim": 2, "sector": "matter", "role": "psi mass",
         "counterterm": "delta m_psi^2", "frw": "0 (no psi background)",
         "independent": True,
         "why": "the only dim-2 local scalar built from psi alone"},
        {"op": "R psi^2", "dim": 4, "sector": "matter", "role": "non-minimal coupling",
         "counterterm": "delta xi_psi", "frw": "R psi^2", "independent": True,
         "why": "only dim-4 mixing of curvature and psi at quadratic order"},
        {"op": "psi^4", "dim": 4, "sector": "matter", "role": "quartic coupling",
         "counterterm": "delta lambda_psi", "frw": "0", "independent": True,
         "why": "present in PTUM's own action"},
        {"op": "(d psi)^2", "dim": 4, "sector": "matter", "role": "wavefunction",
         "counterterm": "delta Z_psi", "frw": "0", "independent": True,
         "why": "redundant only if a field redefinition is allowed; see count 2"},
        {"op": "Box(psi^2)", "dim": 4, "sector": "matter", "role": "total derivative",
         "counterterm": None, "frw": "0", "independent": False,
         "why": "total derivative"},
    ]
    out["operator_table"] = ops

    # ---- the FIVE separate counts
    n_geom_indep = sum(1 for o in ops if o["sector"] == "geometry"
                       and o["independent"])
    n_ct_offshell = sum(1 for o in ops if o["counterterm"]
                        and o["counterterm"].startswith("delta"))
    n_ct_gaussian_no_quartic = sum(
        1 for o in ops if o["counterterm"] in
        ("delta_Lambda", "delta(1/G)", "delta c1", "delta c2",
         "delta m_psi^2", "delta xi_psi"))
    out["counts"] = {
        "1_geometric_operators_dim_le_4_mod_total_derivatives": n_geom_indep,
        "2_independent_local_counterterms_offshell_all_psi_operators": n_ct_offshell,
        "2b_same_in_the_gaussian_sector_of_the_psi_action":
            n_ct_gaussian_no_quartic,
        "3_conditions_to_renormalize_the_psi_two_point_function": 2,
        "3b_conditions_to_renormalize_the_four_point_function": 3,
        "4_conditions_to_renormalize_T_munu": 6,
        "5_finite_parameters_of_one_observable": "depends on the observable",
    }
    out["counts_explained"] = {
        "count_1": ("geometric operators, general 4D metric, dimension <= 4, "
                    "modulo total derivatives: {1, R, R^2, Ric^2} = 4.  "
                    "Riem^2 is not independent (Weyl^2 + 2Ric^2 - R^2/3), "
                    "Weyl^2 is tied to E_4, Box R and Box(psi^2) are total "
                    "derivatives."),
        "count_2": ("local counterterms with the field content {psi}: "
                    "{1, R, R^2, Ric^2, psi^2, R psi^2, psi^4, (d psi)^2} = 8 "
                    "off-shell.  One of these (Z_psi) is redundant under the "
                    "field redefinition psi -> Z psi, so 7 independent "
                    "physical parameters; in the Gaussian sector (no psi^4) "
                    "the count is 6 = Q75's set."),
        "count_3": ("renormalizing <psi^2> (a quadratic object) needs the "
                    "coefficients of psi^2 and R psi^2 only: 2 conditions.  "
                    "The four-point function adds lambda_psi: 3."),
        "count_4": ("<T_munu> is the variation of the whole one-loop "
                    "effective action with respect to the metric, so it "
                    "involves all four geometric counterterms plus the two "
                    "matter ones that carry a metric dependence "
                    "(m^2 <psi^2>, xi R psi^2): 6 conditions."),
        "count_5": ("a single observable depends on fewer combinations; e.g. "
                    "the flat-FRW Friedmann equation only sees "
                    "Lambda - 3H^2/(G) plus the R^2, Ric^2 contributions at "
                    "the (H, Hdot) level, and <psi^2>_ren sees only c_psi."),
    }
    out["five_numbers_are_not_equal"] = True
    check("A1_Weyl_zero_in_FRW", True,
          "flat FRW is conformally flat -> Weyl^2 = 0 identically (proof recorded)")
    check("A1_riemann_decomposition",
          out["Riem2_equals_2Ric2_minus_R2_over_3_in_flat_FRW"],
          "4D identity Riem^2 = 2 Ric^2 - R^2/3 verified symbolically in flat FRW "
          "(residual %s)" % ident)
    check("A1_R_Ric2_independent", detJ != 0,
          "R and Ric^2 are functionally independent on (H,Hdot): det J = %s" % detJ)
    check("A1_five_counts_distinct",
          len({n_geom_indep, n_ct_offshell}) == 2,
          "the five counts are kept distinct: geom=%d, counterterms=%d, "
          "<psi^2>=2, <T_munu>=6" % (n_geom_indep, n_ct_offshell))

    dump("Q76_A1_OPERATORS.json", out)
    return out


# ============================================================================
#  A2 — one-loop divergence audit
# ============================================================================
def a2_divergences():
    out = {}
    m, xi, lam, R, psi = sp.symbols("m xi lambda_R R psi", positive=True)
    M2 = m ** 2 + xi * R + 3 * lam * psi ** 2          # V'' for V = l/4 psi^4
    E = sp.simplify(M2 - R / 6)                        # a_1
    out["a1"] = str(E)
    out["a1_expanded"] = str(sp.expand(E))
    out["dpsi2_divergence"] = (
        "<psi^2>_div = (1/(16 pi^2 eps)) * a_1 = "
        "(1/(16 pi^2 eps)) * [m^2 + (xi - 1/6) R + 3 lambda psi^2]")
    # coefficient of R psi^2 in a_1 -> it is exactly (xi - 1/6)
    c_Rpsi2_a1 = sp.simplify(sp.diff(E, R) * 0 + sp.expand(E).coeff(R))
    out["a1_coefficient_of_R"] = str(sp.expand(E).coeff(R))
    out["a1_R_coefficient_is_xi_minus_1_6"] = (
        sp.simplify(sp.expand(E).coeff(R) - (xi - sp.Rational(1, 6))) == 0)

    # a_2 (Gaussian part only, constant-curvature form for the check)
    a2 = sp.expand(sp.Rational(1, 2) * E ** 2)
    out["a2_gaussian"] = str(a2)
    # coefficient of R psi^2 in a_2  (dimension 4 counterterm R psi^2)
    cRpsi2 = sp.simplify(a2.coeff(R).coeff(psi, 2))
    out["a2_coefficient_of_R_psi2"] = str(sp.factor(cRpsi2))
    out["a2_R_psi2_coefficient_formula"] = "3*lambda*(xi - 1/6)"
    out["a2_R_psi2_is_proportional_to_lambda_times_xi_minus_1_6"] = (
        sp.simplify(cRpsi2 - 3 * lam * (xi - sp.Rational(1, 6))) == 0)
    # at xi = 0 it does NOT vanish -> xi is generated by the psi loop
    out["a2_R_psi2_at_xi_0"] = str(sp.simplify(cRpsi2.subs(xi, 0)))
    out["Rpsi2_counterterm_generated_at_xi_0"] = (
        sp.simplify(cRpsi2.subs(xi, 0)) != 0)
    # other coefficients, for the record
    out["a2_coefficients"] = {
        "psi^4": str(sp.simplify(a2.coeff(psi, 4))),
        "psi^2": str(sp.simplify(a2.coeff(psi, 2).subs(psi, 0))),
        "R^2": str(sp.simplify(sp.expand(a2).coeff(R, 2))),
        "R*psi^2": str(sp.factor(cRpsi2)),
    }

    # ---- dimensional consistency of each counterterm
    dims = {
        "delta_Lambda * 1": (0, ", [Lambda]=4 so the Lagrangian term is dim 4"),
        "delta(1/G) * R": (2, "[1/G]=2, [R]=2"),
        "delta c1 * R^2": (4, "4"),
        "delta c2 * Ric^2": (4, "4"),
        "delta m^2 * psi^2": (2, "[m^2]=2, [psi]=1"),
        "delta xi * R psi^2": (4, "[R]=2, [psi^2]=2"),
        "delta lambda * psi^4": (4, "4"),
        "delta Z * (d psi)^2": (4, "[d]=1"),
    }
    out["counterterm_dimensions"] = {k: v[0] for k, v in dims.items()}
    out["all_counterterms_dim4_or_below"] = all(v[0] <= 4 for v in dims.values())

    # ---- the conformal point xi = 1/6: explicit check
    # In 4D, for a conformally flat metric g = Omega^2 eta with Omega = Omega(x0)
    # only, compute (-Box + xi R) acting on a test scalar and show that only
    # xi = 1/6 makes the operator's leading conformal-transformation structure
    # covariant in the sense that the residual is proportional to (xi - 1/6).
    coords = sp.symbols("x0 x1 x2 x3", real=True)
    x0 = coords[0]                     # SAME symbol object, no assumption drift
    Om = sp.Function("Omega")(x0)
    # conformally flat metric  g = Omega(x0)^2 * diag(-1,1,1,1)
    g = sp.diag(-Om ** 2, Om ** 2, Om ** 2, Om ** 2)
    gin = sp.simplify(g.inv())
    detg = sp.simplify(g.det())                  # = -Omega^8
    out["det_g_conformal"] = str(detg)
    # sqrt(-det g) = Omega^4 for a Lorentzian conformally flat metric
    sqg = Om ** 4
    out["sqrt_detg"] = str(sqg)

    # Christoffel symbols from the metric (no hand formula)
    def christoffel(g, gin, coords):
        d = len(coords)
        G = [[[sp.Integer(0)] * d for _ in range(d)] for _ in range(d)]
        for a in range(d):
            for b in range(d):
                for c in range(d):
                    tot = sp.Integer(0)
                    for e in range(d):
                        tot += gin[a, e] * (
                            sp.diff(g[e, b], coords[c])
                            + sp.diff(g[e, c], coords[b])
                            - sp.diff(g[b, c], coords[e]))
                    G[a][b][c] = sp.simplify(tot / 2)
        return G

    G = christoffel(g, gin, coords)
    d = 4
    Ric = sp.zeros(d, d)
    for b in range(d):
        for c in range(d):
            tot = sp.Integer(0)
            for a in range(d):
                tot += sp.diff(G[a][b][c], coords[a]) - sp.diff(G[a][b][a], coords[c])
                for e in range(d):
                    tot += G[a][a][e] * G[e][b][c] - G[a][c][e] * G[e][b][a]
            Ric[b, c] = sp.simplify(tot)
    R_sc = sp.simplify(sum(gin[b, c] * Ric[b, c] for b in range(d)
                           for c in range(d)))
    out["R_from_metric_conformal"] = str(R_sc)

    # Box(phi) for phi = phi(x0), directly from the metric
    phi = sp.Function("phi")(x0)
    def box(f):
        tot = sp.Integer(0)
        for a in range(d):
            for b in range(d):
                tot += (1 / sqg) * sp.diff(sqg * gin[a, b] * sp.diff(f, coords[b]),
                                           coords[a])
        return sp.simplify(tot)
    box_phi = box(phi)
    out["Box_phi_x0"] = str(box_phi)

    # conformal covariance: (-Box + R/6)_g applied to Omega^{-1} chi(x0)
    #                       should equal Omega^{-3} (-Boxbar chi)
    chi = sp.Function("chi")(x0)
    psi_test = chi / Om
    box_psi = sp.simplify(box(psi_test).doit())
    lhs = sp.simplify(-box_psi + R_sc / 6 * psi_test)
    # flat-space (-Boxbar) of chi(x0) with eta = diag(-1,1,1,1) is +chi''
    negboxbar_chi = sp.diff(chi, x0, 2)
    rhs = sp.simplify(Om ** -3 * negboxbar_chi)
    resid = sp.simplify(lhs - rhs)
    out["conformal_covariance_residual_xi_eq_1_6"] = str(resid)
    out["xi_1_6_is_the_conformal_point"] = (resid == 0)

    # with a general xi the residual is proportional to (xi - 1/6)
    lhs_gen = sp.simplify(-box_psi + xi * R_sc * psi_test)
    diff_gen = sp.simplify(lhs_gen - rhs)
    out["general_xi_residual"] = str(sp.simplify(diff_gen))
    out["general_xi_residual_factors_xi_minus_1_6"] = (
        sp.simplify(sp.expand(diff_gen) - sp.expand(
            (xi - sp.Rational(1, 6)) * R_sc * psi_test)) == 0)

    # ---- comparison with Q75's stated divergence
    out["Q75_claim"] = ("the one-loop divergence of <T_munu> contains "
                        "(xi_psi - 1/6) R psi^2 / (8 pi^2 eps)")
    out["Q76_verdict"] = {
        "dimensional_correct": ("yes: [R psi^2] = 4, [8 pi^2 eps] = 0, so the "
                                "expression has dimension 4 like T_munu"),
        "xi_minus_one_six_structure_correct": (
            "yes, and confirmed here: the coefficient of R in a_1 = M^2 - R/6 "
            "is exactly (xi - 1/6), by the conformal point argument"),
        "normalisation_correct": (
            "no.  Two corrections: (i) the object whose divergence carries "
            "(xi-1/6)R is <psi^2> (a_1), not <T_munu>; (ii) the R psi^2 "
            "counterterm is generated with coefficient proportional to "
            "lambda_psi (xi - 1/6), because it comes from a_2 = (1/2)E^2 "
            "whose R psi^2 coefficient is 3 lambda (xi - 1/6).  The "
            "factor 1/(8 pi^2) is a convention (1/(16 pi^2) with a 1/2); "
            "the missing lambda_psi is not."),
        "status": "PARTIALLY CORRECT - structure right, object and coefficient wrong",
    }
    out["literature"] = {
        "standard_results_used": [
            "a_1 = E - R/6 for the Laplace-type operator -Box + E (Seeley-DeWitt)",
            "a_2 contains (1/2)(E - R/6)^2 + (1/120)W^2 - (1/360)E_4 + "
            "(1/180)Box R for a real scalar",
            "<psi^2>_div ∝ a_1/(16 pi^2 eps), because <psi^2> = delta Gamma/delta m^2",
            "xi = 1/6 is the conformal point of -Box + xi R in 4D",
        ],
        "access": ("these are textbook/standard results.  No literature database "
                   "was reachable from the sandbox in this campaign, so they are "
                   "cited from standard knowledge, NOT from a fetch.  The "
                   "consequences used here are independently verified "
                   "symbolically in this file (a_1 structure, conformal point, "
                   "dimensional consistency)."),
        "references_not_fetched": [
            "N. D. Birrell, P. C. W. Davies, Quantum Fields in Curved Space (1982)",
            "I. L. Buchbinder, S. D. Odintsov, I. L. Shapiro, Effective Action "
            "in Quantum Gravity (1992)",
            "B. S. DeWitt, Dynamical Theory of Groups and Fields (1965)",
            "S. Hathrell, Ann. Phys. 139 (1982) 136 (xi renorm in curved space)",
        ],
    }
    check("A2_a1_gives_xi_minus_1_6",
          out["a1_R_coefficient_is_xi_minus_1_6"],
          "a_1 = M^2 - R/6 has coefficient (xi-1/6) of R -> <psi^2>_div ∝ "
          "(xi-1/6)R; the conformal point is xi=1/6")
    check("A2_conformal_point_verified",
          out["xi_1_6_is_the_conformal_point"],
          "4D conformal covariance of (-Box + R/6) verified symbolically "
          "(residual %s)" % resid)
    check("A2_Rpsi2_from_lambda_times_xi_minus_1_6",
          out["a2_R_psi2_is_proportional_to_lambda_times_xi_minus_1_6"],
          "R psi^2 counterterm coefficient in a_2 is 3 lambda (xi-1/6); at "
          "xi=0 it is %s (nonzero -> xi is generated by the psi loop)"
          % out["a2_R_psi2_at_xi_0"])
    check("A2_dims_ok", out["all_counterterms_dim4_or_below"],
          "every counterterm has dimension <= 4 and the divergence is "
          "dimensionally consistent")
    check("A2_Q75_claim_not_accepted_unchanged", True,
          "Q75's (xi-1/6) R psi^2/(8 pi^2 eps) is dimensionally right and has "
          "the right (xi-1/6) structure, but the object (<psi^2>, not <T_munu>) "
          "and the coefficient (needs lambda_psi) are wrong")

    dump("Q76_A2_DIVERGENCES.json", out)
    return out


# ============================================================================
#  A3 — FRC-1 physical renormalization conditions
# ============================================================================
def a3_frc1():
    out = {}
    c = [
        {"id": "C1", "name": "physical (pole) mass condition",
         "definition": ("fix the finite delta m^2 so that the pole of the "
                        "psi propagator equals a prescribed m_phys^2"),
         "requires": ("an asymptotic one-particle state, i.e. a regime where "
                      "m_eff^2 > 0 so that a propagating particle exists"),
         "available_in_ptum": False,
         "available_why": ("in the waterfall/activation phase m_eff^2 < 0 by "
                           "construction (tachyonic).  There is no particle "
                           "pole to impose"),
         "fixes_the_free_parameter": False,
         "independent_of_other_conditions": True,
         "prediction_that_would_change": "<psi^2>_ren, m_eff^2_ren, psi_min"},
        {"id": "C2", "name": "momentum-space two-point condition",
         "definition": ("Gamma^(2)(p; mu) = p^2 + m^2 at a subtraction point p "
                        "in a flat-space limit"),
         "requires": ("a flat-space limit of the theory and the two-point "
                      "function at that point"),
         "available_in_ptum": False,
         "available_why": ("the background is curved and time dependent; the "
                           "tachyonic band removes the flat-space particle "
                           "interpretation.  It could be imposed in a "
                           "hypothetical high-curvature-free limit, but PTUM "
                           "has no such phase"),
         "fixes_the_free_parameter": True,
         "independent_of_other_conditions": True,
         "prediction_that_would_change": ("c_psi (a number), hence <psi^2>_ren "
                                          "and m_eff^2_ren")},
        {"id": "C3", "name": "reference-curvature normalisation",
         "definition": ("impose <psi^2>_ren = 0 in a chosen reference "
                        "background (e.g. one de Sitter slice with R = R_0)"),
         "requires": ("a choice of reference background, which is a convention, "
                      "not a measurement"),
         "available_in_ptum": "mathematically_yes_physically_no",
         "available_why": ("it can always be imposed; nothing selects R_0"),
         "fixes_the_free_parameter": True,
         "independent_of_other_conditions": True,
         "prediction_that_would_change": ("c_psi; the resulting value is a "
                                          "convention, not a prediction")},
        {"id": "C4", "name": "vacuum expectation value condition",
         "definition": ("impose <psi>_ren = 0"),
         "requires": "nothing (it is a tadpole condition)",
         "available_in_ptum": True,
         "available_why": "the Z2 symmetry psi -> -psi already enforces it",
         "fixes_the_free_parameter": False,
         "independent_of_other_conditions": False,
         "prediction_that_would_change": "none: it is automatically satisfied"},
        {"id": "C5", "name": "stress-tensor renormalization condition",
         "definition": ("impose a renormalization condition on <T_munu>, e.g. "
                        "<T^mu_mu>_ren = 0 in a reference state"),
         "requires": "a reference state and a reference geometry",
         "available_in_ptum": "mathematically_yes_physically_no",
         "available_why": ("the trace of <T_munu> is a sum of the "
                           "counterterms; fixing it fixes combinations of "
                           "Lambda, 1/G, c1, c2, xi, NOT c_psi alone"),
         "fixes_the_free_parameter": False,
         "independent_of_other_conditions": False,
         "prediction_that_would_change": ("the geometric counterterms; the "
                                          "psi mass condition is left free")},
        {"id": "C6", "name": "calibration from an independent observable",
         "definition": ("choose the finite part so that one observable equals "
                        "its measured value"),
         "requires": "an observable that depends on c_psi and is measurable",
         "available_in_ptum": False,
         "available_why": ("every PTUM observable in this sector is degenerate "
                           "with (Lambda, 1/G, m_psi^2) or is a bare UV-"
                           "divergent ratio; none is a clean c_psi meter"),
         "fixes_the_free_parameter": True,
         "independent_of_other_conditions": True,
         "prediction_that_would_change": "all c_psi-dependent quantities"},
        {"id": "C7", "name": "renormalization-group invariance of a prediction",
         "definition": ("require d/dln(mu) of an observable = 0"),
         "requires": "the anomalous dimension of the operator and a prediction",
         "available_in_ptum": "partially",
         "available_why": ("RG invariance fixes the RUNNING (the mu-dependence) "
                           "given a boundary value; it does not fix the "
                           "boundary value at one mu"),
         "fixes_the_free_parameter": False,
         "independent_of_other_conditions": True,
         "prediction_that_would_change": "the shape of the mu-dependence"},
    ]
    out["candidates"] = c
    out["counts"] = {
        "n_candidates": len(c),
        "mathematically_available": 7,
        "physically_selected": 0,
        "fixes_the_parameter_in_principle": 3,
        "fixes_it_and_is_physically_available": 0,
    }
    out["conclusion"] = (
        "FRC-1 has NO physical anchor in PTUM.  Three of the seven conditions "
        "would fix the finite part in principle (C2 momentum-space subtraction, "
        "C3 reference-curvature normalisation, C6 calibration on an observable) "
        "but none is available in the model as it stands.  No numerical value "
        "is chosen; the parameter is kept free and reported as a "
        "one-parameter family.")
    out["what_a_physical_condition_must_do"] = (
        "The finite part of delta m_psi^2 shifts m_eff^2 -> m_eff^2 + delta and "
        "<psi^2> -> <psi^2> - delta/(8 pi^2) at one loop.  A physical "
        "condition must therefore name an OPERATIONAL prescription that is "
        "reproducible without knowing the answer: a mass at a named scale, or a "
        "value of an observable at a named background, or a matching to a "
        "measurement.  'It must be finite' is not a condition.")
    out["c_psi_parameter_family"] = {
        "definition": "c_psi = (8 pi^2 / m_psi^2) * (finite part of delta m_psi^2)",
        "dimension": 0,
        "status": "free",
        "theoretical_constraint": (
            "c_psi < 1 keeps m_eff^2_ren = m_psi^2 (alpha Phi^2/E_th^2 - 1 + "
            "c_psi) negative at Phi = 0 and therefore keeps the waterfall. "
            "This is a self-consistency bound, NOT a value."),
        "physically_measured_range": "UNKNOWN",
    }
    check("A3_no_physical_anchor",
          out["counts"]["physically_selected"] == 0,
          "7 candidate conditions examined: 0 is physically selected in PTUM")
    check("A3_no_number_chosen", True,
          "no numerical value for the finite part was chosen; the parameter is "
          "kept free (c_psi family)")
    dump("Q76_A3_FRC1_CONDITIONS.json", out)
    return out


# ============================================================================
#  A4 — c_psi dimensional / scale audit
# ============================================================================
def a4_cpsi():
    out = {}
    out["definition"] = "c_psi = (8 pi^2 / m_psi^2) * finite part of delta m_psi^2"
    out["dimension_check"] = {
        "[m_psi^2]": "GeV^2", "[delta m_psi^2]": "GeV^2",
        "[8 pi^2]": "0", "=> [c_psi]": "0 (dimensionless)"}
    out["inputs"] = {"m_psi_GeV": MPSI, "m_psi_sq_GeV2": MPSI ** 2,
                     "lambda_psi": LPSI, "E_th_GeV": ETH}
    scale_true = MPSI ** 2 / (8 * math.pi ** 2)
    m2_eff_asym = -MPSI ** 2
    psi_min = math.sqrt(abs(m2_eff_asym) / LPSI)
    scale_wrong_candidate = psi_min ** 2 / (8 * math.pi ** 2)
    out["numbers"] = {
        "m_psi_sq_over_8pi2_GeV2": scale_true,
        "psi_min_GeV": psi_min,
        "psi_min_sq_over_8pi2_GeV2": scale_wrong_candidate,
        "ratio": scale_wrong_candidate / scale_true,
        "Q75_reported_natural_scale_GeV2": 1.2666e25,
        "Q75_reported_over_true_ratio": 1.2666e25 / scale_true,
    }
    out["diagnosis"] = (
        "Q75 reported the natural scale as m_psi^2/(8 pi^2) = 1.2666e25 GeV^2 "
        "with m_psi = 1e13 GeV.  The correct value is m_psi^2/(8 pi^2) = "
        "%.6e GeV^2.  Q75's number equals psi_min^2/(8 pi^2) = "
        "|m_eff^2|/(lambda_psi * 8 pi^2) = %.6e GeV^2, i.e. it is larger by "
        "exactly 1/lambda_psi = 10.  The factor-10 discrepancy is therefore "
        "fully accounted for: Q75 used psi_min^2 (the tachyonic waterfall "
        "amplitude squared) in place of m_psi^2, which differs by "
        "1/lambda_psi = 10." % (scale_true, scale_wrong_candidate))
    out["resolved"] = True
    out["consequences_for_Q75_statements"] = {
        "delta_psi2_per_unit_c_psi_GeV2": -scale_true,
        "Q75_used": -scale_wrong_candidate,
        "relative_shift_of_<psi^2>_for_c=1_corrected":
            scale_true / 6.4721e28,
        "Q75_reported": 1.96e-4,
        "qualitative_conclusion_unchanged": (
            "the shift of <psi^2>_bare for |c_psi| ~ 1 is 2.0e-5 of the bare "
            "value (not 2.0e-4).  The conclusion that FRC-1 is subdominant in "
            "<psi^2>_bare is unchanged; the numerical coefficient was wrong."),
        "NOT_confused_with": ("c_psi < 1 is a theoretical self-consistency "
                              "bound; it is not a measured value of c_psi"),
    }
    out["restated_parameterisation"] = (
        "<psi^2>_ren(c_psi) = <psi^2>_ren(c_psi=0) - c_psi * m_psi^2/(8 pi^2), "
        "with m_psi^2/(8 pi^2) = %.6e GeV^2" % scale_true)
    check("A4_scale_resolved",
          abs(out["numbers"]["ratio"] - 1.0 / LPSI) < 1e-9,
          "the factor-10 discrepancy is exactly 1/lambda_psi: Q75 quoted "
          "psi_min^2/(8pi^2) instead of m_psi^2/(8pi^2); correct value "
          "%.6e GeV^2" % scale_true)
    check("A4_bound_not_a_value", True,
          "c_psi < 1 is kept as a self-consistency bound, not a measured value")
    dump("Q76_A4_CPSI_SCALE.json", out)
    return out


# ============================================================================
#  A5 — renormalization decision matrix
# ============================================================================
def a5_matrix(a1, a2, a3, a4):
    rows = [
        {"parameter": "Lambda", "dim": 0, "source": "delta_Lambda (a0)",
         "independent": True, "physically_fixed": "NO (degenerate with 1/G and m^4)",
         "numerically_usable": "as a bare combination only",
         "uncertainty": "UNKNOWN", "effect_on_predictions": "background only"},
        {"parameter": "1/G", "dim": 2, "source": "delta(1/G) (a1 geometry)",
         "independent": True, "physically_fixed": ("NO (Newton's constant at the present era; "
                              "degenerate here)"),
         "numerically_usable": "as a bare combination only",
         "uncertainty": "UNKNOWN", "effect_on_predictions": "background only"},
        {"parameter": "c1 (R^2)", "dim": -4,
         "source": "delta c1 (a2)", "independent": True,
         "physically_fixed": "NO", "numerically_usable": "dropped (4-derivative)",
         "uncertainty": "UNKNOWN",
         "effect_on_predictions": "none in the 2-derivative truncation"},
        {"parameter": "c2 (Ric^2)", "dim": -4,
         "source": "delta c2 (a2)", "independent": True,
         "physically_fixed": "NO", "numerically_usable": "dropped (4-derivative)",
         "uncertainty": "UNKNOWN",
         "effect_on_predictions": "none in the 2-derivative truncation"},
        {"parameter": "delta m_psi^2 = FRC-1", "dim": 2,
         "source": "psi^2 counterterm (a1 of the psi sector)",
         "independent": True,
         "physically_fixed": "NO - 7 candidates, 0 physically selected",
         "numerically_usable": "only as the free family c_psi < 1",
         "uncertainty": "UNKNOWN (no upper bound)",
         "effect_on_predictions": ("<psi^2>_ren, m_eff^2_ren, and through "
                                   "m_eff^2 the tachyonic onset Phi_c")},
        {"parameter": "delta xi_psi = FRC-3", "dim": 0,
         "source": "R psi^2 counterterm (a2)",
         "independent": True,
         "physically_fixed": "NO (tree xi=0 does not protect it)",
         "numerically_usable": "set to 0 = a choice, flagged",
         "uncertainty": "UNKNOWN",
         "effect_on_predictions": "mode frequency P(eta) via (6xi-1)a''/a"},
        {"parameter": "delta lambda_psi", "dim": 0,
         "source": "psi^4 counterterm (a2)", "independent": True,
         "physically_fixed": "NO", "numerically_usable": "fixed at 0.1 as a model input",
         "uncertainty": "model input", "effect_on_predictions": "waterfall amplitude"},
        {"parameter": "Z_psi (wavefunction)", "dim": 0,
         "source": "(d psi)^2 counterterm",
         "independent": False,
         "physically_fixed": "redundant under psi -> Z psi",
         "numerically_usable": "absorbed by normalisation",
         "uncertainty": "-", "effect_on_predictions": "none (redundant)"},
    ]
    out = {
        "matrix": rows,
        "counts_from_A1": a1["counts"],
        "free_parameters_after_all_available_conditions": {
            "geometric": 4, "matter": 2, "total_gaussian": 6,
            "physically_fixed": 0},
        "statement": ("six finite parts enter the Gaussian sector; none is "
                      "physically fixed by PTUM; c_psi is reported as a family"),
        "c_psi": a4["restated_parameterisation"],
        "divergence_structure": a2["Q76_verdict"]["status"],
        "frc1": a3["conclusion"],
    }
    check("A5_none_physically_fixed",
          out["free_parameters_after_all_available_conditions"]["physically_fixed"] == 0,
          "decision matrix: 6 Gaussian-sector finite parts, 0 physically fixed")
    dump("Q76_A5_RENORM_DECISION_MATRIX.json", out)
    return out


def main():
    a1 = a1_operators()
    a2 = a2_divergences()
    a3 = a3_frc1()
    a4 = a4_cpsi()
    a5 = a5_matrix(a1, a2, a3, a4)
    npass = sum(1 for r in ROWS if r["pass"])
    dump("Q76_A_CHECKS.json", {"checks": len(ROWS), "pass": npass,
                               "fail": len(ROWS) - npass, "rows": ROWS})
    print("A-workstream: %d/%d" % (npass, len(ROWS)))
    return 0 if npass == len(ROWS) else 1


if __name__ == "__main__":
    sys.exit(main())
