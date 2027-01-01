# Doğrusal Geçerliliğin Sınırı — O4.4.1 §6

Makine-okunur: `O441_NONLINEAR.json`.

---

## 1. Tavanın bağımsız türetimi

`V(ψ) = ½m_eff²ψ² + ¼λ_ψψ⁴`, `m_eff² < 0`. Sembolik olarak (`sympy`):

| Nicelik | Sonuç |
|---|---|
| Durağan noktalar | `ψ = 0`, `ψ = ±√(m²/λ)` |
| **ψ_min** | `√(\|m²\|/λ)` ✔ (`psi_min_matches_sqrt_m2_over_lambda: true`) |
| ψ_min'da katsayı oranı `λψ²/\|m²\|` | **1** |
| ψ_min'da enerji oranı `¼λψ⁴/(½\|m²\|ψ²)` | **1/2** |
| Enerjilerin eşitlendiği yer | `\|ψ\| = √(2\|m²\|/λ) = √2·ψ_min` |

**İki kriteri karıştırmamak gerekir.** `λ_ψψ² ≪ |m_eff²|` doğrusal yaklaşımının koşulu bir **katsayı**
karşılaştırmasıdır; `|ψ| = ψ_min`'da bu oran tam 1'dir (kuartik katsayı kütle katsayısına eşitlenir).
**Enerji** karşılaştırması ise orada 1/2'dir; enerjiler ancak `√2·ψ_min`'da eşitlenir. O4.4'ün
"`|ψ| < √(|m²|/λ)`" ifadesi katsayı kriteridir ve doğrudur; ama "kuartik kütle terimine eşitlenir"
cümlesinin **enerji** olarak okunması yanlış olur.

Genel bir tolerans `δ` için: `|ψ| < √(δ|m²|/λ)` ⇒ katsayı oranı `δ`, enerji oranı `δ/2`.

| δ | `ψ_crit/ψ_min` | katsayı oranı | enerji oranı |
|---|---|---|---|
| 0.01 | 0.10 | 0.01 | 0.005 |
| 0.1 | 0.316 | 0.1 | 0.05 |
| 1.0 | 1.00 | 1.0 | 0.5 |

Etiket: `MATHEMATICALLY_PROVEN`.

## 2. `G_nl = 1.96` neye bağlı?

`G_nl ≡ ln(ψ_min/ψ₀)`.

| Bağımlılık | Durum |
|---|---|
| **Tohum genliği** | **Birincil.** P01 (`ψ₀/ψ_min = √(1−0.99²) = 0.1411`) ⇒ `G_nl = 1.9585`. `0.25 → 1.386`, `0.5 → 0.693`, `1 → 0`. |
| **Zaman penceresi** | `G_nl` bir **e-kat sayısıdır**; zamana çevirmek için `γ`'ye bölünür: `t_sat ≈ G_nl/γ`. Pencere tanımına doğrudan bağlı değildir — bu yüzden O4.4'ün `requirement`'ından daha sağlam bir ölçüttür. |
| **Satır** | **Bağımsız.** ψ_min ve ψ₀ aynı `\|m²\|` ile ölçeklenir; oran `1/√(1−ρ²)`'dir. |
| **Alan normalizasyonu** | ψ kanonik normalize edilmişse değişmez; normalize edilmemişse ölçekle birlikte değişir. |
| **ρ normalizasyonu** | `ρ = 0.99` bir **konvansiyondur**; `ρ → 1` iken `G_nl → 0`. |

### O4.2/O4.3 gereksinimi ile ilişkisi

`requirement = ln(ψ₀/floor)`, `floor = H/(2π)`. Yani O4.2/O4.3 ölçütü tohumu **ψ₀'ya** taşımak için
gereken büyümeyi ister; ψ_min'a toplam yol:

```
taban → ψ₀ :  req = ln(ψ₀/floor)
ψ₀ → ψ_min :  G_nl = ln(ψ_min/ψ₀) = 1.9585
taban → ψ_min :  req + G_nl
```

**İki bacak ayrı raporlanmalıdır.** O4.4 yalnızca birinci bacağı `requirement` olarak kullanmış, ikinci
bacağı "waterfall ölçütü" olarak ayrıca vermiştir; bu doğru ayrımdır ama metin içinde toplanmamıştır.

## 3. Satır bazında: doğrusal aşama tavana yetiyor mu?

| Satır | `G_lower` (Sturm) | `G_nl` | `G_lower − G_nl` | `G_lower ≥ req + G_nl` |
|---|---|---|---|---|
| 0, 1 | 58.00 | 1.959 | 56.04 | ✔ |
| 6, 7, 8 | 15.07 | 1.959 | 13.12 | ✔ |
| 12, 13, 14 | 31.06 | 1.959 | 29.11 | ✔ |

Okuma: 8 büyüme satırının hepsinde sıkı alt sınır, hem `req`'yi hem `req + G_nl`'i aşar. Bu şu demektir:

> **Doğrusal aşama, tohumu kuantum tabanından doğrusal geçerlilik tavanına kadar taşımaya yeter.**

Şu **demek değildir**:

> ~~"ψ 58/15/31 e-kat fiziksel olarak büyür."~~ — Alt sınır bir *operatör* sınırıdır ve doğrusal denklemin
> çözümüne aittir; ψ o noktaya varmadan `λψ⁴` terimi denklemi değiştirir.

Etiketler: `ANALYTICALLY_DERIVED` (`G_nl` tablosu ve bacak ayrımı), `MATHEMATICALLY_PROVEN` (tavan),
`NUMERICALLY_REPRODUCED` (satır karşılaştırması).

## 4. Pazarlanmayacak şey

`G_nl = 1.96` sayısı **evrensel değildir**: `ρ = 0.99` konvansiyonunun sonucudur ve `ρ → 1` iken sıfıra
gider. "Waterfall 1.96 e-kat sonra tamamlanır" ifadesi, ancak (i) tohumun `ψ₀ = √(|μ_sq|/λ)` olduğu,
(ii) doğrusal rejimin o noktaya kadar geçerli olduğu ve (iii) ψ_min sonrası evrimin ayrıca çözüldüğü
belirtilirse anlamlıdır. Bu paket (iii)'ü **yapmamıştır**.
