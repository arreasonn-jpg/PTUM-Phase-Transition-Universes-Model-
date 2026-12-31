# TR-12 SINIRLAR, ACIK PROBLEMLER VE KONTROL TABLOSU
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 12.1 Kontroller (44/44 gecti)

| # | kontrol | durum | ayrinti |
|---|---|---|---|
| 1 | C0a_prior_manifests_verified | GECTI | files=111 mismatch=0 missing=0 |
| 2 | C0b_main_tex_immutable | GECTI | 0d326d5ed388a3bd |
| 3 | C1_hubble_initial | GECTI | rel=0.000e+00 |
| 4 | C2_eta_monotone | GECTI | eta_c=0.0627843 N_c=60.32734 |
| 5 | C3_jet_recursion | GECTI | worst_rel=1.711e-10 |
| 6 | C4_propagator_symplectic | GECTI | max|det-1|=6.661e-16 |
| 7 | C5_minkowski_trace_identity | GECTI | rho=4.58e-16 p=1.48e-15 trace=9.48e-13 |
| 8 | C6_w_series_fixed_point | GECTI | max_rel=3.994e-07 (asimptotik seri) |
| 9 | C7_w_residual_scaling | GECTI | slope_top=-7.393 (tum aralik -3.869) |
| 10 | C32_dimensional_scale_covariance | GECTI | lam=2 rho=4.4e-16; lam=10 rho=4.5e-16 |
| 11 | C8_bare_uv_exponent | GECTI | slope=3.9971 |
| 12 | C9a_leading_hadamard_coefficient | GECTI | ratio=1.000671 |
| 13 | C10_psi2_leading_coefficient | GECTI | ratio=0.997709 |
| 14 | C11_uv_convergence_exponent | GECTI | ust4=0.0048 ust8=0.0046 (Q61: 1.7943) |
| 15 | C12_order4_vs_order8 | GECTI | rel=2.737e-02 |
| 16 | C13_timestep_resolution_is_the_artifact | GECTI | kayma(n1=700 vs 1400)=52.2%, 16384 vs 8192 (n1=1400)=1.19% |
| 17 | C14_artifact_mimics_power_law | GECTI | sahte us=0.623 |
| 18 | C15_lambda2_residual_absent_extended | GECTI | ust6=-0.0003 ust8=-0.0004 |
| 19 | C16_high_order_convergence_ext | GECTI | rel=1.227e-03 |
| 20 | C17_psi2_order_convergence | GECTI | rel=1.671e-01 |
| 21 | C_Q1_kappa_grid_convergence | GECTI | rel=1.051e-06 |
| 22 | C_Q2_quadrature_rule | GECTI | rel=1.389e-06 |
| 23 | C_Q3_time_window | GECTI | rel=3.748e-03 |
| 24 | C18_local_c4_matches_analytic | GECTI | c4/analitik=1.0000251 |
| 25 | C18b_local_c2_matches_analytic | GECTI | c2/(c4*pred)=0.996049 |
| 26 | C18c_psi2_c2_matches_analytic | GECTI | c2/analitik=0.996819 |
| 27 | C19_hadamard_form_consistency | GECTI | artik/en buyuk terim=2.140e-06 |
| 28 | C20_c0_underdetermination_quantified | GECTI | c0(log)=3.233e+05 c0(log'suz)=-7.945e+04 fark=124.6% ; lnL belirsizligi=63.6% |
| 29 | C21_state_difference_cutoff_independent | GECTI | yayilim=7.513e-03, ortalama drho=4.501989e-01 |
| 30 | C22_cross_engine_state_difference | GECTI | dA(order8)=4.496067e-01 dB(fit)=1.842421e-01 oran=0.410 |
| 31 | C23_state_difference_scheme_independent | GECTI | rel=0.000e+00 |
| 32 | C23b_absolute_c0_is_scheme_term | GECTI | A8=0.440000 B_c0=323254 (fark sema terimi) |
| 33 | C24_state_classification_valid | GECTI | B0=ADIABATIC_ORDER_FINITE, B1=NON_HADAMARD_ESTABLISHED, B2=ADIABATIC_ORDER_FINITE, B3=NON_HADAMARD_ESTABLISHED, B4=NON_HADAMARD_ESTABLISHED, B5=ADIABA |
| 34 | C25_B4_nonhadamard_proven | GECTI | |beta|^2_ic=0.2500 |
| 35 | C26_numeric_channel_discriminates | GECTI | O(1): B1,B3,B4 ; <1e-8: B0,B2,B5 |
| 36 | C27_counterterm_inventory_statuses | GECTI | 10 kalem, 2 eksik girdi |
| 37 | C28_no_benchmark_as_canonical | GECTI |  |
| 38 | C29_conservation_integrand_level | GECTI | rel=3.237e-04 (FD O(dt^4) taban) |
| 39 | C30_conservation_after_renormalization | GECTI | o8: rel_raw=5.31e-03 rel_with_source=2.44e-03 (azalma x2.18); o4: rel=5.44e+00 |
| 40 | C30b_mass_source_accounts_for_residual | GECTI | kaynak=-1.1181e-01 artigin=-2.0690e-01 oran=0.54 |
| 41 | C33_scheme_shift_quantified | GECTI | |rho4-rho8|/|rho8| = 2.743e-02 |
| 42 | C31_backreaction_matrix_complete | GECTI | 7 halka |
| 43 | C34_null_vs_zero | GECTI | 7 halka null |
| 44 | C35_manifest_last | GECTI | count=32 |

## 12.2 Sinirlar

1. Sayisal mod fonksiyonlari 'exact mode function' referansidir; tum mertebeler icin kanit DEGILDIR.
2. Adaptif/artirilmis izgaralar UV yakinsama kaniti olarak KULLANILMADI; kesme buyutmek de kanit degildir.
3. Noktasal ayirma limiti sayisal olarak kurulmadi (yalnizca yerel yapi dogrulandi).
4. Durum siniflandirmasinda B0/B2/B5 icin sayisal kanal 1e-10 tabaninin altinda kaldi; sinif analitik yapiya dayandirildi.
5. Gecerlilik bolgesi Lambda >= 10 m_eff = 764.53; daha dusuk kesmelerde adiyabatik seri gecersiz.
6. Motor B'nin c0'i dejeneredir; mutlak deger uzerinden anlasma iddia edilmedi.
7. Sonlu kisim semaya baglidir; 'fiziksel' bir sonlu rho degeri icin kanonik renormalizasyon kosulu yoktur.

## 12.3 Acik problemler

- Noktasal ayirma limitinin bagimsiz sayisal modulu (iki-nokta korelasyonu).
- ln Lambda katsayisinin tam analitik turetimi (ikinci mertebe turev terimleri dahil).
- Sonsuz mertebe adiyabatik vakumun sinir olarak kurulmasi (Hadamard durumunun tam kaniti).
- Yerel karsi-terimlerin korunum yasasina katkisinin analitik ifadesi (8. mertebe artik 2.4e-3'in kaynagi).
- Yuksek N'de (adiyabatik pencere kesmeyi astiginda) renormalize buyukluklerin tanimi.

Kanit: evidence/Q62_CHECKS.json (sha256 d9632fe9d8a8f820...)
