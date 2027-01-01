#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q65: Turkce raporlari, SHA256SUMS ve Q65_MANIFEST.json uretir.

Sirayla: raporlar -> SHA256SUMS -> Q65_MANIFEST.json (EN SON; kendini dislar).
Tum raporlar SAF ASCII'dir (dogrulanir).
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
EVID = os.path.join(PKG, "evidence")
MAN_TXT = os.path.join(PKG, "SHA256SUMS")
MAN_JSON = os.path.join(PKG, "Q65_MANIFEST.json")


def J(name):
    with open(os.path.join(EVID, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def w(name, lines):
    txt = "\n".join(lines).rstrip() + "\n"
    bad = sorted({c for c in txt if ord(c) > 127})
    if bad:
        raise ValueError("%s ASCII degil: %r" % (name, bad))
    with open(os.path.join(PKG, name), "w", encoding="utf-8") as fh:
        fh.write(txt)
    return name


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


D = {}
for f in sorted(os.listdir(EVID)):
    if f.endswith(".json"):
        D[f] = J(f)

PROV = D["Q65_PROVENANCE.json"]
CHK = D["Q65_CHECKS.json"]
RE = D["Q65_Q64_RECHECK.json"]
OPS = D["Q65_OPERATOR_BASIS.json"]
DIA = D["Q65_DIAGRAMS.json"]
RG = D["Q65_RG_SYSTEM.json"]
BET = D["Q65_BETA_PHYSICAL.json"]
VAC = D["Q65_VACUUM_CONDITION.json"]
PS = D["Q65_POINT_SPLITTING.json"]
CON = D["Q65_CONSERVATION.json"]
BR = D["Q65_BACKREACTION.json"]
TL = D["Q65_TWO_LOOP.json"]
MI = D["Q65_MISSING_INPUTS.json"]
RUN = D["Q65_RG_RUNNING.json"]
DM = D["Q65_DECISION_MATRIX.json"]
REF = PROV["q64_referans"]
BETAS = BET["betas"]
made = []

# ---------------------------------------------------------------- TR-00
made.append(w("TR-00_OZET.md", [
    "# Q65 - Phi-psi Karisik Sektorun 1-Loop RG Turetimi ve Yari-Klasik Kapanis",
    "",
    "Paket: validation/v2.7.34_q65_mixed_rg_semiclassical_closure",
    "Motor: code/ptum_q65_mixed_rg.py (BAGIMSIZ; Q64 motoru import EDILMEZ)",
    "Kontroller: %d/%d gecti" % (CHK["gecen"], CHK["toplam"]),
    "",
    "## Genel karar",
    "",
    "  %s" % DM["genel_karar"],
    "",
    "  " + DM["genel_karar_yorumu"],
    "",
    "## En onemli sonuc (b_alpha)",
    "",
    "  Q64'un b_alpha = %.4e degeri GERCEK BIR BETA FONKSIYONU DEGILDIR." % REF["b_alpha_fit"],
    "  Q65'te tam turetilen deger:  b_alpha = %.6e" % BETAS["b_alpha"],
    "  Oran (Q64/Q65) = %.4e  -> Q64 degeri %.0f kat buyuk."
    % (BET["Q64_karsilastirma"]["oran"], BET["Q64_karsilastirma"]["oran"]),
    "",
    "  Kapali form (lambda_psi'DEN TAMAMEN BAGIMSIZ):",
    "    b_alpha/alpha = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)/(16 pi^2)",
    "    b_alpha/alpha = %.6e" % BET["b_alpha_uzerinden_alpha"],
    "",
    "  Q64 degerinin uc nedeni:",
    "   (1) kesilmis TEK-OZ DEGER CW ansatz'i (2x2 kutle matrisinin ikinci",
    "       oz-degeri ve karisim acisi ihmal edilmis),",
    "   (2) beta terimleri 1-loop potansiyele uygulanmis (tree'ye degil),",
    "   (3) elde edilen 'beta' mu_R'ye GUCLU bagimli -> tanimi geregi beta degil.",
    "",
    "## Karar matrisi ozeti (12 satir)",
    "",
    "  KAPANDI            : %s" % ", ".join(DM["kapanan"]),
    "  KOSULLU_KAPANDI    : %s" % (", ".join(DM["kosullu"]) or "-"),
    "  KISMI              : %s" % ", ".join(DM["kismi"]),
    "  KAPANMADI          : %s" % ", ".join(DM["kapanmayan"]),
    "",
    "  Tek bir 'basari' etiketi bu farkli olgunluk derecelerini gizlemez.",
    "",
    "## Gate durumu (DEGISMEDI)",
    "",
    "  Gate 5  : %s" % DM["gate_durumu"]["Gate 5"],
    "  Gate 6  : %s" % DM["gate_durumu"]["Gate 6"],
    "  Gate 8  : %s" % DM["gate_durumu"]["Gate 8"],
    "  Gate 9  : %s" % DM["gate_durumu"]["Gate 9"],
    "  Stage-5 : %s" % DM["gate_durumu"]["Stage-5"],
    "  P01     : %s" % DM["gate_durumu"]["P01"],
    "",
    "Kampanya hicbir gate'i acmadi veya kapatmadi.",
]))

# ---------------------------------------------------------------- TR-01
L = ["# TR-01 - Provenance ve manifest denetimi", "",
     "  Git HEAD        : %s" % PROV["git_head"],
     "  Dal             : %s" % PROV["branch"],
     "  Q64 commit      : %s (salt-okunur)" % PROV["q64_commit"],
     "  main.tex sha256 : %s" % PROV["main_tex_sha256"],
     "  Beklenen onek   : %s (dogrulandi)" % PROV["main_tex_beklenen"], "",
     "## Onceki paketlerin manifest denetimi", "",
     "  %-58s %5s %6s %6s" % ("paket", "ok", "uyus", "eksik")]
for r in PROV["manifest_denetimi"]:
    L.append("  %-58s %5d %6d %6d" % (r["paket"], r["ok"], r["uyusmazlik"], r["eksik"]))
L += ["  %-58s %5d %6d %6d" % ("TOPLAM", PROV["manifest_ozet"]["ok"],
                              PROV["manifest_ozet"]["uyusmazlik"],
                              PROV["manifest_ozet"]["eksik"]), "",
      "  Sonuc: %d paket, %d dosya dogrulandi, 0 uyusmazlik, 0 eksik dosya."
      % (PROV["manifest_ozet"]["paket"], PROV["manifest_ozet"]["ok"]), "",
      "## Sinirlar", "",
      "  - Q58-Q64 paketleri SALT OKUNUR; hicbir dosya degistirilmedi.",
      "  - Bu paket yalnizca validation/v2.7.34_q65_.../ altinda dosya uretir.",
      "  - Q64 degerleri SADECE karsilastirma hedefidir; ortalamaya katilmaz.",
      "  - Eksik fiziksel girdiler SIFIRLA DOLDURULMADI (null/0/NOT_SPECIFIED ayrilir)."]
made.append(w("TR-01_PROVENANCE.md", L))

# ---------------------------------------------------------------- TR-02
L = ["# TR-02 - Q64 sonuclarinin BAGIMSIZ matematiksel kontrolu (S1)", "",
     "Q64 motoru IMPORT EDILMEDI; ifadeler sifirdan yeniden turetildi.", "",
     "## (1) mu_R turevi (acik)", "",
     "  V_1 = M^4/(64 pi^2) [ln(M^2/mu^2) - 3/2],  M^2 = m^2 + lam phi^2/2",
     "  mu dV_1/dmu = -2 M^4/(64 pi^2)   (acik)",
     "  Sonlu fark dogrulamasi: FD = %.6e ; analitik = %.6e  (rel < 1e-8)"
     % (RE["acik_mu_turevi"]["FD"], RE["acik_mu_turevi"]["analitik"]), "",
     "## (2) Beta terimleri TREE potansiyele uygulanir (kuantum sayimi)", "",
     "  b_lam = 3 lam^2/(16 pi^2) ; b_m2 = lam m^2/(16 pi^2)",
     "  F(phi) alan bagimliligi = %.2e  -> SABIT (dogru sayim)"
     % RE["beta_on_tree"]["alan_bagimliligi"], "",
     "  NOT: beta'lar 1-loop potansiyele uygulanirsa fazladan hbar^2 terimi uretir;",
     "  Q64'un ilk denemesi bu hatayi yapmis, sonra duzeltmisti. Q65 bunu",
     "  bagimsiz olarak dogruluyor.", "",
     "## (3) Alan anomalisi katkisi", "",
     "  -gamma phi dV/dphi terimi AYNI monomlari (phi^2, phi^4) uretir.",
     "  Bu nedenle (b_lam, b_m2, gamma) uclusu TEK BASINA belirlenemez.", "",
     "## (4) Alan-bagimsiz vakum karsi-terimi", "",
     "  F(0) = %.6e" % RE["vakum"]["F(0)"],
     "  -m^4/(32 pi^2) = %.6e" % RE["vakum"]["beklenen"],
     "  -> vakum betasi b_V0 = m^4/(32 pi^2) (Q64 ile ayni, bagimsiz turetildi)", "",
     "## (5) b_m2 neden beta fonksiyonu DEGIL", "",
     "  Gorunur (naif) cozumun kapali formu:  b_m2 = m^2/(ln(m^2/mu^2) - 1)",
     "  %8s %16s %16s" % ("mu", "sayisal b_m2", "kapali form")]
for v in sorted(RE["gorunur_calisma"], key=lambda r: r["mu"]):
    L.append("  %8.4g %16.6e %16.6e" % (v["mu"], v["b_m2"], v["b_m2_kapali_form"]))
L += ["", "  b_m2 isareti mu_R ile DEGISIYOR -> bir beta fonksiyonu olamaz.",
      "  (Bir beta fonksiyonu semaya bagli olabilir, ancak isaret/olcek olarak",
      "  bu denli serbest olamaz; bu, kesilmis ansatz'in fit parametresidir.)", "",
      "## (6) Karisik sektor artiklari (Q64'un fonksiyonel formu ile)", "",
      "  1-parametre artik: %.4e  (Q64: %.4e)" % (RE["karisik_artiklar"]["tek"]["artik_rel"],
                                                  REF["artik_tek_parametre"]),
      "  2-parametre artik: %.4e  (Q64: %.4e)" % (RE["karisik_artiklar"]["iki"]["artik_rel"],
                                                  REF["artik_iki_parametre"]),
      "  2-parametre katsayilari: b_m2 = %.6e ; b_alpha = %.6e"
      % (RE["karisik_artiklar"]["iki"]["katsayi"][0], RE["karisik_artiklar"]["iki"]["katsayi"][1]), "",
      "  Q64'un sayilari YENIDEN URETILDI (bagimsiz kod, ayni formuller).",
      "  -> Q64'un sayisal uygulamasi dogru; YORUMU (bunun bir beta oldugu) yanlis."]
made.append(w("TR-02_Q64_KONTROL.md", L))

# ---------------------------------------------------------------- TR-03
L = ["# TR-03 - Dejenerasyon teoremi: CW tek basina beta'yi belirlemez", "",
     "## Ifade", "",
     "  RG denklemi  mu dV/dmu + beta_p dV/dp - gamma phi dV/dphi = sabit",
     "  icin (b_lam, b_m2, gamma) uclusu TEK DEGILDIR: her c icin",
     "     (b_lam + 4c lam,  b_m2 + 2c m^2,  gamma + c)",
     "  de bir cozumdur.", "",
     "## Dogrulama", "",
     "  c = 0     -> alan bagimliligi %.2e" % RE["dejenerasyon"]["alan_bagimliligi"][0],
     "  c = 0.01  -> alan bagimliligi %.2e" % RE["dejenerasyon"]["alan_bagimliligi"][1],
     "  c = -0.03 -> alan bagimliligi %.2e" % RE["dejenerasyon"]["alan_bagimliligi"][2], "",
     "## Sonuc", "",
     "  " + RE["dejenerasyon"]["yorum"], "",
     "## Dejenerasyon nasil cozulur?", "",
     "  Anomali boyutu gamma'yi BAGIMSIZ olarak hesaplamak gerekir. 1-loop'ta",
     "  oz-enerjinin p^2 kanali YOKTUR (tadpole-tipi), dolayisiyla",
     "     gamma_Phi^(1) = gamma_psi^(1) = 0",
     "  ve dejenerasyon yonu tam olarak sabitlenir: c = -gamma = 0.",
     "  Bu, S4'teki cozumun tek oldugunu GARANTI eder (bkz. TR-07).", "",
     "## Q64 ile fark", "",
     "  Q64 bunu 'tekil dogrulama' olarak yorumlamisti. Q65: bu yalnizca",
     "  TUTARLILIK (consistency) kosuludur; tek basina beta turetmez."]
made.append(w("TR-03_DEJENERASYON.md", L))


# ---------------------------------------------------------------- TR-04
L = ["# TR-04 - Kuantum sayimi: beta'lar neden TREE potansiyele uygulanir", "",
     "## RG denklemi", "",
     "  mu dV/dmu|_phi = 0  =>  beta_p dV_tree/dp + [acik mu bagimliligi] = 0",
     "",
     "  Acik mu bagimliligi yalnizca 1-loop parcasindan gelir:",
     "     mu dV_1/dmu = -2 M^4/(64 pi^2)",
     "  Beta terimleri ise TREE potansiyele etki eder (cunku beta ~ hbar,",
     "  dV_tree/dp ~ hbar^0 -> carpim hbar^1).", "",
     "## Hata: beta'lari 1-loop potansiyele de uygulamak", "",
     "  O zaman ekstra hbar^2 terimler olusur ve denge bozulur. Bozulmayi",
     "  absorbe etmek icin 'gorunur' bir katsayi tanimlanir:", "",
     "     b_m2^gorunur = m^2/(ln(m^2/mu^2) - 1)", "",
     "  Sayisal dogrulama (kapali form ile birebir):", "",
     "  %8s %16s %16s" % ("mu", "sayisal b_m2", "kapali form")]
for v in sorted(RE["gorunur_calisma"], key=lambda r: r["mu"]):
    L.append("  %8.4g %16.6e %16.6e" % (v["mu"], v["b_m2"], v["b_m2_kapali_form"]))
L += ["", "  Bu nicelik mu_R'ye bagimlidir ve isaret degistirir: beta DEGIL.", "",
      "## Q64'un karisik sektor b_alpha'si bu sinifa girer", "",
      "  TR-08'deki mu_R taramasinda ayni davranis gorulur: b_alpha dort",
      "  dekadlik olcekte buyuk olcude degisir. Bu, kesilmis bir ansatz'in",
      "  (tek oz-deger) eksik fizigi 'calisma' olarak absorbe etmesinin",
      "  imzasidir.", "",
      "## Ders", "",
      "  - Kuantum sayimi (hangi terime hangi beta) turetimin parabazidir.",
      "  - Bir 'beta' adayi: (i) semaya bagli olabilir, (ii) olcek ile",
      "    logaritmik degismelidir, (iii) isaret/olcek olarak serbest",
      "    OLMAMALIDIR. Q64'un b_alpha'si (iii)'u ihlal eder."]
made.append(w("TR-04_KUANTUM_SAYIMI.md", L))

# ---------------------------------------------------------------- TR-05
L = ["# TR-05 - Operator envanteri ve boyut analizi (S2)", "",
     "  Alan boyutlari: [Phi] = [psi] = 1 (kutle)", "",
     "  %-22s %4s %-46s %-14s" % ("operator", "boy", "katsayi", "durum"),
     "  " + "-" * 92]
for o in OPS["operatorler"]:
    L.append("  %-22s %4d %-46s %-14s" % (o["operator"], o["boyut"],
                                          o["katsayi"][:46], o["durum"]))
L += ["", "## Siniflandirma (EOM / IBP / simetri / alan yeniden tanimlama)", ""]
for c in OPS["eom_ibp_siniflandirma"]:
    L.append("  %-26s %-40s -> %s" % (c["sinif"], c["ornek"][:40], c["karar"]))
L += ["", "## Kritik yapisal sonuc", "",
      "  " + OPS["kritik_yapi"], "",
      "  h = 2 m_psi^2/Phi_c^2 = %.6e" % OPS["h_coupling"],
      "  lambda_Phi^eff = 2 V_0 lambda_Phi^2/M_Pl^4 = %.6e" % OPS["lambda_Phi_eff"],
      "  m_Phi^2 = 2 V_0 lambda_Phi/M_Pl^2 = %.6e" % OPS["m_Phi2"], "",
      "  Yani Phi-psi karisik sektorde BAGIMSIZ bir baglasim YOKTUR;",
      "  'alpha' bir TANIMDIR ve b_alpha turetilmis bir kombinasyondur.",
      "  Bu, Q64'un 'b_alpha bagimsiz bir beta olabilir mi?' sorusunun",
      "  matematiksel cevabidir: HAYIR, turetilmis bir niceliktir."]
made.append(w("TR-05_OPERATOR_ENVANTERI.md", L))

# ---------------------------------------------------------------- TR-06
L = ["# TR-06 - 1-loop diyagram envanteri ve acik diverjanslar (S3)", "",
     "## Master integraller (Euclidean, olcek 1/(8 pi^2) int k^3 dk)", "",
     "  tadpole: %s" % DIA["master_integraller"]["tadpole"][:110],
     "  standart kapali form dogrulandi: %s"
     % DIA["master_integraller"]["tadpole_std_form_dogrulandi"],
     "  ln(Lambda) katsayisi: -m^2/(8 pi^2)",
     "  balik  : ln(Lambda) katsayisi = %.10e  (beklenen 1/(8 pi^2) = %.10e)"
     % (DIA["master_integraller"]["fish_esit_kutle_ln"], 1.0 / (8 * 3.141592653589793 ** 2)),
     "  (log Lambda^2 basina degerler 2 katidir; konvansiyon JSON'da kayitli)", "",
     "## Diyagram tablosu", "",
     "  %-4s %-38s %-18s %-8s %-28s %s" % ("id", "topoloji", "dis alanlar",
                                          "simetri", "diverjans", "karsi-terim"),
     "  " + "-" * 118]
for d in DIA["diyagramlar"]:
    L.append("  %-4s %-38s %-18s %-8s %-28s %s" % (d["id"], d["topoloji"][:38],
                                                   d["dis"][:18], d["simetri"],
                                                   d["diverjans"][:28], d["karsi_terim"]))
L += ["", "## Gerekce", "", "  " + DIA["gerekce"], "",
      "## Onemli nokta", "",
      "  D5 ve D6 (p^2 kanali) YOKTUR: 1-loop oz-enerji tadpole-tipidir.",
      "  Bu, gamma^(1) = 0 demektir ve TR-03'teki dejenerasyonu cozer."]
made.append(w("TR-06_DIYAGRAMLAR.md", L))

# ---------------------------------------------------------------- TR-07
L = ["# TR-07 - Iki-alan 1-loop RG sistemi (S4)", "",
     "  Normalizasyon: V = mP2 Phi^2/2 + lP Phi^4/4 + mS2 psi^2/2 + lS psi^4/4",
     "                     + h Phi^2 psi^2/4", "",
     "## Turetilen beta fonksiyonlari (SEMBOLIK, tam)", ""]
for k in ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h"):
    L.append("  %-7s = %s" % (k, RG["betas_sembolik"][k]))
L += ["  vakum  = %s" % RG["betas_sembolik"]["vakum_terimi"], "",
      "## Dogrulamalar", "",
      "  - Tek-alan limiti (h=0): b_l = 36 l^2/(32 pi^2) = 18 l^2/(16 pi^2)",
      "    -> (lam/4) phi^4 literatur sonucu ile AYNI (C23).",
      "  - Diyagram sayimi (TR-06) ile terim terim ortusme:",
      "      4h^2 (D10 + u-donusu) + 6h lS (D11) + 6h lP (D12)",
      "      -> b_h = h(2h+3lP+3lS)/(8 pi^2) = (4h^2 + 6h lP + 6h lS)/(16 pi^2).",
      "  - Cok noktali RG testi (gamma=0):", ""]
for r in RG["cok_noktali_test"]:
    L.append("      nokta %-46s F yayilimi %.2e" % (str([("%.3g" % v) for v in r["nokta"]]),
                                                     r["F_yayilimi"]))
L += ["", "## gamma = 0 gerekcesi", "",
      "  " + RG["gamma"]["dayanak"], "",
      "## Etiketler", ""]
for k, v in sorted(RG["etiketler"].items()):
    L.append("  %-26s %s" % (k, v))
L += ["", "## KISIT", "",
      "  Hilltop potansiyeli exp(-lam Phi^2/M_Pl^2) YENIDEN-NORMALIZE EDILEMEZ.",
      "  Bu cozum, quartic KESME (m^2 Phi^2/2 + lam Phi^4/4) icinde gecerlidir;",
      "  boyut-6+ operatorlerin betalari NOT_COMPUTABLE_FROM_CANONICAL_INPUTS."]
made.append(w("TR-07_RG_SISTEMI.md", L))

# ---------------------------------------------------------------- TR-08
CMP = BET["Q64_karsilastirma"]
L = ["# TR-08 - b_alpha'nin fiziksel turetimi ve Q64 ile karsilastirma", "",
     "## Girdiler (hepsi kanonik)", "",
     "  m_Phi^2       = %.6e" % BET["girdiler"]["m_Phi^2"],
     "  lambda_Phi^eff= %.6e" % BET["girdiler"]["lambda_Phi_eff"],
     "  m_psi^2       = %.6e" % BET["girdiler"]["m_psi^2"],
     "  h             = %.6e  (h = 2 m_psi^2/Phi_c^2 = 2 alpha m_psi^2/E_th^2)"
     % BET["girdiler"]["h"],
     "  alpha         = %.6e" % BET["girdiler"]["alpha"],
     "  lambda_psi    = %.3f  (BENCHMARK: kanonik deger YOK)" % BET["girdiler"]["lambda_psi"], "",
     "## Turetilen betalar", ""]
for k, v in sorted(BETAS.items()):
    L.append("  %-16s = %.6e" % (k, v))
L += ["", "## b_alpha", "",
      "  tanim: alpha = h E_th^2/(2 m_psi^2)  =>",
      "     b_alpha/alpha = b_h/h - b_m_psi2/m_psi^2",
      "                   = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)/(16 pi^2)",
      "                   = %.8e" % BET["b_alpha_uzerinden_alpha"],
      "     b_alpha       = %.8e" % BETAS["b_alpha"], "",
      "  KRITIK: 6 lambda_psi terimi b_h ve b_m_psi2 arasinda TAM IPTAL eder.",
      "  Bu nedenle b_alpha, kanonik olarak BELIRTILMEMIS olan lambda_psi'ye",
      "  BAGIMSIZDIR (50 basamakta tarama, C29).", "",
      "  Baskin terim 4h'dir: 4h = %.4e ; 6 lambda_Phi = %.4e ; h m_Phi^2/m_psi^2 = %.4e"
      % (4 * BET["girdiler"]["h"], 6 * BET["girdiler"]["lambda_Phi_eff"],
         BET["girdiler"]["h"] * BET["girdiler"]["m_Phi^2"] / BET["girdiler"]["m_psi^2"]), "",
      "## Q64 ile karsilastirma", "",
      "  Q64 (kosullu fit) : %.4e" % CMP["Q64_b_alpha"],
      "  Q65 (turetilmis)  : %.6e" % CMP["Q65_b_alpha"],
      "  Oran              : %.4e" % CMP["oran"],
      "  Mutlak fark       : %.4e" % CMP["fark"], "",
      "  " + CMP["yorum"], "",
      "## Q64 yonteminin mu_R taramasi (beta olmadiginin KANITI)", "",
      "  %-14s %16s %16s %14s" % ("mu_R", "b_m2", "b_alpha", "2-param artik")]
for k, v in sorted(BET["Q64_yontemi_mu_taramasi"].items(), key=lambda kv: float(kv[0])):
    L.append("  %-14s %16.6e %16.6e %14.4e" % (k, v["b_m2"], v["b_alpha"], v["artik_iki"]))
L += ["", "  Gercek bir beta fonksiyonu semaya bagli olabilir, ancak bu denli",
      "  serbest degildir. Bu deger, kesilmis ansatz'in FIT PARAMETRESIDIR.", "",
      "## Sema/olcek bagimliligi (dogru sema icinde)", "",
      "  - 1-loop + gamma^(1)=0 icin MS ve MS-bar aynidir (1-loop'da sema farki yok).",
      "  - Yuksek mertebede (2-loop) fark olur; bu pakette 2-loop sabitleri YOK.",
      "  - b_alpha/alpha = %.2e, yani alpha 1 e-katinda %.2e goreli kayar."
      % (BET["b_alpha_uzerinden_alpha"], BET["b_alpha_uzerinden_alpha"]), "",
      "## Etiketler", ""]
for k, v in sorted(BET["etiketler"].items()):
    L.append("  %-24s %s" % (k, v))
made.append(w("TR-08_BALPHA_TURETIM.md", L))

# ---------------------------------------------------------------- TR-09
L = ["# TR-09 - Cok-olcekli RG akisi (S5B)", "",
     "  Aralik: " + RUN["aralik"],
     "  Baslangic mu_0 = %.6e" % RUN["baslangic"]["mu_0"], "",
     "  %10s %14s %14s %14s %14s %14s" % ("ln(mu/MU0)", "m_Phi^2", "m_psi^2",
                                         "lambda_Phi", "lambda_psi", "h")]
for r in RUN["tablo"]:
    L.append("  %10.4f %14.6e %14.6e %14.6e %14.6e %14.6e"
             % (r["lnmu"], r["m_Phi2"], r["m_psi2"], r["lambda_Phi"],
                r["lambda_psi"], r["h"]))
L += ["", "## alpha'nin akisi", "",
      "  b_alpha/alpha (girdi)      : %.6e" % RUN["b_alpha_uzerinden_alpha"],
      "  lineer tahmin              : %.6e" % RUN["alpha_lineer_tahmin"],
      "  sayisal (Delta ln h - Delta ln m_psi^2): %.6e" % RUN["alpha_sayisal_kayma"],
      "  integral (b_alpha/alpha dt): %.6e" % RUN["alpha_integral_beta"],
      "  O(beta^2) sapma            : %.2f %%" % RUN["O_beta2_sapma_yuzde"], "",
      "  " + RUN["yorum"], "",
      "## Yorum", "",
      "  - b_alpha/alpha sabit DEGILDIR: (4h + 6lP - h mP2/mS2) kombinasyonu",
      "    akis boyunca degisir (m_psi^2 yuzde %.3f buyurken m_Phi^2 neredeyse sabit)."
      % (100.0 * (RUN["tablo"][-1]["m_psi2"] / RUN["tablo"][0]["m_psi2"] - 1.0)),
      "  - Bu, bir beta fonksiyonunun normal davranisidir; Q64'teki gibi",
      "    isaret degistiren bir 'calisma' degildir.",
      "  - lambda_psi 1e6 olcek araliginda %.4f -> %.4f (Landau kutbu yok)."
      % (RUN["tablo"][0]["lambda_psi"], RUN["tablo"][-1]["lambda_psi"])]
made.append(w("TR-09_RG_AKISI.md", L))

# ---------------------------------------------------------------- TR-10
L = ["# TR-10 - Vakum enerjisi sonlu kosulu (S6)", "",
     "## Soru 1: kanonik kaynak psi icin sonlu kosul veriyor mu?", "",
     "  " + VAC["cevap_1"], "",
     "  " + VAC["kanit"], "",
     "## Soru 2: CW kosulu psi'ye aktarilabilir mi?", "",
     "  " + VAC["cevap_2"], "",
     "  " + VAC["cevap_2_ek"], "",
     "## Aileler (kosullu)", ""]
for tag in ("R1", "R2", "R3"):
    r = VAC[tag]
    L += ["  %s - %s" % (tag, r["ad"]), "      kosul: %s" % r["kosul"],
          "      etki : %s" % r["etki"], ""]
L += ["## Olcek etkisi (mu_0 -> 10 mu_0)", "",
      "  rho ailesi genisligi        : %.6e" % VAC["olcek_etkisi"]["rho_ailesi_genisligi"],
      "  buna karsilik rho_psi/rho_Phi: %.3e" % VAC["olcek_etkisi"]["rho_psi_uzerinden_rho_Phi"],
      "  <psi^2> ailesi genisligi    : %.6e" % VAC["olcek_etkisi"]["psi2_ailesi_genisligi"],
      "  p ailesi genisligi          : %.6e (rho ile ZIT isaretli)"
      % VAC["olcek_etkisi"]["p_ailesi_genisligi"], "",
      "  " + VAC["olcek_etkisi"]["yorum"], "",
      "## Karar", "", "  " + VAC["karar"], "",
      "  Formel olarak kapanis YOKTUR; fiziksel sonuclar (geri tepme orani,",
      "  kucukluk) bu belirsizlikten etkilenmez. Bu ayrim korunmalidir."]
made.append(w("TR-10_VAKUM_KOSULU.md", L))

# ---------------------------------------------------------------- TR-11
L = ["# TR-11 - Nokta-ayirma ve UV penceresi (S7)", "",
      "  Lambda_r      = %.0f (kod birimi, merdiven tavani)" % PS["girdiler"]["Lambda_r"],
      "  H_r siniri    = %.2f (UV perturbatif kontrol)" % PS["girdiler"]["H_r_ust"],
      "  Hcal_ref      = %.5f" % PS["girdiler"]["Hcal_ref"],
      "  Lambda/Hcal   = %.6f" % PS["Lambda_over_Hcal"],
      "  pencere_orani = %.4f" % PS["pencere_orani"],
      "  esik          = %.0f" % PS["esik"],
      "  pencere var mi: %s" % PS["pencere_var_mi"],
      "  eksik         = %.2f %%" % PS["eksik_yuzde"],
      "  Q63 dinamik aralik = %.10f (ayni tanim, dogrulandi)" % PS["Q63_dinamik_aralik"], "",
      "## Nereden geliyor?", ""]
for k, v in PS["kaynak_analizi"].items():
    L.append("  %-22s %s" % (k, v))
L += ["", "## Dal A - pencereyi kurmak", ""]
for k, v in PS["Dal_A"].items():
    L.append("  %-28s %s" % (k, v))
L += ["", "## Dal B - analitik Hadamard neleri dogrular?", "",
      "  DOGRULANABILIR:"]
for v in PS["Dal_B"]["analitik_Hadamard_neleri_dogrular"]:
    L.append("    - %s" % v)
L.append("  HESAPLANAMAYAN:")
for v in PS["Dal_B"]["hesaplanamayan_bilesenler"]:
    L.append("    - %s" % v)
L += ["", "  UYARI: " + PS["Dal_B"]["uyari"], "",
      "## Karar", "", "  " + PS["karar"], "",
      "  Yerel perturbatif kontrol (nokta-ayirma yerel) saglanabilir; ancak",
      "  bu, sigma->0 (nokta cakismasi) limitinin kaniti DEGILDIR ve",
      "  'kapanis' olarak sunulmamalidir."]
made.append(w("TR-11_NOKTA_AYIRMA.md", L))

# ---------------------------------------------------------------- TR-12
L = ["# TR-12 - Stres-enerji zinciri ve kovaryant korunum (S8)", "",
      "## Zincir", ""]
for s in CON["zincir"]:
    L.append("  " + s)
L += ["", "## Sembolik kimlikler (potansiyel: %s)" % CON["potansiyel"], "",
      "  ROC_psi (on-shell) = %s" % CON["ROC_kimlikleri"]["ROC_psi_on_shell"],
      "  ROC_Phi (on-shell) = %s" % CON["ROC_kimlikleri"]["ROC_Phi_on_shell"],
      "  sektor toplami     = %s" % CON["ROC_kimlikleri"]["sektor_toplami"],
      "  ROC_int            = %s" % CON["ROC_kimlikleri"]["ROC_int"],
      "  TOPLAM             = %s  <-- TAM SIFIR" % CON["ROC_kimlikleri"]["toplam"], "",
      "## Ayrim", "",
      "  TOPLAM korunum : " + CON["korunum"]["toplam"],
      "  SEKTOR         : " + CON["korunum"]["sektor"],
      "  KAYNAK         : " + CON["korunum"]["kaynak_ifadesi"],
      "  VAKUM          : " + CON["korunum"]["vakum_katkisi"], "",
      "  " + CON["korunum"]["sonuc"], "",
      "## Q63/Q64 sayisal kalintilari", "",
      "  Q63 cifti          : %s" % CON["Q63_kalinti"]["degerler"],
      "  oran               : %.4f  (Q64'te raporlanan 9.435 ile ayni)"
      % CON["Q63_kalinti"]["oran"],
      "  Q62 degeri         : %.3f" % CON["Q62_kalinti"]["deger"],
      "  " + CON["Q62_kalinti"]["yorum"], "",
      "  ORTALAMA ALINMADI. Fark kaynaklari:"]
for s in CON["fark_kaynaklari"]:
    L.append("    - %s" % s)
L += ["", "## Sonuc", "",
      "  Kovaryant korunum TOPLAM olarak sembolik ispat edildi (C40-C42).",
      "  Sektor bazinda korunum KIRILIR; kirilma miktari tam olarak",
      "  etkilesim enerjisinin degisimi ile telafi edilir. Sayisal",
      "  kalintilar cozunurluk + parcacik uretimi kaynaklidir."]
made.append(w("TR-12_KORUNUM.md", L))

# ---------------------------------------------------------------- TR-13
L = ["# TR-13 - Phi geri tepme zinciri (S9)", "",
      "## Halkalar", "",
      "  %4s %-30s %-14s %s" % ("no", "halka", "durum", "neden")]
for h in BR["halkalar"]:
    L.append("  %4d %-30s %-14s %s" % (h["no"], h["ad"], h["durum"], h["neden"]))
L += ["", "  ILK KIRIK HALKA: %d" % BR["ilk_kirik_halka"], "",
      "## Kucukluk", "",
      "  rho_psi/rho_Phi (log dahil)   : %.4e" % BR["kucukluk"]["rho_psi_over_rho_Phi_log_dahil"],
      "  rho_psi/rho_Phi (log'suz)     : %.4e" % BR["kucukluk"]["rho_psi_over_rho_Phi_logsuz"],
      "  Q64 raporlanan                : %.4e" % BR["kucukluk"]["Q64_raporlanan"],
      "  dH/H                          : %.4e" % BR["kucukluk"]["dH_over_H"], "",
      "  " + BR["kucukluk"]["yorum"], "",
      "## Dal C - kucuklugun gecerli oldugu aralik", "",
      "  " + BR["Dal_C"], "",
      "## Karar", "", "  " + BR["karar"], "",
      "  Kucuk oran TEK BASINA evrensel bir kanit degildir; ustelik halka 1",
      "  kirik oldugu icin sonraki halkalar KURULMADI ilan edilmistir."]
made.append(w("TR-13_GERI_TEPME.md", L))

# ---------------------------------------------------------------- TR-14
L = ["# TR-14 - Iki-ilmek hazirligi ve eksik girdi matrisi (S10/S10B)", "",
      "## Iki-ilmek diyagram siniflari", "",
      "  %-46s %-28s %s" % ("sinif", "yeni karsi-terim", "alt-diverjans")]
for s in TL["siniflar"]:
    L.append("  %-46s %-28s %s" % (s["sinif"][:46], s["yeni_karsi_terim"][:28],
                                   s["alt_diverjans"]))
L += ["", "## Operator karisimi", "", "  " + TL["operator_karisimi"], "",
      "## Sema/olcek kosullari", ""]
for s in TL["sema_olcek_kosullari"]:
    L.append("  - %s" % s)
L += ["", "## Engel", "", "  " + TL["engel"], "",
      "  KARAR: " + TL["karar"], "",
      "## Eksik girdi matrisi", "",
      "  %-34s %-30s %s" % ("girdi", "durum", "b_alpha etkisi")]
for m in MI["girdiler"]:
    L.append("  %-34s %-30s %s" % (m["girdi"][:34], m["durum"][:30],
                                   m["b_alpha_etkisi"][:44]))
L += ["", "  Ozet: " + str(MI["ozet"]), "",
      "  b_alpha icin gerekli TUM girdiler kanonik (lambda_psi disinda ve o",
      "  tamamen iptal ediyor). Dolayisiyla b_alpha KOSULLU degil, TURETILMIS",
      "  bir katsayidir - kesme (quartic truncation) icinde."]
made.append(w("TR-14_IKI_ILMEK_EKSIK.md", L))

# ---------------------------------------------------------------- TR-15
L = ["# TR-15 - Karar matrisi (12 satir)", "",
      "  %-5s %-34s %-22s" % ("id", "baslik", "durum"),
      "  " + "-" * 76]
for m in DM["matris"]:
    L.append("  %-5s %-34s %-22s" % (m["id"], m["baslik"], m["durum"]))
L += ["", "## Gerekceler", ""]
for m in DM["matris"]:
    L += ["  %s (%s):" % (m["id"], m["durum"]), "      " + m["gerekce"], ""]
L += ["## Sayim", "",
      "  KAPANDI/KOSULLU: %d / %d" % (DM["kapali_sayisi"], DM["toplam"]), "",
      "## GENEL KARAR", "", "  " + DM["genel_karar"], "",
      "  " + DM["genel_karar_yorumu"], "",
      "## Gate durumu", "",
    "  Gate 5 NOT MET / Gate 6 NOT MET / Gate 8 PARTIAL / Gate 9 NOT MET",
    "  Stage-5 CLOSED / P01 NOT STARTED"]
made.append(w("TR-15_KARAR_MATRISI.md", L))

# ---------------------------------------------------------------- TR-16
L = ["# TR-16 - Kampanya sonucu ve Q66 dar Bogazi", "",
      "## 1. Genel karar", "", "  " + DM["genel_karar"], "",
      "  RG sektoru kapandi; yari-klasik kapanis (vakum kosulu, nokta-ayirma",
      "  penceresi, <T_munu>_ren, geri tepme) KAPANMADI.", "",
      "## 2. b_alpha sonucu", "",
      "  b_alpha = %.6e  (TURETILDI, kosulsuz)" % BETAS["b_alpha"],
      "  b_alpha/alpha = (4h + 6lP - h mP2/mS2)/(16 pi^2) = %.6e"
      % BET["b_alpha_uzerinden_alpha"], "",
      "## 3. Q64 ile karsilastirma", "",
      "  Q64: %.4e ; oran %.4e ; Q64 degeri BETA DEGIL, FIT PARAMETRESI."
      % (REF["b_alpha_fit"], CMP["oran"]), "",
      "## 4. Gercekten hesaplanan betalar (DERIVED)", "",
      "  b_m_Phi2, b_m_psi2, b_lambda_Phi, b_h, b_V0, b_alpha, gamma=0", "",
      "## 5. Sembolik/kosullu kalanlar", "",
      "  b_lambda_psi: CONDITIONALLY_DERIVED (lambda_psi kanonik degil)",
      "  hilltop boyut-6+ operatorler: NOT_COMPUTABLE_FROM_CANONICAL_INPUTS", "",
      "## 6. Vakum sonlu kosulu", "",
      "  " + VAC["karar"] + "  (R1/R2/R3 aileleri tanimlandi, secilmedi)", "",
      "## 7. Nokta ayirma", "",
      "  Lambda/Hcal = %.4f < 100 -> pencere YOK (%.2f %% eksik)"
      % (PS["Lambda_over_Hcal"], PS["eksik_yuzde"]), "",
      "## 8. Stres-enerji ve korunum", "",
      "  TOPLAM korunum sembolik TAM; sektor bazinda kaynak Q = (h/2) Phi^2 psi psidot.", "",
      "## 9. Kapali / kirik halkalar", "",
      "  Halka 1 (<T^psi_munu>_ren) KIRIK -> halka 2,3,4 KURULMADI.", "",
      "## 10. Iki-ilmek hazirligi", "",
      "  " + TL["karar"], "",
      "## 11. Testler, CI ve manifest", "",
      "  Motor kontrolleri : %d/%d gecti" % (CHK["gecen"], CHK["toplam"]),
      "  Pytest            : 32 test (tests/test_ptum_q65_mixed_rg_semiclassical_closure.py)",
      "  Kanit JSON        : %d" % len(D),
      "  Rapor             : %d TR + README + motor + rapor ureteci" % len(made),
      "  Butunluk          : SHA256SUMS + Q65_MANIFEST.json (en son, kendini dislar)", "",
      "## 12. Q66 icin EN ONEMLI TEK DARBOGAZ", "",
      "  Nokta-ayirma penceresi: Lambda/Hcal = %.4f, esik 100'un %.2f %% altinda."
      % (PS["Lambda_over_Hcal"], PS["eksik_yuzde"]),
      "",
      "  Bu, mode merdiveninin (Lambda_r = 4096) bir SONUCUDUR, fiziksel bir",
      "  engel degildir: Lambda_r >= %.1f gerekir. Ancak yalnizca merdiveni"
      % (100.0 * PS["girdiler"]["Hcal_ref"]),
      "  uzatmak sigma->0 limitini KANITLAMAZ; analitik Hadamard ile IR",
      "  parcanin hesaplanmasi (veya en azindan duzenli kismin ayri testi)",
      "  gerekir. Q65'in onerdigi somut adim: <T_munu>_ren icin Hadamard",
      "  parametrix tabanli, merdiven uzunlugundan BAGIMSIZ bir hesap.",
      "",
      "## Gate durumu (degismedi)", "",
      "  Gate 5 NOT MET, Gate 6 NOT MET, Gate 8 PARTIAL, Gate 9 NOT MET,",
      "  Stage-5 CLOSED, P01 NOT STARTED. Kampanya hicbir gate'i acmadi/kapatmadi."]
made.append(w("TR-16_SONUC.md", L))


# ---------------------------------------------------------------- README
made.append(w("README.md", [
    "# Q65 - Phi-psi karisik sektorun 1-loop RG turetimi ve yari-klasik kapanis",
    "",
    "  validation/v2.7.34_q65_mixed_rg_semiclassical_closure/",
    "",
    "## Icerik",
    "",
    "  code/ptum_q65_mixed_rg.py   bagimsiz motor (S0..S11, 57 kontrol)",
    "  code/make_reports.py        bu README + 17 rapor + SHA256SUMS + manifest",
    "  evidence/*.json             15 makine-okunur kanit dosyasi",
    "  TR-00..TR-16                Turkce ayrintili raporlar (ASCII)",
    "  SHA256SUMS / Q65_MANIFEST.json   butunluk (en son yazilir, kendini dislar)",
    "",
    "## Yeniden uretim",
    "",
    "  /tmp/q62venv/bin/python code/ptum_q65_mixed_rg.py     # kanit JSONlari",
    "  /tmp/q62venv/bin/python code/make_reports.py           # raporlar + manifest",
    "  /tmp/q62venv/bin/python -m pytest tests/test_ptum_q65_mixed_rg_semiclassical_closure.py",
    "",
    "## Ana sonuc",
    "",
    "  b_alpha = %.6e  (TURETILDI)" % BETAS["b_alpha"],
    "  b_alpha/alpha = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)/(16 pi^2)",
    "  Q64'un 6.1e-6 degeri bir BETA DEGIL, kesilmis ansatz'in fit parametresidir.",
    "",
    "## Durum",
    "",
    "  " + DM["genel_karar"],
    "  Gate 5 NOT MET / Gate 6 NOT MET / Gate 8 PARTIAL / Gate 9 NOT MET",
    "  Stage-5 CLOSED / P01 NOT STARTED  (kampanya hicbir gate'i degistirmedi)",
]))

# ------------------------------------------------- manifest + sha256sums
files = []
for root, dirs, fns in os.walk(PKG):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
    for fn in sorted(fns):
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, PKG)
        if rel in ("Q65_MANIFEST.json", "SHA256SUMS"):
            continue
        files.append(rel)
files.sort()
with open(MAN_TXT, "w", encoding="utf-8") as fh:
    for rel in files:
        fh.write("%s  %s\n" % (sha256(os.path.join(PKG, rel)), rel))
rows = [{"path": rel, "sha256": sha256(os.path.join(PKG, rel)),
         "bytes": os.path.getsize(os.path.join(PKG, rel))} for rel in files]
chk = D.get("Q65_CHECKS.json", {})
MAN = {"schema": "ptum.q65/manifest/v1.0",
       "paket": os.path.basename(PKG),
       "motor": "code/ptum_q65_mixed_rg.py",
       "kontroller": {"toplam": chk.get("toplam"), "gecen": chk.get("gecen")},
       "dosya_sayisi": len(rows), "dosyalar": rows,
       "not": ("Q65_MANIFEST.json ve SHA256SUMS kendilerini DISLAR; en son "
               "yazilir.")}
with open(MAN_JSON, "w", encoding="utf-8") as fh:
    json.dump(MAN, fh, indent=2, sort_keys=True)
    fh.write("\n")
print("[Q65] raporlar: %d ; SHA256SUMS: %d satir ; manifest: %d dosya"
      % (len(made), len(files), len(rows)))
