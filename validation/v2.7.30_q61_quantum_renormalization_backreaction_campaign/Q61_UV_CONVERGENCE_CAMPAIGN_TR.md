# Q61 - UV YAKINSAMA KAMPANYASI

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Kurulum (sabit izgara)
`kappa_j = 4 j`, `kappa in [4, 4096]` (1024 nokta); her kesme ayni izgaranin alt kumesidir, izgara kesmeler arasinda degismez. `t_i = 0`, `t_f` = N=1 zamaninda (`N_f = 1.000`). Yayici: exact-step damped cozucu + 4. mertebe Yoshida + Richardson (~1e-11).

## 2. rho (B0) - ciplak ve cikarilmis
| Lambda | rho_bare | rho_ren(0) | rho_ren(2) | rho_ren(4) |
|---|---|---|---|---|
| 256 | 7.699e+05 | 1.455e+04 | 1.405e+04 | 1.406e+04 |
| 512 | 9.239e+06 | 4.366e+04 | 4.293e+04 | 4.294e+04 |
| 1024 | 1.329e+08 | 1.350e+05 | 1.342e+05 | 1.342e+05 |
| 2048 | 2.063e+09 | 5.200e+05 | 5.192e+05 | 5.192e+05 |
| 4096 | 3.274e+10 | 2.030e+06 | 2.030e+06 | 2.030e+06 |

## 3. Usler (log-log egim)
- ciplak: 3.86e+00 (Lambda^4 beklenir)
- ren(0): 1.78e+00 ; ren(2): 1.79e+00 ; ren(4): 1.79e+00
- 4. mertebe cikarma sonrasi da us > 1.5 => **kesme yakinsamasi yok** (C11 tani).

## 4. Kaynak ayrimi
- **izgara**: dk = 4/8/16 icin bagil fark en kotu 2.14e-03 (C16) - kucuk.
- **kuadratur**: trapz vs simpson bagil fark 1.44e-04 (C17) - kucuk.
- **IR kesme**: kappa in [4,8) parcasi 6.480e+00 (sabit offset, kesme etkisi degil).
- **durum**: B4 farki us = 3.86e+00 (iraksiyor), B0-B5 farki ~ 7.27e+01.
- **sema**: rho_ren(2) - rho_ren(4) us = 1.90e-01.

## 5. Adiyabatik pencere
`Lambda_adiab(t) = 10 a |m_eff|`; izgarayi astigi N = 1.75. Yani fiziksel (amplifiye) bolge ile adiyabatik (renormalize edilebilir) bolge eksponansiyel olarak ayrilir.

## 6. Karar
`UV_CONVERGENCE_NOT_ESTABLISHED_LAMBDA2_RESIDUAL`
