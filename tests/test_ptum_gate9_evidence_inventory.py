"""Regression tests for the Gate 9 evidence inventory.

The inventory's job is to stay honest: it may report artifacts as present, but it
must never let a file scan raise Gate 9 above NOT MET.
"""

from pathlib import Path

from ptum_gate9_evidence_inventory import SCHEMA, build_inventory

REPO_ROOT = Path(__file__).resolve().parents[1]


def _by_id(inventory):
    return {item["id"]: item for item in inventory["items"]}


def test_empty_root_reports_nothing_present_and_keeps_gate_open(tmp_path):
    inventory = build_inventory(tmp_path)
    assert inventory["schema"] == SCHEMA
    assert inventory["present_count"] == 0
    assert inventory["gate9_status"] == "NOT MET"
    assert inventory["independent_rerun_demonstrated"] is False

    items = _by_id(inventory)
    assert items["independent_posterior_rerun"]["present"] is False


def test_artifacts_are_detected_without_ever_closing_the_gate(tmp_path):
    (tmp_path / "class_patch").mkdir()
    (tmp_path / "class_patch" / "ptum.patch").write_text("--- a/x\n+++ b/x\n")
    (tmp_path / "class_patch" / "patched_files.sha256").write_text("abc  x\n")
    (tmp_path / "README.md").write_text("CLASS v3.2.0 pinned at aa92943e\n")
    (tmp_path / "apply.log").write_text("$ git apply --check ptum.patch\npatching file x\n")
    (tmp_path / "build.log").write_text("make class\nbuilt class\nPASS\n")
    (tmp_path / "prod.yaml").write_text("likelihood:\n  planck: null\nparams:\n  A_s: null\n")
    (tmp_path / "planck.dataset").write_text("dataset metadata\n")
    (tmp_path / "run_1.txt").write_text("weight -logpost chi2\n")

    inventory = build_inventory(tmp_path)
    items = _by_id(inventory)

    for item_id in (
        "class_patch_source",
        "patch_checksum",
        "upstream_version_pin",
        "clean_tree_apply_log",
        "cobaya_configs",
        "mcmc_chains",
    ):
        assert items[item_id]["present"] is True, item_id

    # Even with everything a filesystem can hold, the gate stays open: the
    # independent rerun is not a file.
    assert inventory["gate9_status"] == "NOT MET"
    assert inventory["independent_rerun_demonstrated"] is False
    assert items["independent_posterior_rerun"]["present"] is False
    assert inventory["present_count"] < inventory["required_count"]


def test_repository_state_matches_the_documented_gate9_evidence():
    """The tracked tree must keep the CLASS patch, its checksum and the pin."""
    inventory = build_inventory(REPO_ROOT)
    items = _by_id(inventory)

    assert items["class_patch_source"]["present"] is True
    assert items["patch_checksum"]["present"] is True
    assert items["upstream_version_pin"]["present"] is True

    # The observational chain is not in the repository; if this ever flips, the
    # acceptance document must be revisited at the same time.
    assert items["mcmc_chains"]["present"] is False
    assert items["cobaya_configs"]["present"] is False
    assert inventory["gate9_status"] == "NOT MET"
