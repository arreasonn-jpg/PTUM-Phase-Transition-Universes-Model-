#!/usr/bin/env python3
"""G6 -> G8 automated transfer audit (v2.0, closure report §7).

Runs one bounded Gate-6 resonance job and one Gate-8 thermal history, freezes
both through ``ptum_g6_g8_bridge`` and reports every v1.0 link with its new
status. The point is not that numbers now flow (they do), but that the flow is
schema-checked, unit-protected, deterministic and traceable - and that the links
which are *not physically defined* stay visibly unfilled.

Outputs
-------
``validation/v2.0_chain_closure/G6_G8_AUTOMATED_TRANSFER_v1.0.json``
``validation/v2.0_chain_closure/raw/g6_g8_bridge_raw.json``
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import ptum_v2_common as C
from ptum_g6_g8_bridge import (
    BridgeError,
    Units,
    make_g6_record,
    make_g8_record,
    transfer,
)
from ptum_resonance_relic import run_backreacting_resonance
from ptum_thermal_history import integrate_thermal_reheating_history, sm_effective_dof

OUT = Path("validation/v2.0_chain_closure")
RAW = OUT / "raw"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    head = C.git_head()
    raw: dict[str, object] = {"schema": "ptum.g6_g8_bridge_raw/v2", "head": head}

    # ---- Gate-6 job (pinned baseline, bounded) ------------------------------
    k = np.linspace(0.05, 4.0, 80)
    g6_run = run_backreacting_resonance(
        g_dm=4.0, m_chi_over_omega=0.1, phi_amp_over_omega=1.0, t_end_omega=16.0,
        coupling_mode_norm=0.1, n_output_points=401, k_over_omega=k,
        reduced_planck_over_omega=10.0)
    g6 = make_g6_record(g6_run, source_id="v2_g6_baseline_kmax4_nk80")

    # ---- units: EXTERNAL, supplied explicitly (no silent defaults) ---------
    units = {"omega_res_gev": 1.0e10, "m_chi_gev": 1.0e9}
    omega4 = units["omega_res_gev"] ** 4

    # ---- Gate-8 jobs -------------------------------------------------------
    # Variant A: empty initial bath (rho_r0 = 0) -- the canonical G8 setup.
    # Variant B: the Gate-6 chi energy is poured into the G8 bath at N=0. This is
    # an explicit, labelled ASSUMPTION (instantaneous chi -> SM thermalisation),
    # not a transfer that the model derives. Only variant B has a defined
    # comoving-entropy start, hence only variant B has a defined dilution factor.
    gamma = 1.0e-16
    g8_empty_run = integrate_thermal_reheating_history(
        1.0e48, gamma, condensate_equation_of_state=1.0 / 3.0, max_efolds=45.0,
        n_output_points=901, atol_policy="scale_aware", return_history=True)
    g8_empty = make_g8_record(g8_empty_run, source_id="v2_g8_thermal_empty_bath")
    rho_chi_gev4 = g6["rho_chi_at_end_over_omega4"] * omega4
    rho_phi_gev4 = g6["rho_phi_at_end_over_omega4"] * omega4
    g8_seeded_run = integrate_thermal_reheating_history(
        rho_phi_gev4, gamma, initial_radiation_density_gev4=rho_chi_gev4,
        condensate_equation_of_state=1.0 / 3.0, max_efolds=45.0,
        n_output_points=901, atol_policy="scale_aware", return_history=True)
    g8_seeded = make_g8_record(g8_seeded_run,
                               source_id="v2_g8_thermal_seeded_from_g6_chi")
    g_star_s_reh = float(sm_effective_dof(g8_seeded["t_at_h_equals_gamma_gev"])[1])

    # Variant A must refuse the dilution transfer (no silent default).
    empty_refusal = {}
    try:
        transfer(g6, g8_empty, units, g_star_s_at_reh=g_star_s_reh)
        empty_refusal["raised"] = False
    except BridgeError as exc:
        empty_refusal["raised"] = True
        empty_refusal["message"] = str(exc)

    payload = transfer(g6, g8_seeded, units, g_star_s_at_reh=g_star_s_reh)
    g8 = g8_seeded

    # ---- determinism / protection checks -----------------------------------
    payload2 = transfer(g6, g8, units, g_star_s_at_reh=g_star_s_reh)
    determinism = {
        "identical_payload_sha256": payload["payload_sha256"] == payload2["payload_sha256"],
        "payload_sha256": payload["payload_sha256"],
    }
    protection = {}
    try:
        transfer(g6, g8, {"omega_res_gev": 1.0e10}, g_star_s_at_reh=g_star_s_reh)
        protection["missing_m_chi_raises"] = False
    except BridgeError as exc:
        protection["missing_m_chi_raises"] = True
        protection["missing_m_chi_message"] = str(exc)
    try:
        transfer({k2: v for k2, v in g6.items() if k2 != "n_chi_comoving_final"},
                 g8, units, g_star_s_at_reh=g_star_s_reh)
        protection["missing_g6_quantity_raises"] = False
    except BridgeError as exc:
        protection["missing_g6_quantity_raises"] = True
        protection["missing_g6_message"] = str(exc)
    try:
        transfer(g6, {k2: v for k2, v in g8.items() if k2 != "history"},
                 units, g_star_s_at_reh=g_star_s_reh)
        protection["missing_g8_history_raises"] = False
    except BridgeError as exc:
        protection["missing_g8_history_raises"] = True
        protection["missing_g8_message"] = str(exc)

    # ---- independent unit-factor check -------------------------------------
    unit_check = {
        "naive_no_rescaling_omega_h2": payload["relic_budget"]["omega_chi_h2"]
        / (units["omega_res_gev"] ** 3),
        "rescaled_omega_h2": payload["relic_budget"]["omega_chi_h2"],
        "factor": units["omega_res_gev"] ** 3,
        "note": "compute_relic_abundance_budget is unit-blind; feeding mode-ODE numbers "
                "directly understates Omega h^2 by omega_res^3 (here 1e30). The bridge "
                "applies the factor exactly once (verified by the second arithmetic "
                "route in the payload).",
    }

    link_summary = {ln["id"]: {"v1_0": ln["v1_0_status"], "v2": ln["v2_status"]}
                    for ln in payload["links"]}

    checks = {}

    def add(tid, ok, detail, cls):
        checks[tid] = {"pass": bool(ok), "detail": detail, "independence_class": cls}

    add("B1_bridge_is_deterministic", determinism["identical_payload_sha256"],
        determinism, "SAME_IMPL")
    add("B2_no_silent_defaults",
        protection.get("missing_m_chi_raises")
        and protection.get("missing_g6_quantity_raises")
        and protection.get("missing_g8_history_raises"),
        protection, "SAME_IMPL")
    add("B3_unit_rescaling_applied_once",
        max(payload["independent_recomputation"]["rel_vs_budget"].values()) < 1e-12,
        payload["independent_recomputation"]["rel_vs_budget"], "IN")
    add("B4_defined_links_transfer_finite_values",
        all((ln["value"] is None) == (ln["v2_status"] in ("NOT_APPLICABLE",))
            for ln in payload["links"])
        and all(isinstance(ln["value"], (int, float)) for ln in payload["links"]
                if ln["v2_status"] in ("DEFINED", "ACCOUNTING_ONLY")),
        {"values": {ln["id"]: ln["value"] for ln in payload["links"]}}, "SAME_IMPL")
    add("B5_missing_links_stay_missing",
        all(g["status"] in ("EXTERNAL", "MISSING") for g in payload["missing_links"])
        and not any(ln["v2_status"] == "DEFINED" and ln["value"] is None
                    for ln in payload["links"]),
        {"gaps": payload["missing_links"]}, "SAME_IMPL")
    add("B6_dilution_factor_below_one",
        0.0 < payload["links"][4]["value"] <= 1.0,
        {"D": payload["links"][4]["value"],
         "variant": "G8 seeded with the G6 chi energy (explicit assumption)"}, "IN")
    add("B7_empty_bath_refuses_dilution_link",
        empty_refusal.get("raised") is True,
        empty_refusal,
        "SAME_IMPL")

    result = {
        "schema": "ptum.g6_g8_automated_transfer/v2",
        "generated_utc": C.utc_now(),
        "phase": "G6/G8 physical chain closure & numerical remediation v2.0",
        "git_head_at_generation": head,
        "boundaries": C.BOUNDARIES,
        "research_question": "Can the seven v1.0 transfer links be closed without manual "
                             "copies, silent defaults or invented values?",
        "gate6_source": {
            "config": {"g_dm": 4.0, "m_chi_over_omega": 0.1, "phi_amp_over_omega": 1.0,
                       "t_end_omega": 16.0, "k_window": [0.05, 4.0], "n_k": 80,
                       "reduced_planck_over_omega": 10.0},
            "record_sha256": g6["sha256"], "source_id": g6["source_id"],
            "n_chi_comoving_final": g6["n_chi_comoving_final"],
            "scale_factor_at_end": g6["scale_factor_at_end"],
        },
        "gate8_variants": {
            "empty_bath": {
                "record_sha256": g8_empty["sha256"],
                "source_id": g8_empty["source_id"],
                "t_at_h_equals_gamma_gev": g8_empty["t_at_h_equals_gamma_gev"],
                "dilution_link": "REFUSED (BridgeError): with an empty initial bath the "
                                 "comoving entropy starts at zero and D = S(0)/S(reh) is "
                                 "undefined",
            },
            "seeded_from_g6": {
                "record_sha256": g8_seeded["sha256"],
                "source_id": g8_seeded["source_id"],
                "rho_condensate0_gev4": rho_phi_gev4,
                "rho_radiation0_gev4": rho_chi_gev4,
                "assumption": "the G6 chi energy is thermalised into the G8 bath "
                              "instantaneously at the end of the resonance epoch -- "
                              "explicitly labelled PROVISIONAL: the model has no "
                              "chi -> SM operator",
                "t_at_h_equals_gamma_gev": g8_seeded["t_at_h_equals_gamma_gev"],
            },
        },
        "gate8_source": {
            "config": {"rho_c0_gev4": 1.0e48, "decay_width_gev": gamma,
                       "w_c": 1.0 / 3.0, "atol_policy": "scale_aware",
                       "n_output_points": 901},
            "record_sha256": g8["sha256"], "source_id": g8["source_id"],
            "t_at_h_equals_gamma_gev": g8["t_at_h_equals_gamma_gev"],
        },
        "bridge_payload": payload,
        "link_summary": link_summary,
        "determinism": determinism,
        "protection": protection,
        "unit_check": unit_check,
        "checks": checks,
        "all_checks_pass": all(c["pass"] for c in checks.values()),
        "verdict": {
            "links_defined": [k2 for k2, v in link_summary.items() if v["v2"] == "DEFINED"],
            "links_accounting_only": [k2 for k2, v in link_summary.items()
                                      if v["v2"] == "ACCOUNTING_ONLY"],
            "links_not_applicable": [k2 for k2, v in link_summary.items()
                                     if v["v2"] == "NOT_APPLICABLE"],
            "manual_copies_remaining": 0,
            "remaining_physical_gaps": [g["quantity"] for g in payload["missing_links"]],
            "status": C.STATUS_VALIDATED if all(c["pass"] for c in checks.values())
            else C.STATUS_PROVISIONAL,
            "gate8_effect": "the automatic transfer removes the *bookkeeping* blocker "
                            "recorded in v1.0; the *physics* blockers (omega_res, m_chi, "
                            "Gamma_chi from PTUM) remain, so Gate 8 stays PARTIAL.",
        },
        "limitations": payload["limitations"],
        "raw_evidence": {"json": str(RAW / "g6_g8_bridge_raw.json")},
    }
    out = OUT / "G6_G8_AUTOMATED_TRANSFER_v1.0.json"
    sha = C.write_json(out, result)
    raw["bridge_payload"] = payload
    raw["g6_record"] = {k2: v for k2, v in g6.items() if k2 != "n_k_final"}
    raw["g8_record_meta"] = {k2: v for k2, v in g8.items() if k2 != "history"}
    raw["checks"] = checks
    raw_sha = C.write_json(RAW / "g6_g8_bridge_raw.json", raw)
    result["evidence_sha256"] = {"raw_json": raw_sha, "own_hash_note": "this file's own SHA256 is recorded in SHA256_MANIFEST_v1.0.txt: a self-embedded hash cannot match the file that contains it"}
    C.write_json(out, result)

    print(json.dumps({
        "all_checks_pass": result["all_checks_pass"],
        "checks": {k2: v["pass"] for k2, v in checks.items()},
        "links": link_summary,
        "omega_chi_h2": payload["relic_budget"]["omega_chi_h2"],
        "yield": payload["relic_budget"]["yield_Y_chi"],
        "dilution": payload["links"][4]["value"],
        "sha_before_evidence_block": sha,
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
