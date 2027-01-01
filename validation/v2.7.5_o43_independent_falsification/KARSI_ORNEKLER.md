# Karşı örnekler ve başarısızlık koşulları

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**JSON:** `O43_COUNTEREXAMPLES.json` (11 kalem)
**Kural:** Bu denetimde **geri çekilen veya daraltılan her iddia** burada, onu öldüren sayı ile birlikte
görünmek zorundadır. Bir iddia "sezgisel olarak zayıf" diye geri çekilmez; sayı gösterilir.

---

## X1 — A3'e karşı: evrensel pompalama yasağı yanlış (A = 1)

```
a = −1,  q = 5   ⇒  μ = 1.5223431   >   A = 1
```

Üç bağımsız sayısal yol (ölçekli adım çarpımı N1, Riccati N2, temel matris ODE N3) aynı değeri verir.
`μ/A = 1.52`: modülasyon büyümeyi **%52 artırmıştır**. "Parametrik modülasyon büyümeyi yalnızca bastırır"
ifadesi bu noktada ölür.

## X2 — A3'e karşı: küçük A köşesi (A = 0.1)

```
a = −0.01,  q = 1   ⇒  μ = 0.2702911,   A = 0.1   ⇒   μ/A = 2.703
```

Aynı iddianın en zayıf olduğu köşe: küçük `A`'da `q/A² = 100` mertebesindedir, yani "küçük genlik"
rejimi tamamen terk edilmiştir.

## X3 — A3'e karşı: büyük A (A = 2)

```
a = −4,  q = 20   ⇒  μ = 2.8452246   ⇒   μ/A = 1.423
```

## X4 — B5'e karşı: uyarım enerjisi her zaman artmaz

Kuyu derinleşirken (`dm_eff²/dt < 0`) bile, tabanın **üstünde** uyarım enerjisi azalır:

| ψ/ψ_min | Q_ham | Q_uyarım = ½(dm²/dt)(ψ² − ψ_min²) | yön |
|---|---|---|---|
| 0.25 | −4.45e58 | **+6.68e59** | ψ'ye akar |
| 1.00 | −7.12e58 | +1.29e44 (≈ 0) | akış yok |
| 2.00 | −2.85e60 | **−2.14e60** | ψ'den Φ'ye akar |
| 5.00 | −1.78e61 | **−1.71e61** | ψ'den Φ'ye akar |

Koşulsuz cümle ("kuyu derinleşirken uyarım enerjisi artar") `|ψ| > ψ_min` için yanlıştır.

## X5 — C3/C6'ya karşı: tachyon her zaman açık değildir

Ön-kayıt başlangıcı `Φ₀ = (1+offset)Φ_c`:

| offset | Φ₀/Φ_c | dönüm noktası (üst) | duty (tachyon açık) |
|---|---|---|---|
| 0.01 | 1.010 | 1.2401 | 0.9103 |
| 0.10 | 1.100 | 1.3512 | 0.7264 |

Alan her yarım çevrimde `Φ_c`'yi geçer ⇒ `min|m_eff²| = 0` ⇒ `γ_min = 0` ⇒ **`G_lower = 0`**.
"Tachyon her zaman açıktır" varsayımı bu başlangıç koşuluyla çelişir; alt sınır boşalır.

## X6 — D5'e karşı: yuvalanma sabiti 18.2 değil 41.5

```
Q*(y) = (92y − 83)/(9y),   Q*(y) = 10   ⇒   y = 41.5
```

ve `Q*(6.635742994310369) = 8.832442 ≠ 10`. Ayrıca **ham konvansiyonda** T2 `Q > 10.2222` olduğundan
`T3 ⇒ T2` hiç sağlanmaz: yuvalanma ifadesi konvansiyona bağlıdır.

## X7 — "y → 1 ⇒ w → 1/3 (her Q için)" limitine karşı

Bu limit yalnızca **sabit Q ile yol** üzerinde doğrudur. Fiziksel yörüngelerde `y = 1 ⟺ Q = 1` (alan tam
olarak tabanda), ve o noktada `w_exc = 0/0`'dır. Yani `y → 1` limiti fiziksel olarak `Q → 1` ile birlikte
gelir; "her Q için" okuması erişilemez bir bölgeyi tarif eder.

## X8 — E1'e karşı: `Φ_c` bir yavaş-yuvarlanma uç noktası değildir

```
ε_H(Φ_c) = 2.0166  (kod konvansiyonu)
ε_H(Φ_c) = 2.0363  (ön-kayıt metni konvansiyonu)
```

İki konvansiyonda da `ε_H = 1` değildir. `Φ_c`, tek-alan yolunun `ε_H = 1` noktası olarak **tanımlanamaz**;
bağımsız bir parametre olarak alınmalıdır. Bunun doğrudan sonucu: `½Φ̇² ≤ V/2` biçimindeki yavaş-yuvarlanma
girdisi (Denetim C'de `ρ_max` için kullanılıyor) bu noktada savunulamaz.

## X9 — A6'ya karşı: `a < 0` için kararlı adacıklar vardır

```
a = −0.09 :  q ∈ [0.45, 0.80]  →  kararlı (|tr M|/2 < 1)
a = −0.25 :  q ∈ {0.80, 1.00}  →  kararlı
a = −1.00 :  q ≤ 2             →  kararlı bölge yok
```

Ölçüm iki bağımsız yolla (N1 ve N3) doğrulanmıştır. "a < 0 ⇒ her zaman kararsız" ifadesi yanlıştır; doğrusu
"**Sturm şeridi `|a| ≥ 2|q|` içinde** kararsız"dır. Izgaranın tamamı `q = 0.981·|a|/2`'de, yani şeridin
hemen içinde olduğu için bu hata görünmez kalmıştır.

Ayrıca `μ`, `q`'ya göre **monoton değildir**: `a = −1` için `μ(1) = 0.8442`, `μ(1.5) = 0.3687`,
`μ(2) = 0.7554`.

## X10 — D8'e karşı: `w_exc`'nin fiziksel bölgede kutbu var

`3Qy − 4y + 1 = 0 ⇔ y = 1/(4 − 3Q)`:

| Q | y_kutup | Q·y | pay (Qy − 1) |
|---|---|---|---|
| 1.00 | 1.0000 | 1.000 | 0.000 → 0/0 |
| 1.05 | 1.1765 | 1.235 | 0.235 |
| 1.10 | 1.4286 | 1.571 | 0.571 |
| 1.20 | 2.5000 | 3.000 | 2.000 |
| 1.30 | 10.0000 | 13.000 | 12.000 |

`Q·y ≥ 1` ve `y ≥ 1` sağlandığı için **her nokta fiziksel olarak erişilebilir**. Demek ki
`|w_exc − 1/3| ≤ 0.05` koşulu `1 ≤ Q < 4/3` şeridinde tek bir `Q > Q*(y)` eşitsizliğine indirgenemez.
Küçük salınımlar (`Q → 1`) tam bu şeritte yaşadığı için bu bir köşe durumu değildir.

## X11 — C7'ye karşı: 29 "kanıtlanmış yeterli" satır, ön-kayıt başlangıcıyla 0'a iner

| değişken | yeterli | yetersiz | çözülemedi | geçersiz |
|---|---|---|---|---|
| O4.2 tanımları (`ρ_A = 0.99516`, `duty = 1`) | 29 | 0 | 9 | 7 |
| ön-kayıt başlangıcı, offset 0.01 | **0** | 0 | **38** | 7 |
| ön-kayıt başlangıcı, offset 0.10 | **0** | 0 | **38** | 7 |
| salım noktası genliği 0.99, tachyon elle açık | 35 | 0 | 3 | 7 |

Aritmetik yeniden üretilebilir; ama "kanıtlanmış yeterli" etiketi, kampanyanın kendi başlangıç koşulunun
ihlal ettiği bir varsayıma (`A_Φ = 0.99516Φ_c`, `duty = 1`) bağlıdır.

---

## Başarısızlık koşulları (iddiaları öldürecek gelecekteki gözlemler)

| iddia | onu öldürecek gözlem |
|---|---|
| A1 | `(μ − A)/q²`'nin `−1/(4A(1+A²))`'den yapısal (q⁴ dışı) sapması |
| A5 | ızgara geometrilerinden birinde `μ ≥ A` |
| B1–B4 | etkiye inhomojen bir terim eklenince `Q`'nun değişmesi |
| C3 | `|Φ| ≤ A_Φ` sağlayan bir başlangıç koşulunda `G_lower`'ın `req`'in altında kalması |
| C4 | O4.2 tanımlarıyla bile sayımların tutmaması (bu denetimde tuttu) |
| D2 | sönümlü bir yörüngede `w_exc`'nin bu kapalı formdan sapması |
| D5 | `Q*`'nın y'ye bağımlılığının kaybolması |
| E1 | `Φ_c`'nin `ε_H = 1` noktasına eşit olduğu bir konvansiyon bulunması |

Bu tablo **açık uçların listesidir**: her satır, o iddianın hangi gözlemle çökeceğini önceden yazar.
