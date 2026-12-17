#!/usr/bin/env python3
"""Separate coarsening from dilution and wall motion: 3D topology diagnostics.

Step 5 measured the coarea area density falling with a log slope of -0.646 and
called it coarsening. That reading is wrong, and this module separates true
coarsening from both plain ``1/a`` expansion dilution and rigid wall
translation using independent geometric, topological, and spectral diagnostics.

The measurement
---------------
The coarea area density in an expanding box is a *physical* quantity: walls that
keep their comoving area dilute as ``1/a``. So ``A(tau) ~ a(tau)^-1`` produces a
negative log slope with no coarsening whatsoever, and in this run the expansion
exponent is about 0.65, matching the magnitude of the reported slope.

The nearest-neighbour sign-change fraction alone only measures an average link
rate and cannot by itself prove that the full 3D topology is unchanged. This
module therefore pairs ``A(tau) a(tau)`` scaling with independent 3D checks:

1. **Cell-level 3D sign-mask Hamming distance** (mean-subtracted and raw
   ``psi > 0`` masks), detecting local sign flips and rigid wall motion.
2. **Periodic 3D 6-connected component counts** for both ``+`` and ``-`` phases
   (domain count and largest-domain volume fraction), strictly invariant under
   periodic translations.
3. **Exact periodic 3D cubical-complex Euler characteristic** ``chi = V - E + F - C``
   for both phases, sensitive to handles, merges, and corner/edge reconnections
   even when the average crossing fraction is unchanged.
4. **3D order-parameter structure factor** ``S(k)`` of the sign field, tracking
   ``k_peak``, exact mode-weighted ``k_mean``, comoving correlation length
   ``L_corr / L = 1 / k_mean``, and mode-wise L1 spectral drift — all strictly
   invariant under periodic translations.
5. **Real-space 3-axis autocorrelation length** (first lag where ``C(r) <= 0.5``),
   providing a second correlation-length estimate independent of ``S(k)`` UV
   weighting.

Why the network freezes
-----------------------
Because the box is superhorizon. ``a L H`` stays above the ``[0.3, 3.0]``
scaling window throughout, so a wall cannot cross the box within a Hubble time
and nothing can coarsen. That is the same geometric fact as the failed
annihilation experiments, seen from the other side: a superhorizon box cannot
coarsen a network, and a box that never holds horizon-scale curvature cannot
annihilate one.

Consequence for ``C_wall``
--------------------------
``C_wall = A/H`` is only a scaling coefficient if the network is scaling. It is
not: it is frozen and diluting. The number 0.72 (0.7246 at ``tau = 20``) is the
ratio of a frozen network's area density to ``H``, and it does **not**
corroborate the ``C_wall ~ 1`` benchmark. The benchmark value stands as a
conservative input, not as a measured scaling coefficient.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import label as ndimage_label

_STRUCT_6 = np.zeros((3, 3, 3), dtype=bool)
_STRUCT_6[1, 1, 1] = True
for _axis in range(3):
    for _delta in (-1, 1):
        _idx = [1, 1, 1]
        _idx[_axis] += _delta
        _STRUCT_6[tuple(_idx)] = True


def _periodic_component_stats(binary: np.ndarray) -> tuple[int, int]:
    """Return ``(component_count, largest_component_size)`` on a 3D torus.

    Uses 6-connectivity (face-adjacent voxels) and merges labels across the
    three periodic boundary faces via union-find. Strictly invariant under
    arbitrary periodic translations.
    """
    labeled, n_raw = ndimage_label(binary, structure=_STRUCT_6)
    if n_raw == 0:
        return 0, 0
    parent = np.arange(n_raw + 1, dtype=np.int64)

    def find(node: int) -> int:
        root = node
        while parent[root] != root:
            root = int(parent[root])
        while parent[node] != root:
            nxt = int(parent[node])
            parent[node] = root
            node = nxt
        return root

    def union(left: int, right: int) -> None:
        rl = find(left)
        rr = find(right)
        if rl != rr:
            if rl < rr:
                parent[rr] = rl
            else:
                parent[rl] = rr

    for axis in range(3):
        face_a = np.take(labeled, 0, axis=axis)
        face_b = np.take(labeled, -1, axis=axis)
        both = (face_a > 0) & (face_b > 0)
        if np.any(both):
            for u_val, v_val in zip(face_a[both].ravel(), face_b[both].ravel()):
                union(int(u_val), int(v_val))

    sizes = np.bincount(labeled.ravel(), minlength=n_raw + 1)[1:]
    merged_sizes: dict[int, int] = {}
    for raw_label, size in enumerate(sizes, start=1):
        root = find(raw_label)
        merged_sizes[root] = merged_sizes.get(root, 0) + int(size)
    return len(merged_sizes), max(merged_sizes.values())


def _periodic_cubical_euler_characteristic(binary: np.ndarray) -> int:
    """Exact Euler characteristic ``V - E + F - C`` of the periodic cubical set.

    Each active voxel represents a closed unit 3-cube on ``T^3``; faces, edges,
    and vertices belong to the complex iff at least one incident cube is active.
    Strictly integer-valued and identically invariant under periodic shifts.
    """
    b = np.asarray(binary, dtype=bool)
    n_cubes = int(np.count_nonzero(b))
    if n_cubes == 0:
        return 0
    if n_cubes == b.size:
        return 0  # chi(T^3) = 0

    r0 = np.roll(b, -1, axis=0)
    r1 = np.roll(b, -1, axis=1)
    r2 = np.roll(b, -1, axis=2)

    n_faces = (
        int(np.count_nonzero(b | r0))
        + int(np.count_nonzero(b | r1))
        + int(np.count_nonzero(b | r2))
    )
    r01 = np.roll(r0, -1, axis=1)
    r02 = np.roll(r0, -1, axis=2)
    r12 = np.roll(r1, -1, axis=2)
    n_edges = (
        int(np.count_nonzero(b | r1 | r2 | r12))
        + int(np.count_nonzero(b | r0 | r2 | r02))
        + int(np.count_nonzero(b | r0 | r1 | r01))
    )
    r012 = np.roll(r01, -1, axis=2)
    n_vertices = int(
        np.count_nonzero(b | r0 | r1 | r2 | r01 | r02 | r12 | r012)
    )
    return n_vertices - n_edges + n_faces - n_cubes


def _mode_index_grid(shape: tuple[int, int, int]) -> tuple[np.ndarray, np.ndarray]:
    """Return radial integer mode magnitude and rounded shell index on ``T^3``."""
    kx = np.fft.fftfreq(shape[0]) * shape[0]
    ky = np.fft.fftfreq(shape[1]) * shape[1]
    kz = np.fft.fftfreq(shape[2]) * shape[2]
    kmag = np.sqrt(
        kx[:, None, None] ** 2 + ky[None, :, None] ** 2 + kz[None, None, :] ** 2
    )
    shells = np.rint(kmag).astype(np.int64)
    return kmag, shells


def _structure_factor_snapshot(
    sign_field: np.ndarray,
    kmag: np.ndarray,
    shells: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int, float]:
    """Compute power spectrum, shell-averaged ``S(m)``, ``m_peak``, ``m_mean``."""
    power = np.abs(np.fft.fftn(sign_field)) ** 2 / float(sign_field.size ** 2)
    power[0, 0, 0] = 0.0
    total_power = float(np.sum(power))
    flat_shells = shells.ravel()
    flat_power = power.ravel()
    counts = np.bincount(flat_shells)
    sums = np.bincount(flat_shells, weights=flat_power)
    valid = (np.arange(counts.size) >= 1) & (counts > 0)
    k_bins = np.flatnonzero(valid)
    shell_avg = sums[valid] / counts[valid]
    if total_power <= 0.0 or k_bins.size == 0:
        return power, k_bins, np.zeros_like(k_bins, dtype=float), 0, float("nan")
    m_peak = int(k_bins[int(np.argmax(shell_avg))])
    m_mean = float(np.sum(kmag * power) / total_power)
    return power, k_bins, shell_avg, m_peak, m_mean


def _autocorrelation_length_over_box(
    sign_field: np.ndarray,
    *,
    threshold: float = 0.5,
) -> float:
    """First lag (in box units) where 3-axis circular autocorrelation ``<= threshold``."""
    n0, n1, n2 = sign_field.shape
    if n0 != n1 or n1 != n2:
        raise ValueError("cubic 3D lattice required for isotropic autocorrelation length")
    n = n0
    half = n // 2
    var = float(np.mean(sign_field * sign_field))
    if var <= 0.0:
        return 0.5
    corr_sum = np.zeros(half + 1, dtype=float)
    for axis in range(3):
        fft_1d = np.fft.rfft(sign_field, axis=axis)
        ac_full = np.fft.irfft(np.abs(fft_1d) ** 2, n=n, axis=axis) / float(n)
        axes_other = tuple(i for i in range(3) if i != axis)
        ac_mean = np.mean(ac_full, axis=axes_other)
        corr_sum += ac_mean[: half + 1] / max(float(ac_mean[0]), 1e-30)
    corr = corr_sum / 3.0
    below = np.flatnonzero(corr <= threshold)
    if below.size == 0:
        return 0.5
    idx = int(below[0])
    if idx == 0:
        return 0.0
    c_prev = float(corr[idx - 1])
    c_curr = float(corr[idx])
    frac = (c_prev - threshold) / max(c_prev - c_curr, 1e-30)
    lag = (idx - 1) + min(max(frac, 0.0), 1.0)
    return float(lag / n)


def _ratio_or_nan(numerator: float, denominator: float) -> float:
    if (
        not math.isfinite(numerator)
        or not math.isfinite(denominator)
        or denominator <= 0.0
    ):
        return float("nan")
    return float(numerator / denominator)


def coarsening_or_dilution(
    result: dict[str, object],
    *,
    fit_from_fraction: float = 0.3,
    frozen_tolerance: float = 1.0e-3,
    dilution_tolerance: float = 0.15,
    topology_tolerance: float = 1.0e-3,
    spectrum_tolerance: float = 1.0e-3,
) -> dict[str, object]:
    """Classify an expanding-box wall-network history into distinct regimes.

    Possible values of ``network_regime``:

    * ``"frozen_superhorizon"`` — area dilutes as ``1/a``, voxel sign mask does
      not move, and translation-invariant topology and spectrum stay constant.
    * ``"translating_wall_motion"`` — area dilutes as ``1/a``, voxel sign mask
      changes (walls moved through cells), but translation-invariant periodic
      topology (component count, Euler characteristic, crossing fraction) and
      the structure factor ``S(k)`` stay constant.
    * ``"coarsening"`` — ``A a`` falls faster than ``dilution_tolerance`` and
      independent topological/spectral diagnostics confirm domain growth or
      merging (reduced domain count, reduced crossing fraction, reduced
      ``k_mean``, or increased correlation length).
    * ``"undetermined"`` — mixed or contradictory signals (e.g. falling area
      with frozen topology, growing/fragmenting domains, or non-diluting pure
      translation). Never reported as coarsening or as a scaling coefficient.

    ``fit_from_fraction`` skips the formation epoch, where the area is still
    collapsing out of the random initial field and no scaling statement applies.
    """
    tau = np.asarray(result["tau"], dtype=float)
    scale_factor = np.asarray(result["scale_factor"], dtype=float)
    area = np.asarray(result["wall_area_density_over_mu"], dtype=float)
    psi = np.asarray(result["psi"], dtype=float)
    if psi.ndim != 4:
        raise ValueError("psi must have shape (n_times, nx, ny, nz)")
    if tau.size < 4:
        raise ValueError("at least four output times are required")
    if not (scale_factor.size == tau.size == area.size == psi.shape[0]):
        raise ValueError("tau, scale_factor, area, and psi time axes must match")
    start = float(fit_from_fraction)
    if not (0.0 <= start < 1.0):
        raise ValueError("fit_from_fraction must lie in [0, 1)")
    for name, val in (
        ("frozen_tolerance", frozen_tolerance),
        ("dilution_tolerance", dilution_tolerance),
        ("topology_tolerance", topology_tolerance),
        ("spectrum_tolerance", spectrum_tolerance),
    ):
        number = float(val)
        if not math.isfinite(number) or number <= 0.0:
            raise ValueError(f"{name} must be finite and positive")
    frozen_tol = float(frozen_tolerance)
    dilution_tol = float(dilution_tolerance)
    topology_tol = float(topology_tolerance)
    spectrum_tol = float(spectrum_tolerance)

    box_raw = result.get("box_size_over_mu")
    box_size = (
        float(box_raw)
        if box_raw is not None and math.isfinite(float(box_raw)) and float(box_raw) > 0.0
        else None
    )

    first = int(round(start * (tau.size - 1)))
    window = slice(first, None)
    fit_tau = tau[window]
    fit_area = area[window]
    fit_scale = scale_factor[window]
    positive = (fit_area > 0.0) & (fit_scale > 0.0)
    if np.count_nonzero(positive) < 3:
        raise ValueError("not enough positive samples for a fit")

    log_tau = np.log(fit_tau[positive])
    area_slope = float(np.polyfit(log_tau, np.log(fit_area[positive]), 1)[0])
    expansion_exponent = float(np.polyfit(log_tau, np.log(fit_scale[positive]), 1)[0])
    scaled = fit_area[positive] * fit_scale[positive]
    scaled_slope = float(np.polyfit(log_tau, np.log(scaled), 1)[0])
    scaled_drift = float(np.max(scaled) / np.min(scaled) - 1.0)

    spatial_shape = (int(psi.shape[1]), int(psi.shape[2]), int(psi.shape[3]))
    n_voxels = int(psi.shape[1] * psi.shape[2] * psi.shape[3])
    kmag, shells = _mode_index_grid(spatial_shape)

    crossing_list: list[float] = []
    hamming_from_first: list[float] = []
    hamming_step: list[float] = []
    raw_hamming_from_first: list[float] = []
    comp_plus_list: list[int] = []
    comp_minus_list: list[int] = []
    domain_count_list: list[int] = []
    largest_frac_list: list[float] = []
    euler_plus_list: list[int] = []
    euler_minus_list: list[int] = []
    k_peak_list: list[int] = []
    k_mean_list: list[float] = []
    corr_len_list: list[float] = []
    autocorr_len_list: list[float] = []
    spec_l1_from_first: list[float] = []

    mask_first: np.ndarray | None = None
    mask_prev: np.ndarray | None = None
    raw_mask_first: np.ndarray | None = None
    power_first: np.ndarray | None = None
    power_first_sum = 0.0
    k_bins_ref: np.ndarray | None = None
    shell_avg_first: np.ndarray | None = None
    shell_avg_last: np.ndarray | None = None

    for index in range(first, tau.size):
        raw_field = psi[index]
        field = raw_field - float(np.mean(raw_field))
        per_axis = [
            float(np.mean((field * np.roll(field, -1, axis=axis)) < 0.0))
            for axis in range(3)
        ]
        crossing_list.append(float(np.mean(per_axis)))

        mask = field > 0.0
        raw_mask = raw_field > 0.0
        if mask_first is None:
            mask_first = mask
            raw_mask_first = raw_mask
            hamming_from_first.append(0.0)
            raw_hamming_from_first.append(0.0)
            hamming_step.append(0.0)
        else:
            hamming_from_first.append(float(np.mean(mask != mask_first)))
            raw_hamming_from_first.append(float(np.mean(raw_mask != raw_mask_first)))
            hamming_step.append(float(np.mean(mask != mask_prev)))
        mask_prev = mask

        n_plus, max_plus = _periodic_component_stats(mask)
        n_minus, max_minus = _periodic_component_stats(~mask)
        comp_plus_list.append(n_plus)
        comp_minus_list.append(n_minus)
        domain_count_list.append(n_plus + n_minus)
        largest_frac_list.append(float(max(max_plus, max_minus) / max(n_voxels, 1)))
        euler_plus_list.append(_periodic_cubical_euler_characteristic(mask))
        euler_minus_list.append(_periodic_cubical_euler_characteristic(~mask))

        sign_field = np.where(mask, 1.0, -1.0)
        power, k_bins, shell_avg, m_peak, m_mean = _structure_factor_snapshot(
            sign_field, kmag, shells
        )
        if power_first is None:
            power_first = power
            power_first_sum = float(np.sum(power_first))
            k_bins_ref = k_bins
            shell_avg_first = shell_avg
            spec_l1_from_first.append(0.0)
        else:
            if power_first_sum > 0.0:
                l1 = float(np.sum(np.abs(power - power_first)) / power_first_sum)
            else:
                l1 = 0.0 if float(np.sum(power)) == 0.0 else float("inf")
            spec_l1_from_first.append(l1)
        shell_avg_last = shell_avg
        k_peak_list.append(m_peak)
        k_mean_list.append(m_mean)
        corr_len_list.append(
            1.0 / m_mean if math.isfinite(m_mean) and m_mean > 0.0 else float("nan")
        )
        autocorr_len_list.append(_autocorrelation_length_over_box(sign_field))

    crossing = np.asarray(crossing_list, dtype=float)
    crossing_drift = float(
        (np.max(crossing) - np.min(crossing)) / max(float(np.mean(crossing)), 1e-30)
    )
    hamming_max = float(np.max(hamming_from_first))
    hamming_step_max = float(np.max(hamming_step))
    raw_hamming_max = float(np.max(raw_hamming_from_first))

    domain_arr = np.asarray(domain_count_list, dtype=float)
    domain_mean = max(float(np.mean(domain_arr)), 1.0)
    domain_rel_drift = float((np.max(domain_arr) - np.min(domain_arr)) / domain_mean)
    domain_rel_change = float(
        (domain_arr[-1] - domain_arr[0]) / max(domain_arr[0], 1.0)
    )
    euler_plus_drift = int(max(euler_plus_list) - min(euler_plus_list))
    euler_minus_drift = int(max(euler_minus_list) - min(euler_minus_list))
    euler_abs_drift = max(euler_plus_drift, euler_minus_drift)

    spec_l1_max = float(np.max(spec_l1_from_first))
    k_mean_first = float(k_mean_list[0])
    k_mean_last = float(k_mean_list[-1])
    k_mean_rel_change = (
        float((k_mean_last - k_mean_first) / k_mean_first)
        if math.isfinite(k_mean_first) and k_mean_first > 0.0 and math.isfinite(k_mean_last)
        else float("nan")
    )
    corr_first = float(corr_len_list[0])
    corr_last = float(corr_len_list[-1])
    corr_ratio = _ratio_or_nan(corr_last, corr_first)
    ac_first = float(autocorr_len_list[0])
    ac_last = float(autocorr_len_list[-1])
    ac_ratio = _ratio_or_nan(ac_last, ac_first)

    sign_mask_frozen = bool(hamming_max < frozen_tol)
    topology_changed = bool(
        domain_rel_drift >= topology_tol
        or euler_abs_drift > 0
        or crossing_drift >= frozen_tol
    )
    spectrum_changed = bool(spec_l1_max >= spectrum_tol)
    sign_structure_frozen = bool(
        crossing_drift < frozen_tol and not topology_changed and not spectrum_changed
    )
    wall_translation_detected = bool(
        not sign_mask_frozen and not topology_changed and not spectrum_changed
    )
    dilution_explains = bool(abs(scaled_slope) < dilution_tol)

    domains_merged = bool(domain_arr[-1] < domain_arr[0])
    crossing_fell = bool(crossing[-1] < crossing[0] * (1.0 - frozen_tol))
    scale_grew = bool(
        (math.isfinite(k_mean_rel_change) and k_mean_rel_change < -spectrum_tol)
        or (math.isfinite(corr_ratio) and corr_ratio > 1.0 + spectrum_tol)
        or (math.isfinite(ac_ratio) and ac_ratio > 1.0 + spectrum_tol)
    )
    coarsening_detected = bool(
        not dilution_explains
        and scaled_slope < -dilution_tol
        and (topology_changed or spectrum_changed)
        and (domains_merged or crossing_fell or scale_grew)
    )

    if sign_structure_frozen and sign_mask_frozen and dilution_explains:
        network_regime = "frozen_superhorizon"
    elif wall_translation_detected and dilution_explains:
        network_regime = "translating_wall_motion"
    elif coarsening_detected:
        network_regime = "coarsening"
    else:
        network_regime = "undetermined"

    if network_regime == "frozen_superhorizon":
        interpretation = (
            "The area density falls because the physical area dilutes as 1/a, not "
            "because domains merge: the scaled area A a is constant within "
            "tolerance, the 3D sign mask never flips (Hamming distance below "
            "tolerance), and periodic connected components, Euler characteristic, "
            "and S(k) are unchanged. A superhorizon box cannot coarsen a network, "
            "so C_wall = A/H here is not a scaling coefficient and does not "
            "corroborate the benchmark."
        )
    elif network_regime == "translating_wall_motion":
        interpretation = (
            "Walls move across lattice cells (nonzero 3D sign-mask Hamming "
            "distance), but translation-invariant periodic topology (connected "
            "components, Euler characteristic, crossing fraction) and S(k) remain "
            "constant while A a stays constant. This is rigid wall translation "
            "with 1/a dilution, not coarsening."
        )
    elif network_regime == "coarsening":
        interpretation = (
            "The history is not explained by expansion alone: A a falls faster "
            "than tolerance while independent topological and/or spectral "
            "diagnostics confirm domain growth or merging."
        )
    else:
        interpretation = (
            "The diagnostics do not consistently establish either plain dilution "
            "of a frozen/translating network or genuine coarsening (for example, "
            "scaled area moved while topology stayed unchanged, or domains "
            "fragmented). C_wall cannot be treated as a scaling coefficient."
        )

    k_peak_first = int(k_peak_list[0])
    k_peak_last = int(k_peak_list[-1])
    to_k_phys = (2.0 * math.pi / box_size) if box_size is not None else None

    return {
        "schema": "ptum.network_coarsening_diagnostics",
        "schema_version": 2,
        "window_start_tau": float(fit_tau[0]),
        "area_slope": area_slope,
        "expansion_exponent": expansion_exponent,
        "scaled_area_slope": scaled_slope,
        "scaled_area_relative_drift": scaled_drift,
        "sign_change_fraction_first": float(crossing[0]),
        "sign_change_fraction_last": float(crossing[-1]),
        "sign_structure_relative_drift": crossing_drift,
        "sign_mask_hamming_first": float(hamming_from_first[0]),
        "sign_mask_hamming_last": float(hamming_from_first[-1]),
        "sign_mask_hamming_max": hamming_max,
        "sign_mask_hamming_step_max": hamming_step_max,
        "sign_mask_hamming_history": hamming_from_first,
        "raw_sign_mask_hamming_max": raw_hamming_max,
        "sign_mask_frozen": sign_mask_frozen,
        "sign_structure_frozen": sign_structure_frozen,
        "wall_translation_detected": wall_translation_detected,
        "dilution_explains_area_history": dilution_explains,
        "coarsening_detected": coarsening_detected,
        "slope_accounted_for_by_expansion": bool(
            abs(area_slope + expansion_exponent) < dilution_tol
        ),
        "network_regime": network_regime,
        "c_wall_is_a_scaling_coefficient": bool(coarsening_detected),
        "topology": {
            "connectivity": "6-connected_periodic_T3",
            "connected_components_plus_first": int(comp_plus_list[0]),
            "connected_components_plus_last": int(comp_plus_list[-1]),
            "connected_components_minus_first": int(comp_minus_list[0]),
            "connected_components_minus_last": int(comp_minus_list[-1]),
            "domain_count_first": int(domain_count_list[0]),
            "domain_count_last": int(domain_count_list[-1]),
            "domain_count_relative_drift": domain_rel_drift,
            "domain_count_relative_change": domain_rel_change,
            "domain_count_history": domain_count_list,
            "largest_domain_fraction_first": float(largest_frac_list[0]),
            "largest_domain_fraction_last": float(largest_frac_list[-1]),
            "euler_characteristic_plus_first": int(euler_plus_list[0]),
            "euler_characteristic_plus_last": int(euler_plus_list[-1]),
            "euler_characteristic_minus_first": int(euler_minus_list[0]),
            "euler_characteristic_minus_last": int(euler_minus_list[-1]),
            "euler_characteristic_abs_drift": int(euler_abs_drift),
            "euler_characteristic_plus_history": euler_plus_list,
            "euler_characteristic_minus_history": euler_minus_list,
            "topology_changed": topology_changed,
        },
        "structure_factor": {
            "field_definition": "sign(psi - mean(psi)) in {-1, +1}",
            "k_bins_mode_index": [int(v) for v in (k_bins_ref if k_bins_ref is not None else [])],
            "shell_average_first": [
                float(v) for v in (shell_avg_first if shell_avg_first is not None else [])
            ],
            "shell_average_last": [
                float(v) for v in (shell_avg_last if shell_avg_last is not None else [])
            ],
            "k_peak_mode_index_first": k_peak_first,
            "k_peak_mode_index_last": k_peak_last,
            "k_peak_mode_index_history": k_peak_list,
            "k_peak_over_mu_first": (
                float(k_peak_first * to_k_phys) if to_k_phys is not None else None
            ),
            "k_peak_over_mu_last": (
                float(k_peak_last * to_k_phys) if to_k_phys is not None else None
            ),
            "k_mean_mode_index_first": k_mean_first,
            "k_mean_mode_index_last": k_mean_last,
            "k_mean_relative_change": k_mean_rel_change,
            "correlation_length_over_box_first": corr_first,
            "correlation_length_over_box_last": corr_last,
            "correlation_length_ratio": corr_ratio,
            "correlation_length_over_mu_inv_first": (
                float(corr_first * box_size)
                if box_size is not None and math.isfinite(corr_first)
                else None
            ),
            "correlation_length_over_mu_inv_last": (
                float(corr_last * box_size)
                if box_size is not None and math.isfinite(corr_last)
                else None
            ),
            "autocorr_length_over_box_first": ac_first,
            "autocorr_length_over_box_last": ac_last,
            "autocorr_length_ratio": ac_ratio,
            "spectrum_l1_drift": spec_l1_max,
            "spectrum_changed": spectrum_changed,
        },
        "tolerances": {
            "frozen_tolerance": frozen_tol,
            "dilution_tolerance": dilution_tol,
            "topology_tolerance": topology_tol,
            "spectrum_tolerance": spectrum_tol,
        },
        "interpretation": interpretation,
    }


def summarize_coarsening_ensemble(
    diagnostics_list: list[dict[str, object]],
) -> dict[str, object]:
    """Summarize ``coarsening_or_dilution`` outputs across multiple random seeds."""
    if not diagnostics_list:
        raise ValueError("diagnostics_list must not be empty")
    regimes: dict[str, int] = {}
    scaled_slopes = []
    hamming_maxes = []
    domain_drifts = []
    euler_drifts = []
    spec_drifts = []
    crossing_drifts = []
    coarsening_flags = []
    for item in diagnostics_list:
        regime = str(item["network_regime"])
        regimes[regime] = regimes.get(regime, 0) + 1
        scaled_slopes.append(float(item["scaled_area_slope"]))
        hamming_maxes.append(float(item["sign_mask_hamming_max"]))
        crossing_drifts.append(float(item["sign_structure_relative_drift"]))
        topo = item["topology"]
        spec = item["structure_factor"]
        domain_drifts.append(float(topo["domain_count_relative_drift"]))
        euler_drifts.append(int(topo["euler_characteristic_abs_drift"]))
        spec_drifts.append(float(spec["spectrum_l1_drift"]))
        coarsening_flags.append(bool(item["coarsening_detected"]))
    return {
        "schema": "ptum.network_coarsening_ensemble_summary",
        "schema_version": 1,
        "seed_count": len(diagnostics_list),
        "regime_counts": regimes,
        "all_frozen_superhorizon": all(
            str(item["network_regime"]) == "frozen_superhorizon"
            for item in diagnostics_list
        ),
        "any_coarsening_detected": any(coarsening_flags),
        "max_abs_scaled_area_slope": float(np.max(np.abs(scaled_slopes))),
        "max_sign_structure_relative_drift": float(np.max(crossing_drifts)),
        "max_sign_mask_hamming": float(np.max(hamming_maxes)),
        "max_domain_count_relative_drift": float(np.max(domain_drifts)),
        "max_euler_characteristic_abs_drift": int(max(euler_drifts)),
        "max_spectrum_l1_drift": float(np.max(spec_drifts)),
    }
