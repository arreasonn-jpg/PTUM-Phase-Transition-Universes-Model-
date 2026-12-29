# Vev Indirgemesi, Dim-4 Eslestirmesi ve Esik Duzeltmesi

**Ana kural:** Vev indirgemesi **UV operator karisimi kaniti olarak KULLANILMAZ**
(`vev_used_as_uv_mixing_proof = false`). Bu belge dort nesneyi birbirinden ayirir ve yalnizca
dusuk enerjili etkileri **ayri** raporlar.

## 1. Dort nesne

| Id | Nesne | Boyut | Ifade | Durum | Kaynak | UV karisim mi? |
|---|---|---|---|---|---|---|
| `V1` | simetri kirilmasi oncesi dim-5 tanim | 5 | `(psi/Lambda) Qbar_L C_d H d_R` | `CANONICAL` | `main.tex:2149-2155` | hayir |
| `V2` | Higgs vev'i sonrasi etkin dim-4 etkilesim | 4 | `psi fbar (y^S + i y^P gamma_5) f` | `CANONICAL` | `main.tex:2160-2173` | hayir |
| `V3` | EFT bazinda gercek UV karisim | 5 | `O_i^bare = Z_ij O_j^ren`, `gamma = Z^-1 mu dZ/dmu` | `NOT_COMPUTED` | Q49/Q51 konvansiyonlari | **evet** |
| `V4` | dusuk enerjili etkin etkilesim ve esik duzeltmesi | 4 | `L_eff(mu ~ v)` ile eslesme | `NOT_COMPUTED` | `main.tex:5853-5857` | hayir |

### V1 -> V2: vev indirgemesi nedir, ne degildir
`H` yerine `(0, v/sqrt2)^T` konur. Sonuc `y^S = c^S v / (sqrt2 Lambda)`,
`y^P = c^P v / (sqrt2 Lambda)` olan **dim-4** `psi fbar f` etkilesimidir. Kanonik ifade
`main.tex:2160-2173` icinde yazilidir. Bu bir **agac duzeyi indirgemedir**; dongu yoktur; **hicbir
Z, gamma veya beta** uretmez.

### V2 -> V3: gercek UV karisim ayri bir nesnedir
UV karisim yalnizca `Z` matrisi ve `gamma = Z^-1 mu dZ/dmu` uzerinden **tanimlanir**
(`Q49`/`Q51` konvansiyonlari). **Hicbir eleman hesaplanmadi.** `V2`'nin varligi `V3` hakkinda
**hicbir sey soylemez**: dim-4 `psi fbar f` sektorunun dim-5 operatorlerle karismasi **ayri bir
bir-ilmek hesabi** gerektirir.

### V3 -> V4: esik eslestirmesi
`mu ~ v` civarinda yapilan finite matching kosullari metinde **secildigi belirtilmemistir**
(`main.tex:5857`); `NOT_COMPUTED`. Bu bir `NOT_SPECIFIED` on kosuldur (`R13`).

## 2. Dim-4 yapi sayisi

Uc tur (d, u, e) x iki bilesen (`c^S` skaler / CP-cift, `c^P` pseudoskalar / CP-tek) = **6 dim-4
yapi**. Sayi yalnizca **yapiyi** sayar; hicbir katsayi degeri atanmaz.

| Tur | Cift bilesen | Tek bilesen |
|---|---|---|
| d | `psi dbar d` (c^S) | `psi dbar i gamma_5 d` (c^P) |
| u | `psi ubar u` (c^S) | `psi ubar i gamma_5 u` (c^P) |
| e | `psi ebar e` (c^S) | `psi ebar i gamma_5 e` (c^P) |

## 3. Neden vev indirgemesi UV karisim kaniti degildir

1. **Farkli nesneler:** `V2` bir **beklenti degeri** islemidir; `V3` bir **renormalizasyon**
   islemidir. Birincisi ikincisinin alt kumesi degildir.
2. **Boyut farki:** `V1 -> V2` boyutu 5'ten 4'e **dusurur**; UV karisim matrisi **ayni boyutlu**
   operatorler arasinda tanimlanir.
3. **Dongu yok:** agac duzeyinde diverjans yoktur; `1/epsilon` kutbu uretmez.
4. **Ters yon:** UV karisim bilgisi vev indirgemesine **girdi** olabilir (esik eslestirmesi yoluyla),
   ama tersi gecerli degildir.
5. **Sema bagimliligi:** `V4` sema secimine bagimlidir (`R08`, `R09`, `R13`); bu secimler yoktur.

## 4. Fiziksel sonuc (ayri raporlanir)

Dusuk enerjide `psi fbar f` etkilesimi **gozlenebilir** ve model icin fiziksel olarak onemlidir
(reheating / esik dinamiği baglaminda). **Ancak** bu, UV'de `Z` matrisinin capraz girisi oldugu
anlamina **GELMEZ**.

Ayrica psi denklemi (`main.tex:2096`) `- O_SM/Lambda` terimini icerdigi icin iki sektor **EOM
duzeyinde baglidir**; bu, esik eslestirmesinde **mutlaka** dikkate alinmalidir. Q51 bunu
tartismamistir (`Q52-L01`, `Q52-L23`).

## 5. Esik eslestirmesinin on kosullari (hepsi eksik)

| On kosul | Durum |
|---|---|
| `C_f` tanimi ve flavour yapisi | `NOT_SPECIFIED` |
| `Y_f` degerleri | `PARTIALLY_SPECIFIED` |
| `Lambda` ve Wilson normalizasyonu | `PARTIALLY_SPECIFIED` |
| esik olcegi `mu ~ v` | `NOT_SPECIFIED` |
| finite matching kosullari | `NOT_SPECIFIED` |
| alan renormalizasyonlari | `NOT_SPECIFIED` |

## 6. Ozet karar

`vev_reduction.decision = SEPARATED_NOT_USED_AS_UV_PROOF`, `dim4_structures = 6`,
`uv_mixing_entries_computed = 0`.
