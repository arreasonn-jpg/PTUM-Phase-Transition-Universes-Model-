#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q67 paketi icin bagimsiz yapisal + fiziksel testler.

Yalnizca stdlib; motor YENIDEN CALISTIRILMAZ (S5 entegrasyonu ~2 dakika).
Testler yayimlanmis evidence/*.json, raporlar ve SHA256 manifestlerini okur.
"""
import glob
import hashlib
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "validation", "v2.7.36_q67_full_manuscript_scientific_stress_test")
EVID = os.path.join(PKG, "evidence")
PI = math.pi


def J(name):
    with open(os.path.join(EVID, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def T(name):
    with open(os.path.join(PKG, name), "r", encoding="utf-8") as fh:
        return fh.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


CHK = J("Q67_CHECKS.json")["kontroller"]
SUM = J("Q67_SUMMARY.json")
SEMI = J("Q67_SEMICLASSICAL_BACKREACTION.json")
CLOS = J("Q67_SEMICLASSICAL_CLOSURE.json")
MS = J("Q67_MUKHANOV_SAKSI.json")
OBS = J("Q67_OBSERVATIONAL.json")
ERR = J("Q67_ERROR_REGISTER.json")
MAT = J("Q67_MATURITY_MATRIX.json")
DEP = J("Q67_DEPENDENCY_GRAPH.json")
ROAD = J("Q67_ROADMAP.json")
DIF = J("Q67_PROPOSED_DIFF.json")


# ------------------------------------------------------------ A. yapisal
def test_paket_dizini_var():
    assert os.path.isdir(PKG) and os.path.isdir(EVID)
    assert os.path.isdir(os.path.join(PKG, "code"))


def test_onalti_rapor_uretildi():
    md = sorted(glob.glob(os.path.join(PKG, "TR-*.md")))
    assert len(md) == 16, md


def test_readme_var():
    assert "KISMI DOGRULAMA" in T("README.md")


def test_sha256sums_tutuyor():
    lines = [l for l in T("SHA256SUMS").splitlines() if l.strip()]
    assert len(lines) >= 30
    for ln in lines:
        h, rel = ln.split("  ", 1)
        assert sha256(os.path.join(PKG, rel)) == h, rel


def test_manifest_kendini_disar():
    man = json.load(open(os.path.join(PKG, "Q67_MANIFEST.json"), encoding="utf-8"))
    yollar = [d["yol"] for d in man["dosyalar"]]
    assert "Q67_MANIFEST.json" not in yollar
    assert "SHA256SUMS" in yollar
    assert man["hukum"] == SUM["hukum"]


def test_motor_ascii():
    src = open(os.path.join(PKG, "code", "ptum_q67_manuscript_audit.py"), encoding="utf-8").read()
    assert not [c for c in src if ord(c) > 127]


def test_raporlar_ascii():
    for f in glob.glob(os.path.join(PKG, "TR-*.md")):
        txt = open(f, encoding="utf-8").read()
        assert not [c for c in txt if ord(c) > 127], f


def test_motor_onceki_motorlari_import_etmez():
    src = open(os.path.join(PKG, "code", "ptum_q67_manuscript_audit.py"), encoding="utf-8").read()
    for bad in ("ptum_q66", "ptum_q65", "ptum_q57", "from ptum_q"):
        assert bad not in src


# ------------------------------------------------------------ B. kontroller
def test_kontroller_hepsi_gecer():
    failed = [c["id"] for c in CHK if not c["passed"]]
    assert not failed, failed


def test_kontrol_sayisi():
    assert len(CHK) == SUM["kontroller"]["toplam"] >= 80


def test_bolum_kapsamasi():
    ids = {c["id"] for c in CHK}
    for pref in ("Q67_C", "Q67_M", "Q67_S3", "Q67_S4", "Q67_S5", "Q67_S6", "Q67_S7",
                 "Q67_S8", "Q67_S9", "Q67_S10", "Q67_S11", "Q67_S12", "Q67_S13"):
        assert any(i.startswith(pref) for i in ids), pref


def test_hukum_ve_guven():
    assert SUM["hukum"] == "KISMI DOGRULAMA"
    assert SUM["guven"].startswith("YUKSEK")


# ------------------------------------------------------------ C. exact background
def test_sekiz_satir_var():
    assert len(SEMI["exact_background"]) == 8


def test_x_end_phi_c():
    x_end = SEMI["exact_background"]["0.02"]["x_end_MPl"]
    assert abs(x_end / 0.986228 - 1) < 5e-3


def test_n_end_60():
    for lam, r in SEMI["exact_background"].items():
        assert abs(r["N_end"] / 60.0 - 1) < 0.01, lam


def test_phi_star_tablo():
    for lam, r in SEMI["exact_background"].items():
        assert abs(r["obs"]["x"] / r["table"]["Phi_star"] - 1) < 1e-3, lam


def test_epsilon_tablo():
    for lam, r in SEMI["exact_background"].items():
        assert abs(r["obs"]["epsH"] / r["table"]["eps1_star"] - 1) < 0.03, lam


def test_ns_hf_tablo():
    for lam, r in SEMI["exact_background"].items():
        assert abs(r["obs"]["ns_HF"] - r["table"]["ns_HF"]) < 1e-3, lam


def test_r_tablo():
    for lam, r in SEMI["exact_background"].items():
        assert abs(r["obs"]["r_HF"] / r["table"]["r_HF"] - 1) < 0.02, lam


def test_hf_sr_farki_5e4():
    d = [abs(r["sapma"]["dns_HF_minus_SR"]) for r in SEMI["exact_background"].values()]
    assert min(d) > 2e-4 and max(d) < 1.2e-3, d


def test_otonom_dogrudan_uyum():
    d = SEMI["otonom_vs_dogrudan"]
    assert abs(d["dx"]) < 5e-2 and abs(d["dX"]) < 5e-2


def test_defect_blok():
    b = SEMI["defect_block"]
    assert abs(b["H_dom"] / 5.30e2 - 1) < 0.01
    assert abs(b["sigma_wall"] / 9.43e39 - 1) < 0.01
    assert abs(b["A_crit"] / 2.10e-26 - 1) < 0.03


def test_cozucu_yakinsama():
    xs = [c["x_end"] for c in SEMI["cozucu_yakinsama"] if "x_end" in c]
    assert len(xs) >= 8 and max(xs) - min(xs) < 5e-3


# ------------------------------------------------------------ D. yari-klasik
def test_scale_bandi():
    q = [s["V0_quarter_GeV"] for s in CLOS["satirlar"].values()]
    assert min(q) > 2e15 and max(q) < 1.3e16


def test_eft_hiyerarsisi():
    for s in CLOS["satirlar"].values():
        assert s["H_over_MPl"] < 1e-4 and s["V0_over_MPl4"] < 1e-6


def test_cw_geri_tepme():
    assert max(s["V_CW_over_V"] for s in CLOS["satirlar"].values()) < 1e-6


def test_psi_adyabatik():
    assert min(s["m_eff_over_H"] for s in CLOS["satirlar"].values()) > 1.0


def test_alpha_tutarliligi():
    a = CLOS["alpha_psi"]
    assert abs(a - (1e16 / (0.986228 * 2.435e18)) ** 2) / a < 1e-6


# ------------------------------------------------------------ E. Mukhanov-Sasaki
def test_ms_tilt_farki():
    d = [r["diff_pivot"] for r in MS["ms_taramasi"].values()]
    assert min(d) > 1.5e-4 and max(d) < 9e-4, d


def test_ms_alpha():
    for r in MS["ms_taramasi"].values():
        assert -9e-4 < r["alpha"] < -5e-4


def test_ms_genlik():
    for r in MS["ms_taramasi"].values():
        assert 0.9 < r["P_piv"] / 2.1e-9 < 1.2


def test_ms_donma():
    assert max(r["frozen"] for r in MS["ms_taramasi"].values()) < 1e-5


def test_ms_json_karsilastirma():
    for r in MS["ms_taramasi"].values():
        if r.get("json"):
            assert abs(r["diff_pivot"] - r["json"]["diff"]) < 2e-4


def test_zpp_z_formulu():
    assert max(MS["zpp_z_sapmasi"]) < 1e-4


# ------------------------------------------------------------ F. gozlem
def test_planck_sigma():
    for s in OBS["satirlar"]:
        assert abs(s["sigma_planck"]) < 2.5


def test_r_siniri():
    assert max(s["r"] for s in OBS["satirlar"]) < OBS["bk18_r"]


def test_entropi():
    assert abs(OBS["entropi"]["s0_cm^-3"] / 2.9e3 - 1) < 0.05
    assert 1e87 < OBS["entropi"]["S_total"] < 1e89


def test_de_taramasi():
    d = OBS["de_taramasi"]
    assert abs(d["yuzde_1w_001"] - 89.6) < 2.0
    assert abs(d["yuzde_1w_005"] - 95.1) < 2.0


# ------------------------------------------------------------ G. kayit / olgunluk
def test_hata_defteri():
    kayit = ERR["kayitlar"]
    assert len(kayit) >= 10
    assert not [k for k in kayit if k["onem"] == "major"]


def test_her_kayit_kanitli():
    for k in ERR["kayitlar"]:
        assert k["kanit"]


def test_olgunluk_matrisi():
    assert len(MAT["alanlar"]) == 21
    for f in MAT["alanlar"]:
        for d in ("D1", "D2", "D3", "D4"):
            assert 0 <= f[d] <= 3
    assert 0.3 < MAT["toplam"] / float(MAT["maksimum"]) < 0.8


def test_bagimlilik_zincirleri():
    assert len(DEP["zincirler"]) == 7
    assert sum(1 for c in DEP["zincirler"] if c["durum"] == "FAIL") == 1


def test_karar_agaci():
    assert len(DEP["karar_agaci"]) == 4


def test_yirmi_soru():
    assert len(ROAD["sorular"]) == 20


def test_oneri_diff_uygulanmadi():
    assert DIF["main_tex_sha256_degismedi"] is True
    assert DIF["hunk_sayisi"] == 5
    main_tex = os.path.join(ROOT, "main.tex")
    if os.path.isfile(main_tex):
        prov = J("Q67_PROVENANCE.json")
        assert sha256(main_tex) == prov["main_tex_sha256"]
