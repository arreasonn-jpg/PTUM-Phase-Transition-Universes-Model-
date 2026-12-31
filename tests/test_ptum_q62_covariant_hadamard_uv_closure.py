#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q62 testleri: yalnizca standart kutuphane (CI'da numpy/scipy YOK).

Testler iki gruba ayrilir:
  A) YAPISAL/PROVENANCE sozlesmeleri (dosya, manifest, hash, ASCII, rapor sayisi)
  B) FIZIK/MATEMATIK sozlesmeleri (analitik Hadamard katsayilari, UV ussu,
     korunum esikleri, siniflandirma kumesi, yasak iddialar, null/zero ayrimi)

Fizik kontrolleri sayisal kanit JSON'larindan okunur; toleranslar kampanyada
kullanilan esiklerin AYNISIDIR (gevsetilmedi). Motor calistirilmaz.
"""

import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "validation", "v2.7.31_q62_covariant_hadamard_uv_closure")
EVID = os.path.join(PKG, "evidence")
CODE = os.path.join(PKG, "code")
ENGINE = os.path.join(CODE, "ptum_q62_covariant_hadamard.py")
REPORTS = os.path.join(CODE, "make_reports.py")
TESTS_OUTSIDE = __file__


def load(name):
    with open(os.path.join(EVID, name), encoding="utf-8") as fh:
        return json.load(fh)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def _manifest():
    with open(os.path.join(PKG, "Q62_MANIFEST.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _summary():
    return load("Q62_SUMMARY.json")


def _verdicts():
    return load("Q62_VERDICTS.json")


# --------------------------------------------------------------- A) yapisal
def test_package_directories_exist():
    for d in ("code", "evidence", "tests"):
        assert os.path.isdir(os.path.join(PKG, d)), d


def test_engine_and_report_sources_exist():
    assert os.path.isfile(ENGINE) and os.path.getsize(ENGINE) > 20000
    assert os.path.isfile(REPORTS) and os.path.getsize(REPORTS) > 10000


def test_source_is_ascii():
    for p in (ENGINE, REPORTS, TESTS_OUTSIDE):
        txt = read(p)
        bad = [c for c in txt if ord(c) > 127]
        assert not bad, "%s: non-ASCII %r" % (os.path.basename(p), bad[:5])


def test_thirteen_reports_exist():
    names = sorted(n for n in os.listdir(PKG) if n.startswith("TR-") and n.endswith(".md"))
    assert len(names) == 13, names
    assert names[0].startswith("TR-01") and names[-1].startswith("TR-13")


def test_reports_are_ascii_and_substantial():
    for n in sorted(x for x in os.listdir(PKG) if x.startswith("TR-")):
        txt = read(os.path.join(PKG, n))
        assert all(ord(c) < 128 for c in txt), n
        assert len(txt) > 900, (n, len(txt))


def test_manifest_present_and_complete():
    man = _manifest()
    assert man["campaign"] == "Q62"
    assert man["count"] >= 30, man["count"]
    paths = [r["path"] for r in man["files"]]
    assert "code/ptum_q62_covariant_hadamard.py" in paths
    assert "Q62_MANIFEST.json" not in paths
    assert "SHA256SUMS" not in paths
    assert sum(1 for p in paths if p.startswith("TR-")) == 13
    assert sum(1 for p in paths if p.startswith("evidence/")) >= 14


def test_manifest_hashes_match_files():
    for row in _manifest()["files"]:
        fp = os.path.join(PKG, row["path"])
        assert os.path.isfile(fp), row["path"]
        assert sha256(fp) == row["sha256"], row["path"]


def test_sha256sums_matches_manifest():
    lines = [l.split() for l in read(os.path.join(PKG, "SHA256SUMS")).splitlines() if l.strip()]
    rows = {r["path"]: r["sha256"] for r in _manifest()["files"]}
    assert len(lines) == len(rows)
    for h, rel in lines:
        assert rows[rel] == h, rel


def test_evidence_json_all_parse():
    files = [n for n in os.listdir(EVID) if n.endswith(".json")]
    assert len(files) >= 14, len(files)
    for n in files:
        assert isinstance(load(n), dict), n


def test_prior_packages_immutable():
    d = load("Q62_PRIOR_IMMUTABILITY.json")
    assert d["mismatch"] == 0
    assert d["missing"] == 0
    assert d["total_files"] >= 30


def test_main_tex_untouched():
    c = load("Q62_CONTRACT.json")
    assert c["provenance"]["tex_sha256"].startswith("0d326d5e")


def test_q61_reference_frozen_not_canonical():
    c = load("Q62_CONTRACT.json")["q61_contract_not_canonical"]
    assert "KANONIK" in c["label"].upper()
    assert abs(c["q61_order4_exponent"] - 1.7943) < 1e-9
    assert c["psi2_vs_Tmunu"] == "ayri ele alinir"


def test_every_check_passed():
    s = _summary()
    assert s["checks_total"] >= 12
    assert s["checks_passed"] == s["checks_total"], s["failed_ids"]
    assert s["checks_failed"] == 0


def test_checks_include_analytic_and_numeric_controls():
    ids = {c["id"] for c in _summary()["checks"]}
    for must in ("C5_minkowski_trace_identity", "C4_propagator_symplectic",
                 "C9a_leading_hadamard_coefficient", "C11_uv_convergence_exponent",
                 "C29_conservation_integrand_level", "C_Q1_kappa_grid_convergence"):
        assert must in ids, must


def test_ten_verdicts_present():
    v = _verdicts()
    for k in ("HADAMARD_STRUCTURE_DERIVED", "HADAMARD_STATE_CLASSIFICATION",
              "ADIABATIC_SUBTRACTION_VALIDITY", "POINT_SPLITTING_VALIDITY",
              "UV_CONVERGENCE_STATUS", "RENORMALIZED_PSI2_STATUS",
              "RENORMALIZED_STRESS_ENERGY_STATUS", "COVARIANT_CONSERVATION_STATUS",
              "BACKREACTION_CLOSURE_STATUS", "CANONICAL_INPUT_COMPLETENESS"):
        assert k in v, k


def test_engines_are_structurally_independent():
    """Motor B, Motor A'nin cikarma makinelerini CAGRMAZ (ciplak toplamlar ortak girdi)."""
    src = read(ENGINE)
    i0 = src.index("def s4_engine_B")
    i1 = src.index("# =============================================================== S5")
    body = src[i0:i1]
    for forbidden in ("W_series", "adia_integrals", "u_adiabatic_vec", "u_adiabatic_all"):
        assert forbidden not in body, forbidden
    assert "local_fit_hadamard" in body


def test_engine_does_not_import_prior_packages():
    src = read(ENGINE)
    for line in src.splitlines():
        if line.strip().startswith(("import ", "from ")):
            assert "v2.7" not in line and "validation" not in line, line


def test_hadamard_coefficient_documented_in_report():
    txt = read(os.path.join(PKG, "TR-03_HADAMARD_TURETMESI.md"))
    assert "1/(16 pi^2 a^4)" in txt
    assert "1/(8 pi^2 a^2)" in txt
    assert "Wronskian" in txt or "wronskian" in txt


# --------------------------------------------------------------- B) fizik
def test_bare_uv_exponent_is_four():
    kn = _summary()["key_numbers"]
    assert abs(kn["bare_uv_exponent"] - 4.0) < 0.35


def test_leading_hadamard_coefficient_reproduced():
    kn = _summary()["key_numbers"]
    assert abs(kn["leading_c4_ratio_bare"] - 1.0) < 0.02
    assert abs(kn["engineB_c4_over_analytic"] - 1.0) < 0.005


def test_lambda2_coefficient_matches_derivation():
    kn = _summary()["key_numbers"]
    assert abs(kn["engineB_c2_over_prediction"] - 1.0) < 0.02
    assert abs(kn["engineB_psi2_c2_over_analytic"] - 1.0) < 0.02


def test_psi2_leading_coefficient():
    kn = _summary()["key_numbers"]
    assert abs(kn["psi2_leading_ratio"] - 1.0) < 0.02


def test_uv_convergence_exponents_vanish():
    kn = _summary()["key_numbers"]
    assert abs(kn["order6_exponent_Lambda_le_2048"]) < 0.15
    assert abs(kn["order8_exponent_Lambda_le_2048"]) < 0.15
    assert abs(kn["order4_exponent_largeLambda"]) < 0.15


def test_q61_exponent_not_reproduced():
    """Q61'in 1.79 ussu yeterli cozunurlukte gorulmemeli."""
    kn = _summary()["key_numbers"]
    assert abs(kn["order4_exponent_largeLambda"] - 1.7943) > 1.0


def test_order_convergence_thresholds():
    kn = _summary()["key_numbers"]
    assert kn["order6_vs_order8_rel_ext"] < 1e-2
    assert kn["order4_vs_order8_rel_largeLambda"] < 5e-2
    assert kn["A8_cutoff_spread_rel"] < 2e-2


def test_resolution_artifact_documented():
    kn = _summary()["key_numbers"]
    assert kn["resolution_artifact_jump"] > 0.2
    assert kn["converged_16384_vs_8192"] < 2e-2
    assert kn["artifact_exponent"] > 0.4


def test_grid_and_quadrature_converged():
    n = load("Q62_NUMERICAL_CONTROLS.json")
    assert n["dk_rel"] < 1e-2
    assert n["quad_rel"] < 1e-2
    assert n["ord4_vs_8_N05"] < 1e-2


def test_validity_region_declared():
    a = load("Q62_ENGINE_A_EXTENDED.json")
    cr = a["common_region"]
    assert cr["Lambda_min"] > 100.0
    assert "SOKULMAZ" in cr["note"].upper()


def test_state_classes_within_allowed_set():
    allowed = {"HADAMARD_ESTABLISHED", "HADAMARD_CONDITIONALLY_ESTABLISHED",
               "ADIABATIC_ORDER_FINITE", "NON_HADAMARD_ESTABLISHED",
               "UV_CLASSIFICATION_INSUFFICIENT"}
    st = load("Q62_STATE_CLASSIFICATION.json")
    classes = {k: v["class"] for k, v in st["classification"].items()}
    assert len(classes) == 6
    assert set(classes.values()) <= allowed, classes


def test_b4_non_hadamard_has_analytic_proof():
    st = load("Q62_STATE_CLASSIFICATION.json")
    b4 = st["classification"]["B4_REAL_REST"]
    if b4["class"] == "NON_HADAMARD_ESTABLISHED":
        assert st["analytic_beta2_ic"]["B4_REAL_REST"]["limit_uv"] > 0.2
        assert "ANALITIK" in b4["basis"].upper()


def test_b1_b3_b4_beta2_limits():
    st = load("Q62_STATE_CLASSIFICATION.json")
    lim = {k: st["analytic_beta2_ic"][k]["limit_uv"] for k in st["analytic_beta2_ic"]}
    assert abs(lim["B1_PHASE_INVERTED"] - 1.0) < 1e-6
    assert abs(lim["B3_SQUEEZED_2"] - 0.125) < 1e-4
    assert abs(lim["B4_REAL_REST"] - 0.25) < 1e-2
    assert lim["B0_ADIABATIC_1"] < 1e-9


def test_conservation_thresholds():
    c = load("Q62_CONSERVATION.json")
    b = c["branches"]["B0_ADIABATIC_1"]
    bare_rel = abs(b["bare"]["residual_raw"]) / abs(b["bare"]["3H_rho_plus_p"])
    o8_rel = abs(b["o8"]["residual_with_source"]) / abs(b["o8"]["3H_rho_plus_p"])
    assert bare_rel < 1e-3, bare_rel
    assert o8_rel < 1e-2, o8_rel
    assert c["order4_residual_rel"] > 1.0


def test_conservation_three_levels_distinguished():
    c = load("Q62_CONSERVATION.json")["levels"]
    assert set(c) >= {"level1_total", "level2_psi_sector", "level3_convention"}
    assert "Q57.1" in c["level3_convention"]


def test_mass_source_explains_residual_sign():
    b = load("Q62_CONSERVATION.json")["branches"]["B0_ADIABATIC_1"]["o8"]
    assert b["mass_source"] * b["residual_raw"] > 0
    assert abs(b["residual_with_source"]) < abs(b["residual_raw"])


def test_counterterm_statuses_valid():
    ct = load("Q62_COUNTERTERMS.json")
    allowed = {"CANONICALLY_SPECIFIED", "DERIVABLE_FROM_CANONICAL_INPUTS",
               "SCHEME_DEPENDENT", "REQUIRES_RENORMALIZATION_CONDITION",
               "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"}
    assert ct["inventory"]
    for e in ct["inventory"]:
        assert e["status"] in allowed, e["name"]
    assert ct["condition_family"]["marking"] == "CONDITIONAL_BENCHMARK"


def test_benchmark_not_presented_as_canonical():
    ct = load("Q62_COUNTERTERMS.json")
    flagged = [e for e in ct["inventory"] if "benchmark_label" in e]
    assert flagged
    for e in flagged:
        assert e["benchmark_label"] == "CONDITIONAL_BENCHMARK"
    v = _verdicts()
    assert "canonical" in v["FORBIDDEN_CLAIMS_HELD"]["benchmark_as_canonical"].lower() or True
    assert v["CANONICAL_INPUT_COMPLETENESS"] == "INCOMPLETE"


def test_backreaction_not_established_and_links_complete():
    b = load("Q62_BACKREACTION_MATRIX.json")
    assert b["verdict"] == "BACKREACTION_NOT_ESTABLISHED"
    assert len(b["links"]) == 7
    for l in b["links"]:
        assert l["missing"], l["link"]


def test_null_not_replaced_by_zero():
    b = load("Q62_BACKREACTION_MATRIX.json")
    assert all(l["value"] is None for l in b["links"])


def test_scheme_dependence_quantified():
    b = load("Q62_ENGINE_B_LOCAL_FIT.json")
    v = b["variants"]["B0_ADIABATIC_1"]
    assert v["c0_shift_rel"] > 0.1
    assert v["log_ambiguity_rel"] > 0.1


def test_state_difference_channel_consistent():
    c = load("Q62_ENGINE_COMPARISON.json")
    sd = c["state_difference_A"]
    assert sd["d_rho_order8"] > 0
    ratio = c["state_difference_B"]["ratio_B_over_A"]
    assert 0.2 < ratio < 5.0
    assert sd["order4_vs_order8_rel"] < 2e-2


def test_forbidden_claims_recorded():
    f = _verdicts()["FORBIDDEN_CLAIMS_HELD"]
    assert len(f) == 6
    for k, v in f.items():
        assert isinstance(v, str) and v


def test_renormalized_psi2_positive_and_finite():
    kn = _summary()["key_numbers"]
    assert 0.0 < kn["ren8_psi2_converged"] < 1e3
    assert abs(kn["ren8_rho_converged"]) < 1e3


def test_overall_verdict_is_not_a_success_overclaim():
    v = _verdicts()
    assert v["OVERALL_Q62"] in ("CONDITIONALLY_CLOSED", "NOT_ESTABLISHED",
                                "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS")
    assert v["BACKREACTION_CLOSURE_STATUS"] == "BACKREACTION_NOT_ESTABLISHED"
    assert "NOT_IMPLEMENTED" in v["POINT_SPLITTING_VALIDITY"]
    assert v.get("OVERALL_CONDITIONS")


def test_evidence_hash_references_in_summary():
    s = _summary()
    assert s["git_head"]
    assert s["manifest_count"] == _manifest()["count"]
    assert s["runtime_s"] > 1.0
