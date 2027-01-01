# TR-06 B0-B5 UV SINIFLANDIRMASI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 6.1 Olcutler

Siniflandirma iki kanala dayanir: (i) eta0 kosulundan ANALITIK |beta|^2 (beta = (1/2)[c - (i/W)(cQ + u'/A)], c = u/A, A = 1/sqrt(2W)); (ii) evolusyon sonrasi Lambda=8192'ye kadar sayisal |beta_k|^2 (8. mertebe adiyabatik referansa gore). Sayisal kanal 1e-10 tabaninin altinda ise AYIRT EDICI DEGILDIR; o durumda sinif, sonlu mertebe adiyabatik vakuum olma yapisindan (analitik) cikarilir ve bu acikca belirtilir.

## 6.2 Sonuclar

| dal | analitik beta^2(UV) | sayisal beta^2(UV) | egim | sinif | gerekce |
|---|---|---|---|---|---|
| B0 | 0 | 9.141e-26 | -3.46 | ADIABATIC_ORDER_FINITE | sayisal kanal yetersiz/adiyabatik mertebe |
| B1 | 1.0000 | 1.000 | 1.30e-16 | NON_HADAMARD_ESTABLISHED | analitik kanit |
| B2 | 0 | 9.141e-26 | -3.46 | ADIABATIC_ORDER_FINITE | sayisal kanal yetersiz/adiyabatik mertebe |
| B3 | 0.1250 | 0.125 | -8.14e-12 | NON_HADAMARD_ESTABLISHED | analitik kanit |
| B4 | 0.2500 | 0.250 | -6.31e-12 | NON_HADAMARD_ESTABLISHED | analitik kanit |
| B5 | 1.6495e-11 | 9.142e-26 | 1.55 | ADIABATIC_ORDER_FINITE | sayisal kanal yetersiz/adiyabatik mertebe |

## 6.3 Sinif anlamlari

- `NON_HADAMARD_ESTABLISHED` (B1, B3, B4): |beta_k|^2 UV'de SIFIRA GITMIYOR (sirasiyla 1, 0.125, 0.25). Bu, tum mertebeler icin gecerlidir cunku |beta|^2 sinirin kendisi sifirdan farklidir; sayisal kanal da bunu dogruluyor (1e-1 mertebesinde).
- `ADIABATIC_ORDER_FINITE` (B0, B2, B5): durum sonlu mertebe adiyabatik vakumdur. Tum mertebeleri eslestiremedigi icin kesin anlamda Hadamard degildir; ancak kusuru mertebeyle birlikte daha yuksek kuvvette azalir. Sayisal |beta|^2 bu dallarda 1e-10 tabaninin altinda kaldigi icin kanal ayirt edici degil - bu bir kanit eksikligi olarak kaydedilmistir.
- `HADAMARD_ESTABLISHED` HICBIR dala verilmedi: sonsuz mertebe adiyabatik vakum sonlu sayisal yontemle kurulamaz. Bu, 'basarisizlik' degil, yontemin dogal siniridir ve Q61'in B4 icin yaptigi gibi otomatik ret de kabul de yapilmadi.

## 6.4 Q61'in B4 karari ile iliski

Q61 B4'u `NON_HADAMARD` ilan etmisti. Q62 bunu OTOMATIK KABUL ETMEDI; once analitik |beta|^2 hesabi yapildi (1/4) ve sayisal kanal (|beta|^2 ~ 1, egim ~0) bunu destekledi. Yani sonuc ayni, ancak gerekce artik UV asimptotik bir kanittir.

Kanit: evidence/Q62_STATE_CLASSIFICATION.json (sha256 fedecc1e902acf73...)
