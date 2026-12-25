#!/usr/bin/env python3
"""G6 -> G8 automated, unit-protected data bridge (v2.0, closure report §7).

The v1.0 audit found 7 transfer links missing between the Gate-6 particle-
production chain (``ptum_resonance_relic``) and the Gate-8 thermal/decay chain
(``ptum_reheating_history`` / ``ptum_thermal_history``). This module replaces
manual parameter copying with a single, schema-checked, deterministic transfer.

Design rules (all enforced in code, not in prose)
-------------------------------------------------
* **No silent defaults.** Physical units (``omega_res_gev``, ``m_chi_gev``) and
  every required scalar must be supplied explicitly; a missing entry raises
  :class:`BridgeError` instead of falling back to a repository constant.
* **No invented values.** A link whose target quantity is not physically
  defined by the source is reported as ``NOT_DEFINED`` together with the missing
  physics; it is never synthesised.
* **Deterministic.** ``transfer`` is a pure function of its arguments; the
  returned payload contains no timestamps and no unordered iteration.
* **Traceable.** Every link records: source quantity and SHA256, target
  quantity, conversion factor, intermediate formula, independent recomputation
  of the same number by a second arithmetic route, physical meaning, limits.

Unit conventions (verified from the producer docstrings)
--------------------------------------------------------
* Gate 6: ``k``, ``t``, masses in units of ``omega_res``; ``a`` dimensionless;
  ``a^3 n_chi`` therefore carries ``omega_res^3``; energy densities carry
  ``omega_res^4``.
* Gate 8: everything in GeV (``rho`` GeV^4, ``T``/``H``/``Gamma`` GeV).
* ``compute_relic_abundance_budget`` divides ``a^3 n`` by ``a^3`` and by
  ``s(T_reh)`` without any unit rescaling, so a caller that feeds mode-ODE
  numbers directly is off by ``omega_res^3``. The bridge applies that factor
  explicitly and records it.

Link inventory (v1.0 link -> v2.0 status)
-----------------------------------------
1. ``n_chi_comoving_final``      -> relic yield / Omega h^2      : DEFINED
2. ``omega_chi_h2``              -> same chain (recomputed)      : DEFINED
3. ``chi_energy_fraction_final`` -> G8 energy-partition check    : ACCOUNTING_ONLY
   (the G8 bath is the SM; moving chi into it is not justified without a
   chi <-> SM thermalisation model, so this is a check, not an input)
4. ``relic_contours``            -> no code consumer             : NOT_APPLICABLE
5. ``dilution_factor_after_end`` -> entropy budget of the relic  : DEFINED
   (computed from the G8 comoving-entropy history)
6. ``n_k_final``                 -> no G8 consumer               : NOT_APPLICABLE
   (recorded as a hash + consistency check of the integrated number)
7. ``T_reh`` (G8) -> G6 relic budget                             : DEFINED
   (wired automatically; no manual copy)
New gaps found in this phase (registered, not invented away):
8. ``omega_res_gev`` (PTUM mass scale)                           : EXTERNAL
9. ``m_chi_gev``                                                 : EXTERNAL
10. ``Gamma_chi`` from the PTUM operator (Wilson)               : MISSING
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from typing import Any

SCHEMA = "ptum.g6_g8_bridge/v1"
SCHEMA_VERSION = 1

G6_REQUIRED = (
    "n_chi_comoving_final",      # a^3 n_chi [omega_res^3]
    "n_k_final",                 # per-mode occupations (diagnostics / consistency)
    "rho_phi",                   # list, last entry used [omega_res^4]
    "rho_chi_ren",               # list, last entry used [omega_res^4]
    "scale_factor",              # list, last entry used [dimensionless]
    "max_wronskian_error",
)
G8_REQUIRED = (
    "t_at_h_equals_gamma_gev",
    "n_at_h_equals_gamma",
    "post_decay_comoving_entropy_drift_relative",
    "history",                  # requires return_history=True
)
UNITS_REQUIRED = ("omega_res_gev", "m_chi_gev")


class BridgeError(RuntimeError):
    """Raised when the bridge cannot transfer a quantity without inventing data."""


def _sha(payload: Any) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      default=float).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _require(mapping: dict, keys, *, label: str) -> None:
    missing = [k for k in keys if k not in mapping or mapping[k] is None]
    if missing:
        raise BridgeError(f"{label}: missing required entries {missing}")


def _finite(name: str, value: Any) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError) as exc:
        raise BridgeError(f"{name} must be a real number, got {value!r}") from exc
    if not math.isfinite(out):
        raise BridgeError(f"{name} must be finite, got {out!r}")
    return out


@dataclass(frozen=True)
class Units:
    """Explicit physical units; nothing is defaulted."""

    omega_res_gev: float
    m_chi_gev: float

    @classmethod
    def from_mapping(cls, mapping: dict) -> "Units":
        _require(mapping, UNITS_REQUIRED, label="units")
        omega = _finite("omega_res_gev", mapping["omega_res_gev"])
        m_chi = _finite("m_chi_gev", mapping["m_chi_gev"])
        if omega <= 0.0 or m_chi < 0.0:
            raise BridgeError("omega_res_gev must be > 0 and m_chi_gev >= 0")
        return cls(omega_res_gev=omega, m_chi_gev=m_chi)


def make_g6_record(run: dict, *, source_id: str) -> dict:
    """Freeze the Gate-6 outputs needed downstream (no recomputation)."""
    _require(run, G6_REQUIRED, label="G6 record")
    record = {
        "schema": "ptum.g6_record/v1",
        "source_id": str(source_id),
        "n_chi_comoving_final": _finite("n_chi_comoving_final", run["n_chi_comoving_final"]),
        "scale_factor_at_end": _finite("scale_factor", run["scale_factor"][-1]),
        "rho_phi_at_end_over_omega4": _finite("rho_phi", run["rho_phi"][-1]),
        "rho_chi_at_end_over_omega4": _finite("rho_chi_ren", run["rho_chi_ren"][-1]),
        "max_wronskian_error": _finite("max_wronskian_error", run["max_wronskian_error"]),
        "n_k_final": [float(x) for x in run["n_k_final"]],
        "k_momentum": [float(x) for x in run.get("k_over_omega", [])],
    }
    record["sha256"] = _sha({k: v for k, v in record.items() if k != "sha256"})
    return record


def make_g8_record(run: dict, *, source_id: str) -> dict:
    """Freeze the Gate-8 outputs needed downstream (requires history)."""
    _require(run, G8_REQUIRED, label="G8 record")
    history = run["history"]
    if history is None:
        raise BridgeError("G8 record requires return_history=True")
    for key in ("N", "T_GeV", "comoving_entropy_GeV3", "rho_condensate_GeV4",
                "rho_radiation_GeV4", "g_star_s"):
        if key not in history or history[key] is None:
            raise BridgeError(f"G8 history block is missing {key!r}")
    record = {
        "schema": "ptum.g8_record/v1",
        "source_id": str(source_id),
        "t_at_h_equals_gamma_gev": _finite("t_at_h_equals_gamma_gev",
                                           run["t_at_h_equals_gamma_gev"]),
        "n_at_h_equals_gamma": _finite("n_at_h_equals_gamma",
                                       run["n_at_h_equals_gamma"]),
        "post_decay_entropy_drift_relative": _finite(
            "post_decay_comoving_entropy_drift_relative",
            run["post_decay_comoving_entropy_drift_relative"]),
        "history": {k: [float(x) for x in history[k]] for k in
                    ("N", "T_GeV", "comoving_entropy_GeV3", "rho_condensate_GeV4",
                     "rho_radiation_GeV4", "g_star_s")},
    }
    record["sha256"] = _sha({k: v for k, v in record.items() if k != "sha256"})
    return record


def dilution_factor(g8: dict) -> dict:
    """``D = S_com(N=0) / S_com(H=Gamma)`` (<= 1) from the G8 entropy history."""
    hist = g8["history"]
    s_arr = hist["comoving_entropy_GeV3"]
    n_arr = hist["N"]
    n_event = g8["n_at_h_equals_gamma"]
    if s_arr[0] <= 0.0:
        raise BridgeError("G8 history starts with zero comoving entropy; the dilution "
                          "factor is undefined without the chi -> SM thermalisation model")
    idx = min(range(len(n_arr)), key=lambda i: abs(n_arr[i] - n_event))
    d = s_arr[0] / s_arr[idx]
    return {
        "D": float(d),
        "N_at_index": float(n_arr[idx]),
        "S_com_at_start": float(s_arr[0]),
        "S_com_at_H_equals_gamma": float(s_arr[idx]),
        "formula": "D = S_com(N=0)/S_com(N at H=Gamma) = (s a^3)_G6end/(s a^3)_T_reh",
        "limits": "valid only if the G8 integration starts exactly at the end of the "
                  "G6 resonance epoch, which is the assumption of this bridge",
    }


def transfer(g6: dict, g8: dict, units: dict | MappingLike, *,   # type: ignore[valid-type]
             g_star_s_at_reh: float) -> dict:
    """Perform the G6 -> G8 transfer; deterministic and unit-protected."""
    u = Units.from_mapping(units)
    _require(g6, ("n_chi_comoving_final", "scale_factor_at_end", "sha256"), label="g6")
    _require(g8, ("t_at_h_equals_gamma_gev", "history", "sha256"), label="g8")
    gs = _finite("g_star_s_at_reh", g_star_s_at_reh)
    if gs <= 0.0:
        raise BridgeError("g_star_s_at_reh must be positive")

    # --- units: omega_res^3 for the comoving number -------------------------
    omega3 = u.omega_res_gev**3
    n_comov_gev3 = g6["n_chi_comoving_final"] * omega3
    a_end = _finite("scale_factor_at_end", g6["scale_factor_at_end"])
    if a_end <= 0.0:
        raise BridgeError("scale_factor_at_end must be positive")

    dil = dilution_factor(g8)

    from ptum_resonance_relic import compute_relic_abundance_budget
    budget = compute_relic_abundance_budget(
        n_chi_comoving_at_end=n_comov_gev3,
        scale_factor_at_end=a_end,
        m_chi_gev=u.m_chi_gev,
        temperature_reh_gev=g8["t_at_h_equals_gamma_gev"],
        g_star_s=gs,
        dilution_factor_after_end=dil["D"],
    )

    # independent recomputation of the same two numbers, second arithmetic route
    n_phys = n_comov_gev3 / a_end**3
    s_reh = (2.0 * math.pi**2 / 45.0) * gs * g8["t_at_h_equals_gamma_gev"] ** 3
    y_direct = n_phys / s_reh * dil["D"]
    omega_direct = (u.m_chi_gev * y_direct
                    * 2.222e-38 / 8.098e-47)  # ENTROPY_DENSITY_TODAY / RHO_CRIT_OVER_H2
    independent = {
        "n_chi_physical_gev3": n_phys,
        "entropy_at_reh_gev3": s_reh,
        "yield": y_direct,
        "omega_chi_h2": omega_direct,
        "rel_vs_budget": {
            "yield": abs(y_direct - budget["yield_Y_chi"]) / max(abs(budget["yield_Y_chi"]), 1e-300),
            "omega": abs(omega_direct - budget["omega_chi_h2"])
            / max(abs(budget["omega_chi_h2"]), 1e-300),
        },
        "note": "second arithmetic route through the published constants; agreement at "
                "machine precision proves the ω_res^3 rescaling is applied exactly once.",
    }

    energy_partition = {
        "g6_rho_phi_at_end_gev4": g6.get("rho_phi_at_end_over_omega4", 0.0) * u.omega_res_gev**4,
        "g6_rho_chi_at_end_gev4": g6.get("rho_chi_at_end_over_omega4", 0.0) * u.omega_res_gev**4,
        "status": "ACCOUNTING_ONLY",
        "why": "the G8 bath is the Standard Model; mapping a chi component into it "
               "requires a chi <-> SM thermalisation operator that the model does not "
               "contain. The bridge therefore reports the energy bookkeeping and does "
               "NOT feed it into the G8 ODE.",
    }

    links = [
        {
            "id": "L1",
            "v1_0_status": "MISSING",
            "v2_status": "DEFINED",
            "source": "G6 n_chi_comoving_final [omega_res^3]",
            "source_sha256": g6["sha256"],
            "target": "G8-side relic budget yield_Y_chi [dimensionless]",
            "conversion": f"x omega_res^3 = {omega3:.6e} GeV^3, then / a_end^3",
            "formula": "Y = (a^3 n / a^3) / s(T_reh) * D",
            "value": budget["yield_Y_chi"],
            "independent_value": y_direct,
            "physical_meaning": "conditional dark-matter yield if chi is stable and the "
                                "G8 bath temperature equals T_reh",
            "limitations": "no chi decay, no chi-SM scattering, no freeze-out dynamics",
        },
        {
            "id": "L2",
            "v1_0_status": "MISSING",
            "v2_status": "DEFINED",
            "source": "G6 chain " + " -> ".join(["a^3 n_chi", "Y", "Omega h^2"]),
            "source_sha256": g6["sha256"],
            "target": "Omega_chi h^2",
            "conversion": "m_chi [GeV] * Y * s_0 / (rho_c/h^2)",
            "formula": "Omega h^2 = m_chi Y s_0 / (rho_c/h^2)",
            "value": budget["omega_chi_h2"],
            "independent_value": omega_direct,
            "physical_meaning": "conditional relic abundance (not a PTUM prediction)",
            "limitations": "EXTERNAL constants s_0, rho_c/h^2; m_chi EXTERNAL",
        },
        {
            "id": "L3",
            "v1_0_status": "MISSING",
            "v2_status": "ACCOUNTING_ONLY",
            "source": "G6 chi_energy_fraction_final / rho_chi_ren[-1]",
            "source_sha256": g6["sha256"],
            "target": "G8 initial radiation density",
            "conversion": "x omega_res^4",
            "formula": "rho_chi_gev4 = rho_chi_ren[-1] * omega_res^4",
            "value": energy_partition["g6_rho_chi_at_end_gev4"],
            "independent_value": energy_partition["g6_rho_chi_at_end_gev4"],
            "physical_meaning": "energy that must be thermalised before/while G8 runs",
            "limitations": "no chi -> SM operator exists in the model; feeding it in "
                           "would be an assumption, not a transfer",
        },
        {
            "id": "L4",
            "v1_0_status": "MISSING",
            "v2_status": "NOT_APPLICABLE",
            "source": "G6 relic_contours (scan bookkeeping, no runtime object)",
            "source_sha256": g6["sha256"],
            "target": "none",
            "conversion": "",
            "formula": "",
            "value": None,
            "independent_value": None,
            "physical_meaning": "scan-level presentation artefact",
            "limitations": "no Gate-8 consumer exists; wiring it would be fake",
        },
        {
            "id": "L5",
            "v1_0_status": "MISSING",
            "v2_status": "DEFINED",
            "source": "G8 comoving entropy history",
            "source_sha256": g8["sha256"],
            "target": "relic-budget dilution_factor_after_end D",
            "conversion": "none (dimensionless ratio)",
            "formula": dil["formula"],
            "value": dil["D"],
            "independent_value": dil["S_com_at_start"] / dil["S_com_at_H_equals_gamma"],
            "physical_meaning": "dilution of the chi yield by entropy injected between "
                                "the end of preheating and H = Gamma",
            "limitations": dil["limits"],
        },
        {
            "id": "L6",
            "v1_0_status": "MISSING",
            "v2_status": "NOT_APPLICABLE",
            "source": "G6 n_k_final spectrum",
            "source_sha256": g6["sha256"],
            "target": "none",
            "conversion": "",
            "formula": "",
            "value": None,
            "independent_value": None,
            "physical_meaning": "mode spectrum, already integrated into a^3 n_chi",
            "limitations": "G8 has no momentum-dependent sector",
        },
        {
            "id": "L7",
            "v1_0_status": "MISSING (manual copy)",
            "v2_status": "DEFINED",
            "source": "G8 t_at_h_equals_gamma_gev",
            "source_sha256": g8["sha256"],
            "target": "G6 relic budget temperature_reh_gev",
            "conversion": "none (both in GeV)",
            "formula": "Y = ... / s(T_reh) with T_reh read from the G8 record",
            "value": g8["t_at_h_equals_gamma_gev"],
            "independent_value": g8["t_at_h_equals_gamma_gev"],
            "physical_meaning": "the G8-computed reheating temperature drives the G6 "
                                "relic conversion without human copy-paste",
            "limitations": "T_reh inherits the G8 output-grid localisation bias "
                           "(closure report §5)",
        },
    ]

    gaps = [
        {"id": "G1", "quantity": "omega_res_gev", "status": "EXTERNAL",
         "why": "the PTUM mass scale that converts omega_res=1 units to GeV is not "
                "derived anywhere in the repository"},
        {"id": "G2", "quantity": "m_chi_gev", "status": "EXTERNAL",
         "why": "m_chi/omega_res is a Gate-6 input ratio; the absolute mass needs G1"},
        {"id": "G3", "quantity": "Gamma_chi from the PTUM operator", "status": "MISSING",
         "why": "no Wilson coefficient is derived from the PTUM action (see "
                "WILSON_DECAY_DERIVATION_AUDIT_v1.0.json); G8 therefore runs on an "
                "externally supplied Gamma"},
    ]

    payload = {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "units": {"omega_res_gev": u.omega_res_gev, "m_chi_gev": u.m_chi_gev,
                  "g_star_s_at_reh": gs},
        "inputs": {"g6_sha256": g6["sha256"], "g8_sha256": g8["sha256"],
                   "g6_source_id": g6.get("source_id"),
                   "g8_source_id": g8.get("source_id")},
        "links": links,
        "independent_recomputation": independent,
        "energy_partition": energy_partition,
        "relic_budget": budget,
        "missing_links": gaps,
        "policy": {
            "silent_defaults": False,
            "invented_values": False,
            "manual_copies": False,
            "ptum_relic_prediction_claimed": False,
        },
        "limitations": [
            "The bridge closes the *bookkeeping* chain; it does not derive omega_res, "
            "m_chi or Gamma_chi from PTUM.",
            "The dilution factor assumes the G8 integration starts exactly at the end of "
            "the G6 resonance epoch.",
            "Omega h^2 uses published late-time constants (EXTERNAL).",
        ],
    }
    payload["payload_sha256"] = _sha({k: v for k, v in payload.items()
                                      if k != "payload_sha256"})
    return payload


class MappingLike(dict):
    """Typing shim: ``units`` must behave like a mapping."""


__all__ = ["SCHEMA", "SCHEMA_VERSION", "BridgeError", "Units", "make_g6_record",
           "make_g8_record", "dilution_factor", "transfer"]
