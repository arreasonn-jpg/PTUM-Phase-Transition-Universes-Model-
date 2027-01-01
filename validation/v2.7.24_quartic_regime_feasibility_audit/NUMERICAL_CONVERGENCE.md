# Nümerik Doğrulama ve Yakınsama

> Kapsam: **tek-alan indirgenmiş denklemi** `x'' + 3h(τ)x' − x + x³ = 0`. Bu bir yeni
> Stage-5 kampanyası değildir; inhomojen mod, kuantum seed, 3B lattice **çalıştırılmadı**.

## 1. Seçilen noktalar

| etiket | `V₀` | `x₀` | `v₀` | `h` |
|---|---|---|---|---|
| `high_scale_kick` | `1e64` | 0 | 5 | 2.857 |
| `near_critical` | `1e63` | 3 | 0 | 0.904 |
| `intermediate` | `1e62` | 5 | 5 | 0.286 |
| `moderate_damping` | `1e60` | 5 | 5 | 0.0286 |
| `low_scale_control_quartic` | `1e56` | 5 | 5 | 2.86×10⁻⁴ |
| `low_scale_kick` | `1e56` | 0 | 5 | 2.86×10⁻⁴ |

## 2. İki (üç) integratör karşılaştırması

| nokta | DOP853 | RK45 | Radau | sınıf uyumu | `max ΔQ/Q` |
|---|---|---|---|---|---|
| high_scale_kick | OVERDAMPED | OVERDAMPED | OVERDAMPED | ✅ | 0 |
| near_critical | INSUFFICIENT | INSUFFICIENT | INSUFFICIENT | ✅ | 0 |
| intermediate | NON_QUARTIC (Q=1.0000) | aynı | aynı | ✅ | 2.5×10⁻¹³ |
| moderate_damping | NON_QUARTIC (Q=3.0027) | aynı | aynı | ✅ | 3.7×10⁻⁹ |
| low_scale_control_quartic | **QUARTIC** (Q=18.6755) | aynı | aynı | ✅ | 1.4×10⁻⁸ |
| low_scale_kick | NON_QUARTIC (Q=5.8117) | aynı | aynı | ✅ | 7.6×10⁻⁹ |

Üç bağımsız integratör **aynı** sınıflandırmayı verir; `Q` farkı ≤ `1.4×10⁻⁸`.

## 3. Tolerans duyarlılığı

`rtol ∈ {10⁻⁷, 10⁻⁹, 10⁻¹¹}` (üç nokta): sınıflandırma **değişmedi**, `Q`'nun en ince
seviyeye göre bağıl değişimi **0** (kayan nokta düzeyinde).

## 4. Çıktı ızgarası duyarlılığı

`n_out ∈ {2001, 8001, 32001}` (üç nokta): sınıflandırma **değişmedi**, `ΔQ/Q = 0`.
Not: `n_out = 1201` ile ilk denemede yarım-çevrim ortalamaları **biaslı** çıktı
(`w = 0.27` yerine `0.35`); bu nedenle `Δτ = 0.005` (kanonik 4001/20 ile aynı çözünürlük)
seçildi ve bias kaydı burada **açıkça** tutuldu.

## 5. Başlangıç koşulu duyarlılığı

`(x₀, v₀) → (1 ± 10⁻³)(x₀, v₀)`: üç noktada da sınıflandırma **kararlı**. Sınır
bölgelerinde (ör. `V₀ = 1e59`, `x₀ = 5`, `v₀ ≈ 0`) sınıflandırmanın ince ayarlı olduğu
`PARAMETER_WINDOW_SCAN.md`'de ayrıca belirtilmiştir.

## 6. Enerji ve korunum

`h = 0` (Minkowski) kontrollerinde:

| `x₀` | `v₀` | enerji drifti | residual | `x_max` (nümerik) | `x_max` (analitik) | bağıl hata |
|---|---|---|---|---|---|---|
| 0 | 5 | 1.7×10⁻¹⁰ | 1.0×10⁻⁸ | 2.8533188147 | 2.8533188445 | 1.0×10⁻⁸ |
| 5 | 5 | 9.5×10⁻⁹ | 3.6×10⁻⁷ | 5.1009794961 | 5.1009795144 | 3.6×10⁻⁹ |
| 3 | 0 | 2.7×10⁻¹⁰ | 1.5×10⁻⁸ | 3.0000000000 | 3.0000000000 | 0 |

Sönümlü koşularda `dE~/dτ = −12 h x'²` bağıntısı ayrık türevle karşılaştırıldı; residual
`O(10⁻⁵)` mertebesinde (ızgaraya duyarlı, beklenen).

## 7. Artefakt kontrolü

* Sınıflandırma 3 solver × 3 tolerans × 3 ızgara altında **aynı** → sonuç sayısal artefakt
  değildir.
* `λ_ψ ∈ {0.01, 0.1, 1.0}` ile `x`-dinamiği **birebir** aynı (`x_max = 0.99992818`), yani
  sonuç `λ_ψ` seçimine bağlı değildir (analitik beklenti).
* `h = 0`'da enerji korunumu `10⁻⁹` düzeyinde → integratör güvenilir.

## 8. Nümerik güven düzeyi

**Yüksek (bu problem için).** Sınırlar: (i) tek-alan indirgenmiş model, (ii) donmuş
`H` ve `|m_eff²|` (azalan-`H` varyantı ayrıca test edildi), (iii) kuantum vakum seed'i ve
inhomojen modlar yok. Bu sınırlar **sınıflandırmanın değil, fiziğin** kapsamını daraltır.
