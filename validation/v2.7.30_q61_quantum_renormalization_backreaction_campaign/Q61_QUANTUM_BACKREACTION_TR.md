# Q61 - KUANTUM GERI TEPME

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Denklemler
* `conservation`: nabla_mu T_psi^{mu nu} = -(1/2) d^nu(m_eff^2) <psi^2>_ren
* `friedmann`: 3 M_Pl^2 H^2 = rho_Phi + rho_psi^ren
* `phi`: Phi''ddot + 3 H Phidot + V'(Phi) = 2 c Phi <psi^2>_ren + delta m_Phi^2 Phi
* `trace`: rho_psi^ren - 3 p_psi^ren = -<psidot^2>_ren + <(grad psi)^2>_ren/a^2 + 2 m^2 <psi^2>_ren

## 2. Kaynak buyuklukleri (Lambda = 4096)
- `rho_ren/rho_bg` = 2.67e+03 ; `delta H/H` = 4.44e+02
- alan denklemi: kaynak `3.304e+04`, surutunme `-3.497e+01`, oran `9.446e+02`

## 3. Duyarlilik (asil etki)
| Lambda | delta m_Phi^2 [GeV^2] | delta m_Phi^2/m_Phi^2 |
|---|---|---|
| 1e19_GeV | 2.196e+25 | 3.2553e-01 |
| 4.5_M_Pl | 2.637e+25 | 3.9086e-01 |
| M_Pl | 1.302e+24 | 1.9302e-02 |
| mu | 4.370e+11 | 6.4781e-15 |

`delta m_Phi^2 = c Lambda^2/(4 pi^2)`: Lambda = M_Pl'de 1.9302e-02. Bu, geri tepmenin buyukluk olarak degil **kutle karsi-terimi** uzerinden onemli oldugu anlamina gelir.

## 4. Eksik girdiler
* renormalize <psi^2>_ren'in sonlu kismi (olcum/renormalizasyon kosulu)
* delta m_Phi^2 sonlu kismi (Phi kutlesi icin renormalizasyon kosulu)
* Lambda (UV tamamlanma olcegi) ve R^2, R_{mu nu}R^{mu nu} katsayilari
* Hadamard uyumlu baslangic durumunun tam tanimi (sinirsiz mertebe)
* reheating sonrasi Phi-psi ortak evrimi (Q61 kapsami disi)

## 5. Karar
`BACKREACTION_STRUCTURALLY_WRITTEN_BUT_NOT_NUMERICALLY_CLOSED`
