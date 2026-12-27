#!/usr/bin/env python3
"""v2.7.1 tests — the audit of v2.7 and the P01 pre-registration packet.

Independence classes:

    IN            an independent route (the audit is re-derived from the sources, not from the artifacts)
    SAME_IMPL     the artifact checked against the code that wrote it
    BOOKKEEPING   file/hash bookkeeping, never a source of maturity credit

The tests that matter here:

* `test_report_and_artifact_disagreement_is_recorded` — the audit must keep reporting the v2.7
  report-vs-artifact inconsistency instead of smoothing it once someone fixes the prose;
* `test_preregistration_thresholds_are_frozen_and_justified` — every threshold carries a justification
  and an honest status, and the hash matches the file;
* `test_nothing_moved` — gates, stage, G6/G8, maturity, and no campaign started.

A green suite means "the audit is internally consistent and the pre-registration is frozen". It does not
verify any physics, and P01 remains `DESIGNED_NOT_RUN` no matter how many tests pass.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "validation/v2.7.1_inventory_audit/code"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

import ptum_p01_prereg as PRE  # noqa: E402
PKG = ROOT / "validation/v2.7.1_inventory_audit"
V27 = ROOT / "validation/v2.7_master_program_inventory"
LABELS = {"VERIFIED", "VERIFIED_WITH_LIMITATIONS", "INCONSISTENT",
          "NOT_INDEPENDENTLY_VERIFIED", "MISSING_EVIDENCE"}


def _json(name: str) -> dict:
    return json.loads((PKG / name).read_text())


# ---------------------------------------------------------------- IN: the audit is an audit

def test_all_ten_claims_are_audited_and_labelled():
    doc = _json("AUDIT_FINDINGS_v2.7.1.json")
    findings = doc["findings"]
    assert len(findings) == 10
    for key, f in findings.items():
        assert f["label"] in LABELS, key
        assert f["finding"].strip(), key
        assert f["measurement"].strip(), key
        assert f["consequence"].strip(), key
    counts = doc["label_counts"]
    assert sum(counts.values()) == 10


def test_every_finding_traces_to_a_raw_file():
    doc = _json("AUDIT_FINDINGS_v2.7.1.json")
    raw = set(doc["traceability"]["raw_files"])
    assert raw, "no raw files recorded"
    for name in raw:
        assert (PKG / "raw" / name).exists(), name
    # the four measurements the audit leans on hardest
    for required in ("claims_audit_v271.json", "code_audit_v271.json", "edges_audit_v271.json",
                     "pointer_support_v271.json", "falsifiability_v271.json", "p17_provenance_v271.json"):
        assert required in raw


def test_report_and_artifact_disagreement_is_recorded():
    """IN — the v2.7 report says 68/45; its own artifact says 69/44. The audit must keep saying so."""
    doc = _json("AUDIT_FINDINGS_v2.7.1.json")
    assert doc["findings"]["4_module_census_68_45_0"]["label"] == "INCONSISTENT"
    repro = doc["reproduction_of_v27"]
    assert repro["report_vs_artifact_consistent"] is False
    assert repro["code_census_report_says"]["test+artifact"] == 68
    assert repro["code_census_artifact_says"]["counts"]["test+artifact"] == 69
    # and the v2.7 package itself must be untouched
    assert _json("IMMUTABILITY_v2.7.1.json")["packages"]["v2.7"]["ok"] is True


def test_claims_item_level_gap_is_measured_not_assumed():
    claim = json.loads((PKG / "raw/claims_audit_v271.json").read_text())
    re_measured = claim["remeasured"]
    assert re_measured["table_totals"] == [26, 3, 19, 7]
    assert re_measured["table_total_sum"] == 55
    assert re_measured["enumerated_total"] == 36
    assert re_measured["items_without_item_level_listing"] == 19
    assert claim["agrees_with_v27_totals"] is True


def test_pointer_support_is_not_confused_with_resolution():
    ptr = json.loads((PKG / "raw/pointer_support_v271.json").read_text())
    assert ptr["checked"] == ptr["resolved"] == 33
    counts = ptr["support_counts"]
    assert sum(counts.values()) == 33
    assert counts.get("MISMATCH", 0) >= 1          # P02's D1.2 anchor
    assert counts.get("CITATION_ONLY", 0) >= 1     # B7's 'D2.1'
    assert counts.get("DIRECT", 0) >= 25


def test_edges_are_generated_from_the_declaration():
    edges = json.loads((PKG / "raw/edges_audit_v271.json").read_text())
    assert edges["consistent"] is False
    assert ["B1", "B7"] in edges["missing_from_published"]
    assert len(edges["declared_by_feeds"]) == 16
    assert len(edges["published_in_v27"]) == 15


def test_falsifiability_is_classified_per_problem():
    doc = json.loads((PKG / "raw/falsifiability_v271.json").read_text())
    assert len(doc["problems"]) == 20
    bad = {p["id"] for p in doc["problems"] if p["class"] == "NOT_FALSIFIABLE"}
    assert bad == {"P17", "P19"}
    for p in doc["problems"]:
        assert p["closes_if"].strip()
        if p["class"] != "FALSIFIABLE":
            assert p["note"], p["id"]


def test_p17_is_not_promoted_to_verified():
    p17 = json.loads((PKG / "raw/p17_provenance_v271.json").read_text())
    assert p17["arithmetic_check"]["implies_extra_parameters"] == 1
    assert p17["chains_present_in_tree"] == 0
    assert p17["cobaya_configs_in_tree"] == 0
    assert "NOT_INDEPENDENTLY_VERIFIED" in p17["verdict"]
    assert "sampled minimum" in p17["permitted_use"]


def test_gate_reconciliation_reports_rather_than_resolves():
    recon = _json("GATE_STATUS_RECONCILIATION_v2.7.1.json")
    assert len(recon["per_gate"]) == 10
    assert recon["unanimous"] is True
    assert recon["superseded_statements_found"], "the line-2066 hazard must stay recorded"
    for entry in recon["superseded_statements_found"]:
        assert entry["gate"] == 4 and entry["current"] == "MET"
        assert entry["line"] > 0


def test_maturity_axes_are_six_and_not_collapsed():
    mat = _json("MATURITY_AXES_v2.7.1.json")
    axes = mat["axes"]
    assert len(axes) == 6
    assert mat["single_percentage"] is None
    assert mat["historical_record"]["value"] == "87.5 %"
    assert mat["historical_record"]["preserved_verbatim"] is True
    for name, axis in axes.items():
        assert axis["value"] and axis["basis"], name


def test_evidence_ledger_covers_every_package():
    ledger = _json("EVIDENCE_LEDGER_v2.7.1.json")
    names = [e["package"] for e in ledger["entries"]]
    for required in ("v2.1_uv_solver_reconciliation", "v2.5_local_quantum_observables",
                     "v2.6_renormalization_stability_audit", "v2.7_master_program_inventory"):
        assert f"validation/{required}" in names
    for entry in ledger["entries"]:
        assert entry["does_not_establish"].strip()


# ---------------------------------------------------------------- SAME_IMPL: the pre-registration

def test_preregistration_thresholds_are_frozen_and_justified():
    pre = _json("P01_PREREGISTRATION_v1.0.json")
    payload = json.dumps(PRE.PREREG["thresholds"], sort_keys=True).encode()
    assert hashlib.sha256(payload).hexdigest() == pre["threshold_block_sha256"]
    assert pre["frozen_before_campaign"] is True
    assert pre["campaign_started"] is False
    assert pre["status"] == "DESIGNED_NOT_RUN"
    allowed = {"PRE_EXISTING_CODE_CONVENTION", "ANALYTIC_DERIVED", "NUMERICAL_RESOLUTION",
               "DESIGN_DECISION", "UNRESOLVED"}
    for t in PRE.PREREG["thresholds"]:
        assert t["status"] in allowed, t["name"]
        assert t["justification"].strip(), t["name"]
        assert t["where"].strip(), t["name"]
    # the one threshold that could not be justified must say so rather than carry a number
    unresolved = [t for t in PRE.PREREG["thresholds"] if t["status"] == "UNRESOLVED"]
    assert [t["name"] for t in unresolved] == ["pump_bound_vs_threshold"]


def test_preregistration_has_the_sixteen_required_headings():
    pre = _json("P01_PREREGISTRATION_v1.0.json")["preregistration"]
    required = ["model", "conventions", "dimensional_analysis", "fixed_parameters", "scanned_parameters",
                "volume_and_grid", "initial_conditions", "solver", "observables", "thresholds", "controls",
                "systematics", "independent_validation", "archiving", "failure_and_retry",
                "change_management"]
    for key in required:
        assert key in pre, key
    assert pre["research_question"] and pre["hypothesis_H1"] and pre["null_hypothesis_H0"]
    assert len(pre["falsifiers"]) >= 3


def test_outputs_to_other_branches_have_the_nine_fields():
    outputs = _json("P01_PREREGISTRATION_v1.0.json")["outputs_to_other_branches"]
    assert len(outputs) == 6
    need = ("source_data", "production_method", "parameters", "units", "numerical_uncertainty",
            "convergence", "independent_validation", "permitted_interpretation",
            "forbidden_interpretation")
    for o in outputs:
        for key in need:
            assert key in o, (o["id"], key)
        assert o["forbidden_interpretation"], o["id"]
    # nothing may be presented as measured before the campaign exists
    assert all(o.get("numerical_uncertainty", {}).get("value") is None for o in outputs)


def test_schema_matches_the_preregistration():
    schema = _json("P01_PARAMETERS_AND_ACCEPTANCE_SCHEMA.json")
    pre = _json("P01_PREREGISTRATION_v1.0.json")["preregistration"]
    assert schema["thresholds"] == pre["thresholds"]
    assert schema["fixed"] == pre["fixed_parameters"]
    assert schema["controls"] == pre["controls"]
    assert pre["grid_size"]["total_rows"] == 190


# ---------------------------------------------------------------- BOOKKEEPING

def test_nothing_moved():
    inv = _json("INVARIANCE_v2.7.1.json")
    assert inv["gates_unchanged"] is True
    assert inv["campaign_started"] is False
    assert inv["p01_status"] == "DESIGNED_NOT_RUN"
    assert inv["maturity"]["historical"] == "87.5 % HOLD delta 0.0"
    assert inv["maturity"]["single_percentage"] is None
    risks = _json("RISKS_AND_OPEN_DECISIONS_v2.7.1.json")["unchanged_constraints"]
    assert risks == {"PR36": "OPEN, not merged", "PR37": "DRAFT", "Gate 5": "NOT MET",
                     "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Stage-5": "CLOSED",
                     "G6_relic": "NOT_AVAILABLE", "G8": "OPEN",
                     "maturity_historical": "87.5 % HOLD delta 0.0"}


def test_manifest_and_immutability():
    man = _json("SHA256_MANIFEST_v2.7.1.json")
    assert man["self_excluded"] == "SHA256_MANIFEST_v2.7.1.json"
    assert "SHA256_MANIFEST_v2.7.1.json" not in man["files"]
    assert man["missing"] == []
    assert man["preregistration_threshold_sha256"] == _json("P01_PREREGISTRATION_v1.0.json")[
        "threshold_block_sha256"]
    imm = _json("IMMUTABILITY_v2.7.1.json")
    assert imm["all_ok"] is True
    assert set(imm["packages"]) == {"v2.1", "v2.2", "v2.3", "v2.4", "v2.5", "v2.6", "v2.7"}


def test_v27_originals_are_not_modified_by_the_audit():
    """BOOKKEEPING — the audited artifacts are byte-identical to the audited commit."""
    findings = _json("AUDIT_FINDINGS_v2.7.1.json")
    recorded = findings["audited_package"]
    for name, digest in recorded.items():
        assert hashlib.sha256((V27 / name).read_bytes()).hexdigest() == digest, name
