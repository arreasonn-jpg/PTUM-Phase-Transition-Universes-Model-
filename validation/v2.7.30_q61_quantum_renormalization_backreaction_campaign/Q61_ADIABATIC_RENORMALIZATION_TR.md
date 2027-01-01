# Q61 - ADIYABATIK RENORMALIZASYON

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Seri
`W_n` 0/2/4. mertebe bagimsiz turetildi. Yuksek mertebe referansa (`_W_hi`, 8 yineleme) gore bagil hata:

| kappa | W(0) | W(2) | W(4) |
|---|---|---|---|
| 64 | 3.27e-02 | 2.36e-05 | 3.26e-06 |
| 128 | 1.33e-02 | 1.21e-04 | 4.71e-07 |
| 256 | 3.76e-03 | 1.79e-05 | 2.27e-07 |
| 512 | 9.63e-04 | 1.34e-06 | 5.93e-09 |
| 1024 | 2.42e-04 | 8.68e-08 | 1.03e-10 |
| 2048 | 6.06e-05 | 5.48e-09 | 1.65e-12 |
| 4096 | 1.51e-05 | 3.43e-10 | 2.58e-14 |

## 2. Analitik limitler
- Durgun arka plan (a=1, H=0): `W_n = omega` tam (C3), `rho(4) = rho(0)` (C4).
- Wronskian: adiyabatik moddan kurulan iki cozumun Wronskian'i 1 (C6).

## 3. Karsi-terim siniflandirmasi
| sinif | sembol | durum |
|---|---|---|
| kozmolojik sabit | `Lambda^4 g_{mu nu}` | katsayi hesaplanamaz (olcum) |
| Einstein-Hilbert | `Lambda^2 R` | katsayi hesaplanamaz |
| egrilik karesi | `R^2`, `R_{mu nu}R^{mu nu}` | katsayi hesaplanamaz |
| psi kutlesi | `m^2 Lambda^2 psi^2` | tadpole katsayisi olculdu |
| Phi kutlesi (karisik) | `delta m_Phi^2 Phi^2/2 = c Lambda^2/(4 pi^2 a^3) Phi^2` | olculen/prediksiyon orani = 2.713e+00 |
| alan guclendirme | `(xi - 1/6) R psi^2` | xi kanonik metinde yok |
| etkilesim | `delta c Phi^2 psi^2` | iraksak kisim hesaplandi |

## 4. Gecerlilik sinirlari
Seri `epsilon = |Qdot|/W^2 + H/W << 1` iken gecerli. `omega^2 <= 0` (tachyonic) bolgede seri anlamsizdir; adiyabatik pencere `Lambda_adiab(t) = 10 a |m_eff|` ile tarif edilir ve N~1.75 civarinda 4096 izgarasini asar (S4).

## 5. Karar
`ADIABATIC_SERIES_VALID_BUT_FINITE_ORDER_SUBTRACTION_NOT_CONVERGENT`
