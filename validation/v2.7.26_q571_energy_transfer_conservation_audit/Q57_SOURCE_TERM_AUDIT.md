# Q57 Kaynak Terimi Denetimi (Q57.1)

## 1. Denetlenen iddia

> `Q_ψ⁰ = −Q_Φ⁰ = +(αm_ψ²/E_th²) Φ ψ² Φ̇`

Q57 kaynağı: `Q57_TRANSFER_DERIVATION.json → derived_currents.Q_psi_0`, türetim
`ENERGY_TRANSFER_DERIVATION.md` §2–§3.

## 2. Beş ayrı soruya yanıt

| # | soru | yanıt | karar |
|---|---|---|---|
| 1 | ψ'nin **kendi** kinetik + öz-potansiyel enerjisinin kaynağı mı? | Genel olarak **hayır**. Yalnızca Φ'ye bağlı kütle terimi ψ sektörüne dahil edilirse (konvansiyon B) evet. Ayrılabilir bölüştürmede ψ kaynağı `−2cΦ²ψψ̇`'dir. | `CONVENTION_DEPENDENT` |
| 2 | Φ'nin **kendi** enerjisinin kaynağı mı? | İşaret olarak tersi: `Q_Φ = −Q_ψ^B`. Ancak `Q_Φ = −∂U/∂Φ·Φ̇` **her iki konvansiyonda aynıdır**. | `CONFIRMED` (Φ sektörü) |
| 3 | Etkileşim enerjisinin türevinin bir parçası mı? | **Kısmen**: `Q_ψ^B − Q_ψ^A = dU/dt` tam olarak. Dolayısıyla `Q_ψ^B`, `U`'nun türevini gizli olarak içerir. | `CONFIRMED` (cebirsel özdeşlik) |
| 4 | Belirli bir bölüştürme konvansiyonundaki **etkin** kaynak mı? | **Evet**: `Q_ψ^0 = Q_ψ^B` yalnızca konvansiyon B'de ψ sektörünün kaynağıdır. | `CONFIRMED` |
| 5 | Kovaryant `Q^μ` tanımıyla tutarlı mı? | **Evet**: `Q_ψ^ν = −2cΦψ²∂^νΦ`, `∂⁰Φ = −Φ̇` ⇒ `Q_ψ⁰ = +2cΦψ²Φ̇`. | `CONFIRMED` |

## 3. Verdict

> **`CORRECT_IN_CONVENTION_B__CONVENTION_DEPENDENT_INTERPRETATION`**

İfade **yanlış değildir**; ancak **konvansiyona bağlıdır** ve tek başına "Φ'den ψ'ye enerji
akıyor" anlamına gelmez. Q57'nin kendi metni de bu uyarıyı içeriyordu ("It must not be described
as positive energy transfer into the proxy sector", main.tex:2688), fakat Q57.1 bu uyarının
**niceliksel** gerekçesini verir:

```
Q_ψ^B = Q_ψ^A + dU/dt
```

## 4. Niceliksel karşılaştırma (referans koşu, `ψ_init = ψ_0`)

| nicelik | değer [GeV⁴] |
|---|---|
| `∫Q_ψ^B dt` | `−7.1514e51` |
| `∫Q_ψ^A dt` | `−6.2469e51` |
| `ΔU = U(τ_end) − U(0)` | `−9.0444e50` |
| özdeşlik artığı `∫Q^B − ∫Q^A − ΔU` | `−7.47e43` (ΔU'nun `8e−8`'i) |
| `∫|Q_ψ^B| dt` | `1.9642e52` |
| `∫|Q_ψ^A| dt` | `8.3160e51` |

Yani ψ sektörünün enerji değişimi iki tanımda `%13` farklıdır ve fark tam olarak etkileşim
enerjisinin değişimidir.

## 5. Q57'nin işaret uyarısı yeniden doğrulandı

`∇⁰φ = −φ̇` çapası (main.tex:2602-2603) doğrulandı. `∂_0 → ∂⁰` geçişinde işaret atlanırsa
`Q_ψ⁰`'nün işareti ters çıkar ve "Φ→ψ pozitif aktarım" gibi **hatalı** bir sonuç üretilir.
Q57.1 bu zinciri bağımsız olarak yeniden kurdu (`COVARIANT_DERIVATION.md` §3).

## 6. Ne değişmedi

* Q57'nin birincil kararı **`CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT`** korunur.
* Kanalın korunumlu olduğu (dissipatif olmadığı) sonucu korunur.
* `ψ = 0` değişmez alt-manifoldu sonucu korunur (tüm kaynaklar **tam sıfır**).
* Q57'nin hiçbir dosyası değiştirilmedi (manifest ile doğrulandı).
