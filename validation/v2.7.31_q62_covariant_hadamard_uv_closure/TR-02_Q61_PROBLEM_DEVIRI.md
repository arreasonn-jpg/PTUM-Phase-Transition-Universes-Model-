# TR-02 Q61'DEN DEVRALINAN PROBLEM VE Q62 SOZLESMESI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

Q61 kampanyasi (v2.7.30) su tabloyu birakti (KANONIK DEGIL; Q62'de bagimsiz sinandi):

- `mode_equation_conformal` = u'' + Omega^2 u = 0, Omega^2 = kappa^2 + a^2 m^2 - a''/a
- `background_in_cosmic_time` = True
- `bare_uv_behaviour` = approx Lambda^4
- `q61_bare_exponent` = 3.8554
- `q61_order4_exponent` = 1.7943
- `q61_order4_vs_order8_rel_diff` = 1e-05
- `q61_lambda_adiab_crossing_N` = 1.75
- `q61_rho_ren_over_rho_bg` = 1e-13
- `q61_psi2_exponent` = 2.1497

Q61'in biraktigi acik sorular ve Q62'nin bunlara verdigi cevap:

| Q61 sorusu | Q62 cevabi | kanit |
|---|---|---|
| 4. mertebe cikarma neden Lambda ile yakinsamiyor (us 1.79)? | Cikarma yakinsiyor; 1.79 bir REJIM/COZUNURLUK yanilsamasidir. Yeterli adim sayisi ve ~1e-19 hassasiyetle us -3.5400e-04. | evidence/Q62_ENGINE_A_EXTENDED.json (sha256 b7775c415bbface2...) |
| Lambda^2 artigi yapisal mi? | Hayir: 6./8. mertebede rho_ren kesme penceresinde sabit (yayilim 0.0073). | evidence/Q62_ENGINE_COMPARISON.json (sha256 6c0ed0cb0bed3811...) |
| B4 gercekten Hadamard degil mi? | Evet, ancak Q61'in sayisal gerekcesi yerine ANALITIK |beta|^2 = 1/4 kaniti verildi. | evidence/Q62_STATE_CLASSIFICATION.json (sha256 fedecc1e902acf73...) |
| <psi^2> ve <T_munu> ayni sekilde mi ele alinmali? | Hayir; ayri karsi-terim kumeleri ve ayri yakinsama davranisi (psi^2 icin 4. vs 8. mertebe 0.167, rho icin 0.027). | evidence/Q62_ENGINE_A_EXTENDED.json (sha256 b7775c415bbface2...) |
| rho_ren/rho_bg ~ 1e-13 geri tepmeyi ihmal ettirir mi? | HAYIR; bu oran tek basina gerekce olamaz (TR-10). | evidence/Q62_BACKREACTION_MATRIX.json (sha256 40426247bb04d3b2...) |

## Q62'nin kendi sabit noktalari (onceden ilan edilmis, degistirilmedi)

- Isaret (-,+,+,+), kuresel FRW; psi = u/a; konformal zaman eta; Hcal = aH; Omega^2 = kappa^2 + a^2 m_eff^2 - a''/a.
- Birimler: t [1/mu], kappa,Lambda [mu], rho,p [mu^4], psi^2 [mu^2].
- Egrilik konvansiyonu: R = 6(a''/a)/a^2 = 6(Hdot + 2H^2); R_00 = 3 a''/a^3.
- Yesil fonksiyon normalizasyonu: Wronskian u u'^* - u' u^* = i, yani |u|^2 = 1/(2W) (a^3 carpani YOK; psi = u/a oldugu icin a faktoru yogunluk onekindeki a^{-4} icinde durur).
- Arka plan: kanonik Phi alan denklemi kozmik zamanda integre edilir (DOP853, rtol 1e-12); eta ayri bir bilesen olarak tasinir. eta donum noktasindan (0.06278427) sonra azaldigi icin spline'lar monoton on-ek uzerinde kuruldu (TR-04).

Kanit: evidence/Q62_CONTRACT.json (sha256 c0ae3319022362d7...) ; evidence/Q62_BACKGROUND_AND_CONTROLS.json (sha256 31304370fd7d784c...)
