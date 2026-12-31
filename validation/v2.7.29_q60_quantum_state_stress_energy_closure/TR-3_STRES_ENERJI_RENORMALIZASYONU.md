# TR-3 - Stres-Enerji ve Yeniden Normalleştirme

Kanıt: `evidence/Q60_STRESS_ENERGY.json`, `Q60_STATE_AND_CUTOFF.json`.

## 1. Ölçülen büyüklük

Kanonik değişken `X = a^{3/2}ψ`, `ω² = k²/a² + m_eff²`. Fiziksel momentuma
(`p = k/a`) geçerek

```
ρ = (1/4π²) ∫₀^Λ dp p² ( |Ẋ - (3/2)hX|² + ω²|X|² )
p_ψ = (1/4π²) ∫₀^Λ dp p² ( |Ẋ - (3/2)hX|² - (p²/3 + m²)|X|² )
⟨ψ²⟩ = (1/2π²) ∫₀^Λ dp p² |X|²
```

(birimler `μ⁴`, `μ⁴`, `μ²`). Mod seti `p/μ ∈ [10⁻³, Λ]`, 601 log-düzgün nokta,
`Λ/μ ∈ {2,4,8,16,32,64,128,256}`. Değerlendirme `t_i`'de (durum analitik
olarak bilinir; evrim hatası yok).

## 2. UV yapısı (S6)

| Λ/μ | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 |
|---|---|---|---|---|---|---|---|---|
| `ρ_çıplak/μ⁴` | 5.45 | 43.6 | 350 | 2.82e3 | 2.33e4 | 2.08e5 | 2.23e6 | 2.96e7 |

`c₄Λ⁴+c₂Λ²+c_ln lnΛ+c₀` fiti (en küçük kareler, 8 nokta):

```
c₄ = +6.396e-3,  c₂ = +32.65,  c_ln = -8.287e3,  c₀ = +1.079e4
en büyük bağıl artık = 3.3e-4
```

**Analitik çapa (kontrol C12):** düz uzay limitinde beklenen katsayı
`1/(16π²) = 6.3326e-3`; ölçülen `6.3959e-3`, fark %1.0. Bu, `Λ⁴` teriminin
gerçekten vakum enerjisi olduğunu ve integral ölçüsünün doğru kurulduğunu
gösterir.

Yerel üs (Λ=256'da) 3.58'dir; 4'e yaklaşması `c₂Λ²` teriminin katkısıyla
yavaşlar — bu bir hata değil, fit yapısının sonucudur (raporda üs, katsayıların
yerine geçirilmez).

## 3. İkinci mertebe adiyabatik çıkarma

`ρ^(2)`, `X₂ = (2W₂)^{-1/2}exp(-i∫W₂)`, `W₂ = Ω - Ω̈/(4Ω²) + 3Ω̇²/(8Ω³)` ile
aynı integrandta hesaplanır (`Ω²`'nin ilk iki türevi analitik; `Ẇ₂` 5-nokta
Richardson sonlu farkı).

Bastırma oranı `|ρ_çıplak - ρ^(2)|/|ρ_çıplak|`:

| Λ/μ | 2 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|
| oran | 1.0e-6 | 5.5e-6 | 2.1e-5 | 7.3e-5 | 1.8e-4 | 1.7e-4 |

**Dürüst sınır (sonlu fark duyarlılığı).** Adım çalışması (`τ` türevi için
kullanılan sonlu fark ölçeği 1, 2, 4): `ρ_ren = -34.898, -35.189, -35.781 μ⁴`
→ bağıl yayılım **%2.5** (Λ=64). Λ≥128'de bu temsil hatası büyür; bu nedenle
raporda yalnızca `Λ ≤ 64` yorumlanır ve `Λ=128, 256` satırları bilgi olarak
tutulur.

**Kalan terimin yapısı (dikkat).** Çıkarma sonrası kalan terim Λ ile **hâlâ
büyür**: `-7.8e-6` (Λ=2) … `-34.9` (Λ=64) `μ⁴`. Artış oranı Λ⁴'ten yavaş,
Λ²'den hızlıdır (yerel üs 4.9 → 3.0). Bunun iki kaynağı ayrılabilir:

1. **IR bölgesi.** `p ≲ |m_eff| ≈ 77μ` modlarında `h/p` küçük değildir
   (`h_i=15.94μ`), adiyabatik seri asimptotik değildir; kalan terimin büyük
   kısmı buradan gelir. Bu, çıkarmanın değil **açılımın** sınırıdır.
2. **Temsil.** Λ≥128'de sonlu fark hatası baskındır (yukarıdaki adım çalışması).

Bu nedenle Q60 hiçbir yerde "çıkarma kesme bağımlılığını giderdi" demez;
ölçülen şey **bastırmanın büyüklüğüdür** (1e-6 … 1.7e-4).

**Mertebe muhasebesi.** 4B'de standart yapı: `Λ⁴` ↔ mertebe 0, `Λ²` ↔ mertebe 2,
`lnΛ` ↔ mertebe 4. Sonlu bir `<T_μν>` için hem durumun hem çıkarmanın
**4. mertebeye** kadar gitmesi gerekir. Kanonik metin 4. mertebe terimleri ve
`R²` katsayılarını vermez (S1: `NOT_SPECIFIED`); v2.6 da karşı terimler için
`DERIVED` (ispatlanmış değil) diyor.

## 4. Durum bağımlılığı (S7) — asıl bulgu

Her dal için `Δρ(Λ) = ρ_dal - ρ_B0` ölçüldü; 5 terimli model
`c₄Λ⁴+c₃Λ³+c₂Λ²+c_ln lnΛ+c₀` ile fit edildi.

| Dal | üst dekad üssü | c₃ | c₂ | c₄ / c₄(çıplak) |
|---|---|---|---|---|
| B1 (mertebe 1) | 3.08 | +0.014 | -0.52 | -0.4% |
| B2 (mertebe 2) | yakınsak | ~0 | +0.019 | 5e-5 |
| B3 (`|β|²~p⁻⁴`) | 3.08 | +0.079 | +3.5 | -0.4% |
| B4 (`|β|²` sabit) | 3.51 | +0.274 | +17.6 | **+90%** |

Okunuşu:

1. `Λ⁴` katsayısı adiyabatik dallarda **durumdan bağımsızdır** (%-0.4 ve 5e-5),
   Hadamard dışı dalda **%90 değişir** → durumdan bağımsız hiçbir çıkarma
   B4'ü sonlu yapamaz. Bu, B4'ün reddinin sayısal gerekçesidir (**N12**).
2. B1 ve B3 farkları `Λ³` ile büyür: bu dallar mertebe-1/mertebe-0 davranışı
   gösterir, yani "adiyabatik" olmaları yeterli değildir; **hangi mertebeye
   kadar** adiyabatik oldukları ölçülebilir bir fark yaratır (**N13**).
3. Yalnızca ikinci mertebe adiyabatik olan B2'nin B0'a göre farkı yakınsar.

## 5. Önceki paketlerle hüküm

- v2.5 `RENORMALIZED_STRESS_ENERGY_AUDIT` = **DEFINED_NOT_CERTIFIED**.
- v2.6 `SCHEME_DEPENDENCE_TABLE` = **DEFINED_NOT_CERTIFIED**, 11 ölçütten 5'i.
- v2.6 `MATHEMATICAL_RECIPE_AND_LIMITS`: karşı terimlerin ve şema
  bağımlılığının non-lokallik argümanı **DERIVED** (ispatlanmış değil).

Q60 bu hükümleri değiştirmez. Kattığı: `Λ⁴` katsayısının analitik değerle
%1 içinde ölçülmesi, durum bağımlılığının **üs olarak** ölçülmesi, `Λ⁴`
katsayısının adiyabatik dallarda durumdan bağımsız olduğunun gösterilmesi ve
sonlu fark duyarlılığının açıkça raporlanması.

## 6. Karar

`STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED` ve
`LEADING_DIVERGENCE_COEFFICIENT_MEASURED`.

`⟨T_μν⟩` bu pakette **tanımlanmış ve sonlu bir büyüklük olarak ilan edilmez**.
Raporlanan her `ρ_ren` sayısı, kullanılan şema (mertebe 2) ve kesme (`Λ`)
etiketiyle birlikte verilir; hiçbiri "vakum enerjisi" olarak adlandırılmaz.
