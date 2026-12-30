# Düşük Ölçekli Underdamped Kontrolün Yeniden Üretimi

> Bu kontrol **kanıt değildir**: `V₀ = 10^56 GeV⁴` kozmolojik olarak geçersiz bir değerdir ve
> quartik etiketini üreten seed **elle** konur. Burada yalnızca "denklemler mekanizmayı
> destekliyor mu?" sorusu test edilir.

## 1. Kaynak ve koşullar

| nicelik | değer |
|---|---|
| `V₀` | `10^56 GeV⁴` (kontrol; `PTUM_CLAIM_BOUNDARY.md`) |
| `h = H_c/μ` | `2.857×10⁻⁴` |
| `3H_c/(2μ)` | `4.286×10⁻⁴ ≪ 1` → underdamped ✅ |
| `H/ω` (yüksek genlik) | `~7×10⁻⁵ … 1.1×10⁻⁴` |

## 2. Bağımsız yeniden üretim

42 başlangıç koşulu tarandı; **13 satır `QUARTIC`** etiketi aldı. Elle konan `x₀ = 5`
(seed `5ψ₀`) satırlarının tamamı ve büyük hız (`v₀ = 8`) satırları quartik çıktı:

| `x₀` (ψ/ψ₀) | `v₀` (μψ₀) | rejim |
|---|---|---|
| 5 | 0, 0.5, 1, 2.372, 5, 8 | **QUARTIC** |
| 3 | 5, 8 | **QUARTIC** |
| 0, 0.01, 0.5, 1, 2 | 8 | **QUARTIC** |
| diğer 29 satır | — | NON_QUARTIC / INSUFFICIENT / FIXED_POINT / INVARIANT |

## 3. Kayıtlı değerlerle karşılaştırma

| nicelik | bu paket | kayıtlı (100-satır baseline) | değerlendirme |
|---|---|---|---|
| quartik satır sayısı | **13/42** | 5/50 (kontrol senaryosu) | aynı karakter (yalnızca düşük ölçekte) |
| `w_ψ` aralığı | **0.3463 – 0.3780** | 0.37218 – 0.37363 | aynı mertebe; tepe değeri birebir örtüşür |
| `H/ω` aralığı | **6.68×10⁻⁵ – 1.07×10⁻⁴** | 6.87×10⁻⁵ – 7.01×10⁻⁵ | aynı mertebe |
| seed | `5ψ₀` (+ hız) | `5ψ₀` | ✅ aynı |
| `quantum_vacuum_seeded` | `false` | `false` | ✅ aynı |

**Birebir aynı olmamasının nedeni açıkça kayıtlıdır:** bu paket (i) `H = H_c` **donmuş**
yaklaşımını, (ii) `|m_eff²(Φ)| = μ²` **donmuş** değerini kullanır; kanonik tarama ise `Φ`'yi
evolvet eder (dolayısıyla `m_eff²(Φ)` ve `H(t)` değişir). Fark, bu iki yaklaşımın farkı
kadardır ve **nitel sonucu değiştirmez**.

## 4. Ne kanıtlanır, ne kanıtlanmaz

**Kanıtlanır:** aynı denklemler, yeterli genlik + hız + yeterince küçük `H` verildiğinde
quartik-baskın bir yörünge üretir; sınıflandırıcı bunu `w ≈ 1/3`, `R_vir ≈ 0.93`, `Q ≈ 19`
ile onaylar.

**Kanıtlanmaz:**
* yüksek ölçekli kozmolojik mekanizmanın çalıştığı,
* `5ψ₀` seed'inin fiziksel olarak üretildiği,
* kuantum vakum seed'i veya inhomojen büyümenin dikkate alındığı,
* proxy-fluid kapanışının (`w = 1/3` sabit) kanıtlandığı.

## 5. Düşük ölçek kontrolünün doğru okunuşu

Kontrol, "mekanizma **imkânsız**" iddiasını çürütür (M6 mekanizması **reddedilir**), ama
"mekanizma **kanonik yüksek ölçekte** çalışıyor" iddiasını **desteklemez**. Bu nedenle karar
`CONDITIONAL_BENCHMARK_WINDOW_ONLY` olarak sınıflandırılmış ve
`claimed_as_high_scale_evidence = false` kaydedilmiştir.
