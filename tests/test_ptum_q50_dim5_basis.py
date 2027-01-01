#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q50 paketi icin salt-okunur koruma testleri.

Bu dosya HICBIR dosyayi yazmaz, modulu calistirmaz, onceki paketlere dokunmaz.

KAPSAM UYARISI: bu testler operator UZAYININ ve sembolik cebirin tutarliligini denetler; fiziksel
katsayilarin degerini veya operatorlerin dogada gerceklestigini KANITLAMAZ.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q50_dim5_basis.py"
MANIFEST = PKG / "Q50_SHA256_MANIFEST.txt"
TESTFILE = pathlib.Path(__file__).resolve()

SCHEMA = "ptum.q50/v1.0"
VERDICTS = {"COMPLETE_BOSONIC_DIM5_BASIS", "PARTIAL_BOSONIC_DIM5_BASIS",
            "BASIS_DEPENDENCE_UNRESOLVED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"}
STATUSES = {"EXPLICITLY_PRESENT", "IMPLICITLY_PRESENT", "ALLOWED_BUT_ABSENT",
            "FORBIDDEN_BY_SYMMETRY", "EOM_REDUNDANT", "TOTAL_DERIVATIVE",
            "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT"}

JSON_FILES = [
    "Q50_PROVENANCE.json", "Q50_SOURCE_MAP.json", "Q50_OPERATOR_SPACE.json",
    "Q50_REDUCTION.json", "Q50_SYMMETRY_CP.json", "Q50_CLOSURE_AUDIT.json",
    "Q50_Q49_LINK.json", "Q50_NUMERIC_IDENTITIES.json", "Q50_VERDICT.json",
    "Q50_INVARIANTS.json", "Q50_CLAIM_LEDGER.json", "Q50_COMPLETION.json", "Q50_MAIN.json",
]

MD_FILES = [
    "RAPOR.md", "TAM_BOSONIK_OPERATOR_BAZI.md", "HIGGS_VE_TUREV_OPERATORLERI.md",
    "GAUGE_OPERATORLERI_VE_CP.md", "EOM_TOPLAM_TUREV_INDIRGEMESI.md",
    "PTUM_LAGRANGIAN_KAPANIS_DENETIMI.md", "Q49_BAZ_UZLASTIRMASI.md",
    "PROVENANS_VE_DEGISMEZLER_Q50.md",
]

NINE_HEADINGS = [
    "## 1. Araştırma sorusu", "## 2. Kullanılan kaynaklar", "## 3. Matematiksel yöntem",
    "## 4. Operatör bazının sonucu", "## 5. Sayısal/cebirsel doğrulama",
    "## 6. Fiziksel yorum", "## 7. Sınırlamalar", "## 8. Karar",
    "## 9. Sonraki araştırma sorusu",
]

FINAL_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Bilimsel karar",
    "## Mühendislik/nümerik olgunluk (%)", "## Fiziksel tamamlanma (%)",
    "## Q51 için önerilen araştırma sorusu",
]

ABSENCE = [r"\psi G", r"\psi W", r"\psi B", r"\psi(H", r"\psi\,H", r"\psi^5",
           r"\widetilde G", r"\widetilde W", r"\widetilde B", r"\varepsilon^{\mu\nu\rho\sigma}",
           r"\lambda_{\psi H}", r"g_{\psi G}", r"\psi\Box", r"D_\mu\psi", r"J^\mu"]


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries() -> list[tuple[str, str]]:
    out = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, rel = line.split("  ", 1)
        out.append((digest.strip(), rel.strip()))
    return out


# --- bagimsiz yeniden uygulamalar (modulu taklit etmez) ------------------

def index_balance(latex: str) -> bool:
    """Lorentz indeksleri bir yukari bir asagi; adjoint indeksler cift olmali."""
    lorentz = {r"\mu", r"\nu", r"\rho", r"\sigma", r"\alpha", r"\beta", r"\lambda"}
    adjoint = set("AIijabc")
    up: list[str] = []
    down: list[str] = []
    i = 0
    while i < len(latex):
        ch = latex[i]
        if ch in "^_":
            j = i + 1
            if j < len(latex) and latex[j] == "{":
                depth, k = 1, j + 1
                while k < len(latex) and depth:
                    if latex[k] == "{":
                        depth += 1
                    elif latex[k] == "}":
                        depth -= 1
                    k += 1
                body = latex[j + 1:k - 1]
                i = k
            else:
                body = latex[j] if j < len(latex) else ""
                i = j + 1
            toks = re.findall(r"\\[A-Za-z]+|[A-Za-z]", body)
            (up if ch == "^" else down).extend(toks)
        else:
            i += 1
    for sym in set(up + down):
        nu_, nd_ = up.count(sym), down.count(sym)
        if sym in lorentz:
            if nu_ != nd_ or nu_ == 0:
                return False
        elif sym in adjoint:
            if (nu_ + nd_) % 2 != 0 or (nu_ + nd_) == 0:
                return False
    return True


Y_TABLE = {"psi": 0.0, "H": 0.5, "Phi": 0.0, "chi": 0.0, "Phi_res": 0.0}


def hypercharge_zero(latex: str) -> bool:
    """Operatorun toplam U(1)_Y yuku sifir mi (yapisal kontrol)?

    Kural: her H cifti bir dagger ile eslesmeli (H^dag H, (D H)^dag D H, ...), H-tilde
    kullanilmamalidir. psi, alan siddetleri ve turevler notr.
    """
    n_h = len(re.findall(r"(?<![A-Za-z\\])H(?![A-Za-z])", latex))
    n_dag = latex.count(r"\dagger")
    if n_h % 2 != 0:
        return False
    if n_dag != n_h // 2:
        return False
    if r"\widetilde H" in latex or r"\tilde H" in latex:
        return False
    return True


# ------------------------------------------------------------ 1. varlik

def test_package_files_exist():
    assert PKG.is_dir()
    for name in JSON_FILES:
        assert (PKG / name).is_file(), name
    for name in MD_FILES:
        assert (PKG / name).is_file(), name
    assert MODULE.is_file() and MANIFEST.is_file()


def test_all_json_valid_and_tagged():
    for name in JSON_FILES:
        payload = load(name)
        assert payload["schema"] == SCHEMA, name
        assert "generated_utc" in payload, name


def test_manifest_covers_package_and_test_file():
    on_disk = {str(p.relative_to(ROOT)) for p in PKG.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST.name}
    on_disk.add(str(TESTFILE.relative_to(ROOT)))
    listed = {rel for _d, rel in manifest_entries()}
    assert listed == on_disk
    assert [rel for d, rel in manifest_entries() if sha256(ROOT / rel) != d] == []
    assert str(TESTFILE.relative_to(ROOT)) in listed


# --------------------------------------------------------- 2. provenans

def test_provenance_verified():
    prov = load("Q50_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["failing_checks"] == []
    assert prov["q49_commit"] == "00d3a4f"
    assert prov["q49_parent"] == "cecf650"


def test_provenance_six_manifests():
    prov = load("Q50_PROVENANCE.json")
    expected = {"o45": 34, "o46": 19, "o47": 26, "q47": 19, "q48": 24, "q49": 26}
    for key, n in expected.items():
        entry = prov["checks"][f"{key}_manifest"]
        assert entry["observed"] == n, key
        assert entry["mismatches"] == 0, key
        assert entry["match"] is True, key


def test_provenance_hashes_and_scope():
    prov = load("Q50_PROVENANCE.json")
    for key in ("tex_hash", "sim_hash", "prereg_hash"):
        assert prov["checks"][key]["match"] is True, key
    sc = prov["checks"]["q49_change_scope"]
    assert (sc["added"], sc["modified"], sc["deleted"]) == (27, 0, 0)
    assert prov["checks"]["prior_packages_untouched"]["match"] is True
    assert prov["checks"]["prior_packages_untouched"]["unexpected_lines"] == []


def test_provenance_verdict_chain():
    prov = load("Q50_PROVENANCE.json")
    assert prov["checks"]["q49_verdict_recorded"]["observed"] == "SYMBOLIC_STRUCTURE_ONLY"
    assert prov["checks"]["q49_q48_verdict_untouched"]["match"] is True
    assert prov["checks"]["q48_verdict_recorded"]["observed"] == "RENORMALIZATION_INCOMPLETE"
    assert prov["checks"]["q48_q47_verdict_unchanged"]["match"] is True
    assert prov["checks"]["q49_invariants_frozen"]["match"] is True


# ----------------------------------------------------- 3. kaynak haritasi

def test_source_map_anchors():
    smap = load("Q50_SOURCE_MAP.json")
    assert smap["n_entries"] == 21
    assert smap["all_tokens_ok"] is True
    assert smap["missing_tokens"] == []
    lines = TEX.read_text(encoding="utf-8").splitlines()
    for entry in smap["entries"]:
        assert 1 <= entry["line"] <= len(lines)
        assert lines[entry["line"] - 1] in entry["text"]
        for tok in entry["required_tokens"]:
            assert tok in entry["text"], (entry["id"], tok)


def test_absence_scan_and_independent_recount():
    smap = load("Q50_SOURCE_MAP.json")
    assert smap["absence_all_zero"] is True
    assert len(smap["absence_scan"]) == 15
    lines = TEX.read_text(encoding="utf-8").splitlines()
    for pat in ABSENCE:                      # bagimsiz yeniden sayim
        assert sum(ln.count(pat) for ln in lines) == 0, pat


def test_key_canonical_statements_present():
    lines = TEX.read_text(encoding="utf-8").splitlines()
    K = load("Q50_SOURCE_MAP.json")["key_lines"]
    assert "gauge singlets" in "\n".join(lines[K["four_scalars"] - 1:K["four_scalars"] + 2])
    assert "minimal curvature coupling" in "\n".join(
        lines[K["minimal_curvature"] - 1:K["minimal_curvature"] + 2])
    assert r"\xi_\psi R_E\psi^2" in "\n".join(lines[K["curvature_operators"] - 1:
                                                   K["curvature_operators"] + 6])
    z2 = "\n".join(lines[K["z2_statement"] - 1:K["z2_statement"] + 6])
    assert r"\psi\to-\psi" in z2 and "explicitly broken" in z2


# ------------------------------------------------------ 4. operator uzayi

def test_operator_space_counts():
    sp = load("Q50_OPERATOR_SPACE.json")
    assert sp["n_matter_raw"] == 15
    assert sp["class_counts"] == {"A_higgs_potential": 1, "B_gauge": 8,
                                  "C_higgs_derivative": 4, "M_multi_psi": 2}
    assert sp["n_curvature"] == 5
    assert sp["n_other_scalars"] == 6
    assert len(sp["lower_dimensional"]) == 5
    assert sp["no_coefficient_claimed"] is True


def test_operator_dimensions_recomputed():
    sp = load("Q50_OPERATOR_SPACE.json")
    dims = sp["field_dimensions"]
    assert dims == {"psi": 1, "H": 1, "F": 2, "d": 1}
    for op in sp["matter_operators"] + sp["curvature_operators"] + sp["other_scalar_operators"]:
        recomputed = sum(dims[k] * v for k, v in op["composition"].items())
        assert recomputed == op["dimension"], op["id"]
        assert op["dimension"] == 5, op["id"]


def test_gauge_quantum_numbers():
    sp = load("Q50_OPERATOR_SPACE.json")
    for op in sp["matter_operators"] + sp["curvature_operators"] + sp["other_scalar_operators"]:
        assert hypercharge_zero(op["latex"]), op["id"]
        assert op["gauge"]["u1"] == 0.0, op["id"]
        assert op["gauge"]["su3"] and op["gauge"]["su2"], op["id"]
    # psi notr singlet
    assert Y_TABLE["psi"] == 0.0


def test_lorentz_index_balance_independent():
    sp = load("Q50_OPERATOR_SPACE.json")
    for op in sp["matter_operators"] + sp["curvature_operators"] + sp["other_scalar_operators"]:
        assert index_balance(op["latex"]), op["id"]


def test_no_coefficients_attached():
    sp = load("Q50_OPERATOR_SPACE.json")
    for op in sp["matter_operators"]:
        assert op["coefficient_defined"] is False
        assert op["coefficient_value"] is None
        assert op["source_status"] == "ALLOWED_BUT_ABSENT"
        assert op["explicitly_written_in_text"] is False


def test_lower_dimensional_sector():
    sp = load("Q50_OPERATOR_SPACE.json")
    by_id = {o["id"]: o for o in sp["lower_dimensional"]}
    assert by_id["LD2"]["latex"] == r"\psi\,H^\dagger H"
    assert by_id["LD2"]["dimension"] == 3
    assert by_id["LD4"]["status"] == "EXPLICITLY_PRESENT"
    assert by_id["LD5"]["status"] == "EXPLICITLY_PRESENT"


# --------------------------------------------------------- 5. indirgeme

def test_reduction_counts_and_nesting():
    red = load("Q50_REDUCTION.json")
    assert red["counts"] == {"off_shell": 15, "ibp_reduced": 14,
                             "eom_reduced": 11, "physically_independent": 11}
    lists = red["lists"]
    assert set(lists["physically_independent"]) <= set(lists["eom_reduced"])
    assert set(lists["eom_reduced"]) <= set(lists["ibp_reduced"])
    assert set(lists["ibp_reduced"]) <= set(lists["off_shell_candidates"])
    assert len(set(lists["off_shell_candidates"])) == 15


def test_reduction_steps_complete():
    red = load("Q50_REDUCTION.json")
    assert red["n_steps"] == 6
    kinds = {s["kind"] for s in red["steps"]}
    assert "integration_by_parts" in kinds and "equation_of_motion_H" in kinds
    for step in red["steps"]:
        for field in ("identity", "from", "to", "assumption", "effect", "verified_by"):
            assert step[field], (step["id"], field)
    assert "GELMEZ" in red["warning"]


def test_lower_dimension_mixing_declared():
    red = load("Q50_REDUCTION.json")
    mix = red["lower_dimension_mixing"]
    assert mix["operators"] == ["LD2"]
    assert "bagimsiz" in mix["statement"]


# ------------------------------------------------ 6. simetri / CP

def test_cp_counts_and_odd_set():
    sym = load("Q50_SYMMETRY_CP.json")
    assert sym["n_cp_even"] == 7
    assert sym["n_cp_odd"] == 4
    assert set(sym["cp_odd"]) == {"D5-B2", "D5-B4", "D5-B6", "D5-B8"}
    assert len(sym["cp_even"]) == 7
    assert sym["n_cp_even_raw"] == 11 and sym["n_cp_odd_raw"] == 4


def test_cp_algebra_and_hermiticity():
    sym = load("Q50_SYMMETRY_CP.json")
    for op in sym["operators"]:
        assert op["cp"] == op["p_parity"] * op["c_parity"], op["id"]
        assert op["cp_equals_p_times_c"] is True
        assert op["hermitian"] is True
        assert op["gauge_invariant"] and op["lorentz_invariant"]
        assert op["canonical_dimension"] == 5
        assert op["psi_to_minus_psi"] == "odd"
    assert all(op["c_parity"] == 1 for op in sym["operators"])


def test_z2_and_q47_distinction():
    sym = load("Q50_SYMMETRY_CP.json")
    assert "FORBIDDEN" in sym["z2_note"]
    assert "C_f != 0" in sym["z2_note"]
    assert "KARISTIRILMAZ" in sym["q47_distinction"]


# --------------------------------------------------- 7. kapanis denetimi

def test_closure_statuses_all_absent():
    audit = load("Q50_CLOSURE_AUDIT.json")
    assert audit["matter_rows"] == 15
    assert audit["matter_status_counts"] == {"ALLOWED_BUT_ABSENT": 15}
    assert audit["n_explicitly_present_in_matter_sector"] == 0
    assert audit["all_matter_allowed_but_absent"] is True


def test_closure_rows_use_legend_and_fields():
    audit = load("Q50_CLOSURE_AUDIT.json")
    assert set(audit["status_legend"]) == STATUSES
    for row in audit["rows"]:
        assert row["status"] in STATUSES, row["id"]
        assert row["written_in_text"] is False
        assert row["coefficient_value_in_text"] is False
        assert row["physically_established"] is False
        assert row["reason"]


def test_closure_curvature_and_other_sectors():
    audit = load("Q50_CLOSURE_AUDIT.json")
    curv = [r for r in audit["rows"] if r["class"] == "R_curvature"]
    other = [r for r in audit["rows"] if r["class"] == "S_other_ptum_scalars"]
    assert len(curv) == 5 and len(other) == 6
    assert all(r["status"] == "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT" for r in curv)


def test_closure_q49_moc_correction():
    audit = load("Q50_CLOSURE_AUDIT.json")
    cmp_ = audit["q49_moc_comparison"]
    assert cmp_["n_q49"] == 6
    assert cmp_["n_q50_matter"] == 15
    assert len(cmp_["added"]) == 5
    assert "EKSIK" in cmp_["correction"]


def test_present_inventory_is_dimension_four_or_fermionic():
    audit = load("Q50_CLOSURE_AUDIT.json")
    inv = audit["present_operator_inventory"]
    assert len(inv) == 4
    dim5 = [r for r in inv if r["dimension"] == 5]
    assert len(dim5) == 1 and r"\mathcal O_{\rm SM}" in dim5[0]["latex"]


# ------------------------------------------------------ 8. Q49 baglantisi

def test_q49_link_five_questions():
    link = load("Q50_Q49_LINK.json")
    assert len(link["questions"]) == 5
    for q in link["questions"]:
        assert q["q"] and q["a"] and q["evidence"]
    assert link["q49_verdict_preserved"] is True
    assert link["no_counterterm_computed"] is True
    assert link["no_anomalous_dimension_computed"] is True
    assert "27" in link["questions"][0]["a"] and "11" in link["questions"][1]["a"]


# --------------------------------------------- 9. numerik / cebirsel

def test_numeric_identities_all_pass():
    num = load("Q50_NUMERIC_IDENTITIES.json")
    assert num["n_checks"] == 13
    assert num["all_passed"] is True
    assert num["failing"] == []
    by_id = {c["id"]: c for c in num["checks"]}
    assert set(by_id) == {f"N{i}" for i in range(13)}


def test_numeric_key_values():
    num = load("Q50_NUMERIC_IDENTITIES.json")
    by_id = {c["id"]: c for c in num["checks"]}
    assert by_id["N3"]["vals"]["FtGt_minus_FG"] < 1e-10
    assert by_id["N3"]["vals"]["FtG_minus_FGt"] < 1e-10
    assert by_id["N4"]["rank"] == 2
    assert by_id["N4"]["residual"] < 1e-12
    assert by_id["N6"]["abs_diff"] < 1e-12
    assert by_id["N6"]["imag_J"] < 1e-12
    assert by_id["N7"]["divJ_on_eom"] < 1e-12
    assert by_id["N8"]["abs_diff"] < 1e-10
    assert by_id["N9"]["n_unique"] == by_id["N9"]["n"]
    assert by_id["N11"]["abs_diff"] < 1e-12
    assert by_id["N12"]["ok"] is True


def test_numeric_declares_limit():
    num = load("Q50_NUMERIC_IDENTITIES.json")
    assert "kanitlamaz" in num["explicit_limit"]


# ------------------------------------------------------------- 10. karar

def test_verdict_label_and_scope():
    ver = load("Q50_VERDICT.json")
    assert ver["verdict"] == "COMPLETE_BOSONIC_DIM5_BASIS"
    assert set(ver["verdict_options"]) == VERDICTS
    assert set(ver["why_not_others"]) == VERDICTS - {"COMPLETE_BOSONIC_DIM5_BASIS"}
    assert ver["scope_of_verdict"]["n_in_scope_independent"] == 11
    assert len(ver["conditions"]) == 4
    assert len(ver["verdict_sensitivity"]) == 4


def test_verdict_sector_table_and_decisions():
    ver = load("Q50_VERDICT.json")
    st = ver["sector_table"]
    assert st["matter_sector"] == {"status": "COMPLETE", "n_independent": 11}
    assert st["curvature_sector"]["status"] == "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT"
    assert st["other_ptum_scalars"]["n_candidates"] == 6
    dec = ver["decisions"]
    assert dec["operator_basis_closure"]["value"] == 11
    assert dec["coefficients"]["value"] is None
    assert dec["ptum_lagrangian_coverage"]["explicit_matter_dim5_operators"] == 0


def test_verdict_prior_decisions_untouched():
    ver = load("Q50_VERDICT.json")
    assert ver["q47_verdict"] == "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
    assert ver["q48_verdict"] == "RENORMALIZATION_INCOMPLETE"
    assert ver["q49_verdict"] == "SYMBOLIC_STRUCTURE_ONLY"
    assert ver["q47_verdict_updated"] is False
    assert ver["q48_verdict_updated"] is False
    assert ver["q49_verdict_updated"] is False
    assert ver["no_numeric_assignment"] == {"coefficients": False, "gamma_O": False, "Z_O": False}


# -------------------------------------------------------- 11. degismezler

def test_invariants_frozen():
    inv = load("Q50_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                 "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["s1_status"] == "SUSPENDED_PENDING_PREREQUISITE"
    assert inv["q47_verdict_changed"] is False
    assert inv["q48_verdict_updated"] is False
    assert inv["q49_verdict_updated"] is False
    assert inv["prior_claim_counts"] == {"o45": 45, "o46": 25, "o47": 23, "q47": 24,
                                         "q48": 26, "q49": 28}


def test_invariants_no_numeric_assignment():
    inv = load("Q50_INVARIANTS.json")
    assert inv["numeric_assignments"] == 0
    assert len(inv["numeric_assignment_audit"]) == 14
    for sym, entry in inv["numeric_assignment_audit"].items():
        assert entry["assigned"] is False, sym
    for flag in ("no_simulation", "no_ode_solution", "no_parameter_scan", "no_new_physics",
                 "no_new_parameter_added", "no_new_source_term_added", "no_invented_coefficient",
                 "no_new_operator_added_to_lagrangian"):
        assert inv[flag] is True, flag


# -------------------------------------------------------- 12. iddia defteri

def test_claim_ledger_fields():
    led = load("Q50_CLAIM_LEDGER.json")
    assert led["n_claims"] == 28
    assert led["ids_unique"] is True
    required = ("id", "mathematical_expression", "source", "evidence_type",
                "renormalization_assumption", "physical_scope", "uncertainty", "decision_label")
    for claim in led["claims"]:
        for field in required:
            assert claim[field], (claim["id"], field)
        assert claim["decision_label_code"] in {"MP", "NR", "AD", "CS", "AF"}
    assert led["relation_to_prior"] == {"o45": 45, "o46": 25, "o47": 23, "q47": 24,
                                        "q48": 26, "q49": 28, "modified": False}


def test_claim_ledger_absence_and_scope_claims():
    led = load("Q50_CLAIM_LEDGER.json")
    by_id = {c["id"]: c for c in led["claims"]}
    assert by_id["Q50-L16"]["decision_label_code"] == "AF"
    assert "0/11" in by_id["Q50-L16"]["mathematical_expression"]
    assert "MOC-7" in by_id["Q50-L19"]["mathematical_expression"]
    assert by_id["Q50-L21"]["physical_scope"] == "katsayilar"
    assert led["label_counts"]["MATHEMATICALLY_PROVEN"] >= 20


# ------------------------------------------------------------ 13. olgunluk

def test_completion():
    comp = load("Q50_COMPLETION.json")
    assert abs(comp["weight_sum"] - 1.0) < 1e-9
    assert comp["engineering_maturity_pct"] == 95.0
    assert comp["physics_completion_pct"] == 0.0
    zero = [c for c in comp["components"] if c["score"] == 0.0]
    assert len(zero) == 2
    assert "OLCMEZ" in comp["definition"]
    assert comp["anchors_ok"] is True
    assert comp["n_anchors"] == 21


# ------------------------------------------------------------ 14. main

def test_main_summary_consistency():
    s = load("Q50_MAIN.json")["sections"]
    assert s["provenance"] == "TAM DOGRULANDI"
    assert s["anchors"] == 21
    assert s["absence_all_zero"] is True
    assert s["independent_basis"] == 11
    assert s["off_shell"] == 15 and s["ibp_reduced"] == 14 and s["eom_reduced"] == 11
    assert s["cp_even"] == 7 and s["cp_odd"] == 4
    assert s["explicitly_present_in_matter"] == 0
    assert s["checks"] == 13 and s["checks_passed"] is True
    assert s["claims"] == 28
    assert s["verdict"] == "COMPLETE_BOSONIC_DIM5_BASIS"
    assert s["q48_verdict_updated"] is False
    assert s["engineering_maturity_pct"] == 95.0
    assert s["physics_completion_pct"] == 0.0


# ------------------------------------------------------------ 15. modul

def test_module_ascii_stdlib_and_guards():
    src = MODULE.read_text(encoding="utf-8")
    assert [i + 1 for i, l in enumerate(src.splitlines() if hasattr(src, "splitlines") else []
                                       ) if any(ord(c) > 127 for c in l)] == []
    imports = set(re.findall(r"^(?:import|from)\s+([A-Za-z_][\w.]*)", src, re.M))
    allowed = {"__future__", "datetime", "hashlib", "json", "math", "pathlib",
               "random", "subprocess", "sys"}
    assert imports <= allowed, imports - allowed
    assert '"--manifest-only"' in src
    assert "00d3a4f" in src
    for name in ("v2.7.10_o45_scientific_closure", "v2.7.11_o46_psi_seed_admissibility",
                 "v2.7.12_o47_z2_source_reconciliation", "v2.7.13_q47_cf_provenance",
                 "v2.7.14_q48_osm_renormalized_definition",
                 "v2.7.15_q49_one_loop_operator_renormalization"):
        assert f"import {name}" not in src and f"from {name}" not in src


# ------------------------------------------------------------- 16. MD'ler

def test_markdown_headings():
    for name in MD_FILES:
        text = (PKG / name).read_text(encoding="utf-8")
        for heading in NINE_HEADINGS + FINAL_HEADINGS:
            assert heading in text, (name, heading)


def test_markdown_content():
    rapor = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    assert "COMPLETE_BOSONIC_DIM5_BASIS" in rapor
    assert "RENORMALIZATION_INCOMPLETE" in rapor
    assert "OPERATOR_NOT_PHYSICALLY_SPECIFIED" in rapor
    assert any(ord(c) > 127 for c in rapor)
    uzlas = (PKG / "Q49_BAZ_UZLASTIRMASI.md").read_text(encoding="utf-8")
    assert "27" in uzlas and "11" in uzlas and "MOC-7" in uzlas
    kap = (PKG / "PTUM_LAGRANGIAN_KAPANIS_DENETIMI.md").read_text(encoding="utf-8")
    assert "ALLOWED_BUT_ABSENT" in kap
    gauge = (PKG / "GAUGE_OPERATORLERI_VE_CP.md").read_text(encoding="utf-8")
    assert "CP-odd" in gauge and "adjoint" in gauge


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))
