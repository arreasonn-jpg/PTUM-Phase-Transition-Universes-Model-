# QFA Etki Değerlendirmesi (Q57.1)

## 1. QFA bulguları ayrı ayrı korunuyor

| QFA bulgusu | kayıt | Q57.1 yeniden hesap | Q57.1 düzeltmesinden etkileniyor mu |
|---|---|---|---|
| Hubble damping `3H_c/(2μ)` | `4.2858` | **`4.285825362442728`** | **hayır** |
| aynı oran, `K_end` yuvarlaması ile | — | `4.2858250066889365` | hayır (`Δ = 3.5e−7`, yuvarlama) |
| doğal IC `R₄` | `1/2` | `0.5` | **hayır** |
| yüksek ölçekli tarama quartic satırı (`V₀ = 1e64`) | `0 / 42` | `0 / 42` | **hayır** |

## 2. Neden etkilenmiyor?

Q57.1 **hareket denklemlerini değiştirmez**. Denetim yalnızca:

1. `ρ_ψ` ve `ρ_Φ`'nın nasıl bölüştürüldüğünü,
2. buna bağlı **kaynak terimlerinin** tanımını,
3. işaret/yön yorumunu

konu alır. Evrim denklemleri (`φ'' + 3hφ' + Af'(φ) + Cφs² = 0`, `s'' + 3hs' + E(κφ²−1)s + s³ = 0`)
aynıdır; bu yüzden `H`, `h`, `R₄` ve tarama istatistikleri değişmez.

Sayısal doğrulama: Q57.1'in bağımsız integrasyonu, Q57 ile **aynı** `ρ_Φ(0) = 2.8897e62 GeV⁴`,
`H₀ = 4.0306e12 GeV`, `ψ_max/ψ_0 = 8.550` değerlerini verir.

## 3. "Küçük H etkisi" ≠ "küçük aktarım"

Q57'nin `|Q|/(Hρ_Φ) ≤ 1.5e−8` ifadesi **doğrudur** (Q57.1'de birebir yeniden üretildi:
`1.5015e−8`), ancak bu yalnızca **fuel enerjisi bütçesine** göre küçüklüğü gösterir.
ψ sektörünün kendi ölçeğine göre aktarım **küçük değildir**:

```
∫abs(Q_ψ^B) dt / rho_ψ^B(0) = 1.984e3
```

Bu iki iddia Q57.1'de **ayrı** raporlanmıştır ve birbirinin yerine kullanılmamalıdır.

## 4. Doğal IC yeniden değerlendirmesi

Doğal eşik-sonrası IC `(ψ, ψ̇) = (0, 0)`'dır. Q57.1 `ψ = 0` alt-manifoldunda **tüm** kaynak
terimlerinin (Φ ve ψ, her iki konvansiyonda) **tam sıfır** olduğunu bağımsız olarak doğruladı
(`SEED_0` koşusu: üç integral de `0.0`). Bu, QFA'nın `R₄ = 1/2` sonucunun **kanal açısından da**
korunduğunu gösterir.

## 5. Verdict

> **`QFA_RESULT_UNCHANGED`**

QFA'nın `THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION` kararı ve Q57'nin
`CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT` kararı **değişmez**. Q57.1 yalnızca Q57'nin
kaynak teriminin **konvansiyon koşulunu** ekler.

## 6. Kapsam dışı

* QFA'nın düşük ölçekli kontrol sonuçları (bu denetimde yeniden hesaplanmadı, değişmedi).
* `ξR` bağlaşması ve ψ–SM sektörü (kanonik girdiler yok).
