# TR-07 UV YAKINSAMASI, KESME ANALIZI VE 1.79 USSUNUN YENIDEN OLCULMESI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 7.1 Sayisal gerceklik: hane butcesi

Lambda^4 ~ 1e13 mu^4 iken sonlu kisim ~0.4 mu^4: 14 hane kaybi. Cift hassasiyette (eps 1e-16) sonlu kisim Lambda ~ 1e4 mu uzerinde cikarilamaz. Bu yuzden kampanya iki katmanda kosuldu: float64 (buyuk Lambda) ve clongdouble (~1e-19, Lambda<=2048). Ayrica faz cozunurlugu olutu (adim basina kappa*deta <= 0.4) uygulandi.

## 7.2 Buyuk Lambda (float64): ciplak davranis

| Lambda | ciplak rho | rho/(Lambda^4/16 pi^2 a^4) | <psi^2>/(Lambda^2/8 pi^2 a^2) |
|---|---|---|---|
| 512 | 9.195486e+06 | 1.153685 | 0.822180 |
| 1024 | 1.327982e+08 | 1.041321 | 0.931061 |
| 2048 | 2.062103e+09 | 1.010608 | 0.976353 |
| 4096 | 3.273467e+10 | 1.002676 | 0.992466 |
| 8192 | 5.227074e+11 | 1.000671 | 0.997709 |

Ciplak us: 3.9971 (beklenen 4). Baskin Hadamard katsayisi orani: 1.000671.

## 7.3 1.79 ussu: YENIDEN OLCUM VE TESHIS

| rejim | olculen us |
|---|---|
| 4. mertebe, Lambda<=8192, yeterli adim | 0.0048 |
| 8. mertebe, Lambda<=8192, yeterli adim | 0.0046 |
| 6. mertebe, clongdouble, Lambda<=2048 | -3.2744e-04 |
| 8. mertebe, clongdouble, Lambda<=2048 | -3.5400e-04 |
| Q61 referansi | 1.7943 |

**Teshis: 1.79 yeniden uretilmedi.** Nedeni iki ayri artefaktin birlesimi:

1. FAZ COZUNURLUGU: Lambda=16384'te n1=700 (Q61 benzeri) ile n1=1400 arasindaki fark 52.2%. Yetersiz adim sayisi, kesme buyudukce buyuyen SAHTE bir pozitif us uretir (olculen sahte us 0.623).
2. HANE BUTCESI: cift hassasiyette cikarma artigi, cikarilan terimin 1e-16'si mertebesinde gurultuyle kaplanir; kesme buyudukce gurultu buyudugu icin 'yavas yakinsayan' bir us gorunumu dogar.

Yeterli cozunurluk ve hassasiyette 16384 ile 8192 arasindaki fark 0.012, 4. vs 8. mertebe farki 0.027 (sonlu mertebe sema kaymasi) ve 6. vs 8. farki 0.001'dir. Yani cikarma Lambda ile YAKINSIYOR.

## 7.4 Kesme/izgara/zaman penceresi ayrimi

| etki | olcum | yorum |
|---|---|---|
| Lambda kesme | 8. mertebe rho, Lambda in [512,2048]: yayilim 0.0073 | KONVERJANS (kesme bagimsiz) |
| kappa izgarasi (dk 2->1) | 1.05e-06 | ihmal edilebilir |
| kuadratur kurali | 1.39e-06 | ihmal edilebilir |
| zaman penceresi (N=1 vs N=0.5) | 4./8. fark 0.004 | yakinsama pencereye duyarli degil |
| adim sayisi | n1 700->1400: 0.522 (Lambda=16384) | KRITIK |

Bu ayrim Q61'de karistirilmisti (Lambda bagimliligi, izgara hatasi ve durum bagimliligi ayni us icinde goruluyordu).

Kanit: evidence/Q62_ENGINE_A_CAMPAIGN.json (sha256 0f5a3798a46b0c00...) ; evidence/Q62_ENGINE_A_EXTENDED.json (sha256 b7775c415bbface2...) ; evidence/Q62_NUMERICAL_CONTROLS.json (sha256 690efa3415431df5...)
