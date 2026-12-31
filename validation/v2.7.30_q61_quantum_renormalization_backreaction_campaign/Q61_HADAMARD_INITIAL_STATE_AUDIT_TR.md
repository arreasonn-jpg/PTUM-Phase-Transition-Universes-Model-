# Q61 - HADAMARD / BASLANGIC DURUMU DENETIMI

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Cerceve
Mod denklemi `phiddotdot + 3H phidot + omega^2 phi = 0`, `omega^2 = kappa^2/a^2 + m_eff^2`. Adiyabatik cozum `phi = (2 W a^3)^{-1/2} exp(-i Int W dt)`, `Q = Wdot/(2W) + (3/2)H`, `W^2 = omega^2 - Qdot + Q^2 - 3 H Q`. Bu tanimlar `Q61_HADAMARD_FRAME.json` icinde.

## 2. Iki tuzak denetimi
- Surutunme terimleri (`Q`) dusurulurse W farki (H/W)^2 olceginde cikar; olculen oran 1'e yakin (C7). Yani adiyabatik genlik, sadece `1/sqrt(2 omega a^3)` degildir.
- `X = a^{3/2} psi` uzerinde surutunmesiz yazim (`X'' + Omega^2 X = 0`) dogru denklem degildir; `-3H X'` terimi zorunludur. Q61 bu yuzden surutunmeli (kozmik zaman) formulasyonu kullanir ve exact-step yayici ile cozer.

## 3. B0-B5 siniflari
* `B0_ADIABATIC_1`: 1. mertebe adiyabatik genlik+faz: |phi|^2=1/(2Wa^3), phidot=(-iW+Q)phi
* `B1_PHASE_INVERTED`: B0 ile ayni genlik, ters faz (+iW)
* `B2_ADIABATIC_2`: 2. mertebe W (Q dahil) genlik ve faz
* `B3_SQUEEZED_2`: 2. mertebe genlik, Q isareti ters (sikistirilmis)
* `B4_REAL_REST`: gercek durum: phidot=0, |phi|^2=1/(2Wa^3) (Hadamard adayi degil)
* `B5_ADIABATIC_4`: 4. mertebe adiyabatik durum (Hadamard uyumlu aday)

## 4. Hadamard testi
Hadamard uyumlu iki durumun stres-enerjisi FARKI UV'de sonlu olmalidir: |Delta rho|(Lambda) yakinsamali; yakinsamiyorsa durum Hadamard disidir.
B4 icin durum farki ussu = 3.86e+00 (iraksiyor => Hadamard disi). B0/B2/B3/B5 arasindaki en buyuk us = 1.80e+00.

## 5. Karar
`QUANTUM_INITIAL_STATE_NOT_FULLY_HADAMARD`
