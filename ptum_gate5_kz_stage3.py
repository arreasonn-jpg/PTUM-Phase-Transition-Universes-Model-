"""Stage 3 — bias (ΔV) scan over the KZ network.

Rebuilt 2026-12-18 after a workspace reset, WITH the user's four
decisions and two scientific assurances (2026-12-18) baked in:

Control-role separation (binding for every artifact):
  * B0–B4        → ``cosmological_bias_regime`` (the real experiment;
                    probe shows NO measurable annihilation in-window —
                    this null and its explanation is the actual exam);
  * PC17         → ``spinodal_threshold_control`` — a threshold probe
                    whose outcome must be MEASURED, never assumed;
  * PC100        → ``mechanism_positive_control`` — proves the bias
                    machinery works (ψ spinodal annihilation with the
                    Φ barrier intact); it is NOT a Gate-5 result;
  * Gate 5       → remains NOT_MET regardless of PC100.

Run order (user): A (15 paired) → checkpoint → APC (12) → checkpoint →
B (12); no group starts until zero-bias control / PC behaviour are
verified.  CLI: exactly one of ``--groups A`` / ``APC`` / ``B`` per invocation
(run order A -> APC -> B, machine-verified prior checkpoints); source snapshots are
saved as NPZ and reused across groups; ``stage3_matrix_summary.json`` is
merged across invocations.

τ_ann has ≥3 independent definitions (A/V is not continuum-converged):
  tau_ann_av50, tau_ann_av10 (A/V thresholds), tau_ann_f10 (sign-fraction
  threshold), plus tau_ann_neg0 (coarse-grained negative-phase extinction).

Verified conversions (code-level, 2026-12-18):
  * eps -> bias_over_mu3 = eps/mu^3          (ptum_twofield_lattice L101-104)
  * s-unit force = eps/(mu^2 psi_0)           (bias_force, L104)
  * DeltaV = 2 eps vev                        (ptum_domain_wall_bias L70;
    v = vev = 3.1622776601683793e13 GeV reproduces audit ΔV_min to its
    0.11% internal spread — user-approved reading of "ΔV = 2εv")
  * H_ann = DeltaV / sigma                    (L74; ξ=1 bare-tension label)
  * eps_dom,min = 7.856523459032295e28 GeV^3  (audit measured_16cube row)

Probe evidence (2026-12-18, L16 N16 seed 11): B0–B4 and even 1e-2 μ³
produce no A/V/f change over 25 τ (R_A = 1.000000); annihilation needs
the tilted-well spinodal F ≳ F_c ≈ 0.77 ⇔ eps_over_mu3 ≳ 17; PC100
annihilates (f 0.59 → 0.012, A/V 0.156 → 0.012 in ~10 τ) while
|eps|/eps_max(Φ) = 0.955 < 1 (Φ barrier intact — mechanism control).
Cross-history A/V differs 16–42% → same-source pairing is mandatory.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from ptum_gate5_kz_stage1 import (
    kz_initial_conditions,
    post_formation_scale_report,
)
from ptum_gate5_kz_stage2 import (
    exploratory_stats,
    protocol_fingerprint,
)
from ptum_network_diagnostics import _periodic_component_stats
from ptum_wall_annihilation import _cusp_epsilon_max_over_mu3
from ptum_task1_simulation import PTUMParameters
from ptum_twofield_lattice import run_twofield_lattice_waterfall

# ---------------------------------------------------------------- constants
EPS_DOM_MIN = 7.856523459032295e28      # GeV^3, audit measured_16cube row
VEV_GEV = 31622776601683.793            # GeV, audit primary row
SIGMA_MEASURED = 9.395999999999952e39   # GeV^3, audit measured_16cube row
MU_GEV = 1410673597966.5815
PSI0_GEV = 31622776601683.793

TAU_SWITCH = 15.0   # post-formation (tau_form ~ 12.5), window 15->40 = 25 tau
TAU_END = 40.0      # parity with Stage-2 tau_max
DT_OUT = 0.25       # output grid spacing for all groups

# cosmological scan levels: multiplier x eps_dom,min
BIAS_LEVELS: dict[str, float] = {
    "B0": 0.0, "B1": 0.5, "B2": 1.0, "B3": 2.0, "B4": 10.0,
}
# threshold / positive-control levels in eps_over_mu3
POSITIVE_CONTROL: dict[str, float] = {"PC17": 17.0, "PC100": 100.0}
# Experiment B subset (approved): formation-independence + misread guard
B_LEVELS: tuple[str, ...] = ("B0", "B2", "B4", "PC100")

# Control-role separation (user decision 2026-12-18)
LEVEL_ROLES: dict[str, str] = {
    **{k: "cosmological_bias_regime" for k in BIAS_LEVELS},
    "PC17": "spinodal_threshold_control",
    "PC100": "mechanism_positive_control",
}
GATE5_STATUS = "NOT_MET"   # PC100 success does not change this

REFERENCE_LADDER = ((24, 48), (24, 36))   # dx 0.5 (reference), dx 0.667


# ---------------------------------------------------------------- conversions
def level_eps(name: str) -> float:
    """GeV^3 bias amplitude of a named level."""
    if name in BIAS_LEVELS:
        return BIAS_LEVELS[name] * EPS_DOM_MIN
    if name in POSITIVE_CONTROL:
        return POSITIVE_CONTROL[name] * MU_GEV**3
    raise KeyError(name)


def eps_to_bias_over_mu3(eps: float) -> float:
    """Lattice entry: dimensionless eps/mu^3 (module multiplies back by mu^3)."""
    return float(eps) / MU_GEV**3


def delta_v(eps: float) -> float:
    """DeltaV = 2 eps vev  [GeV^4] (audit identity, v = vev)."""
    return 2.0 * float(eps) * VEV_GEV


def h_ann_reference(eps: float) -> float:
    """H_ann = DeltaV/sigma, xi=1 bare-tension reference [GeV]."""
    return delta_v(eps) / SIGMA_MEASURED


def level_table() -> dict[str, dict[str, object]]:
    rows: dict[str, dict[str, object]] = {}
    for name in (*BIAS_LEVELS, *POSITIVE_CONTROL):
        eps = level_eps(name)
        rows[name] = {
            "eps_GeV3": eps,
            "eps_over_mu3": eps_to_bias_over_mu3(eps),
            "delta_v_GeV4": delta_v(eps),
            "h_ann_xi1_GeV": h_ann_reference(eps),
            "s_force": eps / (MU_GEV**2 * PSI0_GEV),
            "role": LEVEL_ROLES[name],
        }
    return rows


# ---------------------------------------------------------------- snapshots
def _protocol_fp(*, parameters: dict, method: str, policy: dict) -> str:
    """Stage-2 fingerprint API: one summary-shaped dict."""
    return protocol_fingerprint(
        {"parameters": parameters, "solver": {"method": method}, "policy": policy}
    )


def make_source_snapshot(
    params: PTUMParameters, n_cells: int, box_over_mu: float, seed: int,
    tau_switch: float = TAU_SWITCH,
) -> dict[str, object]:
    """Bias-free formation run; returns the full phase space at tau_switch."""
    ic = kz_initial_conditions(params, n_cells=n_cells, box_size_over_mu=box_over_mu, seed=seed)
    n_out = int(round(tau_switch / DT_OUT)) + 1
    res = run_twofield_lattice_waterfall(
        params,
        Phi_initial=ic["Phi"], Phi_dot_initial=ic["Phi_dot"],
        psi_initial=ic["psi"], psi_dot_initial=ic["psi_dot"],
        box_size_over_mu=box_over_mu, tau_span=(0.0, float(tau_switch)),
        n_output_points=n_out, rtol=1e-7, atol=1e-9, bias_over_mu3=0.0,
    )
    snap: dict[str, object] = {k: np.array(res[k][-1], dtype=np.float64)
                               for k in ("Phi", "Phi_dot", "psi", "psi_dot")}
    snap["tau_switch"] = float(tau_switch)
    snap["seed"] = int(seed)
    snap["n_cells"] = int(n_cells)
    snap["box_over_mu"] = float(box_over_mu)
    snap["fingerprint"] = _protocol_fp(
        parameters={"V0": float(params.V0), "tau_switch": float(tau_switch),
                    "rtol": 1e-7, "atol": 1e-9, "dt_out": DT_OUT},
        method=str(res.get("method", "RK45")),
        policy={"label": "kz_formation_source_stage3", "bias_applied": False,
                "quench_source": "kz_initial_conditions"},
    )
    snap["av_switch"] = float(res["wall_area_density_over_mu"][-1])
    return snap


def save_source_snapshot(snap: dict[str, object], path: Path) -> None:
    np.savez_compressed(
        path,
        **{k: np.asarray(snap[k], dtype=np.float64)
           for k in ("Phi", "Phi_dot", "psi", "psi_dot")},
        tau_switch=np.float64(snap["tau_switch"]),
        seed=np.int64(snap["seed"]),
        n_cells=np.int64(snap["n_cells"]),
        box_over_mu=np.float64(snap["box_over_mu"]),
        av_switch=np.float64(snap["av_switch"]),
        fingerprint=np.str_(str(snap["fingerprint"])),
    )


def load_source_snapshot(path: Path) -> dict[str, object]:
    npz = np.load(path)
    snap: dict[str, object] = {k: np.array(npz[k], dtype=np.float64)
                               for k in ("Phi", "Phi_dot", "psi", "psi_dot")}
    snap["tau_switch"] = float(npz["tau_switch"])
    snap["seed"] = int(npz["seed"])
    snap["n_cells"] = int(npz["n_cells"])
    snap["box_over_mu"] = float(npz["box_over_mu"])
    snap["av_switch"] = float(npz["av_switch"])
    snap["fingerprint"] = str(npz["fingerprint"])
    return snap


def snapshot_hash(snap: dict[str, object]) -> str:
    """Content hash of the phase-space arrays (matched-IC identity check)."""
    import hashlib
    h = hashlib.sha256()
    for key in ("Phi", "Phi_dot", "psi", "psi_dot"):
        h.update(np.ascontiguousarray(snap[key], dtype=np.float64).tobytes())
    return h.hexdigest()[:16]


# ---------------------------------------------------------------- arm runner
def run_arm(
    snap: dict[str, object], level: str, *,
    tau_end: float = TAU_END, group: str = "A",
) -> dict[str, object]:
    """Continue one level from the shared snapshot (groups A / APC)."""
    eps = level_eps(level)
    tau0 = float(snap["tau_switch"])
    n_out = int(round((float(tau_end) - tau0) / DT_OUT)) + 1
    res = run_twofield_lattice_waterfall(
        PTUMParameters(V0=1.0e60),
        Phi_initial=snap["Phi"], Phi_dot_initial=snap["Phi_dot"],
        psi_initial=snap["psi"], psi_dot_initial=snap["psi_dot"],
        box_size_over_mu=float(snap["box_over_mu"]),
        tau_span=(tau0, float(tau_end)),
        n_output_points=n_out, rtol=1e-7, atol=1e-9,
        bias_over_mu3=eps_to_bias_over_mu3(eps),
    )
    return _arm_metrics(res, level=level, group=group, eps=eps,
                        seed=int(snap["seed"]), n_cells=int(snap["n_cells"]),
                        box_over_mu=float(snap["box_over_mu"]),
                        source_fingerprint=str(snap["fingerprint"]))


def run_quench_arm(
    params: PTUMParameters, n_cells: int, box_over_mu: float, seed: int,
    level: str, *, tau_end: float = TAU_END,
) -> dict[str, object]:
    """Experiment B: bias active from quench start (never merged with A)."""
    ic = kz_initial_conditions(params, n_cells=n_cells, box_size_over_mu=box_over_mu, seed=seed)
    eps = level_eps(level)
    n_out = int(round(float(tau_end) / DT_OUT)) + 1
    res = run_twofield_lattice_waterfall(
        params,
        Phi_initial=ic["Phi"], Phi_dot_initial=ic["Phi_dot"],
        psi_initial=ic["psi"], psi_dot_initial=ic["psi_dot"],
        box_size_over_mu=box_over_mu, tau_span=(0.0, float(tau_end)),
        n_output_points=n_out, rtol=1e-7, atol=1e-9,
        bias_over_mu3=eps_to_bias_over_mu3(eps),
    )
    return _arm_metrics(res, level=level, group="B", eps=eps, seed=seed,
                        n_cells=n_cells, box_over_mu=box_over_mu,
                        source_fingerprint="from_quench")


def _baseline_index(tau: np.ndarray, av: np.ndarray, group: str) -> int:
    """A/V baseline for annihilation ratios: switch point for A/APC;
    the same physical epoch (tau = TAU_SWITCH) for B — a peak baseline
    would let ordinary coarsening masquerade as annihilation (caught in
    the first B run of 2026-12-18)."""
    del av  # baseline is epoch-based, not value-based
    if group != "B":
        return 0
    return int(np.argmin(np.abs(tau - TAU_SWITCH)))


def _arm_metrics(res: dict[str, object], *, level: str, group: str, eps: float,
                 seed: int, n_cells: int, box_over_mu: float,
                 source_fingerprint: str) -> dict[str, object]:
    tau = np.asarray(res["tau"], float)
    av = np.asarray(res["wall_area_density_over_mu"], float)
    psi = np.asarray(res["psi"], float)
    frac_neg = np.mean(psi < 0.0, axis=tuple(range(1, psi.ndim)))

    # barrier-intact check: |eps| < eps_max(Phi(t)) (old plan constraint)
    eps_over = eps_to_bias_over_mu3(eps)
    barrier_params = PTUMParameters(V0=1.0e60)
    barrier_ratios = []
    for phi_mean in np.asarray(res["Phi_mean"], float):
        emax = _cusp_epsilon_max_over_mu3(barrier_params, float(phi_mean))
        if emax > 0.0:
            barrier_ratios.append(eps_over / emax)
    barrier_ratio_max = max(barrier_ratios) if barrier_ratios else None

    # module-native residuals (rho itself changes physically with expansion)
    e_cont = float(res["max_abs_continuity_residual_relative"])
    e_cont_int = float(res["integrated_continuity_residual_relative"])
    e_rhs = float(res["max_abs_rhs_energy_balance_residual_relative"])
    bound = float(np.max(np.abs(np.asarray(res["Phi"], float))))

    from scipy.ndimage import gaussian_filter
    # sigma = 2/mu in pixels: dx = box/n  =>  sigma_px = 2 n / box
    sigma_px = 2.0 * n_cells / box_over_mu
    neg_components = []
    for i in range(0, len(tau), 4):   # every 4th snapshot (1 tau) is enough
        sm = gaussian_filter(psi[i], sigma=sigma_px, mode="wrap")
        neg_components.append(int(_periodic_component_stats(np.asarray(sm < 0.0, np.float32))[0]))
    neg_tau = tau[::4]

    ann = annihilation_times(tau, av, frac_neg, neg_tau,
                             np.asarray(neg_components, float),
                             av_switch_index=_baseline_index(tau, av, group))
    try:
        scale = post_formation_scale_report(
            res, box_size_over_mu=float(box_over_mu),
            start_tau=(10.0 if group == "B" else float(tau[0])),
        )
    except (ValueError, KeyError, IndexError) as exc:
        # Expected data-insufficiency only (e.g. no settled epoch inside
        # the window). Anything else — a real bug — propagates loudly.
        scale = {"available": False,
                 "reason": f"{type(exc).__name__}: {exc}"}
    return {
        "group": group, "level": level, "role": LEVEL_ROLES[level], "seed": seed,
        "n_cells": int(n_cells), "box_over_mu": float(box_over_mu),
        "dx": float(box_over_mu / n_cells),
        "eps_GeV3": float(eps), "eps_over_mu3": eps_to_bias_over_mu3(eps),
        "delta_v_GeV4": delta_v(eps), "h_ann_xi1_GeV": h_ann_reference(eps),
        "tau_switch": float(tau[0]), "tau_end": float(tau[-1]),
        "av_final": float(av[-1]), "f_neg_final": float(frac_neg[-1]),
        "continuity_resid_max": e_cont,
        "continuity_resid_integrated": e_cont_int,
        "rhs_balance_resid_max": e_rhs,
        "phi_bound_max": bound,
        "barrier_ratio_max": barrier_ratio_max,
        "barrier_intact": (bool(barrier_ratio_max < 1.0)
                           if barrier_ratio_max is not None else None),
        "success": bool(res["success"]), "source_fingerprint": source_fingerprint,
        "method": str(res.get("method", "")),
        "xi_over_mu": scale.get("xi_over_mu"),
        "k_peak_over_mu_mean": scale.get("k_peak_over_mu_mean"),
        "k_peak_over_mu_last": scale.get("k_peak_over_mu_last"),
        "scale_report_available": bool(scale.get("available", False)),
        "gate5_status": GATE5_STATUS,
        **ann,
        "_tau": tau, "_av": av, "_f": frac_neg,
    }


def annihilation_times(
    tau: np.ndarray, av: np.ndarray, f_neg: np.ndarray,
    neg_tau: np.ndarray, neg_components: np.ndarray,
    av_switch_index: int = 0,
) -> dict[str, object]:
    """Realized annihilation times; None when not annihilated in-window.

    ≥3 independent definitions (A/V is not continuum-converged, so no
    single threshold may decide):
      tau_ann_av50 / tau_ann_av10 — A/V falls to 50% / 10% of baseline;
      tau_ann_f10                — sign fraction falls to 10% of baseline;
      tau_ann_neg0               — coarse-grained negative phase extinct.
    """
    av0 = float(av[av_switch_index])
    f0 = float(f_neg[av_switch_index])
    tau_start = float(tau[av_switch_index])

    def first_le(arr, t, thr):
        # Post-baseline only: pre-switch coarsening is NOT annihilation
        # (a B-group run already coarsened before tau_start).
        mask = t >= tau_start - 1.0e-9
        hit = np.where(mask & (arr <= thr))[0]
        return float(t[hit[0]]) if hit.size else None

    out: dict[str, object] = {
        "tau_ann_av50": first_le(av, tau, 0.5 * av0),
        "tau_ann_av10": first_le(av, tau, 0.1 * av0),
        "tau_ann_av01": first_le(av, tau, 0.01 * av0),
        "tau_ann_f10": first_le(f_neg, tau, 0.1 * f0) if f0 > 0.0 else None,
        "tau_ann_neg0": None,
        "annihilated_in_window": False,
    }
    # neg0 = FIRST epoch where BOTH hold on the sigma=2/mu coarse grain:
    # no negative components AND f < 0.005 — simultaneous, post-baseline.
    # Operational: microscopic components may survive below the coarse grain.
    if neg_tau.size:
        f_on_neg = np.interp(neg_tau, tau, f_neg)
        valid = (neg_components <= 0) & (f_on_neg < 0.005) & (neg_tau >= tau_start - 1.0e-9)
        hit = np.flatnonzero(valid)
        if hit.size:
            out["tau_ann_neg0"] = float(neg_tau[hit[0]])
            out["annihilated_in_window"] = True
    return out


# ---------------------------------------------------------------- R_A pairs
def paired_r_a(arms: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    """R_A(tau, eps) = (A/V)_eps / (A/V)_B0 within the same source pair."""
    base = next(a for a in arms if a["level"] == "B0" and a["group"] == "A")
    curves = {}
    for a in arms:
        if a["group"] != "A" or a["level"] == "B0":
            continue
        if a["seed"] != base["seed"] or a["n_cells"] != base["n_cells"]:
            continue
        curves[f"{a['level']}_s{a['seed']}_n{a['n_cells']}"] = {
            "tau": np.asarray(a["_tau"]).tolist(),
            "r_a": (np.asarray(a["_av"]) / np.asarray(base["_av"])).tolist(),
        }
    return curves


# ---------------------------------------------------------------- matrix
def _merge_summary(existing: dict[str, object] | None,
                   fresh: dict[str, object]) -> dict[str, object]:
    if existing is None:
        return fresh
    merged = dict(existing)
    old_runs = {(r["group"], r["level"], r["seed"], r["n_cells"])
                for r in merged.get("runs", [])}
    runs = [r for r in merged.get("runs", [])]
    for r in fresh.get("runs", []):
        key = (r["group"], r["level"], r["seed"], r["n_cells"])
        if key in old_runs:
            runs = [x for x in runs
                    if (x["group"], x["level"], x["seed"], x["n_cells"]) != key]
        runs.append(r)
    merged["runs"] = runs
    curves = dict(merged.get("r_a_curves", {}))
    curves.update(fresh.get("r_a_curves", {}))
    merged["r_a_curves"] = curves
    merged["levels"] = fresh.get("levels", merged.get("levels"))
    merged["labels"] = fresh.get("labels", merged.get("labels"))
    merged["acceptance_notes"] = fresh.get(
        "acceptance_notes", merged.get("acceptance_notes"))
    merged["groups_completed"] = sorted(
        {r["group"] for r in runs})
    merged["elapsed_s_total"] = float(merged.get("elapsed_s_total", 0.0)) + float(
        fresh.get("elapsed_s", 0.0))
    merged["created_at"] = fresh.get("created_at", merged.get("created_at"))
    return merged


def validate_stage3_checkpoint(
    existing: dict[str, Any] | None,
    group: str,
    seeds: tuple[int, ...],
    reference_only: bool,
) -> list[str]:
    """Fail-closed ordering gate: prior groups must be complete and clean.

    Run order is A -> APC -> B (user-approved, machine-enforced). This
    validator is the only path that may authorise APC/B: it requires the
    prior groups' rows in the merged matrix summary with ``success`` and
    residuals within the acceptance bound (1e-8). Never bypass it.
    """
    ladder = REFERENCE_LADDER if not reference_only else (REFERENCE_LADDER[0],)
    cosmo_levels = tuple(BIAS_LEVELS)
    expected: set[tuple[str, str, int, int]] = set()
    for box, n_cells in ladder:
        for seed in seeds:
            a_levels = (cosmo_levels if (box, n_cells) == REFERENCE_LADDER[0]
                        else ("B0", "B2"))
            for level in a_levels:
                expected.add(("A", level, seed, int(n_cells)))
            for level in POSITIVE_CONTROL:
                expected.add(("APC", level, seed, int(n_cells)))
    for seed in seeds:
        for level in B_LEVELS:
            expected.add(("B", level, seed, int(REFERENCE_LADDER[0][1])))
    required_groups = {"A"} if group == "APC" else {"A", "APC"} if group == "B" else set()
    prior = {(str(r.get("group")), str(r.get("level")), int(r.get("seed")),
              int(r.get("n_cells")))
             for r in (existing or {}).get("runs", [])
             if r.get("group") in required_groups}
    missing = sorted(required for required in expected
                     if required[0] in required_groups and required not in prior)
    if missing:
        return [f"missing prior checkpoint rows: {missing[:6]}"
                + (" …" if len(missing) > 6 else "")]
    bad = []
    for r in (existing or {}).get("runs", []):
        key = (str(r.get("group")), str(r.get("level")))
        if key[0] not in required_groups:
            continue
        if not r.get("success", False):
            bad.append(f"{key} success=False")
        for field in ("continuity_resid_max", "rhs_balance_resid_max"):
            value = r.get(field)
            if value is None or not np.isfinite(float(value)) or float(value) > 1e-8:
                bad.append(f"{key} {field}={value!r} > 1e-8")
    return bad


def stage3_matrix(args: argparse.Namespace) -> int:
    out_dir = Path(args.output_dir); out_dir.mkdir(parents=True, exist_ok=True)
    requested = {g.strip().upper() for g in str(args.groups).split(",") if g.strip()}
    valid = {"A", "APC", "B"}
    if not requested <= valid:
        raise SystemExit(f"unknown groups {requested - valid}; choose from {valid}")
    if len(requested) != 1:
        raise SystemExit(
            "stage3 requires exactly one group per invocation "
            "(A, APC or B); the ordering checkpoint gates A->APC->B and "
            "may not be bypassed with --groups A,APC,B")
    group = next(iter(requested))
    summary_path = out_dir / "stage3_matrix_summary.json"
    existing = json.loads(summary_path.read_text()) if summary_path.exists() else None
    if group in ("APC", "B"):
        seeds = ((11, 12, 13) if args.seeds is None
                 else tuple(int(s) for s in str(args.seeds).split(",")))
        problems = validate_stage3_checkpoint(
            existing, group, seeds, reference_only=bool(args.reference_only))
        if problems:
            raise SystemExit(
                f"checkpoint validation failed for group {group}: "
                + "; ".join(problems))
    params = PTUMParameters(V0=1.0e60)
    seeds = (11, 12, 13) if args.seeds is None else tuple(int(s) for s in args.seeds.split(","))
    ladder = REFERENCE_LADDER if not args.reference_only else (REFERENCE_LADDER[0],)
    t0 = time.time()
    index: list[dict[str, object]] = []
    arms_by_key: dict[tuple, dict[str, object]] = {}

    def emit(group: str, level: str, seed: int, n_cells: int, box: float,
             arm: dict[str, object]) -> None:
        payload = {k: v for k, v in arm.items() if not k.startswith("_")}
        fp = _protocol_fp(
            parameters={"V0": 1.0e60, "tau_switch": TAU_SWITCH,
                        "tau_end": TAU_END, "rtol": 1e-7, "atol": 1e-9,
                        "dt_out": DT_OUT},
            method=str(payload.get("method", "")),
            policy={"label": ("bias_scan_stage3_quench" if group == "B"
                              else "bias_scan_stage3_from_snapshot"),
                    "bias_applied": True,
                    "quench_source": ("kz_initial_conditions" if group == "B"
                                      else "shared_snapshot:" + str(payload["source_fingerprint"]))},
        )
        payload["protocol_fingerprint"] = fp
        path = out_dir / f"{group}_{level}_s{seed}_n{n_cells}"
        np.savez_compressed(
            path.with_suffix(".npz"),
            tau=np.asarray(arm["_tau"], np.float32),
            av=np.asarray(arm["_av"], np.float32),
            f_neg=np.asarray(arm["_f"], np.float32),
        )
        path.with_suffix(".summary.json").write_text(json.dumps(payload, indent=2, default=float))
        index.append(payload)
        arms_by_key[(group, level, seed, n_cells)] = arm
        print(f"  done {group} {level} s{seed} n{n_cells}  role={payload['role']} "
              f"av_f={payload['av_final']:.4f} f_f={payload['f_neg_final']:.4f} "
              f"ann50={payload['tau_ann_av50']} annf={payload['tau_ann_f10']}",
              flush=True)

    cosmo_levels = tuple(BIAS_LEVELS)
    for box, n_cells in ladder:          # ladder entries are (box, n_cells)
        for seed in seeds:
            # shared source per (seed, resolution): reuse across groups
            src_path = out_dir / f"source_s{seed}_n{n_cells}.npz"
            if src_path.exists():
                snap = load_source_snapshot(src_path)
                print(f"  source reuse {src_path.name} fp={snap['fingerprint']}", flush=True)
            else:
                snap = make_source_snapshot(params, n_cells, box, seed)
                save_source_snapshot(snap, src_path)
                print(f"  source built {src_path.name} fp={snap['fingerprint']}", flush=True)
            if "A" in requested:
                # reference rung: full 5-level scan; extra resolution:
                # B0+B2 controls only (approved design)
                a_levels = (cosmo_levels if (box, n_cells) == REFERENCE_LADDER[0]
                            else ("B0", "B2"))
                for level in a_levels:
                    emit("A", level, seed, n_cells, box, run_arm(snap, level))
            if "APC" in requested:
                for level in POSITIVE_CONTROL:
                    emit("APC", level, seed, n_cells, box,
                         run_arm(snap, level, group="APC"))
        if "B" in requested and (box, n_cells) == REFERENCE_LADDER[0]:
            for seed in seeds:
                for level in B_LEVELS:
                    emit("B", level, seed, n_cells, box,
                         run_quench_arm(params, n_cells, box, seed, level))

    # paired R_A curves (reference resolution, per seed) — only when A ran
    ref_n = REFERENCE_LADDER[0][1]   # n_cells of the reference rung
    r_a: dict[str, object] = {}
    for seed in seeds:
        pair = [arms_by_key[k] for k in arms_by_key
                if k[0] == "A" and k[2] == seed and k[3] == ref_n]
        if pair:
            r_a.update({f"s{seed}_{k}": v for k, v in paired_r_a(pair).items()})

    # checkpoint line per group
    for group in sorted(requested):
        grow = [p for p in index if p["group"] == group]
        if not grow:
            continue
        b0 = [p for p in grow if p["level"] == "B0"]
        pcs = [p for p in grow if p["level"].startswith("PC")]
        line = (f"CHECKPOINT {group}: runs={len(grow)} "
                f"B0_av_final_mean={np.mean([p['av_final'] for p in b0]) if b0 else 'n/a'}")
        for p in pcs:
            line += (f" | {p['level']} s{p['seed']} n{p['n_cells']}: "
                     f"ann50={p['tau_ann_av50']} annf={p['tau_ann_f10']} "
                     f"barrier={p['barrier_ratio_max']}")
        print(line, flush=True)

    fresh = {
        "policy": "bias_scan_stage3", "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "elapsed_s": round(time.time() - t0, 1),
        "groups_run": sorted(requested),
        "levels": level_table(), "seeds": list(seeds),
        "gate5_status": GATE5_STATUS,
        "control_separation": {
            "B0-B4": "cosmological_bias_regime (null expected in-window)",
            "PC17": "spinodal_threshold_control (measure, never assume)",
            "PC100": "mechanism_positive_control (not a Gate-5 result)",
            "gate5": "NOT_MET until cosmological-bias annihilation is shown",
        },
        "labels": {"seeds": "exploratory_3_seed",
                   "h_ann": "xi=1 bare-tension reference",
                   "a_v": "dx-dependent (Stage-2 non-convergence); fixed-dx comparisons only",
                   "group_separation": "A (from tau_switch) and B (from quench) never merged",
                   "tau_ann": "av50/av10/f10/neg0 — ≥3 independent definitions"},
        "r_a_curves": r_a,
        "runs": index,
        "acceptance_notes": {
            "cosmological_null_expected": "probe: B0-B4 show no A/V/f change over 25 tau",
            "positive_control": "PC100 mechanism control; PC17 threshold — measured, not assumed",
            "gap_quantification": "tau_ann(eps) on pc levels extrapolates the Gate-5 gap",
        },
    }
    summary_path = out_dir / "stage3_matrix_summary.json"
    existing = None
    if summary_path.exists():
        existing = json.loads(summary_path.read_text())
    merged = _merge_summary(existing, fresh)
    summary_path.write_text(json.dumps(merged, indent=2, default=float))
    print(f"stage3 matrix done: {len(index)} runs in {fresh['elapsed_s']}s "
          f"(groups {sorted(requested)}; total runs in summary: {len(merged['runs'])})")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Stage 3 bias scan")
    p.add_argument("--output-dir", default="reports/kz_stage3")
    p.add_argument("--groups", default="A,APC,B",
                   help="EXACTLY ONE of A, APC or B per invocation (default "
                        "A,APC,B is the documented run order checklist and "
                        "will be rejected by the ordering gate); A -> APC -> B "
                        "with machine-verified prior checkpoints")
    p.add_argument("--seeds", default=None, help="comma list, default 11,12,13")
    p.add_argument("--reference-only", action="store_true",
                   help="skip the dx=0.667 extra-resolution arm")
    return stage3_matrix(p.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
