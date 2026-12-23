"""Stage-1 acceptance tests: bias-free 3D KZ seeding rig.

Covers the four review points and the Stage-1 acceptance bullets:
reproducible ICs for three seeds, one physical volume across the ladder,
recorded quench protocol with measured tau_Q, physical normalization of the
initial spectrum (same continuum target at shared k on every grid), observed
3D network formation after the transition, raw energy/field/network outputs,
and honest policy flags (zero bias, controlled experiment, Gate 5 untouched).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from ptum_gate5_kz_stage1 import (
    _jsonable,
    initial_spectrum_report,
    kz_initial_conditions,
    post_formation_scale_report,
    quench_rate_report,
    run_kz_stage1,
)
from ptum_task1_simulation import PTUMParameters, meff_sq_psi

SEEDS = (11, 12, 13)
RESOLUTIONS = (8, 12, 16)
BOX = 8.0


@pytest.fixture(scope="module")
def params() -> PTUMParameters:
    return PTUMParameters(V0=1.0e60)


def _configuration(params, n_cells, seed, phi_over_phi_c=1.05):
    return kz_initial_conditions(
        params,
        n_cells=n_cells,
        box_size_over_mu=BOX,
        seed=seed,
        phi_over_phi_c=phi_over_phi_c,
    )


# --- 1. reproducibility -----------------------------------------------------


def test_initial_conditions_reproduce_bitwise_for_three_seeds(params):
    for seed in SEEDS:
        first = _configuration(params, 12, seed)
        second = _configuration(params, 12, seed)
        for key in ("Phi", "Phi_dot", "psi", "psi_dot"):
            assert np.array_equal(first[key], second[key]), (
                f"{key} not bitwise reproducible for seed {seed}"
            )
        assert (
            first["metadata"]["regeneration_key"]
            == second["metadata"]["regeneration_key"]
        )
    # distinct seeds must give distinct fluctuations
    seed_a = _configuration(params, 12, SEEDS[0])["psi"]
    seed_b = _configuration(params, 12, SEEDS[1])["psi"]
    assert not np.array_equal(seed_a, seed_b)


# --- 2. fixed physical volume across the resolution ladder ------------------


def test_three_resolutions_share_one_physical_volume(params):
    volumes = set()
    boxes = set()
    phi_initials = set()
    for n_cells in RESOLUTIONS:
        configuration = _configuration(params, n_cells, SEEDS[0])
        meta = configuration["metadata"]
        boxes.add(meta["box_size_over_mu"])
        volumes.add(meta["physical_volume_over_mu_inv_cube"])
        phi_initials.add(float(np.ravel(configuration["Phi"])[0]))
        assert meta["dx_over_mu_inverse"] == pytest.approx(BOX / n_cells)
        assert meta["n_cells"] == n_cells
        assert meta["stable_phase_seeded"] is True
        assert meta["eta_m_eff_sq_over_mu2"] > 0.0
        assert meta["bias_over_mu3"] == 0.0
    assert boxes == {BOX}
    assert len(volumes) == 1  # same physical volume, only dx changes
    assert len(phi_initials) == 1


# --- 3. physical spectrum: same continuum target, verified normalization ----


def test_shared_shell_targets_are_identical_across_resolutions(params):
    reference = initial_spectrum_report(
        params, _configuration(params, RESOLUTIONS[0], SEEDS[0])
    )
    reference_targets = {
        row["shell_m"]: row["target_power_mean"]
        for row in reference["shell_rows"]
        if row["shell_m"] <= 3
    }
    assert reference_targets, "expected shared low-m shells"
    for n_cells in RESOLUTIONS[1:]:
        report = initial_spectrum_report(
            params, _configuration(params, n_cells, SEEDS[0])
        )
        for row in report["shell_rows"]:
            if row["shell_m"] in reference_targets:
                assert row["target_power_mean"] == pytest.approx(
                    reference_targets[row["shell_m"]], rel=1.0e-12
                ), f"shell {row['shell_m']} target changed at N={n_cells}"


def test_initial_spectrum_matches_the_physical_target(params):
    """Seed-averaged shell power must sit on |u_s(k)|^2 within the statistical
    band; the band is 4/sqrt(#independent samples) + 5% floor, so a factor-2
    normalization slip cannot hide inside it."""
    for n_cells in RESOLUTIONS:
        reports = [
            initial_spectrum_report(params, _configuration(params, n_cells, seed))
            for seed in SEEDS
        ]
        checked_shells = 0
        rows_by_shell = {}
        for report in reports:
            for row in report["shell_rows"]:
                rows_by_shell.setdefault(row["shell_m"], []).append(row)
        for shell_m, rows in rows_by_shell.items():
            n_modes = rows[0]["n_modes"]
            assert all(row["n_modes"] == n_modes for row in rows)
            if n_modes < 18:
                continue  # single-digit mode shells are too noisy to test
            mean_ratio = float(
                np.mean([row["measured_over_target"] for row in rows])
            )
            band = 4.0 / np.sqrt(len(rows) * n_modes) + 0.05
            assert abs(mean_ratio - 1.0) <= band, (
                f"N={n_cells} shell {shell_m}: seed-averaged measured/target "
                f"{mean_ratio:.3f} outside band +/-{band:.3f}"
            )
            checked_shells += 1
        assert checked_shells >= 1, f"no testable shells at N={n_cells}"

        totals = [
            report["total_variance"]["measured_over_analytic"]
            for report in reports
        ]
        mean_total = float(np.mean(totals))
        band_total = 4.0 * np.sqrt(2.0 / (len(totals) * n_cells**3)) + 0.05
        assert abs(mean_total - 1.0) <= band_total, (
            f"N={n_cells}: seed-averaged variance ratio {mean_total:.3f} "
            f"outside band +/-{band_total:.3f}"
        )

        for report in reports:
            assert report["physical_spectrum_identical_across_resolutions"]
            assert "|u_s(k)|^2" in report["continuum_target"]


# --- 4. quench protocol: tau_Q is measured, not assumed ---------------------


def test_quench_rate_report_measures_a_synthetic_crossing(params):
    phi_c = float(params.Phi_c)
    mu = float(params.mu)
    tau = np.linspace(0.0, 8.0, 81)
    tau_c_true = 4.0
    velocity = -0.02 * phi_c  # GeV per tau unit; smooth downward crossing
    phi_mean = phi_c + velocity * (tau - tau_c_true)

    report = quench_rate_report(params, tau=tau, phi_mean=phi_mean)
    assert report["crossed"] is True
    assert report["tau_c"] == pytest.approx(tau_c_true, abs=0.1)

    # analytic slope of m_eff^2/mu^2 at Phi_c for this linear ramp
    delta = 1.0e-6 * phi_c
    slope_per_phi = (
        float(meff_sq_psi(phi_c + delta, params))
        - float(meff_sq_psi(phi_c - delta, params))
    ) / (2.0 * delta) / mu**2
    expected_tau_q = 1.0 / abs(slope_per_phi * velocity)
    assert report["tau_Q_dimensionless"] == pytest.approx(
        expected_tau_q, rel=1.0e-2
    )
    assert report["tau_Q_GeV_inv"] == pytest.approx(
        report["tau_Q_dimensionless"] / mu, rel=1.0e-12
    )

    # never crossing is reported, not invented
    above = quench_rate_report(
        params, tau=tau, phi_mean=phi_c + 0.5 * phi_c * np.ones_like(tau)
    )
    assert above["crossed"] is False


# --- 5. end-to-end smoke run: formation, records, raw outputs, zero bias ----


def test_stage1_smoke_run_records_everything(params, tmp_path):
    raw_path = tmp_path / "smoke.npz"
    summary = run_kz_stage1(
        params,
        n_cells=8,
        box_size_over_mu=BOX,
        seed=SEEDS[0],
        phi_over_phi_c=1.05,
        phi_dot_over_mu_phi_c=0.0,
        tau_span=(0.0, 20.0),
        n_output_points=41,
        raw_output_path=str(raw_path),
        label="smoke",
    )

    # quench protocol recorded and measured
    assert summary["quench"]["crossed"] is True
    assert summary["quench"]["tau_Q_dimensionless"] > 0.0
    assert summary["quench"]["tau_c"] > 0.0
    assert "definition" in summary["quench"]

    # 3D network formation observed after the transition
    assert summary["formation"]["network_formed"] is True
    assert summary["formation"]["variance_jump"] >= 10.0
    assert summary["formation"]["formation_tau"] >= summary["quench"]["tau_c"]

    # KZ validation quantities exist post-formation
    scale = summary["post_formation_scale"]
    assert scale["available"] is True
    assert scale["xi_over_mu"] > 0.0
    assert scale["k_peak_over_mu_mean"] > 0.0
    assert "xi = 2*pi/k_peak" in scale["xi_convention"]

    # birth-scale window (crossing -> +2.25 tau) is recorded alongside
    crossing_scale = summary["scale_from_crossing"]
    assert crossing_scale["available"] is True
    assert crossing_scale["tau_first_used"] >= summary["quench"]["tau_c"]
    assert summary["measurements"]["k_peak_birth_over_mu_mean"] > 0.0
    assert summary["measurements"]["xi_birth_over_mu"] > 0.0
    assert summary["measurements"]["birth_window_tau_max"] == pytest.approx(
        summary["quench"]["tau_c"] + 2.25
    )

    # machine-recorded reproducibility contract
    meta = summary["initial_conditions"]
    assert meta["seed"] == SEEDS[0]
    assert meta["regeneration_key"].startswith("seed=11")
    solver = summary["solver"]
    assert solver["rhs_evaluations"] > 0
    assert solver["rtol"] == pytest.approx(1.0e-7)
    assert tuple(solver["grid_shape"]) == (8, 8, 8)
    assert solver["dx_over_mu_inverse"] == pytest.approx(BOX / 8)

    # zero bias and honest scope labels
    policy = summary["policy"]
    assert policy["bias_over_mu3"] == 0.0
    assert policy["bias_applied"] is False
    assert policy["label"] == "controlled_kz_experiment"
    assert policy["is_cosmological_solution"] is False
    assert policy["annihilation_tested"] is False
    assert policy["gate5_met"] is False
    assert policy["externally_prescribed_phi_profile"] is False

    # energy / field / network diagnostics recorded
    energy = summary["energy_diagnostics"]
    assert energy["max_abs_rhs_energy_balance_residual_relative"] < 1.0e-6
    assert energy["rho_total_final_GeV4"] > 0.0
    assert summary["network_diagnostics"]["network_regime"] in {
        "coarsening",
        "translating_wall_motion",
        "frozen_superhorizon",
        "undetermined",
    }
    assert summary["initial_spectrum"]["shell_rows"]

    # raw outputs written and loadable
    assert raw_path.exists()
    with np.load(raw_path) as archive:
        for key in (
            "tau",
            "scale_factor",
            "H_over_mu",
            "rho_total",
            "pressure_total",
            "Phi_mean",
            "psi_variance",
            "wall_area_density_over_mu",
            "psi_history",
            "Phi_initial",
            "psi_initial",
            "Phi_final",
            "psi_final",
        ):
            assert key in archive, f"raw output missing {key}"
        assert archive["psi_history"].shape[0] == 41
        assert archive["psi_history"].shape[1:] == (8, 8, 8)

    # the whole summary survives strict JSON serialization
    json.dumps(_jsonable(summary), allow_nan=False)


def test_post_formation_scale_report_rejects_uniform_history(params):
    fake_result = {
        "psi": np.ones((6, 4, 4, 4)),
        "tau": np.linspace(0.0, 5.0, 6),
    }
    report = post_formation_scale_report(
        fake_result, formation_index=0, box_size_over_mu=BOX
    )
    assert report["available"] is False


# ---------------------------------------------------------------------------
# Rebuilt-artifact record (2026-12-19 recovery): the eight summary JSONs are
# NPZ+code reconstructions — labelled, L fields omitted, report-gated, and
# listed in the verified manifest. They are NOT original experiment output.
# ---------------------------------------------------------------------------

_STAGE1_LABELS = (
    "resolution_N8",
    "resolution_N12",
    "resolution_N16",
    "seed_12",
    "seed_13",
    "quench_start_1p10",
    "quench_velocity_-0p1",
)
_L_SOLVER = "rhs_evaluations"
_L_ENERGY = (
    "max_abs_rhs_energy_balance_residual_relative",
    "max_abs_continuity_residual_relative",
)


def test_rebuilt_stage1_summaries_are_labelled_l_omitted_and_report_gated():
    root = Path(__file__).resolve().parents[1]
    reports = root / "reports" / "kz_stage1"
    manifest = (root / "reports" / "SHA256SUMS_2026-12-18.txt").read_text()

    for label in _STAGE1_LABELS:
        path = reports / f"{label}.summary.json"
        assert path.is_file(), f"missing rebuilt summary {label}"
        data = json.loads(path.read_text())
        rec = data["reconstruction"]
        assert rec["reconstruction_status"] == "R-partial"
        assert rec["provenance"]["original_json_available"] is False
        assert rec["provenance"]["builder"] == "rebuild_stage1_summaries.py"
        # L fields omitted at the natural path, recorded null in the map
        assert _L_SOLVER not in data["solver"]
        for key in _L_ENERGY:
            assert key not in data["energy_diagnostics"]
        assert set(rec["unrecoverable_fields"]) == {_L_SOLVER, *_L_ENERGY}
        assert all(v is None for v in rec["unrecoverable_fields"].values())
        # report-gated values (table of PTUM_GATE5_KZ_STAGE1_2026-12-18.md)
        assert data["measurements"]["correlation_length_ratio"] is None
        assert data["measurements"]["correlation_length_over_mu"] is None
        assert data["policy"]["bias_over_mu3"] == 0.0
        assert data["policy"]["gate5_met"] is False
        assert f"reports/kz_stage1/{label}.summary.json" in manifest
        assert f"`reports/kz_stage1/{label}.summary.json`" in (
            root / "reports" / "SHA256SUMS_2026-12-18_CLASSES.md"
        ).read_text()

    n16 = json.loads((reports / "resolution_N16.summary.json").read_text())
    assert n16["formation"]["formation_tau"] == 9.75
    assert n16["measurements"]["domain_count_first"] == 57
    assert n16["measurements"]["domain_count_last"] == 12
    assert n16["measurements"]["network_regime"] == "coarsening"

    vel = json.loads((reports / "quench_velocity_-0p1.summary.json").read_text())
    assert round(vel["quench"]["tau_Q_dimensionless"], 4) == 0.1097
    assert vel["measurements"]["network_regime"] == "frozen_superhorizon"

    n12 = json.loads((reports / "resolution_N12.summary.json").read_text())
    assert any("351" in note for note in n12["reconstruction"]["provenance"]["deviations"])


def test_rebuilt_stage1_pilot_aggregate_is_complete_and_labelled():
    root = Path(__file__).resolve().parents[1]
    pilot = json.loads(
        (root / "reports" / "kz_stage1" / "stage1_pilot_summary.json").read_text()
    )
    assert pilot["reconstruction"]["reconstruction_status"] == "R-partial"
    assert (
        pilot["reconstruction"]["provenance"]["original_json_available"] is False
    )
    assert len(pilot["rows"]) == 7
    assert [row["label"] for row in pilot["rows"]] == list(_STAGE1_LABELS)
    for row in pilot["rows"]:
        assert _L_SOLVER not in row
        assert "rhs_balance_residual" not in row
    assert pilot["policy"]["gate5_met"] is False
    assert pilot["policy"]["kz_scaling_law_established"] is False
    assert (
        pilot["reports"]["resolution_dependence"][
            "correlation_length_ratio_spread"
        ]
        == {"n": 0}
    )
    xi = pilot["reports"]["resolution_dependence"]["xi_over_mu_spread"]
    assert xi["n"] == 3 and round(xi["min"], 3) == round(xi["max"], 3) == 6.269
