# Z–γ İşaret Konvansiyonu: D1'in Kapanışı

> Kapsam: bu belgedeki sayılar **koşullu benchmark** hattına aittir; kanonik PTUM katsayısı
> değildir. Q53/Q54 paketleri **değiştirilmedi**.

## 1. Neden bu belge var

Q53 `Z = −(12/16π²ε)ReT` ve `γ = −24/(16π²)ReT` yazdı; Q54 aynı `Z` ile **iki** farklı γ
(`+24` C-a, `−24` C-b) listeledi ve D1 olarak "Q53'ün çifti kendi kuralıyla çelişiyor" dedi.
Q55 bu çelişkiyi **türetme** ile kapatır: hiçbir `γ = ∓2Δ` bağıntısı varsayılmaz.

## 2. Tanımlar (baştan, tek tek)

| nesne | tanım |
|---|---|
| bare operatör | `O_0 = ψ(H†H)²`, `μ`'dan bağımsız |
| renormalize operatör | `O_R(μ)`, sonlu matris elemanı |
| **Z yönü (kanonik A)** | `O_0 = Z_O O_R`, `Z_O = 1 + Δ/ε + …` |
| alternatif yön B | `O_R = Z′_O O_0`, `Z′_O = Z_O^{−1}`, `Δ′ = −Δ` |
| bare Wilson katsayısı | `C_0`, **tanım gereği** `μ`-bağımsız |
| renormalize Wilson katsayısı | `ℒ = C_0O_0 = C_RO_R` → `C_R = C_0 O_0/O_R` |
| anormal boyut | **`γ_O ≡ dlnC_R/dlnμ`** (Q55'te sabitlenen tanım) |
| RG denklemi | `dC_R/dlnμ = γ_O C_R` (+ karışım matrisi) |

## 3. Türetme (7 adım, tam `Fraction` seri cebiri)

```
1) Γ_0 = 1 − p(1/ε + L),        p = 12 ReT/(16π²Λ),  L = ln(μ²/Δ)      [Q54 S10]
2) Z, Γ_R = Z⁻¹Γ_0 kutupsuz olacak şekilde:  Z = 1 + Δ/ε,  Δ = −p
3) Z⁻¹Γ_0 = 1 − pL + O(p²)      → p¹'de kutup YOK
4) d/dlnμ(1 − pL) = −2p         (dL/dlnμ = 2)
5) 0 = d/dlnμ[C_R Γ_R],  C_R = 1 + gL  ⇒  g = p
6) γ_phys = dlnC_R/dlnμ = 2g = 2p
7) Δ = −p  ⇒   γ = −2Δ          (TÜRETİLDİ)
```

Kırpılma açıkça beyan edildi: yalnızca `p⁰` ve `p¹` terimleri tutuldu (tek-ilmek duyarlılığı);
`L¹` kalıntısı bu mertebede `0`'dır. `O(p²)`'de kalan `1/ε` kutbu **iki-ilmek Z'si** gerektirir.

## 4. Alternatif yön ve eşdeğerlik

Yön B'de `Δ′ = −Δ = +p` ve kural `γ = +2Δ′` → **aynı** `γ = 2p`. İki yazım **aynı** renormalize
operatörü tanımlar (`Z′ = Z⁻¹`); Δ işareti **ve** kural işareti **birlikte** döner. Tek başına
döndürmek tutarsızlık üretir — D1'in özü budur.

## 5. Üç çiftin denetimi

| çift | `Z` | Δ | kural | beklenen | yazılan | sonuç |
|---|---|---|---|---|---|---|
| Q53 | `−12/ε` | −12 | `γ=−2Δ` | **+24** | −24 | **tutarsız (yalnızca işaret)** |
| Q54 C-a | `−12/ε` | −12 | `γ=−2Δ` | **+24** | +24 | **tutarlı (kanonik)** |
| Q54 C-b | `+12/ε` | +12 | `γ=+2Δ′` | **+24** | −24 | **tutarsız** |

## 6. Karar ve fiziksel içerik

**`SIGN_CONVENTION_RECONCILED`.**

```
Z_{A1,F_d} = 1 − (1/ε)(12/16π²) Re tr[C_d Y_d† Y_d Y_d†]
γ_{A1,F_d} = dlnC_R/dlnμ = +(24/16π²) Re tr[C_d Y_d† Y_d Y_d†]
|γ| = 24 = 2 × 12
```

Katsayı **μ ile artar**. Bu, koşullu benchmark'ın kendi içinde tutarlı ifadesidir; hangi
konvansiyonda yazıldığı **her zaman** belirtilmelidir. Fiziksel sonuç (kutup katsayısı `12`,
`|γ| = 24`) **değişmedi**; `β` fonksiyonu hâlâ **türetİlmedi**.

## 7. Kapsam notu

Bu belgedeki `Z` ve `γ` **koşullu benchmark** nicelikleridir; kanonik `C_d`, `Y_d`, `Λ`, `μ`
olmadığı için sayısal bir PTUM değeri **değildir** (`numeric_value = null`). Q53 ve Q54
paketlerine **dokunulmadı**.
