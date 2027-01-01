# Üç Oranın Uyuşmazlık Analizi — `−0.394` vs `+0.0485` vs `≤0.015`

**Kaynak JSON:** `O442_ENERGY_TRANSFER.json` · **Etiket:** `NUMERICALLY_REPRODUCED`

> **Kural (§4):** Aynı veri, aynı pencere ve aynı normalizasyondan üç farklı sonuç çıkıyorsa
> hesaplama kapatılamaz. Bu belge üç sayıyı **aynı çatlatan** koşulları tek tek ayırır.

---

## 1. Üç sayının kimliği

| sayı | kaynak | pencere | ilk hız | tohum |
|---|---|---|---|---|
| **`−0.3944613`** | O4.4 `O44_ENERGY.json::transfer_over_damping_ratio` | `T_c = 7.0093e-13` | **`Φ̇₀ = 0`** | `ψ₀ = √(μ²/λ)`, `ψ̇₀ = μψ₀` |
| **`+0.0485100`** | O4.4.1 `O441_ENERGY.json::bookkeeping.main_run.ratio` | `T_c` | **`Φ̇₀ = −V'/(3H)`** | aynı |
| **`≤0.015`** | O4.4.1 satır tablosu (`ratio_Q_over_3Hpsi2`) | **`T_full = 20/μ`** | `−V'/(3H)` | aynı |

İlk iki sayı **aynı pencerede**, üçüncüsü **20.23 kat uzun** pencerede hesaplanmıştır. Yani üç sayı
hiçbir zaman "aynı veri + aynı pencere + aynı normalizasyon" kümesinde birlikte bulunmamıştır.

---

## 2. Kontrollü deney: yalnızca `Φ̇₀` değişiyor

Pencere `T_c`, tohum, normalizasyon, ızgara (`n=4001`) ve integratör ayarları **sabit**.
`Φ̇₀ = a · (−V'/(3H))` taraması (`phi_dot_scan`):

| `a` | `Φ̇₀` [GeV²] | `R_Q` | `Q>0` oranı | not |
|---:|---:|---:|---:|---|
| 0.000 | `0` | **−0.391370** | 0.000 | **O4.4'ün koşulu** → `−0.3945` (%0.78) |
| 0.020 | `−1.018e29` | −0.377575 | 0.000 | |
| 0.050 | `−2.544e29` | −0.357723 | 0.000 | |
| 0.100 | `−5.088e29` | −0.326584 | 0.000 | |
| 0.200 | `−1.018e30` | −0.270092 | 0.000 | |
| 0.300 | `−1.526e30` | −0.219321 | 0.000 | |
| 0.500 | `−2.544e30` | −0.129391 | 0.000 | |
| 0.700 | `−3.561e30` | −0.050777 | 0.030 | `Φ` sıfırı geçiyor (`Q>0` başlıyor) |
| **0.864** | `−4.396e30` | **+0.006294** | 0.098 | **P01 kanonik (attractor) tohumu**; ayrı `attractor` koşusu `+0.006184` (%1.8) |
| 1.000 | `−5.088e30` | **+0.048510** | 0.151 | **O4.4.1'in koşulu** → `+0.0485100` (1.4e-6) |

`R_Q`, `Φ̇₀`'ya **göre işaret değiştirir**: `a ≈ 0.75` civarında sıfırdan geçer.
`Φ̇₀ = 0` → `Q ≤ 0` (enerji yalnızca **ψ → Φ**); `Φ̇₀` büyüdükçe `Φ` sıfırı daha erken geçer ve
`Q`'nun pozitif olduğu dilim açılır.

**Sonuç:** `−0.394` ile `+0.0485` arasındaki fark **tam olarak** ilk hızdan kaynaklanır.
Aynı pencere, aynı tohum, aynı normalizasyon; tek değişen `Φ̇₀`. `NUMERICALLY_REPRODUCED`

---

## 3. `≤0.015` nereden gelir?

Aynı tohum (`a = 1`), pencere `T_c`'nin katları (`window_scan_rest` **değil** — bu tarama `a=0`
iledir; `T_full` değerleri `by_init[*].windows.T_full` altındadır):

| pencere | `R_Q` (`a=1`) | `Q>0` oranı |
|---|---:|---:|
| `T_c` | **+0.048510** | 0.151 |
| `T_full = 20.23 T_c` | **+0.014995** | 0.467 |

O4.4.1'in satır 6–8 değeri `+0.014998634` → bu paketin `+0.01499457`'si ile **bağıl `2.4e-4`**
uyuşur. Yani `≤0.015` **doğru hesaplanmıştır** — ama `20.2` kat uzun bir pencerede.
`T_c` ile karşılaştırılamaz. `NUMERICALLY_REPRODUCED`

Karşılaştırma için `a=0` (O4.4 tohumu) ile pencere taraması (`window_scan_rest`):

| `T/T_c` | 0.25 | 0.5 | **1.0** | 2.0 | 4.0 | 8.0 |
|---|---:|---:|---:|---:|---:|---:|
| `R_Q` | −13.3243 | −4.7418 | **−0.3914** | +0.0738 | −0.0280 | −0.0383 |

`R_Q` pencere uzunluğuna göre **işaret değiştirir** ve salınır. Tek bir "net aktarım oranı"
pencere seçiminden bağımsız değildir.

---

## 4. O4.4.1'in tanısı neden yanlıştı?

O4.4.1 `O441_ENERGY.json::reproduction.note` içinde şöyle yazmıştı:

> "Nedeni arka plan başlangıç konvansiyonu (bu paket: `1.01 Φ_c + Φ̇ = −V'/(3H)`; **O4.4:
> `state_at_field_value`**)"

**Bu yanlıştır.** O4.4'ün `ptum_o44_damped.py:traj_single_field` (satır 351–377) kodu:

```python
Phi0 = (1.0 + offset) * Phi_c
sol  = solve_ivp(rhs, (0.0, T), [Phi0, 0.0], ...)      # ← Phi_dot_0 = 0 (DURAĞAN)
```

O4.4 `state_at_field_value` **kullanmamıştır**; durağan başlangıç kullanmıştır. Doğru tanı:
**"O4.4 `Φ̇₀ = 0`, O4.4.1 `Φ̇₀ = −V'/(3H)`"**. Bu paket bunu düzeltti ve her iki sayıyı da
kendi koşulunda **yeniden üretti**.

Ek bağımsız kanıt — O4.4'ün kendi kaydı:

| nicelik | O4.4 | bu paket (`Φ̇₀=0`) |
|---|---:|---:|
| `Q_positive_fraction` (`T_c`) | **0.0** | **0.0000** |
| `Q_positive_fraction` (`T_full`) | 0.449758 | 0.449638 |
| `transfer_over_damping_ratio` | −0.394461 | −0.391370 (%0.78) |

`Q_positive_fraction` **tam olarak** 0.0 çıkması, O4.4'ün tohumunun `Φ̇₀ = 0` olduğunun bağımsız
kanıtıdır: `sign Q = sign(ΦΦ̇)` ve `Φ̇₀ = 0` iken `Q(0) = 0`; `Φ` işaret değiştirene kadar
`Q ≥ 0` olmaz.

`T_c`'de kalan %0.78 fark, O4.4'ün kendi integratör ayarlarından (`max_step = period/40`,
`n = 20001`, `dense_output`) kaynaklanır: bu paketin `R_Q`'su altı ayar arasında `2.5e-6` içinde
yakınsamıştır, yani **`−0.391370`, `−0.394461`'in daha doğru değeridir** ve fark O4.4'ün
sayısal hatasıdır.

---

## 5. Üç sayının ortak kökü: `R_Q` kararlı bir büyüklük değildir

| duyarlılık | aralık |
|---|---|
| ilk hız `Φ̇₀` (`0 → −V'/(3H)`) | `−0.391 → +0.049` (**işaret değişir**) |
| pencere (`0.25 T_c → 8 T_c`) | `−13.32 → +0.074 → −0.038` (**işaret değişir**) |
| tohum konvansiyonu (rest / slowroll / attractor) | `−0.391 / +0.049 / +0.006` |

Bunun fiziksel sebebi §2'nin 4. bölümünde kanıtlanmıştır: enerji penceresinde
`ω² = m² − 9H²/4 < 0` (`ω²/H² = −0.43 … −1.15`), yani ψ **aşırı sönümlü**dür; pencere içinde tek bir
periyot bile yoktur (`periods_in_T_c = 0`). `R_Q` bir **virial oranı değil**, geçici bir denge
oranıdır. Küçük net değer, büyük karşılıklı akışların farkıdır (`I_Q^{abs}/D = 0.078` iken `R = 0.049`).

---

## 6. Karar

| soru | yanıt | etiket |
|---|---|---|
| `−0.394` vs `+0.0485` uyuşmazlığının kaynağı? | **`Φ̇₀`** (0 vs `−V'/(3H)`); aynı pencerede her ikisi de yeniden üretildi | `NUMERICALLY_REPRODUCED` |
| `≤0.015` farklı mı? | Farklı **pencere** (`20.23 T_c`), `a=1` tohumu; `T_c` değeri `+0.0485` | `NUMERICALLY_REPRODUCED` |
| O4.4.1'in tanısı doğru muydu? | **Hayır** — O4.4 `state_at_field_value` kullanmıyor, durağan başlangıç kullanıyor | `NUMERICALLY_REPRODUCED` |
| Hangi sayı fiziksel? | **Hiçbiri** tek başına değil: lineer çözüm pencerede kuadratik rejimi 70–2400× aşar | `CONDITIONALLY_SUPPORTED` |
| Sağlam kalan? | `sign Q = sign(ΦΦ̇)`; `dE_ψ/dt = −3Hψ̇² + Q`; `R_Q = ṁ²/(6Hω²)` yalnızca `ω²>0`, çok periyot | `MATHEMATICALLY_PROVEN` |
