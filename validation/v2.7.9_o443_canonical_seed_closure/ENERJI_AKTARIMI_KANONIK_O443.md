# O4.4.3 — Kanonik Tohum İçin Enerji Aktarımı

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure` · **Temsilci geometri:**
V₀ = 1e63 GeV⁴, m_ψ = 1e13 GeV, λ = 0,01 (satır 6).

---

## 1. Tanımlar

| Sembol | İfade | Birim |
|---|---|---|
| `Q` | `½ (d m_eff²/dt) ψ²` | GeV⁵ |
| `D` | `3 H ψ̇²` | GeV⁵ |
| `I_Q±` | `∫ Q dt` (Q>0 ve Q<0 bölgeleri) | GeV⁴ |
| `D_int` | `∫ 3H ψ̇² dt` | GeV⁴ |
| `R_Q` | `I_Q / D_int` | boyutsuz |

Enerji özdeşliği: `dE_ψ/dt = −3H ψ̇² + Q` (kuvartik terim hareket denklemiyle tam olarak iptal olur).
`Q > 0` ⇒ Φ'den ψ'ye; `Q < 0` ⇒ tersi. `sign Q = sign(Φ Φ̇)`.

## 2. Birincil kol (P01 `primary_arm_zero_seed`)

| Nicelik | Değer |
|---|---|
| `ψ₀`, `ψ̇₀` | 0, 0 |
| `I_Q` | 0.0 |
| `D_int` | 0.0 |
| `R_Q` | **tanımsız** (0/0) |

ψ hiç tohumlanmadığı için `ψ(t) ≡ 0`, `Q ≡ 0`, `D ≡ 0`. **Birincil kolda enerji aktarımı sorusu
yoktur**; bu, tohumlanmamış kolun kendisidir. Etiket: `MATHEMATICALLY_PROVEN`.

## 3. Kontrol kolu (g = 1)

### 3.1 Pencere taraması

`T_c` = `6/γ_ref`, `γ_ref = √((9/4)H² + m_ψ²) − 3H/2`; `H`, **Φ_c'deki potansiyelden** alınır
(O4.4/O4.4.2 konvansiyonu). `T_c = 7.009293e-13 GeV⁻¹`,
`T_full = 20/μ = 1.417762e-11 GeV⁻¹`, oran `T_full/T_c = 20.2269`.

| Pencere | T [GeV⁻¹] | T/T_c | I_Q+ | I_Q− | I_Q,net | D_int | **R_Q** | genlik büyümesi | q/q_max |
|---|---|---|---|---|---|---|---|---|---|
| 0.25 T_c | 1.7523e-13 | 0.2500 | +0.0000e+00 | -7.1627e+51 | -7.1627e+51 | 9.5872e+50 | -7.471051 | 1.5 | 3.58e+02 |
| 0.5 T_c | 3.5046e-13 | 0.5000 | +0.0000e+00 | -2.5409e+52 | -2.5409e+52 | 2.3487e+52 | -1.081829 | 4.0 | 5.37e+01 |
| T_c | 7.0093e-13 | 1.0000 | +2.9315e+53 | -2.3630e+53 | +5.6848e+52 | 9.1922e+54 | +0.006184 | 83.5 | 6.98e+01 |
| T_c (kanonik H_0) | 7.2653e-13 | 1.0365 | +7.4437e+53 | -2.3630e+53 | +5.0807e+53 | 1.4345e+55 | +0.035418 | 105.9 | 1.13e+02 |
| T_full (20/mu) | 1.4178e-11 | 20.2269 | +3.2574e+166 | -1.6252e+164 | +3.2412e+166 | 2.4710e+168 | +0.013117 | 136844967781184899054212746854997565112845027753811169509376.0 | 1.86e+116 |

### 3.2 Okuma

1. **İşaret değişiyor:** 0,25 T_c ve 0,5 T_c'de `R_Q` negatif ve büyük
   (-7.4711, -1.0818); T_c'de küçük pozitif (+0.006184).
2. **Değer pencereye güçlü bağlı:** aynı tohum, aynı tanım, yalnızca pencere %3,6 uzatılırsa
   `R_Q` **5.73 kat** büyür
   (+0.006184 → +0.035418). Uzun `T_full` penceresinde +0.013117.
   Sebep: ψ genliği pencere içinde 84 kat artar, dolayısıyla
   integraller **geç zamanlar tarafından bastırılır**.
3. **`R_Q` yakınsamış bir fiziksel büyüklük değildir.** Tek bir sayı olarak raporlanamaz;
   yalnızca işaret yapısı ve mertebe anlamlıdır.

## 4. O4.4.2 ile birebir çapraz kontrol

| Nicelik | Bu paket | O4.4.2 | Fark |
|---|---|---|---|
| `R_Q(T_c)` | +0.006184314893 | +0.006184314893 | 0.00e+00 |

**Sonuç:** `NUMERICALLY_REPRODUCED` — bağımsız yeniden hesap, aynı tohum ve aynı pencere
konvansiyonuyla O4.4.2'nin sayısını makine duyarlığında yeniden üretir. Bu, O4.4.2'nin
sayısal yolunun doğrulanmasıdır; **fiziksel bir doğrulama değildir**.

> Not: İlk denemede `T_c` yanlışlıkla kanonik `H₀` (kinetik dahil) ile hesaplanmış ve
> `R_Q = +0.035418` bulunmuştu. Fark pencere tanımından gelir, tohumdan değil; her iki
> değer de yukarıdaki tabloda ayrı satır olarak raporlanmıştır.

## 5. φ tohumuna duyarlılık (karşılaştırma DEĞİL — ayrı başlangıç koşulları)

| φ tohumu | `R_Q(T_c)` |
|---|---|
| rest (Φ̇₀ = 0) | -0.391370 |
| slow-roll (Φ̇₀ = −V'/(3H)) | +0.048510 |
| **kanonik (P01)** | **+0.006184** |

Üç değer aynı pencere ve aynı ψ tohumuyla, **farklı Φ ilk hızlarıyla** elde edilmiştir.
`−0,394` ile `+0,0485` arasındaki eski uyuşmazlığın kaynağı budur (O4.4.2 `O442-9`).

## 6. Doğrusal rejim uyarısı — en önemli sınır

Kontrol kolu ψ çözümünde kuvartik/kuadratik oranı:

| Pencere | oran (pencere sonu) |
|---|---|
| 0,25 T_c | 358.4 |
| T_c | 69.8 |
| T_c (uzun) | 112.9 |
| T_full | 1.86e+116 |

O4.4.3 §6'ya göre pencerenin **%96–97'si doğrusal rejimin dışındadır**. `R_Q` integralleri
tam olarak bu geç dönemden gelir. Dolayısıyla:

- `R_Q`, **lineer tanı** (linear-tan) bir büyüklüktür; "fiziksel enerji aktarımı" olarak
  okunamaz;
- O4.4.2'nin "net aktarım küçüktür" ifadesinin fiziksel sonuç olarak geri çekilmesi
  (`O442-16`) bu pakette **doğrulanmıştır** ve gerekçesi sayısallaştırılmıştır.

## 7. Etiketler

| İfade | Etiket |
|---|---|
| `dE_ψ/dt = −3Hψ̇² + Q` | `MATHEMATICALLY_PROVEN` |
| birincil kolda `R_Q` tanımsız | `MATHEMATICALLY_PROVEN` |
| `R_Q(T_c)` sayısal değeri | `NUMERICALLY_REPRODUCED` (O4.4.2 ile fark 0e+00) |
| pencer e bağımlılık | `NUMERICALLY_REPRODUCED` |
| `R_Q`'nun fiziksel okunamazlığı | `ANALYTICALLY_DERIVED` (§6 ile birlikte) |
