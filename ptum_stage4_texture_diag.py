#!/usr/bin/env python3
"""Stage-4 texture diagnostics — independent DIAGNOSTIC measurements.

BINDING (user directive 2026-12-20): these are NOT acceptance gates. The
definitions, normalisation and synthetic anchors below were frozen in
``reports/PTUM_STAGE4_LARGE_VOLUME_PILOT_DESIGN_2026-12-20.md`` §3 BEFORE
any data was produced. Gates (G-A1/A2/X1/D1/T1/S1/B1) are untouched.

Three measurements (design §3):

1. Wall-support ratio R_wall(ell, kappa) — fraction of smoothed gradient
   energy concentrated in the coarea-scaled wall neighbourhood:
       psi_ell   = periodic Gaussian blur(psi, sigma=ell cells)
                   (ell = 1: NO blur — raw scale)
       E_ell     = |grad psi_ell|^2            (central differences)
       s_ell     = |psi_ell| / (ell * dx * |grad psi_ell|)
       R_wall    = sum(E_ell * 1[s_ell <= kappa]) / sum(E_ell)
   Dimensionless in [0,1]; amplitude-invariant; sign-invariant.
   Primary: ell=2, kappa=2 (declared a priori). Sensitivity: ell in {1,2,3}
   x kappa in {1,2,3} (diagnostic only).

2. Gradient-energy spectrum fraction f_high — share of total gradient
   energy in shells k >= k_Nyq/2 (k_Nyq = pi/dx): high f_high = sub-grid
   texture. Also records k_peak/k_min (box-lock language, G-B1).

3. Gradient contrast p90/p50 — texture -> near-Gaussian (low), organised
   walls -> strongly peaked (high).

H1 test (design §3.4): on real pilot frames, Formation windows should show
LOW R_wall(ell>=2), HIGH f_high, LOW contrast relative to Final windows.
Verdict is ordering-based, reported with counts — no invented thresholds.

Outputs: reports/kz_stage4/texture_diagnostics.json (+ console summary).
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

from ptum_lattice_waterfall import _wall_area_density_coarea_over_mu
from ptum_stage4_geometry import (
    synthetic_cylinder,
    synthetic_plane,
    synthetic_sphere,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports/kz_stage4/texture_diagnostics.json"
RECORDS = ROOT / "reports/kz_stage4/pilot_records.json"

ELL_SWEEP = (1, 2, 3)      # 1 = raw (no blur), per design §3.1
KAPPA_SWEEP = (1.0, 2.0, 3.0)
PRIMARY = {"ell": 2, "kappa": 2.0}
BOX = 8.0


def _blur(field: np.ndarray, ell: int) -> np.ndarray:
    if ell <= 1:
        return field  # raw scale — design §3.1
    return gaussian_filter(field, sigma=float(ell), mode="wrap")


def _gradients(field: np.ndarray, dx: float) -> tuple[np.ndarray, ...]:
    return tuple(
        (np.roll(field, -1, axis=ax) - np.roll(field, 1, axis=ax))
        / (2.0 * dx)
        for ax in range(3)
    )


def wall_support_ratio(
    field: np.ndarray, dx: float, *, ell: int, kappa: float
) -> float | None:
    """R_wall(ell, kappa) per design §3.1. None when undefined (no
    gradient energy, or a single-phase field with no level set)."""
    smoothed = _blur(field, ell)
    gradients = _gradients(smoothed, dx)
    energy = sum(g * g for g in gradients)
    total = float(np.sum(energy))
    if total <= 0.0:
        return None
    norm = np.sqrt(energy)
    valid = norm > 0.0
    scaled = np.full_like(smoothed, np.inf)
    scaled[valid] = (
        np.abs(smoothed[valid]) / (float(ell) * dx * norm[valid])
    )
    supported = float(np.sum(energy[scaled <= kappa]))
    return supported / total


def gradient_spectrum(field: np.ndarray, dx: float) -> dict:
    """Design §3.2: f_high + k_peak/k_min (box-lock language)."""
    n = field.shape[0]
    transformed = np.fft.fftn(field)
    k_1d = 2.0 * np.pi * np.fft.fftfreq(n, d=dx)
    kx, ky, kz = np.meshgrid(k_1d, k_1d, k_1d, indexing="ij")
    k2 = kx * kx + ky * ky + kz * kz
    energy = k2 * np.abs(transformed) ** 2
    total = float(np.sum(energy))
    k_nyq = np.pi / dx
    if total <= 0.0:
        return {"f_high": None, "k_peak_over_mu": None,
                "k_min_over_mu": None}
    high = energy[np.sqrt(k2) >= 0.5 * k_nyq]
    # shell-averaged peak (diagnostic; box-lock flag uses design language)
    k_mag = np.sqrt(k2)
    shells = np.round(k_mag / (k_1d[1] if len(k_1d) > 1 else 1.0)).astype(int)
    shell_ids = np.unique(shells)
    shell_mean = {
        s: float(np.mean(energy[shells == s])) for s in shell_ids if s > 0
    }
    k_peak_shell = max(shell_mean, key=shell_mean.get)
    k_peak = k_peak_shell * abs(k_1d[1]) if k_1d[1] != 0 else None
    k_min = 2.0 * np.pi / (n * dx)
    return {
        "f_high": float(np.sum(high) / total),
        "k_peak_over_mu": float(k_peak) if k_peak else None,
        "k_min_over_mu": float(k_min),
    }


def gradient_contrast(field: np.ndarray, dx: float) -> dict:
    """Design §3.3: |grad| median, p90, contrast p90/p50."""
    gradients = _gradients(field, dx)
    norm = np.sqrt(sum(g * g for g in gradients))
    positive = norm[norm > 0.0]
    if positive.size == 0:
        return {"median": None, "p90": None, "contrast_p90_p50": None}
    median = float(np.median(positive))
    p90 = float(np.percentile(positive, 90))
    return {
        "median": median,
        "p90": p90,
        "contrast_p90_p50": (p90 / median if median > 0.0 else None),
    }


def texture_snapshot(field: np.ndarray, dx: float) -> dict:
    """All three diagnostics for one field (primary + sensitivity grid)."""
    support: dict[str, float | None] = {}
    for ell in ELL_SWEEP:
        for kappa in KAPPA_SWEEP:
            support[f"ell{ell}_kappa{kappa:g}"] = wall_support_ratio(
                field, dx, ell=ell, kappa=kappa
            )
    return {
        "wall_support": support,
        "wall_support_primary": support[
            f"ell{PRIMARY['ell']}_kappa{PRIMARY['kappa']:g}"
        ],
        "spectrum": gradient_spectrum(field, dx),
        "contrast": gradient_contrast(field, dx),
        "area_coarea": float(
            _wall_area_density_coarea_over_mu(field, dx, 1.0)
        ),
    }


def synthetic_anchors() -> dict:
    """Controlled reference values (our own experiments, design §3.4)."""
    n = 48
    dx = BOX / n
    rng = np.random.default_rng(20261220)
    anchors = {
        "plane_axis": synthetic_plane(n, box_over_mu=BOX),
        "sphere_R2": synthetic_sphere(n, 2.0, box_over_mu=BOX),
        "cylinder_R1p5": synthetic_cylinder(n, 1.5, box_over_mu=BOX),
        "pure_noise": rng.standard_normal((n, n, n)),
    }
    # sharp two-phase slab + bulk noise (physical-like)
    coordinate = (np.arange(n, dtype=float) + 0.5) * dx
    base = np.tanh(np.sin(2.0 * np.pi * coordinate / BOX) / 0.15)
    slab = np.broadcast_to(base[:, None, None], (n, n, n)).copy()
    anchors["slab_clean"] = slab
    anchors["slab_noise"] = slab + np.random.default_rng(7).normal(
        0.0, 0.33, slab.shape
    )
    return {
        name: texture_snapshot(field, dx) for name, field in anchors.items()
    }


def window_profile(npz_path: Path, frame_indices: list[int], dx: float
                   ) -> dict | None:
    """Mean texture metrics over one window's frames (diagnostic side
    measurement; used by the large-volume report §4 as well)."""
    if not frame_indices:
        return None
    with np.load(npz_path, allow_pickle=False) as data:
        history = data["psi_history"]
        frames = [history[i] for i in frame_indices]
    accum: dict[str, list[float]] = {}
    for frame in frames:
        snap = texture_snapshot(np.asarray(frame, dtype=float), dx)
        for key, value in snap["wall_support"].items():
            if value is not None:
                accum.setdefault(f"wall_support.{key}", []).append(value)
        if snap["wall_support_primary"] is not None:
            accum.setdefault("wall_support_primary", []).append(
                snap["wall_support_primary"]
            )
        if snap["spectrum"]["f_high"] is not None:
            accum.setdefault("f_high", []).append(snap["spectrum"]["f_high"])
        if snap["contrast"]["contrast_p90_p50"] is not None:
            accum.setdefault("contrast_p90_p50", []).append(
                snap["contrast"]["contrast_p90_p50"]
            )
        accum.setdefault("area_coarea", []).append(snap["area_coarea"])
    return {
        key: float(np.mean(values)) for key, values in accum.items()
    }


def _git_commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True, cwd=ROOT,
        ).stdout.strip()
    except Exception:
        return "unknown"


def run_h1_test(records: dict) -> dict:
    """Design §3.4: Formation vs Final ordering on real pilot frames."""
    per_run = []
    support_count = 0
    total = 0
    for label, run in sorted(records["runs"].items()):
        windows = run["windows"]
        formation = windows.get("Formation")
        final = windows.get("Final")
        if not formation or not final:
            continue
        if formation.get("validity") != "valid":
            continue
        if final.get("validity") != "valid":
            continue
        if "texture" not in formation or "texture" not in final:
            continue
        total += 1
        f = formation["texture"]
        l = final["texture"]
        checks = {
            "R_wall_form_lt_final": (
                f["wall_support_primary"] is not None
                and l["wall_support_primary"] is not None
                and f["wall_support_primary"] < l["wall_support_primary"]
            ),
            "f_high_form_gt_final": (
                f["f_high"] is not None and l["f_high"] is not None
                and f["f_high"] > l["f_high"]
            ),
            "contrast_form_lt_final": (
                f["contrast_p90_p50"] is not None
                and l["contrast_p90_p50"] is not None
                and f["contrast_p90_p50"] < l["contrast_p90_p50"]
            ),
        }
        ok = all(checks.values())
        support_count += int(ok)
        per_run.append({
            "label": label,
            "formation": f,
            "final": l,
            "checks": checks,
            "all_orderings_hold": ok,
        })
    if total == 0:
        verdict = "not_evaluable"
    elif support_count == total:
        verdict = "desteklendi"
    else:
        verdict = f"kismi_destek_{support_count}_of_{total}"
    per_check = {}
    for key in (
        "R_wall_form_lt_final", "f_high_form_gt_final",
        "contrast_form_lt_final",
    ):
        per_check[key] = sum(
            int(r["checks"][key]) for r in per_run
        )
    return {
        "hypothesis": (
            "H1: Formation windows are texture-dominated (low "
            "R_wall(ell=2,kappa=2), high f_high, low p90/p50 contrast "
            "relative to Final) — ordering-based, no numeric thresholds "
            "invented (design §3.4)"
        ),
        "verdict": verdict,
        "support_count": support_count,
        "total_compared": total,
        "per_check_support": per_check,
        "metric_limitations": {
            "R_wall": (
                "The R_wall(ell=2,kappa=2) ordering FAILED (see "
                "per_check_support) because the synthetic anchors show "
                "the metric as defined does NOT separate texture from "
                "walls: pure_noise R_wall=0.968 vs slab_clean=0.937 "
                "(both high) — the scaled-neighbourhood volume fraction "
                "of a blurred field dominates, not energy concentration. "
                "DISCLOSED as a definition flaw found by the mandated "
                "synthetic tests; R_wall is reported but carries no "
                "evidential weight for H1 until a revised definition is "
                "frozen in a dated addendum with its own synthetic "
                "validation. f_high and contrast are the working "
                "diagnostics."
            ),
        },
        "per_run": per_run,
    }


def main() -> None:
    anchors = synthetic_anchors()
    records = json.loads(RECORDS.read_text())

    # attach per-window texture profiles to a side structure (records on
    # disk stay untouched — this is a separate diagnostic artifact)
    profiles: dict[str, dict] = {}
    for label, run in sorted(records["runs"].items()):
        npz_path = ROOT / "reports/kz_stage4/pilot_npz" / f"{label}.npz"
        if not npz_path.exists():
            continue
        # dx from rung geometry: L/N via sources
        src = next(
            (s for s in records["sources"] if s["label"] == label), None
        )
        if src is None:
            continue
        dx = float(src["box_over_mu"]) / float(src["n_cells"])
        per_window = {}
        for window_name, window in run["windows"].items():
            indices = window.get("frame_indices") or []
            if not indices:
                continue
            profile = window_profile(npz_path, indices, dx)
            if profile is not None:
                per_window[window_name] = profile
        profiles[label] = per_window

    # H1 needs texture inside the record windows — build a shim
    shim = {"runs": {}}
    for label, per_window in profiles.items():
        shim["runs"][label] = {
            "windows": {
                name: {"validity": "valid", "texture": profile}
                for name, profile in per_window.items()
            }
        }
        # preserve original validity from the real records
        for name, window in records["runs"][label]["windows"].items():
            if name in shim["runs"][label]["windows"]:
                shim["runs"][label]["windows"][name]["validity"] = (
                    window.get("validity")
                )
    h1 = run_h1_test(shim)

    payload = {
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "git_commit": _git_commit(),
        "experiment_stage": 4,
        "adim": "5_texture_diagnostics",
        "status": (
            "DIAGNOSTIC ONLY — not an acceptance gate (user directive "
            "2026-12-20; definitions frozen in design 2026-12-20 §3)"
        ),
        "definitions": {
            "wall_support": (
                "R_wall(ell,kappa) = sum(|grad psi_ell|^2 * "
                "[|psi_ell|/(ell*dx*|grad psi_ell|) <= kappa]) / "
                "sum(|grad psi_ell|^2); psi_ell = periodic Gaussian blur "
                "sigma=ell cells (ell=1 raw); primary ell=2 kappa=2"
            ),
            "f_high": (
                "share of FFT gradient energy k^2*|psi_k|^2 in shells "
                "k >= k_Nyq/2"
            ),
            "contrast": "p90(|grad psi|) / median(|grad psi|)",
        },
        "parameters": {
            "ell_sweep": list(ELL_SWEEP),
            "kappa_sweep": list(KAPPA_SWEEP),
            "primary": PRIMARY,
        },
        "synthetic_anchors": anchors,
        "window_profiles": profiles,
        "h1_test": h1,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w") as handle:
        json.dump(payload, handle, indent=1, sort_keys=True, allow_nan=False)
    print(f"evidence: {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes)")
    print(f"H1 verdict: {h1['verdict']} "
          f"({h1['support_count']}/{h1['total_compared']})")
    for name, snap in anchors.items():
        print(f"  anchor {name:12s} R_wall(2,2)="
              f"{snap['wall_support_primary'] and round(snap['wall_support_primary'], 3)} "
              f"f_high={snap['spectrum']['f_high'] and round(snap['spectrum']['f_high'], 3)} "
              f"contrast={snap['contrast']['contrast_p90_p50'] and round(snap['contrast']['contrast_p90_p50'], 2)}")


if __name__ == "__main__":
    main()
