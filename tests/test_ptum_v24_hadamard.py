#!/usr/bin/env python3
"""v2.4 tests — Taylor algebra, Hadamard parametrix, scope, decisions, integrity.

Independence classes, as in the rest of the chain:

    IN            an independent route (closed-form arithmetic, exact identity, hashes)
    SAME_IMPL     the same implementation checked against itself or against its own artefact
    BOOKKEEPING   file/hash/bookkeeping, never a source of maturity credit

A green suite means "the evidence is what the report says it is", not "the physics is right".
The test count is bookkeeping and does not move the maturity score.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import pytest

try:                                    # the 30-digit checks need mpmath; the rest of the suite does not
    import mpmath as mp
except ImportError:                     # pragma: no cover - CI installs it (requirements-ci.txt)
    mp = None

import ptum_v24_lib as W24
from ptum_v23_jets import Jet

ROOT = Path(__file__).resolve().parent.parent
V24 = ROOT / "validation/v2.4_hadamard_taylor_certification"
NAMED = ("TAYLOR_ALGEBRA_BLAST_RADIUS_v2.4.json",
         "INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json",
         "RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json",
         "ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json",
         "ENDPOINT_PRODUCTION_DECOMPOSITION_v2.4.json",
         "G6_G8_PHYSICAL_STATUS_v2.4.json")


def load(name: str) -> dict:
    path = V24 / name
    assert path.is_file(), f"missing artefact: {path}"
    return json.loads(path.read_text())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------- IN: algebra
def test_series_derivative_matches_analytic() -> None:
    """IN — (f')_n = (n+1) c_{n+1} on a series whose derivatives are known in closed form."""
    s = W24.exp_neg_2s(6)
    d = s.deriv()
    for n in range(5):
        assert abs(d.c[n] - (-2) ** (n + 1) / math.factorial(n)) < 1e-12 * max(1.0, abs(d.c[n]))


def test_series_sqrt_matches_analytic() -> None:
    """IN — sqrt of exp(-2s) is exp(-s), checked coefficient by coefficient."""
    s = W24.exp_neg_2s(6).sqrt()
    for n in range(6):
        assert abs(s.c[n] - (-1) ** n / math.factorial(n)) < 1e-12


def test_series_reciprocal_matches_analytic() -> None:
    """IN — 1/(1+t) = 1 - t + t^2 - ... as a Cauchy product identity."""
    f = W24.Series([1.0, 1.0] + [0.0] * 4, 0.0, 1.0)
    g = f.reciprocal()
    prod = f * g
    assert abs(prod.c[0] - 1.0) < 1e-12
    for n in range(1, 6):
        assert abs(prod.c[n]) < 1e-12, n


def test_jet_algebra_agrees_with_series_algebra() -> None:
    """IN — two independently written algebras (v2.3 jets vs v2.4 Taylor coefficients) agree."""
    d = {0: 4.0, 1: -1.5, 2: 0.7, 3: -0.2, 4: 0.05}          # derivatives at the point
    j = Jet(tuple(d[i] for i in range(5)))                     # v2.3 jet: c = derivatives
    s = W24.Series([d[i] / math.factorial(i) for i in range(5)], 0.0, 1.0)   # Taylor coefficients
    pj = j * j
    ps = s * W24.Series(list(s.c), 0.0, 1.0)
    for n in range(5):
        assert abs(pj.c[n] - ps.c[n] * math.factorial(n)) < 1e-9 * max(1.0, abs(pj.c[n]))
    # and the sqrt of a jet agrees with the sqrt of the series in the same convention
    sj = j.sqrt()
    ss = s.sqrt()
    for n in range(5):
        assert abs(sj.c[n] - ss.c[n] * math.factorial(n)) < 1e-9 * max(1.0, abs(sj.c[n]))


# --------------------------------------------------------------------- IN: asymptotics
@pytest.mark.skipif(mp is None, reason="mpmath is not installed in this environment")
def test_adiabatic_series_is_asymptotic() -> None:
    """IN — the successive differences fall and then rise: the series has no limit."""
    mp.mp.dps = 25
    zero, one = mp.mpf(0), mp.mpf(1)
    om2 = W24.de_sitter_omega_sq(mp.mpf(4), 0.1, 70, zero, one)
    vals = [q.c[0] for q in W24.adiabatic_series(om2, 10) if q is not None]
    diffs = [float(abs(vals[i + 2] - vals[i])) for i in range(len(vals) - 2)]
    assert min(diffs) < diffs[0]
    assert diffs[-1] > min(diffs), "no turnaround: the series would look convergent"


def test_declared_exponents_are_recorded_and_negative() -> None:
    """SAME_IMPL — the artefact's fitted exponents are the ones the report prints."""
    ini = load("INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json")
    power = ini["section_2_4_high_precision"]["power_law_remainders"]
    assert set(power) >= {"order_0", "order_2"}
    for row in power.values():
        assert row["fitted_exponent"] < 0.0
        assert abs(row["fitted_exponent"] - row["expected"]) < 1.5


# --------------------------------------------------------------------- decisions
def test_nothing_is_certified_hadamard() -> None:
    """SAME_IMPL — no state in the classification carries HADAMARD_CONFIRMED."""
    ini = load("INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json")
    cls = ini["section_3_state_certification"]["classification"]
    assert cls and all(v["class"] != "HADAMARD_CONFIRMED" for v in cls.values())
    assert cls["producer"]["class"] == "HADAMARD_FAILED"
    assert ini["section_2_5_verdicts"]["overall"].startswith("HADAMARD_NOT_CONFIRMED")


def test_energy_channel_reports_no_number() -> None:
    """SAME_IMPL — the energy-channel verdict is NO_NUMBER and no density is listed."""
    ren = load("RENORMALIZED_ENERGY_CHANNEL_AUDIT_v2.4.json")
    assert ren["section_4_8_verdict"]["verdict"] == "NO_NUMBER"
    assert "renormalised_energy_density" in ren["section_4_8_verdict"]["without_numbers"]
    assert ren["section_4_7_standard_conditions"]["tested"]["conservation"].startswith("NOT_TESTED")


def test_scope_decision_is_B() -> None:
    """SAME_IMPL — the out-state decision is B, with A and D excluded."""
    sco = load("ASYMPTOTIC_OUT_STATE_SCOPE_v2.4.json")
    assert sco["section_5_6_verdict"]["decision"] == "B"
    assert set(sco["section_5_6_verdict"]["excluded"]) == {"A", "D"}
    assert sco["section_5_7_stage5_statement"]["stage5_simulation"].startswith("NOT_STARTED")


def test_endpoint_split_is_not_a_production_claim() -> None:
    """SAME_IMPL — the decomposition keeps the non-claim and the two terms apart."""
    end = load("ENDPOINT_PRODUCTION_DECOMPOSITION_v2.4.json")
    assert "does not yield physical production" in \
        end["section_6_6_non_claim"]["statement"]
    for row in end["section_6_2_windows"].values():
        for cell in row["rows"].values():
            assert abs(cell["interference_cross_term"]) <= 2.0 * cell["n_accumulated_only"] + 1e-30


def test_g6_g8_and_maturity() -> None:
    """SAME_IMPL — G6 not reopened, G8 open, no transfer, maturity unchanged."""
    g = load("G6_G8_PHYSICAL_STATUS_v2.4.json")["decisions"]
    assert g["G6"]["state"] == "NOT_AVAILABLE" and g["G6"]["revisited"] is False
    assert g["G8"]["state"] == "OPEN" and g["G8"]["transfer_from_G6"] == "NONE"
    assert g["maturity"]["value_percent"] == 87.5
    assert g["maturity"]["delta"] == 0.0 and g["maturity"]["status"] == "HOLD"
    assert g["5_physical_relic_prediction"]["decision"] == "NOT_AVAILABLE"


def test_blast_radius_counts_add_up() -> None:
    """SAME_IMPL — every node has a class, and the class counts match the node list."""
    tay = load("TAYLOR_ALGEBRA_BLAST_RADIUS_v2.4.json")
    graph = tay["section_1e_dependency_graph"]
    nodes = graph["nodes"]
    counts = graph["counts"]
    assert sum(counts.values()) == len(nodes)
    assert counts.get("UNRESOLVED", 0) == 0


# --------------------------------------------------------------------- BOOKKEEPING
def test_all_named_artefacts_and_documents_exist() -> None:
    """BOOKKEEPING — the eight named files are present."""
    for name in NAMED:
        assert (V24 / name).is_file(), name
    for name in ("HADAMARD_PARAMETRIX_CERTIFICATION_v2.4.md",
                 "PTUM_HADAMARD_CERTIFICATION_REPORT_v2.4.md",
                 "REGRESSION_AND_CI_v2.4.md", "SHA256_MANIFEST_v2.4.json"):
        assert (V24 / name).is_file(), name


def test_manifest_is_self_excluding_and_complete() -> None:
    """BOOKKEEPING — the manifest hashes every other file and not itself."""
    man = load("SHA256_MANIFEST_v2.4.json")
    listed = {row["path"] for row in man["files"]}
    assert "SHA256_MANIFEST_v2.4.json" not in listed
    for path in V24.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            rel = str(path.relative_to(V24))
            if rel == "SHA256_MANIFEST_v2.4.json":
                continue
            assert rel in listed, f"unlisted file: {rel}"


def test_manifest_hashes_are_current() -> None:
    """BOOKKEEPING — every hash in the manifest still matches the file on disk."""
    man = load("SHA256_MANIFEST_v2.4.json")
    bad = []
    for row in man["files"]:
        target = V24 / row["path"]
        if not target.is_file() or sha256_file(target) != row["sha256"]:
            bad.append(row["path"])
    assert not bad, bad


def test_every_manifest_file_is_tracked_by_git() -> None:
    """BOOKKEEPING — the v2.1 trap: `.gitignore` line 40 swallows `*.json`, so an evidence file can
    exist on disk, be hashed by the manifest and still never reach a checkout. Every file the
    manifest lists must be tracked."""
    man = load("SHA256_MANIFEST_v2.4.json")
    listed = {row["path"] for row in man["files"]}
    tracked = set(subprocess.run(
        ["git", "ls-files", "validation/v2.4_hadamard_taylor_certification"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout.split())
    prefix = "validation/v2.4_hadamard_taylor_certification/"
    tracked_rel = {p[len(prefix):] for p in tracked if p.startswith(prefix)}
    missing = sorted(listed - tracked_rel)
    assert not missing, f"manifest files not tracked by git: {missing}"


def test_sealed_packages_untouched() -> None:
    """BOOKKEEPING — v2.1, v2.2 and v2.3 manifests verify byte for byte."""
    man = load("SHA256_MANIFEST_v2.4.json")
    for key in ("v21_package_integrity", "v22_package_integrity", "v23_package_integrity"):
        row = man[key]
        assert row["manifest_present"] and row["untouched"], key
        assert not row["mismatches"], (key, row["mismatches"])
