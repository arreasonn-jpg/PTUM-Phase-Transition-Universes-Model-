# §2 — Grönwall / Log-Norm: Dört Optimizasyon Kümesi

**Kaynak JSON:** `O442_GRONWALL_SETS.json` · **Modül:** `code/ptum_o442_quantitative.py::gronwall_sets`
**Etiketler:** `MATHEMATICALLY_PROVEN` (kanıt), `ANALYTICALLY_DERIVED` (türetme), `NUMERICALLY_REPRODUCED` (sayısal)

---

## 1. Kurulum

Durum vektörü ve sistem matrisi (PTUM'un ψ denklemi, `ψ'' + 3Hψ' + m_eff²ψ = 0`):

```
v = (ψ, ψ̇)ᵀ ,     A(t) = [[ 0 , 1 ],
                          [-m²(t), -3H(t)]]
```

Ağırlıklı norm: `W = DᵀD > 0` (D simetrik alınabilir) için `‖v‖_W = ‖Dv‖₂`.
Log-norm (matris ölçüsü):

```
μ_W(t) = λ_max( sym( D A(t) D⁻¹ ) ),      sym(X) = (X + Xᵀ)/2
```

Grönwall zinciri:

```
‖v(t)‖_W ≤ ‖v(0)‖_W · exp( ∫₀ᵗ μ_W(s) ds )      ⇒      G_W(T) = ∫₀ᵀ μ_W dt
```

**Kritik nokta:** "infimum" hangi kümede alınırsa alınsın, üç farklı optimizasyon problemi vardır
ve cevapları **farklıdır**. Bunlar ayrılmadan yazılan her ifade belirsizdir.

---

## 2. Dört küme — matematiksel tanımlar

| Küme | Optimizasyon kümesi | Boyut | Değer (sabit katsayı) |
|---|---|---|---|
| **A** | `K_A = { W = diag(κ₀²,1) : κ₀ > 0 }` | 1 | `m²<0`: `γ`; `m²>0`: `0` |
| **B** | `K_B = { W ∈ ℝ²ˣ² : W = Wᵀ, W > 0 }` | 3 | `α(A) = max Re λ(A)` — **tam** |
| **C** | `K_C = { W : [0,T] → PD, türevlenebilir }` | ∞ | `0` — **döngüsel** |
| **D** | `inf_{W ∈ K_B sabit} ∫₀ᵀ μ_W(A(t)) dt`, `A(t)` PTUM yörüngesi | 3 | sayısal (§5) |

Ek olarak Set C için log-norm zamanla değişen ağırlıkla:

```
μ_C(t) = λ_max( sym( D(t) A(t) D(t)⁻¹ + Ḋ(t) D(t)⁻¹ ) )
```

---

## 3. Türetim 1 — diyagonal aile (Set A), kapalı form

`D = diag(κ₀,1)` ⇒ `D A D⁻¹ = [[0, κ₀], [−m²/κ₀, −3H]]`, simetrik parçası
`[[0, (κ₀ − m²/κ₀)/2], [(κ₀ − m²/κ₀)/2, −3H]]`. 2×2 simetrik matrisin en büyük özdeğeri
`tr/2 + √(tr²−4det)/2`:

```
μ_A(H, m², κ₀) = -3H/2 + ½·√( 9H² + (κ₀ - m²/κ₀)² )
```

Sembolik doğrulama: `sp.simplify(μ_from_trace_det − μ_closed) = 0` → `true`
(`O442_GRONWALL_SETS.json::symbolic.mu_diagonal_reverified_from_trace_det`, muadil biçim
`(-3Hκ₀ + √(9H²κ₀² + (κ₀²−m²)²))/(2κ₀)`).

Durağanlık: `∂μ_A/∂κ₀ = 0 ⇒ κ₀ = √|m²|` (her iki işarette de). Yerine koyma:

```
m² < 0 :  κ₀ - m²/κ₀ = 2√|m²|   ⇒  μ_A = -3H/2 + ½√(9H² + 4|m²|) = γ
m² > 0 :  κ₀ - m²/κ₀ = 0        ⇒  μ_A = -3H/2 + (3H/2)        = 0
```

Bu iki satır **O4.4.1'in O441-6 iddiasının tamamıdır** — ve **yalnızca Set A içindir**.

---

## 4. Türetim 2 — tüm sabit ağırlıklar (Set B)

### 4.1 Alt sınır: hiçbir `W` `α`'nın altına inemez

`W > 0` sabit olsun. `‖·‖_W` bir normdur; `e^{At}`'nin spektral yarıçapı özdeğerlerle belirlenir:

```
‖e^{At}‖_W  ≥  ρ(e^{At}) = max|e^{λᵢt}| = e^{αt},      α = max Re λᵢ
```

Diğer yandan log-norm eşitsizliği her `v` için `‖e^{At}v‖_W ≤ e^{μ_W t}‖v‖_W` verir, yani
`‖e^{At}‖_W ≤ e^{μ_W t}`. İkisi birleşince

```
e^{αt} ≤ e^{μ_W t}   ∀t ≥ 0   ⇒   μ_W ≥ α(A)
```

`MATHEMATICALLY_PROVEN`. Sonuç: `inf_{W∈K_B} μ_W(A) ≥ α(A)` — noktasal.

### 4.2 Erişilebilirlik: `α` tam olarak elde edilir

Üç rejim, üç ayrı taban:

| rejim | özdeğerler | taban `T` | `T⁻¹AT` | `sym(·)` | `μ` |
|---|---|---|---|---|---|
| `m² < 0` | `−3H/2 ± iω` | `(Re v, Im v)` | `[[α, ω], [−ω, α]]` | `α·I` | `α` |
| `0<m²<9H²/4` | `−3H/2 ± iω` | `(Re v, Im v)` | `[[α, ω], [−ω, α]]` | `α·I` | `α` |
| `m² > 9H²/4` | `λ₁ > λ₂` (gerçek) | özvektörler | `diag(λ₁, λ₂)` | `diag(λ₁,λ₂)` | `λ₁ = α` |

`D = T⁻¹` seçilir. `MATHEMATICALLY_PROVEN`.

### 4.3 Sonuç

```
sabit A için:   inf_{W ∈ K_B} μ_W(A) = α(A) = -3H/2 + ½√(9H² - 4m²)     (TAM)
```

Bu, `m² ≥ 9H²/4` olduğunda **`−3H/2`**'ye eşittir. Yani O4.4'ün sayısı Set B'de osilatris
rejimde **doğrudur**; O4.4.1'in "geri çekme"si yanlış kümeye atıf yapmıştır.

---

## 5. Türetim 3 — zamanla değişen ağırlık (Set C) döngüseldir

`Φ(t)` temel matris (`Φ̇ = AΦ, Φ(0)=I`) ve `D(t) = Φ(t)⁻¹` seçilsin. Dönüşmüş değişken
`u = Dv = Φ⁻¹v` için:

```
u̇ = Ḋv + Dv̇ = (-Φ⁻¹AΦ)Φ⁻¹v + Φ⁻¹(Av) = -Φ⁻¹Av + Φ⁻¹Av = 0
```

Yani `μ_C ≡ 0` — çünkü ağırlık **çözümün kendisinden** kurulmuştur. Bu bir üst sınır değil,
totolojidir: `‖v(t)‖_{W(t)} = ‖D(t)v(t)‖₂ = ‖Φ⁻¹v‖₂ = ‖v(0)‖₂` sabittir.

Sayısal doğrulama (`set_C_numeric`): `max|μ_C| = 0.0`, `∫μ_C = 0.0` (214 nokta, `T_c` penceresi;
`T_full`'de `det Φ = e^{−3∫Hdt}` sayısal olarak tekilleştiği için kısa pencere kullanıldı).
`MATHEMATICALLY_PROVEN` (cebir) + `NUMERICALLY_REPRODUCED` (sıfır doğrulaması).

**Yorum:** "zamanla değişen ağırlıkla sıfır üst sınır elde edilir" ifadesi teknik olarak doğru,
fiziksel olarak **boştur**. Set C, Set A/B ile aynı cümlede kullanılamaz.

---

## 6. Sayısal doğrulama — sabit katsayı, üç rejim

`O442_GRONWALL_SETS.json::numeric_constant_coefficient`

| rejim | `α` | Set A en iyi | Set B (özvektör) | Set B (kör optim.) | `α` altına inen rastgele `W` |
|---|---|---|---|---|---|
| tachyonik `m²=−1.5, H=0.25` | **+0.905869** | +0.905869 | +0.905869 | +0.905869 | 0 / 300 |
| hafif kararsız `m²=0.25` | **−0.375000** | +0.000000 | −0.375000 | −0.375000 | 0 / 300 |
| osilatris `m²=2.0` | **−0.375000** | +0.000004 | −0.375000 | −0.375000 | 0 / 300 |

* Tachyonik rejimde Set A zaten optimaldir (`κ₀ = √|m²|`), üç yöntem de aynı sayıyı verir.
* `m²>0`'da Set A **kesinlikle daha kötüdür**: `0` vs `α = −0.375`. `0` bir *üst sınır* olarak
  hâlâ geçerlidir, ama **keskin değildir** ve "infimum" adını hak etmez.
* Kör optimizasyon (özvektör bilgisi kullanılmadan, `D = [[e^{p₁}, p₂],[0, e^{p₃}]]`
  parametrizasyonuyla Nelder–Mead) özvektör değerine `≤1e-11` içinde yakınsar → erişilebilirlik
  kanıtının sayısal karşılığı.

---

## 7. Set D — PTUM'un gerçek yörüngesi

Geometri: satır 0 (`V0 = 1e61`, `m_ψ = 1e11`), tohum `rest`, pencere `T_full = 1.4178e-9`, 801 örnek.

| nicelik | değer |
|---|---|
| `∫ α(A(t)) dt` — **teorik taban** | **136.782971** |
| Set A en iyi `κ₀` (= `m_ψ`) ile | 136.805658 |
| **Set B** (koni optimizasyonu) | **136.792237** |
| Set B − Set A | −0.013421 (Set B daha iyi) |
| Set B − taban | **+0.009267** (tabana inemez) |
| Temel matristen **gerçek büyüme** `ln‖Φ(T)‖` | **17.336463** |

**Okuma (dürüst kısım):** sabit bir `W` bütün `t` için noktasal optimal olamaz; bu yüzden
`∫μ` zorunlu olarak `∫α`'nın üstünde kalır. Set B, Set A'yı yalnızca **0.013** iyileştirir —
yani PTUM'un yörüngesinde diyagonal aile zaten neredeyse optimaldir. Öte yandan gerçek büyüme
`e^{17.34}` iken bütün bu sınırlar `≥ e^{136.78}`'dir: **Grönwall sınırı bu pencerede gerçek
büyümeyi 100+ e-kat mertebesinde aşar**. Sınır doğrudur ama bilgilendirici değildir; bu da
O4.4.1'in `G_upper` değerlerinin "gerçek büyüme" olarak okunamayacağını gösterir.

---

## 8. Keskinlik ve elde edilemeyen güçlendirmeler

| İfade | Keskin mi? | Neden |
|---|---|---|
| Set A, `m²<0`: `γ` | **evet** | `γ = α`, Set B'nin alt sınırına eşit |
| Set A, `m²>0`: `0` | **hayır** | `α < 0`; `κ₀=√m²` seçimi ailenin kısıtıdır |
| Set B: `α` | **evet** (sabit katsayı) | alt sınır + erişilebilirlik |
| Set C: `0` | teknik olarak evet, **anlamsız** | döngüsel |
| Set D: sayısal | kısmen | tabana `0.0093` yakın, ama gerçek büyümeye göre `e^{119}` gevşek |

**Elde edilemeyenler (açıkça):**
1. Sabit `W` ile `∫α` tabanına **tam** inmek, `A(t)` sabit değilse mümkün değildir (noktasal
   optimizasyon `t`'ye bağlıdır). Bu paket bunu sayısal olarak gösterir, kanıtlamaz.
2. Sonlu pencerede "keskin" (ulaşılabilir) bir üst sınır: Grönwall zinciri bunu vermez.
3. `m²` işaret değiştirirken (PTUM'da tam olarak bir kez) rejim geçişinin sınırı: bu paket
   geçişi sayısal olarak izler, analitik geçiş formülü vermez.
4. Doğrusal olmayan (kuvartik) rejim: bütün bu bölüm **lineerleştirilmiş** denklem içindir.

---

## 9. O4.4.1'e düzeltmeler

| O4.4.1 iddiası | Bu paketin düzeltmesi | Etki |
|---|---|---|
| **O441-6**: "noktasal infimum `γ` (`m²<0`), `0` (`m²>0`)" | Yalnızca **Set A** için doğru; Set B'de `α(A)`; Set C döngüsel | kapsam düzeltmesi |
| **O441-7**: "`−3H/2` geri çekildi" | Set A'da yanlış, **Set B'de osilatris rejimde tam doğru** | geri çekme → "yanlış atıf" |

Etiket: her ikisi de `MATHEMATICALLY_PROVEN`.
