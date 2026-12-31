# TR-03 Beta-Fonksiyonlari (Bolum IV)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Plan ve ilk sonuc

psi^4 + m^2 psi^2 sektoru icin 1-loop Coleman-Weinberg potansiyelinin RG
degismezligi kuruldu:

    V(phi) = m^2/2 phi^2 + lam/24 phi^4 + M^4/(64 pi^2) [ln(M^2/mu^2) - 3/2],
    M^2 = m^2 + lam phi^2/2.

Bilinmeyenler (b_lam, b_m2, gamma) olarak alti phi degerinde dogrusal sistem
cozuldu. Sistem TAM cozulebilir (artik ~1e-14) ANCAK cozum mu_R'ye bagimlidir:

| mu_R | b_lam | b_m2 | gamma | artik |
|---|---|---|---|---|
| 10.00 | 0.024333 | 1.21798e+05 | 0.060918 | 1.1e-14 |
| 100.00 | 0.055415 | 2.77379e+05 | 0.138733 | 2.3e-14 |
| 1000.00 | -0.199778 | -1.00000e+06 | -0.500159 | 8.5e-14 |
| 10000.00 | -0.035642 | -1.78407e+05 | -0.089232 | 1.5e-14 |
| 1.0e+06 | -0.013484 | -67496.830169 | -0.033760 | 6.2e-15 |

Bu, bir beta-fonksiyonunun tanimiyla CELISIR: beta mu_R'den bagimsiz olmak
zorundadir. Kapali form (sympy ile dogrulandi):

    b_m2^app = m^2 / (ln(m^2/mu_R^2) - 1)

Kapali form sapmasi: 3.67484e-14 (sayisal-sembolik tutarlilik).

## 2. Neden naif yol yanlis

Beta terimleri 1-loop potansiyeline de uygulanirsa (b_lam dV_1/dlam gibi)
O(hbar^2) terimler CIFT SAYILIR. Dogru kuantum sayimi: acik mu_R terimi
1-loop'tan, beta terimleri TREE potansiyeline uygulanir. Bu duzeltme
Bolum V'de (TR-05) tam iptali verir.

## 3. Dis girdi (kanonik metinden TURETILMEDI)

| Nicelik | Deger | Etiket |
|---|---|---|
| b_lam | 1.89977e-04 | EXTERNAL_INPUT (MS-bar, lam/4!) |
| b_m2 | 633.257398 | EXTERNAL_INPUT (MS-bar) |
| gamma (1-loop) | 0 | O(lam^2) oldugu icin 1-loop'da sifir (gerekceli) |

Kanonik normalizasyon (lam_psi/4) psi^4 icin: b_lampsi = 18 lam_psi^2/(16 pi^2).
Perturbatif gecerlilik kenari: lam <= 16 pi^2/15 = 10.527578 ; benchmark lam = 0.10 iceride.

## 4. Kesin turetilen yapisal kimlik

    d/dm^2 [cL(V)] = -M^2/(16 pi^2)

Sonlu fark: -6332.605640 ; sembolik (sympy): TAMAM. Bu kimlik, Q63'un olctugu cL(<psi^2>)
ile ayni yapidadir; Q63'un cL_psi2_an = -g/(8 pi^2 a^2) formu psi^2
normalizasyonunda 2 faktoru tasir. Fark KONVANSIYON olarak raporlandi; sayisal
uyusma zorlanmadi.

## 5. Dal karari

Dal C (turet) BASARISIZ sayildi cunku uretilen "gorunur calisma" ne mu_R'den
bagimsiz ne de literatur isaretleriyle tutarlidir. Dal D'ye gecildi
(TR-04). Beta'lar SIFIR ile doldurulmadi; DIS_INPUT olarak isaretlendi.
