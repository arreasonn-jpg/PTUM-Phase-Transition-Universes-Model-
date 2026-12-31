# Q61 - ENTEGRE KABUL MATRISI (13 SATIR)

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

| # | kalem | durum | kanit |
|---|---|---|---|
| A1 | Kanonik kaynak ve bagimsizlik denetimi | `CLOSED` | Q47-Q60 motorlari import edilmedi; arka plan hedefleri bagimsiz uretildi (C8) |
| A2 | Hadamard / baslangic durumu sinflandirmasi (B0-B5) | `CONDITIONALLY_CLOSED` | 6 dal tanimlandi; B4'un Hadamard disi oldugu durum-farki ussu ile gosterildi (C14) |
| A3 | 4. mertebe adiyabatik renormalizasyon (bagimsiz turetim) | `CLOSED` | W-serisi bagimsiz turetildi; durgun limitte tam (C3), seri yakinsamasi C2 |
| A4 | Karsi-terim sinflandirmasi (CC, EH, R^2, kutle/alan, karisik) | `CONDITIONALLY_CLOSED` | analitik formlar + Lambda^2 tadpole katsayisi olculdu (C24); sonlu kisimlar hesaplanamaz |
| A5 | Sabit-kappa izgarasinda UV yakinsamasi (rho) | `NOT_ESTABLISHED` | 4. mertebe cikarma sonrasi residual Lambda^2 ile buyuyor (C11 tani; us ~1.9) |
| A6 | Ayni kampanya p ve <psi^2> icin | `NOT_ESTABLISHED` | p ve <psi^2> icin usler rho ile ayni yonde (S4) |
| A7 | Sema bagimliligi / sonlu kisim (2. ve 4. mertebe farki) | `PARTIAL` | Delta = rho_ren(2) - rho_ren(4) olculdu; sonlu kisim semaya bagli |
| A8 | Negatif rho_ren / pozitiflik zorlanmadi | `CLOSED` | isaret kaydedildi, zorlanmadi (S5 positivity) |
| A9 | Kovaryant korunum (Q_Phi, Q_psi) | `CONDITIONALLY_CLOSED` | ozdeslik integrand duzeyinde tam (C21); renormalize resid-el sema terimi iceriyor (C22) |
| A10 | Karisik Phi-psi karsi-terimi ve alisveris iraksamasinin yutulmasi | `CONDITIONALLY_CLOSED` | delta m_Phi^2 = c Lambda^2/(4 pi^2) ile tam yutuluyor (C24) |
| A11 | Kuantum geri tepme denklem sistemi | `PARTIAL` | denklemler yazildi; kaynak buyuklukleri hesaplandi; sonlu kisi eksik |
| A12 | Geri tepme buyuklugu ve duyarliligi | `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` | Lambda ve renormalizasyon kosullari kanonik metinde yok (S7 missing_inputs) |
| A13 | Gec donem / reheating entegrasyonu (Gate 5/6/9) | `NOT_STARTED` | kapsam disi; Q61 hicbir Gate'i kapatmaz |

Dagilim: `CLOSED`: 3, `CONDITIONALLY_CLOSED`: 4, `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`: 1, `NOT_ESTABLISHED`: 2, `NOT_STARTED`: 1, `PARTIAL`: 2

## Kararlar
* `adiabatic_renormalization` = `ADIABATIC_SERIES_VALID_BUT_FINITE_ORDER_SUBTRACTION_NOT_CONVERGENT`
* `backreaction` = `BACKREACTION_STRUCTURALLY_WRITTEN_BUT_NOT_NUMERICALLY_CLOSED`
* `conservation` = `CONSERVATION_EXACT_AT_INTEGRAND_LEVEL_CONDITIONAL_AFTER_RENORMALIZATION`
* `hadamard_initial_state` = `QUANTUM_INITIAL_STATE_NOT_FULLY_HADAMARD`
* `research_question` = `CONDITIONAL_NO: mevcut adiyabatik yontemle sonlu, renormalize ve korunan <T_mu nu> elde edilemiyor; engel izgara/kesme degil, sonlu mertebe cikarmanin yapisal artigi (Lambda^2 * O(epsilon^2))`
* `stress_energy` = `STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED`
* `uv_convergence` = `UV_CONVERGENCE_NOT_ESTABLISHED_LAMBDA2_RESIDUAL`

## Degismezler
* main.tex degismedi
* Q47-Q60 + QFA paket dosyalari degismedi
* Q61 onceki kanit dosyalarinin uzerine yazmaz
* fiziksel parametre uydurulmadi
* null / NOT_COMPUTABLE / gercek sifir ayri tutuldu
