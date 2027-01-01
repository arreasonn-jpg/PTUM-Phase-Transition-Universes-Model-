# Yüksek Ölçekli Threshold-Matched Rejim Analizi

> Kapsam: `V₀ = 10^64 GeV⁴` (makalenin threshold-matched benchmark'ı). Bu bir **koşullu
> benchmark**'tır; kanonik parametre *noktası* olarak işaretlenir ama PTUM kanıtı değildir.

## 1. Kaynak doğrulaması

| nicelik | kaynak | doğrulama |
|---|---|---|
| `V₀ = 10^64 GeV⁴` | `PTUM_CLAIM_BOUNDARY.md:68`, `main.tex:950` | ✅ bulundu (çapa QFA-A18) |
| `Φ_c = E_th/√α` | `main.tex:371` | ✅ (QFA-A20) |
| `m_ψ = 10^13 GeV` | `main.tex:1242` | ✅ (QFA-A17) |
| `λ_ψ ~ 0.1` | `main.tex:841` | ✅ (QFA-A14) |
| `3H_{c,V}/(2μ) ≈ 3.50`, `3H_c/(2μ) ≈ 4.29` | `main.tex:378` | ✅ (QFA-A19) |
| `Φ_c` uç noktası | `0.9862280831209068 M_Pl` (ε_H=1) | ✅ kullanıldı |

## 2. Bağımsız yeniden hesap

| nicelik | yeniden hesap | kayıtlı | bağıl fark |
|---|---|---|---|
| `μ = √|m_eff²|` | `1.4107×10^12 GeV` | — (TASK1 `1×10^13`) | faktör 7.1 |
| `ψ₀ = √(μ²/λ_ψ)` | `4.4609×10^12 GeV` | `~10^13 GeV` (mertebe) | faktör 2.2 |
| `H_c` (ε_H=1) | `4.0306×10^12 GeV` | — | — |
| **`3H_c/(2μ)`** | **`4.2858`** | `≈4.29` | **−0.10%** ✅ |
| `3H_{c,V}/(2μ)` | `3.4994` | `≈3.50` | −0.02% ✅ |
| `3H_*/(2μ)` (plato) | `25.21` | `≈25` | +0.8% ✅ |

**Sonuç:** `main.tex:378`'deki üç oran, bağımsız modülle **birebir** yeniden üretildi.

## 3. Eski kayıtlarla uzlaştırma

| kayıt | değer | neden farklı |
|---|---|---|
| `TASK1_FINDINGS_SUMMARY.md` | `3H/(2ω) = 1.33`, kritik `V₀ = 1.58×10^63` | orada `μ = 10^13 GeV` varsayılmış; kanonik `μ = 1.4107×10^12` ile kritik `V₀` **`5.444×10^62`** olur |
| `PTUM_SCIENTIFIC_CORRECTIONS` | oran `4.87` | potansiyel-tabanlı oran + `Φ_c = 1.387 M_Pl` (slow-roll uç noktası) kullanılmış; `H_c` yerine `H_V` |
| `PTUM_THEORETICAL_INVENTORY` | "1e64, kritikten 6.3× büyük" | aynı `μ=10^13` farkı; kanonik oran `V₀/V₀,crit = 18.4` |

Bu farklar **çelişki değil, farklı parametre noktalarıdır**; hepsi `QFA_DERIVED_QUANTITIES.json`
içinde sayısal olarak kayıtlıdır.

## 4. Analitik sonuç: iki bağımsız baskılama

**(i) Sönüm.** `3H_c/(2μ) = 4.286 ≫ 1` ⟹ eşik civarında salınım yok. Kanonik `h = H_c/μ = 2.857`;
`ω/μ = √(3x²−1)` olduğundan `ω > H` için `x > 1.747` gerekir — yani eşik civarındaki
`x ~ 1` bölgesinde **H > ω**.

**(ii) Doğal başlangıç koşulunun tam sınırda olması.** `ψ = ψ̇ = 0` (eşik sonrası klasik durum):

```
E~ = 2v0^2 + (x0^2-1)^2 = 1  ->  x_max = √2  ->  R4 = x²/(x²+2) = 1/2
```

`R₄ > 1/2` **strict** bir eşitsizliktir; doğal IC **tam olarak** sınırda kalır ve hiçbir zaman
quartik-baskın olmaz. Bu sonuç sönümden **bağımsızdır** (h=0'da da geçerlidir).

## 5. Sayısal tarama (kanonik nokta)

`V₀ = 1e64`, 42 başlangıç koşulu (`x₀ ∈ {0…5}`, `v₀ ∈ {0…8}`), `τ_end = 40`:

| rejim | satır |
|---|---|
| `OVERDAMPED_NO_OSCILLATION` | **40** |
| `NO_OSCILLATION_FIXED_POINT` (`x₀=1, v₀=0`) | 1 |
| `TRIVIAL_ZERO_SEED_INVARIANT` (`x₀=v₀=0`) | 1 |
| `QUARTIC` | **0** |

Hiçbir satırda yarım çevrim oluşmadı (`tail_R4 = None`): alan ya `x = 0`'da kalır (invariant
kontrol) ya da sönümle tek adımda minimuma iner. Bu, **kayıtlı 0 quartik satır** bulgusuyla
uyumludur.

## 6. Sönümden kaçış denemesi

`H(t)` profili `h(τ) = h_c/(1+1.5 h_c τ)` (madde-benzeri azalan sönüm) ile tekrarlandı:
9/9 satır `NON_QUARTIC`, `tail_Q ≈ 1.00` — alan minimuma (`x≈1`) iner ve orada kuadratik
salınım yapar. **Sönümün kendiliğinden azalması quartik rejimi kurtarmaz.**

## 7. Karar

`THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION` — yüksek ölçekli threshold-matched
benchmark'ta quartik rejim **aktive olmaz**; nedeni analitik olarak `H ≳ ω` ve doğal IC'nin
`R₄ = 1/2` sınırında kalmasıdır.
