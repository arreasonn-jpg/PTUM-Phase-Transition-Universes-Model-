# Dim-Reg, Tensör İndirgeme ve UV/IR Ayrımı

> Kapsam: **koşullu benchmark** hattı; PTUM katsayısı değildir.

## 1. Sabitlenen konvansiyon

```
d = 4 − 2ε,  ε = (4−d)/2
∫ d^d k/(2π)^d  →  (4π)^{-d/2} = (16π²)^{-1} (4π)^ε ,  MS̄'da μ^{2ε} çarpanı eklenir
```

Bu, Q53'ün ve `main.tex:5532` (`d=4−ε`) skaler konvansiyonundan **farklı** bir seçimdir; her ikisi
de kendi içinde tutarlıdır, ancak **karıştırılamaz**. Aşağıdaki tablo dönüşümü açıkça verir:

| Konvansiyon | `ε` tanımı | `I₄` kutbu | Son katsayı | `γ` kutbu |
|---|---|---|---|---|
| **`d = 4−2ε`** (Q53/Q54) | `(4−d)/2` | `1/(16π²ε)` | **`12/(16π²εΛ)`** | `1/ε` |
| `d = 4−ε` (`main.tex`) | `4−d` | `2/(16π²ε)` | `24/(16π²εΛ)` | `2/ε` |

**Sonuç:** `d=4−ε` seçilirse aynı fiziksel sonuç `24/(16π²εΛ)` olarak yazılır — yani sayı,
`ε`'nin tanımına bağlıdır. Q54 bunu gizlemez, tablolar.

## 2. Payda yapısı ve Feynman parametresi

Dört propagatör (Q, d, Q, d), dış momentumlar sıfır limitinde:

```
1/[(k²−m_Q²)² (k²−m_d²)²] = 6 ∫₀¹ dx x(1−x) / [k² − Δ(x)]⁴ ,
Δ(x) = x m_Q² + (1−x) m_d²
```

Normalizasyon kontrolü: `∫₀¹ dx x(1−x) = 1/6` → `6 × 1/6 = 1` ✓.

## 3. Tensör indirgeme

```
(k²)² = (k²−Δ)² + 2Δ(k²−Δ) + Δ²
```

| İntegral | Gamma argümanı | `d=4−2ε` kutbu | `d=4−ε` kutbu |
|---|---|---|---|
| `∫ (k²)²/(k²−Δ)⁴` | `Γ(ε)` | **`1/ε`** | `2/ε` |
| `∫ (k²)/(k²−Δ)⁴` | `Γ(1+ε)` | 0 (sonlu) | 0 |
| `∫ 1/(k²−Δ)⁴` | `Γ(2+ε)` | 0 (sonlu) | 0 |

**Kritik gözlem:** kutup **yalnızca** payın `(k²)²` teriminden gelir → sıralı desenlerde
(`A = 2`) kutup `2/(16π²ε)`; `A = 0` olan 14 desende `Γ(1+ε)`, `Γ(2+ε)` sonludur → **UV sonlu**.
`Δ(x)` integrale girmez → **kütleden bağımsız** (Q53'ün "kütleden bağımsız" iddiası bağımsız
olarak doğrulandı).

## 4. UV/IR ayrımı — "ölçeksiz integral sıfırdır" tuzağı

| Durum | İfade | Dim-reg sonucu | Yorum |
|---|---|---|---|
| Kütlesiz limit `m_Q = m_d = 0` | `∫ (k²)²/(k²)⁴ = ∫ 1/k⁴` | **tamamen ölçeksiz → 0** | Bu bir **UV diverjans yok** kanıtı **değildir** |
| Kütleli (IR regulatörü) | `m_Q, m_d ≠ 0` | `1/(16π²ε)` | UV kutbu **açıkça** görünür |
| IR divergans | `ln m` | sonlu kısımda | Q54 sonlu kısmı raporlamaz (reçete kanonik değil) |

Yani: ölçeksiz integralin dim-reg'de sıfır olması, `1/k⁴`'ün UV'de ıraksak olmadığını
**göstermez**; UV ve IR kutupları dim-reg'de birbirini iptal eder. Q54 bu nedenle **her zaman**
`m ≠ 0` IR regulatörü kullanır ve yalnızca `1/ε` kutbunu raporlar.

## 5. Neden yalnızca kutup?

Sonlu kısım `−γ_E − ⟨ln Δ⟩ − 11/6` reçeteye (ölçek, MS vs MS̄, `μ`) bağlıdır ve `μ` kanonik
kaynakta tanımlı değildir → sayı vermek yanıltıcı olur. Q54 bunu `numeric_value: null` ve
`not_derived` olarak kaydeder; **hesaplanmamış bir niceliği 0 diye yazmaz**.

## 6. Kapsam notu

Buradaki `12/(16π²εΛ)` bir **koşullu benchmark** ifadesidir; kanonik PTUM girdileriyle sayıya
çevrilemez (kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`).
