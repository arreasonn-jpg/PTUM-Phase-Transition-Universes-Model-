# Kovaryant Türetim (Q57.1)

## 1. Enerji-momentum tensörleri

```
T_Φ^{μν} = ∂^μΦ ∂^νΦ + g^{μν} (−½(∂Φ)² − V_eff(Φ))
T_ψ^{μν} = ∂^μψ ∂^νψ + g^{μν} (−½(∂ψ)² − V_ψ(Φ,ψ))
```

Skaler alanlar için kovaryant türevler yer değiştirdiğinden geçerli genel kimlik:

```
∇_μT_ψ^{μν} = ∂^νψ (□ψ − ∂V_ψ/∂ψ) − (∂V_ψ/∂Φ) ∂^νΦ
```

ψ'nin hareket denklemi `□ψ = ∂V_ψ/∂ψ` olduğu için ilk terim **tam olarak** yok olur. Geriye:

```
∇_μT_ψ^{μν} = −(∂V_ψ/∂Φ) ∂^νΦ
```

**Kritik nokta:** ψ denkleminde Φ'ye bağlı *tek kuvvet* `m_eff²(Φ)`'tir; ψ¹ içeren çapraz terim
(trilinear) yoktur. Bu yüzden yukarıdaki ilk terim sıfırlanır ve kaynak **tek terimli** olur.
Bu, kanonik modelin yapısal bir özelliğidir (main.tex:2481, 2138).

## 2. Konvansiyon B (etkin kütle)

`V_ψ^B = m_eff²(Φ)ψ²/2 + λ_ψψ⁴/4` ⇒ `∂V_ψ/∂Φ = 2c Φ ψ²`, dolayısıyla

```
Q_ψ^ν ≡ ∇_μT_ψ^{μν} = −2c Φ ψ² ∂^νΦ ,      Q_Φ^ν = +2c Φ ψ² ∂^νΦ = −Q_ψ^ν
⇒ ∇_μ(T_Φ + T_ψ)^{μν} = 0
```

## 3. Zaman bileşeni: `∂⁰ = −∂_t`

`(−,+,+,+)` imzasında `g^{00} = −1`:

```
∂_0Φ = Φ̇        (kovaryant zaman bileşeni)
∂^0Φ = g^{00}∂_0Φ = −Φ̇
Q_ψ^0 = −2c Φ ψ² (−Φ̇) = +2c Φ ψ² Φ̇ = +(αm_ψ²/E_th²) Φ ψ² Φ̇
```

Bu, Q57'nin `Q_ψ⁰ = −Q_Φ⁰ = +(αm_ψ²/E_th²)Φψ²Φ̇` ifadesiyle **birebir** aynıdır.
`∇^0φ = −φ̇` (main.tex:2602-2603) çapası doğrulanmıştır.

İşaret yalnızca bu zincirden belirlenmiştir; "fiziksel aktarım yönü" yorumundan **türetilmemiştir**.
Sayısal kontrol: `Q_from_nu_form == Q_from_0_form` (bağıl fark `0.0`).

## 4. Konvansiyon A (ayrılabilir)

`V_ψ^A = −m_ψ²ψ²/2 + λψ⁴/4` (Φ'den bağımsız) ⇒ `∂V_ψ^A/∂Φ = 0`, yani T_ψ^A'nın tek başına
kovaryant diverjansı **sıfırdır**; etkileşim `U` ayrı bir tensör parçası olarak eklenmelidir:

```
∇_μT_ψ^{A,μν} = 0  (yalnız başına)
∇_μT_U^{μν}   = −(∂U/∂ψ)∂^νψ − (∂U/∂Φ)∂^νΦ + …
```

Bunun hareket denklemine yansıması: ψ EOM'unda `∂U/∂ψ = 2cΦ²ψ` terimi kalır, dolayısıyla

```
Q_ψ^{A,ν} = +2c Φ² ψ ∂^νψ ,   Q_ψ^{A,0} = −2c Φ² ψ ψ̇
```

Bu ifade `Q_ψ^B`'den **farklıdır**; fark tam olarak `dU/dt`'dir (bkz. `ENERGY_SPLIT_CONVENTIONS.md`).

## 5. Φ sektörü: konvansiyondan bağımsız

`T_Φ` her iki konvansiyonda da yalnızca `V_eff` içerir. `□Φ − V_eff' = +2cΦψ²` olduğundan

```
∇_μT_Φ^{μν} = +2c Φ ψ² ∂^νΦ = Q_Φ^ν      (A ve B'de AYNI)
Q_Φ^0 = −2c Φ ψ² Φ̇
```

Bu, denetimin en güçlü sonucudur: **Φ'nin kendi enerji kaynağı konvansiyondan bağımsızdır.**

## 6. Homojen süreklilik denklemleriyle eşdeğerlik

`∇_μT_i^{μ0} = ρ̇_i + 3H(ρ_i+p_i)` (FRW, homojen) olduğundan kovaryant türetim ile
`ENERGY_SPLIT_CONVENTIONS.md`'deki homojen türetim aynı denklemlerdir. Eşdeğerlik
**80 basamaklı decimal aritmetiği** ile doğrulandı (float aritmetiği burada kullanılamaz:
`3HΦ̇` terimi kaynak terimden `1e12+` mertebe büyüktür ve katastrofik iptal üretir):

| kontrol | en büyük göreli artık |
|---|---|
| `Q_Φ` kimliği | `1.8e−34` |
| `Q_ψ^B` kimliği | `<1e−15` |
| `Q_ψ^A` kimliği | `2.9e−17` |
| toplam korunum (A) | `<1e−15` |
| toplam korunum (B) | `<1e−15` |

Artık taban çizgisi `~1e−16`'dır (kanonik sabitler 16-17 basamaklık float olarak alınır).

## 7. Uyarı

Yukarıdaki kimlikler **klasik, homojen** alanlar içindir. Kuantum döngü düzeltmeleri,
`ξR` bağlaşması ve ψ–SM sektörü bu türetimin dışındadır (Q57 envanterindeki `MISSING`
ve `CONDITIONAL` sınıfları aynen geçerlidir).
