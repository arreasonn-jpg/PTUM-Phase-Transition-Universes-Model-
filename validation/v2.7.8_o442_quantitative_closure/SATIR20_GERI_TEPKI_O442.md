# Satır 20 — Geri Tepki Hesabı, Beş Kalem

**Kaynak JSON:** `O442_BACKREACTION.json::row20` · **Etiket:** `NUMERICALLY_REPRODUCED`

Parametreler: `V0 = 1e58`, `m_ψ = 1e15`, `λ_ψ = 1.0`, `Φ_c = 0.9862280831209068 M_Pl`,
`M_Pl = 2.435e18`, `ρ_norm = 0.99`, pencere `T = 20/μ = 1.4177624100166705e-13`.

Türetilen ölçekler: `μ = m_ψ√(1−ρ²) = 1.4107e14`, `ψ₀ = √(μ²/λ) = 1.4107e14`,
`ρ_Φ(0) = V(Φ_c) + ½Φ̇² = 1.9264e56 GeV⁴`, `ψ₀/(H/(2π)) = 2.693e5` (kuantum tabanı **aşılıyor**).

---

## 1. Beş kalem — istenen sırayla

### (1) Eski sınıflandırma

| kayıt | sınıf | gerekçe |
|---|---|---|
| **O4.4** (`9c00136`) | `NO_GROWTH`, `classically_valid = true` | `β = |V_min|/ρ_Φ = 0.5139 < 1`, tohum tabanın üstünde |
| **O4.4.1** (`2625240`) | `INVALID_BACKGROUND` | `β_full = 1297.7 > 1`; "derinlik 2525 kat büyük" |

### (2) Düzeltilmiş derinlik

```
D_ref  = |V_min(Φ_ref)| = μ⁴/(4λ) = 9.90025e55 GeV⁴        (Φ_ref = 0.99 Φ_c)
D_full = |V_min|max     = m_ψ⁴/(4λ) = 2.5e59     GeV⁴        (Φ → 0)
oran   = D_full/D_ref  = 2525.18875785964  ≡ (1−ρ²)⁻²
```

### (3) Düzeltilmiş geri tepme oranı

| tanım | değer | not |
|---|---|---|
| `β_ref = D_ref/ρ_Φ(Φ_c)` | **0.5139001** | O4.4'ün sayısı (birebir) — *yalnızca kuyu derinliği* |
| `β_full = D_full/ρ_Φ(Φ_c)` | **1297.6949** | O4.4.1'in sayısı (birebir) — asemptotik |
| **`β_seed = ρ_ψ(0)/ρ_Φ(0)`** | **2.5294903** | **doğrudan yörünge enerjisi; pencereden bağımsız** |
| `β_max` (pencere içi) | 4.0209066 | yörünge maksimumu |
| `β(T)` (pencere sonu) | 3.2865326 | |

`β_seed` ile `β_ref` arasındaki `4.92` faktörü: tohum `½ψ̇₀² = 2D_ref` kinetik enerjiyle atılır ve
`t=0`'da `m_eff² = +2.01e28 > 0` olduğu için potansiyel **pozitiftir**. Derinlik-oranlı tanım
her ikisini de saymaz.

### (4) Arka plan geçerliliği

| soru | yanıt |
|---|---|
| `β_seed ≥ 1`? | **evet (2.53)** → `t=0`'da geçersiz |
| `β(t) ≥ 1` pencere içinde? | evet, `3.29 … 4.02` |
| `Φ`, `Φ_c`'yi geçiyor mu? | **hayır** — `Φ: 2.4254800362e18 → 2.4254784248e18` (`ΔΦ/Φ = −6.6e-7`) |
| `|ψ|/ψ_min` en büyük | `1.4036` (tavan ~1.4× aşılıyor) |
| lineer rejim taşması | `false` (`ψ/ψ_min < 5`) |

**Okuma:** arka plan `t=0`'dan itibaren tutarsızdır, çünkü ψ sektörünün enerjisi Φ sektörünün
enerjisinin **2.5 katıdır**. Bu, pencere uzunluğuna, tavan geçişine veya 2525.19'a bağlı değildir.

### (5) Nihai sınıflandırma

```
final_classification = INVALID_BACKGROUND_SEED   (tohum enerjisi Φ sektörünü aşıyor)
final_label          = NUMERICALLY_REPRODUCED
```

O4.4'ün `NO_GROWTH` sınıflandırması **düşer**; O4.4.1'in `INVALID_BACKGROUND` sınıflandırması
**korunur ve güçlenir** — ama gerekçesi değişir: 2525.19 değil, **tohum enerjisi**.

---

## 2. Neden 2525.19 karar için gerekli değildir

Üç bağımsız yol aynı sonucu verir:

| yol | hesap | sonuç |
|---|---|---|
| A. doğrudan yörünge | `ρ_ψ(0) = ½ψ̇₀² + ½m²(0)ψ₀² + ¼λψ₀⁴`, `ρ_Φ(0)` | `β = 2.529 > 1` |
| B. asemptotik derinlik | `D_full/ρ_Φ` | `1297.7 > 1` |
| C. 2525.19 ile ölçekleme | `2525.19 × β_ref` | `1297.7 > 1` (B ile aynı) |

Yol **C**, yol **B**'nin cebirsel olarak yeniden yazılmış hâlidir — yani bağımsız bir doğrulama
**değildir**. Bu yüzden karar, A ve B'ye dayandırılır; C yalnızca sayısal tutarlılık kontrolüdür.
(§5 kuralı: "aynı formülün iki kez kodlanması bağımsız doğrulama sayılmaz".)

---

## 3. O4.4.1'in gerekçesinin nesi yanlıştı?

O4.4.1 kodu:

```python
mu_sq_abs   = m_psi**2 * (1 - RHO_NORM**2)
V_min_seed  = -mu_sq_abs**2 / (4.0 * lam)      # D_ref
V_min_full  = -m_psi**4 / (4.0 * lam)          # D_full
beta_sat_o44 = abs(V_min_seed) / rho_phi_ref   # = 0.5139  (= O4.4'un sayısı)
beta_sat     = abs(V_min_full) / rho_phi_ref   # = 1297.7
```

* `V_min_seed = D_ref` **doğrudur** (tohum noktasındaki gerçek derinlik).
* `beta_sat = D_full/ρ_Φ(Φ_c)` **sayı olarak doğrudur**, ama `ρ_Φ` tohum noktasında değil,
  `Φ_c`'de sabitlenmiştir → **tutarsız eşleştirme** (pay bir alan noktasından, payda başkasından).
* `V_min_full`'un gerçekleşmesi için `Φ → 0` gerekir; satır 20'de pencere içinde `Φ` **kımıldamaz**.
* Sonuç: sayı doğru, **yorum** yanlış. Doğru yorum: "ψ sektörünün **erişilebilir en derin**
  potansiyel enerjisi Φ sektörünün enerjisini 1298 kat aşar" — bir *ölçek* argümanı.
  Kararın kendisi zaten `t=0`'da verilebiliyor.

---

## 4. Beş kalemin tek satırlık özeti

| kalem | değer |
|---|---|
| (1) eski sınıf | O4.4: `NO_GROWTH` / `classically_valid=true` · O4.4.1: `INVALID_BACKGROUND` |
| (2) düzeltilmiş derinlik | `D_ref = 9.90025e55`, `D_full = 2.5e59`, oran `2525.18875785964` |
| (3) düzeltilmiş geri tepme oranı | `β_ref = 0.5139` · `β_full = 1297.69` · **`β_seed = 2.5295`** · `β_max = 4.0209` |
| (4) arka plan geçerliliği | **GEÇERSİZ** (`t=0`'dan itibaren; `β_seed > 1`) |
| (5) nihai sınıf | **`INVALID_BACKGROUND_SEED`** (`NUMERICALLY_REPRODUCED`) |
