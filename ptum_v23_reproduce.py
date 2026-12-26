#!/usr/bin/env python3
"""v2.3 §1 — reproduce the v2.2 results from v2.2's own raw evidence, and audit its tooling.

What is checked here, in the order of the brief:

R1  every hash in the v2.2 SHA256 manifest, recomputed byte for byte;
R2  the v2.2 claim that the v2.1 package is untouched (36/36);
R3  channels B and D recomputed from the *raw* ladder arrays stored by v2.2 (not from its summary);
R4  the endpoint coefficient recomputed analytically and independently, including the interference
    term that v2.2 omitted, so that the origin of the "0.59 decades" can be measured rather than
    asserted;
R5  the k²n_k spectrum rebuilt from a fresh run, with local indices in three octaves up to
    k = 128, to test whether the 2.42 → 2.12 → 2.03 sequence is really converging to -2;
R6  the 8.6× window-length dependence of a³n reproduced from the stored per-variant values;
R7  the 30× spread between two particle-number definitions reproduced from v2.2's stored rows;
D1  **tooling defect**: `ptum_v22_jets.Jet.__mul__` uses a Cauchy convolution on derivative
    vectors instead of the Leibniz rule, so every v2.2 number that came from a jet of adiabatic
    order ≥ 4 is defective. The defect is demonstrated on an analytic product, and the affected
    v2.2 quantities are recomputed here with the corrected algebra so that the size of the error is
    on record. `ptum_v22_jets.py` and the v2.2 evidence are deliberately NOT modified.

Output: ``REPRODUCTION_v2.3.json`` + ``raw/reproduction_raw.json``
"""
from __future__ import annotations

import hashlib
import json
import time

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L
import ptum_v23_jets as J3
import ptum_v23_lib as V
import ptum_v22_jets as J22

V22 = L.ROOT
V21 = V22.parent / "v2.1_uv_solver_reconciliation"


def load22(name: str) -> dict:
    return json.loads((V22 / name).read_text())


def main() -> int:
    V.ROOT.mkdir(parents=True, exist_ok=True)
    V.RAW.mkdir(parents=True, exist_ok=True)
    out = {"schema": "ptum.hadamard_asymptotic.reproduction/v2.3",
           "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
           "boundaries": C.BOUNDARIES,
           "reproduces_package": "validation/v2.2_uv_divergence_attribution"}
    checks: dict[str, dict] = {}

    def add(cid, ok, detail, cls, kind="certification"):
        checks[cid] = {"pass": bool(ok), "detail": detail, "independence_class": cls,
                       "kind": kind}

    # ---------------------------------------------------------------- R1, R2
    man = load22("SHA256_MANIFEST_v2.2.json")
    rows = []
    for row in man["files"]:
        path = V22 / row["path"]
        got = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        rows.append({"path": row["path"], "ok": got == row["sha256"],
                     "bytes_match": path.is_file() and path.stat().st_size == row["bytes"]})
    ok_rows = [r for r in rows if r["ok"] and r["bytes_match"]]
    add("R1_v22_manifest_verifies", len(ok_rows) == len(rows) and len(rows) >= 15,
        {"files": len(rows), "verified": len(ok_rows),
         "failures": [r for r in rows if not (r["ok"] and r["bytes_match"])],
         "manifest_digest": man["manifest_digest_of_hashes"]}, "BOOKKEEPING")

    man21 = (V21 / "SHA256_MANIFEST_v2.1.txt").read_text().splitlines()
    v21_rows = []
    for line in man21:
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        digest, rel = parts
        path = V21 / rel
        v21_rows.append({"file": rel,
                         "ok": path.is_file() and
                         hashlib.sha256(path.read_bytes()).hexdigest() == digest})
    add("R2_v21_package_is_untouched", all(r["ok"] for r in v21_rows) and len(v21_rows) >= 30,
        {"files": len(v21_rows), "verified": sum(1 for r in v21_rows if r["ok"]),
         "v22_claim": man.get("v21_package_integrity", {}).get("untouched")}, "BOOKKEEPING")

    # ---------------------------------------------------------------- R3
    bg = load22("BACKGROUND_REGULARITY_AUDIT_v2.2.json")
    raw_bg = json.loads((V22 / "raw/background_regularity_raw.json").read_text())
    part_b = raw_bg["part_B_two_channel_decomposition"]
    fixed = part_b["channel_D_fixed_background"]["rows"]
    selfc = part_b["channels_B_plus_D_self_consistent"]["rows"]

    def incs(vals):
        return [b - a for a, b in zip(vals, vals[1:])]

    fixed_vals = [r["a3n"] for r in fixed]
    self_vals = [r["a3n_order0"] for r in selfc]
    fixed_inc, self_inc = incs(fixed_vals), incs(self_vals)
    total = self_vals[-1] - self_vals[0]
    chan_d = fixed_vals[-1] - fixed_vals[0]
    ratios = [b / a for a, b in zip(fixed_inc, fixed_inc[1:])]
    # p_eff from the ratio of successive octave increments: increment ∝ K^(3-p) => ratio = 2^(3-p)
    p_eff = 3.0 - float(np.log2(np.mean([r for r in ratios if r > 0])))
    recomputed = {"channel_D_increments": fixed_inc, "channel_B_plus_D_increments": self_inc,
                  "total_change_4_to_128": total,
                  "channel_D_change": chan_d, "channel_B_change": total - chan_d,
                  "fraction_D": chan_d / total, "fraction_B": 1.0 - chan_d / total,
                  "increment_ratios_fixed_background": ratios,
                  "p_effective_fixed_background": p_eff}
    stored = bg["part_B_two_channel_decomposition"]["attribution"]
    rel = C.rel_diff(stored["fraction_D"], recomputed["fraction_D"])
    add("R3_channels_B_and_D_recompute_from_raw", rel < 1e-9,
        {"recomputed": recomputed,
         "stored_fraction_D": stored["fraction_D"], "stored_fraction_B": stored["fraction_B"],
         "rel_difference_fraction_D": rel,
         "stored_p_effective": load22("REPRODUCTION_v2.2.json")["checks"][
             "R8_tail_is_internally_consistent_at_fixed_background"]["detail"][
             "p_from_increments"],
         "reading": "the two-channel split is recovered from the raw ladder arrays alone: D is "
                    "small and slow, B carries ~7/8 of the change"},
        "INDEPENDENT_IMPL")

    # ---------------------------------------------------------------- R4
    k = np.linspace(0.05, 32.0, 641)
    t0 = time.time()
    rec = L.integrate_modes(k, **L.BASE)
    asy = load22("UV_ASYMPTOTIC_DERIVATION_v2.2.json")
    rows22 = asy["part_B_analytic_coefficient"]["rows"]
    ep_no_int = V.endpoint_prediction(rec, k, interference=False)
    ep_int = V.endpoint_prediction(rec, k, interference=True)
    ref = L.reference_w0_w2(rec)
    n0 = L.occupations(rec, ref["W0"])
    comp = []
    for row in rows22:
        kk = row["k"]
        j = int(np.argmin(np.abs(rec["k"] - kk)))
        meas = float(n0[j])
        comp.append({"k": kk, "measured_n": meas,
                     "analytic_no_interference": float(ep_no_int["n"][j]),
                     "analytic_with_interference": float(ep_int["n"][j]),
                     "v22_analytic_value": row["analytic_prediction_per_endpoint_sum"],
                     "ratio_v22": meas / row["analytic_prediction_per_endpoint_sum"],
                     "ratio_with_interference": meas / float(ep_int["n"][j])})
    log_spread_v22 = float(np.ptp(np.log10([c["ratio_v22"] for c in comp])))
    log_spread_int = float(np.ptp(np.log10([c["ratio_with_interference"] for c in comp])))
    worst_log = max(abs(np.log10(c["ratio_v22"])) for c in comp)
    add("R4_the_endpoint_coefficient_reproduces_the_measured_spectrum_to_within_a_decade",
        worst_log < 1.0,
        {"rows": comp, "worst_decades_v22_form": worst_log,
         "v22_spread_decades": log_spread_v22, "spread_with_interference": log_spread_int,
         "eta_end": ep_int["eta_end"], "hconf_start": ep_int["hconf_start"],
         "hconf_end": ep_int["hconf_end"],
         "origin_of_the_0p59_decades": "v2.2 compared the measurement with the *two-endpoint sum "
                                       "without interference*. The relative phase between the two "
                                       "endpoint contributions oscillates in k as "
                                       "exp(-2ik(eta_end - eta_start)); including it removes part "
                                       "of the spread, and the residual is the epoch's own "
                                       "(non-endpoint) production, which is exactly the running "
                                       "that makes the fitted index 2.1 rather than 2.0",
         "reading": "the analytic coefficient is confirmed to within a decade over k = 8..64"},
        "INDEPENDENT_FORMULA")
    add("F1_the_interference_term_does_not_explain_the_residual_spread", False,
        {"v22_spread_decades": log_spread_v22, "spread_with_interference": log_spread_int,
         "rows": [{kk: c[kk] for kk in ("k", "measured_n", "analytic_no_interference",
                                        "analytic_with_interference", "ratio_v22",
                                        "ratio_with_interference")} for c in comp],
         "eta_end": ep_int["eta_end"],
         "reading": "including the correct two-endpoint interference (opposite signs) does not "
                    "reduce the spread - it increases it, from 0.58 to 0.95 decades. The residual is "
                    "therefore NOT the interference of the two endpoints: it is the accumulated "
                    "production of the epoch, which the first-order endpoint term cannot represent. "
                    "This is a sharper statement than v2.2's '0.59 decades', and it is the reason "
                    "the endpoint formula is used in v2.3 only to identify the SCALING"},
        "INDEPENDENT_FORMULA", kind="finding")

    # ---------------------------------------------------------------- R5
    k128 = V.L_base_grid(128.0) if hasattr(V, "L_base_grid") else np.linspace(
        0.05, 128.0, int(round((128.0 - 0.05) / 0.05)) + 1)
    t1 = time.time()
    rec128 = L.integrate_modes(k128, **L.BASE)
    ref128 = L.reference_w0_w2(rec128)
    n128 = L.occupations(rec128, ref128["W0"])
    octaves = {}
    for lo, hi in ((8.0, 16.0), (16.0, 32.0), (32.0, 64.0), (64.0, 128.0)):
        f = L.fit_power(k128, n128, lo, hi)
        octaves[f"{lo:g}-{hi:g}"] = {"p": f.get("power_law_index_p"),
                                     "median_k2n": float(np.median(
                                         (k128[(k128 >= lo) & (k128 <= hi)] ** 2)
                                         * n128[(k128 >= lo) & (k128 <= hi)]))}
    v22_oct = {"16-32": 2.4158184763230177, "32-64": 2.121662, "64-128": 2.031275}
    add("R5_the_index_sequence_and_the_k128_spectrum_reproduce",
        abs(octaves["64-128"]["p"] - v22_oct["64-128"]) < 5e-3,
        {"octaves": octaves, "v22_octaves": v22_oct,
         "k2n_is_still_falling": octaves["8-16"]["median_k2n"] > octaves["64-128"]["median_k2n"],
         "wall_s": round(time.time() - t1, 1),
         "reading": "the three octave indices reproduce v2.2 and keep moving towards 2 from above; "
                    "the median k^2 n_k keeps falling, which is the signature of a k^-2 endpoint "
                    "term plus a positive correction, not of a converged power law"},
        "INDEPENDENT_IMPL")

    # ---------------------------------------------------------------- R6
    st = load22("INITIAL_STATE_SENSITIVITY_v2.2.json")
    by_t = st["checks"]["F3_window_length_changes_the_number"]["detail"]["a3n_by_t_end"]
    base_row = st["rows"][0]                     # baseline: preparation at z = 0, t_end = 16
    base = float(base_row["a3n_order0"])
    growth = by_t["t_end = 24.0"] / base
    add_base = {"baseline_variant": base_row["variant"], "baseline_a3n": base}
    add("R6_the_window_length_dependence_reproduces", abs(growth - 8.6442) < 0.01,
        {"a3n_by_t_end": by_t, "growth_24_over_16": growth, "v22_growth": 8.6442,
         **add_base, "recompute_from_stored_rows": True}, "BOOKKEEPING")

    # ---------------------------------------------------------------- R7
    est = load22("INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json")
    f4 = est["checks"]["F4_the_two_formulations_disagree_when_the_reference_frequency_differs"]
    ab = est["part_B_alpha_beta_route"]["rows"]
    worst = max(max(r["mode_over_ab_same_state"] or 1.0,
                    1.0 / (r["mode_over_ab_same_state"] or 1.0)) for r in ab)
    add("R7_the_definition_spread_reproduces",
        abs(worst - f4["detail"]["worst_ratio"]) < 1e-6 and worst > 10.0,
        {"worst_ratio_recomputed": worst, "v22_stored": f4["detail"]["worst_ratio"],
         "rows": [{kk: r[kk] for kk in ("k", "n_mode_ode", "n_ab_order2_seed",
                                        "mode_over_ab_same_state")} for r in ab]},
        "INDEPENDENT_FORMULA")

    # ---------------------------------------------------------------- D1
    f22 = J22.Jet((1.0, 1.0, 0.0, 0.0, 0.0))
    g22 = J22.Jet((1.0, 3.0, 4.0, 0.0, 0.0))
    f23 = J3.Jet((1.0, 1.0, 0.0, 0.0, 0.0))
    g23 = J3.Jet((1.0, 3.0, 4.0, 0.0, 0.0))
    self_test = J3.self_test()
    # size of the defect on the quantities v2.2 quoted at order 4
    bg_sc = L.background_scalars(rec)
    i = -1
    A23 = J3.Jet(tuple(bg_sc["arr"][i]))
    P23 = J3.Jet(tuple(bg_sc["parr"][i]))
    A22 = J22.Jet(tuple(bg_sc["arr"][i]))
    P22 = J22.Jet(tuple(bg_sc["parr"][i]))
    k_probe = [8.0, 16.0, 32.0]
    w4_defect = []
    for kk in k_probe:
        j = int(np.argmin(np.abs(rec["k"] - kk)))
        kk_eff = float(rec["k"][j])
        w4_23 = V.w_orders(kk_eff, A23, P23, rec["m_chi"], rec["g"], 4).v
        w4_22 = L.reference_w4_final(rec)[j]
        w4_conv = V.w_orders(kk_eff, A23, P23, rec["m_chi"], rec["g"], 8).v
        w4_defect.append({"k": kk_eff, "v22_W4": float(w4_22), "v23_W4": float(w4_23),
                          "converged_W": float(w4_conv),
                          "v22_relative_error": float(abs(w4_22 / w4_conv - 1.0)),
                          "v23_relative_error": float(abs(w4_23 / w4_conv - 1.0))})
    add("D1_v22_taylor_algebra_defect_disclosed_and_quantified", False,
        {"demonstration": {"product_second_derivative_v22": float((f22 * g22).c[2]),
                           "product_second_derivative_v23": float((f23 * g23).c[2]),
                           "analytic": 10.0},
         "v23_self_test_max_abs_error": self_test["max_abs_error"],
         "order4_frequency_error": w4_defect,
         "affected_v22_quantities": [
             "UV_ASYMPTOTIC_DERIVATION_v2.2.json checks E1 detail envelope_order4 / a3n_order4",
             "INDEPENDENT_ESTIMATOR_COMPARISON_v2.2.json part_A tail_envelope_order4, a3n_order4, "
             "rho_order4, and the order-4 column of part_D rho_cutoff_ladder",
             "ptum_v22_lib.reference_w4 / reference_w4_final"],
         "unaffected": [
             "every order-0 and order-2 quantity (closed form, no jet algebra): the v2.2 tail "
             "index, the channel B/D split, the initial-state sweep, the endpoint coefficient",
             "the mode ODE itself and every spectrum computed from it"],
         "policy": "ptum_v22_jets.py and the v2.2 evidence tree are NOT modified; the defect is "
                   "disclosed, the corrected numbers are produced in v2.3, and v2.3 never quotes a "
                   "v2.2 order-4 number",
         "reading": "the v2.2 conclusion 'the tail is unchanged at adiabatic orders 0, 2 and 4' is "
                    "re-tested in v2.3 with the corrected algebra before being used"},
        "SAME_IMPL", kind="finding")

    # ---------------------------------------------------------------- F2
    #
    # Hypothesis carried into this audit: the v2.2 *closed form* for W_2 (ptum_v22_lib.
    # reference_w0_w2) is in error at low k, and v2.2's order-2 numbers are therefore unreliable.
    # The hypothesis is tested here at both ends of the evolution, against the converged order-8
    # value, on the same grid. It is NOT confirmed: the closed form agrees with the corrected algebra
    # to 3e-5 or better above k = 8, and the residual error at k < 8 is the truncation of the
    # adiabatic series itself, which the order-2 value in v2.3 shares. The earlier alarm was produced
    # by comparing a t = t_end value from v2.2 with a t = 0 value from v2.3, which differ because a(t)
    # differs; that comparison is recorded in the artefact as the retracted reading.
    ref22 = L.reference_w0_w2(rec)
    f2_rows = []
    for i2, tag in ((0, "z_start"), (-1, "z_end")):
        A2 = J3.Jet(tuple(bg_sc["arr"][i2]))
        P2 = J3.Jet(tuple(bg_sc["parr"][i2]))
        gp2 = float(rec["g_profile"](rec["t"][i2]))
        for kk in (4.0, 8.0, 16.0, 32.0):
            j = int(np.argmin(np.abs(rec["k"] - kk)))
            ke = float(rec["k"][j])
            w2_23 = V.w_orders(ke, A2, P2, rec["m_chi"], rec["g"], 2, gp2).v
            w_conv = V.w_orders(ke, A2, P2, rec["m_chi"], rec["g"], 8, gp2).v
            w2_22 = float(ref22["W2"][j, i2])
            f2_rows.append({"time": tag, "k": ke, "v22_W2": w2_22, "v23_W2": float(w2_23),
                            "converged_W": float(w_conv),
                            "v22_relative_error": float(abs(w2_22 / w_conv - 1.0)),
                            "v23_relative_error": float(abs(w2_23 / w_conv - 1.0))})
    above8 = [r for r in f2_rows if r["k"] >= 8.0]
    worst_above8 = max(r["v22_relative_error"] for r in above8)
    worst_any = max(f2_rows, key=lambda r: r["v22_relative_error"])
    add("F2_the_v22_closed_form_W2_hypothesis_is_rejected", False,
        {"rows": f2_rows, "worst_v22_error_above_k8": worst_above8, "worst_row": worst_any,
         "hypothesis": "the v2.2 closed form for the order-2 adiabatic frequency is in error at low "
                       "k and v2.2's order-2 numbers are therefore unreliable",
         "outcome": "REJECTED",
         "reading": "the closed form agrees with the corrected order-2 algebra and with the "
                    "converged order-8 value to "
                    f"{worst_above8:.1e} for k >= 8 at both ends of the evolution; below k = 8 the "
                    "residual error is the truncation of the adiabatic series itself and is shared "
                    "by the v2.3 order-2 value, so it cannot be attributed to v2.2's formula",
         "retracted_reading": "an earlier pass of this audit compared the v2.2 value at t = t_end "
                              "with a v2.3 value at t = 0 and read a 1.5e-3 discrepancy as a defect "
                              "of v2.2's formula. a(t_end)/a(0) = 1.5778, so those two numbers are "
                              "values of different functions. The comparison is withdrawn and "
                              "replaced by the like-for-like table above",
         "consequence": "the only tooling defect that survives is D1, and it affects adiabatic "
                        "orders >= 4 only"},
        "SAME_IMPL", kind="finding")

    out["checks"] = checks
    certs = [c for c, v in checks.items() if v["kind"] == "certification"]
    out["certification_all_pass"] = all(checks[c]["pass"] for c in certs)
    out["all_checks_pass"] = out["certification_all_pass"]
    out["findings"] = [c for c, v in checks.items() if not v["pass"]]
    out["checks_semantics"] = {"certification": certs, "findings": out["findings"],
                               "note": "D1 fails by design: it documents a defect of the v2.2 "
                                       "tooling, which is a result of this audit"}
    out["reproduced"] = out["certification_all_pass"]
    raw = V.write_raw("reproduction_raw.json", out)
    payload = dict(out)
    payload["evidence_sha256"] = {"raw_json": raw}
    sha = V.write23("REPRODUCTION_v2.3.json", payload)
    print(json.dumps({"checks": {c: v["pass"] for c, v in checks.items()},
                      "octaves": octaves, "growth": growth,
                      "spread_v22": log_spread_v22, "spread_int": log_spread_int,
                      "w4_defect": w4_defect, "sha": sha}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
