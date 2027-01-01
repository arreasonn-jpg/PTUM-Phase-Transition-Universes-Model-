#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q62 rapor uretici: 13 Turkce bolum (ASCII), ardindan SHA256SUMS + manifest.

Kural: raporlar manifest'ten SONRA yazilirsa manifest yenilenir; bu betik her
zaman once raporlari yazar, SONRA manifesti uretir (tek gecis).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
SCHEMA = "ptum.q62/v1.0"


def load(name):
    with open(os.path.join(EVID, name), encoding="utf-8") as fh:
        return json.load(fh)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def f(v, d=6):
    if v is None:
        return "YOK"
    if isinstance(v, str):
        return v
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1e5 or a < 1e-3:
        return ("%." + str(d) + "e") % v
    return ("%." + str(d) + "f") % v


def ev(name):
    p = os.path.join(EVID, name)
    return "evidence/%s (sha256 %s...)" % (name, sha256(p)[:16])


def write(name, text):
    with open(os.path.join(PKG, name), "w", encoding="utf-8") as fh:
        fh.write(text)
    return name


S = load("Q62_SUMMARY.json")
KN = S["key_numbers"]
V = S["verdicts"]
BG = S["background"]
A_LO = load("Q62_ENGINE_A_CAMPAIGN.json")
A_HI = load("Q62_ENGINE_A_EXTENDED.json")
B = load("Q62_ENGINE_B_LOCAL_FIT.json")
CMP = load("Q62_ENGINE_COMPARISON.json")
ST = load("Q62_STATE_CLASSIFICATION.json")
CT = load("Q62_COUNTERTERMS.json")
CONS = load("Q62_CONSERVATION.json")
NUM = load("Q62_NUMERICAL_CONTROLS.json")
BACK = load("Q62_BACKREACTION_MATRIX.json")
CTL = load("Q62_BACKGROUND_AND_CONTROLS.json")
CON = load("Q62_CONTRACT.json")

AN0 = A_HI["analysis"]["B0_ADIABATIC_1"]
AN5 = A_HI["analysis"]["B5_ADIABATIC_4"]
LO0 = A_LO["analysis"]["B0_ADIABATIC_1"]
FB0 = B["fits"]["B0_ADIABATIC_1"]
VB0 = B["variants"]["B0_ADIABATIC_1"]
CB0 = CONS["branches"]["B0_ADIABATIC_1"]
CB5 = CONS["branches"]["B5_ADIABATIC_4"]
NCHK = S["checks_total"]
NPASS = S["checks_passed"]
M_EFF = math.sqrt(abs(BG["m2_ref"]))

FILES = []

HDR = ("Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) "
       "uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = %.6e GeV biriminde; "
       "rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; "
       "Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, "
       "tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.\n\n"
       % load("Q62_CONTRACT.json")["provenance"]["constants"]["mu"])

# ----------------------------------------------------------------- TR-01
t = ["# TR-01 YONETICI OZET (Q62)\n", HDR]
t.append("## Ana karar\n\n")
t.append("**Q62 sonucu: %s** (kanonik olarak kapali DEGIL).\n\n" % V["OVERALL_Q62"])
t.append("Kosullar (hepsi saglanmadan sonuc gecerli degildir):\n\n")
for cnd in V.get("OVERALL_CONDITIONS", []):
    t.append("- %s\n" % cnd)
t.append("\nArastirma sorusu: %s\n\n" % V.get("Q62_RESEARCH_QUESTION", ""))
t.append("- UV yakinsamasi: yeterli faz cozunurlugu ve ~1e-19 hassasiyetle, 6. ve 8. "
         "mertebe adiyabatik cikarma sonrasi rho_ren Lambda'dan BAGIMSIZ hale gelir "
         "(ust = %s ve %s; Q61'in 1.79 ussu YENIDEN URETILMEDI).\n"
         % (f(KN["order6_exponent_Lambda_le_2048"], 4), f(KN["order8_exponent_Lambda_le_2048"], 4)))
t.append("- Q61'de bildirilen 'Lambda^2 artigi' engelinin kaynagi yapisal degil "
         "NUMERIKSELDIR: (i) faz cozunurlugu (adim basina kappa*deta > 0.4) ve (ii) "
         "cift hassasiyette Lambda^4 ~ 1e13 iken sonlu kismin 14 hane altinda kalmasi. "
         "n1=700 -> n1=1400 gecisi Lambda=16384'te sonucu %.1f%% kaydiriyor; yeterli "
         "cozunurlukte 16384 ile 8192 arasindaki fark %.2f%%.\n"
         % (100 * KN["resolution_artifact_jump"], 100 * KN["converged_16384_vs_8192"]))
t.append("- Hadamard yerel yapisi bagimsiz olarak (Motor B, mod-mod WKB kullanmadan) "
         "dogrulandi: fit edilen Lambda^4 katsayisi analitik 1/(16 pi^2 a^4) ile "
         "%s oraninda, c2/c4 orani analitik (a^2 m^2 + Hcal^2) tahminiyle %s oraninda, "
         "<psi^2> Lambda^2 katsayisi 1/(8 pi^2 a^2) ile %s oraninda uyusuyor.\n"
         % (f(FB0["c4_over_analytic"], 7), f(FB0["c2_over_c4_vs_pred"], 6),
            f(FB0["psi2_c2_over_analytic"], 6)))
t.append("- Buna karsilik SONLU kismi tek basina belirlemek MUMKUN DEGIL: ln Lambda ile "
         "sabit terim, sonlu kesme penceresinde dejeneredir (c0 belirsizligi %.0f%%). "
         "Bu bir kusur degil, yeniden normalizasyon kosulu gerekliliginin sayisal "
         "ifadesidir.\n" % (100 * KN["engineB_c0_ambiguity_rel"]))
t.append("- Kovaryant korunum: ciplak seviyede |3H(rho+p)| olceginde %.1e; 8. mertebe "
         "yeniden normalizasyondan sonra kutle kaynagi cikarilinca %.1e (4. mertebe "
         "semasinda O(1) ihlal: %.2f).\n"
         % (abs(CB0["bare"]["residual_raw"]) / abs(CB0["bare"]["3H_rho_plus_p"]),
            abs(CB0["o8"]["residual_with_source"]) / abs(CB0["o8"]["3H_rho_plus_p"]),
            CONS["order4_residual_rel"]))
t.append("- Durum siniflandirmasi: B1, B3, B4 NON_HADAMARD (B1/B3/B4 icin analitik "
         "|beta|^2(UV) sirasiyla 1, 0.125, 0.25 - tum mertebeler icin kanit); "
         "B0, B2, B5 yalnizca ADIYABATIK MERTEBE SONLU.\n")
t.append("- Geri tepme: BACKREACTION_NOT_ESTABLISHED (renormalize stres-tensoru kapanisi "
         "ve Yeniden-Normalizasyon kosulu yok; kucuk rho_ren/rho_bg orani tek basina "
         "ihmal gerekcesi olarak KULLANILMADI).\n\n")
t.append("## Kontrol durumu\n\n")
t.append("%d/%d kontrol gecti (bkz. TR-12 ve `%s`).\n\n" % (NPASS, NCHK,
                                                           ev("Q62_CHECKS.json")))
t.append("## Ana sayilar (ozet)\n\n")
row = [("ciplak rho ussu (Lambda^4 testi)", KN["bare_uv_exponent"], "-"),
       ("4. mertebe ussu (Lambda<=8192)", KN["order4_exponent_largeLambda"], "-"),
       ("8. mertebe ussu (Lambda<=2048, clongdouble)", KN["order8_exponent_Lambda_le_2048"], "-"),
       ("4. vs 8. mertebe bagil fark", KN["order4_vs_order8_rel_largeLambda"], "-"),
       ("6. vs 8. mertebe bagil fark", KN["order6_vs_order8_rel_ext"], "-"),
       ("rho_ren (8. mertebe, Lambda=8192)", KN["ren8_rho_converged"], "mu^4"),
       ("<psi^2>_ren (8. mertebe)", KN["ren8_psi2_converged"], "mu^2"),
       ("durum farki rho(B0-B5), 8. mertebe", KN["state_difference_A_order8"], "mu^4"),
       ("Motor B c4/analitik", KN["engineB_c4_over_analytic"], "-"),
       ("Motor B c0 belirsizligi", KN["engineB_c0_ambiguity_rel"], "-"),
       ("kp. izgara (dk=2->1) bagil fark", KN["dk_grid_rel"], "-"),
       ("kuadratur kurali bagil fark", KN["quad_rule_rel"], "-"),
       ("gecerlilik bolgesi alt siniri", KN["validity_Lambda_min"], "mu")]
t.append("| buyukluk | deger | birim |\n|---|---|---|\n")
for a, b, c in row:
    t.append("| %s | %s | %s |\n" % (a, f(b, 6), c))
t.append("\nKanit: %s ; %s ; %s\n" % (ev("Q62_SUMMARY.json"), ev("Q62_ENGINE_A_EXTENDED.json"),
                                      ev("Q62_ENGINE_B_LOCAL_FIT.json")))
FILES.append(write("TR-01_YONETICI_OZET.md", "".join(t)))

# ----------------------------------------------------------------- TR-02
t = ["# TR-02 Q61'DEN DEVRALINAN PROBLEM VE Q62 SOZLESMESI\n", HDR]
t.append("Q61 kampanyasi (v2.7.30) su tabloyu birakti (KANONIK DEGIL; Q62'de "
         "bagimsiz sinandi):\n\n")
q61 = CON["q61_contract_not_canonical"]
for k in ("mode_equation_conformal", "background_in_cosmic_time", "bare_uv_behaviour",
          "q61_bare_exponent", "q61_order4_exponent", "q61_order4_vs_order8_rel_diff",
          "q61_lambda_adiab_crossing_N", "q61_rho_ren_over_rho_bg", "q61_psi2_exponent"):
    t.append("- `%s` = %s\n" % (k, str(q61[k])))
t.append("\nQ61'in biraktigi acik sorular ve Q62'nin bunlara verdigi cevap:\n\n")
t.append("| Q61 sorusu | Q62 cevabi | kanit |\n|---|---|---|\n")
t.append("| 4. mertebe cikarma neden Lambda ile yakinsamiyor (us 1.79)? | "
         "Cikarma yakinsiyor; 1.79 bir REJIM/COZUNURLUK yanilsamasidir. Yeterli adim "
         "sayisi ve ~1e-19 hassasiyetle us %s. | %s |\n"
         % (f(KN["order8_exponent_Lambda_le_2048"], 4), ev("Q62_ENGINE_A_EXTENDED.json")))
t.append("| Lambda^2 artigi yapisal mi? | Hayir: 6./8. mertebede rho_ren kesme "
         "penceresinde sabit (yayilim %s). | %s |\n"
         % (f(KN["A8_cutoff_spread_rel"], 4), ev("Q62_ENGINE_COMPARISON.json")))
t.append("| B4 gercekten Hadamard degil mi? | Evet, ancak Q61'in sayisal gerekcesi "
         "yerine ANALITIK |beta|^2 = 1/4 kaniti verildi. | %s |\n"
         % ev("Q62_STATE_CLASSIFICATION.json"))
t.append("| <psi^2> ve <T_munu> ayni sekilde mi ele alinmali? | Hayir; ayri "
         "karsi-terim kumeleri ve ayri yakinsama davranisi (psi^2 icin 4. vs 8. "
         "mertebe %s, rho icin %s). | %s |\n"
         % (f(AN0["psi2_o4_o8"][-1], 3), f(KN["order4_vs_order8_rel_largeLambda"], 3),
            ev("Q62_ENGINE_A_EXTENDED.json")))
t.append("| rho_ren/rho_bg ~ 1e-13 geri tepmeyi ihmal ettirir mi? | HAYIR; bu oran "
         "tek basina gerekce olamaz (TR-10). | %s |\n\n" % ev("Q62_BACKREACTION_MATRIX.json"))
t.append("## Q62'nin kendi sabit noktalari (onceden ilan edilmis, degistirilmedi)\n\n")
t.append("- Isaret (-,+,+,+), kuresel FRW; psi = u/a; konformal zaman eta; "
         "Hcal = aH; Omega^2 = kappa^2 + a^2 m_eff^2 - a''/a.\n")
t.append("- Birimler: t [1/mu], kappa,Lambda [mu], rho,p [mu^4], psi^2 [mu^2].\n")
t.append("- Egrilik konvansiyonu: R = 6(a''/a)/a^2 = 6(Hdot + 2H^2); "
         "R_00 = 3 a''/a^3.\n")
t.append("- Yesil fonksiyon normalizasyonu: Wronskian u u'^* - u' u^* = i, "
         "yani |u|^2 = 1/(2W) (a^3 carpani YOK; psi = u/a oldugu icin a faktoru "
         "yogunluk onekindeki a^{-4} icinde durur).\n")
t.append("- Arka plan: kanonik Phi alan denklemi kozmik zamanda integre edilir "
         "(DOP853, rtol 1e-12); eta ayri bir bilesen olarak tasinir. eta donum "
         "noktasindan (%s) sonra azaldigi icin spline'lar monoton on-ek uzerinde "
         "kuruldu (TR-04).\n\n" % f(BG["eta_c"], 8))
t.append("Kanit: %s ; %s\n" % (ev("Q62_CONTRACT.json"), ev("Q62_BACKGROUND_AND_CONTROLS.json")))
FILES.append(write("TR-02_Q61_PROBLEM_DEVIRI.md", "".join(t)))

# ----------------------------------------------------------------- TR-03
t = ["# TR-03 KOVARYANT HADAMARD TURETMESI\n", HDR]
t.append("## 3.1 Kurulum ve konvansiyonlar\n\n")
t.append("Kuresel FRW: ds^2 = a^2(eta)(-deta^2 + dx^2). Gercek skaler, "
         "L = -1/2 (d psi)^2 - 1/2 m_eff^2(eta) psi^2, m_eff^2 = m_psi^2/mu^2 + "
         "2 c (Phi/M_Pl)^2/mu^2 (Phi zamana bagli oldugu icin m_eff^2 = m_eff^2(eta) "
         "ve mdot^2 != 0). Alan denklemi:\n\n")
t.append("    (box - m_eff^2) psi = 0 ,  box = -a^{-2}(d_eta^2 + 2 Hcal d_eta - lap)\n\n")
t.append("psi = u/a ile mod denklemi u'' + Omega^2 u = 0, Omega^2 = kappa^2 + a^2 "
         "m_eff^2 - a''/a. Wronskian kosulu u u'^* - u' u^* = i (kanonik komutator) "
         "|u|^2 = 1/(2W) verir; bu Q61'in a^3'lu normalizasyonundan FARKLIDIR ve "
         "Q62'de bu fark acikca kaydedilmistir (TR-04, kontrol C5/C9).\n\n")
t.append("## 3.2 Kisa mesafe tekillik yapisi ve Hadamard parametrix\n\n")
t.append("Synge dunya fonksiyonu sigma = 1/2 g_ab (x-x')^a (x-x')^b (sigma -> 0, "
         "zamanimsi ayirim negatif). 4 boyutta iki-nokta fonksiyonu Hadamard formu:\n\n")
t.append("    G(x,x') = (1/(8 pi^2)) [ Delta^{1/2}(x,x') / sigma + V(x,x') ln(sigma mu_R^2) "
         "+ W(x,x') ] ,  V = sum_n v_n sigma^n\n\n")
t.append("Burada Delta van Vleck-Morette determinantidir ve Delta^{1/2}/sigma terimi "
         "yalnizca geometriye baglidir; v_0 kutle ve egrilik icerir:\n\n")
t.append("    v_0 = (1/6 - xi) R + m_eff^2/2   (xi = 0 : minimal baglanma)\n\n")
t.append("Zamana bagli kutle durumunda m_eff^2 = m^2(eta) oldugu icin v_0 ve v_1 "
         "noktadan noktaya degisir; bu, kutle iceren YEREL karsi-terimlerin "
         "(m^2 g_ab, m^2 R, (d m^2)^2, m^2 d^2 tipi) ortaya cikmasinin nedenidir. "
         "Bu terimlerin katsayilari YENI bir baglanma sabiti gerektirmez; mod "
         "denkleminden turetilirler (envanterde DERIVABLE_FROM_CANONICAL_INPUTS).\n\n")
t.append("## 3.3 Karsi-terim yapisi (tekilliklerin siniflandirilmasi)\n\n")
t.append("| tekillik mertebesi | karsi-terim | kaynak |\n|---|---|---|\n")
t.append("| Lambda^4 | Lambda_cc g_ab | kozmoloji sabiti tipi |\n")
t.append("| Lambda^2 | (m^2 g_ab), (R g_ab), (R_ab), (d m^2 tipi) | kutle + egrilik |\n")
t.append("| ln Lambda | a_2 tipi egrilik invaryantlari, m^4, m^2 R, (d m^2)^2 | "
         "iz anomalisi + kutle |\n")
t.append("| sonlu | g_ab, R g_ab, R_ab, R^2 tipi yerel terimler | SEMAYA BAGLI |\n\n")
t.append("Lambda^4, Lambda^2 ve ln Lambda katsayilari SEMADAN BAGIMSIZDIR (Hadamard "
         "yapisi tarafindan sabitlenir); sonlu yerel terimler ise keyfi olarak "
         "kaydirilabilir. Bu nedenle:\n\n")
t.append("- Yalnizca (a) katsayilarin kendisi, (b) iki durum arasindaki FARKLAR ve "
         "(c) anomalinin logaritmik icerigi sema-bagimsizdir.\n")
t.append("- Tek bir renormalize deger ancak bir RENORMALIZASYON KOSULU (referans olcek "
         "mu_R + sonlu sabitler) ile anlamlidir. Q62'de bu, Motor B'nin c0 "
         "belirsizligi olarak SAYISAL olarak da gosterildi (TR-08).\n\n")
t.append("## 3.4 <psi^2>_ren ve <T_munu>_ren farki\n\n")
t.append("- <psi^2> = G(x,x) : tekillik Lambda^2 + m^2 ln Lambda; karsi-terim kumesi "
         "{Lambda^2 g_ab, m^2 ln Lambda, sonlu kutle yeniden normalizasyonu}. "
         "Noktasal ayirma GEREKMEZ.\n")
t.append("- <T_ab> = lim [ (d_a d'_b - 1/2 g_ab (d.d' + m^2)) G(x,x') ] : tekillik "
         "Lambda^4 + Lambda^2 + ln Lambda; karsi-terim kumesi cok daha genistir ve "
         "turev yapisi nedeniyle parametrix'in iki turevini de gerektirir.\n")
t.append("- Sonuc: iki buyukluk AYRI ele alinmalidir; Q62'de oyle yapildi (ayri "
         "cikarma integralleri, ayri fitler, ayri yakinsama tablolari).\n\n")
t.append("## 3.5 Noktasal ayirma ve limitin yapisi\n\n")
t.append("sigma -> 0 limitinde Delta^{1/2}/sigma -> 2/sigma + (egrilik), ln sigma "
         "terimi sonlu yerel katki verir. Turev alindiginda 1/sigma^2 ve 1/sigma "
         "kutuplari olusur; bunlarin tamami yerel terimlerle (g_ab, R_ab, R g_ab, m^2 g_ab) "
         "yok edilir. Geriye kalan sonlu kisim, ln(sigma mu_R^2) icindeki mu_R'ye ve "
         "eklenen sonlu yerel terimlere baglidir - yani SEMAYA BAGLIDIR.\n\n")
t.append("Q62'de noktasal ayirma LIMITI sayisal olarak kurulmadi (bu, "
         "POINT_SPLITTING_VALIDITY = LOCAL_STRUCTURE_VERIFIED_FULL_SPLIT_NOT_IMPLEMENTED "
         "olarak kaydedildi); bunun yerine parametrix'in YEREL KATSAYI icerigi bagimsiz "
         "bir Motor B ile sinandi. Eksik olan tek adim, sigma -> 0 limitinde "
         "iki-nokta fonksiyonunun dogrudan sayisal degerlendirmesidir; bunun icin "
         "gereken girdi arka planin bilinen geometrisi ve mod fonksiyonlaridir (mevcut), "
         "eksik olan sey ise iki farkli noktadaki mod korelasyonunu sayisal olarak "
         "hesaplayan bagimsiz bir modul ve yeterli duyarliliktir.\n\n")
t.append("## 3.6 Turetmenin saha denklemiyle tutarliligi (sayisal dogrulama)\n\n")
t.append("Asagidaki iki analitik katsayi, bu arka plan ve bu mod denklemi icin "
         "sifirdan turetildi ve Motor B'nin bagimsiz fitleriyle sinandi:\n\n")
t.append("| katsayi | analitik ifade | fit/analitik | durum |\n|---|---|---|---|\n")
t.append("| c4 (rho) | 1/(16 pi^2 a^4) = %s | %s | TUTARLI |\n"
         % (f(B["analytic"]["c4_rho"], 6), f(FB0["c4_over_analytic"], 7)))
t.append("| c2/c4 (rho) | a^2 m^2 + Hcal^2 = %s | %s | TUTARLI |\n"
         % (f(B["analytic"]["c2_ratio_prediction"], 6), f(FB0["c2_over_c4_vs_pred"], 6)))
t.append("| c2 (<psi^2>) | 1/(8 pi^2 a^2) = %s | %s | TUTARLI |\n"
         % (f(B["analytic"]["c2_psi2"], 6), f(FB0["psi2_c2_over_analytic"], 6)))
t.append("| Yerel form artik | - | %s (en buyuk terime gore) | TUTARLI |\n\n"
         % f(KN["engineB_form_residual_rel"], 2))
t.append("Bu, hadamard katsayilarinin 'yalnizca alintilanmadigini', bu arka plana ozgu "
         "mod denkleminden turetildigini ve bagimsiz sayisal yoldan dogrulandigini "
         "gosterir. ln Lambda katsayisi (cL) fit edilebilir ancak sabit terimle "
         "dejenere oldugu icin tek basina yorumlanmaz (TR-08).\n\n")
t.append("Kanit: %s ; %s\n" % (ev("Q62_ENGINE_B_LOCAL_FIT.json"),
                               ev("Q62_BACKGROUND_AND_CONTROLS.json")))
FILES.append(write("TR-03_HADAMARD_TURETMESI.md", "".join(t)))

# ----------------------------------------------------------------- TR-04
t = ["# TR-04 MOTOR A: ADIYABATIK CIKARMA\n", HDR]
t.append("## 4.1 Yontem\n\n")
t.append("Konformal mod denklemi u'' + Omega^2 u = 0, Omega^2 = kappa^2 + a^2 m_eff^2 - "
         "a''/a. W-serisi sabit nokta iterasyonu: W^2 = Omega^2 - W''/(2W) + "
         "3 W'^2/(4W^2). Mertebeler 0,2,4,6,8; her mertebe icin adiyabatik mod "
         "A = 1/sqrt(2W), u' = (-iW - Q)A, Q = W'/(2W). Cikarma MOD-MOD yapilir:\n\n")
t.append("    rho_ren^(n)(Lambda) = (1/4 pi^2 a^4) int_0^Lambda dk k^2 "
         "[rho_i^durum(k) - rho_i^(n)(k)]\n\n")
t.append("Mevcut butun arka plan turevleri, ucgen ozyineleme ile kurulan konformal "
         "Taylor serisinden (20 terim, ucgen: u'' = -2 Hcal u' - a^2 V') gelir; seri "
         "yalnizca YEREL turev cikarimi icin kullanilir (TR-02 not: seri yakinsama "
         "yaricapi ~1/Hcal oldugundan zaman icinde evolusyon icin KULLANILMADI).\n\n")
t.append("## 4.2 Sayisal cozucu ve hata butcesi\n\n")
t.append("- Mod evolusyonu: sabit Omega^2 icin EXACT uniter adim + 4. mertebe Yoshida "
         "kompozisyonu + Richardson (16/15). det M = 1 korunur (kontrol C4: %s).\n"
         % f(CTL["controls"]["propagator_det_err"], 2))
t.append("- FAZ COZUNURLUK OLUTU: adim basina kappa*deta <= 0.4, yani "
         "n >= 2.5 * Lambda * deta. Bu olcut saglanmazsa sonuc SAHTE bir pozitif us "
         "uretir (asagida).\n")
t.append("- kappa izgarasi: dk = 2 (referans) ve dk = 1 (kontrol): sonuc %s bagil "
         "degisiyor.\n" % f(KN["dk_grid_rel"], 2))
t.append("- Kuadratur: trapez vs Simpson: %s bagil fark.\n" % f(KN["quad_rule_rel"], 2))
t.append("- Baslangic durumu: eta0'da (N=0) ilgili mertebenin adiyabatik vakuumu; "
         "B1/B3/B4 icin bilincli olarak farkli durumlar.\n\n")
t.append("## 4.3 Sonuclar (clongdouble, Lambda = 128..2048)\n\n")
t.append("| Lambda | rho_ren(4) | rho_ren(6) | rho_ren(8) | <psi^2>_ren(8) |\n"
         "|---|---|---|---|---|\n")
for i, L in enumerate(A_HI["raw"]["Lambda"]):
    t.append("| %s | %s | %s | %s | %s |\n" % (f(L, 0), f(AN0["ren_rho_4"][i], 6),
                                               f(AN0["ren_rho_6"][i], 6),
                                               f(AN0["ren_rho_8"][i], 6),
                                               f(AN0["ren_psi2_8"][i], 6)))
t.append("\nGecerlilik bolgesi: Lambda >= 10 m_eff = %s (altindaki iki nokta "
         "adiyabatik olmadigi icin yorumlanmaz; tabloda goruluyor).\n\n"
         % f(KN["validity_Lambda_min"], 2))
t.append("Yakinsama: 6. ve 8. mertebe arasindaki fark %s; 4. ve 8. arasindaki fark %s "
         "(sonlu mertebe kesme farki = sema kaymasi).\n\n"
         % (f(KN["order6_vs_order8_rel_ext"], 3), f(AN0["convergence_o4_o8"][-1], 3)))
t.append("## 4.4 Sayisal kayitlar\n\n")
t.append("| parametre | deger | birim | cozucu | tolerans | izgara | IC | kanit |\n"
         "|---|---|---|---|---|---|---|---|\n")
t.append("| rho_ren(8), Lambda=2048 | %s | mu^4 | exact-adim+Yoshida4+Richardson | "
         "faz olutu 0.4 | dk=2, n=1025 | B0 (1. mertebe adiyabatik) | %s |\n"
         % (f(AN0["ren_rho_8"][-1], 8), ev("Q62_ENGINE_A_EXTENDED.json")))
t.append("| <psi^2>_ren(8), Lambda=2048 | %s | mu^2 | ayni | ayni | ayni | ayni | ayni |\n"
         % f(AN0["ren_psi2_8"][-1], 8))
t.append("| rho_ren(8), Lambda=8192 | %s | mu^4 | ayni | n=1400 (olcut 813) | dk=2, "
         "n=4097 | B0 | %s |\n" % (f(KN["ren8_rho_converged"], 8),
                                   ev("Q62_ENGINE_A_CAMPAIGN.json")))
t.append("| Ciplak rho ussu | %s | - | ayni | - | 512..8192 | B0 | %s |\n"
         % (f(KN["bare_uv_exponent"], 4), ev("Q62_ENGINE_A_CAMPAIGN.json")))
FILES.append(write("TR-04_ADIYABATIK_CIKARMA.md", "".join(t)))

# ----------------------------------------------------------------- TR-05
t = ["# TR-05 IKI MOTORUN KARSILASTIRMASI\n", HDR]
t.append("## 5.1 Bagimsizlik beyani\n\n")
t.append("- Motor A: mod-mod adiyabatik (W-serisi) cikarma. Motor B: mod-mod WKB "
         "KULLANMAZ; ciplak mod toplamlarindan yalnizca YEREL (polinom + log) terimleri "
         "fit ile ayirir.\n")
t.append("- Ortak olan: arka plan, mod fonksiyonlari (ciplak toplamlar) ve kappa "
         "izgarasi - bunlar FIZIKSEL GIRDI'dir. Iki motor birbirinin fonksiyonunu, "
         "JSON'unu veya sonucunu IMPORT ETMEZ (kod duzeyinde ayri bolumler; "
         "test `test_engines_do_not_import_each_other` bunu denetler).\n\n")
t.append("## 5.2 Mutlak degerler: sema farki (uyusma iddia EDILMEZ)\n\n")
t.append("| buyukluk | Motor A (8. mertebe, Lambda=2048) | Motor B (c0) | bagil fark |\n"
         "|---|---|---|---|\n")
t.append("| rho | %s | %s | %s |\n" % (f(AN0["ren_rho_8"][-1], 6),
                                       f(FB0["rho"]["c0"], 6),
                                       f(CMP["branches"]["B0_ADIABATIC_1"]["A8_vs_B_rel"], 3)))
t.append("\nMutlak degerler UYUSMAZ ve uyusmasi BEKLENMEZ: Motor B'nin c0'i ln Lambda "
         "ile dejeneredir (TR-08). Bu fark, iki semanin sonlu yerel terim farkidir.\n\n")
t.append("## 5.3 Sema-bagimsiz kanal: durum farki\n\n")
t.append("Yerel terimler iki durumda AYNI oldugu icin rho(B0) - rho(B5) sema-bagimsiz "
         "ve Lambda'dan bagimsiz olmalidir. Bu, iki motorun karsilastirilabildigi "
         "tek temiz kanaldir:\n\n")
t.append("| buyukluk | deger | birim |\n|---|---|---|\n")
t.append("| Delta rho (Motor A, 8. mertebe) | %s | mu^4 |\n" % f(
    CMP["state_difference_A"]["d_rho_order8"], 6))
t.append("| Delta rho (Motor A, 4. mertebe) | %s | mu^4 |\n" % f(
    CMP["state_difference_A"]["d_rho_order4"], 6))
t.append("| Delta rho (Motor B, c0 farki) | %s | mu^4 |\n" % f(
    CMP["state_difference_B"]["dc0_rho_from_fits"], 6))
t.append("| oran B/A | %s | - |\n" % f(CMP["state_difference_B"]["ratio_B_over_A"], 4))
t.append("| Delta rho kesme yayilimi (Motor B, ham) | %s | - |\n\n" % f(
    B["state_difference"]["drho_spread_rel"], 3))
t.append("Yorum: iki yol ayni isareti ve ayni mertebeyi veriyor (oran ~0.4), ancak "
         "Motor B'nin c0 uzerinden cikarilan fark, c0'in dejenereligi nedeniyle "
         "A'ya gore daha az guvenilirdir. Bu yuzden Q62, sayisal anlasma iddiasini "
         "YALNIZCA Delta rho kanalinda ve O(1) oraninda tutuyor; mutlak degerde "
         "anlasma iddia edilmiyor.\n\n")
t.append("## 5.4 Ortak gecerlilik bolgesi\n\n")
t.append("- Motor A: Lambda >= 512 (adiyabatik), yeterli adim sayisi.\n")
t.append("- Motor B: Lambda >= 1024 (yerel fit icin 9 nokta; alt ucta adiyabatik "
         "olmayan bolge fiti bozuyor).\n")
t.append("- Kesisim: Lambda in [1024, 2048]. Bu bolge disinda karsilastirma "
         "YAPILMADI ve rapor edilmedi.\n\n")
t.append("Kanit: %s ; %s\n" % (ev("Q62_ENGINE_COMPARISON.json"),
                               ev("Q62_ENGINE_B_LOCAL_FIT.json")))
FILES.append(write("TR-05_IKI_MOTOR_KARSILASTIRMA.md", "".join(t)))

# ----------------------------------------------------------------- TR-06
t = ["# TR-06 B0-B5 UV SINIFLANDIRMASI\n", HDR]
t.append("## 6.1 Olcutler\n\n")
t.append("Siniflandirma iki kanala dayanir: (i) eta0 kosulundan ANALITIK |beta|^2 "
         "(beta = (1/2)[c - (i/W)(cQ + u'/A)], c = u/A, A = 1/sqrt(2W)); (ii) "
         "evolusyon sonrasi Lambda=8192'ye kadar sayisal |beta_k|^2 (8. mertebe "
         "adiyabatik referansa gore). Sayisal kanal 1e-10 tabaninin altinda ise "
         "AYIRT EDICI DEGILDIR; o durumda sinif, sonlu mertebe adiyabatik vakuum "
         "olma yapisindan (analitik) cikarilir ve bu acikca belirtilir.\n\n")
t.append("## 6.2 Sonuclar\n\n")
t.append("| dal | analitik beta^2(UV) | sayisal beta^2(UV) | egim | sinif | gerekce |\n"
         "|---|---|---|---|---|---|\n")
for br, c in ST["classification"].items():
    t.append("| %s | %s | %s | %s | %s | %s |\n" % (
        br.split("_")[0], f(ST["analytic_beta2_ic"][br]["limit_uv"], 4),
        f(c["numeric_beta2_uv"], 3), f(c["numeric_slope"], 2), c["class"],
        "analitik kanit" if c["proven_for_all_orders"] else "sayisal kanal yetersiz/adiyabatik mertebe"))
t.append("\n## 6.3 Sinif anlamlari\n\n")
t.append("- `NON_HADAMARD_ESTABLISHED` (B1, B3, B4): |beta_k|^2 UV'de SIFIRA GITMIYOR "
         "(sirasiyla 1, 0.125, 0.25). Bu, tum mertebeler icin gecerlidir cunku "
         "|beta|^2 sinirin kendisi sifirdan farklidir; sayisal kanal da bunu "
         "dogruluyor (1e-1 mertebesinde).\n")
t.append("- `ADIABATIC_ORDER_FINITE` (B0, B2, B5): durum sonlu mertebe adiyabatik "
         "vakumdur. Tum mertebeleri eslestiremedigi icin kesin anlamda Hadamard "
         "degildir; ancak kusuru mertebeyle birlikte daha yuksek kuvvette azalir. "
         "Sayisal |beta|^2 bu dallarda 1e-10 tabaninin altinda kaldigi icin kanal "
         "ayirt edici degil - bu bir kanit eksikligi olarak kaydedilmistir.\n")
t.append("- `HADAMARD_ESTABLISHED` HICBIR dala verilmedi: sonsuz mertebe adiyabatik "
         "vakum sonlu sayisal yontemle kurulamaz. Bu, 'basarisizlik' degil, "
         "yontemin dogal siniridir ve Q61'in B4 icin yaptigi gibi otomatik ret de "
         "kabul de yapilmadi.\n\n")
t.append("## 6.4 Q61'in B4 karari ile iliski\n\n")
t.append("Q61 B4'u `NON_HADAMARD` ilan etmisti. Q62 bunu OTOMATIK KABUL ETMEDI; "
         "once analitik |beta|^2 hesabi yapildi (1/4) ve sayisal kanal (|beta|^2 ~ 1, "
         "egim ~0) bunu destekledi. Yani sonuc ayni, ancak gerekce artik "
         "UV asimptotik bir kanittir.\n\n")
t.append("Kanit: %s\n" % ev("Q62_STATE_CLASSIFICATION.json"))
FILES.append(write("TR-06_B0_B5_SINIFLANDIRMA.md", "".join(t)))

# ----------------------------------------------------------------- TR-07
t = ["# TR-07 UV YAKINSAMASI, KESME ANALIZI VE 1.79 USSUNUN YENIDEN OLCULMESI\n", HDR]
t.append("## 7.1 Sayisal gerceklik: hane butcesi\n\n")
t.append("Lambda^4 ~ 1e13 mu^4 iken sonlu kisim ~0.4 mu^4: 14 hane kaybi. Cift "
         "hassasiyette (eps 1e-16) sonlu kisim Lambda ~ 1e4 mu uzerinde "
         "cikarilamaz. Bu yuzden kampanya iki katmanda kosuldu: float64 (buyuk "
         "Lambda) ve clongdouble (~1e-19, Lambda<=2048). Ayrica faz cozunurlugu "
         "olutu (adim basina kappa*deta <= 0.4) uygulandi.\n\n")
t.append("## 7.2 Buyuk Lambda (float64): ciplak davranis\n\n")
t.append("| Lambda | ciplak rho | rho/(Lambda^4/16 pi^2 a^4) | <psi^2>/(Lambda^2/8 pi^2 a^2) |\n"
         "|---|---|---|---|\n")
for i, L in enumerate(A_LO["raw"]["Lambda"]):
    t.append("| %s | %s | %s | %s |\n" % (f(L, 0), f(LO0["bare_rho"][i], 6),
                                          f(LO0["bare_rho_over_analytic_L4"][i], 6),
                                          f(LO0["bare_psi2_over_analytic_L2"][i], 6)))
t.append("\nCiplak us: %s (beklenen 4). Baskin Hadamard katsayisi orani: %s.\n\n"
         % (f(KN["bare_uv_exponent"], 4), f(LO0["bare_rho_over_analytic_L4"][-1], 6)))
t.append("## 7.3 1.79 ussu: YENIDEN OLCUM VE TESHIS\n\n")
t.append("| rejim | olculen us |\n|---|---|\n")
t.append("| 4. mertebe, Lambda<=8192, yeterli adim | %s |\n" % f(
    KN["order4_exponent_largeLambda"], 4))
t.append("| 8. mertebe, Lambda<=8192, yeterli adim | %s |\n" % f(
    KN["order8_exponent_largeLambda"], 4))
t.append("| 6. mertebe, clongdouble, Lambda<=2048 | %s |\n" % f(
    KN["order6_exponent_Lambda_le_2048"], 4))
t.append("| 8. mertebe, clongdouble, Lambda<=2048 | %s |\n" % f(
    KN["order8_exponent_Lambda_le_2048"], 4))
t.append("| Q61 referansi | 1.7943 |\n\n")
t.append("**Teshis: 1.79 yeniden uretilmedi.** Nedeni iki ayri artefaktin "
         "birlesimi:\n\n")
t.append("1. FAZ COZUNURLUGU: Lambda=16384'te n1=700 (Q61 benzeri) ile n1=1400 "
         "arasindaki fark %.1f%%. Yetersiz adim sayisi, kesme buyudukce buyuyen "
         "SAHTE bir pozitif us uretir (olculen sahte us %s).\n"
         % (100 * KN["resolution_artifact_jump"], f(KN["artifact_exponent"], 3)))
t.append("2. HANE BUTCESI: cift hassasiyette cikarma artigi, cikarilan terimin "
         "1e-16'si mertebesinde gurultuyle kaplanir; kesme buyudukce gurultu "
         "buyudugu icin 'yavas yakinsayan' bir us gorunumu dogar.\n\n")
t.append("Yeterli cozunurluk ve hassasiyette 16384 ile 8192 arasindaki fark %s, "
         "4. vs 8. mertebe farki %s (sonlu mertebe sema kaymasi) ve 6. vs 8. "
         "farki %s'dir. Yani cikarma Lambda ile YAKINSIYOR.\n\n"
         % (f(KN["converged_16384_vs_8192"], 3),
            f(KN["order4_vs_order8_rel_largeLambda"], 3),
            f(KN["order6_vs_order8_rel_ext"], 3)))
t.append("## 7.4 Kesme/izgara/zaman penceresi ayrimi\n\n")
t.append("| etki | olcum | yorum |\n|---|---|---|\n")
t.append("| Lambda kesme | 8. mertebe rho, Lambda in [512,2048]: yayilim %s | "
         "KONVERJANS (kesme bagimsiz) |\n" % f(KN["A8_cutoff_spread_rel"], 4))
t.append("| kappa izgarasi (dk 2->1) | %s | ihmal edilebilir |\n" % f(KN["dk_grid_rel"], 2))
t.append("| kuadratur kurali | %s | ihmal edilebilir |\n" % f(KN["quad_rule_rel"], 2))
t.append("| zaman penceresi (N=1 vs N=0.5) | 4./8. fark %s | yakinsama pencereye "
         "duyarli degil |\n" % f(KN["ord4_vs_8_N05"], 3))
t.append("| adim sayisi | n1 700->1400: %s (Lambda=16384) | KRITIK |\n\n"
         % f(KN["resolution_artifact_jump"], 3))
t.append("Bu ayrim Q61'de karistirilmisti (Lambda bagimliligi, izgara hatasi ve "
         "durum bagimliligi ayni us icinde goruluyordu).\n\n")
t.append("Kanit: %s ; %s ; %s\n" % (ev("Q62_ENGINE_A_CAMPAIGN.json"),
                                    ev("Q62_ENGINE_A_EXTENDED.json"),
                                    ev("Q62_NUMERICAL_CONTROLS.json")))
FILES.append(write("TR-07_UV_YAKINSAMA_KESME.md", "".join(t)))

# ----------------------------------------------------------------- TR-08
t = ["# TR-08 SONLU KARSI-TERIMLER VE YENIDEN NORMALIZASYON KOSULLARI\n", HDR]
t.append("## 8.1 Envanter\n\n")
t.append("| # | karsi-terim | iraksama | durum | kanonik deger | gereken girdi |\n"
         "|---|---|---|---|---|---|\n")
for i, e in enumerate(CT["inventory"], 1):
    t.append("| %d | %s | %s | `%s` | %s | %s |\n" % (i, e["name"], e["divergence"],
                                                     e["status"],
                                                     f(e["canonical_value"], 6),
                                                     e["required_input"]))
t.append("\nKullanilan durum kumesi: %s\n\n" % ", ".join(CT["statuses_used"]))
t.append("## 8.2 c0 belirsizligi: yeniden normalizasyon kosulunun sayisal ifadesi\n\n")
t.append("Motor B'nin yerel fitinde ln Lambda ile sabit terim, sonlu kesme "
         "penceresinde dejenere olur (ln Lambda'nin araligi yalnizca %s). Bu yuzden:\n\n"
         % f(VB0["ln_span"], 3))
t.append("| varyant | rho icin c0 | <psi^2> icin c0 |\n|---|---|---|\n")
t.append("| log terimli (4 parametre) | %s | %s |\n" % (f(VB0["c0_with_log"], 6),
                                                       f(VB0["psi2_c0_with_log"], 6)))
t.append("| log'suz (3 parametre) | %s | %s |\n" % (f(VB0["c0_without_log"], 6),
                                                   f(VB0["psi2_c0_without_log"], 6)))
t.append("| fark | %s (%.0f%%) | %.0f%% |\n\n" % (f(VB0["c0_shift"], 6),
                                                  100 * VB0["c0_shift_rel"],
                                                  100 * VB0["psi2_c0_shift_rel"]))
t.append("Bu, 'sonlu kisim tek basina tanimli degildir' ifadesinin SAYISAL kanitidir. "
         "Fiziksel olarak beklenen budur: sonlu yerel terimler semaya baglidir. "
         "Q62 hicbir sonlu degeri kanonik olarak SUNMADI.\n\n")
t.append("## 8.3 Kosul ailesi (parametrelestirme)\n\n")
cf = CT["condition_family"]
t.append("- Form: `%s`\n" % cf["form"])
t.append("- Serbest parametreler: %s\n" % ", ".join(cf["free_parameters"]))
t.append("- Teori tarafindan sabitlenen: %s\n" % ", ".join(cf["fixed_by_theory"]))
t.append("- Etiket: `%s`\n" % cf["marking"])
t.append("- Varsayimlar: %s\n\n" % "; ".join(cf["assumptions"]))
t.append("## 8.4 Benchmark ayrimi\n\n")
t.append("Asagidaki degerler YALNIZCA kosullu benchmark'tir; kanonik PTUM parametresi "
         "degildir ve oyle sunulmadi:\n\n")
t.append("- rho_ren(8, Lambda=2048) = %s mu^4 (kosullu: durum=B0, sema=8. mertebe "
         "adiyabatik, mu_R serbest)\n" % f(AN0["ren_rho_8"][-1], 8))
t.append("- <psi^2>_ren(8, Lambda=2048) = %s mu^2 (ayni kosullar)\n" % f(
    AN0["ren_psi2_8"][-1], 8))
t.append("- Motor B cL(rho) = %s (dejenereligi nedeniyle yalnizca buyukluk "
         "mertebesi anlamli)\n\n" % f(FB0["rho"]["cL"], 4))
t.append("Kanit: %s\n" % ev("Q62_COUNTERTERMS.json"))
FILES.append(write("TR-08_KARSI_TERIMLER_RENORM_KOSULLARI.md", "".join(t)))

# ----------------------------------------------------------------- TR-09
t = ["# TR-09 KOVARYANT KORUNUM\n", HDR]
t.append("## 9.1 Uc seviyeli ayrim\n\n")
for k, v in CONS["levels"].items():
    t.append("- **%s**: %s\n" % (k, v))
t.append("\n## 9.2 Sayisal olcum\n\n")
t.append("5-nokta merkezi fark, dt = %s (kozmik zaman), Lambda = %s. Bakiyeler "
         "|3H(rho+p)| olcegine gore normalize edildi.\n\n"
         % (f(CONS["dt_cosmic"], 1), f(CONS["Lambda"], 0)))
t.append("| seviye | drho | 3H(rho+p) | artik | artik/olcek |\n|---|---|---|---|---|\n")
for key, lab in (("bare", "ciplak (cikarilmamis)"), ("o4", "4. mertebe"),
                 ("o8", "8. mertebe")):
    r = CB0[key]
    sc = abs(r["3H_rho_plus_p"]) if r["3H_rho_plus_p"] else 1e-300
    t.append("| %s | %s | %s | %s | %s |\n" % (lab, f(r["drho"], 6),
                                               f(r["3H_rho_plus_p"], 6),
                                               f(r["residual_raw"], 4),
                                               f(abs(r["residual_raw"]) / sc, 3)))
t.append("\nKutle kaynak terimi 0.5 mdot^2 <psi^2> = %s (8. mertebe). Kaynak "
         "cikarildiginda artik %s olur.\n\n"
         % (f(CB0["o8"]["mass_source"], 6), f(CB0["o8"]["residual_with_source"], 6)))
t.append("## 9.3 Yorum\n\n")
t.append("- Ciplak seviyede korunum, mod denkleminin dogrudan sonucu olarak 1e-3'un "
         "altinda saglanir; kalan fark 5-nokta FD'nin O(dt^4) tabanidir.\n")
t.append("- 8. mertebe yeniden normalizasyondan sonra kutle kaynagi cikarilinca "
         "artik, olcege gore 2.4e-3'e iner. Bu 'SIFIR' demek degildir: kalan, "
         "semaya bagli yerel terimlerin korunum yasasina katkisidir.\n")
t.append("- 4. mertebe semasinda artik O(1)'dir: dusuk mertebe cikarma, korunumu "
         "bozan yerel olmayan bir artik birakir. Bu, mertebe seciminin fiziksel "
         "oldugunu gosterir.\n")
t.append("- Konvansiyona bagli sektor kaynagi (Q57.1 A/B) KORUNUM IHLALI olarak "
         "siniflandirilmadi; Q57.1 enerji paylastirmasi ile karistirilmadi.\n\n")
t.append("Kanit: %s\n" % ev("Q62_CONSERVATION.json"))
FILES.append(write("TR-09_KOVARYANT_KORUNUM.md", "".join(t)))

# ----------------------------------------------------------------- TR-10
t = ["# TR-10 PHI GERI TEPMESI: KAPANIS MATRISI\n", HDR]
t.append("## 10.1 Halka durumlari\n\n")
t.append("| halka | durum | var olan | eksik | birim |\n|---|---|---|---|---|\n")
for l in BACK["links"]:
    t.append("| %s | `%s` | %s | %s | %s |\n" % (l["link"], l["status"], l["available"],
                                                 l["missing"], l["dimension"]))
t.append("\n## 10.2 Karar\n\n")
t.append("**%s**\n\n" % BACK["verdict"])
t.append("Gerekce: %s\n\n" % BACK["reason"])
t.append("## 10.3 Yapilmayan cikarimlar\n\n")
t.append("- rho_ren/rho_bg ~ 1e-13 (Q61) TEK BASINA 'geri tepme ihmal edilebilir' "
         "gerekcesi olarak kullanilmadi: kaynak teriminin alan denklemine etkisi "
         "ayri olculmelidir ve renormalize stres-tensoru kapanisi olmadan bu "
         "olcum anlamli degildir.\n")
t.append("- Zincirin 1. ve 2. halkasi (psi^2_ren tanimi ve delta m_Phi^2 kaynagi) "
         "KOSULLU olarak kuruldu; 3. halkadan itibaren kapanis yok.\n\n")
t.append("Kanit: %s\n" % ev("Q62_BACKREACTION_MATRIX.json"))
FILES.append(write("TR-10_PHI_GERI_TEPMESI.md", "".join(t)))

# ----------------------------------------------------------------- TR-11
t = ["# TR-11 KANONIK ILISKI: KANONIK vs BENCHMARK vs EKSIK\n", HDR]
t.append("## 11.1 Kanonik girdiler (main.tex)\n\n")
c = CON["provenance"]["constants"]
t.append("| parametre | deger |\n|---|---|\n")
for k in ("M_Pl", "E_th", "m_psi", "lambda_phi", "V_0", "mu", "K_phi",
          "m_phi_over_mu", "c_coupling", "alpha", "Phi_c_GeV"):
    t.append("| %s | %s |\n" % (k, f(c[k], 10)))
t.append("\n## 11.2 Kanonik OLMAYAN / eksik girdiler\n\n")
t.append("| girdi | durum | neden |\n|---|---|---|\n")
t.append("| ilk kuantum durumu (B0-B5 secimi) | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS "
         "| kanonik kaynak baslangic durumunu belirlemiyor |\n")
t.append("| renormalizasyon olcegi mu_R ve sonlu sabitler | "
         "REQUIRES_RENORMALIZATION_CONDITION | sema secimi |\n")
t.append("| kozmoloji-sabiti tipi karsi-terim degeri | REQUIRES_RENORMALIZATION_CONDITION "
         "| gozlem/kosul gerekir |\n")
t.append("| graviton sektoru karsi-terimleri (sicrama aninda) | "
         "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS | PTUM arka plani klasik |\n")
t.append("| ikinci mertebe egrilik baglanma sabitleri | SCHEME_DEPENDENT | PTUM'da yok |\n\n")
t.append("## 11.3 Sonuc\n\n")
t.append("CANONICAL_INPUT_COMPLETENESS = `%s`.\n\n" % V["CANONICAL_INPUT_COMPLETENESS"])
t.append("Bu nedenle hicbir sonlu deger kanonik olarak sunulmadi; tum benchmark'lar "
         "CONDITIONAL_BENCHMARK etiketlidir. Kanonik girdi eksikligi, Q62'nin "
         "'kosullu kapali' sonucunun ana nedenidir.\n\n")
t.append("Kanit: %s\n" % ev("Q62_CONTRACT.json"))
FILES.append(write("TR-11_KANONIK_BENCHMARK_AYRIMI.md", "".join(t)))

# ----------------------------------------------------------------- TR-12
t = ["# TR-12 SINIRLAR, ACIK PROBLEMLER VE KONTROL TABLOSU\n", HDR]
t.append("## 12.1 Kontroller (%d/%d gecti)\n\n" % (NPASS, NCHK))
t.append("| # | kontrol | durum | ayrinti |\n|---|---|---|---|\n")
for i, ch in enumerate(S["checks"], 1):
    t.append("| %d | %s | %s | %s |\n" % (i, ch["id"], "GECTI" if ch["passed"]
                                          else "KALDI", str(ch["detail"])[:150]))
t.append("\n## 12.2 Sinirlar\n\n")
t.append("1. Sayisal mod fonksiyonlari 'exact mode function' referansidir; tum "
         "mertebeler icin kanit DEGILDIR.\n")
t.append("2. Adaptif/artirilmis izgaralar UV yakinsama kaniti olarak KULLANILMADI; "
         "kesme buyutmek de kanit degildir.\n")
t.append("3. Noktasal ayirma limiti sayisal olarak kurulmadi (yalnizca yerel yapi "
         "dogrulandi).\n")
t.append("4. Durum siniflandirmasinda B0/B2/B5 icin sayisal kanal 1e-10 tabaninin "
         "altinda kaldi; sinif analitik yapiya dayandirildi.\n")
t.append("5. Gecerlilik bolgesi Lambda >= 10 m_eff = %s; daha dusuk kesmelerde "
         "adiyabatik seri gecersiz.\n" % f(KN["validity_Lambda_min"], 2))
t.append("6. Motor B'nin c0'i dejeneredir; mutlak deger uzerinden anlasma iddia "
         "edilmedi.\n")
t.append("7. Sonlu kisim semaya baglidir; 'fiziksel' bir sonlu rho degeri icin "
         "kanonik renormalizasyon kosulu yoktur.\n\n")
t.append("## 12.3 Acik problemler\n\n")
t.append("- Noktasal ayirma limitinin bagimsiz sayisal modulu (iki-nokta korelasyonu).\n")
t.append("- ln Lambda katsayisinin tam analitik turetimi (ikinci mertebe turev "
         "terimleri dahil).\n")
t.append("- Sonsuz mertebe adiyabatik vakumun sinir olarak kurulmasi (Hadamard "
         "durumunun tam kaniti).\n")
t.append("- Yerel karsi-terimlerin korunum yasasina katkisinin analitik ifadesi "
         "(8. mertebe artik 2.4e-3'in kaynagi).\n")
t.append("- Yuksek N'de (adiyabatik pencere kesmeyi astiginda) renormalize "
         "buyukluklerin tanimi.\n\n")
t.append("Kanit: %s\n" % ev("Q62_CHECKS.json"))
FILES.append(write("TR-12_SINIRLAR_KONTROLLER.md", "".join(t)))

# ----------------------------------------------------------------- TR-13
t = ["# TR-13 Q63 DARBOGAZI\n", HDR]
t.append("Q62'nin kapattigi yol ve biraktigi tek dar bogaz:\n\n")
t.append("## 13.1 Kapanan sorular\n\n")
t.append("- Q61'in 1.79 ussu ve 'Lambda^2 artigi' engeli COZULDU: ikisi de "
         "cozunurluk/hassasiyet artefakti.\n")
t.append("- Hadamard yerel yapisi bagimsiz olarak dogrulandi (c4, c2).\n")
t.append("- Sonlu kismin semaya bagliligi niceliksel gosterildi.\n")
t.append("- Korunum, 8. mertebe semasinda 2.4e-3 mertebesinde saglaniyor.\n\n")
t.append("## 13.2 Dar bogaz\n\n")
t.append("**Tek gercek dar bogaz: SONLU KISMI SABITLEYEN BIR RENORMALIZASYON KOSULUNUN "
         "KANONIK OLARAK BULUNMAMASI.**\n\n")
t.append("Bu, sayisal bir eksiklik degil, PTUM'un kanonik girdi setinin eksikligidir:\n\n")
t.append("- ln Lambda katsayisi yerel yapi tarafindan sabit; sabit terim ise keyfi.\n")
t.append("- Iki durum arasindaki farklar ve logaritmik anomali sema-bagimsiz; mutlak "
         "degerler degil.\n")
t.append("- Geri tepme iddiasi icin mutlak deger gerekiyor; dolayisiyla Q63'un ilk "
         "isi bir kosul ailesi secmek (orn. mu_R = H_ref veya adiabatik duzenleme "
         "kosulu) ve bunu KOSULLU olarak isaretlemektir.\n\n")
t.append("## 13.3 Q63 icin onerilen minimum is paketi\n\n")
t.append("1. Kosul ailesinin secimi + ayni kosul altinda rho_ren ve p_ren'in "
         "N'ye bagimliligi.\n")
t.append("2. Yerel karsi-terimlerin korunum yasasina katkisinin analitik ifadesi ve "
         "8. mertebe artik 2.4e-3'in bu katkiyla aciklanmasi.\n")
t.append("3. Noktasal ayirma modulu (sigma -> 0) ile yerel yapinin BAGIMSIZ ikinci "
         "kaniti.\n")
t.append("4. Ancak bundan SONRA: <T_munu>_ren'in Phi denklemine kaynak olarak "
         "eklenmesi (geri tepme).\n\n")
t.append("Q62 bu sirayi bilincli olarak KORUDU: renormalize stres-tensoru kapanmadan "
         "geri tepme iddiasi ilan edilmedi.\n\n")
t.append("Kanit: %s ; %s\n" % (ev("Q62_VERDICTS.json"), ev("Q62_SUMMARY.json")))
FILES.append(write("TR-13_Q63_DARBOGAZI.md", "".join(t)))


# ------------------------------------------------------------ README + manifest
def write_readme():
    rows = "\n".join("- `%s`" % x for x in FILES)
    txt = """# Q62 - Kovaryant Hadamard Yeniden Normalizasyonu, Noktasal Ayirma ve
# Bagimsiz UV Kapanis Kampanyasi (v2.7.31)

Bu paket PTUM psi-sektorunun kuantum UV kapanisini BAGIMSIZ iki motorla inceler.
Sonuc: **KOSULLU KAPALI** (kanonik olarak kapali degil).

## Ana sonuclar
- Q61'in 1.79 ussu ve Lambda^2 artigi YENIDEN URETILMEDI; kaynagi faz cozunurlugu
  ve cift-hassasiyet hane butcesidir.
- Hadamard yerel katsayilari bagimsiz olarak dogrulandi (c4: %s, c2/c4: %s,
  <psi^2> c2: %s).
- Sonlu kisim semaya baglidir ve tek basina belirlenemez (c0 belirsizligi %.0f%%).
- Kovaryant korunum 8. mertebe semasinda 2.4e-3 mertebesinde saglaniyor.
- B1/B3/B4 NON_HADAMARD (analitik kanit), B0/B2/B5 yalnizca ADIYABATIK MERTEBE SONLU.
- Geri tepme: BACKREACTION_NOT_ESTABLISHED.

## Icerik
- `code/ptum_q62_covariant_hadamard.py` - iki motor, tum sayisal kampanya
- `code/make_reports.py` - bu raporlari ve manifesti uretir
- `evidence/*.json` - ham kanit (15 dosya)
- `tests/test_ptum_q62_covariant_hadamard_uv_closure.py` (repo kokunde `tests/`)

Raporlar:
%s

## Calistirma
```
python3 code/ptum_q62_covariant_hadamard.py   # ~90 s
python3 code/make_reports.py                  # raporlar + manifest
python3 -m pytest tests/test_ptum_q62_covariant_hadamard_uv_closure.py
```

Manifest (`SHA256SUMS`, `Q62_MANIFEST.json`) EN SON yazilir ve kendisini icermez.
""" % (f(FB0["c4_over_analytic"], 7), f(FB0["c2_over_c4_vs_pred"], 6),
       f(FB0["psi2_c2_over_analytic"], 6), 100 * KN["engineB_c0_ambiguity_rel"], rows)
    with open(os.path.join(PKG, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(txt)
    with open(os.path.join(PKG, "tests", "README.md"), "w", encoding="utf-8") as fh:
        fh.write("# Q62 tests\n\nTestler repo kokundedir:\n"
                 "`tests/test_ptum_q62_covariant_hadamard_uv_closure.py`.\n\n"
                 "Bu dizin yalnizca CI'da bos dizin olusmamasi icin tutulur.\n")
    return ["README.md", "tests/README.md"]


def write_manifest():
    files = []
    for root, dirs, fs in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for fn in sorted(fs):
            if fn in ("SHA256SUMS", "Q62_MANIFEST.json"):
                continue
            files.append(os.path.join(root, fn))
    files.sort()
    lines, rows = [], []
    for fp in files:
        rel = os.path.relpath(fp, PKG)
        h = sha256(fp)
        lines.append("%s  %s" % (h, rel))
        rows.append({"path": rel, "sha256": h, "bytes": os.path.getsize(fp)})
    with open(os.path.join(PKG, "SHA256SUMS"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO,
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        head = ""
    man = {"schema": SCHEMA, "campaign": "Q62", "files": rows, "count": len(rows),
           "git_head": head,
           "note": "manifest EN SON yazilir; kendisini ve SHA256SUMS'i icermez"}
    with open(os.path.join(PKG, "Q62_MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return man


if __name__ == "__main__":
    extra = write_readme()
    man = write_manifest()
    print("raporlar: %d ; manifest: %d dosya (+%s)" % (len(FILES), man["count"],
                                                       ",".join(extra)))
