# O4.7 — Z₂-Kırıcı Operatör ve Kanonik Kaynak Mutabakatı (Ana Rapor)

**Paket:** `validation/v2.7.12_o47_z2_source_reconciliation/`
**Dal:** `arena/df1d29e2-ptum-phase-transition-universe`
**Önceki kapanış:** O4.6 — commit `2d19580` (ebeveyn `909f72e`), CI run `52529033253` = success, PR #37 **DRAFT**
**Kapsam:** **yeni fizik yok, yeni simülasyon yok, yeni ODE çözümü yok, parametre taraması yok, model değişikliği yok.** Yalnızca kaynak metin okuması, sembolik/analitik türetim, durum sınıflandırması ve kanıt muhasebesi.
**Çalışma süresi (modül):** ~0.04 s (saf Python standart kütüphanesi)

---

## 0. Yönetici özeti

O4.6'nın `NOT_ADMISSIBLE_IN_CURRENT_MODEL` kararı, **denetlediği kanonik skaler sektör (M0) için aynen geçerlidir.** Ancak metinde yazılı boyut-5 fermiyon operatörü `−(ψ/Λ)O_SM`, ψ'de **tek** olduğundan, etkin olduğu takdirde ψ = 0'da **sıfırdan farklı bir kaynak** üretir: `⟨O_SM⟩/Λ`. Bu nedenle O4.6'nın "ψ = 0 değişmez altuzaydır" ifadesi **tüm EFT için olduğu gibi korunamaz**; `L_PTUM^(0)` skaler sektörüne kapsamlandırılmalıdır.

`C_f`, `Λ`, `⟨O_SM⟩`, `g_ψH` ve termal geçmiş metinde **sabitlenmemiştir** (`main.tex:2827–2830`). Bu nedenle:

- Yeni karar: **`CONDITIONAL_ON_Cf`** — kesin fiziksel hüküm **verilmez**.
- Ne "psi üretilemez" olanaksızlığı, ne de "psi üretilir" iddiası kurulmuştur.
- S1 hâlâ **başlatılamaz**; `SUSPENDED_PENDING_PREREQUISITE` değişmemiştir.

---

## 1. Değişmezler ve provenance (önce doğrulama)

| Kontrol | Beklenen | Gözlenen | Sonuç |
|---|---|---|---|
| O4.6 commit | `2d19580` | `2d19580` | ✔ |
| Ebeveyn | `909f72e` | `909f72e` | ✔ |
| O4.6 değişiklik kapsamı | 21 A / 0 M / 0 D | 21 / 0 / 0 | ✔ |
| O4.6 manifest | 19 girdi, 0 uyuşmazlık | 19 / 0 | ✔ |
| O4.5 manifest | 34 girdi, 0 uyuşmazlık | 34 / 0 | ✔ |
| Önceki paketlerde beklenmeyen değişiklik | 0 satır | 0 satır | ✔ |
| `main.tex` sha256 | `0d326d5e…7daa` | aynı | ✔ |
| `ptum_task1_simulation.py` sha256 | `c957bbe5…74a9` | aynı | ✔ |
| P01 v1.0 sha256 | `e384e6f1…375d` | aynı | ✔ |

**Karar: TAM DOĞRULANDI** (`O47_PROVENANCE.json`, 10/10 kontrol). Bu dosya hiçbir fiziksel iddia içermez.

### 1.1 Değişmeyen invariantlar

| Öğe | Durum |
|---|---|
| PR #36 | **OPEN**, birleştirilmemiş |
| PR #37 | **DRAFT** |
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED**; v1.0 dondurulmuş, **v1.1 açılmamış** |
| O4.5 / O4.6 paketleri | **salt-okunur** (45 ve 25 iddia değişmedi) |
| Yeni fiziksel parametre / kaynak terimi / katsayı | **eklenmedi** |

---

## 2. Operatörün tam biçimi

`main.tex:2140–2142`:

```
L_rh = −(ψ/Λ) O_SM − ½ g_ψH ψ² H†H
```

`main.tex:2149–2156`:

```
O_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.
L_(5)_{ψSM} = −(ψ/Λ) O_SM
```

| Özellik | Değer | Kaynak |
|---|---|---|
| ψ üssü | **1** (tek) | 2154–2155 |
| Türev sayısı | **0** | 2149–2153 |
| Φ içerir mi? | **Hayır** | 2149–2153 |
| Boyut | 5 (`1 − 1 + 4`) | muhasebe |
| `C_{u,d,e}` | **boyutsuz** flavor matrisleri | 2157 |
| `Λ` | boyut 1, **değeri yok** | 2353, 2827–2830 |
| Kanonik değer | **ATANMAMIŞ** ("not fixed", "no PTUM benchmark value") | 2824–2830 |
| EWSB sonrası | `L_ψf = −ψ f̄(y^S + i y^P γ₅) f`, `y^S = c^S v/(√2Λ)` | 2162–2170 |
| CP-even topluluk | `⟨f̄ i γ₅ f⟩_T = 0` → yalnız `y^S` | 2171–2175 |
| ψ → −ψ | **tek → KIRAR** | 2177–2184 |
| Etkin mi? | **Bilinmiyor** (yazılı ama katsayı sabit değil) | 2136–2142, 2827–2830 |

Ayrıntı: `BOYUT5_OPERATOR_DERIVATION_O47.md`, `O47_OPERATOR_SOURCE_MAP.json` (19 çapa, hepsi token-doğrulandı), `O47_OPERATOR_ANATOMY.json`.

---

## 3. Euler–Lagrange kaynağı

`L = −½(∂ψ)² − V_act(ψ) − (ψ/Λ)O_SM` (genel EL `main.tex:452–460`, FRW `418–422`):

```
∂L_int/∂ψ = −O_SM/Λ
V_tot     = V_act(ψ) + (ψ/Λ)⟨O_SM⟩
ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ + ⟨O_SM⟩/Λ = 0
```

**ψ = 0'da kalan terim: `⟨O_SM⟩/Λ`.** İşaret kontrolü sonlu farkla doğrulandı (en büyük fark `1.11 × 10⁻¹⁶`); EOM'e eklenen kaynak `+⟨O_SM⟩/Λ`'dir. Eşdeğer olarak `ε_bias = −⟨O_SM⟩/Λ` (`V_bias = −ε_bias ψ`, `main.tex:1189`).

| Soru | Yanıt |
|---|---|
| ψ = 0'da sıfır mı? | **Hayır** (genel halde) |
| Homojen arka planda sıfır mı? | **Hayır** (homojenlik bastırmaz) |
| Uzaysal değişen Φ'de sıfır mı? | **Φ'den bağımsız** — gradyan bastırması yok |
| Lineer ψ kaynağı mı? | **Evet**, potansiyelde ψ¹ tadpole olarak (kütle terimi değil) |
| Z₂'yi kırıp ψ = 0'ı korur mu? | **Hayır** (tadpole varsa ψ = 0 çözüm bile değildir) |

---

## 4. Üç kavram

| Kavram | M0 | M1 | M2 |
|---|---|---|---|
| C1 Eylemin Z₂ simetrisi | TAM | KIRILMIŞ | belirsiz |
| C2 ψ = 0'da kaynak yokluğu | SAĞLANIR | SAĞLANMAZ | belirsiz |
| C3 ψ = 0 değişmez altuzay | SAĞLANIR | SAĞLANMAZ | belirsiz |

**Kanıt:** genel olarak Z₂ kırılması ψ = 0 kaynağını **gerektirmez** (`V = ψ² + ψ³` çift değildir ama `V′(0) = 0`). Ancak bu operatör için kırılma ile kaynak **aynı** `ψ¹` teriminden gelir; ayrıştırılamaz. Teklik argümanı yalnızca homojen ODE'de (Picard–Lindelöf, düzgün katsayılar) kullanılmıştır; **PDE düzeyinde teklik/iyi-konululuk kanıtı bu pakette sunulmamıştır** — PDE'de ψ = 0'ın çözüm olduğu doğrudan yerine koymayla gösterilir, değişmezlik ise koşulludur.

Not: metnin kendi koşulu `main.tex:719–720`'dedir — "with the expectation value of the SM source operator neglected, the zero-field solution remains an exact classical solution".

---

## 5. Üç model durumu ve O4.6 kararı

| Kolon | M0 | M1 | M2 |
|---|---|---|---|
| Z₂ | TAM | KIRILMIŞ | BELİRSİZ |
| ψ = 0 kaynağı | YOK | `⟨O_SM⟩/Λ` | BELİRSİZ |
| Homojen değişmezlik | KORUNUR | KAYBOLUR | BELİRSİZ |
| Tam klasik değişmezlik | KORUNUR (koşullu) | KAYBOLUR | BELİRSİZ |
| Fiziksel tohum | YOK | VAR (klasik, deterministik) | HESAPLANAMAZ |
| O4.6'ya etki | karar aynen geçerli | kapsam sınırlanmalı | hüküm verilemez |

Yazılı durum **M2**'dir (operatör yazılı, katsayılar sabit değil). O4.6'nın denetlediği kapsam **M0**'dır. **M1'in sayısal değerlendirmesi yapılmamıştır**: `⟨O_SM⟩`, `Λ`, `C_f` verilmedikçe `ψ_* = −⟨O_SM⟩/(Λ m_eff²)` yalnızca bir formüldür; bu pakette sayı üretilmemiştir (boyut kontrolü: `4 − 3 = 1` ✔).

Ayrıntı: `UC_MODEL_DURUMU_MATRISI_O47.md`, `O47_MODEL_CASE_MATRIX.json`.

---

## 6. O4.6 kararının yeni durumu

**`CONDITIONAL_ON_Cf`.**

- M0 → `CONFIRMED_NOT_ADMISSIBLE` (karar aynen geçerli)
- M1 → `CONDITIONAL_ON_Cf` (skaler sektör için geçerli, tam EFT için değil)
- M2 → `REQUIRES_MODEL_SPECIFICATION` (kesin hüküm verilmez)

Kapsam düzeltmesi O4.6 paketine **dokunmadan** bu paketin defterine yazıldı (`O47-L12`). Kararı değiştirecek üç gelişme: `C_f = 0` (→ kesin), `C_f ≠ 0` + `⟨O_SM⟩ ≠ 0` (→ M1, tohum var), EW simetrik faz (→ M0'a döner).

Ayrıntı: `O46_KARAR_YENIDEN_DEGERLENDIRME_O47.md`, `O47_DECISION_REVIEW.json`.

---

## 7. Sonraki bilimsel araştırma sorusu (tek seçim)

Üç aday değerlendirildi, **bir** tanesi seçildi (`O47_NEXT_QUESTION.json`):

| Aday | Soru | Yeni simülasyon? | Karar |
|---|---|---|---|
| **Q47-CAND-1** | **`C_f` ve `Λ` PTUM'nin kendi UV motivasyonunda sabitlenebilir mi; sabitlenemiyorsa EFT belirsizliği niceleştirilebilir mi?** | Hayır | **SEÇİLDİ → `Q47-CF-PROVENANCE`** |
| Q47-CAND-2 | `⟨O_SM⟩(T)` termal beklentisi ilk devirde sayısal olarak ne kadardır? | Evet | Ertelendi |
| Q47-CAND-3 | Renormalize iki-vacum bias'i ve domain-wall ömrü nasıl hesaplanır? | Evet | Ertelendi |

Gerekçe: O4.7, ψ = 0 kaynağı sorusunun **tamamen `C_f`'ye** bağlı olduğunu gösterdi; M2'yi ortadan kaldıracak tek eksik bu katsayıdır. `Q47-CF-PROVENANCE`, O4.6'nın `Q46-PSI-SEED-DERIVATION` sorusunu **değiştirmez**, ona girdi sağlar.

---

## 8. CI ve test kapsamı

| İddia | Düzey |
|---|---|
| Workflow `python -m pytest -q tests` çalıştırır | DOĞRUDAN |
| `python-regression` işi koşulsuz çalışır, bu run'da **success** | DOĞRUDAN |
| 12 işin 8'i success, 4'ü skipped | DOĞRUDAN |
| O4.6 dosyası 67 test içerir, `tests/` altındadır | DOĞRUDAN |
| Tam dizin pytest'in CI'da koştuğu | **GÜÇLÜ DOLAYLI** (ikinci run `52533227027`: `python-regression` 411 s ≈ yerel 444.67 s) |
| 67 testin CI'da toplandığı / geçtiği | **DOLAYLI** |
| CI'da tam sayı ("1186 passed") | **KANITLANMADI** |

- "8 pass / 4 skip" = **iş** sayımıdır, test sayımı değil.
- "1186 passed / 1 skipped (441 s)" = **yerel** tam dizin çalıştırmasıdır (1187 toplanan).
- CI log gövdeleri bu ortamdan **alınamaz** (imzalı blob host erişilemez; 3 deneme, `EOF`).
- `gh run view --json jobs` yüzeyinin zaman damgaları tutarsızdır (`latex-build` bitişi başlangıcından önce; `python-regression` 5 s); bu yüzeyden süre çıkarımı yapılmaz. Buna karşılık `gh pr checks` yüzeyi dakika mertebesinde tutarlı süreler verir ve ikinci run (`52533227027`, head `cf8186d`) bu yüzeyde `python-regression` için **411 s** gösterir; yerel tam dizin süresi 444.67 s'dir (oran 0.924). Bu, **yürütme** kanıtını güçlendirir, **sayım** kanıtını sağlamaz.
- Test düzeyinde atlama: **1** (`PTUM.zip` yok, `tests/test_ptum_consistency.py:6182`); mpmath koşullu 3 atlama pinli bağımlılık nedeniyle tetiklenmedi.

Ayrıntı: `CI_TEST_KAPSAM_DENETIMI_O47.md`, `O47_CI_TEST_ACCOUNTING.json`.

---

## 9. Kanıt defteri ve olgunluk

- `O47_CLAIM_LEDGER.json`: **23 iddia** — 10 `MATHEMATICALLY_PROVEN`, 10 `ANALYTICALLY_DERIVED`, 3 `UNRESOLVED`, 0 `CONDITIONALLY_SUPPORTED` / `NUMERICALLY_REPRODUCED` / `RETRACTED`. Kapsam dağılımı: 16 `BOTH`, 7 `DENKLEM_DUZEYI`. O4.5'in 45 ve O4.6'nın 25 iddiası **değiştirilmedi**.
- `O47_COMPLETION.json`: ağırlıklı bileşenler → çapa 1.00 (0.20), EL+İşaret 1.00 (0.15), matris 1.00 (0.12), karar tekilliği 1.00 (0.08), CI muhasebesi 0.80 (0.15), kanıt derecelendirmesi 1.00 (0.05), provenance 1.00 (0.15), M1 sayısal uygulanabilirlik 0.25 (0.10).
- **Mühendislik/nümerik doğrulama olgunluğu: %89.5.** Bu yüzde yalnızca mühendislik ve nümerik doğrulama olgunluğudur; **teori doğruluğu veya fiziksel gerçeklik puanı değildir.** Tam puan verilmemesinin nedeni: CI log boşluğu ve M1'in sayı üretilemez olması.

---

## 10. Paket içeriği

| Dosya | İçerik |
|---|---|
| `RAPOR_O47_Z2_SOURCE_RECONCILIATION.md` | bu rapor |
| `BOYUT5_OPERATOR_DERIVATION_O47.md` | operatörün tam biçimi, boyut, `C_f`, etkinlik, parite |
| `Z2_VE_DEGISMEZ_ALT_UZAY_O47.md` | üç kavram, EL denetimi, beş soru, kanıt/çürütme, ODE/PDE sınırı |
| `UC_MODEL_DURUMU_MATRISI_O47.md` | M0/M1/M2 × 6 kolon |
| `O46_KARAR_YENIDEN_DEGERLENDIRME_O47.md` | `CONDITIONAL_ON_Cf` ve gerekçeleri |
| `CI_TEST_KAPSAM_DENETIMI_O47.md` | CI/test muhasebesi ve kanıt dereceleri |
| `O47_OPERATOR_DERIVATION.json`, `O47_MODEL_CASE_MATRIX.json`, `O47_CI_TEST_ACCOUNTING.json`, `O47_CLAIM_LEDGER.json`, `O47_SHA256_MANIFEST.txt` | istenen zorunlu dosyalar |
| `O47_OPERATOR_SOURCE_MAP.json`, `O47_OPERATOR_ANATOMY.json`, `O47_CONCEPT_SEPARATION.json`, `O47_DECISION_REVIEW.json`, `O47_PROVENANCE.json`, `O47_INVARIANTS.json`, `O47_COMPLETION.json`, `O47_NEXT_QUESTION.json`, `O47_MAIN.json` | destek dosyaları |
| `code/ptum_o47_reconciliation.py` | üretici modül (standart kütüphane, ~0.04 s) |
| `raw/*` | CI kanıt anlık görüntüleri (`gh_run_52529033253.json`, `gh_run_52533227027.json`, `gh_pr37_checks*.json|txt`) ve log erişim hatası kaydı |

---

## Kapanış bloğu

### Tamamlananlar
- Provenance ve invariantlar doğrulandı (10/10 kontrol; O4.6 21 A/0 M/0 D, manifest 19/0, O4.5 34/0, `main.tex`/simülasyon/P01 hash'leri sabit).
- Boyut-5 operatörün tam biçimi 19 çapayla kaynaktan çıkarıldı; alan/türev kuvvetleri, boyut muhasebesi, `C_f` boyutsuzluğu ve "kanonik değer atanmamıştır" beyanı belgelendi.
- ψ EL kaynağı 8 adımda türetildi; işaret `1.11 × 10⁻¹⁶` hassasiyetle doğrulandı; beş alt soru ayrı ayrı yanıtlandı.
- Üç kavram (Z₂ / kaynak yokluğu / değişmez altuzay) ayrıldı; Z₂ kırılmasının tek başına değişmezliği bozmadığı genel olarak kanıtlandı, bu operatörün istisna olduğu gösterildi.
- M0/M1/M2 matrisi (3 × 6) dolduruldu; 5 `MISSING_INPUT` listelendi.
- O4.6 kararı tek etiketle yeniden değerlendirildi: `CONDITIONAL_ON_Cf`.
- CI/test muhasebesi tamamlandı; log boşluğu ve zaman damgası tutarsızlığı belgelendi.
- 23 iddialık defter, 11 JSON, 6 MD, manifest ve test dosyası üretildi.

### Kalanlar
- `C_f`, `Λ`, `⟨O_SM⟩`, `g_ψH` ve termal geçmiş değerleri (5 `MISSING_INPUT`) — M1 sayısal olarak değerlendirilemez.
- CI pytest özet satırı (log host'u erişilemez) — kanıt düzeyi dolaylı kalmaya devam eder.
- PDE düzeyinde değişmezlik/iyi-konululuk kanıtı (bu paketin kapsamı dışında).

### Z₂ simetrisi kararı
- Boyut-5 operatör ψ'de **tektir** ve etkinse Z₂'yi **kırar**; skaler portal (`−½g_ψHψ²H†H`) ve ψ–Φ çapraz terimi ψ'de çifttir. `C_f = 0` veya `⟨O_SM⟩ = 0` ise skaler kesimde Z₂ **korunur**. Kanonik değer atanmadığı için nihai durum **belirsizdir (M2)**.

### ψ = 0 değişmezliği kararı
- **M0: KORUNUR** (homojen ODE düzeyinde kanıtlı; PDE düzeyinde koşullu). **M1: KAYBOLUR** (`ψ = 0` çözüm değildir, `ψ_* ≠ 0`). **M2: KARAR VERİLEMEZ.** Birleşik ifade: **koşullu değişmezlik**.

### O4.6 kararının durumu
- **`CONDITIONAL_ON_Cf`.** M0'da `NOT_ADMISSIBLE_IN_CURRENT_MODEL` aynen geçerli; M1'de askıda; M2'de hükümsüz. `SUSPENDED_PENDING_PREREQUISITE` **değişmedi**; S1 doğrulanmış devam yolu olarak sunulmaz.

### CI test kapsamı
- 67 test (`tests/test_ptum_o46_admissibility.py`), `python -m pytest -q tests` ile toplanır; `python-regression` işi koşulsuz çalışır ve bu run'da **success**.
- "8 pass / 4 skip" **iş** düzeyidir; "1186 passed / 1 skipped" **yerel** tam dizin sonucudur.
- 67 testin CI'da toplanması/geçmesi **dolaylı** kanıta dayanır; log gövdeleri alınamadığı ve zaman damgaları tutarsız olduğu için **tam sayı kanıtlanmamıştır**.

### Sonraki bilimsel araştırma sorusu
- **`Q47-CF-PROVENANCE`** — *PTUM'nin kendi UV motivasyonunda `C_f` ve `Λ` sabitlenebilir mi; sabitlenemiyorsa EFT belirsizliği (izinli `C_f` aralığı ve buna bağlı ψ tohumu) niceleştirilebilir mi?*

### Mühendislik/nümerik doğrulama olgunluğu
- **%89.5** — yalnızca mühendislik ve nümerik doğrulama olgunluğudur; PTUM teorisinin doğruluğu, geçerliliği veya fiziksel gerçekliği için bir puan **değildir**.
