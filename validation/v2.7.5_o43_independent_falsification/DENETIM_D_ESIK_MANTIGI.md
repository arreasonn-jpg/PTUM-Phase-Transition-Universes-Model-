# DENETİM D — Q–w–y eşik mantığı

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**Denetlenen iddia:** `q = Q/2`, `w = (Qy−1)/(3Qy−4y+1)`, `R = 1 − 1/Q`, eşiklerin denkliği/yuvalanması/bağımsızlığı
**Kod:** `code/ptum_o43_independent.py` → `symbolic_w_and_R`, `threshold_algebra`, `audit_d()` (JSON: `O43_THRESHOLDS.json`)

---

## D.1 Sembolik türetme (yalnızca tanımlardan)

Çevrim ortalamalı büyüklükler: `T = ⟨½ψ̇²⟩`, `P₂ = ⟨ψ²⟩`, `P₄ = ⟨ψ⁴⟩`, `m² = −λ_ψψ_min²` ve virial teoremi

```
2T = ⟨ψ ∂V/∂ψ⟩ = m²P₂ + λ_ψP₄  ⇒  T = ½λ_ψ(P₄ − ψ_min²P₂)
```

`Q ≡ P₄/(ψ_min²P₂)`, `y ≡ P₂/ψ_min²` (⇒ `P₄ = Q y ψ_min⁴`) ile:

| nicelik | türetilen ifade |
|---|---|
| `T` | `½λ_ψ ψ_min⁴ y (Q − 1)` |
| `ρ_raw` | `¼λ_ψ ψ_min⁴ y (3Q − 4)` |
| `p_raw` | `¼λ_ψ ψ_min⁴ Q y` |
| `ρ_exc` | `¼λ_ψ ψ_min⁴ (3Qy − 4y + 1)` |
| `p_exc` | `¼λ_ψ ψ_min⁴ (Qy − 1)` |
| `w_raw` | `Q/(3Q − 4)` |
| `w_exc` | `(Qy − 1)/(3Qy − 4y + 1)` |
| `R` (kodun oranı) | `(Q − 1)/Q = 1 − 1/Q` |

Üç kimlik de sembolik olarak **doğrulanmıştır** (`w_exc_matches`, `w_raw_matches`, `R_matches` = true).
`q = Q/2` ise `s = ψ/ψ_min` (ψ_min birim) ile `q = ¼⟨s⁴⟩/(½⟨s²⟩) = ½⟨s⁴⟩/⟨s²⟩ = Q/2` olur; burada
`Q = ⟨s⁴⟩/⟨s²⟩` aynı iki momentin oranıdır. Yani ilişkinin içeriği tek bir şeydir: **her iki nicelik de
aynı iki momentin oranıdır**, dolayısıyla `λ_ψ` ve `ψ_min` düşer. Bu **bir normalizasyon özdeşliğidir**,
bağımsız bir fiziksel ölçüm değildir.

## D.2 Her eşik için gerekli ve yeterli koşullar (ayrı ayrı)

Eşikler şu biçimde tanımlanır (O4.2'nin kullandığı yapı): **T1**: `R ≥ r₁`; **T2**: `|w − 1/3| ≤ 0.05`;
**T3**: `|R − 1| ≤ 0.10`.

| eşik | gerekli ve yeterli koşul (uyarım konvansiyonu) | ham konvansiyon |
|---|---|---|
| T1 | `R ≥ r₁ ⇔ 1 − 1/Q ≥ r₁ ⇔ Q ≥ 1/(1 − r₁)` (r₁ = 0.99 ⇒ `Q ≥ 100`) | aynı (`R` konvansiyondan bağımsız) |
| T3 | `|1 − 1/Q − 1| ≤ 0.10 ⇔ 1/Q ≤ 0.10 ⇔ Q ≥ 10` — **y'den bağımsız, tam** | aynı |
| T2 (uyarım) | `Q ≥ Q*(y) = 4c/(3c−1) − (c+1)/((3c−1)y)`, `c = 23/60` ⇒ `Q*(y) = (92y − 83)/(9y)`, **`1 ≤ Q < 4/3` şeridi hariç** (D.5) | `Q ≥ 10.2222…` (y'den bağımsız) |

Sayısal kontrol: `Q*(∞) = 10.2222…`, `Q*(6.635742994310369) = 8.832442…` — O4.2'nin yayımladığı satır
birebir yeniden üretilmiştir.

## D.3 Denklik, yuvalanma, bağımsızlık

* **Denklik (T2 vs T3): YANLIŞ.** İki eşık yalnızca `Q*(y) = 10` olduğunda çakışır; bu tek bir `y` değeri
  verir (`y = 41.5`) ve o noktada bile tanım aralıkları farklıdır. Yayımlanan satırda (`y = 6.6357`)
  `Q* = 8.832 ≠ 10`.
* **Yuvalanma (T3 ⇒ T2): KOŞULLU ve y'ye bağlı.** `Q > 10 ⇒ Q > Q*(y)` ⟺ `Q*(y) < 10` ⟺
  `y < 41.5`. O4.2'nin verdiği sabit **18.2 yanlıştır; doğrusu 41.5**'tir. Ayrıca bu yuvalanma yalnızca
  **uyarım** konvansiyonunda geçerlidir: ham konvansiyonda T2 `Q > 10.2222` olduğundan `Q > 10` onu
  **gerektirmez** — yuvalanma hiç yoktur.
* **T1 ⊂ T3**: her `r₁ > 0.9` için doğrudur (`Q ≥ 1/(1−r₁) ≥ 10`).
* **Bağımsızlık: YANLIŞ.** Üç eşiğin üçü de tek bir istatistiğe (`Q`) indirgenir; T2 ek olarak `y`'ye
  bağlıdır. Yani "üç bağımsız test" değil, **iki eşik + bir gizli argüman** vardır. Aynı `Q`'yu üç kez
  ölçmek bağımsız doğrulama sayılmaz.

## D.4 Tek bir yayımlanmış satırın evrenselleştirilmesi

Yayımlanan `y = 6.635742994310369` satırı `Q* = 8.8324` verir. Bu sayı **o satıra aittir**:

| y | 1 | 2 | 6.6357 | 18.2 | 41.5 | 100 | ∞ |
|---|---|---|---|---|---|---|---|
| Q*(y) | 1.0 | 5.611 | **8.832** | 9.716 | **10.0** | 10.130 | 10.222 |

`Q*`, y = 1'de tam 1'e iner (yani T2 ile T3 aynı noktada buluşur), `y → ∞`'da 10.2222'ye yaklaşır.
"Q* ≈ 8.8 evrensel eşiktir" okuması bu tabloyu yok sayar; O4.2 bunu yapmamıştır, ama tek satırlık
raporlama riski gerçek olduğu için kayda geçirilmiştir.

## D.5 `y`'nin geçerlilik aralığı ve tekillik bölgeleri

* `y ≥ 1`, eşitlik yalnızca alan tam olarak minimumda dururken (durağan alan).
* `Qy = P₄/ψ_min⁴ ≥ 1` (Cauchy–Schwarz) ⇒ `Q ≥ 1/y`. Bu, `w_exc ≥ 0` demektir.
* `w_exc` paydası: `3Qy − 4y + 1 = 0 ⇔ y = 1/(4 − 3Q)`. **Bu kutup fiziksel bölgede yaşar**:

| Q | y_kutup | Q·y | pay |
|---|---|---|---|
| 1.00 | 1.000 | 1.000 | 0.000 (0/0 — dejenere nokta) |
| 1.05 | 1.176 | 1.235 | 0.235 |
| 1.10 | 1.429 | 1.571 | 0.571 |
| 1.20 | 2.500 | 3.000 | 2.000 |
| 1.30 | 10.000 | 13.000 | 12.000 |

Yani `1 ≤ Q < 4/3` şeridinde `w_exc` **sınırsızdır** ve `|w_exc − 1/3| ≤ 0.05` koşulu tek bir `Q > Q*`
eşitsizliğine indirgenemez; eşik **parçalı** yazılmak zorundadır. Küçük salınımlar tam bu şeritte yaşar
(`Q → 1`), yani bu bir "kenar durum" değil, fiziğin en olası rejimidir.
* `ρ_exc` sıfır lokusu `Qy = 1` (Cauchy–Schwarz eşitliği) — burada `w_exc = 0`.

## D.6 Ham ve kaydırılmış konvansiyonun eşik yorumuna etkisi

| | ham | uyarım |
|---|---|---|
| `ρ` | `¼λψ_min⁴ y(3Q−4)` | `¼λψ_min⁴(3Qy−4y+1)` |
| `p` | `¼λψ_min⁴ Qy` | `¼λψ_min⁴(Qy−1)` |
| `w` | `Q/(3Q−4)` — **y'den bağımsız** | `(Qy−1)/(3Qy−4y+1)` |
| T2 | `Q > 10.2222` (y'siz) | `Q > Q*(y)` (y'li) |
| T3 ⇒ T2 | **yok** | `y < 41.5` |
| `Q → 1⁺` davranışı | `w → −1` (negatif pressure) | `w → 0/0` (tanımsız) |

Bu tablo, Denetim D'nin en önemli sonucudur: **eşiklerin tamamı konvansiyona bağlıdır.** "Hangi konvansiyon
kullanıldı?" sorusu yanıtlanmadan hiçbir eşik sonucu devredilemez. Ham konvansiyon `y`'yi tamamen dışarıda
bırakır; dolayısıyla "yuvalanma" ve "bağımsızlık" tartışmaları yalnızca uyarım konvansiyonunda anlamlıdır.

## D.7 Karar

| iddia | etiket |
|---|---|
| D1: `q = Q/2` | **MATEMATİKSEL OLARAK KANITLANDI** (normalizasyon özdeşliği) |
| D2: `w_exc = (Qy−1)/(3Qy−4y+1)` | **MATEMATİKSEL OLARAK KANITLANDI** (çevrim ortalaması, virial teoremi ile) |
| D3: `R = 1 − 1/Q` | **MATEMATİKSEL OLARAK KANITLANDI** |
| D4: T2 ≢ T3 | **MATEMATİKSEL OLARAK KANITLANDI** |
| D5: "T3 ⇒ T2, `y < 18.2`" | **KOŞULLU DESTEKLİ** — sabit **41.5**, ve yalnızca uyarım konvansiyonunda |
| D6: "üç ölçüt bağımsız değil" | **MATEMATİKSEL OLARAK KANITLANDI** |
| D7: `y ≥ 1`, `Qy ≥ 1`, bilinen tekillik lokusu | **ANALİTİK OLARAK TÜRETİLDİ** |
| D8: "T2 tek bir `Q > Q*` eşitsizliğine denktir" | **KOŞULLU DESTEKLİ** — `1 ≤ Q < 4/3` şeridinde kutup var |

**Denetim D'nin genel kararı: İKİ SABİT DÜZELTİLEREK AYAKTA KALIR.** Türetmeler doğrudur ve bağımsız
olarak yeniden üretilmiştir. Düzeltilenler: yuvalanma sabiti (18.2 → **41.5**) ve T2'nin tek-eşitsizlik
okuması (kutup şeridi). Bir uyarı daha: tüm eşik sonuçları **konvansiyona bağlıdır** ve ham/uyarım
konvansiyonları arasında "yuvalanma yoktur" ifadesi geçerliliğini korur.
