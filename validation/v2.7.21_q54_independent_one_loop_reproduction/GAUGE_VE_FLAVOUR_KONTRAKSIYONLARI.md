# Gauge, SU(2) ve Flavour Kontraksiyonları (Açık İndis Toplamı)

> Kapsam: **koşullu benchmark** hattı; PTUM katsayısı değildir.

## 1. Renk (SU(3)) — faktör **3**

Vertex renk-singlet: `(C_d)_{ij} δ^a{}_b` (Q_L ∈ **3**, d_R ∈ **3̄**). Kapalı kuark halkası:

```
tr_c[δ] = Σ_{a=1..N_c} 1 = N_c = 3
```

Matematiksel kaynak: **gauge indisi kontraksiyonu** (Wick kontraksiyonu sayımı değil, renk izi).
Diyagram başına **bir kez** alınır; çift sayım riski yok (tensor oranının tek olması bunu doğrular).

## 2. SU(2) — faktör **1**

Dış Higgs indisi `β_v`, iç Q indisi `α_v`; Q-propagatörü `δ^{α_i α_j}` verir.

```
Σ_α ε_{αβ} ε^{αγ}   = −δ_β{}^γ      (D–C çifti; iki eksi işareti çarpışarak +1 verir)
Σ_α ε_{αβ} ε_{αγ}   = +δ_{βγ}       (D–D çifti → H–H eşleşmesi)
Σ_α ε^{αβ} ε^{αγ}   = +δ^{βγ}       (C–C çifti → H†–H† eşleşmesi)
```

16 desen için tam tablo hesaplandı (`Q54_INDEX_CONTRACTIONS.json → su2.rows`):

| Sınıf | Desenler | İndeks yapısı |
|---|---|---|
| her Q kenarı D–C | `DCDC`, `CDDC`, `DCCD`, `CDCD` | **tam olarak `(H†H)²`** (`δ` çifti, işaret +1) |
| D–D veya C–C kenarı var | diğer 12 | `H–H` / `H†–H†` — A1 yapısı **değil** |

**Önemli düzeltme (Q53'e göre atıf):** İki sıralı desende iki eksi işareti çarpışır →
**SU(2) faktörü = 1**. Q53'ün `ε_{αβ}ε^{αβ} = 2` diye etiketlediği ikinci `2`, aslında **h.c.
çiftinin** (iki sıralı desen) sayısıdır. Çarpım (12) değişmez; atıf düzelir (bulgu **D2**).

## 3. Flavour — kural `tr[M1 M4ᵀ M3 M2ᵀ]`

Döngü kenarları: Q: (1–2), (3–4); d: (2–3), (4–1). Açık indis toplamı:

```
Σ_{i,j} M1[i1,j1] M2[i2,j2] M3[i3,j3] M4[i4,j4] δ^{i1 i2} δ^{i3 i4} δ_{j2 j3} δ_{j4 j1}
= Σ_{i1,i3} (M1 M4ᵀ)[i1,i3] (M2 M3ᵀ)[i1,i3] = tr[M1 M4ᵀ M3 M2ᵀ]
```

**Doğrulama:** 3 farklı 3×3 örnek matris kümesi × 16 desen = **48** bağımsız kontrol; kural
brute-force indis toplamıyla **birebir** aynı (kontrol N17). Matrisler **komütatif varsayılmadı**;
örneklerde `[C_d, Y_d] ≠ 0`.

## 4. Hermit eşlenik ve `Re` gerekçesi

| Soru | Yanıt |
|---|---|
| Hangi vertex `Y_d`, hangisi `Y_d†`? | direct (H) → `Y_d`; h.c. (H†) → **`Y_d*`** |
| `C_d` çarpım sırası | `M1` (ekleme) en solda; sıra `M1 M4ᵀ M3 M2ᵀ` |
| h.c. vertex matrisi | `(M†)_{ji}` → `(i,j)` konvansiyonunda **eleman-eleman eşlenik** `M*` (transpoz değil) |
| H.c. diyagram katkısı | iki sıralı desen **kompleks eşlenik çift** oluşturur |
| Neden `Re`? | genlik `T + T*` toplamıdır → `2 Re T`; `Re` bir "seçim" değil, h.c. çiftin sonucudur |
| Flavour kapanışı | `tr[...]` ile tam kapanır; serbest flavour indisi yok |

Örnek (örnek 0): `T = tr[C_d Y_d† Y_d Y_d†] = 46 − 20i`, eşleniği `CDCD` deseninde `46 + 20i` ✓.

## 5. Kanonikte olmayan flavour varsayımları

`C_d`'nin boyutu, texture'ı ve değerleri **kanonik değildir** → benchmark parametreleri:
**BQ2** (3×3, en az bir giriş ≠ 0), **BQ3** (`Y_d` ≠ 0). Bu varsayımlar kanonik girdiye
dönüştürülmez.

## 6. Kapsam notu

Bu kontraksiyonlardan çıkan sayılar (3 ve 1) **koşullu benchmark** hattına aittir; bir **PTUM
katsayısı değildir**. Kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.
