# TR-04 MOTOR A: ADIYABATIK CIKARMA
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 4.1 Yontem

Konformal mod denklemi u'' + Omega^2 u = 0, Omega^2 = kappa^2 + a^2 m_eff^2 - a''/a. W-serisi sabit nokta iterasyonu: W^2 = Omega^2 - W''/(2W) + 3 W'^2/(4W^2). Mertebeler 0,2,4,6,8; her mertebe icin adiyabatik mod A = 1/sqrt(2W), u' = (-iW - Q)A, Q = W'/(2W). Cikarma MOD-MOD yapilir:

    rho_ren^(n)(Lambda) = (1/4 pi^2 a^4) int_0^Lambda dk k^2 [rho_i^durum(k) - rho_i^(n)(k)]

Mevcut butun arka plan turevleri, ucgen ozyineleme ile kurulan konformal Taylor serisinden (20 terim, ucgen: u'' = -2 Hcal u' - a^2 V') gelir; seri yalnizca YEREL turev cikarimi icin kullanilir (TR-02 not: seri yakinsama yaricapi ~1/Hcal oldugundan zaman icinde evolusyon icin KULLANILMADI).

## 4.2 Sayisal cozucu ve hata butcesi

- Mod evolusyonu: sabit Omega^2 icin EXACT uniter adim + 4. mertebe Yoshida kompozisyonu + Richardson (16/15). det M = 1 korunur (kontrol C4: 6.66e-16).
- FAZ COZUNURLUK OLUTU: adim basina kappa*deta <= 0.4, yani n >= 2.5 * Lambda * deta. Bu olcut saglanmazsa sonuc SAHTE bir pozitif us uretir (asagida).
- kappa izgarasi: dk = 2 (referans) ve dk = 1 (kontrol): sonuc 1.05e-06 bagil degisiyor.
- Kuadratur: trapez vs Simpson: 1.39e-06 bagil fark.
- Baslangic durumu: eta0'da (N=0) ilgili mertebenin adiyabatik vakuumu; B1/B3/B4 icin bilincli olarak farkli durumlar.

## 4.3 Sonuclar (clongdouble, Lambda = 128..2048)

| Lambda | rho_ren(4) | rho_ren(6) | rho_ren(8) | <psi^2>_ren(8) |
|---|---|---|---|---|
| 128 | 0.398183 | 0.351951 | 0.342940 | 3.958366e-04 |
| 181 | 0.479477 | 0.472184 | 0.478744 | 2.163176e-04 |
| 256 | 0.379190 | 0.487708 | 0.495738 | 2.731393e-04 |
| 362 | 0.409833 | 0.439784 | 0.434787 | 2.725116e-04 |
| 512 | 0.450213 | 0.442562 | 0.442952 | 2.768236e-04 |
| 724 | 0.436112 | 0.439283 | 0.440084 | 2.778086e-04 |
| 1024 | 0.429402 | 0.439139 | 0.439723 | 2.775704e-04 |
| 1448 | 0.428238 | 0.439509 | 0.440054 | 2.775792e-04 |
| 2048 | 0.427930 | 0.439460 | 0.440000 | 2.775711e-04 |

Gecerlilik bolgesi: Lambda >= 10 m_eff = 764.53 (altindaki iki nokta adiyabatik olmadigi icin yorumlanmaz; tabloda goruluyor).

Yakinsama: 6. ve 8. mertebe arasindaki fark 0.001; 4. ve 8. arasindaki fark 0.027 (sonlu mertebe kesme farki = sema kaymasi).

## 4.4 Sayisal kayitlar

| parametre | deger | birim | cozucu | tolerans | izgara | IC | kanit |
|---|---|---|---|---|---|---|---|
| rho_ren(8), Lambda=2048 | 0.43999958 | mu^4 | exact-adim+Yoshida4+Richardson | faz olutu 0.4 | dk=2, n=1025 | B0 (1. mertebe adiyabatik) | evidence/Q62_ENGINE_A_EXTENDED.json (sha256 b7775c415bbface2...) |
| <psi^2>_ren(8), Lambda=2048 | 2.77571121e-04 | mu^2 | ayni | ayni | ayni | ayni | ayni |
| rho_ren(8), Lambda=8192 | 0.44146729 | mu^4 | ayni | n=1400 (olcut 813) | dk=2, n=4097 | B0 | evidence/Q62_ENGINE_A_CAMPAIGN.json (sha256 0f5a3798a46b0c00...) |
| Ciplak rho ussu | 3.9971 | - | ayni | - | 512..8192 | B0 | evidence/Q62_ENGINE_A_CAMPAIGN.json (sha256 0f5a3798a46b0c00...) |
