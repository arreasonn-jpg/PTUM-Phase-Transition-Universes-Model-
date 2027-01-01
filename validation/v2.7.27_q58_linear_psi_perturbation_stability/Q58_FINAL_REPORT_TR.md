# PTUM — Q58: LİNEER ψ PERTÜRBASYONLARININ KLASİK KARARLILIĞI VE KUANTUM MOD DURUMU (v1.0)

**Paket:** `validation/v2.7.27_q58_linear_psi_perturbation_stability/`
**Şema:** `ptum.q58/v1.0`
**Kanonik kaynak:** `main.tex`, sha256 `0d326d5e…b887daa` (doğrulandı, değiştirilmedi)
**Test edilen kanonik nokta:** `λ_Φ = 0.02`, `m_ψ = 1e13 GeV`, `E_th = 1e16 GeV`,
`V_0 = 1e64 GeV⁴`, `λ_ψ = 0.1`
**Motor:** 21 mod + 8 analitik kontrol + 31 kabul kontrolü = **39/39 geçti**

## Kısa yanıt

ψ=0 alt-manifoldu eşik **üstünde** (Φ>Φ_c) lineer olarak **kararlı**, eşik **altında** (Φ<Φ_c)
lineer olarak **kararsızdır**. Kanonik arka plan Φ_c'yi **zorunlu olarak** geçer (tek işaret
değişimi), dolayısıyla "ψ=0 kararlıdır" iddiası kanonik parametrelerde **doğrulanmadı**.
Tachyonic büyüme **nicelleştirildi** (yerel maksimum `163.67 e-kat⁻¹`). Kuantum parçacık üretimi,
renormalize enerji ve geri tepme **hesaplanamaz**; sebepleri tek tek yazılmıştır.

```
LINEAR_INSTABILITY_FOUND
QUANTUM_PRODUCTION_NOT_COMPUTABLE
BACKREACTION_NOT_COMPUTABLE
INSUFFICIENT_CANONICAL_INPUTS
```

---

## 1. Yürütülen adımlar (S0–S12)

| Bölüm | İçerik | Kanıt |
|---|---|---|
| S0 | Köken: repo, dal, HEAD, `main.tex` sha, **13 manifest / 351 dosya** doğrulaması | `Q58_PROVENANCE` |
| S1 | Kanonik potansiyel, türevler, `c`, `m_eff²`, boyutlar, iki türetme | `Q58_CANONICAL_MODEL`, `Q58_DERIVATION` |
| S2 | Varyasyonel kontrol, `X=a^{3/2}δψ`, `Ω²`, Wronskian | `Q58_DERIVATION` |
| S3 | Bağımsız kanonik arka plan + kanonik kaynakla karşılaştırma | `Q58_BACKGROUND` |
| S4 | `m_eff²(t)` işaret geçmişi, `ω_k²` bölgeleri, modülasyon | `Q58_STABILITY` |
| S5 | C1–C8 analitik kontroller | `Q58_CONTROLS` |
| S6 | Hubble bastırması, büyüme hızı tablosu | `Q58_STABILITY` |
| S7 | 21 κ için mod çözümü, adiyabatiklik, Wronskian, kabul | `Q58_MODES` |
| S8 | Vakum, `n_k` tablosu, UV davranışı | `Q58_QUANTUM_STATUS` |
| S9 | Geri tepme 5 koşul | `Q58_BACKREACTION` |
| S10 | Q57.1 tutarlılığı (salt okunur referans) | `Q58_Q571_CONSISTENCY` |
| S11 | Girdi envanteri (16 satır, 6 kategori) | `Q58_INPUT_INVENTORY` |
| S12 | Kanıt defteri (22 iddia), kararlar, Gate etkisi, Q59 boşlukları | `Q58_CLAIM_LEDGER`, `Q58_DECISION` |

## 2. Sorulara verilen yanıtlar

### 2.1 ψ=0'ın lineer klasik kararlılığı gösterildi mi? → **HAYIR**

ψ=0 eşik üstünde kararlıdır (`m_eff²>0`; κ=1000 için tanısal formal `|β|² = 4.31e−04`, kısa pencere
içinde ölçülebilir uyarılma yok — bu değer **parçacık sayısı değildir**). Ancak eşik altında
`m_eff²<0` olur ve ψ=0 **lineer olarak kararsızdır**. Kanonik arka planda geçiş zorunlu olduğu için
"ψ=0 kararlıdır" iddiası **doğrulanmadı**.

### 2.2 Tachyonic büyüme var mı? → **EVET**

Eşikte `|m_eff|/H = 0.71` (`|m_eff|/μ = 1.97`) iken 3 e-kat sonra `|m_eff|/H = 274.6`. κ ≤ 100
bandında yerel büyüme hızı **`163.67 e-kat⁻¹`** değerine ulaşır (κ=1 için son e-kat hızı `40.48`).
Büyüme, eşik geçişinden ≈1 e-kat sonra baskın hale gelir.

### 2.3 Parametrik rezonans var mı? → **YAPISAL OLARAK EVET, BANT AYRIŞTIRILAMADI**

Eşik sonrası `m_eff²(t)` derinliği `0.9231`, `m_ψ/m_Φ = 1.2175`, 102 salınım: modülasyon
**adiyabatik değildir** (`nonadiabaticity_max = 15.99`). Hızlı büyüme sonrası lineer rejim yalnızca
`≈0.10` e-kat sürdüğü için Floquet bantları **sayısal olarak ayrıştıramaz**.

### 2.4 Fiziksel başlangıç vakumu kanonik kaynakta tanımlı mı? → **KISMEN**

Form (`main.tex:744-756`) ve normalizasyon (`XẊ*−ẊX* = i`) **tanımlı**; başlangıç zamanı `t_i` ve
kabul eşikleri **sayısal seçim**. Durum: `CANONICAL_DEFINED_UP_TO_NUMERICAL_THRESHOLDS`.
Sonlu zamanlı arka planda vakum seçimi **tek değildir**.

### 2.5 Parçacık üretimi hesaplanabildi mi? → **HAYIR**

21 modun **hiçbirinde** dört kabul koşulu birlikte sağlanmıyor:

| Neden | Mod sayısı |
|---|---|
| `Ω_f² ≤ 0` — adiyabatik parçacık basisi yok | **19** |
| Ölçülen pencere < 0.5 e-kat — `|β|²` ilk koşul kalıntısı | **2** (κ=300, 1000) |
| Son andaki adiyabatiklik ≥ 0.1 | 0 |
| Wronskian drifti ölçülemedi | 0 |

`n_defined = 0`, `n_undefined = 21`; `n_k = null`. Formal `|β|²` aralığı
`4.31e−04 … 7.94e−02` yalnızca **tanısaldır**.

### 2.6 Renormalize kuantum enerji yoğunluğu hesaplanabildi mi? → **HAYIR**

UV davranışı `~Λ^{4.00}` olarak ölçüldü; **çıkarma şeması yok**. Q48–Q55 renormalizasyon girdileri
tamamlanmış gibi **sunulmadı**.

### 2.7 Geri tepme hesaplanabildi mi? → **HAYIR (0/5 koşul)**

`BACKREACTION_NOT_COMPUTABLE`. Detay: `Q58_BACKREACTION_STATUS_TR.md`.

### 2.8 ψ→SM aktarım hızı hesaplanabildi mi? → **HAYIR**

`Λ`, `g_ψH`, `C_f` kanonik kaynakta **yok** (`NOT_SPECIFIED_IN_CANONICAL_SOURCE`).

### 2.9 Q58 neyi doğruladı, neyi koşullu bıraktı?

- **DOĞRULANAN:** mod denkleminin iki bağımsız türetmesi (`3.17e−07`), `m_eff²(t)` yapısı ve tek
  işaret geçişi, ψ=0'ın eşik altında kararsızlığı, kanonik arka planın **birebir** yeniden üretimi
  (`V/V0`, `K/V0`, `ε_H`, `3H_c/2μ`), Wronskian normalizasyonu.
- **KOŞULLU:** parametrik karakter, büyüme hızları (`r_start` ve pencere seçimine bağlı; yayılım
  ≤ %5), adiyabatik modlarda tanısal `n_k`.
- **HESAPLANAMAYAN:** büyüyen bantta `n_k`, renormalize enerji, geri tepme, ψ→SM.

### 2.10 Q59 için kalan boşluklar

`Q58_LIMITATIONS_TR.md` §4 — beş madde (ψ renormalizasyon şeması, nonlineer/3B evrim, ψ→SM
bağlaşımları, metrik pertürbasyonları üzerinden `Φ–ψ`, sonlu zamanlı vakum seçimi).

## 3. Kontroller

### 3.1 Analitik kontroller (C1–C8) — **8/8**

| Kontrol | Konu | Göreli hata |
|---|---|---|
| C1 | kanonik EOM artığı (yüksek hassasiyet) | `1.83e−15` |
| C2 | de Sitter Bessel fonksiyonu karşılaştırması | `4.07e−11` |
| C3 | tachyonic analitik çözüm | `1.71e−15` |
| C4 | sıfır kaynak (serbest çözüm) | `0` |
| C5 | Wronskian korunumu | `0` |
| C6 | büyük `k` (κ=10⁴) adiyabatik limit — `|β|²<1e−5` | `3.63e−06` |
| C7 | integratör karşılaştırması (DOP853/RK45/LSODA) | `2.09e−11` |
| C8 | tolerans/zaman çözünürlüğü yakınsaması | `5.05e−11` |

### 3.2 Kabul kontrolleri (N1–N40) — **31/31**

41 kontrol tanımlıdır; `N40` manifest doğrulaması manifest üretiminden sonra çalışır. Özet:
`Q58_MAIN.checks` (39 geçti, 0 başarısız; `all_passed = true`).

## 4. Değişmeyen dış durumlar

| Öğe | Durum |
|---|---|
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED** |
| Yeni kampanya (3B / Stage-5 / kuantum seed) | **başlatılmadı** |
| QFA | **QFA_RESULT_UNCHANGED** |
| Q57 / Q57.1 dosyaları | **değiştirilmedi** |
| Q47–Q55 / QFA dosyaları | **değiştirilmedi** (351 dosya, 0 uyuşmazlık) |
| PR #36 / PR #37 | **OPEN** / **DRAFT** (birleştirilmedi) |

## 5. Kapsam uyarısı

> Bu paket yalnızca ψ=0 arka planı etrafındaki **lineer** modları inceler. Sonuçlar tüm parametre
> uzayında değil, **test edilen kanonik nokta** için geçerlidir
> (`λ_Φ=0.02`, `m_ψ=1e13 GeV`, `E_th=1e16 GeV`, `V_0=1e64 GeV⁴`).

## 6. Neyin iddia **edilmediği**

- kuartik rejimin (`w=1/3`) elde edildiği;
- kuantum parçacık üretiminin hesaplandığı;
- geri tepmenin hesaplandığı;
- ψ→SM aktarım hızının hesaplandığı;
- Gate 5/6/9'un MET olduğu veya Stage-5'in açıldığı;
- yeni bir simülasyon kampanyasının başlatıldığı.

## 7. Belge haritası

| Belge | İçerik |
|---|---|
| `README.md` | Paket özeti, çalıştırma, dosya yapısı, başlıca sayılar |
| `Q58_DERIVATION_TR.md` | İki bağımsız türetme, kanonik değişken, Wronskian, kabul kuralı |
| `Q58_STABILITY_ANALYSIS_TR.md` | Arka plan, `m_eff²(t)`, Hubble bastırması, κ taraması, duyarlılık |
| `Q58_QUANTUM_MODE_STATUS_TR.md` | Vakum, `n_k` kuralı, mod mod durum, UV davranışı |
| `Q58_BACKREACTION_STATUS_TR.md` | Geri tepme: 5 koşul, 0/5, doğru ifade biçimleri |
| `Q58_CANONICAL_INPUT_INVENTORY_TR.md` | 16 satırlık girdi envanteri, eksik parametreler |
| `Q58_LIMITATIONS_TR.md` | Sınırlamalar, düzeltilen hatalar, yanlış okuma tuzakları, Q59 |
| `tests/…q58….py` | Paket testleri (motor + `null` politikası + kanıt tutarlılığı) |
