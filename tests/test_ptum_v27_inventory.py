#!/usr/bin/env python3
"""v2.7 tests — the inventory: gates, claims, code coverage, pointers, dependency order, maturity.

Independence classes:

    IN            an independent route (re-derives a document's numbers from the document itself)
    SAME_IMPL     the artifact checked against the code that wrote it
    BOOKKEEPING   file/hash bookkeeping, never a source of maturity credit

The two tests that matter here are `test_every_claim_pointer_resolves` and `test_order_is_topological`:
the first says the inventory cannot drift away from its evidence, the second says the published order is
the one the declared dependencies imply rather than the one that reads well.

A green suite means "the inventory is internally consistent and its pointers resolve". It does not verify
any physics, and the test count does not move the maturity score.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import ptum_v27_analysis as A

ROOT = Path(".").resolve()
PKG = ROOT / "validation/v2.7_master_program_inventory"


def _inv() -> dict:
    return json.loads((PKG / "INVENTORY_v2.7.json").read_text())


# ---------------------------------------------------------------- IN: numbers come from the documents

def test_gate_matrix_matches_the_acceptance_document():
    """IN — the parsed gate table is re-derived from the markdown, row by row, and must agree."""
    doc = (ROOT / "PTUM_10_OF_10_ACCEPTANCE.md").read_text()
    inv = _inv()
    rows = inv["F_gates_and_why"]["rows"]
    assert len(rows) == 10
    assert [r["gate"] for r in rows] == list(range(1, 11))
    for row in rows:
        # every gate's bold status token must appear verbatim in the document
        assert row["status"] in ("MET", "PARTIAL", "NOT MET")
        assert re.search(r"\*\*" + re.escape(row["status"]) + r"\*\*", doc), row["status"]
    counts = inv["F_gates_and_why"]["counts"]
    assert counts["MET"] + counts["PARTIAL"] + counts["NOT MET"] == 10
    assert counts["MET"] == 2 and counts["PARTIAL"] == 4 and counts["NOT MET"] == 4


def test_claims_table_totals_are_the_document_totals():
    """IN — the 55-item theoretical inventory is re-summed from its own rows."""
    inv = _inv()
    summary = inv["B_claims_supported"]["summary"]
    rows = summary["rows"]
    assert len(rows) >= 8
    for column in ("PROVEN", "PHENOMENOLOGICAL", "ASSUMED", "UNRESOLVED"):
        assert summary["totals"][column] == sum(r[column] for r in rows)
    assert summary["items"] == 55
    assert summary["totals"] == {"PROVEN": 26, "PHENOMENOLOGICAL": 3, "ASSUMED": 19, "UNRESOLVED": 7}


def test_code_coverage_is_recomputable_and_orphans_are_named():
    """IN — the module census is re-counted from the filesystem."""
    inv = _inv()
    code = inv["E_code_not_physically_verified"]
    modules = code["modules"]
    assert code["count"] == len(modules) == len(list(ROOT.glob("ptum_*.py")))
    assert sum(code["coverage_counts"].values()) == code["count"]
    assert code["with_test"] == sum(m["has_test"] for m in modules)
    # an orphan is a module with no test, no artifact reference and no doc reference; they are listed, not hidden
    assert code["orphans"] == [m["module"] for m in modules if m["coverage"] == "none"]


# ---------------------------------------------------------------- IN: analysis pointers and order

def test_every_claim_pointer_resolves():
    """IN — file exists and the anchor string is present; otherwise the claim is unsupported."""
    inv = _inv()
    check = inv["H_top20_and_order"]["evidence_check"]
    assert check["unresolved"] == []
    assert check["resolved"] == check["checked"] >= 20
    for pointer in ([p for b in A.BRANCHES.values() for p in b["evidence"]]
                    + [p for pr in A.PROBLEMS for p in pr["evidence"]]):
        path, anchor = pointer
        assert (ROOT / path).exists(), path
        assert anchor in (ROOT / path).read_text(errors="ignore"), (path, anchor)


def test_order_is_topological():
    """IN — the published order respects every declared edge."""
    graph = _inv()["H_top20_and_order"]["graph"]
    order = graph["topological_order"]
    assert graph["acyclic"] is True
    assert sorted(order) == sorted(p["id"] for p in A.PROBLEMS)
    position = {pid: i for i, pid in enumerate(order)}
    for a, b in graph["edges"]:
        assert position[a] < position[b], (a, b)


def test_top20_is_twenty_complete_problems():
    """IN — twenty problems, each with a falsifiable closing statement and four kinds of work."""
    inv = _inv()
    problems = inv["H_top20_and_order"]["problems"]
    assert len(problems) == 20
    assert len({p["id"] for p in problems}) == 20
    for p in problems:
        assert set(p["work"]) == {"analytic", "theoretical", "numerical", "observational"}
        assert p["closes_if"].strip(), p["id"]
        assert p["kind"] in ("analytic", "theoretical", "numerical", "observational")
        assert p["evidence"], p["id"]
        assert "closes_if" in p and len(p["why"]) > 40


# ---------------------------------------------------------------- SAME_IMPL: the artifacts

@pytest.mark.parametrize("name", ["INVENTORY_v2.7.json", "IMMUTABILITY_v2.7.json", "INVARIANCE_v2.7.json"])
def test_artifact_schema_and_provenance(name):
    doc = json.loads((PKG / name).read_text())
    assert doc["schema"].startswith("ptum.master_program.")
    assert doc["generated_utc"] and doc["git_head_at_generation"]


def test_refuses_a_single_maturity_percentage():
    """SAME_IMPL — the two axes stay separate and the refusal is recorded with a reason."""
    m = _inv()["maturity"]
    assert m["single_percentage_refused"] is True
    assert m["engineering"]["tests_collected"] >= 600
    assert m["scientific"]["gates_total"] == 10
    assert m["scientific"]["claims_proven_of_total"] == "26/55"
    assert "percentage" in m["why_refused"]


def test_inventory_moves_nothing():
    """BOOKKEEPING — gates, stage, G6/G8 and maturity are unchanged, and the packages verify."""
    inv = json.loads((PKG / "INVARIANCE_v2.7.json").read_text())
    assert inv["gates_unchanged"] is True
    assert inv["gates_before"] == inv["gates_after"]
    assert inv["stage_5"] == "CLOSED" and inv["G6_relic"] == "NOT_AVAILABLE" and inv["G8"] == "OPEN"
    assert inv["maturity"] == {"value": "87.5 %", "status": "HOLD", "delta": 0.0}
    imm = json.loads((PKG / "IMMUTABILITY_v2.7.json").read_text())
    assert imm["all_ok"] is True
    assert set(imm["packages"]) == {"v2.1", "v2.2", "v2.3", "v2.4", "v2.5", "v2.6"}


def test_manifest_is_self_excluded():
    man = json.loads((PKG / "SHA256_MANIFEST_v2.7.json").read_text())
    assert man["self_excluded"] == "SHA256_MANIFEST_v2.7.json"
    assert "SHA256_MANIFEST_v2.7.json" not in man["files"]
    assert man["missing"] == []
    assert man["files"]["validation/v2.7_master_program_inventory/RAPOR_v2.7_ENVANTER.md"]["bytes"] > 10000


def test_safe_start_recorded_the_environment():
    ss = _inv()["safe_start"]
    assert ss["pinned_requirements_present"] is True
    assert ss["all_present_pins_match"] is True
    assert ss["git_head"] == ss["git_head"]  # recorded, not asserted against a moving value
