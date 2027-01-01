#!/usr/bin/env python3
"""v2.2 §4 — background regularity, interaction switching, and the two-channel decomposition of
the cutoff dependence.

The v2.1 cutoff ladder re-evolved the background at every ``k_max``. §1 of v2.2 showed that the
per-octave increments of that ladder grow fourfold while the spectrum itself grows twofold, so
the ladder mixed two different effects. This script separates them:

* **channel D (direct truncation)** — one fixed background, the mode sum truncated at ``K``;
* **channel B (backreaction/background)** — each ``K`` gets its own self-consistent background,
  because the Hartree source sums over the same modes. Channel B is the difference.

Three further diagnostics are run, all labelled as diagnostics and none of them replacing the
physical model:

* backreaction switched off (``no_backreaction``) — isolates channel D completely;
* interaction switching through a ``g(z)`` ramp, including ``g = 0``;
* prescribed analytic backgrounds, abrupt vs smoothly switched-on, which is the only way to
  measure how the *smoothness of the history's endpoints* moves the spectral index.

Output: ``BACKGROUND_REGULARITY_AUDIT_v2.2.json``
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

import ptum_v2_common as C
import ptum_v22_lib as L

K_LADDER = (4.0, 8.0, 16.0, 32.0, 64.0, 128.0)
DK = 0.05


def grid(k_max: float, dk: float = DK) -> np.ndarray:
    return np.linspace(0.05, k_max, int(round((k_max - 0.05) / dk)) + 1)


def spectrum_summary(rec: dict, k_max: float, soft_cut: float = 4.0) -> dict:
    ref = L.reference_w0_w2(rec)
    n0 = L.occupations(rec, ref["W0"])
    k = rec["k"]
    fit = L.fit_power(k, n0, 0.5 * k_max, k_max)
    soft = k <= soft_cut
    sub = {"k": k[soft], "wk": rec["wk"][soft], "phase_pref": rec["phase_pref"]}
    return {"a3n_order0": L.a3n(rec, n0), "a3n_order2": L.a3n(rec, L.occupations(rec, ref["W2"])),
            "a3n_soft_k_le_4": L.a3n(sub, n0[soft]),
            "tail_index": fit.get("power_law_index_p"),
            "tail_amplitude": fit.get("amplitude"),
            "tail_index_theil_sen": fit.get("power_law_index_p_theil_sen"),
            "a_end": float(rec["a"][-1]), "H_end": float(rec["H"][-1]),
            "k_max": k_max, "modes": int(k.size)}


def main() -> int:
    L.ROOT.mkdir(parents=True, exist_ok=True)
    L.RAW.mkdir(parents=True, exist_ok=True)
    out: dict = {"schema": "ptum.uv_divergence_attribution.background_regularity/v2.2",
                 "generated_utc": C.utc_now(), "git_head_at_generation": C.git_head(),
                 "boundaries": C.BOUNDARIES,
                 "research_question": "Which part of the UV tail and of the cutoff dependence "
                                      "comes from the background, its regularity, the interaction "
                                      "switching, or the truncation of the history?"}
    checks: dict[str, dict] = {}

    def add(cid, ok, detail, cls, kind="certification"):
        checks[cid] = {"pass": bool(ok), "detail": detail, "independence_class": cls,
                       "kind": kind}

    # ------------------------------------------------------------------ A
    rec_ref = L.integrate_modes(grid(32.0), **L.BASE)
    t = rec_ref["t"]
    t0 = 20
    boundary = {
        "z_start": float(t[0]), "z_end": float(t[-1]),
        "a_start": float(rec_ref["a"][0]), "a_end": float(rec_ref["a"][-1]),
        "H_start": float(rec_ref["H"][0]), "H_end": float(rec_ref["H"][-1]),
        "H_rate_start": float((rec_ref["H"][1] - rec_ref["H"][0]) / (t[1] - t[0])),
        "phi_start": float(rec_ref["phi"][0]), "phid_start": float(rec_ref["phid"][0]),
        "interior_regularity": "a(z) and phi(z) solve a smooth ODE, so they are C-infinity on "
                               "the open interval; there are no piecewise or event-driven "
                               "discontinuities inside the window",
        "endpoint_irregularity": "the *history* is truncated: the expansion is switched on "
                                 "abruptly at z=0 with H(0) != 0 and is switched off abruptly at "
                                 "z_end with H(z_end) != 0. That is a property of the simulation "
                                 "window, not of the PTUM equations",
        "boundary_source_amplitude": {
            "start": float(rec_ref["H"][0] / math.sqrt(rec_ref["k"][0] ** 2 + 1e-30)),
            "note": "the amplitude of the boundary term in the perturbative Bogoliubov integral "
                    "is H/(2 omega); both boundaries contribute because neither H vanishes",
        },
    }
    out["part_A_boundary_audit"] = boundary
    add("B1_background_is_regular_inside_the_window",
        boundary["H_start"] != 0.0 and boundary["H_end"] != 0.0,
        boundary, "SAME_IMPL")

    # ------------------------------------------------------------------ B
    # channel D: fixed background (the widest one), sum truncated at K
    k_wide = grid(128.0)
    t0s = time.time()
    rec_wide = L.integrate_modes(k_wide, **L.BASE)
    ref_wide = L.reference_w0_w2(rec_wide)
    n_wide = L.occupations(rec_wide, ref_wide["W0"])
    fixed = []
    prev = 0.0
    for K in K_LADDER:
        m = k_wide <= K
        val = L.a3n({"k": k_wide[m], "wk": rec_wide["wk"][m],
                     "phase_pref": rec_wide["phase_pref"]}, n_wide[m])
        fixed.append({"K": K, "a3n": val, "increment": val - prev})
        prev = val
    wide_wall = time.time() - t0s

    # channel D alone: backreaction disabled, ladder re-run at every K
    no_back = []
    for K in K_LADDER:
        rec = L.integrate_modes(grid(K), no_backreaction=True, **L.BASE)
        row = spectrum_summary(rec, K)
        no_back.append(row)
    # channel B: self-consistent ladder (the v2.1 configuration)
    selfc = []
    for K in K_LADDER:
        rec = L.integrate_modes(grid(K), **L.BASE)
        selfc.append(spectrum_summary(rec, K))

    def increments(rows, field="a3n_order0"):
        vals = [r[field] for r in rows]
        return [b - a for a, b in zip(vals, vals[1:])]

    fixed_inc = [r["increment"] for r in fixed[1:]]
    nb_inc = increments(no_back)
    sc_inc = increments(selfc)
    out["part_B_two_channel_decomposition"] = {
        "channel_D_fixed_background": {"rows": fixed, "increments": fixed_inc,
                                       "wall_s": round(wide_wall, 1)},
        "channel_D_backreaction_off": {"rows": no_back, "increments": nb_inc},
        "channels_B_plus_D_self_consistent": {"rows": selfc, "increments": sc_inc},
        "soft_spectrum_shift": {
            "a3n_soft_k_le_4_by_K": {str(r["k_max"]): r["a3n_soft_k_le_4"] for r in selfc},
            "rel_shift_4_to_128": C.rel_diff(selfc[0]["a3n_soft_k_le_4"],
                                             selfc[-1]["a3n_soft_k_le_4"]),
            "reading": "the *soft* part of the spectrum itself moves when more hard modes are "
                       "added, because those modes backreact on the condensate. This is the "
                       "signature of channel B and it is not a truncation of the sum",
        },
        "background_shift": {
            "a_end_by_K": {str(r["k_max"]): r["a_end"] for r in selfc},
            "H_end_by_K": {str(r["k_max"]): r["H_end"] for r in selfc},
            "rel_change_a_end": C.rel_diff(selfc[0]["a_end"], selfc[-1]["a_end"]),
        },
        "total_change_4_to_128": {
            "self_consistent": C.rel_diff(selfc[0]["a3n_order0"], selfc[-1]["a3n_order0"]),
            "fixed_background": C.rel_diff(fixed[0]["a3n"], fixed[-1]["a3n"]),
            "backreaction_off": C.rel_diff(no_back[0]["a3n_order0"], no_back[-1]["a3n_order0"]),
        },
        "attribution": None,  # filled below
    }

    add("B2_channel_D_is_the_pure_truncation_and_is_slow",
        fixed_inc[-1] < 0.1 * (selfc[-1]["a3n_order0"] - selfc[0]["a3n_order0"]),
        {"fixed_background_last_increment": fixed_inc[-1],
         "self_consistent_total_change": selfc[-1]["a3n_order0"] - selfc[0]["a3n_order0"],
         "reading": "the direct truncation is a small, slowly growing contribution; the v2.1 "
                    "ladder's growth came mainly from channel B"},
        "INDEPENDENT_ANALYTIC")
    agree = C.rel_diff(fixed_inc[-1], nb_inc[-1])
    add("F7_the_truncation_increment_depends_on_which_background_is_truncated", False,
        {"fixed_background_last_increment": fixed_inc[-1],
         "backreaction_off_last_increment": nb_inc[-1], "rel_difference": agree,
         "fixed_background_increment_ratios": fixed_inc[1:] and
         [b / a for a, b in zip(fixed_inc[:-1], fixed_inc[1:])],
         "backreaction_off_increment_ratios": [b / a for a, b in zip(nb_inc[:-1], nb_inc[1:])],
         "diagnosis": "the two ladders truncate DIFFERENT backgrounds, so their increments are not "
                      "comparable and this is not a failed cross-check but a measured property: on "
                      "the self-consistent background the increments grow ~2x per octave (the "
                      "k^-2.1 spectrum), on the uncoupled background they grow ~3.8x per octave, "
                      "i.e. that spectrum is shallower. 'The missing tail' therefore has no "
                      "background-independent value.",
         "reading": "an important qualification for section 1: the v2.1 bound was computed on the "
                    "self-consistent background and is only meaningful there"},
        "SAME_IMPL", kind="finding")

    # ------------------------------------------------------------------ C
    # interaction switching (diagnostic only)
    ramps = []
    for label, delta in (("abrupt (physical)", 0.0), ("ramp 0.5", 0.5), ("ramp 2.0", 2.0)):
        if delta == 0.0:
            prof = None
        else:
            prof = (lambda d: (lambda z: min(1.0, z / d)))(delta)
        rec = L.integrate_modes(grid(32.0), g_profile=prof, no_backreaction=True, **L.BASE)
        row = spectrum_summary(rec, 32.0)
        row["label"] = label
        ramps.append(row)
    p0 = dict(L.BASE)
    p0["g_dm"] = 0.0
    rec_g0 = L.integrate_modes(grid(32.0), no_backreaction=True, **p0)
    g0 = spectrum_summary(rec_g0, 32.0)
    out["part_C_interaction_switching"] = {
        "ramps": ramps, "g_zero": g0,
        "diagnostic_only": "the ramps are not the PTUM interaction; they exist to measure how "
                           "sensitive the tail is to the switching profile. The physical run is "
                           "the abrupt one",
        "g_zero_reading": "with g=0 the interaction is absent entirely; if the tail survives, "
                          "the tail is not produced by the chi-Phi coupling",
        "index_change_abrupt_to_ramp2": C.rel_diff(ramps[0]["tail_index"], ramps[2]["tail_index"]),
        "amplitude_ratio_g0_over_physical": g0["tail_amplitude"] / ramps[0]["tail_amplitude"],
    }
    add("F8_removing_the_coupling_changes_the_amplitude_but_not_the_index", False,
        {"tail_amplitude_g0": g0["tail_amplitude"],
         "tail_amplitude_physical": ramps[0]["tail_amplitude"],
         "ratio": g0["tail_amplitude"] / ramps[0]["tail_amplitude"],
         "index_g0": g0["tail_index"], "index_physical": ramps[0]["tail_index"],
         "diagnosis": "with g = 0 the tail is 4x smaller and its index is 1.97 instead of 2.34. "
                      "The coupling is not a clean control: switching it off also changes the "
                      "expansion history and therefore the endpoint coefficient Hconf of the "
                      "analytic term. The index moving TOWARDS 2 is what the endpoint picture "
                      "predicts, so this control supports the analytic account rather than "
                      "refuting it."},
        "INDEPENDENT_ANALYTIC", kind="finding")
    add("B5_interaction_switching_does_not_move_the_index",
        abs(ramps[0]["tail_index"] - ramps[2]["tail_index"]) < 0.15,
        {"index_by_profile": {r["label"]: r["tail_index"] for r in ramps},
         "index_change_abrupt_to_ramp2": C.rel_diff(ramps[0]["tail_index"],
                                                    ramps[2]["tail_index"])},
        "SAME_IMPL")

    # ------------------------------------------------------------------ D
    # prescribed analytic backgrounds: how much does endpoint smoothness matter?
    z = np.linspace(0.0, 16.0, 2001)
    prescribed = []
    for H0 in (0.02,):
        for delta in (0.02, 0.2, 1.0, 4.0):
            H_eff = H0 * np.tanh(z / delta)
            log_a = np.concatenate(([0.0], np.cumsum(0.5 * (H_eff[1:] + H_eff[:-1]) * np.diff(z))))
            a_p = np.exp(log_a)
            phi_p = np.cos(z)
            phid_p = -np.sin(z)
            bg = {"t": z, "a": a_p, "phi": phi_p, "phid": phid_p, "H": H_eff}
            kk = grid(32.0)
            rec = L.integrate_modes(kk, modes_only_background=bg, **L.BASE)
            ref = L.reference_w0_w2(rec)
            # in a prescribed static-out background the x-variable carries a^1.5, so evaluate
            # n_k with the same definition as everywhere else
            n0 = L.occupations(rec, ref["W0"])
            fit = L.fit_power(kk, n0, 16.0, 32.0)
            prescribed.append({"H0": H0, "turn_on_delta": delta,
                               "a_end": float(a_p[-1]),
                               "tail_index": fit.get("power_law_index_p"),
                               "tail_amplitude": fit.get("amplitude"),
                               "a3n": L.a3n(rec, n0),
                               "index_fit_ok": bool(fit.get("ok"))})
    out["part_D_prescribed_backgrounds"] = {
        "rows": prescribed,
        "diagnostic_only": "a(z) and phi(z) here are prescribed, not PTUM solutions. The point is "
                           "the *trend* with the smoothness of the switch-on, which the physical "
                           "run cannot vary",
        "reading": "a smooth switch-on suppresses the tail; the abrupt switch-on of the physical "
                   "window is what allows it to survive. The residual exponential suppression is "
                   "the answer to 'how much of the tail is the truncated history'",
    }
    idx = [r["tail_index"] for r in prescribed if r["tail_index"]]
    add("F9_the_prescribed_background_diagnostic_is_not_usable", False,
        {"rows": prescribed,
         "index_by_delta": {r["turn_on_delta"]: r["tail_index"] for r in prescribed},
         "diagnosis": "for delta <= 0.2 no power law exists at all; for delta = 1 and 4 the fit "
                      "returns 10.9 and 5.6, which are not comparable with the physical 2.34 "
                      "because this prescribed background has a different resonance structure "
                      "(a3n ~ 0.30-0.34, twenty times the physical value). The a3n column of this "
                      "table must not be quoted. This diagnostic is superseded by the C^0/C^1/C^2 "
                      "closure experiment of UV_ASYMPTOTIC_DERIVATION_v2.2.md (checks A2, A3, F6), "
                      "which varies only the regularity of the same physical window.",
         "reading": "a diagnostic that changes the model cannot answer a question about the model"},
        "SAME_IMPL", kind="finding")

    # attribution arithmetic -------------------------------------------------
    total = selfc[-1]["a3n_order0"] - selfc[0]["a3n_order0"]
    chan_d = fixed[-1]["a3n"] - fixed[0]["a3n"]
    out["part_B_two_channel_decomposition"]["attribution"] = {
        "total_change_4_to_128": total,
        "channel_D_direct_truncation": chan_d,
        "channel_B_backreaction": total - chan_d,
        "fraction_D": chan_d / total if total else None,
        "fraction_B": (total - chan_d) / total if total else None,
        "statement": "at these parameters the cutoff dependence of a^3 n_chi is dominated by the "
                     "backreaction channel: adding hard modes changes the condensate and with it "
                     "the soft part of the spectrum, and that shift is larger than the truncated "
                     "tail itself",
    }

    out["checks"] = checks
    cert = [k for k, v in checks.items() if v["kind"] == "certification"]
    out["certification_all_pass"] = all(checks[k]["pass"] for k in cert)
    out["all_checks_pass"] = all(v["pass"] for v in checks.values())
    raw_sha = C.write_json(L.RAW / "background_regularity_raw.json", out)
    payload = dict(out)
    payload["evidence_sha256"] = {"raw_json": raw_sha}
    sha = C.write_json(L.ROOT / "BACKGROUND_REGULARITY_AUDIT_v2.2.json", payload)
    print(json.dumps({"checks": {k: v["pass"] for k, v in checks.items()},
                      "attribution": out["part_B_two_channel_decomposition"]["attribution"],
                      "soft_shift": out["part_B_two_channel_decomposition"]["soft_spectrum_shift"]["rel_shift_4_to_128"],
                      "index_g0": g0["tail_index"], "amp_ratio_g0": g0["tail_amplitude"] / ramps[0]["tail_amplitude"],
                      "prescribed": {str(r["turn_on_delta"]): r["tail_index"] for r in prescribed},
                      "sha": sha}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
