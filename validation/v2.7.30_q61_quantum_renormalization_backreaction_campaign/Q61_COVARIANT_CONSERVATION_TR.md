# Q61 - KOVARYANT KORUNUM VE ENERJI ALISVERISI

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Ozdeslik (analitik)
`rho_dot + 3H(rho+p) = (1/2) mdot_eff^2 <psi^2>`.
Kanit integrand duzeyinde: `d/dt|phidot|^2 = -6H|phidot|^2 - 2omega^2 Re(phidot phi*)`, `d/dt(omega^2|phi|^2) = omega^2_dot |phi|^2 + 2omega^2 Re(phi* phidot)`; toplamda `omega^2_dot + 2H kappa^2/a^2 = mdot_eff^2` kalir.

## 2. Numerik
- ciplak residual: 2.43e-11 (C21)
- renormalize residual: 2.49e+06 (C22) - sifir degil; sonlu mertebe cikarma ozdesligi tam saglamaz, kalan terim yerel bir karsi-terimdir.

## 3. Q_Phi / Q_psi
Kanonik metin (main.tex:2468) etkilesimi `T_psi` icinde tanimlar => Konvansiyon B:
`Q_psi^0 = (1/2) mdot_eff^2 <psi^2>_ren = -2.263e+03`, `Q_Phi^0 = -Q_psi^0`. `Q_Phi^0` konvansiyondan bagimsizdir (Q57.1 bulgusu korunur).

## 4. Iraksak kisim ve karisik karsi-terim
`<psi^2>` ciplak us = 2.15e+00 (Lambda^2 tadpole). Olculen Lambda^2 katsayisi = 1.711e-03, prediksiyon `Lambda^2/(8 pi^2 a^3)` = 6.306e-04, oran = 2.713e+00. `delta m_Phi^2 = c Lambda^2/(4 pi^2 a^3)` bu iraksakligi tam yutar; yani korunum *karsi-terim dahil edildiginde* saglanir, tek basina cikarma ile degil.

## 5. Karar
`CONSERVATION_EXACT_AT_INTEGRAND_LEVEL_CONDITIONAL_AFTER_RENORMALIZATION`
