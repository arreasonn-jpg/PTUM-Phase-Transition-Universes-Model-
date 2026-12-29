# Genlik ve UV Kutbu

## 1. Genlik yazımı

Dış alanlar: `ψ(p)`, `H(k₁)`, `H†(k₂)`, `H(k₃)`, `H†(k₄)`. Halka: 4 fermiyon propagatorü,
4 vertex (1 ekleme + 3 Yukawa). Bir ilmek:

```
Γ^(1)(ψ H H† H H†) = Σ_{düzenler} (1/Λ) · (Yukawa katsayıları) · ∫ d^d k/(2π)^d
                     · Tr[ P_{s0}(k̸+m) P_{s1}(k̸+m) P_{s2}(k̸+m) P_{s3}(k̸+m) ]
                     / Π_i (k_i² − m²)
```

Kutup, karşıterim momentumdan bağımsız olduğundan **dış momentum sıfır limitinde** çıkarılır
(`k_i = k`).

## 2. İz hesabı (kesirli aritmetik, 16 düzen)

Kütlesiz limit, `k = (1,0,0,0)`:

| Düzen | `a` (`k⁴` katsayısı) | `b` (`m²k²`) | `c` (`m⁴`) | Lorentz testi | `k² = 0` testi |
|---|---|---|---|---|---|
| RLRL / LRLR | **2** | 0 | 0 | ✓ | ✓ |
| LLRR / RRLL / LRRL / RLLR | **0** | **2** | 0 | ✓ | ✓ |
| diğer 10 düzen (A1 uyumsuz) | değişir | değişir | değişir | ✓ | ✓ |

Ek doğrulama (farklı kütleler): `RR` iki-vertex halkası → `2 m₁m₂` (= 12 for m₁=2, m₂=3);
`RL` iki-vertex halkası → `2 k²` ve `k=0`'da **0**; `LRLR` dört-vertex halkası → `k=0`'da **0**.

## 3. Döngü integrali

```
I₄ = ∫ d^d k/(2π)^d (k²)²/(k²+m²)⁴ = (1/16π²)[1/ε − γ_E − ln m² − 5/6] + O(ε)
```

Ayrışım: `(k²)² = (k²+m²)² − 2m²(k²+m²) + m⁴`, dolayısıyla

```
I₄ = J(2) − 2m² J(3) + m⁴ J(4),   J(a) = (16π²)^{-1} Γ(a−2+ε)/Γ(a) · (m²)^{2−a−ε}
```

Kutup tablosu `Γ(ε)=1/ε`, `Γ(1+ε)=Γ(2+ε)=1` → **kutup yalnızca `J(2)`'den gelir**, yani
**`1/(16π²ε)` ve kütleden bağımsızdır**. `1/ε²` terimi **yoktur** (kontrol N15).

## 4. UV/IR ayrımı

| Durum | Sonuç | Yorum |
|---|---|---|
| `m = 0`, dış momentum 0 | halka **ölçeksiz** → dim-reg'de **0** | UV **ve** IR kutupları birlikte gider |
| `m ≠ 0` (IR regülatör) | geriye **yalnızca** UV kutbu kalır | `1/(16π²ε)` |
| dış momentum off-shell | aynı UV kutbu | momentumdan bağımsız |

**Yasak çıkarım:** "ölçeksiz integral sıfır → UV diverjansı yok". Bu, Q52'nin uyardığı hatanın
tam olarak kendisidir ve burada **kullanılmamıştır**.

## 5. Grup faktörleri

| Faktör | Değer | Kaynak |
|---|---|---|
| Renk | **3** | kapalı kuark halkası: `tr_c[1] = N_c = 3` (main.tex:2193) |
| SU(2) | **2** | `ε_{αβ}ε^{αβ} = 2` (iki Q bağı) |
| Dirac izi | **2** | `Tr[k̸k̸k̸k̸P] → 2k⁴` |
| Flavour | `Re tr[C_d Y_d† Y_d Y_d†]` | **değer atanmaz** |
| **Yerel toplam** | **12 = 2 × 3 × 2** | — |

## 6. Kutup sonucu

```
Γ^(1)_{ψH⁴}|_{1/ε} = (1/Λ) · (1/16π²ε) · 12 · Re tr[C_d Y_d† Y_d Y_d†] · ψ(H†H)²
```

* Katsayı `C_d` ve `Y_d`'ye **sembolik** bağlıdır; **hiçbir PTUM sayısı üretilmemiştir**.
* `C_d = 0` veya `Y_d = 0` ise kutup sıfır olur; kanonik metin bu değerleri **vermez**.
* Genlikte `γ₅` geçmez → **γ₅ şemasından bağımsızdır** (bu genlik için NDR/HV tartışması yoktur).
* İşaret ve `i` faktörleri konvansiyona bağlıdır; değişmez olan **kutbun varlığı** ve
  `|katsayı| = 12`'dir.

## 7. Boyut analizi (tutarlılık)

| Nesne | Boyut |
|---|---|
| Dış alanlar (`ψ + 4H`) | 5 |
| 5-nokta 1PI fonksiyonu | `4 − 5 = −1` |
| Hesap: `[1/Λ] + 3[y] + [iz] + [ölçü] − [4 propagator]` | `−1 + 0 + 4 + 4 − 8 = −1` ✓ |
| Karşıterim katsayısı `c_{A1}` | `5 − 5 = 0` (boyutsuz) ✓ |

## 8. Pozitif kontrol: boyut-3 kanal (`ψ H†H`)

| Düzen | `k²` katsayısı | kutle çarpımı | kutup |
|---|---|---|---|
| RR | 0 | **2** (`2m₁m₂`) | `m²/ε` |
| LL | 0 | 2 | `m²/ε` |
| RL | **2** | 0 | `m²/ε` (kuadratik kanal) |
| LR | 2 | 0 | `m²/ε` |

Sonuç: `Γ^{(1)}_{ψH²} ∝ (m_Q m_d/Λ)(1/16π²ε)[2 tr(C_dY_d) − 4 tr(C_dY_d†)]`.
Bu kanal **A1 değildir** ve Q50.1'in `lower_dimension_mixing` kaydındaki boyut-3 operatörü
hedefler; kutup üretiminin çalıştığını **kanıtlar**.

## 9. Sıfır çıkan integrallerin gerekçesi (istenen ayrım)

| Durum | Gerekçe türü |
|---|---|
| 10 adet A1-uyumsuz düzen | dış alan içeriği uyuşmuyor (seçim: dış içerik) |
| 4 adet A1-uyumlu ama sonlu düzen | **kiralite/Lorentz yapısı** (`P_R k̸ P_R = 0`) + **güç sayımı** (derece −2) |
| ölçeksiz limit | **dim-reg ölçeksizlik** (UV+IR iptali) — UV yokluğu **değil** |
| gauge iptali | bu genlikte gauge vertex'i **yok** (uygulanamaz) |
| flavour iptali | bu genlikte `C_d = 0` veya `Y_d = 0` **varsayılmadı** |

## 10. Sınırlar

* Yalnızca **bir ilmek**; iki-ilmek kanalları hesaplanmadı.
* Alan renormalizasyonları katılmadı (diverjan bacak düzeltmeleri eksik).
* Dış momentum bağımlılığı (form faktörleri) hesaplanmadı; yalnızca **kutup** çıkarıldı.
* `C_d`, `Y_d` sayısal değerleri yok.

## 11. Kapsam notu

Butun bu genlik **kosullu benchmark** hattina aittir (AS1-AS10). `C_d` ve `Y_d` degerleri kanonik
olarak verilmedigi icin kutup katsayisi bir **PTUM katsayisi degildir**; kanonik karar
`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalir.
