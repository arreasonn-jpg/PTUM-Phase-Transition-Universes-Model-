# Q61 - RENORMALIZE STRES-ENERJI TENSORU

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Tanimlar (birim: mu^4)
`rho = (1/4pi^2) Int kappa^2 [|phidot|^2 + (kappa^2/a^2 + m^2)|phi|^2]`, `p = (1/4pi^2) Int kappa^2 [|phidot|^2 - (kappa^2/3a^2 + m^2)|phi|^2]`, `<psi^2> = (1/2pi^2) Int kappa^2 |phi|^2`.

## 2. Deger (Lambda = 4096, 4. mertebe, N_f = 1.000)
| buyukluk | B0 | B4 | B5 |
|---|---|---|---|
| rho_ren | 2.030e+06 | -1.637e+10 | 2.030e+06 |
| p_ren | 4.990e+05 | -5.294e+09 | 5.030e+05 |
| <psi^2>_ren | 5.604e+00 | -1.436e+04 | 5.593e+00 |
| w = p/rho | 2.459e-01 | 3.234e-01 | 2.478e-01 |
| rho_ren/rho_bg | 2.67e+03 | -2.15e+07 | 2.67e+03 |

## 3. Isaret ve pozitiflik
B0 icin `rho_ren < 0` mu? **False**. Pozitiflik zorlanmadi; negatif deger kaydedilir.

## 4. Iz kimligi
`rho - 3p = -<psidot^2> + <(grad psi)^2>/a^2 + 2 m^2 <psi^2>` renormalize buyukluklerde bagil 1.12e-05 hassasiyetle saglanir (C20). Bu, cikarmanin dogrusal oldugunun ve formul tutarliliginin kanitidir.

## 5. Sema bagimliligi
`Delta = rho_ren(2) - rho_ren(4)`: Lambda = 4096'da -8.361e+00; us = 1.90e-01. Sonlu kisim sema bagimlidir ve kanonik metin bu semayi secmez.

## 6. Karar
`STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED`
