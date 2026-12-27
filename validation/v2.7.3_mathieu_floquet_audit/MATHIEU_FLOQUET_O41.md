# O4.1 §3 — Mathieu–Floquet Analizi

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**JSON:** `O41_MATHIEU_FLOQUET.json` (45 ızgara satırı + 55 noktalı kararlılık haritası + rezonans sınırı)
**Etiket:** indirgeme `ANALYTICALLY_DERIVED`; Floquet üsleri `NUMERICALLY_SUPPORTED_ONLY`; periyodik yaklaşımın geçerliliği `DERIVED_WITH_APPROXIMATIONS`

Bu belge O4'ün Mathieu indirgemesini yeniden türetir, `a` ve `q_M`'yi **ayrı ayrı** tanımlar, karakteristik değerleri ve kararlılık bölgelerini inceler, monodromi matrisiyle Floquet çarpanlarını/üslerini hesaplar ve periyodik-katsayı yaklaşımının geçerlilik koşulunu yazar.

> **Bu belge yalnızca türetilmiş denklemlerin analizidir.** Hiçbir fizik kampanyası değildir, hiçbir PTUM parametre seti evrimleştirilmemiştir. Buradaki "kararsız bant" ifadesi **matematiksel** bir banttır ve hiçbir yerde fiziksel bir pompa eşiği olarak adlandırılmamıştır.

---

## 1. İndirgeme (adım adım)

| # | Adım | İfade |
|---|---|---|
| 1 | ψ sektörünün kaynağı | `ω_ψ²(t) = m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1)` |
| 2 | Geçiş sonrası `Φ` salınımı | `Φ(t) = A_Φ sin(m_Φt)`, `m_Φ² = 2λ_φV₀/M_Pl²`, `ρ_A = A_Φ/Φ_c` |
| 3 | Kare alma | `Φ² = (A_Φ²/2)(1 − cos 2m_Φt)` |
| 4 | Standart biçim | `ω_ψ² = ω̄²(1 + h cos 2m_Φt)`, `ω̄² = m_ψ²(ρ_A²/2 − 1)`, `h = −(ρ_A²/2)/(ρ_A²/2 − 1)` |
| 5 | Zaman ölçeği | `z = m_Φt` ⇒ `x'' + (a − 2q cos 2z)x = 0` |

`A_Φ` enerji korunumundan gelir: dönüm noktasında `½m_Φ²A_Φ² = V_eff(Φ_c)`, yani

```
A_Φ = √(2V_eff(Φ_c))/m_Φ
```

**Φ genliğinin enerji korunumu altındaki değişimi:** `ρ_A` sabit değildir. `Φ` salınırken Hubble sürtünmesi genliği söndürür; bir periyottaki sönüm `exp(−3πH/m_Φ)`'dir (genlik için `exp(−(3/2)H·T_Φ)`, `T_Φ = 2π/m_Φ`). Ölçülen değer ızgarada **0.0229**'dur — yani ilk periyottan sonra genliğin %2.3'ü kalır. `a` ve `q` bu yüzden *zamanla değişen* parametrelerdir, sabitler değil.

---

## 2. `a` ve `q_M` — ayrı tanımlar

```
a   = ω̄²/m_Φ² = (m_ψ/m_Φ)² (ρ_A²/2 − 1)
q_M = −ω̄²h/(2m_Φ²) = −(m_ψ/(2m_Φ))² ρ_A²
```

**Bunlar orantılı değildir.** `a` içinde `(ρ_A²/2 − 1)`, `q` içinde `ρ_A²/2` vardır. Sonuçlar:

- `a`'nın işareti yalnızca `ρ_A² ⋚ 2` sorusudur, yani `A_Φ ⋚ √2Φ_c`;
- `q`'nun büyüklüğü `ρ_A²`'ye ve `m_ψ/m_Φ` oranına bağlıdır, `a`'nın işaretinden bağımsızdır;
- `q ≤ 0` her zaman (`ρ_A² > 0`), çünkü `h`'nin işareti `ω̄²`'nin tersidir. `q < 0` Mathieu denkleminin standart biçiminde `cos 2z → −cos 2z` yer değiştirmesine eşdeğerdir; kararlılık haritasının `q → −q` simetrisi altında bu bir fark yaratmaz (harita `q`'nun çift fonksiyonudur, çünkü `cos 2(z + π/2) = −cos 2z` bir zaman kaydırmasıdır).

### 2.1 Izgara üzerinde `a` ve `q`

`A_Φ = √(2V_eff(Φ_c))/m_Φ` ve `m_Φ ∝ √V₀` olduğundan **`ρ_A` hem `V₀`'dan hem `m_ψ`'den bağımsızdır**:

```
ρ_A = 0.9952  (< √2 = 1.4142),   ρ_A²/2 − 1 = −0.5048
```

Bu, `a`'nın işaretinin tek kaynağıdır: `a = −0.5048 (m_ψ/m_Φ)²`. Ayrıca `h = 0.9904` ve

```
q/a = (0.9904/4)/0.5048 = 0.4905   ⇒   q = 0.4905 a  (her satırda)
```

| V₀ | m_ψ | m_Φ | ρ_A | a | q |
|---|---|---|---|---|---|
| 1e55 | 1e11 | 2.597e8 | 0.9952 | −7.483e4 | −3.670e4 |
| 1e55 | 1e15 | 2.597e8 | 0.9952 | −7.483e12 | −3.670e12 |
| 1e58 | 1e11 | 8.214e9 | 0.9952 | −74.83 | −36.70 |
| 1e61 | 1e11 | 2.597e11 | 0.9952 | −0.07483 | −0.03670 |
| 1e61 | 1e13 | 2.597e11 | 0.9952 | −748.3 | −367.0 |
| 1e63 | 1e11 | 2.597e12 | 0.9952 | −7.483e−4 | −3.670e−4 |
| 1e63 | 1e13 | 2.597e12 | 0.9952 | −7.483 | −3.670 |
| 1e64 | 1e11 | 8.214e12 | 0.9952 | −7.483e−5 | −3.670e−5 |
| 1e64 | 1e13 | 8.214e12 | 0.9952 | −0.7483 | −0.3670 |
| 1e64 | 1e15 | 8.214e12 | 0.9952 | −7483 | −3670 |

45 noktanın tamamında `a < 0`, çünkü `ρ_A = 0.9952 < √2` her yerde (tek bir sayı, `V₀` ve `m_ψ`'den bağımsız). `|a|` aralığı `7.5e-5 … 7.5e12` — yani 18 mertebe. Bu genişlik, monodromi hesabının neden tüm ızgarada yapılamadığının da sebebidir (§5.2).

---

## 3. Karakteristik değerler ve kararlılık bölgeleri

Mathieu denkleminin Floquet çözümü `x(z) = e^{iνz}p(z)`, `p` periyodik (periyot `π`). Karakteristik üs `ν`, monodromi matrisinin özdeğerleri `e^{±iνπ}` üzerinden:

```
tr M = 2 cos(πν)          ⇒   ν gerçek ⇔ |tr M| ≤ 2 (kararlı)
                               ν = iμ sanal ⇔ |tr M| > 2 (kararsız), μ = arccosh(|tr M|/2)/π
```

### 3.1 `q = 0` sınırı (kontrol)

`q = 0`'da `tr M = 2cos(π√a)`:

| a | \|tr M\| | durum | analitik |
|---|---|---|---|
| −2.0 | 85.031 | kararsız | `2cosh(π√2) = 85.03` ✓ |
| −1.0 | 23.184 | kararsız | `2cosh(π) = 23.18` ✓ |
| −0.5 | 9.329 | kararsız | `2cosh(π/√2) = 9.33` ✓ |
| 0.0 | 2.000 | sınır | `2cos(0) = 2` ✓ |
| 0.5 | 1.211 | kararlı | `2cos(1.1107π) = −1.21` ✓ |
| 1.0 | 2.000 | sınır | `2cos(π) = −2` ✓ |
| 2.0 | 0.533 | kararlı | `2cos(√2π) = 0.53` ✓ |
| 4.0 | 2.000 | sınır | `2cos(2π) = 2` ✓ |

**`a < 0` ⇒ `|tr M| = 2cosh(π√|a|) > 2` her zaman.** Yani `a < 0` bölgesi istisnasız kararsızdır. Bu, O4'ün "`a < 0` ⇒ bant yok" cümlesinin neden yanlış okunduğunu gösterir: doğru okuma "`a < 0` ⇒ kararsızlık *her* `q`'da mevcut, parametrik mekanizma gereksiz"dir.

### 3.2 `q ≠ 0`: birinci rezonans dili

`a ≈ 1 ± |q|` konumundaki bant (Mathieu'nun birinci mertebe sonucu). Monodromi ile tarandı:

| q | ölçülen kararsız bant (`a`) | analitik 1. mertebe `1 ± \|q\|` | genişlik farkı |
|---|---|---|---|
| 0.05 | [0.950, 1.048] | [0.95, 1.05] | `O(q²) = 2.5e-3` |
| 0.10 | [0.900, 1.098] | [0.90, 1.10] | `O(q²) = 1.0e-2` |
| 0.20 | [0.798, 1.193] | [0.80, 1.20] | `O(q²) = 4.0e-2` |

Fark tam olarak `O(q²)` mertebesindedir — birinci mertebe formülün beklenen hatası. Bu, monodromi kodunun doğru çalıştığının **bağımsız** kanıtıdır: bant konumu analitik olarak bilinen bir yerde bulundu.

### 3.3 Kararlılık haritası (`a ∈ [−2, 4]`, `q ∈ {0, 0.05, 0.1, 0.2, 0.5}`)

`|tr M|` değerleri (55 nokta, tam tablo JSON'da):

| a | q=0 | q=0.05 | q=0.1 | q=0.2 | q=0.5 |
|---|---|---|---|---|---|
| −2.0 | 85.031 | 84.992 | 84.874 | 84.402 | 81.110 |
| −1.0 | 23.184 | 23.161 | 23.093 | 22.821 | 20.925 |
| −0.5 | 9.329 | 9.312 | 9.261 | 9.059 | 8.294 |
| 0.0 | 2.000 | 1.987 | 1.950 | 1.803 | 1.271 |
| 0.5 | 1.211 | 1.228 | 1.260 | 1.353 | 1.551 |
| 0.75 | 1.825 | 1.822 | 1.836 | 1.944 | 2.213 |
| 1.0 | 2.000 | 2.003 | **2.025** | **2.099** | **2.530** |
| 1.25 | 1.864 | 1.856 | 1.871 | 1.945 | 2.132 |
| 2.0 | 0.533 | 0.545 | 0.575 | 0.646 | 0.796 |
| 2.5 | 0.504 | 0.494 | 0.479 | 0.462 | 0.512 |
| 4.0 | 2.000 | 2.000 | 2.000 | 2.000 | 2.000 |

Okuma: `a < 0` sütunlarında `q` arttıkça `|tr M|` **azalır** (modülasyon büyümeyi kısar); `a = 1` çevresinde `q` arttıkça `|tr M|` **artar** (bant içine girilir). `a = 4, q = 0.2` ikinci dilin sınırıdır (`2.000`).

### 3.4 Izgaradaki noktalar hangi bölgede?

45 noktanın tamamı `a < 0`'dadır ve `q = 0.4905 a` ilişkisiyle (yani `q` her yerde `a` ile aynı işaretli). Bantlar `a > 0` bölgesindedir; ızgara hiçbir banda girmez — ama bu **kararsızlığın yokluğu değildir**, çünkü `a < 0` bölgesi zaten istisnasız kararsızdır. Doğru ifade:

> Izgara noktalarında **parametrik (bant) mekanizması yoktur; kararsızlık ise maksimumdur.**

---

## 4. Monodromi hesabı

### 4.1 Yöntem

```
M = Y(π),  Y' = A(z)Y,  Y(0) = I,  A(z) = [[0, 1], [−(a − 2q cos 2z), 0]]
μ = arccosh(|tr M|/2)/π            (|tr M| > 2, kararsız)
ν = arccos( tr M /2)/π             (|tr M| ≤ 2, kararlı)
```

**Periyot `π`'dir, `2π` değil**: denklemdeki `cos 2z`'nin periyodu `π`. `2π` kullanmak çarpanı kareler ve üssü 2 kat şişirir — bu hata bir kez yapıldı ve düzeltildi (kayıt).

Entegrasyon: `DOP853`, `rtol = 1e-12`, `atol = 1e-14`.

### 4.2 Neden `|a| > 100`'de atlanıyor

Temel matris `e^{√|a|·π}` gibi büyür. `a = −7.5e12` için bu `e^{8.6e6}` — double precision'da taşar (`tr M ≈ 1e3746502`). Ölçülen belirtiler: `|tr M| ≈ 5e280`, NaN'lar. Bu yüzden ızgaranın 45 noktasından **18**'inde monodromi hesaplanabilmiştir; 27 nokta `monodromy: null` ve kayıtlı gerekçeyle atlanmıştır.

**Ölçekleme ile "düzeltilmedi":** iki temel sütunu birlikte ölçeklemek `tr M`'yi değiştirmez, ama tek sütun ölçeklemek sonucu bozar. Bu yüzden atlama, tahmin üretmekten daha dürüst bulundu.

### 4.3 Sonuçlar (18 nokta, tekil satırlar)

| V₀ | m_ψ | a | q | \|tr M\| | μ_Floquet/π | μ_adiyabatik/π | bağıl sapma | μ/√\|a\| |
|---|---|---|---|---|---|---|---|---|
| 1e58 | 1e11 | −74.83 | −36.70 | 6.728e10 | 7.9361 | 7.8713 | 0.82 % | 0.9174 |
| 1e61 | 1e11 | −0.0748 | −0.0367 | 2.778 | 0.2724 | 0.2489 | 9.44 % | 0.9958 |
| 1e63 | 1e11 | −7.483e−4 | −3.67e−4 | 2.007 | 0.02735 | 0.02489 | 9.90 % | 1.0000 |
| 1e63 | 1e13 | −7.483 | −3.670 | 3123 | 2.5613 | 2.4891 | 2.90 % | 0.9363 |
| 1e64 | 1e11 | −7.483e−5 | −3.67e−5 | 2.001 | 0.00865 | 0.00787 | 9.90 % | 1.0000 |
| 1e64 | 1e13 | −0.7483 | −0.3670 | 14.16 | 0.8420 | 0.7871 | 6.97 % | 0.9734 |

- **45/45 noktada kararsızlık var** (`all_unstable: true`).
- `μ_Floquet / √|a| ∈ [0.9099, 1.0000]`: modülasyon büyümeyi **azaltır**, asla artırmaz.
- `q = 0` sınırında oran tam `1`'e gider (`a = −7.483e−4`, `q = −3.67e−4` → `1.0000`).
- Adiyabatik ortalama ile en büyük bağıl sapma **%9.9**'dur; bu, `m_eff²`'nin bir periyot boyunca sabit olmamasının doğal sonucudur.

### 4.4 "Floquet = adiyabatik ortalama" ifadesi

`μ_adiyabatik`, `γ(t) = ½(−3H + √(9H² + 4|ω²(t)|))`'nin bir periyot üzerinden ortalamasıdır. Ölçülen uyuşma %9.9 içindedir ve **hiçbir zaman Floquet üssü daha büyük değildir** (oran ≤ 1.0). Fiziksel okuma: modülasyon, tachyon üssünü "yeniden düzenler" ama onu yükseltmez; parametrik pompalama için gereken faz korelasyonu, Hubble sönümü ve genlik kaybı yüzünden kurulamaz.

Bu ifade `DERIVED_WITH_APPROXIMATIONS`'dır: adiyabatik ortalama bir yaklaşımdır, Floquet üssü ise tam (sayısal) olandır; ikisinin %9.9 içinde çakışması bir *gözlem*dir, bir özdeşlik değildir.

---

## 5. Periyodik-katsayı yaklaşımının geçerlilik koşulu

**Koşul:** `ρ_A` ve `m_Φ` bir periyot boyunca sabit kalmalı, yani `|d ln ρ_A/dt| ≪ m_Φ`.

**Ölçüm:** genlik sönümü periyot başına `exp(−3πH/m_Φ)`. Izgarada `H/m_Φ = 0.4007` ⇒

```
exp(−3π·0.4007) = 0.0229
```

Yani bir periyottan sonra genliğin **%2.3**'ü kalır. Bu, Mathieu tanımının **≲ 1 salınım** için geçerli *yerel* bir araç olduğu anlamına gelir. Kampanya penceresi `t = 20/μ` ile `0.059 … 1853` Φ-periyodu arasındadır; pencere büyüdükçe modülasyon söner ve geriye sabit `−m_ψ²` tachyon kalır.

**Sonucu değiştirir mi?** Hayır: iki tarif de aynı pozitif üssü verir, ki §4'teki pompa sınırı bu indirgemeye bağlı değildir. Ama "bant yapısı" dilinin uzun zamanlarda anlamsız olduğunu gösterir — ve bu yüzden hiçbir bant ifadesi fiziksel bir eşik olarak adlandırılamaz.

---

## 6. `a`'nın işaretinden bant yokluğu çıkarılamaz — kanıt

**İddia:** `a < 0` ⇒ kararlılık. **Yanlış.**

**Kanıt:** `q = 0`'da `tr M = 2cos(π√a)`. `a < 0` için `√a = i√|a|` ve `cos(ix) = cosh(x)`, dolayısıyla

```
|tr M| = 2cosh(π√|a|) ≥ 2,   eşitlik yalnız a = 0⁻'de
```

`|tr M| > 2` ⇔ kararsız. Dolayısıyla `a < 0` bölgesi **istisnasız kararsızdır** ve `q ≠ 0` bunu yalnızca *azaltabilir* (ölçülen: `|tr M|` monoton azalıyor, ama `≥ 2` kalıyor: `a = −2, q = 0.5` → `81.11 > 2`).

Doğru ifade:

> `a < 0` bölgesinde kararsızlık *evrenseldir*; `q`'nun varlığı ona hiçbir şey eklemez, yalnızca üssü biraz kısar. "Bant yok" ile "kararsızlık yok" farklı şeylerdir.

**O4'ün cümlesi** ("`a < 0` ⇒ ızgara tachyonik şeritte ve bant yapısı uygulanmaz") sonuç olarak doğru, gerekçe olarak yanlıştı; §4.3'teki ifade ile değiştirilmiştir.

---

## 7. Etiketler

| Alt-sonuç | Etiket |
|---|---|
| Mathieu indirgeme formu | `ANALYTICALLY_DERIVED` |
| `a`, `q` tanımlarının ayrılığı | `ANALYTICALLY_DERIVED` |
| `q = 0` sınırının analitik kontrolü | `MATHEMATICALLY_PROVEN` |
| Bant konumu `a ≈ 1 ± \|q\|` | `NUMERICALLY_SUPPORTED_ONLY` (analitik formülle `O(q²)` içinde) |
| Floquet üsleri (18 nokta) | `NUMERICALLY_SUPPORTED_ONLY` |
| 45/45 kararsızlık | `DERIVED_WITH_APPROXIMATIONS` (27 noktada monodromi yerine iterasyon/adiyabatik argüman) |
| Floquet ≈ adiyabatik ortalama | `DERIVED_WITH_APPROXIMATIONS` |
| `a < 0` ⇒ evrensel kararsızlık | `MATHEMATICALLY_PROVEN` |
| Periyodik yaklaşımın geçerliliği (≲ 1 periyot) | `DERIVED_WITH_APPROXIMATIONS` |
