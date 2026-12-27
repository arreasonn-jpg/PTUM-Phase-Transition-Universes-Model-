# O4.2 — Test ve Manifest Raporu

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 8 (test ve manifest raporu) ve madde 9 (değişmezlerin mühürlenmesi)
**Test dosyası:** `tests/test_ptum_o42_energy_transfer.py` — **40 test**
**Kaynak JSON:** `SHA256_MANIFEST_O42.json`, `O42_IMMUTABILITY.json`, `O42_INVARIANCE.json`, `O42_LABELS.json`

## 1. Bağımsızlık sınıfları

Testlerin başlıkları neyin gerçekten bağımsız olduğunu söyler:

- `IN` — bağımsız rota: cebir testin içinde yeniden türetilir ya da gerçek kaynak kod bir noktada çalıştırılır.
- `SAME_IMPL` — artefakt, onu yazan modülle karşılaştırılır (**doğrulama değil, tutarlılık**).
- `BOOKKEEPING` — dosya/hash muhasebesi; **asla olgunluk kredisi üretmez**.
- `END-TO-END` — modül bir kez baştan sona çalıştırılır, çıkış kodu 0 olmalıdır.

## 2. Test listesi

| # | test | sınıf / iddia |
|---|---|---|
| 1 | `test_grid_is_the_frozen_one` | IN — the ladder values are the ones the pre-registration text names, and nothing else. |
| 2 | `test_psi_row_is_rebuilt_from_the_action` | IN — the ψ row carries the right coefficients: m_eff² = m_ψ²(Φ²/Φ_c² − 1) and λ_ψψ³. |
| 3 | `test_jacobian_matches_the_source` | IN — J = [[0,1],[−m_eff²,−3H]] at ψ_b = 0, element by element, against the source's H. |
| 4 | `test_jacobian_is_exact_at_zero_seed` | IN — at ψ_b = 0 the linearised row is exact (ρ_ψ is quadratic, so ∂H/∂ψ = 0) and can be rebuilt. |
| 5 | `test_transfer_rate_reproduces_the_source` | IN — Q = (αm_ψ²/E_th²)ΦΦ̇ψ² equals T1.waterfall_transfer_rate at three independent points. |
| 6 | `test_shifted_transfer_subtracts_the_well_bottom` | IN — the shifted variant is exactly Q − dV_min/dΦ·Φ̇ with V_min = −|m_eff|⁴/(4λ_ψ). |
| 7 | `test_sector_continuity_closes` | IN — dρ_ψ/dt + 3H(ρ_ψ+p_ψ) = +Q and the Φ sector with −Q, from the source's own functions. |
| 8 | `test_exchange_is_quadratic_in_the_seed` | MATHEMATICALLY_PROVEN — Q ∝ ψ², so a zero seed cannot be moved by any exponent. |
| 9 | `test_decay_rate_limits` | IN — the three limits of the damped-oscillator root, including the ρ-sector behaviour. |
| 10 | `test_solution_classes_are_the_three_regimes` | SAME_IMPL — the four families of the time-dependent equation are classified, not asserted. |
| 11 | `test_growth_bracket_is_ordered` | ANALYTICALLY_DERIVED — G_lower ≤ G ≤ G_upper on every classically valid row. |
| 12 | `test_underdamped_closed_form` | IN — in the m_ψ ≫ H corner both bounds are pure numbers and the sufficiency test is closed. |
| 13 | `test_growth_verdict_counts` | SAME_IMPL — the 45-row trichotomy: 29 sufficient, 0 insufficient, 9 unresolved, 7 invalid. |
| 14 | `test_floquet_applicability_is_reported_not_assumed` | DERIVED_WITH_APPROXIMATIONS — 27 of 45 windows hold less than one modulation period. |
| 15 | `test_local_exponent_and_floquet_exponent_are_separate` | MATHEMATICALLY_PROVEN — the two exponents are defined as different objects, with different units. |
| 16 | `test_parametric_correction_is_negative_and_of_order_q_squared` | IN — μ = A − q²/(4A(1+A²)): the modulation always subtracts, and the size is q². |
| 17 | `test_parametric_table_is_inside_the_sturm_bracket` | ANALYTICALLY_DERIVED — √(|a|−2|q|) ≤ μ ≤ √(|a|+2|q|) wherever |a| > 2|q|. |
| 18 | `test_fundamental_part_is_the_q_zero_limit` | MATHEMATICALLY_PROVEN — with q = 0 the exponent is exactly √|a|: the whole growth is the tachyon. |
| 19 | `test_modulation_sign_theorem_is_stated_not_assumed` | ANALYTICALLY_DERIVED — the sign of the correction is a theorem inside the q/A ≪ 1 regime only. |
| 20 | `test_growth_is_not_energy` | MATHEMATICALLY_PROVEN — Δρ = ρ_δ(0)(e^{2G}−1): the exponent multiplies a seed, it does not create one. |
| 21 | `test_ceiling_is_the_well_depth` | MATHEMATICALLY_PROVEN — |V_min| = |m_eff|⁴/(4λ_ψ) ≤ m_ψ⁴/(4λ_ψ) bounds what the sector can hold. |
| 22 | `test_backreaction_thresholds` | ANALYTICALLY_DERIVED — the quantum-floor backreaction is negligible; the saturation one is not. |
| 23 | `test_w_identity_round_trip` | IN — w = (Qy−1)/(3Qy−4y+1), and its inversion returns the same w to machine precision. |
| 24 | `test_w_limits` | IN — y → 1 gives w = 1/3 for every Q (criterion degenerates); y → ∞ gives the O4 one-argument form. |
| 25 | `test_virial_ratio_is_y_free` | MATHEMATICALLY_PROVEN — R = 1 − 1/Q exactly, so T3 needs no second argument. |
| 26 | `test_threshold_nesting_and_independence` | IN — T3 ⇒ T2 because Q*(6.64) = 8.83 < 10; and the three criteria carry one statistic. |
| 27 | `test_published_rows_are_reproduced` | ANALYTICALLY_DERIVED — the second argument reproduces the published w from Q alone. |
| 28 | `test_thresholds_are_not_touched` | BOOKKEEPING — the threshold block in the frozen pre-registration hashes to the recorded value. |
| 29 | `test_wronskian_multiplier_product` | IN — damped Wronskian: the product of multipliers per period is e^{−3H·T}, no solve needed. |
| 30 | `test_hamiltonian_route_agrees_in_sign` | MATHEMATICALLY_PROVEN — dH_δ/dt = −3Hδψ̇² + ½(dm_eff²/dt)δψ²: expansion always removes energy. |
| 31 | `test_synthetic_checks_are_labelled_as_synthetic` | BOOKKEEPING — no synthetic integration is presented as physical validation. |
| 32 | `test_every_result_has_a_validity_entry` | DERIVED_WITH_APPROXIMATIONS — seven fields per result, no result left unqualified. |
| 33 | `test_seven_questions_are_answered_separately` | SAME_IMPL — Q1..Q7 each carry an answer and a label; Q5 stays UNRESOLVED and Q6 unverified. |
| 34 | `test_labels_do_not_hide_the_weak_spots` | BOOKKEEPING — the overall label may not be stronger than the weakest named sub-result. |
| 35 | `test_overdamped_corner_stays_open` | UNRESOLVED — the form closes, the value does not: the bracket spans orders of magnitude. |
| 36 | `test_invariants_hold` | BOOKKEEPING — no campaign, no gate movement, no preregistration write, no maturity change. |
| 37 | `test_frozen_packages_are_untouched` | BOOKKEEPING — O4, O4.1 and every earlier manifest still verify. |
| 38 | `test_manifest_lists_every_deliverable_and_verifies` | BOOKKEEPING — 24 files, no digest mismatch, and the manifest does not list itself. |
| 39 | `test_docs_exist_and_are_not_stubs` | BOOKKEEPING — the nine Turkish deliverables are present and substantive. |
| 40 | `test_module_runs_clean` | END-TO-END — one full run, exit 0, every artefact regenerated deterministically. |

## 3. Neyi kanıtlar, neyi kanıtlamaz

**Kanıtlar:** (a) ψ ve Φ satırlarının, Jacobian'ın ve `Q`'nun kaynak kodla birebir uyuştuğunu; (b) süreklilik
denklemlerinin kapandığını; (c) `w`'nun `y`'den 5.6e-17 hatayla geri üretildiğini; (d) Wronskian özdeşliğinin
1e-12'nin altında kaldığını; (e) 45 satırlık üçe bölünmenin (29/0/9/7) yeniden üretildiğini; (f) hiçbir
gate'in, eşiğin, ön-kaydın veya önceki paketin değişmediğini.

**Kanıtlamaz:** modelin evreni betimlediğini; herhangi bir enerji aktarımının fiziksel olduğunu; aşırı
sönümlü köşenin kapandığını; kuantum tohumlu büyümenin hesaplandığını. Bu dört başlık `UNRESOLVED` /
`NOT_INDEPENDENTLY_VERIFIED` olarak durur.

## 4. Manifest

`SHA256_MANIFEST_O42.json` **24 dosyayı** listeler: 1 kod modülü, 1 test dosyası, 9 Türkçe belge ve 13 JSON
artefaktı. Manifest kendisini listelemez (self-reference döngüsü olmazdı) ve **hiçbir digest uyuşmazlığı
yoktur**. Üretim sırası önemlidir: belgeler ve testler yazıldıktan **sonra** modül bir kez daha çalıştırılır,
aksi halde manifest eksik dosya listeler ve modül çıkış kodu 1 olur.

Yeniden üretmek için:

    /tmp/venv/bin/python validation/v2.7.4_energy_transfer_audit/code/ptum_o42_energy_transfer.py
    /tmp/venv/bin/python -m pytest tests/test_ptum_o42_energy_transfer.py -q

İlk komut 15 JSON + manifest yazar ve özet JSON'u basar; `prereg_unchanged`, `immutability_all_ok`,
`manifest_mismatches: []` alanları `true`/boş değilse çıkış kodu 1'dir.

## 5. Değişmezlerin mührü

`O42_INVARIANCE.json` şunları kaydeder:

| alan | değer |
|---|---|
| Gate 5 / Gate 6 / Gate 8 / Stage-5 | NOT MET / NOT MET / PARTIAL / CLOSED |
| PR #36 / PR #37 | OPEN, birleştirilmedi / DRAFT |
| kampanya başlatıldı mı | hayır |
| entegre edilen kampanya satırı | 0 |
| eşik değişti mi | hayır |
| ön-kayıt v1.0 SHA-256 (öncesi = sonrası) | değişmedi |
| ön-kayıt v1.1 açıldı mı | hayır |
| eşik bloğu SHA-256 kayıtla eşleşiyor mu | evet |
| yeni fiziksel sonuç | hayır |
| olgunluk | 87.5 % HOLD, delta 0.0 |

Ayrıca `synthetic_integrations_performed.count = 36`: 36 adet Mathieu monodromi çifti ve bir adet sönümlü
Wronskian çifti. Bunlar **kampanya değildir**: hiçbir PTUM parametre seti evrimleştirilmemiştir; entegre
edilen tek denklemler sabit/öngörülmüş katsayılı lineer osilatörlerdir.

## 6. Değişmezlik denetimi (önceki paketler)

`O42_IMMUTABILITY.json`, v2.1 → v2.7.1 manifestlerini, **O4** ve **O4.1** paketlerinin dosya listelerini
yeniden hash'ler. Sonuç: `all_ok = true`, `o4_mismatches = []`, `o41_mismatches = []`. O4 ve O4.1 bu
görevde **denetlenen nesnelerdir**: okunurlar, değiştirilmezler.

## 7. Bu belgenin kanıtlamadığı şeyler

- Yeşil test seti bir **iç tutarlılık** kanıtıdır; fiziksel doğrulama değildir.
- Testlerin bir kısmı (`SAME_IMPL`) modülün kendi çıktısını okur; modül yanlışsa o testler de yanlış olanı
  onaylar. Bu yüzden `IN` sınıfı testler ayrı tutulmuştur ve sayıları sınırlıdır.
- Manifest, dosyaların **değişmediğini** söyler, doğru olduklarını değil.
