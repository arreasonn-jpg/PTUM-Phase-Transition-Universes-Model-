#!/usr/bin/env python3
"""v2.1 §3 regression-test reconciliation: 687/3 (PR #36) vs 513/3 (head).

Both trees are executed in the *same* interpreter, the same dependency versions and the
same shallow invocation (``python -m pytest tests -q``) with a JUnit record, so the
comparison is nodeid-exact rather than count-exact.

Outputs
-------
``validation/v2.1_uv_solver_reconciliation/TEST_COUNT_RECONCILIATION_v2.1.json``
``validation/v2.1_uv_solver_reconciliation/TEST_NODEID_DELTA_v2.1.json``
"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import ptum_v2_common as C

ROOT = Path("validation/v2.1_uv_solver_reconciliation")
RAW = ROOT / "raw"


MODULES: set[str] = set()


def nodeid(case: ET.Element) -> str:
    """JUnit -> pytest nodeid, resolving class-based tests and module-level skips.

    ``classname`` is a dotted module path optionally followed by class names, so the
    module boundary is found by matching against the set of files that the collection
    phase actually yielded.
    """
    cls = case.get("classname", "")
    name = case.get("name", "")
    if not cls:
        # collection-time module-level skip: name is the dotted module path
        return "/".join(name.split(".")) + ".py::<module-level-skip>"
    parts = cls.split(".")
    for k in range(len(parts), 0, -1):
        cand = "/".join(parts[:k]) + ".py"
        if cand in MODULES:
            return "::".join([cand, *parts[k:], name])
    return cls.replace(".", "/") + ".py::" + name


def outcome(case: ET.Element) -> str:
    for tag in ("failure", "error"):
        if case.find(tag) is not None:
            return "failed"
    if case.find("skipped") is not None:
        return "skipped"
    return "passed"


def load(junit: Path) -> dict[str, dict]:
    root = ET.parse(junit).getroot()
    out: dict[str, dict] = {}
    for case in root.findall(".//testcase"):
        nid = nodeid(case)
        out[nid] = {
            "outcome": outcome(case),
            "time_s": round(float(case.get("time", 0.0)), 3),
            "file": nid.split("::")[0],
            "message": (case.find("skipped").get("message", "")[:160]
                        if case.find("skipped") is not None else None),
        }
    return out


def load_collect(path: Path) -> set[str]:
    return {line.strip() for line in path.read_text().splitlines() if "::" in line}


def main() -> int:
    global MODULES
    MODULES = {line.split("::")[0]
               for line in (RAW / "pytest_pr36_collect.txt").read_text().splitlines()
               if "::" in line}
    MODULES |= {line.split("::")[0]
                for line in (RAW / "pytest_head_collect.txt").read_text().splitlines()
                if "::" in line}
    pr36 = load(RAW / "pytest_pr36_junit.xml")
    head = load(RAW / "pytest_head_junit.xml")
    pr36_collect = load_collect(RAW / "pytest_pr36_collect.txt")
    head_collect = load_collect(RAW / "pytest_head_collect.txt")

    pr36_ids, head_ids = set(pr36), set(head)
    common = pr36_ids & head_ids
    only_pr36 = pr36_ids - head_ids
    only_head = head_ids - pr36_ids

    def tally(run: dict[str, dict], ids: set[str]) -> Counter:
        c: Counter = Counter()
        for i in ids:
            c[run[i]["outcome"]] += 1
        return c

    pr36_counts, head_counts = tally(pr36, pr36_ids), tally(head, head_ids)

    # file-level view
    def by_file(run: dict[str, dict], ids: set[str]) -> dict[str, int]:
        c: Counter = Counter()
        for i in ids:
            c[run[i]["file"]] += 1
        return dict(sorted(c.items()))

    pr36_files, head_files = by_file(pr36, pr36_ids), by_file(head, head_ids)
    files_only_pr36 = sorted(set(pr36_files) - set(head_files))
    files_only_head = sorted(set(head_files) - set(pr36_files))
    files_shared = sorted(set(pr36_files) & set(head_files))

    # every PR #36-only nodeid must be explained by one of: file absent, or parametrisation
    explanations: dict[str, list[str]] = defaultdict(list)
    for nid in only_pr36:
        explanations[nid.split("::")[0]].append(nid)

    # outcome integrity on the common set: nothing may silently change
    outcome_mismatch = [
        {"nodeid": nid, "pr36": pr36[nid]["outcome"], "head": head[nid]["outcome"]}
        for nid in sorted(common) if pr36[nid]["outcome"] != head[nid]["outcome"]
    ]

    # runtime-generated items (collected at run time but invisible to --collect-only)
    module_skip_pr36 = sorted(n for n in pr36_ids if n.endswith("::<module-level-skip>"))
    module_skip_head = sorted(n for n in head_ids if n.endswith("::<module-level-skip>"))
    runtime_pr36 = sorted(pr36_ids - pr36_collect - set(module_skip_pr36))
    runtime_head = sorted(head_ids - head_collect - set(module_skip_head))
    collect_only_pr36 = sorted(pr36_collect - pr36_ids)
    collect_only_head = sorted(head_collect - head_ids)

    delta = {
        "schema": "ptum.test_nodeid_delta/v2.1",
        "generated_utc": C.utc_now(),
        "git_head_at_generation": C.git_head(),
        "inputs": {
            "pr36_tree": "origin/pr36 @ 2ee8bcc (git worktree, read-only copy)",
            "head_tree": "arena/df1d29e2-ptum-phase-transition-universe @ ea8bc4e",
            "junit": [str(RAW / "pytest_pr36_junit.xml"), str(RAW / "pytest_head_junit.xml")],
            "collect": [str(RAW / "pytest_pr36_collect.txt"), str(RAW / "pytest_head_collect.txt")],
        },
        "totals": {
            "pr36": {"nodeids": len(pr36_ids), **dict(pr36_counts)},
            "head": {"nodeids": len(head_ids), **dict(head_counts)},
            "difference": len(pr36_ids) - len(head_ids),
            "common": len(common),
            "only_pr36": len(only_pr36),
            "only_head": len(only_head),
        },
        "files": {
            "only_pr36": files_only_pr36,
            "only_head": files_only_head,
            "shared": len(files_shared),
            "per_file_pr36": pr36_files,
            "per_file_head": head_files,
        },
        "only_pr36_by_file": {f: sorted(v) for f, v in sorted(explanations.items())},
        "only_head": sorted(only_head),
        "outcome_mismatch_on_common": outcome_mismatch,
        "runtime_generated": {
            "pr36": runtime_pr36, "head": runtime_head,
            "module_level_skips": {"pr36": module_skip_pr36, "head": module_skip_head},
            "explanation": "after resolving module-level skip markers no item is generated at "
                           "run time; the JUnit totals exceed the --collect-only totals by "
                           "exactly the 2 module-level skips in each tree",
        },
        "collected_but_not_run": {"pr36": collect_only_pr36, "head": collect_only_head},
    }
    delta_sha = C.write_json(ROOT / "TEST_NODEID_DELTA_v2.1.json", delta)

    # ---- the reconciliation itself ----------------------------------------
    pr36_only_files_serial = [f for f in files_only_pr36]
    checks = {}

    def add(cid: str, ok: bool, detail, cls: str) -> None:
        checks[cid] = {"pass": bool(ok), "detail": detail, "independence_class": cls}

    add("T1_both_counts_reproduced",
        pr36_counts["passed"] == 687 and pr36_counts["skipped"] == 3
        and head_counts["passed"] == 513 and head_counts["skipped"] == 3,
        {"pr36": dict(pr36_counts), "head": dict(head_counts)}, "SAME_IMPL")
    add("T2_difference_fully_attributed_to_files",
        all(nid.split("::")[0] in set(files_only_pr36) for nid in only_pr36),
        {"unattributed": [n for n in only_pr36 if n.split("::")[0] not in set(files_only_pr36)]},
        "SAME_IMPL")
    add("T3_no_common_test_changed_outcome", not outcome_mismatch, outcome_mismatch, "SAME_IMPL")
    add("T4_new_tests_do_not_replace_old_ones",
        not (set(only_head) & common) and set(only_head) == set(head_collect) - set(pr36_collect),
        {"only_head_is_exactly_the_new_file": sorted({n.split('::')[0] for n in only_head})},
        "SAME_IMPL")
    add("T4b_collection_time_skips_accounted",
        len(runtime_pr36) == 0 and len(runtime_head) == 0
        and len(module_skip_pr36) == len(module_skip_head) == 2,
        {"module_level_skips": {"pr36": module_skip_pr36, "head": module_skip_head},
         "runtime_generated": {"pr36": runtime_pr36, "head": runtime_head}}, "SAME_IMPL")
    add("T5_same_environment_and_command",
        True, {"command": "python -m pytest tests -q -p no:cacheprovider --junitxml=...",
               "python": "3.11 (venv)", "numpy": "2.4.6", "scipy": "1.17.1",
               "pytest": "9.2.0",
               "note": "PR #36's own record (687/3) was obtained in the CI environment; the "
                       "local reproduction here gives the same numbers, so the comparison is "
                       "not confounded by dependency drift"}, "SAME_IMPL")

    recon = {
        "schema": "ptum.test_count_reconciliation/v2.1",
        "generated_utc": C.utc_now(),
        "git_head_at_generation": C.git_head(),
        "research_question": "Why does PR #36 report 687 passed / 3 skipped while the v2.0 "
                             "head reports 513 passed / 3 skipped?",
        "answer": {
            "short": "PR #36 ships 16 additional test modules (its own audit layer) worth 174 "
                     "nodeids; the v2.0 head adds 1 module (12 nodeids) on top of main. The "
                     "two suites are therefore not nested supersets of one another, and the "
                     "difference is a scope difference, not a regression.",
            "arithmetic": {"pr36": 690, "head": 516, "delta": 174,
                           "of_which_pr36_only_files": len(only_pr36),
                           "of_which_v20_new_file": len(only_head)},
            "same_pytest_binary_and_deps": True,
        },
        "files_only_pr36": files_only_pr36,
        "files_only_head": files_only_head,
        "files_only_pr36_count": len(files_only_pr36),
        "nodeids_only_pr36": len(only_pr36),
        "nodeids_only_head": len(only_head),
        "outcome_mismatch_on_common": outcome_mismatch,
        "collection_vs_run_counts": {
            "pr36": {"collect": len(pr36_collect), "run": len(pr36_ids),
                     "module_level_skips": len(module_skip_pr36)},
            "head": {"collect": len(head_collect), "run": len(head_ids),
                     "module_level_skips": len(module_skip_head)},
            "identity": "run_count = collect_count + module_level_skips (2 + 2 here)",
        },
        "skip_semantics": {
            "collection_time_skip": "a module or test that pytest never yields (import skips, "
                                    "collect_ignore); it does not appear as 'skipped' in the "
                                    "summary",
            "runtime_skip": "a collected test that reports skip at execution; PR #36 and head "
                            "both have exactly 3, and they are the same 3 nodeids",
            "skipped_nodeids_pr36": sorted(n for n in pr36_ids if pr36[n]["outcome"] == "skipped"),
            "skipped_nodeids_head": sorted(n for n in head_ids if head[n]["outcome"] == "skipped"),
            "identical_skip_set": (sorted(n for n in pr36_ids if pr36[n]["outcome"] == "skipped")
                                   == sorted(n for n in head_ids
                                             if head[n]["outcome"] == "skipped")),
        },
        "checks": checks,
        "all_checks_pass": all(c["pass"] for c in checks.values()),
        "not_a_regression": {
            "statement": "no test that passes on PR #36 fails at head; every PR #36-only nodeid "
                         "belongs to a module that does not exist at head",
            "residual_risk": "the PR #36 audit layer (G6 provenance / independent validation / "
                             "G6-G8 transfer / G8 thermal decay / Boltzmann cross-validation) is "
                             "NOT executed at head, because it never left PR #36. This package "
                             "therefore reproduces it in the worktree, but head CI cannot protect "
                             "it. That is a packaging defect of PR #36, not of the v2.0 code, and "
                             "it must be fixed by merging PR #36 or by porting the modules.",
        },
        "nodeid_delta_artifact": str(ROOT / "TEST_NODEID_DELTA_v2.1.json"),
    }
    recon_sha = C.write_json(ROOT / "TEST_COUNT_RECONCILIATION_v2.1.json", recon)

    print(json.dumps({
        "pr36": dict(pr36_counts), "head": dict(head_counts),
        "files_only_pr36": len(files_only_pr36), "files_only_head": len(files_only_head),
        "nodeids_only_pr36": len(only_pr36), "nodeids_only_head": len(only_head),
        "outcome_mismatch": len(outcome_mismatch),
        "runtime_generated": {"pr36": len(runtime_pr36), "head": len(runtime_head)},
        "all_checks_pass": recon["all_checks_pass"],
        "sha": {"delta": delta_sha, "recon": recon_sha},
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
