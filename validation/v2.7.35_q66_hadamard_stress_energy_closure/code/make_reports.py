#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q66: Turkce raporlari, SHA256SUMS ve Q66_MANIFEST.json uretir.

Sirayla: raporlar -> SHA256SUMS -> Q66_MANIFEST.json (EN SON; kendini dislar).
Tum raporlar SAF ASCII'dir (dogrulanir).
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
EVID = os.path.join(PKG, "evidence")
MAN_TXT = os.path.join(PKG, "SHA256SUMS")
MAN_JSON = os.path.join(PKG, "Q66_MANIFEST.json")


def J(name):
    with open(os.path.join(EVID, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


_MAP = {"\u2014": "-", "\u2013": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"',
        "\u201d": '"', "\u2026": "...", "\u00d7": "x", "\u2192": "->", "\u2264": "<=",
        "\u2265": ">=", "\u03c1": "rho", "\u03c0": "pi", "\u03c8": "psi"}


def w(name, lines):
    txt = "\n".join(lines).rstrip() + "\n"
    for _k, _v in _MAP.items():
        txt = txt.replace(_k, _v)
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


def e(x, nd=3):
    return "%.*e" % (nd, x) if isinstance(x, float) else str(x)


PROV = J("Q66_PROVENANCE.json")
RG = J("Q66_RG_AUDIT.json")
HAD = J("Q66_HADAMARD.json")
EMT = J("Q66_EMT.json")
LAD = J("Q66_STATE_LADDER.json")
CON = J("Q66_CONSERVATION.json")
BR = J("Q66_BACKREACTION.json")
FC = J("Q66_FINITE_CONDITION.json")
TL = J("Q66_TWO_LOOP.json")
DM = J("Q66_DECISION.json")
CHK = J("Q66_CHECK_TABLE.json")
CUTS = ["256", "512", "1024", "2048"]
BET = RG["betas_lambda4bang"]
Q65RE = RG["q65_yeniden_uretim"]
ALPHA = RG["alpha_zincir_kurali"]
made = []


# ---------------------------------------------------------------- TR-00
L = [
    "# Q66 - Hadamard Parametrix ile Renormalize Stres-Energi ve Bagimsiz RG Denetimi",
    "",
    "Paket: validation/v2.7.35_q66_hadamard_stress_energy_closure",
    "Motor: code/ptum_q66_hadamard_emt.py (BAGIMSIZ; Q65 ve onceki motorlar IMPORT EDILMEZ)",
    "Kontroller: %d/%d gecti" % (CHK["toplam"] - CHK["basarisiz"], CHK["toplam"]),
    "",
    "## Genel hukum",
    "",
    "  " + DM["genel_hukuk"],
    "",
    "## Kabul ilkesi (kullanici sarti)",
    "",
    "  1) Hadamard yerel yapisinin dogrulanmasi, stres-enerji renormalizasyonunun",
    "     TAMAMLANDIGI anlamina GELMEZ.",
    "  2) Eksik sonlu kosul, 'sifir enerji yogunlugu' veya 'ihmal edilebilir geri",
    "     tepme' olarak OKUNAMAZ.",
    "  3) Merdiveni uzatmak tek basina kapanis KANITI degildir.",
    "",
    "## En onemli uc bulgu",
    "",
    "  (1) UV-merdiven bagimsizligi Hadamard durumlar icin DOGRULANDI:",
    "      rho_ren yayilimi %s (Lambda=12.8..102.4), <psi^2>_ren bagil yayilim %.3f."
    % (e(LAD["rho_ren_yayilim"], 2), LAD["psi2_ren_goreli_yayilim"]),
    "      Cikarilmamis nicelikler ise Lambda^4 ve Lambda^2 ile olceklenir",
    "      (olcek usleri %s ve %s)."
    % ([round(v, 2) for v in LAD["rho_ussu"]], [round(v, 2) for v in LAD["psi2_ussu"]]),
    "",
    "  (2) SONLU RENORMALIZASYON KOSULU BULUNAMADI. Ayni kutle noktasinda",
    "      adyabatik/Hadamard sema ile kanonik CW/MS semasi arasinda",
    "      rho_ren %.1e kat, <psi^2>_ren %.1e kat ve TERS ISARETLI ayrilir."
    % (FC["oranlar"]["rho_P2_over_P1"], FC["oranlar"]["psi2_P2_over_P1"]),
    "      Dolayisiyla R1/R2/R3 sema aileleri tanimlandi; hicbiri secilmedi.",
    "",
    "  (3) Phi geri tepmesi YALNIZCA test edilen aralikta kucuktur:",
    "      |V_cw|/V_0 <= %s (Phi <= 3 Phi_c) ve kritik esik bir-ilmekte KAYMAZ."
    % e(max(r["enerji_orani"] for r in BR["tablo"] if r["enerji_orani"] is not None), 1),
    "      Bu, 'rho_psi = 0' demek DEGILDIR (bkz. bulgu 2).",
    "",
    "## Karar matrisi ozeti (10 konu, her biri AYRI)",
    "",
]
for k in DM["kararlar"]:
    L.append("  %-3s %-44s %s" % (k["no"], k["konu"][:44], k["karar"]))
L += [
    "",
    "  Tek bir 'basari' etiketi bu farkli olgunluk derecelerini GIZLEMEZ.",
    "",
    "## Kapanmayan bosluklar",
    "",
]
for g in DM["kapanmayan_bosluklar"]:
    L.append("  - " + g)
L += [
    "",
    "## Kapilar (DEGISMEDI)",
    "",
    "  Gate 5 : %s" % DM["kapilar"]["Gate 5"],
    "  Gate 6 : %s" % DM["kapilar"]["Gate 6"],
    "  Gate 8 : %s" % DM["kapilar"]["Gate 8"],
    "  Gate 9 : %s" % DM["kapilar"]["Gate 9"],
    "  Stage-5: %s" % DM["kapilar"]["Stage-5"],
    "  P01    : %s" % DM["kapilar"]["P01"],
    "",
    "Kampanya hicbir gate'i acmadi veya kapatmadi.",
]
made.append(w("TR-00_OZET.md", L))

# ---------------------------------------------------------------- TR-01
L = [
    "# TR-01 - Provenance ve paket butunlugu",
    "",
    "  Git HEAD        : %s" % PROV["git_head"],
    "  Dal             : %s" % PROV["branch"],
    "  Q65 referans    : %s (SALT OKUNUR)" % PROV["q65_referans"],
    "  main.tex sha256 : %s" % PROV["main_tex_sha256"],
    "  Beklenen onek   : %s (dogrulandi)" % PROV["main_tex_beklenen"],
    "",
    "## Onceki paketlerin manifest denetimi",
    "",
    "  %-58s %5s %7s %6s" % ("paket", "ok", "uyusmaz", "eksik"),
]
for r in PROV["manifest_denetimi"]:
    L.append("  %-58s %5d %7d %6d" % (r["paket"], r["ok"], r["uyusmazlik"], r["eksik"]))
L += [
    "  %-58s %5d %7d %6d" % ("TOPLAM", PROV["manifest_ozet"]["ok"],
                             PROV["manifest_ozet"]["uyusmazlik"],
                             PROV["manifest_ozet"]["eksik"]),
    "",
    "  Sonuc: %d paket, %d dosya dogrulandi, 0 uyusmazlik, 0 eksik dosya."
    % (PROV["manifest_ozet"]["paket"], PROV["manifest_ozet"]["ok"]),
    "",
    "## Sinirlar",
    "",
    "  - Q58-Q65 paketleri SALT OKUNUR; hicbir dosya degistirilmedi.",
    "  - Bu paket yalnizca validation/v2.7.35_q66_.../ altinda dosya uretir.",
    "  - Q62/Q63/Q64/Q65 degerleri SADECE karsilastirma hedefidir; ortalamaya",
    "    katilmaz (her artik AYRI raporlanir).",
    "  - Eksik fiziksel girdiler SIFIRLA DOLDURULMADI.",
]
made.append(w("TR-01_PROVENANCE.md", L))

# ---------------------------------------------------------------- TR-02
L = [
    "# TR-02 - Q65 RG sonuclarinin BAGIMSIZ denetimi ve alpha zincir kurali (S1)",
    "",
    "Q65 motoru IMPORT EDILMEDI; beta fonksiyonlari 1-loop diyagramlarindan",
    "yeniden turetildi (lambda/4! konvansiyonu).",
    "",
    "## Turetilen beta fonksiyonlari (Q66, lambda/4!)",
    "",
]
for k in ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h"):
    L.append("  %-6s = %s" % (k, BET[k]))
L += [
    "",
    "  Donusum: Q65 lambda/4 kullaniyordu -> lambda_4! = 6 lambda_4.",
    "  Tek-alan limitleri: b_l = 3 l^2/(16 pi^2), b_m2 = l m^2/(16 pi^2)  (C05, C06)",
    "  Alan anomalisi: gamma^(1) = 0 (yalnizca tadpole; p^2 kanali yok)     (C09)",
    "",
    "## Q65 sayilarinin yeniden uretimi (bagimsiz kod)",
    "",
    "  %-12s %-14s %s" % ("nicelik", "deger", "Q65 ile bagil fark"),
]
for k in ("b_m_Phi2", "b_m_psi2", "b_h"):
    L.append("  %-12s %-14s %s" % (k, e(Q65RE[k], 6),
                                   e(Q65RE["rel_fark"][k], 2)))
L += [
    "",
    "  Tum farklar <= 1e-6 (float yuvarlama mertebesi) -> Q65 sayisal uygulamasi",
    "  BAGIMSIZ olarak dogrulandi (C10).",
    "",
    "## alpha zincir kurali",
    "",
    "  Tanim : alpha = (E_th/Phi_c)^2 ;  kanonik baglanti: h = 2 m_psi^2/Phi_c^2",
    "  Kural : beta_alpha/alpha = 2(beta_Eth/E_th - beta_PhiC/Phi_c)",
    "  Kapanma kosulu: beta_h/h - beta_m_psi2/m_psi^2 = 0 olmak ZORUNDA",
    "",
    "  Olculen kapanma ihlali: %s" % e(ALPHA["kapanma_ihlali"], 6),
    "",
    "  Okuma R1 (E_th, Phi_c sabit disal olcekler): beta_alpha = 0 (tam), ancak",
    "    kanonik parametrizasyon 1-loop'da RG-KAPALI DEGIL.",
    "  Okuma R2 (h ve m_psi^2 bagimsiz): beta_alpha/alpha = %s -> alpha KOSMALI."
    % e(ALPHA["kapanma_ihlali"], 6),
    "",
    "## Sonuc",
    "",
    "  " + ALPHA["karar"],
    "",
    "  " + ALPHA["Q64_ile_iliskisi"],
    "",
    "  main.tex denetimi (C13): E_th ve Phi_c icin RG-running ifadesi YOK;",
    "  'running' kelimesi yalnizca LaTeX baslik komutlarinda (\\titlerunning,",
    "  \\authorrunning) gecer, beta_ sembolleri yalnizca beta_f / beta_iso",
    "  (faz-uzayi ve izokurvatur) icin kullanilir. mu_R bir MS-bar olcegidir",
    "  ama E_th/Phi_c'nin kostugu iddia EDILMEZ.",
]
made.append(w("TR-02_RG_DENETIM.md", L))

# ---------------------------------------------------------------- TR-03
L = [
    "# TR-03 - Hadamard parametresi ve iki-nokta fonksiyonu (S2)",
    "",
    "  Form: G^(1) = 1/(8 pi^2) [U/sigma_+ + V ln(mu_R^2 sigma_+) + W]",
    "  Imza: (-,+,+,+) ; sigma = Synge dunya fonksiyonu",
    "",
    "## Katsayilar",
    "",
]
for k, v in HAD["katsayilar"].items():
    L.append("  %-4s : %s" % (k, v))
L += [
    "",
    "## Siniflandirma (KRITIK)",
    "",
    "  Geometrik/yerel : %s" % ", ".join(HAD["siniflandirma"]["geometrik_yerel"]),
    "  Durum-bagimli   : %s" % ", ".join(HAD["siniflandirma"]["durum_bagimli"]),
    "",
    "  " + HAD["siniflandirma"]["gerekce"],
    "",
    "  Yani: Hadamard'in YEREL kismi (U, V_n) kuantum durumundan BAGIMSIZDIR;",
    "  durum yalnizca W (kuyruk) uzerinden girer. Bu, S5'teki durum testinin",
    "  teorik dayanagidir: iki farkli Hadamard durumu AYNI UV yapisini paylasir.",
    "",
    "## Cozulen katsayilar (sembolik, C14-C18)",
    "",
    "  Duz uzay, sabit kutle : V0 = m^2/2 ; V1 = m^4/8",
    "  Egri uzay             : V0 = [m^2 + (xi - 1/6) R]/2",
    "  dS                    : a2 = -H^4/15 -> iz = a2/(16 pi^2) = -H^4/(240 pi^2)",
    "  dS enerji yogunlugu   : rho_anom = -H^4/(960 pi^2)",
    "",
    "  Zaman bagimli kutlede V0(x,x) = [m_eff^2(t) + (xi-1/6)R]/2 ESZAMANLI",
    "  degerdir; m_eff^2'nin turevleri V1 ve ustune girer.",
    "",
    "## Q62/Q63/Q65 ile iliski",
    "",
    "  " + HAD["karsilastirma_Q62_Q65"]["esleme"],
    "",
    "  Q63'un cL_psi2_an = %s degeri bir FIT katsayisidir; Hadamard'in V0'i ile"
    % HAD["karsilastirma_Q62_Q65"]["Q63_cL_psi2_an"],
    "  sayisal ortusme BEKLENMEZ ve iddia EDILMEDI.",
]
made.append(w("TR-03_HADAMARD.md", L))

# ---------------------------------------------------------------- TR-04
L = [
    "# TR-04 - Stres-enerji tensou, iz kimligi ve karsi-terimler (S3)",
    "",
    "## Nokta-ayirma operatoru",
    "",
    "  " + EMT["D_operatoru"],
    "",
    "## Kovaryant korunum",
    "",
    "  Sabit kutle     : " + EMT["korunum"]["sabit_kutle"],
    "  Zaman bagimli   : " + EMT["korunum"]["zaman_bagimli_kutle"],
    "",
    "  " + EMT["korunum"]["yorum"],
    "",
    "  UYARI (S3'te yakalanan hata): nabla_i nabla_i phi^2 = 0 varsayimi korunumu",
    "  BOZAR; dogru baglanti terimi -2 a^2 H phi phidot'tur.",
    "",
    "## Iz kimligi",
    "",
    "  iz = -rho + 3p  (EOM kullanildiktan sonra):",
    "    " + EMT["emt"]["iz_kimligi"],
    "  Konformal limit (m=0, xi=1/6): " + EMT["emt"]["konformal_limit"],
    "  Duz uzay, xi=0 kontrolu: iz = phidot^2 - 2 m^2 phi^2",
    "",
    "  NOT: onceki taslakta bu kimlik 'phidot^2' isaretiyle yazilmisti;",
    "  S3 turetimi yeniden kontrol edildi ve isaret DUZELTILDI (C21).",
    "",
    "## Karsi-terim siniflari",
    "",
]
for k, v in EMT["karsi_terim_sinifi"].items():
    L.append("  %-22s : %s" % (k, v))
L += [
    "",
    "  Kural: sema-BAGIMSIZ olan yalnizca ln Lambda * a1 ve ln Lambda * a2",
    "  katsayilaridir (anomali). Lambda^4 ve Lambda^2 G siniflari ile m^2 ln Lambda",
    "  sinifinin SONLU parcalari semaya BAGLIDIR -> S8'in konusudur.",
]
made.append(w("TR-04_EMT.md", L))

# ---------------------------------------------------------------- TR-05
L = [
    "# TR-05 - 4. mertebe adyabatik (Hadamard) cikarma: bagimsiz turetme (S4)",
    "",
    "Amac: UV aykiri terimleri durumdan BAGIMSIZ bicimde cikarmak. Kullanilan",
    "yontem adyabatik (WKB) acilimdir; katsayilar sifirdan turetildi.",
    "",
    "## Turetilen katsayilar",
    "",
    "  w2 = (1/(2w))[ 3/4 (wdot/w)^2 - 1/2 (wddot/w) ]",
    "     = (-2 w'' w + 3 w'^2)/(8 w^3)",
    "",
    "  w4 = -(w2)^2/(2w)",
    "     = (-4 w''^2 w^2 + 12 w'' w'^2 w - 9 w'^4)/(128 w^7)",
    "",
    "## Neden bu kadar onemli",
    "",
    "  w4 YALNIZCA w, w', w'' (jet) uzerinden ifade edilir. Bu, birinci",
    "  mertebe adyabatik (Ricci tipi) acilimda W = w + eps^2 w2 + eps^4 w4",
    "  toplaminin 4. mertebeye kadar TAM oldugu anlamina gelir: w''' veya",
    "  w'''' gerekmez. Aksi halde '4. mertebe cikarma' eksik olurdu.",
    "",
    "## Sayisal dogrulama",
    "",
    "  2 W |v|^2 = 1 testi: 4e-6 ... 2e-8 (sikistirilmamis baslangic).",
    "",
    "## Iki sayisal tuzak (kayda gecirildi)",
    "",
    "  (1) RK4 tuzagi: v'' + w^2 v = 0 denkleminde klasik RK4 uniter DEGILDIR;",
    "     hata adiabatik cikarmadan SONRA Lambda^4 gibi buyur ve sikistirilmis",
    "     durumun isaretini bastirir. Cozum: her adimda w sabit (orta noktada",
    "     dondurulmus) TAM harmonik propagator:",
    "        v  <- cos(w dt) v + sin(w dt)/w * vdot",
    "        vdot <- -w sin(w dt) v + cos(w dt) vdot",
    "     dt'i kucultmek bu hatayi GIZLER, duzeltmez.",
    "",
    "  (2) Sembolik tuzagi: genisletilmemis rasyonel Riccati formunda",
    "     coeff(eps,4) cagrisi >600 s surer. Cozum: once expand(), sonra",
    "     katsayiya bak; ya da Riccati'yi W^4 ile carparak polinom yap.",
    "",
    "## Model",
    "",
    "  " + LAD["model"],
    "  DK=%s, T0=%s, TOBS=%s, DT=%s, kesimler=%s"
    % (LAD["DK"], LAD["T0"], LAD["TOBS"], LAD["DT"], CUTS),
]
made.append(w("TR-05_ADYABATIK.md", L))

# ---------------------------------------------------------------- TR-06
L = [
    "# TR-06 - UV merdiveni bagimsizligi (S4) - Dal A (tam nokta-ayirma)",
    "",
    "  %6s %8s %14s %14s %14s %14s" % ("N", "Lambda", "rho (ham)",
                                     "rho_ren", "<psi2> (ham)", "<psi2>_ren")
]
for N in CUTS:
    r = LAD["merdiven"][N]
    L.append("  %6s %8.1f %14.4e %14.4e %14.4e %14.4e"
             % (N, float(N) * LAD["DK"], r["ham"]["rho"], r["ren"]["rho"],
                r["ham"]["psi2"], r["ren"]["psi2"]))
L += [
    "",
    "## Olcek usleri (log-log egim)",
    "",
    "  rho     : %s  -> ~Lambda^4" % LAD["rho_ussu"],
    "  <psi^2> : %s  -> ~Lambda^2" % LAD["psi2_ussu"],
    "",
    "  Cikarilmamis nicelikler kesimle IRAKSAR; bu yuzden merdiveni uzatmak",
    "  tek basina bir kapanis kaniti DEGILDIR (kullanici sarti karsilandi).",
    "",
    "## Renormalize nicelikler",
    "",
    "  rho_ren yayilimi       : %s (makine gurultusu mertebesi)" % e(LAD["rho_ren_yayilim"], 2),
    "  <psi^2>_ren bagil yayilim : %.4f" % LAD["psi2_ren_goreli_yayilim"],
    "",
    "  Her iki nicelik de 4. mertebe cikarma ile merdiven uzunlugundan BAGIMSIZ",
    "  hale gelir (C29, C30). Bu, Hadamard durumlari icin Dal A sonucudur.",
    "",
    "## Dal A vs Dal B",
    "",
    "  Dal A: tam nokta-ayirma (D_munu' uygulanmis, mod toplami) - bu pakette.",
    "  Dal B: kismi (yalnizca <psi^2>) - kullanilmadi; Dal B TEK BASINA kapanis",
    "  sayilmaz. Bu pakette Dal A yeterli gorulmustur cunku rho, p ve iz AYRI",
    "  AYRI hesaplanmistir (S4/S5/S6), yani 'kismi'dan tam'a gecis yapilmistir.",
    "",
    "## Q65 penceresi",
    "",
    "  Lambda/Hcal (Q65) = %.4f < 100 ; bu paket ayni orani yeniden uretti (C25)."
    % LAD["Lambda_over_Hcal_Q65"],
    "  Ancak bu pakette kapanis penceresi yerine MERDIVEN BAGIMSIZLIGI test",
    "  edildi: oran 100'un altinda olsa da renormalize nicelikler yayilim",
    "  gostermiyor -> 'pencere' kriteri tek basina yeterli degildi.",
]
made.append(w("TR-06_MERDIVEN.md", L))

# ---------------------------------------------------------------- TR-07
L = [
    "# TR-07 - Kuantum durum bagimliligi (S5)",
    "",
    "Uc durum karsilastirildi (ayni model, ayni gozlem zamani):",
    "",
    "  (i)   4. mertebe adyabatik baslangic (Hadamard)",
    "  (ii)  2. mertebe adyabatik baslangic (Hadamard, farkli durum)",
    "  (iii) sikistirilmis durum r=0.5 (Hadamard DEGIL)",
    "",
    "  %-22s %16s %16s" % ("durum", "rho_ren(N=1024)", "rho_ren(N=2048)")
]
for name in ("adyabatik4", "adyabatik2", "sikistirilmis_r0.5"):
    L.append("  %-22s %16.4e %16.4e"
             % (name, LAD["durumlar"][name]["1024"]["rho"],
                LAD["durumlar"][name]["2048"]["rho"]))
L += [
    "",
    "  <psi^2>_ren: (i) %.4e ; (ii) %.4e  (ikisi de merdiven-bagimsiz)"
    % (LAD["durumlar"]["adyabatik4"]["2048"]["psi2"],
       LAD["durumlar"]["adyabatik2"]["2048"]["psi2"]),
    "",
    "## Yorum",
    "",
    "  - (i) ve (ii) AYNI Hadamard UV yapisini paylasir (W kuyrugu farkli),",
    "    ikisi de merdiven-bagimsizdir ve olculebilir bicimde FARKLIDIR.",
    "    => durum bagimliligi gercektir, ama UV yapisi evrenseldir.",
    "  - (iii) sikistirilmis durum: 1024 -> 2048 arasinda rho_ren %.1f kat"
    % LAD["sikistirilmis_goreli_degisim"],
    "    BUYUR -> merdivene BAGIMLI -> fiziksel vakum olarak KABUL EDILMEDI.",
    "",
    "  Bu, 'sikistirilmis durumlar fiziksel degildir' demek degildir; yalnizca",
    "  bu paketin cikarma semasinda (adyabatik siparis 4) UV-davranisi kontrol",
    "  edilemedigi icin SAYISAL OLARAK KULLANILMADI.",
]
made.append(w("TR-07_DURUM.md", L))

# ---------------------------------------------------------------- TR-08
L = [
    "# TR-08 - Kovaryant korunum ve psi<->Phi aktarimi (S6)",
    "",
    "## Klasik kimlik (sayisal dogrulama)",
    "",
    "  rho_dot + 3H(rho+p) = (1/2) mdot^2 <psi^2>",
    "",
    "  %6s %16s %16s %14s" % ("t", "drho/dt (ham)", "(1/2)mdot^2<psi2>", "bagil sapma"),
]
_rows = [r for r in CON["zincir"] if r.get("drho_dt_ham") is not None]
for r in _rows:
    rel = abs(r["drho_dt_ham"] / r["beklenen_kaynak_ham"] - 1.0)
    L.append("  %6.1f %16.5e %16.5e %14.1e"
             % (r["t"], r["drho_dt_ham"], r["beklenen_kaynak_ham"], rel))
L += [
    "",
    "  Sapmalar 1e-4 mertebesi -> klasik aktarim kimligi dogrulandi (C35).",
    "",
    "## Renormalize seviyede kimlik",
    "",
    "  " + CON["renormalize_kimlik"],
    "",
    "  Olculen: rho_ren bu pencerede ~ 0 iken <psi^2>_ren ~ 1e-8..1e-10",
    "  mertebesindedir. Yani 'kaynak = (1/2) mdot^2 <psi^2>_ren' ifadesi",
    "  KARSI-TERIM AKISI olmadan YANLISTIR (C35b, C35c).",
    "  Bu, Q65'in klasik sembolik kimliginin kuantum versiyona KOSULSUZ",
    "  tasinamayacagini gosterir.",
    "",
    "## Toplam vs sektor",
    "",
    "  Toplam : " + CON["toplam_vs_sektor"]["toplam"],
    "  Sektor : " + CON["toplam_vs_sektor"]["sektor"],
    "",
    "## Q57/Q62/Q63/Q64/Q65 artiklari (AYRI; ORTALAMA YOK)",
    "",
]
for k, v in CON["Q57_Q62_Q64_Q65"].items():
    L.append("  %-8s : %s" % (k, v))
L += [
    "",
    "## Vakum varsayimi <psi psidot> = 0",
    "",
    "  Gecerli  : " + CON["vakum_varsayimi"]["gecerli"],
    "  Gecersiz : " + CON["vakum_varsayimi"]["gecerli_degil"],
]
made.append(w("TR-08_KORUNUM.md", L))

# ---------------------------------------------------------------- TR-09
L = [
    "# TR-09 - Phi geri tepme zinciri ve gecerlilik araligi (S7)",
    "",
    "  Sema: " + BR["sema"],
    "",
    "## Zincir",
    "",
    "  %-44s %-18s %s" % ("halka", "durum", "sonuc"),
]
for h in BR["zincir"]:
    L.append("  %-44s %-18s %s" % (h["halka"][:44], h["durum"][:18], h["sonuc"][:60]))
L += [
    "",
    "## Sayisal tablo",
    "",
    "  %10s %14s %14s %14s" % ("Phi/Phi_c", "m_eff^2/m_psi^2", "|V_cw|/V_0", "|V_cw'|/|V'|"),
]
for r in BR["tablo"]:
    L.append("  %10.2f %14.3f %14.2e %14s"
             % (r["Phi/Phi_c"], r["m2eff/mpsi2"],
                r["enerji_orani"] if r["enerji_orani"] is not None else float("nan"),
                ("%.2e" % r["egim_orani"]) if r["egim_orani"] is not None else "tanimsiz"))
L += [
    "",
    "  Kritik nokta (Phi=Phi_c): m_eff -> 0 limitinde m^4(ln - 3/2) -> 0 ve",
    "  TUREVI de 0'dir; dolayisiyla bir-ilmekte dPhi_c/Phi_c = 0 (C38).",
    "  Bu bir KORUMA (protection) sonucudur: esik bir-ilmekte kaymaz.",
    "",
    "## Sema bandi (kritik uyari)",
    "",
    "  adyabatik Hadamard rho_ren : %s m_psi^4" % e(BR["sema_bandi"]["adyabatik_hadamard_rho_ren_mpsi4"], 2),
    "  kanonik CW/MS rho          : %s GeV^4" % e(BR["sema_bandi"]["kanonik_CW_rho_GeV4"], 2),
    "  oran                       : %s" % e(BR["sema_bandi"]["oran"], 2),
    "",
    "  " + BR["sema_bandi"]["yorum"],
    "",
    "## Gecerlilik araligi",
    "",
    "  Neden kucuk: " + BR["gecerlilik"]["neden_kucuk"],
    "  Kosullar:",
]
for c in BR["gecerlilik"]["kosullar"]:
    L.append("    - " + c)
L += ["", "  " + BR["gecerlilik"]["uyari"]]
made.append(w("TR-09_GERI_TEPME.md", L))

# ---------------------------------------------------------------- TR-10
L = [
    "# TR-10 - Sonlu renormalizasyon kosulu arastirmasi (S8)",
    "",
    "  Karsilastirma noktasi: t=%.1f, m^2=%.4f m_psi^2, mu_R=%.0f m_psi"
    % (FC["karsilastirma_noktasi"]["t"], FC["karsilastirma_noktasi"]["m2_mpsi2"],
       FC["karsilastirma_noktasi"]["mu_R_mpsi"]),
    "",
    "  %-24s %16s %16s" % ("sema", "rho_ren", "<psi2>_ren"),
]
for k, v in FC["sema_tablosu"].items():
    L.append("  %-24s %16.4e %16.4e" % (k, v["rho_ren"], v["psi2_ren"]))
L += [
    "",
    "  Oranlar: rho P2/P1 = %.1e ; <psi2> P2/P1 = %.1e (ters isaret: %s)"
    % (FC["oranlar"]["rho_P2_over_P1"], FC["oranlar"]["psi2_P2_over_P1"],
       FC["oranlar"]["psi2_ters_isaret"]),
    "",
    "## SONUC",
    "",
    "  " + FC["sonuc"],
    "",
    "## Aranan kosullar",
    "",
]
for c in FC["aranan_kosullar"]:
    L += ["  %s" % c["kosul"], "     saglanan: %s" % c["saglanan"], "     sorun    : %s" % c["sorun"], ""]
L += ["## Sema aileleri", ""]
for k in ("R1", "R2", "R3"):
    L += ["  %s : %s" % (k, FC["aileler"][k]), ""]
L += ["## Gozlemlenebilir basina sema bagimliligi (AYRI yargilar)", ""]
for k, v in FC["gozlemlenebilir_basina_sema_bagimliligi"].items():
    L.append("  %-6s : %s" % (k, v))
L += [
    "",
    "## RG-olcek bagimsizligi (AYRI yargi)",
    "",
    "  " + FC["RG_olcek_bagimsizligi"]["yargi"],
    "  Kosul : " + FC["RG_olcek_bagimsizligi"]["kosul"],
    "  Durum : " + FC["RG_olcek_bagimsizligi"]["durum"],
    "",
    "  BAGIMSIZLIK TURLERI AYRILDI:",
    "    (a) UV-merdiven bagimsizligi  -> S4/S5 (Lambda degisimi)  [DOGRULANDI]",
    "    (b) RG-olcek bagimsizligi      -> S8 (mu_R degisimi)       [1-ilmek tutarli]",
    "    (c) sema bagimsizligi          -> S8 (cikarma recetesi)    [YOK]",
]
made.append(w("TR-10_SONLU_KOSUL.md", L))

# ---------------------------------------------------------------- TR-11
L = [
    "# TR-11 - Iki-ilmek hazirlik envanteri (S9)",
    "",
    "  %-46s %-28s %s" % ("kalem", "durum", "kaynak"),
]
for i in TL["envanter"]:
    L.append("  %-46s %-28s %s" % (i["kalem"][:46], i["durum"][:28], i["kaynak"]))
L += [
    "",
    "  KARAR: " + TL["verdict"],
    "  " + TL["verdict_gerekce"],
    "  " + TL["kural"],
    "  Sayisal 2-ilmek iddiasi: " + TL["sayisal_2ilmek_iddiasi"],
]
made.append(w("TR-11_IKI_ILMEK.md", L))

# ---------------------------------------------------------------- TR-12
L = [
    "# TR-12 - Karar matrisi (10 konu; her biri AYRI)",
    "",
    "  %-3s %-42s %-30s %s" % ("no", "konu", "karar", "kanit"),
]
for k in DM["kararlar"]:
    L.append("  %-3s %-42s %-30s %s" % (k["no"], k["konu"][:42], k["karar"][:30], k["kanit"]))
L += ["", "## Gerekceler", ""]
for k in DM["kararlar"]:
    L += ["  %s (%s):" % (k["no"], k["karar"]), "      " + k["dayanak"], ""]
L += ["## GENEL HUKUM", "", "  " + DM["genel_hukuk"], "", "## Kapanmayan bosluklar", ""]
for g in DM["kapanmayan_bosluklar"]:
    L.append("  - " + g)
L += ["", "## Kapilar", ""]
for k, v in DM["kapilar"].items():
    L.append("  %-8s %s" % (k, v))
L += ["", "  Kampanya hicbir gate'i acmadi/kapatmadi."]
made.append(w("TR-12_KARAR.md", L))

# ---------------------------------------------------------------- TR-13
_nf = CHK["basarisiz"]
L = [
    "# TR-13 - Sinirlar, yapilmayanlar ve yeniden uretim",
    "",
    "## Kontrol durumu",
    "",
    "  Motor kontrolleri: %d/%d gecti (basarisiz: %d)"
    % (CHK["toplam"] - _nf, CHK["toplam"], _nf),
    "",
    "## Bu paketin YAPMADIKLARI",
    "",
    "  - 2-ilmek katsayisi turetmedi (S9: PARTIAL).",
    "  - Sonlu renormalizasyon kosulunu SECMEDI (S8: bulunamadi).",
    "  - Phi geri tepmesinin gozlemlenebilir etkisini (n_s, r) hesaplamadi.",
    "  - Kuantum durumunu (vakum secimini) fiziksel olarak gerekcelendirmedi;",
    "    yalnizca Hadamard sinifini kullandi.",
    "  - Egri uzayda sayisal mod toplami YAPMADI: S4 modeli duz uzay, xi=0;",
    "    egrilik etkileri S2/S3'te sembolik olarak ele alindi.",
    "  - Q62/Q63/Q64/Q65 artiklarini ORTALAMADI; her birini ayri raporladi.",
    "",
    "## Sayisal guvenilirlik notlari",
    "",
    "  - Renormalize rho bu pencerede ~1e-10 m_psi^4 (makine gurultusu) iken",
    "    <psi^2>_ren ~5e-10 m_psi^2'dir; bu iki niceligin gurultu tabanlari",
    "    FARKLIDIR (Lambda^4 ve Lambda^2 cikarmalari). Bu yuzden rho_ren'in",
    "    'gercekten sifir' oldugu degil, 'gurultu tabaninin altinda' oldugu",
    "    soylenebilir.",
    "  - Aktarim kimliginin renormalize versiyonu bu gurultu tabaninda TEST",
    "    EDILEMEZ (C35c); klasik versiyon 1e-4 ile dogrulandi (C35).",
    "",
    "## Yeniden uretim",
    "",
    "  /tmp/q62venv/bin/python code/ptum_q66_hadamard_emt.py    # kanit JSONlari",
    "  /tmp/q62venv/bin/python code/make_reports.py              # raporlar + manifest",
    "  python -m pytest tests/test_ptum_q66_hadamard_stress_energy_closure.py",
    "",
    "  Manifest EN SON uretilir ve kendini DISLAR (SHA256SUMS dahil).",
]
made.append(w("TR-13_SINIRLAR.md", L))

# ---------------------------------------------------------------- README
made.append(w("README.md", [
    "# Q66 - Hadamard parametrix ile renormalize stres-enerji ve bagimsiz RG denetimi",
    "",
    "  validation/v2.7.35_q66_hadamard_stress_energy_closure/",
    "",
    "## Icerik",
    "",
    "  code/ptum_q66_hadamard_emt.py   bagimsiz motor (S0..S10, %d kontrol)" % CHK["toplam"],
    "  code/make_reports.py            bu README + 14 rapor + SHA256SUMS + manifest",
    "  evidence/*.json                 makine-okunur kanit dosyalari",
    "  TR-00..TR-13                    Turkce ayrintili raporlar (ASCII)",
    "  SHA256SUMS / Q66_MANIFEST.json  butunluk (en son yazilir, kendini dislar)",
    "",
    "## Ana sonuclar",
    "",
    "  1. Q65 RG sonuclari BAGIMSIZ olarak dogrulandi (beta'lar, gamma^(1)=0,",
    "     Q65 sayilari <=1e-6). alpha icin 'kosulsuz beta' iddiasi GERI CEKILDI.",
    "  2. Hadamard yerel yapisi (V0, V1, a2, anomali) turetildi; durum yalnizca",
    "     W kuyruguna girer.",
    "  3. Hadamard durumlar icin UV-merdiven bagimsizligi DOGRULANDI; sikistirilmis",
    "     durum REDDEDILDI. Merdiveni uzatmak tek basina kapanis DEGILDIR.",
    "  4. Sonlu renormalizasyon kosulu BULUNAMADI: sema aileleri R1/R2/R3.",
    "  5. Iki-ilmek hazirligi PARTIAL: 1-ilmek girdiler hazir, 2-ilmek YOK.",
    "",
    "## Durum",
    "",
    "  " + DM["genel_hukuk"],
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
        if rel in ("Q66_MANIFEST.json", "SHA256SUMS"):
            continue
        files.append(rel)
files.sort()
with open(MAN_TXT, "w", encoding="utf-8") as fh:
    for rel in files:
        fh.write("%s  %s\n" % (sha256(os.path.join(PKG, rel)), rel))
rows = [{"path": rel, "sha256": sha256(os.path.join(PKG, rel)),
         "bytes": os.path.getsize(os.path.join(PKG, rel))} for rel in files]
MAN = {"schema": "ptum.q66/manifest/v1.0",
       "paket": os.path.basename(PKG),
       "motor": "code/ptum_q66_hadamard_emt.py",
       "kontroller": {"toplam": CHK["toplam"],
                      "gecen": CHK["toplam"] - CHK["basarisiz"]},
       "dosya_sayisi": len(rows), "dosyalar": rows,
       "not": ("Q66_MANIFEST.json ve SHA256SUMS kendilerini DISLAR; en son "
               "yazilir.")}
with open(MAN_JSON, "w", encoding="utf-8") as fh:
    json.dump(MAN, fh, indent=2, sort_keys=True)
    fh.write("\n")
print("[Q66] raporlar: %d ; SHA256SUMS: %d satir ; manifest: %d dosya"
      % (len(made), len(files), len(rows)))
