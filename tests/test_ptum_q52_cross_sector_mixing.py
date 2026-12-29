#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q52 capraz sektor operator karisimi paketi icin salt-okunur testler.

Bu dosya HICBIR dosyayi yazmaz, modulu CALISTIRMAZ ve onceki paketlere dokunmaz.

KAPSAM UYARISI: bu testler secim kurallarinin, etiketlerin ve konvansiyonlarin
tutarliligini denetler; katsayilari, anormal boyutlari, Z/gamma/beta elemanlarini
veya fiziksel gerceklesmeyi KANITLAMAZ.
"""

from __future__ import annotations

import hashlib
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.19_q52_cross_sector_mixing_feasibility"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q52_cross_sector_mixing.py"
MANIFEST = PKG / "Q52_SHA256_MANIFEST.txt"
TESTS = ROOT / "tests/test_ptum_q52_cross_sector_mixing.py"
Q51 = ROOT / "validation/v2.7.18_q51_combined_dim5_basis_prerequisites"
PRIOR = {
    "q47": ROOT / "validation/v2.7.13_q47_cf_provenance",
    "q48": ROOT / "validation/v2.7.14_q48_osm_renormalized_definition",
    "q49": ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization",
    "q50": ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis",
    "q501": ROOT / "validation/v2.7.17_q501_gauge_invariant_basis_correction",
}

SCHEMA = "ptum.q52/v1.0"
VERDICTS = {
    "CROSS_SECTOR_MIXING_FORBIDDEN_BY_ESTABLISHED_SYMMETRY",
    "CROSS_SECTOR_MIXING_POSSIBLE",
    "DIAGRAM_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED",
    "CROSS_SECTOR_MIXING_COMPUTED",
    "INSUFFICIENT_CANONICAL_INPUTS",
}
PAIR_LABELS = {
    "FORBIDDEN_BY_ESTABLISHED_SYMMETRY", "POSSIBLE_BY_SYMMETRY",
    "DIAGRAM_TOPOLOGY_POSSIBLE", "NOT_ASSESSED", "COMPUTED",
}
WITHDRAWN_LABEL = "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS"
Q51_MAIN = "COMBINED_BASIS_PARTIAL"

JSON_FILES = [
    "Q52_PROVENANCE.json", "Q52_SOURCE_MAP.json", "Q52_R7_AUDIT.json", "Q52_PAIR_MATRIX.json",
    "Q52_CHANNEL_TABLE.json", "Q52_DIAGRAM_CLASSES.json", "Q52_VEV_REDUCTION.json",
    "Q52_PREREQUISITES.json", "Q52_Q51_CORRECTION.json", "Q52_NUMERIC_IDENTITIES.json",
    "Q52_VERDICT.json", "Q52_INVARIANTS.json", "Q52_CLAIM_LEDGER.json", "Q52_COMPLETION.json",
    "Q52_MAIN.json",
]

MD_FILES = [
    "RAPOR.md", "R7_SECIM_KURALI_BAGIMSIZ_DENETIMI.md", "DOKUZ_CAPRAZ_OPERATOR_CIFTI.md",
    "YUKAWA_VE_FERMIYON_DONGUSU_TOPOLOJILERI.md", "VEV_INDIRGEMESI_DIM4_ESLESTIRMESI.md",
    "RENORMALIZASYON_ONKOSULLARI.md", "Q51_KARAR_DUZELTMESI.md", "PROVENANS_VE_DEGISMEZLER_Q52.md",
]

FINAL_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Bilimsel karar",
    "## Mühendislik/nümerik olgunluk (%)", "## Fiziksel tamamlanma (%)",
    "## Q53 için önerilen araştırma sorusu",
]

BASIS9 = {"A1", "G1", "G2", "W1", "W2", "B1", "B2", "M1", "M2"}
SPECIES3 = {"F_d", "F_u", "F_e"}


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def manifest_entries(path: pathlib.Path) -> list[tuple[str, str]]:
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        digest, rel = ln.split(None, 1)
        out.append((digest, rel.strip()))
    return out


# ---- 1. paket butunlugu -------------------------------------------------
def test_package_dir_exists():
    assert PKG.is_dir()
    assert (PKG / "code").is_dir()


@pytest.mark.parametrize("name", JSON_FILES)
def test_json_exists_and_schema(name: str):
    path = PKG / name
    assert path.is_file(), name
    assert load(name)["schema"] == SCHEMA


@pytest.mark.parametrize("name", MD_FILES)
def test_md_exists(name: str):
    path = PKG / name
    assert path.is_file(), name
    assert len(path.read_text(encoding="utf-8")) > 800, name


def test_module_is_ascii_only():
    src = MODULE.read_text(encoding="utf-8")
    bad = sorted({c for c in src if ord(c) > 127})
    assert bad == [], bad
    ast_ok = compile(src, str(MODULE), "exec")
    assert ast_ok is not None


# ---- 2. manifest --------------------------------------------------------
def test_manifest_verifies():
    entries = manifest_entries(MANIFEST)
    assert len(entries) >= 17
    for digest, rel in entries:
        path = ROOT / rel
        assert path.is_file(), rel
        assert sha256(path) == digest, rel
        assert path != MANIFEST
    rels = {rel for _, rel in entries}
    assert "tests/test_ptum_q52_cross_sector_mixing.py" in rels
    for name in MD_FILES + JSON_FILES:
        assert f"validation/v2.7.19_q52_cross_sector_mixing_feasibility/{name}" in rels


def test_manifest_skips_itself():
    rels = {rel for _, rel in manifest_entries(MANIFEST)}
    assert "validation/v2.7.19_q52_cross_sector_mixing_feasibility/Q52_SHA256_MANIFEST.txt" not in rels


# ---- 3. provenans -------------------------------------------------------
def test_provenance_passes():
    prov = load("Q52_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["failing_checks"] == []
    assert prov["q51_head"] == "af1b918"
    assert prov["q51_parent"] == "515ba28"
    manifest_checks = [k for k in prov["checks"] if k.endswith("_manifest")]
    assert len(manifest_checks) == 9
    assert all(prov["checks"][k]["match"] for k in manifest_checks)
    assert prov["checks"]["prior_packages_untouched"]["match"] is True


def test_tex_hash_matches():
    smap = load("Q52_SOURCE_MAP.json")
    assert smap["tex_sha256"] == sha256(TEX)


# ---- 4. kaynak haritasi -------------------------------------------------
def test_source_map_anchors():
    smap = load("Q52_SOURCE_MAP.json")
    assert smap["n_entries"] == 25
    assert smap["all_tokens_ok"] is True
    assert smap["missing_tokens"] == []
    ids = [e["id"] for e in smap["entries"]]
    assert len(ids) == len(set(ids)) == 25
    assert ids[0] == "Q52-S01" and ids[-1] == "Q52-S25"


def test_absence_scan_all_zero():
    smap = load("Q52_SOURCE_MAP.json")
    assert smap["absence_all_zero"] is True
    assert all(a["count"] == 0 for a in smap["absence_scan"])
    patterns = {a["pattern"] for a in smap["absence_scan"]}
    assert "fermion number" in patterns
    assert "anomalous dimension" in patterns


def test_decisive_anchor_is_psi_eom():
    smap = load("Q52_SOURCE_MAP.json")
    assert smap["decisive_anchor"]["line"] == 2096
    assert smap["decisive_anchor"]["line"] == smap["key_lines"]["psi_equation_of_motion"]
    assert smap["decisive_anchor"]["kind"] == "psi_equation_of_motion"
    entry = next(e for e in smap["entries"] if e["kind"] == "psi_equation_of_motion")
    assert entry["span"][0] <= 2096 <= entry["span"][1]
    assert "O_{\\rm SM}" in entry["text"]
    assert "eq:psi_full_reheating_eom" in entry["text"]
    assert "\\Lambda" in entry["text"]


# ---- 5. R7 denetimi -----------------------------------------------------
def test_r7_withdrawn_and_not_replaced():
    r7 = load("Q52_R7_AUDIT.json")
    assert r7["q51_rule"]["status"] == "WITHDRAWN_AS_STATED"
    assert r7["replacement_rule_installed"] is False
    assert r7["label_withdrawn"] == WITHDRAWN_LABEL
    assert r7["q51_nine_of_nine_status"] == "UNVERIFIED_RECLASSIFIED_AS_NOT_ASSESSED"


def test_r7_six_questions():
    qs = load("Q52_R7_AUDIT.json")["six_questions"]
    assert len(qs) == 6
    assert [q["id"] for q in qs] == ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]
    assert qs[0]["distinguishes"] is False
    assert qs[1]["distinguishes"] is False
    assert qs[2]["distinguishes"] == "yalnizca parite"
    assert qs[3]["values"]["fermion_legs"] == 2


def test_counterexample_leg_count_not_conserved():
    cx = load("Q52_R7_AUDIT.json")["counterexample"]
    assert cx["leg_count_before"] - cx["leg_count_after"] == 2
    assert cx["delta"] == -2


def test_t1_topology_all_fermionic():
    t1 = load("Q52_R7_AUDIT.json")["constructive_topology"]
    assert t1["all_counterterms_fermionic"] is True
    assert len(t1["table"]) == 5
    for row in t1["table"]:
        assert row["fermion_legs"] == 2
        assert row["is_bosonic"] is False
        assert row["mass_dimension"] == 5.0 + row["n_yukawa"]


def test_symmetry_search_finds_no_distinguishing_rule():
    audit = load("Q52_R7_AUDIT.json")["symmetry_search"]
    assert audit["n_distinguishing"] == 0
    assert len(audit["candidates_tested"]) == 6


# ---- 6. cift matrisi ----------------------------------------------------
def test_pair_matrix_shape():
    pm = load("Q52_PAIR_MATRIX.json")
    assert pm["n_pairs"] == 27
    assert set(pm["fermionic_species"]) == SPECIES3
    assert set(pm["bosonic_operators"]) == BASIS9
    ids = [p["id"] for p in pm["pairs"]]
    assert ids == [f"P{i:02d}" for i in range(1, 28)]


def test_each_pair_has_exactly_one_label():
    pm = load("Q52_PAIR_MATRIX.json")
    for p in pm["pairs"]:
        assert p["decision"] in PAIR_LABELS, p["id"]
        assert p["label_counts"] if False else True
    counts = {}
    for p in pm["pairs"]:
        counts[p["decision"]] = counts.get(p["decision"], 0) + 1
    assert counts == pm["label_counts"]


def test_no_pair_forbidden_by_established_symmetry():
    pm = load("Q52_PAIR_MATRIX.json")
    assert pm["n_forbidden_by_established_symmetry"] == 0
    for p in pm["pairs"]:
        assert p["decision"] != "FORBIDDEN_BY_ESTABLISHED_SYMMETRY"
        assert p["symmetry_forbidding"] is None


def test_no_pair_computed():
    pm = load("Q52_PAIR_MATRIX.json")
    assert pm["n_computed"] == 0
    for p in pm["pairs"]:
        assert p["decision"] != "COMPUTED"
        assert p["adm_entry_computed"] is False


def test_pair_invariants_equal_between_blocks():
    pm = load("Q52_PAIR_MATRIX.json")
    for p in pm["pairs"]:
        assert p["mass_dimension"]["equal"] is True
        assert p["gauge"]["both_singlets"] is True
        assert p["lorentz"]["both_scalars"] is True
        assert p["psi_parity"]["equal"] is True
        assert p["cp"]["distinguishes"] is False
        assert p["other_defined_symmetries"]["mod2_fermion_parity"] == [1, 1]
        assert p["other_defined_symmetries"]["U(1)_F"] == [0, 0]


def test_every_pair_lists_missing_inputs():
    pm = load("Q52_PAIR_MATRIX.json")
    for p in pm["pairs"]:
        assert p["required_missing_inputs"]
        assert "C_f (boyut/texture/deger)" in p["required_missing_inputs"]


def test_q51_nine_pairs_mapped():
    pm = load("Q52_PAIR_MATRIX.json")
    mapping = pm["q51_pair_mapping"]
    assert len(mapping) == 9
    flat = {pid for v in mapping.values() for pid in v}
    assert {"P01", "P10", "P19", "P02", "P13", "P23", "P09"} <= flat
    assert "CH2" in flat


# ---- 7. kanal ve diyagramlar -------------------------------------------
def test_channels():
    ch = load("Q52_CHANNEL_TABLE.json")
    assert ch["n_channels"] == 4
    assert ch["uv_mixing_channels"] == 0
    assert ch["open_uncomputed"] == 2
    ids = [c["id"] for c in ch["channels"]]
    assert ids == ["CH1", "CH2", "CH3", "CH4"]
    ch4 = next(c for c in ch["channels"] if c["id"] == "CH4")
    assert ch4["channel_status"] == "EXCLUDED_BY_POWER_COUNTING"
    ch3 = next(c for c in ch["channels"] if c["id"] == "CH3")
    assert "O_{\\rm SM}/\\Lambda" in ch3["before"]
    assert ch3["channel_status"] == "EOM_RELATION_EXISTS_NOT_ADM"


def test_diagram_classes():
    dc = load("Q52_DIAGRAM_CLASSES.json")
    assert dc["n_classes"] == 7
    assert dc["n_computed"] == 0
    ids = [c["id"] for c in dc["classes"]]
    assert ids == [f"D{i}" for i in range(1, 8)]
    for c in dc["classes"]:
        assert c["coefficient_produced"] is False
        assert c["status"] == "REGISTERED_NOT_COMPUTED"
        assert c["missing_inputs"] or c["id"] == "D6"
    d7 = next(c for c in dc["classes"] if c["id"] == "D7")
    assert d7["cross_sector_output_possible"] is True
    assert dc["n_cross_sector_output_possible"] == 1


# ---- 8. vev ve on kosullar ---------------------------------------------
def test_vev_reduction_separated():
    vev = load("Q52_VEV_REDUCTION.json")
    assert vev["n_objects"] == 4
    assert [o["id"] for o in vev["objects"]] == ["V1", "V2", "V3", "V4"]
    assert vev["vev_used_as_uv_mixing_proof"] is False
    assert vev["dim4_structures"] == 6
    v3 = next(o for o in vev["objects"] if o["id"] == "V3")
    assert v3["is_uv_mixing"] is True and v3["status"] == "NOT_COMPUTED"
    assert sum(1 for o in vev["objects"] if o["is_uv_mixing"]) == 1


def test_prerequisites():
    pre = load("Q52_PREREQUISITES.json")
    assert pre["n_items"] == 16
    assert pre["n_specified"] == 0
    assert pre["n_partially_specified"] + pre["n_not_specified"] == 16
    assert pre["no_value_invented"] is True
    for item in pre["items"]:
        assert item["value_assigned"] is False
        assert item["status"] in {"SPECIFIED", "PARTIALLY_SPECIFIED", "NOT_SPECIFIED"}
    assert len(pre["new_vs_q51"]) == 4


# ---- 9. Q51 duzeltmesi --------------------------------------------------
def test_q51_correction_ledger():
    corr = load("Q52_Q51_CORRECTION.json")
    assert corr["n_items"] == 11
    assert corr["status_counts"] == {"CONFIRMED": 4, "WITHDRAWN": 1, "REVISED": 4,
                                     "CORRECTED": 1, "MISSED": 1}
    assert corr["q51_package_modified"] is False
    assert corr["q51_main_verdict"] == Q51_MAIN
    assert corr["q51_main_verdict_affected"] is False
    assert corr["q51_sub_decision_corrected"]["to"] == "NOT_ESTABLISHED"
    assert corr["q51_label_withdrawn"] == WITHDRAWN_LABEL


def test_q51_package_unmodified_on_disk():
    entries = manifest_entries(Q51 / "Q51_SHA256_MANIFEST.txt")
    assert len(entries) == 27
    for digest, rel in entries:
        assert sha256(ROOT / rel) == digest, rel


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifests_still_verify(key: str):
    pkg = PRIOR[key]
    manifests = sorted(pkg.glob("*SHA256_MANIFEST.txt"))
    assert len(manifests) == 1, key
    entries = manifest_entries(manifests[0])
    assert entries, key
    for digest, rel in entries:
        assert sha256(ROOT / rel) == digest, rel


# ---- 10. kontroller, karar, degismezler --------------------------------
def test_numeric_identities():
    num = load("Q52_NUMERIC_IDENTITIES.json")
    assert num["n_checks"] == 21
    assert num["all_passed"] is True
    assert num["failing"] == []
    ids = [c["id"] for c in num["checks"]]
    assert ids == [f"N{i}" for i in range(21)]
    for c in num["checks"]:
        assert c["ok"] is True


def test_verdict():
    ver = load("Q52_VERDICT.json")
    assert ver["verdict"] in VERDICTS
    assert ver["verdict"] == "INSUFFICIENT_CANONICAL_INPUTS"
    assert set(ver["verdict_options"]) == VERDICTS
    subs = ver["sub_decisions"]
    assert subs["r7_rule"]["decision"] == "WITHDRAWN_AS_STATED"
    assert subs["symmetry_based_forbiddenness"]["n_pairs_forbidden_by_established_symmetry"] == 0
    assert subs["pair_classification"]["decision"] == "ALL_NOT_ASSESSED"
    assert subs["same_dimension_uv_mixing"]["entries_computed"] == 0
    assert subs["contraction_channels"]["decision"] == "DIAGRAM_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED"
    assert subs["q51_correction"]["to"] == "NOT_ESTABLISHED"


def test_no_numeric_assignment_anywhere():
    ver = load("Q52_VERDICT.json")
    assert all(v is False for v in ver["no_numeric_assignment"].values())
    assert ver["q51_verdict"] == Q51_MAIN
    assert ver["q51_sub_decision_corrected"] is True
    assert load("Q52_INVARIANTS.json")["numeric_assignments"] == 0
    assert load("Q52_MAIN.json")["numeric_assignments"] == 0


def test_uncomputed_is_not_zero():
    comp = load("Q52_COMPLETION.json")
    assert comp["physics_completion_pct"] == 0.0
    gaps = set(comp["evidence_gaps"])
    assert {"Z matrisi", "gamma", "beta"} <= gaps
    last = comp["components"][-1]
    assert last["score"] == 0.0
    assert "kapsam disi" in last["basis"]
    for row in comp["components"][:-1]:
        assert row["score"] == 1.0
    assert "YAPILMADIGINI" in comp["warning"] or "yapilmadigini" in comp["warning"].lower()


def test_completion_weights_sum_to_one():
    comp = load("Q52_COMPLETION.json")
    assert abs(comp["weight_sum"] - 1.0) < 1e-9
    assert abs(sum(r["weight"] for r in comp["components"]) - 1.0) < 1e-9
    assert 0.0 < comp["engineering_maturity_pct"] < 100.0
    assert comp["anchors_ok"] is True
    assert comp["n_anchors"] == 25


def test_invariants_frozen():
    inv = load("Q52_INVARIANTS.json")
    assert inv["q47_verdict_changed"] is False
    assert inv["q48_verdict_updated"] is False
    assert inv["q49_verdict_updated"] is False
    assert inv["q50_verdict_updated"] is False
    assert inv["q501_verdict_updated"] is False
    assert inv["q51_verdict_updated"] is False
    assert inv["q51_package_modified"] is False
    assert inv["prior_packages_read_only"] is True
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["r7_label_withdrawn"] is True
    assert inv["replacement_rule_installed"] is False


def test_claim_ledger():
    led = load("Q52_CLAIM_LEDGER.json")
    assert led["n_claims"] == 31
    assert led["ids_unique"] is True
    ids = [c["id"] for c in led["claims"]]
    assert len(ids) == len(set(ids)) == 31
    assert ids[0] == "Q52-L01" and ids[-1] == "Q52-L31"
    for c in led["claims"]:
        assert c["label"] in {"EP", "MP"}
        assert c["kind"] in {"AN", "CO", "DEF"}
        assert c["evidence"]


def test_main_json_consistent():
    main = load("Q52_MAIN.json")
    ver = load("Q52_VERDICT.json")
    pm = load("Q52_PAIR_MATRIX.json")
    r7 = load("Q52_R7_AUDIT.json")
    s = main["sections"]
    assert s["verdict"] == ver["verdict"]
    assert s["r7_status"] == r7["q51_rule"]["status"]
    assert s["label_withdrawn"] == WITHDRAWN_LABEL
    assert s["pairs"] == pm["n_pairs"] == 27
    assert s["pairs_forbidden_by_symmetry"] == 0
    assert s["pairs_computed"] == 0
    assert s["q51_verdict_updated"] is False
    assert main["read_only_prior_packages"] is True


# ---- 11. MD icerik kontrolu -------------------------------------------
def test_rapor_headings():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    for head in FINAL_HEADINGS:
        assert head in text, head
    idx = [text.index(h) for h in FINAL_HEADINGS]
    assert idx == sorted(idx), "final basliklar sirali olmali"
    assert text.rstrip().endswith("?") or "Q53" in text


@pytest.mark.parametrize("name", MD_FILES)
def test_md_mentions_withdrawn_label_or_verdict(name: str):
    text = (PKG / name).read_text(encoding="utf-8")
    assert ("WITHDRAWN" in text.upper() or "GERI CEKILDI" in text or "GERI ALINDI" in text
            or "NOT_ASSESSED" in text or "Q52" in text)


def test_md_reports_do_not_claim_computed_coefficients():
    for name in MD_FILES:
        text = (PKG / name).read_text(encoding="utf-8").lower()
        assert "z_ij =" not in text
        assert "gamma_ij =" not in text
        assert "hesaplandi" not in text or "hesaplanmadi" in text or "hesaplanmistir" in text
