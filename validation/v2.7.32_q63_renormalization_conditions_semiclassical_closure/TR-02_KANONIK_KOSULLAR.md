# Q63 - Kanonik Renormalizasyon Kosullari

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Yontem

10 kanonik girdi main.tex ve onceki paketlerde tarandi (token aramasi ile
satir numaralari kayda gecirildi). Her girdi icin durum: KANONIK /
KANONIK_SESSIZ / KOSULLU_KANONIK / KAPSAM_DISI / TANIMSIZ.

| Girdi | Ad | Deger | Durum | main.tex satirlari |
|---|---|---|---|---|
| K01 | psi kutlesi m_psi | 1.0e13 GeV | KANONIK | [840, 841, 843, 1242, 1389, 1392] |
| K02 | Phi kendine-ciftlenmesi lambda_Phi | 0.02 | KANONIK | [66, 162, 1425, 1474, 1747, 2887] |
| K03 | Vakuum enerjisi V_0 | 1.0e64 GeV^4 | KANONIK | [950] |
| K04 | Egrilik eslesmesi xi (psi sektoru) | 0 (minimal) | KANONIK_SESSIZ | [2213, 5508, 5544, 5599, 5602, 5603] |
| K05 | Dalga fonksiyonu yeniden normalizasyonu Z | 1 | KANONIK_SESSIZ | [] |
| K06 | psi sektoru ayirma merdiveni (adiyabatik mertebe) | 4/6/8 arasinda secim yok | TANIMSIZ | [] |
| K07 | psi sektoru renormalizasyon olcegi mu_R | TANIMSIZ (Phi sektoru icin mu_R ~ E_th, MS-bar c_i=3/2) | KAPSAM_DISI | [300, 316, 319, 326, 338, 339] |
| K08 | baslangic durumu (vakum secimi) | B0 adiyabatik 1. mertebe (kanonik secim degil) | TANIMSIZ | [] |
| K09 | Phi/psi ayrimi (enerji bolusumu A/B) | Q57.1 A/B konvansiyonu korunur | KOSULLU_KANONIK | [] |
| K10 | iz anomalisi katsayisi (a2 Seeley-DeWitt) | operator tarafindan sabit: m^2 + R/6 (xi=0) | KANONIK | [] |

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
