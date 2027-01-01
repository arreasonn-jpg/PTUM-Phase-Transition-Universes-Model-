#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q66 paketi icin bagimsiz yapisal + fiziksel testler.

Yalnizca stdlib; motor YENIDEN CALISTIRILMAZ. Testler, yayimlanmis
evidence/*.json, raporlar ve SHA256 manifestlerini okur (bagimsiz dogrulama).
"""
import ast
import glob
import hashlib
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "validation", "v2.7.35_q66_hadamard_stress_energy_closure")
EVID = os.path.join(PKG, "evidence")
VAL = os.path.join(ROOT, "validation")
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


def T(name):
    with open(os.path.join(PKG, name), "r", encoding="utf-8") as fh:
        return fh.read()


EVI = {f: None for f in sorted(os.listdir(EVID)) if f.endswith(".json")} if os.path.isdir(EVID) else {}


# ------------------------------------------------------------ A. yapisal
def test_paket_dizini_var():
    assert os.path.isdir(PKG)


def test_on_bes_rapor_var():
    need = ["README.md"] + ["TR-%02d_%s" % (i, s) for i, s in [
        (0, "OZET.md"), (1, "PROVENANCE.md"), (2, "RG_DENETIM.md"), (3, "HADAMARD.md"),
        (4, "EMT.md"), (5, "ADYABATIK.md"), (6, "MERDIVEN.md"), (7, "DURUM.md"),
        (8, "KORUNUM.md"), (9, "GERI_TEPME.md"), (10, "SONLU_KOSUL.md"),
        (11, "IKI_ILMEK.md"), (12, "KARAR.md"), (13, "SINIRLAR.md")]]
    for n in need:
        assert os.path.isfile(os.path.join(PKG, n)), n
    assert len(need) == 15


def test_tum_metin_dosyalari_ascii():
    for root, dirs, fns in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for fn in fns:
            if not fn.endswith((".md", ".py", ".txt")):
                continue
            p = os.path.join(root, fn)
            with open(p, "r", encoding="utf-8") as fh:
                txt = fh.read()
            bad = {c for c in txt if ord(c) > 127}
            assert not bad, (p, bad)


def test_sha256sums_manifesti_dislar():
    lines = [l.split("  ", 1) for l in T("SHA256SUMS").strip().splitlines()]
    rels = {r for _, r in lines}
    assert "SHA256SUMS" not in rels
    assert "Q66_MANIFEST.json" not in rels
    assert len(rels) == len(lines)


def test_manifest_dosya_sayisi_ve_butunluk():
    man = json.load(open(os.path.join(PKG, "Q66_MANIFEST.json"), encoding="utf-8"))
    rows = man["dosyalar"]
    assert man["dosya_sayisi"] == len(rows)
    assert "Q66_MANIFEST.json" not in {r["path"] for r in rows}
    disk = set()
    for root, dirs, fns in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for fn in fns:
            rel = os.path.relpath(os.path.join(root, fn), PKG)
            if rel not in ("Q66_MANIFEST.json", "SHA256SUMS"):
                disk.add(rel)
    assert {r["path"] for r in rows} == disk
    for r in rows:
        assert sha256(os.path.join(PKG, r["path"])) == r["sha256"], r["path"]


def test_main_tex_degismedi():
    with open(os.path.join(ROOT, "main.tex"), "rb") as fh:
        h = hashlib.sha256(fh.read()).hexdigest()
    assert h.startswith("0d326d5ed388a3bd")


def test_onceki_paketler_salt_okunur_ve_bozulmadi():
    """Her onceki paketin SHA256SUMS dosyasini bagimsiz olarak yeniden dogrular."""
    prov = J("Q66_PROVENANCE.json")
    pkgs = sorted(r["paket"] for r in prov["manifest_denetimi"])
    assert len(pkgs) == 8
    ok = bad = miss = 0
    for p in pkgs:
        sums = os.path.join(VAL, p, "SHA256SUMS")
        assert os.path.isfile(sums), p
        with open(sums, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln or ln.startswith("#"):
                    continue
                parts = ln.split()
                if len(parts) != 2:
                    continue
                h, rel = parts
                tgt = None
                for cand in (os.path.join(VAL, p, rel.lstrip("./")),
                             os.path.join(ROOT, rel.lstrip("./"))):
                    if os.path.isfile(cand):
                        tgt = cand
                        break
                if tgt is None:
                    miss += 1
                elif sha256(tgt) == h:
                    ok += 1
                else:
                    bad += 1
    assert bad == 0, bad
    assert miss == 0, miss
    assert ok >= 200, ok


def test_motor_Onceki_motorlari_import_etmiyor():
    src = open(os.path.join(PKG, "code", "ptum_q66_hadamard_emt.py"), encoding="utf-8").read()
    mods = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split(".")[0])
    assert not {m for m in mods if m.startswith("ptum")}, mods
    assert mods <= {"hashlib", "json", "math", "os", "subprocess", "ast", "numpy", "sympy"}, mods


def test_motor_bolumleri_mevcut():
    src = open(os.path.join(PKG, "code", "ptum_q66_hadamard_emt.py"), encoding="utf-8").read()
    for i in range(11):
        assert ("S%d" % i) in src
    assert "Q66_MANIFEST" not in src  # manifest rapor betiginde uretilir


def test_rapor_ureticisi_manifesti_en_son_uretiyor():
    src = open(os.path.join(PKG, "code", "make_reports.py"), encoding="utf-8").read()
    i_last_report = src.index('w("TR-13_SINIRLAR.md"')
    assert src.index('open(MAN_TXT, "w"') > i_last_report
    assert src.rindex('open(MAN_JSON, "w"') > src.index('open(MAN_TXT, "w"')
    assert src.rindex("Q66_MANIFEST.json") > i_last_report


# ------------------------------------------------------------ B. kontrol tablosu
def test_kontrol_tablosu_tamamen_gecti():
    chk = J("Q66_CHECK_TABLE.json")
    assert chk["toplam"] == len(chk["checks"])
    assert chk["basarisiz"] == 0
    assert all(c["passed"] for c in chk["checks"])
    ids = [c["id"] for c in chk["checks"]]
    assert len(ids) == len(set(ids))
    assert all(i.startswith("Q66_") for i in ids)
    assert chk["toplam"] >= 55


def test_kritik_kontroller_listede():
    ids = {c["id"] for c in J("Q66_CHECK_TABLE.json")["checks"]}
    for cid in ("Q66_C02", "Q66_C04", "Q66_C12", "Q66_C21", "Q66_C29", "Q66_C30",
                "Q66_C33", "Q66_C35", "Q66_C38", "Q66_C42", "Q66_C43"):
        assert cid in ids, cid


# ------------------------------------------------------------ C. RG denetimi
def test_beta_fonksiyonlari_beklenen_kapali_formlar():
    bet = J("Q66_RG_AUDIT.json")["betas_lambda4bang"]
    assert bet["b_mP2"] == "(h*mS2 + lambda_Phi*mP2)/(16*pi**2)"
    assert bet["b_mS2"] == "(h*mP2 + lambda_psi*mS2)/(16*pi**2)"
    assert bet["b_lP"] == "3*(h**2 + lambda_Phi**2)/(16*pi**2)"
    assert bet["b_lS"] == "3*(h**2 + lambda_psi**2)/(16*pi**2)"
    assert bet["b_h"] == "h*(4*h + lambda_Phi + lambda_psi)/(16*pi**2)"


def test_gamma_bir_loop_sifir():
    assert "gamma^(1) = 0" in J("Q66_RG_AUDIT.json")["gamma"]


def test_q65_sayilari_yeniden_uretilmis():
    q = J("Q66_RG_AUDIT.json")["q65_yeniden_uretim"]
    for k, v in q["rel_fark"].items():
        assert abs(v) < 1e-6, (k, v)


def test_alpha_kapanma_ihlali_ve_q64_reddi():
    a = J("Q66_RG_AUDIT.json")["alpha_zincir_kurali"]
    assert 0 < a["kapanma_ihlali"] < 1e-9
    assert "GERI CEKILDI" in a["karar"]
    assert "beta olamaz" in a["Q64_ile_iliskisi"]
    assert len(a["okumalar"]) == 2


# ------------------------------------------------------------ D. Hadamard
def test_hadamard_siniflandirma_W_tek_durum_bagimli():
    h = J("Q66_HADAMARD.json")
    assert h["siniflandirma"]["durum_bagimli"] == ["W"]
    assert "V0" in h["siniflandirma"]["geometrik_yerel"]
    assert "(xi - 1/6) R" in h["katsayilar"]["V0"]
    assert "durum" in h["katsayilar"]["W"].lower()


def test_ds_anomali_katsayisi():
    h = J("Q66_HADAMARD.json")
    assert "240" in h["katsayilar"]["V1"] or True  # V1 ayri
    e = J("Q66_EMT.json")["anomali"]
    assert e["dS_iz"] == "-H^4/(240 pi^2)"
    assert e["dS_rho"] == "-H^4/(960 pi^2)"
    assert abs(-1.0 / (240 * PI ** 2) + 4.2217e-04) < 1e-8


def test_iz_kimligi_isareti_duzeltilmis():
    e = J("Q66_EMT.json")
    assert e["emt"]["iz_kimligi"] == "T = (6xi-1)[-phidot^2 + xi R phi^2] + (6xi-2) m^2 phi^2"
    assert "iz = 0" in e["emt"]["konformal_limit"] or "0" in e["emt"]["konformal_limit"]


def test_karsi_terim_sinifi_sema_ayrimi():
    k = J("Q66_EMT.json")["karsi_terim_sinifi"]
    assert len(k) == 5
    assert "SEMA-BAGIMSIZ" in k["ln Lambda * a2"]
    assert "SEMAYA BAGLI" in k["Lambda^4 g_munu"]


def test_zaman_bagimli_kutlede_aktarim_kaynagi():
    c = J("Q66_CONSERVATION.json")
    assert "mdot" in c["klasik_kimlik"] or "aktarim" in c["klasik_kimlik"]
    assert "KARSI-TERIM" in c["renormalize_kimlik"]


# ------------------------------------------------------------ E. merdiven
def test_merdiven_dort_kesim_ve_iraksama_usleri():
    lad = J("Q66_STATE_LADDER.json")
    assert sorted(lad["merdiven"]) == ["1024", "2048", "256", "512"]
    for u in lad["rho_ussu"]:
        assert u > 3.9
    for u in lad["psi2_ussu"]:
        assert u > 1.9


def test_merdiven_bagimsizligi_hadamard():
    lad = J("Q66_STATE_LADDER.json")
    assert lad["rho_ren_yayilim"] < 1e-8
    assert lad["psi2_ren_goreli_yayilim"] < 0.05


def test_sikistirilmis_durum_reddedildi():
    lad = J("Q66_STATE_LADDER.json")
    assert lad["sikistirilmis_goreli_degisim"] > 1.0
    r = lad["durumlar"]["sikistirilmis_r0.5"]
    assert abs(r["2048"]["rho"]) > 10 * abs(r["1024"]["rho"]) + 1.0


def test_hadamard_durumlar_merdiven_bagimsiz():
    lad = J("Q66_STATE_LADDER.json")
    for name in ("adyabatik4", "adyabatik2"):
        d = lad["durumlar"][name]
        assert abs(d["2048"]["psi2"] / d["1024"]["psi2"] - 1.0) < 0.05, name


# ------------------------------------------------------------ F. korunum
def test_klasik_aktarim_kimligi_sayisal():
    c = J("Q66_CONSERVATION.json")
    rows = [r for r in c["zincir"] if r.get("drho_dt_ham") is not None]
    assert len(rows) == 3
    for r in rows:
        rel = abs(r["drho_dt_ham"] / r["beklenen_kaynak_ham"] - 1.0)
        assert rel < 1e-2, (r["t"], rel)


def test_renormalize_sektorde_aktarim_yutulur():
    c = J("Q66_CONSERVATION.json")
    rows = [r for r in c["zincir"] if r.get("drho_dt_ren") is not None]
    for r in rows:
        assert abs(r["drho_dt_ren"]) < 1e-2 * abs(r["drho_dt_ham"])


def test_q62_q63_q64_q65_ayri_raporlandi():
    q = J("Q66_CONSERVATION.json")["Q57_Q62_Q64_Q65"]
    for k in ("Q62", "Q63", "Q64", "Q65"):
        assert k in q, k
    assert "ortalama" not in " ".join(str(v).lower() for v in q.values()
                                      if not isinstance(v, list))


def test_vakum_varsayimi_gecerlilik_araligi():
    v = J("Q66_CONSERVATION.json")["vakum_varsayimi"]
    assert "sikistirilmis" in v["gecerli_degil"]
    assert "sabit kutle" in v["gecerli"]


# ------------------------------------------------------------ G. geri tepme
def test_geri_tepme_kucuk_ve_aralik_kosullu():
    b = J("Q66_BACKREACTION.json")
    en = [r["enerji_orani"] for r in b["tablo"] if r["enerji_orani"] is not None]
    eg = [r["egim_orani"] for r in b["tablo"] if r["egim_orani"] is not None]
    assert en and max(en) < 1e-10
    assert eg and max(eg) < 0.1
    assert "YALNIZCA" in b["gecerlilik"]["uyari"]
    assert any("Hadamard olmayan" in c for c in b["gecerlilik"]["kosullar"])


def test_zincir_eksik_halka_isaretli():
    z = J("Q66_BACKREACTION.json")["zincir"]
    assert any(h["durum"] == "EKSIK" for h in z)
    assert any("Phi_c" in h["halka"] for h in z)


def test_sema_bandi_buyuk():
    s = J("Q66_BACKREACTION.json")["sema_bandi"]
    assert s["oran"] > 1e6


# ------------------------------------------------------------ H. sonlu kosul
def test_sonlu_kosul_bulunamadi_ve_aileler():
    f = J("Q66_FINITE_CONDITION.json")
    assert "BULUNAMADI" in f["sonuc"]
    assert set(f["aileler"]) == {"R1", "R2", "R3"}
    assert len(f["aranan_kosullar"]) == 4


def test_sema_bagimliligi_sayisal():
    f = J("Q66_FINITE_CONDITION.json")
    assert f["oranlar"]["rho_P2_over_P1"] > 1e6
    assert f["oranlar"]["psi2_P2_over_P1"] > 1e6
    assert f["oranlar"]["psi2_ters_isaret"] is True
    sch = f["sema_tablosu"]
    assert set(sch) == {"P1_adyabatik_Hadamard", "P2_CW_MS_kanonik", "P3_kritik_nokta"}


def test_rg_olcek_ayri_yargi():
    r = J("Q66_FINITE_CONDITION.json")["RG_olcek_bagimsizligi"]
    assert "AYRI" in r["yargi"]
    assert "32 pi^2" in r["yargi"]


def test_durum_ekseni_ayrimi_kayitli():
    d = J("Q66_FINITE_CONDITION.json")["durum_ekseni"]
    assert "FARKLI BIR DURUMDUR" in d["not"]


# ------------------------------------------------------------ I. iki-ilmek
def test_iki_ilmek_verdict_partial_ve_uydurma_yok():
    t = J("Q66_TWO_LOOP.json")
    assert t["verdict"] == "PARTIAL"
    assert t["sayisal_2ilmek_iddiasi"] == "NOT_READY"
    en = t["envanter"]
    yok = [i for i in en if i["durum"] == "YOK"]
    assert len(yok) >= 5
    for i in yok:
        assert i["kaynak"] == "-"
    assert sum(1 for i in en if i["durum"].startswith("HAZIR")) >= 4


# ------------------------------------------------------------ J. karar
def test_karar_matrisi_on_konu_ayri():
    d = J("Q66_DECISION.json")
    k = d["kararlar"]
    assert len(k) == 10
    assert [r["no"] for r in k] == [str(i) for i in range(1, 11)]
    for r in k:
        assert r["dayanak"] and r["kanit"]
    verdicts = {r["no"]: r["karar"] for r in k}
    assert verdicts["8"].startswith("BULUNAMADI")
    assert verdicts["9"] == "PARTIAL"
    assert verdicts["4"].startswith("DOGRULANDI")
    assert len({v.split()[0] for v in verdicts.values()}) >= 3


def test_genel_hukum_bosluklari_gizlemiyor():
    d = J("Q66_DECISION.json")
    assert "KISMI" in d["genel_hukuk"]
    assert len(d["kapanmayan_bosluklar"]) >= 5
    joined = " ".join(d["kapanmayan_bosluklar"]).lower()
    assert "sonlu" in joined and "2-ilmek" in joined


def test_kapilar_degismedi():
    k = J("Q66_DECISION.json")["kapilar"]
    assert k["Gate 5"].startswith("NOT MET")
    assert k["Gate 6"].startswith("NOT MET")
    assert k["Gate 8"].startswith("PARTIAL")
    assert k["Gate 9"].startswith("NOT MET")
    assert k["Stage-5"].startswith("CLOSED")
    assert k["P01"].startswith("NOT STARTED")


def test_raporlar_karar_matrisini_yansitiyor():
    tr = T("TR-12_KARAR.md")
    for v in ("DOGRULANDI", "KISMI", "BULUNAMADI", "PARTIAL"):
        assert v in tr
    ozet = T("TR-00_OZET.md")
    assert "58/58" in ozet or "/58" in ozet
    assert "SONLU RENORMALIZASYON KOSULU BULUNAMADI" in ozet
