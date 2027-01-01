# TR-09 - Hata ve eksiklik defteri (S8)

| id | bulgu | onem | kanit |
|---|---|---|---|
| ERR-01 | tab:units: z=a*Phi_dot/H boyutu [GeV]^{-1/2} yazilmis; dogru [GeV] | minor | Q67_M13 |
| ERR-02 | eq:tbl_dNfluid katsayisi: metin ~0.33 Delta N, dogru ~0.188 Delta N (faktor 1.75) | moderate | Q67_M09 |
| ERR-03 | f_NL bandi ust ucu (n_s=0.961 -> 0.0163), metin 0.017-0.018 diyor | minor | Q67_M14 |
| ERR-04 | n_s bandi 0.957-0.961; hesaplanan SR alt kenari 0.9559 (5.6e-4 kayik) | minor | Q67_S3p |
| ERR-05 | H_* bandi 1e12-1e13 GeV; A_s normalizasyonu lambda=0.02 icin 3.7e13 verir | minor | Q67_S4b |
| ERR-06 | CW duzeltmesinin esigi degistirdigi ifadesi bir-halka duzeyinde desteklenmiyor | minor | Q67_S4h |
| ERR-07 | Mukhanov-Sasaki ns_fit'i pencere merkezine karsilik gelir; pivot degeri ~1e-3 farkli | moderate | Q67_S5g |
| ERR-08 | MS baslangic kosulu 1. mertebe (BD); tilt 1.6e-3 kayar, Q0 testi yakinsama testi degil | minor | Q67_S5h |
| ERR-09 | 3H_c/(2mu)=4.29 satirinin fazladan faktoru (rho_psi ~ 0.5 V(Phi_c)) metinde acik degil | minor | Q67_S3g |
| ERR-10 | Sicaklik/entropi ve H_* araliklari 3 hane yuvarlanmis (H_BBN 1.115e-23 vs 1.11e-23) | minor | Q67_S3a |
| REP-01 | PR #37 basligi Q47-Q55 doneminden kalmis (govde Q66/Q67 ile uyumsuz) | repo | S0 |
| REP-02 | main.pdf tazeligi dogrulanmadi (main.tex sha sabit, PDF yeniden uretilmedi) | repo | S0 |
| REP-03 | Stage-5 KAPALI, G5/G6/G9 NOT MET, G8 PARTIAL: kapanis iddiasi bu kapilara bagli | gate | S0 |

Onem dagilimi: {'gate': 1, 'minor': 8, 'moderate': 2, 'repo': 2}

Major sinifta bulgu yoktur; iki moderate kalem (ERR-02 katsayi, ERR-07 pivot konvansiyonu) sayisal sonuclari degistirir.
