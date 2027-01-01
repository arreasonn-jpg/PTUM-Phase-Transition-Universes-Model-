#!/usr/bin/env python3
"""v2.5 tests — Hadamard state construction, local observables, transfer, decisions, integrity.

Independence classes:

    IN            an independent route (closed forms, exact identities, hashes)
    SAME_IMPL     the same implementation checked against itself or against its own artifact
    BOOKKEEPING   file/hash/bookkeeping, never a source of maturity credit

A green suite means "the evidence is what the report says it is", not "the physics is right". Nothing
here asserts a physical result, and the test count is bookkeeping which does not move the maturity score.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import pytest

try:
    import mpmath as mp
except ImportError:                                  # pragma: no cover - CI installs it
    mp = None

import ptum_v25_lib as X

ROOT = Path(__file__).resolve().parent.parent
V25 = ROOT / "validation/v2.5_local_quantum_observables"
NAMED = ("HADAMARD_STATE_CONSTRUCTION_v2.5.json",
         "RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json",
         "LOCAL_QUANTUM_OBSERVABLES_v2.5.json",
         "QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json",
         "BACKREACTION_VALIDITY_AUDIT_v2.5.json",
         "G6_G8_PHYSICAL_DECISION_v2.5.json")
MANIFEST = "SHA256_MANIFEST_v2.5.json"


def load(name: str) -> dict:
    path = V25 / name
    assert path.is_file(), f"missing artefact: {path}"
    return json.loads(path.read_text())


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------- #
# IN — independent routes
# --------------------------------------------------------------------------- #
def test_de_sitter_exact_solution_is_wronskian_normalised():
    """The closed-form mode and its derivative satisfy W = x* x' - x x'* = -i at 30 digits."""
    if mp is None:
        pytest.skip("mpmath not installed")
    mp.mp.dps = 30
    for K in (2.0, 8.0, 16.0):
        x, xd = X.exact_de_sitter(K, 0.1, 0.0)
        w = complex(mp.conj(x) * xd - x * mp.conj(xd))
        assert abs(w - (-1j)) < 1e-20, (K, w)


def test_the_optimal_truncation_deficit_falls_in_K():
    """IN: the closed-form model, no solver and no jets — the §2.4 monotonicity claim."""
    if mp is None:
        pytest.skip("mpmath not installed")
    d4 = X.truncation_deficit(4.0, 0.1)["optimal_deficit"]
    d8 = X.truncation_deficit(8.0, 0.1)["optimal_deficit"]
    d12 = X.truncation_deficit(12.0, 0.1)["optimal_deficit"]
    assert abs(d8) < abs(d4) and abs(d12) < abs(d8)
    assert abs(d4) < 1e-2, d4


def test_the_adiabatic_parameter_controls_the_smooth_weight():
    """IN: eps1 below eps_c means the series is usable, above it is not, and the switch is monotone."""
    eps = np.array([1e-4, 0.02, 0.2, 2.0, 20.0])
    w = X.smooth_weight(eps, eps_c=0.2, width=0.5)
    assert np.all(np.diff(w) < 0)
    assert w[0] > 0.99 and w[-1] < 0.01
    assert abs(w[2] - 0.5) < 1e-12


def test_the_split_sum_keeps_the_low_k_part_unsubtracted():
    """IN: the split prescription is a diagnostic — below k_c nothing is subtracted, above it the
    comparison state is. The expected value is recomputed here from the definition."""
    k = np.linspace(0.1, 20.0, 200)
    wk = np.full(k.size, 1.0)
    wk[0] = wk[-1] = 0.5
    rho_s = 1.0 / (1.0 + k ** 2)
    rho_a = 0.5 * rho_s
    md = {"k": k, "wk": wk, "pref": 1.0, "rho_s": rho_s, "rho_a": rho_a, "rho_a0": rho_a,
          "p_s": rho_s, "p_a": rho_a, "p_a0": rho_a,
          "chi2_s": rho_s, "chi2_a": rho_a, "chi2_a0": rho_a}
    for kc in (1.0, 2.0, 4.0, 8.0):
        lo = k < kc
        expected = float(np.sum(wk[lo] * k[lo] ** 2 * rho_s[lo])) + float(
            np.sum(wk[~lo] * k[~lo] ** 2 * (rho_s[~lo] - rho_a[~lo])))
        assert abs(X.split_sum(md, kc, "rho") - expected) < 1e-12
    # the prescription is not the physical one: it must not reproduce the fully subtracted total
    fully = float(np.sum(wk * k ** 2 * (rho_s - rho_a)))
    assert abs(X.split_sum(md, 8.0, "rho") - fully) > 1e-3


def test_the_report_quotes_the_measured_numbers():
    """IN: every decisive number in the document is present in the artifact that produced it."""
    stress = load("RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json")
    doc = (V25 / "PTUM_LOCAL_QUANTUM_FIELD_AUDIT_v2.5.md").read_text()
    end = stress["section_4_8_verdict"]["numbers_at_t_end"]
    assert f"{end['rho_ren_sub4']:.4e}" in doc
    assert f"{end['chi2_ren_sub4']:.4e}" in doc
    assert "DEFINED, NOT CERTIFIED" in doc
    assert "Gate 5 `NOT MET`" in doc


# --------------------------------------------------------------------------- #
# SAME_IMPL — the artifact against its own source
# --------------------------------------------------------------------------- #
def test_every_named_artifact_certifies():
    for name in NAMED:
        payload = load(name)
        assert payload["certification_all_pass"] is True, name
        certs = [k for k, v in payload["checks"].items() if v["kind"] == "certification"]
        assert certs and all(payload["checks"][k]["pass"] for k in certs), name


def test_the_six_decisions_are_the_ones_the_report_states():
    dec = load("G6_G8_PHYSICAL_DECISION_v2.5.json")["section_9_six_decisions"]
    assert len(dec) == 6
    assert dec["1_hadamard_initial_state_constructed"]["decision"] == \
        "CONFIRMED_AS_A_MATHEMATICAL_CONSTRUCTION_ONLY"
    assert dec["2_renormalized_stress_energy_defined"]["decision"] == "DEFINED_NOT_CERTIFIED"
    assert dec["3_energy_density_numerically_independently_verified"]["decision"] == "NO"
    assert dec["4_backreaction_controlled"]["decision"] == "PARTIAL"
    assert dec["5_cosmological_energy_transfer_physically_closed"]["decision"] == "NO"
    assert dec["6_relic_density_definable"]["decision"] == "NO"


def test_no_relic_density_or_particle_number_was_produced():
    for name in NAMED:
        text = json.dumps(load(name))
        assert "relic_density_value" not in text
        assert "n_relic" not in text
    ladder = load("G6_G8_PHYSICAL_DECISION_v2.5.json")["section_7_the_ladder"]
    assert ladder["7_real_relic_density"]["status"] == "NOT_AVAILABLE"
    assert ladder["1_out_state"]["status"] == "NOT_AVAILABLE"


def test_the_gates_are_unchanged():
    payload = load("G6_G8_PHYSICAL_DECISION_v2.5.json")["gate_status"]
    assert payload["gate5"] == "NOT MET"
    assert payload["stage5"] == "CLOSED"
    assert payload["gate6"] == "NOT MET"
    assert payload["gate8"] == "PARTIAL"
    assert payload["g6_relic_prediction"] == "NOT_AVAILABLE"
    assert payload["g8_physical_chain"] == "OPEN"


def test_the_scheme_identity_is_a_uniform_offset_not_a_scatter():
    ident = load("RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json")["section_4_5_scheme_identity"]["measured"]
    rows = [v for k, v in ident.items() if "at_t0" in k]
    assert len(rows) == 2
    for row in rows:
        assert abs(row["relative_normalisation_offset"]) < 1e-7
        assert row["spread_of_the_per_mode_ratio_in_the_top_octave"] < 1e-7


def test_the_condition_numbers_are_reported_and_large():
    """The point-split density is a difference of large numbers; the artifact must say so."""
    table = load("RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json")["section_4_3_numbers"]
    conds = [v["state_order_2|sub4"]["cond"]["rho"] for v in table.values()]
    assert min(conds) > 1e3
    obs = load("LOCAL_QUANTUM_OBSERVABLES_v2.5.json")
    assert obs["section_5_2_what_is_not_derived"]["statement"].startswith("no particle number")


def test_the_transfer_closes_through_two_routes():
    numbers = load("QUANTUM_ENERGY_TRANSFER_AUDIT_v2.5.json")[
        "section_6_2_transfer_operator"]["numbers"]
    assert numbers["difference_of_the_two_Q_routes"] < 1e-6 * max(abs(numbers["Q_integral"]), 1e-30)
    assert abs(numbers["Q_abs_integral"]) >= abs(numbers["Q_integral"])


def test_the_test_field_conditions_are_quoted_with_their_window():
    back = load("BACKREACTION_VALIDITY_AUDIT_v2.5.json")
    assert back["section_6_6_test_field_condition"]["measured_criterion_1_max"] < 0.05
    assert back["section_6_6_test_field_condition"]["measured_criterion_2_max"] < 0.05
    assert "window" in back["section_6_6_test_field_condition"]["verdict"]
    assert back["section_6_8_verdict"]["backreaction_controlled"] == "PARTIAL"


def test_the_physical_state_is_not_labelled_hadamard():
    verdict = load("HADAMARD_STATE_CONSTRUCTION_v2.5.json")["section_3_verdict"]
    assert verdict["confirmed_status"].startswith("HADAMARD_CONFIRMED")
    assert "NOT Hadamard" in verdict["not_confirmed_status"] or "not Hadamard" in \
        verdict["not_confirmed_status"].lower()
    assert load("HADAMARD_STATE_CONSTRUCTION_v2.5.json")[
        "section_3_two_constructions"]["derivative_bottleneck"][
        "max_representable_derivative_order"] == 4


# --------------------------------------------------------------------------- #
# BOOKKEEPING — files, hashes, tracking
# --------------------------------------------------------------------------- #
def test_the_manifest_covers_every_file_and_excludes_itself():
    man = load(MANIFEST)
    listed = {row["path"] for row in man["files"]}
    on_disk = {str(p.relative_to(V25)) for p in V25.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    assert MANIFEST not in listed
    assert on_disk - {MANIFEST} == listed


def test_every_manifest_hash_matches_the_bytes_on_disk():
    man = load(MANIFEST)
    bad = [row["path"] for row in man["files"] if sha256(V25 / row["path"]) != row["sha256"]]
    assert not bad, bad


def test_the_manifest_digest_is_the_digest_of_the_hashes():
    man = load(MANIFEST)
    recomputed = hashlib.sha256(json.dumps(
        [{"path": row["path"], "sha256": row["sha256"]} for row in man["files"]],
        sort_keys=True).encode()).hexdigest()
    assert recomputed == man["manifest_digest_of_hashes"]


def test_every_manifest_file_is_tracked_by_git():
    """The v2.1 trap: an evidence file that exists on disk but never reaches a checkout."""
    man = load(MANIFEST)
    listed = {row["path"] for row in man["files"]}
    rel_root = "validation/v2.5_local_quantum_observables"
    tracked = set(subprocess.run(["git", "ls-files", rel_root], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout.split())
    tracked_rel = {p[len(rel_root) + 1:] for p in tracked if p.startswith(rel_root + "/")}
    missing = sorted(listed - tracked_rel)
    assert not missing, f"manifest files not tracked by git: {missing}"
    # the manifest records its own state; after the commit that adds the package it must be empty
    assert man["git_tracking"]["untracked_files"] == []


def test_the_earlier_packages_are_untouched():
    man = load(MANIFEST)
    for key in ("v21_package_integrity", "v22_package_integrity", "v23_package_integrity",
                "v24_package_integrity"):
        assert man[key]["untouched"] is True, key
        assert not man[key]["mismatches"], (key, man[key]["mismatches"])


def test_the_section_1_reverification_is_recorded():
    section = load(MANIFEST)["section_1_reverification"]
    assert section["manifests_all_untouched"] is True
    assert section["F24-D2_independent_check"]["reproduced"] is True
    assert section["F24-D3_reproduction"]["classification"] == "REPRODUCED_IN_SUBSTANCE_NOT_BITWISE"
    assert section["nothing_deleted"] is True
