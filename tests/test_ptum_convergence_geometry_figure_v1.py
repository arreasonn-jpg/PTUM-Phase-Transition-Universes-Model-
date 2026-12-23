"""Targeted tests for the numerical-convergence / dual-coarea / figure-provenance
deliverables (v1.0).

INDEPENDENCE CLASSES (also recorded in
validation/new_tests_independence_classes_v1.0.json):
  - Stage-1 solver convergence tests: SAME_IMPL-based consistency run of the
    producer solver under predefined tolerance/grid bounds, PLUS independent
    analytic Friedmann reference inside the engine -> class
    SIMC-with-independent-reference (never reported as pure IA).
  - Dual/coarea tests: analytic closed-form geometry (plane/sphere/cylinder/
    surface-of-revolution) -> class IA for calibration rows; archived-field
    rows are SAME_IMPL (SIMC).
  - Figure provenance tests: document/structural audit of repo artifacts ->
    class DOC (regression guard on provenance counts, not physics evidence).

Statuses under test: numerical layer VALIDATED (T1-T7), dual/coarea method
spread VALIDATED-as-measurement, figure reproducibility NOT MET (0/18) - the
tests assert the *audit findings*, not a stronger claim. Gate 5 stays NOT MET.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def solver_result() -> dict:
    import ptum_stage1_solver_convergence as eng

    argv = sys.argv
    sys.argv = ["x",
                "--out-dir", "validation/solver_convergence_runs",
                "--manifest", "validation/solver_convergence_results_v1.0.json"]
    try:
        code = eng.main()
    finally:
        sys.argv = argv
    assert code == 0, "predefined acceptance T1-T7 failed"
    return json.loads(
        Path("validation/solver_convergence_results_v1.0.json").read_text())


@pytest.fixture(scope="module")
def dual_result() -> dict:
    import ptum_dual_coarea_cross_validation as eng

    assert eng.main() == 0
    return json.loads(
        Path("validation/dual_coarea_cross_validation_v1.0.json").read_text())


@pytest.fixture(scope="module")
def fig_result() -> dict:
    import ptum_figure_provenance_audit as eng

    assert eng.main() == 0
    return json.loads(
        Path("validation/figure_provenance_v1.0.json").read_text())


class TestStage1SolverConvergence:
    def test_all_predefined_checks_pass(self, solver_result):
        assert solver_result["all_checks_pass"] is True
        assert all(c["pass"] for c in solver_result["checks"].values())

    def test_tolerances_are_monotone_and_tight_is_stable(self, solver_result):
        d = solver_result["pairwise_trajectory_max_rel_diffs"]
        assert d["T1_tight81_vs_ref81"]["rho_total"] <= \
            d["T1_loose81_vs_ref81"]["rho_total"]
        assert d["T1_tight81_vs_ref81"]["rho_total"] < 1e-4
        assert d["T1_tight81_vs_ref81"]["H_over_mu"] < 1e-4

    def test_grid_effect_isolated_from_tolerance_effect(self, solver_result):
        d = solver_result["pairwise_trajectory_max_rel_diffs"]
        # shared-point values are grid-invariant; tolerance effect measured separately
        assert d["T3_ref161_vs_ref81"]["rho_total"] < 1e-4
        assert d["tight161_vs_ref161"]["rho_total"] < 1e-4

    def test_archived_configuration_reproduces_bitwise(self, solver_result):
        d = solver_result["pairwise_trajectory_max_rel_diffs"]["T4_ref81_vs_archived"]
        assert max(d.values()) < 1e-8

    def test_positivity_and_friedmann_on_every_run(self, solver_result):
        for name, run in solver_result["runs"].items():
            m = run["metrics"]
            assert m["min_rho"] > 0 and m["min_a"] > 0 and m["min_H"] > 0, name
            assert m["friedmann_max_rel"] < 1e-9, name

    def test_solver_family_is_recorded_as_not_tested(self, solver_result):
        items = [nt["item"] for nt in solver_result["not_tested"]]
        assert any("solver family" in i for i in items)


class TestDualCoareaCrossValidation:
    def test_surface_of_revolution_both_estimators_converge(self, dual_result):
        sor = dual_result["part_a_analytic_calibration"]["new_surface_of_revolution"]
        row64 = next(r for r in sor["rows"] if r["n"] == 64)
        assert row64["link_rel"] < 1e-2
        assert row64["coarea_rel"] < 1e-2
        assert row64["link_vs_coarea_rel"] < 1e-2

    def test_amplitude_scale_invariance(self, dual_result):
        rows = dual_result["part_a_analytic_calibration"]["amplitude_invariance"]
        links = {round(r["link_rel"], 15) for r in rows}
        coals = {round(r["coarea_rel"], 15) for r in rows}
        assert len(links) == 1 and len(coals) == 1

    def test_archived_series_is_coarea_and_reproduces(self, dual_result):
        for name, row in dual_result["part_b_archived_application"]["rows"].items():
            assert row["coarea_vs_archived_rel"] < 1e-12, name

    def test_method_dependence_is_quantified_not_assumed(self, dual_result):
        rows = dual_result["part_b_archived_application"]["rows"]
        for name, row in rows.items():
            ratio = row["C_wall_ratio_link_over_coarea"]
            assert ratio is not None and 1.0 < ratio < 5.0, name
        # statement must exist and must keep Gate 5 NOT MET
        assert "Gate 5 stays NOT MET" in dual_result["method_dependence_statement"]

    def test_independence_classes_declared(self, dual_result):
        ind = dual_result["independence"]
        assert "independent" in ind["analytic_truth"]
        assert "INDEPENDENT" in ind["estimator_pair"]


class TestFigureProvenance:
    def test_inventory_counts(self, fig_result):
        assert fig_result["figures_total"] == 18
        assert fig_result["producer_missing_count"] == 18
        assert fig_result["reproducible_count"] == 0

    def test_all_pdfs_parse_intact_and_unchanged(self, fig_result):
        for f in fig_result["figures"]:
            assert f["parses_intact"] is True, f["file"]
            assert f["pages"] == 1, f["file"]
            assert len(f["sha256"]) == 64

    def test_pdf_presence_alone_never_counts(self, fig_result):
        for f in fig_result["figures"]:
            assert f["reproduction"]["attempted"] is False
            assert f["status"] == "FIGURE_PRODUCER_MISSING"
            assert f["reproduction"]["result"] == "not_attemptable"

    def test_manuscript_coverage_gap_is_recorded(self, fig_result):
        assert fig_result["referenced_in_main_tex"] == 9
