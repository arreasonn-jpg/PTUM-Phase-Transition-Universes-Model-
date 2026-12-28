# İki Model Dalı ve Tachyon Eşiği — O4.4.1 §3

Makine-okunur: `O441_BRANCHES.json`. Sembolik çıktılar `sympy` ile **yeniden** üretilmiştir (O4.4
semboliği kopyalanmamıştır).

---

## 1. Sönüm kaldırma dönüşümü — yeniden türetim

`ψ = a(t)^{−3/2} χ(t)`, `H = ȧ/a`, `Ḣ = ä/a − H²` alınır. Doğrudan hesap:

```
ψ̇  = a^{−3/2}(χ̇ − (3/2)Hχ)
ψ̈  = a^{−3/2}(χ̈ − 3Hχ̇ + ((9/4)H² − (3/2)Ḣ)χ)
```

ve dolayısıyla

```
ψ̈ + 3Hψ̇ + m_eff²ψ = a^{−3/2}[ χ̈ + Ω²χ ]
Ω² ≡ m_eff² − (9/4)H² − (3/2)Ḣ
```

Sembolik artık (`forward_residual_zero`) **sıfır**, ters yön (`reverse_identity_zero`) de **sıfır**.
Etiket: `MATHEMATICALLY_PROVEN`. Bu adım **hiçbir dal seçimi içermez** — `Ḣ` sembolik bırakılmıştır.

## 2. `Ḣ` yerine koyma — dal başına

`ρ + p = Φ̇² + ψ̇²` (kanonik iki alan; potansiyeller iptal) ve `Ḣ = −(ρ+p)/(2M_Pl²)`:

| | A dalı (tam iki alan) | B dalı (`ψ = 0` dilimi) |
|---|---|---|
| `Ḣ` | `−(Φ̇² + ψ̇²)/(2M_Pl²)` | `−Φ̇²/(2M_Pl²)` |
| `−(3/2)Ḣ` | `+(3/4)(Φ̇² + ψ̇²)/M_Pl²` | `+(3/4)Φ̇²/M_Pl²` |
| `Ω²` | `m_eff² − (9/4)H² + (3/4)(Φ̇²+ψ̇²)/M_Pl²` | `m_eff² − (9/4)H² + (3/4)Φ̇²/M_Pl²` |

`Ω²_A − Ω²_B = (3/4)ψ̇²/M_Pl²` **tam olarak** doğrulandı (`omega2_A_minus_B_matches_three_quarters_psi_dot_sq: true`).

### İşaretler

* `−(9/4)H² ≤ 0` — **her zaman**, hiçbir istisna yok (saf bastırma).
* `−(3/2)Ḣ ≥ 0` — **her iki dalda** (NEC: `ρ+p = Φ̇²+ψ̇² ≥ 0`). Dolayısıyla O44-2'nin özü
  ("sönüm tek işaretli bir düzeltme gibi davranmaz") her iki dalda da korunur; **yalnızca ifade
  dal etiketlenmelidir.**
* Ortak kısım `+(3/4)Φ̇²/M²` her iki dalda aynıdır; fark yalnızca `ψ̇²` terimidir.

## 3. `m_eff²` ile toplam `Ω²` arasındaki fark

`Ω² − m_eff² = −(9/4)H² − (3/2)Ḣ = −(9/4)H²(1 − (2/3)ε_H)`, `ε_H ≡ −Ḣ/H² ≥ 0`.

Bu ifade **işaret değiştirebilir**: `ε_H > 3/2` olduğunda pozitif olur. Fiziği: genişleme hızındaki
azalma (`−Ḣ > 0`) frekansa pozitif katkı yapar; yeterince büyükse tachyonik `m_eff²` bile toplamda
kararlı hâle gelir.

## 4. Tachyon nötrleşme koşulu — hangi ek varsayımlara dayanıyor?

Tam koşul (`Ω² ≤ 0`):

```
m² ≤ (9/4)H² (1 − (2/3)ε_H)            [TAM]
```

* `ε_H = 0` (de Sitter) ⇒ `|m| ≤ 1.5H`. **O4.4'ün "m_ψ ≲ 1.5H" ifadesi budur ve evrensel DEĞİLDİR.**
* PTUM'da `ε_H = (3/2)Φ̇²/ρ` (B dalı) ve `ε_H ∈ [0,3]` — **sayısal olarak doğrulandı**
  (`eps_H_le_3_invariant: true`, maksimum tam 3 = kinetik egemenlik sınırı).
* `ε_H > 3/2` ⇒ `−(9/4)H² − (3/2)Ḣ > 0` ⇒ **hiçbir** `m²` için tachyonik `Ω²` yoktur:
  kinetik egemenlik büyümeyi tamamen bastırır.
* `1.5H` yalnızca **yeterli** koşuldur (muhafazakâr yönde): gerçek eşik daha **küçüktür**.

### Geometri başına ölçüm

B dalı arka planı üzerinde (`O441_BRANCHES.json → per_geometry`):

| V0 | m_ψ | H_medyan | ε_H medyan | ε_H max | pencere içinde `ε_H<1.5` | `m_req` = 1.5·H_med | `m_req` (tam, medyan) | r_Ω | duyarlılık |
|---|---|---|---|---|---|---|---|---|---|
| 1e55 | 1e15 | 1.354e+08 | 1.191 | 1.191 | 1.00 | 2.03e+08 | 9.21e+07 | 3.15e-04 | MARJİNAL |
| 1e58 | 1e15 | 4.279e+09 | 1.192 | 1.192 | 1.00 | 6.42e+09 | 2.91e+09 | 3.30e-04 | MARJİNAL |
| 1e61 | 1e11 | 9.297e+08 | 1.506 | 3.000 | 0.50 | 1.39e+09 | 1.07e+09 | 6.32e-14 | DUYARSIZ |
| 1e63 | 1e11 | 9.396e+08 | 1.499 | 3.000 | 0.50 | 1.41e+09 | 1.07e+09 | 6.32e-14 | DUYARSIZ |
| 1e63 | 1e13 | 8.387e+10 | 1.590 | 3.000 | 0.48 | 1.26e+11 | 9.62e+10 | 6.34e-10 | DUYARSIZ |
| 1e64 | 1e11 | 9.402e+08 | 1.511 | 3.000 | 0.50 | 1.41e+09 | 1.08e+09 | 6.32e-14 | DUYARSIZ |
| 1e64 | 1e13 | 9.106e+10 | 1.515 | 3.000 | 0.50 | 1.37e+11 | 1.03e+11 | 6.33e-10 | DUYARSIZ |

Okuma:

1. `ε_H` medyanı ≈ **1.5**, yani PTUM infall'inde kinetik ve potansiyel enerji **karşılaştırılabilir**;
   tachyon pencerenin yalnızca ~**%50**'sinde mümkündür.
2. `m_ψ < 1.5H` tabanlı "büyüme yok" ifadesi, `(1e55, 1e15)` ve `(1e58, 1e15)` dışında **fazla muhafazakârdır**:
   tam eşik 1.5H'nin 0.45–0.77 katıdır.
3. `r_Ω` (dal düzeltmesinin `Ω²`'ye oranı, tavan noktasında) büyüme satırlarında `1e-13`, geçersiz
   satırlarda `3e-4`: **dal seçimi doğrusal rejimde ölçülemez.**

## 5. Dal duyarlılığının ölçümü (sayısal)

`r_Ω = (3/4)ψ̇²/(M²|Ω²|)` ve `β_ρ = ρ_ψ/ρ_φ`, doğrusal tavan geçişinde (`|ψ| = ψ_min`) ölçülür:

| Satır grubu | `β_ρ` | `r_Ω` | sınıf |
|---|---|---|---|
| 8 `RESOLVED_GROWTH` | ≤ `5.6e-34` | ≤ `5.2e-36` | DUYARSIZ |
| `(1e55,1e15)`, `(1e58,1e15)` geometrileri | ≫ 1 | ≈ `3.2e-4` | MARJİNAL |
| satır 20 (kriter-duyarlı) | 0.51 (O4.4 kriteri) / 1298 (tam) | ≈ `3e-4` | MARJİNAL |

**Sonuç:** dal etiketi düzeltmesi **hiçbir sayısal hükmü değiştirmez**; yalnızca iddiaların yazımını
değiştirir. Etiketler: `MATHEMATICALLY_PROVEN` (türetme ve işaretler), `NUMERICALLY_REPRODUCED`
(duyarlılık tablosu).
