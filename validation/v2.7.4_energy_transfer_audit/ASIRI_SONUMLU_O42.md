# O4.2 — Aşırı Sönümlü (Adiabatik) Köşe: Analitik Kapatma Denemesi

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 2 sonu ve 6 (aşırı sönümlü bölgenin analitik ele alınması; madde 10 soru 5)
**Etiket:** `UNRESOLVED` — biçim kapanır, **değer** kapanmaz
**Kaynak JSON:** `O42_OVERDAMPED.json`

## 1. Rejim

`|m_eff| ≪ H` olduğunda `γ = ½(−3H + √(9H² + 4|m_eff²|))` ifadesinde iki terim birbirine çok yaklaşır ve
açılım kareköksüz bir biçime çöker:

    γ = |m_eff|²/(3H) · [1 − 4|m_eff|²/(27H²) + O((|m|/H)^4)]

Bu, denklemin **yapısını** kapatır: oran artık Φ(t)'nin bir fonksiyonelidir, karekök yoktur. Birikmiş üs de
aynı yaklaşıklıkta bir integraldir:

    G = ∫ |m_eff(t)|²/(3H) dt = (m_ψ²/(3H)) ∫ (1 − Φ(t)²/Φ_c²) dt

Bu ifadenin doğruluğu, aşırı sönümlü köşedeki satırlarda tam (kareköklü) γ'ya oranla 1.00002 mertebesinde
doğrulanmıştır. Yani **yaklaşıklık değil, cebir** doğrudur.

## 2. Neden değer kapanmıyor

İntegralde bilinmeyen tek şey `Φ(t)`'dir. O4.2'nin elinde Φ'nin penceredeki yörüngesi **yoktur**; onu
üretmek P01 kampanyasının işidir ve madde 9 bunu yasaklar. Bu yüzden yapılabilecek tek şey, Φ'nin pencere
boyunca alabileceği değer aralığından bir **çember** türetmektir — ve bu çember köşede çok geniştir.

| V₀ (GeV⁴) | m_ψ (GeV) | m_ψ/H | adiabatik limit geçerli | γ_formül/γ_tam | G (min) | G (başlangıç) | G (max) | G (periyot ort.) | periyot sayısı |
|---|---|---|---|---|---|---|---|---|---|
| 1e+61 | 1e+11 | 0.9609 | hayır | 1.002037 | 0.4384 | 0.9018 | 41.5167 | 11.4624 | 58.6 |
| 1e+63 | 1e+11 | 0.0961 | evet | 1.000020 | 0.0439 | 0.0904 | 4.5364 | 1.1462 | 586.1 |
| 1e+63 | 1e+13 | 9.6089 | hayır | 1.173911 | 4.0228 | 7.6980 | 121.3614 | 114.6238 | 5.9 |
| 1e+64 | 1e+11 | 0.0304 | evet | 1.000002 | 0.0139 | 0.0286 | 1.4359 | 0.3625 | 1853.3 |
| 1e+64 | 1e+13 | 3.0386 | hayır | 1.020015 | 1.3742 | 2.8016 | 88.1226 | 36.2472 | 18.5 |

(`λ_ψ` bu tabloda görünmez: `G` üzerinde etkisi yoktur, çünkü hem γ hem gereksinim yalnızca `m_ψ/H`'ye bağlıdır;
`λ_ψ` yalnızca `ψ_0 = √(|m_eff²|/λ_ψ)` üzerinden **gereksinimi** kaydırır.)

## 3. Sayıların okunması

- **`G_min` ↔ `G_max` arası 95× ile 103× arasında değişir.** Bu, Φ'nin pencerede nerede durduğuna bağlıdır:
  Φ ≈ Φ_c'de kalan bir yörünge neredeyse hiç büyüme üretmez, Φ ≈ 0'a inen bir yörünge maksimumu alır.
- **`G_başlangıç`** (Φ = 0.99 Φ_c) çemberin alt ucuna yakındır: `m_eff²` burada küçüktür.
- **`G_periyot ortalaması`**, Φ'nin tam bir periyot boyunca harmonik gibi salındığı varsayımıyla alınan
  ortalamadır; gerçek yörünge harmonik değildir, çünkü `V_eff` plato biçimindedir.
- `V₀ = 1e61`, `m_ψ = 1e11` satırında `m_ψ/H = 0.96`: bu **aşırı sönümlü değil**, sınırda bir rejimdir ve
  adiabatik açılım orada %0.2 hata verir (kabul edilebilir, ama köşe sayılmamalı).
- Gerçekten aşırı sönümlü satırlar `V₀ ≥ 1e63`, `m_ψ = 1e11` olanlardır; orada `m_ψ/H ≤ 0.1` ve
  `γ_formül/γ_tam = 1.00002`.

## 4. Cevap (madde 10, soru 5)

**Biçim kapanır, değer kapanmaz.** Analitik ifade tam olarak yazılabilir ve doğrulanabilir; fakat pencere
içinde 5.86 ile 1853.3 Φ-periyodu bulunduğu için katsayı ne sabittir ne de ortalaması alınabilir: `Φ(t)`
bilinmeden `G` belirlenemez. Kapatma, ancak arka planın entegre edilmesiyle (yani bir P01 kampanyasıyla)
mümkündür; O4.2'de yasaktır. Durum `UNRESOLVED`'dır — "erişilemez" değil, **kapatılmamış**.

Bu, kararsız (unresolved) dokuz satırın üçünün neden kararsız olduğunu da açıklar: o satırlarda çember
`G_alt = 0.438` ile `G_üst = 41.5` arasındadır ve gereksinim (`req = 0.99` ile `2.14`) tam ortasına düşer.

## 5. Bu belgenin kanıtlamadığı şeyler

- Aşırı sönümlü köşede `G`'nin gerçek değeri **bilinmiyor**; yalnızca aralığı biliniyor.
- Adiabatik açılımın ikinci mertebesi (`−4|m_eff|²/(27H²)`) yalnızca `m_ψ/H ≤ 0.1` satırlarında test edildi.
- `Φ(t)`'nin harmonik varsayımıyla alınan periyot ortalaması bir **model**dir, gözlem değil.
- Hiçbir satırda geri tepme hesaplanmadı; doyuma ulaşan satırlarda arka plan zaten tutarsızdır
  (bkz. `ENERJI_AKTARIMI_O42.md` §5.2).
