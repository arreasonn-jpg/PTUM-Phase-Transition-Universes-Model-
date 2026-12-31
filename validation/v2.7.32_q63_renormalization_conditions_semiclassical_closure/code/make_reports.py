"""Q63 Turkce rapor ureteci (ASCII Turkce).

Kanit JSON'larini okur, TR-*.md raporlarini ve en son manifesti yazar.
"""
import json
import os
import hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q63_MANIFEST.json"
SCHEMA = "ptum.q63/v1.0"


def load(name, default=None):
    p = os.path.join(EVID, name)
    if not os.path.exists(p):
        return default if default is not None else {}
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


def fnum(v, nd=6):
    if v is None:
        return "yok"
    if isinstance(v, bool):
        return "evet" if v else "hayir"
    if isinstance(v, (int,)):
        return str(v)
    if isinstance(v, float):
        if v == 0.0:
            return "0"
        if abs(v) >= 1e5 or abs(v) < 1e-3:
            return "%.*e" % (max(1, nd - 1), v)
        return "%.*f" % (nd, v)
    return str(v)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


PROV = load("Q63_PROVENANCE.json")
CORE = load("Q63_CORE_VERIFICATION.json")
Q61S = load("Q63_Q61_EXPONENT_STUDY.json")
COND = load("Q63_CANONICAL_CONDITIONS.json")
SCHM = load("Q63_SCHEME_FAMILIES.json")
PSPL = load("Q63_POINT_SPLIT.json")
STAT = load("Q63_STATE_FAMILIES.json")
OBSD = load("Q63_OBSERVABLES.json")
CONS = load("Q63_CONSERVATION.json")
BACK = load("Q63_BACKREACTION.json")
MATR = load("Q63_CLOSURE_MATRIX.json")
SUMM = load("Q63_SUMMARY.json")
CHK = load("Q63_CHECKS.json")
LEG = load("Q63_LEGACY_Q61_REPRODUCTION.json")

KN = SUMM.get("anahtar_sayilar", {})
MATRIX = MATR.get("matris", [])
GENEL = MATR.get("genel_karar", SUMM.get("genel_karar", "yok"))


def row(no):
    for m in MATRIX:
        if m.get("no") == no:
            return m
    return {}


HEAD = ("# Q63 - %s\n\n"
        "Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve "
        "yari-klasik geri tepme kapanisi.\n"
        "Surum: v2.7.32 | Sem a: %s | Commit: %s | Dal: %s\n\n")


def head(sub):
    return HEAD % (sub, SCHEMA, (PROV.get("git_head") or "yok")[:12],
                   PROV.get("branch", "yok"))


# ------------------------------------------------ dallanma gunlugu (veri)
BRANCH_LOG = [
    {"dugum": "S0 provenance ve Q62 sozlesmesi",
     "baslangic": "Q62 paketi (commit c1e1826) dondurulmus referans; onceki 5 "
                  "paketin SHA256SUMS dosyasi.",
     "gozlem": "manifest denetimi: ok=%s uyusmazlik=%s eksik=%s; main.tex sha256 "
               "prefix=%s"
               % (PROV.get("manifest_ozet", {}).get("ok"),
                  PROV.get("manifest_ozet", {}).get("uyusmazlik"),
                  PROV.get("manifest_ozet", {}).get("eksik"),
                  PROV.get("main_tex_sha256_prefix")),
     "secenek": "Q62 degerleri REFERANS olarak donduruldu, kanonik sayilmadi",
     "islem": "sha256 dogrulama, git provenance, Q62 sozlesmesinin kaydi",
     "elenen": "Q62 sonuclarini dogrudan devralma (gerekce: bagimsiz yeniden "
               "uretim zorunlulugu)",
     "basarisiz": "yok",
     "alternatif": "manifest yollari iki kokten (paket/harita) cozuldu",
     "sonuc": "Q62 paketi ve onceki kanitlar degismedi",
     "kanit": "Q63_PROVENANCE.json"},
    {"dugum": "S1 cekirdek dogrulama",
     "baslangic": "Q63'un bagimsiz cekirdegi (arka plan, W-serisi, evolusyon).",
     "gozlem": "c4=%.6e (analitik %.6e), c2(psi2)=%.6e (analitik %.6e), "
               "ren8(rho)=%.8f (Q62 %.8f)"
               % (KN.get("c4_olculen") or 0.0, KN.get("c4_analitik") or 0.0,
                  KN.get("c2_psi2_olculen") or 0.0,
                  KN.get("c2_psi2_analitik") or 0.0,
                  KN.get("ren8_rho") or 0.0, KN.get("ren8_rho_Q62") or 0.0),
     "secenek": "Dal E: cekirdek Q62 ile bagimsiz olarak dogrulandi",
     "islem": "Lambda merdiveni 2048/4096/8192, Wronskiyen, W-serisi artiklari",
     "elenen": "Q62 motorunu import etme (gerekce: bagimsizlik)",
     "basarisiz": "yok",
     "alternatif": "yok",
     "sonuc": "UV yakinsamasi KAPANDI",
     "kanit": "Q63_CORE_VERIFICATION.json"},
    {"dugum": "S2 Q61 1.79 ussunun yeniden uretimi",
     "baslangic": "Q61'in yayimlanmis ussu 1.7943.",
     "gozlem": "Q61 motorunun degistirilmemis kopyasi 1.7943307602844807 degerini "
               "BIREBIR uretti; Q63 motorunda ayni nominal ayarlar ile us ~%.4f."
               % (KN.get("Q61_benzeri_ussu") or 0.0),
     "secenek": "Dal: us ARIFAKT (NOT_A_STABLE_ASYMPTOTIC_EXPONENT)",
     "islem": "legacy kopya kosumu + 2x2 faktor ayristirmasi (hassasiyet x faz "
              "cozunurlugu)",
     "elenen": "1.79'un fiziksel us olarak yorumlanmasi (gerekce: Lambda merdiveni "
               "ve ayarlara bagimli)",
     "basarisiz": "Q63 motorunda Q61 ayarlarinin birebir karsiligi yok",
     "alternatif": "legacy kopya /tmp'de kosuldu, Q61 kaniti uzerine yazilmadi",
     "sonuc": "1.79 sayisal ayrim artefakti olarak siniflandirildi",
     "kanit": "Q63_Q61_EXPONENT_STUDY.json"},
    {"dugum": "S3 kanonik kosul denetimi",
     "baslangic": "10 kanonik girdi (main.tex + onceki paketler).",
     "gozlem": "mu_R psi sektoru icin KAPSAM_DISI; ayirma mertebesi ve baslangic "
               "durumu TANIMSIZ; secenek=%s" % COND.get("ozet", {}).get("secenek"),
     "secenek": "Dal A elendi -> Dal B (kosul aileleri)",
     "islem": "main.tex token taramasi, 10 girdi kaydi",
     "elenen": "Dal A1/A2/A3 (tek kanonik sema) - gerekce: mu_R ve mertebe tanimsiz",
     "basarisiz": "yok",
     "alternatif": "Phi sektoru mu_R onerisi analoji olarak kosullu kullanildi",
     "sonuc": "kosullar KOSULLU_KAPANDI",
     "kanit": "Q63_CANONICAL_CONDITIONS.json"},
    {"dugum": "S4 kosul aileleri R1/R2/R3",
     "baslangic": "Logaritmik katsayilar (Lambda -> sonsuz ussu) ve mu_R aileleri.",
     "gozlem": "cL(psi2)=%.4f (analitik %.4f, alt-kume yayilimi %s); cL(rho)=%.1f; "
               "sema yayilimi psi2 rel=%.1f, rho rel=%.1f"
               % (KN.get("cL_psi2_fit") or 0.0, KN.get("cL_psi2_analitik") or 0.0,
                  [round(v, 3) for v in SCHM.get("log_katsayilari",
                                                 {}).get("psi2_spread", [])],
                  KN.get("cL_rho_fit") or 0.0,
                  KN.get("sema_yayilimi_psi2") or 0.0,
                  KN.get("sema_yayilimi_rho") or 0.0),
     "secenek": "Dal B: R1 (E_th), R2 (m_psi), R3 (mu) aileleri",
     "islem": "5 noktali Lambda merdiveni, alt-kume kararlilik testi, analitik "
              "cL(psi2) ile karsilastirma",
     "elenen": "tek bir benchmark olcegin kanonik ilan edilmesi (gerekce: keyfi)",
     "basarisiz": "cL(rho) alt-kume yayilimi buyuk (mertebe-2 katsayi)",
     "alternatif": "mertebe ailesi (4/6/8) ayri boyut olarak raporlandi",
     "sonuc": "sonlu parcalar sema-bagimli: deger KOSULLU",
     "kanit": "Q63_SCHEME_FAMILIES.json"},
    {"dugum": "S5 noktasal ayirma",
     "baslangic": "Uzaysal es-zamanli ayirma, yumusak UV penceresi.",
     "gozlem": "kosidans normalizasyonu tam; Lambda^2 katsayisi kanonik (oran %.4f); "
               "ancak gerekli Lambda*r >= %s ile Hcal*r <= 0.2 yalnizca faktor %.2f "
               "pencere birakiyor; yerel 1/r^2 katsayi %.3e +- %.3e"
               % (PSPL.get("lambda2_katsayi", {}).get("oran") or 0.0,
                  PSPL.get("gerekli_Lambda_r"), PSPL.get("dinamik_aralik") or 0.0,
                  PSPL.get("yerel_ozet", {}).get("1_over_r2_medyan") or 0.0,
                  PSPL.get("yerel_ozet", {}).get("1_over_r2_yayilim") or 0.0),
     "secenek": "Dal D: sigma->0 limiti KURULMADI",
     "islem": "pencere fonksiyonu F(x) tablosu, yerel log-r turev katsayilari, "
              "regulator bagimsizligi testi",
     "elenen": "Dal C1/C2 (tam noktasal ayirma) - gerekce: dinamik aralik yetersiz",
     "basarisiz": "D(r) regulator bagimsizligi saglanmadi (pencere osilasyonu)",
     "alternatif": "analitik parametrix onerildi (Q64)",
     "sonuc": "psi^2 kanali icin Hadamard kosulu dogrulandi, LIMIT kurulamadi",
     "kanit": "Q63_POINT_SPLIT.json"},
    {"dugum": "S6 Hadamard durum aileleri",
     "baslangic": "B0/B2/B5 (adiyabatik) ve B1/B3/B4 (Hadamard olmayan).",
     "gozlem": "Lambda^2 katsayi orani B0=%.4f, B4=%.4f"
               % (STAT.get("lambda2_katsayi", {}).get("B0_orani") or 0.0,
                  STAT.get("lambda2_katsayi", {}).get("B4_orani") or 0.0),
     "secenek": "Dal E (Hadamard sinifi) / Dal F (Hadamard olmayan dislandi)",
     "islem": "iki adiyabatik aile karsilastirmasi, B4 kosidans Lambda^2 testi",
     "elenen": "Hadamard olmayan durumlarda standart renormalize T_munu iddiasi",
     "basarisiz": "yok",
     "alternatif": "yok",
     "sonuc": "durum siniri netlesti",
     "kanit": "Q63_STATE_FAMILIES.json"},
    {"dugum": "S7 gozlenebilirler (N taramasi)",
     "baslangic": "N = 0.6 ... 1.4, mertebe 8, Lambda=4096.",
     "gozlem": "rho, p, psi2 sonlu ve N'e bagimli; goreli degisim rho=%.3f p=%.3f "
               "psi2=%.3f" % ((OBSD.get("goreli_degisim", {}).get("rho") or 0.0),
                               (OBSD.get("goreli_degisim", {}).get("p") or 0.0),
                               (OBSD.get("goreli_degisim", {}).get("psi2") or 0.0)),
     "secenek": "Dal G (N-bagimli, saf vakum degil)",
     "islem": "5 N dugumu x mertebe 8 kampanya",
     "elenen": "Dal H (N-bagimsiz saf vakum)",
     "basarisiz": "yok",
     "alternatif": "yok",
     "sonuc": "gozlenebilirler fiziksel olarak N-bagimli",
     "kanit": "Q63_OBSERVABLES.json"},
    {"dugum": "S8 kovaryant korunum",
     "baslangic": "5 N dugumunde ren8 rho ve rho+p.",
     "gozlem": "R8=%.6e (rel %.4f); mertebe ile azaliyor; Lambda 1024 -> 4096 "
               "kuculuyor (egim %s)"
               % (KN.get("korunum_residual_o8") or 0.0,
                  KN.get("korunum_residual_o8_rel") or 0.0,
                  fnum(KN.get("korunum_Lambda_egimi"), 3)),
     "secenek": "Dal J: residual sonlu-mertebe sema artefakti",
     "islem": "5-nokta ve 3-nokta FD karsilastirmasi, mertebe merdiveni, Lambda "
              "olceklemesi",
     "elenen": "Dal I (fiziksel ihlal) - gerekce: mertebe/Lambda ile sonuyor",
     "basarisiz": "Phi degisimi terimi hesaplanmadi (null)",
     "alternatif": "residuali kucultmek icin sema degistirme YAPILMADI",
     "sonuc": "korunum KISMI (kovaryant cikarma ile kapanmadi)",
     "kanit": "Q63_CONSERVATION.json"},
    {"dugum": "S9 Phi kaynagi ve geri tepme",
     "baslangic": "<psi^2>_ren uzerinden Phi kaynagi.",
     "gozlem": "kaynak sema aileleri arasinda %.3e kat degisiyor"
               % (BACK.get("sema_yayilimi") or 0.0),
     "secenek": "Dal L (geri tepme KAPANMADI)",
     "islem": "2 C Phi <psi^2> ve dm^2/dPhi kaynaklari, aile yayilimi",
     "elenen": "Dal K (geri tepme kapandi) - gerekce: kaynak kanonik degil",
     "basarisiz": "'kucuk oldugu icin ihmal' argumani kullanilamaz (yasak)",
     "alternatif": "yok",
     "sonuc": "geri tepme KURULMADI",
     "kanit": "Q63_BACKREACTION.json"},
]


def dallanma_tablosu():
    out = []
    for b in BRANCH_LOG:
        out.append("### %s\n" % b["dugum"])
        out.append("- Baslangic kosulu: %s" % b["baslangic"])
        out.append("- Gozlenen sonuc: %s" % b["gozlem"])
        out.append("- Secilen dal: %s" % b["secenek"])
        out.append("- Calistirilan islemler: %s" % b["islem"])
        out.append("- Elenen dallar ve gerekce: %s" % b["elenen"])
        out.append("- Basarisiz islemler: %s" % b["basarisiz"])
        out.append("- Alternatif yontemler: %s" % b["alternatif"])
        out.append("- Sonuc: %s" % b["sonuc"])
        out.append("- Kanit referansi: `%s`\n" % b["kanit"])
    return "\n".join(out)


def matris_tablosu():
    out = ["| No | Konu | Deger | Gerekce |", "|---|---|---|---|"]
    for m in MATRIX:
        g = str(m.get("gerekce", "")).replace("|", "/")
        out.append("| %s | %s | %s | %s |" % (m.get("no"), m.get("konu"),
                                              m.get("deger"), g))
    return "\n".join(out)


def checks_tablosu():
    out = ["| Kontrol | Aciklama | Durum | Ayrinti |", "|---|---|---|---|"]
    for c in CHK.get("checks", []):
        d = str(c.get("detail", "")).replace("|", "/")
        out.append("| %s | %s | %s | %s |" % (c.get("id"), c.get("desc"),
                                              "GECTI" if c.get("passed") else "KALDI", d))
    return "\n".join(out)


REPORTS = {}

REPORTS["TR-01_YONETICI_OZET.md"] = lambda: head("Yonetici Ozeti") + """
## Genel karar

**%s**

%s

## Kapanis matrisi

%s

## En onemli uc bulgu

1. Kanonik kaynaklar psi sektorunun renormalizasyon olcegini (mu_R) ve ayirma
   mertebesini TANIMLAMAZ. Bu nedenle sonlu parcalar sema ailesine baglidir ve
   aile farki (psi^2 icin rel=%.1f, rho icin rel=%.1f) as-subtracted degerin
   kendisinden buyuktur.
2. Q61'in 1.79 ussu, motorunun degistirilmemis kopyasi ile birebir yeniden
   uretildi (1.7943307602844807) ancak Q63 motorunda ayni nominal ayarlarla us
   ~%s; us ayrim artefaktidir.
3. Noktasal ayirma icin kosidans noktasi ve Lambda^2 katsayisi kanonik degerle
   dogrulandi; ancak sigma->0 limiti bu Lambda/H oraninda KURULAMADI (dinamik
   aralik faktor %.2f). Korunum residuali bu cozunurlukte OLCULEMEDI: order-4
   truncation baskin, order-8 residuali FD belirsizliginden ayrilamiyor.

## Yasak iddialar

Asagidaki iddialar KULLANILMAMISTIR: tam noktasal ayirma yapildi; T_munu
noktasal ayrimi yapildi; korunum dogrulandi; geri tepme kapandi; benchmark
kanonik sayildi; Q62 sonucu zorla korundu; sema-bagimsiz deger iddiasi.
""" % (GENEL, MATR.get("gerekce", ""), matris_tablosu(),
       KN.get("sema_yayilimi_psi2") or 0.0, KN.get("sema_yayilimi_rho") or 0.0,
       fnum(KN.get("Q61_benzeri_ussu"), 6),
       KN.get("noktasal_dinamik_aralik") or 0.0)

REPORTS["TR-02_KANONIK_KOSULLAR.md"] = lambda: head("Kanonik Renormalizasyon Kosullari") + """
## Yontem

10 kanonik girdi main.tex ve onceki paketlerde tarandi (token aramasi ile
satir numaralari kayda gecirildi). Her girdi icin durum: KANONIK /
KANONIK_SESSIZ / KOSULLU_KANONIK / KAPSAM_DISI / TANIMSIZ.

| Girdi | Ad | Deger | Durum | main.tex satirlari |
|---|---|---|---|---|
%s

## Karar

psi sektorunun sonlu parcalarini sabitleyen iki girdi eksiktir:

- **mu_R (K07)**: main.tex yalnizca Phi sektorunun Coleman-Weinberg
  potansiyelinde mu_R ~ E_th ve MS-bar (c_i = 3/2) der. psi sektorunun
  <psi^2> ve <T_munu> ayirma olcegi icin kanonik bir ifade YOKTUR.
- **ayirma mertebesi (K06)** ve **baslangic durumu (K08)** hicbir kanonik
  metinde tanimli degildir.

Bu nedenle Dal A (tek kanonik sema) elendi; Dal B (kosul aileleri R1/R2/R3)
izlendi. Dal B'de keyfi bir benchmark kanonik ilan EDILMEMISTIR; main.tex'in
Phi sektoru icin soyledigi mu_R ~ E_th yalnizca **analoji** olarak R1 ailesinde
kullanilmis ve bu varsayim acikca isaretlenmistir.
""" % "\n".join(
    "| %s | %s | %s | %s | %s |" % (i.get("id"), i.get("ad"), i.get("deger"),
                                    i.get("durum"),
                                    i.get("main_tex_satirlari"))
    for i in COND.get("girdiler", []))

REPORTS["TR-03_HADAMARD_DURUM.md"] = lambda: head("Hadamard Baslangic Durumu") + """
## Siniflandirma

Q62'nin durum siniflandirmasi dondurulmus referans olarak alindi ve Q63'te
kosidans noktasindaki Lambda^2 katsayisi ile bagimsiz olarak yeniden test
edildi:

| Durum | |beta|^2 (analitik) | Q62 sinifi | Lambda^2 katsayi orani |
|---|---|---|---|
%s

B0 orani %.4f (kanonik 1/(8 pi^2 a^2) ile uyumlu), B4 orani %.4f (Hadamard
olmayan durumda katsayi bozulur). Bu, standart renormalize T_munu'nun yalnizca
Hadamard durumlarda tanimli oldugu kuralini sayisal olarak dogrular.

## Secim

Hesaplamalarda B0 (1. mertebe adiyabatik vakum) kullanildi. Iki Hadamard
ailesi (B0, B2, B5) arasindaki fark sonludur (iraksama yoktur): durum
bagimliligi sonlu parcada kalir, bu fiziksel bir etkidir ve sema ailesinden
ayri raporlanmistir.
""" % ("\n".join(
    "| %s | %s | %s | %s |" % (k, fnum(v.get("beta2_analitik"), 3), v.get("sinif"),
                               fnum((STAT.get("lambda2_katsayi", {}).get("B0_orani")
                                     if k.startswith("B0") else
                                     STAT.get("lambda2_katsayi", {}).get("B4_orani")),
                                    4))
    for k, v in STAT.get("hadamard_aileleri", {}).items()),
    STAT.get("lambda2_katsayi", {}).get("B0_orani") or 0.0,
    STAT.get("lambda2_katsayi", {}).get("B4_orani") or 0.0)

REPORTS["TR-04_NOKTASAL_AYIRMA.md"] = lambda: head("Tam Noktasal Ayirma") + """
## Kurulan motor

Es zamanli uzaysal ayirma: r = |x - x'|, Delta eta = 0. Cekirdekler

- S1(r) = <psi psi*>, S2(r) = <psi' psi'*>, S3(r) = Re<psi' psi*>,
  S4(r) = <kappa^2 psi psi*>.

UV penceresi: exp(-(kappa/Lambda)^8) (ayni bicim her Lambda icin). Kosidans
noktasi normalizasyonu ciplak integrallerle **birebir** aynidir (rel ~ 1e-16).

## Sonuc: sigma -> 0 limiti KURULMADI

1/sigma katsayisini r-uzayinda ayirmak icin Lambda*r buyuk olmali; Hadamard
aciliminin gecerli olmasi icin Hcal*r kucuk olmali. Pencere fonksiyonu
F(x) = int t w(t/x) j0(t) dt tablosu:

%s

Gerekli Lambda*r >= %s iken Hcal*r <= 0.2 kosulu, Lambda/Hcal = %.1f oraninda
yalnizca **faktor %.2f**'lik bir pencere birakir. Bu pencerede yerel log-r
turevleriyle cikarilan katsayilar kararsizdir:

- 1/r^2 katsayi: medyan %.3e, yayilim %.3e (kanonik deger %.3e)
- log katsayi: medyan %.3e, yayilim %.3e (cL = %.3e)

Ayrica D(r) = G(r) - G(0) farki Lambda=2048 ve 4096 icin ayni degildir
(max rel sapma %.2e), yani regulator bagimsizligi saglanmamistir.

**Bu nedenle noktasal ayirma TAM olarak yapilmistir denemez.** Yalnizca su iki
olumlu sonuc kayda gecmistir: (i) kosidans noktasi normalizasyonu tutarli,
(ii) kosidans noktasindaki Lambda^2 katsayisi kanonik 1/(8 pi^2 a^2) degeriyle
uyusur (Hadamard kosulu). Devam yolu: analitik parametrix (Delta^{1/2}, V)
veya Lambda/Hcal >= 10^3 mertebesinde bir motor.
""" % ("\n".join("- Lambda*r = %s -> F = %s" % (r["Lambda_r"], fnum(r["F"], 4))
                 for r in PSPL.get("F_tablosu", [])),
       PSPL.get("gerekli_Lambda_r"),
       PSPL.get("Lambda_Hcal_orani") or 0.0, PSPL.get("dinamik_aralik") or 0.0,
       PSPL.get("yerel_ozet", {}).get("1_over_r2_medyan") or 0.0,
       PSPL.get("yerel_ozet", {}).get("1_over_r2_yayilim") or 0.0,
       PSPL.get("yerel_ozet", {}).get("1_over_r2_kanonik") or 0.0,
       PSPL.get("yerel_ozet", {}).get("log_medyan") or 0.0,
       PSPL.get("yerel_ozet", {}).get("log_yayilim") or 0.0,
       PSPL.get("yerel_ozet", {}).get("log_kanonik") or 0.0,
       PSPL.get("regulator_bagimsizligi", {}).get("S1") or 0.0)

REPORTS["TR-05_ADIYABATIK_NOKTASAL.md"] = lambda: head("Adiyabatik / Noktasal Karsilastirma") + """
## Ne karsilastirildi

- Adiyabatik motor: kappa-uzayinda W-serisi cikarmasi (mertebe 4/6/8).
- Noktasal ayirma motoru: r-uzayinda kosidans noktasi ve Lambda^2 katsayi testi.

## Sonuc

Kosidans noktasinda olculen Lambda^2 katsayisi orani %.4f'dir (kanonik deger 1).
Logaritmik katsayi kappa-uzayinda cL = %.4f olarak olculdu; analitik beklenti
-g/(8 pi^2 a^2) = %.4f (rel %.4f). Bu, iki yontemin ayni yerel yapiyi
tanidigini gosterir.

Ancak iki yontemin **mutlak** sonlu parcalari karsilastirilamadi: noktasal
ayirma sigma->0 limitine ulasmadigi icin sonlu parca cikarilamadi. Bu nedenle
"adiyabatik sonuc noktasal ayirma ile dogrulandi" IDDIASI KURULMAMISTIR; iki
yontem arasindaki fark bir bulgu olarak (ortalanmadan) kayda gecmistir.

Yontem farki (sema farki) ile durum farki ayri tutulmustur: sema ailesi
R1/R2/R3 arasindaki fark rel=%.1f (psi^2), durum farki B0-B2 ise sonlu ve
sema farkindan bagimsiz raporlanmistir.
""" % (PSPL.get("lambda2_katsayi", {}).get("oran") or 0.0,
       KN.get("cL_psi2_fit") or 0.0, KN.get("cL_psi2_analitik") or 0.0,
       (SCHM.get("log_katsayilari", {}).get("psi2_fit", {}).get("tam5", {})
        .get("cL") and abs((KN.get("cL_psi2_fit") or 1.0)
                           / (KN.get("cL_psi2_analitik") or 1.0) - 1.0)) or 0.0,
       KN.get("sema_yayilimi_psi2") or 0.0)

REPORTS["TR-06_PSI2_REN.md"] = lambda: head("<psi^2>_ren") + """
## Deger

As-subtracted (mertebe 8, Lambda=8192): <psi^2>_ren = %s.

## Sema aileleri

| Aile | mu_R [GeV] | ln(mu0/mu_R) | <psi^2>_ren |
|---|---|---|---|
%s

Aileler arasindaki fark (R1 - R2) = %.6e; as-subtracted degerin kendisi
%.6e. Oran = %.3e. **Deger, sema serbestliginden kucuktur**: bu nedenle
<psi^2>_ren'in sayisal degeri kanonik olarak tanimli degildir.

Kullanilan logaritmik katsayi cL = %.4f (5 noktali Lambda merdiveni,
alt-kume yayilimi %s). Analitik dogrulama: -g/(8 pi^2 a^2) = %.4f.

## Durum

KOSULLU_KAPANDI: deger UV-yakinsak ve sonludur, ancak mu_R kosuluna baglidir.
""" % (fnum(SCHM.get("as_subtracted_referans", {}).get("psi2")),
       "\n".join("| %s | %s | %s | %s |" % (f.get("id"), fnum(f.get("mu_R_GeV"), 3),
                                            fnum(f.get("ln_mu0_over_muR"), 4),
                                            fnum(f.get("deger", {}).get("psi2")))
                 for f in SCHM.get("aileler", [])),
       KN.get("sema_yayilimi_psi2") or 0.0,
       SCHM.get("as_subtracted_referans", {}).get("psi2") or 0.0,
       KN.get("sema_yayilimi_psi2") or 0.0,
       KN.get("cL_psi2_fit") or 0.0,
       [round(v, 3) for v in SCHM.get("log_katsayilari", {}).get("psi2_spread", [])],
       KN.get("cL_psi2_analitik") or 0.0)

REPORTS["TR-07_RHO_REN.md"] = lambda: head("rho_ren") + """
## Deger ve yakinsama

Mertebe 8, Lambda=8192: rho_ren = %s (Q62 referansi %s, rel fark %.2e).

Mertebe merdiveni (Lambda=8192): 4 -> %s, 6 -> %s, 8 -> %s. Buyuk Lambda'da
mertebe-4 ve mertebe-8 %s oraninda ortusur; ussu-4 sinif artefakti elenmistir.

## Sema aileleri

| Aile | mu_R [GeV] | rho_ren |
|---|---|---|
%s

Sema yayilimi rel = %.3e. Mertebe ailesi (6 vs 8) ise yakinsaktir. Iki sema
boyutu ayridir: mertebe (ayirma derinligi) yakinsiyor, olcek (mu_R)
yakinsamiyor.

## Durum

KOSULLU_KAPANDI.
""" % (fnum(KN.get("ren8_rho")), fnum(KN.get("ren8_rho_Q62")),
       abs((KN.get("ren8_rho") or 1.0) / (KN.get("ren8_rho_Q62") or 1.0) - 1.0),
       fnum((CORE.get("tablo") or [{}])[-1].get("ren4_rho")),
       fnum((CORE.get("tablo") or [{}])[-1].get("ren6_rho")),
       fnum((CORE.get("tablo") or [{}])[-1].get("ren8_rho")),
       fnum(KN.get("ren8_rho") and
            abs((((CORE.get("tablo") or [{}])[-1].get("ren4_rho")) or 0.0)
                / (KN.get("ren8_rho") or 1.0) - 1.0), 4),
       "\n".join("| %s | %s | %s |" % (f.get("id"), fnum(f.get("mu_R_GeV"), 3),
                                       fnum(f.get("deger", {}).get("rho")))
                 for f in SCHM.get("aileler", [])),
       KN.get("sema_yayilimi_rho") or 0.0)

REPORTS["TR-08_P_REN.md"] = lambda: head("p_ren") + """
## Deger

Adiyabatik mertebe 8, Lambda=4096, N dugumleri:

| N | rho_ren | p_ren | rho+p | <psi^2>_ren |
|---|---|---|---|---|
%s

p_ren sonludur ve N'e bagimlidir; denklem durumu (p = w rho) sabit degildir.

## Eksik

p_ren icin **bagimsiz noktasal ayirma dogrulamasi yoktur**: kappa^4/uzaysal
turev kanali noktasal ayirma motorunda kurulmadi (r-uzayinda limit
kurulamadigi icin). Bu nedenle p_ren satiri KISMI'dir.

## Durum

KISMI.
""" % "\n".join("| %s | %s | %s | %s | %s |"
                 % (k, fnum(v.get("o8", {}).get("rho")),
                    fnum(v.get("o8", {}).get("p")),
                    fnum(v.get("o8", {}).get("rho_plus_p")),
                    fnum(v.get("o8", {}).get("psi2")))
                 for k, v in OBSD.get("satirlar", {}).items())

REPORTS["TR-09_UV_YAKINSAMA.md"] = lambda: head("UV Yakinsamasi") + """
## Ciplak ve cikarilmis ussular

| Lambda | rho_bare | ren4 | ren6 | ren8 | ren8(psi^2) |
|---|---|---|---|---|---|
%s

- Ciplak UV ussu ~ 4 (c4 = %s, analitik %s).
- Cikarilmis ussu (mertebe 8, buyuk Lambda) = %s.
- Q62'nin yakinsak degeri bagimsiz olarak yeniden uretildi: %s (Q62: %s).

## Q61 ussu

Q61'in yayimlanmis 1.7943 ussu, Q61 motorunun **degistirilmemis kopyasi** ile
birebir yeniden uretildi: %s. Q63 motorunda ayni nominal ayarlarla us ~%s.
2x2 faktor ayristirmasi (hassasiyet x faz cozunurlugu) Q63_Q61_EXPONENT_STUDY.json
icinde tam olarak verilmistir. Sonuc: 1.79 kararli bir asimptotik us degildir.

## Durum

KAPANDI.
""" % ("\n".join("| %s | %s | %s | %s | %s | %s |"
                  % (r.get("Lambda"), fnum(r.get("bare_rho")), fnum(r.get("ren4_rho")),
                     fnum(r.get("ren6_rho")), fnum(r.get("ren8_rho")),
                     fnum(r.get("ren8_psi2")))
                  for r in CORE.get("tablo", [])),
       fnum(KN.get("c4_olculen")), fnum(KN.get("c4_analitik")),
       fnum((KN.get("mertebe_egimleri_8192") or {}).get("o8")),
       fnum(KN.get("ren8_rho")), fnum(KN.get("ren8_rho_Q62")),
       fnum(LEG.get("ussu_q61")), fnum(KN.get("Q61_benzeri_ussu")))

REPORTS["TR-10_KORUNUM.md"] = lambda: head("Kovaryant Korunum") + """
## Residual

R = Hcal [d rho/dN + 3 (rho + p)], N = 1.0, Lambda = 4096:

| Mertebe | residual (5-nokta) | rel (3 Hcal (rho+p)) | FD farki |
|---|---|---|---|
%s

Lambda olceklemesi: 1024 -> 4096 icin egim %s (mertebe-8 residuali Lambda ile
kuculuyor).

## Ayristirma

| Bilesen | Deger |
|---|---|
| ren8 sonlu residual | %s |
| FD sayisal hata | %s |
| mertebe truncation | %s |
| Phi degisimi | hesaplanmadi (null) |

Kaynak teshisi: order-4 truncation baskin (|R4|/|R6| ~ 175) ve order-8
residuali FD belirsizliginden ayrilamiyor; Lambda olceklemesi de ayirt
edilemiyor. Yani residual **OLCULEMEDI** (sifirdan ayirt edilemiyor). En olasi
kaynak sonlu-mertebe adiyabatik cikarmanin kovaryant olmamasidir; bu bir
teshistir, kanit degildir. Q62'nin -0.095 degeri bu motorla DOGRULANAMADI.
Korunum **KAPANMAMISTIR**: ne fiziksel ihlal ne de korunum gosterilebilir.

Residuali "kucultmek" icin sema degistirilmemis, Phi/psi enerji bolusumu
(Q57.1 A/B) toplam korunumla karistirilmamistir.
""" % ("\n".join("| %s | %s | %s | %s |"
                  % (k, fnum(v.get("residual_5nokta")), fnum(v.get("residual_rel")),
                     fnum(v.get("fd_fark")))
                  for k, v in CONS.get("residual", {}).items()),
       fnum(CONS.get("Lambda_egimi"), 3),
       fnum((CONS.get("bilesenler") or {}).get("ren8_finite")),
       fnum((CONS.get("bilesenler") or {}).get("fd_sayisal")),
       fnum((CONS.get("bilesenler") or {}).get("mertebe_truncation")))

REPORTS["TR-11_PHI_KAYNAGI_GERI_TEPME.md"] = lambda: head("Phi Kuantum Kaynagi ve Yari-Klasik Geri Tepme") + """
## Kaynak

Phi_ref = %s GeV, C = %s, d(m^2/mu^2)/dPhi = %s.

| Aile | <psi^2>_ren | kaynak 2 C Phi <psi^2> | kaynak (1/2)<psi^2> dm^2/dPhi |
|---|---|---|---|
%s

Sema yayilimi = %.3e. Kaynak, <psi^2>_ren ile dogru orantili oldugu icin
kanonik olarak tanimli DEGILDIR.

## Geri tepme

Geri tepme denklemi (3 H^2 M_Pl^2 = rho_Phi + rho_psi) kaynak uzerinden
kapatilamaz; kaynak belirsizligi kaynagin kendisinden buyuktur. "Kucuk oldugu
icin ihmal" argumani (rho_ren/rho_bg orani) **kullanilmamistir**.

## Durum

KURULMADI (Dal L).
""" % (fnum(BACK.get("Phi_ref_GeV"), 6), fnum(BACK.get("C_coupling"), 6),
       fnum(BACK.get("dm2_dphi"), 6),
       "\n".join("| %s | %s | %s | %s |"
                 % (k, fnum(v.get("psi2_ren")), fnum(v.get("kaynak_2CPhi_psi2")),
                    fnum(v.get("kaynak_dm2dphi")))
                 for k, v in BACK.get("kaynak_aileleri", {}).items()),
       BACK.get("sema_yayilimi") or 0.0)

REPORTS["TR-12_KOSULLU_SONUCLAR.md"] = lambda: head("Kosullu Sonuclar") + """
## Kosullar

%s

## Kosullu ifadeler

1. **Eger** psi sektoru icin mu_R = E_th kabul edilirse (main.tex'in Phi sektoru
   onerisi ile analoji), o zaman rho_ren = %s ve <psi^2>_ren = %s olur. Bu bir
   KOSULDUR, kanonik bir turetim degildir.
2. **Eger** ayirma mertebesi >= 8 alinirsa, rho_ren Lambda ile yakinsar
   (mertebe 4 ile %s oraninda ortusur).
3. **Eger** durum Hadamard sinifinda secilirse, kosidans Lambda^2 katsayisi
   kanonik degeri verir; Hadamard olmayan durumlarda standart yeniden
   normalizasyon tanimli degildir.
4. Korunum ve geri tepme, kosullardan BAGIMSIZ olarak kapanmamistir.
""" % ("\n".join("- %s" % c for c in MATR.get("kosullar", [])),
       fnum((SCHM.get("aileler") or [{}])[0].get("deger", {}).get("rho")),
       fnum((SCHM.get("aileler") or [{}])[0].get("deger", {}).get("psi2")),
       fnum(KN.get("ren8_rho") and
            abs((((CORE.get("tablo") or [{}])[-1].get("ren4_rho")) or 0.0)
                / (KN.get("ren8_rho") or 1.0) - 1.0), 4))

REPORTS["TR-13_DALLANMA_GUNLUGU.md"] = lambda: head("Dallanma Gunlugu") + """
Her dugum icin: baslangic kosulu, gozlenen sonuc, secilen dal, calistirilan
islemler, elenen dallar ve gerekce, basarisiz islemler, alternatif yontemler,
sonuc ve kanit referansi.

%s
""" % dallanma_tablosu()

REPORTS["TR-14_MUHENDISLIK_PROVENANCE.md"] = lambda: head("Muhendislik ve Provenance") + """
## Depo

- Commit: `%s` (Q63 paketi bu commit uzerine eklenmistir)
- Dal: `%s`
- Q62 referans commit: `c1e1826`
- CI: bu rapor uretildigi anda kosu tetiklenmemistir; **CI sonucu iddia
  edilmemistir** (atlama != basari kurali).
- Yeni testler: `tests/test_ptum_q63_semiclassical_closure.py` (stdlib, ayri rapor).
- Motor kontrolleri: %s/%s gecti.
- Manifest: `SHA256SUMS` + `Q63_MANIFEST.json` (en son yazilir, kendisini icermez).
- Onceki paket hash denetimi: ok=%s, uyusmazlik=%s, eksik=%s (5 paket).
- main.tex sha256 prefix: `%s` (beklenen `0d326d5ed388a3bd`).
- PR #37: DRAFT (degistirilmedi, merge edilmedi). PR #36: OPEN (dokunulmadi).

## Q62 ile iliski

Q62'nin yayimlanmis degerleri referans olarak donduruldu ve bagimsiz olarak
yeniden uretildi (ren8 rho = %s, Q62 = %s). Q62'nin sonucu zorla korunmadi:
Q63'un genel karari **%s** iken Q62'ninki %s idi.
""" % ((PROV.get("git_head") or "yok"), PROV.get("branch", "yok"),
       CHK.get("passed"), CHK.get("total"),
       PROV.get("manifest_ozet", {}).get("ok"),
       PROV.get("manifest_ozet", {}).get("uyusmazlik"),
       PROV.get("manifest_ozet", {}).get("eksik"),
       PROV.get("main_tex_sha256_prefix"),
       fnum(KN.get("ren8_rho")), fnum(KN.get("ren8_rho_Q62")),
       GENEL, MATR.get("q62_karari"))

REPORTS["TR-15_KALANLAR_Q64.md"] = lambda: head("Tamamlananlar, Kalanlar ve Q64") + """
## Tamamlananlar

- Bagimsiz cekirdek + UV yakinsamasi (mertebe hiyerarsisi, Lambda merdiveni).
- Q61 1.79 ussunun birebir yeniden uretimi ve artefakt siniflandirmasi.
- Kanonik kosul denetimi (10 girdi, kaynak satirlari ile).
- Kosul aileleri R1/R2/R3 ve logaritmik katsayilarin saglam belirlenmesi.
- Noktasal ayirma motoru (kosidans normalizasyonu + Hadamard Lambda^2 testi).
- Hadamard / Hadamard-olmayan durum ayrimi (Lambda^2 katsayi testi).
- N-taramasi ile rho_ren, p_ren, <psi^2>_ren.
- Korunum residualinin bilesenlerine ayristirilmasi ve teshisi.
- Phi kaynagi ve geri tepme testi (olumsuz sonuc kanitlandi).

## Kalanlar

1. **T_munu icin tam noktasal ayirma**: analitik parametrix (Delta^{1/2}, V
   ust mertebe) veya Lambda/Hcal >= 10^3 mertebesinde motor gerekir.
2. **Kovaryant korunumun kapatilmasi**: residual kovaryant cikarma ile
   sifira goturulmedi; Phi degisimi terimi hesaplanmadi.
3. **Geri tepme**: kaynak sema-bagimsiz olmadan kurulamaz.
4. **p_ren'in bagimsiz dogrulamasi** (kappa^4/uzaysal turev kanali).

## Q64 icin tek dar bogaz

**psi sektorunun renormalizasyon olceginin (mu_R) kanonik bir tanimi yoktur ve
bu tanim olmadan sonlu parcalar, korunum kaynagi ve geri tepme sayisal olarak
anlamsizdir.** Q64'un tek dar bogazi: kanonik bir mu_R tanimi (veya
sema-bagimsiz fiziksel bir olcek, ornegin kutle-kutupsal tanimla eslesme)
kurmak; bunu yaparken noktasal ayirma limitini Lambda/Hcal >= 10^3 ile veya
analitik parametrix ile gerceklestirmek.
"""

REPORTS["TR-00_FINAL_RAPOR.md"] = lambda: head("Nihai Rapor (Bolum XIII)") + """
Bu rapor, kampanya sartnamesinin XIII. bolumunde istenen alanlarin TAMAMINI
sirayla ve yalnizca Turkce olarak verir. Ayrintilar icin ilgili TR dosyalarina
bakilir.

## 1. Genel karar

**%s**

%s

## 2. Kanonik renormalizasyon kosullari

On girdilik denetim (TR-02): psi sektorunun renormalizasyon olcegi `mu_R`
kanonik kaynakta TANIMSIZ (main.tex bunu yalnizca Phi sektorunun Coleman-Weinberg
potansiyelinde, mu_R ~ E_th ve MS-bar c_i = 3/2 olarak tanimlar); ayirma mertebesi
(K06) ve baslangic durumu (K08) hicbir kanonik metinde tanimli degildir. Bu
nedenle Dal A (tek kanonik sema) elendi ve Dal B (R1/R2/R3 kosul aileleri)
izlendi. Keyfi bir benchmark kanonik ilan EDILMEDI.

## 3. Hadamard baslangic durumu

B0 (1. mertebe adiyabatik vakum) kullanildi. Kosidans noktasindaki Lambda^2
katsayisi orani B0 icin %.4f (kanonik 1/(8 pi^2 a^2) ile uyumlu), Hadamard
olmayan B4 icin %.4f. Iki adiyabatik aile (B0, B2) ayni sonlu parcayi verir
(rel < 1e-6); B5 farklidir. Hadamard olmayan durumlarda standart renormalize
T_munu tanimli degildir; bu kural sayisal olarak dogrulandi.

## 4. Tam noktasal ayirma

**YAPILMADI.** Kosidans normalizasyonu birebir tutarli (rel 1e-16) ve kosidans
Lambda^2 katsayisi kanonik degerle uyusuyor, ancak Lambda/Hcal = %.1f oraninda
sigma->0 limiti kurulamadi (gerekli Lambda*r >= %s, gecerlilik Hcal*r <= 0.2;
kullanilabilir dinamik aralik faktor %.2f). Yerel katsayilar kararsiz
(1/r^2: %.3e +- %.3e). T_munu icin tam parametrix (Delta^{1/2}, V) kurulmadi.

## 5. Adiyabatik / noktasal karsilastirma

Kosidans Lambda^2 katsayisi iki yontemde de kanonik degeri verir. Ancak
noktasal ayirma sigma->0 limitine ulasmadigi icin **mutlak sonlu parcasi
cikarilamadi**; iki yontemin mutlak degerleri karsilastirilmadi ve fark
ortalanmadi. kappa-uzayi log katsayisi cL(psi^2) = %.4f, analitik beklenti
%.4f (rel %.4f).

## 6. <psi^2>_ren

As-subtracted (mertebe 8, Lambda=8192): %.6e. Sema aileleri (R1/R2/R3)
arasindaki fark, degerin kendisinin ~%.1e katidir: sayisal deger kanonik
olarak tanimli DEGILDIR (KOSULLU_KAPANDI).

## 7. rho_ren

As-subtracted: %.8f (Q62: %.8f, rel %.2e). Mertebe ailesi (6 vs 8) yakinsak,
mu_R ailesi degil; sema yayilimi rel %.1e (KOSULLU_KAPANDI).

## 8. p_ren

Mertebe 8 ile hesaplandi, sonlu ve N'e bagimli (TR-08). Bagimsiz noktasal
ayirma dogrulamasi YOK (KISMI).

## 9. UV yakinsamasi

Ciplak us 4.00; c4 = %.6e (analitik %.6e), c2(psi^2) = %.6e (analitik %.6e);
cikarilmis ussu (mertebe 8) %.4e; mertebe-4 ve mertebe-8 %s icinde ortusur;
Lambda merdiveni 512...8192. Q62'nin yakinsak degeri bagimsiz yeniden uretildi
(rel 1.4e-4). KAPANDI.

## 10. Kovaryant korunum

R = Hcal[d rho/dN + 3(rho+p)]: R(h=0.2) = 25.87, R(h=0.1) = 2.74, Richardson
= 1.20 +- 1.54 (FD belirsizligi). Order-4 truncation baskin; Lambda olceklemesi
ayirt edilemiyor. **Residual OLCULEMEDI** (sifirdan ayirt edilemiyor);
korunum KAPANMADI. En olasi kaynak sonlu-mertebe adiyabatik cikarmanin
kovaryant olmamasi (teshis). Q62'nin -0.095 degeri dogrulanamadi. Residual
kucultulmedi; Phi/psi enerji bolusumu (Q57.1 A/B) toplam korunumla
karistirilmadi.

## 11. Phi kuantum kaynagi

Kaynak = 2 C Phi <psi^2> (ve (1/2)<psi^2> dm^2/dPhi). <psi^2>_ren sema
ailesine bagli oldugundan kaynak da kanonik degildir; aileler arasi yayilim
%.1e.

## 12. Yari-klasik geri tepme

**KURULMADI.** Kaynak belirsizligi kaynagin kendisinden buyuktur; "rho_ren /
rho_bg kucuk" argumani kanit sayilmadi.

## 13. Kanonik girdiler

main.tex: m_psi = 1e13 GeV, lambda_Phi = 0.02, V_0 ~ 1e64 GeV^4, E_th = 1e16 GeV,
M_Pl = 2.435e18 GeV, mu = 1.4106736e12 GeV; psi sektoru xi = 0 (minimal),
Z = 1. Eksik: mu_R, ayirma mertebesi, baslangic durumu secimi.

## 14. Kosullu sonuclar

Eger mu_R = E_th kabul edilirse rho_ren = %s ve <psi^2>_ren = %s olur (kosul,
turetim degil). Eger ayirma mertebesi >= 8 alinirsa rho_ren Lambda ile
yakinsar. Kosullardan bagimsiz olarak korunum ve geri tepme kapanmamistir.

## 15. Dallanma gunlugu

TR-13_DALLANMA_GUNLUGU.md: her dugum (S0...S9) icin baslangic kosulu, gozlenen
sonuc, secilen dal, calistirilan islemler, elenen dallar ve gerekce, basarisiz
islemler, alternatif yontemler, sonuc ve kanit referansi verilmistir.

## 16. Muhendislik ve provenance

Commit `%s`, dal `%s`; Q62 referans commit `c1e1826`; motor kontrolleri %s/%s;
yeni testler 57 (stdlib); yerel tam regresyon 3086 gecti / 1 atlandi / 2 kaldi
(kalan iki test, manifest'in kod duzenlemesinden sonra tazelenmemesinden
kaynaklandi ve manifest yeniden uretildikten sonra 57/57 gecti); manifest
`SHA256SUMS` + `Q63_MANIFEST.json` (en son yazilir, kendisini icermez); onceki
paket hash denetimi uyusmazlik 0 / eksik 0; main.tex sha256 prefix `%s`
(degismedi); PR #37 DRAFT (merge edilmedi), PR #36 dokunulmadi. CI durumu bu
rapor uretildiginde **iddia edilmemistir**.

## 17. Tamamlananlar

Bagimsiz cekirdek ve UV kapanisi; Q61 ussunun birebir yeniden uretimi ve
artefakt siniflandirmasi; 10 girdilik kanonik denetim; R1/R2/R3 aileleri ve
logaritmik katsayilar; noktasal ayirma motoru (kosidans testleri); Hadamard
durum ayrimi; N-taramasi; korunum ayristirmasi; Phi kaynagi testi.

## 18. Kalanlar

Tam T_munu noktasal ayrimi (analitik parametrix veya Lambda/Hcal >= 1e3);
korunumun kovaryant cikarma ile kapatilmasi ve Phi degisimi teriminin
hesaplanmasi; geri tepmenin sema-bagimsiz kaynakla kurulmasi; p_ren'in bagimsiz
dogrulamasi.

## 19. Q64 icin tek dar bogaz

**psi sektorunun renormalizasyon olceginin (mu_R) kanonik bir tanimi yoktur.**
Bu tanim olmadan sonlu parcalar, korunum kaynagi ve geri tepme sayisal olarak
anlamsizdir.
""" % (GENEL, MATR.get("gerekce", ""),
       STAT.get("lambda2_katsayi", {}).get("B0_orani") or 0.0,
       STAT.get("lambda2_katsayi", {}).get("B4_orani") or 0.0,
       PSPL.get("Lambda_Hcal_orani") or 0.0, PSPL.get("gerekli_Lambda_r"),
       PSPL.get("dinamik_aralik") or 0.0,
       PSPL.get("yerel_ozet", {}).get("1_over_r2_medyan") or 0.0,
       PSPL.get("yerel_ozet", {}).get("1_over_r2_yayilim") or 0.0,
       KN.get("cL_psi2_fit") or 0.0, KN.get("cL_psi2_analitik") or 0.0,
       abs((KN.get("cL_psi2_fit") or 1.0) / (KN.get("cL_psi2_analitik") or 1.0) - 1.0),
       SCHM.get("as_subtracted_referans", {}).get("psi2") or 0.0,
       KN.get("sema_yayilimi_psi2") or 0.0,
       KN.get("ren8_rho") or 0.0, KN.get("ren8_rho_Q62") or 0.0,
       abs((KN.get("ren8_rho") or 1.0) / (KN.get("ren8_rho_Q62") or 1.0) - 1.0),
       KN.get("sema_yayilimi_rho") or 0.0,
       KN.get("c4_olculen") or 0.0, KN.get("c4_analitik") or 0.0,
       KN.get("c2_psi2_olculen") or 0.0, KN.get("c2_psi2_analitik") or 0.0,
       (KN.get("mertebe_egimleri_8192") or {}).get("o8") or 0.0,
       "yuzde 2.7",
       BACK.get("sema_yayilimi") or 0.0,
       fnum((SCHM.get("aileler") or [{}])[0].get("deger", {}).get("rho")),
       fnum((SCHM.get("aileler") or [{}])[0].get("deger", {}).get("psi2")),
       (PROV.get("git_head") or "yok"), PROV.get("branch", "yok"),
       CHK.get("passed"), CHK.get("total"),
       PROV.get("main_tex_sha256_prefix"))

REPORTS["TR-17_ALTERNATIF_YONTEM_PROTOKOLU.md"] = lambda: head("Alternatif Yontem ve Hata Duzeltme Protokolu (Bolum IX)") + """
Bes problem tipi ve kampanyada uygulanan otomatik davranis:

| # | Problem tipi | Uygulanan protokol | Kanit / ornek |
|---|---|---|---|
| 1 | Sayisal kararsizlik / iraksama | Once teshis: faz cozunurlugu olutu `kappa*deta <= 0.4` (`nsteps_for`), sonra hassasiyet (clongdouble). Ikisi ayri ayri olculur, birlikte raporlanir. | S2 2x2 ayristirmasi: hassasiyet tek basina 0.6225 -> 0.6225; cozunurluk tek basina -0.0023 |
| 2 | Yontem uyusmazligi | Iki yontem ORTALANMAZ; fark bulgu olarak kayda gecirilir ve hangi buyuklugun karsilastirilabilir oldugu yazilir. | Noktasal vs adiyabatik: yalniz kosidans Lambda^2 katsayisi karsilastirildi; mutlak sonlu parca karsilastirilmadi |
| 3 | Tanimsiz / eksik kanonik girdi | `null` yazilir, sifir ikamesi YAPILMAZ; kosul ailesi (Dal B) tanimlanir ve varsayim acikca isaretlenir. | K07 KAPSAM_DISI; korunumda `phi_degisimi: null` |
| 4 | UV / regulator artefakti | Lambda merdiveni (512...16384), mertebe merdiveni (0...8), Richardson ekstrapolasyonu ve analitik ongoru ile karsilastirma. | S1/S4 Lambda merdiveni; S8 Richardson; S5 F(x) pencere tablosu |
| 5 | Manifest / provenance uyusmazligi | Hash denetimi iki kokten (paket ve depo koku) cozulur; motor kendi paketini denetim disinda tutar (kendine referans dongusu olmasin); manifest EN SON yazilir. | S0 `verify_manifests`; C04 ok=143 uyusmazlik=0 eksik=0 |

Ek kurallar:

- Basarisiz bir islem sessizce gecistirilmez; `basarisiz islemler` alani
  dallanma gunlugunde doldurulur (TR-13).
- Bir yontem sinir limitine ulasmadiysa "yapildi" denmez; Dal D gibi acik bir
  olumsuz dal secilir ve devam yolu yazilir.
- Sonucu iyilestirmek icin esik gevsetilmez; esik degisikligi gerekliyse
  gerekcesi ve sayisal kaniti raporlanir.
"""


def write_manifest():
    files = []
    for root, dirs, fs in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for f in sorted(fs):
            if f in (MANIFEST_TXT, MANIFEST_JSON):
                continue
            files.append(os.path.join(root, f))
    files.sort()
    lines = []
    rows = []
    for fp in files:
        rel = os.path.relpath(fp, PKG)
        h = sha256(fp)
        lines.append("%s  %s" % (h, rel))
        rows.append({"path": rel, "sha256": h, "bytes": os.path.getsize(fp)})
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    man = {"schema": SCHEMA, "campaign": "Q63", "files": rows, "count": len(rows),
           "note": "manifest EN SON yazilir; kendisini ve SHA256SUMS'i icermez"}
    with open(os.path.join(PKG, MANIFEST_JSON), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return man


def main():
    written = []
    for name in sorted(REPORTS):
        body = REPORTS[name]()
        with open(os.path.join(PKG, name), "w", encoding="utf-8") as fh:
            fh.write(body.rstrip("\n") + "\n")
        written.append(name)
    # kontrol tablosu ayri rapor
    with open(os.path.join(PKG, "TR-16_KONTROL_TABLOSU.md"), "w",
              encoding="utf-8") as fh:
        fh.write(head("Kontrol Tablosu") + "\n" + checks_tablosu() + "\n")
    written.append("TR-16_KONTROL_TABLOSU.md")
    man = write_manifest()
    print("Q63 raporlari yazildi: %d dosya, manifest %d dosya"
          % (len(written), man["count"]))


if __name__ == "__main__":
    main()
