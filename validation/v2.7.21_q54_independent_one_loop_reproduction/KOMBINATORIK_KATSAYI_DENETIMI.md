# Kombinatorik Katsayı Denetimi: `12` Ayrıştırması

> Kapsam: **koşullu benchmark** hattı; PTUM katsayısı değildir.

## 1. Hedef

Q53'ün `12 = 2 × 3 × 2` ayrıştırmasını her çarpan için kaynağı, çift sayım riski ve h.c. ilişkisi
ile yeniden türetmek.

## 2. Her çarpanın kaynağı

| Çarpan | Değer | Matematiksel kaynak | Nereden geliyor? | Çift sayım riski |
|---|---|---|---|---|
| Dirac izi | **2** | `Tr[k̸k̸k̸k̸ P] = 2k⁴` (sıralı desen) | Dirac cebiri | yok: desen başına bir kez |
| Renk | **3** | `tr_c[δ] = N_c`, `N_c = 3` | gauge (SU(3)) indisi | yok: diyagram başına bir iz |
| SU(2) | **1** | `Σ ε_{αβ}ε^{αγ} = −δ_β{}^γ`, iki eksi → `+1` | indis kontraksiyonu | yok |
| h.c. çifti | **2** | iki sıralı desen (`DCDC`, `CDCD`) | diyagram sayımı (Wick) | yok: desenler ayrık |
| Operatör norm. | **2** | `∂⁴(H†H)² = 2T` | fonksiyonel türev | **evet — bölünür** |

## 3. Fonksiyonel türevle operatör normalizasyonu

`(H†H)² = (c₁h₁ + c₂h₂)²` açılımında karışık 4. türev, 16 indeks atamasının **hepsinde**
`2[δ_{γ2}^{β1}δ_{γ4}^{β3} + δ_{γ2}^{β3}δ_{γ4}^{β1}] = 2T` verir (kontrol N19).

Genlik tensörü `T` ile orantılı olduğundan:

```
Lagranjiyen katsayısı  c  =  (tensör katsayısı) / 2
```

Bu, **8 sıralı düzenlemenin** (aşağıda) neden `12`ye indiğini açıklar.

## 4. Diyagram sayımı

`(bacak, sıra)` çiftleri: hangi Higgs bacağı eklemede (4 seçenek) × kalan 3 bacağın sırası (3!) =
**24 terim**. Sıralı olanlar **8** tanedir (4'ü `T`, 4'ü `T*`). Kod her terimi tek tek toplar;
indeks atamalarının **16'sında da tek oran** çıkar (kontrol N20):

```
Σ terimler = 1104 · T          (örnek 0 için)
→ tensör katsayısı 1104 = 24 · Re T = 24 × 46
→ Lagranjiyen katsayısı = 1104 / 2 = 552 = 12 × 46      ✓
```

## 5. Ayrıştırma (tam)

```
24 = 2 (Dirac a) × 3 (renk) × 1 (SU(2)) × 2 (h.c. çifti) × 2 (operatör normalizasyonu)
12 = 24 / 2 = 2 (Dirac) × 3 (renk) × 2 (h.c. çifti)
```

**Q53'ün `2 × 3 × 2` çarpımı doğrudur.** Ancak Q54, ikinci `2`nin `ε_{αβ}ε^{αβ}` değil
**h.c. çifti** olduğunu açık indis toplamıyla gösterir (bulgu **D2**); SU(2) kontraksiyonu `1`'dir.

## 6. Sembolik ve sayısal çift kontrol

| Kontrol | Yöntem | Sonuç |
|---|---|---|
| Sembolik indis | açık `Σ_{i,j}`, `δ`'lar | `tr[M1 M4ᵀ M3 M2ᵀ]` ✓ (48 kontrol) |
| Sayısal örnek | 3 farklı 3×3 tam sayı matris | kural birebir ✓ |
| SU(2) | 16 atama × 16 desen | yalnızca 4 desen `(H†H)²` ✓ |
| Tensör oranı | 16 indeks ataması | **tek** oran ✓ |
| Normalizasyon | 16 atama | `2T` ✓ |

## 7. Kapsam notu

`12` bir **koşullu benchmark** katsayısıdır, **PTUM katsayısı değildir**; `C_d` ve `Y_d` değerleri
kanonik olmadığı için sayısal bir PTUM sonucu üretmez. Kanonik karar
`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.
