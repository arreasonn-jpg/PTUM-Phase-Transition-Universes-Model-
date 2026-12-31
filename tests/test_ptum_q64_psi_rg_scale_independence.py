#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q64 testleri: yalnizca standart kutuphane (CI'da numpy/scipy YOK).

Gruplar:
  A) YAPISAL/PROVENANCE (dosyalar, manifest, ASCII, rapor listesi, matris kumesi)
  B) FIZIK (beta-fonksiyonlari, olcek bagimsizligi, karisik sektor, nokta-ayirma
     penceresi, korunum ozdesligi, Q63 yeniden uretimi, geri-tetikleme zinciri)

Fizik kontrolleri kanit JSON'larindan okunur; toleranslar kampanyada kullanilan
esiklerin AYNISIDIR. Motor calistirilmaz.
"""

import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "validation",
                   "v2.7.33_q64_psi_rg_scale_independence")
EVID = os.path.join(PKG, "evidence")
CODE = os.path.join(PKG, "code")
ENGINE = os.path.join(CODE, "ptum_q64_psi_rg.py")
REPORT_GEN = os.path.join(CODE, "make_reports.py")

ALLOWED_MATRIX = ["KAPANDI", "KOSULLU_KAPANDI", "KISMI", "KURULMADI", "EKSIK",
                  "E", "YENIDEN_TURETILDI_YOK", "KAPANMADI"]
ALLOWED_VERDICT = ["CANONICALLY_CLOSED", "RG_CONDITIONALLY_CLOSED",
                   "PARTIALLY_CLOSED", "NOT_ESTABLISHED",
                   "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"]
ALLOWED_TAGS = ["CANONICALLY_SPECIFIED", "RG_DERIVED", "SCHEME_DEPENDENT",
                "CONDITIONALLY_FIXED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"]
REPORT_FILES = [
    "TR-00_FINAL_RAPOR.md", "TR-01_KAYNAK_DENETIMI.md", "TR-02_DALLANMA.md",
    "TR-03_BETA_FONKSIYONLARI.md", "TR-04_KARISIK_SEKTOR.md",
    "TR-05_OLCEK_BAGIMSIZLIGI.md", "TR-06_SONLU_KARSI_TERIMLER.md",
    "TR-07_NOKTASAL_AYIRMA_PENCERESI.md", "TR-08_KORUNUM.md",
    "TR-09_GERI_TETIKLEME.md", "TR-10_Q63_YENIDEN_URETIM.md",
    "TR-11_TESTLER.md", "TR-12_KARAR_MATRISI.md", "TR-13_PAKET_ICERIGI.md",
    "TR-14_DALLANMA_GUNLUGU.md", "TR-15_KALANLAR_Q65.md",
]
EVIDENCE_FILES = [
    "Q64_PROVENANCE.json", "Q64_SOURCE_AUDIT.json", "Q64_BETA_FUNCTIONS.json",
    "Q64_DAL_D.json", "Q64_MIXED_SECTOR.json", "Q64_SCALE_FAMILIES.json",
    "Q64_SCALE_INDEPENDENCE.json", "Q64_POINT_SPLITTING_WINDOW.json",
    "Q64_CONSERVATION.json", "Q64_BACKREACTION.json", "Q64_FINITE_COUNTERMS.json",
    "Q64_Q63_REPRODUCTION.json", "Q64_SYMBOLIC_CHECK.json",
    "Q64_DECISION_MATRIX.json", "Q64_SUMMARY.json", "Q64_CHECKS.json",
]


def load(name):
    with open(os.path.join(EVID, name), encoding="utf-8") as fh:
        return json.load(fh)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


# ------------------------------------------------------------------ A) yapisal
def test_engine_and_report_generator_exist():
    assert os.path.isfile(ENGINE)
    assert os.path.isfile(REPORT_GEN)
    assert os.path.getsize(ENGINE) > 20000


def test_evidence_files_present():
    for nm in EVIDENCE_FILES:
        assert os.path.isfile(os.path.join(EVID, nm)), nm


def test_reports_present():
    for nm in REPORT_FILES:
        p = os.path.join(PKG, nm)
        assert os.path.isfile(p), nm
        assert os.path.getsize(p) > 400, nm


def test_reports_are_ascii():
    for nm in REPORT_FILES:
        raw = open(os.path.join(PKG, nm), "rb").read()
        assert max(raw) < 128, nm


def test_sha256sums_verifies_own_package():
    path = os.path.join(PKG, "SHA256SUMS")
    assert os.path.isfile(path)
    n = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            h, rel = line.split()
            rel = rel.lstrip("./")
            p = os.path.join(PKG, rel)
            assert os.path.isfile(p), rel
            assert _sha256(p) == h, rel
            n += 1
    assert n >= 20


def test_manifest_excludes_itself_and_is_separate():
    man = os.path.join(PKG, "Q64_MANIFEST.json")
    assert os.path.isfile(man)
    d = json.load(open(man, encoding="utf-8"))
    files = d.get("files") or []
    assert isinstance(files, list) and len(files) >= 20
    paths = [f["path"] for f in files]
    assert "Q64_MANIFEST.json" not in paths
    assert d.get("schema") == "ptum.q64/v1.0"
    assert d.get("campaign") == "Q64"


def test_provenance_main_tex_unchanged():
    d = load("Q64_PROVENANCE.json")
    assert d["main_tex_sha256_prefix"] == d["main_tex_beklenen_prefix"]
    assert d["main_tex_sha256_prefix"] == "0d326d5ed388a3bd"
    mo = d["manifest_ozet"]
    assert mo["uyusmazlik"] == 0 and mo["eksik"] == 0 and mo["ok"] >= 150


def test_engine_has_no_prior_engine_imports():
    src = open(ENGINE, encoding="utf-8").read()
    for line in src.splitlines():
        if line.startswith(("import ", "from ")):
            assert "ptum_q" not in line
            assert "validation" not in line


def test_checks_all_passed():
    d = load("Q64_CHECKS.json")
    assert d["ozet"]["toplam"] >= 56
    assert d["ozet"]["basarisiz"] == 0
    assert d["ozet"]["basarili"] == d["ozet"]["toplam"]


def test_verdict_allowed_and_conditional():
    d = load("Q64_SUMMARY.json")
    assert d["genel_karar"] in ALLOWED_VERDICT
    assert d["genel_karar"] == "RG_CONDITIONALLY_CLOSED"
    assert len(d["karar_gerekcesi"]) >= 3


def test_decision_matrix_twelve_rows_and_labels():
    d = load("Q64_DECISION_MATRIX.json")
    assert len(d["matris"]) == 12
    for row in d["matris"]:
        assert row["durum"] in ALLOWED_MATRIX, row
        assert row["gerekce"].strip()
    assert d["genel_karar"] in ALLOWED_VERDICT


def test_no_full_closure_claim_in_matrix():
    d = load("Q64_DECISION_MATRIX.json")
    rows = {r["id"]: r for r in d["matris"]}
    assert rows["M07"]["durum"] == "KAPANMADI"
    assert rows["M11"]["durum"] == "KURULMADI"
    assert rows["M02"]["durum"] == "EKSIK"
    assert rows["M05"]["durum"] == "KISMI"


# ------------------------------------------------------------------ B) fizik
def test_source_audit_ten_inputs_and_missing_scale():
    d = load("Q64_SOURCE_AUDIT.json")
    assert len(d["girdiler"]) == 10
    r01 = [g for g in d["girdiler"] if g["id"] == "R01"][0]
    assert r01["durum"] == "KAPSAM_DISI"
    assert d["ozet"]["tanimsiz_veya_kapsam_disi"] >= 2
    assert d["ozet"]["secenek"].startswith("A3")


def test_beta_naive_running_is_scale_dependent():
    d = load("Q64_BETA_FUNCTIONS.json")
    scan = d["gorunur_calisma"]["mu_taramasi"]
    vals = [r["b_m2"] for r in scan]
    assert min(vals) < 0.0 < max(vals)
    assert max(vals) / abs(min(vals)) > 0.1


def test_beta_closed_form_verified():
    d = load("Q64_BETA_FUNCTIONS.json")
    assert d["gorunur_calisma"]["kapali_form_sapmasi"] < 1e-12
    assert "ln" in d["gorunur_calisma"]["kapali_form"]


def test_beta_external_inputs_flagged():
    d = load("Q64_BETA_FUNCTIONS.json")
    assert d["dis_girdi_MS_bar"]["etiket"] == "EXTERNAL_INPUT"
    assert d["perturbatif_gecerlilik"]["icerde"] is True
    assert 10.0 < d["perturbatif_gecerlilik"]["kenar"] < 11.0
    assert d["dal"] == "C_BASARISIZ_D_D"


def test_leading_log_identity():
    d = load("Q64_BETA_FUNCTIONS.json")
    assert d["leading_log_kimligi"]["rel"] < 1e-8
    sym = load("Q64_SYMBOLIC_CHECK.json")
    assert sym["sympy"]["durum"] == "TAMAM"
    assert sym["sympy"]["leading_log_ozdesligi"] is True
    assert sym["sympy"]["mu_bagimli"] is True


def test_dal_d_table_no_zero_fill():
    d = load("Q64_DAL_D.json")
    assert d["ozet"]["toplam"] == 7
    for g in d["girdiler"]:
        assert g["sifir_doldurma"].startswith("HAYIR") or g["sifir_doldurma"].startswith("SIFIR=1-LOOP")


def test_scale_independence_field_independent():
    d = load("Q64_SCALE_INDEPENDENCE.json")
    assert d["en_buyuk_alan_bagimliligi"] < 1e-12
    assert d["en_buyuk_vakum_sapmasi"] < 1e-10
    assert len(d["satirlar"]) == 5
    alt, ust = d["gecerlilik_penceresi"]["alt"], d["gecerlilik_penceresi"]["ust"]
    assert alt and ust and ust / alt >= 1e8


def test_vacuum_counterterm_value():
    d = load("Q64_SCALE_INDEPENDENCE.json")
    for row in d["satirlar"]:
        assert abs(row["F0"] / row["vacuum_beklenen"] - 1.0) < 1e-10


def test_mixed_sector_needs_more_than_one_parameter():
    d = load("Q64_MIXED_SECTOR.json")
    r1 = d["tek_parametre"]["artik_rel"]
    r2 = d["iki_parametre"]["artik_rel"]
    assert r1 > 1e-2
    assert r2 < r1 / 5.0
    assert r2 > 1e-8
    assert d["iki_parametre"]["b_alpha"] != 0.0


def test_scale_families_conditional_and_finite_parts_separate():
    d = load("Q64_SCALE_FAMILIES.json")
    for nm in ("R1", "R2", "R3"):
        assert d["aileler"][nm]["etiket"] == "CONDITIONAL_SCHEME"
    assert d["ayni_mu_farkli_sonlu_kosul_farki"] > 1e-3
    fin = load("Q64_FINITE_COUNTERMS.json")
    assert fin["satir_sayisi"] == 24
    for row in fin["satirlar"]:
        assert row["etiket"] in ALLOWED_TAGS
    beta_rows = [r for r in fin["satirlar"] if r["nicelik"].startswith("beta_")]
    assert all(r["etiket"] == "RG_DERIVED" for r in beta_rows)


def test_point_splitting_window_absent():
    d = load("Q64_POINT_SPLITTING_WINDOW.json")
    assert d["gereksinim"]["Lambda_over_Hcal_gerekli"] == 100.0
    assert d["olculen"]["Lambda_over_Hcal"] < 100.0
    assert d["pencere_var"] is False
    assert abs(d["pencere_orani"] - 0.946) < 0.005
    assert 0.0 < d["eksik_oran"] < 0.1


def test_conservation_identity_and_residual():
    d = load("Q64_CONSERVATION.json")
    w13 = [k for k in d["kimlik"] if abs(k["w"] - 1.0 / 3.0) < 1e-15][0]
    assert abs(w13["Q_K1"]) < 1e-15
    q = d["Q63_kalinti"]
    assert q["oran"] > 1.0
    assert q["ampirik_mertebe"] > 1.0
    assert abs(q["richardson"]) < q["richardson_hata"]


def test_q63_reproduction_bit_identical_with_caveat():
    d = load("Q64_Q63_REPRODUCTION.json")
    assert "BAGIMSIZ CALISTIRMA" in d["uyari"]
    rows = {r["nicelik"]: r for r in d["karsilastirma"]}
    assert rows["ren8_rho"]["rel_fark"] < 1e-6
    assert rows["c4_olculen"]["rel_fark"] < 1e-6
    cl = d["cL_fit"]["psi2"]["cL"]
    an = d["cL_fit"]["psi2_analitik"]
    assert abs(cl / an - 1.0) > 5e-4


def test_backreaction_chain_broken_and_disclaimer():
    d = load("Q64_BACKREACTION.json")
    durum = [z["durum"] for z in d["zincir"]]
    assert any("KURULMADI" in s for s in durum)
    assert "KANITI DEGILDIR" in d["uyari"]


def test_final_report_has_all_xiv_fields():
    txt = open(os.path.join(PKG, "TR-00_FINAL_RAPOR.md"), encoding="utf-8").read()
    for key in ("BILIMSEL SONUCLAR", "DALLANMA GUNLUGU", "MUHENDISLIK",
                "TAMAMLANANLAR", "KALANLAR", "Q65"):
        assert key in txt.upper(), key
    assert "RG_CONDITIONALLY_CLOSED" in txt
