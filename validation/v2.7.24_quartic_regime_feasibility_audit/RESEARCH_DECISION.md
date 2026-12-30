# Araştırma Kararı

## 1. Kullanılan sınıflar

| sınıf | kullanıldı mı? | gerekçe |
|---|---|---|
| `CANONICAL_QUARTIC_WINDOW_IDENTIFIED` | **HAYIR** | kanonik yüksek ölçekte hiçbir quartik satır yok |
| `CONDITIONAL_BENCHMARK_WINDOW_ONLY` | **EVET** | düşük ölçek kontrolü + varsayımsal `V₀ ≤ 1e59` noktaları |
| `NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN` | **EVET** (ikincil) | taranan aralık: `V₀ ∈ [1e56,1e64]`, `x₀ ∈ [0,5]`, `v₀ ∈ [0,8]`, `τ ≤ 40` |
| `THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION` | **EVET** (birincil, yüksek ölçek) | `3H_c/(2μ)=4.286`, 42/42 satır salınımsız |
| `INSUFFICIENT_CANONICAL_INPUTS` | **EVET** (ikincil) | `E_th` sayısal değeri main.tex'te yok; `λ_ψ`, `m_ψ` mertebe |
| `NUMERICALLY_UNRESOLVED` | **HAYIR** | 3 solver × 3 tolerans × 3 ızgara × IC pertürbasyonu kararlı |

## 2. Karar cümlesi

> Kanonik yüksek ölçekli threshold-matched benchmark'ta (`V₀ = 10^64 GeV⁴`) quartik rejim
> **aktive olmaz**. Bunun iki bağımsız analitik nedeni vardır: (i) eşikte
> `3H_c/(2μ) = 4.286 ≫ 1` olduğu için salınım oluşmaz; (ii) eşik sonrası doğal durum
> `(ψ,ψ̇) = (0,0)` tam olarak `x_max = √2` ve `R₄ = 1/2` sınırını verir, yani quartik
> baskınlık (`R₄ > 1/2`) hiç sağlanmaz. Quartik pencere yalnızca `V₀ ≲ 10^59 GeV⁴` **ve**
> rejim dışı büyük seed/kick ile görünür; bu **koşullu benchmark** bölgesidir ve PTUM
> fiziğinin kanıtı **değildir**.

## 3. Kapsam sınırı (açıkça)

`NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN` **yalnızca** şu aralık içindir:

```
V0 in [1e56, 1e64] GeV^4 ;  psi_init in [0, 5] psi_0 ;  psi_dot_init in [0, 8] mu psi_0
tau <= 40 mu^-1 ;  h = H_c/mu (donmus) veya azalan-H ;  lambda_psi = 0.1
```

Bunun dışında bir sonuç **iddia edilmez**; "tüm parametre uzayında imkânsız" ifadesi
kullanılmaz.

## 4. Fiziksel koşullar (aktivasyon için gerekli olanlar)

1. `|ψ| > √2 ψ₀` (yani `R₄ > 1/2`) — doğal IC'de sağlanmaz,
2. `ω > H` — yüksek ölçekte sağlanmaz (`H/ω ≈ 2`),
3. `H`'nin yeterince küçük olması: `h ≲ 2.8×10⁻²` (tarama sonucu),
4. enerji **mevcut** (Φ kinetik enerjisi gerekenden ~10^12 kat büyük); eksik olan
   **aktarım kanalıdır** ve modellenmemiştir.

## 5. Nümerik güven düzeyi

**Yüksek** (bu problem için): 3 integratör, 3 tolerans, 3 ızgara, IC pertürbasyonu, `h=0`
enerji korunumu `~10⁻⁹`, analitik genlik formülüyle `~10⁻⁸` uyum. Sınırlama fiziğin
kapsamındadır (tek-alan, donmuş `H`, kuantum seed yok).

## 6. Proje etkisi

| kalem | durum | değişti mi? |
|---|---|---|
| Gate 5 | NOT MET | **hayır** |
| Gate 6 | NOT MET | **hayır** |
| Gate 8 | PARTIAL | **hayır** |
| Gate 9 | NOT MET | **hayır** |
| Stage-5 | CLOSED | **hayır** |
| P01 | NOT STARTED | **hayır** |
| PR #36 / #37 | OPEN / DRAFT | **hayır** |
| fiziksel tamamlanma | %0.0 | **hayır** |

## 7. Q56 tavsiyesi

**Q56 ERTELENMELİ.** Gerekçe:

* Kanonik yüksek ölçekte quartik rejim yok; Q56'nın varsayacağı arka plan
  (`w_ψ = 1/3` kapanışı) bu parametre bölgesinde **desteklenmiyor**.
* Q56 için ön koşullar: (i) `λ_ψ, m_ψ, E_th` kanonik sayısal değerleri, (ii) `Φ→ψ` enerji
  aktarım kanalının modellenmesi, (iii) kuantum vakum seed'i + inhomojen büyüme hesabı.
* Bağımsız sürdürülebilirlik: Q56 **tek başına** sürdürülemez; ancak "kanonik şema + alan
  renormalizasyonu" (Q55'in önerdiği Q56) quartic rejimden **bağımsız** olduğu için o hat
  ayrıca ilerleyebilir — fakat bu, quartic mekanizmasının kanıtı sayılamaz.

## 8. Sonraki tek araştırma görevi

**`Q57-PHI_TO_PSI_ENERGY_TRANSFER_CHANNEL`** — eşik geçişi sırasında `Φ → ψ` enerji
aktarımının homojen + doğrusal inhomojen düzeyde ölçülmesi; quartik rejimin *enerji* değil
*kanal* kısıtı olduğu bulgusunun doğrudan testi.
