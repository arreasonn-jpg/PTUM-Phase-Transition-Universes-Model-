#!/usr/bin/env python3
"""MCMC convergence and posterior-reproduction verifier (Gate 9).

Per Gate 9 requirements, observational reproducibility requires converged
independent chains (``R_hat - 1 < 0.02``) and reproducible posterior summaries
(means, 68%/95% credible intervals, and one-sided 95% upper limits such as
``Delta N_eff``). ``ptum_gate9_evidence_inventory.py`` verifies file presence
only; this module implements the statistical verification layer ready to run
directly on Cobaya whitespace-delimited weighted chain files (``weight -logpost
param1 param2 ...``) or in-memory chain arrays.

Scientific scope (Gate 9 remains NOT MET):
* No Planck/BAO likelihoods, data, or author MCMC chains are bundled here;
  calling this verifier on synthetic chains validates the tool only, never
  PTUM's observational claims.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

DEFAULT_R_MINUS_1_THRESHOLD = 0.02
DEFAULT_MIN_ESS = 400.0


def _weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    """Compute weighted quantile ``q in [0, 1]`` with linear interpolation."""
    order = np.argsort(values)
    v_s = values[order]
    w_s = weights[order]
    cdf = np.cumsum(w_s)
    cdf /= cdf[-1]
    return float(np.interp(float(q), cdf, v_s))


def split_gelman_rubin(
    chains: Sequence[np.ndarray],
    weights: Sequence[np.ndarray] | None = None,
) -> float:
    """Compute weighted split-chain Gelman-Rubin ``R_hat`` for one 1D parameter."""
    if len(chains) < 2:
        raise ValueError("at least two independent chains are required")
    halves: list[np.ndarray] = []
    half_weights: list[np.ndarray] = []
    for idx, ch in enumerate(chains):
        arr = np.asarray(ch, dtype=float)
        if arr.ndim != 1 or arr.size < 20 or not np.all(np.isfinite(arr)):
            raise ValueError("each chain must be a finite 1D array of length >= 20")
        w = (
            np.ones_like(arr)
            if weights is None
            else np.asarray(weights[idx], dtype=float)
        )
        if w.shape != arr.shape or np.any(w < 0.0) or not np.all(np.isfinite(w)):
            raise ValueError("weights must match chain shape and be finite non-negative")
        mid = arr.size // 2
        h1, h2 = arr[:mid], arr[mid : 2 * mid]
        w1, w2 = w[:mid], w[mid : 2 * mid]
        if float(np.sum(w1)) <= 0.0 or float(np.sum(w2)) <= 0.0:
            raise ValueError("each split chain must have positive total weight")
        halves.extend((h1, h2))
        half_weights.extend((w1 / float(np.sum(w1)), w2 / float(np.sum(w2))))

    m = len(halves)
    n = halves[0].size
    # Use common trimmed length if chains differ in length.
    n_min = min(h.size for h in halves)
    means = np.empty(m, dtype=float)
    vars_w = np.empty(m, dtype=float)
    for j in range(m):
        hj = halves[j][-n_min:]
        wj = half_weights[j][-n_min:]
        wj = wj / float(np.sum(wj))
        mu_j = float(np.sum(wj * hj))
        means[j] = mu_j
        # Bessel-like correction using effective weight factor.
        n_eff_j = 1.0 / max(float(np.sum(wj**2)), 1.0e-300)
        vars_w[j] = float(np.sum(wj * (hj - mu_j) ** 2)) * (n_eff_j / max(n_eff_j - 1.0, 1.0))

    w_within = float(np.mean(vars_w))
    b_between = float(n_min) * float(np.var(means, ddof=1))
    if w_within <= 0.0:
        return 1.0 if b_between == 0.0 else float("inf")
    var_hat = ((n_min - 1.0) / n_min) * w_within + (1.0 / n_min) * b_between
    return float(math.sqrt(var_hat / w_within))


def effective_sample_size(chain: np.ndarray, weights: np.ndarray | None = None) -> float:
    """Estimate autocorrelation-adjusted ESS for one 1D weighted MCMC chain."""
    arr = np.asarray(chain, dtype=float)
    w = np.ones_like(arr) if weights is None else np.asarray(weights, dtype=float)
    w = w / float(np.sum(w))
    kish_n = 1.0 / max(float(np.sum(w**2)), 1.0e-300)
    mu = float(np.sum(w * arr))
    centered = arr - mu
    var = float(np.sum(w * centered**2))
    if var <= 0.0:
        return kish_n
    max_lag = min(arr.size // 4, 200)
    tau_int = 1.0
    for lag in range(1, max_lag):
        num = float(np.sum(w[:-lag] * centered[:-lag] * centered[lag:]))
        den = float(np.sum(w[:-lag]))
        rho = (num / max(den, 1.0e-300)) / var
        if rho <= 0.0:
            break
        tau_int += 2.0 * rho
    return float(max(1.0, kish_n / max(tau_int, 1.0)))


def evaluate_mcmc_chains(
    parameter_chains: Mapping[str, Sequence[np.ndarray]],
    weights: Sequence[np.ndarray] | None = None,
    *,
    reference_summary: Mapping[str, Mapping[str, float]] | None = None,
    r_minus_1_threshold: float = DEFAULT_R_MINUS_1_THRESHOLD,
    min_ess: float = DEFAULT_MIN_ESS,
    max_mean_zscore: float = 0.25,
    actual_observational_chains: bool = False,
) -> dict[str, object]:
    """Audit split ``R_hat - 1``, ESS, credible intervals, and optional reproduction."""
    if not parameter_chains:
        raise ValueError("parameter_chains must not be empty")
    params_out: dict[str, dict[str, float | bool | None]] = {}
    max_rm1 = 0.0
    min_ess_seen = float("inf")
    reproduction_ok = True if reference_summary is not None else None

    for name, ch_list in parameter_chains.items():
        r_hat = split_gelman_rubin(ch_list, weights=weights)
        r_m1 = r_hat - 1.0
        max_rm1 = max(max_rm1, r_m1)
        ess_total = float(
            sum(
                effective_sample_size(
                    ch_list[i],
                    None if weights is None else weights[i],
                )
                for i in range(len(ch_list))
            )
        )
        min_ess_seen = min(min_ess_seen, ess_total)
        pooled = np.concatenate([np.asarray(c, dtype=float) for c in ch_list])
        w_pool = (
            np.ones_like(pooled)
            if weights is None
            else np.concatenate([np.asarray(w, dtype=float) for w in weights])
        )
        w_norm = w_pool / float(np.sum(w_pool))
        mean = float(np.sum(w_norm * pooled))
        std = float(math.sqrt(max(float(np.sum(w_norm * (pooled - mean) ** 2)), 0.0)))
        q16 = _weighted_quantile(pooled, w_norm, 0.15865)
        q84 = _weighted_quantile(pooled, w_norm, 0.84135)
        q025 = _weighted_quantile(pooled, w_norm, 0.025)
        q975 = _weighted_quantile(pooled, w_norm, 0.975)
        ul95 = _weighted_quantile(pooled, w_norm, 0.95)

        ref_z: float | None = None
        param_repro_ok: bool | None = None
        if reference_summary is not None and name in reference_summary:
            ref = reference_summary[name]
            ref_mean = float(ref["mean"])
            ref_std = float(ref["std"])
            ref_z = abs(mean - ref_mean) / max(ref_std, 1.0e-300)
            param_repro_ok = bool(ref_z <= float(max_mean_zscore))
            if not param_repro_ok:
                reproduction_ok = False

        params_out[name] = {
            "split_r_hat_minus_1": r_m1,
            "ess_total": ess_total,
            "mean": mean,
            "std": std,
            "ci68_low": q16,
            "ci68_high": q84,
            "ci95_low": q025,
            "ci95_high": q975,
            "upper_limit_95": ul95,
            "converged": bool(r_m1 < float(r_minus_1_threshold) and ess_total >= float(min_ess)),
            "reference_mean_zscore": ref_z,
            "reproduced_within_tolerance": param_repro_ok,
        }

    converged = bool(
        max_rm1 < float(r_minus_1_threshold) and min_ess_seen >= float(min_ess)
    )
    return {
        "schema": "ptum.mcmc_convergence_report",
        "schema_version": 1,
        "max_split_r_hat_minus_1": float(max_rm1),
        "min_ess_total": float(min_ess_seen),
        "r_minus_1_threshold": float(r_minus_1_threshold),
        "min_ess_threshold": float(min_ess),
        "converged": converged,
        "reference_reproduced": reproduction_ok,
        "parameters": params_out,
        "policy": {
            "actual_planck_chains_present": bool(actual_observational_chains),
            "independent_observational_rerun_done": False,
            "gate9_met": False,
        },
    }


def load_cobaya_chain_file(
    path: str | Path,
    *,
    burn_in_fraction: float = 0.3,
) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Load a Cobaya text chain (``weight minuslogpost param1 param2 ...``)."""
    file_path = Path(path)
    header_names: list[str] = []
    with file_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#"):
                tokens = line.lstrip("#").strip().split()
                if len(tokens) >= 3 and tokens[0].lower() == "weight":
                    header_names = tokens[2:]
                continue
            break
    if not header_names:
        raise ValueError(f"missing Cobaya header line in {file_path}")
    data = np.loadtxt(file_path, dtype=float)
    if data.ndim == 1:
        data = data[None, :]
    start = int(math.floor(float(burn_in_fraction) * data.shape[0]))
    if not (0 <= start < data.shape[0] - 20):
        raise ValueError("burn_in_fraction leaves fewer than 20 samples")
    sl = data[start:]
    weights = sl[:, 0]
    params = {name: sl[:, 2 + i] for i, name in enumerate(header_names)}
    return weights, params
