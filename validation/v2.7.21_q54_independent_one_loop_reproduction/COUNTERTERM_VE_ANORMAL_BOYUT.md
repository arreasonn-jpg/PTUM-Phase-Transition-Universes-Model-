# Karşıterim, `Z_{A1,F_d}` ve Anormal Boyut

> Kapsam: **koşullu benchmark** hattı; kanonik `Z`, `γ`, `β` **hesaplanmadı**.

## 1. Genlik kutbu

```
M|_kutup = − (1/Λ)(1/16π²ε) · 12 · Re tr[C_d Y_d† Y_d Y_d†] · ψ(H†H)²
```

## 2. İşaret zinciri (adım adım)

| Adım | Nesne | Değer |
|---|---|---|
| 1 | 4 vertex | `(−i)⁴ = +1` |
| 2 | 4 propagatör | `i⁴ = +1` |
| 3 | kapalı fermiyon halkası | `−1` |
| 4 | döngü integrali (Minkowski) | `∫ d^d k/(2π)^d (k²)²/(k²−Δ)⁴ → i/(16π²ε)` |
| 5 | toplam | `(−i)⁴ i⁴ (−1) · i = −i` → `M = Re(−i · i · …) = −(…)` |

Sonuç: genlik kutbu **eksi** işaretlidir. Karşıterim, bu kutbu iptal edecek şekilde
**artı** işaretlidir:

```
δL = + (1/Λ)(1/16π²ε) · 12 · Re tr[...] · ψ(H†H)²
```

## 3. `Z` girdisi — iki tutarlı konvansiyon

| ID | `Z` tanımı | `Z` kutup girdisi | `γ` kuralı | `γ` değeri |
|---|---|---|---|---|
| **C-a** | `O^{bare} = Z O^{ren}` | `−(1/ε)(12/16π²)ReT` | `γ = −2Δ` | **`+24/(16π²)ReT`** |
| **C-b** | `O^{ren} = Z O^{bare}` | `+(1/ε)(12/16π²)ReT` | `γ = +2Δ` | **`−24/(16π²)ReT`** |

Her ikisi de genlik işaretiyle **tutarlıdır** (`consistent_with_amplitude_sign: true`).
Tutarlılık kuralı: `(Z, γ)` çifti **aynı** konvansiyondan gelmelidir; karışık kullanım
**tutarsızdır**.

## 4. `−24 = −2 × 12` türetimi

`γ = −2Δ` (C-a) ve `Δ = Z^{(1)}` olduğundan, `Z^{(1)} = −(12/16π²)ReT` için

```
γ = −2 · ( −(12/16π²)ReT ) = +24/(16π²)ReT ,   |γ| = 2 × 12 = 24
```

`2` çarpanı: `Z` tanımındaki `1/ε` ile `γ`'nin `ε`'ye göre logaritmik türevi arasındaki
faktör (`μ d/dμ (1/ε) = −2`). Konvansiyon değişince **işaret** değişir, **büyüklük 24 değişmez**.

## 5. Ayrı tutulan yedi kavram

| # | Kavram | Durum |
|---|---|---|
| 1 | Genlik kutbu | **hesaplandı** (koşullu) |
| 2 | Karşıterim işareti | **hesaplandı** (adım adım) |
| 3 | `Z` tanımı | **seçildi** (iki konvansiyon açıkça yazıldı) |
| 4 | Alan renormalizasyonu (`Z_ψ`, `Z_H`, `Z_f`) | **hesaplanmadı** |
| 5 | Operatör renormalizasyonu (karışım) | **hesaplandı** (koşullu) |
| 6 | Anormal boyut tanımı | **seçildi** (`γ = ∓2Δ`) |
| 7 | Wilson RG denklemi | **yazılmadı** (`μ`, `β` yok) |

EOM/vev indirgemesiyle gelen terimler **UV karışım sayılmaz**; diyagonal `Z` girdileri ve
kütle yeniden tanımı **hesaplanmadı**.

## 6. `β` fonksiyonu — neden türetilmedi

`C_d` ve `Λ` PTUM'da **serbest parametre** (`main.tex:2360`); `μ` tanımlı değil; alan `Z`'leri
ve diyagonal `Z` girdileri yok. Bu nedenle `β` **türetilemez** — ve **0 yazılmaz**.

## 7. Kapsam notu

Bu belgedeki `Z` ve `γ`, `C_d`/`Y_d` sayısal olarak belirtilmediği için **sayısal bir PTUM
değeri değildir** (`numeric_value: null`, `is_ptum_anomalous_dimension: false`). Kanonik
`γ`/`β` hesaplanmamıştır → fiziksel tamamlanma **%0.0**.
