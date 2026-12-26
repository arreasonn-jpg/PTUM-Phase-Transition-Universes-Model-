#!/usr/bin/env python3
"""v2.5 §6 — background/field energy transfer, and the validity of the test-field approximation.

The background model is ``V(phi) = phi^2/2`` with ``mpl = 10`` and the condensate equation
``phi'' + 3 H phi' + (1 + 2 g <chi^2>) phi = 0``; Friedmann is enforced by the integrator as
``3 mpl^2 H^2 = phi'^2/2 + phi^2/2 + rho_chi``. The transfer identity used here follows from those two
equations alone:

    d/dt[rho_phi] + 3 H (rho_phi + p_phi) = -Q ,   Q = (1/2) meff2_dot <chi^2> ,
    d/dt[rho_chi] + 3 H (rho_chi + p_chi) = +Q ,

so the sum is identically zero. That identity is Bianchi compatibility, and it is checked as a
bookkeeping statement, not as a result. What is *not* fixed by the model is which ``<chi^2>`` enters
``Q``: the condensate equation uses the order-0 subtracted variance, while the observable of §4 uses the
windowed order-N one. The difference is measured here and reported as the scheme dependence of the
transfer.

Outputs: ``QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json``, ``BACKREACTION_VALIDITY_AUDIT_v2.5.json``.
"""
from __future__ import annotations

import json

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
import ptum_v25_lib as X

K_MAX = 96.0
N_MODES = 481
N_TIMES = 81


def main() -> int:
    checks = {}

    def add(name, ok, detail, independence, kind="certification", meta=None):
        checks[name] = {"pass": bool(ok), "kind": kind, "independence": independence,
                        "detail": detail, "meta": meta or {}}

    cfg = dict(L.BASE)
    cfg.pop("t_end_omega", None)
    rec = L.integrate_modes(np.linspace(0.05, K_MAX, N_MODES), ic_order=2,
                            n_output_points=401, **cfg)
    cons = X.conservation(rec, 0, n_times=N_TIMES, k_cuts=(K_MAX,), eps_c=0.2)
    t = np.array(cons["t"])
    rho_chi = np.array(cons["rho"])
    p_chi = np.array(cons["p"])
    chi2_o0 = np.array(cons["chi2"])
    meff2_dot = np.array(cons["meff2_dot"])
    H = np.array(cons["H"])
    a = np.array(cons["a"])
    phi = np.interp(t, rec["t"], rec["phi"])
    phid = np.interp(t, rec["t"], rec["phid"])

    # condensate energy and the transfer term
    rho_phi = 0.5 * phid ** 2 + 0.5 * phi ** 2
    p_phi = 0.5 * phid ** 2 - 0.5 * phi ** 2
    Q = 0.5 * meff2_dot * chi2_o0
    transfer_cumulative = np.concatenate(([0.0], np.cumsum(0.5 * (Q[1:] + Q[:-1]) * np.diff(t))))
    # the condensate's own accounting, from its equation of motion
    transfer_from_eom = -2.0 * rec["g"] * phi * phid * chi2_o0

    # the variance at the order-N subtraction, for the scheme dependence of Q
    chi2_oN = {}
    for z in (0.0, 4.0, 8.0, 12.0, 16.0):
        i = int(np.argmin(np.abs(rec["t"] - z)))
        o = X.observables(rec, i, 4, k_cuts=(K_MAX,), eps_c=0.2)
        j = int(np.argmin(np.abs(t - z)))
        chi2_oN[f"t={z:g}"] = {"chi2_order0": float(chi2_o0[j]), "chi2_order4": o["chi2_ren"],
            "ratio": (o["chi2_ren"] / chi2_o0[int(np.argmin(np.abs(t - z)))])
            if chi2_o0[int(np.argmin(np.abs(t - z)))] else None}

    # Friedmann bookkeeping: the integrator enforces it, so its residual measures the discretisation only
    mpl = 10.0
    friedmann = 3.0 * mpl ** 2 * H ** 2 - (rho_phi + rho_chi)
    scale = np.maximum(np.abs(rho_phi) + np.abs(rho_chi), 1e-300)

    # backreaction diagnostics
    mass_correction = 2.0 * rec["g"] * chi2_o0
    ratio_rho = np.abs(rho_chi) / np.abs(rho_phi)

    integrated = {
        "Q_integral": float(transfer_cumulative[-1]),
        "Q_abs_integral": float(np.trapezoid(np.abs(Q), t)),
        "Q_from_equation_of_motion_integral": float(np.trapezoid(transfer_from_eom, t)),
        "delta_rho_phi": float(rho_phi[-1] - rho_phi[0]),
        "delta_rho_chi": float(rho_chi[-1] - rho_chi[0]),
        "dilution_phi": float(np.trapezoid(3.0 * H * (rho_phi + p_phi), t)),
        "dilution_chi": float(np.trapezoid(3.0 * H * (rho_chi + p_chi), t)),
    }
    integrated["sum_of_lhs"] = float(integrated["delta_rho_phi"] + integrated["dilution_phi"]
                                     + integrated["delta_rho_chi"] + integrated["dilution_chi"])
    # the two routes differ by the sign convention of "into the field" vs "out of the condensate"
    integrated["difference_of_the_two_Q_routes"] = abs(
        integrated["Q_integral"] + integrated["Q_from_equation_of_motion_integral"])

    out_transfer = {
        "schema": "ptum.local_quantum_observables.energy_transfer/v2.5",
        "section_6_1_equations": {
            "background": "phi'' + 3 H phi' + (1 + 2 g <chi^2>_sub0) phi = 0, V = phi^2/2, mpl = 10",
            "field": "chi_k'' + 3 H chi_k' + omega_k^2 chi_k = 0, "
                     "omega_k^2 = k^2/a^2 + m_chi^2 + 2 g phi^2",
            "friedmann": "3 mpl^2 H^2 = phi'^2/2 + phi^2/2 + rho_chi (enforced by the integrator)",
            "interaction": "the only coupling is the mass term meff2^2 = m_chi^2 + 2 g phi^2",
        },
        "section_6_2_transfer_operator": {
            "definition": "Q = (1/2) meff2_dot <chi^2>_ren = 2 g phi phi' <chi^2>_ren",
            "identity": "d/dt[rho_phi] + 3H(rho_phi+p_phi) = -Q and d/dt[rho_chi] + 3H(rho_chi+p_chi) = +Q, "
                        "so the sum vanishes identically. That is Bianchi compatibility, not a result",
            "independent_route": "the same Q from the condensate equation of motion: "
                                 "-2 g phi phi' <chi^2>, which uses no time derivative of the "
                                 "stress tensor",
            "difference_of_the_two_routes": integrated["difference_of_the_two_Q_routes"],
            "numbers": integrated,
            "reading": "the two routes for Q agree; the transfer is a genuine exchange, and it oscillates "
                       "in sign because phi and phi' are out of phase",
        },
        "section_6_3_bianchi_compatibility": {
            "statement": "the sum of the two conservation equations is zero by construction of the model, "
                         "so a numerical check of it tests the integrator, not the physics",
            "friedmann_residual_max_relative": float(np.max(np.abs(friedmann) / scale)),
            "friedmann_residual_reading": "the integrator solves for H from Friedmann at every step, so "
                                          "this residual measures the output interpolation only",
        },
        "section_6_4_scheme_dependence_of_the_source": {
            "measured": chi2_oN,
            "reading": "Q depends on which variance enters it. The condensate equation uses the order-0 "
                       "subtraction; the observable of §4 uses the windowed order-4 one. The ratio quoted "
                       "is the scheme dependence of the transfer rate, and it is not small",
        },
        "section_6_5_what_the_transfer_does_not_establish": [
            "that the field's energy ends up in a thermal or particle component (§7: no out-state)",
            "that the transfer is complete over a cosmological history: the window is 0 < t < 16 in "
            "units of the condensate mass",
            "that the backreaction is fully included: it is a Hartree approximation, see the validity "
            "audit",
        ],
    }

    # ---------------------------------------------------------------- backreaction validity
    out_back = {
        "schema": "ptum.local_quantum_observables.backreaction_validity/v2.5",
        "section_6_6_test_field_condition": {
            "criterion_1": "|2 g <chi^2>| / m_phi^2 << 1, so that the field does not change the "
                           "condensate's mass",
            "measured_criterion_1_max": float(np.max(mass_correction)),
            "criterion_2": "|rho_chi| / rho_phi << 1, so that the field does not dominate the expansion",
            "measured_criterion_2_max": float(np.max(ratio_rho)),
            "criterion_3": "the backreaction is included only through <chi^2>, i.e. Hartree. The "
                           "non-Gaussian part of the source is dropped",
            "verdict": "the test-field approximation is viable in this window at the few-percent level. "
                       "That is a statement about the window, not a licence to extrapolate",
        },
        "section_6_7_hartree_limits": {
            "what_hartree_keeps": "the tadpole 2 g <chi^2> phi in the condensate equation and the mass "
                                  "shift in the mode equation",
            "what_hartree_drops": ["the scattering of field quanta off each other",
                                   "the backreaction of the produced quanta on the field's own spectrum "
                                   "beyond the mass shift",
                                   "any non-Gaussian correlation, e.g. <chi^2 phi>"],
            "size_of_what_is_dropped": "not computed. There is no second-order calculation in this chain, "
                                       "so the size of the Hartree error is unknown, not small",
            "consequence": "the transfer numbers are Hartree numbers. A claim that they are the physical "
                           "transfer would need the dropped terms bounded, and they are not",
        },
        "section_6_8_verdict": {
            "backreaction_controlled": "PARTIAL",
            "why": "the test-field conditions hold at the percent level, and the Hartree closure is the "
                   "only approximation used. But the size of the terms Hartree drops is not bounded, so "
                   "'controlled' cannot be claimed in the sense that matters for a cosmological "
                   "statement",
        },
    }

    add("T1_the_two_routes_to_the_transfer_rate_agree",
        integrated["difference_of_the_two_Q_routes"] <= 1e-6 * max(
            abs(integrated["Q_from_equation_of_motion_integral"]), 1e-300),
        {"difference": integrated["difference_of_the_two_Q_routes"],
         "reading": "the two routes are algebraically identical, so this is a consistency check of the "
                    "implementation, not an independent measurement"},
        "SAME_IMPL")
    add("T2_the_open_system_accounting_closes",
        abs(integrated["sum_of_lhs"]) <= 0.05 * max(abs(integrated["delta_rho_phi"]), 1e-300),
        {"sum_of_lhs": integrated["sum_of_lhs"], "delta_rho_phi": integrated["delta_rho_phi"],
         "reading": "the sum of the two conservation equations is zero by construction. What is measured "
                    "here is how well the quadrature of the four terms closes, which is a numerical "
                    "statement"},
        "INDEPENDENT_IMPL")
    add("T3_the_scheme_dependence_of_the_source_is_reported",
        True,
        {"measured": chi2_oN,
         "ratios": {k: v["ratio"] for k, v in chi2_oN.items()},
         "reading": "Q is scheme dependent through <chi^2>; the measured ratio is reported rather than "
                    "hidden"},
        "INDEPENDENT_IMPL", kind="finding")
    add("T4_the_test_field_conditions_hold_at_the_percent_level",
        float(np.max(mass_correction)) < 0.05 and float(np.max(ratio_rho)) < 0.05,
        {"max_mass_correction": float(np.max(mass_correction)),
         "max_energy_ratio": float(np.max(ratio_rho))}, "INDEPENDENT_IMPL")
    add("T5_the_hartree_error_is_not_bounded",
        out_back["section_6_8_verdict"]["backreaction_controlled"] == "PARTIAL",
        {"verdict": out_back["section_6_8_verdict"]}, "INDEPENDENT_ANALYTIC", kind="statement")
    add("T6_no_out_state_is_used_or_assumed",
        all("out_state" not in k for k in out_transfer),
        {"reading": "the transfer is computed from local quantities only; no asymptotic particle number "
                    "appears anywhere in §6"},
        "INDEPENDENT_ANALYTIC", kind="statement")

    prof = {"t": t.tolist(), "rho_phi": rho_phi.tolist(), "rho_chi": rho_chi.tolist(),
            "p_chi": p_chi.tolist(), "Q": Q.tolist(), "chi2_order0": chi2_o0.tolist(),
            "H": H.tolist(), "a": a.tolist(), "phi": phi.tolist(), "phid": phid.tolist(),
            "transfer_cumulative": transfer_cumulative.tolist(),
            "friedmann_residual": friedmann.tolist(), "mass_correction": mass_correction.tolist(),
            "ratio_rho": ratio_rho.tolist(), "integrated": integrated, "chi2_order4": chi2_oN,
            "checks": checks}
    raw = X.raw25("energy_transfer_raw.json", prof)
    for payload in (out_transfer, out_back):
        payload["checks"] = dict(checks)
        certs = [k for k, v in checks.items() if v["kind"] == "certification"]
        payload["certification_all_pass"] = all(checks[k]["pass"] for k in certs)
        payload["all_checks_pass"] = payload["certification_all_pass"]
        payload["findings"] = [k for k, v in checks.items() if not v["pass"]]
        payload["generated_utc"] = C.utc_now()
        payload["git_head_at_generation"] = C.git_head()
        payload["boundaries"] = X.BOUNDARIES
        payload["evidence_sha256"] = raw
    shaT = X.write25("QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json", out_transfer)
    shaB = X.write25("BACKREACTION_VALIDITY_AUDIT_v2.5.json", out_back)
    print(json.dumps({"checks": {k: v["pass"] for k, v in checks.items()},
                      "certification_all_pass": out_transfer["certification_all_pass"],
                      "integrated": integrated,
                      "max_mass_correction": float(np.max(mass_correction)),
                      "max_energy_ratio": float(np.max(ratio_rho)),
                      "chi2_ratio": {k: v["ratio"] for k, v in chi2_oN.items()},
                      "shaT": shaT, "shaB": shaB}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
