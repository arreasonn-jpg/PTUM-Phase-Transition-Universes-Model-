#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q63 testleri: yalnizca standart kutuphane (CI'da numpy/scipy YOK).

Gruplar:
  A) YAPISAL/PROVENANCE (dosya, manifest, ASCII, rapor sayisi, matris kumesi)
  B) FIZIK (analitik Hadamard katsayilari, UV ussu, Q61 ussu, sema aileleri,
     noktasal ayirma esikleri, korunum merdiveni, geri tepme yayilimi)

Fizik kontrolleri kanit JSON'larindan okunur; toleranslar kampanyada kullanilan
esiklerin AYNISIDIR. Motor calistirilmaz.
"""

import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "validation",
                   "v2.7.32_q63_renormalization_conditions_semiclassical_closure")
EVID = os.path.join(PKG, "evidence")
CODE = os.path.join(PKG, "code")
ENGINE = os.path.join(CODE, "ptum_q63_semiclassical_closure.py")
REPORT_GEN = os.path.join(CODE, "make_reports.py")

ALLOWED_MATRIX = ["KAPANDI", "KOSULLU_KAPANDI", "KISMI", "KURULMADI", "HESAPLANAMAZ"]
ALLOWED_VERDICT = ["CANONICALLY_CLOSED", "CONDITIONALLY_CLOSED", "PARTIALLY_CLOSED",
                   "NOT_ESTABLISHED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"]
REPORT_FILES = ["TR-00_FINAL_RAPOR.md", "TR-01_YONETICI_OZET.md", "TR-02_KANONIK_KOSULLAR.md",
                "TR-03_HADAMARD_DURUM.md", "TR-04_NOKTASAL_AYIRMA.md",
                "TR-05_ADIYABATIK_NOKTASAL.md", "TR-06_PSI2_REN.md",
                "TR-07_RHO_REN.md", "TR-08_P_REN.md", "TR-09_UV_YAKINSAMA.md",
                "TR-10_KORUNUM.md", "TR-11_PHI_KAYNAGI_GERI_TEPME.md",
                "TR-12_KOSULLU_SONUCLAR.md", "TR-13_DALLANMA_GUNLUGU.md",
                "TR-14_MUHENDISLIK_PROVENANCE.md", "TR-15_KALANLAR_Q64.md",
                "TR-16_KONTROL_TABLOSU.md", "TR-17_ALTERNATIF_YONTEM_PROTOKOLU.md"]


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


def num(d, *keys, default=None):
    cur = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


# --------------------------------------------------------------- grup A
def test_a01_package_dirs():
    for sub in ("code", "evidence"):
        assert os.path.isdir(os.path.join(PKG, sub))


def test_a02_engine_and_report_generator_exist():
    assert os.path.isfile(ENGINE)
    assert os.path.isfile(REPORT_GEN)


def test_a03_evidence_files_exist():
    names = ["Q63_PROVENANCE.json", "Q63_CORE_VERIFICATION.json",
             "Q63_Q61_EXPONENT_STUDY.json", "Q63_CANONICAL_CONDITIONS.json",
             "Q63_SCHEME_FAMILIES.json", "Q63_POINT_SPLIT.json",
             "Q63_STATE_FAMILIES.json", "Q63_OBSERVABLES.json",
             "Q63_CONSERVATION.json", "Q63_BACKREACTION.json",
             "Q63_CLOSURE_MATRIX.json", "Q63_CHECKS.json", "Q63_SUMMARY.json",
             "Q63_LEGACY_Q61_REPRODUCTION.json"]
    for n in names:
        assert os.path.isfile(os.path.join(EVID, n)), n


def test_a04_reports_exist():
    for n in REPORT_FILES:
        assert os.path.isfile(os.path.join(PKG, n)), n


def test_a05_manifest_matches_files():
    man = load("../Q63_MANIFEST.json") if False else None
    p = os.path.join(PKG, "Q63_MANIFEST.json")
    assert os.path.isfile(p)
    with open(p, encoding="utf-8") as fh:
        man = json.load(fh)
    for row in man["files"]:
        fp = os.path.join(PKG, row["path"])
        assert os.path.isfile(fp), row["path"]
        assert sha256(fp) == row["sha256"], row["path"]


def test_a06_sums_file_consistent():
    with open(os.path.join(PKG, "SHA256SUMS"), encoding="utf-8") as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    assert len(lines) >= 20
    for ln in lines:
        h, rel = ln.split()[0], ln.split()[1]
        fp = os.path.join(PKG, rel)
        assert os.path.isfile(fp), rel
        assert sha256(fp) == h, rel


def test_a07_manifest_excludes_itself():
    with open(os.path.join(PKG, "Q63_MANIFEST.json"), encoding="utf-8") as fh:
        man = json.load(fh)
    paths = [r["path"] for r in man["files"]]
    assert "SHA256SUMS" not in paths
    assert "Q63_MANIFEST.json" not in paths
    assert any(p.endswith("ptum_q63_semiclassical_closure.py") for p in paths)


def test_a08_sources_ascii():
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for f in files:
            if not f.endswith((".py", ".md", ".json")):
                continue
            if f == "SHA256SUMS":
                continue
            try:
                read(os.path.join(root, f)).encode("ascii")
            except UnicodeDecodeError:
                raise AssertionError(os.path.join(root, f))


def test_a09_schema_tag():
    assert load("Q63_SUMMARY.json")["schema"] == "ptum.q63/v1.0"


def test_a10_summary_keys():
    s = load("Q63_SUMMARY.json")
    for k in ("genel_karar", "kosullar", "kapanis_matrisi", "anahtar_sayilar",
              "checks_total", "checks_passed", "yasak_iddialar", "git_head"):
        assert k in s, k


def test_a11_matrix_nine_rows():
    m = load("Q63_CLOSURE_MATRIX.json")
    assert len(m["matris"]) == 9


def test_a12_matrix_values_allowed():
    m = load("Q63_CLOSURE_MATRIX.json")
    for row in m["matris"]:
        assert row["deger"] in ALLOWED_MATRIX, row
        assert row["gerekce"]
        assert row["kanit"]


def test_a13_verdict_allowed():
    m = load("Q63_CLOSURE_MATRIX.json")
    assert m["genel_karar"] in ALLOWED_VERDICT
    assert m["gerekce"]


def test_a14_forbidden_claims_all_false():
    s = load("Q63_SUMMARY.json")
    assert s["yasak_iddialar"]
    for k, v in s["yasak_iddialar"].items():
        assert v is False, k


def test_a15_branching_log_covers_nodes():
    txt = read(os.path.join(PKG, "TR-13_DALLANMA_GUNLUGU.md"))
    for i in range(9):
        assert ("S%d " % i) in txt or ("S%d\n" % i) in txt, i
    for k in ("Baslangic kosulu", "Secilen dal", "Elenen dallar",
              "Basarisiz islemler", "Alternatif yontemler", "Kanit referansi"):
        assert k in txt, k


def test_a16_point_split_report_states_failure():
    txt = read(os.path.join(PKG, "TR-04_NOKTASAL_AYIRMA.md"))
    assert "KURULMADI" in txt
    assert "noktasal ayirma TAM olarak yapilmistir denemez" in txt


def test_a17_final_report_fields():
    txt = read(os.path.join(PKG, "TR-01_YONETICI_OZET.md"))
    for k in ("Genel karar", "Kapanis matrisi", "Yasak iddialar"):
        assert k in txt, k


def test_a18_q64_bottleneck_present():
    txt = read(os.path.join(PKG, "TR-15_KALANLAR_Q64.md"))
    assert "Q64 icin tek dar bogaz" in txt
    assert "mu_R" in txt


def test_a19_provenance_tex_hash():
    p = load("Q63_PROVENANCE.json")
    assert p["main_tex_sha256_prefix"][:16] == "0d326d5ed388a3bd"
    assert p["manifest_ozet"]["uyusmazlik"] == 0
    assert p["manifest_ozet"]["eksik"] == 0


def test_a20_legacy_reproduction_recorded():
    leg = load("Q63_LEGACY_Q61_REPRODUCTION.json")
    assert leg["birebir_ayni"] is True


def test_a21_check_count_matches_summary():
    s = load("Q63_SUMMARY.json")
    c = load("Q63_CHECKS.json")
    assert s["checks_total"] == len(c["checks"])
    assert s["checks_passed"] == sum(1 for x in c["checks"] if x["passed"])
    assert s["checks_total"] >= 45


def test_a22_no_prior_engine_import():
    src = read(ENGINE)
    for ln in src.splitlines():
        if ln.startswith(("import ", "from ")):
            assert "ptum_q" not in ln
            assert "validation" not in ln


# --------------------------------------------------------------- grup B
def test_b01_c4_analytic():
    core = load("Q63_CORE_VERIFICATION.json")
    r = num(core, "bare_katsayi", "c4_olculen")
    a = num(core, "bare_katsayi", "c4_analitik")
    assert abs(r / a - 1.0) < 5e-3


def test_b02_c2_psi2_analytic():
    core = load("Q63_CORE_VERIFICATION.json")
    r = num(core, "bare_katsayi", "c2psi2_olculen")
    a = num(core, "bare_katsayi", "c2psi2_analitik")
    assert abs(r / a - 1.0) < 2e-2


def test_b03_ren8_matches_q62():
    s = load("Q63_SUMMARY.json")
    kn = s["anahtar_sayilar"]
    assert abs(kn["ren8_rho"] / kn["ren8_rho_Q62"] - 1.0) < 0.15


def test_b04_order6_vs_order8_converged():
    core = load("Q63_CORE_VERIFICATION.json")
    row = core["tablo"][-1]
    assert abs(row["ren6_rho"] / row["ren8_rho"] - 1.0) < 5e-3


def test_b05_order8_exponent_small():
    s = load("Q63_SUMMARY.json")
    assert abs(s["anahtar_sayilar"]["mertebe_egimleri_8192"]["o8"]) < 0.02


def test_b06_q61_like_exponent_positive():
    s = load("Q63_SUMMARY.json")
    assert s["anahtar_sayilar"]["Q61_benzeri_ussu"] > 0.05


def test_b07_precision_alone_not_enough():
    st = load("Q63_Q61_EXPONENT_STUDY.json")
    f = st["faktor_2x2"]
    base = f["Q61_BENZERI"]["ust_egim"]
    prec = f["SADECE_HASSASIYET"]["ust_egim"]
    assert abs(prec - base) < 0.05 * abs(base)


def test_b08_resolution_alone_suffices():
    st = load("Q63_Q61_EXPONENT_STUDY.json")
    assert abs(st["faktor_2x2"]["SADECE_COZUNURLUK"]["ust_egim"]) < 0.05


def test_b09_both_fixes_zero_exponent():
    st = load("Q63_Q61_EXPONENT_STUDY.json")
    assert abs(st["faktor_2x2"]["HER_IKISI"]["ust_egim"]) < 0.05


def test_b10_legacy_exponent_bit_exact():
    leg = load("Q63_LEGACY_Q61_REPRODUCTION.json")
    assert leg["ussu_q61"] == 1.7943307602844807


def test_b11_canonical_inputs_ten():
    c = load("Q63_CANONICAL_CONDITIONS.json")
    assert len(c["girdiler"]) == 10
    ids = [g["id"] for g in c["girdiler"]]
    assert len(set(ids)) == 10


def test_b12_mu_r_undefined():
    c = load("Q63_CANONICAL_CONDITIONS.json")
    k07 = [g for g in c["girdiler"] if g["id"] == "K07"][0]
    assert k07["durum"] in ("KAPSAM_DISI", "TANIMSIZ")
    assert k07["main_tex_satirlari"]


def test_b13_scheme_families_three():
    s = load("Q63_SCHEME_FAMILIES.json")
    assert [f["id"] for f in s["aileler"]] == ["R1", "R2", "R3"]


def test_b14_cL_psi2_analytic():
    s = load("Q63_SCHEME_FAMILIES.json")
    lk = s["log_katsayilari"]
    assert abs(lk["psi2_fit"]["tam5"]["cL"] / lk["psi2_analitik"] - 1.0) < 0.25


def test_b15_cL_psi2_stable():
    s = load("Q63_SCHEME_FAMILIES.json")
    sp = s["log_katsayilari"]["psi2_spread"]
    assert max(sp) / min(sp) - 1.0 < 0.05


def test_b16_scheme_spread_psi2_dominates():
    s = load("Q63_SCHEME_FAMILIES.json")
    assert s["fark"]["psi2_rel"] > 1.0


def test_b17_scheme_spread_rho_dominates():
    s = load("Q63_SCHEME_FAMILIES.json")
    assert s["fark"]["rho_rel"] > 1.0


def test_b18_order_family_converged():
    s = load("Q63_SCHEME_FAMILIES.json")
    of = s["mertebe_ailesi_rho"]
    assert abs(float(of["6"]) / float(of["8"]) - 1.0) < 0.01


def test_b19_point_split_normalisation():
    p = load("Q63_POINT_SPLIT.json")
    co = p["coinc_normalleme"]
    ref = p["ciplak_referans"]
    assert abs(co["S1"] / ref["psi2"] - 1.0) < 1e-8
    assert abs(co["rho"] / ref["rho"] - 1.0) < 1e-8
    assert abs(co["p"] / ref["p"] - 1.0) < 1e-8


def test_b20_point_split_dynamic_range_insufficient():
    p = load("Q63_POINT_SPLIT.json")
    assert p["dinamik_aralik"] < 10.0
    assert p["sonuc"] == "LIMIT_KURULMADI"


def test_b21_point_split_local_coeff_unstable():
    p = load("Q63_POINT_SPLIT.json")
    y = p["yerel_ozet"]
    assert abs(y["1_over_r2_yayilim"]) > abs(y["1_over_r2_medyan"])


def test_b22_point_split_regulator_not_independent():
    p = load("Q63_POINT_SPLIT.json")
    assert p["regulator_bagimsizligi"]["S1"] > 0.10


def test_b23_lambda2_coefficient_canonical():
    s = load("Q63_STATE_FAMILIES.json")
    assert abs(s["lambda2_katsayi"]["B0_orani"] - 1.0) < 0.05


def test_b24_non_hadamard_breaks_lambda2():
    s = load("Q63_STATE_FAMILIES.json")
    assert abs(s["lambda2_katsayi"]["B4_orani"] - 1.0) > 0.10


def test_b25_observables_finite_and_n_dependent():
    o = load("Q63_OBSERVABLES.json")
    g = o["goreli_degisim"]
    assert max(g["rho"], g["p"], g["psi2"]) > 0.05
    for row in o["satirlar"].values():
        assert row["o8"]["rho"] == row["o8"]["rho"]


def test_b26_conservation_order4_truncation_dominates():
    c = load("Q63_CONSERVATION.json")
    r4 = abs(c["residual"]["4"]["richardson"])
    r8 = abs(c["residual"]["8"]["richardson"])
    assert r4 > 10.0 * r8


def test_b27_conservation_not_resolvable():
    c = load("Q63_CONSERVATION.json")
    assert c["Lambda_egimi"] is not None
    assert abs(c["Lambda_egimi"]) < 0.5
    assert c["residual_Lambda_lo"]["residual"] != 0.0
    fd = c["residual"]["8"]["fd_uncertainty"]
    r = abs(c["residual"]["8"]["richardson"])
    assert fd > 0.2 * r


def test_b28_conservation_phi_term_null():
    c = load("Q63_CONSERVATION.json")
    assert c["bilesenler"]["phi_degisimi"] is None


def test_b29_backreaction_scheme_spread():
    b = load("Q63_BACKREACTION.json")
    assert b["sema_yayilimi"] > 10.0


def test_b30_verdict_differs_from_q62():
    s = load("Q63_SUMMARY.json")
    m = load("Q63_CLOSURE_MATRIX.json")
    assert m["genel_karar"] != m["q62_karari"]
    assert s["genel_karar"] == m["genel_karar"]


def test_b31_hadamard_families_agree():
    s = load("Q63_STATE_FAMILIES.json")
    h = s["hadamard_aileleri"]
    b0 = h["B0_ADIABATIC_1"]["psi2_ren8"]
    b2 = h["B2_ADIABATIC_2"]["psi2_ren8"]
    assert abs(b0 / b2 - 1.0) < 1e-6


def test_b32_q61_exponent_study_classification():
    st = load("Q63_Q61_EXPONENT_STUDY.json")
    assert st["sinif"] == "NOT_A_STABLE_ASYMPTOTIC_EXPONENT"


def test_b33_rnd_not_used_in_matrix():
    m = load("Q63_CLOSURE_MATRIX.json")
    for row in m["matris"]:
        assert isinstance(row["no"], int)
        assert row["kanit"].strip()


def test_b34_report_count():
    n = [f for f in os.listdir(PKG) if f.startswith("TR-") and f.endswith(".md")]
    assert len(n) >= 15


def test_b35_engine_has_required_sections():
    src = read(ENGINE)
    for tag in ("S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"):
        assert ("== %s" % tag) in src, tag
