# O4.4.3 — Kanonik P01 Tohumu

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure`
**Durum:** matematik kapanışı; **fiziksel doğrulama YOK**
**Önceki:** O4.4.2 (`deae053`), O4.4.1, O4.4, O4.3

---

## 1. Soru

O4.4, O4.4.1 ve O4.4.2 hatlarının tamamı ψ sektörünü **tek bir başlangıç noktasından** tohumladı.
Bu paketin ilk sorusu şudur: **P01 v1.0 ön-kaydının tanımladığı kanonik tohum gerçekte hangisidir
ve kullanılan tohum ondan ne kadar farklıdır?**

## 2. Ön-kaydın tanımı (P01 v1.0, donmuş)

| Kol | Tanım | ψ durumu |
|---|---|---|
| `primary_arm_zero_seed` | birincil kol | `ψ = 0`, `ψ̇ = 0` |
| `control_arm_seeded` | kontrol kolu | `ψ = g·√(μ²/λ)`, `ψ̇ = g·μ·√(μ²/λ)`, `g ∈ {0; 0,5; 1; 2; 5}` |
| `phi_initial` | `state_at_field_value((1 + φ_offset)·Φ_c)` | entegre enflasyon yörüngesi üzerindeki durum |

`φ_offset = 0,01`, `μ² = m_ψ²(1 − ρ_norm²)`, `ρ_norm = 0,99`.

**Kritik ayrım:** birincil kolda ψ hiç tohumlanmaz. Bu nedenle `Q ≡ 0`, `D ≡ 0` ve oran
`R_Q = 0/0` **tanımsızdır**. Enerji aktarımı sorusu *yalnızca* kontrol kolunda (g > 0) tanımlıdır.

## 3. Φ_c'nin kimliği — O4.3-E1'in kapanışı

O4.3'te `Φ_c`nin hangi kritere göre seçildiği açık kalmıştı (E1). Sayısal çözüm:

| Nicelik | Değer |
|---|---|
| `N` (Φ_c'ye kadar e-kat) | 60.0000000002 |
| `X = Φ̇/(√6 H M_Pl)` | -0.577350269119 |
| `−1/√3` | -0.577350269190 |
| `ε_H(Φ_c) = 3X²` | 0.9999999998 |
| `x = Φ/M_Pl` (ε_V = 1 kriterinden) | 1.387175 |
| sapma | 7.02e-11 |

**Sonuç:** `Φ_c`, tek-alan yörüngesinin **ε_H = 1 uç noktasıdır** (60 e-kat önce başlatılıp
`ε_H` birinci kez 1 olduğu yer). `ε_V = 1` kriteri `1.387 M_Pl`
verir ve **dışlanır** — bu noktada `ε_V ≈ 2×10⁴`. Etiket: `NUMERICALLY_REPRODUCED`.

## 4. Üç tohum

Aynı Φ₀ = 2.425480e+18 GeV noktası, üç farklı ilk hız:

| Tohum | `Φ̇₀` [GeV²] | `H₀` [GeV] | `ε_H,0` | `½Φ̇²/V` | Kaynak |
|---|---|---|---|---|---|
| rest (O4.4) | 0 | 1.051001e+12 | 0.0000 | 0.0000 | `solve_ivp([Φ0, 0])` |
| slowroll (O4.4.1) | -5.087650e+30 | 1.051001e+12 | 1.9761 | 0.6587 | `Φ̇₀ = −V'/(3H)` |
| **kanonik (P01)** | **-4.394028e+30** | **1.283481e+12** | **0.9884** | **0.4913** | **`state_at_field_value((1,01)Φ_c)`** |

### 4.1 Kanonik tohum "rest" değildir
`Φ̇₀ ≠ 0`; `ε_H,0 = 0.9884`, yani alan **kinetik–potansiyel eşitliğinde**
(½Φ̇²/V = 0.4913). Bu, enflasyonun *sonuna* yakın bir durumdur;
"durağan başlangıç" varsayımı bu noktada yanlıştır.

### 4.2 Kanonik tohum "slow-roll" değildir
O4.4.1'in `Φ̇₀ = −V'/(3H)` formülü `ε_V ≈ 2×10⁴` olan bir noktada değerlendirilmiştir; kendi
geçerlilik alanının (ε_V ≪ 1) tamamen dışındadır. `½Φ̇²/V = 0.6587 > 1`
olması bunun doğrudan kanıtıdır: kinetik enerji potansiyeli aşar, slow-roll koşulu sağlanmaz.

### 4.3 Kanonik tohum neden `ρ·Φ_c`'de değil de `(1+φ_offset)Φ_c`'de?
`m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1)` olduğundan **`Φ = Φ_c`'de `m_eff² = 0`** (tam nötr nokta).
Orada tohumlamak `ψ = 0` demektir. Ön-kayıt bu yüzden alanı `(1 + φ_offset)Φ_c = 1,01·Φ_c`
noktasında tanımlar; burada `m_eff² > 0` ve `ψ₀ = √(μ²/λ)` iyi tanımlıdır.

## 5. O4.4 / O4.4.1 / O4.4.2 hangi noktayı kullandı?

Üç paketin tamamı **kontrol kolunun g = 1 noktasını** kullandı:
`ψ₀ = √(μ²/λ) = 1.410674e+13 GeV`, `ψ̇₀ = 1.990000e+25 GeV²`,
yani `ψ₀/ψ_min = 0.141067`.

Bu, ön-kaydın **birincil kolu değildir**; kontrol koludur. Sonuç olarak:

- "ψ sektörü tohumlandı" ifadesi P01 birincil kolunu değil, kontrol kolunu tanımlar;
- birincil kolda `Q ≡ 0` ve `R_Q` tanımsızdır → **enerji aktarımı sorusunun kendisi** yalnızca
  kontrol kolunda anlamlıdır;
- O4.4.x sayıları **g = 1** noktasına aittir ve `g → 0` limitinde tanımsızlaşır.

## 6. Duyarlılık (temsilci geometri V₀ = 1e63 GeV⁴, m_ψ = 1e13 GeV, λ = 0,01)

| Nicelik | Değer |
|---|---|
| `Φ₀` | 2.425480e+18 GeV |
| `Φ̇₀` | -4.394028e+30 GeV² |
| `H₀` | 1.283481e+12 GeV |
| `ρ_Φ,0` | 2.930207e+61 GeV⁴ |
| `ε_H,0` | 0.988368 |
| `μ` | 1.410674e+12 GeV |
| `ψ₀` (g=1) | 1.410674e+13 GeV |
| `ψ_min` (tam derinlik) | 1.000000e+14 GeV |
| `ψ₀/ψ_min` | 0.141067 |

`offset = 0,1` için `Φ̇₀` değeri ayrıca raporlanmıştır (`O443_SEED.json`); nitel sonuç değişmez.

## 7. Etiketler

- Φ_c'nin ε_H = 1 ucu: `NUMERICALLY_REPRODUCED` (sapma 7.0e-11)
- kanonik tohumun rest/slow-roll olmadığı: `MATHEMATICALLY_PROVEN`
- g = 1 noktasının kontrol kolu olduğu: `MATHEMATICALLY_PROVEN` (ön-kayıt metni)
- birincil kolda `R_Q` tanımsızlığı: `MATHEMATICALLY_PROVEN` (0/0)

**Bu paket hiçbir fiziksel doğrulama iddiası taşımaz.**
