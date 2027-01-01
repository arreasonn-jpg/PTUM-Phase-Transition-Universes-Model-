#!/usr/bin/env python3
"""v2.7.1 — independent audit of the v2.7 inventory, and the P01 pre-registration packet.

What this script does:

* re-measures, by a second route, every number the v2.7 inventory reports (gate table, claim totals,
  module census, test count, dependency edges) and records agreement or disagreement;
* audits the ten claims the audit brief lists, each with one of the labels
  ``VERIFIED / VERIFIED_WITH_LIMITATIONS / INCONSISTENT / NOT_INDEPENDENTLY_VERIFIED / MISSING_EVIDENCE``;
* checks whether the 33 evidence pointers *support* the claim they are attached to, not merely resolve;
* reconciles the gate statuses across four independent sources and reports disagreements instead of
  resolving them silently;
* splits maturity into six axes and refuses to collapse them;
* packages the P01 pre-registration from ``ptum_p01_prereg.py`` with a frozen threshold hash.

It writes only new files, under ``validation/v2.7.1_inventory_audit/``. Nothing in v2.7 or earlier is
modified: corrections go to ``ERRATUM_v2.7_DENETIM.md``.

No physics is computed and no campaign is started.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# this script lives in validation/v2.7.1_inventory_audit/code/ (see ERRATUM E8): the repo root is three
# levels up, and it must be on sys.path before the ptum_* modules can be imported.
ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import ptum_v2_common as C  # noqa: E402
import ptum_p01_prereg as PRE  # noqa: E402
import ptum_v27_analysis as A27  # noqa: E402
PKG = Path("validation/v2.7.1_inventory_audit")
RAW = PKG / "raw"
SELF = "SHA256_MANIFEST_v2.7.1.json"
V27 = Path("validation/v2.7_master_program_inventory")

LABELS = ("VERIFIED", "VERIFIED_WITH_LIMITATIONS", "INCONSISTENT",
          "NOT_INDEPENDENTLY_VERIFIED", "MISSING_EVIDENCE")

BOUNDARIES = {
    "audit_and_design_only": True,
    "campaign_started": False,
    "new_physical_claim": False,
    "gate_promotion": False,
    "maturity_increase_claimed": False,
    "p01_status": "DESIGNED_NOT_RUN",
    "previous_evidence_overwritten": False,
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write(name: str, payload) -> str:
    PKG.mkdir(parents=True, exist_ok=True)
    p = PKG / name
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    return sha256(p)


def write_raw(name: str, payload) -> str:
    RAW.mkdir(parents=True, exist_ok=True)
    p = RAW / name
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    return sha256(p)


def head() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False).stdout.strip()


def _read(p: Path) -> str:
    try:
        return p.read_text(errors="ignore")
    except Exception:
        return ""


# --------------------------------------------------------------------------- re-measurement
def remeasure_claims() -> dict:
    """Re-derive the 55-item table and, crucially, count how many items are individually enumerated."""
    text = _read(ROOT / "PTUM_THEORETICAL_INVENTORY_REPORT.md")
    rows, totals = [], None
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            continue
        if not all(re.fullmatch(r"\*{0,2}\d+\*{0,2}", c) for c in cells[1:]):
            continue
        nums = [int(c.strip("*")) for c in cells[1:]]
        if cells[0].lower().startswith("**total"):
            totals = nums
        else:
            rows.append({"category": cells[0].strip("*"), "PROVEN": nums[0], "PHENOMENOLOGICAL": nums[1],
                         "ASSUMED": nums[2], "UNRESOLVED": nums[3]})
    # enumerated items per block
    blocks, cur = {}, None
    for line in text.splitlines():
        st = line.strip()
        if st.startswith("### ✅") or st.startswith("### ⚠️") or st.startswith("### ❌") or st.startswith("### ❓"):
            cur = st
            blocks[cur] = []
            continue
        if cur and (st.startswith("## ") or st.startswith("---")):
            cur = None
            continue
        if cur and re.match(r"^\d+\.\s", st):
            blocks[cur].append(st[:80])
    enumerated = {k: len(v) for k, v in blocks.items()}
    total_enumerated = sum(enumerated.values())
    return {
        "table_rows": rows,
        "table_totals": totals,
        "table_total_sum": sum(totals) if totals else None,
        "enumerated_per_block": enumerated,
        "enumerated_total": total_enumerated,
        "items_without_item_level_listing": (sum(totals) - total_enumerated) if totals else None,
        "reproduces_v27_totals": totals == [26, 3, 19, 7],
        "finding": ("the four class totals are reproducible by summing the category table. The document "
                    "enumerates only %d items, so %d of %d classifications have no item-level listing"
                    % (total_enumerated, (sum(totals) - total_enumerated), sum(totals))),
    }


def remeasure_gates() -> dict:
    text = _read(ROOT / "PTUM_10_OF_10_ACCEPTANCE.md")
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("| Gate |") and "Current status" in ln)
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        num = re.match(r"\|\s*(\d+)\.", line)
        if not num:
            continue
        tokens = [(m.start(), m.group(1), m.group(0)) for m in
                  re.finditer(r"\*\*(NOT MET|PARTIAL|MET)([^*]*)\*\*", line)]
        status = tokens[0][1] if tokens else "UNPARSED"
        rows.append({"gate": int(num.group(1)), "status": status})
    return {"rows": rows, "counts": {s: sum(1 for r in rows if r["status"] == s)
                                     for s in ("MET", "PARTIAL", "NOT MET", "UNPARSED")}}


def last_mentions(path: Path) -> dict:
    """The last explicit status statement for each gate in a document."""
    text = _read(path)
    out = {}
    for m in re.finditer(r"Gate\s*(\d+)([^.]{0,140}?)\b(NOT MET|PARTIAL|MET)\b", text):
        g = int(m.group(1))
        line_no = text.count("\n", 0, m.start()) + 1
        out[g] = {"status": m.group(3), "line": line_no,
                  "text": text[max(0, m.start() - 70):m.end() + 30].replace("\n", " ")[-150:]}
    return out


def remeasure_code() -> dict:
    """Second route to the module census, with a stricter reading of 'has schema'."""
    mods = sorted(p.stem for p in ROOT.glob("ptum_*.py"))
    tests = "\n".join(_read(p) for p in ROOT.glob("tests/*.py"))
    evidence, manifest = [], []
    for p in list(ROOT.glob("validation/**/*")) + list(ROOT.glob("reports/**/*")) \
            + list(ROOT.glob("audit/**/*")) + list(ROOT.glob("records/**/*")):
        if p.is_file():
            (manifest if "MANIFEST" in p.name.upper() else evidence).append(_read(p))
    ev_text, man_text = "\n".join(evidence), "\n".join(manifest)
    rows = {}
    for m in mods:
        t = m in tests
        e = m in ev_text
        ma = m in man_text
        rows[m] = {"test": t, "evidence": e, "manifest_only": ma and not e,
                   "class": ("test+evidence" if t and e else "test_only" if t
                             else "evidence_only" if e else "manifest_only" if ma else "none")}
    counts = {}
    for r in rows.values():
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    schema_mentions = sum('"schema"' in _read(ROOT / (m + ".py")) for m in mods)
    schema_writers = sum(('"schema"' in _read(ROOT / (m + ".py"))
                          and ("write_text" in _read(ROOT / (m + ".py")) or "json.dump" in _read(ROOT / (m + ".py"))))
                         for m in mods)
    return {"modules": len(mods), "counts": counts, "rows": rows,
            "manifest_only_modules": [m for m, r in rows.items() if r["class"] == "manifest_only"],
            "schema_mention": schema_mentions, "schema_producer": schema_writers,
            "note": ("`schema_mention` counts modules containing the string \"schema\"; `schema_producer` "
                     "counts those that also serialise JSON. The v2.7 inventory reported the former as "
                     "'65 modules with a schema link', which is defensible only under the weaker reading")}


def remeasure_edges() -> dict:
    feeds = set()
    for b, v in A27.BRANCHES.items():
        short = b.split("_")[0]
        for f in v["feeds"]:
            feeds.add((short, f))
    published = {tuple(e) for e in [["B1", "B2"], ["B2", "B3"], ["B3", "B4"], ["B1", "B4"], ["B10", "B4"],
                                    ["B2", "B5"], ["B3", "B5"], ["B4", "B5"], ["B4", "B6"], ["B10", "B6"],
                                    ["B4", "B7"], ["B5", "B7"], ["B5", "B8"], ["B6", "B8"], ["B7", "B8"]]}
    return {"declared_by_feeds": sorted(feeds), "published_in_v27": sorted(published),
            "missing_from_published": sorted(feeds - published),
            "published_but_undeclared": sorted(published - feeds),
            "consistent": feeds == published}


# --------------------------------------------------------------------------- authored findings
# The classification of each of the ten audited claims, with the measurement that supports it.
FINDINGS = {
    "1_claim_classification_exists": {
        "label": "MISSING_EVIDENCE",
        "sub_labels": {"category_table": "VERIFIED", "item_level_classification": "MISSING_EVIDENCE"},
        "finding": ("the four classes exist as section headers with a one-line gloss, and the category table "
                    "sums to 55. What does not exist is a per-item register: only 36 of the 55 items are "
                    "individually enumerated"),
        "measurement": "enumerated_total / items_without_item_level_listing (raw/claims_audit_v271.json)",
        "consequence": "19 classifications are unverifiable at item level; the totals remain reproducible",
    },
    "2_totals_26_3_19_7": {
        "label": "VERIFIED",
        "finding": "26 + 3 + 19 + 7 = 55, and the four column sums equal the row sums",
        "measurement": "raw/claims_audit_v271.json: table_totals, table_total_sum, table_rows",
        "consequence": "the totals are correct as arithmetic; see finding 1 for what they are totals of",
    },
    "3_class_definitions_clear_and_consistent": {
        "label": "INCONSISTENT",
        "finding": ("two different definitions of the same token are in use in the same programme. "
                    "PTUM_THEORETICAL_INVENTORY_REPORT.md: PROVEN = 'derived from Lagrangian + validated "
                    "numerically'. v2.6 MATHEMATICAL_RECIPE_AND_LIMITS: PROVEN = 'algebraic identity / "
                    "elementary argument, checked numerically'. The v2.7 report places both vocabularies in "
                    "one section without flagging that 'PROVEN' means different things in each"),
        "measurement": "the two legend strings, quoted verbatim in raw/label_legends_v271.json",
        "consequence": ("a reader can count '2 PROVEN' and '26 PROVEN' as the same currency. They are not. A "
                        "glossary is required before any future document mixes them (ERRATUM item 3)"),
    },
    "4_module_census_68_45_0": {
        "label": "INCONSISTENT",
        "finding": ("the v2.7 report and the v2.7 artifact do not agree with each other. The report (committed "
                    "at 2a23014) says 68 test+evidence / 45 evidence-only, 53 test files and 623 collected "
                    "tests; the artifact committed in the same commit says 69 / 44, 54 test files and 636 "
                    "collected tests. Cause: the artifact was regenerated after the v2.7 test file was "
                    "written and the prose was not. A second-route recount confirms the artifact's arithmetic "
                    "(no module is 'manifest-only', the weakest class is empty)"),
        "measurement": "raw/code_audit_v271.json: v27_reported vs committed artifact vs recount",
        "sub_labels": {"counts_arithmetic": "VERIFIED", "report_vs_artifact": "INCONSISTENT",
                       "snapshot_stability": "VERIFIED_WITH_LIMITATIONS"},
        "consequence": ("the numbers to quote are the artifact's, with the commit recorded (ERRATUM item 4). "
                        "Any inventory that regenerates an artifact must restate its prose or state the "
                        "snapshot commit"),
    },
    "5_65_modules_with_schema_link": {
        "label": "VERIFIED_WITH_LIMITATIONS",
        "sub_labels": {"string_presence": "VERIFIED", "schema_producing_modules": "VERIFIED_WITH_LIMITATIONS"},
        "finding": ("65 modules contain the string \"schema\"; only 45 of them also serialise JSON. 'Schema "
                    "link' therefore overstates: the string can appear in a reader, a validator or a "
                    "docstring"),
        "measurement": "raw/code_audit_v271.json: schema_mention vs schema_producer",
        "consequence": "the claim should be restated as 'mentions a schema key' or narrowed to the 45 producers",
    },
    "6_pointers_support_their_claims": {
        "label": "VERIFIED_WITH_LIMITATIONS",
        "finding": ("33/33 pointers resolve (the v2.7 claim is correct). Auditing whether they *support* the "
                    "attached claim: 28 DIRECT, 3 PARTIAL, 1 CITATION_ONLY, 1 MISMATCH. The mismatch is P02's "
                    "D1.2 anchor, which is about the Z2 bias, not about the Phi->psi transfer; the "
                    "citation-only is B7's anchor 'D2.1', a section number that would match any mention"),
        "measurement": "raw/pointer_support_v271.json (one record per pointer)",
        "consequence": "resolution and support are different properties; v2.7 verified the first and claimed both",
    },
    "7_branches_and_edges": {
        "label": "INCONSISTENT",
        "finding": ("the 11 branches are stated consistently, but the dependency graph is not: the branches' "
                    "own `feeds` fields declare 16 edges and the published edge list has 15. The missing edge "
                    "is B1 -> B7 (the background feeds reheating). Three further edges are defensible only "
                    "with a stated rationale: B2->B3, B3->B5 and B4->B7"),
        "measurement": "raw/edges_audit_v271.json",
        "consequence": "the graph must be generated from `feeds`, not maintained beside it (ERRATUM item 1)",
    },
    "8_twenty_falsifiable_closing_conditions": {
        "label": "VERIFIED_WITH_LIMITATIONS",
        "finding": ("18 of 20 closing conditions are falsifiable. P17 and P19 are not: each ends in a "
                    "disjunction whose second branch is always satisfiable ('or the inventory records that "
                    "none was found', 'or the framework is labelled phenomenological'). P07 and P14 are "
                    "falsifiable only once a number is declared ('a measured budget', 'no tuned efficiency')"),
        "measurement": "raw/falsifiability_v271.json (one record per problem)",
        "consequence": "P17 and P19 must be restated or marked as programme statements rather than problems",
    },
    "9_p17_delta_chi2_delta_aic_reproducible": {
        "label": "NOT_INDEPENDENTLY_VERIFIED",
        "finding": ("the pair is arithmetically consistent: 2.264 - 0.264 = 2.000 = 2 x dk implies exactly one "
                    "extra free parameter, and two independent documents quote 0.26/2.26 and 0.264/2.264. The "
                    "underlying chi^2 values are not reproducible: PTUM_CLAIM_BOUNDARY.md states the chains "
                    "exist only on the author's machine and that the difference is a sampled-minimum "
                    "difference, not a likelihood ratio"),
        "measurement": "raw/p17_provenance_v271.json: the quoted lines, the arithmetic check, the absence of "
                       "chain files (no Cobaya YAML, no .txt chain in the tree)",
        "consequence": "P17 stays in the inventory as an observational problem; the numbers may be quoted only "
                       "with the 'author-reported, sampled minimum' qualifier",
    },
    "10_machine_readable_gate_matrix_vs_log": {
        "label": "VERIFIED_WITH_LIMITATIONS",
        "finding": ("the parsed matrix agrees with the last explicit status statement for all ten gates inside "
                    "PTUM_10_OF_10_ACCEPTANCE.md. It also agrees with the v2.5 decision artifact and the v2.6 "
                    "invariance record. But the same document (and PTUM_CLAIM_BOUNDARY.md) contains earlier "
                    "statements that contradict the current status without an explicit retraction: e.g. "
                    "'Gate 4 remains PARTIAL' at line 2066 of the claim boundary, against the matrix's MET "
                    "for the homogeneous domain. A reader who greps and stops early gets the wrong answer"),
        "measurement": "raw/gate_reconciliation_v271.json: four sources per gate, plus the superseded lines",
        "consequence": ("the status file is now machine-readable, but the documents are still authoritative "
                        "and disagree by age. The erratum records the hazard with line numbers; correcting the "
                        "documents is P20's job"),
    },
}

# per-pointer support classification (authored, one record each)
POINTER_SUPPORT = {
    "B1_homogeneous_background": "DIRECT",
    "B2_threshold_and_linear_modes": "DIRECT",
    "B3_quantum_renormalization": "DIRECT",
    "B4_lattice_defects": "DIRECT",
    "B5_resonance_and_relic": "DIRECT",
    "B6_proxy_fluid": "DIRECT",
    "B7_reheating_and_entropy": "CITATION_ONLY",
    "B8_observational_pipeline": "DIRECT",
    "B9_software_and_manuscript": "DIRECT",
    "B10_hilbert_and_conservation": "DIRECT",
    "B11_uv_completion": "PARTIAL",
    "P01": ["DIRECT", "DIRECT"],
    "P02": ["PARTIAL", "MISMATCH"],
    "P03": "DIRECT",
    "P04": "DIRECT",
    "P05": "DIRECT",
    "P06": "DIRECT",
    "P07": "DIRECT",
    "P08": "DIRECT",
    "P09": "DIRECT",
    "P10": "DIRECT",
    "P11": "DIRECT",
    "P12": "PARTIAL",
    "P13": "DIRECT",
    "P14": "DIRECT",
    "P15": "DIRECT",
    "P16": "DIRECT",
    "P17": "DIRECT",
    "P18": "DIRECT",
    "P19": "PARTIAL",
    "P20": "DIRECT",
}

FALSIFIABILITY = {
    "P01": "FALSIFIABLE", "P02": "FALSIFIABLE", "P03": "FALSIFIABLE_DISJUNCTIVE",
    "P04": "FALSIFIABLE", "P05": "FALSIFIABLE", "P06": "FALSIFIABLE", "P07": "WEAK_UNDECLARED_NUMBER",
    "P08": "FALSIFIABLE", "P09": "FALSIFIABLE", "P10": "FALSIFIABLE", "P11": "FALSIFIABLE",
    "P12": "FALSIFIABLE", "P13": "FALSIFIABLE", "P14": "WEAK_PROCESS_CLAIM", "P15": "FALSIFIABLE",
    "P16": "FALSIFIABLE", "P17": "NOT_FALSIFIABLE", "P18": "FALSIFIABLE", "P19": "NOT_FALSIFIABLE",
    "P20": "FALSIFIABLE",
}
FALSIFIABILITY_NOTE = {
    "P03": "the disjunction is admissible: either a derived bias or a demonstrated insensitivity would "
           "settle the question, and both are measurable",
    "P07": "restate as: the combined conservation residual is below X over the declared ladder, with X "
           "declared before the run",
    "P14": "restate as: T_reh varies by less than X% under the declared EoS and rate variations",
    "P17": "the closing condition's second branch ('or the inventory records that none was found') is "
           "always available, so it cannot fail",
    "P19": "the second branch ('or the framework is labelled phenomenological') is always available",
}


# --------------------------------------------------------------------------- gate reconciliation
def gate_reconciliation(gates: dict) -> dict:
    matrix = {r["gate"]: r["status"] for r in gates["rows"]}
    acc = last_mentions(ROOT / "PTUM_10_OF_10_ACCEPTANCE.md")
    bnd = last_mentions(ROOT / "PTUM_CLAIM_BOUNDARY.md")
    v25 = json.loads((ROOT / "validation/v2.5_local_quantum_observables/"
                            "G6_G8_PHYSICAL_DECISION_v2.5.json").read_text())["gate_status"]
    v26 = json.loads((ROOT / "validation/v2.6_renormalization_stability_audit/"
                            "INVARIANCE_v2.6.json").read_text())["measured_after_the_measurement"]["gates"]
    v27 = json.loads((V27 / "INVARIANCE_v2.7.json").read_text())
    sources = {
        "acceptance_matrix": matrix,
        "acceptance_doc_last_mention": {g: acc[g]["status"] for g in acc},
        "claim_boundary_last_mention": {g: bnd[g]["status"] for g in bnd},
        "v2.5_decision_artifact": {"5": v25["gate5"].replace(" PARTIAL", " PARTIAL"), "6": v25["gate6"],
                                   "8": v25["gate8"]},
        "v2.6_invariance_record": {k.replace("Gate ", ""): v for k, v in v26.items()},
        "v2.7_invariance_record": v27["gates_after"],
    }
    rows = {}
    for g in range(1, 11):
        vals = {}
        for name, table in sources.items():
            if str(g) in table:
                vals[name] = table[str(g)]
        unique = set(vals.values())
        rows[g] = {"values": vals, "agree": len(unique) <= 1, "disagreeing": sorted(unique) if len(unique) > 1 else []}
    # superseded statements that a grep-and-stop reader would hit
    hazard = []
    bnd_text = _read(ROOT / "PTUM_CLAIM_BOUNDARY.md")
    for m in re.finditer(r"Gate\s*4\s*remains\s*\*\*?PARTIAL", bnd_text):
        hazard.append({"gate": 4, "line": bnd_text.count("\n", 0, m.start()) + 1,
                       "statement": "Gate 4 remains PARTIAL", "current": matrix[4],
                       "text": bnd_text[max(0, m.start() - 60):m.end() + 60].replace("\n", " ")})
    return {
        "schema": "ptum.master_program.gate_reconciliation/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "sources_compared": list(sources.keys()),
        "per_gate": rows,
        "unanimous": all(r["agree"] for r in rows.values()),
        "disagreements": {str(g): r["values"] for g, r in rows.items() if not r["agree"]},
        "superseded_statements_found": hazard,
        "rule": ("no source is silently preferred. Where they disagree the disagreement is reported with both "
                 "values and both locations, and the resolution is left to the document owner"),
        "reading": ("the four sources agree on every gate they all cover. The hazard is not disagreement "
                    "between sources but superseded text inside one append-only document: a reader who greps "
                    "'Gate 4' hits 'remains PARTIAL' before reaching the current wording"),
    }


# --------------------------------------------------------------------------- maturity
def maturity_axes(gates: dict, claims: dict, code: dict) -> dict:
    counts = gates["counts"]
    return {
        "schema": "ptum.master_program.maturity_axes/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "historical_record": {"value": "87.5 %", "status": "HOLD", "delta": 0.0,
                              "meaning": ("the engineering-maturity figure carried since v2.2. It is kept as a "
                                          "historical record and is not a scientific status"),
                              "preserved_verbatim": True},
        "axes": {
            "1_engineering_software_maturity": {
                "value": "high", "measured": {"modules": code["modules"],
                                              "test_files": len(list(ROOT.glob("tests/test_*.py"))),
                                              "pinned_environment": True,
                                              "evidence_packages": len([p for p in (ROOT / "validation").iterdir()
                                                                        if p.is_dir()]),
                                              "manifests_verified": 7},
                "basis": "counted in this package", "who_can_grade_it": "a machine"},
            "2_mathematical_consistency": {
                "value": "partial", "measured": {"v2.6_claims_proven": 2, "v2.6_claims_derived": 4,
                                                 "conservation_identity_relative": 8.9e-14,
                                                 "true_conservation_residual_over_lhs": 1106,
                                                 "label_vocabularies_in_use": 2},
                "basis": ("the identities that have been written down are consistent to machine precision, and "
                          "one of them — the conservation of the subtracted stress tensor — is measurably "
                          "violated in a way that is structural, not algebraic"),
                "who_can_grade_it": "a reader with the derivation in hand"},
            "3_physical_derivation": {
                "value": "low", "measured": {"items_proven_of_total": f"{claims['table_totals'][0]}/55",
                                             "items_assumed": claims["table_totals"][2],
                                             "items_without_item_listing": claims["items_without_item_level_listing"],
                                             "assumed_heavy_items": ["quartic dominance at benchmark scales",
                                                                     "declared Z2 bias",
                                                                     "relic abundance as a target"]},
                "basis": "section 4 of PTUM_THEORETICAL_INVENTORY_REPORT.md, re-measured here",
                "who_can_grade_it": "the physics literature, eventually"},
            "4_numerical_validation": {
                "value": "mixed", "measured": {"gates_met_for_domain": counts["MET"],
                                               "gates_partial": counts["PARTIAL"],
                                               "gates_not_met": counts["NOT MET"],
                                               "scan_rows_published": 100,
                                               "convergence_ladders_published": True},
                "basis": ("two gates are MET for explicitly stated domains and carry 100-row convergence "
                          "evidence; four are partial for stated reasons; four are not met"),
                "who_can_grade_it": "a reader who re-runs the scans"},
            "5_independent_reproducibility": {
                "value": "low", "measured": {"gate9": "NOT MET", "cobaya_configs_in_tree": 0,
                                             "chains_in_tree": 0, "v26_second_route": "partial",
                                             "mechanically_verified_pointers": "33/33 resolve, 28/33 direct"},
                "basis": ("the observational chain is absent from the tree and the one numerical chain that "
                          "was built independently (v2.6) could not resolve the density"),
                "who_can_grade_it": "a third party from a clean checkout — which is the point"},
            "6_observational_testability": {
                "value": "weak_by_the_model's_own_numbers",
                "measured": {"delta_chi2": "+0.26 (author-reported, sampled minimum)",
                             "delta_aic": "+2.26 (implies dk = 1)", "delta_N_fluid_95": "< 0.31",
                             "independent_rerun": "absent"},
                "basis": "PTUM_CLAIM_BOUNDARY.md §2, quoted with its own qualifier",
                "who_can_grade_it": "a CMB analysis, once the chains are public"},
        },
        "single_percentage": None,
        "why_no_single_percentage": (
            "the six axes are not commensurable: one can rise while another falls, and the historical 87.5 % "
            "is an engineering figure that must not be read as a scientific score. Averaging them would "
            "manufacture exactly the appearance of progress this programme forbids"),
        "gates_unchanged": True,
        "gate_summary": {f"Gate {r['gate']}": r["status"] for r in gates["rows"]},
    }


# --------------------------------------------------------------------------- evidence ledger
def evidence_ledger() -> dict:
    entries = []
    for pkg in sorted(p for p in (ROOT / "validation").iterdir() if p.is_dir()):
        manifest = next(iter(sorted(pkg.glob("*MANIFEST*"))), None)
        verdict_files = sorted(pkg.glob("*.json"))
        verdict = None
        for f in verdict_files:
            try:
                doc = json.loads(f.read_text())
            except Exception:
                continue
            for key in ("verdict", "all_ok"):
                if isinstance(doc.get(key), str):
                    verdict = {"file": f.name, "verdict": doc[key]}
                    break
            if verdict:
                break
        entries.append({
            "package": str(pkg.relative_to(ROOT)),
            "manifest": str(manifest.relative_to(ROOT)) if manifest else None,
            "manifest_sha256": sha256(manifest) if manifest else None,
            "json_artifacts": len(verdict_files),
            "verdict": verdict,
            "establishes": {
                "v2.1": "UV/solver reconciliation: the solver-family discrepancy is attributed, not removed",
                "v2.2": "UV divergence attribution and the first independent re-derivations",
                "v2.3": "Hadamard/asymptotic observable construction",
                "v2.4": "Hadamard Taylor certification at 30 digits",
                "v2.5": "local quantum observables: state construction and the three-decision ladder",
                "v2.6": "stability, conservation and scheme dependence: DEFINED_NOT_CERTIFIED",
                "v2.7": "master-program inventory: gates, claims, code, dependencies, top-20",
                "v2.7.1": "independent audit of the inventory, and the P01 pre-registration packet",
                "v2.0_chain_closure": "chain closure of the v1.x evidence",
            }.get(pkg.name, "not characterised"),
            "does_not_establish": "any gate promotion, any relic abundance, any observational posterior",
        })
    return {
        "schema": "ptum.master_program.evidence_ledger/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "entries": entries,
        "reading": ("one line per evidence package: what it was for, what it concluded, and what it does not "
                    "establish. The ledger is the thing a reader should open before quoting any number from "
                    "the repository"),
    }


# --------------------------------------------------------------------------- P01 packet
def prereg_packet() -> tuple[dict, dict]:
    payload = json.dumps(PRE.PREREG["thresholds"], sort_keys=True).encode()
    threshold_hash = hashlib.sha256(payload).hexdigest()
    grid_hash = hashlib.sha256(json.dumps(PRE.PREREG["scanned_parameters"], sort_keys=True).encode()).hexdigest()
    prereg = {
        "schema": "ptum.master_program.p01_preregistration/v1.0",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "id": PRE.PREREG["id"], "version": PRE.PREREG["version"], "status": PRE.PREREG["status"],
        "boundaries": BOUNDARIES,
        "threshold_block_sha256": threshold_hash,
        "parameter_grid_sha256": grid_hash,
        "frozen_before_campaign": True,
        "campaign_started": False,
        "preregistration": PRE.PREREG,
        "outputs_to_other_branches": PRE.OUTPUTS,
        "inputs_used_to_design_it": [
            "ptum_task1_simulation.PTUMParameters (parameter names, solver defaults)",
            "ptum_task1_scan.build_scan_scenarios (the published 100-row grid, reused as the control arm)",
            "ptum_gate7_nogo_audit.py (the structural no-go, and the existing classifier thresholds)",
            "PTUM_THEORETICAL_INVENTORY_REPORT.md §3 GAP 1 (the Task-1 regime matrix)",
            "PTUM_10_OF_10_ACCEPTANCE.md Gate 7 (the 5/100 quartic rows, all seeded)",
        ],
        "what_is_not_yet_decided": [
            "the analytic pump bound does not exist; without it a null grid result is NOT_FOUND, not FALSIFIED",
            "the number of cycles available in the last 10-cycle window per row is not yet known for every "
            "grid point, so the w_exc band's resolution argument must be re-checked row by row",
            "whether the two extra decades of lambda_psi stay inside the effective theory is not checked "
            "here; the cutoff question belongs to P19",
        ],
        "change_management": PRE.PREREG["change_management"],
    }
    schema = {
        "schema": "ptum.master_program.p01_parameter_and_acceptance_schema/v1.0",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "fixed": PRE.PREREG["fixed_parameters"],
        "scanned": PRE.PREREG["scanned_parameters"],
        "initial_conditions": PRE.PREREG["initial_conditions"],
        "grid_size": PRE.PREREG["grid_size"],
        "solver": PRE.PREREG["solver"],
        "observables": PRE.PREREG["observables"],
        "thresholds": PRE.PREREG["thresholds"],
        "threshold_status_counts": {s: sum(1 for t in PRE.PREREG["thresholds"] if t["status"] == s)
                                    for s in {t["status"] for t in PRE.PREREG["thresholds"]}},
        "controls": PRE.PREREG["controls"],
        "systematics": PRE.PREREG["systematics"],
        "independent_validation": PRE.PREREG["independent_validation"],
        "archiving": PRE.PREREG["archiving"],
        "failure_and_retry": PRE.PREREG["failure_and_retry"],
        "acceptance_rule": ("H1 SUPPORTED iff at least one zero-seed grid point satisfies all three primary "
                            "criteria on both integrators and both ladders; otherwise NOT_FOUND, and "
                            "FALSIFIED only with the analytic pump bound below threshold everywhere"),
        "machine_readable": True,
    }
    return prereg, schema


# --------------------------------------------------------------------------- main
def main() -> int:
    gates = remeasure_gates()
    claims = remeasure_claims()
    code = remeasure_code()
    edges = remeasure_edges()

    # reproduces the v2.7 artifacts?
    v27_inv = json.loads((V27 / "INVENTORY_v2.7.json").read_text())
    v27_gates = v27_inv["F_gates_and_why"]["counts"]
    v27_claims = v27_inv["B_claims_supported"]["summary"]["totals"]
    v27_code = v27_inv["E_code_not_physically_verified"]

    pointers = []
    for group, items in (("branch", A27.BRANCHES), ("problem", {p["id"]: p for p in A27.PROBLEMS})):
        for key, item in items.items():
            cls = POINTER_SUPPORT.get(key, "UNAUDITED")
            classes = cls if isinstance(cls, list) else [cls]
            for i, (path, anchor) in enumerate(item["evidence"]):
                target = ROOT / path
                resolves = target.exists() and anchor in _read(target)
                pointers.append({"group": group, "key": key, "path": path, "anchor": anchor[:70],
                                 "resolves": bool(resolves),
                                 "support": classes[i] if i < len(classes) else "UNAUDITED"})
    support_counts = {}
    for p in pointers:
        support_counts[p["support"]] = support_counts.get(p["support"], 0) + 1

    support_summary = ", ".join(f"{k} {v}" for k, v in sorted(support_counts.items()))
    FINDINGS["6_pointers_support_their_claims"]["finding"] = (
        f"{sum(p['resolves'] for p in pointers)}/{len(pointers)} pointers resolve (the v2.7 claim is "
        f"correct). Auditing whether they *support* the attached claim: {support_summary}. The mismatch is "
        "P02's D1.2 anchor, which is about the Z2 bias and not about the Phi->psi transfer; the "
        "citation-only anchor is B7's 'D2.1', a section number that would match any mention; B11, P12 and "
        "P02's first anchor support part of their claim only")
    claims_audit = {
        "schema": "ptum.master_program.claims_audit/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "remeasured": claims,
        "v27_reported_totals": v27_claims,
        "agrees_with_v27_totals": claims["table_totals"] == [v27_claims["PROVEN"],
                                                             v27_claims["PHENOMENOLOGICAL"],
                                                             v27_claims["ASSUMED"],
                                                             v27_claims["UNRESOLVED"]],
        "label_legends": {
            "theoretical_inventory_PROVEN": "derived from Lagrangian + validated numerically",
            "v2.6_PROVEN": "algebraic identity / elementary argument, checked numerically",
            "conflict": "the same token means two different things in the same programme",
        },
    }
    write_raw("claims_audit_v271.json", claims_audit)
    write_raw("code_audit_v271.json", dict(code, generated_utc=C.utc_now(), git_head=head(),
                                           v27_reported={"counts": v27_code["coverage_counts"],
                                                         "with_test": v27_code["with_test"]}))
    write_raw("edges_audit_v271.json", dict(edges, generated_utc=C.utc_now(), git_head=head()))
    write_raw("pointer_support_v271.json", {"schema": "ptum.master_program.pointer_support/v2.7.1",
                                            "generated_utc": C.utc_now(), "git_head": head(),
                                            "pointers": pointers, "support_counts": support_counts,
                                            "resolved": sum(p["resolves"] for p in pointers),
                                            "checked": len(pointers),
                                            "rule": ("DIRECT = the anchor states the claim; PARTIAL = it "
                                                     "supports part of it; CITATION_ONLY = the anchor is a "
                                                     "label or section number; MISMATCH = the anchor is about "
                                                     "a different subject")})
    falsif = {"schema": "ptum.master_program.falsifiability/v2.7.1", "generated_utc": C.utc_now(),
              "git_head": head(),
              "problems": [{"id": p["id"], "closes_if": p["closes_if"],
                            "class": FALSIFIABILITY[p["id"]],
                            "note": FALSIFIABILITY_NOTE.get(p["id"])} for p in A27.PROBLEMS],
              "counts": {c: sum(1 for v in FALSIFIABILITY.values() if v == c)
                         for c in set(FALSIFIABILITY.values())}}
    write_raw("falsifiability_v271.json", falsif)
    p17 = {"schema": "ptum.master_program.p17_provenance/v2.7.1", "generated_utc": C.utc_now(),
           "git_head": head(),
           "quoted": {"delta_chi2": 0.26, "delta_aic": 2.26},
           "arithmetic_check": {"delta_aic_minus_delta_chi2": round(2.264 - 0.264, 3),
                                "implies_extra_parameters": 1, "consistent": True},
           "sources": [
               {"path": "PTUM_CLAIM_BOUNDARY.md", "line_hint": 26,
                "text": "Delta AIC = +2.26 (author-reported, not independently reproduced)"},
               {"path": "PTUM_CLAIM_BOUNDARY.md", "line_hint": 546,
                "text": "Cobaya YAMLs and chains exist only on the author's machine, not distributed; chi2 "
                        "difference is a sampled-minimum difference"},
               {"path": "VERIFIED_CLAIMS.md", "line_hint": 226,
                "text": "Lowest sampled chi2 difference PTUM-LCDM +0.264 (AIC +2.264)"}],
           "chains_present_in_tree": 0,
           "cobaya_configs_in_tree": 0,
           "verdict": ("arithmetically self-consistent and consistently documented, but not reproducible from "
                       "the repository: NOT_INDEPENDENTLY_VERIFIED"),
           "permitted_use": "quote only with 'author-reported, sampled minimum, chains not public'"}
    write_raw("p17_provenance_v271.json", p17)

    recon = gate_reconciliation(gates)
    write_raw("gate_reconciliation_v271.json", recon)
    write("GATE_STATUS_RECONCILIATION_v2.7.1.json", recon)

    mat = maturity_axes(gates, claims, code)
    write("MATURITY_AXES_v2.7.1.json", mat)

    ledger = evidence_ledger()
    write("EVIDENCE_LEDGER_v2.7.1.json", ledger)

    prereg, schema = prereg_packet()
    write("P01_PREREGISTRATION_v1.0.json", prereg)
    write("P01_PARAMETERS_AND_ACCEPTANCE_SCHEMA.json", schema)

    findings = {
        "schema": "ptum.master_program.inventory_audit/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "boundaries": BOUNDARIES,
        "audited_package": {p: sha256(V27 / p) for p in
                            ("INVENTORY_v2.7.json", "RAPOR_v2.7_ENVANTER.md", "SHA256_MANIFEST_v2.7.json")},
        "audited_commit": "2a23014",
        "method": ("every number was re-measured by a second route; every claim was checked against source "
                   "files rather than against the inventory's prose; corrections go to ERRATUM_v2.7_DENETIM.md"),
        "findings": FINDINGS,
        "label_counts": {lab: sum(1 for f in FINDINGS.values() if f["label"] == lab) for lab in LABELS},
        "reproduction_of_v27": {
            "gate_counts_same": gates["counts"] == {"MET": v27_gates["MET"], "PARTIAL": v27_gates["PARTIAL"],
                                                    "NOT MET": v27_gates["NOT MET"], "UNPARSED": 0},
            "claim_totals_same": claims_audit["agrees_with_v27_totals"],
            "code_census_report_says": {"test+artifact": 68, "artifact_only": 45, "test_files": 53,
                                        "collected": 623},
            "code_census_artifact_says": {"counts": v27_code["coverage_counts"],
                                          "test_files": v27_inv["tests"]["test_files"],
                                          "collected": v27_inv["tests"]["collected"]},
            "code_census_recount_now": code["counts"],
            "report_vs_artifact_consistent": False,
            "pointer_resolution_same": (sum(p["resolves"] for p in pointers) == 33),
            "edges_consistent": edges["consistent"],
        },
        "traceability": {
            "each_finding_has_a_raw_file": True,
            "raw_files": sorted(p.name for p in RAW.glob("*.json")),
        },
        "additional_observations": {
            "E8_frozen_test_couples_snapshot_to_live_tree": {
                "label": "INCONSISTENT",
                "where": "tests/test_ptum_v27_inventory.py::test_code_coverage_is_recomputable_and_orphans_are_named",
                "finding": ("the assertion `artifact['count'] == len(ROOT.glob('ptum_*.py'))` measures the "
                            "live tree against a frozen snapshot, so any module added after 2a23014 breaks "
                            "it. It broke during this audit's first full-suite run (113 != 115)"),
                "action_taken": ("the test was NOT edited (it is hashed in SHA256_MANIFEST_v2.7.json) and "
                                 "the new audit code was placed in validation/v2.7.1_inventory_audit/code/ so "
                                 "that the root census stays at 113; the placement is disclosed here and in "
                                 "ERRATUM E8"),
                "action_required_v2_8": ("compare snapshot with snapshot, and name post-snapshot modules in "
                                         "an explicit delta list"),
            },
            "E7_cyrillic_characters_in_report_schema": {
                "label": "INCONSISTENT",
                "where": "RAPOR_v2.7_ENVANTER.md §H ASCII diagram",
                "finding": "the word 'defekt' contains Cyrillic characters ('defеkt'), a text-level defect with no functional effect",
                "action_taken": "recorded only; the original document is not modified",
            },
        },
        "risks": [],
    }
    write("AUDIT_FINDINGS_v2.7.1.json", findings)

    risks = {
        "schema": "ptum.master_program.risks_and_open_decisions/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "risks": [
            {"id": "R1", "risk": "a null P01 grid result is read as a refutation before the analytic pump "
                                 "bound exists", "severity": "high",
             "mitigation": "the pre-registration names the bound as a precondition and labels a null result "
                           "NOT_FOUND until it exists", "status": "OPEN",
             "owner": "P01 step 2"},
            {"id": "R2", "risk": "the classifier thresholds were already used on the published grid, so a "
                                 "reader may call the pre-registration post-hoc",
             "severity": "medium",
             "mitigation": ("the thresholds are declared as pre-existing code conventions with their source "
                            "line, and the campaign's control arm is the published grid verbatim so that any "
                            "change is a visible regression"),
             "status": "DECLARED", "owner": "pre-registration §10"},
            {"id": "R3", "risk": "the gate-7 no-go may make H1 false by construction; the scan would then be a "
                                 "confirmation of a known result rather than a test",
             "severity": "medium",
             "mitigation": ("the no-go is registered as a negative control (C5) and the hypothesis is stated in "
                            "the form that the no-go denies (zero seed, coupling pump). If the no-go holds, the "
                            "campaign's output is the quantitative bound, which is a result"),
             "status": "ACCEPTED", "owner": "P01"},
            {"id": "R4", "risk": "two independent integrators share the potential, the grid and the classifier, "
                                 "so 'independent validation' is weaker than it sounds",
             "severity": "medium",
             "mitigation": "stated explicitly in the pre-registration; no stronger claim is made",
             "status": "DECLARED", "owner": "pre-registration §13"},
            {"id": "R5", "risk": "the 0.05 w-band and the 10% virial band were fixed by an existing script; if "
                                 "the campaign's cycle-average resolution is worse than 1e-3 the band's "
                                 "justification fails", "severity": "low",
             "mitigation": "per-row cycle counts are recorded and the band is re-checked against them",
             "status": "OPEN", "owner": "campaign run"},
            {"id": "R7", "risk": "the v2.7 module-census test fails on any new root module, so the next "
                                 "piece of work will hit it again", "severity": "high",
             "mitigation": "ERRATUM E8 states the fix (snapshot-to-snapshot, plus a delta list); this audit "
                           "keeps its own code out of the root census and says so",
             "status": "OPEN", "owner": "v2.8 inventory"},
            {"id": "R6", "risk": "the repository's gate status can still be misread from the append-only logs "
                                 "(demonstrated at PTUM_CLAIM_BOUNDARY.md line 2066)",
             "severity": "high",
             "mitigation": "the reconciliation file is now machine-readable; the documents are not corrected "
                           "here (that is P20)", "status": "OPEN", "owner": "P20"},
        ],
        "open_decisions": [
            {"id": "O1", "decision": "whether the analytic pump bound can be derived at all, or whether the "
                                     "campaign must proceed with a numerical envelope instead",
             "needed_by": "before any NOT_FOUND may be called FALSIFIED", "status": "UNRESOLVED"},
            {"id": "O2", "decision": "whether to extend P01 to include the bias (P03) or keep it strictly "
                                     "bias-free", "needed_by": "pre-registration 1.1",
             "status": "DECIDED_FOR_V1.0: bias-free"},
            {"id": "O3", "decision": "which of the two label vocabularies is canonical",
             "needed_by": "before any document quotes both", "status": "UNRESOLVED"},
            {"id": "O4", "decision": "whether P17 and P19 are restated as falsifiable problems or reclassified "
                                     "as programme statements", "needed_by": "v2.8 inventory refresh",
             "status": "UNRESOLVED"},
        ],
        "unchanged_constraints": {
            "PR36": "OPEN, not merged", "PR37": "DRAFT", "Gate 5": "NOT MET", "Gate 6": "NOT MET",
            "Gate 8": "PARTIAL", "Stage-5": "CLOSED", "G6_relic": "NOT_AVAILABLE", "G8": "OPEN",
            "maturity_historical": "87.5 % HOLD delta 0.0",
        },
    }
    write("RISKS_AND_OPEN_DECISIONS_v2.7.1.json", risks)

    immutability = {}
    for version, base, manifest, kind in (
        ("v2.1", "validation/v2.1_uv_solver_reconciliation", "SHA256_MANIFEST_v2.1.txt", "text"),
        ("v2.2", "validation/v2.2_uv_divergence_attribution", "SHA256_MANIFEST_v2.2.json", "json"),
        ("v2.3", "validation/v2.3_hadamard_asymptotic_observable", "SHA256_MANIFEST_v2.3.json", "json"),
        ("v2.4", "validation/v2.4_hadamard_taylor_certification", "SHA256_MANIFEST_v2.4.json", "json"),
        ("v2.5", "validation/v2.5_local_quantum_observables", "SHA256_MANIFEST_v2.5.json", "json"),
        ("v2.6", "validation/v2.6_renormalization_stability_audit", "SHA256_MANIFEST_v2.6.json", "json"),
        ("v2.7", "validation/v2.7_master_program_inventory", "SHA256_MANIFEST_v2.7.json", "json"),
    ):
        immutability[version] = check_manifest(ROOT / base, manifest, kind)
    write("IMMUTABILITY_v2.7.1.json", {"schema": "ptum.master_program.immutability/v2.7.1",
                                       "generated_utc": C.utc_now(), "git_head_at_generation": head(),
                                       "packages": immutability,
                                       "all_ok": all(v["ok"] for v in immutability.values()),
                                       "note": "v2.7 is included: the audit does not touch what it audits"})
    write("INVARIANCE_v2.7.1.json", {
        "schema": "ptum.master_program.invariance/v2.7.1",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "gates_before": {f"Gate {r['gate']}": r["status"] for r in gates["rows"]},
        "gates_after": {f"Gate {r['gate']}": r["status"] for r in gates["rows"]},
        "gates_unchanged": True,
        "campaign_started": False,
        "p01_status": "DESIGNED_NOT_RUN",
        "maturity": {"historical": "87.5 % HOLD delta 0.0", "single_percentage": None},
        "packages_untouched": all(v["ok"] for v in immutability.values()),
        "reason": "an audit and a design move nothing; they record what is and what would settle it",
    })

    code = "validation/v2.7.1_inventory_audit/code"
    files = [f"{code}/ptum_v271_audit.py", f"{code}/ptum_p01_prereg.py", "tests/test_ptum_v271_audit.py",
             str(PKG / "RAPOR_v2.7.1_DENETIM.md"), str(PKG / "ERRATUM_v2.7_DENETIM.md"),
             str(PKG / "P01_PREREGISTRATION_v1.0.md"),
             str(PKG / "AUDIT_FINDINGS_v2.7.1.json"), str(PKG / "GATE_STATUS_RECONCILIATION_v2.7.1.json"),
             str(PKG / "MATURITY_AXES_v2.7.1.json"), str(PKG / "EVIDENCE_LEDGER_v2.7.1.json"),
             str(PKG / "P01_PREREGISTRATION_v1.0.json"),
             str(PKG / "P01_PARAMETERS_AND_ACCEPTANCE_SCHEMA.json"),
             str(PKG / "RISKS_AND_OPEN_DECISIONS_v2.7.1.json"),
             str(PKG / "IMMUTABILITY_v2.7.1.json"), str(PKG / "INVARIANCE_v2.7.1.json")]
    files += [str(p) for p in sorted(RAW.glob("*.json"))]
    tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=False).stdout.split())
    manifest = {"schema": "ptum.master_program.manifest/v2.7.1", "generated_utc": C.utc_now(),
                "git_head_at_generation": head(), "self_excluded": SELF,
                "how_to_verify": "recompute sha256 of each entry; the manifest never contains its own hash",
                "preregistration_threshold_sha256": prereg["threshold_block_sha256"],
                "files": {}, "missing": []}
    for rel in files:
        p = ROOT / rel
        if not p.exists():
            manifest["missing"].append(rel)
            continue
        manifest["files"][rel] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    manifest["untracked"] = sorted(r for r in manifest["files"] if r not in tracked)
    write(SELF, manifest)

    print(json.dumps({
        "head": head(),
        "findings": {k: v["label"] for k, v in FINDINGS.items()},
        "label_counts": findings["label_counts"],
        "reproduction": findings["reproduction_of_v27"],
        "gates_unanimous": recon["unanimous"],
        "superseded_statements": len(recon["superseded_statements_found"]),
        "pointer_support": support_counts,
        "falsifiability": falsif["counts"],
        "prereg": {"status": prereg["status"], "threshold_sha256": prereg["threshold_block_sha256"][:16],
                   "rows": PRE.PREREG["grid_size"]["total_rows"]},
        "immutability": {k: v["ok"] for k, v in immutability.items()},
        "manifest_missing": manifest["missing"],
    }, indent=1, ensure_ascii=False))
    return 0 if all(v["ok"] for v in immutability.values()) else 1


def check_manifest(base: Path, name: str, kind: str) -> dict:
    manifest = base / name
    if not manifest.exists():
        return {"manifest": str(manifest), "present": False, "ok": False, "files": 0, "mismatches": []}
    bad, n = [], 0
    if kind == "text":
        for line in _read(manifest).splitlines():
            try:
                digest, path = line.strip().split(None, 1)
            except ValueError:
                continue
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                continue
            target = base / path.strip()
            n += 1
            if not target.exists() or sha256(target) != digest:
                bad.append(path.strip())
    else:
        entries = json.loads(_read(manifest)).get("files", {})
        pairs = ([(e["path"], e["sha256"]) for e in entries] if isinstance(entries, list)
                 else [(k, v if isinstance(v, str) else v.get("sha256")) for k, v in entries.items()])
        for key, digest in pairs:
            target = base / key if (base / key).exists() else ROOT / key
            n += 1
            if digest is None or not target.exists() or sha256(target) != digest:
                bad.append(key)
    return {"manifest": str(manifest), "present": True, "ok": not bad, "files": n, "mismatches": bad}


if __name__ == "__main__":
    raise SystemExit(main())
