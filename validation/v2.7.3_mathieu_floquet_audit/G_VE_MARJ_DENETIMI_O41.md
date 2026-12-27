# O4.1 §4 — `G` Denetimi ve 39 e-Kat Marjının Yeniden Hesabı

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**JSON:** `O41_G_AUDIT.json` (45 satır, tam tablo)
**Etiket:** `G` üst sınırı `ANALYTICALLY_DERIVED`; marj `ANALYTICALLY_DERIVED`; gereksinim hesabı `NUMERICALLY_SUPPORTED_ONLY`; aşırı-sönümlü köşede yeterlilik `UNRESOLVED`

Bu belge §4'ün altı sorusunu ayrı ayrı yanıtlar: (1) `λ_max` hangi operatörün büyüme üssüdür; (2) `T`'nin fiziksel aralığı ve birimi nedir; (3) `G` boyutsuz mu; (4) 1.44–141.8 satırları nereden geliyor; (5) 5 e-kat gereksiniminin matematiksel kaynağı nedir; (6) 39 e-kat marjı hangi iki adlandırılmış niceliğin farkıdır.

---

## 1. `λ_max` hangi operatörün üssüdür?

`λ_max`, ψ-blok Jacobian'ının en büyük özdeğeridir:

```
J_ψ = ∂(ψ̇, ψ̈)/∂(ψ, ψ̇) = [[0, 1], [−m_eff², −3H]]        (ψ_b = 0'da, tam)
λ±  = ½(−3H ± √(9H² − 4m_eff²))
λ_max = λ+ = ½(−3H + √(9H² + 4|m_eff²|))   ,  değerlendirme noktası m_eff² = −m_ψ²
```

Üç eşdeğer okuma, üçü de doğru:

1. dondurulmuş lineer sistemin en büyük özdeğeri (yerel büyüme hızı);
2. `L = d²/dt² + 3H d/dt + m_eff²` operatörünün `m_eff²` sabitken Floquet üssü;
3. `ψ̈ + 3Hψ̇ − m_ψ²ψ = 0` denkleminin büyüyen modunun üssü.

**Ne değildir:** bir enerji değildir, bir enerji aktarım hızı değildir, bir "pompa gücü" değildir. Bir yükselteç üssüdür. Sıfır tohumda yükselteç ne kadar güçlü olursa olsun çıkış sıfırdır.

---

## 2. `T` nedir?

`T`, P01'in fiziksel zaman aralığıdır:

```
T = t_span / μ ,   t_span = [0, 20] (kodun τ değişkeni),   μ = √|m_eff²(0.99Φ_c)| = 0.1411 m_ψ
```

**Birim: GeV⁻¹.** Sayısal olarak `T ∈ [1.4178e-13, 1.4178e-9] GeV⁻¹` (m_ψ'ye göre 4 mertebe). Saniyeye çevrim (yalnızca bilgi amaçlı, hiçbir hesapta kullanılmadı): `T·6.582e-25 ∈ [9.33e-38, 9.33e-34]` s.

`μ`'nün `m_ψ` değil `0.1411 m_ψ` olması önemlidir: `T ∝ 1/μ` olduğu için pencere, `m_ψ`'ye göre ifade edildiğinde 7 kat uzundur. **Bu, §5'teki C1 düzeltmesinin ikinci kaynağıdır.**

---

## 3. `G` boyutsuz mu?

```
G = λ_max [GeV] × T [GeV⁻¹] = boyutsuz (e-kat)
```

Doğrulama: `E_th` ve `Φ_c` üzerinden `m_ψ` GeV'dir; `H` GeV'dir; `m_Φ² = 2λ_φV₀/M_Pl²` (GeV²) GeV²'dir. `λ_max·T` çarpımında GeV sadeleşir. `G`'nin 1.44–141.8 aralığı bir enerji aralığı **değil**, bir e-kat aralığıdır.

---

## 4. 1.44–141.8 satırları nereden geliyor?

`G = λ_max·T`; `λ_max` ve `T` iki bağımsız eksende değişir:

| V₀ | m_ψ | `H` (GeV) | `m_ψ/H` | rejim | `λ_max/H` | `T` (GeV⁻¹) | `G` |
|---|---|---|---|---|---|---|---|
| 1e55 | 1e15 | 1.041e8 | 9.609e6 | derin underdamped | 9.609e6 | 1.418e-13 | **141.776** (max) |
| 1e58 | 1e11 | 3.291e9 | 30.39 | underdamped | 28.92 | 1.418e-9 | 134.950 |
| 1e63 | 1e13 | 1.041e12 | 9.609 | geçiş | 8.225 | 1.418e-11 | 121.361 |
| 1e64 | 1e13 | 3.291e12 | 3.039 | geçiş / sönümlü | 1.889 | 1.418e-11 | 88.123 |
| 1e61 | 1e11 | 1.041e11 | 0.961 | aşırı-sönümlü | 0.2814 | 1.418e-9 | 41.517 |
| 1e64 | 1e11 | 3.291e12 | 0.0304 | derin aşırı-sönümlü | 3.077e-4 | 1.418e-9 | **1.436** (min) |

`G = (λ_max/H)×(H·T)` ayrıştırması aralığı açıklar: `H·T ∈ 1.47e-5 … 4.67` (V₀'ya bağlı, 5.5 mertebe) ve `λ_max/H ∈ 3.1e-4 … 9.6e6` (11 mertebe). `G`'nin yalnızca 2 mertebe yayılması, bu iki geniş eksenin **ters yönde** hareket etmesinin sonucudur (`V₀` büyürken `H` büyür ama `m_ψ/H` küçülür).

- `G_min = 1.4359` satırı: `V₀ = 1e64, m_ψ = 1e11` (üç `λ_ψ` için de aynı — `λ_ψ` `G`'ye girmez). Burada `m_ψ/H = 0.0304`, yani kütle Hubble'dan 33 kat küçük; `λ_max = m²/(3H) = 1.013e9 GeV` rejiminde ve `G = 1.44`.
- `G_max = 141.776` satırı: `V₀ = 1e55, m_ψ = 1e15, λ_ψ = 0.01`. Burada tersi: `λ_max ≈ m_ψ` ve `T = 1.42e-13 GeV⁻¹`; çarpım 141.8.

45 noktanın tamamı `O41_G_AUDIT.json → rows`'ta tek tek listelenmiştir.

---

## 5. 5 e-kat gereksiniminin matematiksel kaynağı

Gereksinim, kuantum tabanının klasik havuzun altına düşmemesi koşulundan gelir. O4'ün yazdığı form:

```
ln(ψ_basin/ψ_floor),   ψ_floor = H/(2π),   ψ_basin = ψ_0 = 0.99Φ_c · (m_ψ/√λ_ψ)
```

O4 bunu `ψ_basin = m_ψ/√λ_ψ` (yani `Φ = 0`'daki havuz) alarak hesapladı ve "≤ 5" buldu:

```
ln(6.283·(m_ψ/H)/√λ_ψ) ≤ 5   (yanlış: 0.99·Φ_c çarpanı atlanmış)
```

**Düzeltme C1.** Kodun başlangıç koşulu `0.99Φ_c`'de, yani `ψ_0 = 0.1411·(m_ψ/√λ_ψ)`. Dolayısıyla gerçek oran `ψ_0/ψ_floor = 0.1411·6.283·(m_ψ/H)/√λ_ψ` ve ölçülen gereksinim:

| nicelik | değer |
|---|---|
| gereksinim, minimum (geçerli satır) | **0.9908** e-kat |
| gereksinim, maksimum (geçerli satır) | **18.2601** e-kat |
| O4'ün iddiası | ≤ 5 |
| geçerli satır sayısı | 38 / 45 |

7 satırda `ψ_floor > ψ_basin` olduğu için klasik kesme **geçersizdir** (`needed: null`, `classical_truncation_valid: false`): `(1e61, 1e11, 1.0)`, `(1e63, 1e11, {0.01, 0.1, 1.0})`, `(1e64, 1e11, {0.01, 0.1, 1.0})`. Bu satırlarda kuantum tabanı havuzdan büyüktür; klasik tedavi kendi kendini geçersiz kılar. **Bu satırlar için hiçbir marj raporlanmamıştır** (uydurulmamıştır).

---

## 6. 39 e-kat marjı hangi iki niceliğin farkıdır?

```
marj = G(λ_max·T) − ln(ψ_0/ψ_floor)
```

En dar satır (`V₀ = 1e61, m_ψ = 1e11, λ_ψ = 0.01`):

| nicelik | değer |
|---|---|
| `H_potential` | 1.0407e11 GeV |
| `H_exact_endpoint` (`√1.5·H_pot`) | 1.2746e11 GeV |
| `T` | 1.4178e-9 GeV⁻¹ |
| `λ_max/H` | 0.2814 |
| **`G = λ_max·T`** | **41.5167** |
| `ψ_basin = ψ_0` | 1.4107e11 GeV |
| `ψ_floor = H/2π` | 1.6563e10 GeV |
| `ψ_floor/ψ_basin` | 0.1174 |
| **gereksinim = ln(havuz/taban)** | **2.1421** |
| **marj** | **39.3746** |
| `G` (`H = √1.5 H_pot` ile) | 34.8388 (C3) |
| `G` (gerçekçi başlangıç `|m_eff|=0.1411m_ψ`) | 0.9018 (C2) |
| **gerçekçi marj** | **−1.2402** |

**İki 39'un ilişkisi:** O4 "G ≥ 39, gereksinim ≤ 5, dolayısıyla marj ≥ 39" yazmıştı. Doğru ilişki: `G ≥ 41.5` (bu satırda), gereksinim `2.14` (bu satırda), marj `39.37`. Sayıların yakınlığı **tesadüftür**; `G_min = 1.44` olan satırda marj hesaplanamaz (klasik kesme geçersiz), yani "G'nin en küçük olduğu yerde marj 39" gibi bir örtüşme yoktur.

---

## 7. Üst sınırın doğru yorumu

`G_bound = λ_max(m_ψ)·T`, `|m_eff(t)| ≤ m_ψ` noktasal eşitsizliği ve `λ_max`'ın `|m_eff|`'de monotonluğu üzerinden bir **üst sınırdır**.

**Kanıtladığı:** sönümün (Hubble sürtünmesinin) gereken büyümeyi *engellemediği*; `G_bound > gereksinim` olduğu sürece "pencere çok kısa" veya "sürtünme çok güçlü" itirazı düşer.

**Kanıtlamadığı:**

1. **Yörüngenin bu büyümeyi gerçekten elde ettiğini.** `λ_max` yalnızca `Φ = 0`'da (yani `|m_eff| = m_ψ`) alınır; koşu `Φ = 0.99Φ_c`'de başlar. Üç satırda başlangıç üssüyle marj negatiftir (C2).
2. **Genliğin ne olduğunu.** Doyum, derinleşen kuyu ve geri-tepki kapalı-form dışıdır.
3. **Enerji transferi hakkında hiçbir şeyi.** Bkz. §8.

---

## 8. Büyüme üssü ≠ enerji transferi

```
büyüme üssü:  G = ∫γ dt            (bir amplifikatör kazancı; boyutsuz)
transfer:     Δρ_ψ = ρ_ψ(t_f) − ρ_ψ(t_i)   (GeV⁴; tohum ister)
```

İlişki: `Δρ_ψ ≈ ρ_ψ(0)·(e^{2G} − 1)` — **ancak** `ρ_ψ(0) = 0` ise `Δρ_ψ ≡ 0`, `G` ne olursa olsun. Sıfır tohum kolunda transfer **tanım gereği** sıfırdır ve bu bir tahmin değil özdeşliktir. Bu yüzden:

> "Pompa sınırı aşılmıyor" cümlesi, "pompa enerji aktarıyor" anlamına **gelmez**. O4.1 boyunca hiçbir yerde `G > 5` bir transfer kanıtı olarak kullanılmamıştır.

Üst sınır ayrıca `|V_min| = m_ψ⁴/(4λ_ψ)` ile de sınırlıdır; bu, ψ sektörünün taşıyabileceği maksimum enerjidir (O4'ün transfer tavanı 1.3e-19 … 1.3e8 — `λ_ψ`'ye ve `m_ψ`'ye göre).

---

## 9. `H` konvansiyonu (C3)

O4 `H`'yi yalnız potansiyelden aldı. Kod, eşik konvansiyonunu **tam ε_H=1 uç noktası** olarak beyan eder:

```
H_pot  = √(V_eff(Φ_c)/3M_Pl²)
H_end  = √1.5 · H_pot = 1.2247 · H_pot
```

Etkisi:

| rejim | `G` üzerindeki bağıl etki |
|---|---|
| `m_ψ/H ≳ 3` (underdamped) | ≲ 1 % |
| aşırı-sönümlü köşe (`λ ∝ 1/H`) | **%16.1** (en dar satır: 41.52 → 34.84) |

**Neden önemli:** daha büyük `H` daha fazla sönüm demektir; konvansiyon `G`'yi tam olarak marjın en ince olduğu yerde **düşürür**. Yani C3, C2'yi iyileştirmez, kötüleştirir. Bu nedenle rapor `H_pot`'u ana hesap olarak korumuş, `H_end` etkisini ayrıca raporlamış ve marjın `H`-konvansiyonuna duyarlı olduğunu açıkça yazmıştır.

---

## 10. Aşırı-sönümlü köşe: `UNRESOLVED`

Üç satırda (`m_ψ/H ≤ 3.04`) gerçekçi başlangıç üssü yetersizdir:

| V₀ | m_ψ | λ_ψ | m_ψ/H | G_bound | G_realistic | gereken | marj (üst) | marj (gerçekçi) |
|---|---|---|---|---|---|---|---|---|
| 1e61 | 1e11 | 0.01 | 0.961 | 41.517 | 0.902 | 2.142 | +39.375 | **−1.240** |
| 1e61 | 1e11 | 0.1 | 0.961 | 41.517 | 0.902 | 0.991 | +40.526 | **−0.089** |
| 1e64 | 1e13 | 0.01 | 3.039 | 88.123 | 2.802 | 3.293 | +84.829 | **−0.492** |

**Neden kapatılamıyor:** gerçek marj `Φ(t)`'nin ne kadar hızlı yuvarlandığına bağlıdır; `|m_eff|`, `Φ: 0.99Φ_c → 0` boyunca 7 kat büyür. Bu, P01 yörüngesinin entegrasyonunu gerektirir; **bu görevde kampanya yasaktır**. Bu yüzden kalem tahminle doldurulmamış, `UNRESOLVED` olarak kaydedilmiştir (`O41_LABELS.json → pump_sufficiency_overdamped_corner`).

Dikkat: bu satırlar aynı zamanda klasik kesmenin *sınırda* geçerli olduğu satırlardır (`floor/basin = 0.117, 0.371, 0.301`). Yani o köşede hem klasik tedavi hem pompa yeterliliği marjinaldir; ikisi de "kanıtlandı" olarak yazılamaz.

---

## 11. Etiketler

| Alt-sonuç | Etiket |
|---|---|
| `λ_max`'ın hangi operatörün üssü olduğu | `MATHEMATICALLY_PROVEN` |
| `T`'nin birimi ve boyutsuzluk | `MATHEMATICALLY_PROVEN` |
| `G = λ_maxT` üst sınırı | `ANALYTICALLY_DERIVED` |
| 45 satırın yeniden hesabı | `NUMERICALLY_SUPPORTED_ONLY` |
| gereksinim `0.99–18.26` (C1) | `NUMERICALLY_SUPPORTED_ONLY` |
| marj `39.3746` | `ANALYTICALLY_DERIVED` |
| `H`-konvansiyon duyarlılığı (C3) | `ANALYTICALLY_DERIVED` |
| aşırı-sönümlü köşede yeterlilik (C2) | `UNRESOLVED` |
| "üs ≠ transfer" ayrımı | `MATHEMATICALLY_PROVEN` |
