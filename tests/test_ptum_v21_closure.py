#!/usr/bin/env python3
"""v2.1 closure tests.

Each test names its independence class in the docstring. None of them re-runs a ladder; they
check the *artifacts* and the *algebra* the artifacts rest on, so the suite stays fast and
cannot drift into "a test passed, therefore the physics is right".

Independence classes
    IN                    an independent route (analytic, RK4, or arithmetic)
    SAME_IMPL             the same implementation checked against itself
    BOOKKEEPING           file/hash/test bookkeeping, never a source of maturity credit
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
V21 = ROOT / "validation/v2.1_uv_solver_reconciliation"
V20 = ROOT / "validation/v2.0_chain_closure"


def load(name: str) -> dict:
    path = V21 / name
    assert path.is_file(), f"missing v2.1 artifact: {name}"
    return json.loads(path.read_text())


def test_thresholds_are_pre_registered_and_immutable():
    """IN. The convergence thresholds are hashed in the artifact; relaxing them after the fact
    would change the hash and fail here."""
    import ptum_g6_uv_closure_v21 as g6

    art = load("G6_UV_CONVERGENCE_CLOSURE_v2.1.json")
    live = hashlib.sha256(json.dumps(g6.THRESHOLDS, sort_keys=True).encode()).hexdigest()
    assert art["thresholds_sha256"] == live
    assert art["pre_registered_thresholds"] == g6.THRESHOLDS
    assert art["thresholds_declared_before_run"] is True


def test_estimator_algebra_is_exact_on_analytic_states():
    """IN. Vacuum gives n = 0 and a squeezed state gives |beta|^2, with no producer call."""
    omega = 2.0
    t = np.linspace(0.0, 3.0, 2001)
    x = np.exp(-1j * omega * t) / math.sqrt(2.0 * omega)
    xd = -1j * omega * x
    n_vac = (np.abs(xd) ** 2 + omega**2 * np.abs(x) ** 2) / (2 * omega) - 0.5
    assert np.max(np.abs(n_vac)) < 1e-14

    r = 0.37
    beta, alpha = r / math.sqrt(1 - r**2), 1.0 / math.sqrt(1 - r**2)
    xs = (alpha * np.exp(-1j * omega * t) + beta * np.exp(1j * omega * t)) / math.sqrt(2 * omega)
    xds = -1j * omega * (alpha * np.exp(-1j * omega * t) - beta * np.exp(1j * omega * t)) / math.sqrt(2 * omega)
    n_sq = (np.abs(xds) ** 2 + omega**2 * np.abs(xs) ** 2) / (2 * omega) - 0.5
    assert abs(float(np.max(n_sq)) - beta**2) < 1e-13


def test_second_order_adiabatic_form_is_the_verified_one():
    """IN. The accepted second-order frequency and the rejected v2.0 truncation are compared on
    the identity residual; the accepted form must win by the recorded factor."""
    art = load("G6_UV_CONVERGENCE_CLOSURE_v2.1.json")
    an = art["estimator_analytic_validation"]
    assert an["identity_improvement_factor"] > art["pre_registered_thresholds"]["identity_improvement"]
    assert an["identity_residual_order2"] < an["identity_residual_order0"]
    # the rejected form (extra power of omega) must not reduce the residual at all
    assert an["identity_residual_rejected_form"] > 0.5 * an["identity_residual_order0"]


def test_no_adiabatic_order_is_uv_converged():
    """SAME_IMPL. The declared finding: neither estimator converges and the conclusion says so."""
    art = load("G6_UV_CONVERGENCE_CLOSURE_v2.1.json")
    concl = art["part_D_conclusion"]
    assert concl["producer_uv_converged"] is False
    assert concl["second_order_uv_converged"] is False
    assert concl["gate6"] == "NOT MET"
    tail = art["part_B_convergence_metrics"]["tail_index"]
    assert all(p < 3.0 for p in tail.values()), tail
    assert art["verdict"]["gate6"].startswith("NOT MET")


def test_certification_and_findings_are_separated():
    """SAME_IMPL. Every certification check passes; the two cutoff checks fail *as the finding*."""
    art = load("G6_UV_CONVERGENCE_CLOSURE_v2.1.json")
    cert = set(art["checks_semantics"]["certification_prefixes"])
    failing = {k for k, v in art["checks"].items() if not v["pass"]}
    assert art["certification_all_pass"] is True
    assert failing == {"U5_cutoff_convergence_of_the_producer_estimator",
                       "U6_cutoff_convergence_of_the_second_order_estimator"}


def test_bdf_repair_holds_across_the_parameter_grid():
    """IN + SAME_IMPL. 36 configurations, no negative density, bit-preserved legacy default."""
    art = load("G8_BDF_ROBUSTNESS_v2.1.json")
    assert art["all_checks_pass"] is True
    assert art["axes"]["configurations"] == len(art["rows"]) == 36
    for row in art["rows"]:
        assert row["scale_aware"]["min_rho_r"] >= -1e-30
        assert row["scale_aware"]["min_rho_c"] >= -1e-30
        assert row["scale_aware"]["entropy_min_step"] >= -1e-9
    assert art["checks"]["R7_legacy_default_is_bit_preserved"]["pass"] is True


def test_dimensional_validity_is_reported_separately_from_physics():
    """IN. Every field is dimensionally checked; a dimensional pass is never a physics pass."""
    art = load("G6_G8_DIMENSIONAL_AND_PHYSICAL_AUDIT_v2.1.json")
    rows = art["rows"]
    assert len(rows) >= 9
    for row in rows:
        assert row["dimensional_validity"] == "PASS", row["field"]
        assert row["source_equation"] and row["target_equation"] and row["conversion_formula"]
        assert row["physical_correctness"] is not None
    omega = next(r for r in rows if r["field"] == "Omega_chi_h2")
    assert omega["physical_correctness"].startswith("NO")
    assert omega["value"] / 0.12 > 1e30
    assert art["summary"]["dimensional_validity"] == "PASS for every field"
    assert art["summary"]["physical_correctness"].startswith("FAIL")


def test_no_quantity_may_be_called_a_total_width():
    """BOOKKEEPING of an absence: the inventory is incomplete, so the total width is withdrawn."""
    art = load("DECAY_CHANNEL_COMPLETENESS_v2.1.json")
    assert art["inventory_complete"] is False
    assert art["may_be_called_total_width"] is False
    assert set(art["missing_channels"]) == {"C2", "C6", "C7", "C8"}
    assert art["phase_ambiguous_channels"] == ["C3", "C4"]
    assert art["sum_matches_quoted"] is True


def test_end_to_end_chain_does_not_close():
    """IN + SIMC. The arithmetic closes; S4 fails; the artifact says both."""
    art = load("END_TO_END_CHAIN_REPRODUCTION_v2.1.json")
    links = {link["id"]: link for link in art["links"]}
    assert art["chain_closed"] is False
    assert links["S4"]["status"] == "FAIL"
    assert links["S4"]["output"]["ratio_to_observed"] > 1e30
    assert links["S5"]["sourced"] is False
    for link in art["links"]:
        assert link["unit_checked"] is True and link["hashed"] is True


def test_maturity_is_held_at_the_baseline():
    """BOOKKEEPING. 87.5 % is the baseline; no artifact in this package may move it."""
    art = load("MATURITY_REASSESSMENT_v2.1.json")
    assert art["baseline"]["percent"] == 87.5
    assert art["score"]["percent"] == 87.5
    assert art["score"]["delta"] == 0.0
    assert art["score"]["decision"] == "HOLD"
    assert art["gate5"] == "NOT MET" and art["stage5"] == "CLOSED"
    assert art["gate_deltas"] == []
    assert all(item["counted_as_e4"] is False for item in art["new_evidence"])


def test_previous_evidence_is_untouched():
    """BOOKKEEPING. The v2.0 files that are tracked must still match their recorded hashes."""
    manifest = V20 / "SHA256_MANIFEST_v1.0.txt"
    assert manifest.is_file()
    checked = 0
    for line in manifest.read_text().splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        digest, rel = parts
        path = V20 / rel
        if not path.is_file():
            continue  # listed-but-untracked rows are recorded in PROVENANCE_RECONCILIATION
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        assert got == digest, rel
        checked += 1
    assert checked >= 3, "the three tracked v2.0 files must still verify"


def test_every_manifest_file_is_tracked():
    """BOOKKEEPING. The v2.0 failure mode: evidence that exists on disk but was never committed.
    Every file in the v2.1 manifest must be tracked by git, and no v2.1 artifact may be ignored."""
    import subprocess

    manifest = (V21 / "SHA256_MANIFEST_v2.1.txt").read_text().splitlines()
    listed = [line.split(None, 1)[1] for line in manifest
              if line and not line.startswith("#") and len(line.split(None, 1)) == 2]
    assert len(listed) >= 30, listed
    out = subprocess.run(["git", "ls-files", "--full-name", str(V21.relative_to(ROOT))],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    tracked = {Path(line) for line in out.split() if line}
    prefix = V21.relative_to(ROOT)
    missing = [rel for rel in listed if (prefix / rel) not in tracked]
    assert not missing, f"listed in the manifest but not tracked: {missing[:5]}"
    ignored = subprocess.run(["git", "status", "--porcelain", "--ignored", str(V21)],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert "!! " not in ignored, [ln for ln in ignored.splitlines() if ln.startswith("!! ")][:5]


def test_every_v2_1_json_declares_schema_and_boundaries():
    """BOOKKEEPING. No artifact may be added without the schema and boundary block."""
    files = sorted(V21.glob("*.json"))
    assert len(files) >= 10, [f.name for f in files]
    for path in files:
        doc = json.loads(path.read_text())
        assert "schema" in doc, path.name
        if path.name in {"PROVENANCE_RECONCILIATION_v2.1.json", "TEST_COUNT_RECONCILIATION_v2.1.json",
                         "TEST_NODEID_DELTA_v2.1.json", "START_INVENTORY_v2.1.json"}:
            continue
        assert "boundaries" in doc, path.name
