# Aktarım Yönünün Yeniden Değerlendirilmesi (Q57.1)

## 1. İşaret kuralları

```
Q_Φ   = −2c Φ ψ² Φ̇        sign = −sign(Φ Φ̇)      (konvansiyondan BAĞIMSIZ)
Q_ψ^B = +2c Φ ψ² Φ̇        sign = +sign(Φ Φ̇)
Q_ψ^A = −2c Φ² ψ ψ̇        sign = −sign(ψ ψ̇)
```

## 2. Durum tablosu (`Q571_DIRECTION.json`)

| durum | `Q_Φ` | `Q_ψ^B` | `Q_ψ^A` | Φ kazanır mı | A ve B aynı işaret mi |
|---|---|---|---|---|---|
| kanonik yokuş (Φ>0, Φ̇<0), ψ dışa | **> 0** | **< 0** | < 0 | evet | evet |
| kanonik yokuş, ψ içe | > 0 | < 0 | **> 0** | evet | **hayır** |
| fuel tırmanıyor (Φ̇>0) | < 0 | > 0 | < 0 | hayır | **hayır** |
| Φ<0, Φ̇<0 | < 0 | > 0 | < 0 | hayır | evet |

Tek başına bu tablo bile "yön" iddiasının **konvansiyona ve ψ'nin hareket yönüne** bağlı
olduğunu gösterir: `Q_ψ^A` işareti `ψψ̇`'ye bağlıdır, `Q_ψ^B` ise `ΦΦ̇`'ye.

## 3. Kanonik yokuşta ne oluyor? (referans koşu)

| nicelik | değer |
|---|---|
| `Q_Φ > 0` olduğu zaman oranı | `0.526` |
| `∫Q_Φ dt` | `+7.1514e51 GeV⁴` |
| `∫Q_ψ^B dt` | `−7.1514e51 GeV⁴` |
| `∫Q_ψ^A dt` | `−6.2469e51 GeV⁴` |
| `ΔU` | `−9.0444e50 GeV⁴` |

**Sonuç (konvansiyon B):** kanonik yokuşta Φ sektörü enerji **kazanır**, ψ sektörü enerji
**kaybeder** ⇒ yön **ψ → Φ**'dir. Q57'nin niteliksel ifadesi bu konvansiyonda doğrudur.

**Ancak:** işaretler zamanın yalnızca `%52.6`'sında bu yöndedir (Φ sıfır geçişlerinde ve
salınım dönemlerinde işaret döner). Bu nedenle "sürekli bir Φ→ψ akışı yok" demek doğru,
"sürekli ψ→Φ akışı var" demek de **yanlış** olur: kanal, işareti zamanla değişen korunumlu bir
karışım akımıdır.

## 4. Büyük seed kontrolü: konvansiyonlar ÇELİŞİR

| koşu | `η_B` | `η_A` | yorum |
|---|---|---|---|
| `ψ_init = 0.001 ψ_0` | `−4.031e−12` | `−4.285e−12` | aynı işaret |
| `ψ_init = ψ_0` | `−2.475e−11` | `−2.162e−11` | aynı işaret |
| **`ψ_init = 200 ψ_0`** | **`−4.279e−08`** | **`+9.492e−08`** | **ZIT işaret** |

Bu, denetimin en önemli yeni bulgusudur: **aktarım yönü konvansiyondan bağımsız değildir.**
Kanonik ölçekli seedlerde (≤ `ψ_0` mertebesi) iki konvansiyon aynı işareti verir; klasik büyük
seedlerde vermez. Bu nedenle "ψ → Φ" ifadesi **kanonik ölçek + konvansiyon B** koşuluyla
sınırlandırılmalıdır.

## 5. `ψ = 0` değişmez alt-manifoldu (yeniden doğrulandı)

```
ψ = 0 ⇒ ∂V_act/∂ψ = 0 ⇒ ψ̈ = 0 ⇒ ψ(t) ≡ 0
⇒ Q_ψ^B = 0, Q_ψ^A = 0, Q_Φ = 0, dU/dt = 0   (tam sıfır, sayısal gürültü değil)
```

Sayısal kanıt: `SEED_0` koşusunda `∫Q_Φ dt = ∫Q_ψ^B dt = ∫Q_ψ^A dt = 0.0` **birebir**;
Φ üzerindeki çapraz kuvvet de sıfırdır. Bu, main.tex:720'deki "sıfır-alan tam çözümdür"
ifadesiyle uyumludur. Q57'nin `TRIVIAL_ZERO_SEED_INVARIANT` sınıflandırması bu denetimde de
korunur.

## 6. Enerji azalması ≠ karşı sektörün kazanması

Bir sektörün enerjisi azalırken diğerinin artması **otomatik değildir**:

```
Δρ_ψ^B = ∫Q_ψ^B dt − 3∫H(ρ_ψ+p_ψ) dt
Δρ_ψ^B = −2.4764e52   (∫Q = −7.1514e51, Hubble seyrelmesi = +1.7612e52)
```

Yani ψ sektörünün enerjisindeki değişimin **%71'i Hubble seyrelmesidir**, yalnızca `%29'u`
aktarım terimidir. Bu, "enerji aktarıldı" ifadesini `∫Q` ile özdeşleştirmenin neden yanlış
olduğunu gösterir.
