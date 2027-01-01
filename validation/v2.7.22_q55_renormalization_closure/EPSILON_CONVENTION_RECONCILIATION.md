# Epsilon Konvansiyonlarının Uzlaştırılması

> Kapsam: **koşullu benchmark**; PTUM katsayısı değildir.

## 1. İki düzenleme, ayrı ayrı

| | **E1** | **E2** |
|---|---|---|
| `d` | `4 − 2ε` | `4 − ε'` |
| `ε` tanımı | `ε = (4−d)/2` | `ε' = 4−d = 2ε` |
| döngü integrali kutbu | `I₄ = 1/(16π²ε)` | `I₄ = 2/(16π²ε')` |
| genlik kutbu | `−p/ε` | `−2p/ε'` |
| `Z` kutup katsayısı | `Δ = −p` | `Δ' = −2p = 2Δ` |
| γ kuralı | `γ = −2Δ` | `γ = −Δ'` |
| **γ** | **`2p`** | **`2p`** ✅ |
| yazılan son katsayı | `12/(16π²εΛ)` | `24/(16π²ε'Λ)` |

## 2. Dönüşüm kuralları (tek tablo)

```
ε' = 2ε ,   1/ε = 2/ε' ,   Δ' = 2Δ ,   γ = −2Δ (E1) ≡ γ = −Δ' (E2)
γ_invaryant = 2p = 24 ReT/(16π²Λ)
```

Kutup katsayısı, `Z` katsayısı ve anormal boyut katsayısı **birlikte** dönüşür: kutup `×2`,
`Δ` `×2`, γ'ya giden kuraldaki çarpan `2 → 1`. Sonuç: **γ değişmez**.

## 3. Değişmezlik kanıtı (kod içinde)

`Q55_EPSILON_CONVENTIONS.json` alanları:

* `invariance_proved = true`
* `conversions.gamma_invariance = "2 p == 2 p"`
* `table[0].gamma = "2 * p"`, `table[1].gamma = "2 * p"`

Aritmetik tam `Fraction` ile yapıldı; yuvarlama yok.

## 4. Neden bu bir "çelişki" değil

`main.tex:5532` skaler bağlamda `d = 4−ε` kullanır; Q53/Q54 ise `d = 4−2ε` seçti. İkisi de
kendi içinde tutarlıdır; **karıştırıldığında** `12` ile `24` yan yana gelip "çelişki" gibi
görünür. Q55 bunu tabloya bağlar: hangi `ε` tanımında olunduğu **her zaman** yazılmalıdır.

## 5. μ konvansiyonu

`μ` kanonik metinde **tanımlı değildir** (`main.tex:5543`: "no renormalization scale or MS̄").
Bu nedenle:

* `μ²` ölçeği yalnızca **sembolik** `L = ln(μ²/Δ)` olarak kullanıldı;
* `μ`'nun sayısal değeri **atama yapılmadı** (`null`);
* `β` fonksiyonu **türetIlmedi** (`μ` ve alan `Z`'leri yok).

## 6. Kapsam notu

E1/E2 dönüşümü **koşullu benchmark** için kanıtlandı. Kanonik karar
`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır; bu belge hiçbir PTUM katsayısı **üretmez**.
