# Anormal Boyut Matrisi (Q49)

Kaynak: `Q49_ANOMALOUS_DIMENSION.json`, `Q49_Z_MATRIX.json`.

**Sonuç önden:** anormal boyut matrisi **üretilmedi** (`γ_O` hesaplanmadı). Bu belge yalnızca
(i) **konvansiyonu**, (ii) **RG denklemini**, (iii) MS kutup yapısından doğan **cebirsel özdeşliği**
kurar ve (iv) hangi nesnelerin birbirine karıştırılmaması gerektiğini ayırır.

---

## 1. `Z` matrisi: biçim

```
𝒪_i^R = Z_ij 𝒪_j^B ,   i, j = 1 … 27 (flavour düzeyi)
Z_ij = δ_ij + z_ij^{(1)}/ε + z_ij^{(2)}/ε² + …
```

- Boyut: **27 × 27 = 729 girdi**; **hesaplanan: 0**.
- 27 = 3 tür × 3 nesil² — `C_f` matrisinin boyutu metinde yazılmadığı için bu sayı **varsayım**
  olarak işaretlidir (`main.tex:2196` yalnızca "üç fermiyon nesli" der).
- Yapısal ayrışım: `Z_O = Z_Q^{1/2} Z_d^{1/2} Z_H^{1/2} ρ_d` (alan faktörleri × indirgenemez vertex
  düzeltmesi). Hiçbir faktör metinde yoktur.

---

## 2. Konvansiyon (Q49 seçimi — metinde YOK)

```
γ_O := − μ d/dμ ln Z_O           (işaret konvansiyonu)
μ d/dμ 𝒪_R = − γ_O 𝒪_R           (operatörün RG denklemi)
```

**İşaret konvansiyonu açıkça:** basit kutup katsayısı `z₁ > 0` ise `γ_O^{(1)} = +2z₁ > 0`.
**Transpozisyon konvansiyonu:** `Z` operatöre **soldan** çarpar (`𝒪^R = Z𝒪^B`); Wilson katsayısı
operatöre **sağdan** çarpar (`C·𝒪`). Bu nedenle Wilson akışı **transpozesiz** yazılır:
`μ dC/dμ = C γ`. Ayrıntı: `WILSON_KATSAYISI_RG_AKISI_Q49.md`.

---

## 3. MS kutup yapısından doğan özdeşlik (cebirsel olarak türetildi)

`Z = 1 + z₁g²/ε + z₂g⁴/ε²` ve `β = −εg + b₀g³` ile

```
μ dZ/dμ = β ∂_g Z = −2 z₁ g² + (2 b₀ z₁ − 4 z₂) g⁴/ε + 4 b₀ z₂ g⁶/ε²
γ_Z     = (μ dZ/dμ)/Z  →  g⁴/ε kutbunun iptali için:
```

```
z₂ = z₁ (z₁ + b₀) / 2          (ZORUNLU)
γ_O^{(1)} = + 2 z₁             (seçili konvansiyonda)
```

**Numerik doğrulama (kod içinde Laurent-polinom aritmetiği, `z₁=0.37`, `b₀=0.83`):**

| Nicelik | Değer |
|---|---|
| Rastgele `z₂` ile `g⁴/ε` kutbu | `0.448` (**sıfır değil** → özdeşlik boş değil) |
| Gerekli `z₂ = z₁(z₁+b₀)/2` | `0.222` |
| Bu `z₂` ile `g⁴/ε` kutbu | `0.000` |
| `γ_Z` sonlu `g²` terimi | `−0.740 = −2z₁` |
| `γ_O` sonlu `g²` terimi | `+0.740 = +2z₁` |

> **Bu bir QCD/QED katsayısı DEĞİLDİR.** Yalnızca seçilen konvansiyonda `Z`'nin kutup yapısının
> `γ`'yı nasıl belirlediğini gösteren bir **tutarlılık özdeşliğidir**. `z₁`, `b₀` değerleri **keyfi
> test sayılarıdır**; hiçbir fiziksel anlam taşımaz.

---

## 4. Birbirine karıştırılmaması gereken beş nesne

| Nesne | Tanım / sembol | Q49 durumu |
|---|---|---|
| **Alan** anormal boyutları | `γ_f = ½ μ d ln Z_f/dμ`, `γ_H`, `γ_A` | `NOT_COMPUTED` |
| **Bileşik operatör** anormal boyutu | `γ_O := −μ d ln Z_O/dμ` | `NOT_COMPUTED` (bu belgenin konusu) |
| **Wilson** katsayısının β fonksiyonu | `β(C_f) = μ dC_f/dμ` | `SYMBOLIC_ONLY` |
| **`Λ` ölçeğinin rolü** | EFT bookkeeping; **koşmaz**; UV değeri fiziksel girdi | niteliksel olarak belirlendi |
| **Kaynak teriminin RG değişmezliği** | `μ d/dμ[(C_f/Λ)⟨𝒪⟩_R] = 0` | `SYMBOLIC_ONLY` |

Bunlar **farklı** nesnelerdir: `γ_O` bilinmeden `β(C_f)` yazılamaz; `β(C_f)` bilinmeden kaynak teriminin
RG değişmezliği gösterilemez; hiçbiri tek başına `⟨𝒪_SM⟩` değerini vermez.

---

## 5. Neden `γ_O` hesaplanamıyor?

`γ_O = −μ d ln Z_O/dμ` olduğundan `Z_O`'nun kutup katsayısı gerekir. `Z_O` ise
(i) gauge-fixing/propagator tanımına, (ii) `𝒪_SM` için şema ve μ seçimine, (iii) `γ₅` şemasına,
(iv) `Z_f/Z_H`'ye (ya da doğrudan vertex düzeltmesine) bağlıdır. Dördü de metinde **yoktur**
(`IN-10, IN-11, IN-13, IN-14, IN-15`). Yokluk taraması: `anomalous dimension` ve `beta function`
`main.tex`'te **0 kez** geçer.

---

## 6. Şema bağımlılığı

- `γ_O`'nun kendisi **şema bağımlı** bir ara niceliktir (MS, MS-bar, momentum subtraction farklı
  sonlu parçalar verir; Q49 hangi şemanın kullanılacağını **seçmez**, çünkü metin seçmiyor).
- Skaler sektörün MS-bar reçetesi (`c_i=3/2`, `main.tex:337–341`) `𝒪_SM`'e **otomatik aktarılamaz**.
- Şema bağımsız fiziksel nicelik: `(C_f/Λ)·⟨[𝒪_SM]_R⟩` toplamı — hesaplanmadı.

---

## Tamamlananlar

- Konvansiyon (`γ_O`, RG denklemi, işaret, transpozisyon) açıkça tanımlandı.
- MS kutup özdeşliği (`z₂ = z₁(z₁+b₀)/2`, `γ_O^{(1)} = +2z₁`) türetildi ve numerik olarak doğrulandı.
- Özdeşliğin **boş olmadığı** gösterildi (rastgele `z₂` kutbu bırakır: `0.448 ≠ 0`).
- Beş farklı RG nesnesi (alan / bileşik / Wilson β / `Λ` rolü / kaynak değişmezliği) ayrıldı.
- `Z` matrisinin boyutu (27×27, varsayım işaretli) ve 0 girdi durumu kaydedildi.

## Kalanlar

- `z₁` (yani `Z_O`'nun kutup katsayısı): **yok**.
- `γ_O`: **hiçbir değer yok** (sembolik/sayısal uydurulmadı).
- `Z_Oi` karışım girdileri: **yok**.
- `γ_f`, `γ_H`, `β(Y_f)`: **yok**.
- Şema seçimi: **yapılmadı** (girdi yok).

## Operatör bazının durumu

`Z` matrisinin satır/sütunları baz tarafından belirlenir: dim-4 fermiyonik sınıf kapalı, Yukawa bloğu
zorunlu karışım, ancak boyut-5 bozonik sınıflar (MOC-1…6) eksik olduğu için `Z`'nin tam boyutu
**kesin değildir**.

## Tek-ilmek hesabının durumu

**YAPILAMADI** — `Z` hesaplanmadığı için `γ` de yoktur. Etiket: `SYMBOLIC_STRUCTURE_ONLY`.

## Anormal boyut matrisi

**ÜRETİLMEDİ.** Yalnızca tanım, RG denklemi ve kutup özdeşliği mevcut. Matrisin hiçbir girdisi
hesaplanmadı; **hiçbir sayı verilmedi**.

## Wilson katsayısı RG akışı

`γ_O` bilinmediği için `β(C_f) = C_f γ_O` **değer** olarak yazılamaz; yalnızca biçim verilebilir.

## Q48 kararının güncel durumu

`RENORMALIZATION_INCOMPLETE` — **değişmedi**: Q48'in Level B boşluğu tam olarak bu belgenin
doldurulamayan kısmıdır.

## Sonraki araştırma sorusu

`Q50-PSI-DIM5-BOSONIC-BASIS` (baz tamamlanması) → ardından `Q50X-ONE-LOOP-Z-MATRIX`
(gauge-fixing + şema + `γ₅` şeması sağlandığında).

## Mühendislik/nümerik doğrulama olgunluğu (%)

Formalizm + kutup özdeşliği bileşeni: **%100** (cebirsel türetim + numerik doğrulama).
`γ_O` hesabı bileşeni: **%0**. Paket geneli: **%88.0** (mühendislik/nümerik; fizik tamamlanması %0.0).
