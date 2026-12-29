# Bağımsız Diyagram ve Kiralite Denetimi

> Kapsam: Q53'ün kodu/JSON'ları kullanılmadı. Bu belgedeki her sonuç Q54 hattında sıfırdan
> türetildi. Tüm katsayılar **koşullu benchmark** hattına aittir; PTUM katsayısı değildir.

## 1. Vertex envanteri (kaynaktan yeniden çıkarım)

| ID | Vertex | Alanlar | Renk | SU(2) | Flavour | Dirac | i faktörü |
|---|---|---|---|---|---|---|---|
| V1 | `−(ψ/Λ)(C_d)_{ij} Q̄_L H d_R` | ψ, Q̄_L, H, d_R | `δ^a{}_b` | `ε_{αβ}` | `C_d` | **P_R** | `−i` |
| V2 | h.c.: `−(ψ/Λ)(C_d†)_{ji} d̄_R H† Q_L` | ψ, d̄_R, H†, Q_L | `δ^b{}_a` | `ε^{αβ}` | `C_d*` | **P_L** | `−i` |
| V3 | `−(Y_d)_{ij} Q̄_L H d_R` | Q̄_L, H, d_R | `δ^a{}_b` | `ε_{αβ}` | `Y_d` | **P_R** | `−i` |
| V4 | h.c.: `−(Y_d†)_{ji} d̄_R H† Q_L` | d̄_R, H†, Q_L | `δ^b{}_a` | `ε^{αβ}` | `Y_d*` | **P_L** | `−i` |

Kritik nokta: **ekleme vertexi de bir dış Higgs taşır** (V1/V2). Bu nedenle 4 vertexin her biri
tam olarak bir dış Higgs verir ve toplam dış içerik `ψ + 4H` olur. (`F_d`'nin dış Higgs'i
unutulursa topoloji yanlış sayılır; Q54 bunu açıkça kaydeder.)

## 2. Fermiyon hattının kapatılması — tam numaralandırma

Her vertexte **1 Q** ve **1 d** fermiyon bacağı vardır → 8 bacak. Propagatorler yalnızca aynı tip
bacakları bağlar:

* 4 Q bacağının eşleşmeleri: **3** (`(12)(34)`, `(13)(24)`, `(14)(23)`);
* 4 d bacağının eşleşmeleri: **3**;
* toplam aday: **9**.

Bir adayın tek 4-döngü vermesi için iki eşleşmenin **farklı** olması gerekir (aynıysa çift kenar
= 2-döngü/tadpole). Dolayısıyla geçerli kapanış sayısı `3 × 2 = 6` ✓ kodla doğrulandı
(6 tek döngü, 3 ret).

| Ret nedeni | Sayı |
|---|---|
| aynı iki vertex iki kez bağlı (2-döngü) | 3 |
| kopuk graf | 0 |

Her geçerli kapanış için `I = 4`, `V = 4`, `L = I − V + 1 = 1` ✓; simetri faktörü **1**
(4 vertex dış bacaklarıyla ayırt edilebilir), kapalı fermiyon halkası işareti **−1**.

**İki yön:** O⁺ (saat yönü) ve O⁻ (ters) — O⁻ aynı genliğin kompleks eşleniğidir, ayrı katkı
olarak sayılmaz.

## 3. 16 kiralite deseni ve eksiksizlik

Her vertex bağımsız olarak *direct* (H, `P_R`) veya *h.c.* (H†, `P_L`) olabilir → **2⁴ = 16**.
Bu sayım **tamdır** (dört bağımsız ikili seçim; başka seçenek yok).

A1'in dış içeriği `2H + 2H†` olduğundan desen **2 direct + 2 h.c.** içermelidir → **C(4,2) = 6**:
`DDCC`, `DCDC`, `CDDC`, `DCCD`, `CDCD`, `CCDD`.

**İkinci bağımsız yol:** 4 bacak × (kalan 3 konumdan biri) = **12 etiketli** seçim; iki direct
bacak birbirinden ayırt edilemediği için `12/2 = 6 = C(4,2)`. İki yol aynı 6 deseni verir ✓
(not: "3! = 6" ifadesi YANLIŞ olurdu, çünkü 4 bacak ve iki özdeş D vardır).

## 4. İki ayrı sınıflandırma — karıştırılmamalı

| Sınıf | Koşul | Desenler | Sayı |
|---|---|---|---|
| **A1 indeks yapısı** | her Q kenarı D–C çifti | `DCDC`, `CDDC`, `DCCD`, `CDCD` | **4** |
| **Kiralite sıralı** | her komşu çift farklı projektör | `DCDC`, `CDCD` | **2** |
| **Kutbe katkı** | ikisinin kesişimi (`a ≠ 0`) | `DCDC`, `CDCD` | **2** |

`CDDC` ve `DCCD` doğru **indeks** yapısını verir ama Dirac izleri UV-sonludur (`a = 0`) →
kutbe katkıda bulunmazlar. Bu ayrım Q53'te açıkça yazılmamıştı; Q54 kaydeder.

## 5. Desen tablosu (özet)

| Desen | Projektörler | A1 uyumlu | `a` | Log-diverjan |
|---|---|---|---|---|
| DCDC | R L R L | ✓ | **2** | **evet** |
| CDCD | L R L R | ✓ | **2** | **evet** |
| DDCC | R R L L | ✓ | 0 | hayır |
| DCCD | R L L R | ✓ | 0 | hayır |
| CDDC | L R R L | ✓ | 0 | hayır |
| CCDD | L L R R | ✓ | 0 | hayır |
| diğer 10 | — | ✗ | 0 | hayır |

## 6. Kapsam notu

Bu belgede hesaplanan katsayı **koşullu benchmark** hattına aittir ve bir **PTUM katsayısı
değildir**; kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.
