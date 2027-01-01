# Negatif Sonuç Analizi

> Negatif sonuç burada **başarısızlık olarak değil**, mekanizma atfı olarak raporlanır.
> Hangi sonucun **analitik** türetildiği, hangisinin **yalnızca nümerik** taramada göründüğü
> ayrı ayrı işaretlenmiştir.

## 1. Özet

Kanonik yüksek ölçekte (`V₀ = 1e64 GeV⁴`) quartik aktivasyon **görülmez**: 42 başlangıç
koşulunun 40'ı `OVERDAMPED_NO_OSCILLATION`, 1'i `NO_OSCILLATION_FIXED_POINT`
(`x₀=1, v₀=0`), 1'i `TRIVIAL_ZERO_SEED_INVARIANT` (`x₀=v₀=0`); **0** tanesi quartik.
Yani **42/42 satır salınımsızdır**.

## 2. Olası mekanizmaların ayrımı

| ID | mekanizma | durum | kanıt |
|---|---|---|---|
| **M1** | **Hubble damping baskılaması** | **ANALİTİK** + nümerik doğrulama | `3H_c/(2μ) = 4.286 > 1`; `h = 2.857`; minimum civarı `H/ω ≈ 2.02` |
| **M2** | **Doğal IC'de genlik yetersizliği (`e=1`)** | **ANALİTİK** | `x₀ = v₀ = 0 ⇒ E~ = 1 ⇒ x_max = √2 ⇒ R₄ = 1/2` (strict sınır) |
| M3 | Yetersiz ilk kinetik enerji (kick yok) | ANALİTİK sınır + NÜMERİK gözlem | `x_max = √(1+√((x₀²−1)²+2v₀²))`; pencere sınırı taramada ölçüldü |
| M4 | Threshold matching ile quartik koşulların uyumsuzluğu | **ANALİTİK** | eşik sonrası durum `ψ=ψ̇=0`; `|ψ|>√2ψ₀` için ek enerji gerekir |
| M5 | Kanonik parametre eksikliği | PROVENANS gözlemi | `λ_ψ`, `m_ψ`, `E_th` yalnızca mertebe/sembolik |
| **M6** | **Model denklemlerinin mekanizmayı desteklememesi** | **REDDEDİLDİ** | aynı denklemler düşük ölçekte `QUARTIC` üretir (13 satır) |

## 3. Analitik türetim (nümerikten bağımsız)

**M1.** `ω² = μ²(3x²−1)`; eşik civarında `x ≈ 1` için `ω = √2 μ`. `H_c = 4.0306×10^12 GeV`,
`μ = 1.4107×10^12 GeV` ⟹ `H/ω = 2.02 > 1` ⟹ salınım yok (overdamped). Bu, taramadan
**önce** bilinen bir sonuçtur; tarama yalnızca doğrular.

**M2.** Eşik sonrası klasik invariant durum `x₀ = 0, v₀ = 0`:
`E~ = 2v₀² + (x₀²−1)² = 1` ⟹ `x_max = √(1+√1) = √2` ⟹ `R₄ = x²/(x²+2) = 1/2`.
`R₄ > 1/2` strict olduğundan **doğal IC hiçbir zaman quartik-baskın değildir** — ve bu
`h = 0`'da da geçerlidir, yani sönümden bağımsızdır.

**M4.** `main.tex` eşik sonrası durumu `ψ ≈ 0` olarak verir; `|ψ| > √2 ψ₀` için gereken ek
enerji `ΔE = (λ_ψψ₀⁴/4)(2k²−1)² − (λ_ψψ₀⁴/4)` ile verilir ve threshold matching bunu
**sağlamaz**.

## 4. Yalnızca nümerik görülen sonuç

**M3.** Gereken minimum kick ve `V₀` sınırı (quartik satırların `1e59`'da bitip `1e60`'ta
sıfırlanması) analitik olarak kapalı formda türetilmedi; tarama ile ölçüldü. Bu sınır
`h ≲ 2.8×10⁻²` bölgesine karşılık gelir.

## 5. Enerji bütçesi: "enerji yok" değil

Eşikte Φ'nin kinetik enerji yoğunluğu `≈ 9.63×10⁻³ V₀ = 9.63×10^61 GeV⁴`; `x_max = 1.5√2`
için gereken ψ enerjisi `≈ 1.21×10^50 GeV⁴` — yani **~8×10^11 kat daha küçük**. Dolayısıyla
enerji **mevcut**; eksik olan (i) sönümün izin vermediği salınım ve (ii) modellenmemiş aktarım
kanalıdır. Bu, "enerji yetersiz" argümanının **kullanılmaması** gerektiğini gösterir.

## 6. Sonuç

Negatif sonuç **iki bağımsız analitik nedene** dayanır (M1, M2), tarama bunları doğrular
(M1 → 42/42 satır salınımsız; M2 → `h=0` kontrolünde bile doğal IC quartik değil). Model
denklemleri mekanizmayı destekler (M6 reddedildi), dolayısıyla bu bir "mekanizma yok"
sonucu **değildir**; parametre bölgesi sonucudur.
