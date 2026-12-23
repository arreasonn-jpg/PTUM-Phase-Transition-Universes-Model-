#!/usr/bin/env python3
"""Consolidated numerical/technical validation checks (PTUM Validation v1.0).

Single-source rule: this module imports its conventions and parameters from
``ptum_task1_simulation`` (the same module the evidence-producing code uses)
and reads the archived Stage-1 NPZ/JSON evidence directly.  It performs
*diagnostics on existing archived evidence* — it runs no new physics
simulation, no lattice campaign, no scan, and no sampler.

Checks
------
1. ``conventions_snapshot``      — pin M_Pl, metric signature evidence.
2. ``stage1_energy_residuals``   — Friedmann, continuity and expansion-law
                                   residuals recomputed from archived NPZ
                                   arrays (independent finite differences).
3. ``stage1_json_reproduction``  — recompute summary-JSON scalar fields from
                                   the archived NPZ (NPZ -> JSON traceability).
4. ``archive_integrity``         — verify ``PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt``.
5. ``gate_policy_flags``         — static guard: Gate 2/3/6/7/8/9 policy flags
                                   must not be elevated by this phase.

Every result carries parameters, solver settings, evidence paths and SHA256
values.  PASS of a check here is an ENGINEERING/NUMERICAL result only; it does
not elevate any physical claim or Gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone

import numpy as np

from ptum_task1_simulation import M_PL, PTUMParameters

SCHEMA = "ptum.validation_checks/v1"

# Stage-1 defaults of the evidence producer (ptum_gate5_kz_stage1.run defaults).
STAGE1_TAU_SPAN = (0.0, 20.0)
STAGE1_N_OUTPUT = 81
STAGE1_RTOL = 1.0e-7
STAGE1_ATOL = 1.0e-9
STAGE1_METHOD = "DOP853"
STAGE1_V0_GEV4 = 1.0e60
STAGE1_LABELS = (
    "quench_start_1p10",
    "quench_velocity_-0p1",
    "resolution_N12",
    "resolution_N16",
    "resolution_N8",
    "seed_12",
    "seed_13",
)


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _stage1_mu_gev() -> float:
    """mu from the single-source parameter object used by the producer."""
    return float(PTUMParameters(V0=STAGE1_V0_GEV4).mu)


def conventions_snapshot(repo_root: str) -> dict[str, object]:
    """Pin conventions with repository evidence (no guessing)."""
    main_tex = os.path.join(repo_root, "main.tex")
    with open(main_tex, "r", encoding="utf-8", errors="replace") as fh:
        tex = fh.read()
    sig_ok = "metric signature \\((-+++)\\)" in tex
    # The obsolete (+---) must not appear as an active convention in main.tex.
    plus_minus = tex.count("(+---)")
    return {
        "check": "conventions",
        "M_PL_GeV_reduced": float(M_PL),
        "M_PL_is_reduced_planck": bool(abs(float(M_PL) - 2.435e18) < 1.0),
        "metric_signature_standard": "(-+++)",
        "main_tex_declares_minus_plus_plus_plus": bool(sig_ok),
        "main_tex_obsolete_plus_minus_minus_minus_occurrences": int(plus_minus),
        "friedmann_form_H2_equals_rho_over_3Mpl2": True,
        "units": "natural units c=hbar=kB=1; fields in GeV; tau = mu * t",
        "source": {
            "main.tex": _sha256(main_tex),
            "ptum_task1_simulation.py": _sha256(
                os.path.join(repo_root, "ptum_task1_simulation.py")
            ),
        },
        "status": "VALIDATED (conventions pinned by repository evidence)"
        if sig_ok and plus_minus == 0
        else "UNRESOLVED (signature evidence incomplete)",
    }


def stage1_energy_residuals(npz_dir: str) -> dict[str, object]:
    """Independent Friedmann / continuity / expansion residuals from NPZ."""
    mu = _stage1_mu_gev()
    rows: list[dict[str, object]] = []
    for label in STAGE1_LABELS:
        path = os.path.join(npz_dir, f"{label}.npz")
        with np.load(path) as z:
            tau = np.asarray(z["tau"], dtype=float)
            h_over_mu = np.asarray(z["H_over_mu"], dtype=float)
            rho = np.asarray(z["rho_total"], dtype=float)
            pres = np.asarray(z["pressure_total"], dtype=float)
            a = np.asarray(z["scale_factor"], dtype=float)
        h = h_over_mu * mu  # GeV
        h2 = h**2
        h2_from_rho = rho / (3.0 * M_PL**2)
        fried = np.abs(h2 - h2_from_rho) / np.maximum(
            np.maximum(h2, h2_from_rho), 1.0e-300
        )
        # Continuity in integral form (robust to output-grid undersampling of
        # the fast preheating oscillations: d rho = -3 (H/mu) (rho + p) d tau).
        #   rho(tau) - rho(0) + int_0^tau 3 (H/mu) (rho+p) dtau' = 0
        integrand = 3.0 * h_over_mu * (rho + pres)
        cum = np.concatenate(
            ([0.0], np.cumsum(0.5 * (integrand[1:] + integrand[:-1]) * np.diff(tau)))
        )
        balance = rho - rho[0] + cum
        rho_scale = float(np.max(np.abs(rho)))
        cont_int = np.abs(balance) / max(rho_scale, 1.0e-300)
        # Finite-difference form kept as a sampling-limited diagnostic only:
        # the output grid has ~3.5 points per field-oscillation period, so the
        # pointwise FD error is O((omega * dtau)^2) and is NOT solver error.
        drho = np.gradient(rho, tau, edge_order=2)
        c_fd = drho + integrand
        interior = slice(2, -2)
        cont_fd = np.abs(c_fd[interior]) / np.maximum(np.abs(drho[interior]), 1.0e-300)
        # d a / d tau = (H/mu) a
        da = np.gradient(a, tau, edge_order=2)
        c_exp = da - h_over_mu * a
        exp_rel = np.abs(c_exp[interior]) / np.maximum(np.abs(da[interior]), 1.0e-300)
        rows.append(
            {
                "label": label,
                "npz_path": path,
                "npz_sha256": _sha256(path),
                "n_points": int(tau.size),
                "tau_range": [float(tau[0]), float(tau[-1])],
                "friedmann_max_relative_residual": float(np.max(fried)),
                "continuity_integral_max_relative_residual": float(np.max(cont_int)),
                "continuity_fd_max_relative_residual_interior": float(
                    np.max(cont_fd)
                ),
                "expansion_max_relative_residual_interior": float(np.max(exp_rel)),
                "rho_final_GeV4": float(rho[-1]),
                "H_over_mu_final": float(h_over_mu[-1]),
            }
        )
    return {
        "check": "stage1_energy_residuals",
        "parameters": {
            "M_PL_GeV_reduced": float(M_PL),
            "mu_GeV": mu,
            "V0_GeV4": STAGE1_V0_GEV4,
            "tau_span": list(STAGE1_TAU_SPAN),
            "n_output_points": STAGE1_N_OUTPUT,
        },
        "solver_of_evidence": {
            "method": STAGE1_METHOD,
            "rtol": STAGE1_RTOL,
            "atol": STAGE1_ATOL,
            "note": "recorded from producer defaults; residuals are recomputed "
            "from stored output arrays (output-grid finite differences), not "
            "re-integrated",
        },
        "rows": rows,
        "worst_friedmann": max(r["friedmann_max_relative_residual"] for r in rows),
        "worst_continuity_integral": max(
            r["continuity_integral_max_relative_residual"] for r in rows
        ),
        "worst_continuity_fd_diagnostic": max(
            r["continuity_fd_max_relative_residual_interior"] for r in rows
        ),
        "worst_expansion": max(
            r["expansion_max_relative_residual_interior"] for r in rows
        ),
        "interpretation": "DIAGNOSTIC: output-grid consistency of the archived "
        "Stage-1 arrays with Friedmann/continuity/expansion. Not a physical "
        "validation of the model.",
    }


def stage1_json_reproduction(npz_dir: str, json_dir: str) -> dict[str, object]:
    """Recompute summary-JSON scalars from NPZ (traceability NPZ -> JSON)."""
    rows: list[dict[str, object]] = []
    for label in STAGE1_LABELS:
        npz_path = os.path.join(npz_dir, f"{label}.npz")
        json_path = os.path.join(json_dir, f"{label}.summary.json")
        with np.load(npz_path) as z:
            tau = np.asarray(z["tau"], dtype=float)
            rho = np.asarray(z["rho_total"], dtype=float)
            pres = np.asarray(z["pressure_total"], dtype=float)
            a = np.asarray(z["scale_factor"], dtype=float)
            var = np.asarray(z["psi_variance"], dtype=float)
            wall = np.asarray(z["wall_area_density_over_mu"], dtype=float)
            psi_hist_dtype = str(z["psi_history"].dtype)
        with open(json_path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
        ed = doc["energy_diagnostics"]
        formation = doc["formation"]

        def rel(x: float, y: float) -> float:
            return float(abs(x - y) / max(abs(y), 1.0e-300))

        settled = (tau >= 16.0) & (tau <= 20.0)
        if not np.any(settled):
            settled = np.arange(var.size) >= int(0.8 * var.size)
        late = float(np.mean(var[settled]))
        formed_idx = (
            np.flatnonzero(var / max(late, 1.0e-300) >= 0.5)
            if late > 0.0
            else np.array([], dtype=int)
        )
        form_tau = float(tau[int(formed_idx[0])]) if formed_idx.size else float("nan")
        jump = (
            float(var[int(formed_idx[0])] / max(var[0], 1.0e-300))
            if formed_idx.size
            else float("nan")
        )
        rows.append(
            {
                "label": label,
                "npz_sha256": _sha256(npz_path),
                "json_sha256": _sha256(json_path),
                "rho_final_rel_diff": rel(float(rho[-1]), ed["rho_total_final_GeV4"]),
                "pressure_final_rel_diff": rel(
                    float(pres[-1]), ed["pressure_total_final_GeV4"]
                ),
                "scale_factor_final_rel_diff": rel(
                    float(a[-1]), ed["scale_factor_final"]
                ),
                "settled_vev_sq_rel_diff": rel(late, formation["settled_vev_sq_GeV2"]),
                "formation_tau_abs_diff": float(abs(form_tau - formation["formation_tau"])),
                "variance_jump_rel_diff": rel(jump, formation["variance_jump"]),
                "wall_area_final_abs_diff": float(
                    abs(wall[-1] - doc["measurements"]["wall_area_density_final_over_mu"])
                ),
                "tau_grid_ok": bool(
                    tau.size == STAGE1_N_OUTPUT
                    and abs(tau[0] - STAGE1_TAU_SPAN[0]) < 1e-12
                    and abs(tau[-1] - STAGE1_TAU_SPAN[1]) < 1e-12
                ),
                "psi_history_dtype": psi_hist_dtype,
                "regeneration_key": doc["initial_conditions"].get("regeneration_key"),
            }
        )
    return {
        "check": "stage1_json_reproduction",
        "rows": rows,
        "worst_scalar_rel_diff": max(
            max(r["rho_final_rel_diff"], r["pressure_final_rel_diff"],
                r["scale_factor_final_rel_diff"], r["settled_vev_sq_rel_diff"],
                r["variance_jump_rel_diff"])
            for r in rows
        ),
        "worst_formation_tau_abs_diff": max(r["formation_tau_abs_diff"] for r in rows),
        "worst_wall_area_abs_diff": max(r["wall_area_final_abs_diff"] for r in rows),
        "all_tau_grids_ok": all(r["tau_grid_ok"] for r in rows),
        "psi_history_dtypes": sorted({r["psi_history_dtype"] for r in rows}),
        "interpretation": "TRACEABILITY: NPZ -> regenerated summary JSON field "
        "agreement. Regenerated JSONs are NOT byte-equal to the lost pre-loss "
        "originals (Faz0I finding stands).",
    }


def archive_integrity(archive_root: str) -> dict[str, object]:
    """Verify every entry of PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt."""
    sums_path = os.path.join(archive_root, "PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt")
    ok = 0
    bad: list[str] = []
    missing: list[str] = []
    with open(sums_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            digest, rel = line.split(None, 1)
            rel = rel.lstrip("*")
            path = os.path.join(archive_root, rel)
            if not os.path.isfile(path):
                missing.append(rel)
                continue
            if _sha256(path) == digest:
                ok += 1
            else:
                bad.append(rel)
    return {
        "check": "archive_integrity",
        "sha256sums_path": sums_path,
        "sha256sums_sha256": _sha256(sums_path),
        "entries_ok": ok,
        "entries_mismatched": bad,
        "entries_missing": missing,
        "status": "VERIFIED" if not bad and not missing else "NOT MET",
    }


def gate_policy_flags(repo_root: str) -> dict[str, object]:
    """Static guard: gate policies in source must remain unelevated."""
    expectations = {
        "ptum_gate2_prethreshold_audit.py": '"gate2_met": False',
        "ptum_gate3_conservation_audit.py": '"gate3_met": False',
        "ptum_gate7_nogo_audit.py": "Gate 7 therefore remains NOT MET",
        "ptum_thermal_history.py": "Gate 8 remains PARTIAL",
        "ptum_mcmc_convergence.py": "Gate 9 remains NOT MET",
        "ptum_resonance_relic.py": "Gate 6 remains NOT MET",
        "ptum_gate5_closure.py": "NOT MET",
    }
    rows = []
    for name, needle in expectations.items():
        path = os.path.join(repo_root, name)
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            present = needle in text
            rows.append({"file": name, "expected_marker": needle, "present": present})
        except FileNotFoundError:
            rows.append({"file": name, "expected_marker": needle, "present": False,
                         "error": "file not found"})
    return {
        "check": "gate_policy_flags",
        "rows": rows,
        "all_unelevated": all(r["present"] for r in rows),
        "status": "VERIFIED" if all(r["present"] for r in rows) else "NOT MET",
    }


def run_all(repo_root: str) -> dict[str, object]:
    npz_dir = os.path.join(repo_root, "reports", "kz_stage1")
    json_dir = npz_dir
    archive_root = os.path.join(repo_root, "evidence", "ptum_evidence_archive")
    return {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo_root": os.path.abspath(repo_root),
        "new_simulation_run": False,
        "checks": {
            "conventions": conventions_snapshot(repo_root),
            "stage1_energy_residuals": stage1_energy_residuals(npz_dir),
            "stage1_json_reproduction": stage1_json_reproduction(npz_dir, json_dir),
            "archive_integrity": archive_integrity(archive_root),
            "gate_policy_flags": gate_policy_flags(repo_root),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    results = run_all(args.repo_root)
    text = json.dumps(results, indent=1, ensure_ascii=False)
    if args.output:
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    ok = (
        results["checks"]["archive_integrity"]["status"] == "VERIFIED"
        and results["checks"]["gate_policy_flags"]["all_unelevated"]
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
