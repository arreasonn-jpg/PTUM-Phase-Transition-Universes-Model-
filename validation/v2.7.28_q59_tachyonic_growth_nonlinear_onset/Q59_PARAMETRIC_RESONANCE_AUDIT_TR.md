# Q59 — `PARAMETRIC_RESONANCE_STRUCTURALLY_PRESENT` Denetimi

**Kanıt:** `evidence/Q59_PARAMETRIC_AUDIT.json`, `Q59_BACKGROUND.json`
**Karar:** **`PARAMETRIC_RESONANCE_NOT_ESTABLISHED`**

---

## 1. Neden bu denetim ayrı bir bölümdür

"Etkin frekans zamanla değişiyor" **parametrik rezonans kanıtı değildir**. Tachyonic büyüme
(`ω_k² < 0`, üstel) ile parametrik rezonans (periyodik katsayı + bant yapısı, adiyabatik olarak
beklenmeyen büyüme) **iki ayrı mekanizmadır** ve Q59 bunları **ayrı ayrı** raporlar. Bu bölümün
görevi, Q59'un tachyonic büyümesinin rezonans olarak **yeniden etiketlenmediğini** göstermektir.

## 2. Adım 1 — Arka plan periyodik mi?

Floquet teoremi **kesinlikli periyodik** katsayılar gerektirir. Test:

| Ölçüt | Değer | Yorum |
|---|---|---|
| Yarım periyot (medyan) | `0.5400` | salınım var |
| Yarım periyot göreli kayması (ilk → son) | `3.23e-02` | **%3 kayma** |
| Tam periyot | `1.0800` | |
| Salınım genliği (ilk → son) | `0.33229 → 0.00372` | oran `1.12e-02` (**%99 sönüm**) |
| `H_c/H_end` | `324.13` | Hubble sürüklenmesi |
| Eşik sonrası ekstremum sayısı | `139` | |
| **Karar** | **`NON_PERIODIC`** | Floquet **uygulanamaz** |

Katsayılar hem genlik hem `H` bakımından sürüklendiği için `ω_k²(t)` **periyodik değildir**;
dolayısıyla Floquet bantları **tanımlı değildir**. Q59 bant **uydurmaz**; üretmediği bir bant
yapısını raporlamaz.

## 3. Adım 2 — Hangi yöntem kullanılabilir?

| Yöntem | Önkoşul | Bu arka planda |
|---|---|---|
| **Floquet / bant yapısı** | kesin periyodiklik | **KULLANILAMAZ** (`NON_PERIODIC`) |
| **Sonlu-zamanlı amplifikasyon** | yok (genel) | **KULLANILDI** — `G_k = ∫γ dN` |
| **WKB / adiyabatik taban çizgisi** | yavaş değişim | **KULLANILDI** (kontrol olarak; erken evrede %18 hata) |
| **Transfer matrisi (yerel monodromi)** | yarı-periyot eşlemesi | **TANISAL olarak hesaplandı**, periyotlar arası kayma raporlandı |

Yani Q59'un sonlu-zamanlı yaklaşımı keyfî değil, **önkoşul sağlanmadığı için** seçilmiştir.

## 4. Adım 3 — Rezonans imzaları tek tek test edildi

### 4.1 Mod seçiciliği (rezonans bant yapısı gerektirir)

Bant modlarının birikimli üssü: `348.5 … 520.8 e-kat` (κ = 10⁻³…10², 5 mertebe `κ`).
Yayılım yalnızca **1.5 kat**; üstelik en büyük üs **en küçük** κ'da değil, `κ ≈ 3` civarında ve
`κ → 0`'da biraz düşüyor. Rezonans, `κ`'ya göre **keskin seçilmiş** bantlar üretir; burada görülen
yapı monoton ve geniştir. **İmza yok.**

### 4.2 Bant dışı modlarda adiyabatik üstü büyüme (rezonansın klasik imzası)

`ω_k² > 0` olan modlarda (κ = 300, 1000) ölçülen `G_k` ile adiyabatik tahmin karşılaştırıldı:

| κ | `min ω²/μ²` | adiyabatik tahmin `G` | ölçülen `G` | **adiyabatik fazlalık** |
|---|---|---|---|---|
| 300 | `+0.357` | `−4.503` | `−4.634` | `−0.131` (fazlalık **yok**) |
| 1000 | `+512.07` | `−5.71832` | `−5.71833` | `−1.36e-05` (fazlalık **yok**) |

Rezonans olsaydı bu modlarda adiyabatik beklentinin **üzerinde** büyüme görülürdü. Görülmedi;
ölçülen değer adiyabatik tahminin **altında** (sönüm). **İmza yok.**

### 4.3 Dondurulmuş `m_eff²` kontrolü (modülasyonun katkısı)

`m_eff²(t)` yerine eşik sonrası sabit `m_eff²` kullanıldığında:

| κ | dondurulmuş `G` | modülasyonlu `G` | fark `ΔG` | modülasyon payı |
|---|---|---|---|---|
| 1 | `517.736` | `519.572` | `+1.836` | **%0.35** |
| 10 | `517.199` | `518.020` | `+0.821` | %0.16 |
| 100 | `348.484` | `348.483` | `−0.0008` | ≈0 |

Büyümenin **tamamına yakını** `m_eff²`'nin **negatif işaretinden** gelir; zamanla modülasyonun
katkısı binde birkaçtır. Bu, büyümenin **tachyonic** olduğunu, **modülasyon güdümlü** olmadığını
gösterir.

### 4.4 Yerel monodromi (tanısal, periyodik olmayan arka planda)

Ardışık "yarım periyot" eşlemelerinin özdeğerleri (`Q59_PARAMETRIC_AUDIT.local_monodromy`):

| κ | `abs_eig_max` (3 ardışık periyot) | periyotlar arası kayma | `det M` |
|---|---|---|---|
| 1 | `2006.20 / 2069.25 / 2088.83` | `3.77e-02` | `0.99969 / 0.99986` |
| 300 | `1.0000 / 1.0000 / 1.0000` | `8.08e-01` | — |

`κ = 1` için büyüme faktörü periyot başına `~2×10³`'tür — bu **tachyonic** büyümedir (bant
içindedir) ve periyotlar arası **kayma** (%3.8) gösterdiği için Floquet çarpanı olarak
**tanımlanamaz**. `κ = 300` için `|λ| = 1` (bant yok, kararlı) ve kayma %81'dir — periyodiklik
varsayımının ne kadar zayıf olduğunun doğrudan ölçüsü.

## 5. Karar ve gerekçesi

**`PARAMETRIC_RESONANCE_NOT_ESTABLISHED`**

Gerekçe zinciri:
1. Floquet'in önkoşulu (kesin periyodiklik) **sağlanmıyor** → bant yapısı **tanımlanamaz**.
2. Rezonansın iki ana imzası (mod seçiciliği, bant dışı adiyabatik üstü büyüme) **yok**.
3. Modülasyonun katkısı **%0.35 ve altında** → büyüme tachyonic işaret kaynaklı.
4. Trichotomy: `FLOQUET_BANDS_RESOLVED` ✗, `FINITE_TIME_AMPLIFICATION_FOUND` ✓ (ama rezonans
   değil), `NOT_COMPUTABLE_FROM_CANONICAL_BACKGROUND` ✗ (hesaplanabilir ama sonuç negatif).

Bu nedenle sonuç **olumsuzdur** ve **korunur**: Q59 parametrik rezonans kurmaz, kurmuş gibi de
sunmaz. Tachyonic büyüme ile parametrik rezonans raporlarda ayrı tutulur.

## 6. Yapılmayanlar (açıkça)

- Periyodik olmayan bir arka plan için "etkin Floquet üssü" **tanımlanmadı** (tanımsız nicelik
  üretilmedi).
- Bant genişlikleri, `q` parametresi, Mathieu benzeri harita **uydurulmadı**.
- Arka planın periyodik olduğu varsayılan **hiçbir** alt-analiz yapılmadı.
- Sonuç, Q60'ta daha uzun/yeniden ısınma içeren bir arka plan verilirse **değişebilir**; bu Q59'un
  kapsamı dışındadır.
