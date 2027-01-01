# TR-05 Olcek Bagimsizligi (Bolum V)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Tanim ve uc terim ayrisimi

    dO_phys/dln mu_R = [acik mu_R bagimliligi] + [RG akisi] + [sonlu kosul]

Test buyuklugu:

    F(phi; mu_R) = mu_R dV/dmu_R = acik terim (1-loop) + beta terimleri (TREE)

Dogru kuantum sayimi kritiktir: beta terimleri 1-loop potansiyeline de
uygulanirsa O(hbar^2) cift sayim olur ve iptal BOZULUR (TR-03, Tablo 1).

## 2. Sonuc: alan-bagimli kalinti SIFIR

| mu_R | F(0) | -m^4/(32 pi^2) | alan bagimliligi | vakum sapmasi |
|---|---|---|---|---|
| 15.93 | -3.16629e+49 | -3.16629e+49 | 1.7e-13 | 0 |
| 1.0e+06 | -3.16629e+49 | -3.16629e+49 | 2.0e-13 | 0 |
| 1.0e+10 | -3.16629e+49 | -3.16629e+49 | 1.1e-13 | 0 |
| 1.0e+13 | -3.16629e+49 | -3.16629e+49 | 1.1e-13 | 0 |
| 1.0e+16 | -3.16629e+49 | -3.16629e+49 | 1.1e-13 | 0 |

En buyuk alan bagimliligi: **1.99572e-13** (5 mu_R x 5 phi). Yani alan-bagimli tum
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
| 0.10 | 1.7e-13 |
| 0.05 | 2.6e-14 |
| 0.03 | 1.1e-14 |

Uc lambda degerinde de makine hassasiyetinde: 1-loop'da alan-bagimli kalinti
YOKTUR; 2-loop terimi mertebesi O(lam^2) olacaktir (olculmedi).

## 5. Gecerlilik penceresi

Kriter: b_lam |ln(m^2/mu_R^2)| < 0.3. Pencere: yok .. yok (cok genis; pratikte
tum ilgili olcekler icinde). Bu, 1-loop genlesmesinin bozulmadigi bolgedir.

## 6. Dal karari

Dal E (kalinti olculdu, >=3 olcek, calistirilmis baglasimlar, mertebe
bagimliligi, gecerlilik penceresi). Dal F'ye gerek kalmadi.
