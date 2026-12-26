#!/usr/bin/env python3
"""v2.6 §2 — the mathematical audit of the subtraction recipe, claim by claim.

Every claim carries one of five labels:

    PROVEN                 an algebraic identity, checked symbolically/structurally and numerically
    DERIVED                follows from the asymptotic theory; not re-proved here
    NUMERICALLY_SUPPORTED  measured, with the measurement quoted
    UNRESOLVED             cannot be settled with the evidence in this chain
    FAILED                 measured to be false

The rule of the phase applies to this file too: an asymptotic argument is never presented as a numerical
proof, and a numerical agreement is never presented as a proof.

Output: ``MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json`` (machine) and its Turkish prose in the main report.
"""
from __future__ import annotations

import json
import math

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
import ptum_v25_lib as V25
import ptum_v26_lib as X

T_PROBE = (2.0, 6.0, 8.0, 12.0, 16.0)


def main() -> int:
    bg = X.background_reference()
    rec = X.modes_on(bg)
    t = rec["t"]

    def at(z):
        return int(np.argmin(np.abs(t - z)))

    claims = {}

    def claim(cid, title, label, statement, evidence, limits, raw_path="raw/recipe_v26.json"):
        claims[cid] = {"title": title, "label": label, "statement": statement, "evidence": evidence,
                       "limitations": limits, "raw_data": raw_path,
                       "solver": "DOP853 on the prescribed background, rtol 1e-10, 961 modes to k = 96",
                       "parameters": {"eps_c": X.EPS_C, "width": X.WIDTH, "order": 4,
                                      "k_min": X.K_MIN, "k_max": X.K_MAX}}

    # ---------------------------------------------------------------- A: order 0 everywhere
    md = X.per_mode(rec, at(16.0), 4, eps_c=1e12)            # window open everywhere
    k, wk, pref = md["k"], md["wk"], md["pref"]
    keep_vacuum = float(pref * np.sum(wk * k ** 2 * md["rho_a0"]))
    with_vacuum = md["rho_ren"] + keep_vacuum
    claim("A_order0_at_all_k", "Sıfırıncı mertebe çıkarımı bütün momentumlarda uygulanır",
          "DERIVED",
          "The order-0 term is the leading adiabatic (vacuum) piece rho_a0 = omega/(2 a^3) per mode. It "
          "carries the quartic and quadratic divergences. Removing it at every k is not a convenience: "
          "leaving it in the low-k region adds a finite vacuum energy that is not a property of the state.",
          {"rho_ren_at_t_end": md["rho_ren"], "vacuum_piece_if_kept": keep_vacuum,
           "rho_with_vacuum_kept": with_vacuum,
           "ratio": (with_vacuum / md["rho_ren"]) if md["rho_ren"] else None},
          "The statement is structural (which divergence each order carries), not a numerical measurement; "
          "the numbers only show how large the mistake would be, not that the recipe is right.")

    # ---------------------------------------------------------------- B: higher orders in the window
    rows = []
    for z in T_PROBE:
        i = at(z)
        inside = X.per_mode(rec, i, 4, eps_c=X.EPS_C, window="eps1")
        everywhere = X.per_mode(rec, i, 4, eps_c=1e12)
        conv = X.per_mode(rec, i, 4, window="convergence", r_c=0.5)
        rows.append({"t": float(t[i]),
                     "rho_eps1_window": inside["rho_ren"],
                     "rho_no_window": everywhere["rho_ren"],
                     "rho_convergence_window": conv["rho_ren"],
                     "fraction_outside_eps1": inside["fraction_outside_window"],
                     "fraction_outside_convergence": conv["fraction_outside_window"],
                     "cond_no_window": everywhere["cond"]["rho"],
                     "cond_eps1": inside["cond"]["rho"],
                     "cond_convergence": conv["cond"]["rho"]})
    worst = max(rows, key=lambda r: abs(r["rho_no_window"] - r["rho_eps1_window"]))
    claim("B_higher_orders_only_in_the_window",
          "Yüksek mertebeli çıkarımlar yalnızca adyabatik pencerede uygulanır", "DERIVED",
          "The adiabatic series is asymptotic: its optimal truncation order is of order 1/eps1. Subtracting "
          "a term beyond the optimal order adds a term that grows, not one that cancels. The window is the "
          "statement that this has been respected per mode.",
          {"probe_rows": rows, "worst_disagreement_at": worst["t"],
           "worst_ratio": (abs(worst["rho_no_window"]) / abs(worst["rho_eps1_window"])
                           if worst["rho_eps1_window"] else None)},
          "The window *criterion* is a modelling choice; the fact that some window is needed is derived, "
          "which criterion is best is measured (claim C and §3).")

    # ---------------------------------------------------------------- C: the two criteria
    rows_c = []
    for z in T_PROBE:
        i = at(z)
        e = X.per_mode(rec, i, 4, eps_c=X.EPS_C, window="eps1")
        c = X.per_mode(rec, i, 4, window="convergence", r_c=0.5)
        rows_c.append({"t": float(t[i]), "rho_eps1": e["rho_ren"], "rho_convergence": c["rho_ren"],
                       "ratio": (c["rho_ren"] / e["rho_ren"]) if e["rho_ren"] else None,
                       "valid_k_eps1": e["valid_k_range"], "valid_k_convergence": c["valid_k_range"]})
    claim("C_window_continuity_and_smoothness",
          "Pencere fonksiyonunun sürekliliği ve türev düzgünlüğü", "DERIVED",
          "w = (1/2)(1 - tanh(ln x / width)) is C-infinity in its argument x for x > 0, so it is smooth in k "
          "wherever eps1 is smooth in k. It is *not* smooth in t at the level the conservation identity "
          "needs: the identity differentiates rho_ren once, hence needs w_dot, and w_dot inherits the "
          "background spline's derivative noise. That is why the residual carries a window term at all.",
          {"probe_rows": rows_c,
           "argument_of_w": "x = eps1 for the v2.5 criterion, x = |W_N - W_{N-2}|/W_N for the v2.6 one",
           "smoothness_in_k": "C-infinity (PROVEN, elementary)",
           "smoothness_in_t": "as smooth as the spline derivatives of a; measured in the conservation audit"},
          "Continuity in k is proven. Differentiability in t is limited by the background representation, "
          "not by the window formula.")

    # ---------------------------------------------------------------- D: limits in the three regions
    i16 = at(16.0)
    md16 = X.per_mode(rec, i16, 4, eps_c=X.EPS_C)
    w = md16["weight"]
    low = k < 0.5
    high = k > 40.0
    claim("D_limits_low_transition_high",
          "Düşük-k, geçiş ve yüksek-k bölgelerindeki limitler", "NUMERICALLY_SUPPORTED",
          "Low k: w -> 0, only the order-0 piece is removed. High k: w -> 1, the full order-N reference is "
          "removed. Transition: w crosses 1/2 at eps1 = eps_c, continuously.",
          {"t": float(t[i16]),
           "w_low_k_max": float(np.max(w[low])) if low.any() else None,
           "w_high_k_min": float(np.min(w[high])) if high.any() else None,
           "transition_k": [float(k[(w > 0.45) & (w < 0.55)].min()), float(k[(w > 0.45) & (w < 0.55)].max())]
           if np.any((w > 0.45) & (w < 0.55)) else None,
           "max_gradient_dlogk": float(np.max(np.abs(np.diff(w) / np.diff(np.log(k))))),
           "valid_k_range": md16["valid_k_range"]},
          "Measured at one time and on one k-grid; the transition width is grid-resolved because the grid "
          "is uniform in k and dense (dk = 0.1).")

    # ---------------------------------------------------------------- E: threshold sensitivity identity
    # d rho_ren / d eps_c must equal the integral of the explicit derivative of the window
    z = 16.0
    i = at(z)
    eps_c0, h = X.EPS_C, 1e-3
    plus = X.per_mode(rec, i, 4, eps_c=eps_c0 * (1 + h))
    minus = X.per_mode(rec, i, 4, eps_c=eps_c0 * (1 - h))
    numeric = (plus["rho_ren"] - minus["rho_ren"]) / (2 * h * eps_c0)
    base = X.per_mode(rec, i, 4, eps_c=eps_c0)
    eps1 = base["eps1"]
    # w = (1/2)(1 - tanh u), u = (ln x - ln eps_c)/width  =>  dw/deps_c = +sech^2(u)/(2 width eps_c)
    dw = (1.0 / (2.0 * X.WIDTH)) * (1.0 / np.cosh((np.log(np.maximum(eps1, 1e-300))
                                                   - math.log(eps_c0)) / X.WIDTH) ** 2) / eps_c0
    analytic = -float(base["pref"] * np.sum(base["wk"] * k ** 2 * dw
                                            * (base["rho_aN"] - base["rho_a0"])))
    claim("E_threshold_sensitivity_is_an_identity", "Pencere eşiği değişince sonlu katkılar nasıl değişir",
          "PROVEN",
          "rho_ren(eps_c) = int k^2 [rho_s - rho_a0 - w(eps_c) Delta_rho], so the derivative with respect "
          "to eps_c is -int k^2 (d w / d eps_c) Delta_rho exactly. The window dependence is therefore a "
          "*boundary term in k*, computable without knowing the state, and it is this identity (not an "
          "estimate) that says how much a threshold change can move the answer.",
          {"t": float(t[i]), "eps_c": eps_c0, "numeric_derivative": numeric,
           "analytic_derivative": analytic,
           "difference": abs(numeric - analytic), "rho_ren": base["rho_ren"],
           "relative_change_per_unit_log_eps_c": (numeric * eps_c0 / base["rho_ren"])
           if base["rho_ren"] else None,
           "integral_of_the_derivative_density": analytic},
          "The identity is exact; the numerical evaluation of both sides carries the usual truncation "
          "error of the k-integral and of the finite difference in eps_c.")

    # ---------------------------------------------------------------- F: double or missing subtraction
    full_v25 = V25.observables(rec, i, 4, k_cuts=(X.K_MAX,), eps_c=None)   # w = 1 everywhere
    open_v26 = X.per_mode(rec, i, 4, eps_c=1e12)
    only0_v26 = X.per_mode(rec, i, 4, eps_c=1e-12)
    v25_sub0 = V25.observables(rec, i, 0, k_cuts=(X.K_MAX,), eps_c=None)
    claim("F_no_double_and_no_missing_subtraction",
          "Aynı terimin iki kez çıkarılması veya eksik çıkarılması", "PROVEN",
          "The recipe subtracts rho_a0 once at every k and then w (rho_aN - rho_a0). At w = 1 the total "
          "subtracted is rho_aN, i.e. the order-N reference exactly once; at w = 0 it is rho_a0 exactly "
          "once. There is no second subtraction of the order-0 piece and no gap at the transition, because "
          "the two pieces are complementary by construction.",
          {"t": float(t[i]),
           "rho_v26_window_open": open_v26["rho_ren"],
           "rho_v25_full_subtraction": full_v25["rho_ren"],
           "difference_open_vs_full": abs(open_v26["rho_ren"] - full_v25["rho_ren"]),
           "rho_v26_window_closed": only0_v26["rho_ren"],
           "rho_v25_order0_only": v25_sub0["rho_ren"],
           "difference_closed_vs_order0": abs(only0_v26["rho_ren"] - v25_sub0["rho_ren"])},
          "The identity is algebraic. The residual differences are the numerical cost of evaluating the "
          "same sum through two implementations.")

    # ---------------------------------------------------------------- G: counterterms and the scheme
    claim("G_counterterms_and_scheme_dependence",
          "Renormalizasyon karşı terimleri ve sonlu şema bağımlılığı", "DERIVED",
          "The divergent parts fix the coefficients of m^4, m^2 R, R^2, R_{mu nu}R^{mu nu} and box R. The "
          "finite parts of the last three are free, and the scale mu enters the logarithms. The window "
          "threshold is a *second*, independent scheme choice: it changes the answer by the boundary term of "
          "claim E, which depends on the k-profile of the adiabatic series and therefore cannot be absorbed "
          "into a local counterterm.",
          {"counterterm_basis": ["m^4", "m^2 R", "R^2", "R_{mu nu} R^{mu nu}", "box R"],
           "finite_parts_fixed_by_this_chain": 0,
           "window_effect_is_local": False,
           "evidence": "claim E: the threshold derivative is a k-space boundary term, not an integral of a "
                       "local curvature polynomial"},
          "The non-locality argument is structural. No numerical test in this package can enumerate all "
          "local counterterms, so the claim is labelled DERIVED, not PROVEN.")

    # ---------------------------------------------------------------- H: what is not settled
    claim("H_what_remains_unresolved", "Çözülmemiş noktalar", "UNRESOLVED",
          "Three things are not settled by this audit and are not presented as if they were: (i) which "
          "window criterion is the correct one — the phase compares two and shows what changes, it does not "
          "derive a unique criterion; (ii) the size of the terms the Hartree closure drops; (iii) whether "
          "any scheme exists in which the renormalised density is a prediction rather than a "
          "scheme-dependent number.",
          {"compared_criteria": ["eps1 (v2.5)", "convergence ratio (v2.6)"],
           "hartree_error_bound": None, "unique_scheme_exists": None},
          "These are limits of the phase, stated so that no later section can quietly promote them.")

    payload = {
        "schema": "ptum.renormalization_stability_audit.recipe/v2.6",
        "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
        "boundaries": X.BOUNDARIES,
        "label_legend": {"PROVEN": "algebraic identity / elementary argument, checked numerically",
                         "DERIVED": "follows from asymptotic theory, not re-proved",
                         "NUMERICALLY_SUPPORTED": "measured, measurement quoted",
                         "UNRESOLVED": "not settled by this chain",
                         "FAILED": "measured to be false"},
        "claims": claims,
        "summary": {k: v["label"] for k, v in claims.items()},
        "counts": {lab: sum(1 for v in claims.values() if v["label"] == lab)
                   for lab in ("PROVEN", "DERIVED", "NUMERICALLY_SUPPORTED", "UNRESOLVED", "FAILED")},
    }
    sha = X.write26("MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json", payload)
    print(json.dumps({"labels": payload["summary"], "counts": payload["counts"],
                      "E_numeric": claims["E_threshold_sensitivity_is_an_identity"]["evidence"],
                      "F": claims["F_no_double_and_no_missing_subtraction"]["evidence"],
                      "sha": sha}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
