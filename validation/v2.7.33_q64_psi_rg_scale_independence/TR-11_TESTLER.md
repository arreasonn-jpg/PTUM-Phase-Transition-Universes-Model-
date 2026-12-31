# TR-11 Testler (Bolum XI)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Test dosyasi

`tests/test_ptum_q64_psi_rg_scale_independence.py` (depo kokunde). Yalnizca
standart kutuphane kullanir; motor CALISTIRILMAZ, kanit JSON'lari okunur.
Boylece CI'da numpy/scipy gerekmez.

## 2. Adlandirilmis testler (27 adet)

| # | Test |
|---|---|
| 1 | test_engine_and_report_generator_exist |
| 2 | test_evidence_files_present |
| 3 | test_reports_present |
| 4 | test_reports_are_ascii |
| 5 | test_sha256sums_verifies_own_package |
| 6 | test_manifest_excludes_itself_and_is_separate |
| 7 | test_provenance_main_tex_unchanged |
| 8 | test_engine_has_no_prior_engine_imports |
| 9 | test_checks_all_passed |
| 10 | test_verdict_allowed_and_conditional |
| 11 | test_decision_matrix_twelve_rows_and_labels |
| 12 | test_no_full_closure_claim_in_matrix |
| 13 | test_source_audit_ten_inputs_and_missing_scale |
| 14 | test_beta_naive_running_is_scale_dependent |
| 15 | test_beta_closed_form_verified |
| 16 | test_beta_external_inputs_flagged |
| 17 | test_leading_log_identity |
| 18 | test_dal_d_table_no_zero_fill |
| 19 | test_scale_independence_field_independent |
| 20 | test_vacuum_counterterm_value |
| 21 | test_mixed_sector_needs_more_than_one_parameter |
| 22 | test_scale_families_conditional_and_finite_parts_separate |
| 23 | test_point_splitting_window_absent |
| 24 | test_conservation_identity_and_residual |
| 25 | test_q63_reproduction_bit_identical_with_caveat |
| 26 | test_backreaction_chain_broken_and_disclaimer |
| 27 | test_final_report_has_all_xiv_fields |

## 3. Kapsam

- Grup A (12 test): dosya varligi, ASCII, SHA256SUMS dogrulamasi, manifest
  oz-referans kurali, main.tex degismezligi, motorun onceki motorlari import
  etmemesi, kontrol sayisi, karar kumesi, matrisin 12 satiri, "tam kapanis"
  iddiasinin kapali olmasi.
- Grup B (15 test): kaynak denetimi, naif calismanin mu_R bagimliligi, kapali
  form, dis girdi etiketi, leading-log ozdesligi (sayisal + sembolik), Dal D
  tablosu, alan-bagimsizlik, vakum karsi-terimi, karisik sektor parametre
  sayisi, olcek aileleri + sonlu terim ayrimi, nokta-ayirma penceresi,
  korunum kimligi + kalinti, Q63 yeniden uretimi, geri-tetikleme uyarisi,
  nihai raporun XIV alanlari.

## 4. Calistirma

    python3 -m pytest tests/test_ptum_q64_psi_rg_scale_independence.py -q
