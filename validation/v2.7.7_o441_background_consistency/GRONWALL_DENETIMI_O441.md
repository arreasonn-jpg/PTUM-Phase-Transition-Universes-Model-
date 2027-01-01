# Grönwall / Log-Norm Denetimi — O4.4.1 §4

Makine-okunur: `O441_GRONWALL.json` (`symbolic` + `numeric`). Amaç, O4.4'ün büyüme üst sınırı makinesini
**bağımsız olarak** yeniden kurmak ve **kapsamını** yazıya dökmek.

---

## 1. Makine, açık olarak

Skaler denklem (`ψ`'nin fiziksel hareket denklemi, `m² ≡ m_eff²`):

```
ψ̈ + 3H(t)ψ̇ + m²(t)ψ = 0
```

| Öğe | Tanım |
|---|---|
| Durum vektörü | `v = (κ₀ψ, ψ̇)ᵀ` |
| Ağırlık | `D = diag(κ₀, 1)` ⇒ `v = D x` |
| Norm | `‖v‖_W = √(κ₀²ψ² + ψ̇²)` — ağırlıklı, **pozitif tanımlı** |
| Sistem matrisi | `A_w = D A D⁻¹ = [[0, κ₀], [−m²/κ₀, −3H]]` |
| Simetrik parça | `S = (A_w + A_wᵀ)/2 = [[0, (κ₀²−m²)/(2κ₀)], [(κ₀²−m²)/(2κ₀), −3H]]` |
| Log-norm | `μ(κ₀,t) = λ_max(S)` |
| Kapalı form | `μ = −3H/2 + ½√(9H² + (κ₀ − m²/κ₀)²)` ← **sembolik doğrulandı** |
| Sınır | `‖v(t)‖_W ≤ ‖v(0)‖_W · exp(∫₀ᵗ μ(κ₀,s) ds)`, her **sabit** `κ₀ > 0` için |
| γ | `γ(H,\|m²\|) = ½√(9H²+4\|m²\|) − 3H/2` |

`λ_max(S)` ile kapalı formun eşitliği `(tr, det)` üzerinden sembolik olarak kanıtlandı
(`mu_closed_form_verified: true`); `S`'nin simetrik olduğu da ayrıca doğrulandı.

## 2. Noktasal infimum gerçekten γ mı? — bağımsız doğrulama

`μ(κ₀)`'nün `κ₀ > 0` üzerinde noktasal minimizasyonu:

| Durum | Optimal `κ₀` | `inf μ` |
|---|---|---|
| `m² < 0` | `√(−m²) = √\|m²\|` | `−3H/2 + ½√(9H²+4\|m²\|)` = **γ** ✔ sembolik |
| `m² > 0` | `√(m²)` | `−3H/2 + 3H/2` = **0** ✔ sembolik + sayısal |

Sayısal doğrulama (`H = 0.25`, `m² = +0.7`, `κ₀ = √0.7 = 0.83666`): `μ = 0.000e+00`, oysa `−3H/2 = −0.375`.
⇒ **O44-6'nın ikinci yarısı yanlıştır ve geri çekilmiştir.**

## 3. Keskinlik ve kapsam

**Sabit katsayıda keskinlik.** `H = 0.25`, `m² = −1.5`, `T = 3`: `κ₀` ızgarası üzerinde ölçülen en iyi üs
`0.9058688458`, analitik `γ = 0.9058688457` → göreli fark **3.2e-11**. Yani noktasal infimum boş bir sınır
değildir.

**Rastgele katsayılarda geçerlilik.** 40 adet rastgele `(H(t) ↓, m²(t) = a + b sin(...))` çifti,
`κ₀ = 1`, W-normu: sınır **hiç ihlal edilmedi**; en kötü marj `bound/exact = 1.000014`
(`violations: 0`). Bu, Grönwall eşitsizliğinin beklenen davranışıdır.

**Kapsam — iddia edilmeyenler:**

1. **Norm bağımlılığı:** `μ`, seçilen `W`-normuna aittir. Başka bir norm başka bir `μ` verir; "gerçek
   büyüme oranı" değildir, *bu normda* geçerli bir üst sınırdır.
2. **Sabit `κ₀`:** Sınır sabit `κ₀` için kurulur. Zamana bağlı `κ₀(t)` normu kendisi değiştirir ve
   `dW/dt`'ye ek terim getirir. Doğru ifade: `inf_{κ₀ sabit} ∫μ dt`.
3. **Noktasal vs integral:** "infimum tam olarak γ'dır" ifadesi **noktasal** olarak kanıtlıdır. İntegral
   biçimde `inf_{κ₀ sabit} ∫μ dt ≥ ∫γ dt` ve eşitlik **yalnızca sabit katsayılarda** sağlanır; zamana
   bağlı katsayılarda katı eşitsizlik olabilir. Bu yüzden burada **"nihai optimal" bir iddia kurulmaz**
   (O4.4'ün kendi notu da bunu söyler).
4. **Katsayı sınıfı:** `H(t) > 0` ve `m²(t)` keyfi sürekli; PTUM'a özgü değil.
5. **Üst sınır ≠ gerçekleşen oran:** `G_upper` bir *olabilirlik* sınırıdır; `G_amp` gerçekleşen üstür.
   İkisi `G_upper ≥ G_amp` ilişkisiyle bağlıdır, eşit değildir.

## 4. O4.4'ün sayısal uygulamasıyla uyum

| Nicelik | O4.4 | O4.4.1 | Not |
|---|---|---|---|
| `G_upper` (satır 0) | 136.99 | **136.95** | %0.03; iki rota (`DOP853` / `expm`) uyumlu |
| `G_amp` (satır 0) | 136.33 | **136.54** | %0.16; farklı arka plan başlangıç konvansiyonu |
| `G_lower` (satır 0) | 86.00 | **58.00** | **farklı Sturm aralığı seçimi** — ikisi de geçerli alt sınır |
| `bound_holds` | 21/21 | **21/21** | `G_state_norm_W ≤ G_upper` her satırda |

`G_lower` farkı bir hata değildir: alt sınır, `Ω² ≤ −κ²` olan **seçilen** bitişik aralığa bağlıdır. Bu paket
en uzun aralığı seçer; her iki sınır da gereksinimin (0.991–4.445) çok üstündedir, dolayısıyla hüküm
değişmez.

## 5. Hüküm

| İddia | Etiket |
|---|---|
| `μ` kapalı formu, `S` simetrikliği | `MATHEMATICALLY_PROVEN` |
| Noktasal infimum `= γ` (`m²<0`), `= 0` (`m²>0`) | `MATHEMATICALLY_PROVEN` |
| Sınırın hiç ihlal edilmediği (40 rastgele katsayı) | `NUMERICALLY_REPRODUCED` |
| Sabit katsayıda keskinlik (3.2e-11) | `NUMERICALLY_REPRODUCED` |
| O44-6 metninin yanlışlığı | `RETRACTED` (metin) |
| İntegral biçimde "eşitlik" | **iddia edilmez** |
