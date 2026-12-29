# O4.4.3 — Doğrusal Olmayan Sınır ve Geçerlilik Devri

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure`

---

## 1. `G_nl` nedir?

`ψ₀ = √(μ²/λ)`, `ψ_min = √(m_ψ²/λ)` ve `μ² = m_ψ²(1 − ρ_norm²)` olduğundan

```
ψ₀/ψ_min = √(1 − ρ²)          G_nl = ln(ψ_min/ψ₀) = −½ ln(1 − ρ²)
```

`ρ = 0,99` için:

| Nicelik | Değer |
|---|---|
| `ψ₀/ψ_min` | **0.14106735979666** |
| `G_nl` | **1.9585177736258** |
| sembolik | `-log(1 - rho**2)/2` |

**φ tohumundan bağımsızdır:** `G_nl` yalnızca ψ normalizasyonuna bağlıdır; φ tohumu değişince
`ψ₀ = √(μ²/λ)` aynı kalır. Etiket: `MATHEMATICALLY_PROVEN`.

## 2. Üç ayrı sınır tanımı — karıştırılmamalı

| Tanım | İfade | Ne ölçer? |
|---|---|---|
| **D1** global derinlik | `abs(ψ) = √(m_ψ²/λ)` | `G_nl` e-kat bütçesinin hedefi; **O4.4.1/O4.4.2 karşılaştırmalarının kullandığı tanım** |
| **D2** yerel eşik | `abs(ψ) = √(abs(m_eff²(Φ(t)))/λ)` | Φ, Φ_c'ye yaklaşırken `m_eff² → 0` olduğundan bu ölçek **çöker** |
| **D3** kuvartik = kuadratik | `λψ² = 2·abs(m_eff²)` | doğrusal teşhisin bozulduğu nokta |

## 3. Ölçümler (kanonik φ tohumu ve iki eski tohum, `T_full`, n = 16001)

| φ tohumu | D1: t/T | D1: G | D3 derin bölge: t/T | D3: G | pencerenin doğrusal-olmayan kesri | ψ₀/ψ_min,yerel(t=0) | kuvartik/kuadratik (t=0) |
|---|---|---|---|---|---|---|---|
| rest | 0.0406 | 1.9593 | 0.0431 | 2.2296 | 95.9% | 0.99501 | 0.4950 |
| slowroll | 0.0291 | 1.9639 | 0.0319 | 2.2914 | 96.9% | 0.99501 | 0.4950 |
| canonical | 0.0299 | 1.9656 | 0.0326 | 2.2817 | 96.8% | 0.99501 | 0.4950 |

### 3.1 D1 ölçümü analitik değerle uyuşuyor
Global eşiğe ulaşıldığında ölçülen `G`, analitik `G_nl = 1.9585` değerinden yalnızca
**%0,4** fazladır (kanonik: 1.9656). Bu, `G_nl`'in
analitik türetiminin sayısal doğrulamasıdır.

### 3.2 D2 dejeneredir — fiziksel bir devir anı DEĞİLDİR
Kontrol kolu tohumu `t = 0`'da **yerel** eşiğin `99.5%`'inde
durur ve kuvartik terim kuadratiğin `49.5%`'i
kadardır. Bunun sebebi bir tesadüftür: `1 − ρ² = 0,0199` ile `2φ_offset + φ_offset² = 0,0201`
sayısal olarak neredeyse eşittir. Φ birkaç adımda `Φ_c`'yi geçerken `m_eff² → 0` olduğu için
yerel ölçek çöker ve D2 **ilk çözünür adımda** geçilir. Bu, ölçüm hatası değil, tanımın
dejenereliğidir.

### 3.3 Doğrusal rejim pencerenin çok küçük bir kısmında geçerlidir
Derin bölgede (`abs(Φ) < 0,5 Φ_c`) D3 geçişi `t/T ≈ 0.0326`
(G ≈ 2.28). Yani:

- ψ çözümü pencerenin **%96.8'inde** doğrusal değildir;
- `R_Q` integralleri (bkz. `ENERJI_AKTARIMI_KANONIK_O443.md` §6) tam olarak bu geç dönemden gelir;
- kuvartik/kuadratik oranı `T_c` sonunda 70, `T_full` sonunda
  `1.86e+116`'dir.

## 4. Üç ayrı ifade (karıştırılmamalı)

### 4.1 Doğrusal matematik sonucu — `MATHEMATICALLY_PROVEN`
Doğrusal denklemin çözümü vardır ve Sturm alt sınırı `G ≥ κΔτ − (3/2)∫H dt − ln 2` ile
kanıtlanabilir biçimde büyür. 8 büyüme satırında `G_lower` (15,1–58,0), `gereksinim + G_nl`'in
üzerindedir.

> **Uyarı:** bu bir **genlik büyümesidir**; "büyüme zorunlu" ifadesi yalnızca doğrusal rejim içindir.

### 4.2 Doğrusal geçerliliğin kaybı — `ANALYTICALLY_DERIVED`
`λψ² = 2·abs(m_eff²)` anından sonra denklem doğrusal değildir. Ölçüm §3.3'te.

### 4.3 Doğrusal olmayan akıbet — `UNRESOLVED`
`ψ_min` sonrası iki-alan (A dalı) entegrasyonu ve kuvartik doyum **bu hatta yapılmadı**.
`G_nl` yalnızca doğrusal aşamanın tavana kadar yeteceğini söyler; **ötesi hakkında hiçbir şey
söylemez**. Doğrusal sınırın ötesindeki büyüme **fiziksel tahmin olarak sunulamaz**.

## 5. Bilinmeyenler (kapanış yok)

1. `abs(ψ) > ψ_min(Φ)` sonrası kuvartik doyum ve ölçeklenme,
2. A dalının iki-alan entegrasyonu ve ψ'nin `H`'a geri tepkisi,
3. kuantum-tohumlu büyüme (P01 birincil kolu),
4. doğrusal çözümün geçerlilik sınırını aşan büyümenin fiziksel akıbeti.

## 6. O4.4.1 ile uyum

`O441_NONLINEAR.json → G_nl_table[0]` ile aynı sayı (`1.9585177736`), aynı türetim;
etiket `MATHEMATICALLY_PROVEN`. Yeni olan, D2/D3 tanımlarının ayrıştırılması ve doğrusal
geçerliliğin pencerenin yalnızca ~%3'ünde sağlandığının sayısallaştırılmasıdır.
