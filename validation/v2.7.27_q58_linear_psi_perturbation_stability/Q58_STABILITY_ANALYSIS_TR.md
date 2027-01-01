# Q58 — Klasik Lineer Kararlılık Analizi

**Kanıt:** `evidence/Q58_STABILITY.json`, `evidence/Q58_MODES.json`, `evidence/Q58_BACKGROUND.json`
**Denklem:** `δψ̈_k + 3Hδψ̇_k + (k²/a² + m_eff²(t)) δψ_k = 0` (türetme: `Q58_DERIVATION_TR.md`)

> İlke: `ω²>0` **tam dinamik kararlılık kanıtı değildir**. Hubble sürtünmesi, zaman bağımlılığı ve
> modülasyon ayrı ayrı değerlendirilir.

---

## 1. Kanonik arka plan (bağımsız çözüm)

`psi=0` arka planı, kanonik Friedmann denklemi ve `Φ` yavaş-yuvarlanma denklemi ile **bağımsız**
olarak çözüldü (DOP853, `rtol=1e−11`, `atol=1e−14`):

```
h² = (u²/2 + A f(φ))/3 ,  A = V_0/(μ²M_Pl²) = 847.5181205200843
φ = Φ/M_Pl ,  bağımsız değişken τ = μt ,  μ = 1.4106735979665894e12 GeV
IC: Φ_i/M_Pl = 10.715 (main.tex:1622) ,  u_i = 0
```

**Eşik geçişi:**

| Nicelik | Değer | Kanonik karşılığı |
|---|---|---|
| `τ_c` | `4.700410342975702` | — |
| `N_c` | `60.32734288749917` | `N_end = 60.00` |
| `Φ_c`'de `φ/φ_c` | `0.9999999999999984` | tam geçiş |
| `V/V_0` | `0.019264929594751234` | `0.01926493` ✓ |
| `K/V_0` | `0.009632464793708113` | `0.00963246` ✓ |
| `ρ/V_0` | `0.028897394388459348` | `0.02889739` ✓ |
| `ε_H` | `0.9999999997461706` | `ε_H = 1` |
| `H_c` | `4.030600455939913e12 GeV` | `3H_c/2μ = 4.285825` ✓ |

Kanonik metinle uyum **birebir**dir (dört bağımsız nicelikte `%2` toleransının çok altında).
Toplam integrasyon penceresi `ΔN ≈ 3.54` e-kat; `H/μ`: `2.779` → `0.0258`.

## 2. `m_eff²(t)` işaret yapısı

```
m_eff²(Φ) = 2cΦ² − m_ψ² ,  Φ_c = E_th/√α = 2.401465382399408e18 GeV
```

| Aşama | `m_eff²/μ²` | İşaret | Yorum |
|---|---|---|---|
| `Φ_i` | `+5881.412769843673` | `+` | dormant (ψ ağır) |
| `Φ_c` | `0` (tam) | geçiş | eşik |
| pencere sonu | `−50.25122022840542` | `−` | tachyonic |

**İşaret değişimi sayısı: 1** (`n_sign_changes_total = 1`, `zero_crossing_at_Phi_c = true`).
Yani kanonik arka planda ψ=0 **zorunlu olarak** eşiği geçer; eşik üstünde kalma seçeneği yoktur.

`μ = |m_eff|` probe değeri (`Φ = 0.99Φ_c`) ile tanımlı olduğundan, son andaki asimptot
`−m_ψ²/μ² = −50.2512`'dir; tüm κ ≤ 100 modları bu asimptota yakınsar (`−50.25 … −46.22`).

## 3. Hubble bastırması

Büyüme oranı tanımı:

```
λ = [−3H + √(9H² + 4|m_eff|²)]/2 ,   büyüme / e-kat = λ/H
```

| `ΔN` (eşikten sonra) | `λ/H` (e-kat⁻¹) | `|m_eff|/H` | `λ/|m_eff|` |
|---|---|---|---|
| 0.0 | **0.158** | 0.707 | 0.224 |
| 0.5 | **5.44** | 6.14 | 0.803 |
| 1.0 | **13.05** | 13.99 | 0.902 |
| 2.0 | **59.47** | 59.77 | 0.976 |
| 3.0 | **273.06** | 264.22 | 0.995 |

**Yorum.** Eşik civarında `H ≫ |m_eff|` olduğu için büyüme **ortam sönümlemeli** ve yavaştır
(`λ/H = 0.16`). Eşikten ≈1 e-kat sonra `|m_eff|/H > 1` olur ve büyüme hızlanır. `λ/H < 1`
olduğu sürece büyüme Hubble zaman ölçeğinden **yavaştır**; bu bölge modun "donmuş" göründüğü
bölgedir.

## 4. `ω_k²` bölgeleri ve κ taraması

```
ω_k²(t) = k²/a² + m_eff²(t) ,   κ = (k/a_c)/μ ,   κ ∈ [10⁻³, 10³]
negatif bant koşulu:  k/a < |m_eff(t)|
```

| κ aralığı | `ω²` negatif pencere oranı | `min ω²/μ²` | Yorum |
|---|---|---|---|
| `1e−3 … 3` | `1.000` | `−50.25 … −50.09` | tamamen tachyonic |
| `5 … 20` | `0.999 … 0.980` | `−49.88 … −46.22` | baskın tachyonic |
| `50` | `0.908` | `−37.06` | kısmi |
| `100` | `0.730` | `−25.70` | kısmi |
| `300` | `0.000` | `+30.20` (`Ω²`) | bant dışı |
| `1000` | `0.000` | `+843.72` (`Ω²`) | bant dışı |

`Ω²_f/μ²` (kanonik değişken): κ ≤ 100 için **negatif** (min `−50.25`), κ ≥ 300 için **pozitif**.
Fiziksel `ω²` ile `Ω²` işaretleri bant kenarında **ayrışır** — bu yüzden ikisi ayrı raporlanır.

## 5. Parametrik modülasyon

Eşik sonrası `Φ` alanı sıfır etrafında salınır (`m_Φ > H`), dolayısıyla `m_eff²(t)` aynı frekansta
modüle olur:

| Nicelik | Değer |
|---|---|
| `m_eff²` modülasyon derinliği (eşik sonrası) | **0.9231** (yüzde ~92) |
| `m_ψ/m_Φ` | `1.2175` |
| modülasyon frekansı / μ | `5.8224328953456705` |
| penceredeki `Φ` salınım sayısı | **102** |
| maksimum adiyabatik olmama ölçütü | **15.99** |

**Yorum.** Modülasyon derinliği ~1 ve `m_ψ ≈ m_Φ` olduğundan modülasyon **adiyabatik değildir**;
parametrik rezonans yapısal olarak **mevcuttur**. Ancak lineer rejim, hızlı büyüme başladıktan sonra
yalnızca `≈0.10` e-kat sürdüğü için Floquet bantları sayısal olarak **ayrıştırılamaz**
(`Q58_DECISION.answers.3`).

## 6. Büyüme hızları (S7, 21 κ)

| κ | `ΔN_i` | `rate_max_local` (e-kat⁻¹) | son e-kat hızı | `Ω²_f/μ²` |
|---|---|---|---|---|
| `1e−3` | `−14.08` | 81.8 | 48.77 | `−50.23` |
| `0.1` | `−9.37` | 72.9 | 43.24 | `−50.23` |
| `1` | `−6.97` | 68.5 | **40.48** | `−50.22` |
| `10` | `−4.51` | 68.8 | 39.70 | `−48.98` |
| `50` | `−2.68` | 111.0 | 44.13 | `−37.06` |
| `100` | `+2.20` | **163.67** | 50.01 | `−25.70` |
| `300` | `+3.50` | `−0.18` | `−0.195` | `+30.20` |
| `1000` | `+3.50` | `−0.97` | `−0.970` | `+843.72` |

- Büyüme, eşik geçişinden **≈1 e-kat sonra** baskın hale gelir.
- Maksimum yerel hız `163.67 e-kat⁻¹` (κ=100) — yani her e-katta `e^{163}`; lineer rejim bu nedenle
  **çok kısa** sürer.
- κ ≥ 300'de hız **negatif**tir: bu modlar bant dışındadır ve pencere kısadır (0.0089 e-kat).

## 7. Lineer rejimin ömrü

| Nicelik | Değer |
|---|---|
| `dN` — genliğin `H/2π`'den `ψ_0`'a ulaşması | **≈1.94 e-kat** (tüm κ) |
| büyüme durdurma eşiği (kodda) | `e^{40}` genlik artışı |
| fiili lineer pencere (hızlı büyüme sonrası) | **≈0.10 e-kat** |

`dN ≈ 1.94` değeri, `ψ=0`'daki vakum dalgalanmasının `ψ_0` ölçeğine ulaşması için gereken süredir;
hızlı büyüme bölgesinde bu süre çok kısa olduğundan **lineer analiz pencere sonunda geçersizleşir**.
Bu nedenle bu paket nonlineer/3B evrim **başlatmaz** (`new_3d_campaign_started = false`).

## 8. Başlangıç-zamanı duyarlılığı

`r_start` (vakum seçim ölçeği) 30 / 100 / 300 için `rate_max_local`:

| κ | `r30` | `r100` | `r300` | yayılım |
|---|---|---|---|---|
| 0.1 | 71.12 | 72.93 | 74.38 | **4.4%** |
| 1 | 66.69 | 68.53 | 69.98 | **4.7%** |
| 10 | 66.75 | 68.77 | 70.30 | **5.0%** |

Büyüme hızı, vakum seçim ölçeğine göre **kararlıdır** (≤ %5). Bu, klasik kararlılık sonucunun
sayısal seçimlere duyarlı olmadığını gösterir. `n_k` bu koşullarda tanımlı olmadığı için `n_k`
üzerinden bir duyarlılık iddiası **kurulmaz**.

## 9. Sonuç

```
ψ=0 : Φ > Φ_c  →  m_eff² > 0, büyüme yok (lineer kararlı)
      Φ < Φ_c  →  m_eff² < 0, tachyonic büyüme (lineer KARARSIZ)
      kanonik arka planda geçiş ZORUNLU (tek işaret değişimi)
```

**Karar:** `LINEAR_INSTABILITY_FOUND`. ψ=0 "kararlıdır" iddiası kanonik parametrelerde
**doğrulanmadı**; ancak eşik üstünde (dormant rejimde) ψ=0 lineer olarak kararlıdır ve bu rejim
`N ≈ 60.33` e-kat boyunca (pencere başından eşiğe kadar) geçerlidir.
