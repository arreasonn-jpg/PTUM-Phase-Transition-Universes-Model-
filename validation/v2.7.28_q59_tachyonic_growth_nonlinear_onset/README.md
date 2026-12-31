# PTUM — Q59: Tachyonic Büyüme, Birikimli Amplifikasyon ve Nonlineer Eşik Fizibilitesi

**Paket:** `validation/v2.7.28_q59_tachyonic_growth_nonlinear_onset/`
**Şema:** `ptum.q59/v1.0`
**Durum:** motor uçtan uca çalışır (21 κ modu, **12/12 analitik kontrol**, **49/49 tanısal kontrol**)
**Kısa yanıt:** Q58'in lineer tachyonic kararsızlığı **bağımsız motorla yeniden üretildi**
(`m_eff²/μ²: +5881.41 → −50.2513`, tek işaret değişimi; κ=100 için Q58'in 163.67 e-kat⁻¹ değeri
**162.68** olarak, %0.6 göreli farkla). Ancak bu sayı **birikimli bir büyüme üssü değildir**: e⁴⁰
kesmesiyle durdurulan pencerede hesaplanmış, hareketli ortalamayla düzleştirilmiş **yerel anlık hız**
maksimumudur. Gerçek birikimli üs `G_k = ∫γ_k dN` olarak hesaplandı: **348.5 … 520.8 e-kat**
(τ=80.0'e kadar) ve kanonik geçiş kesitinde **219.8 … 382.4 e-kat**. Parametrik rezonans
**kurulamaz** (`PARAMETRIC_RESONANCE_NOT_ESTABLISHED`): arka plan kesinlikli periyodik değildir
(`NON_PERIODIC`), bant dışı modlarda adiyabatik beklentinin üzerinde büyüme bulunmamıştır.
Lineer yaklaşım `R_nl = |λ_ψ|ψ_rms²/|m_eff²| ≈ 1` eşiğinde, `|m_eff|` maksimumunda
`ψ_nl = 3.603e12 GeV` değerinde geçersizleşir. Başlangıç genliği **kanonik değildir**
(`INITIAL_AMPLITUDE_NOT_SPECIFIED`); eşik yalnızca **koşullu** olarak aşılır
(`NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED`). Kuantum üretim **0/21 modda hesaplanamaz**,
geri tepme **0/5**, renormalizasyon kapanışı **yoktur**.

---

## 1. Bu paket ne yapar / ne yapmaz

**Yapar**

- Kanonik modeli (`main.tex`, sha `0d326d5e…`) **yeniden türetir**: `m_eff² = 2cΦ² − m_ψ²`,
  `c = αm_ψ²/(2E_th²)`, `δψ̈ + 3Hδψ̇ + (k²/a² + m_eff²)δψ = 0`, `X = a^{3/2}δψ`,
  `Ω² = k²/a² + m_eff² − 3Ḣ/2 − 9H²/4`.
- Q58'in **değişken, birim, zaman koordinatı ve κ tanımını** önce sabitler, sonra sayılarını
  Q58 motorunu **import etmeden** yeniden üretir (Q58 paketi salt-okunur referanstır).
- `163.67 e-kat⁻¹` büyüklüğünü **katı biçimde sınıflandırır** (anlık hız / zaman ortalaması /
  birikimli üs / türetilmiş metrik) ve her metriği **ayrı alanda** raporlar.
- Birikimli amplifikasyonu `G_k(t₁,t₂) = exp[∫γ_k dt]` olarak, doğru tanımlanmış `γ_k` ile hesaplar;
  `√(−ω_k²)` değerini **fiziksel hız olarak kullanmaz**.
- 21 κ için **tachyonic harita** üretir: negatif `ω_k²` aralığı, negatifte geçen süre, `min ω_k²`,
  anlık hız, birikimli üs, maksimum genlik kazancı, bant sonrası davranış; fiziksel ve comoving `k`
  ayrımı ile.
- `PARAMETRIC_RESONANCE_STRUCTURALLY_PRESENT` iddiasını **denetler**: önce arka plan periyodikliği
  test edilir, sonra Floquet / sonlu-zaman / WKB / transfer-matris yöntemlerinden hangisinin
  kullanılabilir olduğu gerekçelendirilir. Bant **uydurulmaz**.
- Lineer geçerlilik sınırını **tam ψ denklemi ve potansiyeli** üzerinden kurar; `R_nl` yalnızca
  kuartik yapı kanonik potansiyele karşı doğrulandıktan sonra kullanılır.
- Başlangıç genliği analizini **yalnızca koşullu** yapar ve durum sözlüğü ile raporlar.
- Kanıt defteri (20 iddia), girdi envanteri (16 satır), olgunluk, tanısallık ve sınırlamaları yazar.

**Yapmaz**

- Kuantum parçacık üretimi, tam geri tepme, 3B kafes simülasyonu, Stage-5 kampanyası **başlatmaz**.
- Fiziksel başlangıç genliğini **seçmez**; kuantum vakum genliğini sıfır veya herhangi bir değer
  olarak **kabul etmez**.
- Formal `|β_k|²` değerini parçacık sayısına **dönüştürmez**.
- Q47–Q55, QFA, Q57, Q57.1 ve **Q58** paketlerinden hiçbir dosyayı **değiştirmez** (14 manifest,
  379 dosya, 0 uyuşmazlık doğrulandı; `main.tex` sha değişmedi).
- Gate 5/6/9 = **NOT MET**, Gate 8 = **PARTIAL**, Stage-5 **CLOSED**, P01 **NOT STARTED**
  durumlarını **değiştirmez**. Q59 hiçbir Gate'i MET yapmaz.

## 2. Çalıştırma

```bash
python validation/v2.7.28_q59_tachyonic_growth_nonlinear_onset/code/ptum_q59_tachyonic_growth.py
python -m pytest tests/test_ptum_q59_tachyonic_growth_nonlinear_onset.py -q
```

Motor ~8 dakika çalışır (DOP853, 21 κ, 120 parçalı yeniden normalizasyon), `evidence/` altına
23 JSON yazar ve `Q59_MANIFEST.json` üretir. Testler motoru **subprocess olarak çalıştırmaz**;
kanıt dosyalarını ve motor kaynağını okur.

## 3. Paket dosyaları

| Dosya | İçerik |
|---|---|
| `Q59_FINAL_REPORT_TR.md` | Nihai rapor: Tamamlananlar / Kalanlar / Nihai karar / Sonraki araştırma + 12 soru |
| `Q59_TACHYONIC_GROWTH_TR.md` | Tachyonic büyümenin yeniden türetilmesi, κ/ölçek haritası, Q58 sözleşmeleri |
| `Q59_INTEGRATED_AMPLIFICATION_TR.md` | γ tanımları, birikimli üs, genlik/güç faktörleri, sürtünme |
| `Q59_PARAMETRIC_RESONANCE_AUDIT_TR.md` | Periyodiklik testi, Floquet imkânsızlığı, bant dışı kontrol |
| `Q59_NONLINEAR_ONSET_TR.md` | Potansiyel doğrulaması, `R_nl`, `ψ_nl`, eşikler, toy ODE |
| `Q59_INITIAL_AMPLITUDE_STATUS_TR.md` | Koşullu başlangıç genliği analizi ve durum sözlüğü |
| `Q59_QUANTUM_AND_BACKREACTION_LIMITS_TR.md` | `n_k` 0/21, `|β|²` tanısal, geri tepme 0/5 |
| `Q59_CANONICAL_INPUT_INVENTORY_TR.md` | 16 satırlık kanonik girdi envanteri |
| `Q59_LIMITATIONS_TR.md` | Sınırlamalar ve yorumlanmama kuralları |
| `code/ptum_q59_tachyonic_growth.py` | Bağımsız motor (Q58 import **yok**) |
| `tests/test_ptum_q59_tachyonic_growth_nonlinear_onset.py` | Kanıt/motor testleri |
| `evidence/*.json` | 23 kanıt dosyası |
| `SHA256SUMS` | Paket bütünlük listesi (en son üretilir) |

## 4. Başlık sayıları

| Nicelik | Değer | Not |
|---|---|---|
| `m_eff²/μ²` başlangıç → bitiş | `+5881.4128 → −50.2513` | tek işaret değişimi |
| `κ_crit` | `298.92578` | `min_t ω_k² = 0` |
| Tachyonic bant modu | `19/21` | κ=300, 1000 bantsız |
| Bant süresi | `1.095 … 3.738 e-kat` (κ=100 … κ=10⁻³) | |
| Anlık hız maksimumu | `802.68 e-kat⁻¹` | modlar üzerinde |
| Birikimli üs `G_k` | `348.5 … 520.8 e-kat` | τ=80.0, tüm pencere |
| Birikimli üs (kanonik kesit) | `219.8 … 382.4 e-kat` | eşikten sonra dN=3.542 |
| Hubble sürtünmesinin etkisi | `1.031` (κ=1) | üs 535.6 → 519.6 |
| `ψ_nl` (`R_nl=1`) | `3.603e12 GeV` | `|m_eff|` maksimumunda |
| Q58 163.67 yeniden üretimi | `162.684` (%0.60) | **aynı metrik**, kesik pencere |
| `ΔE_ψ`/`ρ_arka plan` (`R_nl=1`) | `8.3e-12 … 5.0e-06` | eşik, enerji baskınlığı değildir |

## 5. Durum sözlüğü

**Birincil:** `TACHYONIC_GROWTH_REPRODUCED`, `FINITE_TIME_AMPLIFICATION_QUANTIFIED`,
`PARAMETRIC_RESONANCE_NOT_ESTABLISHED`, `INITIAL_AMPLITUDE_NOT_SPECIFIED`,
`QUANTUM_PRODUCTION_NOT_COMPUTABLE`, `BACKREACTION_NOT_COMPUTABLE`, `INSUFFICIENT_CANONICAL_INPUTS`.
**Koşullu:** `NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED`.
**Değişmeyenler:** Gate 5/6/9 NOT MET, Gate 8 PARTIAL, Stage-5 CLOSED, P01 NOT STARTED.
