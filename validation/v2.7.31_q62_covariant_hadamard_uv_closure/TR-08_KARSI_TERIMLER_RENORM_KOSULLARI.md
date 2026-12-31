# TR-08 SONLU KARSI-TERIMLER VE YENIDEN NORMALIZASYON KOSULLARI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 8.1 Envanter

| # | karsi-terim | iraksama | durum | kanonik deger | gereken girdi |
|---|---|---|---|---|---|
| 1 | Z_psi (alan normalizasyonu) | yok (serbest alan, dalga fonksiyonu yeniden normalizasyonu sonlu) | `REQUIRES_RENORMALIZATION_CONDITION` | YOK | psi alan normalizasyon kosulu (orn. kinetik terim = 1/2) |
| 2 | delta m^2 (kutle karsi-terimi) | ~ Lambda^2 (ve m^2 ln Lambda) | `CANONICALLY_SPECIFIED` | 1.000000e+13 | yok (kanonik); sonlu kisim SCHEME_DEPENDENT |
| 3 | Lambda_cc (kozmoloji-sabiti tipi terim) | ~ Lambda^4 | `REQUIRES_RENORMALIZATION_CONDITION` | YOK | kozmoloji sabiti gozlem degeri veya PTUM vac. enerjisi kosulu |
| 4 | Einstein-Hilbert (R) karsi-terimi | ~ R Lambda^2 | `REQUIRES_RENORMALIZATION_CONDITION` | 2.435000e+18 | G_N olcegi / graviton sektoru kosulu |
| 5 | ikinci mertebe egrilik (R^2, R_munu R^munu) | ~ ln Lambda | `SCHEME_DEPENDENT` | YOK | yuksek-turev egrilik sektorunun baglanma sabitleri (kanonik degil) |
| 6 | zamana bagli kutle yerel terimleri ((dm^2)^2, m^2 d^2) | ~ ln Lambda ve Lambda^2 | `DERIVABLE_FROM_CANONICAL_INPUTS` | YOK | yok (turetilebilir); sayisal deger Motor B lnL katsayisinda |
| 7 | sonlu yeniden normalizasyon sabitleri / mu_R | sonlu | `REQUIRES_RENORMALIZATION_CONDITION` | YOK | referans olcek mu_R ve olcum kosulu |
| 8 | Phi-psi baglanti sabiti c | yok | `CANONICALLY_SPECIFIED` | 8.669966e-12 | yok |
| 9 | ilk kuantum durumu (B0-B5 secimi) | durum bagimli (Hadamard sinifi) | `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` | YOK | sicrama/PTUM gecisinde durum kosulu (kanonik kaynakta yok) |
| 10 | gravitational karsi-terim degerleri (sicrama aninda) | sonlu | `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` | YOK | kuantum-gravite sektorunun sinir kosulu (kanonik kaynakta yok) |

Kullanilan durum kumesi: CANONICALLY_SPECIFIED, DERIVABLE_FROM_CANONICAL_INPUTS, NOT_COMPUTABLE_FROM_CANONICAL_INPUTS, REQUIRES_RENORMALIZATION_CONDITION, SCHEME_DEPENDENT

## 8.2 c0 belirsizligi: yeniden normalizasyon kosulunun sayisal ifadesi

Motor B'nin yerel fitinde ln Lambda ile sabit terim, sonlu kesme penceresinde dejenere olur (ln Lambda'nin araligi yalnizca 2.773). Bu yuzden:

| varyant | rho icin c0 | <psi^2> icin c0 |
|---|---|---|
| log terimli (4 parametre) | 3.232540e+05 | 229.805997 |
| log'suz (3 parametre) | -79453.008204 | -54.587969 |
| fark | 4.027071e+05 (125%) | 124% |

Bu, 'sonlu kisim tek basina tanimli degildir' ifadesinin SAYISAL kanitidir. Fiziksel olarak beklenen budur: sonlu yerel terimler semaya baglidir. Q62 hicbir sonlu degeri kanonik olarak SUNMADI.

## 8.3 Kosul ailesi (parametrelestirme)

- Form: `rho_ren(mu) = rho_ren(M) + sum_i b_i ln(M/mu) + alpha_R R^2 + beta_cc`
- Serbest parametreler: mu_R (referans olcek), alpha_R (R^2 katsayisi), beta_cc (kozmoloji-sabiti sonlu kaymasi)
- Teori tarafindan sabitlenen: Lambda^4, Lambda^2, ln Lambda katsayilari (Hadamard), iz anomalisi b_i
- Etiket: `CONDITIONAL_BENCHMARK`
- Varsayimlar: tek gercek skaler, minimal baglanma; m_eff^2(t) kanonik Phi arka planindan; Lambda >> mu, adiabatik pencere icinde; PTUM baslangic durumu Hadamard sinifinda secilmis

## 8.4 Benchmark ayrimi

Asagidaki degerler YALNIZCA kosullu benchmark'tir; kanonik PTUM parametresi degildir ve oyle sunulmadi:

- rho_ren(8, Lambda=2048) = 0.43999958 mu^4 (kosullu: durum=B0, sema=8. mertebe adiyabatik, mu_R serbest)
- <psi^2>_ren(8, Lambda=2048) = 2.77571121e-04 mu^2 (ayni kosullar)
- Motor B cL(rho) = -74168.6522 (dejenereligi nedeniyle yalnizca buyukluk mertebesi anlamli)

Kanit: evidence/Q62_COUNTERTERMS.json (sha256 4f424e3235b4eb61...)
