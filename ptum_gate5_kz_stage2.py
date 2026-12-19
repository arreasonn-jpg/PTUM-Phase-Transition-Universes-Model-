"""Stage 2 — volume and resolution convergence of the 3D KZ network.

Rebuilt 2026-12-18 after a workspace reset (original Stage-2 artifacts
lost; architecture and conventions restored from the session record).

Standing rules encoded here (binding for later stages):

* ``A/V`` is NOT continuum-converged through dx = 0.25 — quote A/V
  comparisons at fixed dx only and label absolute values dx-dependent.
* Raw voxel topology is UV-dependent — cross-grid topology always uses
  a periodic Gaussian coarse-grain at ``sigma = 2/mu``.
* ``k_peak`` locking to the fundamental shell (k_peak = k_min) is a
  NEGATIVE RESULT about the measurable regime, reported per run, never
  averaged away; no scaling-law language outside the birth window.
* 3 seeds are ``exploratory_3_seed`` — mean/std/median/bootstrap CI,
  never confidence-grade.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from typing import Any

import numpy as np
from scipy.ndimage import gaussian_filter

from ptum_network_diagnostics import (
    _periodic_component_stats,
    _periodic_cubical_euler_characteristic,
)
from ptum_gate5_kz_stage1 import (
    _jsonable,
    run_kz_stage1,
)
from ptum_task1_simulation import PTUMParameters

KZ_STAGE2_SCHEMA = "ptum_gate5_kz_stage2_matrix"
KZ_STAGE2_SCHEMA_VERSION = "1.0"

# (box_size_over_mu, n_cells): resolution arm L=16 (dx 1 -> 0.25),
# volume arm dx=0.5 (L 16/24/32 = N 32/48/64; the L16/N32 rung is the
# arms' shared crossover, per the accepted Stage-2 record); N64
# contingency behind --with-n64.
STAGE2_LADDER: tuple[tuple[float, int], ...] = (
    (16.0, 16), (16.0, 24), (16.0, 32), (16.0, 48),
    (24.0, 48), (32.0, 64),
)
STAGE2_LADDER_WITH_N64: tuple[tuple[float, int], ...] = STAGE2_LADDER + ((16.0, 64),)
# Executed seed set of the accepted Stage-2 record: the DESIGN seeds
# 11, 12, 13 (verified 2026-12-18: rung means over these seeds reproduce
# the accepted A/V(tau=20) ladder exactly, e.g. L16N16 mean 0.1012003 vs
# accepted 0.1012; the earlier "13, 14, 15" line in the plan doc was a
# pre-loss transcription error).
SEEDS: tuple[int, ...] = (11, 12, 13)
TAU_SPAN = (0.0, 40.0)
N_OUTPUT_POINTS = 161           # dt_out = 0.25
FIELD_HISTORY_STRIDE = 8        # psi_history: 21 snapshots, keeps tau 6 and 20
MATCHED_TAU = (6.0, 20.0)       # birth probe and coarsening reference
SHARED_BIRTH_K = 0.7853981633974483   # 2*pi/8, shared by every box in the ladder


# ---------------------------------------------------------------- helpers
def protocol_fingerprint(summary: dict[str, Any]) -> str:
    """sha256 over the protocol fields that must NOT vary across a matrix.

    Excludes seed, n_cells, box, labels and storage policy (the intended
    variables / provenance); includes physical parameters, quench start,
    tau span, output grid, tolerances, method and the zero-bias policy.
    """
    payload = {
        "parameters": summary["parameters"],
        "method": summary["solver"].get("method"),
        "policy_label": summary["policy"].get("label"),
        "bias_applied": summary["policy"].get("bias_applied"),
        "quench_source": summary["policy"].get("quench_source"),
    }
    encoded = json.dumps(
        _jsonable(payload), sort_keys=True, allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def exploratory_stats(values: list[float | None]) -> dict[str, Any]:
    """mean/std/median/min/max + seeded bootstrap 95% CI (3-seed label)."""
    arr = np.asarray(
        [float(v) for v in values if v is not None and np.isfinite(v)], dtype=float
    )
    if arr.size == 0:
        return {"n": 0, "mean": None, "std": None, "median": None,
                "min": None, "max": None, "bootstrap_ci95": None}
    out: dict[str, Any] = {
        "n": int(arr.size),
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
        "median": float(np.median(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "bootstrap_ci95": None,
    }
    if arr.size > 1:
        rng = np.random.default_rng(0)
        means = np.mean(
            rng.choice(arr, size=(2000, arr.size), replace=True), axis=1
        )
        lo, hi = np.percentile(means, [2.5, 97.5])
        out["bootstrap_ci95"] = [float(lo), float(hi)]
    return out


def successive_relative_changes(ordered_values: list[float | None]) -> list[float | None]:
    out: list[float | None] = []
    prev: float | None = None
    for value in ordered_values:
        if value is None or prev in (None, 0.0):
            out.append(None)
        else:
            out.append(float((value - prev) / abs(prev)))
        if value is not None:
            prev = float(value)
    return out


def _aligned_time_index(tau: np.ndarray, target: float, tol: float = 1e-9) -> int:
    idx = int(np.argmin(np.abs(tau - target)))
    if abs(float(tau[idx]) - target) > tol:
        raise ValueError(f"target time {target} not on the output grid")
    return idx


def _birth_shared_mode_powers(npz: dict[str, Any], n_cells: int,
                              box: float) -> dict[str, Any]:
    """Shell power of psi at the shared birth mode k = 2*pi/8 (tau = 6)."""
    stride = int(npz["field_history_stride"])
    tau_full = np.asarray(npz["tau"], dtype=float)
    tau_aligned = tau_full[::stride]
    i6 = _aligned_time_index(tau_aligned, MATCHED_TAU[0])
    psi = np.asarray(npz["psi_history"][i6], dtype=float)
    psi = psi - psi.mean()
    fft = np.fft.fftn(psi)
    power = (np.abs(fft) ** 2) / (n_cells ** 2)
    kx = 2.0 * np.pi * np.fft.fftfreq(n_cells, d=box / n_cells)
    kx, ky, kz = np.meshgrid(kx, kx, kx, indexing="ij")
    k_mag = np.sqrt(kx**2 + ky**2 + kz**2)
    dk = 2.0 * np.pi / box                     # one mode spacing
    shell = (np.abs(k_mag - SHARED_BIRTH_K) < 0.5 * dk) & (k_mag > 0.0)
    if not np.any(shell):
        return {"k": SHARED_BIRTH_K, "dk": dk, "shell_modes": 0,
                "shell_power_mean": None}
    return {
        "k": SHARED_BIRTH_K, "dk": dk, "shell_modes": int(np.sum(shell)),
        "shell_power_mean": float(np.mean(power[shell])),
    }


def coarse_grained_topology_report(
    output_dir: str,
    ladder: tuple[tuple[float, int], ...] = STAGE2_LADDER,
    seeds: tuple[int, ...] = SEEDS,
    sigma_over_mu: float = 2.0,
) -> dict[str, Any]:
    """Periodic Gaussian coarse-grain (sigma = 2/mu) before ANY topology
    comparison — raw sign-mask domains are UV-dependent (Stage-2 rule)."""
    rows: dict[str, Any] = {}
    ordered: list[dict[str, Any]] = []
    for box, n_cells in ladder:
        rung = f"L{box:g}N{n_cells}"
        per_seed = []
        for seed in seeds:
            path = os.path.join(output_dir, f"{run_rung_label(box, n_cells, seed)}.npz")
            npz = np.load(path)
            stride = int(npz["field_history_stride"])
            tau_aligned = np.asarray(npz["tau"], dtype=float)[::stride]
            i20 = _aligned_time_index(tau_aligned, MATCHED_TAU[1])
            psi = np.asarray(npz["psi_history"][i20], dtype=float)
            sigma_px = sigma_over_mu * n_cells / box
            sm = gaussian_filter(psi, sigma=sigma_px, mode="wrap")
            # Documented Stage-1/2 convention: sign(psi - mean(psi)) — the
            # level set sits mid-way between the +/- psi_0 phases (psi_mean
            # is NOT zero once f_neg != 0.5, so a bare `sm > 0` shifts the
            # cut and can split components; it reproduced neither the
            # convention nor the accepted 2/2/2/2/2 record).
            mask = np.asarray(sm > float(np.mean(sm)), dtype=np.float32)
            n_plus, _ = _periodic_component_stats(mask)
            n_minus, _ = _periodic_component_stats(~mask.astype(bool))
            euler = int(_periodic_cubical_euler_characteristic(mask))
            per_seed.append({"seed": seed, "domains_positive": int(n_plus),
                             "domains_negative": int(n_minus),
                             "euler_positive": euler})
        doms = [r["domains_positive"] for r in per_seed]
        euls = [r["euler_positive"] for r in per_seed]
        entry = {
            "sigma_over_mu": sigma_over_mu, "tau": MATCHED_TAU[1],
            "per_seed": per_seed,
            "domains_mean": float(np.mean(doms)),
            "euler_mean": float(np.mean(euls)),
            "successive_domains_change": None,
        }
        if ordered:
            prev = ordered[-1]["domains_mean"]
            entry["successive_domains_change"] = (
                float((entry["domains_mean"] - prev) / prev) if prev else None
            )
        ordered.append(entry)
        rows[rung] = entry
    return {"policy": "always_sigma_2_over_mu_before_cross_grid_topology",
            "rungs": rows, "ordered": ordered}


def run_rung_label(box: float, n_cells: int, seed: int) -> str:
    return f"L{box:g}N{n_cells}_s{seed}"


# ---------------------------------------------------------------- matrix
def _load_summary(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def run_stage2_matrix(args: argparse.Namespace) -> int:
    output_dir = str(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)
    ladder = STAGE2_LADDER_WITH_N64 if args.with_n64 else STAGE2_LADDER
    seeds = SEEDS if args.seeds is None else tuple(int(s) for s in str(args.seeds).split(","))
    params = PTUMParameters(V0=1.0e60)
    t0 = time.time()
    rows: list[dict[str, Any]] = []
    resumed = 0

    for box, n_cells in ladder:
        for seed in seeds:
            label = run_rung_label(box, n_cells, seed)
            npz_path = os.path.join(output_dir, f"{label}.npz")
            json_path = os.path.join(output_dir, f"{label}.summary.json")
            summary: dict[str, Any]
            if args.resume and os.path.exists(npz_path) and os.path.exists(json_path):
                summary = _load_summary(json_path)
                resumed += 1
                print(f"  resume {label}", flush=True)
            else:
                print(f"  run    {label}", flush=True)
                summary = run_kz_stage1(
                    params,
                    n_cells=n_cells,
                    box_size_over_mu=box,
                    seed=seed,
                    tau_span=TAU_SPAN,
                    n_output_points=N_OUTPUT_POINTS,
                    field_history_stride=FIELD_HISTORY_STRIDE,
                    experiment_stage=2,
                    label=label,
                    raw_output_path=npz_path,
                )
                # protocol-only fields: seed/box/n_cells/stride are the
                # intended variables (excluded from the fingerprint)
                summary["parameters"] = {
                    "V0_GeV4": float(params.V0),
                    "lambda_psi": float(params.lambda_psi),
                    "m_psi_GeV": float(params.m_psi),
                    "tau_span": list(TAU_SPAN),
                    "n_output_points": N_OUTPUT_POINTS,
                    "rtol": 1.0e-7, "atol": 1.0e-9,
                    "bias_over_mu3": 0.0,
                }
                summary["protocol_fingerprint"] = protocol_fingerprint(summary)
                with open(json_path, "w", encoding="utf-8") as handle:
                    json.dump(_jsonable(summary), handle, indent=2,
                              sort_keys=True, allow_nan=False)
                    handle.write("\n")

            npz = np.load(npz_path)
            tau_full = np.asarray(npz["tau"], dtype=float)
            av = np.asarray(npz["wall_area_density_over_mu"], dtype=float)
            i6 = _aligned_time_index(tau_full, MATCHED_TAU[0])
            i20 = _aligned_time_index(tau_full, MATCHED_TAU[1])
            meas = summary["measurements"]
            birth = _birth_shared_mode_powers(npz, n_cells, box)
            rows.append({
                "label": label, "box": float(box), "n_cells": int(n_cells),
                "dx": float(box) / int(n_cells), "seed": int(seed),
                "av_tau6": float(av[i6]), "av_tau20": float(av[i20]),
                "av_final": float(av[-1]),
                "tau_c": summary["quench"]["tau_c"],
                "tau_form": summary["formation"]["formation_tau"],
                "network_formed": summary["formation"]["network_formed"],
                "k_peak_birth": meas.get("k_peak_birth_over_mu_mean"),
                "k_peak_last": meas.get("k_peak_over_mu_last"),
                "k_peak_over_kmin_last": meas.get("k_peak_over_kmin_last"),
                "xi_birth": meas.get("xi_birth_over_mu"),
                "k_min": meas.get("k_min_over_mu"),
                "domain_count_last": meas.get("domain_count_last"),
                "network_regime": meas.get("network_regime"),
                "rhs_residual": summary["energy_diagnostics"][
                    "max_abs_rhs_energy_balance_residual_relative"],
                "continuity_residual": summary["energy_diagnostics"][
                    "max_abs_continuity_residual_relative"],
                "birth_shared_power": birth.get("shell_power_mean"),
                "protocol_fingerprint": summary.get("protocol_fingerprint"),
            })

    # ---------------------------------------------------------- reports
    def rung_values(rung_ladder, key):
        out = []
        for box, n_cells in rung_ladder:
            for seed in seeds:
                row = next(r for r in rows
                           if r["box"] == box and r["n_cells"] == n_cells
                           and r["seed"] == seed)
                out.append(row[key])
        return out

    resolution_ladder = [(16.0, n) for n in (16, 24, 32, 48)] + (
        [(16.0, 64)] if args.with_n64 else [])
    volume_ladder = [(16.0, 32), (24.0, 48), (32.0, 64)]

    def arm_report(rung_ladder, keys=("av_tau6", "av_tau20")):
        report = {}
        for key in keys:
            vals = rung_values(rung_ladder, key)
            report[key] = {
                "ordered_values": vals,
                "successive_relative_changes": successive_relative_changes(vals),
                "stats": exploratory_stats(vals),
            }
        return report

    kpk_lock_birth = sum(
        1 for r in rows
        if r["k_peak_birth"] is not None and r["k_min"] is not None
        and abs(r["k_peak_birth"] - r["k_min"]) < 1e-9
    )
    kpk_lock_end = sum(
        1 for r in rows
        if r["k_peak_last"] is not None and r["k_min"] is not None
        and abs(r["k_peak_last"] - r["k_min"]) < 1e-9
    )

    matrix = {
        "schema": KZ_STAGE2_SCHEMA,
        "schema_version": KZ_STAGE2_SCHEMA_VERSION,
        "stage": 2,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "elapsed_s": round(time.time() - t0, 1),
        "resumed_runs": resumed,
        "ladder": [list(r) for r in ladder],
        "seeds": list(seeds),
        "labels": {
            "seeds": "exploratory_3_seed",
            "a_v": "dx-dependent (no plateau through dx=0.25); fixed-dx comparisons only",
            "topology": "raw voxel topology is UV-dependent; cross-grid comparisons use sigma=2/mu",
            "k_peak": "locking to k_min is a negative result about the measurable regime",
        },
        "rows": rows,
        "reports": {
            "resolution_arm": arm_report(resolution_ladder),
            "volume_arm": arm_report(volume_ladder),
            "volume_arm_seed_stats": {
                key: exploratory_stats(rung_values(volume_ladder, key))
                for key in ("av_tau20", "xi_birth", "k_peak_birth")
            },
            "k_peak_locks": {
                "birth_lock_count": kpk_lock_birth,
                "end_lock_count": kpk_lock_end,
                "total_rows": len(rows),
            },
            "shared_mode_birth": {
                "k": SHARED_BIRTH_K,
                "tau": MATCHED_TAU[0],
                "per_row": {r["label"]: r["birth_shared_power"] for r in rows},
            },
            "coarse_grained_topology": coarse_grained_topology_report(
                output_dir, ladder, seeds),
        },
    }
    matrix_path = os.path.join(output_dir, "stage2_matrix_summary.json")
    with open(matrix_path, "w", encoding="utf-8") as handle:
        json.dump(_jsonable(matrix), handle, indent=2, sort_keys=True,
                  allow_nan=False)
        handle.write("\n")
    print(f"stage2 matrix done: {len(rows)} rows "
          f"({resumed} resumed) in {matrix['elapsed_s']}s -> {matrix_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stage 2 KZ convergence matrix")
    parser.add_argument("--output-dir", default="reports/kz_stage2")
    parser.add_argument("--seeds", default=None, help="comma list, default 13,14,15")
    parser.add_argument("--with-n64", action="store_true",
                        help="append the N=64 contingency rung (dx=0.25)")
    parser.add_argument("--no-resume", dest="resume", action="store_false")
    parser.set_defaults(resume=True)
    return run_stage2_matrix(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
