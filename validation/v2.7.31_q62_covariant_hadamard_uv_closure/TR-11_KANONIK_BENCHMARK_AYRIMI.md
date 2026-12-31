# TR-11 KANONIK ILISKI: KANONIK vs BENCHMARK vs EKSIK
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 11.1 Kanonik girdiler (main.tex)

| parametre | deger |
|---|---|
| M_Pl | 2.4350000000e+18 |
| E_th | 1.0000000000e+16 |
| m_psi | 1.0000000000e+13 |
| lambda_phi | 0.0200000000 |
| V_0 | 1.0000000000e+64 |
| mu | 1.4106735980e+12 |
| K_phi | 847.5181205201 |
| m_phi_over_mu | 5.8224328953 |
| c_coupling | 8.6699664397e-12 |
| alpha | 1.7339932879e-05 |
| Phi_c_GeV | 2.4014651800e+18 |

## 11.2 Kanonik OLMAYAN / eksik girdiler

| girdi | durum | neden |
|---|---|---|
| ilk kuantum durumu (B0-B5 secimi) | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS | kanonik kaynak baslangic durumunu belirlemiyor |
| renormalizasyon olcegi mu_R ve sonlu sabitler | REQUIRES_RENORMALIZATION_CONDITION | sema secimi |
| kozmoloji-sabiti tipi karsi-terim degeri | REQUIRES_RENORMALIZATION_CONDITION | gozlem/kosul gerekir |
| graviton sektoru karsi-terimleri (sicrama aninda) | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS | PTUM arka plani klasik |
| ikinci mertebe egrilik baglanma sabitleri | SCHEME_DEPENDENT | PTUM'da yok |

## 11.3 Sonuc

CANONICAL_INPUT_COMPLETENESS = `INCOMPLETE`.

Bu nedenle hicbir sonlu deger kanonik olarak sunulmadi; tum benchmark'lar CONDITIONAL_BENCHMARK etiketlidir. Kanonik girdi eksikligi, Q62'nin 'kosullu kapali' sonucunun ana nedenidir.

Kanit: evidence/Q62_CONTRACT.json (sha256 c0ae3319022362d7...)
