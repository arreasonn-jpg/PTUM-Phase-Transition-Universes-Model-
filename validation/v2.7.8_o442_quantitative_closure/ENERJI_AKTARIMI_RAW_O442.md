# §4 — Enerji Aktarımı: Ham İntegral Tablosu

**Kaynak JSON:** `O442_ENERGY_TRANSFER.json` · **Modül:** `energy_transfer()`
**Etiketler:** `NUMERICALLY_REPRODUCED`, `MATHEMATICALLY_PROVEN` (virial formülü), `CONDITIONALLY_SUPPORTED` (net aktarım)

Temsilî satır: `V0 = 1e63`, `m_ψ = 1e13`, `λ_ψ = 0.01` (O4.4'ün enerji satırı).

---

## 1. Zorunlu tanım kümesi (eksiksiz)

| kalem | değer / tanım |
|---|---|
| **Entegrasyon uçları** | `[0, T_c]` ve `[0, T_full]` — `t = 0` tohum anı, **pencere dışına taşma yok** |
| `T_c` | `6/γ_ref = 7.009292710108183e-13` (O4.4'ün defter penceresi) |
| `T_full` | `20/μ = 1.4177624100166706e-11` (ön-kayıtlı pencere) |
| `T_full/T_c` | **20.2269** |
| **Örnekleme** | düzgün ızgara, `n = 4001` nokta; `trapezoid` kuralı |
| **İnterpolasyon** | `ψ` denklemi boyutsuz `τ = m_φ t` üzerinde DOP853 (rtol `1e-12`, `max_step = T/400`); `H(τ)`, `m²(τ)` doğrusal interpolasyon (ızgaraya kilitli, ekstra yumuşatma yok) |
| **Birimler** | `Q, D` integrandları `GeV⁵`; `I_Q, D_int` integralleri `GeV⁴`; `R_Q` boyutsuz |
| **Normalizasyon** | `ψ₀ = √(μ²/λ)`, `ψ̇₀ = μψ₀`, `μ² = m_ψ²(1−ρ_norm²)`; **hiçbir yeniden ölçekleme yok** (R_Q ölçekten bağımsızdır) |
| **İşaret konvansiyonu** | `Q > 0` ⇒ enerji **Φ → ψ**; `dE_ψ/dt = −3Hψ̇² + Q`; `Q < 0` ⇒ **ψ → Φ** |
| **Tanımlar** | `Q = ½(ṁ_eff²)ψ²`, `ṁ_eff² = 2m_ψ²ΦΦ̇/Φ_c²`, `D = 3Hψ̇²` |

---

## 2. Ham integral tablosu — `T_c` penceresi

| tohum | `I_Q⁺` | `I_Q⁻` | **net `I_Q`** | `I_Q^{abs}` | **`D = ∫3Hψ̇²`** | **`R_Q`** | `Q>0` oranı |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Φ̇₀ = 0` (O4.4) | `0.0` | `−2.286441e53` | **`−2.286441e53`** | `2.286441e53` | `5.842143e53` | **−0.39137030** | `0.0000` |
| `Φ̇₀ = −V'/(3H)` (O4.4.1) | `+7.221762e53` | `−1.668573e53` | **`+5.553189e53`** | `8.890335e53` | `1.144752e55` | **+0.04850996** | `0.1510` |
| **P01 kanonik (attractor)** | `+2.931480e53` | `−2.363004e53` | **`+5.684757e52`** | `5.294484e53` | `9.192217e54` | **+0.00618431** | `0.0982` |

`Q` işaret değiştiriyor mu? **Evet.** `Φ̇₀ = 0`'da pencere boyunca tek işaret (`Q ≤ 0`, oran 0.0);
diğer iki tohumda `Q` işaret değiştirir (oran 0.098 / 0.151). `Q`'nun işareti
`sign(ṁ_eff²) = sign(ΦΦ̇)` tarafından belirlenir; `Φ` sıfırı geçtiğinde döner.

**Küçük net integral küçük anlık aktarım demek değildir:** `Φ̇₀ = −V'/(3H)`'de net/oran `0.049`
iken `I_Q^{abs}/D = 0.0777` — yani toplam etkinin **%78'i** karşılıklı iptalden geliyor
(`R_Q^{abs}` sütunu JSON'da mevcuttur).

---

## 3. Ham integral tablosu — `T_full` penceresi

| tohum | `I_Q⁺` | `I_Q⁻` | **net `I_Q`** | `I_Q^{abs}` | `D` | **`R_Q`** | `Q>0` oranı |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Φ̇₀ = 0` | `7.90e159` | `−1.018406e165` | **`−1.018398e165`** | `1.018414e165` | `1.116801e167` | **−0.00911888** | `0.4496` |
| `Φ̇₀ = −V'/(3H)` | `4.490399e166` | `−9.635915e163` | **`+4.480763e166`** | `4.500035e166` | `2.988256e168` | **+0.01499457** | `0.4674` |
| attractor | `3.257429e166` | `−1.625241e164` | **`+3.241176e166`** | `3.273681e166` | `2.471036e168` | **+0.01311667** | `0.4641` |

`Q>0` oranı `T_full`'de ≈ `0.45–0.47`: pencerenin yarısında enerji **ψ → Φ**, yarısında **Φ → ψ**.
Net sayı bu iki büyük akışın farkıdır.

---

## 4. Sayısal hata ve yakınsama

### 4.1 Izgara + adım boyu taraması (`T_c`, `Φ̇₀ = 0`)

| `n` | `max_step` | `R_Q` |
|---:|---:|---:|
| 1001 | `T/200` | −0.39136795 |
| 2001 | `T/400` | −0.39136984 |
| 4001 | `T/400` | −0.39137030 |
| 4001 | `T/800` | −0.39137029 |
| 8001 | `T/800` | −0.39137041 |
| 8001 | `T/1600` | −0.39137041 |

Yayılım `2.5e-6` → **yakınsamış değer `−0.3913704 ± 2.5e-6`**.

### 4.2 `T_full`, `Φ̇₀ = 0`

`−0.00910837 → −0.00911888 → −0.00912151 → −0.00912217` (`n = 2001…16001`), yayılım `1.4e-5`.

### 4.3 Bağımsız ikinci integrasyon yolu

İntegraller ODE'nin **içinde** biriktirilir (`Ḣ`, `ṁ²` interpolasyonu ile, örneklemeden bağımsız):

| yol | `I_Q` | `D` | `R_Q` |
|---|---:|---:|---:|
| trapezoid (n=4001) | `−2.286441308e53` | `5.842143159e53` | **−0.391370298** |
| ODE içi birikim | `−2.286440638e53` | `5.842139025e53` | **−0.391370460** |

Bağıl fark **`4.15e-7`** → `agree = true`. `NUMERICALLY_REPRODUCED`

### 4.4 Analitik üçüncü yol — virial formülü (sentetik osilatör)

`H, m², ṁ²` sabit, `40/80/160` tam periyot:

```
R_Q = ṁ² / (6 H ω²),     ω² = m² − 9H²/4
```

| periyot | `R_num` | `R_analitik` | oran |
|---:|---:|---:|---:|
| 40 | 0.00808178 | 0.00816143 | 0.99024 |
| 80 | 0.00806076 | 0.00799638 | 1.00805 |
| 160 | 0.00772905 | 0.00768554 | 1.00566 |

Sapma `≤ %1` (adiyabatiklik hatası). `MATHEMATICALLY_PROVEN` + `NUMERICALLY_REPRODUCED`.

**Bu formülün PTUM'a uygulanamaması:** enerji penceresinde `ω²/H² = −0.43` (`Φ̇₀=0`), `−1.15`
(slow-roll), `−1.03` (attractor) — **negatif**, yani ψ aşırı sönümlü. Osilatör periyodu yok
(`periods_in_T_c = 0`), virial oranı tanımsız.

---

## 5. Lineer rejimin geçerliliği (uyarı)

| tohum | `|ψ|max/ψ₀` | kuvartik/kuadratik (maks) |
|---|---:|---:|
| `Φ̇₀ = 0` | 19.45 | 4.25e2 |
| `Φ̇₀ = −V'/(3H)` | 94.10 | 2.39e3 |
| attractor | 83.51 | 6.98e1 |

Kuvartik terim kuadratiği **70–2400 kat** aşar. Yani `R_Q` sayıları **lineerleştirilmiş** denklemin
tanısıdır; fiziksel bir aktarım kesri değildir. Bu, üç sayının hiçbirinin "fiziksel büyüklük"
olarak raporlanamayacağını gösterir (`VARSAYIMLAR_VE_GECERLILIK_O442.md` §4).

Sağlam kalan üç ifade:
1. `Q`'nun **işaret yapısı** (`sign Q = sign(ΦΦ̇)`) — yörüngeden bağımsız cebir;
2. `dE_ψ/dt = −3Hψ̇² + Q` özdeşliği (O4.4.1'in `relative_energy_accounting_residual = 1.0e-13`'ü ile uyumlu);
3. virial formülü — ancak `ω² > 0` ve çok periyotlu pencerede.
