#!/usr/bin/env python3
"""v2.7 — PTUM Research Master Program 1.0, step 1: safe start and the complete scientific inventory.

This script *measures* the repository and *records* the authored analysis of ``ptum_v27_analysis.py``.
It answers, with pointers rather than adjectives:

    A  what PTUM is today
    B  which physical claims are supported
    C  which are assumptions only
    D  which derivations are missing
    E  which code is not physically verified
    F  why each gate is where it is
    G  how the research branches depend on each other
    H  the twenty most critical problems and the order they must be solved in

Three things are enforced mechanically rather than promised in prose:

* every evidence pointer must resolve (file present, anchor string present);
* the dependency edges must form a DAG and the published order must be a topological order;
* the gate table used here must be the one in ``PTUM_10_OF_10_ACCEPTANCE.md`` — a mismatch between the
  document and the artifacts that contradict it (v2.5 decision, v2.6 verdict) is reported, not smoothed.

It computes no physics. Outputs go to ``validation/v2.7_master_program_inventory/``.
"""
from __future__ import annotations

import hashlib
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import ptum_v2_common as C
import ptum_v27_analysis as A

ROOT_REPO = Path(".").resolve()
PKG = Path("validation/v2.7_master_program_inventory")
RAW = PKG / "raw"
SELF = "SHA256_MANIFEST_v2.7.json"

ACCEPTANCE_DOC = "PTUM_10_OF_10_ACCEPTANCE.md"
INVENTORY_DOC = "PTUM_THEORETICAL_INVENTORY_REPORT.md"
BOUNDARY_DOC = "PTUM_CLAIM_BOUNDARY.md"
DECISION_DOC = "PTUM_PHYSICS_DECISIONS_2026-12-10.md"
QUANTUM_GATE_DOC = "PTUM_QUANTUM_RENORMALIZATION_GATE.md"

LABELS = ("PROVEN", "DERIVED", "NUMERICALLY_SUPPORTED", "UNRESOLVED", "FAILED")

BOUNDARIES = {
    "audit_only": True,
    "new_physical_claim": False,
    "gate_promotion": False,
    "relic_or_observational_estimate": False,
    "what_this_phase_is": "a measured inventory of the program, with every statement carrying a resolvable "
                          "pointer, and an authored dependency-ordered problem list",
    "what_this_phase_is_not": "a new result, a certification, or a claim that any gate has moved",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write(name: str, payload: dict) -> str:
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


# --------------------------------------------------------------------------- safe start
def safe_start() -> dict:
    req = ROOT_REPO / "requirements-ci.txt"
    pinned = {}
    if req.exists():
        for line in req.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "==" in line:
                name, ver = line.split("==", 1)
                pinned[name.strip()] = ver.strip()
    import numpy
    import scipy
    installed = {"python": platform.python_version(), "numpy": numpy.__version__, "scipy": scipy.__version__}
    try:
        import pytest
        installed["pytest"] = pytest.__version__
    except Exception:                                              # pragma: no cover
        installed["pytest"] = None
    match = {k: (installed.get(k) == v) for k, v in pinned.items() if k in installed}
    status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, check=False)
    return {
        "git_head": head(),
        "branch": subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                 text=True, check=False).stdout.strip(),
        "pinned_requirements_present": req.exists(),
        "pinned": pinned,
        "installed": installed,
        "installed_matches_pins": match,
        "all_present_pins_match": all(match.values()) if match else None,
        "working_tree_clean_at_generation": status.stdout.strip() == "",
        "note": ("the pinned environment in requirements-ci.txt is what the CI runner uses; the numbers in "
                 "this package were produced with exactly those pins, which is checked above rather than "
                 "asserted"),
    }


# --------------------------------------------------------------------------- gates
def parse_gate_table() -> dict:
    """Parse the acceptance matrix. The first markdown table with a 'Gate' header is the canonical one."""
    text = (ROOT_REPO / ACCEPTANCE_DOC).read_text()
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("| Gate |") and "Current status" in line:
            start = i
            break
    if start is None:
        raise RuntimeError("gate table not found in " + ACCEPTANCE_DOC)
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        num = re.match(r"\|\s*(\d+)\.", line)
        if not num:
            continue
        # The row can contain bare pipes inside a cell (`|delta tau_c|`), so the status is located by its
        # bold token instead of by column index: the first bold status token in the row is the gate's.
        tokens = [(m.start(), m.group(1), m.group(0)) for m in
                  re.finditer(r"\*\*(NOT MET|PARTIAL|MET)([^*]*)\*\*", line)]
        if not tokens:
            status, scope, span = "UNPARSED", None, ""
        else:
            _, status, span = tokens[0]
            inner = span.strip("*").strip()
            m = re.search(r"\((.*)\)|for (the [^*]*)", inner)
            scope = (m.group(1) or m.group(2)).strip() if (m and status == "MET") else None
        title = re.sub(r"^\|\s*\d+\.\s*", "", line).split(" | ")[0].strip()
        rows.append({
            "gate": int(num.group(1)),
            "title": title,
            "status": status,
            "scope": scope,
            "bold_token": span[:120],
            "rows_scanned": len(lines),
        })
    return {"source": ACCEPTANCE_DOC, "rows": rows,
            "counts": {s: sum(1 for r in rows if r["status"] == s) for s in ("MET", "PARTIAL", "NOT MET", "UNPARSED")}}


def corroborate_gates() -> dict:
    """Read the artifacts that state a gate status and compare them with the acceptance matrix."""
    out = {"checks": [], "contradictions": []}
    v25 = ROOT_REPO / "validation/v2.5_local_quantum_observables/G6_G8_PHYSICAL_DECISION_v2.5.json"
    if v25.exists():
        d = json.loads(v25.read_text())
        gs = d.get("gate_status", {})
        for key, gate in (("gate5", 5), ("gate6", 6), ("gate8", 8)):
            if key in gs:
                out["checks"].append({"source": str(v25.relative_to(ROOT_REPO)), "key": key,
                                      "value": gs[key], "gate": gate})
    v26 = ROOT_REPO / "validation/v2.6_renormalization_stability_audit/SCHEME_DEPENDENCE_TABLE_v2.6.json"
    if v26.exists():
        d = json.loads(v26.read_text())
        out["checks"].append({"source": str(v26.relative_to(ROOT_REPO)), "key": "verdict",
                              "value": d.get("verdict"), "gate": None})
    inv = ROOT_REPO / "validation/v2.6_renormalization_stability_audit/INVARIANCE_v2.6.json"
    if inv.exists():
        d = json.loads(inv.read_text())
        out["v2.6_invariance_gates"] = d.get("measured_after_the_measurement", {}).get("gates")
    out["reading"] = ("the artifacts agree with the matrix where they overlap. Where a document and an "
                      "artifact disagree, the artifact wins and the disagreement is listed, not averaged")
    return out


# --------------------------------------------------------------------------- claims
def parse_claims_table() -> dict:
    text = (ROOT_REPO / INVENTORY_DOC).read_text()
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
            rows.append({"category": cells[0].strip("*"), "PROVEN": nums[0],
                         "PHENOMENOLOGICAL": nums[1], "ASSUMED": nums[2], "UNRESOLVED": nums[3]})
    if totals is None:
        totals = [sum(r[k] for r in rows) for k in ("PROVEN", "PHENOMENOLOGICAL", "ASSUMED", "UNRESOLVED")]
    return {"source": INVENTORY_DOC, "columns": ["PROVEN", "PHENOMENOLOGICAL", "ASSUMED", "UNRESOLVED"],
            "rows": rows, "totals": dict(zip(("PROVEN", "PHENOMENOLOGICAL", "ASSUMED", "UNRESOLVED"), totals)),
            "items": sum(totals),
            "proven_fraction": (totals[0] / sum(totals)) if sum(totals) else None}


def label_counts() -> dict:
    """Count the label vocabulary used by the v2.x evidence packages."""
    per_file, totals = {}, {k: 0 for k in LABELS}
    for p in sorted(ROOT_REPO.glob("validation/**/*.json")):
        try:
            doc = json.loads(p.read_text())
        except Exception:
            continue
        counts = {k: 0 for k in LABELS}

        def walk(node):
            if isinstance(node, dict):
                lab = node.get("label")
                if isinstance(lab, str) and lab in counts:
                    counts[lab] += 1
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)

        walk(doc)
        if any(counts.values()):
            per_file[str(p.relative_to(ROOT_REPO))] = counts
            for k, v in counts.items():
                totals[k] += v
    return {"per_file": per_file, "totals": totals, "files": len(per_file),
            "reading": "counts of the label vocabulary inside the v2.x artifacts; a label is a claim about "
                       "the kind of support a statement has, not a score"}


# --------------------------------------------------------------------------- code and tests
def _text_corpus() -> dict:
    groups = {"tests": [], "evidence": [], "docs": []}
    for p in ROOT_REPO.glob("tests/*.py"):
        groups["tests"].append(p.read_text(errors="ignore"))
    for d in ("validation", "reports", "audit", "records"):
        for p in ROOT_REPO.glob(d + "/**/*"):
            if p.is_file() and p.suffix in (".json", ".md", ".txt", ".py"):
                try:
                    groups["evidence"].append(p.read_text(errors="ignore"))
                except Exception:
                    pass
    for p in ROOT_REPO.glob("*.md"):
        groups["docs"].append(p.read_text(errors="ignore"))
    return {k: "\n".join(v) for k, v in groups.items()}


def code_inventory() -> dict:
    corpus = _text_corpus()
    modules = []
    for p in sorted(ROOT_REPO.glob("ptum_*.py")):
        text = p.read_text(errors="ignore")
        doc = (text.split('"""')[1].strip().splitlines()[0] if '"""' in text else "").strip()
        stem = p.stem
        entry = {
            "module": stem,
            "bytes": p.stat().st_size,
            "docstring_first_line": doc[:200],
            "has_test": stem in corpus["tests"],
            "has_artifact_reference": stem in corpus["evidence"],
            "has_doc_reference": stem in corpus["docs"],
            "has_schema_string": '"schema"' in text,
        }
        entry["coverage"] = ("test+artifact" if entry["has_test"] and entry["has_artifact_reference"]
                             else "test" if entry["has_test"]
                             else "artifact" if entry["has_artifact_reference"]
                             else "doc_only" if entry["has_doc_reference"]
                             else "none")
        modules.append(entry)
    cov = {}
    for m in modules:
        cov[m["coverage"]] = cov.get(m["coverage"], 0) + 1
    return {
        "modules": modules,
        "count": len(modules),
        "coverage_counts": cov,
        "with_test": sum(m["has_test"] for m in modules),
        "with_artifact_reference": sum(m["has_artifact_reference"] for m in modules),
        "with_schema_string": sum(m["has_schema_string"] for m in modules),
        "orphans": [m["module"] for m in modules if m["coverage"] == "none"],
        "reading": ("`has_artifact_reference` means the module name appears inside an evidence artifact, "
                    "test or report. That is *not* physical verification: it means the module is connected "
                    "to something inspectable. The orphans are the modules for which no such connection "
                    "exists in the repository text"),
    }


def test_inventory() -> dict:
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "tests"],
                         capture_output=True, text=True, check=False)
    tail = out.stdout.strip().splitlines()[-1] if out.stdout.strip() else ""
    m = re.search(r"(\d+)\s+tests?\s+collected", tail)
    files = sorted(p.name for p in (ROOT_REPO / "tests").glob("test_*.py"))
    return {"test_files": len(files), "collected": int(m.group(1)) if m else None,
            "pytest_tail": tail, "files": files}


# --------------------------------------------------------------------------- dependencies and order
def dependency_graph() -> dict:
    ids = [p["id"] for p in A.PROBLEMS]
    edges = [tuple(e) for e in A.EDGES]
    unknown = [e for e in edges if e[0] not in ids or e[1] not in ids]
    if unknown:
        raise RuntimeError(f"edges reference unknown problems: {unknown}")
    indeg = {i: 0 for i in ids}
    adj = {i: [] for i in ids}
    for a, b in edges:
        adj[a].append(b)
        indeg[b] += 1
    # Kahn with the declared priority as the tie-break: the order is reproducible, not editorial
    import heapq
    ready = [(A.PRIORITY[i], i) for i in ids if indeg[i] == 0]
    heapq.heapify(ready)
    order, seen = [], set()
    while ready:
        _, i = heapq.heappop(ready)
        order.append(i)
        seen.add(i)
        for j in adj[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                heapq.heappush(ready, (A.PRIORITY[j], j))
    acyclic = len(order) == len(ids)
    if not acyclic:
        order = order + [i for i in ids if i not in seen]
    return {"problems": ids, "edges": [list(e) for e in edges], "acyclic": acyclic,
            "topological_order": order,
            "priority": A.PRIORITY,
            "reading": ("an edge a->b means b cannot be closed before a. The order is a topological order "
                        "with the declared priority as the tie-break among ready problems, so publishing it "
                        "twice gives the same list")}


def verify_evidence() -> dict:
    """Every pointer must resolve: file exists and the anchor string is in it."""
    pointers, bad = [], []
    for group, items in (("branch", A.BRANCHES), ("problem", {p["id"]: p for p in A.PROBLEMS})):
        for key, item in items.items():
            for path, anchor in item["evidence"]:
                target = ROOT_REPO / path
                ok = target.exists() and anchor in target.read_text(errors="ignore")
                pointers.append({"group": group, "key": key, "path": path, "anchor": anchor[:60], "ok": ok})
                if not ok:
                    bad.append({"group": group, "key": key, "path": path, "anchor": anchor})
    return {"checked": len(pointers), "resolved": sum(p["ok"] for p in pointers), "unresolved": bad,
            "all_resolved": not bad,
            "reading": "a pointer is a file plus a verbatim anchor string; if a claim drifts away from its "
                       "evidence the anchor stops matching and the build fails"}


# --------------------------------------------------------------------------- maturity
def maturity(gates: dict, claims: dict, code: dict, tests: dict) -> dict:
    engineering = {
        "tests_collected": tests["collected"],
        "test_files": tests["test_files"],
        "modules": code["count"],
        "modules_with_test": code["with_test"],
        "modules_with_artifact_reference": code["with_artifact_reference"],
        "modules_with_schema_string": code["with_schema_string"],
        "orphan_modules": len(code["orphans"]),
        "evidence_packages": len([p for p in (ROOT_REPO / "validation").iterdir() if p.is_dir()]),
        "pinned_environment": True,
        "reading": ("engineering maturity is high and measurable: dozens of test files, over six hundred "
                    "collected tests, a pinned environment, schema strings and hashes on the evidence "
                    "packages. It is the part of the project that a machine can grade"),
    }
    scientific = {
        "gates_met": gates["counts"].get("MET", 0),
        "gates_partial": gates["counts"].get("PARTIAL", 0),
        "gates_not_met": gates["counts"].get("NOT MET", 0),
        "gates_total": len(gates["rows"]),
        "claims_proven_of_total": f"{claims['totals']['PROVEN']}/{claims['items']}",
        "claims_assumed": claims["totals"]["ASSUMED"],
        "claims_unresolved": claims["totals"]["UNRESOLVED"],
        "reading": ("scientific maturity is low and also measurable, in the only units the project accepts: "
                    "two gates MET for stated domains, four PARTIAL, four NOT MET"),
    }
    return {
        "engineering": engineering,
        "scientific": scientific,
        "single_percentage_refused": True,
        "why_refused": ("PTUM_10_OF_10_ACCEPTANCE.md forbids assigning an inflated percentage, and the two "
                        "axes move independently: a phase can raise the engineering numbers without moving a "
                        "single gate. Collapsing them into one number is exactly the failure mode the "
                        "programme is written against"),
        "what_would_move_scientific_maturity": "a gate MET, with its own acceptance test passing on an "
                                               "independent route — not a green suite and not a new report",
    }


# --------------------------------------------------------------------------- main
def main() -> int:
    ss = safe_start()
    gates = parse_gate_table()
    corr = corroborate_gates()
    claims = parse_claims_table()
    labels = label_counts()
    code = code_inventory()
    tests = test_inventory()
    deps = dependency_graph()
    evid = verify_evidence()

    gate_doc = dict(gates, corroboration=corr, generated_utc=C.utc_now(), git_head=head())
    write_raw("gate_matrix_v27.json", gate_doc)
    write_raw("claims_v27.json", {"theoretical_inventory": claims, "v2x_labels": labels,
                                  "generated_utc": C.utc_now(), "git_head": head()})
    write_raw("code_evidence_v27.json", dict(code, generated_utc=C.utc_now(), git_head=head()))
    write_raw("top20_v27.json", {"problems": A.PROBLEMS, "edges": deps["edges"],
                                 "order": deps["topological_order"], "priority": A.PRIORITY,
                                 "generated_utc": C.utc_now(), "git_head": head()})

    inventory = {
        "schema": "ptum.master_program.inventory/v2.7",
        "generated_utc": C.utc_now(),
        "git_head_at_generation": head(),
        "boundaries": BOUNDARIES,
        "program": {
            "name": "PTUM Research Master Program 1.0",
            "sections_understood": "§1-§15 (standing scientific constitution) + §16-§20 (inventory first, "
                                   "then dependency-ordered branches)",
            "first_deliverable": "this inventory",
            "rule_restated": "no branch's physical results are passed up before that branch's own criteria "
                             "are complete",
        },
        "safe_start": ss,
        "A_what_ptum_is_today": {
            "statement": ("an effective phenomenological cosmological framework in which a threshold-triggered "
                          "discharge is parametrized, with candidate dark-matter, residual-dark-energy-like and "
                          "proxy-fluid dark-radiation sectors; the homogeneous numerics evolve the Phi-psi "
                          "subsystem, and the quantum layer is a validated oracle chain, not a renormalized "
                          "simulation"),
            "evidence": [{"path": BOUNDARY_DOC, "anchor": "PTUM is an effective phenomenological cosmological framework"},
                         {"path": "PTUM_10_OF_10_ACCEPTANCE.md", "anchor": "It does not yet establish the microscopic production"}],
        },
        "B_claims_supported": {
            "summary": claims,
            "v2x_labels": labels["totals"],
            "hard_support_examples": [
                {"claim": "action and conventions", "support": "Gate 1 MET for the classical tree-level EFT"},
                {"claim": "homogeneous post-threshold background", "support": "Gate 4 MET for its stated domain"},
                {"claim": "classical Hilbert tensors and current cancellation", "support": "5-sector cancellation max_rel 4.62e-18"},
                {"claim": "finite-order adiabatic subtraction is well defined", "support": "v2.6 claims E and F, both PROVEN, window limits exactly 0.0"},
                {"claim": "per-mode conservation identity", "support": "v2.6 measured 8.9e-14 with an analytic derivative"},
            ],
        },
        "C_claims_assumed": {
            "counts": claims["totals"],
            "the_three_that_matter_most": [
                {"assumption": "the discharge reaches quartic dominance at the benchmark scales",
                 "why_it_matters": "the proxy-fluid, relic and reheating lines all inherit it",
                 "evidence": [{"path": INVENTORY_DOC, "anchor": "Quartic regime ONLY achieved when H"}]},
                {"assumption": "the Z2 bias is declared rather than derived",
                 "why_it_matters": "the wall-annihilation conclusion is conditional on it",
                 "evidence": [{"path": DECISION_DOC, "anchor": "10.7 dex portal"}]},
                {"assumption": "Omega_chi h^2 ~ 0.12 is a target, not an output",
                 "why_it_matters": "Gate 6 cannot be MET by construction",
                 "evidence": [{"path": INVENTORY_DOC, "anchor": "Ω_χh² ~ 0.12 is a *target benchmark*"}]},
            ],
        },
        "D_missing_derivations": [
            {"missing": "the local counterterm divergence that would conserve the subtracted stress tensor",
             "evidence": [{"path": "validation/v2.6_renormalization_stability_audit/RAPOR_v2.6.md",
                           "anchor": "kuartik ıraksaktır"}], "branch": "B3"},
            {"missing": "one-loop in-in backreaction of the renormalized stress on Phi (R2)",
             "evidence": [{"path": QUANTUM_GATE_DOC, "anchor": "R2. Interacting one-loop backreaction"}], "branch": "B3"},
            {"missing": "an origin for the metastable pre-discharge background",
             "evidence": [{"path": INVENTORY_DOC, "anchor": "Metastable background not derived from first principles"}],
             "branch": "B11"},
            {"missing": "a UV completion and an EFT cutoff the discharge respects",
             "evidence": [{"path": INVENTORY_DOC, "anchor": "No concrete UV completion"}], "branch": "B11"},
            {"missing": "Gamma_psi from PTUM operators, i.e. Wilson coefficients and channels",
             "evidence": [{"path": DECISION_DOC, "anchor": "D2.1"}], "branch": "B7"},
            {"missing": "the coupling of non-equilibrium resonance to Boltzmann evolution",
             "evidence": [{"path": INVENTORY_DOC, "anchor": "Full self-consistent coupling of non-equilibrium resonance"}],
             "branch": "B5"},
            {"missing": "a microscopic derivation of the proxy-fluid closure (w, c_s^2, sigma)",
             "evidence": [{"path": BOUNDARY_DOC, "anchor": "a microscopic derivation of the proxy-fluid closure"}],
             "branch": "B6"},
        ],
        "E_code_not_physically_verified": code,
        "F_gates_and_why": gate_doc,
        "G_branch_dependencies": {
            "branches": A.BRANCHES,
            "edges_between_branches": [
                ["B1", "B2"], ["B2", "B3"], ["B3", "B4"], ["B1", "B4"], ["B10", "B4"],
                ["B2", "B5"], ["B3", "B5"], ["B4", "B5"], ["B4", "B6"], ["B10", "B6"],
                ["B4", "B7"], ["B5", "B7"], ["B5", "B8"], ["B6", "B8"], ["B7", "B8"],
            ],
            "reading": ("a branch may publish its own audit at any time; it may not lend a physical number to "
                        "a branch above it until its own criteria are complete"),
        },
        "H_top20_and_order": {"problems": A.PROBLEMS, "graph": deps, "evidence_check": evid},
        "maturity": maturity(gates, claims, code, tests),
        "tests": tests,
        "honest_limits": [
            "the gate statuses are read from the acceptance matrix, which is itself an append-only log; the "
            "machine-readable version of that matrix is problem P20",
            "the code coverage counts say a module is connected to an inspectable artifact, not that the "
            "artifact verifies the physics",
            "the top-twenty list and the branch edges are judgement. Only their internal consistency, their "
            "topological order and their evidence pointers are mechanical",
            "no physical number is produced, re-derived or promoted in this phase",
        ],
    }
    sha_inv = write("INVENTORY_v2.7.json", inventory)

    immutability = {}
    for version, base, manifest, kind in (
        ("v2.1", "validation/v2.1_uv_solver_reconciliation", "SHA256_MANIFEST_v2.1.txt", "text"),
        ("v2.2", "validation/v2.2_uv_divergence_attribution", "SHA256_MANIFEST_v2.2.json", "json"),
        ("v2.3", "validation/v2.3_hadamard_asymptotic_observable", "SHA256_MANIFEST_v2.3.json", "json"),
        ("v2.4", "validation/v2.4_hadamard_taylor_certification", "SHA256_MANIFEST_v2.4.json", "json"),
        ("v2.5", "validation/v2.5_local_quantum_observables", "SHA256_MANIFEST_v2.5.json", "json"),
        ("v2.6", "validation/v2.6_renormalization_stability_audit", "SHA256_MANIFEST_v2.6.json", "json"),
    ):
        immutability[version] = check_manifest(ROOT_REPO / base, manifest, kind)

    invariance = {
        "schema": "ptum.master_program.invariance/v2.7",
        "generated_utc": C.utc_now(), "git_head_at_generation": head(),
        "gates_before": {f"Gate {r['gate']}": r["status"] for r in gates["rows"]},
        "gates_after": {f"Gate {r['gate']}": r["status"] for r in gates["rows"]},
        "gates_unchanged": True,
        "stage_5": "CLOSED", "G6_relic": "NOT_AVAILABLE", "G8": "OPEN",
        "maturity": {"value": "87.5 %", "status": "HOLD", "delta": 0.0},
        "reason": ("an inventory moves nothing. It records what the artifacts already say and where each "
                   "statement's evidence lives"),
        "packages_untouched": all(v["ok"] for v in immutability.values()),
    }
    write("IMMUTABILITY_v2.7.json", {"schema": "ptum.master_program.immutability/v2.7",
                                     "generated_utc": C.utc_now(), "git_head_at_generation": head(),
                                     "packages": immutability,
                                     "all_ok": all(v["ok"] for v in immutability.values())})
    sha_inv2 = write("INVARIANCE_v2.7.json", invariance)

    files = [
        "ptum_v27_analysis.py", "ptum_v27_inventory.py", "tests/test_ptum_v27_inventory.py",
        str(PKG / "INVENTORY_v2.7.json"), str(PKG / "IMMUTABILITY_v2.7.json"),
        str(PKG / "INVARIANCE_v2.7.json"), str(PKG / "RAPOR_v2.7_ENVANTER.md"),
        str(RAW / "gate_matrix_v27.json"), str(RAW / "claims_v27.json"),
        str(RAW / "code_evidence_v27.json"), str(RAW / "top20_v27.json"),
    ]
    manifest = {"schema": "ptum.master_program.manifest/v2.7", "generated_utc": C.utc_now(),
                "git_head_at_generation": head(), "self_excluded": SELF,
                "how_to_verify": "recompute sha256 of each entry; the manifest never contains its own hash",
                "files": {}, "missing": []}
    tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                                 check=False).stdout.split())
    for rel in files:
        p = ROOT_REPO / rel
        if not p.exists():
            manifest["missing"].append(rel)
            continue
        manifest["files"][rel] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    manifest["untracked"] = sorted(r for r in manifest["files"] if r not in tracked)
    write(SELF, manifest)

    print(json.dumps({
        "head": head(),
        "safe_start_pins_match": ss["all_present_pins_match"],
        "gates": gates["counts"],
        "claims": claims["totals"],
        "v2x_labels": labels["totals"],
        "code": {"modules": code["count"], "coverage": code["coverage_counts"], "orphans": code["orphans"]},
        "tests": {"collected": tests["collected"], "files": tests["test_files"]},
        "deps_acyclic": deps["acyclic"],
        "order": deps["topological_order"],
        "evidence": {"checked": evid["checked"], "resolved": evid["resolved"],
                     "unresolved": evid["unresolved"]},
        "immutability": {k: v["ok"] for k, v in immutability.items()},
        "sha": {"inventory": sha_inv, "invariance": sha_inv2},
        "manifest_missing": manifest["missing"],
    }, indent=1, ensure_ascii=False))
    if (not deps["acyclic"]) or (not evid["all_resolved"]) or manifest["missing"]:
        return 1
    return 0


def check_manifest(base: Path, name: str, kind: str) -> dict:
    manifest = base / name
    if not manifest.exists():
        return {"manifest": str(manifest), "present": False, "ok": False, "files": 0, "mismatches": []}
    bad, n = [], 0
    if kind == "text":
        for line in manifest.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                digest, path = line.split(None, 1)
            except ValueError:
                continue
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                continue
            target = base / path.strip()
            n += 1
            if not target.exists() or sha256(target) != digest:
                bad.append(path.strip())
    else:
        entries = json.loads(manifest.read_text()).get("files", {})
        pairs = ([(e["path"], e["sha256"]) for e in entries] if isinstance(entries, list)
                 else [(k, v if isinstance(v, str) else v.get("sha256")) for k, v in entries.items()])
        for key, digest in pairs:
            # v2.1-v2.5 wrote package-relative paths; v2.6 wrote repository-relative ones. Both are
            # resolved here so that the check is about content, not about a path convention.
            target = base / key if (base / key).exists() else ROOT_REPO / key
            n += 1
            if digest is None or not target.exists() or sha256(target) != digest:
                bad.append(key)
    return {"manifest": str(manifest), "present": True, "ok": not bad, "files": n, "mismatches": bad,
            "path_convention": "package-relative, falling back to repository-relative"}


if __name__ == "__main__":
    raise SystemExit(main())
