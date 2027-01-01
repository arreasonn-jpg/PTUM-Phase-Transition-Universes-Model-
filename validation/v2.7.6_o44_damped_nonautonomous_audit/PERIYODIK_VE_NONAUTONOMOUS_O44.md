# O4.4 — B: Periyodik, Yavaş Değişen ve Genel Non-Otonom Rejimler; Yöntem Gerekçesi

**Kapsam.** Hangi rejimde hangi yöntemin geçerli olduğunun belirlenmesi, katsayı değişim hızının, periyot
uzunluğunun ve yaklaşıklık hatasının hesaplanması, yerel Floquet üssünün kampanya büyümesiyle
**eşitlenmemesi**. Kaynak: `O44_METHODS.json`, `O44_SYNTHETIC.json`.

**Etiket:** rejim sınıflandırması `ANALYTICALLY_DERIVED`; yöntem doğrulamaları `NUMERICALLY_REPRODUCED`.

---

## 1. Üç rejim ve ayırt edici ölçüt

| Rejim | Matematiksel koşul | Yöntem | PTUM'da durum |
|---|---|---|---|
| **Tam periyodik** | `m_eff²(t+T) = m_eff²(t)` **ve** `H(t+T) = H(t)` | Floquet / monodromy, `σ = (1/T) ln|ρ|` | **Hiçbir satırda sağlanmaz** |
| **Yavaş değişen** | `ε_adiab = max_t |Ω̇|/Ω² ≪ 1` | yerel Floquet / adyabatik: `G = ∫γ(H,|m²|)dt`, hata `O(ε)` | 15 geometrinin **0**'ında geçerli |
| **Genel non-otonom** | periyodik değil **ve** `ε_adiab ≳ 1` | log-norm (Grönwall) üst sınırı + temel matris (sayısal, tam) | 6 geometride; 9 geometride pencere alt-periyot (donmuş katsayı) |

## 2. PTUM arka planı tam periyodik olamaz — kanıt

Einstein denklemi: `Ḣ = −(Φ̇² + ψ̇²)/(2M_Pl²) ≤ 0`. `Φ` salınım yaptığı sürece `Ḣ < 0` ve `H(t)` **kesin
azalan**dır; `H(t+T) = H(t)` ancak `Ḣ ≡ 0` (yani `Φ̇ = ψ̇ = 0`) ile mümkündür, ki o zaman salınım da yoktur.
Dolayısıyla:

> **PTUM arka planına Floquet teorisi uygulanamaz.** Uygulanabilir olan yalnızca onun yerel/adyabatik
> yaklaşıklığıdır ve o da §3'te görüleceği gibi bu ızgarada geçersizdir.

Ölçüm (`dlnH_over_one_period`, `O44_METHODS.json`): salınım yapan 6 geometride bir periyot içinde `ln H`
değişimi **1.16 – 1.61**; yani bir periyotta `H` %68 – %80 değişir. Alt-periyot pencerelerinde değer
`1.4e−14 – 2.3e−1` arasındadır (pencere periyottan kısa olduğu için).

## 3. Adyabatiklik parametresi — ölçülen değerler

Tanım: `ε_adiab = max_t m_Φ / |Ω(t)|`, `Ω² = Ω²_χ`. Bu, katsayının değişim hızının yerel frekansa oranıdır
(`|Ω̇|/Ω² ~ m_Φ/Ω`). Değerler:

| V₀ | m_ψ | pencere/periyot | ε_adiab | rejim |
|---|---|---|---|---|
| 1e55 | 1e11 | 0.0586 | 0.611 | alt-periyot |
| 1e58 | 1e11 | 1.853 | **3.20** | genel non-otonom |
| 1e61 | 1e11 | 58.61 | **3.94** | genel non-otonom |
| 1e61 | 1e13 | 0.586 | 5.30 | alt-periyot |
| 1e63 | 1e11 | 586.1 | **3.44e+2** | genel non-otonom |
| 1e63 | 1e13 | 5.861 | **1.72** | genel non-otonom |
| 1e64 | 1e11 | 1853 | **3.44e+2** | genel non-otonom |
| 1e64 | 1e13 | 18.53 | **5.30** | genel non-otonom |
| 1e64 | 1e15 | 0.185 | 5.90e+2 | alt-periyot |

Genel non-otonom satırlarda `ε_adiab = 1.72 – 344`: **adyabatik okuma geçersizdir** (sentetik kontrollerde
`ε > 2` için hata `≥ 1e−2`, bkz. `SENTETIK_KONTROLLER_O44.md §4`). Alt-periyot pencerelerde ise katsayılar
pratikte donmuştur ve sabit katsayılı çözüm geçerlidir.

## 4. Geçerli yöntemler ve gerekçeleri

| Yöntem | Ne verir | Geçerlilik | O4.4'te kullanımı |
|---|---|---|---|
| **Log-norm / Grönwall** | kesin **üst** sınır, keyfî `H(t)`, `m²(t)` | periyodiklik gerekmez; `κ₀` sabit olmalı | `G_upper_rigorous` (tüm satırlar) |
| **Temel matris + tekil değerler** | kesin **sonlu zamanlı** büyüme, iki bağımsız sayısal yol | katsayılar verili | `G_exact_*` (tüm satırlar) |
| **Sturm karşılaştırma** | kesin **alt** sınır (`Ω² ≤ −κ² < 0` iken) | tek bir negatif aralık; hizalanmış tohum | `G_lower_sturm` |
| **Riccati** (`r = ψ̇/ψ`) | genlik üssü `∫r dt` | `ψ` sıfırdan geçerse kutup → geçersiz | kullanılmadı (salınımda kutuplu) — gerekçe kayıtlı |
| **Adyabatik / yerel Floquet** | kestirim `∫γ dt` | `ε_adiab ≪ 1` | yalnızca **kestirim** olarak raporlanır |
| **Floquet üssü** | periyodik katsayı üssü | tam periyodiklik | **kullanılmadı** (§2) |

**Kritik ayrım.** Hiçbir yerde `γ(t)` yerel değeri "kampanya büyüme oranı" olarak sunulmaz. `∫γ dt` bir
**kestirim**tir; teorem olan iki ifade `G ≤ min_{κ₀}∫μ dt` (üst) ve `G ≥ κ₀... ` (alt, §5) ifadeleridir.
`O44_CLAIMS.json` içinde `O44-5` ve `O44-8` bu ayrımı taşır.

## 5. Alt sınırın tam ifadesi ve varsayımları

`χ = a^(3/2)ψ` çerçevesinde, bir `[t₁, t₂]` aralığında `Ω²(t) ≤ −κ_min² < 0` ve tohum hizalı
(`χ(t₁) ≥ 0`, `χ̇(t₁) ≥ 0`) ise, `χ̈ = |Ω²|χ ≥ κ_min² χ` karşılaştırması

```
χ(t₂) ≥ χ(t₁) cosh(κ_min (t₂ − t₁))
```

verir. `ψ = a^(−3/2)χ` ile:

```
G_ψ ≥ κ_min Δτ − (3/2)∫ H dt − ln 2
```

**Varsayımlar:** (i) `Ω²` aralık boyunca kesin negatif; (ii) tohum `(ψ₀, 0)` — bu durumda
`χ₀ = a^{3/2}ψ₀ > 0`, `χ̇₀ = a^{3/2}(ψ̇ + 1.5Hψ) = 1.5Ha^{3/2}ψ₀ > 0` hizalanmıştır; (iii) `κ_min`
aralığın gerçek minimumudur — sayısal örnekleme nedeniyle **%1 güvenlik payı** uygulanır
(`kappa_safety_margin`).

## 6. Yöntemlerin sentetik doğrulaması

| Kontrol | Karşılaştırma | Sonuç |
|---|---|---|
| Sabit pozitif kütle (iki rejim) | kapalı form vs `DOP853` | maks. bağıl hata `1.2e−15`, `1.6e−15`; sınır ihlali yok |
| Sabit negatif kütle | kapalı form vs sayısal | `2.5e−15`; `G = γT` tam |
| Periyodik kütle (Mathieu, `H = 0`) | birinci mertebe `εω₀T/4 = 6.2832` vs tam `6.2731` | bağıl hata **%0.16** |
| Periyodik kütle + sönüm | iki bağımsız sayısal yol | uyum `< 1e−3`; sınır ihlali yok |
| Yavaş değişen kütle+H | adyabatik integral vs sayısal | `ε ≤ 0.8` için hata `< 1e−3`, `ε ≥ 2` için `> 1e−2` |
| Periyodik olmayan quench | iki matris üstel çarpımı (tam) vs adım çarpımı | bağıl hata `0` |
| Her durumda log-norm üst sınırı | sayısal büyüme ≤ `∫μ` | **hiç ihlal edilmedi** |

## 7. Varsayımlar ve geçerlilik

| Varsayım | Not |
|---|---|
| Katsayılar verili (arka plan modeli) | `H(t)`, `m²(t)` tek-alan FRW çözümünden gelir; ψ geri tepkisi yok |
| `m_Φ` yerel katsayı değişim hızının ölçüsü | `ε_adiab` tanımı buna dayanır; salınım genliği küçüldükçe hız `m_Φ`'ye yaklaşır |
| Log-norm normu `W = κ₀²ψ² + ψ̇²` | fiziksel enerji değil; sınır bu normda geçerli |
| Sturm alt sınırı | yalnızca tek bir negatif aralık için kesin; aralıklar birleştirilirse `CONDITIONALLY_SUPPORTED` olur |

**Karşı örnek (yöntem seçiminin neden önemli olduğu).** `(V₀, m_ψ) = (1e61, 1e11)` satırında sabit-`H`
kapısı `G_upper = 41.5` verir; zamana bağlı kesin hesap `G_exact = 136.3` verir. Aradaki **94.8 e-kat**
fark, yöntem seçiminin (sabit `H` vs zamanla değişen `H`) doğrudan sonucudur ve "kapı" değerinin kampanya
büyümesi olarak okunamayacağını gösterir.

## 8. Sonuç

1. PTUM arka planı **tam periyodik değildir**; Floquet üssü kampanya büyümesi olarak kullanılamaz
   (`ANALYTICALLY_DERIVED`, `O44-9`).
2. Adyabatik okuma bu ızgarada geçersizdir (`ε_adiab = 1.72 – 344`); yalnızca alt-periyot pencerelerde
   donmuş-katsayı yaklaşımı geçerlidir.
3. Teorem düzeyinde iki ifade vardır: log-norm üst sınırı ve Sturm alt sınırı; ikisi de keyfî zamana bağlı
   katsayılarla çalışır (`MATHEMATICALLY_PROVEN`).
4. Sentetik kontroller yöntemlerin doğruluğunu ve sınırın hiç ihlal edilmediğini gösterir.
