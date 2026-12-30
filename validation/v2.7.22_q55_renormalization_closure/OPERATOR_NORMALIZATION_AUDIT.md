# Operatör Normalizasyonu Denetimi: Son İki Çarpan

> Kapsam: **koşullu benchmark**. Bu belgedeki `24`, `12`, `1104`, `552` PTUM katsayısı değildir.

## 1. Denetlenen ayrıştırma

```
24 = 2 (Dirac) × 3 (renk) × 1 (SU(2)) × 2 (h.c. çifti) × 2 (operatör normalizasyonu)
12 = 24 / 2
```

Q55'in işi **son iki** çarpanı bağımsız türetmek ve aynı Wick kontraksiyonunun, h.c.
katkısının veya simetri faktörünün **iki kez sayılmadığını** kanıtlamaktır.

## 2. h.c. çifti = 2

**Numaralandırma:** eklemenin bacağı (4 seçenek) × kalan 3 verteksin sırası (`3!`) = **24**
düzenleme. Anahtar `(bacak, sıra)` olarak tutuldu → **hepsi tek** (`all_unique = true`).

| | değer |
|---|---|
| düzenleme sayısı | 24 |
| A1 içerikli (`2D+2C`) | 8 düzenleme / **6 ayrı desen** |
| sıralı (alternating) | **2 desen** (`DCDC`, `CDCD`) / 8 düzenleme (4 `T` + 4 `T*`) |
| eşlenme sabit noktası | **yok** (sıralı desende) |

Sıralı iki desen **kompleks eşlenik çift** oluşturur: `T + T* = 2ReT`. Bu `2` bir **Wick
çokluğu değildir**; `Re`'ye geçişin sonucudur. Eşlenme düzenlemeleri **çoğaltmaz**, yalnızca
eşlenik desenleri çiftler → **çift sayım yok**.

## 3. Operatör normalizasyonu = 2

Fonksiyonel türev, 16 **ayrı** indeks atamasında:

```
∂⁴/∂H^†_{γ2} ∂H^{β1} ∂H^†_{γ4} ∂H^{β3} (H†H)² = 2 [δ_{γ2}^{β1} δ_{γ4}^{β3} + δ_{γ2}^{β3} δ_{γ4}^{β1}] = 2T
```

| kontrol | sonuç |
|---|---|
| atama sayısı | 16 (hepsi farklı) |
| `T` değerleri | `{0, 1, 2}` |
| `T ≠ 0` atama | 8 |
| katsayı | **2T** (4T değil) |

Genlik tensöre **orantılı** olduğu için Lagranjiyen katsayısı `= (tensör katsayısı)/2`. Bu `/2`
keyfî bir normalizasyon değil, **operatör tanımının** sonucudur.

## 4. Genlikten Lagranjiyen katsayısına geçiş (6 adım)

```
1. sıralı 8 düzenleme (4 T + 4 T*)                 -> 8 ReT
2. renk: diyagram başına bir kez tr_c[δ] = 3       -> ×3
3. SU(2): Σ_α ε_{αβ}ε^{αγ} = −δ, iki eksi çarpışır -> ×1
4. toplam genlik tensörde                          -> 24 ReT
5. operatör: ∂⁴O/∂H⁴ = 2T                          -> 24 ReT / 2 = 12 ReT
6. Lagranjiyen katsayısı                           -> C = 12 Re tr[C_d Y_d† Y_d Y_d†]
```

## 5. Q54 kayıtlarıyla karşılaştırma (salt okunur)

| nicelik | Q54 değeri | Q55 kontrolü |
|---|---|---|
| tensör katsayısı (örnek 0) | `1104` | `= 24 × 46` ✅ |
| operatör katsayısı | `552` | `= 1104/2 = 12 × 46` ✅ |
| `Re T` (örnek 0) | `46` | `tr[C_d Y_d† Y_d Y_d†] = 46 − 20i` → `Re = 46` ✅ |
| Dirac motoru | 3 motor, hepsi aynı | `n_engines = 3`, `all_engines_agree = true` |

## 6. Çift sayım savunması (üç ayrı risk)

| risk | neden yok |
|---|---|
| h.c. katkısı iki kez sayılır | eşlenme sıralı desenlerde **sabit noktasız**; `T` ve `T*` sınıfları **ayrık** |
| simetri faktörü çift sayılır | 4 verteks dış bacaklarıyla ayırt edilebilir → faktör **1** (Q54) |
| renk/SU(2) izi tekrarlanır | her diyagram için **bir kez** alınır; tensör oranı 16 atamada **tek** |

## 7. Kapsam notu

`12` ve `24` **koşullu benchmark** sayılarıdır; `C_d`, `Y_d` kanonik olmadığı için PTUM
katsayısı **değildir**. Kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`.
