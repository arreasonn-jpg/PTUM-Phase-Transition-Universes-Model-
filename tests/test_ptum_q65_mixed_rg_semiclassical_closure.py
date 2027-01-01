#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q65 paketi icin bagimsiz yapisal + fiziksel testler.

Yalnizca stdlib; motor YENIDEN CALISTIRILMAZ. Testler, yayimlanmis
evidence/*.json ve rapor dosyalarini okur (bagimsiz dogrulama).
"""
import hashlib
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "validation", "v2.7.34_q65_mixed_rg_semiclassical_closure")
EVID = os.path.join(PKG, "evidence")
PI = math.pi


def J(name):
    with open(os.path.join(EVID, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


E = {f: None for f in sorted(os.listdir(EVID)) if f.endswith(".json")} if os.path.isdir(EVID) else {}


# ------------------------------------------------------------ Grup A (yapisal)
def test_paket_dizini_var():
    assert os.path.isdir(PKG)


def test_on_yedi_rapor_var():
    raporlar = [f for f in os.listdir(PKG) if f.startswith("TR-") and f.endswith(".md")]
    assert len(raporlar) == 17, sorted(raporlar)
    for i in range(17):
        assert any(f.startswith("TR-%02d_" % i) for f in raporlar), i


def test_readme_var():
    p = os.path.join(PKG, "README.md")
    assert os.path.isfile(p)
    txt = open(p, encoding="utf-8").read()
    assert "b_alpha" in txt and "1.281" in txt


def test_evidence_onbes_json_ve_sema():
    assert len(E) == 15, sorted(E)
    for f in E:
        d = J(f)
        assert d.get("schema") == "ptum.q65/v1.0", f


def test_kontroller_57_57():
    c = J("Q65_CHECKS.json")
    assert c["toplam"] == 57
    assert c["gecen"] == 57
    assert c["kalan"] == 0
    assert len(c["kontroller"]) == 57
    assert all(x["passed"] for x in c["kontroller"])


def test_main_tex_degismedi():
    p = J("Q65_PROVENANCE.json")
    assert p["main_tex_prefix"] == "0d326d5ed388a3bd"
    assert p["main_tex_sha256"].startswith("0d326d5ed388a3bd")


def test_onceki_paket_manifestleri_tam():
    p = J("Q65_PROVENANCE.json")
    oz = p["manifest_ozet"]
    assert oz["uyusmazlik"] == 0 and oz["eksik"] == 0
    assert oz["paket"] == 7
    assert oz["ok"] >= 200


def test_manifest_kendini_disliyor_ve_hashler_tutarli():
    m = json.load(open(os.path.join(PKG, "Q65_MANIFEST.json"), encoding="utf-8"))
    yollar = [d["path"] for d in m["dosyalar"]]
    assert "Q65_MANIFEST.json" not in yollar
    assert "SHA256SUMS" not in yollar
    assert m["dosya_sayisi"] == len(yollar) >= 33
    for d in m["dosyalar"]:
        p = os.path.join(PKG, d["path"])
        assert os.path.isfile(p), d["path"]
        assert sha256(p) == d["sha256"], d["path"]
        assert os.path.getsize(p) == d["bytes"], d["path"]


def test_sha256sums_satirlari_dogru():
    n = 0
    for ln in open(os.path.join(PKG, "SHA256SUMS"), encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        h, rel = ln.split("  ", 1)
        p = os.path.join(PKG, rel)
        assert os.path.isfile(p), rel
        assert sha256(p) == h, rel
        n += 1
    assert n >= 33


def test_raporlar_saf_ascii():
    for f in os.listdir(PKG):
        if f.endswith(".md"):
            txt = open(os.path.join(PKG, f), encoding="utf-8").read()
            assert all(ord(c) < 128 for c in txt), f


def test_motor_q64_import_etmiyor():
    src = open(os.path.join(PKG, "code", "ptum_q65_mixed_rg.py"), encoding="utf-8").read()
    for ln in src.splitlines():
        if ln.startswith(("import ", "from ")):
            assert "ptum_q" not in ln, ln
            assert "validation" not in ln, ln


def test_gate_durumlari_degismedi():
    g = J("Q65_DECISION_MATRIX.json")["gate_durumu"]
    assert g["Gate 5"] == "NOT MET"
    assert g["Gate 6"] == "NOT MET"
    assert g["Gate 8"] == "PARTIAL"
    assert g["Gate 9"] == "NOT MET"
    assert g["Stage-5"] == "CLOSED"
    assert g["P01"] == "NOT STARTED"


def test_karar_matrisi_on_iki_satir_ve_farkli_durumlar():
    m = J("Q65_DECISION_MATRIX.json")
    assert len(m["matris"]) == 12
    assert len({r["durum"] for r in m["matris"]}) >= 4
    for r in m["matris"]:
        assert r["durum"] in ("CLOSED", "CONDITIONALLY_CLOSED", "PARTIAL",
                             "NOT_CLOSED", "NOT_COMPUTABLE", "NOT_STARTED")
        assert len(r["gerekce"]) > 20


def test_eksik_girdi_matrisi_etiketleri_koruyor():
    mi = J("Q65_MISSING_INPUTS.json")
    assert len(mi["girdiler"]) == 9
    dur = " ".join(x["durum"] for x in mi["girdiler"])
    assert "NOT_SPECIFIED" in dur
    assert "NOT_COMPUTABLE" in dur
    for x in mi["girdiler"]:
        assert x["hangi_terimi_belirler"]


# ------------------------------------------------------------ Grup B (fizik)
def test_b_alpha_degeri():
    b = J("Q65_BETA_PHYSICAL.json")["betas"]["b_alpha"]
    assert abs(b / 1.281320e-17 - 1.0) < 1e-4, b


def test_b_alpha_kapali_form_tutarli():
    d = J("Q65_BETA_PHYSICAL.json")
    assert abs(d["b_alpha_uzerinden_alpha"] / 7.389414e-13 - 1.0) < 1e-4
    assert "lambda_psi" in d["b_alpha_kapali_form"]


def test_b_alpha_lambda_psi_duyarsiz():
    d = J("Q65_BETA_PHYSICAL.json")
    vals = [r["b_alpha_mp50"] for r in d["lambda_psi_duyarliligi"]]
    assert len(vals) == 4
    yayilim = (max(vals) - min(vals)) / abs(vals[0])
    assert yayilim < 1e-25, yayilim


def test_q64_degeri_beta_degil():
    d = J("Q65_BETA_PHYSICAL.json")["Q64_karsilastirma"]
    assert d["oran"] > 1e11
    assert abs(d["Q64_b_alpha"] - 6.1129e-06) < 1e-9


def test_q64_yontemi_mu_ile_degisiyor():
    t = J("Q65_BETA_PHYSICAL.json")["Q64_yontemi_mu_taramasi"]
    vals = [v["b_alpha"] for v in t.values()]
    assert len(vals) == 5
    assert (max(vals) - min(vals)) / min(vals) > 1.0
    assert min(vals) > 0.0 and max(vals) < 1e-3


def test_vakum_betasi_formulu():
    d = J("Q65_BETA_PHYSICAL.json")
    m2p = d["girdiler"]["m_Phi^2"]
    m2s = d["girdiler"]["m_psi^2"]
    beklenen = (m2p ** 2 + m2s ** 2) / (32 * PI ** 2)
    assert abs(d["betas"]["b_V0"] / beklenen - 1.0) < 1e-12


def test_b_h_formulu_ve_pozitif():
    d = J("Q65_BETA_PHYSICAL.json")
    g = d["girdiler"]
    h, lp, ls = g["h"], g["lambda_Phi_eff"], g["lambda_psi"]
    beklenen = h * (2 * h + 3 * lp + 3 * ls) / (8 * PI ** 2)
    assert abs(d["betas"]["b_h"] / beklenen - 1.0) < 1e-12
    assert d["betas"]["b_h"] > 0.0


def test_tek_alan_limiti_literatur():
    c = J("Q65_CHECKS.json")
    k = [x for x in c["kontroller"] if x["id"] == "Q65_C23"][0]
    assert k["passed"]
    sym = J("Q65_RG_SYSTEM.json")["betas_sembolik"]["b_lP"]
    assert "36*lP**2" in sym


def test_rg_sistemi_bes_beta():
    d = J("Q65_RG_SYSTEM.json")
    for k in ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h"):
        assert k in d["betas_sembolik"], k
    assert d["gamma"]["deger"] == 0.0
    for r in d["cok_noktali_test"]:
        assert r["F_yayilimi"] < 1e-12


def test_nokta_ayirma_penceresi_yok():
    d = J("Q65_POINT_SPLITTING.json")
    assert abs(d["Lambda_over_Hcal"] - 94.5919) < 1e-3
    assert d["pencere_var_mi"] is False
    assert abs(d["eksik_yuzde"] - 5.40) < 0.01
    assert abs(d["Q63_dinamik_aralik"] - 0.945919) < 1e-6
    assert "KANITLANMADI" in d["Dal_A"]["gercek_sigma_to_0_limiti"]


def test_korunum_toplama_ve_sektor_ayrimi():
    d = J("Q65_CONSERVATION.json")
    assert d["ROC_kimlikleri"]["toplam"] == "0"
    assert d["ROC_kimlikleri"]["sektor_toplami"] != "0"
    assert "Phi(t)**2*psi(t)" in d["ROC_kimlikleri"]["ROC_psi_on_shell"]
    assert "CPT" in d["korunum"]["vakum_katkisi"]


def test_vakum_kosulu_belirtilmemis():
    d = J("Q65_VACUUM_CONDITION.json")
    assert d["karar"] == "FINITE_CONDITION_NOT_SPECIFIED"
    assert d["cevap_1"].startswith("HAYIR")
    for tag in ("R1", "R2", "R3"):
        assert d[tag]["kosul"]
    assert d["olcek_etkisi"]["basinc_ve_rho_ZIT_isaretli_oynar"] is True


def test_geri_tepme_ilk_halka_kirik():
    d = J("Q65_BACKREACTION.json")
    assert d["ilk_kirik_halka"] == 1
    assert d["halkalar"][0]["durum"] == "KIRIK"
    for h in d["halkalar"][1:]:
        assert h["durum"] == "KURULMADI"
    assert 0.0 < d["kucukluk"]["rho_psi_over_rho_Phi_log_dahil"] < 1e-13
    assert "EVRENSEL" in d["Dal_C"]


def test_iki_ilmek_hazir_degil():
    d = J("Q65_TWO_LOOP.json")
    assert d["karar"] == "TWO_LOOP_NOT_READY"
    assert len(d["siniflar"]) == 4


def test_rg_akisi_makul():
    d = J("Q65_RG_RUNNING.json")
    assert len(d["tablo"]) == 4
    ls0 = d["tablo"][0]["lambda_psi"]
    ls1 = d["tablo"][-1]["lambda_psi"]
    assert 0.0 < ls0 < ls1 < 10.0
    assert 0.0 < d["alpha_sayisal_kayma"] < 1e-9


def test_genel_karar_ve_kapali_liste():
    d = J("Q65_DECISION_MATRIX.json")
    assert d["genel_karar"] == "RG_CLOSED_VACUUM_OPEN"
    assert d["kapali_sayisi"] == len(d["kapanan"]) + len(d["kosullu"]) == 5
    assert len(d["kapanmayan"]) + len(d["kismi"]) + d["kapali_sayisi"] == d["toplam"]
    assert d["kapanan"] == ["M01", "M02", "M03", "M05"]
    assert "M12" in d["kapanmayan"]


def test_dejenerasyon_kaydi():
    d = J("Q65_Q64_RECHECK.json")
    deg = d["dejenerasyon"]
    assert len(deg["c_degerleri"]) == 3
    assert max(deg["alan_bagimliligi"]) < 1e-6
    assert "4c" in deg["aile"]


def test_q64_artiklari_yeniden_uretim():
    d = J("Q65_Q64_RECHECK.json")["karisik_artiklar"]
    assert abs(d["tek"]["artik_rel"] / 2.980e-02 - 1.0) < 1e-2
    assert abs(d["iki"]["artik_rel"] / 3.670e-03 - 1.0) < 1e-2
    assert abs(d["iki"]["katsayi"][1] / 6.1129e-06 - 1.0) < 1e-3
