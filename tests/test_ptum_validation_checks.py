"""Numerical/technical validation checks (PTUM Validation v1.0).

These tests validate ARCHIVED evidence (Stage-1 NPZ/JSON, evidence archive
checksums) and pin conventions/policies.  They run no new physics simulation.
A pass is an engineering/numerical result only and does not elevate any
physical claim or Gate status.
"""
from __future__ import annotations

import os

import pytest

import ptum_validation_checks as vc

REPO_ROOT = os.path.dirname(os.path.abspath(vc.__file__))
NPZ_DIR = os.path.join(REPO_ROOT, "reports", "kz_stage1")
JSON_DIR = NPZ_DIR
ARCHIVE_ROOT = os.path.join(REPO_ROOT, "evidence", "ptum_evidence_archive")

# Thresholds are engineering tolerances for output-grid diagnostics of the
# archived arrays (DOP853, rtol=1e-7,81 output points).  They are deliberately
# loose enough for output-grid finite differences but tight enough to catch a
# broken convention or a corrupted array.
FRIEDMANN_MAX_REL = 1.0e-9
CONTINUITY_MAX_REL = 1.0e-3
EXPANSION_MAX_REL = 1.0e-3
SCALAR_REPRO_MAX_REL = 1.0e-12
FORMATION_TAU_MAX_ABS = 1.0e-12


@pytest.fixture(scope="module")
def conventions() -> dict:
    return vc.conventions_snapshot(REPO_ROOT)


@pytest.fixture(scope="module")
def energy() -> dict:
    return vc.stage1_energy_residuals(NPZ_DIR)


@pytest.fixture(scope="module")
def reproduction() -> dict:
    return vc.stage1_json_reproduction(NPZ_DIR, JSON_DIR)


@pytest.fixture(scope="module")
def archive() -> dict:
    return vc.archive_integrity(ARCHIVE_ROOT)


def test_conventions_m_pl_pinned(conventions):
    assert conventions["M_PL_GeV_reduced"] == 2.435e18
    assert conventions["M_PL_is_reduced_planck"] is True


def test_conventions_metric_signature_pinned(conventions):
    assert conventions["metric_signature_standard"] == "(-+++)"
    assert conventions["main_tex_declares_minus_plus_plus_plus"] is True
    # The obsolete (+---) must not appear in main.tex at all.
    assert conventions["main_tex_obsolete_plus_minus_minus_minus_occurrences"] == 0
    assert conventions["status"].startswith("VALIDATED")


def test_stage1_friedmann_consistency(energy):
    assert energy["worst_friedmann"] < FRIEDMANN_MAX_REL, energy["worst_friedmann"]


def test_stage1_continuity_consistency(energy):
    # Integral form: robust to output-grid undersampling of the fast
    # preheating oscillations (the FD value is reported as a diagnostic only).
    assert energy["worst_continuity_integral"] < CONTINUITY_MAX_REL, energy[
        "worst_continuity_integral"
    ]


def test_stage1_expansion_consistency(energy):
    assert energy["worst_expansion"] < EXPANSION_MAX_REL, energy["worst_expansion"]


def test_stage1_energy_rows_complete(energy):
    labels = {row["label"] for row in energy["rows"]}
    assert labels == set(vc.STAGE1_LABELS)
    for row in energy["rows"]:
        assert row["npz_sha256"]
        assert row["n_points"] == 81
        assert row["tau_range"] == [0.0, 20.0]


def test_stage1_json_reproduction_scalars(reproduction):
    assert reproduction["worst_scalar_rel_diff"] < SCALAR_REPRO_MAX_REL, reproduction[
        "worst_scalar_rel_diff"
    ]


def test_stage1_json_reproduction_formation(reproduction):
    assert reproduction["worst_formation_tau_abs_diff"] < FORMATION_TAU_MAX_ABS
    # formation_tau is a sampled grid value: the diff must be exactly on-grid.
    for row in reproduction["rows"]:
        assert row["tau_grid_ok"] is True


def test_stage1_psi_history_dtype_characterization(reproduction):
    # Characterization test: archived psi_history is float64 while the
    # canonical producer script writes float32 (documented Düzeltme-B finding).
    # This pins the CURRENT state; if someone regenerates NPZs as float32 the
    # test fails and forces an explicit archive-version decision.
    assert reproduction["psi_history_dtypes"] == ["float64"]


def test_archive_sha256sums_all_verified(archive):
    assert archive["status"] == "VERIFIED", archive
    assert archive["entries_mismatched"] == []
    assert archive["entries_missing"] == []
    assert archive["entries_ok"] >= 66


def test_gate_policies_not_elevated():
    result = vc.gate_policy_flags(REPO_ROOT)
    not_present = [r for r in result["rows"] if not r["present"]]
    assert result["all_unelevated"] is True, not_present
