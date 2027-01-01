# DENETİM A — Mathieu parametrik düzeltmesinin işareti

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**Denetlenen iddia:** O4.2'nin "parametrik terim büyümeyi bastırır" sonucu ve bunun P01 ızgarasındaki durumu
**Kod:** `code/ptum_o43_independent.py` → `audit_a()` (JSON: `O43_MATHIEU.json`)

Bu belge O4.2'nin hiçbir fonksiyonunu, JSON çıktısını veya yardımcı düğümünü **kullanmaz**. Denklem,
etki (aksiyon) düzeyindeki modelden yeniden indirgenmiş, düzeltme üç ayrı sembolik yoldan türetilmiş ve
üç ayrı sayısal yolla doğrulanmıştır.

---

## A.1 Denklem ve Mathieu konvansiyonu (açıkça)

Pertürbasyon denklemi, `m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1)` ve `Φ(t) = A_Φ cos(m_Φ t)` ile

```
δψ̈ + 3H δψ̇ + m_ψ²(Φ²/Φ_c² − 1) δψ = 0
```

biçimindedir. `z ≡ m_Φ t / 2` ve `ρ ≡ A_Φ/Φ_c` ile `Φ² = (A_Φ²/2)(1 + cos 2z)` yazılırsa denklem

```
x'' + (a − 2q cos 2z) x = 0,        x = δψ,  ' = d/dz
a = −4 m_ψ² (1 − ρ²/2) / m_Φ²,      q = m_ψ² ρ² / m_Φ²,      m_Φ² = 2 λ_φ V0 / M_Pl²
```

olur. **Konvansiyon burada sabitlenmiştir** (O4.2'den alınmaz): `a = −A²` ile `A = √|a|`, `q > 0`, periyot
`z ∈ [0, π]`. Buradan türetilen kimlik

```
q/|a| = ρ² / (4(1 − ρ²/2))
```

ρ = 0.99516 için **0.49044**, ρ = 0.99 için **0.48049** verir. O4.2'nin "q = 0.4905·a" ilişkisi bu nedenle
bağımsız bir sayısal rastlantı değil, **türetilmiş bir kimliktir** — ama ρ = 0.99 ile kurulan ızgarada
katsayı 0.48049'dur (`O43_MATHIEU.json → mathieu_from_model.q_over_abs_a`).

**İhmal edilen terim.** İndirgeme `3H δψ̇` terimini atar. `H/m_Φ = 0.4007` (kod konvansiyonu; metin
konvansiyonunda 0.284) ve bu oran **V0'dan bağımsızdır**, çünkü `H ∝ √V_c` ve `m_Φ ∝ √V0`. Sonuçları
Bölüm A.6'da nicelenmiştir: bu terim ızgaranın 5 satırında büyüme oranını %24–%6900 kaydırır.

## A.2 Hangi nicelik pertürbe ediliyor?

Pertürbe edilen nicelik **doğrusallaştırılmış şelale alanı δψ**'dir (ve onun `z`'ye göre logaritmik
türevi). Mathieu parametreleri `(a, q)` doğrudan `Φ` salınımının genliğine ve `m_ψ`'ye bağlıdır; `Φ`
alanının kendisi pertürbe edilmez, **arka plan** olarak ele alınır. Bu, denetimin en zayıf halkasıdır:
`Φ`'nın ψ'ye enerji aktarması (`Q`) geri tepme yoluyla `A_Φ`'yı değiştirir; Denetim C'de bu varsayımın
hangi satırlarda çöktüğü ayrıca gösterilmiştir.

## A.3 İkinci mertebe düzeltmenin türetilmesi (üç bağımsız yol)

**Yol A1 — Floquet temsili.** `x = e^{(A + q²σ)z} P(z)`, `P = 1 + q p₁ + q² p₂`:

* O(q): `p₁'' + 2A p₁' = 2 cos 2z` ⇒ `p₁ = (−cos 2z + A sin 2z)/(2(1+A²))`
* O(q²) çözülebilirlik: `⟨2Aσ − 2 cos 2z · p₁⟩_z = 0` ⇒ `σ = −1/(4A(1+A²))`

**Yol A2 — Hill/Fourier determinantı.** `x = Σ c_n e^{i(ν+2n)z}` ile üç terimli rekurrens
`(a − (ν+2n)²)c_n = q(c_{n−1} + c_{n+1})`; `n = 0` satırında O(q) komşular elenir:

```
a − ν² = q² [ 1/(a − (ν+2)²) + 1/(a − (ν−2)²) ]
ν = iμ,  a = −A²  ⇒  μ² − A² = 2A q² σ,   komşu toplamı = −1/(2(1+A²))
⇒ σ = −1/(4A(1+A²))
```

**Yol A3 — adyabatik ortalama.** `ε = 2q/A²` ile `⟨A√(1 + ε cos 2z)⟩ = A(1 − ε²/16 + O(ε⁴)) = A − q²/(4A³)`,
yani kapalı formun A ≫ 1 limiti. Bu, işaretin **her q için** negatif olduğu tek rejimdir (aşağıya bakınız).

Üç yolun sonucu da `σ = −1/(4A(1+A²))`'dir (`routes_all_agree: true`).

**Sayısal doğrulama (yol N1).** 12 noktada (`A = 0.5, 1, 2, 5`; `q = 1, 2, 4 × 10⁻³`) ölçülen katsayı
`(μ − A)/q²` ile türetilen katsayı arasındaki **en büyük bağıl sapma 1.06 × 10⁻⁵**'tir; bu, O(q⁴) kalanının
kendisidir, sayısal gürültü değil.

## A.4 İşaretin belirli olduğu koşullar

1. **η ≪ 1 rejimi.** Tek terimli asimptotik açılım için gerekli olan büyüklük
   `η = |q²σ|/A = q²/(4A²(1+A²))`'dir. η ≪ 1 iken düzeltme negatiftir ve işaret **kesindir**.
2. **A → ∞ rejimi.** Adyabatik limit `⟨A√(1+ε cos2z)⟩ < A` (√'nün konkavlığı, ε ≠ 0) olduğundan büyük A'da
   işaret yine negatiftir. Bu bir eşitsizliktir, sayısal örnek değil.
3. **Ara rejim (η ~ 1).** İşaret **ispat edilemez**; yalnızca sayısal olarak taranabilir. Tarama şunu
   gösterir: `Δμ = μ − A` işareti q ile **değişebilir** (aşağıdaki tablo).

μ/A oranı; sütun başlığı `frac = q/(A²/2)` (yani `frac = 1` ⇒ `q = A²/2`, ızgaranın bulunduğu yer):

| A | frac = 1 | frac = 2 | frac = 5 | frac = 30 |
|---|---|---|---|---|
| 0.1 | 0.9994 | 0.9975 | 0.9844 | **0.0 (kararlı)** |
| 0.5 | 0.9879 | 0.9478 | 0.5441 | **2.5533** |
| 1.0 | 0.9686 | 0.8442 | **1.0601** | **2.3721** |
| 2.0 | 0.9452 | 0.6020 | **1.0156** | **2.2716** |

İki ayrı olgu görülür: (i) μ/A > 1 olan **pompalama** bölgeleri (frac ≳ 5'te hemen her A'da), (ii) μ'nun
q'ya göre **monoton olmaması** — A = 1'de μ(frac=2) = 0.8442, μ(3) = 0.3687, μ(5) = 1.0601. Yani
"modülasyon büyümeyi her zaman bastırır" ifadesi evrensel olarak yanlıştır: hem işaret değişir hem de
büyüklük tekdüze değildir.

**Pompalama karşı örnekleri** (üç ayrı yol N1/N2/N3 ile doğrulanmış):

| A | q | μ | μ/A |
|---|---|---|---|
| 1.0 | 5 | 1.52234 | **1.522** |
| 0.1 | 1 | 0.27029 | **2.703** |
| 2.0 | 20 | 2.84522 | **1.423** |

## A.5 Rezonans yakınlığı, dejenerelikler ve geçerlilik sınırları

* **Kanal (tongue) yapısı.** Mathieu kararsızlık kanalları `a = n²` (n ≥ 1) noktalarından çıkar. **Her ızgara
  satırı `a < 0`'dır**, yani hiçbir kanala yaklaşılmaz. Bu, O4.2'nin altında yatan "a<0 ⇒ kararsız" sezgisinin
  kaynağıdır.
* **Bu sezgi yanlıştır.** `a < 0` için üstel, yalnızca Sturm şeridi `|a| ≥ 2|q|` içinde kesinlikle gerçektir;
  dışında kararlı adacıklar oluşur. Ölçülen: `a = −0.09` için q ∈ [0.45, 0.80] **kararlı**, `a = −0.25` için
  q ∈ {0.80, 1.00} **kararlı**. Izgaranın tamamı `q = 0.981·|a|/2` konumundadır, yani şeridin hemen içinde.
* **Küçük bölen (small divisor).** A1/A2'de kullanılan açılım `1/(1+A²)` ile düzgündür; kanal uçlarına
  yakınlık bu açılımı bozar. Izgarada bu risk yoktur (a<0), ama `A → 0` limitinde `p₁` genliği `1/2`'ye
  gider ve açılım tekdüze olmaktan çıkar.

## A.6 `q/A ≤ 0.5` ihlal edildiğinde ne geçersizleşir?

**Önce parametre yanlışlığı.** O4.2 `q/A ≤ 0.5`'i geçerlilik koşulu olarak kullanır. Türetilen iki gösterge:

| gösterge | ifade | anlamı | ızgaradaki değeri |
|---|---|---|---|
| `u` | `q·sup|p₁| = q/(2√(1+A²))` | **serinin tekdüzeliği** | 4.2 … 1.3 × 10⁶ (A ile **sınırsız büyür**) |
| `η` | `q²/(4A²(1+A²))` | düzeltmenin üssün kendisine oranı | ≈ 0.0577 (sabit) |

Yani ızgarada **tekdüzelik koşulu feci biçimde ihlal edilir** (u ≫ 1), buna karşın düzeltmenin *büyüklüğü*
küçük kalır (η ≈ 0.06). Kapalı formun ızgarada %3 doğrulukla çalışması bir **ortalama alma rastlantısıdır**,
kontrollü bir açılımın kanıtı değildir.

Kapalı formun bağıl hatası (yol N1, `O43_MATHIEU.json → error_map`):

| A | q/(1+A²) = 0.1 | 0.5 | 1.0 | 3.0 |
|---|---|---|---|---|
| 1 | 4 × 10⁻⁵ | 3.6 × 10⁻² | 0.338 | 3.25 |
| 3 | 3 × 10⁻⁵ | 2.4 × 10⁻² | 0.222 | 2.68 |
| 10 | 4 × 10⁻⁵ | 3.2 × 10⁻² | 0.119 | 2.14 |
| 100 | 3 × 10⁻⁵ | 4.0 × 10⁻² | 0.125 | 2.13 |

Ayrıca `A = 0.3` satırında `q/(1+A²) = 0.5` değerinde çözüm **kararlıdır** (μ = 0): bu rejimde "üssel
bastırılır" ifadesi tamamen anlamsızdır.

## A.7 IZGARA SONUÇLARI (15 geometri)

| V0 | m_ψ | A | μ (en iyi yol) | μ/A | adyabatik μ/A | kapalı form μ/A | yollar arası saçılma |
|---|---|---|---|---|---|---|---|
| 1e55 | 1e11 | 549.873 | 504.167148 | 0.916878 | 0.916876 | 0.942283 | 2.3 × 10⁻⁸ |
| 1e55 | 1e13 | 54987.3 | 50416.555347 | 0.916876 | 0.916876 | 0.942283 | — (tek yol) |
| 1e55 | 1e15 | 5.499e6 | **çözülemedi** | — | 0.916876 | 0.942283 | — |
| 1e58 | 1e11 | 17.389 | 15.977619 | 0.918860 | 0.916876 | 0.942473 | 1.2 × 10⁻⁷ |
| 1e58 | 1e13 | 1738.85 | 1594.311971 | 0.916876 | 0.916876 | 0.942283 | 2.3 × 10⁻⁹ |
| 1e58 | 1e15 | 173885 | **çözülemedi** | — | 0.916876 | 0.942283 | — |
| 1e61 | 1e11 | 0.5499 | 0.542416 | 0.986438 | 0.916876 | 0.986600 | 2.5 × 10⁻⁶ |
| 1e61 | 1e13 | 54.987 | 50.431207 | 0.917142 | 0.916876 | 0.942302 | 1.3 × 10⁻⁷ |
| 1e61 | 1e15 | 5498.73 | 5041.655693 | 0.916876 | 0.916876 | 0.942283 | 2.3 × 10⁻¹⁰ |
| 1e63 | 1e11 | 0.05499 | 0.054978 | 0.999826 | 0.916876 | 0.999826 | 6.3 × 10⁻⁶ |
| 1e63 | 1e13 | 5.4987 | 5.097399 | 0.927013 | 0.916876 | 0.944131 | 9.0 × 10⁻⁸ |
| 1e63 | 1e15 | 549.873 | 504.167148 | 0.916878 | 0.916876 | 0.942283 | 2.3 × 10⁻⁸ |
| 1e64 | 1e11 | 0.01739 | 0.017388 | 0.999983 | 0.916876 | 0.999983 | 6.3 × 10⁻⁶ |
| 1e64 | 1e13 | 1.7389 | 1.654953 | 0.951750 | 0.916876 | 0.956627 | 4.7 × 10⁻⁸ |
| 1e64 | 1e15 | 173.885 | 159.436129 | 0.916904 | 0.916876 | 0.942285 | 1.4 × 10⁻⁷ |

* 13 satır en az iki bağımsız sayısal yolla çözülmüştür (N1 ölçekli adım çarpımı, N2 Riccati, N3 temel
  matris ODE'si); en büyük saçılma **6.3 × 10⁻⁶**'dır.
* 2 satır (A = 1.74 × 10⁵ ve 5.50 × 10⁶) **çözülemedi** olarak etiketlenmiştir: N1 için gereken adım sayısı
  float64 sınırını aşar, N2 bu sertlikte kilitlenir. Bu iki satır için yalnızca adyabatik limit verilmiştir
  (μ/A = 0.916876) ve komşu çözülmüş satırlarda adyabatik–tam sapma 3 × 10⁻⁶ olduğundan bu bir **tahmindir**,
  ölçüm değildir.
* **Hiçbir satırda μ ≥ A yoktur** (en büyük değer 0.999983). Ama bu bir ızgara özelliğidir, denklemin
  teoremi değildir: aynı hesap (A, q) = (1, 5)'te μ/A = 1.52 verir.
* Kapalı form ızgarada **%2.8 fazla tahmin eder** (0.9423'e karşı 0.9169).

## A.8 Sönümleme (indirgemenin gerçek sınırı)

Atılan `3H δψ̇` terimi, büyüme oranını `1.5H/γ` kadar kaydırır. `H/m_Φ = 0.4007` sabit olduğundan bu oran
μ ile ters orantılıdır:

| satır grubu | γ (GeV) | 1.5H/γ |
|---|---|---|
| A ≥ 17 (büyük μ) | 6.5 × 10¹⁰ … 6.5 × 10¹⁴ | 2 × 10⁻⁷ … 0.075 |
| A = 5.5 (1e63/1e13) | 6.6 × 10¹² | 0.236 |
| A = 1.74 (1e64/1e13) | 6.8 × 10¹² | 0.726 |
| A = 0.55 (1e61/1e11) | 7.0 × 10¹⁰ | **2.22** |
| A = 0.055 (1e63/1e11) | 7.1 × 10¹⁰ | **21.9** |
| A = 0.017 (1e64/1e11) | 7.1 × 10¹⁰ | **69.1** |

10 satırda düzeltme %10'un altındadır; **5 satırda ise sönümleme terimi büyümeden büyüktür**, yani bu
satırlarda sönümsüz Mathieu denklemi *modeli* değil, yalnızca bir denklemi tanımlar. Sönümleme büyümeyi
yalnızca azaltabildiği için (sabit H'de γ_x = γ_y − 3H/2 ≤ √|m_eff²|) "pompalanma yok" sonucu ayakta kalır,
ama kapalı form değeri o satırlarda modelin büyüme oranı **değildir**.

## A.9 Karar

| iddia | etiket |
|---|---|
| A1: μ₂ = −1/(4A(1+A²)), üç bağımsız türetme + 1.06 × 10⁻⁵ sayısal doğrulama | **MATEMATİKSEL OLARAK KANITLANDI** |
| A2: η ≪ 1 iken modülasyon büyümeyi bastırır | **KOŞULLU DESTEKLİ** |
| A3: "modülasyon büyümeyi asla pompalayamaz" (evrensel okuma) | **GERİ ÇEKİLDİ** — (1, 5)'te μ/A = 1.52 |
| A4: "ızgara q/A ≤ 0.5'i ihlal ettiği için 6 % kontrolsüz" | **GERİ ÇEKİLDİ** — yanlış parametre; doğru teşhis u ≫ 1, η ≈ 0.06 |
| A5: ızgarada satır satır μ < A | **SAYISAL OLARAK YENİDEN ÜRETİLDİ** (13 tam + 2 adyabatik) |
| A6: "a < 0 her zaman kararsızdır" | **GERİ ÇEKİLDİ** — a = −0.09'da kararlı adacıklar var |

**Denetim A'nın genel kararı: KISMEN ÇÜRÜTÜLDÜ.** Çekirdek matematik (A1) sağlamdır; ondan çıkarılan
evrensel ifadeler (A3, A4, A6) çürütülmüştür. Izgaraya özgü sonuç (A5) doğrudur ama bir teorem değildir ve
5 satırda sönümleme nedeniyle modele uygulanamaz.
