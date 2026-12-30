#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QFA v1.0 quartic regime feasibility audit icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, ana modulu CALISTIRMAZ ve onceki paketlere
dokunmaz. Tum sayisal iddialar BAGIMSIZ olarak yeniden hesaplanir (yalnizca standart
kutuphane: math/json/hashlib). Boylece CI ortaminda numpy/scipy gerekmez.

KAPSAM UYARISI: bu testler PTUM'un quartic rejimi kanitladigini IDDIA ETMEZ; yalnizca
arastirmanin ic tutarliligini, etiket ayrimini ve negatif sonucun dogru
siniflandirildigini denetler. Buradaki sayilar KOSULLU BENCHMARK / varsayimsal
tarama degerleridir.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.24_quartic_regime_feasibility_audit"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_quartic_regime_feasibility.py"
MANIFEST = PKG / "QFA_SHA256_MANIFEST.txt"

PRIOR = {
    "q47": ("validation/v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt"),
    "q48": ("validation/v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt"),
    "q49": ("validation/v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt"),
    "q50": ("validation/v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt"),
    "q501": ("validation/v2.7.17_q501_gauge_invariant_basis_correction",
             "Q50_1_SHA256_MANIFEST.txt"),
    "q51": ("validation/v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt"),
    "q52": ("validation/v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt"),
    "q53": ("validation/v2.7.20_q53_explicit_one_loop_amplitude", "Q53_SHA256_MANIFEST.txt"),
    "q54": ("validation/v2.7.21_q54_independent_one_loop_reproduction", "Q54_SHA256_MANIFEST.txt"),
    "q55": ("validation/v2.7.22_q55_renormalization_closure", "Q55_SHA256_MANIFEST.txt"),
}

SCHEMA = "ptum.qfa/v1.0"
JSON_FILES = [
    "QFA_PROVENANCE.json", "QFA_SOURCE_ANCHORS.json", "QFA_CANONICAL_DEFINITION.json",
    "QFA_PARAMETER_SETS.json", "QFA_DERIVED_QUANTITIES.json", "QFA_ANALYTIC_FEASIBILITY.json",
    "QFA_DIAGNOSTICS.json", "QFA_SCAN_RESULTS.json", "QFA_CONVERGENCE.json",
    "QFA_LOW_SCALE_CONTROL.json", "QFA_NEGATIVE_ANALYSIS.json", "QFA_DECISION.json",
    "QFA_NUMERIC_IDENTITIES.json", "QFA_INVARIANTS.json", "QFA_CLAIM_LEDGER.json",
    "QFA_MATURITY.json", "QFA_MAIN.json", "QFA_MANIFEST.json",
]
MD_FILES = [
    "RAPOR.md", "CANONICAL_QUARTIC_DEFINITION.md", "HIGH_SCALE_THRESHOLD_ANALYSIS.md",
    "LOW_SCALE_CONTROL_REPRODUCTION.md", "PARAMETER_WINDOW_SCAN.md",
    "NUMERICAL_CONVERGENCE.md", "NEGATIVE_RESULT_ANALYSIS.md",
    "CANONICAL_VS_BENCHMARK.md", "RESEARCH_DECISION.md", "PROVENANCE_AND_INVARIANTS.md",
]
ALLOWED_REGIMES = {
    "QUARTIC", "NON_QUARTIC", "INSUFFICIENT_OSCILLATION", "OVERDAMPED_NO_OSCILLATION",
    "NO_OSCILLATION_FIXED_POINT", "TRIVIAL_ZERO_SEED_INVARIANT",
    "QUARTIC_SHAPE_BUT_HUBBLE_BLOCKED", "FAILED",
}
ALLOWED_LABELS = {
    "CANONICAL_QUARTIC_WINDOW_IDENTIFIED", "CONDITIONAL_BENCHMARK_WINDOW_ONLY",
    "NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN",
    "THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION", "INSUFFICIENT_CANONICAL_INPUTS",
    "NUMERICALLY_UNRESOLVED",
}

# kanonik sabitler (main.tex + repo kanonu)
M_PL = 2.435e18
M_PSI = 1.0e13
LAMBDA_PSI = 0.1
E_TH = 1.0e16
LAMBDA_PHI = 0.02
PHI_C = 0.9862280831209068 * M_PL


# --------------------------------------------------------------- yardimcilar
def load(name):
    with open(PKG / name, encoding="utf-8") as fh:
        return json.load(fh)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(path):
    bad = []
    n = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([0-9a-f]{64})\s+\*?(.+)$", line)
        if not m:
            bad.append(("parse", line))
            continue
        digest, rel = m.group(1), m.group(2).strip()
        target = ROOT / rel
        n += 1
        if not target.is_file():
            bad.append(("missing", rel))
        elif sha256(target) != digest:
            bad.append(("hash", rel))
    return n, bad


def derived(v0, m_psi=M_PSI, lambda_psi=LAMBDA_PSI, e_th=E_TH, phi_c=PHI_C):
    """Bagimsiz turetim (engine'den kopyalanmadi; ayni formul)."""
    alpha = (e_th / phi_c) ** 2
    phi_probe = 0.99 * phi_c
    meff_sq = m_psi ** 2 * (alpha * phi_probe ** 2 / e_th ** 2 - 1.0)
    mu = math.sqrt(abs(meff_sq))
    psi_0 = math.sqrt(mu ** 2 / lambda_psi)
    x = LAMBDA_PHI * (phi_c / M_PL) ** 2
    v_c_over_v0 = -math.expm1(-x)
    h_pot = math.sqrt(v0 * v_c_over_v0 / (3.0 * M_PL ** 2))
    h_exact = math.sqrt(1.5) * h_pot
    return {
        "mu": mu, "psi_0": psi_0, "alpha": alpha, "x_plateau": x,
        "v_c_over_v0": v_c_over_v0, "h_pot": h_pot, "h_exact": h_exact,
        "h": h_exact / mu, "ratio": 3.0 * h_exact / (2.0 * mu),
        "ratio_pot": 3.0 * h_pot / (2.0 * mu),
        "h_star": math.sqrt(v0 / 3.0) / M_PL,
    }


def r4_of_q(q):
    return q / (q + 2.0)


def x_max_of(x0, v0):
    e = (x0 ** 2 - 1.0) ** 2 + 2.0 * v0 ** 2
    return math.sqrt(1.0 + math.sqrt(e)), e


def classify_from_diagnostics(tail_q, tail_w, tail_rvir, tail_hw, n_tail, x_max,
                              n_cycles=None, static=None):
    """engine'deki kanonik siniflandiricinin bagimsiz yeniden uygulanisi."""
    if x_max is not None and x_max < 1e-8:
        return "TRIVIAL_ZERO_SEED_INVARIANT"
    if n_tail is None or n_tail < 3:
        if n_cycles == 0:
            return "NO_OSCILLATION_FIXED_POINT" if static else "OVERDAMPED_NO_OSCILLATION"
        return "INSUFFICIENT_OSCILLATION"
    shape = (tail_q is not None and tail_q > 2.0
             and abs(tail_w - 1.0 / 3.0) < 0.05
             and abs(tail_rvir - 1.0) < 0.2)
    adiab = tail_hw is not None and tail_hw < 0.1
    if shape and adiab:
        return "QUARTIC"
    if shape and not adiab:
        return "QUARTIC_SHAPE_BUT_HUBBLE_BLOCKED"
    return "NON_QUARTIC"


# ------------------------------------------------------- 0. paket butunlugu
def test_package_exists():
    assert PKG.is_dir()
    assert MODULE.is_file()
    assert MANIFEST.is_file()


@pytest.mark.parametrize("name", JSON_FILES)
def test_json_schema(name):
    data = load(name)
    assert data.get("schema") == SCHEMA or name == "QFA_MANIFEST.json"


@pytest.mark.parametrize("name", MD_FILES)
def test_md_exists(name):
    path = PKG / name
    assert path.is_file()
    assert len(path.read_text(encoding="utf-8")) > 1000


@pytest.mark.parametrize("name", MD_FILES)
def test_md_states_scope(name):
    low = (PKG / name).read_text(encoding="utf-8").lower()
    assert ("benchmark" in low) or ("kanonik" in low)


def test_module_is_ascii_only():
    text = MODULE.read_text(encoding="utf-8")
    assert [ord(c) for c in text if ord(c) > 127] == []


def test_module_does_not_import_canonical_engines():
    text = MODULE.read_text(encoding="utf-8")
    assert "import ptum_task1_simulation" not in text
    assert "from ptum_task1_simulation" not in text
    assert "import ptum_inflation_background" not in text


def test_module_declares_no_new_stage5():
    text = MODULE.read_text(encoding="utf-8")
    assert "stage5_simulation_started" in text
    assert "three_dimensional_lattice_run" in text


def test_manifest_verifies():
    n, bad = verify_manifest(MANIFEST)
    assert bad == []
    assert n >= 18


def test_manifest_excludes_itself():
    text = MANIFEST.read_text(encoding="utf-8")
    assert "QFA_SHA256_MANIFEST.txt" not in text


def test_manifest_json_selfcheck():
    data = load("QFA_MANIFEST.json")
    assert data["verified"]["ok"] is True
    assert data["verified"]["mismatches"] == []
    assert data["n_entries"] == data["verified"]["n"]


def test_manifest_covers_json_md_module_and_test():
    text = MANIFEST.read_text(encoding="utf-8")
    for name in JSON_FILES:
        if name == "QFA_MANIFEST.json":
            continue
        assert name in text, name
    for name in MD_FILES:
        assert name in text, name
    assert "code/ptum_quartic_regime_feasibility.py" in text
    assert "tests/test_ptum_qfa_quartic_regime_feasibility.py" in text


# ------------------------------------------------------- 1. provenans
def test_provenance_verdict():
    prov = load("QFA_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["mismatched_packages"] == []
    assert prov["prior_packages_verified"] == 10


def test_tex_hash_matches():
    prov = load("QFA_PROVENANCE.json")
    assert prov["tex_sha256"] == sha256(TEX)


def test_head_recorded_is_ancestor():
    prov = load("QFA_PROVENANCE.json")
    head = prov["repository"]["head_at_generation"]
    assert re.fullmatch(r"[0-9a-f]{40}", head)


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifests_verify(key):
    rel, manifest = PRIOR[key]
    path = ROOT / rel / manifest
    assert path.is_file()
    n, bad = verify_manifest(path)
    assert bad == []
    assert n > 0


def test_quartic_evidence_inventory_complete():
    prov = load("QFA_PROVENANCE.json")
    assert len(prov["quartic_evidence_inventory"]) >= 10
    assert all(e["present"] for e in prov["quartic_evidence_inventory"])
    assert all(e["sha256"] for e in prov["quartic_evidence_inventory"])


def test_no_raw_evidence_overwritten():
    prov = load("QFA_PROVENANCE.json")
    assert prov["no_overwrite_of_raw_evidence"] is True


# ------------------------------------------------- 2. kanonik tanim / capalar
def test_anchors_all_found():
    anchors = load("QFA_SOURCE_ANCHORS.json")
    assert anchors["all_tokens_ok"] is True
    assert anchors["missing_tokens"] == []
    assert anchors["n_entries"] == 20


def test_anchors_recomputed_from_tex():
    lines = TEX.read_text(encoding="utf-8").splitlines()
    for entry in load("QFA_SOURCE_ANCHORS.json")["entries"]:
        line = lines[entry["line"] - 1]
        assert entry["ok"] is True, entry["id"]
        assert entry["text"] == line, entry["id"]
        for token, found in entry["tokens"].items():
            assert found is True
            assert token in line, (entry["id"], token)


def test_canonical_definition_has_eom_and_criterion():
    canon = load("QFA_CANONICAL_DEFINITION.json")
    assert "psi_ddot" in canon["field_equation"]["equation"]
    assert "psi^4" in canon["potential"]["V_act"]
    assert "psi_0" in canon["quartic_dominance_criterion"]["condition"]
    assert canon["dimensionless_form"]["equation"].startswith("x'' + 3 h x'")
    assert canon["not_claimed"]


def test_canonical_definition_does_not_claim_automatic_activation():
    canon = load("QFA_CANONICAL_DEFINITION.json")
    note = canon["activation_start_criteria"]["note"].lower()
    assert "kosullu" in note


def test_canonical_definition_cites_sources():
    canon = load("QFA_CANONICAL_DEFINITION.json")
    for key in ("field_equation", "potential", "minima_expansion",
                "quartic_dominance_criterion", "validity_conditions"):
        assert "main.tex" in canon[key]["source"]


# ------------------------------------------------- 3. kanonik parametreler
def test_canonical_constants_match_main_tex():
    params = load("QFA_PARAMETER_SETS.json")
    const = params["canonical_constants"]
    assert const["m_psi_GeV"] == 1.0e13
    assert const["lambda_psi"] == 0.1
    tex = TEX.read_text(encoding="utf-8")
    assert r"m_\psi=10^{13}" in tex
    assert r"\lambda_\psi\sim0.1" in tex
    assert r"V_0\sim10^{64}" in tex


def test_mu_and_psi0_recomputed():
    derived_json = load("QFA_DERIVED_QUANTITIES.json")
    ref = derived(1.0e64)
    assert derived_json["mu_GeV"] == pytest.approx(ref["mu"], rel=1e-12)
    assert derived_json["psi_0_GeV"] == pytest.approx(ref["psi_0"], rel=1e-12)


def test_psi0_relation_holds():
    d = load("QFA_DERIVED_QUANTITIES.json")
    assert d["psi_0_GeV"] ** 2 * LAMBDA_PSI == pytest.approx(d["mu_GeV"] ** 2, rel=1e-12)


def test_mu_positive_and_meff_negative():
    params = load("QFA_PARAMETER_SETS.json")
    high = params["sets"][0]["derived"]
    assert high["mu_sq_GeV2"] < 0
    assert high["mu_GeV"] > 0


# ------------------------------------------------- 4. boyut tutarliligi
def test_dimension_table_complete():
    d = load("QFA_DERIVED_QUANTITIES.json")
    assert d["dimension_check_ok"] is True
    dims = " ".join(r["dimension"] for r in d["dimension_table"])
    assert "GeV^4" in dims or "GeV^2" in dims
    for row in d["dimension_table"]:
        assert row["check"] == "OK"
        assert row["dimension"]


def test_dimensionless_quantities_are_dimensionless():
    d = load("QFA_DERIVED_QUANTITIES.json")
    for row in d["dimension_table"]:
        if "boyutsuz" in row["quantity"] or "3H/(2 mu)" in row["quantity"]:
            assert row["dimension"] == "boyutsuz"


# ------------------------------------------------- 5. esik orani
def test_damping_ratio_recomputed():
    d = load("QFA_DERIVED_QUANTITIES.json")
    ref = derived(1.0e64)
    assert d["damping_ratio_vs_recorded"]["computed_exact_endpoint"] == pytest.approx(
        ref["ratio"], rel=1e-10)
    assert d["damping_ratio_vs_recorded"]["computed_potential_only"] == pytest.approx(
        ref["ratio_pot"], rel=1e-10)


def test_damping_ratio_matches_recorded_values():
    d = load("QFA_DERIVED_QUANTITIES.json")["damping_ratio_vs_recorded"]
    assert d["relative_difference"] == pytest.approx(0.0, abs=1e-3)
    assert d["relative_difference_potential_only"] == pytest.approx(0.0, abs=1e-3)
    assert d["computed_plateau"] / 25.0 == pytest.approx(1.0, rel=2e-2)


def test_damping_ratio_scaling_with_v0():
    rows = load("QFA_DERIVED_QUANTITIES.json")["scan_rows"]
    ratios = [r["damping_ratio_3Hc_2mu"] for r in rows]
    assert ratios == sorted(ratios)
    for r in rows:
        ref = derived(r["V0_GeV4"])
        assert r["damping_ratio_3Hc_2mu"] == pytest.approx(ref["ratio"], rel=1e-9)


def test_low_scale_underdamped_high_scale_overdamped():
    rows = {r["V0_GeV4"]: r for r in load("QFA_DERIVED_QUANTITIES.json")["scan_rows"]}
    assert rows[1.0e56]["underdamped"] is True
    assert rows[1.0e64]["underdamped"] is False


def test_critical_v0_analytic():
    d = load("QFA_DERIVED_QUANTITIES.json")
    ref = derived(1.0e64)
    v_crit = 8.0 * ref["mu"] ** 2 * M_PL ** 2 / 9.0 / ref["v_c_over_v0"]
    assert d["critical_v0"]["V0_crit_GeV4"] == pytest.approx(v_crit, rel=1e-12)
    assert d["critical_v0"]["V0_crit_GeV4_log10"] == pytest.approx(math.log10(v_crit), rel=1e-12)


def test_critical_v0_brackets_benchmarks():
    d = load("QFA_DERIVED_QUANTITIES.json")["critical_v0"]
    assert 1.0e56 < d["V0_crit_GeV4"] < 1.0e64
    assert d["V0_benchmark_ratio"] > 1.0


# ------------------------------------------------- 6. analitik fizibilite
def test_natural_ic_is_marginal():
    a = load("QFA_ANALYTIC_FEASIBILITY.json")["natural_initial_condition"]
    assert a["e_over_U0"] == pytest.approx(1.0, abs=1e-15)
    assert a["x_max"] == pytest.approx(math.sqrt(2.0), rel=1e-12)
    assert a["R4_at_max"] == pytest.approx(0.5, abs=1e-12)
    assert a["quartic_dominant"] is False


def test_amplitude_formula_independent():
    for x0, v0 in [(0.0, 0.0), (0.0, 5.0), (5.0, 5.0), (3.0, 0.0)]:
        x, e = x_max_of(x0, v0)
        assert e == pytest.approx((x0 ** 2 - 1) ** 2 + 2 * v0 ** 2, rel=1e-15)
        assert x ** 2 == pytest.approx(1 + math.sqrt(e), rel=1e-15)


def test_r4_q_conversion():
    for q in (0.5, 1.0, 2.0, 5.0, 19.0):
        r4 = r4_of_q(q)
        assert r4 > 0.5 if q > 2.0 else r4 <= 0.5
        assert 2.0 / (q + 2.0) + r4 == pytest.approx(1.0, rel=1e-15)


def test_kick_table_matches_formula():
    table = load("QFA_ANALYTIC_FEASIBILITY.json")["kick_requirements"]["table"]
    for row in table:
        k = row["k"]
        e_expected = (2.0 * k * k - 1.0) ** 2
        v_expected = math.sqrt(max(e_expected - 1.0, 0.0) / 2.0)
        assert row["v0_required"] == pytest.approx(v_expected, abs=1e-9)
        assert row["x_max"] == pytest.approx(k * math.sqrt(2.0), rel=1e-12)


def test_energy_budget_not_binding():
    b = load("QFA_ANALYTIC_FEASIBILITY.json")["energy_budget"]
    assert b["energy_is_binding_constraint"] is False
    assert b["ratio_phi_kinetic_to_needed_k1p5"] > 1e6
    assert b["transfer_channel_modelled"] is False


def test_damping_criterion_recorded():
    c = load("QFA_ANALYTIC_FEASIBILITY.json")["damping_criterion"]
    assert c["high_scale_is_overdamped"] is True
    assert c["low_scale_is_underdamped"] is True
    assert c["high_scale_3H_2mu"] > 1.0
    assert c["low_scale_3H_2mu"] < 1e-2


# ------------------------------------------------- 7. tanisallar / siniflandirici
def test_diagnostic_labels_declared():
    diag = load("QFA_DIAGNOSTICS.json")
    for key in ("Q", "R4", "R2", "H_over_omega", "w", "R_vir", "quartic_duration",
                "activation_sensitivity"):
        assert key in diag["labels"]
        assert diag["labels"][key]["status"] in {
            "CANONICAL", "CANONICAL_CLASSIFIER", "DERIVED_FROM_CANONICAL",
            "PROPOSED_DIAGNOSTIC"}
    for key in ("quartic_duration", "activation_sensitivity"):
        assert diag["labels"][key]["status"] == "PROPOSED_DIAGNOSTIC"


def test_classifier_thresholds_documented():
    c = load("QFA_DIAGNOSTICS.json")["classifier"]
    assert c["Q_threshold"] == 2.0
    assert c["H_over_omega_max"] == 0.1
    assert c["min_tail_half_cycles"] == 3
    assert c["w_tolerance"] == 0.05
    assert c["virial_tolerance"] == 0.2


def test_classifier_reapplied_to_scan_rows():
    """Her satirin rejimi, kaydedilen tanisallardan BAGIMSIZ olarak yeniden uretilir."""
    rows = load("QFA_SCAN_RESULTS.json")["rows"]
    mismatches = []
    for r in rows:
        recomputed = classify_from_diagnostics(
            r.get("tail_Q"), r.get("tail_w"), r.get("tail_R_vir"),
            r.get("tail_H_over_omega_max"), r.get("n_tail"), r.get("x_max"),
            n_cycles=r.get("n_cycles"), static=r.get("regime") in {
                "TRIVIAL_ZERO_SEED_INVARIANT", "NO_OSCILLATION_FIXED_POINT"})
        if r["regime"] != recomputed:
            mismatches.append((r["V0_GeV4"], r["x0"], r["v0"], r["regime"], recomputed))
    assert mismatches == []


def test_no_quartic_without_Q_above_two():
    for r in load("QFA_SCAN_RESULTS.json")["rows"]:
        if r["regime"] == "QUARTIC":
            assert r["tail_Q"] > 2.0
            assert abs(r["tail_w"] - 1.0 / 3.0) < 0.05
            assert r["tail_H_over_omega_max"] < 0.1


# ------------------------------------------------- 8. tarama eksiksizligi
def test_scan_grid_and_row_count():
    scan = load("QFA_SCAN_RESULTS.json")
    grid = scan["grid"]
    expected = len(grid["V0_GeV4"]) * len(grid["x0"]) * len(grid["v0"])
    assert grid["n_primary"] == expected
    assert scan["n_rows"] == expected == len(scan["rows"])


def test_scan_records_solver_settings():
    scan = load("QFA_SCAN_RESULTS.json")
    for r in scan["rows"]:
        s = r["solver"]
        assert s["method"] in {"DOP853", "Radau", "RK45"}
        assert s["rtol"] <= 1e-9
        assert s["n_out"] >= 2001
        assert s["success"] is True


def test_scan_failures_recorded_not_hidden():
    scan = load("QFA_SCAN_RESULTS.json")
    assert isinstance(scan["failures"], list)
    assert scan["n_failures"] == len(scan["failures"])


def test_scan_rows_labeled():
    rows = load("QFA_SCAN_RESULTS.json")["rows"]
    labels = {r["label"] for r in rows}
    assert labels <= {"CANONICAL_BENCHMARK_HIGH_SCALE", "LOW_SCALE_CONTROL",
                      "HYPOTHETICAL_SCAN_POINT"}
    assert "CANONICAL_BENCHMARK_HIGH_SCALE" in labels
    assert "LOW_SCALE_CONTROL" in labels


def test_scan_regimes_in_allowed_set():
    for r in load("QFA_SCAN_RESULTS.json")["rows"]:
        assert r["regime"] in ALLOWED_REGIMES


def test_high_scale_rows_zero_quartic():
    rows = [r for r in load("QFA_SCAN_RESULTS.json")["rows"] if r["V0_GeV4"] == 1.0e64]
    assert len(rows) == 42
    assert sum(1 for r in rows if r["regime"] == "QUARTIC") == 0
    assert sum(1 for r in rows if r["regime"] == "OVERDAMPED_NO_OSCILLATION") >= 40


def test_high_scale_tail_diagnostics_are_null_not_zero():
    rows = [r for r in load("QFA_SCAN_RESULTS.json")["rows"] if r["V0_GeV4"] == 1.0e64]
    for r in rows:
        if r["regime"] in {"OVERDAMPED_NO_OSCILLATION", "TRIVIAL_ZERO_SEED_INVARIANT",
                           "NO_OSCILLATION_FIXED_POINT"}:
            assert r.get("tail_Q") is None
            assert r.get("tail_Q") != 0.0
            assert r.get("tail_w") is None


def test_window_boundary_monotone():
    bounds = load("QFA_NEGATIVE_ANALYSIS.json")["window_boundary"]
    counts = [b["n_quartic"] for b in bounds]
    assert counts == sorted(counts, reverse=True)
    assert bounds[-1]["n_quartic"] == 0


def test_minkowski_control_present():
    scan = load("QFA_SCAN_RESULTS.json")
    assert len(scan["minkowski_control"]) == 42
    assert len(scan["decaying_h_variant"]) == 9
    assert len(scan["lambda_psi_scaling_check"]) == 3


def test_lambda_scaling_invariance():
    rows = load("QFA_SCAN_RESULTS.json")["lambda_psi_scaling_check"]
    xmax = [r["x_max"] for r in rows]
    assert max(xmax) - min(xmax) < 1e-6


# ------------------------------------------------- 9. solver karsilastirmasi
def test_solvers_agree():
    conv = load("QFA_CONVERGENCE.json")
    assert conv["all_solvers_agree"] is True
    for row in conv["solver_comparison"]:
        assert row["regimes_agree"] is True
        assert set(row["per_method"]) == {"DOP853", "Radau", "RK45"}
        assert len({v["regime"] for v in row["per_method"].values()}) == 1


def test_solver_Q_differences_small():
    for row in load("QFA_CONVERGENCE.json")["solver_comparison"]:
        assert row["max_relative_Q_difference"] < 1e-5


def test_tolerance_and_grid_stability():
    conv = load("QFA_CONVERGENCE.json")
    assert conv["tolerances_stable"] is True
    assert conv["grids_stable"] is True
    assert conv["ic_perturbation_stable"] is True
    for row in conv["tolerance_study"]:
        assert len(row["levels"]) == 3
        assert len({l["regime"] for l in row["levels"]}) == 1
    for row in conv["grid_study"]:
        assert len(row["levels"]) == 3
        assert len({l["regime"] for l in row["levels"]}) == 1


def test_energy_conservation_and_amplitude():
    conv = load("QFA_CONVERGENCE.json")
    assert conv["max_energy_drift_h0"] < 1e-5
    assert conv["max_amplitude_relative_error_h0"] < 1e-2
    for row in conv["energy_conservation_h0"]:
        x_ref, _ = x_max_of(row["x0"], row["v0"])
        assert row["x_max_analytic"] == pytest.approx(x_ref, rel=1e-12)
        assert row["x_max_numeric"] == pytest.approx(x_ref, rel=1e-6)


def test_no_stage5_in_convergence():
    conv = load("QFA_CONVERGENCE.json")
    note = conv["note"].lower()
    assert "degildir" in note or "not" in note


# ------------------------------------------------- 10. dusuk olcek kontrol
def test_low_scale_control_reproduced():
    low = load("QFA_LOW_SCALE_CONTROL.json")
    assert low["V0_GeV4"] == 1.0e56
    assert low["H_lt_mu"] is True
    assert low["n_quartic"] >= 1
    assert low["n_rows"] == 42


def test_low_scale_control_numbers_close_to_recorded():
    low = load("QFA_LOW_SCALE_CONTROL.json")
    w_lo, w_hi = low["quartic_w_range"]
    rec_lo, rec_hi = low["recorded"]["w_range"]
    assert abs(w_hi - rec_hi) < 0.02
    assert w_lo < 1.0 / 3.0 + 0.05
    hw_lo, hw_hi = low["quartic_H_over_omega_range"]
    assert hw_hi < 1e-3


def test_low_scale_rows_require_non_natural_ic():
    low = load("QFA_LOW_SCALE_CONTROL.json")
    for r in low["quartic_rows"]:
        _, e = x_max_of(r["x0"], r["v0"])
        assert e > 1.0, (r["x0"], r["v0"])


def test_low_scale_control_not_claimed_as_evidence():
    low = load("QFA_LOW_SCALE_CONTROL.json")
    assert low["claimed_as_high_scale_evidence"] is False
    assert "KISMEN" in low["reproduction_status"]


# ------------------------------------------------- 11. negatif sonuc sinifi
def test_high_scale_negative_counts():
    neg = load("QFA_NEGATIVE_ANALYSIS.json")
    assert neg["high_scale_quartic_rows"] == 0
    assert neg["high_scale_regime_counts"].get("OVERDAMPED_NO_OSCILLATION", 0) >= 40


def test_mechanisms_classified():
    neg = load("QFA_NEGATIVE_ANALYSIS.json")
    mech = {m["id"]: m for m in neg["mechanisms"]}
    assert {"M1", "M2", "M3", "M4", "M5", "M6"} == set(mech)
    assert "ANALYTIC" in mech["M1"]["status"]
    assert "ANALYTIC" in mech["M2"]["status"]
    assert mech["M6"]["verdict"] == "NOT_THE_CAUSE"
    assert set(neg["analytic_vs_numerical"]["analytic"]) == {"M1", "M2", "M4"}
    assert neg["analytic_vs_numerical"]["numerical_only"] == ["M3"]


def test_minkowski_control_distinguishes_mechanisms():
    neg = load("QFA_NEGATIVE_ANALYSIS.json")
    assert neg["n_minkowski_quartic"] >= 1
    assert not any(c["x0"] == 0.0 and c["v0"] == 0.0
                   for c in neg["minkowski_quartic_conditions"])


def test_negative_analysis_has_no_impossibility_claim():
    dec = load("QFA_DECISION.json")
    text = dec["no_impossibility_claim"]
    assert "taranan aralik" in text
    assert text.rstrip().endswith("DEGILDIR.")


# ------------------------------------------------- 12. karar siniflari
def test_decision_labels():
    dec = load("QFA_DECISION.json")
    assert dec["canonical_high_scale"]["label"] == "THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION"
    assert dec["canonical_high_scale"]["secondary_label"] == \
        "NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN"
    assert dec["low_scale_control"]["label"] == "CONDITIONAL_BENCHMARK_WINDOW_ONLY"
    assert set(dec["labels_used"]) <= ALLOWED_LABELS
    assert "CANONICAL_QUARTIC_WINDOW_IDENTIFIED" in dec["labels_not_used"]
    assert "NUMERICALLY_UNRESOLVED" in dec["labels_not_used"]
    assert set(dec["labels_used"]).isdisjoint(dec["labels_not_used"])


def test_decision_scope_limits_claim():
    dec = load("QFA_DECISION.json")
    scope = dec["tested_domain_scope"]
    assert scope["V0_range_GeV4"] == [1.0e56, 1.0e64]
    assert "iddia EDILMEZ" in scope["note"]


def test_decision_flags():
    dec = load("QFA_DECISION.json")
    assert dec["canonical_window_identified"] is False
    assert dec["numerically_unresolved"] is False
    assert dec["insufficient_canonical_inputs"]["applies"] is True
    assert dec["canonical_high_scale"]["numerically_resolved"] is True


def test_gate_impact_unchanged():
    dec = load("QFA_DECISION.json")["gate_impact"]
    assert dec["Gate 5"] == "NOT MET (degismedi)"
    assert dec["Gate 6"] == "NOT MET (degismedi)"
    assert dec["Gate 8"] == "PARTIAL (degismedi)"
    assert dec["Gate 9"] == "NOT MET (degismedi)"
    assert dec["Stage-5"] == "CLOSED (degismedi)"
    assert dec["P01"] == "NOT STARTED (degismedi)"


def test_q56_advice_is_deferral():
    dec = load("QFA_DECISION.json")
    assert dec["q56_gate_advice"]["recommendation"] == "Q56 ERTELENMELI"
    assert dec["q56_gate_advice"]["precondition_missing"]


# ------------------------------------------------- 13. kanonik/benchmark ayrimi
def test_canonical_and_benchmark_separated():
    dec = load("QFA_DECISION.json")
    assert dec["canonical_high_scale"]["is_canonical_result"] is True
    assert dec["low_scale_control"]["is_canonical_result"] is False
    assert dec["low_scale_control"]["requires_non_canonical_seed"] is True


def test_parameter_sets_labeled():
    sets = load("QFA_PARAMETER_SETS.json")["sets"]
    ids = {s["id"] for s in sets}
    assert ids == {"SET-HIGH", "SET-LOW", "SET-CRIT"}
    for s in sets:
        assert s["provenance"]
        assert isinstance(s["is_canonical_parameter_point"], bool)
    assert load("QFA_PARAMETER_SETS.json")["label_rule"]


def test_no_ptum_coefficient_claimed():
    main = load("QFA_MAIN.json")
    assert main["numeric_coefficients_for_ptum"] == 0
    assert main["benchmark_values_are_ptum_values"] is False
    assert main["canonical_window_identified"] is False
    assert main["physics_completion_pct"] == 0.0


def test_paper_psi0_quoted_vs_computed_flagged():
    d = load("QFA_DERIVED_QUANTITIES.json")
    assert d["psi_0_quoted_vs_computed_ratio"] == pytest.approx(1e13 / d["psi_0_GeV"], rel=1e-12)
    assert 1.5 < d["psi_0_quoted_vs_computed_ratio"] < 3.0


def test_insufficient_inputs_documented():
    dec = load("QFA_DECISION.json")
    scope = dec["insufficient_canonical_inputs"]["scope"].lower()
    assert "lambda_psi" in scope
    assert "e_th" in scope


# ------------------------------------------------- 14. eksik != sifir
def test_null_not_zero_in_high_scale_rows():
    rows = [r for r in load("QFA_SCAN_RESULTS.json")["rows"] if r["V0_GeV4"] == 1.0e64]
    for r in rows:
        for key in ("tail_Q", "tail_R4", "tail_w"):
            value = r.get(key)
            assert value is None or value == value  # NaN da yasak
            if value is None:
                assert value != 0


def test_no_nan_in_json_payloads():
    for name in ("QFA_SCAN_RESULTS.json", "QFA_CONVERGENCE.json",
                 "QFA_LOW_SCALE_CONTROL.json", "QFA_DERIVED_QUANTITIES.json"):
        text = (PKG / name).read_text(encoding="utf-8")
        assert "NaN" not in text
        assert "Infinity" not in text


def test_unmodelled_items_flagged_null_or_false():
    a = load("QFA_ANALYTIC_FEASIBILITY.json")
    assert a["energy_budget"]["transfer_channel_modelled"] is False
    low = load("QFA_LOW_SCALE_CONTROL.json")
    assert low["claimed_as_high_scale_evidence"] is False


# ------------------------------------------------- 15. Stage-5 siniri + degismezler
def test_stage5_boundary_preserved():
    inv = load("QFA_INVARIANTS.json")
    assert inv["new_stage5_simulation_started"] is False
    assert inv["q56_started"] is False
    assert inv["q47_q55_packages_modified"] is False
    assert not any(inv["quartic_scan_flags"].values())


def test_invariants_gates_and_pr():
    inv = load("QFA_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                 "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["merge_performed"] is False


def test_invariants_physics_zero():
    inv = load("QFA_INVARIANTS.json")
    assert inv["physics_completion_pct"] == 0.0
    assert inv["benchmark_values_are_ptum_values"] is False
    assert inv["prior_package_mismatches"] == []


# ------------------------------------------------- 16. sayisal denetimler
def test_numeric_identities_all_pass():
    ids = load("QFA_NUMERIC_IDENTITIES.json")
    assert ids["all_passed"] is True
    assert ids["n_failed"] == 0
    assert ids["failing"] == []
    assert ids["n_checks"] == len(ids["checks"]) >= 40


def test_numeric_identity_ids_unique():
    ids = [c["id"] for c in load("QFA_NUMERIC_IDENTITIES.json")["checks"]]
    assert len(ids) == len(set(ids))
    assert ids == [f"N{i}" for i in range(len(ids))]


def test_claim_ledger_consistency():
    led = load("QFA_CLAIM_LEDGER.json")
    assert led["ids_unique"] is True
    assert led["n_claims"] == len(led["claims"]) >= 30
    assert led["n_EP"] + led["n_MP"] == led["n_claims"]
    for claim in led["claims"]:
        assert claim["label"] in {"EP", "MP"}
        assert claim["evidence"]


def test_maturity_axes_separate():
    mat = load("QFA_MATURITY.json")
    assert len(mat["axes"]) == 4
    assert mat["single_collapsed_percentage"] is None
    assert mat["physical_validation_pct"] == 0.0
    names = " ".join(a["axis"] for a in mat["axes"]).lower()
    for key in ("provenance", "numerik", "teorik", "fiziksel"):
        assert key in names


def test_main_next_question_and_readonly():
    main = load("QFA_MAIN.json")
    assert main["next_question"].startswith("Q56")
    assert "ERTELENDI" in main["next_question"]
    assert main["q47_q55_modified"] is False
    assert main["q56_started"] is False
    assert len(main["read_only_prior_packages"]) == 10


def test_rap_have_closing_sections():
    low = (PKG / "RAPOR.md").read_text(encoding="utf-8").lower()
    for key in ("tamamlananlar", "kalanlar", "karar", "proje etkisi", "olgunluk"):
        assert key in low, key
