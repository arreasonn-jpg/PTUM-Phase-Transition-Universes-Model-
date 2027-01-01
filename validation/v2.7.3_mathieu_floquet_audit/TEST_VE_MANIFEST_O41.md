# O4.1 — Test ve Manifest Raporu

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**Kod:** `code/ptum_o41_floquet.py`
**Testler:** `tests/test_ptum_o41_floquet.py`
**Manifest:** `SHA256_MANIFEST_O41.json`

---

## 1. Modülün sözleşmesi

```
python validation/v2.7.3_mathieu_floquet_audit/code/ptum_o41_floquet.py
```

- **Çıkış kodu 0:** tüm üretimler yazıldı, ön-kayıt hash'i değişmedi, v2.x manifestoları doğrulandı, O4 paketi değişmedi.
- **Çıkış kodu 1:** bu koşullardan biri bozuldu.
- Modül **idempotenttir**: 12 JSON'u her çalıştırmada yeniden yazar; farklı bir git başlığında `git_head_at_generation` alanı değişir.
- Modül **hiçbir fizik kampanyası çalıştırmaz**: 0 P01 satırı evrimleştirilir. 104 sentetik integrasyon yapılır (Mathieu monodromisi, `(a,q)` haritası, dört sentetik kuartik yörünge).

### 1.1 Üretilen dosyalar (12)

| Dosya | İçerik |
|---|---|
| `O41_PSI_EQUATION_SCOPE.json` | ψ-denkleminin yeniden inşası (rota A + B), Jacobian, FD-tanısı, ψ=0 değişmezliği, model sınırı |
| `O41_LINEAR_STABILITY.json` | lineer operatör, özdeğerler + rejimler, büyüme/çürüme koşulları, üç kavram |
| `O41_MATHIEU_FLOQUET.json` | indirgeme, 45 ızgara satırı, 55 noktalı harita, rezonans sınırı, geçerlilik |
| `O41_G_AUDIT.json` | 45 satırlık `G` tablosu, marj, C1–C3 düzeltmeleri |
| `O41_CRITERIA_ALGEBRA.json` | `Q`/`q`, `R`/`w` özdeşlikleri, `y` argümanı, eşik tablosu, iç içelik |
| `O41_INDEPENDENT_VERIFICATION.json` | rotalar B–F, eliptik çözüm, sentetik yörünge, yayımlanmış satırlar |
| `O41_LABELS.json` | 6-kelimelik etiket tablosu + O4 eşlemesi |
| `O41_FINAL_ANSWERS.json` | §10'un altı sorusu ve altı yanıtı |
| `O41_IMMUTABILITY.json` | v2.1–v2.7.1 manifestoları + O4 paketi (24 dosya) doğrulaması |
| `O41_INVARIANCE.json` | kapılar, PR durumları, eşik hash'leri, olgunluk, sentetik sayım |
| `O41_EVIDENCE_LEDGER.json` | kanıt defteri ve dürüstlük kaydı |
| `SHA256_MANIFEST_O41.json` | bu paketteki her dosyanın SHA256'sı (kod + 7 belge + 12 JSON + test dosyası) |

---

## 2. Testler

**Dosya:** `tests/test_ptum_o41_floquet.py` — **33 test**.

Bağımsızlık sınıflandırması (O4'ün sözleşmesiyle aynı):

- **IN** — bağımsız rota: cebir burada yeniden türetilir veya gerçek kod bir noktada çalıştırılır;
- **SAME_IMPL** — yapıtı üreten modülle karşılaştırma;
- **BOOKKEEPING** — dosya/hash defteri; asla olgunluk kredisi değildir.

### 2.1 Test listesi ve her birinin neyi kanıtladığı

| # | Test | Sınıf | Neyi kanıtlar |
|---|---|---|---|
| 1 | `test_psi_equation_reconstruction_matches_the_source` | IN | yeniden kurulan satır kaynağa **tam** eşit (`residual = 0.0`, 5 nokta, `ψ_b ≠ 0` dahil) |
| 2 | `test_jacobian_is_the_linear_operator_and_block_triangular` | IN | `J[ψ,ψ̇]=1`, `J[ψ̇,ψ]=−m_eff²`, `J[ψ̇,ψ̇]=−3H`; ψ→Φ blokları sıfır |
| 3 | `test_fd_annihilation_diagnostic_is_the_documented_reason` | IN | sonlu-fark rotasının `ψ_b ≠ 0`'da neden kullanılamadığı (sinyal/çözünürlük `2.2e-5`) |
| 4 | `test_zero_seed_invariance_is_exact_everywhere` | IN | 14 noktada `ψ̈ = 0.0` tam |
| 5 | `test_model_domain_boundary_is_recorded_not_hidden` | IN | `ρ_total = 0` reddi bir kapsam sınırı olarak kayıtlı |
| 6 | `test_eigenvalues_are_the_analytic_ones` | IN | iz `−3H`, çarpım `m_eff²`; `2m > 3H`'de karmaşık çift (`Re = −3H/2`) |
| 7 | `test_growth_rate_limits` | IN | `m − 3H/2` ve `m²/(3H)` limitleri |
| 8 | `test_three_concepts_are_separated` | IN | yerel kararlılık / sonlu büyüme / transfer ayrımı metinde var |
| 9 | `test_mathieu_monodromy_reproduces_the_q_zero_limit` | IN | `q=0`'da `\|tr M\| = 2\|cos π√a\|` (6 nokta, 1e-10) |
| 10 | `test_mathieu_instability_is_not_inferred_from_the_sign_of_a` | IN | `a<0`, `q ∈ {0,0.05,0.2,0.5}` → her zaman `\|tr M\| > 2` |
| 11 | `test_mathieu_tongue_sits_at_a_equals_one_plus_minus_q` | IN | dil `a ≈ 1 ± q` (tarama çözünürlüğü + `O(q²)` toleransı) |
| 12 | `test_floquet_never_exceeds_the_constant_coefficient_rate` | IN | 45/45 kararsız; `μ ≤ √\|a\|`; `\|a\|>100` atlaması gerekçeli |
| 13 | `test_periodic_approximation_validity_is_stated_numerically` | IN | genlik sönümü `0.022908`/periyot, tek değer |
| 14 | `test_g_is_dimensionless_and_the_margin_is_the_difference_of_two_named_quantities` | IN | `marj = G − ln(...) = 39.3746` satır satır |
| 15 | `test_g_range_and_the_corrected_requirement` | IN | `G ∈ [1.436, 141.78]`; gereksinim `18.26` → O4'ün 5'i yanlış (C1) |
| 16 | `test_bound_gap_is_recorded_as_unresolved_not_papered_over` | IN | `G_realistic < gereken` **3 satır**; etiket `UNRESOLVED` (C2) |
| 17 | `test_h_convention_effect_is_reported` | IN | `√1.5` oranı; en dar satırda `G` **düşüyor** (C3) |
| 18 | `test_virial_identity_is_exact` | IN | `R = 1 − 1/Q` (6 `Q` değeri, 1e-15) |
| 19 | `test_w_needs_a_second_argument_under_the_code_convention` | IN | `w = (Qy−1)/(3Qy−4y+1)`, `y→∞` limiti O4'ün formülü |
| 20 | `test_w_threshold_is_weaker_than_the_virial_threshold` | IN | `Q*(6.64)=8.838 < 10` → `T_vir ⟹ T_w` |
| 21 | `test_published_row_y_is_recovered_exactly` | IN | `y = 6.6357`, `w` **tam**; tek-argümanlı formül `0.0074` sapıyor |
| 22 | `test_lambda_psi_cancels_and_the_nesting_is_one_criterion` | IN | `λ_ψ` iptali; bağımsız kriter sayısı **1** |
| 23 | `test_elliptic_route_gives_r_equals_one_and_w_equals_a_third` | IN | eliptik rota: `R=1`, `w=1/3` (1e-12), artık `1e-14` altı |
| 24 | `test_synthetic_orbit_confirms_the_shifted_convention` | IN | `R` ve `w_shifted` 1e-10 altı; kayma etkisi `>1`; `A=1` tam durağan nokta |
| 25 | `test_published_rows_are_reproduced` | IN | `R` `9.3e-5`, kuartik `w` `0.0074`; `R` kabul aralığında |
| 26 | `test_every_sub_result_uses_the_six_word_vocabulary` | IN | 6 kelime dışında etiket yok; iki `UNRESOLVED` adıyla duruyor |
| 27 | `test_all_six_final_answers_are_present_and_separate` | IN | §10'un altı sorusuna altı ayrı yanıt |
| 28 | `test_invariants_are_unchanged` | IN | kampanya yok, eşik yok, kapılar sabit, PR durumları sabit, olgunluk `87.5 % HOLD Δ 0.0` |
| 29 | `test_preregistration_and_the_threshold_block_are_byte_identical` | IN | ön-kayıt **bayt bayt** aynı; eşik bloğu hash'i eşleşiyor |
| 30 | `test_o4_package_is_unmodified_and_frozen_packages_verify` | IN | O4 24/24; v2.1–v2.7.1 manifestoları temiz |
| 31 | `test_module_manifest_covers_every_artifact` | BOOKKEEPING | manifestodaki her hash diskteki dosyayla eşleşiyor |
| 32 | `test_docs_and_tests_are_in_the_manifest` | BOOKKEEPING | 7 belge + test dosyası manifestoda |
| 33 | `test_evidence_ledger_is_honest_about_its_weakest_link` | IN | kanıt defteri en güçlü ve en zayıf kalemi adıyla yazıyor |

**28 test IN**, 5 test BOOKKEEPING/yardımcı; hiçbir test olgunluk kredisi üretmez.

### 2.2 Testlerin yeşil olması NE ANLAMA GELMEZ

- Fizik doğrulanmış demek **değildir**: hiçbir PTUM parametre seti evrimleştirilmedi.
- P01'in çalıştırılabilir olduğu anlamına **gelmez**; P01 hâlâ `DESIGNED_NOT_RUN`.
- Kuantum tohumlu büyümenin sınırlandığı anlamına **gelmez**; `UNRESOLVED`.
- Aşırı-sönümlü köşede pompa yeterliliğinin kanıtlandığı anlamına **gelmez**; `UNRESOLVED`.

### 2.3 Çalıştırma

```
python -m pytest tests/test_ptum_o41_floquet.py -q
python -m pytest tests/ -q          # tam paket
```

Tam paket beklentisi: O4'ün 22 testi + O4.1'in 33 testi + önceki testler. Sayı, `tests/` altındaki toplam test sayısıdır; bu belgeye sabit bir sayı yazmak yerine koşuda doğrulanır (sayı her yeni turda artar).

---

## 3. Manifest

`SHA256_MANIFEST_O41.json` yapısı:

```json
{
  "schema": "ptum.o41.manifest/v1.0",
  "generated_at_utc": "...",
  "git_head_at_generation": "...",
  "files": {
    "validation/v2.7.3_mathieu_floquet_audit/code/ptum_o41_floquet.py": {"sha256": "...", "bytes": ...},
    "tests/test_ptum_o41_floquet.py": {"sha256": "...", "bytes": ...},
    "validation/v2.7.3_mathieu_floquet_audit/RAPOR_O41_MATHIEU_FLOQUET.md": {"..."},
    ... 7 belge, 12 JSON ...
  }
}
```

**Kural:** manifesto, *kendi kendini de* listeler. `SHA256_MANIFEST_O41.json` üretildiği anda kendi hash'ini içeremez; bu yüzden manifest kendisini **listelemez** ve test `>= 20` dosya koşulunu arar (fiilen 21 dosya: 1 kod + 1 test + 7 belge + 12 JSON).

**Yeniden üretim sırası önemlidir:** tüm belgeler ve test dosyası **yazıldıktan sonra** modül bir kez daha çalıştırılır, böylece manifest son hâlleri hash'ler. Ters sırada manifest bayatlar ve `test_module_manifest_covers_every_artifact` kırmızı olur.

---

## 4. Süit rakamları (bu tur)

| Koşum | Sonuç |
|---|---|
| `pytest tests/test_ptum_o41_floquet.py` | 33 test |
| modül çıkış kodu | 0 (ön-kayıt hash'i değişmedi, O4 24/24, v2.x temiz) |
| toplam sentetik integrasyon | 104 |
| P01 kampanya satırı | **0** |

---

## 5. Dürüstlük notları

1. **Test sayısı kredi değildir.** 33 testin hiçbiri "fizik doğrulandı" demiyor; her biri ya bir cebirsel özdeşliği ya bir kayıt/defter koşulunu sınıyor.
2. **Yeşil süit, O4'ün düzeltilmiş olduğu anlamına gelir, O4'ün haklı olduğu değil.** C1–C3 bu pakette kayıtlıdır ve O4 paketi *değiştirilmemiştir*; düzeltmeler yalnızca O4.1 belgelerinde ve JSON'larında yaşar.
3. **`UNRESOLVED` kalemler test ile kapatılmaz.** İki `UNRESOLVED` kalem (kuantum tohumlu büyüme, aşırı-sönümlü köşede pompa yeterliliği) yalnızca *adıyla kayıtlı* oldukları için test edilir; içerikleri açık kalmıştır.
4. **Manifest kendi kendini doğrulamaz.** Bir hash listesi, kendisini üreten koda karşı bir güven iddiasıdır; bağımsız yeniden üretim (bu turda yapıldı) ayrı bir adımdır.
