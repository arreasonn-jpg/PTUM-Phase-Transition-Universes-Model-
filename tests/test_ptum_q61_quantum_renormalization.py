# -*- coding: utf-8 -*-
"""Q61 paketi icin stdlib-only testler (kanit JSON'larini dogrular).

Motor calistirilmaz (numpy/scipy gerektirmez); yalnizca uretilmis kanit dosyalari
ve paket tutarliligi kontrol edilir.
"""

import hashlib
import json
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(REPO, "validation",
                   "v2.7.30_q61_quantum_renormalization_backreaction_campaign")
EVID = os.path.join(PKG, "evidence")

EVIDENCE = [
    "Q61_PROVENANCE.json", "Q61_HADAMARD_FRAME.json", "Q61_STATE_CLASSIFICATION.json",
    "Q61_BACKGROUND_REPRODUCTION.json", "Q61_UV_CAMPAIGN.json",
    "Q61_STRESS_ENERGY.json", "Q61_CONSERVATION.json", "Q61_BACKREACTION.json",
    "Q61_ACCEPTANCE_MATRIX.json", "Q61_CHECKS.json", "Q61_SUMMARY.json",
]
REPORTS = [
    "Q61_EXECUTIVE_REPORT_TR.md", "Q61_HADAMARD_INITIAL_STATE_AUDIT_TR.md",
    "Q61_ADIABATIC_RENORMALIZATION_TR.md", "Q61_UV_CONVERGENCE_CAMPAIGN_TR.md",
    "Q61_STRESS_ENERGY_TENSOR_TR.md", "Q61_COVARIANT_CONSERVATION_TR.md",
    "Q61_QUANTUM_BACKREACTION_TR.md", "Q61_INTEGRATED_ACCEPTANCE_MATRIX_TR.md",
    "Q61_LIMITATIONS_AND_NEXT_CAMPAIGN_TR.md",
]
STATUSES = {"CLOSED", "CONDITIONALLY_CLOSED", "PARTIAL",
            "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS", "NOT_ESTABLISHED", "NOT_STARTED"}


def _load(name):
    path = os.path.join(EVID, name)
    assert os.path.exists(path), path
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.mark.parametrize("name", EVIDENCE)
def test_evidence_exists_and_parses(name):
    data = _load(name)
    assert isinstance(data, dict) and data


@pytest.mark.parametrize("name", REPORTS)
def test_report_exists(name):
    path = os.path.join(PKG, name)
    assert os.path.getsize(path) > 800


def test_package_layout():
    for sub in ("code", "evidence", "tests"):
        assert os.path.isdir(os.path.join(PKG, sub))
    assert os.path.exists(os.path.join(PKG, "SHA256SUMS"))
    assert os.path.exists(os.path.join(PKG, "Q61_MANIFEST.json"))
    assert os.path.exists(os.path.join(PKG, "README.md"))


def test_no_engine_import_of_prior_campaigns():
    src = open(os.path.join(PKG, "code",
                            "ptum_q61_quantum_renormalization.py"),
               encoding="utf-8").read()
    assert "import ptum_q" not in src
    assert "ptum_q60" not in src and "ptum_q59" not in src


def test_source_is_ascii():
    path = os.path.join(PKG, "code", "ptum_q61_quantum_renormalization.py")
    with open(path, "rb") as fh:
        fh.read().decode("ascii")


def _manifest():
    with open(os.path.join(PKG, "Q61_MANIFEST.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def test_manifest_hashes_match():
    man = _manifest()
    assert man["n_files"] >= 20
    for row in man["files"]:
        path = os.path.join(PKG, row["path"])
        assert os.path.exists(path), row["path"]
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert h == row["sha256"]


def test_manifest_does_not_list_itself():
    man = _manifest()
    names = {r["path"] for r in man["files"]}
    assert "SHA256SUMS" not in names and "Q61_MANIFEST.json" not in names
    assert "Q61_SUMMARY.json" not in names


def test_checks_all_recorded():
    ck = _load("Q61_CHECKS.json")
    assert ck["n_checks"] == len(ck["checks"])
    assert ck["n_passed"] == sum(1 for c in ck["checks"] if c["passed"])
    assert ck["n_passed"] >= ck["n_checks"] - 2


def test_matrix_rows_and_statuses():
    mx = _load("Q61_ACCEPTANCE_MATRIX.json")
    assert len(mx["rows"]) == 13
    for row in mx["rows"]:
        assert row["status"] in STATUSES
        assert row["evidence"]
    assert sum(mx["status_counts"].values()) == 13


def test_matrix_has_failure_rows():
    mx = _load("Q61_ACCEPTANCE_MATRIX.json")
    st = {r["id"]: r["status"] for r in mx["rows"]}
    assert st["A5"] == "NOT_ESTABLISHED"
    assert st["A12"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert st["A13"] == "NOT_STARTED"


def test_verdicts_present():
    s = _load("Q61_SUMMARY.json")
    for key in ("hadamard_initial_state", "adiabatic_renormalization",
                "uv_convergence", "stress_energy", "conservation",
                "backreaction", "research_question"):
        assert s["verdicts"][key]
    assert s["verdicts"]["uv_convergence"].startswith("UV_CONVERGENCE_NOT_ESTABLISHED")


def test_provenance_invariants():
    p = _load("Q61_PROVENANCE.json")
    assert len(p["main_tex_sha256"]) == 64
    assert p["prior_manifests"]["n_manifests"] >= 20
    assert p["prior_manifests"]["verified"] == p["prior_manifests"]["n_manifests"]
    assert p["canonical_constants"]["c_coupling"] == pytest.approx(8.6699664e-12, rel=1e-6)


def test_background_reproduction():
    b = _load("Q61_BACKGROUND_REPRODUCTION.json")
    assert b["rows"]["h_i"]["rel_diff"] < 1e-3
    assert b["rows"]["m2_i_over_mu2"]["rel_diff"] < 1e-6
    assert b["sign_change"]["m2_at_0p999_phi_c_over_mu2"] < 0.0


def test_uv_campaign_structure():
    u = _load("Q61_UV_CAMPAIGN.json")
    assert u["config"]["cutoffs"] == [256.0, 512.0, 1024.0, 2048.0, 4096.0]
    assert set(u["renormalized"]) == {
        "B0_ADIABATIC_1", "B1_PHASE_INVERTED", "B2_ADIABATIC_2",
        "B3_SQUEEZED_2", "B4_REAL_REST", "B5_ADIABATIC_4"}
    ex = u["exponents"]["B0_ADIABATIC_1"]
    assert ex["bare"]["rho"] > 3.0          # ciplak Lambda^4
    assert ex["4"]["rho"] > 1.0             # cikarma sonrasi da iraksiyor
    assert u["state_difference"]["B4_REAL_REST"]["exponent"] > 0.5


def test_uv_sources_separated():
    u = _load("Q61_UV_CAMPAIGN.json")
    assert "grid_dependence" in u and "quadrature_dependence" in u
    assert "ir_truncation" in u and "adiabatic_window_closure" in u
    assert u["quadrature_dependence"]["rel_diff"] < 1e-3
    assert u["adiabatic_window_closure"]["N_where_exceeds_grid"] < 12.0


def test_hadamard_frame_limits():
    h = _load("Q61_HADAMARD_FRAME.json")
    assert h["static_limit"]["4"]["rel_err"] < 1e-12
    assert abs(h["static_rho"]["4"] / h["static_rho"]["0"] - 1.0) < 1e-12
    assert h["jet_consistency"]["worst_rel"] < 1e-10


def test_state_classification_branches():
    s = _load("Q61_STATE_CLASSIFICATION.json")
    assert len(s["branches"]) == 6
    assert "B4_REAL_REST" in s["branches"]
    assert "hadamard_test" in s


def test_stress_energy_identity_and_signs():
    s = _load("Q61_STRESS_ENERGY.json")
    for br in ("B0_ADIABATIC_1", "B4_REAL_REST", "B5_ADIABATIC_4"):
        assert abs(s["branches"][br]["trace_identity_residual"]) < 1e-4
    assert isinstance(s["positivity"]["B0_ADIABATIC_1_rho_negative"], bool)


def test_conservation_exact_and_conditional():
    c = _load("Q61_CONSERVATION.json")
    assert c["identity"]["residual_bare"] < 1e-8
    assert c["identity"]["residual_renormalized"] > 1e-8
    assert c["exchange_divergence"]["psi2_exponent"] > 1.5
    assert 0.1 < c["mixed_counterterm"]["ratio"] < 10.0


def test_backreaction_missing_inputs():
    b = _load("Q61_BACKREACTION.json")
    assert len(b["missing_inputs"]) >= 5
    assert b["verdict"].startswith("BACKREACTION_STRUCTURALLY_WRITTEN")
    assert 0.0 < b["sensitivity"]["M_Pl"]["delta_m_phi2_over_m_phi2"] < 1.0


def test_prior_packages_untouched():
    for other in ("v2.7.29_q60_quantum_state_stress_energy_closure",
                  "v2.7.28_q59_tachyonic_growth_nonlinear_onset",
                  "v2.7.26_q571_energy_transfer_conservation_audit"):
        assert os.path.isdir(os.path.join(REPO, "validation", other))
