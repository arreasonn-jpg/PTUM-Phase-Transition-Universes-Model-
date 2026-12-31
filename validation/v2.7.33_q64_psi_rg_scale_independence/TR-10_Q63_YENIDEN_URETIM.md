# TR-10 Q63 Bagimsiz Yeniden Uretim (Bolum X)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Sinirlama (once yazilir)

Bu bir BAGIMSIZ CALISTIRMADIR; motor Q63 cekirdeginin yeniden turetilmis halidir ve ayni sayisal semayi kullanir. Bagimsiz sayisal sema degildir.

Bu bir BAGIMSIZ CALISTIRMADIR; bagimsiz bir sayisal SEMA degildir. Motor Q63
cekirdeginin yeniden turetilmis halidir ve ayni adim/cozunurluk kurallarini
kullanir. Sonuclarin bit-bit cikmasi bu nedenle beklenen bir sonuctur ve
"bagimsiz dogrulama" olarak SUNULMAZ.

## 2. Arka plan

a_ref = 2.718273 ; Hcal_ref = 43.30180 ; m2_ref = 5845.0592 -> Q63 ile ayni.

## 3. Ladder

| Lambda | rho_bare | psi2_bare | ren8(rho) |
|---|---|---|---|
| 512.0 | 9.1954855e+06 | 369.42895058 | 0.44295203 |
| 1024.0 | 1.3279823e+08 | 1673.40855406 | 0.43972306 |
| 2048.0 | 2.0621027e+09 | 7019.25379305 | 0.43999958 |
| 4096.0 | 3.2734668e+10 | 28540.35348932 | 0.44006729 |
| 8192.0 | 5.2270745e+11 | 1.1476460e+05 | 0.44140625 |

## 4. Karsilastirma

| Nicelik | Bu kampanya | Q63 | rel fark |
|---|---|---|---|
| ren8_rho | 0.44140625 | 0.44140625 | 0 |
| ren8_rho_Q62 | 0.44140625 | 0.44146730 | 1.4e-04 |
| c4_olculen | 1.1606437e-04 | 1.1606437e-04 | 0 |
| c2psi2_olculen | 0.00171013 | 0.00171013 | 0 |
| cL_psi2_fit | -65.43570356 | -65.43570356 | 0 |
| cL_psi2_analitik | -67.60407735 | -67.60407735 | 0 |

## 5. Log katsayisi

cL(<psi^2>) fit = -65.43570 ; analitik = -67.60408 ; goreli sapma = 0.0321. Bu 3.21%'lik sapma
Q63'te de aynidir ve KORUNMUSTUR (duzeltilmedi, ortalanmadi).

## 6. Bolum X kalemleri

- UV katsayilari c4, c2(psi2): uretildi (TR-03/TR-10 tablo).
- ren8(rho): uretildi, bit-bit.
- log katsayisi: uretildi.
- R1/R2/R3 farklari: TR-06 (Q64_SCALE_FAMILIES.json).
- Nokta-ayirma penceresi: TR-07.
- Korunum kalintisi: TR-08 (Q63 olcumu kullanildi, yeniden kosulmadi).
