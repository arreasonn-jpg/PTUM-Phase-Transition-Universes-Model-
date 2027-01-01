# Dimensional Regularization, Kutup Yapısı ve Ölçeksizlik

## 1. Reçete

| Öğe | Q53'te kullanılan | Kanonik metinde var mı? |
|---|---|---|
| Boyut | `d = 4 − 2ε` | **Yalnızca skaler ısı çekirdeği için** `d = 4 − ε` (main.tex:5532) |
| Ölçü | `∫ d^d k/(2π)^d` | — |
| Kutup çıkarımı | `1/ε` katsayısı (MS̄ benzeri) | **YOK** — MS̄ yalnızca CW/oracle bağlamında (5543, 5853) |
| `γ₅` şeması | **gerekmiyor** (bu genlikte `γ₅` yok) | NDR/HV metinde **hiç geçmiyor** |
| Evanescent operatörler | **gerekmiyor** (dörtlü iz, `ε^{μνρσ}` yok) | tanım yok |
| Ölçek `μ` | kutup çıkarımında **gerekmiyor** | `μ` değeri yok |

Bu fark `Q53_BENCHMARK_DECISION.json → AS1` altında **varsayım** olarak kayıtlıdır.

## 2. Kullanılan integral özdeşlikleri

`d/2 = 2 − ε` ile

```
∫ d^d k/(2π)^d 1/(k²+m²)^a = (16π²)^{-1} Γ(a−2+ε)/Γ(a) (m²)^{2−a−ε} [1 + O(ε)]
```

| İntegral | Derece | `1/ε` katsayısı | Kütle bağımlılığı |
|---|---|---|---|
| `I₄ = (k²)²/(k²+m²)⁴` | 0 | **1** | **yok** |
| `I₂ = 1/(k²+m²)²` | 0 | **1** | yok |
| `I₂ₖ = k²/(k²+m²)²` | 2 | **−2** (× `m²`) | var (`m²/ε`) |

`I₄`'ün ayrışımı:

```
(k²)² = (k²+m²)² − 2m²(k²+m²) + m⁴
Γ(ε)=1/ε, Γ(1+ε)=1, Γ(2+ε)=1, Γ(2)=1, Γ(3)=2, Γ(4)=6
→ kutup = 1/ε · [1/1] − 2m²·[0] + m⁴·[0] = 1/ε
→ 1/ε² terimi YOK, m² veya m⁴ kutbu YOK
```

## 3. Ölçeksizlik (scaleless) — kritik uyarı

```
∫ d^d k (k²)^r/(k²)^a = 0     (dimensional regularization)
```

Bu **tanım gereği** sıfırdır, çünkü integral aynı anda hem UV hem IR kutup taşır ve dim-reg
ikisini **tam olarak** götürür. Bu nedenle:

> **Ölçeksiz integralin sıfır olması, UV diverjansının yokluğu anlamına GELMEZ.**

Q53'te bu hata **yapılmadı**: kutup, `m ≠ 0` (IR regülatör) ile ve/veya off-shell dış momentumla
çıkarıldı; geriye yalnızca UV kutbu kaldı.

## 4. UV ile IR kutbunun ayrılması — somut

| Rejim | `I₄` değeri | Yorum |
|---|---|---|
| `m = 0`, dış momentum 0 | `0` | ölçeksiz: UV ve IR kutupları birlikte |
| `m > 0` | `(16π²)^{-1}[1/ε − γ_E − ln m² − 5/6]` | `1/ε` **UV**, `ln m²` **IR** |
| `m > 0`, off-shell | aynı `1/ε`, farklı sonlu kısım | UV kutbu momentumdan bağımsız |

## 5. `γ₅` ve evanescent yapılar — bu genlik için durum

A1 ile uyumlu genlikte Dirac izi `Tr[P_{s0}k̸P_{s1}k̸P_{s2}k̸P_{s3}k̸]` biçimindedir ve
**`γ₅` içermez**: `F_d`'nin dim-5 yapısında pseudoskalar bileşen yoktur (`Q̄_Lγ₅d_R = 0`) ve A1
zaten fermiyon içermez. Dolayısıyla

* **NDR/HV seçimi sonucu değiştirmez**,
* evanescent operatör katkısı **yoktur**,
* `γ₅` şeması yalnızca **diğer** operatörler (dual/CP-tek) için gerekir ve o hesap yapılmamıştır.

## 6. Konvansiyona bağlı olan ve olmayan

| Nicelik | Konvansiyona bağlı mı? |
|---|---|
| Kutbun **varlığı** | **hayır** |
| `1/ε` katsayısının **büyüklüğü** (12) | **hayır** |
| Genel **işaret** ve `i` faktörleri | **evet** |
| Sonlu kısım (γ_E, ln m², sabitler) | evet (şema) |
| Ölçek `μ`'nün görünmesi | evet (MS̄'de `μ^{2ε}`) |

## 7. Sınır

Bu reçete **koşullu benchmark** hattına aittir. Kanonik PTUM'da operator renormalizasyonu için
boyut konvansiyonu, MS̄ benzeri kutup çıkarımı ve ölçek seçimi **tanımlı değildir**; bu nedenle
kanonik hat `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.

## 8. Kapsam notu

Bu reçete **koşullu benchmark** hattına aittir. Kanonik PTUM'da operator renormalizasyonu için
boyut konvansiyonu, MS̄ benzeri kutup çıkarımı ve ölçek seçimi **tanımlı değildir**; burada
kullanılan reçeteyle elde edilen kutup katsayısı bir **PTUM katsayısı değildir** ve kanonik karar
`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.
