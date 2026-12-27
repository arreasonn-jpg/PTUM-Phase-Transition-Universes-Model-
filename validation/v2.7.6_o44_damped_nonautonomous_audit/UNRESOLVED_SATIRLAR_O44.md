# O4.4 — D: O4.3'ün Açık Bıraktığı Satırların Tek Tek Denetimi

**Kaynak:** `O44_ROWS.json` (21 satır: 5 birincil geometri × 3 `λ_ψ` + 2 tamamlayıcı geometri × 3 `λ_ψ`).
**Etiketler:** `RESOLVED_GROWTH | RESOLVED_NO_GROWTH | CONDITIONALLY_RESOLVED | UNRESOLVED | INVALID_BACKGROUND`.

---

## 0. Satırların kimliği — tahmin değil, kayıt

O4.3'ün "çözülmemiş" bıraktığı satırlar, `O43_MATHIEU.json → damping_and_validity.rows_beyond_10pct`
alanında **sönüm düzeltme oranı %10'u aşan beş geometri** olarak kayıtlıdır:

| # | `V₀` (GeV⁴) | `m_ψ` (GeV) | O4.3 Mathieu `A` | sönüm oranı `κ = 1.5H/γ` |
|---|---|---|---|---|
| G1 | `1e61` | `1e11` | 0.5499 | 2.216 |
| G2 | `1e63` | `1e11` | 0.0550 | 21.864 |
| G3 | `1e63` | `1e13` | 5.4987 | 0.2358 |
| G4 | `1e64` | `1e11` | 0.01739 | 69.129 |
| G5 | `1e64` | `1e13` | 1.7389 | 0.7263 |

Tamamlayıcı iki geometri (Mathieu eşlemesi yalnızca adyabatik limitte var):
**S1** = `(1e55, 1e15)`, **S2** = `(1e58, 1e15)`.

> **Not.** O4.3'ün `O43_CLAIMS.json` dosyasında etiketi `UNRESOLVED` olan **iddialar** `E1` ve `E2`'dir; bunlar
> satır değil, ifadelerdir ve §5'te ayrıca ele alınır. Satır düzeyindeki açık dosya yukarıdaki beş geometridir;
> O4.4 ikisini de kapsar.

## 1. Ortak nicelikler ve sözleşmeler

| Nicelik | Tanım | Not |
|---|---|---|
| `T` | `20/μ_scale`, `μ_scale = √(m_ψ²(1−0.99²)) = 0.14107 m_ψ` | O4.2 sözleşmesi; karşılaştırılabilirlik için korundu |
| `ψ₀` | `√(m_ψ²(1−0.99²)/λ_ψ)` | O4.2 sözleşmesi |
| `floor` | `H_pot/(2π)`, `H_pot = √(V_c/3M_Pl²)` | kuantum tabanı |
| `req` | `ln(ψ₀/floor)` | O4.2 "anlamlılık" gerekliliği |
| `G_nl` | `ln(ψ_min/ψ₀) = ln(1/0.14107) = 1.96` | **yeni**: waterfall eşiği |
| `G_upper_rigorous` | `min_{κ₀ sabit} ∫μ(κ₀,H(t),m²(t))dt` | kesin üst sınır |
| `G_lower_sturm` | `κ_minΔτ − 1.5∫H dt − ln2` | kesin alt sınır (tek negatif aralık, %1 pay) |
| `G_exact` | temel matris `σ_max` / genlik (iki bağımsız sayısal yol) | tam sonlu zamanlı |

**Sözleşme uyuşmazlığı (açıkça kayıtlı).** `ψ₀`, `T`, `req` **ρ = 0.99** genliğiyle tanımlıdır; oysa ön-kayıtlı
başlangıç koşulu `Φ₀ = 1.01Φ_c`'dir (genlik oranı `ρ = 1.01`). O4.4 arka plan izini ön-kayıtlı koşulla
kurar, kapı niceliklerini ise O4.2 sözleşmesiyle hesaplar. Bu, O4.3'te belgelenen `V_c`/`H` sözleşme
uyuşmazlığının bir benzeridir ve **düzeltilmemiş, yalnızca kaydedilmiştir** (eski kanıta geri dokunulmadı).

## 2. Birincil beş geometri — tek tek

### G1 — `V₀ = 1e61`, `m_ψ = 1e11` (sönüm oranı 2.22)

* **Ön-kayıtlı parametreler / BK:** `Φ₀ = 1.01Φ_c`, `Φ̇₀ = 0`; `T = 1.418e−9 GeV⁻¹` (58.6 arka plan periyodu);
  `H(0) = 1.041e11`, `H(T)/H(0) = 4.45e−3`; tachyon görev oranı (pencere) **0.9995**.
* **O4.3'te yetersiz kalan varsayım:** büyüme, **sabit** `H = H_pot` ve Mathieu `A = 0.5499` ile hesaplanmıştı;
  sönüm düzeltmesi `%222` olarak ölçülmüş ama üstel bir düzeltme olarak uygulanmamıştı → satır "açık" kaldı.
* **Sönümün etkisi:** sabit-`H` kapısı `G = 41.52` verir; zamanla değişen `H` ile kesin hesap `G_exact = 136.33`.
  Yani sönüm başlangıçta üssü kısar (ilk ~`1/H` içinde) ama pencere boyunca `H` üç mertebeden fazla düştüğü
  için sönüm **geçicidir** ve toplam üs `G_undamped = 141.43`'e yaklaşır.
* **Zamana bağlı katsayıların etkisi:** `∫γ dt` (noktasal) `= 136.99`; `Ω² < 0` kesri `1.000`. Tachyon
  pencere boyunca açıktır (alan `|Φ| < Φ_c` bölgesine yerleşir).
* **Sonlu zamanlı sınırlar:** `G_lower_sturm = 86.00`, `G_upper_rigorous = 136.99`, `G_exact = 136.33`
  (iki yol uyumlu, sınır ihlal edilmemiş).
* **Enerji aktarımı:** `Q` işareti = `sign(ṁ²)`; iniş fazında `ṁ² < 0` → enerji **ψ'den dışarı**. Tam pencerede
  `ṁ² > 0` kesri `0.45`, yani seküler net aktarım yok; genlik büyümesi aktarım değildir.
* **Eksik varsayım/kanıt:** ψ'nin arka plana geri tepkisi ve `U_int` teriminin `Φ` üzerindeki etkisi
  denetlenmedi; ayrıca üs `G_nl = 1.96`'yı çok aştığı için doğrusal teori yalnızca **waterfall minimumuna
  kadar** konuşabilir.
* **Karar:** `λ_ψ = 0.01, 0.1` → **`RESOLVED_GROWTH`**; `λ_ψ = 1` → **`INVALID_BACKGROUND`**
  (`ψ₀/floor = 0.852 < 1`: tohum kuantum tabanının altında).

### G2 — `V₀ = 1e63`, `m_ψ = 1e11` (sönüm oranı 21.9)

* **Parametreler:** `T = 1.418e−9` (586 periyot), `H(0) = 1.041e12`, `H(T)/H(0) = 4.47e−4`, duty `0.9998`.
* **O4.3'teki varsayım:** sabit `H` ile `G = 4.54` (kapı); bu satır "aşırı sönümlü" diye açık bırakılmıştı.
* **Sönümün etkisi:** sabit-`H` kapısı `4.54`, kesin hesap `136.18`. Aradaki fark tamamen `H`'nin pencere
  içinde 3.35 mertebe düşmesinden gelir.
* **Zamana bağlı etki:** `∫γ dt = 136.76`; `Ω²<0` kesri `0.996`.
* **Sınırlar:** `50.55 ≤ G ≤ 136.76`, `G_exact = 136.18`.
* **Enerji:** G1 ile aynı yapı; seküler aktarım yok.
* **Eksik varsayım:** hiçbir büyüme iddiası yapılamaz çünkü tohum normalizasyonu geçersiz.
* **Karar:** üç `λ_ψ` için de **`INVALID_BACKGROUND`** — sebep `ψ₀/floor = 0.852 / 0.269 / 0.0852 < 1`
  (`seed_below_quantum_floor`). **Not:** geçersizlik büyüme üssüyle ilgili değildir; operatörün üssü
  `136`'dır ama klasik tohum kuantum tabanının altındadır, yani klasik hesap bu satırda anlamsızdır.

### G3 — `V₀ = 1e63`, `m_ψ = 1e13` (sönüm oranı 0.236)

* **Parametreler:** `T = 1.418e−11` (5.86 periyot), `H(0) = 1.041e12`, `H(T)/H(0) = 4.32e−2`, duty `0.996`.
* **O4.3'teki varsayım:** sönüm düzeltmesi `%23.6` olarak ölçülmüş, "küçük" sayılıp üstel olarak
  uygulanmamıştı.
* **Sönümün etkisi:** kapı `121.36` → kesin `134.35` (sönüm üssü *azaltır*, ama `H`'nin düşmesi telafi eder).
  `G_undamped = 138.35`.
* **Zamana bağlı etki:** `∫γ = 136.04`, `Ω²<0` kesri `1.000`, `ε_adiab = 1.72` (adyabatik okuma geçersiz).
* **Sınırlar:** `G_lower_sturm = 5.59`, `G_upper = 136.04`, `G_exact = 134.35`.
* **Enerji:** seküler net aktarım yok; `Q` işareti iniş fazında negatif.
* **Eksik varsayım:** geri tepki yok; `G_nl = 1.96` eşiği `G_lower = 5.59` ile aşıldığı için "waterfall
  minimumuna ulaşılır" ifadesi **alt sınırdan** çıkar.
* **Karar:** `req = 4.445 / 3.293 / 2.142` ve `G_lower = 5.59` → üç `λ_ψ` için de **`RESOLVED_GROWTH`**.

### G4 — `V₀ = 1e64`, `m_ψ = 1e11` (sönüm oranı 69.1)

* **Parametreler:** `T = 1.418e−9` (1853 periyot), `H(0) = 3.291e12`, `H(T)/H(0) = 1.41e−4`, duty `0.9998`.
* **O4.3'teki varsayım:** en aşırı sönümlü satır (`κ = 69`); "büyüme bastırılmış olabilir" diye açık bırakıldı.
* **Sönümün etkisi:** kapı `1.44` (!) — sabit `H` varsayımı bu satırda büyümeyi neredeyse tamamen siler.
  Zamanla değişen `H` ile kesin sonuç `136.15`.
* **Zamana bağlı etki:** `∫γ = 136.72`, `Ω²<0` kesri `0.997`.
* **Sınırlar:** `50.55 ≤ G ≤ 136.72`.
* **Enerji:** seküler aktarım yok.
* **Eksik varsayım:** tohum geçersiz.
* **Karar:** üç `λ_ψ` için de **`INVALID_BACKGROUND`** (`ψ₀/floor = 0.269 / 0.0852 / 0.0269`).

### G5 — `V₀ = 1e64`, `m_ψ = 1e13` (sönüm oranı 0.726)

* **Parametreler:** `T = 1.418e−11` (18.5 periyot), `H(0) = 3.291e12`, `H(T)/H(0) = 1.39e−2`, duty `0.9985`.
* **Sönümün etkisi:** kapı `88.12` → kesin `136.08`; `G_undamped = 140.68`.
* **Sınırlar:** `G_lower_sturm = 61.88`, `G_upper = 137.00`, `G_exact = 136.08`; `req = 3.293 / 2.142 / 0.991`.
* **Enerji:** seküler aktarım yok; aktarım iniş fazında dışa.
* **Karar:** üç `λ_ψ` için de **`RESOLVED_GROWTH`**.

## 3. Tamamlayıcı iki geometri

### S1 — `(1e55, 1e15)`, S2 — `(1e58, 1e15)`

* **Pencere periyoda göre çok kısa:** `T/periyot = 3e−5` ve `2e−4`; tachyon görev oranı **0** — alan hâlâ
  `|Φ| > Φ_c` (kararlı dal) bölgesindedir, pencere içinde hiç tachyon açılmaz.
* **Sınırlar:** `G_upper = 1.06`, `G_exact = −1.16` (genlik **azalır**), `G_lower` yok (negatif aralık yok).
* **Kapı değeri:** `141.78` — "tachyon her zaman açık" varsayımının ürünü. Gerçek üs `−1.16`.
  **Aradaki fark 143 e-kat**: bu, O4.2 kapısının en büyük tek hatasıdır.
* **Karar:** S1'in üç satırı ve S2'nin `λ_ψ = 0.01, 0.1` satırları → **`INVALID_BACKGROUND`**
  (`|V_min|/ρ_Φ = 5.1e4 … 5.1e0 ≥ 1`: waterfall enerjisi Φ sektörünün enerji yoğunluğunu aşar, tek-alan arka
  planı bu sonucu taşıyamaz). S2'nin `λ_ψ = 1` satırı (`|V_min|/ρ_Φ = 0.514 < 1`) →
  **`RESOLVED_NO_GROWTH`** (`1.06 < req = 12.50`).

## 4. Özet tablo ve kararlar

| Geometri | `λ_ψ` | `req` | `G_gate` | `G_upper` | `G_lower` | `G_exact` | `G_nl` | Karar |
|---|---|---|---|---|---|---|---|---|
| G1 `(1e61,1e11)` | 0.01 | 2.142 | 41.52 | 136.99 | **86.00** | 136.33 | 1.96 | `RESOLVED_GROWTH` |
| G1 | 0.1 | 0.991 | 41.52 | 136.99 | **86.00** | 136.33 | 1.96 | `RESOLVED_GROWTH` |
| G1 | 1 | — | 41.52 | 136.99 | 86.00 | 136.33 | 1.96 | `INVALID_BACKGROUND` |
| G2 `(1e63,1e11)` | 0.01/0.1/1 | — | 4.54 | 136.76 | 59.31 | 136.18 | 1.96 | `INVALID_BACKGROUND` ×3 |
| G3 `(1e63,1e13)` | 0.01 | 4.445 | 121.36 | 136.04 | **5.59** | 134.35 | 1.96 | `RESOLVED_GROWTH` |
| G3 | 0.1 | 3.293 | 121.36 | 136.04 | **5.59** | 134.35 | 1.96 | `RESOLVED_GROWTH` |
| G3 | 1 | 2.142 | 121.36 | 136.04 | **5.59** | 134.35 | 1.96 | `RESOLVED_GROWTH` |
| G4 `(1e64,1e11)` | 0.01/0.1/1 | — | 1.44 | 136.72 | 50.55 | 136.15 | 1.96 | `INVALID_BACKGROUND` ×3 |
| G5 `(1e64,1e13)` | 0.01 | 3.293 | 88.12 | 137.00 | **61.88** | 136.08 | 1.96 | `RESOLVED_GROWTH` |
| G5 | 0.1 | 2.142 | 88.12 | 137.00 | **61.88** | 136.08 | 1.96 | `RESOLVED_GROWTH` |
| G5 | 1 | 0.991 | 88.12 | 137.00 | **61.88** | 136.08 | 1.96 | `RESOLVED_GROWTH` |
| S1 `(1e55,1e15)` | 0.01/0.1/1 | 18.26/17.11/15.96 | 141.78 | 1.06 | — | −1.16 | 1.96 | `INVALID_BACKGROUND` ×3 |
| S2 `(1e58,1e15)` | 0.01/0.1 | 14.81/13.66 | 141.78 | 1.06 | — | −1.16 | 1.96 | `INVALID_BACKGROUND` ×2 |
| S2 | 1 | 12.504 | 141.78 | 1.06 | — | −1.16 | 1.96 | `RESOLVED_NO_GROWTH` |

**Sayım (21 satır):** `RESOLVED_GROWTH` **8**, `RESOLVED_NO_GROWTH` **1**, `CONDITIONALLY_RESOLVED` **0**,
`UNRESOLVED` **0**, `INVALID_BACKGROUND` **12**.

## 5. O4.4'ün kendi kriter değerlendirmesi (yapısal bulgu)

`O44_ROWS.json → criterion_assessment`:

* 45 satırın **38**'i sınıfsal olarak geçerli, **7**'si geçersiz.
* `T = 20/μ_scale` olduğu için `m_ψT = 141.776` **her satırda aynıdır**; gereklilik `req` ise en fazla
  **18.260**'dır (en dar marj: `1e55/1e15/λ=0.01`, oran `7.8`).
* Dolayısıyla sabit-`H` kapısı geçerli hiçbir satırda `"insufficient"` **veremez**: `n_gate_says_insufficient = 0`.

> **Sonuç.** O4.2/O4.3 gerekliliği, tanımı gereği "büyüme yok" diyemez; 45 satırlık sınıflandırma aslında
> "tachyon pencere içinde açık mı?" sorusunu ölçer. O4.4 bu nedenle O4.2 sayılarını **yeniden sınıflandırmaz**,
> fakat iki taraflı kesin sınırları ve **fiziksel** eşiği (`G_nl = ln(ψ_min/ψ₀) = 1.96`) ekler.

## 6. 15 geometrinin tamamı — bağlam tablosu (`CONTEXT_ONLY`)

`O44_ROWS.json → context_all_geometries` (temel matris hesaplanmadı, yalnızca sınırlar):

| `V₀` | `m_ψ` | pencere/periyot | duty | `H(T)/H(0)` | `G_gate` | `G_upper` | `G_lower` |
|---|---|---|---|---|---|---|---|
| 1e55 | 1e11 | 0.059 | 0.602 | 0.986 | 141.56 | 19.66 | −0.61 |
| 1e55 | 1e13 | 0.001 | 0.000 | 1.000 | 141.77 | 1.05 | — |
| 1e55 | 1e15 | 0.000 | 0.000 | 1.000 | 141.78 | 1.06 | — |
| 1e58 | 1e11 | 1.853 | 0.987 | 0.127 | 134.95 | 131.65 | 0.63 |
| 1e58 | 1e13 | 0.019 | 0.000 | 0.999 | 141.71 | 1.72 | — |
| 1e58 | 1e15 | 0.000 | 0.000 | 1.000 | 141.78 | 1.06 | — |
| 1e61 | 1e11 | 58.61 | 0.9995 | 4.45e−3 | 41.52 | 136.99 | 86.00 |
| 1e61 | 1e13 | 0.586 | 0.960 | 0.314 | 139.58 | 117.99 | 0.02 |
| 1e61 | 1e15 | 0.006 | 0.000 | 1.000 | 141.75 | 0.80 | — |
| 1e63 | 1e11 | 586.1 | 0.9998 | 4.47e−4 | 4.54 | 136.76 | 59.31 |
| 1e63 | 1e13 | 5.861 | 0.996 | 4.32e−2 | 121.36 | 136.04 | 5.59 |
| 1e63 | 1e15 | 0.059 | 0.602 | 0.986 | 141.56 | 19.66 | −0.61 |
| 1e64 | 1e11 | 1853 | 0.9998 | 1.41e−4 | 1.44 | 136.72 | 50.55 |
| 1e64 | 1e13 | 18.53 | 0.9985 | 1.39e−2 | 88.12 | 137.00 | 61.88 |
| 1e64 | 1e15 | 0.185 | 0.874 | 0.795 | 141.08 | 70.78 | −0.73 |

Bu tablo 8 geometri için `CONTEXT_ONLY`'dir (temel matris yok); bunlar "Kalanlar" bölümünde listelenmiştir.
Görünen yapı: büyüme kararı, pencerenin arka plan periyoduna oranıyla belirlenir — pencere periyottan
kısaysa tachyon açılmaz (`G ≈ 1`), pencere periyodu çok aşarsa `H` çöker ve sönüm geçici olur (`G ≈ 137`).

## 7. Varsayımlar ve geçerlilik

| Varsayım | Not |
|---|---|
| Tek-alan FRW arka planı (`ψ = 0`) | ψ geri tepkisi yok; `|V_min|/ρ_Φ` oranı geçerlilik koşulu olarak raporlandı |
| `H(t)`, `m²(t)` aynı ön-kayıtlı BK'dan | `Φ₀ = 1.01Φ_c`, `Φ̇₀ = 0`, tam sürtünmeli tam denklem |
| Doğrusal ψ | `|ψ| < ψ_min` (1.96 e-kat) |
| Homojen, bozunum kanalı yok | — |
| `G_lower` için hizalanmış tohum | `(ψ₀, 0)` → `χ₀>0`, `χ̇₀>0` |
| `κ_min` %1 pay | örnekleme güvenliği |

**Geçersiz arka plan koşulları (iki tanesi açıkça ayrıldı):**
1. `ψ₀ < H_pot/(2π)` → klasik tohum normalizasyonu geçersiz (7 satır: G1-λ1, G2×3, G4×3);
2. `|V_min| ≥ ρ_Φ` → waterfall enerjisi Φ sektörünü aşar, tek-alan arka planı sonucu taşıyamaz (S1×3, S2×2).

**Karşı örnek.** G4'te `G_exact = 136` olmasına rağmen satır geçersizdir: geçerlilik, üssün büyüklüğüyle
değil, tohumun kuantum tabanına göre normalize edilebilmesiyle ilgilidir. "Üs büyük ⇒ sonuç geçerli" çıkarımı
**yanlıştır**.

## 8. Sonuç

1. Beş birincil geometrinin **8 geçerli satırı** `RESOLVED_GROWTH` (kesin alt sınır `5.59 – 86.00`, gereklilik
   `0.991 – 4.445`); **7 satırı** `INVALID_BACKGROUND`.
2. Tamamlayıcı iki geometride **1 satır** `RESOLVED_NO_GROWTH`, **5 satır** `INVALID_BACKGROUND`.
3. Hiçbir satır `UNRESOLVED` veya `CONDITIONALLY_RESOLVED` kalmadı.
4. O4.3'ün "çözülmemiş" saydığı satırların hiçbiri sönüm yüzünden çözümsüz değildi; çözümsüzlük **sabit-`H`
   varsayımı** ve **kapının yapısal olarak 'hayır' diyememesi** yüzündendi.
5. Kararlar tek-alan arka planına **koşulludur** (`CONDITIONALLY_SUPPORTED` üst etiketi `O44-11`).
