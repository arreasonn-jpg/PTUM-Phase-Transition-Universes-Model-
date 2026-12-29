# Dirac İzleri: Üç Bağımsız Temsil, 16 Zincir

> Kapsam: katsayı **koşullu benchmark** hattına aittir; PTUM katsayısı değildir.

## 1. Üç motor

| Motor | Temsil | Yöntem |
|---|---|---|
| **A** | kiral (Weyl) | `2×2` **blok** çarpımı: `γ^μ = [[0, σ^μ],[σ̄^μ, 0]]`, iz `tr(A)+tr(D)` |
| **B** | kiral, yoğun | `4×4` açık matris çarpımı (aynı taban) |
| **C** | Dirac–Pauli | `γ⁰ = diag(I,−I)`, `γ^i = [[0,σ^i],[−σ^i,0]]`, `γ₅ = [[0,I],[I,0]]` |

Aritmetik: **Gaussian rasyonel** `(a+bi)` çiftleri, `a,b ∈ ℚ` → sonuçlar **tam**, yuvarlama yok.
Üç motor 16 desende **birebir aynı** sonucu verir (kontrol N6).

## 2. Doğrulanan özdeşlikler (üç motorda)

| Özdeşlik | Sonuç |
|---|---|
| `P_R k̸ P_R = 0` | ✓ |
| `P_L k̸ P_L = 0` | ✓ |
| `P_R k̸ P_L = k̸ P_L` | ✓ |
| `P_R P_L = 0` | ✓ |
| `Tr[P_R] = Tr[P_L] = 2` | ✓ |
| `Tr[k̸ k̸] = 4k²` | ✓ (`k² = −28` → `−112`) |

**Uyarı:** `P_R k̸ P_R = 0` yalnızca **komşu aynı projektörlü çift** için kullanıldı; 16 zincirin
tamamı **açıkça** çarpıldı, hiçbir zincir "varsayımla sıfır" sayılmadı.

## 3. Zincir yapısı

Halka **Q ve d propagatörlerini sırayla** kullanır (Yukawa vertexi Q↔d bağlar):

```
Tr[ (k̸+m₁) P₁ (k̸+m₂) P₂ (k̸+m₃) P₃ (k̸+m₄) P₄ ]
payda: (k²−m_Q²)² (k²−m_d²)²
```

Kütle dizisi **konum tabanlıdır**, kiraliteye göre değil: kapanış Q kenarlarını `(1,2)` ve `(3,4)`,
d kenarlarını `(2,3)` ve `(4,1)` olarak seçer; `m₁ = m₃ = m_Q`, `m₂ = m₄ = m_d` ve **her kütle
kendi projektörünün SOLUNDA** durur (`(k̸+m_i) P_i`). Bu sıralama önemlidir: kütle dizisi bir
konum kaydırılırsa `b` katsayıları (ör. `DDCC` için `25/8` ↔ `9/2`) yer değiştirir — kutup
katsayısı `a` **değişmez**. Q53 tek kütle (`m`) kullanmıştı; Q54 **m_Q = 3/2, m_d = 5/4** ile
ayırır (kontrol N33).
Sonuç **değişmez**: `a` ve kutup kütleden bağımsızdır (N11).

## 4. İz sonuçları

Her desen için `T = A (k²)² + B k² + C` (polinom formu 16 desende doğrulandı, N9):

| Desen | `A` (k⁴) | `B` | `C` | UV derecesi | Kutup |
|---|---|---|---|---|---|
| **DCDC / CDCD** | **2** | 0 | 0 | **0** | **`2/(16π²ε)`** |
| DDCC / CCDD | 0 | 25/8 | 0 | −2 | yok (sonlu) |
| CDDC / DCCD | 0 | 9/2 | 0 | −2 | yok (sonlu) |
| diğer 10 | 0 | değişir | 0 | ≤ −2 | yok (sonlu) |

Sıralı desenlerde iz (kütlesiz sınırda) tam olarak `2k⁴`'tür: `2 × (−28)² = 1568`.

**Neden:** `P_R k̸ P_L = k̸ P_L` olduğu için sıralı düzenlerde `k̸`'ler hayatta kalır ve
`Tr[k̸k̸k̸k̸P] = 2k⁴` verir. Komşu aynı projektörler `P_R k̸ P_R = 0` ile `k̸`'i öldürür, geriye
`∝ m²k²` kalır → derece −2 → UV sonlu.

## 5. Kütle bağımsızlığı taraması

| `m_Q` | `m_d` | `T` (sıralı desen, `k² = −28`) | `= 2k⁴`? |
|---|---|---|---|
| 0 | 0 | 1568 | ✓ |
| 1 | 2 | 1568 | ✓ |
| 3/2 | 5/4 | 1568 | ✓ |
| 7/3 | 1/5 | 1568 | ✓ |
| 0 | 3 | 1568 | ✓ |

Sıralı desende kütle terimleri tam olarak iptal olur; kutup **kütleden bağımsızdır**.

## 6. UV derecesi kuralı

`ω = 4 (ölçü) + pay derecesi − 2 I`, `I = 4`:
`A ≠ 0` → pay derecesi 4 → `ω = 0` (log); `A = 0` → pay derecesi ≤ 2 → `ω ≤ −2` (sonlu).

## 7. Kapsam notu

Tüm bu izler ve katsayılar **koşullu benchmark** hattına aittir; bir **PTUM katsayısı değildir**.
Kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır (kanonik `C_d`, `Y_d` değerleri
yoktur, bu yüzden iz sayıya çevrilemez).
