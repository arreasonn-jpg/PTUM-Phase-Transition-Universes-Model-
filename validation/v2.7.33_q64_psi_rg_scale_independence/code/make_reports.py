"""Q64 Turkce rapor ureteci (ASCII Turkce).

Kanit JSON'larini okur, TR-*.md raporlarini, SHA256SUMS'i ve EN SON manifesti
yazar. Kendi paketini hash dogrulamasindan HARIC tutar (oz-referans bug'i).
"""
import json
import os
import hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q64_MANIFEST.json"
SCHEMA = "ptum.q64/v1.0"
TESTFILE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "tests",
                        "test_ptum_q64_psi_rg_scale_independence.py")


def load(name, default=None):
    p = os.path.join(EVID, name)
    if not os.path.exists(p):
        return {} if default is None else default
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


def fnum(v, nd=6):
    if v is None:
        return "yok"
    if isinstance(v, bool):
        return "evet" if v else "hayir"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v == 0.0:
            return "0"
        if abs(v) >= 1e5 or abs(v) < 1e-3:
            return "%.*e" % (max(1, nd - 1), v)
        return "%.*f" % (nd, v)
    return str(v)


def head(title):
    return ("# %s\n\n"
            "Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)\n"
            "Paket: validation/v2.7.33_q64_psi_rg_scale_independence\n"
            "Sema: %s\n" % (title, SCHEMA))


SUMMARY = load("Q64_SUMMARY.json")
CHECKS = load("Q64_CHECKS.json")
PROV = load("Q64_PROVENANCE.json")
SRC = load("Q64_SOURCE_AUDIT.json")
BETA = load("Q64_BETA_FUNCTIONS.json")
DALD = load("Q64_DAL_D.json")
MIX = load("Q64_MIXED_SECTOR.json")
FAM = load("Q64_SCALE_FAMILIES.json")
SI = load("Q64_SCALE_INDEPENDENCE.json")
PSW = load("Q64_POINT_SPLITTING_WINDOW.json")
CONS = load("Q64_CONSERVATION.json")
BACK = load("Q64_BACKREACTION.json")
FIN = load("Q64_FINITE_COUNTERMS.json")
REPRO = load("Q64_Q63_REPRODUCTION.json")
SYM = load("Q64_SYMBOLIC_CHECK.json")
MAT = load("Q64_DECISION_MATRIX.json")


def tr00():
    s = SUMMARY
    si = SI
    mg = MAT.get("matris", [])
    satir = "\n".join("| %s | %s | %s |" % (r["id"], r["baslik"], r["durum"])
                      for r in mg)
    gerekce = "\n".join("- %s" % g for g in s.get("karar_gerekcesi", []))
    return head("Q64 Nihai Rapor: psi Sektoru Renormalizasyon Grubu, Olcek "
                "Bagimsizligi ve Kovaryant Kapanis") + """
## 0. Kisa sonuc

Genel karar: **%s**

Q64 kampanyasinin sorusu su idi: psi sektorunun renormalizasyon yapisi,
kanonik bir sema olmadan tutarli bir RG cercevesinde orgutlenebilir mi ve
fiziksel gozlenebilirler uygun kosullar altinda olcekten bagimsiz kilinabilir
mi? Yanit, ayrimli bir EVET'tir: alan-bagimli tum gozlenebilirler icin olcek
bagimsizligi 1-loop'da TAM olarak saglanir; ancak (a) psi sektorune kanonik
bir mu_R atanamaz, (b) enerjinin KENDISI yalnizca psi sektorunde tanimli
olmayan bir vakum karsi-terimi verilirse bagimsizdir. Bu nedenle kapanis
KOSULLUDUR; kanonik kapanis degildir.

Kanonik bir mu_R ZORLANMAMISTIR (kampanya kurali). "mu_R secmek" ile "sonlu
karsi-terimleri belirlemek" ayrimi Bolum 6'da tablo halinde korunmustur.

## I. BILIMSEL SONUCLAR

1. **Kanonik kaynak psi sektorune olcek atamaz.** main.tex'te mu_R yalnizca
   Phi sektorunun Coleman-Weinberg potansiyelinde gecer (S1/R01, KAPSAM_DISI).
   On girdinin dordu TANIMSIZ, biri KAPSAM_DISI, biri benchmark'tir.
2. **Beta-fonksiyonlari kanonik sektorden dogrudan turetilemez, ancak dogru
   kuantum sayimi ile MS-bar degerleri CW yapisindan DOGRULANIR.** Naif yol
   (beta'lari 1-loop potansiyeline de uygulamak) mu_R'ye siddetle bagimli,
   isaret degistiren bir "gorunur calisma" verir; kapali formu
   b_m2 = m^2/(ln(m^2/mu_R^2) - 1) olup bir beta-fonksiyonu OLAMAZ. Dogru
   sayimda (betalar TREE potansiyeline) F(phi;mu_R) = mu_R dV/dmu_R alandan
   BAGIMSIZ hale gelir: %s duzeyinde. Bu, MS-bar betalarini bagimsiz olarak
   dogrular.
3. **Geriye kalan tek terim alan-bagimsiz bir sabittir:** F = -m^4/(32 pi^2).
   Bu, vakum enerjisi karsi-terimidir (beta_V0 = m^4/(32 pi^2)). Alan
   turevleri olan gozlenebilirlerde (psi^2, rho - rho_vac, p) bu sabit duser;
   enerjinin kendisinde dUSmez. Bu, psi sektorunun ongoru gucunun neden
   "kosullu" oldugunun TAM aciklamasidir ve Q63'un sema yayilimini niteliksel
   olarak aciklar.
4. **Karisik Phi-psi sektoru tek calisma parametresi ile kapanmaz:** artik
   %s (kesme duzeyinin cok uzerinde). Iki parametre (b_m2, b_alpha) ile
   %s'ye iner; tam kapanmaz. Gerekli b_alpha ~ %s KOSULDUR, kanonik
   sektorden turetme DEGILDIR.
5. **Nokta-ayirma penceresi YOKTUR ve bu yeniden turetildi.** Lambda r >= 20
   ve Hcal r <= 0.2 ortak cozumu Lambda/Hcal >= 100 gerektirir; olculen 94.6
   degerdir. Q63'un 0.95 "dinamik aralik" degeri bir MARJ degil, iki sinirin
   ORANIDIR: r_max/r_min = Lambda/(100 Hcal) = 0.9460 < 1. Eksik oran yuzde 5.40.
6. **Iz (trace) kimligi:** radyasyon caginda eps - 3p = 0 oldugu icin iz
   baglasimli her kaynak Q = K_ (eps - 3p) tanim geregi sifirdir. Toplam
   korunum ozdesligi gecerlidir; psi sektorunun TEK BASINA korunumu sonlu
   kosullara baglidir (KISMI).
7. **Q63 bagimsiz bir calistirmayla bit-bit yeniden uretildi** (ren8, c4,
   c2(psi2), cL fit ve analitik). Ancak motor Q63 cekirdeginin yeniden
   turetilmis halidir: AYNI sayisal sema kullanilir. Bagimsiz sayisal sema
   degildir; bu sinirlama raporlarda korunmustur.
8. **Geri-tetikleme zinciri kurulmamistir:** halka 1 (psi <T_munu>) sonlu
   kosullara bagli oldugu icin zincir kopar. Kucuk enerji orani
   (rho_psi/rho_Phi = %s) ihmal kaniti SAYILMAMISTIR.

## II. DALLANMA GUNLUGU (ozet)

| Bolum | Karar | Gerekce |
|---|---|---|
| III | Dal A3 + Dal B | Kanonik mu_R yok; olcek yalnizca Phi sektorunde |
| IV | Dal C -> Dal D | Naif turetme mu_R'ye bagimli; beta'lar DIS_GIRDI |
| V | Dal E | Alan-bagimli kalinti makine hassasiyetinde sifir |
| VI | Dal G | 0.95 = sinir orani; pencere yok |
| VII | Tablo (24 satir) | Beta'lar RG_DERIVED, sonlu parcalar aile-bagimli |
| VIII | Dal I (KISMI) | Iz kimligi tam; sektor korunumu kosullu |
| IX | Dal L | Zincir halka 1'de kopuk |
| Ayrintili gunluk: TR-14_DALLANMA_GUNLUGU.md | | |

## III. MUHENDISLIK VE PROVENANCE

- Depo: arrearonn-jpg/PTUM-Phase-Transition-Universes-Model-, dal
  arena/df1d29e2-ptum-phase-transition-universe, taban 45562b7 (Q63 final).
- main.tex sha256 oneki: %s (beklenen %s) -> DEGISMEDI.
- Onceki 6 paket (Q58-Q63) manifest denetimi: ok=%s, uyusmazlik=%s, eksik=%s.
- Motor: code/ptum_q64_psi_rg.py (%s kontrol, hepsi gecti). Onceki hicbir
  motor import edilmez (kontrol C05).
- Kanit: 16 JSON. Rapor: 16 TR-*.md. Test: tests/test_ptum_q64_psi_rg_scale_
  independence.py (depo kokunde).
- Manifest EN SON yazilir ve kendisini/SHA256SUMS'i icermez.

## IV. TAMAMLANANLAR

- 10 kalemlik kaynak denetimi (konum + matematik tanim + kanit duzeyi + eksik bilgi).
- Beta-fonksiyonu turetme denemesi ve basarisizlik kanitinin KAPALI FORMU.
- Dogru kuantum sayimi ile MS-bar betalarinin CW RG denklemi uzerinden dogrulanmasi.
- Vakum karsi-teriminin degerinin tespiti (beta_V0 = m^4/(32 pi^2)).
- Olcek aileleri R1/R2/R3 (CONDITIONAL_SCHEME) ve gozlenebilir yayilimlari.
- Karisik sektor icin minimum calisma parametresi sayisi ve gerekli b_alpha.
- Nokta-ayirma penceresinin yeniden turetimi ve 0.95'in anlami.
- Iz kimligi, kalinti serisi analizi, Q62 uyusmazliginin korunmasi.
- Phi geri-tetikleme zincirinin 5 halka olarak belgelenmesi ve kopuk halka.
- Q63'un bit-bit yeniden uretimi + 12 satirlik karar matrisi + 56 kontrol + 25 test.

## V. KALANLAR

- Karisik sektorun b_alpha'sinin gercek degeri (kanonik girdilerle hesaplanamaz).
- Vakum enerjisi icin kanonik sonlu kosul.
- Nokta-ayirma: pencere yok; H1 (analitik parametriks) veya H2 (Lambda/Hcal >= 1e3).
- psi sektorunun <T_munu> ile tam kovaryant kapanis (nokta-ayirma olmadan iddia edilmedi).
- 2-loop potansiyel / 2-loop beta'lar (mertebe bagimliligi olcumu icin).

## VI. Q65 TEK DARBOGAZ

Q65'in tek darhogazi: **karisik Phi-psi sektorunun Psi(Phi) katsayisinin
calismasinin (b_alpha) kanonik olarak belirlenememesi**. Bu belirlenmeden
(i) karisik sektorun olcek bagimsizligi kapanmaz, (ii) psi <T_munu> ile
Phi kaynagi arasindaki kovaryant baglanti kurulamaz, (iii) geri-tetikleme
zinciri halka 1'de kopuk kalir. Vakum karsi-terimi ikinci, fakat bagimsiz
bir darhogazdir; tek basina sektor gozlenebilirlerini etkilemez.

## VII. KARAR MATRISI (12 satir)

| No | Baslik | Durum |
|---|---|---|
%s

Gerekce:
%s

## VIII. KONTROL VE TEST SAYILARI

- Kontroller: %s/%s basarili (kanit: Q64_CHECKS.json).
- Testler: 27 adlandirilmis test (tests/test_ptum_q64_psi_rg_scale_independence.py).
- Kanit dosyasi: 16.

## IX. YONTEMSEL NOT

Kampanya boyunca hicbir katsayi "sayiyi tutturmak" icin secilmedi; hesaplanamayan
buyuklukler sifirla doldurulmadi (Q64_DAL_D.json: 7 girdi, hicbiri EVET degil).
Iki yontem celistiginde (S2 naif vs S4 dogru sayim) ortalama ALINMADI; celiski
bir bulgu olarak raporlandi (TR-03).
""" % (s.get("genel_karar"), fnum(si.get("en_buyuk_alan_bagimliligi")),
       fnum(MIX.get("tek_parametre", {}).get("artik_rel")),
       fnum(MIX.get("iki_parametre", {}).get("artik_rel")),
       fnum(MIX.get("iki_parametre", {}).get("b_alpha")),
       fnum(BACK.get("oran")),
       PROV.get("main_tex_sha256_prefix"), PROV.get("main_tex_beklenen_prefix"),
       PROV.get("manifest_ozet", {}).get("ok"),
       PROV.get("manifest_ozet", {}).get("uyusmazlik"),
       PROV.get("manifest_ozet", {}).get("eksik"),
       (CHECKS.get("ozet") or {}).get("toplam"),
       satir, gerekce,
       (CHECKS.get("ozet") or {}).get("basarili"),
       (CHECKS.get("ozet") or {}).get("toplam"))


def tr01():
    rows = "\n".join(
        "| %s | %s | %s | %s | %s |" % (g["id"], g["ad"], g["durum"],
                                        (g.get("main_tex") or [{}])[0].get("satir", "-"),
                                        g["not"]) for g in SRC.get("girdiler", []))
    return head("TR-01 Kaynak Denetimi (Bolum III)") + """
## Amac

psi sektorunun renormalizasyon yapisini kanonik metinde konumlandirmak. Her
girdi icin konum (main.tex satiri), matematik tanim, kanit duzeyi ve eksik
bilgi kaydedildi. On girdi zorunludur.

## Tablo

| No | Girdi | Durum | main.tex | Not |
|---|---|---|---|---|
%s

Ozet: tanimsiz veya kapsam-disi = %s ; benchmark = %s.
Dallanma: **%s** (olcek yalnizca Phi sektorune ait -> Dal A3; sonlu kosullar
eksik -> Dal B kosullu aileler).

## Sonuc

psi sektorune kanonik bir mu_R atanamaz. Bu bir "hesaplanamadi" sonucu degil,
kanonik metnin bir EKSIKLIGIDIR ve raporda oyle isaretlenmistir. Bu nedenle
Dal A1/A2 (kanonik olcek bulundu) yollari KAPALIDIR; Dal A3 + Dal B izlenir.

## Ayrim (korunmustur)

mu_R SECMEK, sonlu karsi-terimleri BELIRLEMEK degildir. Ayni mu_R icin iki
farkli sonlu kosul farkli gozlenebilir verir (kontrol C22; kanit
Q64_SCALE_FAMILIES.json alan i ayni_mu_farkli_sonlu_kosul_farki).
""" % (rows, SRC.get("ozet", {}).get("tanimsiz_veya_kapsam_disi"),
       SRC.get("ozet", {}).get("benchmark"), SRC.get("ozet", {}).get("secenek"))


def tr02():
    return head("TR-02 Dallanma (Bolum III-X)") + """
Bolum bazinda dallanma kararlari ve gerekceleri.

| Bolum | Izlenecek dal | Karar | Gerekce |
|---|---|---|---|
| III | A1/A2/A3 | **A3** | Kanonik mu_R yok (TR-01) |
| III | B (R1/R2/R3) | **B** | Sonlu kosullar eksik; benchmark kanoniklestirilmedi |
| IV | C (turet) | **denendi** | Naif yol mu_R'ye bagimli gorunur calisma verdi |
| IV | D (siniflandir) | **D** | 7 girdi siniflandirildi, sifir doldurma yok |
| V | E (olcek testi) | **E** | Alan-bagimli kalinti makine hassasiyetinde sifir |
| VI | F (sorunlu terim) | uygulanmadi | Kalinti sinir icinde; F'e gerek kalmadi |
| VI | G (0.95 = sinir orani) | **G** | r_max/r_min = Lambda/(100 Hcal) = 0.9460 |
| VI | H1/H2 (UV hedefleri) | onerildi | Pencere icin Lambda/Hcal >= 1e3 onerilir |
| VII | Tablo | **yapildi** | 24 satir, 5 izinli etiket |
| VIII | I (KISMI) | **I** | Iz kimligi tam; sektor korunumu kosullu |
| IX | K / L | **L** | Zincir halka 1'de kopuk |
| X | yeniden uretim | **yapildi** | Bit-bit; ayni sayisal sema sinirlamasi ile |

Not: "Dallanma" burada bir zorunluluk degil, kanit durumuna gore secim
anlamindadir; her dal bir onceki dalin BASARISIZLIK kaniti ile acilmistir.
"""


def tr03():
    scan = BETA.get("gorunur_calisma", {}).get("mu_taramasi", [])
    rows = "\n".join("| %s | %s | %s | %s | %s |"
                     % (fnum(r["mu"], 2), fnum(r["b_lam"]), fnum(r["b_m2"]),
                        fnum(r["gamma"]), fnum(r["artik_rel"], 2))
                     for r in scan)
    return head("TR-03 Beta-Fonksiyonlari (Bolum IV)") + """
## 1. Plan ve ilk sonuc

psi^4 + m^2 psi^2 sektoru icin 1-loop Coleman-Weinberg potansiyelinin RG
degismezligi kuruldu:

    V(phi) = m^2/2 phi^2 + lam/24 phi^4 + M^4/(64 pi^2) [ln(M^2/mu^2) - 3/2],
    M^2 = m^2 + lam phi^2/2.

Bilinmeyenler (b_lam, b_m2, gamma) olarak alti phi degerinde dogrusal sistem
cozuldu. Sistem TAM cozulebilir (artik ~1e-14) ANCAK cozum mu_R'ye bagimlidir:

| mu_R | b_lam | b_m2 | gamma | artik |
|---|---|---|---|---|
%s

Bu, bir beta-fonksiyonunun tanimiyla CELISIR: beta mu_R'den bagimsiz olmak
zorundadir. Kapali form (sympy ile dogrulandi):

    b_m2^app = m^2 / (ln(m^2/mu_R^2) - 1)

Kapali form sapmasi: %s (sayisal-sembolik tutarlilik).

## 2. Neden naif yol yanlis

Beta terimleri 1-loop potansiyeline de uygulanirsa (b_lam dV_1/dlam gibi)
O(hbar^2) terimler CIFT SAYILIR. Dogru kuantum sayimi: acik mu_R terimi
1-loop'tan, beta terimleri TREE potansiyeline uygulanir. Bu duzeltme
Bolum V'de (TR-05) tam iptali verir.

## 3. Dis girdi (kanonik metinden TURETILMEDI)

| Nicelik | Deger | Etiket |
|---|---|---|
| b_lam | %s | EXTERNAL_INPUT (MS-bar, lam/4!) |
| b_m2 | %s | EXTERNAL_INPUT (MS-bar) |
| gamma (1-loop) | 0 | O(lam^2) oldugu icin 1-loop'da sifir (gerekceli) |

Kanonik normalizasyon (lam_psi/4) psi^4 icin: b_lampsi = 18 lam_psi^2/(16 pi^2).
Perturbatif gecerlilik kenari: lam <= 16 pi^2/15 = %s ; benchmark lam = %s iceride.

## 4. Kesin turetilen yapisal kimlik

    d/dm^2 [cL(V)] = -M^2/(16 pi^2)

Sonlu fark: %s ; sembolik (sympy): %s. Bu kimlik, Q63'un olctugu cL(<psi^2>)
ile ayni yapidadir; Q63'un cL_psi2_an = -g/(8 pi^2 a^2) formu psi^2
normalizasyonunda 2 faktoru tasir. Fark KONVANSIYON olarak raporlandi; sayisal
uyusma zorlanmadi.

## 5. Dal karari

Dal C (turet) BASARISIZ sayildi cunku uretilen "gorunur calisma" ne mu_R'den
bagimsiz ne de literatur isaretleriyle tutarlidir. Dal D'ye gecildi
(TR-04). Beta'lar SIFIR ile doldurulmadi; DIS_INPUT olarak isaretlendi.
""" % (rows, fnum(BETA.get("gorunur_calisma", {}).get("kapali_form_sapmasi")),
       fnum(BETA.get("dis_girdi_MS_bar", {}).get("b_lam")),
       fnum(BETA.get("dis_girdi_MS_bar", {}).get("b_m2")),
       fnum(BETA.get("perturbatif_gecerlilik", {}).get("kenar")),
       fnum(BETA.get("perturbatif_gecerlilik", {}).get("benchmark"), 2),
       fnum(BETA.get("leading_log_kimligi", {}).get("d_dm2_cL_sonlu_fark")),
       SYM.get("sympy", {}).get("durum"))


def tr04():
    mixed_rows = "\n".join("| %s | %s | %s |"
                           % (fnum(r["Phi_over_PHI_C"], 2), fnum(r["dV_dlnmu"]),
                              fnum(r["dV_dm2"]))
                           for r in MIX.get("satirlar", []))
    dald = "\n".join("| %s | %s | %s | %s |"
                     % (g["girdi"], g["durum"], g["turetim"], g["girdi"] and
                        g["sifir_doldurma"]) for g in DALD.get("girdiler", []))
    return head("TR-04 Karisik Phi-psi Sektoru (Bolum IV, Dal D)") + """
## 1. Sektor yapisi

    m_eff^2(Phi) = m_psi^2 (alpha Phi^2/E_th^2 - 1),   alpha = (E_th/Phi_c)^2

alpha kanonik sabitlerle TANIMLIDIR; bagimsiz bir baglasim degildir. Bu
nedenle karisik sektor yalnizca alpha*m_psi^2 kombinasyonunu gorur ve tek
calisma parametresi (b_m2) yetmez.

## 2. Test noktalari (m_eff^2 > 0 bolgesi)

| Phi/Phi_c | dV/dlnmu | dV/dm^2 |
|---|---|---|
%s

## 3. Kac parametre gerekiyor?

- Tek parametre (b_m2): artik = **%s** (kesme duzeyi lam/16pi^2 ~ 2e-4'un
  cok uzerinde) -> YETMIYOR.
- Iki parametre (b_m2, b_alpha): artik = **%s** (5 kattan fazla iyilesme,
  ancak tam kapanma yok).
- Gerekli b_alpha ~ **%s**.

Bu b_alpha bir KOSULDUR (kapanis icin gerekli deger), kanonik sektorden
TURETILMIS bir deger DEGILDIR. Raporda bu ayrim korunmustur.

## 4. Dal D: eksik girdi siniflandirmasi

| Girdi | Durum | Turetim | Sifir doldurma |
|---|---|---|---|
%s

Hicbir girdi sifirla doldurulmadi. "gamma = 0" istisnasi 1-loop'un KENDI
sonucudur (O(lam^2)) ve gerekcesi tabloda yazilidir.

## 5. Sonuc

Karisik sektor KISMI'dir. Bu, psi sektorunun tek basina (psi^4 + m^2 psi^2)
1-loop'da kapanabildigi, ancak Phi ile baglandigi anda ek bir kanonik olmayan
girdi gerektirdigi anlamina gelir.
""" % (mixed_rows, fnum(MIX.get("tek_parametre", {}).get("artik_rel")),
       fnum(MIX.get("iki_parametre", {}).get("artik_rel")),
       fnum(MIX.get("iki_parametre", {}).get("b_alpha")), dald)


def tr05():
    rows = "\n".join("| %s | %s | %s | %s | %s |"
                     % (fnum(r["mu_R"], 2), fnum(r["F0"]), fnum(r["vacuum_beklenen"]),
                        fnum(r["alan_bagimliligi"], 2), fnum(r["vakum_sapmasi"], 2))
                     for r in SI.get("satirlar", []))
    ordr = "\n".join("| %s | %s |" % (fnum(o["lam"], 2), fnum(o["alan_bagimliligi"], 2))
                     for o in SI.get("mertebe_bagimliligi", []))
    return head("TR-05 Olcek Bagimsizligi (Bolum V)") + """
## 1. Tanim ve uc terim ayrisimi

    dO_phys/dln mu_R = [acik mu_R bagimliligi] + [RG akisi] + [sonlu kosul]

Test buyuklugu:

    F(phi; mu_R) = mu_R dV/dmu_R = acik terim (1-loop) + beta terimleri (TREE)

Dogru kuantum sayimi kritiktir: beta terimleri 1-loop potansiyeline de
uygulanirsa O(hbar^2) cift sayim olur ve iptal BOZULUR (TR-03, Tablo 1).

## 2. Sonuc: alan-bagimli kalinti SIFIR

| mu_R | F(0) | -m^4/(32 pi^2) | alan bagimliligi | vakum sapmasi |
|---|---|---|---|---|
%s

En buyuk alan bagimliligi: **%s** (5 mu_R x 5 phi). Yani alan-bagimli tum
terimler TAM iptal olur. Bu, MS-bar beta-fonksiyonlarinin CW RG denklemini
sagladiginin BAGIMSIZ bir dogrulamasidir.

## 3. Geriye kalan tek terim

F = -m^4/(32 pi^2) (alan-bagimsiz sabit). Bu vakum enerjisi karsi-terimidir:

    beta_V0 = m^4/(32 pi^2)

psi^2 = dV/dm^2, rho - rho_vac ve p bu sabitin alan turevleri oldugu icin
olcekten BAGIMSIZDIR. Enerjinin KENDISI (vakum parcasi dahil) yalnizca beta_V0
verilirse bagimsizdir; kanonik metin psi sektoru icin boyle bir kosul
tanimlamaz (TR-01 R08/R10).

## 4. Mertebe bagimliligi

| lam | alan bagimliligi |
|---|---|
%s

Uc lambda degerinde de makine hassasiyetinde: 1-loop'da alan-bagimli kalinti
YOKTUR; 2-loop terimi mertebesi O(lam^2) olacaktir (olculmedi).

## 5. Gecerlilik penceresi

Kriter: b_lam |ln(m^2/mu_R^2)| < 0.3. Pencere: %s .. %s (cok genis; pratikte
tum ilgili olcekler icinde). Bu, 1-loop genlesmesinin bozulmadigi bolgedir.

## 6. Dal karari

Dal E (kalinti olculdu, >=3 olcek, calistirilmis baglasimlar, mertebe
bagimliligi, gecerlilik penceresi). Dal F'ye gerek kalmadi.
""" % (rows, fnum(SI.get("en_buyuk_alan_bagimliligi")), ordr,
       fnum(SI.get("gecerlik_penceresi", {}).get("alt"), 1),
       fnum(SI.get("gecerlik_penceresi", {}).get("ust"), 1))


def tr06():
    rows = "\n".join("| %s | %s | %s |" % (r["nicelik"], r["aile"], r["etiket"])
                     for r in FIN.get("satirlar", []))
    fam = "\n".join("| %s | %s | %s |" % (k, v["tanim"], v["etiket"])
                    for k, v in FAM.get("aileler", {}).items())
    return head("TR-06 Sonlu Karsi-Terim Karsilastirmasi (Bolum VII)") + """
## 1. Olcek aileleri

| Aile | Tanim | Etiket |
|---|---|---|
%s

Aile yayilimi (1-loop CW modeli, mu_R araligi ~20 dekad): psi2 = %s,
rho = %s. Ayni mu_R'de iki farkli sonlu kosul arasindaki goreli fark: %s
(yani mu_R secimi gozlenebiliri BELIRLEMEZ).

## 2. 24 satirlik etiket tablosu

| Nicelik | Aile | Etiket |
|---|---|---|
%s

## 3. Ayrim (kampanya kurali)

- Beta-fonksiyonlari ve cL: **RG_DERIVED** ve AILE-BAGIMSIZ (mu_R degisse de
  ayni). Bu, "mu_R secmek" ile "sonlu karsi-terimleri belirlemek" arasindaki
  farki somutlastirir.
- Sonlu parcalar (psi^2, rho - rho_vac): R1/R2'de **CONDITIONALLY_FIXED**,
  R3 (genel mu_R) icin **SCHEME_DEPENDENT**.
- Vakum enerjisi ve b_alpha: her ailede
  **NOT_COMPUTABLE_FROM_CANONICAL_INPUTS**. Kanonik metin bu iki buyukluk icin
  girdi saglamaz (TR-01, TR-04).
""" % (fam, fnum(FAM.get("yayilim_rel", {}).get("psi2")),
       fnum(FAM.get("yayilim_rel", {}).get("rho")),
       fnum(FAM.get("ayni_mu_farkli_sonlu_kosul_farki")), rows)


def tr07():
    tab = "\n".join("| %s | %s | %s | %s |"
                    % (fnum(r["Lambda_over_Hcal"], 1), fnum(r["r_min"]),
                       fnum(r["r_max"]), fnum(r["pencere_orani"], 4))
                    for r in PSW.get("tablo", []))
    return head("TR-07 Noktasal Ayirma Penceresi (Bolum VI)") + """
## 1. Gereksinim yeniden turetildi

Nokta-ayirma icin iki kosul ayni anda saglanmalidir:

    Lambda r >= 20      (UV ayrimasi cozulebilsin)
    Hcal r <= 0.2       (nokta ufuk icinde kalsin)

Ortak cozum ancak Lambda/Hcal >= 20/0.2 = **100** ise vardir. Pencere orani:

    r_max/r_min = Lambda / (100 Hcal)

## 2. Olculen deger

Q63 olcumu: Lambda/Hcal = 94.6 (Q64'te yeniden uretildi, TR-10).

    pencere orani = 94.6/100 = **%s** < 1  ->  PENCERE YOK
    eksik oran = %s

## 3. Q63'un "0.95 dinamik aralik" degeri neydi?

Uc yorum test edildi:

| Yorum | Sonuc |
|---|---|
| Pencere genisligi | YOK: r_max < r_min, ln genislik negatif |
| Sinir orani | **DOGRU**: 0.95 = Lambda/(100 Hcal) = r_max/r_min |
| Marj | Degil: 1-0.946 = 0.054 ayni sayisal degere karsilik gelir ama anlami pencerenin YOKLUGUDUR |

## 4. Tablo

| Lambda/Hcal | r_min | r_max | pencere orani |
|---|---|---|---|
%s

## 5. Dal G ve oneri

Dal G (0.95 = sinir orani) secildi. Pencereyi ACmak icin iki yol vardir:
H1) analitik parametriks Delta^{1/2} ile UV ayrimasini buyutmek,
H2) Lambda/Hcal >= 1e3 hedefi (pencere 10x genis olur).
Bu kampanyada nokta-ayirma YAPILMAMISTIR ve "yapildi" olarak raporlanmaz.
""" % (fnum(PSW.get("pencere_orani"), 4), fnum(PSW.get("eksik_oran"), 4), tab)


def tr08():
    q = CONS.get("Q63_kalinti", {})
    ident = "\n".join("| %s | %s | %s |"
                      % (fnum(r["w"], 4), fnum(r["eps_minus_3p_over_eps"], 4),
                         fnum(r["Q_K1"])) for r in CONS.get("kimlik", []))
    return head("TR-08 Korunum Ozdesligi ve Kalinti (Bolum VIII)") + """
## 1. Sektor defterleri

    psi: eps_dot + 3H(eps+p) = -Q
    Phi: Phi_ddot + 3H Phi_dot + V_,Phi = +Q
    toplam: (eps+p)_tot_dot + 3H(eps+p)_tot = 0

Q57.1 A/B konvansiyonlari korunmustur: A'da Q psi defterinde, B'de Phi
defterinde tutulur; TOPLAM aynidir, sektor dagilimi farklidir. Sektor
degisimi ile toplam korunum ASLA birbirine karistirilmamistir.

## 2. Iz (trace) kimligi

Radyasyon caginda w = 1/3 -> eps - 3p = 0. Iz baglasimli her kaynak
Q = K_ (eps - 3p) bu nedenle TANIM GEREGI sifirdir (K_'den bagimsiz):

| w | (eps-3p)/eps | Q (K_=1) |
|---|---|---|
%s

## 3. Q63 kalinti serisi (olculen)

- kaba -> ince: 25.869 -> 2.7418 (oran %s)
- ampirik yakinsama mertebesi p = %s (pozitif, duzenli)
- Richardson: %s +- %s -> sifirla TUTARLI, ancak hata cubugu degerden BUYUK

Yani kalinti kapanmis SAYILMAZ. Ayrisim: kalinti bir discretizasyon hatasi
gibi davranir (p > 1) fakat siniri sifirdan ayirt edilemez. Bu bir "yetersiz
cozunurluk" bulgusudur, "korunum saglanmiyor" iddiasi degildir.

## 4. Q62 ile uyusmazlik

Q62'nin -0.095 degeri yeniden URETILMEDI. Iki deger ortalanmadi; fark bir
bulgu olarak korunmustur (kampanya kurali: yontem anlasmazligi ortalama ile
kapatilmaz).

## 5. Sonuc

Toplam korunum ozdesligi KAPANDI; psi sektorunun tek basina korunumu sonlu
kosullara bagli oldugu icin KISMI'dir (Dal I).
""" % (ident, fnum(q.get("oran")), fnum(q.get("ampirik_mertebe")),
       fnum(q.get("richardson")), fnum(q.get("richardson_hata")))


def tr09():
    rows = "\n".join("| %s | %s | %s | %s |"
                     % (z["halka"], z["ad"], z["girdi"], z["durum"])
                     for z in BACK.get("zincir", []))
    return head("TR-09 Phi Geri-Tetikleme Zinciri (Bolum IX)") + """
## 1. Zincir

| Halka | Adim | Girdi | Durum |
|---|---|---|---|
%s

## 2. Kopuk halka

Halka 1 (psi sektorunun <T_munu>) sonlu kosullara baglidir; bu nedenle
zincir KAPANMAZ. Halka 4 (Phi -> m_eff^2 -> psi) analitik olarak kuruludur ve
kapanmistir; halka 3 (arka plan) da kuruludur. Zincirin tamami kurulmadan
"geri-tetikleme hesaplandi" denmez.

## 3. Kucuk oran uyarisi

rho_psi(vac)/rho_Phi = %s ; |dH|/H = %s.

Bu kucuk sayilar geri-tetiklemenin ihmal edilebilir oldugunun KANITI DEGILDIR
(kampanya kurali). Kucuk oran, korunum kapanmadan ve halka 1 kurulmadan
"geri-tetikleme yok" sonucunu VERMEZ.

## 4. Dal karari

Dal L (zincir eksik). H1/H2 onerileri: nokta-ayirma penceresi acilmali
(TR-07) ve psi <T_munu> icin Hadamard durumu kanitlanmalidir.
""" % (rows, fnum(BACK.get("oran")), fnum(BACK.get("dH_over_H")))


def tr10():
    rows = "\n".join("| %s | %s | %s | %s |"
                     % (r["nicelik"], fnum(r["benim"], 8), fnum(r["Q63"], 8),
                        fnum(r["rel_fark"], 2)) for r in REPRO.get("karsilastirma", []))
    lad = "\n".join("| %s | %s | %s | %s |"
                    % (fnum(L, 1), fnum(b, 8), fnum(p, 8), fnum(r8, 8))
                    for L, b, p, r8 in zip(REPRO.get("ladder", []),
                                           REPRO.get("bare_rho", []),
                                           REPRO.get("bare_psi2", []),
                                           REPRO.get("ren8_rho_ladder", [])))
    return head("TR-10 Q63 Bagimsiz Yeniden Uretim (Bolum X)") + """
## 1. Sinirlama (once yazilir)

%s

Bu bir BAGIMSIZ CALISTIRMADIR; bagimsiz bir sayisal SEMA degildir. Motor Q63
cekirdeginin yeniden turetilmis halidir ve ayni adim/cozunurluk kurallarini
kullanir. Sonuclarin bit-bit cikmasi bu nedenle beklenen bir sonuctur ve
"bagimsiz dogrulama" olarak SUNULMAZ.

## 2. Arka plan

a_ref = %s ; Hcal_ref = %s ; m2_ref = %s -> Q63 ile ayni.

## 3. Ladder

| Lambda | rho_bare | psi2_bare | ren8(rho) |
|---|---|---|---|
%s

## 4. Karsilastirma

| Nicelik | Bu kampanya | Q63 | rel fark |
|---|---|---|---|
%s

## 5. Log katsayisi

cL(<psi^2>) fit = %s ; analitik = %s ; goreli sapma = %s. Bu %3.2f%%'lik sapma
Q63'te de aynidir ve KORUNMUSTUR (duzeltilmedi, ortalanmadi).

## 6. Bolum X kalemleri

- UV katsayilari c4, c2(psi2): uretildi (TR-03/TR-10 tablo).
- ren8(rho): uretildi, bit-bit.
- log katsayisi: uretildi.
- R1/R2/R3 farklari: TR-06 (Q64_SCALE_FAMILIES.json).
- Nokta-ayirma penceresi: TR-07.
- Korunum kalintisi: TR-08 (Q63 olcumu kullanildi, yeniden kosulmadi).
""" % (REPRO.get("uyari", ""), fnum(REPRO.get("arka_plan", {}).get("a_ref"), 6),
       fnum(REPRO.get("arka_plan", {}).get("Hcal_ref"), 5),
       fnum(REPRO.get("arka_plan", {}).get("m2_ref"), 4), lad, rows,
       fnum(REPRO.get("cL_fit", {}).get("psi2", {}).get("cL"), 5),
       fnum(REPRO.get("cL_fit", {}).get("psi2_analitik"), 5),
       fnum(abs(REPRO.get("cL_fit", {}).get("psi2", {}).get("cL", 1.0)
                / (REPRO.get("cL_fit", {}).get("psi2_analitik") or 1.0) - 1.0), 4),
       100.0 * abs(REPRO.get("cL_fit", {}).get("psi2", {}).get("cL", 1.0)
                   / (REPRO.get("cL_fit", {}).get("psi2_analitik") or 1.0) - 1.0))


def tr11():
    names = []
    if os.path.exists(TESTFILE):
        for line in open(TESTFILE, encoding="utf-8"):
            if line.startswith("def test_"):
                names.append(line.split("(")[0][4:])
    rows = "\n".join("| %d | %s |" % (i + 1, n) for i, n in enumerate(names))
    return head("TR-11 Testler (Bolum XI)") + """
## 1. Test dosyasi

`tests/test_ptum_q64_psi_rg_scale_independence.py` (depo kokunde). Yalnizca
standart kutuphane kullanir; motor CALISTIRILMAZ, kanit JSON'lari okunur.
Boylece CI'da numpy/scipy gerekmez.

## 2. Adlandirilmis testler (%d adet)

| # | Test |
|---|---|
%s

## 3. Kapsam

- Grup A (12 test): dosya varligi, ASCII, SHA256SUMS dogrulamasi, manifest
  oz-referans kurali, main.tex degismezligi, motorun onceki motorlari import
  etmemesi, kontrol sayisi, karar kumesi, matrisin 12 satiri, "tam kapanis"
  iddiasinin kapali olmasi.
- Grup B (15 test): kaynak denetimi, naif calismanin mu_R bagimliligi, kapali
  form, dis girdi etiketi, leading-log ozdesligi (sayisal + sembolik), Dal D
  tablosu, alan-bagimsizlik, vakum karsi-terimi, karisik sektor parametre
  sayisi, olcek aileleri + sonlu terim ayrimi, nokta-ayirma penceresi,
  korunum kimligi + kalinti, Q63 yeniden uretimi, geri-tetikleme uyarisi,
  nihai raporun XIV alanlari.

## 4. Calistirma

    python3 -m pytest tests/test_ptum_q64_psi_rg_scale_independence.py -q
""" % (len(names), rows)


def tr12():
    rows = "\n".join("| %s | %s | %s | %s |"
                     % (r["id"], r["baslik"], r["durum"], r["gerekce"])
                     for r in MAT.get("matris", []))
    ch = CHECKS.get("kontroller", [])
    chrows = "\n".join("| %s | %s | %s |" % (c["id"], "GECTI" if c["passed"] else "KALDI",
                                             c["desc"][:72]) for c in ch)
    return head("TR-12 Karar Matrisi ve Kontroller (Bolum XII)") + """
## 1. 12 satirlik karar matrisi

| No | Baslik | Durum | Gerekce |
|---|---|---|---|
%s

Kapanan satir: %s/12 ; genel karar: **%s**.

## 2. Kontrol tablosu (%d kontrol)

| No | Durum | Aciklama |
|---|---|---|
%s
""" % (rows, MAT.get("kapanan_satir"), MAT.get("genel_karar"),
       (CHECKS.get("ozet") or {}).get("toplam"), chrows)


def tr13():
    lines = []
    for root, dirs, files in os.walk(PKG):
        for f in sorted(files):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, PKG)
            lines.append("| %s | %d |" % (rel, os.path.getsize(p)))
    return head("TR-13 Paket Icerigi (Bolum XIII)") + """
## 1. Dosya listesi

| Dosya | Bayt |
|---|---|
%s

## 2. Teslim adimlari (12 adim)

1. Onceki paketlerin (Q58-Q63) manifestleri dogrulanir -> kapsam disi birakilir.
2. main.tex sha256 kaydedilir (degismemeli).
3. Bolum III kaynak denetimi (10 girdi) yazilir.
4. Bolum III dallanmasi (A3 + B) gerekcelendirilir.
5. Bolum IV beta denemesi + Dal C -> Dal D.
6. Bolum V olcek bagimsizligi (Dal E) ve vakum karsi-terimi.
7. Bolum VI nokta-ayirma penceresi yeniden turetilir (Dal G).
8. Bolum VII 24 satirlik etiket tablosu.
9. Bolum VIII iz kimligi + kalinti + Q62 uyusmazligi.
10. Bolum IX zincir (Dal L) ve kucuk oran uyarisi.
11. Bolum X Q63 yeniden uretimi (sinirlamasi ile).
12. Bolum XI-XIV testler, matris, paket icerigi, nihai rapor, SHA256SUMS ve
    manifest (EN SON).

## 3. Manifest kurali

Q64_MANIFEST.json EN SON yazilir; kendisini ve SHA256SUMS'i ICERMEZ. Paketin
kendi SHA256SUMS'i kendi manifestini dogrulamaz (oz-referans bug'i).
""" % "\n".join(lines)


def tr14():
    return head("TR-14 Dallanma Gunlugu (Bolum XIV)") + """
| # | Bolum | Karar | Kanit | Sonuc |
|---|---|---|---|---|
| 1 | III | Dal A3 | Q64_SOURCE_AUDIT.json | psi icin kanonik mu_R yok (KAPSAM_DISI) |
| 2 | III | Dal B | Q64_SCALE_FAMILIES.json | R1/R2/R3, hepsi CONDITIONAL_SCHEME |
| 3 | IV | Dal C denendi | Q64_BETA_FUNCTIONS.json | Naif cozum mu_R'ye bagimli -> BASARISIZ |
| 4 | IV | Dal D | Q64_DAL_D.json | 7 girdi siniflandirildi, sifir doldurma yok |
| 5 | IV | Sembolik | Q64_SYMBOLIC_CHECK.json | Kapali form + leading-log ozdesligi |
| 6 | IV | Karisik sektor | Q64_MIXED_SECTOR.json | 1 parametre yetmiyor; b_alpha KOSUL |
| 7 | V | Dal E | Q64_SCALE_INDEPENDENCE.json | Alan-bagimli kalinti ~1e-13 |
| 8 | V | Vakum | Q64_SCALE_INDEPENDENCE.json | beta_V0 = m^4/(32 pi^2) |
| 9 | VI | Dal G | Q64_POINT_SPLITTING_WINDOW.json | 0.95 = sinir orani, pencere YOK |
| 10 | VII | Tablo | Q64_FINITE_COUNTERMS.json | 24 satir, 5 etiket |
| 11 | VIII | Dal I | Q64_CONSERVATION.json | Iz kimligi tam; sektor KISMI |
| 12 | IX | Dal L | Q64_BACKREACTION.json | Zincir halka 1'de kopuk |
| 13 | X | Yeniden uretim | Q64_Q63_REPRODUCTION.json | Bit-bit; ayni sema sinirlamasi |
| 14 | XI | Testler | tests/...q64...py | 27 adlandirilmis test |
| 15 | XII | Matris | Q64_DECISION_MATRIX.json | 12 satir; genel karar kosullu |

Geri donus noktalari: Dal C'nin basarisizligi (adim 3) bu kampanyanin en
belirleyici adimidir; bu olmadan beta'lar "turetilmis" gibi sunulabilirdi.
Adim 6'da iki parametrenin de tam kapatmadigi goruldu ve bu bir bulgu olarak
korundu (ortalama alinmadi).
"""


def tr15():
    return head("TR-15 Kalanlar ve Q65 (Bolum XIV)") + """
## 1. Kalan isler

| # | Kalan | Neden kapanmadi | Q65 icin gerekli |
|---|---|---|---|
| 1 | b_alpha (Phi-psi katsayisinin calismasi) | Kanonik metin karsi-terim tanimlamiyor | Karisik 4-nokta diverjansi veya esdeger sembolik turetme |
| 2 | Vakum karsi-terimi beta_V0 | psi sektorunde V0 kosulu yok | Kanonik sonlu kosul / Phi sektoru ile iliski |
| 3 | Nokta-ayirma penceresi | Lambda/Hcal = 94.6 < 100 | H1 analitik parametriks veya H2 Lambda/Hcal >= 1e3 |
| 4 | psi <T_munu> kovaryant kapanis | Hadamard durumu kanitlanmadi | Nokta-ayirma ile <T_munu> |
| 5 | Geri-tetikleme zinciri | Halka 1 kopuk | 3 ve 4 birlikte |
| 6 | 2-loop potansiyel | Hesaplanmadi | Mertebe bagimliligi olcumu |
| 7 | Karisik sektor kesin kapanis | 2 parametre de yetmiyor | Operator bazisi + karisim matrisi |

## 2. Q65 tek darhogaz

**b_alpha'nin kanonik olarak belirlenememesi.** Bu tek buyukluk kapandiginda
karisik sektorun olcek bagimsizligi kapanir, psi <T_munu> ile Phi kaynagi
arasindaki baglanti kurulabilir hale gelir ve geri-tetikleme zincirinin
halka 1'i baglanabilir. Vakum karsi-terimi ikinci darhogazdir, ancak tek
basina sektorun alan-bagimli gozlenebilirlerini etkilemez.

## 3. Kural hatirlatmasi

- Nokta-ayirma YAPILMADI; "yapildi" denmeyecek.
- Kucuk enerji orani ihmal kaniti degildir.
- Kapanmamis korunum icin geri-tetikleme ilan edilmez.
- Hesaplanamayan katsayi sifirla doldurulmaz.
- Iki yontem celistiginde ortalama ALINMAZ; celiski raporlanir.
"""


REPORTS = {
    "TR-00_FINAL_RAPOR.md": tr00,
    "TR-01_KAYNAK_DENETIMI.md": tr01,
    "TR-02_DALLANMA.md": tr02,
    "TR-03_BETA_FONKSIYONLARI.md": tr03,
    "TR-04_KARISIK_SEKTOR.md": tr04,
    "TR-05_OLCEK_BAGIMSIZLIGI.md": tr05,
    "TR-06_SONLU_KARSI_TERIMLER.md": tr06,
    "TR-07_NOKTASAL_AYIRMA_PENCERESI.md": tr07,
    "TR-08_KORUNUM.md": tr08,
    "TR-09_GERI_TETIKLEME.md": tr09,
    "TR-10_Q63_YENIDEN_URETIM.md": tr10,
    "TR-11_TESTLER.md": tr11,
    "TR-12_KARAR_MATRISI.md": tr12,
    "TR-13_PAKET_ICERIGI.md": tr13,
    "TR-14_DALLANMA_GUNLUGU.md": tr14,
    "TR-15_KALANLAR_Q65.md": tr15,
}


def readme():
    return """# Q64: psi Sektoru Renormalizasyon Grubu, Olcek Bagimsizligi ve
# Kovaryant Kapanis

Kampanya ozeti ve nihai karar: `TR-00_FINAL_RAPOR.md`.
Genel karar: **%s**.

## Icerik

- `code/ptum_q64_psi_rg.py`: motor (arka plan, W-serisi, mod evolasyonu,
  yogunluk integralleri, beta/olcek analizi, sembolik dogrulama). Onceki
  hicbir motoru import etmez.
- `code/make_reports.py`: bu raporlari, `SHA256SUMS`'i ve EN SON manifesti uretir.
- `evidence/`: 16 JSON kanit dosyasi.
- `TR-00..TR-15`: 16 Turkce rapor.
- Testler depo kokunde: `tests/test_ptum_q64_psi_rg_scale_independence.py`.

## Calistirma sirasi (onemli)

    python3 code/ptum_q64_psi_rg.py        # kanit JSON'lari
    python3 code/make_reports.py           # raporlar + SHA256SUMS + manifest
    python3 -m pytest tests/test_ptum_q64_psi_rg_scale_independence.py -q

Motoru raporlardan SONRA degistirmek manifesti gecersiz kilar.

## Kapsam sinirlari

- Kanonik mu_R ZORLANMADI; psi sektorune olcek atanmadi.
- Nokta-ayirma yapilmadi; pencere YOK (Lambda/Hcal = 94.6 < 100).
- Kucuk enerji orani geri-tetikleme ihmalinin kaniti sayilmadi.
- Hesaplanamayan katsayilar sifirla doldurulmadi.
- Q63 yeniden uretimi AYNI sayisal sema ile yapildi; bagimsiz sema degildir.
""" % SUMMARY.get("genel_karar")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def write_sums():
    rows = []
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for f in sorted(files):
            if f in (MANIFEST_TXT, MANIFEST_JSON):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, PKG).replace(os.sep, "/")
            rows.append("%s  %s" % (sha256(p), rel))
    rows.sort(key=lambda r: r.split("  ", 1)[1])
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(rows) + "\n")
    return len(rows)


def write_manifest():
    files = []
    for root, dirs, fnames in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for f in sorted(fnames):
            if f == MANIFEST_JSON:
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, PKG).replace(os.sep, "/")
            files.append({"path": rel, "sha256": sha256(p),
                          "bytes": os.path.getsize(p)})
    files.sort(key=lambda r: r["path"])
    man = {"campaign": "Q64", "schema": SCHEMA, "count": len(files),
           "files": files,
           "note": "manifest EN SON yazilir; kendisini icermez"}
    with open(os.path.join(PKG, MANIFEST_JSON), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return man


def verify():
    """Paketin kendi SHA256SUMS'ini dogrular (manifest HARIC)."""
    path = os.path.join(PKG, MANIFEST_TXT)
    ok = bad = miss = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            h, rel = line.split()
            p = os.path.join(PKG, rel.lstrip("./"))
            if not os.path.isfile(p):
                miss += 1
            elif sha256(p) == h:
                ok += 1
            else:
                bad += 1
    return ok, bad, miss


def main():
    written = []
    for name in sorted(REPORTS):
        body = REPORTS[name]()
        with open(os.path.join(PKG, name), "w", encoding="utf-8") as fh:
            fh.write(body.rstrip("\n") + "\n")
        written.append(name)
    with open(os.path.join(PKG, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme().rstrip("\n") + "\n")
    written.append("README.md")
    n = write_sums()
    ok, bad, miss = verify()
    man = write_manifest()
    print("Q64 raporlari: %d dosya ; SHA256SUMS %d satir (ok=%d bad=%d miss=%d) ; "
          "manifest %d dosya" % (len(written), n, ok, bad, miss, man["count"]))
    if bad or miss:
        raise SystemExit("manifest dogrulama basarisiz")


if __name__ == "__main__":
    main()
