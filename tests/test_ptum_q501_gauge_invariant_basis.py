#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q50.1 gauge-invariance baz duzeltmesi icin salt-okunur dogrulama testleri.

Bu dosya HICBIR dosyayi yazmaz, modulu CALISTIRMAZ ve onceki paketlere dokunmaz.

KAPSAM UYARISI: bu testler operator UZAYININ ve sembolik cebirin tutarliligini denetler; katsayilarin
degerini, renormalizasyonu veya operatorlerin dogada gerceklestigini KANITLAMAZ.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.17_q501_gauge_invariant_basis_correction"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q501_basis_correction.py"
MANIFEST = PKG / "Q50_1_SHA256_MANIFEST.txt"
Q50_PKG = ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis"
Q50_MANIFEST = Q50_PKG / "Q50_SHA256_MANIFEST.txt"

SCHEMA = "ptum.q50.1/v1.0"
VERDICT_OPTIONS = {"Q50_BASIS_CONFIRMED", "Q50_BASIS_CORRECTED", "Q50_BASIS_PARTIAL",
                   "BASIS_DEPENDENCE_UNRESOLVED"}

JSON_FILES = [
    "Q50_1_PROVENANCE.json", "Q50_1_SOURCE_MAP.json", "Q50_1_OPERATOR_SPACE.json",
    "Q50_1_REDUCTION.json", "Q50_1_CP_Z2.json", "Q50_1_Q50_COMPARISON.json",
    "Q50_1_NUMERIC_IDENTITIES.json", "Q50_1_VERDICT.json", "Q50_1_INVARIANTS.json",
    "Q50_1_CLAIM_LEDGER.json", "Q50_1_COMPLETION.json", "Q50_1_MAIN.json",
]

MD_FILES = [
    "RAPOR.md", "GAUGE_INVARIANCE_DUZELTMESI.md", "DUZELTILMIS_DIM5_BAZ.md",
    "CP_VE_Z2_UZLASTIRMASI.md", "Q50_BAGIMSIZ_YENIDEN_HESAP.md", "Q49_BAZ_UZLASTIRMASI.md",
    "PROVENANS_VE_DEGISMEZLER_Q501.md",
]

NINE_HEADINGS = [
    "## 1. Araştırma sorusu", "## 2. Kullanılan kaynaklar", "## 3. Matematiksel yöntem",
    "## 4. Sonuçlar", "## 5. Sayısal/cebirsel doğrulama", "## 6. Fiziksel yorum",
    "## 7. Sınırlamalar", "## 8. Karar", "## 9. Sonraki araştırma sorusu",
]

FINAL_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Bilimsel karar",
    "## Mühendislik/nümerik olgunluk (%)", "## Fiziksel tamamlanma (%)",
    "## Q51 için önerilen araştırma sorusu",
]

BASIS = {"A1", "G1", "G2", "W1", "W2", "B1", "B2", "M1", "M2"}
REJECTED = {"X1", "X2"}


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- 1. sema / dosya
def test_package_files_exist():
    for name in JSON_FILES + MD_FILES:
        assert (PKG / name).is_file(), name


def test_json_schema_and_parse():
    for name in JSON_FILES:
        assert load(name)["schema"] == SCHEMA, name


def test_main_sections_summary():
    sec = load("Q50_1_MAIN.json")["sections"]
    assert sec["off_shell"] == 13
    assert sec["ibp_reduced"] == 12
    assert sec["eom_reduced"] == 9
    assert sec["independent_basis"] == 9
    assert sec["rejected"] == 2
    assert sec["dim5_candidates"] == 13
    assert sec["dim7"] == 2
    assert sec["anchors"] == 16
    assert sec["checks_passed"] is True


# ---------------------------------------------------------------- 2. karar
def test_verdict_label_in_options():
    v = load("Q50_1_VERDICT.json")
    assert v["verdict"] in VERDICT_OPTIONS
    assert v["verdict"] == "Q50_BASIS_CORRECTED"
    assert set(v["verdict_options"]) == VERDICT_OPTIONS


def test_verdict_basis_correction_numbers():
    corr = load("Q50_1_VERDICT.json")["correction_summary"]
    assert corr["basis_before"] == 11
    assert corr["basis_after"] == 9
    assert len(corr["removed"]) == 2
    assert all("B" in item and "W" in item for item in corr["removed"])
    assert len(corr["dim7_counterparts"]) == 2
    for item in corr["dim7_counterparts"]:
        assert "7" in item


def test_verdict_forbids_numeric_assignment():
    v = load("Q50_1_VERDICT.json")
    assert v["no_numeric_assignment"]["coefficients"] is False
    assert v["no_numeric_assignment"]["c_psiW"] is False
    assert v["no_numeric_assignment"]["c_psiB"] is False
    assert v["decisions"]["coefficients"]["decision"] == "NOT_COMPUTED"
    assert v["decisions"]["coefficients"]["value"] is None


def test_prior_verdicts_not_updated():
    v = load("Q50_1_VERDICT.json")
    assert v["q47_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert v["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert v["q49_verdict"] == "SYMBOLIC_STRUCTURE_ONLY"
    assert v["q50_verdict"] == "COMPLETE_BOSONIC_DIM5_BASIS"
    for key in ("q47_verdict_updated", "q48_verdict_updated", "q49_verdict_updated",
                "q50_verdict_updated"):
        assert v[key] is False, key
    assert v["q50_verdict_superseded_by"] == "Q50_BASIS_CORRECTED"


# ---------------------------------------------------------------- 3. provenans
def test_provenance_fully_verified():
    p = load("Q50_1_PROVENANCE.json")
    assert p["verdict"] == "TAM DOGRULANDI"
    assert p["failing_checks"] == []
    assert p["separation_note"]
    assert p["read_only_policy"]


def test_provenance_commits_pinned():
    c = load("Q50_1_PROVENANCE.json")["checks"]
    assert c["q50_head_present"]["expected"] == "1a4179c"
    assert c["q50_base_commit_present"]["expected"] == "329acaf"
    assert c["q50_parent"]["expected"] == "00d3a4f"
    for key in ("q50_head_present", "q50_base_commit_present"):
        assert c[key]["observed"] == c[key]["expected"]


def test_provenance_change_scope_and_manifests():
    c = load("Q50_1_PROVENANCE.json")["checks"]
    assert c["q50_change_scope"]["expected"] == {"added": 24, "modified": 0, "deleted": 0}
    assert c["q50_change_scope"]["match"] is True
    for key, n in (("q50_manifest", 23), ("q49_manifest", 26), ("q48_manifest", 24),
                   ("q47_manifest", 19), ("o47_manifest", 26), ("o46_manifest", 19),
                   ("o45_manifest", 34)):
        assert c[key]["observed"] == n, key
        assert c[key]["mismatches"] == 0, key


def test_provenance_canonical_hashes_match_files():
    c = load("Q50_1_PROVENANCE.json")["checks"]
    pairs = [("sim_hash", ROOT / "ptum_task1_simulation.py"),
             ("tex_hash", TEX),
             ("prereg_hash", None)]
    for key, path in pairs:
        assert c[key]["match"] is True, key
        assert c[key]["observed"] == c[key]["expected"], key
        if path is not None and path.is_file():
            assert sha256(path) == c[key]["expected"], key


# ---------------------------------------------------------------- 4. capa haritasi / yokluk
def test_source_map_anchors():
    sm = load("Q50_1_SOURCE_MAP.json")
    assert sm["n_entries"] == 16
    assert sm["all_tokens_ok"] is True
    assert sm["missing_tokens"] == []
    assert len(sm["entries"]) == 16
    ids = [e["id"] for e in sm["entries"]]
    assert len(set(ids)) == len(ids)
    assert all(i.startswith("Q501-S") for i in ids)


def test_source_map_lines_exist_in_tex():
    sm = load("Q50_1_SOURCE_MAP.json")
    lines = TEX.read_text(encoding="utf-8", errors="replace").splitlines()
    for e in sm["entries"]:
        assert 1 <= e["line"] <= len(lines), e["id"]
        assert e["text"], e["id"]
        assert e["required_tokens"], e["id"]
        for tok in e["required_tokens"]:
            assert tok, e["id"]
        lo, hi = e["span"]
        assert 1 <= lo <= e["line"] <= hi <= len(lines), e["id"]
    assert sm["tex_sha256"] == sha256(TEX)


def test_absence_scan_all_zero():
    sm = load("Q50_1_SOURCE_MAP.json")
    assert sm["absence_all_zero"] is True
    scan = sm["absence_scan"]
    assert len(scan) == 15
    for item in scan:
        assert item["count"] == 0, item["pattern"]


def test_tex_has_no_cp_definition_for_psi():
    text = TEX.read_text(encoding="utf-8", errors="replace")
    lowered = text.lower()
    assert "cp(psi)" not in lowered
    assert "cp(\\psi)" not in lowered
    assert "cp(ψ)" not in lowered


# ---------------------------------------------------------------- 5. temsiller
def test_field_spec_representations():
    fs = load("Q50_1_OPERATOR_SPACE.json")["field_spec"]
    assert fs["B"]["su3"] == "1" and fs["B"]["su2"] == "1" and fs["B"]["y"] == 0.0
    assert fs["B"]["allowed_indices"] == []
    assert "I" not in fs["B"]["allowed_indices"]
    assert fs["W"]["su2"] == "3" and "I" in fs["W"]["allowed_indices"]
    assert fs["G"]["su3"] == "8" and "A" in fs["G"]["allowed_indices"]
    assert fs["H"]["su2"] == "2" and fs["H"]["y"] == 0.5
    assert set(fs["H"]["allowed_indices"]) == {"alpha", "beta"}
    assert fs["psi"]["su2"] == "1" and fs["psi"]["y"] == 0.0
    assert fs["psi"]["dim"] == 1


def test_higgs_triplet_carries_i_index():
    fs = load("Q50_1_OPERATOR_SPACE.json")["field_spec"]
    assert fs["HtauH"]["su2"] == "3"
    assert "I" in fs["HtauH"]["allowed_indices"]
    assert fs["HtauH"]["y"] == 0.0
    assert fs["HtauH"]["dim"] == 2


# ---------------------------------------------------------------- 6. aday uzayi
def test_candidate_count_and_dimension():
    sp = load("Q50_1_OPERATOR_SPACE.json")
    assert sp["n_dim5_candidates"] == 13
    for rec in sp["dim5_candidates"]:
        assert rec["dimension"] == 5, rec["id"]


def test_all_candidates_gauge_invariant():
    for rec in load("Q50_1_OPERATOR_SPACE.json")["dim5_candidates"]:
        assert rec["gauge_invariant"] is True, rec["id"]
        assert rec["type_errors"] == [], rec["id"]
        assert rec["free_indices"] == [], rec["id"]


def test_all_candidates_su2_singlet_and_u1_neutral():
    for rec in load("Q50_1_OPERATOR_SPACE.json")["dim5_candidates"]:
        assert rec["su2_singlet"] is True, rec["id"]
        assert rec["hypercharge"] == 0.0, rec["id"]
        assert rec["u1_neutral"] is True, rec["id"]


def test_lorentz_scalar_no_free_lorentz_index():
    for rec in load("Q50_1_OPERATOR_SPACE.json")["dim5_candidates"]:
        occ = rec["index_occurrences"]
        for sym, hits in occ.items():
            if sym in ("mu", "nu", "rho", "sigma"):
                assert len(hits) == 2, (rec["id"], sym)
                signs = sorted(h[0] for h in hits)
                assert signs == ["+", "-"], (rec["id"], sym)


def test_rejected_operators_are_type_invalid():
    sp = load("Q50_1_OPERATOR_SPACE.json")
    assert sp["n_rejected"] == 2
    ids = set()
    for rec in sp["rejected"]:
        ids.add(rec["id"])
        assert rec["gauge_invariant"] is False
        assert rec["su2_singlet"] is False
        assert rec["dimension"] == 5
        assert len(rec["index_occurrences"]["I"]) == 2
        assert rec["type_errors"]
        joined = " ".join(rec["type_errors"])
        assert "B" in joined and "I" in joined
    assert ids == REJECTED


def test_dim7_registry():
    sp = load("Q50_1_OPERATOR_SPACE.json")
    assert sp["n_dim7"] == 2
    for rec in sp["dim7_registry"]:
        assert rec["dimension"] == 7
        assert rec["gauge_invariant"] is True
        assert rec["free_indices"] == []
        assert "HtauH" in rec["blocks"] or "HtauH" in str(rec.get("index_occurrences", ""))


def test_class_partition_covers_all_ids():
    sp = load("Q50_1_OPERATOR_SPACE.json")
    ids = {r["id"] for r in sp["dim5_candidates"]} | {r["id"] for r in sp["rejected"]}
    assert len(ids) == 15
    counted = sum(sp["class_counts"].values())
    assert counted in (13, 15)


# ---------------------------------------------------------------- 7. indirgeme
def test_reduction_counts_chain():
    red = load("Q50_1_REDUCTION.json")
    assert red["counts"]["off_shell"] == 13
    assert red["counts"]["ibp_reduced"] == 12
    assert red["counts"]["eom_reduced"] == 9
    assert red["counts"]["physically_independent"] == 9


def test_reduction_lists_contents():
    lists = load("Q50_1_REDUCTION.json")["lists"]
    assert set(lists["physically_independent"]) == BASIS
    assert set(lists["off_shell_candidates"]) == BASIS | {"C1", "C2", "C3", "C4"}
    assert set(lists["ibp_reduced"]) == BASIS | {"C1", "C2", "C3"}
    assert not (set(lists["physically_independent"]) & REJECTED)
    assert "C4" not in lists["ibp_reduced"]


def test_reduction_steps_typed():
    red = load("Q50_1_REDUCTION.json")
    kinds = [s["kind"] for s in red["steps"]]
    assert kinds.count("integration_by_parts") == 2
    assert kinds.count("current_decomposition") == 1
    assert kinds.count("equation_of_motion_H") == 3
    assert len(red["steps"]) == red["n_steps"]
    for s in red["steps"]:
        assert s["id"] and s["identity"] and s["verified_by"]


def test_reduction_lower_dimension_mixing_documented():
    ldm = load("Q50_1_REDUCTION.json")["lower_dimension_mixing"]
    assert ldm["operators"]
    assert "boyut-3" in ldm["statement"]


def test_reduction_deviation_from_q50():
    dev = load("Q50_1_REDUCTION.json")["deviation_from_q50"]
    assert dev["q50_counts"] == {"off_shell": 15, "ibp_reduced": 14, "eom_reduced": 11}
    assert dev["q501_counts"] == {"off_shell": 13, "ibp_reduced": 12, "eom_reduced": 9}


# ---------------------------------------------------------------- 8. CP / Z2
def test_cp_two_conditional_branches():
    z = load("Q50_1_CP_Z2.json")
    a = z["branches"]["A_psi_cp_even"]
    b = z["branches"]["B_psi_cp_odd"]
    assert a["cp_psi"] == 1 and b["cp_psi"] == -1
    assert (a["n_even"], a["n_odd"]) == (6, 3)
    assert (b["n_even"], b["n_odd"]) == (3, 6)
    assert set(a["cp_odd"]) == {"G2", "W2", "B2"}
    assert set(b["cp_odd"]) == BASIS - {"G2", "W2", "B2"}
    assert set(a["cp_even"]) | set(a["cp_odd"]) == BASIS


def test_cp_of_psi_undefined_in_text():
    z = load("Q50_1_CP_Z2.json")
    c = z["cp_of_psi_in_canonical_text"]
    assert c["defined"] is False
    assert "2171" in c["evidence"] and "2740" in c["evidence"]
    assert "ILAN EDILMEZ" in c["consequence"]


def test_z2_three_branches():
    z = load("Q50_1_CP_Z2.json")
    z1 = z["z2_branches"]["Z1_exact"]
    z2 = z["z2_branches"]["Z2_spontaneous"]
    z3 = z["z2_branches"]["Z3_explicit"]
    assert z1["n_allowed"] == 0 and z1["status"] == "FORBIDDEN_BY_SYMMETRY"
    assert z2["n_allowed"] == 9 and z2["status"] == "ALLOWED_IN_BROKEN_VACUUM"
    assert z3["n_allowed"] == 9 and z3["status"] == "ALLOWED"
    assert "1085" in z3["statement"]
    assert "1140" in z2["statement"]


def test_all_operators_psi_odd_and_hermitian():
    z = load("Q50_1_CP_Z2.json")
    assert z["n_operators"] == 13
    in_basis = {r["id"] for r in z["operators"] if r["in_physical_basis"]}
    assert in_basis == BASIS
    for rec in z["operators"]:
        assert rec["z2_parity"] == "odd", rec["id"]
        assert rec["hermitian"] is True, rec["id"]
        assert rec["gauge_invariant"] is True, rec["id"]
        assert rec["dimension"] == 5, rec["id"]
        assert rec["n_psi"] % 2 == 1, rec["id"]


def test_three_concepts_separated():
    t = load("Q50_1_CP_Z2.json")["three_concepts_separated"]
    assert "gauge" in t["gauge_allowedness"]
    assert "Z1" in t["ptum_extra_symmetry_allowedness"]
    assert "0/9" in t["explicit_presence_in_canonical_lagrangian"]


def test_no_coefficient_invented_flag():
    z = load("Q50_1_CP_Z2.json")
    note = z["no_coefficient_invented"]
    assert isinstance(note, str) and "ATANMADI" in note


# ---------------------------------------------------------------- 9. Q50 karsilastirmasi
def test_comparison_disagreements_include_rank2():
    c = load("Q50_1_Q50_COMPARISON.json")
    items = [d["item"] for d in c["disagreements"]]
    assert any("D5-B7" in i for i in items)
    assert any("D5-B8" in i for i in items)
    assert any("baz" in i for i in items)
    assert any("N11" in i for i in items)
    assert len(c["disagreements"]) >= 5
    assert c["agreements"]


def test_rank2_claim_audit():
    a = load("Q50_1_Q50_COMPARISON.json")["rank2_claim_audit"]
    assert a["n_independent_mixed_dim5"] == 0
    assert a["n_independent_mixed_dim7"] == 2
    assert "BOSTUR" in a["q501_finding"]
    assert "fiziksel operator esdegerligi SAYILMAZ" in a["but"]


def test_q50_check_11_marked_invalid():
    c = load("Q50_1_Q50_COMPARISON.json")["n50_check_11"]
    assert c["q501_judgement"] == "INVALID_REASONING"
    assert c["q50_ok"] is True


def test_moc_relabelling():
    m = load("Q50_1_Q50_COMPARISON.json")["moc_relabelling"]
    final = m["renumbered_final"]
    assert len(final) == 9
    for tag, ident in zip(final, ["A1", "G1", "G2", "W1", "B1", "W2", "B2", "M1", "M2"]):
        assert tag.startswith("MOC-")
        assert ident in tag
    retired = m["retired"]
    assert len(retired) == 2
    for rec in m.values():
        if isinstance(rec, dict) and rec.get("status", "").startswith("RETIRED"):
            assert rec["q501_id"] in REJECTED


def test_q49_block_structure():
    b = load("Q50_1_Q50_COMPARISON.json")["q49_block"]
    assert b["fermionic"] == 27
    assert b["bosonic_q501"] == 9
    assert b["bosonic_q50"] == 11
    assert "9x9" in b["structure"]
    assert "capraz blok yok" in b["structure"]


def test_comparison_recomputed_counts():
    r = load("Q50_1_Q50_COMPARISON.json")["recomputed"]
    assert r["off_shell"] == 13 and r["ibp_reduced"] == 12 and r["eom_reduced"] == 9
    assert r["independent_basis"] == 9
    assert (r["cp_even_branch_A"], r["cp_odd_branch_A"]) == (6, 3)
    assert (r["cp_even_branch_B"], r["cp_odd_branch_B"]) == (3, 6)


# ---------------------------------------------------------------- 10. numerik kimlikler
def test_numeric_identities_all_pass():
    n = load("Q50_1_NUMERIC_IDENTITIES.json")
    assert n["all_passed"] is True
    assert n["failing"] == []
    assert n["n_checks"] == 14
    ids = [c["id"] for c in n["checks"]]
    assert ids == [f"N{i}" for i in range(14)]
    for c in n["checks"]:
        assert c["ok"] is True, c["id"]


def test_numeric_explicit_limit():
    n = load("Q50_1_NUMERIC_IDENTITIES.json")
    assert n["explicit_limit"]
    assert "KANITLAMAZ" in n["explicit_limit"].upper()


def test_numeric_n1_n2_rejected_ids():
    n = {c["id"]: c for c in load("Q50_1_NUMERIC_IDENTITIES.json")["checks"]}
    assert set(n["N2"]["rejected_failing"]) == REJECTED
    assert n["N1"]["dim5_failing"] == []
    assert n["N0"]["max_abs_diff"] == 0.0
    assert (n["N12"]["off_shell"], n["N12"]["ibp"], n["N12"]["eom"]) == (13, 12, 9)


# ---------------------------------------------------------------- 11. degismezler
def test_invariants_frozen():
    inv = load("Q50_1_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                 "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["p01_v1_1_opened"] is False
    assert inv["s1_status"] == "SUSPENDED_PENDING_PREREQUISITE"
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["q50_package_read_only"] is True


def test_invariants_no_numeric_assignment():
    inv = load("Q50_1_INVARIANTS.json")
    assert inv["numeric_assignments"] == 0
    assert inv["no_invented_coefficient"] is True
    assert inv["no_cp_assignment_for_psi"] is True
    assert inv["no_new_parameter_added"] is True
    assert inv["no_new_operator_added_to_lagrangian"] is True
    assert inv["no_simulation"] is True
    assert inv["no_parameter_scan"] is True


def test_invariants_prior_claim_counts_not_modified():
    inv = load("Q50_1_INVARIANTS.json")
    assert inv["prior_claim_counts_modified"] is False
    assert inv["q47_verdict_changed"] is False
    assert inv["q48_verdict_updated"] is False
    assert inv["q49_verdict_updated"] is False
    assert inv["basis_size_in_scope"] == 9


# ---------------------------------------------------------------- 12. iddia defteri / olgunluk
def test_claim_ledger():
    led = load("Q50_1_CLAIM_LEDGER.json")
    assert led["n_claims"] == 26
    assert led["ids_unique"] is True
    ids = [c["id"] for c in led["claims"]]
    assert len(set(ids)) == 26
    assert all(i.startswith("Q501-L") for i in ids)
    assert sum(led["label_counts"].values()) == 26


def test_completion_maturity_and_physics_split():
    comp = load("Q50_1_COMPLETION.json")
    assert comp["engineering_maturity_pct"] == 96.0
    assert comp["physics_completion_pct"] == 0.0
    assert abs(comp["weight_sum"] - 1.0) < 1e-9
    scores = {c["component"]: c["score"] for c in comp["components"]}
    assert scores["GERCEK katsayi / bir-ilmek renormalizasyon"] == 0.0
    assert all(v == 1.0 for k, v in scores.items() if "katsayi" not in k)
    warning = comp["warning"].lower()
    assert "fizik tamamlanmasi 0.0" in warning
    assert "katsayi hesabinin yapilmadigini gizlemez" in warning


# ---------------------------------------------------------------- 13. manifest
def test_package_manifest_verifies():
    lines = [ln for ln in MANIFEST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    assert len(lines) == 21
    seen = 0
    for ln in lines:
        digest, rel = ln.split(None, 1)
        path = ROOT / rel.strip()
        assert path.is_file(), rel
        assert sha256(path) == digest, rel
        assert path != MANIFEST
        seen += 1
    assert seen == 21
    rels = {ln.split(None, 1)[1].strip() for ln in lines}
    assert "tests/test_ptum_q501_gauge_invariant_basis.py" in rels


def test_q50_package_untouched():
    lines = [ln for ln in Q50_MANIFEST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    assert len(lines) == 23
    for ln in lines:
        digest, rel = ln.split(None, 1)
        assert sha256(ROOT / rel.strip()) == digest, rel


def test_q501_module_ascii_only():
    src = MODULE.read_text(encoding="utf-8")
    src.encode("ascii")


def test_q501_module_does_not_reference_prior_modules():
    src = MODULE.read_text(encoding="utf-8")
    for bad in ("v2.7.16_q50_psi_dim5_bosonic_basis/code", "import p tum"):
        assert bad not in src
    assert "import importlib" not in src


# ---------------------------------------------------------------- 14. MD raporlari
@pytest.mark.parametrize("name", MD_FILES)
def test_md_headings(name: str):
    text = (PKG / name).read_text(encoding="utf-8")
    for head in NINE_HEADINGS + FINAL_HEADINGS:
        assert head in text, (name, head)


@pytest.mark.parametrize("name", MD_FILES)
def test_md_states_verdict_and_scope(name: str):
    text = (PKG / name).read_text(encoding="utf-8")
    assert "Q50_BASIS_CORRECTED" in text
    assert "%0.0" in text


def test_rapor_forbidden_claims_absent():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    lowered = text.lower()
    for bad in ("wilson katsayısı hesaplandı", "katsayılar hesaplandı", "renormalizasyon tamamlandı"):
        assert bad not in lowered
    assert "fiziksel tamamlanma" in lowered
